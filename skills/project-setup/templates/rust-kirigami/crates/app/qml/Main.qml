import QtQuick
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: root

    title: "{{title}}"
    width: Kirigami.Units.gridUnit * 50
    height: Kirigami.Units.gridUnit * 34

    pageStack.initialPage: Kirigami.Page {
        title: "{{title}}"

        Kirigami.PlaceholderMessage {
            anchors.centerIn: parent
            width: parent.width - Kirigami.Units.largeSpacing * 4
            text: "Nothing here yet"
        }
    }
}
