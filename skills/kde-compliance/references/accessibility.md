# Accessibility and inclusiveness

Prefix `A11Y-`, `INCL-`. Sources: HIG pages Accessibility, Text and labels, Icons; Qt pages Accessibility, Accessibility for Qt Quick Applications, `Accessible`, `Item`, `KeyNavigation` and `Control` on doc.qt.io.
The HIG states these as test procedures (unplug the mouse, mute the speakers); they are written here as rules about the app. Not found in a readable source and therefore not turned into rules: a minimum contrast ratio, and a minimum touch target size.

## Icon-only buttons

### A11Y-01: Give an icon-only button a `text` anyway, hidden with `display: AbstractButton.IconOnly`, so screen readers read it.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "Assign text for icons-only buttons anyway, so it can be read by screen readers."

`QQC2.ToolButton { icon.name: "list-add"; text: i18n("Add"); display: QQC2.AbstractButton.IconOnly }`.

### A11Y-02: Give an icon-only button a `ToolTip` that shows on hover and on `visualFocus`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (a11y.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "Set the tooltip to appear on `visualFocus` as well as hover, with the usual delay, so keyboard users can also access it."

`QQC2.ToolTip.visible: hovered || visualFocus`, `QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay`. `visualFocus` is true only for keyboard focus (Tab, Backtab, shortcut).

### A11Y-03: Show the button text by default; use icon-only buttons only where space is critical, where neighbouring icons explain each other, or for non-core actions.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Most buttons should also include text. Only use an icons-only button in the following situations:"

See A11Y-01 and A11Y-02 when it is icon-only. The icon must also be instantly recognisable across systems (`list-add`, `configure`, `go-previous`, `search`).

## Keyboard

### A11Y-04: Make every control reachable and operable with the keyboard alone.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "attempt to interact with every UI element solely with the keyboard"

Unplug the mouse and walk through every page, dialog and menu. Controls built from `Item` or `Rectangle` plus `MouseArea` usually fail; use QtQuick Controls instead (A11Y-21).

### A11Y-05: Choose a sensible item with default focus on each page and dialog.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Make sure the item with default focus makes sense"

`focus: true` on the item, or `forceActiveFocus()` when the page opens.

### A11Y-06: Make the item with active focus visibly different, including from selected items in inactive views.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "each item with active focus looks visibly different from selected items in inactive views"

On a custom control draw the focus indicator from `visualFocus`, not `activeFocus`, so it shows for keyboard focus only.

### A11Y-07: Put custom interactive items in the Tab chain with `activeFocusOnTab: true`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-item.html, "This property holds whether the item wants to be in the tab focus chain."

Standard controls already do. The chain follows the parent, then the children in order.

### A11Y-08: Mark every interactive custom item focusable for assistive tools: `Accessible.focusable: true` and a role that implies it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-accessible.html, "All elements that the user can interact with should have focusable set to true"

### A11Y-09: Use `KeyNavigation` (`left`, `right`, `up`, `down`, `tab`, `backtab`) where the default order does not follow the visual order.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-keynavigation.html, "providing a convenient way to specify the item that should gain focus when an arrow or tab key is pressed"

### A11Y-10: Give frequently used functions a keyboard shortcut.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/accessible.html, "Define keyboard shortcuts for often used functionality."

See KEY-01 and KEY-02 for what a shortcut may be.

### A11Y-11: Do not put important text only in a hover tooltip.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Make sure no truly important text is only seen in a hover tooltip."

### A11Y-12: Start list and menu entry names with the distinctive part, so type-ahead selection works.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Name items in such a manner that the distinctive parts come first, so they are easier to select with the keyboard."

"Germany (Europe)", not "Europe/Germany".

## Pointer and touch

### A11Y-13: Make every control operable with left clicks and the virtual keyboard alone, with no right-click, hover, scroll or key-only paths.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "attempt to interact with every UI element solely with left-clicks from a pointing device and the virtual keyboard"

### A11Y-14: Show a preview of the dragged item during drag and drop, and end it either with success or the "cannot drag here" cursor.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "show a preview of the dragged item and either succeed or show the"

### A11Y-15: Show hover tooltips on press-and-hold for touch.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Verify that hover tooltips also appear on press-and-hold."

