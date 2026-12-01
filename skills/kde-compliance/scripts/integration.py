#!/usr/bin/env python3
"""Platform integration of a Kirigami app, checked over the whole project.

Runs only when some QML file imports org.kde.kirigami. Each finding is about
the project as a whole and has no file or line. It searches every source,
build and data file (C++, Rust, Python, CMake, QML, XML, desktop files):

  APP-01  no `.desktop` file (or `.desktop.in` template)
  APP-02  no AppStream `.metainfo.xml` (or `.appdata.xml`)
  APP-03  no About page: neither `AboutPage` nor `KAboutData` appears
  APP-04  QML calls i18n() but nothing sets up a localization context
          (`KLocalizedContext`, `KLocalizedQmlContext`, `KLocalization`)
          or a translation domain (`setApplicationDomain`, `KLocalizedString`)
  APP-05  `org.kde.desktop` never appears (the Qt Quick Controls style fallback)
  APP-06  `KIconTheme::initTheme` / `initTheme` never appears
  APP-07  nothing saves the window size (`WindowStateSaver`, `KWindowConfig`,
          `saveWindowSize`, `restoreWindowSize`)

    integration.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

SOURCES = (".cpp", ".cc", ".h", ".hpp", ".rs", ".py", ".qml", ".js", ".cmake", ".txt", ".toml", ".in", ".json", ".yml", ".yaml", ".xml", ".desktop", ".kcfg")


def scan(paths):
    report = qml.Report()
    names, blobs, uses_kirigami, uses_i18n = [], [], False, False
    for path in qml.files(paths, SOURCES):
        base = os.path.basename(path)
        if base.endswith(".txt") and base != "CMakeLists.txt":
            continue
        names.append(base)
        text = qml.read(path)
        blobs.append(text)
        if base.endswith(".qml"):
            code = qml.strip(text)
            uses_kirigami |= bool(re.search(r"^\s*import\s+org\.kde\.kirigami\b", code, re.M))
            uses_i18n |= bool(re.search(r"\bx?i18n\w*\s*\(", code))
    if not uses_kirigami:
        return report
    blob = "\n".join(blobs)

    def missing(rule, pattern, message):
        if not re.search(pattern, blob):
            report.add("", 0, rule, message)

    if not any(re.search(r"\.desktop(?:\.in|\.cmake)?$", n) for n in names):
        report.add("", 0, "APP-01", "no .desktop file; ship <app-id>.desktop")
    if not any(re.search(r"\.(?:metainfo|appdata)\.xml(?:\.in)?$", n) for n in names):
        report.add("", 0, "APP-02", "no AppStream metainfo; ship <app-id>.metainfo.xml")
    missing("APP-03", r"\bAboutPage\b|\bKAboutData\b", "no About page (Kirigami/FormCard AboutPage fed by KAboutData)")
    if uses_i18n:
        missing("APP-04", r"\bKLocalized(?:Qml)?Context\b|\bKLocalization\b", "QML calls i18n() but no KLocalizedContext / KLocalizedQmlContext / KLocalization sets it up")
        missing("APP-04", r"\bsetApplicationDomain\b|\bKLocalizedString::setApplicationDomain\b|translationDomain", "QML calls i18n() but no translation domain is set (KLocalizedString::setApplicationDomain)")
    missing("APP-05", r"org\.kde\.desktop", "no fallback to the org.kde.desktop Qt Quick Controls style")
    missing("APP-06", r"\binitTheme\b", "KIconTheme::initTheme() is never called")
    missing("APP-07", r"WindowStateSaver|KWindowConfig|saveWindowSize|restoreWindowSize", "the window size is not saved and restored")
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
