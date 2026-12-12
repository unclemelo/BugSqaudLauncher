"""QML-facing view of recorded game sessions and their timelines."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import ClassVar

from PySide6.QtCore import (
    Property,
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QPersistentModelIndex,
    Qt,
    Signal,
    Slot,
)

from bugsquad.database.game_repository import GameRepository

_INVALID_INDEX = QModelIndex()

_ROLE_FIELDS = (
    "session_id",
    "game_id",
    "game_name",
    "status",
    "started_at",
    "ended_at",
    "duration",
    "exit_code",
    "process_id",
    "event_count",
    "marker_count",
)


@dataclass
class _SessionRow:
    """One list row shown in the Sessions page."""

    session_id: str
    game_id: str
    game_name: str
    status: str
    started_at: str
    ended_at: str
    duration: float | None
    exit_code: int | None
    process_id: int | None
    event_count: int
    marker_count: int


def _snapshot_markdown(snapshot: dict) -> str:
    lines = ["# Environment snapshot", ""]
    for key, value in snapshot.items():
        if isinstance(value, dict):
            lines.append(f"**{key.replace('_', ' ').title()}**")
            for sub_key, sub_value in value.items():
                lines.append(f"- {sub_key.replace('_', ' ')}: {sub_value}")
            lines.append("")
        elif isinstance(value, list):
            lines.append(f"**{key.replace('_', ' ').title()}**")
            for item in value:
                lines.append(f"- {item}")
            lines.append("")
        else:
            lines.append(f"- **{key.replace('_', ' ')}:** {value}")
    return "\n".join(lines) + "\n"


class SessionTimelineModel(QAbstractListModel):
    """Expose recorded sessions, timeline events, markers, and snapshots.

    The list holds one row per game session. Detail data (timeline events,
    QA markers, environment snapshot) is fetched through slots so QML only
    queries what the user is actually looking at.
    """

    sessions_changed = Signal()
    crash_report_requested = Signal(str, str)
    error = Signal(str)

    _roles: ClassVar[dict[int, QByteArray]] = {
        int(Qt.ItemDataRole.UserRole) + i + 1: QByteArray(field.encode())
        for i, field in enumerate(_ROLE_FIELDS)
    }

    def __init__(self, repository: GameRepository, parent=None) -> None:
        super().__init__(parent)
        self._repository = repository
        self._rows: list[_SessionRow] = []
        self.refresh()

    # -- QAbstractListModel plumbing --------------------------------------

    def roleNames(self) -> dict[int, QByteArray]:
        return self._roles

    def rowCount(
        self, parent: QModelIndex | QPersistentModelIndex = _INVALID_INDEX
    ) -> int:
        return 0 if parent.isValid() else len(self._rows)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if not index.isValid() or not 0 <= index.row() < len(self._rows):
            return None
        position = role - int(Qt.ItemDataRole.UserRole) - 1
        if not 0 <= position < len(_ROLE_FIELDS):
            return None
        return getattr(self._rows[index.row()], _ROLE_FIELDS[position])

    # -- Public API ---------------------------------------------------------

    @Property(int, notify=sessions_changed)
    def count(self) -> int:
        return len(self._rows)

    @Slot()
    def refresh(self) -> None:
        """Reload the session list from the database."""
        sessions = self._repository.list_all_sessions()
        game_names = {game.id: game.name for game in self._repository.list_games()}
        rows: list[_SessionRow] = []
        for session in sessions:
            rows.append(
                _SessionRow(
                    session_id=session.id,
                    game_id=session.game_id,
                    game_name=game_names.get(session.game_id, ""),
                    status=session.status,
                    started_at=session.started_at,
                    ended_at=session.ended_at or "",
                    duration=session.duration,
                    exit_code=session.exit_code,
                    process_id=session.process_id,
                    event_count=len(self._repository.list_session_events(session.id)),
                    marker_count=len(self._repository.list_qa_markers(session.id)),
                )
            )
        self._rows = rows
        self.beginResetModel()
        self.endResetModel()
        self.sessions_changed.emit()

    @Slot(str, result="QVariantList")
    def events(self, session_id: str) -> list[dict]:
        """Return the timeline events for one session, oldest first."""
        return [
            asdict(event) for event in self._repository.list_session_events(session_id)
        ]

    @Slot(str, result="QVariantList")
    def markers(self, session_id: str) -> list[dict]:
        """Return the QA markers recorded against one session."""
        return [
            asdict(marker) for marker in self._repository.list_qa_markers(session_id)
        ]

    @Slot(str, result="QVariantMap")
    def environment_snapshot(self, session_id: str) -> dict:
        """Return the stored environment snapshot for a session, if any."""
        snapshot = self._repository.get_environment_snapshot(session_id)
        return snapshot if snapshot is not None else {}

    @Slot(str, result="QVariantMap")
    def session(self, session_id: str) -> dict:
        """Return one session record as a map for the detail pane."""
        session = self._repository.get_session(session_id)
        return asdict(session) if session is not None else {}

    @Slot(str, str)
    def add_note(self, session_id: str, note: str) -> None:
        """Attach a manual note to a session timeline."""
        if not note.strip():
            self.error.emit("Enter a note before saving it.")
            return
        event = self._repository.add_session_event(
            session_id, "note", note=note.strip()
        )
        if event is None:
            self.error.emit("That session no longer exists.")
            return
        self.refresh()

    @Slot(str, str)
    def add_marker(self, session_id: str, note: str) -> None:
        """Record a QA marker against a session."""
        marker = self._repository.add_qa_marker(session_id, note)
        if marker is None:
            self.error.emit("That session no longer exists.")
            return
        self.refresh()

    @Slot(result=str)
    def active_session_id(self) -> str:
        """Return the id of the most recent session that has not ended."""
        session = self._repository.latest_open_session()
        return session.id if session else ""

    @Slot(result=str)
    def first_session_id(self) -> str:
        """Return the id of the first (most recent) list row, if any."""
        return self._rows[0].session_id if self._rows else ""

    @Slot(str, str, result=bool)
    def export_environment_snapshot(self, session_id: str, filename: str) -> bool:
        """Write a session's environment snapshot to disk as JSON or Markdown."""
        snapshot = self._repository.get_environment_snapshot(session_id)
        if snapshot is None or not filename:
            return False
        try:
            target = Path(filename)
            if target.suffix.lower() == ".md":
                target.write_text(_snapshot_markdown(snapshot), encoding="utf-8")
            else:
                target.write_text(
                    json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8"
                )
        except OSError as exc:
            self.error.emit(f"Could not export snapshot: {exc}")
            return False
        return True

    @Slot(str, str)
    def request_crash_report(self, session_id: str, game_name: str) -> None:
        """Signal that the user wants a bug report drafted from a crash."""
        self.crash_report_requested.emit(session_id, game_name)