### A11Y-16: Show the virtual keyboard only when a text input has focus.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "the virtual keyboard appears only at the right times"

## Text size, audio, motion

### A11Y-17: Make the layout survive a larger system font (size 14): relationships stay visible and no text is cut off.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Increase the system-wide font size to 14 and verify that visual relationships are preserved and text doesn't get cut off."

Use layouts and implicit sizes rather than fixed heights; avoid fixed-size `Rectangle` backgrounds around text.

### A11Y-18: Do not communicate any information only by audio.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "verify that no information is only communicated via audio"

Pair a sound with a visible change or message.

### A11Y-19: Make animations follow the global animation setting: with animations disabled, transitions are instant and spinners show a static image.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Globally disable animations and verify that all animated UI elements either transition instantly"

Durations from `Kirigami.Units` follow the setting; literal durations do not (MOTION-01).

### A11Y-20: Do not blink UI elements; the text insertion point is the only exception.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Avoid blinking UI elements other than the text insertion point."

## Screen readers and `Accessible`

### A11Y-21: Prefer standard QtQuick Controls and Kirigami components; they carry accessibility metadata and keyboard handling already.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/accessible-qtquick.html, "So, by using existing controls, you are already off to a good start in making your Qt Quick application accessible."

### A11Y-22: Give custom items an `Accessible.name` that is short, matches the visible label and omits the control type.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-accessible.html, "Do not include the type of control you want to represent but just the name."

`Accessible.name: label.text`. For an equation, chart or image, use the content or its title.

### A11Y-23: Set `Accessible.role` on custom items to the semantic type of the control.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-accessible.html, "This flags sets the semantic type of the widget."

`Accessible.role: Accessible.Button`, `Accessible.CheckBox`, `Accessible.Slider`.

### A11Y-24: Add `Accessible.description` where the name alone does not say what the item does.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-accessible.html, "The description can be a little more verbose and tell what the item does"

### A11Y-25: Give custom buttons an `Accessible.onPressAction` with the same effect as a click.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/qml-qtquick-accessible.html, "This signal handler needs to have the same effect as tapping or clicking the button would have."

Also `onToggleAction`, `onIncreaseAction`, `onDecreaseAction` for toggles and sliders.

### A11Y-26: Give images, charts and other non-text content an accessible name and description.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://doc.qt.io/qt-6/accessible-qtquick.html, "Whereas textual content is inherently accessible, multimedia content is not."

`Accessible.role: Accessible.Graphic`; description says what the image shows.

### A11Y-27: Make the screen reader announce a label and a type for every element, for example "Create New Folder, Button".

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "It should say something intelligible and distinct for all elements."

Test with Orca and the screen off.

### A11Y-28: Expose tooltip text to screen readers through the `Accessible` attached properties.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Verify that all tooltip text is read by the screen reader via the `Accessible` attached properties"

### A11Y-29: Do not reuse the same accessible label for two controls in one window.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "no labels are used more than once in the same window"

Two "Remove" buttons in a list need distinct names, for example "Remove Germany".

## Inclusive wording

### INCL-01: Prefer neutral words over negative ones: Kill → Close, Execute → Run, Abort → Exit, Fatal → Critical, Illegal → Unauthorized, Slave → Worker.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/accessibility/, "Prefer neutral language over language referencing death, violence, crime, prejudice, stereotypes, or evil history."

More pairs from the page: End of life → End of support, Force → Require, Crippled or gimped → Broken or nonfunctional, Wiped out → Cleared.

### INCL-02: Do not make implicit assumptions about the user: abilities, age, gender, ethnicity, living situation, education, beliefs, income or technical skill.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Avoid implicit references to or assumptions about the user with respect to:"

### INCL-03: Say "home" instead of "house" or "apartment".

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Mode of living (for example, say “home” instead of “house” or “apartment”)"

### INCL-04: Say "system" instead of "computer", "phone" or "device".

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Type of computer (for example, say “system” instead of “computer”, “phone”, or even “device”)"

### INCL-05: Change icons as needed for different locales.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/accessibility/, "Icons rely on the user's cultural context to be understood. Ensure that icons are changed as necessary for different locales."
