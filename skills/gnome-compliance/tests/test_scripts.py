"""One test class per check script: what it flags and what it lets pass."""

import unittest

from helpers import project

import a11y
import css
import gnomepage
import icons
import integration
import metainfo
import quotes
import text
import ui
import widgets

BLP = "using Gtk 4.0;\nusing Adw 1;\n"
UI = '<?xml version="1.0"?>\n<interface>\n'


def rules(module, files):
    return [(line, rule) for _, line, rule, _ in sorted(module.scan([project(files)]).findings)]


def blp(module, body):
    return rules(module, {"src/window.blp": BLP + body})


def xml(module, body):
    return rules(module, {"src/window.ui": UI + body + "</interface>\n"})


class ParserTest(unittest.TestCase):
    def test_blueprint_tree(self):
        roots = ui.parse_blp(BLP + 'template $Win : Adw.ApplicationWindow {\n  content: Adw.ToolbarView {\n    [top]\n'
                             '    Adw.HeaderBar {\n      [end]\n      MenuButton { icon-name: "open-menu-symbolic"; }\n    }\n  };\n}\n')
        types = [(w.type, w.slot, w.line) for w in roots[0].walk()]
        self.assertEqual(types, [("AdwApplicationWindow", None, 3), ("AdwToolbarView", "content", 4),
                                 ("AdwHeaderBar", "top", 6), ("GtkMenuButton", "end", 8)])

    def test_blueprint_values(self):
        w = ui.parse_blp(BLP + 'Label {\n  label: _("Hi");\n  tooltip-text: C_("ctx", "Tip");\n  name: "x";\n  visible: bind a.b;\n'
                         '  styles ["dim-label"]\n  accessibility { label: _("Name"); }\n  attributes { weight: bold; }\n}\n')[0]
        self.assertEqual((w.props["label"].text, w.props["label"].translatable), ("Hi", True))
        self.assertEqual((w.props["tooltip-text"].text, w.props["tooltip-text"].translatable), ("Tip", True))
        self.assertEqual((w.props["name"].text, w.props["name"].translatable), ("x", False))
        self.assertIsNone(w.props["visible"].text)
        self.assertEqual(w.classes, [("dim-label", 8)])
        self.assertEqual(w.a11y["label"].text, "Name")
        self.assertIn("weight", w.attributes)

    def test_blueprint_menu_and_responses(self):
        roots = ui.parse_blp(BLP + 'menu m {\n  section {\n    item (_("_Preferences"), "app.preferences")\n'
                             '    item { label: "About"; action: "app.about"; }\n  }\n}\n'
                             'Adw.AlertDialog { responses [ cancel: _("Cancel"), delete: "Delete" destructive ] }\n')
        items = [w for r in roots for w in r.walk() if w.type == "menu-item"]
        self.assertEqual([(i.props["label"].text, i.props["label"].translatable) for i in items], [("_Preferences", True), ("About", False)])
        dialog = roots[1]
        self.assertEqual([(p.text, p.translatable) for k, p in sorted(dialog.props.items())], [("Cancel", True), ("Delete", False)])

    def test_builder_tree(self):
        roots = ui.parse_ui(UI + '<template class="Win" parent="AdwApplicationWindow">\n<property name="content">\n'
                            '<object class="AdwHeaderBar">\n<child type="end">\n<object class="GtkButton">\n'
                            '<property name="tooltip_text" translatable="yes">Add</property>\n<style><class name="flat"/></style>\n'
                            '<accessibility><property name="label">Add</property></accessibility>\n</object>\n</child>\n</object>\n'
                            '</property>\n</template>\n</interface>\n')
        button = list(roots[0].walk())[-1]
        self.assertEqual((button.type, button.slot, button.parent.type), ("GtkButton", "end", "AdwHeaderBar"))
        self.assertEqual((button.props["tooltip-text"].text, button.props["tooltip-text"].translatable), ("Add", True))
        self.assertEqual(button.classes, [("flat", 9)])
        self.assertEqual(button.a11y["label"].text, "Add")


