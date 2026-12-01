# Colour and motion

Prefix `COLOR-`, `MOTION-`. Sources: HIG pages Status changes (Color section), Simple by default, Accessibility; the Kirigami tutorial page Colors and themes; the Kirigami `Units` API page on api.kde.org.
Not found in a readable source and therefore not turned into rules: numeric values of the `Units` durations, and a HIG rule on when an animation is too long.

## Colours come from the theme

### COLOR-01: Take colours from `Kirigami.Theme` (the user's colour scheme), not from hex, `Qt.rgba` or named colour literals.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "should always be colored with the ... color palette provided by Kirigami via the"
- Source: https://develop.kde.org/hig/simple_by_default/, "Standard colors that pull from the user's active color scheme with"

`color: Kirigami.Theme.backgroundColor`, `Kirigami.Theme.textColor`, `Kirigami.Theme.highlightColor`. Kirigami and QtQuick Controls components already follow the palette; only primitives such as `Rectangle` need it set.

### COLOR-02: Do not put a hard-coded foreground colour on a theme background, or the reverse; take both from the same colour set.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "This is an accessibility issue and should be avoided."

A literal `black` text on `Kirigami.Theme.backgroundColor` is unreadable in a dark scheme. Pair `textColor` with `backgroundColor`, `highlightedTextColor` with `highlightColor`.

### COLOR-03: Keep custom colours out of chrome areas such as toolbars, headers and dialogs; allow them only in the content area.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "never in chrome areas such as toolbars or dialogs"

Example of content: a colour swatch, a photo overlay, a chart series. See COLOR-01.

### COLOR-04: When custom colours are unavoidable, define them in one place on one item with `Kirigami.Theme.inherit: false` and override all the colours the children use.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "to replace all available colors in Theme, to avoid"

Set `Kirigami.Theme.colorSet`, `backgroundColor`, `textColor` and `highlightColor` on the root of the custom area, then let children read `Kirigami.Theme.*`.

### COLOR-05: Check custom colours for contrast with Kontrast (WCAG).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "to ensure that the colors you choose have good contrast and are"

### COLOR-06: Test the app under a colour scheme other than your usual one, for example Breeze Dark, and confirm that everything adapts.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Change the system-wide color scheme to something other than what you regularly use to verify that everything adapts as expected."

Look for unreadable text, invisible borders and icons that do not follow `Kirigami.Theme.textColor`.

## Colour sets

### COLOR-07: Choose the colour set by the region the control sits in with `Kirigami.Theme.colorSet`: `View` for item views, `Window` for chrome, `Button`, `Selection`, `Tooltip`, `Complementary`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "Depending on where a control is located, it should use a different color set"

`Window` is the default. Set it once on a parent: children inherit it.

### COLOR-08: Set `Kirigami.Theme.inherit: false` when forcing a colour set that its children must not override.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "wants to force a specific color set"

Without it, a child with its own colour set still inherits from the parent chain.

### COLOR-09: Use the `Complementary` colour set only for emphasis on small areas.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-colors/, "May be used for emphasis in small ... areas of the application"

## Semantic colour

### COLOR-10: Use colour sparingly, only to attract attention.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Don't overdo it; when many UI elements are colorful, the user's attention will be pulled in multiple directions."

### COLOR-11: Use the highlight colours (`highlightColor`, `highlightedTextColor`) for highlighted items, checked controls and benign or ignorable text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Highlighted list or grid items, checked controls, benign and ignorable text color (blue by default):"

### COLOR-12: Use the neutral colours (`neutralTextColor`, `neutralBackgroundColor`) for warnings, alerts and non-default setting states.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Warning or alert text/areas, non-default settings states (orange by default):"

### COLOR-13: Use the negative colours (`negativeTextColor`, `negativeBackgroundColor`) for errors and dangerous actions.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Error text/areas, dangerous actions (red by default):"

### COLOR-14: Do not rely on colour alone to convey meaning or invite action; add an icon, a shape or text.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Don't rely on color alone to convey meaning or invite action; also use different icons, shapes, or text."
- Source: https://doc.qt.io/qt-6/accessible.html, "Do not depend on colors only to provide information."

A red and a green row need a status icon or label as well.

## Motion

### MOTION-01: Take animation durations from `Kirigami.Units` (`veryShortDuration`, `shortDuration`, `longDuration`, `veryLongDuration`), not from millisecond literals.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/hig/simple_by_default/, "Standard durations for animations with:"

`NumberAnimation { duration: Kirigami.Units.shortDuration }`.

### MOTION-02: Use `veryShortDuration` for elements that need a hint of smoothness but otherwise change near instantly.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "should be used for elements that should have a hint of smoothness, but otherwise animate near instantly"

### MOTION-03: Use `shortDuration` for short animations such as hover feedback and accentuating a UI event.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "should be used for short animations, such as accentuating a UI event, hover events, etc.."

### MOTION-04: Use `longDuration` for screen-covering animations and for opening and closing dialogs.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "should be used for longer, screen-covering animations, for opening and closing of dialogs"

### MOTION-05: Use `veryLongDuration` only for specialty animations that benefit from being longer than `longDuration`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "should be used for specialty animations that benefit from being even longer than"

### MOTION-06: Do not use `Kirigami.Units.humanMoment` as an animation duration.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "as it is deliberately not scaled according to the animation settings"

Use it for delays instead: wait this long before showing a busy indicator, or before starting a search after typing stops (MOTION-07).

### MOTION-07: Delay a busy indicator by `Kirigami.Units.humanMoment` so that fast loads show none.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://api.kde.org/qml-org-kde-kirigami-platform-units.html, "wait this long before showing a spinner"
