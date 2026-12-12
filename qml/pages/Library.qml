import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
import "../dialogs"
import BugSquad 1.0

Item {
    id: page

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 28
        spacing: 16
        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 3
                Label { text: "Your games"; color: Theme.text; font.pixelSize: 17; font.bold: true }
                Label { text: gameLibrary.count + (gameLibrary.count === 1 ? " game in your library" : " games in your library"); color: Theme.muted; font.pixelSize: 10 }
            }
            Item { Layout.fillWidth: true }
            TextField {
                id: searchField
                Layout.preferredWidth: 210
                Layout.preferredHeight: 38
                placeholderText: "Search games"
                onTextChanged: gameLibrary.set_search(text)

                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }

                HoverHandler { cursorShape: Qt.IBeamCursor }
            }
            ComboBox {
                id: categoryFilter
                Layout.preferredWidth: 160
                padding: 5
                model: gameLibrary.categories
                onCurrentTextChanged: gameLibrary.set_category(currentText)

                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }

                HoverHandler { cursorShape: Qt.PointingHandCursor }
            }
            Button {
                text: "Import"
                implicitHeight: 38
                padding: 12

                onClicked: storeImportMenu.open()

                background: Rectangle {
                    radius: 5
                    color: Theme.raised
                }

                HoverHandler { cursorShape: Qt.PointingHandCursor }
            }
            Button {
                text: "Add game"
                implicitHeight: 38
                padding: 12

                onClicked: gameDialog.openForAdd()

                background: Rectangle {
                    radius: 5
                    color: Theme.accent
                }

                HoverHandler { cursorShape: Qt.PointingHandCursor }

                contentItem: Row {
                    spacing: 8
                    anchors.centerIn: parent

                    Text {
                        text: "\uf067"
                        font.family: "Font Awesome 6 Free Solid"
                        color: Theme.accentText
                        font.pixelSize: 11
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Text {
                        text: "Add game"
                        color: Theme.accentText
                        font.pixelSize: 11
                        font.bold: true
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }
            }            
        }

        GridView {
            id: gameGrid
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: gameLibrary
            property int columnCount: Math.max(1, Math.round(width / 310))
            cellWidth: width / columnCount
            cellHeight: cellWidth * 1.5 + 120
            delegate: Item {
                width: gameGrid.cellWidth - 12
                height: gameGrid.cellHeight - 12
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
                GameCard {
                    anchors.fill: parent
                    gameId: parent.gameId
                    name: parent.name
                    executablePath: parent.executablePath
                    steamAppId: parent.steamAppId
                    epicAppName: parent.epicAppName
                    platform: parent.platform
                    installDirectory: parent.installDirectory
                    artworkPath: parent.artworkPath
                    category: parent.category
                    favorite: parent.favorite
                    executableExists: parent.executableExists
                    running: parent.running
                    processId: parent.processId
                    processName: parent.processName
                    cpuPercent: parent.cpuPercent
                    memoryBytes: parent.memoryBytes
                    totalPlaytime: parent.totalPlaytime
                    profiles: parent.profiles
                    onLaunchRequested: (id, profileId) => gameLibrary.launch_game(id, profileId)
                    onEditRequested: game => gameDialog.openForEdit(game)
                    onRemoveRequested: id => {
                    pendingRemoveId = id
                    removeDialog.open()
                    }
                    onFavoriteRequested: id => gameLibrary.toggle_favorite(id)
                    onProfileRequested: id => profileDialog.openForGame(id, parent.name)
                }
            }
            ScrollBar.vertical: ScrollBar { }
        }

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: gameLibrary.count === 0
            ColumnLayout {
                anchors.centerIn: parent
                spacing: 8
                Label { text: searchField.text === "" ? "Your library is empty" : "No games match your search"; color: Theme.text; font.pixelSize: 16; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                Label { text: "Add an executable to start a testing session."; color: Theme.muted; font.pixelSize: 11; Layout.alignment: Qt.AlignHCenter }
                Button { text: "Add a game"; onClicked: gameDialog.openForAdd(); Layout.alignment: Qt.AlignHCenter }
            }
        }
    }

    property string pendingRemoveId: ""
    Menu {
        id: storeImportMenu
        padding: 8

        background: Rectangle {
            implicitWidth: 200
            radius: 8
            color: Theme.raised
            border.color: Theme.surface
            border.width: 1
        }
        MenuItem {
            text: "Import from Steam"
            background: Rectangle {
                radius: 5
                color: hoverSteam.hovered ? Theme.accentDark : Theme.raised
                HoverHandler {
                    id: hoverSteam
                    cursorShape: Qt.PointingHandCursor
                }
            }
            onTriggered: {
                steamGamePicker.model = gameLibrary.steam_games()
                steamGamePicker.currentIndex = 0
                steamImportDialog.open()
            }
        }
        MenuItem {
            text: "Import from Epic Games"
            background: Rectangle {
                radius: 5
                color: hoverEpic.hovered ? Theme.accentDark : Theme.raised
                HoverHandler {
                    id: hoverEpic
                    cursorShape: Qt.PointingHandCursor
                }
            }
            onTriggered: {
                epicGamePicker.model = gameLibrary.epic_games()
                epicGamePicker.currentIndex = 0
                epicImportDialog.open()
            }
        }
    }
    GameDialog { id: gameDialog }
    LaunchProfileDialog { id: profileDialog }
    Dialog {
        id: steamImportDialog
        modal: true
        title: "Import an installed Steam game"
        standardButtons: Dialog.Cancel
        anchors.centerIn: Overlay.overlay
        width: 420
        contentItem: ColumnLayout {
            Label {
                text: steamGamePicker.count > 0
                    ? "Choose an installed game. Steam will launch it and the launcher will monitor its process."
                    : "No unimported installed Steam games were found. Make sure Steam is installed and its library is available."
                color: Theme.muted
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }
            ComboBox {
                id: steamGamePicker
                Layout.fillWidth: true
                textRole: "name"
                valueRole: "appId"
                enabled: count > 0
            }
            Button {
                text: "Add to library"
                enabled: steamGamePicker.count > 0
                Layout.alignment: Qt.AlignRight
                onClicked: {
                    if (gameLibrary.add_steam_game(steamGamePicker.currentValue) !== "")
                        steamImportDialog.close()
                }
            }
        }
    }
    Dialog {
        id: epicImportDialog
        modal: true
        title: "Import an installed Epic Games title"
        standardButtons: Dialog.Cancel
        anchors.centerIn: Overlay.overlay
        width: 420
        contentItem: ColumnLayout {
            Label {
                text: epicGamePicker.count > 0
                    ? "Choose an installed game. Epic Games Launcher will start it and BugSquadLauncher will monitor its process."
                    : "No unimported installed Epic games were found. Make sure Epic Games Launcher is installed and the games are installed."
                color: Theme.muted
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }
            ComboBox {
                id: epicGamePicker
                Layout.fillWidth: true
                textRole: "name"
                valueRole: "appName"
                enabled: count > 0
            }
            Button {
                text: "Add to library"
                enabled: epicGamePicker.count > 0
                Layout.alignment: Qt.AlignRight
                onClicked: {
                    if (gameLibrary.add_epic_game(epicGamePicker.currentValue) !== "")
                        epicImportDialog.close()
                }
            }
        }
    }
    Dialog {
        id: removeDialog
        modal: true
        title: "Remove game from library?"
        standardButtons: Dialog.Yes | Dialog.No
        anchors.centerIn: Overlay.overlay
        Label {
            text: "This only removes the library entry. The executable and its files will not be changed."
            color: Theme.muted
            wrapMode: Text.WordWrap
            width: 330
        }
        onAccepted: gameLibrary.remove_game(page.pendingRemoveId)
    }
    Dialog {
        id: errorDialog
        modal: true
        title: "Game library"
        standardButtons: Dialog.Ok
        anchors.centerIn: Overlay.overlay
        property string message: ""
        Label { text: errorDialog.message; color: Theme.text; wrapMode: Text.WordWrap; width: 360 }
    }
    Connections {
        target: gameLibrary
        function onError_occurred(message) {
            errorDialog.message = message
            errorDialog.open()
        }
    }
}
