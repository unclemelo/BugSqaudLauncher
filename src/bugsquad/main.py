"""Application startup for BugSquadLauncher."""

from __future__ import annotations

import sys

from loguru import logger
from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from bugsquad._build_version import APP_VERSION
from bugsquad.core.application import ApplicationController
from bugsquad.core.paths import (
    get_app_icon_path,
    get_font_path,
    get_log_path,
    get_qml_path,
)


def main() -> int:
    """Start the Qt application and return its exit code."""
    logger.remove()
    log_path = get_log_path()
    # PyInstaller's windowed build has no console streams. Log to stderr when
    # running from a terminal, and always keep the per-user file log below.
    if sys.stderr is not None:
        logger.add(sys.stderr, level="INFO")
    logger.add(log_path, rotation="5 MB", retention=3, level="DEBUG", encoding="utf-8")
    logger.info("Starting BugSquadLauncher")

    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    app.setApplicationName("BugSquadLauncher")
    app.setOrganizationName("BugSquad")
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(QIcon(str(get_app_icon_path())))

    for font_file in ("IBMPlexSans[wdth,wght].ttf", "IBMPlexMono-Regular.ttf"):
        font_id = QFontDatabase.addApplicationFont(str(get_font_path(font_file)))
        if font_id < 0:
            logger.warning("Could not load bundled font: {}", font_file)
    app.setFont(QFont("IBM Plex Sans"))

    engine = QQmlApplicationEngine()
    controller = ApplicationController(app)
    engine.rootContext().setContextProperty("appController", controller)
    engine.rootContext().setContextProperty("gameLibrary", controller.game_library)
    engine.rootContext().setContextProperty(
        "hardwareMonitor", controller.hardware_monitor
    )
    engine.rootContext().setContextProperty("fpsHeatmap", controller.fps_heatmap)
    engine.rootContext().setContextProperty("diagnosticsModel", controller.diagnostics)
    engine.rootContext().setContextProperty("bugReports", controller.bug_reports)
    engine.rootContext().setContextProperty(
        "sessionTimeline", controller.session_timeline
    )
    app.aboutToQuit.connect(controller.shutdown)
    qml_file = get_qml_path()
    engine.addImportPath(str(qml_file.parent))
    engine.load(QUrl.fromLocalFile(str(qml_file)))
    if not engine.rootObjects():
        logger.error("Failed to load QML entry point: {}", qml_file)
        return 1

    app.aboutToQuit.connect(lambda: logger.info("BugSquadLauncher closed cleanly"))
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
