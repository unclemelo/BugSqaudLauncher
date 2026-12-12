"""Background monitoring of launched process trees."""

from __future__ import annotations

import os
import subprocess
import threading
import time
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime

import psutil
from loguru import logger
from PySide6.QtCore import QThread, Signal

from bugsquad.backend.diagnostics import crash_detector
from bugsquad.backend.games.models import Game, GameSession, ProcessInfo, RunningGame
from bugsquad.database.game_repository import GameRepository


def _iso_time(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, UTC).isoformat(timespec="seconds")


@dataclass
class _TrackedSession:
    game: Game
    session: GameSession
    process: subprocess.Popen[bytes] | None
    known_processes: dict[int, float | None] = field(default_factory=dict)
    external_launcher: bool = False
    game_seen: bool = False
    monitor_started: float = field(default_factory=time.monotonic)


class ProcessManager(QThread):
    """Poll process state on a QThread and report snapshots to Qt receivers."""

    process_updated = Signal(object)
    session_finished = Signal(object)
    crash_detected = Signal(object)

    def __init__(self, repository: GameRepository, poll_interval: float = 0.5) -> None:
        super().__init__()
        self._repository = repository
        self._poll_interval = max(0.05, poll_interval)
        self._stop_event = threading.Event()
        self._lock = threading.RLock()
        self._sessions: dict[str, _TrackedSession] = {}

    def add_session(
        self,
        game: Game,
        session: GameSession,
        process: subprocess.Popen[bytes] | None,
        *,
        external_launcher: bool = False,
    ) -> None:
        """Add a successfully launched process to the monitoring set."""
        with self._lock:
            if any(item.game.id == game.id for item in self._sessions.values()):
                raise RuntimeError(f"Game is already running: {game.name}")
            if not external_launcher and process is None:
                raise ValueError("A direct game launch requires a process")
            tracked = _TrackedSession(
                game, session, process, external_launcher=external_launcher
            )
            if not external_launcher and process is not None:
                tracked.known_processes[process.pid] = None
            self._sessions[session.id] = tracked
        if not self.isRunning():
            self.start()

    def has_game(self, game_id: str) -> bool:
        """Return whether a game currently has a tracked session."""
        with self._lock:
            return any(item.game.id == game_id for item in self._sessions.values())

    def running_games(self) -> list[RunningGame]:
        """Return the most recent snapshots for tracked sessions."""
        with self._lock:
            sessions = tuple(self._sessions.values())
        return [
            RunningGame(
                session_id=item.session.id,
                game_id=item.game.id,
                game_name=item.game.name,
                started_at=item.session.started_at,
                processes=tuple(self._read_processes(item)),
            )
            for item in sessions
        ]

    def stop(self) -> None:
        """Stop polling and wait briefly for the monitor thread to exit."""
        self._stop_event.set()
        if self.isRunning():
            self.wait(3000)

    def run(self) -> None:
        self._stop_event.clear()
        while not self._stop_event.wait(self._poll_interval):
            with self._lock:
                sessions = tuple(self._sessions.items())
            for session_id, tracked in sessions:
                self._poll_session(session_id, tracked)

    def _poll_session(self, session_id: str, tracked: _TrackedSession) -> None:
        should_finish = False
        if tracked.external_launcher:
            self._discover_external_processes(tracked)
        elif tracked.process is not None and tracked.process.poll() is None:
            self._discover_children(tracked)
        processes = self._read_processes(tracked)
        if tracked.external_launcher and processes and not tracked.game_seen:
            tracked.game_seen = True
            tracked.session = replace(
                tracked.session, process_id=processes[0].process_id
            )
            self._repository.update_session_process_id(
                session_id, processes[0].process_id
            )
        if processes:
            self.process_updated.emit(
                RunningGame(
                    session_id=session_id,
                    game_id=tracked.game.id,
                    game_name=tracked.game.name,
                    started_at=tracked.session.started_at,
                    processes=tuple(processes),
                )
            )
        if tracked.external_launcher:
            should_finish = (tracked.game_seen and not processes) or (
                not tracked.game_seen
                and time.monotonic() - tracked.monitor_started > 120
            )
            if not should_finish:
                return
            exit_code = tracked.process.poll() if tracked.process else None
            status = "exited" if tracked.game_seen else "launch_failed"
        else:
            assert tracked.process is not None
            exit_code = tracked.process.poll()
            status = "exited"
        if (exit_code is None or processes) and (
            not tracked.external_launcher or not should_finish
        ):
            return
        finished = self._repository.finish_session(
            session_id, exit_code=exit_code, status=status
        )
        with self._lock:
            self._sessions.pop(session_id, None)
        if finished is not None:
            self.session_finished.emit(finished)
            if exit_code is not None and exit_code != 0:
                self._record_crash_details(tracked, session_id, exit_code)

    def finish_all_pending(self, status: str = "launcher_shutdown") -> None:
        """Close every tracked session, used during application shutdown."""
        with self._lock:
            pending = list(self._sessions.items())
        for session_id, tracked in pending:
            exit_code = tracked.process.poll() if tracked.process else None
            self._repository.finish_session(
                session_id, exit_code=exit_code, status=status
            )
            with self._lock:
                self._sessions.pop(session_id, None)

    def _record_crash_details(
        self, tracked: _TrackedSession, session_id: str, exit_code: int
    ) -> None:
        """Enrich an unexpected exit with Windows Error Reporting findings."""
        note = f"process exited with code {exit_code}"
        try:
            records = crash_detector.find_crash_records(
                tracked.game.executable_path,
                game_name=tracked.game.name,
                since_minutes=10.0,
            )
        except (OSError, ValueError):  # pragma: no cover - diagnostics are best effort
            logger.warning("Crash detection failed", exc_info=True)
            records = []
        if records:
            record = records[0]
            note += (
                f" — Windows Error Reporting matched an Application Error event"
                f" at {record.get('time', 'unknown time')}"
            )
            exception_code = record.get("exception_code")
            if exception_code:
                label = record.get("exception_label")
                suffix = f": {label}" if label else ""
                note += f" (exception {exception_code}{suffix})"
        event = self._repository.add_session_event(
            session_id, "crash", exit_code=exit_code, note=note
        )
        self.crash_detected.emit(
            {
                "session_id": session_id,
                "game_id": tracked.game.id,
                "game_name": tracked.game.name,
                "exit_code": exit_code,
                "wer_records": records,
                "event": event.note if event is not None else note,
            }
        )

    def _discover_external_processes(self, tracked: _TrackedSession) -> None:
        """Find a store-launched game process under its install directory."""
        if not tracked.game.install_directory:
            return
        root = os.path.normcase(os.path.abspath(tracked.game.install_directory))
        try:
            candidates = psutil.process_iter(["pid", "exe"])
            for candidate in candidates:
                try:
                    executable = candidate.info.get("exe")
                    if not executable:
                        continue
                    path = os.path.normcase(os.path.abspath(executable))
                    if os.path.commonpath([root, path]) == root:
                        tracked.known_processes[candidate.pid] = candidate.create_time()
                        for child in candidate.children(recursive=True):
                            try:
                                tracked.known_processes[child.pid] = child.create_time()
                            except (
                                psutil.NoSuchProcess,
                                psutil.AccessDenied,
                                psutil.ZombieProcess,
                            ):
                                continue
                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied,
                    psutil.ZombieProcess,
                    ValueError,
                ):
                    continue
        except (OSError, ValueError):
            return

    def _discover_children(self, tracked: _TrackedSession) -> None:
        assert tracked.process is not None
        try:
            root = psutil.Process(tracked.process.pid)
            children = root.children(recursive=True)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            return
        for child in children:
            try:
                tracked.known_processes[child.pid] = child.create_time()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                tracked.known_processes.setdefault(child.pid, None)

    def _read_processes(self, tracked: _TrackedSession) -> list[ProcessInfo]:
        processes: list[ProcessInfo] = []
        root_exit_code = tracked.process.poll() if tracked.process else None
        for process_id, expected_start in tuple(tracked.known_processes.items()):
            try:
                process = psutil.Process(process_id)
                started = process.create_time()
                if expected_start is not None and abs(started - expected_start) > 0.01:
                    tracked.known_processes.pop(process_id, None)
                    continue
                tracked.known_processes[process_id] = started
                try:
                    process_name = process.name()
                except psutil.AccessDenied:
                    process_name = "Inaccessible process"
                try:
                    executable = process.exe() or None
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    executable = None
                try:
                    cpu_percent: float | None = process.cpu_percent()
                    memory_bytes: int | None = process.memory_info().rss
                    status = process.status()
                except psutil.AccessDenied:
                    cpu_percent = None
                    memory_bytes = None
                    status = "inaccessible"
                processes.append(
                    ProcessInfo(
                        process_id=process_id,
                        process_name=process_name,
                        executable_path=executable,
                        started_at=_iso_time(started),
                        cpu_percent=cpu_percent,
                        memory_bytes=memory_bytes,
                        status=status,
                    )
                )
            except (psutil.NoSuchProcess, psutil.ZombieProcess):
                tracked.known_processes.pop(process_id, None)
            except psutil.AccessDenied:
                processes.append(
                    ProcessInfo(
                        process_id=process_id,
                        process_name="Inaccessible process",
                        executable_path=None,
                        started_at=tracked.session.started_at,
                        cpu_percent=None,
                        memory_bytes=None,
                        status="inaccessible",
                    )
                )

        if (
            not tracked.external_launcher
            and tracked.process is not None
            and root_exit_code is None
            and not any(item.process_id == tracked.process.pid for item in processes)
        ):
            processes.append(
                ProcessInfo(
                    process_id=tracked.process.pid,
                    process_name=tracked.game.name,
                    executable_path=tracked.game.executable_path,
                    started_at=tracked.session.started_at,
                    cpu_percent=None,
                    memory_bytes=None,
                    status="inaccessible",
                )
            )
        return processes
