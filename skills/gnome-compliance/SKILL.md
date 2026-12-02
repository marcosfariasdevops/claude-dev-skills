---
name: gnome-compliance
description: GNOME compliance for GTK 4 apps, mainly with libadwaita. Covers the GNOME Human Interface Guidelines (adaptive layout and navigation, header bars, controls, dialogs and feedback, writing style and capitalization, icons, styling and colour, keyboard and pointer, accessibility, design principles), libadwaita and GTK 4 usage (deprecated widgets and style classes, CSS variables, breakpoints), and platform integration (app ID, desktop file, AppStream metainfo and Flathub quality, app icons, About dialog, gettext, saved window state, shortcuts dialog). Use when writing or reviewing GTK/libadwaita UI (`.ui`, Blueprint `.blp`, CSS, gtk-rs, PyGObject, Vala, GJS, C) or a GNOME app, or when asked whether an app follows the GNOME HIG, libadwaita or GNOME conventions.
---

# gnome-compliance

A catalogue of numbered rules (`HEADER-03`, `I18N-01`), each with its scope (desktop or mobile, libadwaita or plain GTK), level (`must` / `should`), check (`script` or `review`) and a quoted source. Scripts check the `script` rules in `.ui`, Blueprint, CSS, code and metainfo files; you judge the `review` rules.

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
   | window size, breakpoints, split views, navigation, header bars, sidebars, search, tabs, view switchers, selection mode | `references/layout.md` |
   | buttons, check boxes, radio buttons, switches, drop-downs, menus, overlaid controls, sliders, spin buttons, text fields, boxed lists, list/column/grid views, popovers | `references/components.md` |
   | dialogs, banners, notifications, toasts, placeholder pages, progress bars, spinners, tooltips | `references/feedback.md` |
   | any visible text: labels, titles, capitalization, ellipses, typography, the app name, translation | `references/text.md` |
   | icons on buttons, rows and menus; the app icon | `references/icons.md` |
   | style classes, CSS, colour, light/dark/high contrast | `references/style.md` |
   | keyboard navigation, shortcuts, the shortcuts dialog, pointer and touch | `references/input.md` |
   | anything interactive or with text or icons; custom widgets | `references/accessibility.md` |
   | first principles: purpose, simplicity, user control | `references/design.md` |
   | widget choice, deprecated GTK and libadwaita APIs, `AdwApplication`, actions and menus, code style | `references/conventions.md` |
   | the app ID, desktop file, metainfo, app icons, About dialog, gettext setup, GSettings and window state | `references/integration.md` |

   Done when every row that applies has been read.

4. **Judge every `review` rule** in the files you read against the UI in scope, honouring each rule's scope (a `mobile` rule does not apply to a desktop-only app; an `adw` rule does not apply to a GTK app without libadwaita). Done when every applicable rule has a verdict: compliant, partial or non-compliant.

5. **Fix or report.** When writing code, fix every `must` finding and every `should` finding you cannot justify, then re-run step 2 until it is clean or each remaining finding has a stated reason. When reviewing, report.

## Report

One line per finding, `must` before `should`:

```
non-compliant I18N-01   [must]   src/window.blp:17: placeholder text "Search devices" is not translatable (references/text.md)
partial       DIALOG-04 [should] src/rules-page.blp:88: confirmation uses an AdwAlertDialog but its button says "OK"
```

End with the count per verdict, and the rules you could not judge from the source (runtime behaviour, visuals, Orca output, narrow-window layout, high contrast) as things to check in the running app.

## What the scripts check

The scripts decide only what source text decides; every other rule is `review` and is yours to judge in step 4. Scripted rules per reference file (`python3 scripts/check.py --coverage` prints this table; a test keeps it in step with the catalogue):

| File | Scripted | Rules |
|---|---|---|
| `references/accessibility.md` | 1 of 20 | A11Y-01 |
| `references/components.md` | 0 of 123 | - |
| `references/conventions.md` | 3 of 64 | ADW-01, ADW-02, ADW-03 |
| `references/design.md` | 0 of 16 | - |
| `references/feedback.md` | 1 of 90 | TIP-01 |
| `references/icons.md` | 1 of 24 | ICON-01 |
| `references/input.md` | 0 of 54 | - |
| `references/integration.md` | 17 of 108 | APP-01, APP-02, APP-03, APP-04, APP-05, APP-06, APP-07, APP-08, APP-09, META-01, META-02, META-03, META-04, META-05, META-06, META-07, META-08 |
| `references/layout.md` | 3 of 130 | ADAPT-01, ADAPT-02, ADAPT-03 |
| `references/style.md` | 3 of 56 | STYLE-12, COLOR-01, COLOR-02 |
| `references/text.md` | 4 of 53 | TEXT-01, CAPS-01, TYPE-01, I18N-01 |

A clean run therefore says nothing about the other rules: most of the HIG is judgement. The scripts read GtkBuilder `.ui` and Blueprint `.blp` files (widgets, properties, style classes, accessibility, menus) and CSS; `widgets.py`, `text.py` and `icons.py` also search C, Rust, Python, Vala and JavaScript for deprecated widgets, gettext strings and icon names. `integration.py` runs only on a GTK 4 project and reports what the project as a whole lacks; `metainfo.py` reads each AppStream file. A value with a `why:` comment on its line, or in the comment lines directly above, is a documented exception and passes.

## Script findings that are wrong

The scripts read source text, so they can be wrong (a widget built in code, a string translated elsewhere, a proper noun that breaks header capitalization). A finding the rule does not actually cover is a false positive. Say why in the report, and fix the script (`scripts/`, with a test in `tests/`) when the same pattern recurs. Tests: `python3 -m unittest discover -s tests -t tests`.

## Keeping the catalogue current

Rules follow `references/FORMAT.md`. The HIG and the GNOME developer documentation are built with Sphinx; `python3 scripts/gnomepage.py <URL>` prints a page's reStructuredText source, which the quotes come from (libadwaita, GTK and Flathub pages as plain text). `python3 scripts/quotes.py [--cache DIR]` checks every quote against its page; run it after editing a reference and now and then to catch upstream changes. A new rule takes the next free number in its group. Scripts and reports refer to rules by ID, so an existing rule keeps its number for good.
