import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import BugSquad 1.0

Rectangle {
    id: card
    required property string gameId
    required property string name
    required property string executablePath
    required property string steamAppId
    required property string epicAppName
    required property string platform
    required property string installDirectory
    required property string artworkPath
    required property string category
    required property bool favorite
    required property bool executableExists
    required property bool running
    required property int processId
    required property string processName
    required property var cpuPercent
    required property var memoryBytes
    required property real totalPlaytime
    required property var profiles

    signal launchRequested(string gameId, string profileId)
    signal editRequested(var game)
    signal removeRequested(string gameId)
    signal favoriteRequested(string gameId)
    signal profileRequested(string gameId)

    radius: 13
    color: Theme.surface
    border.color: running ? Theme.accent : Theme.border
    implicitWidth: 214
    implicitHeight: card.width * 1.5 + 120
    clip: true

    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: card.width * 1.5
            color: Theme.raised
            clip: true
            Image {
                id: artworkImage
                anchors.fill: parent
                source: card.artworkPath === "" ? "" : (Qt.platform.os === "windows" ? "file:///" + card.artworkPath.replace(/\\/g, "/") : "file://" + card.artworkPath)
                visible: status === Image.Ready
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
            }
            Canvas {
                id: coverCornerMask
                anchors.fill: parent
                z: 1
                antialiasing: true
                onPaint: {
                    const context = getContext("2d")
                    const radius = 13
                    context.fillStyle = Theme.surface

                    context.beginPath()
                    context.moveTo(0, 0)
                    context.lineTo(radius, 0)
                    context.arcTo(0, 0, 0, radius, radius)
                    context.lineTo(0, 0)
                    context.closePath()
                    context.fill()

                    context.beginPath()
                    context.moveTo(width, 0)
                    context.lineTo(width - radius, 0)
                    context.arcTo(width, 0, width, radius, radius)
                    context.lineTo(width, 0)
                    context.closePath()
                    context.fill()
                }
            }
            Image {
                anchors.centerIn: parent
                source: appController.icon_source("fa6s.gamepad", Theme.accent.toString())
                width: 38
                height: 38
                visible: artworkImage.status !== Image.Ready
                z: 2
            }
            Rectangle {
                anchors.left: parent.left
                anchors.bottom: parent.bottom
                anchors.margins: 10
                radius: 8
                color: card.running ? Theme.accentDark : Theme.background
                opacity: 0.94
                z: 3
                implicitWidth: stateLabel.implicitWidth + 16
                implicitHeight: 25
                Label {
                    id: stateLabel
                    anchors.centerIn: parent
                    text: card.running ? "RUNNING" : (card.executableExists ? "READY" : "MISSING FILE")
                    color: card.running ? Theme.accent : (card.executableExists ? Theme.muted : Theme.warning)
                    font.pixelSize: 9
                    font.bold: true
                    font.letterSpacing: 0.6
                }
            }
            ToolButton {
                z: 3
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 6
                implicitWidth: 30
                implicitHeight: 30
                padding: 4
                onClicked: card.favoriteRequested(card.gameId)
                background: Rectangle { color: Theme.background; radius: 4 }
                contentItem: Image {
                    source: appController.icon_source("fa6s.star", card.favorite ? Theme.accent.toString() : Theme.muted.toString())
                    width: 16
                    height: 16
                    sourceSize: Qt.size(16, 16)
                    fillMode: Image.PreserveAspectFit
                }
            }
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.margins: 10
            spacing: 4
            RowLayout {
                Layout.fillWidth: true
                Label { text: card.name; color: Theme.text; font.pixelSize: 13; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
            }
            Label {
                Layout.fillWidth: true
                text: card.running
                    ? (card.processName + " · PID " + card.processId + (card.memoryBytes !== null ? " · " + Math.round(card.memoryBytes / 1048576) + " MB" : ""))
                    : (card.platform === "Steam"
                        ? "Steam · App ID " + card.steamAppId
                        : card.platform === "Epic Games"
                            ? "Epic Games · Installed"
                            : card.category + " · " + card.executablePath)
                color: card.running ? Theme.accent : Theme.muted
                font.pixelSize: 8
                elide: Text.ElideMiddle
            }
            Item { Layout.fillHeight: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: 7
                ComboBox {
                    id: profilePicker
                    Layout.fillWidth: true
                    Layout.preferredHeight: 32
                    textRole: "name"
                    valueRole: "id"
                    model: [{ "id": "", "name": "Default launch" }].concat(card.profiles)
                    enabled: card.platform === ""
                    background: Rectangle { radius: 7; color: Theme.background; border.color: Theme.border }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    contentItem: Text {
                        leftPadding: 9
                        text: profilePicker.displayText
                        color: Theme.text
                        font.pixelSize: 10
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                    }
                }
                Button {
                    text: card.running ? "Running" : "Launch"
                    enabled: card.executableExists && !card.running
                    implicitHeight: 32
                    onClicked: card.launchRequested(card.gameId, profilePicker.currentValue)
                    background: Rectangle { radius: 7; color: enabled ? Theme.accent : Theme.raised }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    contentItem: Text { text: parent.text; color: parent.enabled ? Theme.accentText : Theme.muted; font.pixelSize: 10; font.bold: true; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; leftPadding: 12; rightPadding: 12 }
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Label { text: "⌁ " + Math.floor(card.totalPlaytime / 60) + " min"; color: Theme.muted; font.pixelSize: 9; Layout.fillWidth: true; elide: Text.ElideRight }
                ToolButton {
                    ToolTip.text: "Launch profiles"
                    enabled: card.platform === ""
                    onClicked: card.profileRequested(card.gameId)
                    implicitWidth: 34; implicitHeight: 30
                    padding: 6
                    background: Rectangle { radius: 4; color: parent.down ? Theme.border : (parent.hovered ? Theme.raised : "transparent") }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    contentItem: Image { source: appController.icon_source("fa6s.gear", Theme.muted.toString()); width: 18; height: 18; sourceSize: Qt.size(18, 18); fillMode: Image.PreserveAspectFit }
                }
                ToolButton {
                    ToolTip.text: "Edit game"
                    onClicked: card.editRequested({"gameId": card.gameId, "name": card.name, "executablePath": card.executablePath, "category": card.category, "artworkPath": card.artworkPath})
                    implicitWidth: 34; implicitHeight: 30
                    padding: 6
                    background: Rectangle { radius: 4; color: parent.down ? Theme.border : (parent.hovered ? Theme.raised : "transparent") }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    contentItem: Image { source: appController.icon_source("fa6s.pen-to-square", Theme.muted.toString()); width: 18; height: 18; sourceSize: Qt.size(18, 18); fillMode: Image.PreserveAspectFit }
                }
                ToolButton {
                    ToolTip.text: "Remove from library"
                    onClicked: card.removeRequested(card.gameId)
                    implicitWidth: 34; implicitHeight: 30
                    padding: 6
                    background: Rectangle { radius: 4; color: parent.down ? Theme.border : (parent.hovered ? Theme.raised : "transparent") }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                    contentItem: Image { source: appController.icon_source("fa6s.trash-can", Theme.muted.toString()); width: 18; height: 18; sourceSize: Qt.size(18, 18); fillMode: Image.PreserveAspectFit }
                }
            }
        }
    }
}
