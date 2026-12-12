"""Coordinate game launches, duplicate prevention, and session monitoring."""

from __future__ import annotations

import threading
from pathlib import Path
from subprocess import TimeoutExpired

from loguru import logger
from PySide6.QtCore import QObject, Signal

from bugsquad.backend.diagnostics.environment import capture_environment
from bugsquad.backend.games.epic import launch_epic_game
from bugsquad.backend.games.game_launcher import (
    GameLauncher,
    GameLaunchError,
    InvalidLaunchConfigurationError,
)
from bugsquad.backend.games.models import Game, GameSession, RunningGame
from bugsquad.backend.games.process_manager import ProcessManager
from bugsquad.backend.games.steam import launch_steam_game
from bugsquad.database.game_repository import GameRepository


class GameManager(QObject):
    """Launch registered games and expose process/session change signals."""

    game_launched = Signal(object)
    process_updated = Signal(object)
    session_finished = Signal(object)
    launch_failed = Signal(str, str)

    def __init__(
        self,
        repository: GameRepository,
        launcher: GameLauncher | None = None,
        process_manager: ProcessManager | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.repository = repository
        self.launcher = launcher or GameLauncher()
        self.process_manager = process_manager or ProcessManager(repository)
        self.process_manager.process_updated.connect(self.process_updated)
        self.process_manager.session_finished.connect(self.session_finished)
        self._launch_lock = threading.Lock()

    def launch_game(self, game_id: str, profile_id: str | None = None) -> GameSession:
        """Start one game session, raising a readable error if launch fails."""
        with self._launch_lock:
            game = self.repository.get_game(game_id)
            if game is None:
                raise GameLaunchError(f"Game not found: {game_id}")
            if self.process_manager.has_game(game_id):
                raise GameLaunchError(f"{game.name} is already running")

            profile = None
            if profile_id:
                profile = self.repository.get_profile(profile_id)
                if profile is None or profile.game_id != game_id:
                    raise InvalidLaunchConfigurationError(
                        "The selected launch profile does not belong to this game"
                    )

            if game.steam_app_id or game.epic_app_name:
                if profile is not None:
                    platform = "Epic Games" if game.epic_app_name else "Steam"
                    raise InvalidLaunchConfigurationError(
                        f"Launch profiles are not supported for {platform} games yet"
                    )
                process = (
                    launch_steam_game(game.steam_app_id) if game.steam_app_id else None
                )
                if game.epic_app_name:
                    if not game.install_directory:
                        raise GameLaunchError(
                            "The Epic game is missing its install directory"
                        )
                    launch_epic_game(game.install_directory)
                try:
                    session = self.repository.start_session(game.id, None, None)
                    self._save_environment_snapshot(session, game)
                    self.process_manager.add_session(
                        game, session, process, external_launcher=True
                    )
                except Exception:
                    if process is not None:
                        try:
                            process.terminate()
                        except OSError:
                            pass
                    raise
                self.game_launched.emit(session)
                return session

            executable = (
                profile.executable_override
                if profile and profile.executable_override
                else game.executable_path
            )
            executable_directory = str(Path(executable).expanduser().parent)
            configured_directory = profile.working_directory if profile else None
            if configured_directory:
                working_directory = configured_directory
            elif game.install_directory and Path(game.install_directory).is_dir():
                working_directory = game.install_directory
            else:
                working_directory = executable_directory

            process = self.launcher.launch(
                executable,
                profile.arguments if profile else (),
                working_directory=working_directory,
                environment_variables=profile.environment_variables
                if profile
                else None,
            )
            try:
                session = self.repository.start_session(
                    game.id, profile_id, process.pid
                )
                self._save_environment_snapshot(session, game)
                self.process_manager.add_session(game, session, process)
            except Exception:
                try:
                    process.terminate()
                    process.wait(timeout=2)
                except (OSError, TimeoutExpired):
                    try:
                        process.kill()
                    except OSError:
                        pass
                raise

        self.game_launched.emit(session)
        return session

    def running_games(self) -> list[RunningGame]:
        """Return the current process snapshots."""
        return self.process_manager.running_games()

    def _save_environment_snapshot(self, session: GameSession, game: Game) -> None:
        """Record one environment snapshot for a new session, never raising."""
        try:
            self.repository.save_environment_snapshot(
                session.id, capture_environment(game.executable_path)
            )
        except (OSError, ValueError, AttributeError):  # pragma: no cover
            logger.warning("Could not capture the environment snapshot", exc_info=True)

    def close(self) -> None:
        """Close tracked sessions and stop the polling thread on shutdown."""
        self.process_manager.finish_all_pending()
        self.process_manager.stop()

    def launch_game_safely(self, game_id: str, profile_id: str | None = None) -> str:
        """Qt-friendly launch wrapper that reports failures through a signal."""
        try:
            return self.launch_game(game_id, profile_id).id
        except (GameLaunchError, OSError, ValueError) as error:
            self.launch_failed.emit(game_id, str(error))
            return ""
