#!/usr/bin/env python3
"""Visible text in `.ui` and Blueprint files (and, for the ellipsis, strings
passed to gettext in code).

  I18N-01  a user-visible string (label, title, tooltip, placeholder, menu
           item, dialog response, string list item, accessible label) not
           marked for translation (`translatable="yes"`, `_()`, `C_()`)
  TEXT-01  "..." instead of the ellipsis character "…"
  CAPS-01  a heading, title, button label, menu item, dialog response or
           tooltip not in header capitalization (a lowercase word that has
           four or more letters, is the first or last word, or is not a short
           article, conjunction or preposition); a title, heading or tooltip
           written as a sentence (sentence capitalization, and a question,
           an article or auxiliary verb, or four words or more) is the HIG's
           informal heading style and passes

Strings with no letters, bound or computed values, and strings on a line
whose comment, or the comment lines directly above, say `why:` pass.

    text.py [paths...]
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I drops the script directory

import ui

VISIBLE = {"label", "title", "subtitle", "tooltip-text", "tooltip-markup", "placeholder-text", "description", "heading", "body",
           "button-label", "text-label", "primary-text", "secondary-text", "show-apply-button-label", "comments", "message"}
NOT_TEXT_ON = {"GtkEntry": {"text"}, "GtkText": {"text"}, "AdwAboutDialog": {"application-name", "developer-name", "version"}}
SMALL = {"a", "an", "the", "and", "but", "or", "nor", "for", "yet", "so", "as", "at", "by", "in", "of", "off", "on", "per", "to",
         "up", "via", "vs", "if", "out"}
BUTTONS = ("Button", "ButtonContent", "ButtonRow", "SplitButton", "Toggle")
TITLED = ("Window", "ApplicationWindow", "Dialog", "AlertDialog", "PreferencesDialog", "WindowTitle", "StatusPage", "NavigationPage",
          "ViewStackPage", "TabPage", "PreferencesPage", "PreferencesGroup", "HeaderBar")
CODE_STRING = re.compile(r"""\b(?:_|N_|gettext|pgettext|ngettext|i18n|C_|gettext!|i18n!)\s*!?\(\s*(?:"(?:[^"\\]|\\.)*"\s*,\s*)?"((?:[^"\\\n]|\\.)*)\"""")


def visible(w):
    """(name, Prop) of the properties that put text on screen."""
    skip = NOT_TEXT_ON.get(w.type, set())
    for name, p in w.props.items():
        if name in skip:
            continue
        if name in VISIBLE or re.fullmatch(r"(?:item|response)\d+", name):
            yield name, p
    for name in ("label", "description"):
        if name in w.a11y:
            yield "accessibility " + name, w.a11y[name]


def header_case(w, name):
    """True when the property is one the HIG wants in header capitalization."""
    if name in ("tooltip-text", "tooltip-markup") or name.startswith("response"):
        return True
    if w.type == "menu-item":
        return name == "label"
    if name == "label" and w.is_a(*BUTTONS) and not w.is_a("CheckButton"):
        return True
    if name in ("title", "button-label") and w.is_a("ButtonRow", "Banner"):
        return True
    if name == "title" and w.is_a(*TITLED):
        return True
    return name == "heading" and w.is_a("AlertDialog")


INFORMAL = {"a", "an", "the", "is", "are", "was", "were", "be", "been", "has", "have", "had", "will", "can", "do", "does"}


def informal(text):
    """Text written as a sentence (the HIG's informal heading style): sentence
    capitalization (only the first word capitalized) and either a question,
    an article or auxiliary verb, or four words or more."""
    words = re.findall(r"[^\W\d_][\w'-]*", re.sub(r"<[^>]+>", " ", text).replace("_", ""))
    if len(words) < 2 or not words[0][0].isupper() or any(w[0].isupper() for w in words[1:]):
        return False
    return text.rstrip().endswith("?") or len(words) >= 4 or any(w.lower() in INFORMAL for w in words[1:])


def caps_problem(text):
    """The first word that breaks header capitalization, else None."""
    text = re.sub(r"<[^>]+>", " ", text).replace("_", "")
    if len(text.split()) > 8 or re.search(r"[.!:]\s+\w", text):
        return None  # a sentence, not a header
    words = re.findall(r"[^\s/]+", text)
    plain = [(i, re.sub(r"^[\"“(]+|[\"”).,:;!?…]+$", "", w)) for i, w in enumerate(words)]
    plain = [(i, w) for i, w in plain if w]
    for k, (i, w) in enumerate(plain):
        if not re.fullmatch(r"[a-z][a-z'-]*", w) or "%" in w:
            continue
        first, last = k == 0, k == len(plain) - 1
        if first or last or len(w) >= 4 or w not in SMALL or "-" in w:
            return w
    return None


def scan(paths):
    report = ui.Report()
    for src in ui.sources(paths):
        blp = src.path.endswith(".blp")
        for w in src.widgets():
            for name, p in visible(w):
                if p.text is None or not re.search(r"[^\W\d_]", p.text) or src.documented(p.line):
                    continue
                shown = p.text if len(p.text) <= 40 else p.text[:37] + "…"
                if not p.translatable:
                    how = '_("…")' if blp else 'translatable="yes"'
                    report.add(src.path, p.line, "I18N-01", f'{name} "{shown}" is not translatable; mark it with {how}')
                if "..." in p.text:
                    report.add(src.path, p.line, "TEXT-01", f'{name} "{shown}" uses "..."; use "…"')
                sentence_ok = (name in ("title", "heading") and not w.is_a(*BUTTONS)) or name.startswith("tooltip")
                if header_case(w, name) and not (sentence_ok and informal(p.text)):
                    word = caps_problem(p.text)
                    if word:
                        report.add(src.path, p.line, "CAPS-01", f'{name} "{shown}": "{word}" should be capitalized (header capitalization)')
    for path in ui.code_files(paths):
        raw = ui.read(path)
        code = ui.strip_code(raw)
        lines = raw.split("\n")
        for m in CODE_STRING.finditer(code):
            if "..." in m.group(1):
                line = ui.line_of(code, m.start())
                if not ui.documented(lines, line):
                    report.add(path, line, "TEXT-01", f'"{m.group(1)[:40]}" uses "..."; use "…"')
    return report


def main(argv):
    return scan(ui.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
