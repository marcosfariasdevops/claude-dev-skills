---
name: kde-compliance
description: KDE compliance for Qt apps, mainly QtQuick with Kirigami. Covers the KDE Human Interface Guidelines (layout and navigation, components, text and translation, icons, colour and motion, accessibility, design principles), QML coding conventions and Kirigami usage, and platform integration (desktop file, metainfo, About page, ki18n, icon theme, window state). Use when writing or reviewing Kirigami/QML UI or a KDE app, or when asked whether an app follows the KDE HIG, Kirigami or KDE conventions.
---

# kde-compliance

A catalogue of numbered rules (`NAV-01`, `I18N-01`), each with its scope (desktop or mobile, QML or QtWidgets), level (`must` / `should`), check (`script` or `review`) and a quoted source. Scripts check the `script` rules in QML; you judge the `review` rules.

All paths below are relative to this skill's directory.

## Steps

1. **Pick the scope.** Writing new UI or reviewing a change: the changed files (`--changed`). An audit of a project: the whole tree. Done when you know the project root and which of the two it is.

2. **Run the scripts.**

   ```sh
   python3 scripts/check.py <project-root> [--changed [BASE]] [--only PREFIX,...] [--must]
   ```

   Findings come grouped by rule, `must` first, each with its file and line relative to `<project-root>`; a rule about the whole project (no `.desktop` file) prints `(project)` instead of a file. `--changed` leaves the `(project)` findings out. Done when the command has run and you have its output (exit 1 means findings, 0 means clean).

3. **Read the rules the change touches.** Open each reference file whose branch the UI touches:

   | The UI touches | Read |
   |---|---|
   | page layout, spacing, sidebars and drawers, toolbars, menus, navigation, right-to-left | `references/layout.md` |
   | lists, grids, tables, tabs, pages vs dialogs vs sheets, buttons, inputs, dialogs, links, errors, notifications, tray | `references/components.md` |
   | any visible text: labels, titles, placeholders, wording, fonts, i18n | `references/text.md` |
   | icons on buttons, menus and list items; icon names and sizes | `references/icons.md` |
   | colour, `Kirigami.Theme`, animation | `references/style.md` |
   | anything interactive or with text or icons; wording about people | `references/accessibility.md` |
   | first run, empty states, progress, destructive actions and undo, settings, shortcuts and gestures | `references/design.md` |
   | any QML file: structure, imports, ids, delegates, Kirigami pages and actions | `references/conventions.md` |
   | `main.cpp`/`main.rs`, the desktop file, metainfo, About page, translations setup, window state | `references/integration.md` |

   Done when every row that applies has been read.

4. **Judge every `review` rule** in the files you read against the UI in scope, honouring each rule's scope (a `mobile` rule does not apply to a desktop-only app; a `widgets` rule does not apply to QML). Done when every applicable rule has a verdict: compliant, partial or non-compliant.

5. **Fix or report.** When writing code, fix every `must` finding and every `should` finding you cannot justify, then re-run step 2 until it is clean or each remaining finding has a stated reason. When reviewing, report.

## Report

One line per finding, `must` before `should`:

```
non-compliant I18N-01   [must]   qml/Main.qml:17: placeholder text "Nothing here yet" is not translated (references/text.md)
partial       DIALOG-04 [should] qml/RulesPage.qml:88: confirmation uses a PromptDialog but its button says "OK"
```

End with the count per verdict, and the rules you could not judge from the source (runtime behaviour, visuals, Orca output, right-to-left layout) as things to check in the running app.

## What the scripts check

The scripts decide only what source text decides; every other rule is `review` and is yours to judge in step 4. Scripted rules per reference file (`python3 scripts/check.py --coverage` prints this table; a test keeps it in step with the catalogue):

| File | Scripted | Rules |
|---|---|---|
| `references/accessibility.md` | 3 of 34 | A11Y-01, A11Y-02, INCL-01 |
| `references/components.md` | 5 of 126 | VIEW-01, BUTTON-01, DIALOG-01, LINK-01, NOTIFY-01 |
| `references/conventions.md` | 4 of 45 | QML-01, QML-02, QML-03, QML-04 |
| `references/design.md` | 2 of 51 | KEY-01, KEY-02 |
| `references/icons.md` | 2 of 31 | ICON-01, ICON-02 |
| `references/integration.md` | 7 of 21 | APP-01, APP-02, APP-03, APP-04, APP-05, APP-06, APP-07 |
| `references/layout.md` | 4 of 57 | SPACE-01, SPACE-02, SPACE-03, NAV-01 |
| `references/style.md` | 2 of 21 | COLOR-01, MOTION-01 |
| `references/text.md` | 9 of 77 | TEXT-01, TEXT-02, TEXT-03, TYPE-01, TYPE-02, I18N-01, I18N-04, I18N-03, I18N-02 |

A clean run therefore says nothing about the other rules: most of the HIG is judgement. The scripts read `.qml` files; `integration.py` also searches C++, Rust, Python, CMake and data files for the platform setup, and runs only when some QML imports `org.kde.kirigami`. A literal colour or size with a `// why:` comment on its line, or directly above, is a documented exception and passes.

## Script findings that are wrong

The scripts read source text, so they can be wrong. A finding the rule does not actually cover is a false positive. Say why in the report, and fix the script (`scripts/`, with a test in `tests/`) when the same pattern recurs. Tests: `python3 -m unittest discover -s tests -t tests`.

## Keeping the catalogue current

Rules follow `references/FORMAT.md`. The HIG and the Kirigami docs on develop.kde.org are built from Markdown; print a page's source, which the quotes come from, with `python3 scripts/kdepage.py <URL>`. A new rule takes the next free number in its group. Scripts and reports refer to rules by ID, so an existing rule keeps its number for good.
