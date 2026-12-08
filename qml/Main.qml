import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "pages"
import BugSquad 1.0

ApplicationWindow {
    id: window
    width: 1320
    height: 640
    minimumWidth: 1320
    minimumHeight: 640
    visible: true
    title: "BugSquadLauncher"
    color: Theme.background

    property string currentPage: "Dashboard"
    readonly property var pageNames: ["Dashboard", "Game Library", "Hardware", "Diagnostics", "Bug Reports", "Sessions", "Settings"]

    RowLayout {
        anchors.fill: parent
        spacing: 0
        Sidebar {
            Layout.fillHeight: true
            currentPage: window.currentPage
            onPageSelected: page => window.currentPage = page
        }
        Rectangle { Layout.fillHeight: true; width: 1; color: Theme.border }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0
            TopBar { Layout.fillWidth: true; pageTitle: window.currentPage }
            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }
            StackLayout {
                id: pages
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: Math.max(0, window.pageNames.indexOf(window.currentPage))
                Dashboard { onPageRequest: page => window.currentPage = page }
                Library { }
                Hardware { }
                Diagnostics { }
                BugReports { }
                Sessions { }
                Settings { }
            }
        }
    }
}
