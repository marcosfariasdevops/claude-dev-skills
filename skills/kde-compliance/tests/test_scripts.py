"""One test class per check script: what it flags and what it lets pass."""

import unittest

from helpers import project

import a11y
import components
import conventions
import integration
import text
import tokens

HEAD = "import QtQuick\nimport QtQuick.Controls as QQC2\nimport org.kde.kirigami as Kirigami\n"


def rules(module, body, name="Main.qml", head=HEAD, extra=None):
    files = {name: head + body}
    files.update(extra or {})
    return [(line, rule) for _, line, rule, _ in sorted(module.scan([project(files)]).findings)]


def ids(module, body, **kw):
    return {rule for _, rule in rules(module, body, **kw)}


class TokensTest(unittest.TestCase):
    def test_pixel_spacing_size_radius_icon_duration_font(self):
        body = ("Item {\n spacing: 6\n anchors.margins: 12\n width: 300\n Layout.preferredHeight: 40\n radius: 4\n"
                " icon.width: 22\n font.pixelSize: 14\n NumberAnimation { duration: 250 }\n}\n")
        self.assertEqual(rules(tokens, body), [(5, "SPACE-01"), (6, "SPACE-01"), (7, "SPACE-02"), (8, "SPACE-02"),
                                               (9, "SPACE-03"), (10, "ICON-01"), (11, "TYPE-02"), (12, "MOTION-01")])

    def test_units_zero_and_hairlines_pass(self):
        body = ("Item {\n spacing: Kirigami.Units.smallSpacing\n anchors.margins: 0\n width: Kirigami.Units.gridUnit * 20\n"
                " height: 1\n radius: Kirigami.Units.cornerRadius\n NumberAnimation { duration: Kirigami.Units.longDuration }\n}\n")
        self.assertEqual(rules(tokens, body), [])

    def test_kirigami_icon_size_is_an_icon_rule(self):
        self.assertEqual(ids(tokens, "Kirigami.Icon { width: 32; height: 32; source: \"edit-delete\" }\n"), {"ICON-01"})

    def test_colours(self):
        body = 'Rectangle {\n color: "#3daee9"\n border.color: "red"\n Rectangle { color: Qt.rgba(0, 0, 0, 0.5) }\n}\n'
        self.assertEqual(rules(tokens, body), [(5, "COLOR-01"), (6, "COLOR-01"), (7, "COLOR-01")])

    def test_theme_transparent_and_documented_colours_pass(self):
        body = ('Rectangle {\n color: Kirigami.Theme.backgroundColor\n border.color: "transparent"\n'
                ' // why: brand colour from the logo\n Rectangle { color: "#123456" }\n}\n')
        self.assertEqual(rules(tokens, body), [])

    def test_colour_in_a_comment_passes(self):
        self.assertEqual(rules(tokens, 'Item {\n // color: "#ffffff"\n}\n'), [])


class TextTest(unittest.TestCase):
    def test_untranslated_user_strings(self):
        body = ('Kirigami.Page {\n title: "Devices"\n QQC2.Button { text: "Allow" }\n'
                ' QQC2.TextField { placeholderText: "Search"; Kirigami.FormData.label: "Name:" }\n}\n')
        self.assertEqual(rules(text, body), [(5, "I18N-01"), (6, "I18N-01"), (7, "I18N-01"), (7, "I18N-01")])

    def test_translated_keys_and_icon_names_pass(self):
        body = ('Kirigami.Page {\n title: i18nc("@title", "Devices")\n'
                ' QQC2.Label { text: state === "allow" ? i18n("Allowed") : i18n("Blocked") }\n'
                ' QQC2.Button { icon.name: "edit-delete"; text: i18n("Delete") }\n QQC2.Label { text: "" }\n}\n')
        self.assertEqual(rules(text, body), [])

    def test_concatenation_plural_qstr(self):
        body = ('Item {\n property string a: i18n("Found ") + n\n property string b: i18n("%1 device(s)", n)\n'
                ' property string c: qsTr("Hello")\n}\n')
        self.assertEqual(rules(text, body), [(5, "I18N-02"), (6, "I18N-03"), (7, "I18N-04")])

    def test_ellipsis_placeholder_tone_and_language(self):
        body = ('Item {\n property string a: i18n("Save As...")\n QQC2.TextField { placeholderText: i18n("Search…") }\n'
                ' property string b: i18n("Are you sure you want to delete it?")\n property string c: i18nc("@action", "Kill Process")\n}\n')
        self.assertEqual(rules(text, body), [(5, "TEXT-01"), (6, "TEXT-02"), (7, "TEXT-03"), (8, "INCL-01")])

    def test_context_argument_is_not_the_message(self):
        self.assertEqual(rules(text, 'Item {\n property string a: i18nc("you...", "Close")\n}\n'), [])

    def test_qtquick_text(self):
        self.assertEqual(rules(text, "Item {\n Text { text: i18n(\"Hi\") }\n QQC2.Label {}\n}\n"), [(5, "TYPE-01")])


