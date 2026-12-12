"""Typed records shared by the game library and runner."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Game:
    id: str
    name: str
    executable_path: str
    install_directory: str | None
    artwork_path: str | None
    description: str
    category: str | None
    favorite: bool
    date_added: str
    last_played: str | None
    total_playtime: float
    steam_app_id: str | None = None
    epic_app_name: str | None = None


@dataclass(frozen=True, slots=True)
class LaunchProfile:
    id: str
    game_id: str
    name: str
    executable_override: str | None
    arguments: tuple[str, ...]
    working_directory: str | None
    environment_variables: dict[str, str]
    notes: str
    created_at: str


@dataclass(frozen=True, slots=True)
class GameSession:
    id: str
    game_id: str
    profile_id: str | None
    process_id: int | None
    started_at: str
    ended_at: str | None
    duration: float | None
    exit_code: int | None
    status: str


@dataclass(frozen=True, slots=True)
class SessionEvent:
    """One timestamped entry on a game session timeline."""

    id: str
    session_id: str
    game_id: str
    kind: str
    occurred_at: str
    process_id: int | None
    exit_code: int | None
    note: str


@dataclass(frozen=True, slots=True)
class QAMarker:
    """A user-placed QA marker anchored to a game session."""

    id: str
    session_id: str
    game_id: str
    occurred_at: str
    note: str


@dataclass(frozen=True, slots=True)
class ProcessInfo:
    process_id: int
    process_name: str
    executable_path: str | None
    started_at: str
    cpu_percent: float | None
    memory_bytes: int | None
    status: str


@dataclass(frozen=True, slots=True)
class RunningGame:
    session_id: str
    game_id: str
    game_name: str
    started_at: str
    processes: tuple[ProcessInfo, ...]
