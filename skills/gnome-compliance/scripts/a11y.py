#!/usr/bin/env python3
"""Buttons without a name, and header bar controls without a tooltip.

  A11Y-01  an icon-only button (an icon, no label, no child label) with no
           tooltip and no accessible label or labelled-by relation
  TIP-01   a button in a header bar with no tooltip (a button A11Y-01
           already reports is left out)

A widget on a line whose comment, or the comment lines directly above, say
`why:` passes.

    a11y.py [paths...]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

BUTTONS = ("GtkButton", "GtkToggleButton", "GtkMenuButton", "AdwSplitButton", "AdwTabButton", "GtkLinkButton")


def labelled(w):
    if (w.text("label") or "").strip() or w.props.get("label", ui.Prop(None, 0)).raw not in (None, ""):
        return True
    return any(c.type in ("GtkLabel", "AdwButtonContent") or c.text("label") for c in w.children)


def has_icon(w):
    return any(k in w.props for k in ("icon-name", "gicon", "paintable")) or any(c.type == "GtkImage" for c in w.children)


def tooltip(w):
    return any(k in w.props for k in ("tooltip-text", "tooltip-markup"))


def named(w):
    return tooltip(w) or "label" in w.a11y or "labelled-by" in w.a11y


def scan(paths):
    report = ui.Report()
    for src in ui.sources(paths):
        for w in src.widgets():
            if w.type not in BUTTONS or src.documented(w.line):
                continue
            icon_only = has_icon(w) and not labelled(w)
            if icon_only and not named(w):
                report.add(src.path, w.line, "A11Y-01", f"icon-only {w.type} has no tooltip or accessible label")
            elif not tooltip(w) and any(a.is_a("HeaderBar") for a in w.ancestors()):
                report.add(src.path, w.line, "TIP-01", f"{w.type} in a header bar has no tooltip")
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
