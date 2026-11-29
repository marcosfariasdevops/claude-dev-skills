#!/usr/bin/env python3
"""Component and per-platform checks (references/components.md, desktop.md).

  MENU-04    a `LazyColumn` inside a `DropdownMenu`
  MENU-06    a `DropdownMenu` given a fixed width outside 112..280.dp
  DIALOG-06  a dialog given a fixed width outside 280..560.dp
  SHEET-05   `sheetMaxWidth = Dp.Unspecified` (sheet stretched edge to edge)
  SNACK-04   `showSnackbar` with an action and a Short/Long duration
  TAB-01     the older `TabRow`/`ScrollableTabRow` instead of
             `PrimaryTabRow`/`SecondaryTabRow` (and the scrollable variants)
  TIP-01     an `IconButton` (or icon-only FAB) not inside `TooltipBox` /
             `TooltipArea` or a project composable that calls one; covers DESK-06, FAB-06 and MENU-08
  TIP-02     `enableUserInput = false` on a tooltip
  FAB-02     a FAB positioned by hand with `Modifier.align`/`offset`
  SIZE-01/02 a FAB or icon button given `Modifier.size` off its token sizes
  DESK-13    experimental `onPointerEvent` in `commonMain`
  Project-level, when a desktop target exists (`desktopMain`/`jvmMain` or
  `Window(`):
  DESK-01    no `ContextMenuArea`/`ContextMenuDataProvider` anywhere
  DESK-14    no `VerticalScrollbar` anywhere
  DESK-22    a `Window(` without `state =`
  DESK-23    no minimum window size set anywhere
  DESK-26    a `Tray(` without an `isTraySupported` (or AWT `SystemTray.isSupported`)
             check in the project

    platform.py [paths...]
"""

import re
import sys

import kt

WIDTH = re.compile(r"\.\s*(?:width|requiredWidth|widthIn\s*\(\s*min\s*=)\s*\(?\s*(\d+(?:\.\d+)?)\s*\.\s*dp")
TOOLTIPS = ["TooltipBox", "TooltipArea"]
ICON_ONLY = ["IconButton", "FilledIconButton", "FilledTonalIconButton", "OutlinedIconButton", "IconToggleButton",
             "FilledIconToggleButton", "FilledTonalIconToggleButton", "OutlinedIconToggleButton", "MediumFloatingActionButton",
             "FloatingActionButton", "SmallFloatingActionButton", "LargeFloatingActionButton"]
DESKTOP_SETS = {"desktopMain", "jvmMain"}
SIZED = re.compile(r"\.\s*(?:size|requiredSize)\s*\(\s*(\d+(?:\.\d+)?)\s*\.\s*dp\s*\)")
# Container sizes from the androidx Material 3 tokens (references/sizes.md).
TOKEN_SIZES = [
    ("SIZE-01", ("FloatingActionButton", "SmallFloatingActionButton", "LargeFloatingActionButton", "MediumFloatingActionButton"), {40, 56, 80, 96}),
    ("SIZE-02", ("IconButton", "FilledIconButton", "FilledTonalIconButton", "OutlinedIconButton", "IconToggleButton",
                 "FilledIconToggleButton", "FilledTonalIconToggleButton", "OutlinedIconToggleButton"), {32, 40, 56, 96, 136}),
]


def widths(args):
    return [float(x) for x in WIDTH.findall(args)]


FUN = re.compile(r"\bfun\s+(?:[\w.<>]+\.)?([A-Z]\w*)\s*\(")


def wrappers(text, inner):
    """Composables whose own body calls one of `inner`, so a call to them
    counts the same (a project's `Tip(label) { IconButton(...) }`)."""
    found = []
    for m in FUN.finditer(text):
        _, j = kt.call_args(text, m.end() - 1)
        k = text.find("{", j)
        # only a block body right after the signature (`: Unit` at most)
        if k < 0 or not re.fullmatch(r"\s*(?::\s*Unit\s*)?", text[j:k]):
            continue
        body, _ = kt.call_args(text, k)
        if re.search(r"\b(?:" + "|".join(inner) + r")\s*[({]", body):
            found.append(m.group(1))
    return found


