#!/usr/bin/env python3
"""Platform integration of a GTK 4 / libadwaita app, checked over the whole
project.

Runs only when the project is a GTK 4 app: a `.blp` file, a `.ui` file that
requires GTK 4 or uses Adw widgets, or code or build files that use gtk4 or
libadwaita. Most findings are about the project as a whole and have no file
or line. It searches every source, build and data file:

  APP-01  no `.desktop` file (or `.desktop.in` template)
  APP-02  no AppStream `.metainfo.xml` (or `.appdata.xml`, or a template)
  APP-03  the desktop file is not named after a reverse-DNS app ID, or the
          metainfo `<id>` differs from it (reported on the metainfo file)
  APP-04  no full-colour scalable app icon (`<app-id>.svg`, or an SVG under
          `scalable/apps`)
  APP-05  no symbolic app icon (`<app-id>-symbolic.svg`, or an SVG under
          `symbolic/apps`)
  APP-06  no About dialog (`AdwAboutDialog`, `GtkAboutDialog`, ...)
  APP-07  translatable strings, but no gettext setup (`bindtextdomain`,
          `textdomain`, `gettext.install`, Meson `i18n.gettext`)
  APP-08  nothing saves the window size (`window-width`, `window-height`,
          `window-maximized` keys, or a `save_window_state`-like helper)
  APP-09  no keyboard shortcuts dialog (`AdwShortcutsDialog`, a
          `shortcuts-dialog`/`help-overlay` file, `GtkShortcutsWindow`)
  ADW-03  libadwaita is used but neither `AdwApplication` nor `adw_init()`
          appears

    integration.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

DATA = (".ui", ".blp", ".build", ".txt", ".toml", ".in", ".json", ".yml", ".yaml", ".xml", ".desktop", ".gschema.xml", ".svg", ".meson", ".options", ".css")
APP_ID = re.compile(r"[A-Za-z][\w-]*(?:\.[A-Za-z_][\w-]*){2,}")
GTK4 = re.compile(r"<requires lib=\"gtk\" version=\"4|class=\"Adw|\bgtk4\b|\blibadwaita\b|dependency\(\s*'gtk4'|require_version\(\s*['\"]Gtk['\"],\s*['\"]4"
                  r"|imports\.gi\.Adw|from gi\.repository import [^\n]*\bAdw\b|gi://Adw|gi://Gtk\?version=4|<adwaita\.h>|\busing Adw\b")
ADW = re.compile(r"\bAdw[A-Z]\w+|\bAdw\.\w+|\badw::|\badw_\w+|libadwaita|gi://Adw|\bimport[^\n]*\bAdw\b")
STRIP = re.compile(r"(?:\.in)+$")


def project_name(name):
    """`org.example.App.desktop.in.in` -> `org.example.App`."""
    name = STRIP.sub("", name)
    return re.sub(r"\.(?:desktop|metainfo\.xml|appdata\.xml)$", "", name)


def scan(paths):
    report = ui.Report()
    names, blobs, gtk4, uses_adw, translatable = [], [], False, False, False
    desktop, metainfo, svgs = [], [], []
    for path in ui.files(paths, ui.CODE + DATA):
        base = os.path.basename(path)
        rel = path.replace(os.sep, "/")
        if base.endswith(".svg"):
            svgs.append(rel)
            continue
        if base.endswith(".txt") and base != "CMakeLists.txt":
            continue
        text = ui.read(path)
        names.append(base)
        blobs.append(text)
        gtk4 |= base.endswith(".blp") or bool(GTK4.search(text))
        if base.endswith((".ui", ".blp")) or base.endswith(ui.CODE):
            uses_adw |= bool(ADW.search(text))
            translatable |= bool(re.search(r"translatable=\"(?:yes|true|1)\"|\b_\(\s*\"|\bC_\(|\bgettext\s*!?\(|\bi18n\s*!?\(", text))
        if re.search(r"\.desktop(?:\.in)*$", base):
            desktop.append(path)
        if re.search(r"\.(?:metainfo|appdata)\.xml(?:\.in)*$", base):
            metainfo.append((path, text))
    if not gtk4:
        return report
    blob = "\n".join(blobs)

    def missing(rule, pattern, message):
        if not re.search(pattern, blob):
            report.add("", 0, rule, message)

    app_id = None
    if not desktop:
        report.add("", 0, "APP-01", "no .desktop file; ship <app-id>.desktop")
    for path in desktop:
        name = project_name(os.path.basename(path))
        if "@" in name:
            continue  # a template named by the build
        if APP_ID.fullmatch(name):
            app_id = app_id or name
        else:
            report.add(path, 1, "APP-03", f"desktop file `{os.path.basename(path)}` is not named after a reverse-DNS app ID")
    if not metainfo:
        report.add("", 0, "APP-02", "no AppStream metainfo; ship <app-id>.metainfo.xml")
    for path, text in metainfo:
        m = re.search(r"<id>\s*([^<\s]+)\s*</id>", text)
        if not m or "@" in m.group(1):
            continue
        mid = re.sub(r"\.desktop$", "", m.group(1))
        app_id = app_id or (mid if APP_ID.fullmatch(mid) else None)
        if desktop and app_id and mid != app_id and not any("@" in os.path.basename(d) for d in desktop):
            report.add(path, ui.line_of(text, m.start()), "APP-03", f"metainfo id `{m.group(1)}` differs from the desktop file's `{app_id}`")
        elif not APP_ID.fullmatch(mid):
            report.add(path, ui.line_of(text, m.start()), "APP-03", f"metainfo id `{m.group(1)}` is not a reverse-DNS app ID")
    stems = {re.sub(r"\.svg(?:\.in)?$", "", os.path.basename(s)) for s in svgs}
    if not any(s for s in svgs if "scalable/apps" in s and not s.endswith("-symbolic.svg")) and not (app_id and app_id in stems):
        report.add("", 0, "APP-04", f"no scalable app icon; ship hicolor/scalable/apps/{app_id or '<app-id>'}.svg")
    if not any(s for s in svgs if "symbolic/apps" in s) and not (app_id and f"{app_id}-symbolic" in stems):
        report.add("", 0, "APP-05", f"no symbolic app icon; ship hicolor/symbolic/apps/{app_id or '<app-id>'}-symbolic.svg")
    missing("APP-06", r"About(?:Dialog|Window)|about_dialog|show_about|about-dialog", "no About dialog (AdwAboutDialog)")
    if translatable:
        missing("APP-07", r"\bbindtextdomain\b|\btextdomain\s*!?\(|gettext\.install|\bi18n\.gettext\b|\bGETTEXT_PACKAGE\b",
                "strings are marked for translation but gettext is never set up (bindtextdomain/textdomain, i18n.gettext in Meson)")
    missing("APP-08", r"\bwindow[-_](?:width|height|size|maximized|state|geometry)\b|\bsave[-_]?window|\bWindowState\b",
            "the window size is not saved and restored (GSettings window-width/window-height/window-maximized)")
    missing("APP-09", r"ShortcutsDialog|shortcuts[-_]dialog|ShortcutsWindow|help[-_]overlay", "no keyboard shortcuts dialog (AdwShortcutsDialog, Ctrl+?)")
    if uses_adw:
        missing("ADW-03", r"\bAdwApplication\b|\bAdw\.Application\b|\badw::Application\b|\badw_application_new\b|\badw_init\b|\bAdw\.init\b|\badw::init\b|\blibadwaita::Application\b",
                "libadwaita is used but the app is neither an AdwApplication nor calls adw_init()")
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
