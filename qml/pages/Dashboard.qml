import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
import BugSquad 1.0

Item {
    id: root
    property var recentGame: gameLibrary.recent_game

    function recentPlayedText() {
        if (!recentGame.hasBeenPlayed)
            return "Not played yet"
        const playedAt = new Date(recentGame.lastPlayed)
        return isNaN(playedAt.getTime()) ? "Recently played" : "Last played " + playedAt.toLocaleDateString()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 34
        anchors.topMargin: 8
        spacing: 22
        RowLayout {
            Layout.fillWidth: true
            spacing: 14
            Repeater {
                model: [
                    { title: "Games in library", value: "0", note: "Add your first game", icon: "fa6s.gamepad" },
                    { title: "Testing sessions", value: "0", note: "No active sessions", icon: "fa6s.clock" },
                    { title: "Open bug reports", value: "0", note: "Nothing needs review", icon: "fa6s.bug" }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.preferredHeight: 132
                    radius: 13
                    color: Theme.surface
                    border.color: Theme.border
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 18
                        spacing: 8
                        RowLayout {
                            Layout.fillWidth: true
                            Label { text: modelData.title; color: Theme.muted; font.pixelSize: 12; Layout.fillWidth: true }
                            Image { source: appController.icon_source(modelData.icon, Theme.accent.toString()); width: 17; height: 17 }
                        }
                        Label { text: modelData.title === "Games in library" ? gameLibrary.total_count : modelData.value; color: Theme.text; font.pixelSize: 27; font.bold: true }
                        Label { text: modelData.note; color: Theme.muted; font.pixelSize: 10 }
                    }
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14
            Rectangle {
                Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 2
                radius: 13; color: Theme.surface; border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 20; spacing: 12
                    RowLayout {
                        Layout.fillWidth: true
                        ColumnLayout {
                            spacing: 3
                            Label { text: "System performance"; color: Theme.text; font.pixelSize: 14; font.bold: true }
                            Label { text: "Whole-system utilization · live 1-second samples"; color: Theme.muted; font.pixelSize: 11 }
                        }
                        Item { Layout.fillWidth: true }
                        Label { text: "SYSTEM LOAD"; color: Theme.muted; font.pixelSize: 9; font.letterSpacing: 1 }
                    }
                    Rectangle {
                        Layout.fillWidth: true; Layout.fillHeight: true; radius: 9; color: Theme.background
                        ColumnLayout {
                            anchors.fill: parent
                            PerformanceHistory { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 190; Layout.minimumHeight: 150 }
                            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }
                            FpsHeatmap {
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                Layout.preferredHeight: 210
                                Layout.minimumHeight: 150
                            }
                        }
                    }
                }
            }
            Rectangle {
                Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1
                radius: 13; color: Theme.surface; border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 20; spacing: 12
                    Label { text: "Recently played"; color: Theme.text; font.pixelSize: 14; font.bold: true }
                    Label {
                        text: recentGame.name ? (recentGame.hasBeenPlayed ? "Pick up where you left off." : "Your newest library game is ready.") : "Your library is ready for a game."
                        color: Theme.muted
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Layout.topMargin: 4
                        spacing: 14
                        visible: Boolean(recentGame.name)
                        Rectangle {
                            Layout.preferredWidth: 112
                            Layout.preferredHeight: 168
                            Layout.alignment: Qt.AlignTop
                            radius: 5
                            color: Theme.background
                            border.color: Theme.border
                            clip: true
                            Image {
                                anchors.fill: parent
                                source: !recentGame.artworkPath
                                    ? appController.icon_source("fa6s.gamepad", Theme.accent.toString())
                                    : (Qt.platform.os === "windows"
                                        ? "file:///" + recentGame.artworkPath.replace(/\\/g, "/")
                                        : "file://" + recentGame.artworkPath)
                                fillMode: !recentGame.artworkPath ? Image.PreserveAspectFit : Image.PreserveAspectCrop
                                sourceSize: Qt.size(224, 336)
                                asynchronous: true
                                anchors.margins: !recentGame.artworkPath ? 28 : 0
                            }
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            spacing: 7
                            Label {
                                text: recentGame.name || ""
                                color: Theme.text
                                font.pixelSize: 15
                                font.bold: true
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }
                            Label { text: recentGame.category || "Uncategorized"; color: Theme.info; font.pixelSize: 10 }
                            Label { text: root.recentPlayedText(); color: Theme.muted; font.pixelSize: 9; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                            Label {
                                text: Math.floor((recentGame.totalPlaytime || 0) / 60) + " min played"
                                color: Theme.muted
                                font.pixelSize: 9
                                visible: recentGame.hasBeenPlayed
                            }
                            Item { Layout.fillHeight: true }
                            Label {
                                text: recentGame.running ? "Already running" : recentGame.executableExists ? "Ready to launch" : "Executable not found"
                                color: recentGame.executableExists ? Theme.accent : Theme.danger
                                font.pixelSize: 9
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }
                        }
                    }
                    Rectangle {
                        visible: !recentGame.name
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        color: Theme.background
                        border.color: Theme.border
                        radius: 5
                        ColumnLayout {
                            anchors.centerIn: parent
                            spacing: 8
                            Image { source: appController.icon_source("fa6s.gamepad", Theme.muted.toString()); width: 34; height: 34; Layout.alignment: Qt.AlignHCenter }
                            Label { text: "No games in your library yet."; color: Theme.muted; font.pixelSize: 10; Layout.alignment: Qt.AlignHCenter }
                        }
                    }
                    Item { Layout.fillHeight: true }
                    Button {
                        text: recentGame.name ? (recentGame.running ? "Game is running" : recentGame.executableExists ? "Launch again  →" : "Manage game  →") : "Open game library  →"
                        enabled: !recentGame.name || !recentGame.running
                        Layout.fillWidth: true
                        implicitHeight: 40
                        onClicked: recentGame.name && recentGame.executableExists
                            ? gameLibrary.launch_game(recentGame.gameId, "")
                            : pageRequest("Game Library")
                        background: Rectangle { radius: 5; color: Theme.accent }
                        HoverHandler { cursorShape: Qt.PointingHandCursor }
                        contentItem: Text { text: parent.text; color: Theme.accentText; font.pixelSize: 11; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                    }
                }
            }
        }
    }
    signal pageRequest(string page)
}