class ComponentsTest(unittest.TestCase):
    def test_qt_dialogs(self):
        head = HEAD + "import QtQuick.Dialogs\n"
        body = "Item {\n QQC2.Dialog {}\n MessageDialog {}\n Kirigami.PromptDialog {}\n FileDialog {}\n}\n"
        self.assertEqual(rules(components, body, head=head), [(6, "DIALOG-01"), (7, "DIALOG-01")])

    def test_unprefixed_dialog_with_unaliased_kirigami_passes(self):
        self.assertEqual(rules(components, "Dialog {}\n", head="import QtQuick\nimport org.kde.kirigami\n"), [])

    def test_input_in_overlay_sheet(self):
        self.assertEqual(ids(components, "Kirigami.OverlaySheet {\n ColumnLayout { QQC2.TextField {} }\n}\n"), {"VIEW-01"})
        self.assertEqual(ids(components, "Kirigami.OverlaySheet {\n QQC2.Label {}\n}\n"), set())

    def test_checkable_button_cursor_and_shortcuts(self):
        body = ('Item {\n QQC2.ToolButton { checkable: true }\n MouseArea { cursorShape: Qt.PointingHandCursor }\n'
                ' QQC2.Label { MouseArea { cursorShape: parent.hoveredLink ? Qt.PointingHandCursor : Qt.ArrowCursor } }\n'
                ' Shortcut { sequence: "Meta+K" }\n Shortcut { sequence: "F5" }\n Shortcut { sequence: "Ctrl+R" }\n}\n')
        self.assertEqual(rules(components, body), [(5, "BUTTON-01"), (6, "LINK-01"), (8, "KEY-01"), (9, "KEY-02")])

    def test_navigation_tab_bar_over_five(self):
        acts = "".join(" Kirigami.Action { text: i18n(\"x\") }\n" for _ in range(6))
        self.assertEqual(ids(components, f"Kirigami.NavigationTabBar {{\n actions: [\n{acts} ]\n}}\n"), {"NAV-01"})
        acts = "".join(" Kirigami.Action { text: i18n(\"x\") }\n" for _ in range(5))
        self.assertEqual(ids(components, f"Kirigami.NavigationTabBar {{\n actions: [\n{acts} ]\n}}\n"), set())

    def test_icon_files_and_tray(self):
        body = ('Item {\n QQC2.Button { icon.source: "qrc:/icons/del.svg" }\n QQC2.Button { icon.name: "edit-delete" }\n'
                ' Kirigami.Icon { source: "edit-delete" }\n SystemTrayIcon {}\n}\n')
        self.assertEqual(rules(components, body), [(5, "ICON-02"), (8, "NOTIFY-01")])


