#!/usr/bin/env python3
"""Hard-coded design values outside the theme.

Flags, in UI code that is not part of the theme:
  color     `Color(0x...)` / `Color(r, g, b)` / `Color.Red` used directly
            instead of `MaterialTheme.colorScheme.<role>`. `Color.White` and
            `Color.Black` pass: they are the usual ink on media (video,
            artwork) where no theme role applies.
  font      `fontSize = NN.sp` / `TextStyle(fontSize = ...)` instead of
            `MaterialTheme.typography.<style>`
  shape     `RoundedCornerShape(NN.dp)` instead of `MaterialTheme.shapes.<size>`
  motion    `tween(NNN)` / `durationMillis = NNN` instead of motion tokens
            (`MaterialTheme.motionScheme`, `MotionTokens`)

Theme files are exempt: a file under a `theme` package or directory, or
named Color.kt, Type.kt, Shape.kt, Theme.kt, Motion.kt, Tokens.kt.

    tokens.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import kt

THEME_FILE = re.compile(r"(^|/)(theme|designsystem|tokens)(/|$)|(^|/)(Color|Colors|Type|Typography|Shape|Shapes|Theme|Motion|Tokens)\.kt$", re.I)
ALLOWED_COLORS = {"Color.Transparent", "Color.Unspecified"}

CHECKS = [
    ("color", re.compile(r"\bColor\s*\(\s*(?:0x[0-9A-Fa-f]+|\d+\s*,)"), "literal colour; read a role from MaterialTheme.colorScheme"),
    ("color", re.compile(r"\bColor\.(?:Red|Green|Blue|Gray|LightGray|DarkGray|Yellow|Cyan|Magenta)\b"), "named colour; read a role from MaterialTheme.colorScheme"),
    ("font", re.compile(r"\b(?:fontSize|lineHeight|letterSpacing)\s*=\s*[\d.]+\s*\.\s*(?:sp|em)\b"), "literal type size; use a MaterialTheme.typography style"),
    ("shape", re.compile(r"\b(?:RoundedCornerShape|CutCornerShape)\s*\(\s*(?:\d+(?:\.\d+)?\s*\.\s*dp|\d+(?:\.\d+)?f?\s*\))"), "literal corner size; use MaterialTheme.shapes"),
    ("motion", re.compile(r"\b(?:tween|keyframes|snap)\s*\(\s*(?:durationMillis\s*=\s*)?\d{2,}"), "literal duration; use the theme's motion scheme or motion tokens"),
    ("motion", re.compile(r"\bdurationMillis\s*=\s*\d{2,}"), "literal duration; use the theme's motion scheme or motion tokens"),
]

RULES = {"color": "COLOR-01", "font": "TYPE-01", "shape": "SHAPE-01", "motion": "MOTION-01"}


def scan(paths):
    report = kt.Report()
    for path in kt.kotlin_files(paths):
        rel = path.replace(os.sep, "/")
        if kt.is_test(path) or THEME_FILE.search(rel):
            continue
        text = kt.strip(kt.read(path))
        if "@Composable" not in text and "Modifier" not in text:
            continue
        for name, pattern, message in CHECKS:
            for m in pattern.finditer(text):
                if m.group(0) in ALLOWED_COLORS:
                    continue
                report.add(path, kt.line_of(text, m.start()), RULES[name], f"[{name}] {message}: `{m.group(0).strip()}`")
    # one finding per line and check
    report.findings = sorted(set(report.findings))
    return report


def main(argv):
    return scan(kt.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
