"""QA marker hotkey parsing and bug report attachments."""

import sys
from pathlib import Path

import pytest

from bugsquad.backend.bug_report_model import BugReportModel
from bugsquad.core.global_hotkey import parse_accelerator


@pytest.mark.skipif(
    sys.platform != "win32", reason="Accelerator parsing is Windows-only"
)
def test_parse_accelerator_accepts_common_combinations() -> None:
    parsed = parse_accelerator("Ctrl+Shift+F9")
    assert parsed is not None
    modifiers, key = parsed
    assert key == 0x78  # VK_F9
    assert modifiers & 0x0002  # MOD_CONTROL
    assert modifiers & 0x0004  # MOD_SHIFT
    assert not modifiers & 0x0001  # no MOD_ALT

    parsed = parse_accelerator("ctrl + alt + m")
    assert parsed is not None
    modifiers, key = parsed
    assert key == ord("M")
    assert modifiers & 0x0002
    assert modifiers & 0x0001

    parsed = parse_accelerator("F12")
    assert parsed is not None
    modifiers, key = parsed
    assert key == 0x7B  # VK_F12
    assert modifiers & 0x4000  # MOD_NOREPEAT always set


@pytest.mark.parametrize("text", ["", "Ctrl", "Ctrl+Bogus", "++"])
def test_parse_accelerator_rejects_invalid_input(text: str) -> None:
    # On non-Windows platforms every accelerator parses to None.
    assert parse_accelerator(text) is None


def test_bug_report_attachments_persist_and_export(tmp_path: Path) -> None:
    from bugsquad.database.game_repository import GameRepository

    repository = GameRepository(tmp_path / "library.sqlite3")
    game = repository.add_game("Example Game", str(tmp_path / "game.exe"))
    session = repository.start_session(game.id, None, 4242)
    repository.add_session_event(session.id, "note", note="stutter near spawn")
    repository.save_environment_snapshot(session.id, {"cpu": {"model": "Test"}})

    reports_path = tmp_path / "reports.json"
    model = BugReportModel(reports_path, repository)
    report_id = model.create_report(
        "Crashes at spawn", "Example Game", "High", "It happens", "", "", ""
    )
    assert report_id != ""

    model.attach_session(report_id, session.id)
    model.attach_log_excerpt(report_id, "ERROR: failed to load texture")
    model.attach_crash_details(report_id, "exit code -1073741819")

    attachments = model.attachments(report_id)
    assert [item["kind"] for item in attachments] == [
        "session",
        "environment",
        "logs",
        "crash",
    ]

    markdown = model.markdown(report_id)
    assert "## Attachments" in markdown
    assert "stutter near spawn" in markdown

    # Attachments survive a reload from disk.
    reloaded = BugReportModel(reports_path, repository)
    assert [item["kind"] for item in reloaded.attachments(report_id)] == [
        "session",
        "environment",
        "logs",
        "crash",
    ]


def test_create_crash_report_drafts_from_session(tmp_path: Path) -> None:
    from bugsquad.database.game_repository import GameRepository

    repository = GameRepository(tmp_path / "library.sqlite3")
    game = repository.add_game("Example Game", str(tmp_path / "game.exe"))
    session = repository.start_session(game.id, None, 7)
    repository.finish_session(session.id, exit_code=-1073741819, status="exited")

    model = BugReportModel(tmp_path / "reports.json", repository)
    report_id = model.create_crash_report(session.id, "Example Game")

    assert report_id != ""
    report = model.report(report_id)
    assert report["title"] == "Crash: Example Game"
    assert report["severity"] == "High"
    assert "-1073741819" in report["description"]
    assert [item["kind"] for item in model.attachments(report_id)] == ["session"]


def test_attach_without_repository_reports_error(tmp_path: Path) -> None:
    model = BugReportModel(tmp_path / "reports.json")
    errors: list[str] = []
    model.error.connect(errors.append)
    report_id = model.create_report("T", "", "Low", "", "", "", "")
    model.attach_session(report_id, "anything")
    assert errors and "No session data" in errors[0]
