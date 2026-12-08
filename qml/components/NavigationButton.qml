import QtQuick
import QtQuick.Controls
import BugSquad 1.0

Button {
    id: control
    required property string label
    required property string iconName
    property bool selected: false
    property int iconPixelSize: 16
    HoverHandler { cursorShape: Qt.PointingHandCursor }
    implicitHeight: 36
    hoverEnabled: true
    leftPadding: 14
    rightPadding: 12
    background: Rectangle {
        radius: 4
        color: control.selected ? Theme.raised : (control.hovered ? Theme.surface : "transparent")
        Rectangle {
            anchors.left: parent.left
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.margins: 9
            width: 2
            radius: 1
            color: Theme.accent
            visible: control.selected
        }
    }
    contentItem: Row {
        spacing: 11
        Image {
            source: appController.icon_source(
                control.iconName,
                control.selected ? Theme.accent.toString() : Theme.muted.toString()
            )
            width: control.iconPixelSize
            height: control.iconPixelSize
            fillMode: Image.PreserveAspectFit
            anchors.verticalCenter: parent.verticalCenter
        }
        Text {
            text: control.label
            color: control.selected ? Theme.text : Theme.muted
            font.pixelSize: 12
            font.weight: control.selected ? Font.Medium : Font.Normal
            anchors.verticalCenter: parent.verticalCenter
        }
    }
}
