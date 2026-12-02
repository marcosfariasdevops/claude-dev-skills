#!/usr/bin/env python3
"""Deprecated widgets and style classes, and window sizes that break adaptive
layouts, in `.ui` and Blueprint files (and, for deprecated widgets and style
classes, in C, Rust, Python, Vala and JavaScript code).

  ADW-01    a GTK widget deprecated in GTK 4 (GtkDialog, GtkTreeView, ...)
  ADW-02    a deprecated libadwaita widget (AdwLeaflet, AdwMessageDialog, ...)
  STYLE-12  a deprecated libadwaita style class (.dim-label, .large-title, ...)
  ADAPT-01  an AdwNavigationSplitView or AdwOverlaySplitView in a project
            with no AdwBreakpoint anywhere
  ADAPT-02  a window whose default size is larger than 1024×600
  ADAPT-03  a width-request above 360 (any widget) or a window
            height-request above 294

A line whose comment, or the comment lines directly above, say `why:` passes.

    widgets.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

GTK = {
    "Dialog": "AdwDialog or AdwAlertDialog",
    "MessageDialog": "AdwAlertDialog",
    "InfoBar": "AdwBanner",
    "Statusbar": "AdwToast or AdwBanner",
    "TreeView": "GtkListView or GtkColumnView",
    "IconView": "GtkGridView",
    "ComboBox": "GtkDropDown or AdwComboRow",
    "ComboBoxText": "GtkDropDown or AdwComboRow",
    "EntryCompletion": "a GtkSearchEntry with a list of matches",
    "FileChooserDialog": "GtkFileDialog",
    "FileChooserWidget": "GtkFileDialog",
    "FileChooserNative": "GtkFileDialog",
    "ColorChooserDialog": "GtkColorDialog",
    "FontChooserDialog": "GtkFontDialog",
    "AppChooserDialog": "GtkUriLauncher or GtkFileLauncher",
    "Assistant": "an AdwNavigationView of pages",
    "LockButton": "a GPermission check in the UI",
    "StyleContext": "CSS classes and gtk_style_context_add_provider_for_display() (still supported)",
    "ShortcutsWindow": "AdwShortcutsDialog",
}
ADW = {
    "Leaflet": "AdwNavigationSplitView or AdwNavigationView",
    "LeafletPage": "AdwNavigationPage",
    "Flap": "AdwOverlaySplitView",
    "Squeezer": "AdwBreakpoint",
    "SqueezerPage": "AdwBreakpoint",
    "ViewSwitcherTitle": "AdwViewSwitcher with an AdwBreakpoint",
    "MessageDialog": "AdwAlertDialog",
    "PreferencesWindow": "AdwPreferencesDialog",
    "AboutWindow": "AdwAboutDialog",
}
STYLE = {
    "dim-label": ".dimmed",
    "large-title": ".title-1",
    "app-notification": "AdwToastOverlay",
    "opaque": ".suggested-action with an overridden accent colour",
    "sidebar": ".navigation-sidebar on the list",
    "content": ".boxed-list",
}


def code_patterns(names, ns, c_prefix):
    alt = "|".join(sorted(names, key=len, reverse=True))
    snake = "|".join(sorted((re.sub(r"(?<!^)(?=[A-Z])", "_", n).lower() for n in names), key=len, reverse=True))
    return re.compile(
        rf"\b(?:{ns}\.|{ns.lower()}4?::|{ns}(?=(?:{alt})\b))(?P<name>{alt})\b(?!\w)"  # Gtk.Dialog, gtk::Dialog, GtkDialog
        rf"|\b{c_prefix}_(?P<snake>{snake})_new\b")


GTK_CODE = code_patterns(GTK, "Gtk", "gtk")
ADW_CODE = code_patterns(ADW, "Adw", "adw")
CSS_CALL = re.compile(r"""(?:add_css_class|add_class|css_classes|cssClasses|set_css_classes)\b[^;\n]*?["']({})["']""".format(
    "|".join(k for k in STYLE if k not in ("content", "sidebar"))))
