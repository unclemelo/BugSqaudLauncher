"""Small Qt bridge for application-level settings."""

import qtawesome as qta
from loguru import logger
from PySide6.QtCore import (
    Property,
    QBuffer,
    QIODevice,
    QObject,
    QSettings,
    QSize,
    QUrl,
    Slot,
)

from bugsquad.backend.bug_report_model import BugReportModel
from bugsquad.backend.diagnostics_model import DiagnosticsModel
from bugsquad.backend.games.game_manager import GameManager
from bugsquad.backend.games.library_model import GameLibraryModel
from bugsquad.backend.performance.fps_heatmap_model import FpsHeatmapModel
from bugsquad.backend.performance.hardware_controller import HardwareController
from bugsquad.backend.sessions.session_model import SessionTimelineModel
from bugsquad.core.global_hotkey import GlobalHotkey
from bugsquad.core.paths import (
    get_app_icon_path,
    get_database_path,
    get_reports_path,
)
from bugsquad.database.game_repository import GameRepository
from bugsquad.update_manager import UpdateManager


class ApplicationController(QObject):
    """Expose basic persistent settings to QML."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._settings = QSettings()
        self._update_manager = UpdateManager(self)
        self._game_repository = GameRepository(get_database_path())
        orphaned = self._game_repository.close_orphaned_sessions()
        if orphaned:
            logger.info(
                "Closed {} orphaned session record(s) from a previous run",
                orphaned,
            )
        self._game_manager = GameManager(self._game_repository, parent=self)
        self._game_library = GameLibraryModel(
            self._game_repository, self._game_manager, self
        )
        self._hardware_monitor = HardwareController(self)
        self._fps_heatmap = FpsHeatmapModel(self)
        self._diagnostics = DiagnosticsModel(self)
        self._bug_reports = BugReportModel(
            get_reports_path(), self._game_repository, self
        )
        self._session_timeline = SessionTimelineModel(self._game_repository, self)
        self._qa_hotkey = GlobalHotkey(self)
        self._qa_hotkey.pressed.connect(self._qa_hotkey_pressed)
        self._qa_hotkey.registration_failed.connect(self._hotkey_failed)
        self._game_manager.game_launched.connect(
            lambda _session: self._session_timeline.refresh()
        )
        self._game_manager.process_manager.crash_detected.connect(self._crash_detected)
        self._session_timeline.crash_report_requested.connect(
            self._crash_report_requested
        )
        self._apply_qa_hotkey_setting()
        self._icon_cache: dict[tuple[str, str], str] = {}

    @Property(str, constant=True)
    def app_icon_source(self) -> str:
        """Expose the application icon as a local-file URL for QML."""
        return QUrl.fromLocalFile(str(get_app_icon_path())).toString()

    @Property(QObject, constant=True)
    def game_library(self) -> GameLibraryModel:
        """Expose the game library model to the QML context."""
        return self._game_library

    @Property(QObject, constant=True)
    def hardware_monitor(self) -> HardwareController:
        """Expose live hardware metrics to QML."""
        return self._hardware_monitor

    @Property(QObject, constant=True)
    def fps_heatmap(self) -> FpsHeatmapModel:
        """Expose imported frame-presentation samples to QML."""
        return self._fps_heatmap

    @Property(QObject, constant=True)
    def diagnostics(self) -> DiagnosticsModel:
        """Expose the searchable application log model."""
        return self._diagnostics

    @Property(QObject, constant=True)
    def bug_reports(self) -> BugReportModel:
        """Expose persisted bug reports to QML."""
        return self._bug_reports

    @Property(QObject, constant=True)
    def session_timeline(self) -> SessionTimelineModel:
        """Expose recorded sessions and their timelines to QML."""
        return self._session_timeline

    @Slot(str)
    def set_qa_hotkey(self, accelerator: str) -> None:
        """Configure the global QA-marker hotkey and persist the choice."""
        self._settings.setValue("qa/hotkey", accelerator.strip())
        self._settings.sync()
        self._qa_hotkey.set_accelerator(accelerator)

    @Slot(result=str)
    def qa_hotkey(self) -> str:
        """Return the configured QA-marker hotkey accelerator."""
        return str(self._settings.value("qa/hotkey", "Ctrl+Shift+F9"))

    @Slot(object)
    def _crash_detected(self, crash: object) -> None:
        """Refresh the session list and log an automatic crash detection."""
        logger.warning("Crash detected during a tracked game session: {}", crash)
        self._session_timeline.refresh()

    @Slot(str, str)
    def _crash_report_requested(self, session_id: str, game_name: str) -> None:
        """Draft a bug report from a crashed session on user request."""
        report_id = self._bug_reports.create_crash_report(session_id, game_name)
        if report_id:
            logger.info(
                "Created crash report {} from session {}", report_id, session_id
            )

    @Slot()
    def _qa_hotkey_pressed(self) -> None:
        """Record a QA marker against the most recent open session."""
        session = self._game_repository.latest_open_session()
        if session is None:
            logger.debug("QA hotkey pressed but no game session is running")
            return
        marker = self._game_repository.add_qa_marker(session.id, "global hotkey")
        if marker is not None:
            logger.info("QA marker {} recorded for session {}", marker.id, session.id)
            self._session_timeline.refresh()

    @Slot(str)
    def _hotkey_failed(self, message: str) -> None:
        logger.warning("QA hotkey unavailable: {}", message)

    @Property(QObject, constant=True)
    def update_manager(self) -> UpdateManager:
        """Expose the GitHub release updater to the top toolbar."""
        return self._update_manager

    @Slot(str, result=str)
    def setting(self, key: str) -> str:
        """Read a setting as a string, returning an empty string if absent."""
        return str(self._settings.value(key, ""))

    @Slot(str, str)
    def set_setting(self, key: str, value: str) -> None:
        """Persist a string setting."""
        self._settings.setValue(key, value)
        self._settings.sync()

    @Slot(str, str, result=str)
    def icon_source(self, icon_name: str, color: str) -> str:
        """Render and cache a QtAwesome icon as a QML-friendly image URL."""
        cache_key = (icon_name, color)
        if cache_key in self._icon_cache:
            return self._icon_cache[cache_key]

        icon = qta.icon(icon_name, color=color)
        if icon.isNull():
            return ""
        image_data = QBuffer()
        image_data.open(QIODevice.OpenModeFlag.WriteOnly)
        icon.pixmap(QSize(64, 64)).save(image_data, "PNG")
        source = "data:image/png;base64," + image_data.data().toBase64().toStdString()
        self._icon_cache[cache_key] = source
        return source

    @Slot()
    def shutdown(self) -> None:
        """Stop process polling before Qt destroys the application objects."""
        self._qa_hotkey.shutdown()
        self._game_manager.close()
        self._hardware_monitor.shutdown()

    def _apply_qa_hotkey_setting(self) -> None:
        """Register the persisted QA hotkey, falling back to the default."""
        accelerator = str(self._settings.value("qa/hotkey", "Ctrl+Shift+F9"))
        self._qa_hotkey.set_accelerator(accelerator)