class WidgetsTest(unittest.TestCase):
    def test_deprecated_widgets_in_ui_files(self):
        self.assertEqual(blp(widgets, "Adw.Leaflet {}\nGtk.TreeView {}\nAdw.NavigationView {}\n"), [(3, "ADW-02"), (4, "ADW-01")])
        self.assertEqual(xml(widgets, '<object class="AdwMessageDialog"/>\n<object class="GtkComboBoxText"/>\n'), [(3, "ADW-02"), (4, "ADW-01")])

    def test_deprecated_widgets_in_code(self):
        code = ("let d = gtk::Dialog::new();\nd = Gtk.FileChooserDialog()\nw = adw_leaflet_new ();\n"
                "Gtk.StyleContext.add_provider_for_display(display, p, 600)\nok = Gtk.AlertDialog()\nx = Gtk.DialogError\n")
        self.assertEqual(rules(widgets, {"src/main.rs": code}), [(1, "ADW-01"), (2, "ADW-01"), (3, "ADW-02")])

    def test_documented_exception_passes(self):
        self.assertEqual(rules(widgets, {"src/main.rs": "// why: GTK 4.8 runtime\nlet d = gtk::Dialog::new();\n"}), [])

    def test_deprecated_style_classes(self):
        body = 'Box {\n  styles ["dim-label", "card"]\n}\nAdw.HeaderBar {\n  styles ["flat"]\n}\nListBox {\n  styles ["content"]\n}\nBox {\n  styles ["content"]\n}\n'
        self.assertEqual(blp(widgets, body), [(4, "STYLE-12"), (7, "STYLE-12"), (10, "STYLE-12")])
        self.assertEqual(rules(widgets, {"a.py": 'label.add_css_class("dim-label")\nlabel.add_css_class("dimmed")\n'}), [(1, "STYLE-12")])

    def test_split_view_needs_a_breakpoint(self):
        self.assertEqual(blp(widgets, "Adw.NavigationSplitView {}\n"), [(3, "ADAPT-01")])
        self.assertEqual(blp(widgets, 'Adw.Window {\n  Adw.Breakpoint {\n    condition ("max-width: 400sp")\n  }\n  content: Adw.NavigationSplitView {};\n}\n'), [])

    def test_window_sizes(self):
        body = "Adw.ApplicationWindow {\n  default-width: 1280;\n  default-height: 600;\n  width-request: 400;\n  height-request: 300;\n}\n"
        self.assertEqual(blp(widgets, body), [(4, "ADAPT-02"), (6, "ADAPT-03"), (7, "ADAPT-03")])
        self.assertEqual(blp(widgets, "Adw.ApplicationWindow {\n  default-width: 800;\n  width-request: 360;\n  height-request: 294;\n}\n"), [])


class TextTest(unittest.TestCase):
    def test_untranslated_strings(self):
        body = ('Adw.Window {\n  title: "Devices";\n  content: Button { label: _("Add"); tooltip-text: "Add a Device"; };\n}\n'
                'StringList { strings [ "One", _("Two") ] }\n')
        self.assertEqual(blp(text, body), [(4, "I18N-01"), (5, "I18N-01"), (7, "I18N-01")])
        self.assertEqual(xml(text, '<object class="GtkLabel"><property name="label">Hello</property></object>\n'
                                   '<object class="GtkLabel"><property name="label" translatable="yes">Hello</property></object>\n'), [(3, "I18N-01")])

    def test_non_text_passes(self):
        body = 'Label { label: "42"; name: "main"; }\nEntry { text: "x"; }\nLabel { label: bind template.name; }\n'
        self.assertEqual(blp(text, body), [])

    def test_ellipsis(self):
        self.assertEqual(blp(text, 'Button { label: _("Open..."); }\nButton { label: _("Open…"); }\n'), [(3, "TEXT-01")])
        self.assertEqual(rules(text, {"a.py": 'b.set_label(_("Save As..."))\nprint("...")\n'}), [(1, "TEXT-01")])

    def test_header_capitalization(self):
        body = ('Button { label: _("Add a device"); }\nButton { label: _("Find and Replace"); }\n'
                'Button { tooltip-text: _("Main Menu"); }\nCheckButton { label: _("Show hidden files"); }\n'
                'Adw.StatusPage { title: _("No Devices"); }\nAdw.AlertDialog { heading: _("Delete the device?"); }\n'
                'Adw.StatusPage { title: _("open in browser"); }\nButton { tooltip-text: _("Updates are disabled for this package"); }\n'
                'Button { tooltip-text: _("Set a Filter for this Remote"); }\nAdw.StatusPage { title: _("Start working to see your progress"); }\n')
        self.assertEqual(blp(text, body), [(3, "CAPS-01"), (9, "CAPS-01"), (11, "CAPS-01")])

    def test_caps_menu_items_and_mnemonics(self):
        body = 'menu m {\n  item (_("_Keyboard shortcuts"), "win.show-help-overlay")\n  item (_("_About Devices"), "app.about")\n}\n'
        self.assertEqual(blp(text, body), [(4, "CAPS-01")])


