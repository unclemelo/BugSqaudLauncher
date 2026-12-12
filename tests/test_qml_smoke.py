"""Headless integration check for the QML entry point and bundled resources."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def test_qml_entrypoint_loads_with_required_resources() -> None:
    project_root = Path(__file__).resolve().parents[1]
    source_root = project_root / "src"
    environment = os.environ.copy()
    environment["QT_QPA_PLATFORM"] = "offscreen"
    environment["PYTHONPATH"] = os.pathsep.join(
        filter(None, (str(source_root), environment.get("PYTHONPATH")))
    )
    code = """
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from bugsquad.core.application import ApplicationController
from bugsquad.core.paths import get_app_icon_path, get_font_path, get_qml_path

QQuickStyle.setStyle("Basic")
app = QGuiApplication([])
icon = get_app_icon_path()
qml = get_qml_path()
fonts = [get_font_path(name) for name in (
    "IBMPlexSans[wdth,wght].ttf", "IBMPlexMono-Regular.ttf"
)]
assert icon.is_file(), icon
assert qml.is_file(), qml
assert all(font.is_file() for font in fonts), fonts
app.setWindowIcon(QIcon(str(icon)))
for font in fonts:
    assert QFontDatabase.addApplicationFont(str(font)) >= 0, font
app.setFont(QFont("IBM Plex Sans"))
controller = ApplicationController(app)
engine = QQmlApplicationEngine()
engine.addImportPath(str(qml.parent))
context = engine.rootContext()
context.setContextProperty("appController", controller)
context.setContextProperty("gameLibrary", controller.game_library)
context.setContextProperty("hardwareMonitor", controller.hardware_monitor)
context.setContextProperty("fpsHeatmap", controller.fps_heatmap)
context.setContextProperty("diagnosticsModel", controller.diagnostics)
context.setContextProperty("bugReports", controller.bug_reports)
context.setContextProperty("sessionTimeline", controller.session_timeline)
engine.load(QUrl.fromLocalFile(str(qml)))
assert engine.rootObjects(), f"Failed to load {qml}"
controller.shutdown()
print("QML entry point and resources loaded")
"""

    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=project_root,
        env=environment,
        capture_output=True,
        check=False,
        text=True,
        timeout=45,
    )
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
    assert "QML entry point and resources loaded" in result.stdout