BREAKPOINT = re.compile(r"\bAdwBreakpoint\b|\bAdw\.Breakpoint\b|\badw::Breakpoint\b|\badw_breakpoint_new\b|\bBreakpoint\s*\{")
WINDOWS = ("Window", "ApplicationWindow")


def from_code(name, snake, table):
    if name:
        return name
    return next(k for k in table if re.sub(r"(?<!^)(?=[A-Z])", "_", k).lower() == snake)


def scan(paths):
    report = ui.Report()
    split_views, has_breakpoint = [], False
    for src in ui.sources(paths):
        has_breakpoint |= bool(BREAKPOINT.search(src.raw))
        for w in src.widgets():
            if src.documented(w.line):
                continue
            ns, name = w.type[:3], w.type[3:]
            if ns == "Gtk" and name in GTK:
                report.add(src.path, w.line, "ADW-01", f"{w.type} is deprecated; use {GTK[name]}")
            elif ns == "Adw" and name in ADW:
                report.add(src.path, w.line, "ADW-02", f"{w.type} is deprecated; use {ADW[name]}")
            if w.type in ("AdwNavigationSplitView", "AdwOverlaySplitView"):
                split_views.append((src.path, w.line, w.type))
            for cls, line in w.classes:
                if src.documented(line):
                    continue
                if cls == "flat" and w.is_a("HeaderBar"):
                    report.add(src.path, line, "STYLE-12", "`.flat` on a header bar is deprecated; use AdwToolbarView")
                elif cls in STYLE and (cls not in ("content", "sidebar") or w.is_a("ListBox", "ListView") or cls == "sidebar"):
                    report.add(src.path, line, "STYLE-12", f"`.{cls}` is deprecated; use {STYLE[cls]}")
            window = w.is_a(*WINDOWS) and w.parent is None
            dw, dh = (w.props.get(k).number() if k in w.props else None for k in ("default-width", "default-height"))
            if window and ((dw or 0) > 1024 or (dh or 0) > 600):
                line = w.props["default-width" if (dw or 0) > 1024 else "default-height"].line
                report.add(src.path, line, "ADAPT-02", f"default size {dw or 0:g}×{dh or 0:g} does not fit a 1024×600 display")
            rw = w.props["width-request"].number() if "width-request" in w.props else None
            rh = w.props["height-request"].number() if "height-request" in w.props else None
            if rw and rw > 360:
                report.add(src.path, w.props["width-request"].line, "ADAPT-03", f"width-request {rw:g} keeps the window wider than 360px")
            if window and rh and rh > 294:
                report.add(src.path, w.props["height-request"].line, "ADAPT-03", f"window height-request {rh:g} keeps it taller than 294px")
    for path in ui.code_files(paths):
        raw = ui.read(path)
        code = ui.strip_code(raw)
        lines = raw.split("\n")
        has_breakpoint |= bool(BREAKPOINT.search(code))
        for pattern, table, rule, ns in ((GTK_CODE, GTK, "ADW-01", "Gtk"), (ADW_CODE, ADW, "ADW-02", "Adw")):
            seen = set()
            for m in pattern.finditer(code):
                line = ui.line_of(code, m.start())
                name = from_code(m.group("name"), m.group("snake"), table)
                if name == "StyleContext" and re.match(r"\s*(?:\.|::)(?:add|remove)_provider_for_display", code[m.end():]):
                    continue  # the static functions are not deprecated
                if (line, name) in seen or ui.documented(lines, line):
                    continue
                seen.add((line, name))
                report.add(path, line, rule, f"{ns}{name} is deprecated; use {table[name]}")
        for m in CSS_CALL.finditer(code):
            line = ui.line_of(code, m.start())
            if not ui.documented(lines, line):
                report.add(path, line, "STYLE-12", f"`.{m.group(1)}` is deprecated; use {STYLE[m.group(1)]}")
    if not has_breakpoint:
        for path, line, kind in split_views:
            report.add(path, line, "ADAPT-01", f"{kind} but no AdwBreakpoint in the project collapses it on narrow windows")
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
