#!/usr/bin/env python3
"""Component choices in QML that the HIG asks to make differently.

  DIALOG-01  QtQuick.Controls Dialog or QtQuick.Dialogs MessageDialog; use
             Kirigami.Dialog, PromptDialog or MenuDialog (FileDialog passes)
  VIEW-01    an input control inside a Kirigami.OverlaySheet; use a dialog
  BUTTON-01  checkable: true on a Button, ToolButton or RoundButton
  LINK-01    a pointing-hand cursor that is not on a link (a binding that reads
             `hoveredLink` or `link` passes)
  NAV-01     a Kirigami.NavigationTabBar with more than five actions
  KEY-01     Meta in an app shortcut
  KEY-02     a shortcut that is a bare function key ("F5")
  ICON-02    icon.source (or a Kirigami.Icon source) that is a file, not a theme name
  NOTIFY-01  a SystemTrayIcon

    components.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

INPUTS = {"TextField", "TextArea", "ComboBox", "SpinBox", "CheckBox", "Switch", "RadioButton", "Slider",
          "PasswordField", "SearchField", "ActionTextField", "DateTimeEdit"}
BUTTONS = {"Button", "ToolButton", "RoundButton"}
SHORTCUT = re.compile(r"^(?:\w+\.)?(?:shortcut|sequence|sequences|alternateShortcut)$")
FILE = re.compile(r"^(?:qrc:|file:|:/|\.{0,2}/)|\.(?:svg|svgz|png|jpe?g|ico)$", re.I)


def kirigami_unaliased(src):
    return bool(re.search(r"^\s*import\s+org\.kde\.kirigami(?:\s+[\d.]+)?\s*$", src.code, re.M))


def scan(paths):
    report = qml.Report()
    for path in qml.qml_files(paths):
        src = qml.Source(path)
        objs = src.objects
        for o in objs:
            line = src.line(o.start)
            short, prefix = o.short(), o.type.rsplit(".", 1)[0] if "." in o.type else ""
            if short == "MessageDialog" or (short == "Dialog" and prefix not in ("Kirigami",) and not (prefix == "" and kirigami_unaliased(src))):
                report.add(path, line, "DIALOG-01", f"`{o.type}`; use Kirigami.Dialog, Kirigami.PromptDialog or Kirigami.MenuDialog")
            if short == "OverlaySheet":
                inner = [x for x in objs if o.open < x.start < o.end and x.short() in INPUTS]
                if inner:
                    report.add(path, line, "VIEW-01", f"OverlaySheet holds `{inner[0].type}`; get input with a Kirigami dialog")
            if short in BUTTONS and o.value("checkable") == "true":
                report.add(path, src.line(o.attrs["checkable"][0]), "BUTTON-01", f"checkable {short}; use a Switch or CheckBox")
            if short == "NavigationTabBar" and "actions" in o.attrs:
                a, b = o.attrs["actions"]
                n = len([x for x in objs if a <= x.start < b and x.short() == "Action" and not any(y is not x and y.open < x.start < y.end and y.short() == "Action" for y in objs)])
                if n > 5:
                    report.add(path, line, "NAV-01", f"NavigationTabBar with {n} destinations; use a Kirigami.GlobalDrawer beyond five")
            if short == "SystemTrayIcon":
                report.add(path, line, "NOTIFY-01", "System Tray icon: last resort; opt-in, shown only on abnormal status with no window")
            for name, (a, b) in o.attrs.items():
                value = src.text[a:b].strip()
                if name == "cursorShape" and "PointingHandCursor" in value and not re.search(r"link", value, re.I):
                    report.add(path, src.line(a), "LINK-01", "pointing-hand cursor off a link; keep it for web-style links")
                if SHORTCUT.match(name):
                    for m in qml.STRING.finditer(value):
                        key = m.group(1) or m.group(2) or ""
                        if re.search(r"\bMeta\+", key, re.I):
                            report.add(path, src.line(a), "KEY-01", f"shortcut `{key}` uses Meta, which is for global shortcuts")
                        elif re.fullmatch(r"F\d{1,2}", key):
                            report.add(path, src.line(a), "KEY-02", f"shortcut `{key}` is a bare function key; add a modifier and use a letter")
                lit = qml.literal(value)
                if lit and (name == "icon.source" or (short == "Icon" and name == "source")) and FILE.search(lit):
                    report.add(path, src.line(a), "ICON-02", f"icon from a file `{lit}`; use icon.name with a theme icon")
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
