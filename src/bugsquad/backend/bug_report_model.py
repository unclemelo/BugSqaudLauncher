"""Locally persisted, editable structured bug reports."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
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


class BugReportModel(QAbstractListModel):
    """Store reports in the user data directory and expose them to QML."""

    report_count_changed = Signal()
    error = Signal(str)
    _fields = (
        "id",
        "title",
        "game",
        "severity",
        "status",
        "updated",
        "description",
        "steps",
        "expected",
        "actual",
    )
    _role_fields: ClassVar[dict[int, str]] = {
        int(Qt.ItemDataRole.UserRole) + 1: "id",
        **{
            int(Qt.ItemDataRole.UserRole) + i + 2: field
            for i, field in enumerate(_fields)
            if field != "id"
        },
    }
    _roles: ClassVar[dict[int, QByteArray]] = {
        role: QByteArray(("reportId" if field == "id" else field).encode())
        for role, field in _role_fields.items()
    }

    def __init__(
        self, path: Path, repository: GameRepository | None = None, parent=None
    ) -> None:
        super().__init__(parent)
        self._path = path
        self._repository = repository
        self._reports: list[dict[str, str]] = []
        self._load()

    def roleNames(self) -> dict[int, QByteArray]:
        return self._roles

    def rowCount(
        self, parent: QModelIndex | QPersistentModelIndex = _INVALID_INDEX
    ) -> int:
        return 0 if parent.isValid() else len(self._reports)

    @Property(int, notify=report_count_changed)
    def count(self) -> int:
        return len(self._reports)

    def data(
        self,
        index: QModelIndex | QPersistentModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if not index.isValid() or not 0 <= index.row() < len(self._reports):
            return None
        field = self._role_fields.get(role)
        if field is None:
            return None
        return self._reports[index.row()].get(field, "")

    def _load(self) -> None:
        try:
            value = json.loads(self._path.read_text(encoding="utf-8"))
            self._reports = value if isinstance(value, list) else []
        except (OSError, json.JSONDecodeError):
            self._reports = []
        self._sort()

    def _save(self) -> bool:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            temp = self._path.with_suffix(".tmp")
            temp.write_text(json.dumps(self._reports, indent=2), encoding="utf-8")
            temp.replace(self._path)
        except OSError as exc:
            self.error.emit(f"Could not save report: {exc}")
            return False
        self.report_count_changed.emit()
        return True

    def _sort(self) -> None:
        self._reports.sort(key=lambda item: item.get("updated", ""), reverse=True)

    @Slot(str, str, str, str, str, str, str, str, result=str)
    def create_report(
        self,
        title: str,
        game: str,
        severity: str,
        description: str,
        steps: str,
        expected: str,
        actual: str,
        status: str = "Open",
    ) -> str:
        if not title.strip():
            self.error.emit("Enter a report title.")
            return ""
        report_id = str(uuid.uuid4())
        self._reports.append(
            {
                "id": report_id,
                "title": title.strip(),
                "game": game.strip(),
                "severity": severity,
                "status": status,
                "updated": datetime.now(UTC).isoformat(timespec="seconds"),
                "description": description.strip(),
                "steps": steps.strip(),
                "expected": expected.strip(),
                "actual": actual.strip(),
            }
        )
        self._sort()
        self.beginResetModel()
        self.endResetModel()
        return report_id if self._save() else ""

    @Slot(str, result="QVariantMap")
    def report(self, report_id: str) -> dict[str, str]:
        item = self._find(report_id)
        return dict(item) if item else {}

    @Slot(result=str)
    def first_report_id(self) -> str:
        return self._reports[0]["id"] if self._reports else ""

    @Slot(str, result=str)
    def markdown(self, report_id: str) -> str:
        item = self._find(report_id)
        if item is None:
            return ""
        return (
            f"# {item['title']}\n\n"
            f"- **Game:** {item['game'] or 'Unspecified'}\n"
            f"- **Severity:** {item['severity']}\n"
            f"- **Status:** {item['status']}\n\n"
            f"## Description\n{item['description'] or 'None provided'}\n\n"
            f"## Steps to reproduce\n{item['steps'] or 'None provided'}\n\n"
            f"## Expected result\n{item['expected'] or 'None provided'}\n\n"
            f"## Actual result\n{item['actual'] or 'None provided'}\n"
            f"{self._attachments_markdown(item)}"
        )

    # -- Attachments ---------------------------------------------------------

    @Slot(str, result="QVariantList")
    def attachments(self, report_id: str) -> list[dict]:
        """Return the attachment summaries attached to a report."""
        item = self._find(report_id)
        if item is None:
            return []
        attachments = item.get("attachments")
        return attachments if isinstance(attachments, list) else []

    @Slot(str, str)
    def attach_session(self, report_id: str, session_id: str) -> None:
        """Attach the related game session record and environment snapshot."""
        if self._repository is None or not session_id:
            self.error.emit("No session data is available to attach.")
            return
        session = self._repository.get_session(session_id)
        if session is None:
            self.error.emit("That session no longer exists.")
            return
        game = self._repository.get_game(session.game_id)
        snapshot = self._repository.get_environment_snapshot(session_id)
        events = [
            {
                "kind": event.kind,
                "occurred_at": event.occurred_at,
                "note": event.note,
                "exit_code": event.exit_code,
            }
            for event in self._repository.list_session_events(session_id)
        ]
        markers = [
            {"occurred_at": marker.occurred_at, "note": marker.note}
            for marker in self._repository.list_qa_markers(session_id)
        ]
        self._add_attachment(
            report_id,
            {
                "kind": "session",
                "label": f"Game session: {game.name if game else session.game_id}",
                "body": {
                    "session": {
                        "id": session.id,
                        "started_at": session.started_at,
                        "ended_at": session.ended_at,
                        "duration": session.duration,
                        "exit_code": session.exit_code,
                        "status": session.status,
                        "process_id": session.process_id,
                    },
                    "game_name": game.name if game else None,
                    "timeline_events": events,
                    "qa_markers": markers,
                },
            },
        )
        if snapshot:
            self._add_attachment(
                report_id,
                {
                    "kind": "environment",
                    "label": "Environment snapshot",
                    "body": snapshot,
                },
            )

    @Slot(str, str)
    def attach_crash_details(self, report_id: str, details: str) -> None:
        """Attach crash details (exit codes, WER findings) as text."""
        if details.strip():
            self._add_attachment(
                report_id,
                {"kind": "crash", "label": "Crash details", "body": details.strip()},
            )

    @Slot(str, str)
    def attach_log_excerpt(self, report_id: str, excerpt: str) -> None:
        """Attach a selected excerpt from game or launcher logs."""
        if excerpt.strip():
            self._add_attachment(
                report_id,
                {
                    "kind": "logs",
                    "label": "Log excerpt",
                    "body": excerpt.strip(),
                },
            )

    @Slot(str, str, result=str)
    def create_crash_report(self, session_id: str, game_name: str) -> str:
        """Draft a structured bug report from a crashed session."""
        if self._repository is None:
            self.error.emit("Session data is unavailable.")
            return ""
        session = self._repository.get_session(session_id)
        if session is None:
            self.error.emit("That session no longer exists.")
            return ""
        crash_events = [
            event
            for event in self._repository.list_session_events(session_id)
            if event.kind == "crash"
        ]
        crash_lines = "\n".join(
            f"- {event.occurred_at} — {event.note}" for event in crash_events
        )
        description = (
            f"Game session ended unexpectedly.\n\n"
            f"- Session: {session.id}\n"
            f"- Started: {session.started_at}\n"
            f"- Ended: {session.ended_at or 'unknown'}\n"
            f"- Exit code: {session.exit_code if session.exit_code is not None else 'unavailable'}\n"
            f"- Process ID: {session.process_id if session.process_id is not None else 'unknown'}\n\n"
            f"Crash events:\n{crash_lines or '- none recorded'}"
        )
        report_id = self.create_report(
            title=f"Crash: {game_name or 'Unknown game'}",
            game=game_name,
            severity="High",
            description=description,
            steps="1. Launch the game\n2. Reproduce the crash conditions",
            expected="The game exits normally or keeps running",
            actual="The game process exited unexpectedly",
            status="Open",
        )
        if report_id:
            self.attach_session(report_id, session_id)
        return report_id

    def _find(self, report_id: str) -> dict | None:
        return next(
            (entry for entry in self._reports if entry["id"] == report_id), None
        )

    def _add_attachment(self, report_id: str, attachment: dict) -> None:
        item = self._find(report_id)
        if item is None:
            self.error.emit("That report no longer exists.")
            return
        attachments = item.get("attachments")
        if not isinstance(attachments, list):
            attachments = []
            item["attachments"] = attachments
        attachments.append(attachment)
        item["updated"] = datetime.now(UTC).isoformat(timespec="seconds")
        self._sort()
        self.beginResetModel()
        self.endResetModel()
        self._save()

    def _attachments_markdown(self, item: dict) -> str:
        attachments = item.get("attachments")
        if not isinstance(attachments, list) or not attachments:
            return ""
        lines = ["\n## Attachments"]
        for attachment in attachments:
            kind = attachment.get("kind", "attachment")
            label = attachment.get("label", kind)
            body = attachment.get("body")
            lines.append(f"\n### {label}")
            if isinstance(body, str):
                lines.append("```\n" + body + "\n```")
            elif isinstance(body, dict):
                session = body.get("session")
                if isinstance(session, dict):
                    for key, value in session.items():
                        lines.append(f"- {key}: {value}")
                events = body.get("timeline_events")
                if isinstance(events, list) and events:
                    lines.append("\nTimeline:")
                    for event in events:
                        lines.append(
                            f"- {event.get('occurred_at')} {event.get('kind')}: {event.get('note', '')}"
                        )
                markers = body.get("qa_markers")
                if isinstance(markers, list) and markers:
                    lines.append("\nQA markers:")
                    for marker in markers:
                        lines.append(
                            f"- {marker.get('occurred_at')}: {marker.get('note', '')}"
                        )
                else:
                    for key, value in body.items():
                        lines.append(f"- {key}: {value}")
            else:
                lines.append(str(body))
        return "\n".join(lines) + "\n"

    @Slot(str, str)
    def set_status(self, report_id: str, status: str) -> None:
        item = self._find(report_id)
        if item and status in ("Open", "In Progress", "Resolved", "Won't Fix"):
            item["status"] = status
            item["updated"] = datetime.now(UTC).isoformat(timespec="seconds")
            self._sort()
            self.beginResetModel()
            self.endResetModel()
            self._save()

    @Slot(str)
    def remove_report(self, report_id: str) -> None:
        updated = [item for item in self._reports if item["id"] != report_id]
        if len(updated) != len(self._reports):
            self._reports = updated
            self.beginResetModel()
            self.endResetModel()
            self._save()

    @Slot(str, str, result=bool)
    def export_markdown(self, report_id: str, filename: str) -> bool:
        item = self._find(report_id)
        if item is None or not filename:
            return False
        text = self.markdown(report_id)
        try:
            Path(filename).write_text(text, encoding="utf-8")
        except OSError as exc:
            self.error.emit(f"Could not export report: {exc}")
            return False
        return True
