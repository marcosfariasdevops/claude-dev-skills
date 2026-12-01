#!/usr/bin/env python3
"""QML coding conventions.

  QML-01  a versioned import (`import QtQuick 2.15`); Qt 6 drops versions
  QML-02  `id` is not the first attribute of its object
  QML-03  a delegate reads `model.role` or `modelData` without declaring it as
          a `required property`
  QML-04  `org.kde.kirigami` not imported `as Kirigami`, or `QtQuick.Controls`
          not imported `as QQC2` (or `as Controls`)

    conventions.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

VERSIONED = re.compile(r"^[ \t]*import[ \t]+([A-Za-z][\w.]*)[ \t]+\d+(?:\.\d+)?", re.M)
IMPORT = re.compile(r"^[ \t]*import[ \t]+(org\.kde\.kirigami|QtQuick\.Controls)\b(?![\w.])(?:[ \t]+[\d.]+)?(?:[ \t]+as[ \t]+(\w+))?", re.M)
ALIASES = {"org.kde.kirigami": ("Kirigami",), "QtQuick.Controls": ("QQC2", "Controls")}


def delegates(src):
    """Objects that are the value of a `delegate` attribute."""
    for o in src.objects:
        if "delegate" in o.attrs:
            a, b = o.attrs["delegate"]
            for x in src.objects:
                if a <= x.start < b and not any(y is not x and a <= y.start < x.start and y.open < x.start < y.end for y in src.objects):
                    yield x


def scan(paths):
    report = qml.Report()
    for path in qml.qml_files(paths):
        src = qml.Source(path)
        for m in VERSIONED.finditer(src.code):
            report.add(path, src.line(m.start()), "QML-01", f"versioned import `{m.group(0).strip()}`; drop the version (Qt 6)")
        for m in IMPORT.finditer(src.code):
            if m.group(2) not in ALIASES[m.group(1)]:
                want = ALIASES[m.group(1)][0]
                report.add(path, src.line(m.start()), "QML-04", f"`import {m.group(1)}`; import it `as {want}`")
        for o in src.objects:
            if "id" in o.attrs and o.order and o.order[0] != "id":
                report.add(path, src.line(o.attrs["id"][0]), "QML-02", f"`id` of {o.type} is not its first attribute")
        for d in delegates(src):
            body = src.code[d.open:d.end]
            declared = set(re.findall(r"\brequired\s+property\s+[\w<>.]+\s+(\w+)", body))
            for m in re.finditer(r"(?<![\w.])(model\.\w+|modelData)\b", body):
                root = m.group(1).split(".")[0]
                if root not in declared:
                    report.add(path, src.line(d.open + m.start()), "QML-03", f"delegate reads `{m.group(1)}`; declare the role as a required property")
                    break
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
