"""Configurable global hotkey for QA markers (Windows only).

Registers a system-wide hotkey with ``RegisterHotKey`` and pumps the thread
message loop that receives ``WM_HOTKEY``. The accelerator is a plain string
like ``Ctrl+Shift+F9`` or ``Ctrl+Alt+M``. On any non-Windows platform the
thread simply never registers and emits a single error signal.
"""

# Win32 message-loop code intentionally touches ctypes.windll / wintypes,
# which only exist on Windows; attribute access there is deliberate.
# pyright: reportAttributeAccessIssue=false

from __future__ import annotations

import ctypes
import re
import sys
import threading

if sys.platform == "win32":
    import ctypes.wintypes

from PySide6.QtCore import QObject, Signal

_MOD_ALT = 0x0001
_MOD_CONTROL = 0x0002
_MOD_SHIFT = 0x0004
_MOD_NOREPEAT = 0x4000
_WM_HOTKEY = 0x0312
_WM_QUIT = 0x0012

_HOTKEY_ID = 0xB501


_FUNCTION_KEY_RE = re.compile(r"^F([1-9]|1[0-9]|2[0-4])$", re.IGNORECASE)


def _virtual_key_code(key: str) -> int | None:
    """Map a key name onto its Windows virtual-key code."""
    if len(key) == 1:
        return ord(key.upper())
    match = _FUNCTION_KEY_RE.match(key)
    if match:
        # VK_F1..VK_F24 are contiguous: F1 = 0x70 ... F24 = 0x87.
        return 0x6F + int(match.group(1))
    return None


def parse_accelerator(text: str) -> tuple[int, int] | None:
    """Translate a display string like 'Ctrl+Shift+F9' into (modifiers, vk).

    Returns ``(modifiers, virtual_key_code)`` or ``None`` when the string is
    empty or cannot be parsed.
    """
    if sys.platform != "win32":
        return None
    parts = [part.strip() for part in text.split("+") if part.strip()]
    if not parts:
        return None
    modifiers = _MOD_NOREPEAT
    virtual_key: int | None = None
    for part in parts:
        lowered = part.lower()
        if lowered in ("ctrl", "control"):
            modifiers |= _MOD_CONTROL
        elif lowered == "alt":
            modifiers |= _MOD_ALT
        elif lowered == "shift":
            modifiers |= _MOD_SHIFT
        else:
            code = _virtual_key_code(part)
            if code is None or virtual_key is not None:
                return None
            virtual_key = code
    if virtual_key is None:
        return None
    return modifiers, virtual_key


class GlobalHotkey(QObject):
    """Own a background thread that registers one system-wide hotkey."""

    pressed = Signal()
    registration_failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._accelerator: tuple[int, int] | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._thread_id = 0

    # -- Configuration ----------------------------------------------------

    def set_accelerator(self, text: str) -> None:
        """Register (or clear) the hotkey described by ``text``."""
        parsed = parse_accelerator(text) if text.strip() else None
        if text.strip() and parsed is None:
            self.registration_failed.emit(
                f"Could not understand hotkey '{text}'. Try e.g. Ctrl+Shift+F9."
            )
        self._accelerator = parsed
        self._restart()

    def shutdown(self) -> None:
        """Stop the pump thread and release the hotkey."""
        self._stop.set()
        if self._thread is not None and self._thread_id:
            try:
                ctypes.windll.user32.PostThreadMessageW(self._thread_id, _WM_QUIT, 0, 0)
            except OSError:
                pass
        if self._thread is not None:
            self._thread.join(timeout=2)
        self._thread = None

    # -- Background pump ---------------------------------------------------

    def _restart(self) -> None:
        self._stop.set()
        thread = self._thread
        self._thread = None
        if thread is not None:
            if self._thread_id:
                try:
                    ctypes.windll.user32.PostThreadMessageW(
                        self._thread_id, _WM_QUIT, 0, 0
                    )
                except OSError:
                    pass
            thread.join(timeout=2)
        self._stop = threading.Event()
        if self._accelerator is None:
            return
        thread = threading.Thread(target=self._run, daemon=True, name="GlobalHotkey")
        self._thread = thread
        thread.start()

    def _run(self) -> None:
        self._thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        modifiers, virtual_key = self._accelerator or (0, 0)
        user32 = ctypes.windll.user32
        if not user32.RegisterHotKey(None, _HOTKEY_ID, modifiers, virtual_key):
            self._thread_id = 0
            error = ctypes.get_last_error()
            self.registration_failed.emit(
                f"Windows refused the hotkey registration (error {error})."
            )
            return
        try:
            message = ctypes.wintypes.MSG()
            while not self._stop.is_set():
                result = user32.GetMessageW(ctypes.byref(message), None, 0, 0)
                if result in (0, -1):
                    break
                if message.message == _WM_HOTKEY and message.wParam == _HOTKEY_ID:
                    self.pressed.emit()
        finally:
            user32.UnregisterHotKey(None, _HOTKEY_ID)
            self._thread_id = 0
