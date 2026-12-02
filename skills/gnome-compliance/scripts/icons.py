#!/usr/bin/env python3
"""UI icons that are not symbolic.

  ICON-01  an icon name on a widget, menu item or in code
           (`icon-name`, `*-icon-name`, menu `icon`, `set_icon_name()`,
           `from_icon_name()`, `icon_name=`) that does not end in `-symbolic`

The app's own icon (a reverse-DNS name such as `org.example.App`) passes, as
does a value on a line whose comment, or the comment lines directly above,
say `why:`.

    icons.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

ICON_PROP = re.compile(r"^(?:icon-name|[\w-]+-icon-name|icon)$")
CODE = re.compile(r"""(?:\bset_\w*icon_name|\bfrom_icon_name|\bnew_from_icon_name|\bicon_name|\biconName|\bset_icon_name)\s*(?:[(=:]\s*)(?:Some\s*\(\s*)?["']([^"'\n]+)["']""")


def flagged(name):
    name = name.strip()
    if not name or "/" in name or "@" in name or name.endswith("-symbolic"):
        return False
    return not re.fullmatch(r"[A-Za-z][\w-]*(?:\.[A-Za-z_][\w-]*){2,}(?:\.Devel|\.Source)?", name)  # the app icon


def scan(paths):
    report = ui.Report()
    for src in ui.sources(paths):
        for w in src.widgets():
            if w.type in ("AdwAboutDialog", "GtkAboutDialog", "AdwAboutWindow"):
                continue  # application-icon is the full-colour app icon
            for name, p in w.props.items():
                if ICON_PROP.match(name) and p.text and flagged(p.text) and not src.documented(p.line):
                    report.add(src.path, p.line, "ICON-01", f'{name} "{p.text}" is not symbolic; use "{p.text}-symbolic"')
    for path in ui.code_files(paths):
        raw = ui.read(path)
        code = ui.strip_code(raw)
        lines = raw.split("\n")
        for m in CODE.finditer(code):
            line = ui.line_of(code, m.start())
            if flagged(m.group(1)) and not ui.documented(lines, line):
                report.add(path, line, "ICON-01", f'icon "{m.group(1)}" is not symbolic; use "{m.group(1)}-symbolic"')
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
