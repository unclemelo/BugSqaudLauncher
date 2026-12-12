import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"
import BugSquad 1.0

Item {
    id: root
    property string selectedId: ""
    property var selectedReport: ({})
    property var attachmentList: []

    function latestSessionId() {
        return sessionTimeline.count > 0 ? sessionTimeline.first_session_id() : ""
    }

    function selectReport(reportId) {
        selectedId = reportId
        selectedReport = reportId === "" ? ({}) : bugReports.report(reportId)
        attachmentList = reportId === "" ? [] : bugReports.attachments(reportId)
    }

    Component.onCompleted: {
        if (bugReports.count > 0)
            selectReport(bugReports.first_report_id())
    }

    Connections {
        target: bugReports
        function onReport_count_changed() {
            if (root.selectedId === "" && bugReports.count > 0)
                root.selectReport(bugReports.first_report_id())
            else if (root.selectedId !== "")
                root.selectedReport = bugReports.report(root.selectedId)
            root.attachmentList = root.selectedId === "" ? [] : bugReports.attachments(root.selectedId)
        }
        function onError(message) { reportError.text = message; reportError.open() }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 26
        spacing: 14
        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 3
                Label { text: "Bug reports"; color: Theme.text; font.pixelSize: 18; font.bold: true }
                Label { text: bugReports.count + (bugReports.count === 1 ? " saved report" : " saved reports"); color: Theme.muted; font.pixelSize: 13 }
            }
            Item { Layout.fillWidth: true }
            Button { 
                text: "New report"
                onClicked: createDialog.open() 
                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }
                HoverHandler { cursorShape: Qt.PointingHandCursor }
                contentItem: Row {
                    spacing: 8
                    anchors.centerIn: parent

                    Text {
                        text: "\uf067"
                        font.family: "Font Awesome 6 Free Solid"
                        color: Theme.accent
                        font.pixelSize: 16
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 12

            Rectangle {
                Layout.preferredWidth: 340
                Layout.fillHeight: true
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                ListView {
                    id: reportList
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: bugReports
                    delegate: Rectangle {
                        required property string reportId
                        required property string title
                        required property string game
                        required property string severity
                        required property string status
                        required property string updated
                        width: reportList.width
                        height: 80
                        radius: 4
                        color: root.selectedId === reportId ? Theme.raised : (index % 2 ? Theme.surface : Theme.background)
                        border.color: root.selectedId === reportId ? Theme.accent : "transparent"
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 9
                            Rectangle { width: 3; Layout.fillHeight: true; radius: 2; color: severity === "Critical" ? Theme.danger : severity === "High" ? Theme.gpu : severity === "Medium" ? Theme.info : Theme.muted }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 3
                                Label { text: title; color: Theme.text; font.pixelSize: 16; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
                                Label { text: (game || "Unassigned") + "  ·  " + severity; color: Theme.muted; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }
                                Label { text: status + "  ·  " + updated.substring(0, 10); color: Theme.muted; font.pixelSize: 13 }
                            }
                        }
                        MouseArea { anchors.fill: parent; onClicked: root.selectReport(reportId) }
                    }
                    ScrollBar.vertical: ScrollBar { }
                    Label { anchors.centerIn: parent; visible: bugReports.count === 0; text: "No reports yet.\nCreate one to record a bug."; color: Theme.muted; font.pixelSize: 16; horizontalAlignment: Text.AlignHCenter }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                visible: root.selectedId !== ""
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 12
                    RowLayout {
                        Layout.fillWidth: true
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            Label { text: root.selectedReport.title || ""; color: Theme.text; font.pixelSize: 16; font.bold: true; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                            Label { text: (root.selectedReport.game || "Unassigned") + "  ·  " + (root.selectedReport.severity || ""); color: Theme.muted; font.pixelSize: 13 }
                        }
                        ComboBox {
                            id: statusCombo
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                            background: Rectangle {
                                radius: 5
                                color: Theme.raised
                                border.color: Theme.border
                                border.width: 1
                            }

                            contentItem:  Text {
                                leftPadding: 10
                                rightPadding: 25
                                text: statusCombo.displayText
                                color: Theme.text
                                font.pixelSize: 13
                                verticalAlignment: Text.AlignVCenter
                                elide: Text.ElideRight
                            }

                            delegate: ItemDelegate {
                                width: statusCombo.width
                                contentItem: Text {
                                    text: modelData
                                    color: Theme.text
                                    font.pixelSize: 13
                                    verticalAlignment: Text.AlignVCenter
                                    HoverHandler {
                                        cursorShape: Qt.PointingHandCursor
                                    }
                                }
                                highlighted: statusCombo.highlightedIndex === index
                            }
                            model: ["Open", "In Progress", "Resolved", "Won't Fix"]
                            currentIndex: Math.max(0, model.indexOf(root.selectedReport.status || "Open"))
                            onActivated: bugReports.set_status(root.selectedId, currentText)
                        }
                    }
                    Rectangle { 
                        Layout.fillWidth: true
                        height: 1
                        color: Theme.border
                    }
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        ColumnLayout {
                            width: parent.width
                            spacing: 12
                            Repeater {
                                model: [
                                    { heading: "Description", body: root.selectedReport.description || "No description provided." },
                                    { heading: "Steps to reproduce", body: root.selectedReport.steps || "No steps provided." },
                                    { heading: "Expected result", body: root.selectedReport.expected || "Not provided." },
                                    { heading: "Actual result", body: root.selectedReport.actual || "Not provided." }
                                ]
                                delegate: ColumnLayout {
                                    required property var modelData
                                    Layout.fillWidth: true
                                    spacing: 4
                                    Label { text: modelData.heading; color: Theme.muted; font.pixelSize: 16; font.bold: true }
                                    Label { text: modelData.body; color: Theme.text; font.pixelSize: 13; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                                }
                            }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 4
                                visible: root.attachmentList.length > 0
                                Label { text: "Attachments"; color: Theme.muted; font.pixelSize: 16; font.bold: true; visible: root.attachmentList.length > 0 }
                                Repeater {
                                    model: root.attachmentList
                                    delegate: ColumnLayout {
                                        required property var modelData
                                        Layout.fillWidth: true
                                        spacing: 2
                                        Label {
                                            text: "• " + (modelData.label || modelData.kind || "attachment")
                                            color: Theme.accent
                                            font.pixelSize: 13
                                            Layout.fillWidth: true
                                        }
                                        Label {
                                            text: typeof modelData.body === "string"
                                                ? modelData.body.substring(0, 240) + (modelData.body.length > 240 ? "…" : "")
                                                : JSON.stringify(modelData.body).substring(0, 240)
                                            color: Theme.muted
                                            font.pixelSize: 13
                                            wrapMode: Text.WordWrap
                                            Layout.fillWidth: true
                                        }
                                    }
                                }
                            }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Item { Layout.fillWidth: true }
                        Button { 
                            text: "Preview Markdown"
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                            background: Rectangle {
                                radius: 5
                                color: Theme.raised
                            }
                            onClicked: previewDialog.open() 
                        }
                        Button {
                            text: "Export Markdown"
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                            background: Rectangle {
                                radius: 5
                                color: Theme.raised
                            }
                            onClicked: exportDialog.open()
                        }
                        Button {
                            text: "Attach latest session"
                            enabled: root.selectedId !== "" && root.latestSessionId() !== ""
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                            background: Rectangle {
                                radius: 5
                                color: Theme.raised
                            }
                            onClicked: {
                                bugReports.attach_session(root.selectedId, root.latestSessionId())
                                sessionTimeline.refresh()
                            }
                        }
                        Button {
                            text: "Delete"
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                            background: Rectangle {
                                radius: 5
                                color: Theme.raised
                            }
                            onClicked: deleteDialog.open()
                        }
                    }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.selectedId === "" && bugReports.count === 0
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                Label { anchors.centerIn: parent; text: "Select a report or create a new one."; color: Theme.muted; font.pixelSize: 13 }
            }
        }
    }

    Dialog {
        id: createDialog
        title: "New bug report"
        modal: true
        anchors.centerIn: Overlay.overlay
        width: Math.min(560, root.width - 40)
        height: Math.min(600, root.height - 35)
        standardButtons: Dialog.Save | Dialog.Cancel
        onAccepted: {
            const created = bugReports.create_report(titleField.text, gameField.text, severityBox.currentText, descriptionField.text, stepsField.text, expectedField.text, actualField.text, "Open")
            if (created !== "") {
                root.selectReport(created)
                titleField.text = ""
                gameField.text = ""
                descriptionField.text = ""
                stepsField.text = ""
                expectedField.text = ""
                actualField.text = ""
            }
        }
        contentItem: ScrollView {
            id: createFormScroll
            clip: true
            contentWidth: availableWidth
            contentHeight: form.implicitHeight + 24
            implicitHeight: Math.min(form.implicitHeight + 24, root.height - 150)
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
            ColumnLayout {
                id: form
                x: 12
                width: createFormScroll.availableWidth - 24
                spacing: 8
                Label { text: "Title"; color: Theme.muted; font.pixelSize: 16 }
                TextField { id: titleField; Layout.fillWidth: true; placeholderText: "Short, specific summary" }
                Label { text: "Game (optional)"; color: Theme.muted; font.pixelSize: 16 }
                TextField { id: gameField; Layout.fillWidth: true; placeholderText: "Game or build name" }
                Label { text: "Severity"; color: Theme.muted; font.pixelSize: 16 }
                ComboBox { id: severityBox; model: ["Critical", "High", "Medium", "Low"]; currentIndex: 2 }
                Label { text: "Description"; color: Theme.muted; font.pixelSize: 16 }
                ScrollableTextArea { id: descriptionField; Layout.fillWidth: true; Layout.preferredHeight: 110; placeholderText: "What happened?" }
                Label { text: "Steps to reproduce"; color: Theme.muted; font.pixelSize: 16 }
                ScrollableTextArea { id: stepsField; Layout.fillWidth: true; Layout.preferredHeight: 100; placeholderText: "1. ..." }
                Label { text: "Expected result"; color: Theme.muted; font.pixelSize: 16 }
                ScrollableTextArea { id: expectedField; Layout.fillWidth: true; Layout.preferredHeight: 82 }
                Label { text: "Actual result"; color: Theme.muted; font.pixelSize: 16 }
                ScrollableTextArea { id: actualField; Layout.fillWidth: true; Layout.preferredHeight: 82 }
            }
        }
    }
    FileDialog {
        id: exportDialog
        title: "Export report"
        fileMode: FileDialog.SaveFile
        nameFilters: ["Markdown files (*.md)", "All files (*)"]
        defaultSuffix: "md"
        onAccepted: bugReports.export_markdown(root.selectedId, gameLibrary.local_path(String(selectedFile)))
    }
    Dialog {
        id: previewDialog
        title: "Markdown preview"
        modal: true
        width: Math.min(700, root.width - 40)
        height: Math.min(620, root.height - 40)
        anchors.centerIn: Overlay.overlay
        standardButtons: Dialog.Close
        contentItem: TextArea {
            text: bugReports.markdown(root.selectedId)
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.Wrap
            color: Theme.text
        }
    }
    Dialog {
        id: deleteDialog
        title: "Delete report?"
        modal: true
        anchors.centerIn: Overlay.overlay
        standardButtons: Dialog.Yes | Dialog.No
        Label { text: "This permanently removes the selected report."; color: Theme.text; padding: 18 }
        onAccepted: { bugReports.remove_report(root.selectedId); root.selectReport(bugReports.first_report_id()) }
    }
    Dialog {
        id: reportError
        title: "Bug report"
        modal: true
        anchors.centerIn: Overlay.overlay
        standardButtons: Dialog.Ok
        Label { id: reportErrorLabel; text: reportError.text; color: Theme.text; padding: 18 }
        property string text: ""
    }
}
