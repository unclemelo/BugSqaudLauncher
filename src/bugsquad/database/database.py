"""SQLite connection and non-destructive schema migrations."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Database:
    """Manage a small SQLite database, opening short-lived connections per operation."""

    SCHEMA_VERSION = 4

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        """Open a configured SQLite connection."""
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Open a transaction-scoped connection and close it when finished."""
        connection = self.connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize(self) -> None:
        """Apply additive schema migrations while preserving existing records."""
        with self.connection() as connection:
            version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if version > self.SCHEMA_VERSION:
                raise RuntimeError(
                    f"Database schema {version} is newer than supported schema "
                    f"{self.SCHEMA_VERSION}"
                )
            if version < 1:
                connection.executescript(
                    """
                    BEGIN IMMEDIATE;
                    CREATE TABLE categories (
                        name TEXT PRIMARY KEY
                    );

                    CREATE TABLE games (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        executable_path TEXT NOT NULL,
                        install_directory TEXT,
                        artwork_path TEXT,
                        description TEXT NOT NULL DEFAULT '',
                        category TEXT REFERENCES categories(name) ON DELETE SET NULL,
                        favorite INTEGER NOT NULL DEFAULT 0 CHECK (favorite IN (0, 1)),
                        date_added TEXT NOT NULL,
                        last_played TEXT,
                        total_playtime REAL NOT NULL DEFAULT 0
                    );

                    CREATE INDEX games_name_index ON games(name COLLATE NOCASE);
                    CREATE INDEX games_category_index ON games(category);

                    CREATE TABLE launch_profiles (
                        id TEXT PRIMARY KEY,
                        game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                        name TEXT NOT NULL,
                        executable_override TEXT,
                        arguments_json TEXT NOT NULL DEFAULT '[]',
                        working_directory TEXT,
                        environment_json TEXT NOT NULL DEFAULT '{}',
                        notes TEXT NOT NULL DEFAULT '',
                        created_at TEXT NOT NULL,
                        UNIQUE (game_id, name)
                    );

                    CREATE TABLE game_sessions (
                        id TEXT PRIMARY KEY,
                        game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                        profile_id TEXT REFERENCES launch_profiles(id) ON DELETE SET NULL,
                        process_id INTEGER,
                        started_at TEXT NOT NULL,
                        ended_at TEXT,
                        duration REAL,
                        exit_code INTEGER,
                        status TEXT NOT NULL
                    );

                    CREATE INDEX sessions_game_started_index
                        ON game_sessions(game_id, started_at DESC);

                    PRAGMA user_version = 1;
                    COMMIT;
                    """
                )
                version = 1
            if version < 2:
                connection.executescript(
                    """
                    BEGIN IMMEDIATE;
                    ALTER TABLE games ADD COLUMN steam_app_id TEXT;
                    CREATE UNIQUE INDEX games_steam_app_id_index
                        ON games(steam_app_id) WHERE steam_app_id IS NOT NULL;
                    PRAGMA user_version = 2;
                    COMMIT;
                    """
                )
                version = 2
            if version < 3:
                connection.executescript(
                    """
                    BEGIN IMMEDIATE;
                    ALTER TABLE games ADD COLUMN epic_app_name TEXT;
                    CREATE UNIQUE INDEX games_epic_app_name_index
                        ON games(epic_app_name) WHERE epic_app_name IS NOT NULL;
                    PRAGMA user_version = 3;
                    COMMIT;
                    """
                )
                version = 3
            if version < 4:
                connection.executescript(
                    """
                    BEGIN IMMEDIATE;
                    CREATE TABLE session_events (
                        id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
                        game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                        kind TEXT NOT NULL,
                        occurred_at TEXT NOT NULL,
                        process_id INTEGER,
                        exit_code INTEGER,
                        note TEXT NOT NULL DEFAULT ''
                    );

                    CREATE INDEX session_events_session_index
                        ON session_events(session_id, occurred_at);
                    CREATE INDEX session_events_game_index
                        ON session_events(game_id, occurred_at DESC);

                    CREATE TABLE qa_markers (
                        id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
                        game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                        occurred_at TEXT NOT NULL,
                        note TEXT NOT NULL DEFAULT ''
                    );

                    CREATE INDEX qa_markers_session_index
                        ON qa_markers(session_id, occurred_at);

                    CREATE TABLE environment_snapshots (
                        id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
                        game_id TEXT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                        captured_at TEXT NOT NULL,
                        snapshot_json TEXT NOT NULL
                    );

                    CREATE UNIQUE INDEX environment_snapshots_session_index
                        ON environment_snapshots(session_id);

                    PRAGMA user_version = 4;
                    COMMIT;
                    """
                )
