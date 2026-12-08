import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import BugSquad 1.0

Item {
    property var samples: hardwareMonitor.history

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10
        Canvas {
            id: chart
            Layout.fillWidth: true
            Layout.fillHeight: true
            antialiasing: true

            function drawSeries(key, color) {
                if (samples.length < 2)
                    return
                const context = getContext("2d")
                context.beginPath()
                context.strokeStyle = color
                context.lineWidth = 2
                let started = false
                for (let index = 0; index < samples.length; index++) {
                    const value = samples[index][key]
                    if (value < 0 || value === undefined) {
                        started = false
                        continue
                    }
                    const x = index * width / (samples.length - 1)
                    const y = height - Math.max(0, Math.min(100, value)) * height / 100
                    if (!started) {
                        context.moveTo(x, y)
                        started = true
                    } else {
                        context.lineTo(x, y)
                    }
                }
                context.stroke()
            }

            onPaint: {
                const context = getContext("2d")
                context.clearRect(0, 0, width, height)
                context.strokeStyle = Theme.border
                context.lineWidth = 1
                for (let line = 1; line <= 3; line++) {
                    const y = line * height / 4
                    context.beginPath()
                    context.moveTo(0, y)
                    context.lineTo(width, y)
                    context.stroke()
                }
                drawSeries("cpu", Theme.accent)
                drawSeries("memory", Theme.info)
                drawSeries("gpu", Theme.gpu)
            }
            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 14
            Label { text: "CPU"; color: Theme.accent; font.pixelSize: 13 }
            Label { text: "Memory"; color: Theme.info; font.pixelSize: 13 }
            Label { text: "GPU"; color: Theme.gpu; font.pixelSize: 13 }
            Item { Layout.fillWidth: true }
            Label { text: "Last 90 seconds"; color: Theme.muted; font.pixelSize: 9 }
        }
    }

    Connections {
        target: hardwareMonitor
        function onMetrics_changed() { chart.requestPaint() }
    }
}
