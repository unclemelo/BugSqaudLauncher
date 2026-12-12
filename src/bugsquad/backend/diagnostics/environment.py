"""Best-effort capture of the machine environment for session snapshots.

Every reading degrades gracefully: missing sensors or denied registry access
become ``None`` values instead of exceptions, so session recording never
fails because of telemetry.
"""

# This module probes Windows-only APIs (winreg, ctypes.windll) that do not
# exist on other platforms; attribute access there is intentional.
# pyright: reportAttributeAccessIssue=false

from __future__ import annotations

import ctypes
import sys
from pathlib import Path

import psutil

from bugsquad._build_version import APP_VERSION


def _windows_version() -> dict[str, object]:
    try:
        info = sys.getwindowsversion()
        return {
            "name": f"Windows {info.major}.{info.minor} build {info.build}",
            "build": info.build,
            "product": info.product_type,
        }
    except (AttributeError, OSError, ValueError):
        return {"name": sys.platform, "build": None, "product": None}


def _cpu_info() -> dict[str, object]:
    model: str | None = None
    try:
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
        ) as key:
            model = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    except (ImportError, OSError):
        pass
    return {
        "model": model,
        "cores": psutil.cpu_count(logical=False),
        "logical_processors": psutil.cpu_count(logical=True),
    }


def _gpu_info() -> list[dict[str, object]]:
    """List display adapters and driver versions from the registry."""
    adapters: list[dict[str, object]] = []
    try:
        import winreg

        base = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            "SYSTEM\\CurrentControlSet\\Control\\Class\\"
            "{4d36e968-e325-11ce-bfc1-08002be10318}",
        )
        index = 0
        while True:
            try:
                sub_name = winreg.EnumKey(base, index)
            except OSError:
                break
            index += 1
            try:
                with winreg.OpenKey(base, sub_name) as sub:
                    description = winreg.QueryValueEx(sub, "DriverDesc")[0]
                    try:
                        driver_version = str(
                            winreg.QueryValueEx(sub, "DriverVersion")[0]
                        )
                    except OSError:
                        driver_version = None
                    adapters.append(
                        {
                            "name": str(description).strip(),
                            "driver_version": driver_version,
                        }
                    )
            except OSError:
                continue
    except (ImportError, OSError):
        pass
    return adapters


def _memory_info() -> dict[str, object]:
    memory = psutil.virtual_memory()
    return {"installed_bytes": memory.total, "available_bytes": memory.available}


def _display_info() -> dict[str, object]:
    """Primary display resolution and refresh rate via EnumDisplaySettings."""
    try:

        class _DEVMODEW(ctypes.Structure):
            _fields_ = [
                ("dmDeviceName", ctypes.c_wchar * 32),
                ("dmSpecVersion", ctypes.c_ushort),
                ("dmDriverVersion", ctypes.c_ushort),
                ("dmSize", ctypes.c_ushort),
                ("dmDriverExtra", ctypes.c_ushort),
                ("dmFields", ctypes.c_uint),
                ("dmPositionX", ctypes.c_long),
                ("dmPositionY", ctypes.c_long),
                ("dmDisplayOrientation", ctypes.c_uint),
                ("dmDisplayFixedOutput", ctypes.c_uint),
                ("dmColor", ctypes.c_short),
                ("dmDuplex", ctypes.c_short),
                ("dmYResolution", ctypes.c_short),
                ("dmTTOption", ctypes.c_short),
                ("dmCollate", ctypes.c_short),
                ("dmFormName", ctypes.c_wchar * 32),
                ("dmLogPixels", ctypes.c_uint),
                ("dmBitsPerPel", ctypes.c_uint),
                ("dmPelsWidth", ctypes.c_uint),
                ("dmPelsHeight", ctypes.c_uint),
                ("dmDisplayFlags", ctypes.c_uint),
                ("dmDisplayFrequency", ctypes.c_uint),
                ("dmICMMethod", ctypes.c_uint),
                ("dmICMIntent", ctypes.c_uint),
                ("dmMediaType", ctypes.c_uint),
                ("dmDitherType", ctypes.c_uint),
                ("dmReserved1", ctypes.c_uint),
                ("dmReserved2", ctypes.c_uint),
                ("dmPanningWidth", ctypes.c_uint),
                ("dmPanningHeight", ctypes.c_uint),
            ]

        dev_mode = _DEVMODEW()
        dev_mode.dmSize = ctypes.sizeof(dev_mode)
        user32 = ctypes.windll.user32
        if not user32.EnumDisplaySettingsW(None, -1, ctypes.byref(dev_mode)):
            return {"width": None, "height": None, "refresh_hz": None}
        return {
            "width": int(dev_mode.dmPelsWidth),
            "height": int(dev_mode.dmPelsHeight),
            "refresh_hz": int(dev_mode.dmDisplayFrequency),
        }
    except (OSError, ValueError, AttributeError):
        return {"width": None, "height": None, "refresh_hz": None}


def _file_version(path: str | None) -> str | None:
    """Read the Windows version-resource string from an executable."""
    if not path:
        return None
    candidate = Path(path)
    if not candidate.is_file():
        return None
    try:
        version = ctypes.windll.version
        size = version.GetFileVersionInfoSizeW(str(candidate), None)
        if not size:
            return None
        buffer = ctypes.create_string_buffer(size)
        if not version.GetFileVersionInfoW(str(candidate), 0, size, buffer):
            return None
        pointer = ctypes.c_void_p()
        length = ctypes.c_uint()
        # Resolve the language/codepage pair stored under \VarFileInfo\Translation.
        if not version.VerQueryValueW(
            buffer,
            "\\VarFileInfo\\Translation",
            ctypes.byref(pointer),
            ctypes.byref(length),
        ):
            return None
        words = ctypes.cast(
            pointer, ctypes.POINTER(ctypes.c_ushort * (length.value // 2))
        )
        lang_id, code_page = words[0][0], words[0][1]
        sub_block = f"\\StringFileInfo\\{lang_id:04x}{code_page:04x}\\FileVersion"
        value_pointer = ctypes.c_void_p()
        value_length = ctypes.c_uint()
        if not version.VerQueryValueW(
            buffer,
            sub_block,
            ctypes.byref(value_pointer),
            ctypes.byref(value_length),
        ):
            return None
        return ctypes.wstring_at(value_pointer, value_length.value)
    except (OSError, ValueError, AttributeError):
        return None


def capture_environment(executable_path: str | None = None) -> dict[str, object]:
    """Return one flat environment snapshot dictionary."""
    from PySide6 import __version__ as qt_binding_version

    windows = _windows_version()
    return {
        "captured_with": f"BugSquadLauncher {APP_VERSION}",
        "launcher_version": APP_VERSION,
        "qt_version": qt_binding_version,
        "python_version": sys.version.split()[0],
        "operating_system": windows,
        "cpu": _cpu_info(),
        "gpus": _gpu_info(),
        "memory": _memory_info(),
        "display": _display_info(),
        "game_executable": executable_path or None,
        "game_version": _file_version(executable_path),
    }
