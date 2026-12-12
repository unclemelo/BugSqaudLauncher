"""Session intelligence storage: timeline events, QA markers, snapshots."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from bugsquad.database.database import Database
from bugsquad.database.game_repository import GameRepository


@pytest.fixture()
def repository(tmp_path: Path) -> GameRepository:
    repo = GameRepository(tmp_path / "library.sqlite3")
    repo.add_game("Example Game", str(tmp_path / "game.exe"))
    return repo


def test_migration_sets_schema_version_four(tmp_path: Path) -> None:
    path = tmp_path / "library.sqlite3"
    Database(path)
    with closing(sqlite3.connect(path)) as connection:
        version = connection.execute("PRAGMA user_version").fetchone()[0]
    assert version == 4


def test_start_and_finish_session_record_timeline_events(
    repository: GameRepository,
) -> None:
    game = repository.list_games()[0]
    session = repository.start_session(game.id, None, 4242)

    events = repository.list_session_events(session.id)
    assert [event.kind for event in events] == ["launch"]
    assert events[0].note == ""

    finished = repository.finish_session(session.id, exit_code=0, status="exited")
    assert finished is not None
    assert finished.status == "exited"

    events = repository.list_session_events(session.id)
    assert [event.kind for event in events] == ["launch", "exit"]
    assert events[-1].exit_code == 0


def test_nonzero_exit_code_creates_crash_event(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    session = repository.start_session(game.id, None, 99)

    repository.finish_session(session.id, exit_code=-1073741819, status="exited")

    events = repository.list_session_events(session.id)
    crash_events = [event for event in events if event.kind == "crash"]
    assert len(crash_events) == 1
    assert crash_events[0].exit_code == -1073741819
    assert "exit code" in crash_events[0].note


def test_manual_notes_and_qa_markers_attach_to_session(
    repository: GameRepository,
) -> None:
    game = repository.list_games()[0]
    session = repository.start_session(game.id, None, None)

    repository.add_session_event(session.id, "note", note="looked stuttery here")
    marker = repository.add_qa_marker(session.id, "spawn wave 3")

    assert marker is not None
    events = repository.list_session_events(session.id)
    assert [event.kind for event in events] == ["launch", "note"]
    assert events[-1].note == "looked stuttery here"
    assert repository.list_qa_markers(session.id)[0].note == "spawn wave 3"


def test_unknown_session_returns_none_for_events(repository: GameRepository) -> None:
    assert repository.add_session_event("missing", "note") is None
    assert repository.add_qa_marker("missing", "note") is None
    assert repository.list_session_events("missing") == []


def test_environment_snapshot_round_trips(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    session = repository.start_session(game.id, None, None)

    snapshot = {"cpu": {"model": "Test CPU"}, "memory": {"installed_bytes": 16}}
    repository.save_environment_snapshot(session.id, snapshot)

    assert repository.get_environment_snapshot(session.id) == snapshot
    # Saving again replaces the stored snapshot for the session.
    repository.save_environment_snapshot(session.id, {"cpu": {"model": "Other"}})
    assert repository.get_environment_snapshot(session.id) == {
        "cpu": {"model": "Other"}
    }


def test_open_session_tracking(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    assert repository.latest_open_session() is None

    first = repository.start_session(game.id, None, 1)
    open_session = repository.latest_open_session()
    assert open_session is not None
    assert open_session.id == first.id

    repository.finish_session(first.id, exit_code=0)
    assert repository.latest_open_session() is None


def test_orphaned_sessions_close_at_startup(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    first = repository.start_session(game.id, None, 1)
    repository.start_session(game.id, None, 2)

    assert repository.close_orphaned_sessions() == 2
    assert repository.latest_open_session() is None
    closed = repository.get_session(first.id)
    assert closed is not None
    assert closed.status == "interrupted"
    assert closed.duration == 0.0
    # Closing again is a no-op.
    assert repository.close_orphaned_sessions() == 0


def test_list_all_sessions_orders_running_first(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    finished = repository.start_session(game.id, None, 1)
    repository.finish_session(finished.id, exit_code=0)
    running = repository.start_session(game.id, None, 2)

    sessions = repository.list_all_sessions()
    assert sessions[0].id == running.id


def test_delete_game_cascades_session_records(repository: GameRepository) -> None:
    game = repository.list_games()[0]
    session = repository.start_session(game.id, None, 1)
    repository.add_qa_marker(session.id, "note")
    repository.save_environment_snapshot(session.id, {"a": 1})

    assert repository.remove_game(game.id)

    with closing(sqlite3.connect(repository.database.path)) as connection:
        events = connection.execute("SELECT COUNT(*) FROM session_events").fetchone()[0]
        markers = connection.execute("SELECT COUNT(*) FROM qa_markers").fetchone()[0]
        snapshots = connection.execute(
            "SELECT COUNT(*) FROM environment_snapshots"
        ).fetchone()[0]
    assert (events, markers, snapshots) == (0, 0, 0)
