"""Correlate unexpected game exits with Windows Error Reporting records.

Detection of an unexpected exit itself lives in the process monitor (non-zero
exit code). This module enriches that detection by querying the Windows
Application event log for ``Application Error`` (Event ID 1000) entries whose
faulting application matches the game that just exited. Everything here is
best-effort: the event log query is bounded, runs off the GUI thread, and any
failure simply means "no WER detail available".
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

# Well-known Windows exception codes, shown alongside the raw value.
_EXCEPTION_LABELS = {
    "0xc0000005": "access violation",
    "0xc0000096": "privileged instruction",
    "0xc00000fd": "stack overflow",
    "0xc0000094": "integer divide by zero",
    "0xc0000090": "integer divide by zero",
    "0xc0000409": "stack buffer overrun / fail-fast",
    "0xc0000017": "status cannot be created",
    "0xc0000135": "missing DLL dependency",
    "0xc0000139": "entry point not found",
    "0xe06d7363": "C++ exception",
    "0x40000015": "debugger exception (abort)",
    "0xc000027b": "staemclient deadlock",
}

_EXCEPTION_RE = re.compile(r"0x[0-9a-fA-F]{8}")


def _powershell_query(minutes: int) -> str:
    return (
        "$ErrorActionPreference='SilentlyContinue';"
        "$events = Get-WinEvent -FilterHashtable @{LogName='Application'; "
        f"Id=1000; StartTime=[datetime]::UtcNow.AddMinutes(-{minutes})}}"
        " -MaxEvents 25;"
        "@($events | ForEach-Object { @{ time = $_.TimeCreatedUtc.ToString('o');"
        " message = $_.Message } }) | ConvertTo-Json -Depth 3 -Compress"
    )


def label_for_exception_code(code: str) -> str | None:
    """Map a raw hex exception code onto a short human label."""
    return _EXCEPTION_LABELS.get(code.lower())


def _run_powershell_query(minutes: float) -> list[dict[str, str]]:
    command = _powershell_query(max(1, int(minutes)))
    completed = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command,
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=20,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    output = completed.stdout.strip()
    if not output:
        return []
    try:
        value = json.loads(output)
    except json.JSONDecodeError:
        return []
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list):
        return []
    entries: list[dict[str, str]] = []
    for item in value:
        if isinstance(item, dict) and item.get("message"):
            entries.append(
                {"time": str(item.get("time", "")), "message": str(item["message"])}
            )
    return entries


def find_crash_records(
    executable_path: str | None,
    *,
    since_minutes: float = 10.0,
    game_name: str = "",
) -> list[dict[str, object]]:
    """Return WER Application Error entries that plausibly belong to a game.

    Matching is deliberately heuristic: an entry qualifies when its message
    mentions the game executable's file name or the game's display name. Never
    treat a match as certain.
    """
    needles: list[str] = []
    if executable_path:
        needles.append(Path(executable_path).name.lower())
    if game_name.strip():
        needles.append(game_name.strip().lower())
    if not needles:
        return []
    try:
        entries = _run_powershell_query(since_minutes)
    except (OSError, subprocess.TimeoutExpired):
        return []
    results: list[dict[str, object]] = []
    for entry in entries:
        message = entry["message"]
        lowered = message.lower()
        if not any(needle in lowered for needle in needles):
            continue
        exception_codes = _EXCEPTION_RE.findall(message)
        primary = exception_codes[0] if exception_codes else None
        results.append(
            {
                "time": entry["time"],
                "exception_code": primary,
                "exception_label": (
                    label_for_exception_code(primary) if primary else None
                ),
                "message": message.strip()[:2000],
            }
        )
    return results
