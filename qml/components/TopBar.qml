import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import BugSquad 1.0

Rectangle {
    color: "transparent"
    implicitHeight: 56
    property string pageTitle: "Dashboard"
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 24
        anchors.rightMargin: 22
        spacing: 12
        Label { text: "BUGSQUAD"; color: Theme.muted; font.pixelSize: 9; font.letterSpacing: 1.0 }
        Rectangle { width: 1; height: 18; color: Theme.border }
        Label { text: pageTitle; color: Theme.text; font.pixelSize: 14; font.weight: Font.Medium }
        Item { Layout.fillWidth: true }
        RowLayout {
            spacing: 14
            Label { text: "CPU  " + hardwareMonitor.cpu_percent.toFixed(0) + "%"; color: Theme.muted; font.pixelSize: 16; font.family: Theme.monoFontFamily }
            Rectangle { width: 1; height: 14; color: Theme.border }
            Label { text: "RAM  " + hardwareMonitor.memory_percent.toFixed(0) + "%"; color: Theme.muted; font.pixelSize: 16; font.family: Theme.monoFontFamily }
            Rectangle { width: 1; height: 14; color: Theme.border }
            Label { text: "GPU  " + hardwareMonitor.gpu_percent.toFixed(0) + "%"; color: Theme.muted; font.pixelSize: 16; font.family: Theme.monoFontFamily }
        }
        //Rectangle { width: 1; height: 18; color: Theme.border }
        ToolButton {
            id: updateButton
            visible: appController.update_manager.supported
            enabled: !appController.update_manager.busy
            implicitWidth: 32
            implicitHeight: 32
            ToolTip.text: appController.update_manager.status
            ToolTip.visible: hovered
            onClicked: appController.update_manager.check_and_install()
            contentItem: Image {
                source: appController.icon_source("fa6s.download", Theme.muted.toString())
                width: 16
                height: 16
                sourceSize: Qt.size(16, 16)
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    Dialog {
        id: updateNotice
        modal: true
        title: "BugSquadLauncher update"
        standardButtons: Dialog.Ok
        anchors.centerIn: Overlay.overlay
        property string message: ""
        Label {
            text: updateNotice.message
            color: Theme.text
            wrapMode: Text.WordWrap
            width: 360
            padding: 18
        }
    }
    Connections {
        target: appController.update_manager
        function onNotification(message) {
            updateNotice.message = message
            updateNotice.open()
        }
    }
}
