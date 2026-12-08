import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import BugSquad 1.0
import "."

Rectangle {
    id: root
    property string currentPage: "Dashboard"
    signal pageSelected(string page)
    color: Theme.surface
    implicitWidth: 216

    
    ColumnLayout {
        
        anchors.fill: parent
        anchors.margins: 13
        spacing: 5
        RowLayout {
            Layout.fillWidth: true
            Layout.bottomMargin: 13
            Image {
                source: appController.app_icon_source
                width: 34
                height: 34
                sourceSize: Qt.size(34, 34)
                Layout.preferredWidth: 34
                Layout.preferredHeight: 34
                Layout.minimumWidth: 34
                Layout.maximumWidth: 34
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
            ColumnLayout {
                spacing: 1
                Text { text: "BUGSQUAD"; color: Theme.text; font.pixelSize: 16; font.bold: true; font.letterSpacing: 0.7 }
                Text { text: "GAME QA TOOLKIT"; color: Theme.muted; font.pixelSize: 13; font.letterSpacing: 1.0 }
            }
        }
        Label {
            text: "TOOLS"; color: Theme.muted; font.pixelSize: 13; font.letterSpacing: 1.1
            Layout.leftMargin: 9; Layout.topMargin: 5; Layout.bottomMargin: 2
        }
        Repeater {
            
            model: [
                { label: "Dashboard", iconName: "fa6s.house", pixelSize: 16 },
                { label: "Game Library", iconName: "fa6s.gamepad", pixelSize: 16 },
                { label: "Hardware", iconName: "fa6s.microchip", pixelSize: 16 },
                { label: "Diagnostics", iconName: "fa6s.stethoscope", pixelSize: 16 },
                { label: "Bug Reports", iconName: "fa6s.bug", pixelSize: 16 },
                { label: "Sessions", iconName: "fa6s.clock-rotate-left", pixelSize: 16 }
            ]
            
            delegate: NavigationButton {
                required property var modelData

                Layout.fillWidth: true
                label: modelData.label
                iconName: modelData.iconName
                iconPixelSize: modelData.pixelSize

                selected: root.currentPage === label
                onClicked: root.pageSelected(label)
            }
        }
        Item { Layout.fillHeight: true }
        NavigationButton {
            Layout.fillWidth: true
            label: "Settings"
            iconName: "fa6s.gear"
            selected: root.currentPage === label
            onClicked: root.pageSelected(label)
        }
        Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border; Layout.topMargin: 5; Layout.bottomMargin: 3 }
        Label { text: "LOCAL QA WORKSPACE"; color: Theme.muted; font.pixelSize: 13; font.letterSpacing: 0.8; Layout.leftMargin: 8 }
    }
}