def scan(paths):
    report = kt.Report()
    files = [p for p in kt.kotlin_files(paths) if not kt.is_test(p)]
    sources = {p: kt.strip(kt.read(p)) for p in files}
    every = "\n".join(sources.values())
    tooltips = TOOLTIPS + wrappers(every, TOOLTIPS)
    desktop = any(kt.source_set(p) in DESKTOP_SETS for p in files) or re.search(r"\bWindow\s*\(", every)
    for path, text in sources.items():
        line = lambda off: kt.line_of(text, off)  # noqa: E731
        tips = [(s, e) for _, s, e, _ in kt.call_spans(text, tooltips)]
        for name, s, e, args in kt.call_spans(text, ["DropdownMenu"]):
            if re.search(r"\bLazyColumn\s*[({]", args):
                report.add(path, line(s), "MENU-04", "LazyColumn inside DropdownMenu; build the menu from DropdownMenuItem")
            for w in widths(args.split("\n")[0]):
                if not 112 <= w <= 280:
                    report.add(path, line(s), "MENU-06", f"menu width {w:g}dp; keep 112..280dp")
        for name, s, e, args in kt.call_spans(text, ["AlertDialog", "BasicAlertDialog"]):
            for w in widths(args.split("\n")[0]):
                if not 280 <= w <= 560:
                    report.add(path, line(s), "DIALOG-06", f"dialog width {w:g}dp; keep 280..560dp")
        for m in re.finditer(r"\bsheetMaxWidth\s*=\s*Dp\.Unspecified", text):
            report.add(path, line(m.start()), "SHEET-05", "bottom sheet stretched to full width; keep sheetMaxWidth")
        for name, s, e, args in kt.call_spans(text, ["showSnackbar"], members=True):
            if "actionLabel" in args and re.search(r"SnackbarDuration\.(?:Short|Long)", args):
                report.add(path, line(s), "SNACK-04", "snackbar with an action times out; use SnackbarDuration.Indefinite")
        for m in re.finditer(r"(?<![\w.])(TabRow|ScrollableTabRow)\s*\(", text):
            report.add(path, line(m.start()), "TAB-01", f"{m.group(1)}; use PrimaryTabRow/SecondaryTabRow (or Primary/SecondaryScrollableTabRow)")
        for name, s, e, args in kt.call_spans(text, ICON_ONLY):
            if "FloatingActionButton" in name and re.search(r"\bText\s*\(", args):
                continue
            if not any(ts <= s < te for ts, te in tips):
                report.add(path, line(s), "TIP-01", f"{name} without a tooltip; wrap it in TooltipBox with a PlainTooltip")
            if "FloatingActionButton" in name and re.search(r"\.\s*(?:align|offset)\s*\(", args.split("\n")[0]):
                report.add(path, line(s), "FAB-02", "FAB positioned by hand; pass it to Scaffold(floatingActionButton = ...)")
        for rule, names, allowed in TOKEN_SIZES:
            for name, s, e, args in kt.call_spans(text, list(names)):
                for v in SIZED.findall(args.split("\n")[0]):
                    if float(v) not in allowed:
                        report.add(path, line(s), rule, f"{name} sized {float(v):g}dp; token sizes are {', '.join(f'{x}dp' for x in sorted(allowed))}")
        for m in re.finditer(r"\benableUserInput\s*=\s*false", text):
            report.add(path, line(m.start()), "TIP-02", "tooltip input disabled; keep enableUserInput = true")
        if kt.source_set(path) == "commonMain":
            for m in re.finditer(r"\bonPointerEvent\s*\(", text):
                report.add(path, line(m.start()), "DESK-13", "experimental onPointerEvent in commonMain; use pointerInput")
        if kt.source_set(path) in DESKTOP_SETS or kt.source_set(path) is None:
            for name, s, e, args in kt.call_spans(text, ["Window"]):
                if "onCloseRequest" in args and not re.search(r"\bstate\s*=", args.split("\n")[0]):
                    report.add(path, line(s), "DESK-22", "Window without state = rememberWindowState(...)")
            for name, s, e, args in kt.call_spans(text, ["Tray"]):
                if not re.search(r"\b(?:isTraySupported|SystemTray\.isSupported)\b", every):
                    report.add(path, line(s), "DESK-26", "Tray without an isTraySupported check")
    if desktop:
        anchor = next((p for p in files if re.search(r"\bWindow\s*\(", sources[p])), None) \
            or next((p for p in files if kt.source_set(p) in DESKTOP_SETS), None)
        if anchor:
            if not re.search(r"\b(?:ContextMenuArea|ContextMenuDataProvider|contextMenu\w*)\b", every):
                report.add(anchor, 1, "DESK-01", "desktop target has no context menus (ContextMenuArea)")
            if not re.search(r"\b(?:VerticalScrollbar|HorizontalScrollbar)\b", every):
                report.add(anchor, 1, "DESK-14", "desktop target has no scrollbars (VerticalScrollbar)")
            if re.search(r"\bWindow\s*\(", every) and not re.search(r"\b(?:minimumSize|minSize)\b", every):
                report.add(anchor, 1, "DESK-23", "no minimum window size set")
    return report


def main(argv):
    return scan(kt.main_paths(argv)).emit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
