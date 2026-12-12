import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"
import "../dialogs"
import BugSquad 1.0

Item {
    id: root

    property string selectedId: ""
    property var selectedSession: ({})
    property var timelineRows: []
    property var snapshot: ({})
    property string statusMessage: ""

    function formatDuration(seconds) {
        if (seconds === null || seconds === undefined)
            return "—"
        const total = Math.round(seconds)
        const h = Math.floor(total / 3600)
        const m = Math.floor((total % 3600) / 60)
        const s = total % 60
        const mm = h > 0 ? String(m).padStart(2, "0") : String(m)
        const ss = String(s).padStart(2, "0")
        return h > 0 ? `${h}:${mm}:${ss}` : `${mm}:${ss}`
    }

    function formatTime(iso) {
        if (!iso)
            return "—"
        return iso.replace("T", " ").substring(0, 19)
    }

    function statusColor(status) {
        if (status === "running")
            return Theme.accent
        if (status === "launch_failed")
            return Theme.danger
        return Theme.muted
    }

    function loadDetail(sessionId) {
        selectedId = sessionId
        selectedSession = sessionId === "" ? ({}) : sessionTimeline.session(sessionId)
        if (sessionId === "") {
            timelineRows = []
            snapshot = ({})
            return
        }
        const events = sessionTimeline.events(sessionId)
        const markers = sessionTimeline.markers(sessionId)
        const rows = []
        for (const e of events)
            rows.push({ time: e.occurred_at, kind: e.kind, note: e.note })
        for (const m of markers)
            rows.push({ time: m.occurred_at, kind: "marker", note: m.note })
        rows.sort((a, b) => (a.time < b.time ? -1 : 1))
        timelineRows = rows
        snapshot = sessionTimeline.environment_snapshot(sessionId)
    }

    function hasCrash(sessionId) {
        for (const row of timelineRows)
            if (row.kind === "crash")
                return true
        return false
    }

    Component.onCompleted: {
        if (sessionTimeline.count > 0)
            root.loadDetail(sessionTimeline.first_session_id())
    }

    Connections {
        target: sessionTimeline
        function onSessions_changed() {
            if (root.selectedId !== "" && sessionTimeline.count === 0)
                root.loadDetail("")
        }
        function onError(message) {
            root.statusMessage = message
            statusBanner.text = message
            statusBanner.open()
        }
        function onCrash_report_requested(sessionId, gameName) {
            const reportId = bugReports.create_crash_report(sessionId, gameName)
            if (reportId !== "")
                root.statusMessage = "Crash report drafted — open the Bug Reports page to review it."
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 26
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 3
                Label { text: "Sessions"; color: Theme.text; font.pixelSize: 18; font.bold: true }
                Label {
                    text: sessionTimeline.count + (sessionTimeline.count === 1 ? " recorded session" : " recorded sessions")
                        + " · timeline, QA markers and environment"
                    color: Theme.muted
                    font.pixelSize: 10
                }
            }
            Item { Layout.fillWidth: true }
            Label { text: "QA marker hotkey"; color: Theme.muted; font.pixelSize: 13 }
            TextField {
                id: hotkeyField
                Layout.preferredWidth: 170
                text: appController.qa_hotkey()
                placeholderText: "Ctrl+Shift+F9"
                onEditingFinished: appController.set_qa_hotkey(text)
                ToolTip.text: "Global hotkey that stamps a QA marker onto the running session. Edit and press Enter to save."
                ToolTip.visible: hovered
                background: Rectangle { radius: 5; color: Theme.raised }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 12

            // -- Session list ----------------------------------------------
            Rectangle {
                Layout.preferredWidth: 320
                Layout.fillHeight: true
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                ListView {
                    id: sessionList
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: sessionTimeline
                    delegate: Rectangle {
                        required property int index
                        required property string session_id
                        required property string game_name
                        required property string status
                        required property string started_at
                        required property string ended_at
                        required property var duration
                        required property var exit_code
                        required property int marker_count
                        width: sessionList.width
                        height: 68
                        radius: 4
                        color: root.selectedId === session_id ? Theme.raised : (index % 2 ? Theme.surface : Theme.background)
                        border.color: root.selectedId === session_id ? Theme.accent : "transparent"
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 9
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 3
                                Label {
                                    text: game_name || "Unknown game"
                                    color: Theme.text
                                    font.pixelSize: 16
                                    font.bold: true
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                                Label {
                                    text: root.formatTime(started_at) + "  ·  " + root.formatDuration(duration)
                                        + (ended_at ? "" : "  ·  running")
                                    color: Theme.muted
                                    font.pixelSize: 13
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                            }
                            Rectangle {
                                id: crashBadge
                                visible: exit_code !== null && exit_code !== undefined && exit_code !== 0
                                radius: 3
                                color: "transparent"
                                border.color: Theme.danger
                                Layout.preferredWidth: crashBadgeLabel.implicitWidth + 12
                                Layout.preferredHeight: crashBadgeLabel.implicitHeight + 6
                                Label {
                                    id: crashBadgeLabel
                                    anchors.centerIn: parent
                                    text: "crash " + (exit_code ?? "")
                                    color: Theme.danger
                                    font.pixelSize: 13
                                }
                            }
                            Rectangle {
                                id: markerBadge
                                visible: marker_count > 0
                                radius: 8
                                Layout.preferredWidth: markerBadgeLabel.implicitWidth + 12
                                Layout.preferredHeight: markerBadgeLabel.implicitHeight + 6
                                Label {
                                    id: markerBadgeLabel
                                    anchors.centerIn: parent
                                    text: marker_count + " ★"
                                    color: Theme.gpu
                                    font.pixelSize: 13
                                }
                            }
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: root.loadDetail(session_id)
                        }
                    }
                    ScrollBar.vertical: ScrollBar { }
                    Label {
                        anchors.centerIn: parent
                        visible: sessionTimeline.count === 0
                        text: "No sessions recorded yet.\nLaunch a game to start one."
                        color: Theme.muted
                        font.pixelSize: 16
                        horizontalAlignment: Text.AlignHCenter
                    }
                }
            }

            // -- Detail pane ------------------------------------------------
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                visible: root.selectedId !== ""
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 10

                    RowLayout {
                        Layout.fillWidth: true
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 3
                            Label {
                                text: root.selectedSession.game_name || ""
                                color: Theme.text
                                font.pixelSize: 16
                                font.bold: true
                            }
                            Label {
                                text: root.selectedSession.game_name
                                    ? root.formatTime(root.selectedSession.started_at)
                                        + "  ·  " + root.formatDuration(root.selectedSession.duration)
                                        + "  ·  status: " + (root.selectedSession.status || "")
                                        + "  ·  pid: " + (root.selectedSession.process_id ?? "—")
                                        + "  ·  exit: " + (root.selectedSession.exit_code ?? "—")
                                    : ""
                                color: Theme.muted
                                font.pixelSize: 13
                            }
                        }
                        Button {
                            text: "Create bug report"
                            visible: root.hasCrash(root.selectedId)
                            onClicked: {
                                const name = root.selectedSession.game_name || ""
                                const reportId = bugReports.create_crash_report(root.selectedId, name)
                                if (reportId !== "")
                                    root.statusMessage = "Crash report drafted — open the Bug Reports page to review it."
                            }
                            background: Rectangle { radius: 5; color: Theme.raised }
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                        }
                        Button {
                            text: "Export snapshot…"
                            enabled: Object.keys(root.snapshot).length > 0
                            onClicked: snapshotPicker.open()
                            background: Rectangle { radius: 5; color: Theme.raised }
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }

                    // Timeline
                    ListView {
                        id: timelineList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.preferredHeight: 220
                        clip: true
                        model: root.timelineRows
                        delegate: Rectangle {
                            required property int index
                            required property var modelData
                            width: timelineList.width
                            height: 30
                            color: index % 2 ? Theme.surface : Theme.background
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 8
                                anchors.rightMargin: 8
                                spacing: 10
                                Label {
                                    text: root.formatTime(modelData.time)
                                    color: Theme.muted
                                    font.family: Theme.monoFontFamily
                                    font.pixelSize: 13
                                    Layout.preferredWidth: 170
                                }
                                Label {
                                    text: modelData.kind
                                    color: modelData.kind === "crash" ? Theme.danger
                                         : modelData.kind === "marker" ? Theme.gpu
                                         : modelData.kind === "note" ? Theme.info
                                         : Theme.accent
                                    font.pixelSize: 13
                                    font.bold: true
                                    Layout.preferredWidth: 80
                                }
                                Label {
                                    text: modelData.note || ""
                                    color: Theme.text
                                    font.pixelSize: 13
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                            }
                        }
                        ScrollBar.vertical: ScrollBar { }
                        Label {
                            anchors.centerIn: parent
                            visible: root.timelineRows.length === 0
                            text: "No timeline events for this session."
                            color: Theme.muted
                            font.pixelSize: 13
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }

                    // Note / marker entry
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        TextField {
                            id: noteField
                            Layout.fillWidth: true
                            placeholderText: "Add a note or QA marker note, then choose an action…"
                            background: Rectangle { radius: 5; color: Theme.raised }
                        }
                        Button {
                            text: "Add note"
                            onClicked: {
                                sessionTimeline.add_note(root.selectedId, noteField.text)
                                noteField.text = ""
                            }
                            background: Rectangle { radius: 5; color: Theme.raised }
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                        }
                        Button {
                            text: "Add QA marker"
                            onClicked: {
                                sessionTimeline.add_marker(root.selectedId, noteField.text)
                                noteField.text = ""
                            }
                            background: Rectangle { radius: 5; color: Theme.raised }
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                        }
                    }

                    // Environment snapshot preview
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 120
                        color: Theme.background
                        border.color: Theme.border
                        radius: 4
                        visible: Object.keys(root.snapshot).length > 0
                        TextArea {
                            anchors.fill: parent
                            anchors.margins: 8
                            readOnly: true
                            selectByMouse: true
                            text: {
                                const parts = []
                                for (const key of Object.keys(root.snapshot)) {
                                    const value = root.snapshot[key]
                                    parts.push(key + ": " + JSON.stringify(value))
                                }
                                return parts.join("\n")
                            }
                            color: Theme.muted
                            font.family: Theme.monoFontFamily
                            font.pixelSize: 13
                            wrapMode: TextEdit.Wrap
                        }
                    }
                }
            }

            // -- Empty state -------------------------------------------------
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.selectedId === ""
                color: Theme.surface
                border.color: Theme.border
                radius: 6
                Label {
                    anchors.centerIn: parent
                    text: sessionTimeline.count === 0
                        ? "No sessions recorded yet."
                        : "Select a session to view its timeline."
                    color: Theme.muted
                    font.pixelSize: 13
                }
            }
        }
    }

    FileDialog {
        id: snapshotPicker
        title: "Export environment snapshot"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)", "Markdown files (*.md)", "All files (*)"]
        defaultSuffix: "json"
        onAccepted: sessionTimeline.export_environment_snapshot(root.selectedId, gameLibrary.local_path(String(selectedFile)))
    }

    Dialog {
        id: statusBanner
        modal: true
        anchors.centerIn: Overlay.overlay
        standardButtons: Dialog.Ok
        title: "Sessions"
        Label { text: statusBanner.text; color: Theme.text; padding: 18 }
        property string text: ""
    }
}