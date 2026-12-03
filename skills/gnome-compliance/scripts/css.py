#!/usr/bin/env python3
"""App CSS and label attributes that bypass libadwaita's variables and
typography classes.

  COLOR-01  a literal colour (#hex, rgb()/hsl()/oklch()..., a named colour)
            in a declaration; a value that sets a CSS custom property
            (`--accent-bg-color: #e01b24`, how an app overrides the accent
            colour) passes, as do transparent and currentColor
  COLOR-02  a GTK named colour (`@accent_bg_color`) or `@define-color`
  TYPE-01   `font-size` or `font-weight` in CSS, or Pango `size`, `scale`,
            `weight` attributes on a label in `.ui`/Blueprint

A line whose comment, or the comment lines directly above, say `why:` passes.

    css.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

NAMED = {"red", "green", "blue", "black", "white", "gray", "grey", "yellow", "orange", "purple", "cyan", "magenta", "pink",
         "brown", "navy", "teal", "lime", "maroon", "olive", "silver", "darkgray", "lightgray", "darkgrey", "lightgrey"}
LITERAL = re.compile(r"#[0-9A-Fa-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(\s*[\d.]|\b(" + "|".join(sorted(NAMED)) + r")\b", re.I)
AT_RULES = {"media", "import", "keyframes", "font-face", "supports", "layer", "define-color", "charset", "namespace", "page", "container", "property"}
NAMED_REF = re.compile(r"@([a-z][\w-]*)")
DECL = re.compile(r"([\w-]+)\s*:\s*([^;{}]*)")


def strip_css(text):
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)


def scan(paths):
    report = ui.Report()
    for path in ui.files(paths, (".css",)):
        if ui.is_test(path):
            continue
        raw = ui.read(path)
        code = strip_css(raw)
        lines = raw.split("\n")

        def add(offset, rule, msg):
            line = ui.line_of(code, offset)
            if not ui.documented(lines, line):
                report.add(path, line, rule, msg)

        for m in re.finditer(r"@define-color\b", code):
            add(m.start(), "COLOR-02", "`@define-color`; declare a CSS variable (`--my-color: ...`) instead")
        for m in DECL.finditer(code):
            prop, value = m.group(1), m.group(2)
            if code[max(0, m.start() - 1):m.start()] == "-" or prop.startswith("--"):
                continue  # overriding a variable is the documented way to change a colour
            if prop in ("font-size", "font-weight"):
                add(m.start(), "TYPE-01", f"`{prop}: {value.strip()}`; use a typography style class (.title-1, .heading, .caption, ...)")
                continue
            lit = LITERAL.search(value)
            if lit:
                add(m.start(2) + lit.start(), "COLOR-01", f"literal colour in `{prop}: {value.strip()}`; use a libadwaita CSS variable (var(--accent-bg-color), ...)")
            for ref in NAMED_REF.finditer(value):
                if ref.group(1) not in AT_RULES:
                    add(m.start(2) + ref.start(), "COLOR-02", f"GTK named colour `@{ref.group(1)}`; use var(--{ref.group(1).replace('_', '-')})")
    for src in ui.sources(paths):
        for w in src.widgets():
            for name in ("size", "scale", "weight", "absolute-size", "font-desc"):
                p = w.attributes.get(name)
                if p and not src.documented(p.line):
                    report.add(src.path, p.line, "TYPE-01", f"Pango `{name}` attribute on {w.type}; use a typography style class (.title-1, .heading, ...)")
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
