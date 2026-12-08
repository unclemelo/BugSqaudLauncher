import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import BugSquad 1.0

Item {
    id: root
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 26
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 3
                Label { text: "Diagnostics"; color: Theme.text; font.pixelSize: 18; font.bold: true }
                Label {
                    text: diagnosticsModel.files.length === 0
                        ? "Select game log files to begin live monitoring"
                        : diagnosticsModel.files.length + " game log file(s) · newest entries first · live"
                    color: Theme.muted
                    font.pixelSize: 10
                }
            }
            Item { Layout.fillWidth: true }
            TextField {
                id: searchField
                Layout.preferredWidth: Math.min(220, Math.max(135, root.width * 0.18))
                placeholderText: "Search logs"
                onTextChanged: diagnosticsModel.set_search(text)
                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }
                HoverHandler { cursorShape: Qt.IBeamCursor }
            }
            ComboBox {
                id: levelFilter
                model: ["All levels", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "LOG"]
                onCurrentTextChanged: diagnosticsModel.set_level(currentText)
                implicitHeight:32
                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                    border.color: Theme.border
                    border.width:1
                }

                contentItem: Text {
                    leftPadding: 10
                    rightPadding: 25
                    text: levelFilter.displayText
                    color: Theme.text
                    font.pixelSize: 13
                    verticalAlignment: Text.AlignVCenter
                    elide: Text.ElideRight
                }

                delegate: ItemDelegate {
                    width: levelFilter.width
                    contentItem: Text {
                        text: modelData
                        color: Theme.text
                        font.pixelSize: 13
                        verticalAlignment: Text.AlignVCenter
                    }
                    highlighted: levelFilter.highlightedIndex === index
                }
            }
            Button { 
                text: "Select game logs…"
                onClicked: logPicker.open()
                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }
            }
            Button { 
                text: "Clear"
                enabled: diagnosticsModel.files.length > 0
                onClicked: diagnosticsModel.clear_log_files()
                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.surface
            border.color: Theme.border
            radius: 6

            ColumnLayout {
                anchors.fill: parent
                spacing: 0
                Rectangle {
                    Layout.fillWidth: true
                    height: 30
                    color: Theme.raised
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        Label { text: "TIME"; color: Theme.muted; font.pixelSize: 16; Layout.preferredWidth: 178 }
                        Label { text: "LEVEL"; color: Theme.muted; font.pixelSize: 16; Layout.preferredWidth: 82 }
                        Label { text: "GAME LOG / ENTRY"; color: Theme.muted; font.pixelSize: 16; Layout.fillWidth: true }
                    }
                }
                ListView {
                    id: logList
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    model: diagnosticsModel
                    delegate: Rectangle {
                        required property int index
                        required property string timestamp
                        required property string level
                        required property string source
                        required property string message
                        width: logList.width
                        height: Math.max(42, logText.implicitHeight + 16)
                        color: Theme.surface
                        Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border; opacity: 0.55 }
                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            spacing: 10
                            Label { text: timestamp; color: Theme.muted; font.family: Theme.monoFontFamily; font.pixelSize: 10; Layout.preferredWidth: 178; elide: Text.ElideRight }
                            Label {
                                text: level
                                color: level === "ERROR" || level === "CRITICAL" ? Theme.danger : level === "WARNING" ? Theme.gpu : level === "DEBUG" ? Theme.info : level === "LOG" ? Theme.muted : Theme.accent
                                font.pixelSize: 16
                                font.bold: true
                                Layout.preferredWidth: 82
                            }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Label { text: source; color: Theme.muted; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }
                                Label { id: logText; text: message; color: Theme.text; font.pixelSize: 16; wrapMode: Text.Wrap; Layout.fillWidth: true }
                            }
                        }
                    }
                    ScrollBar.vertical: ScrollBar { }
                    Label {
                        anchors.centerIn: parent
                        visible: logList.count === 0
                        text: diagnosticsModel.files.length === 0 ? "Select one or more game log files to monitor." : searchField.text.length || levelFilter.currentText !== "All levels" ? "No log entries match these filters." : "No entries found in the selected files yet."
                        color: Theme.muted
                        font.pixelSize: 11
                    }
                }
            }
        }
    }

    Timer {
        interval: 1200
        repeat: true
        running: root.visible
        onTriggered: diagnosticsModel.refresh()
    }

    FileDialog {
        id: logPicker
        title: "Select game log files"
        fileMode: FileDialog.OpenFiles
        nameFilters: ["Log files (*.log *.txt *.out *.err)", "All files (*)"]
        onAccepted: diagnosticsModel.add_log_files(selectedFiles.map(file => String(file)))
    }
}