class IconsTest(unittest.TestCase):
    def test_non_symbolic_ui_icons(self):
        body = ('Button { icon-name: "list-add"; }\nButton { icon-name: "list-add-symbolic"; }\n'
                'Adw.StatusPage { icon-name: "org.example.App"; }\nAdw.AboutDialog { application-icon: "org.example.App"; }\n')
        self.assertEqual(blp(icons, body), [(3, "ICON-01")])

    def test_icons_in_code_and_menus(self):
        self.assertEqual(rules(icons, {"a.rs": 'b.set_icon_name("edit-delete");\nlet i = gtk::Image::from_icon_name("edit-delete-symbolic");\n',
                                       "b.py": 'Gtk.Button(icon_name="go-next")\n'}), [(1, "ICON-01"), (1, "ICON-01")])
        self.assertEqual(blp(icons, 'menu m {\n  item {\n    label: _("A");\n    icon: "document-open";\n  }\n}\n'), [(6, "ICON-01")])


class A11yTest(unittest.TestCase):
    def test_icon_only_buttons_need_a_name(self):
        body = ('Button { icon-name: "list-add-symbolic"; }\nButton { icon-name: "list-add-symbolic"; tooltip-text: _("Add"); }\n'
                'Button { icon-name: "list-add-symbolic"; accessibility { label: _("Add"); } }\n'
                'Button { child: Adw.ButtonContent { icon-name: "list-add-symbolic"; label: _("Add"); }; }\n'
                'Button { label: _("Add"); }\n')
        self.assertEqual(blp(a11y, body), [(3, "A11Y-01")])

    def test_header_bar_controls_need_tooltips(self):
        body = ('Adw.HeaderBar {\n  [start]\n  Button { label: _("Add"); }\n  [end]\n  MenuButton { icon-name: "open-menu-symbolic"; }\n'
                '  [end]\n  Button { label: _("Save"); tooltip-text: _("Save the File"); }\n}\n')
        self.assertEqual(blp(a11y, body), [(5, "TIP-01"), (7, "A11Y-01")])


class CssTest(unittest.TestCase):
    def css(self, body):
        return rules(css, {"data/style.css": body})

    def test_literal_and_named_colours(self):
        body = ":root { --accent-bg-color: #e01b24; }\n.a { color: #fff; }\n.b { background: rgba(0, 0, 0, 0.5); }\n.c { color: white; }\n"
        self.assertEqual(self.css(body), [(2, "COLOR-01"), (3, "COLOR-01"), (4, "COLOR-01")])

    def test_variables_transparent_and_documented_pass(self):
        body = ".a { color: var(--accent-color); background: transparent; }\n/* why: brand red from the logo */\n.b { color: #c01c28; }\n"
        self.assertEqual(self.css(body), [])

    def test_gtk_named_colours(self):
        body = "@define-color brand #3584e4;\n.a { color: @accent_color; }\n@media (prefers-color-scheme: dark) { .b { color: var(--x); } }\n"
        self.assertEqual(self.css(body), [(1, "COLOR-02"), (2, "COLOR-02")])

    def test_font_sizes(self):
        self.assertEqual(self.css(".a { font-size: 20px; }\n.b { font-weight: 800; }\n"), [(1, "TYPE-01"), (2, "TYPE-01")])
        self.assertEqual(blp(css, 'Label {\n  attributes { scale: 1.4; }\n}\nLabel { styles ["title-1"] }\n'), [(4, "TYPE-01")])


