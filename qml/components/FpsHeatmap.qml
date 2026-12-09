import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import BugSquad 1.0

Item {
    id: root
    implicitHeight: 184

    ColumnLayout {
        anchors.fill: parent
        spacing: 7

        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 2
                Label { text: "FPS heatmap"; color: Theme.text; font.pixelSize: 13; font.bold: true }
                Label {
                    text: fpsHeatmap.has_data ? fpsHeatmap.status : "Frame-time distribution from a PresentMon capture"
                    color: Theme.muted
                    font.pixelSize: 9
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
            }
            Item { Layout.fillWidth: true }
            RowLayout {
                visible: fpsHeatmap.has_data
                spacing: 12
                ColumnLayout {
                    spacing: 0
                    Label { text: fpsHeatmap.average_fps.toFixed(1); color: Theme.text; font.pixelSize: 16; font.bold: true }
                    Label { text: "AVG FPS"; color: Theme.muted; font.pixelSize: 13 }
                }
                ColumnLayout {
                    spacing: 0
                    Label { text: fpsHeatmap.one_percent_low.toFixed(1); color: Theme.text; font.pixelSize: 16; font.bold: true }
                    Label { text: "1% LOW"; color: Theme.muted; font.pixelSize: 13 }
                }
            }
            Button {
                id: loadButton
                text: fpsHeatmap.has_data ? "Replace CSV…" : "Load CSV…"
                implicitHeight: 32
                background: Rectangle {
                    color: loadButton.down ? Theme.accentDark : Theme.raised
                    border.color: Theme.border
                    radius: 4
                }
                contentItem: Text {
                    text: loadButton.text
                    color: Theme.text
                    font.family: Theme.fontFamily
                    font.pixelSize: 10
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    leftPadding: 10
                    rightPadding: 10
                }
                onClicked: capturePicker.open()
                ToolTip.visible: hovered
                ToolTip.text: "Load a PresentMon frame capture"
            }
        }

        Rectangle {
            visible: !fpsHeatmap.has_data
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.background
            border.color: Theme.border
            radius: 3
            Label {
                anchors.centerIn: parent
                width: parent.width - 32
                wrapMode: Text.WordWrap
                horizontalAlignment: Text.AlignHCenter
                text: fpsHeatmap.status
                color: Theme.muted
                font.pixelSize: 10
            }
        }

        RowLayout {
            visible: fpsHeatmap.has_data
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 10
            ColumnLayout {
                Layout.preferredWidth: 78
                Layout.fillHeight: true
                spacing: 3
                Repeater {
                    model: fpsHeatmap.heat
                    delegate: Label {
                        required property var modelData
                        Layout.fillHeight: true
                        verticalAlignment: Text.AlignVCenter
                        text: modelData.label
                        color: modelData.color
                        font.pixelSize: 8
                        font.family: Theme.monoFontFamily
                    }
                }
            }
            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Rectangle { anchors.fill: parent; color: Theme.background; border.color: Theme.border; radius: 3 }
                Canvas {
                    id: heatCanvas
                    anchors.fill: parent
                    anchors.margins: 1
                    antialiasing: false
                    onPaint: {
                        const context = getContext("2d")
                        context.clearRect(0, 0, width, height)
                        const rows = fpsHeatmap.heat
                        if (!rows.length)
                            return
                        const columns = rows[0].cells.length
                        const cellWidth = width / columns
                        const cellHeight = height / rows.length
                        for (let row = 0; row < rows.length; row++) {
                            for (let column = 0; column < columns; column++) {
                                const density = rows[row].cells[column]
                                if (density <= 0)
                                    continue
                                context.globalAlpha = 0.2 + density * 0.8
                                context.fillStyle = rows[row].color
                                context.fillRect(
                                    column * cellWidth + 1,
                                    row * cellHeight + 1,
                                    Math.max(1, cellWidth - 2),
                                    Math.max(1, cellHeight - 2)
                                )
                                context.globalAlpha = 1
                            }
                        }
                    }
                    Connections {
                        target: fpsHeatmap
                        function onChanged() { heatCanvas.requestPaint() }
                    }
                }
            }
        }

        RowLayout {
            visible: fpsHeatmap.has_data
            Layout.fillWidth: true
            Label { text: fpsHeatmap.duration_seconds > 60 ? "60s ago" : "capture start"; color: Theme.muted; font.pixelSize: 8 }
            Item { Layout.fillWidth: true }
            Label { text: Math.min(60, fpsHeatmap.duration_seconds).toFixed(0) + "s window"; color: Theme.muted; font.pixelSize: 8 }
            Item { Layout.fillWidth: true }
            Label { text: "capture end"; color: Theme.muted; font.pixelSize: 8 }
        }
    }

    FileDialog {
        id: capturePicker
        title: "Load PresentMon frame capture"
        fileMode: FileDialog.OpenFile
        nameFilters: ["CSV files (*.csv)", "All files (*)"]
        onAccepted: fpsHeatmap.load_csv(String(selectedFile))
    }
}
