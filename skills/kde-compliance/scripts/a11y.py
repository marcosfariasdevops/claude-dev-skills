#!/usr/bin/env python3
"""Icon-only buttons in QML without text or a tooltip.

A Button, ToolButton or RoundButton is icon-only when its `display` is
`AbstractButton.IconOnly`, or when it sets an icon and no text. A RoundButton
is always icon-only. A button bound to an `action` takes its text and tooltip
from the action and passes. A Kirigami.Action with `displayHint` IconOnly
counts too.

  A11Y-01  no `text`: screen readers have nothing to read (Accessible.name
           alone does not satisfy the HIG, which asks for text)
  A11Y-02  no ToolTip (attached `ToolTip.*` or a child ToolTip), or a
           `ToolTip.visible` binding that does not show it on `visualFocus`

    a11y.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

BUTTONS = {"Button", "ToolButton", "RoundButton"}


def tooltip(o, objs):
    names = [n for n in o.attrs if re.match(r"(?:\w+\.)?ToolTip\.", n)]
    child = any(o.open < x.start < o.end and x.short() == "ToolTip" for x in objs)
    return names, child


def scan(paths):
    report = qml.Report()
    for path in qml.qml_files(paths):
        src = qml.Source(path)
        objs = src.objects
        for o in objs:
            short = o.short()
            if short == "Action" and "IconOnly" in (o.value("displayHint") or "") and not o.has("text"):
                report.add(path, src.line(o.start), "A11Y-01", "icon-only Kirigami.Action without text; set text, the display hint hides it")
                continue
            if short not in BUTTONS or o.has("action"):
                continue
            icon_only = "IconOnly" in (o.value("display") or "") or short == "RoundButton" or (
                o.has("icon.name", "icon.source") and not o.has("text"))
            if not icon_only:
                continue
            line = src.line(o.start)
            if not o.has("text"):
                report.add(path, line, "A11Y-01", f"icon-only {short} without text; set text and hide it with display: AbstractButton.IconOnly")
            names, child = tooltip(o, objs)
            if not names and not child:
                report.add(path, line, "A11Y-02", f"icon-only {short} without a ToolTip")
            else:
                vis = [n for n in names if n.endswith("ToolTip.visible")]
                if vis and "visualFocus" not in (o.value(vis[0]) or ""):
                    report.add(path, src.line(o.attrs[vis[0]][0]), "A11Y-02", "tooltip does not show on visualFocus; bind ToolTip.visible to hovered || visualFocus")
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
