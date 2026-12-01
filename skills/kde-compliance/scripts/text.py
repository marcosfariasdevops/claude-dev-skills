#!/usr/bin/env python3
"""User-visible text in QML: translation and wording.

  I18N-01  a string literal in a user-visible attribute (text, title,
           placeholderText, ToolTip.text, Kirigami.FormData.label, subtitle,
           explanation, description, tooltip, label, Accessible.name, ...) not
           wrapped in i18n*(); literals compared with ==/=== pass (state keys)
  I18N-02  i18n*() joined to other text with +; use %1 placeholders
  I18N-03  "(s)" in a message; use i18np/i18ncp
  I18N-04  qsTr(); use i18nc()
  TEXT-01  "..." in a message; use "…" (U+2026)
  TEXT-02  placeholderText ending in an ellipsis
  TEXT-03  "Are you sure", or a sentence starting with "You"
  INCL-01  kill, execute, abort, fatal, illegal, slave, crippled, gimped
  TYPE-01  QtQuick `Text`; use QQC2.Label or Kirigami.Heading

    text.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import qml

USER = re.compile(r"^(?:\w+\.)?(?:text|title|placeholderText|subtitle|explanation|description|tooltip|label|heading|"
                  r"helpfulActionText|actionText|displayText|header|footerText)$|^(?:\w+\.)?(?:ToolTip\.text|FormData\.label|"
                  r"Accessible\.name|Accessible\.description)$")
NOT_USER = {"icon.name", "icon.source", "source", "objectName", "font.family", "textRole", "valueRole", "inputMask"}
I18N = re.compile(r"\b(x?i18n(?:d|c|p|cp|dc|dp|dcp)?)\s*\(")
TRANSLATED_CALL = re.compile(r"\b(?:x?i18n\w*|qsTr\w*|qsTranslate)\s*\(")
NEGATIVE = re.compile(r"\b(kill(?:s|ed|ing)?|execut(?:e|es|ed|ing)|abort(?:s|ed|ing)?|fatal|illegal|slaves?|crippled|gimped)\b", re.I)
YOU = re.compile(r"\bare you sure\b|(?:^|[.!?]\s+)you\b", re.I)


def messages(call, args):
    """The message strings of an i18n call: (offset in args, text)."""
    parts = list(qml.split_args(args))
    domain = 1 if "d" in call.replace("i18n", "", 1)[:1] else 0
    kind = call.lstrip("x").replace("i18n", "", 1).replace("d", "", 1)
    first = domain + (1 if kind.startswith("c") else 0)
    count = 2 if kind.endswith("p") else 1
    for off, arg in parts[first:first + count]:
        lit = qml.literal(arg)
        if lit is not None:
            yield off, lit


def calls(src):
    """Every i18n*() call: (call name, start, end, args text)."""
    for m in I18N.finditer(src.code):
        open_at = m.end() - 1
        end = qml.balanced(src.code, open_at)
        yield m.group(1), m.start(), end, src.text[open_at + 1:end - 1]


def untranslated(value):
    """String literals in an attribute value outside any translation call or comparison."""
    spans = []
    for m in TRANSLATED_CALL.finditer(value):
        spans.append((m.start(), qml.balanced(value, m.end() - 1)))
    for m in qml.STRING.finditer(value):
        if any(a <= m.start() < b for a, b in spans):
            continue
        body = m.group(1) if m.group(1) is not None else m.group(2)
        before, after = value[:m.start()].rstrip(), value[m.end():].lstrip()
        if re.search(r"[=!]==?$|[<>]$", before) or re.match(r"[=!]==?|[<>]", after) or re.search(r"\[$|\b(?:case)$", before):
            continue
        if re.search(r"[A-Za-z]{2}", body) and not re.fullmatch(r"[\w.-]*-[\w.-]*|qrc:.*|https?:.*|file:.*|[\w./-]+\.(?:svg|png|qml|js)", body):
            yield m.start(), body


def scan(paths):
    report = qml.Report()
    for path in qml.qml_files(paths):
        src = qml.Source(path)
        for o in src.objects:
            if o.type in ("Text", "QtQuick.Text"):
                report.add(path, src.line(o.start), "TYPE-01", "QtQuick Text ignores the system font settings; use QQC2.Label or Kirigami.Heading")
            for name, (a, b) in o.attrs.items():
                if name in NOT_USER or not USER.search(name):
                    continue
                value = src.text[a:b]
                for off, body in untranslated(value):
                    report.add(path, src.line(a + off), "I18N-01", f"untranslated `{name}: \"{body[:40]}\"`; wrap it in i18nc()")
                if name.endswith("placeholderText"):
                    for m in qml.STRING.finditer(value):
                        body = m.group(1) or m.group(2) or ""
                        if body.rstrip().endswith(("…", "...")):
                            report.add(path, src.line(a + m.start()), "TEXT-02", f"placeholder `\"{body[:40]}\"` ends in an ellipsis")
        for m in re.finditer(r"\bqsTr(?:Id|NoOp)?\s*\(", src.code):
            report.add(path, src.line(m.start()), "I18N-04", "qsTr(); use KDE's i18nc() (ki18n)")
        for call, start, end, args in calls(src):
            line = src.line(start)
            before = src.code[:start].rstrip()
            after = src.code[end:].lstrip()
            if before.endswith("+") or after.startswith("+") or re.search(r"[\"']\s*\+|\+\s*[\"']", args):
                report.add(path, line, "I18N-02", f"{call}() joined with +; put the variable parts in %1, %2")
            for off, msg in messages(call, args):
                if "(s)" in msg:
                    report.add(path, line, "I18N-03", f"`\"{msg[:40]}\"` uses (s); use i18np()/i18ncp()")
                if "..." in msg:
                    report.add(path, line, "TEXT-01", f"`\"{msg[:40]}\"`: use … (U+2026), not three periods")
                if YOU.search(msg):
                    report.add(path, line, "TEXT-03", f"`\"{msg[:40]}\"`: phrase it impersonally (no \"Are you sure\", no leading \"You\")")
                for w in NEGATIVE.finditer(msg):
                    report.add(path, line, "INCL-01", f"`{w.group(0)}` in `\"{msg[:40]}\"`: prefer neutral wording")
    return report


def main(argv):
    return scan(qml.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