class A11yTest(unittest.TestCase):
    def test_icon_only_without_text_or_tooltip(self):
        self.assertEqual(rules(a11y, 'QQC2.ToolButton { icon.name: "edit-delete" }\n'), [(4, "A11Y-01"), (4, "A11Y-02")])

    def test_icon_only_done_right(self):
        body = ('QQC2.ToolButton {\n icon.name: "edit-delete"\n text: i18n("Delete")\n display: QQC2.AbstractButton.IconOnly\n'
                ' QQC2.ToolTip.text: text\n QQC2.ToolTip.visible: hovered || visualFocus\n}\n')
        self.assertEqual(rules(a11y, body), [])

    def test_tooltip_without_visual_focus(self):
        body = ('QQC2.ToolButton {\n text: i18n("Delete")\n display: QQC2.AbstractButton.IconOnly\n'
                ' QQC2.ToolTip.visible: hovered\n QQC2.ToolTip.text: text\n}\n')
        self.assertEqual(rules(a11y, body), [(7, "A11Y-02")])

    def test_buttons_with_text_or_an_action_pass(self):
        body = 'Item {\n QQC2.Button { icon.name: "list-add"; text: i18n("Add") }\n QQC2.ToolButton { action: addAction }\n}\n'
        self.assertEqual(rules(a11y, body), [])

    def test_icon_only_action_without_text(self):
        self.assertEqual(ids(a11y, 'Kirigami.Action { icon.name: "list-add"; displayHint: Kirigami.DisplayHint.IconOnly }\n'), {"A11Y-01"})


class ConventionsTest(unittest.TestCase):
    def test_versioned_and_unaliased_imports(self):
        head = "import QtQuick 2.15\nimport QtQuick.Controls 2.15\nimport org.kde.kirigami 2.20 as Kirigami\n"
        self.assertEqual(rules(conventions, "Item {}\n", head=head), [(1, "QML-01"), (2, "QML-01"), (2, "QML-04"), (3, "QML-01")])

    def test_controls_alias_and_submodules_pass(self):
        head = "import QtQuick\nimport QtQuick.Controls as Controls\nimport QtQuick.Layouts\nimport org.kde.kirigami.delegates as KD\n"
        self.assertEqual(rules(conventions, "Item {}\n", head=head), [])

    def test_id_first(self):
        self.assertEqual(rules(conventions, "Item {\n width: 10\n id: root\n Item { id: inner; width: 1 }\n}\n"), [(6, "QML-02")])

    def test_delegate_roles(self):
        body = ("ListView {\n delegate: QQC2.ItemDelegate {\n text: model.name\n }\n}\n"
                "ListView {\n delegate: QQC2.ItemDelegate {\n required property string name\n text: name\n }\n}\n")
        self.assertEqual(rules(conventions, body), [(6, "QML-03")])

    def test_declared_model_data_passes(self):
        body = "ListView {\n delegate: QQC2.ItemDelegate {\n required property var modelData\n text: modelData\n }\n}\n"
        self.assertEqual(rules(conventions, body), [])


class IntegrationTest(unittest.TestCase):
    QML = HEAD + 'Kirigami.ApplicationWindow { title: i18n("App") }\n'

    def scan(self, extra):
        files = {"src/qml/Main.qml": self.QML}
        files.update(extra)
        return {rule for _, _, rule, _ in integration.scan([project(files)]).findings}

    def test_bare_kirigami_app_misses_everything(self):
        self.assertEqual(self.scan({}), {"APP-01", "APP-02", "APP-03", "APP-04", "APP-05", "APP-06", "APP-07"})

    def test_complete_app(self):
        main = ('KAboutData about; KLocalizedString::setApplicationDomain("app"); KIconTheme::initTheme();\n'
                'QQuickStyle::setStyle("org.kde.desktop"); engine.rootContext()->setContextObject(new KLocalizedContext(&engine));\n')
        extra = {"src/main.cpp": main, "org.kde.app.desktop": "[Desktop Entry]\n", "org.kde.app.metainfo.xml": "<component/>\n",
                 "src/qml/Win.qml": HEAD + "Kirigami.ApplicationWindow { Kirigami.WindowStateSaver {} }\n"}
        self.assertEqual(self.scan(extra), set())

    def test_not_a_kirigami_project(self):
        self.assertEqual(integration.scan([project({"Main.qml": "import QtQuick\nItem {}\n"})]).findings, [])


if __name__ == "__main__":
    unittest.main()
