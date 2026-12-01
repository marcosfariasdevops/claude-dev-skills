#!/usr/bin/env python3
"""Hard-coded design values in QML instead of Kirigami units and theme.

Flags, as an attribute whose value is a bare number or colour literal:
  SPACE-01  spacing, margins, padding in pixels; use Kirigami.Units.smallSpacing,
            mediumSpacing, largeSpacing (0 passes)
  SPACE-02  width/height (implicit, minimum, maximum, preferred, Layout.*) in
            pixels; use multiples of Kirigami.Units.gridUnit (0, 1 and 2 pass:
            separators and hairlines)
  SPACE-03  radius in pixels; use Kirigami.Units.cornerRadius (0 passes)
  ICON-01   icon.width/icon.height, or the size of a Kirigami.Icon, in pixels;
            use Kirigami.Units.iconSizes
  COLOR-01  "#rrggbb", Qt.rgba/rgb/hsla/hsva/darker/lighter of a literal, or a
            named colour string; use Kirigami.Theme ("transparent" passes)
  MOTION-01 duration in milliseconds on an animation; use Kirigami.Units
            durations
  TYPE-02   font.pixelSize / font.pointSize literals; use Kirigami.Heading or
            Kirigami.Theme fonts

A value on a line whose comment, or the comment lines directly above, say
`why:` passes (a documented exception).

    tokens.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
SPACING = re.compile(r"(?:^|\.)(?:spacing|rowSpacing|columnSpacing|margins|leftMargin|rightMargin|topMargin|bottomMargin|"
                     r"padding|leftPadding|rightPadding|topPadding|bottomPadding|horizontalPadding|verticalPadding)$")
SIZE = re.compile(r"^(?:Layout\.)?(?:width|height|implicitWidth|implicitHeight|minimumWidth|minimumHeight|maximumWidth|"
                  r"maximumHeight|preferredWidth|preferredHeight)$")
COLOR_ATTR = re.compile(r"(?:^|\.)(?:color|\w+Color)$")
NAMED = {"red", "green", "blue", "black", "white", "gray", "grey", "yellow", "orange", "purple", "cyan", "magenta",
         "pink", "brown", "darkgray", "lightgray", "darkgrey", "lightgrey", "navy", "teal", "lime", "maroon", "olive", "silver"}
HEX = re.compile(r"[\"']#[0-9A-Fa-f]{3,8}[\"']")
QTCOLOR = re.compile(r"\bQt\.(?:rgba|rgb|hsla|hsva)\s*\(\s*[\d.]")


def scan(paths):
    report = qml.Report()
    for path in qml.qml_files(paths):
        src = qml.Source(path)
        for o in src.objects:
            icon = o.short() == "Icon"
            for name, (a, b) in o.attrs.items():
                value = src.text[a:b].strip()
                line = src.line(a)
                number = NUMBER.fullmatch(value)
                n = float(value) if number else None
                if number and n != 0 and SPACING.search(name):
                    report.add(path, line, "SPACE-01", f"`{name}: {value}`; use Kirigami.Units.smallSpacing, mediumSpacing or largeSpacing")
                elif number and (name in ("icon.width", "icon.height") or (icon and SIZE.match(name))):
                    report.add(path, line, "ICON-01", f"`{name}: {value}`; use Kirigami.Units.iconSizes")
                elif number and abs(n) > 2 and SIZE.match(name):
                    report.add(path, line, "SPACE-02", f"`{name}: {value}`; size in multiples of Kirigami.Units.gridUnit")
                elif number and n != 0 and name.endswith("radius") and name != "blur.radius":
                    report.add(path, line, "SPACE-03", f"`{name}: {value}`; use Kirigami.Units.cornerRadius")
                elif number and n >= 10 and name == "duration":
                    report.add(path, line, "MOTION-01", f"`duration: {value}`; use Kirigami.Units.shortDuration, longDuration, ...")
                elif number and name in ("font.pixelSize", "font.pointSize"):
                    report.add(path, line, "TYPE-02", f"`{name}: {value}`; use Kirigami.Heading or Kirigami.Theme.defaultFont/smallFont")
        # colours: anywhere in the file (bindings, JS, gradients)
        seen = set()
        for pattern in (HEX, QTCOLOR):
            for m in pattern.finditer(src.text):
                line = src.line(m.start())
                if line not in seen and not qml.documented(src, m.start()):
                    seen.add(line)
                    report.add(path, line, "COLOR-01", f"literal colour `{m.group(0).rstrip('( ')}`; use a Kirigami.Theme colour")
        for o in src.objects:
            for name, (a, b) in o.attrs.items():
                lit = qml.literal(src.text[a:b])
                if lit and COLOR_ATTR.search(name) and lit.lower() in NAMED and src.line(a) not in seen and not qml.documented(src, a):
                    report.add(path, src.line(a), "COLOR-01", f"named colour `{name}: \"{lit}\"`; use a Kirigami.Theme colour")
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