APP = "org.example.App"
FULL = {
    "src/window.blp": BLP + 'Adw.ApplicationWindow { title: _("App"); }\n',
    "src/main.rs": 'let app = adw::Application::builder().application_id("org.example.App").build();\n'
                   'gettextrs::bindtextdomain(GETTEXT_PACKAGE, LOCALEDIR);\nlet about = adw::AboutDialog::new();\n'
                   'settings.bind("window-width", &w, "default-width").build();\nlet s = adw::ShortcutsDialog::new();\n',
    f"data/{APP}.desktop.in": "[Desktop Entry]\n",
    f"data/{APP}.metainfo.xml.in": f'<component type="desktop-application"><id>{APP}</id></component>\n',
    f"data/icons/hicolor/scalable/apps/{APP}.svg": "<svg/>",
    f"data/icons/hicolor/symbolic/apps/{APP}-symbolic.svg": "<svg/>",
}


class IntegrationTest(unittest.TestCase):
    def ids(self, files):
        return sorted({rule for _, rule in rules(integration, files)})

    def test_complete_project_is_clean(self):
        self.assertEqual(self.ids(FULL), [])

    def test_bare_project(self):
        self.assertEqual(self.ids({"src/window.blp": FULL["src/window.blp"]}),
                         ["ADW-03", "APP-01", "APP-02", "APP-04", "APP-05", "APP-06", "APP-07", "APP-08", "APP-09"])

    def test_not_a_gtk4_project(self):
        self.assertEqual(self.ids({"main.py": "print('hi')\n"}), [])

    def test_app_id_mismatch(self):
        files = dict(FULL)
        files[f"data/{APP}.metainfo.xml.in"] = '<component>\n<id>org.example.Other</id></component>\n'
        files["data/app.desktop"] = ""
        self.assertEqual(rules(integration, files), [(1, "APP-03"), (2, "APP-03")])


GOOD_META = f"""<component type="desktop-application">
  <id>{APP}</id>
  <name>Devices</name>
  <summary>Allow and block USB devices</summary>
  <developer id="org.example"><name>Example</name></developer>
  <launchable type="desktop-id">{APP}.desktop</launchable>
  <url type="homepage">https://example.org</url>
  <url type="bugtracker">https://example.org/issues</url>
  <url type="vcs-browser">https://example.org/code</url>
  <screenshots><screenshot type="default"><image>https://example.org/1.png</image></screenshot></screenshots>
  <branding><color type="primary" scheme_preference="light">#ffffff</color><color type="primary" scheme_preference="dark">#000000</color></branding>
  <content_rating type="oars-1.1"/>
  <releases><release version="1.0" date="2026-01-01"/></releases>
</component>
"""


class MetainfoTest(unittest.TestCase):
    def test_complete_metainfo_is_clean(self):
        self.assertEqual(rules(metainfo, {f"data/{APP}.metainfo.xml.in": GOOD_META}), [])

    def test_empty_metainfo(self):
        found = rules(metainfo, {f"data/{APP}.metainfo.xml": f"<component>\n<id>{APP}</id>\n</component>\n"})
        self.assertEqual(sorted({r for _, r in found}), ["META-01", "META-02", "META-03", "META-04", "META-05", "META-07", "META-08"])

    def test_summary(self):
        meta = GOOD_META.replace("Allow and block USB devices", "Devices is an app to allow and block USB devices.")
        found = rules(metainfo, {f"data/{APP}.metainfo.xml": meta})
        self.assertEqual(found, [(4, "META-06")] * 3)


class QuotesTest(unittest.TestCase):
    def test_normalize_drops_markup(self):
        page = "Use :ref:`header capitalization <header-capitalization>`, for ``GtkButton`` and “quotes”."
        self.assertIn(quotes.normalize('Use header capitalization, for GtkButton and "quotes".'), quotes.normalize(page))

    def test_sphinx_pages_resolve_to_their_source(self):
        self.assertEqual(gnomepage.resolve("https://developer.gnome.org/hig/patterns/feedback/toasts.html"),
                         ("https://developer.gnome.org/hig/_sources/patterns/feedback/toasts.rst.txt", False))
        self.assertEqual(gnomepage.resolve("hig/guidelines/keyboard"),
                         ("https://developer.gnome.org/hig/_sources/guidelines/keyboard.rst.txt", False))
        self.assertEqual(gnomepage.resolve("https://docs.gtk.org/gtk4/class.Dialog.html"), ("https://docs.gtk.org/gtk4/class.Dialog.html", True))


if __name__ == "__main__":
    unittest.main()
