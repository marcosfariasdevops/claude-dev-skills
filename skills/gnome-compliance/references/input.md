# Keyboard, pointer and touch

Prefixes `KEY-` (keyboard navigation, access keys, shortcuts), `POINT-` (pointer and touch). Sources: https://developer.gnome.org/hig/guidelines/keyboard.html, https://developer.gnome.org/hig/reference/keyboard.html, https://developer.gnome.org/hig/guidelines/pointer-touch.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html.
Not found in a readable source and therefore not turned into rules: a minimum click target size in pixels (the HIG gives none); the rows of the reference table are grouped into one rule per group instead of one rule per shortcut.

## Keyboard access

### KEY-01: Make every action possible with the keyboard, as with a pointing device.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "every action should also be possible with the keyboard"

Drag and drop in particular needs a keyboard alternative.

### KEY-02: Make every part of the UI reachable and operable with the keyboard, mainly with Tab.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "It should be possible to move around and interact with every part of your user interface using the keyboard."

### KEY-03: Test that the focus order is logical and traverses each UI element.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "you should test to make sure that the focus order is logical and traverses each UI element"

### KEY-04: Put a control label immediately before its control in the focus order.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Control labels should immediately precede their control in the keyboard focus order."

### KEY-05: Let arrow keys move around the UI directionally where possible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Where possible, arrow keys should allow moving around the UI in a directional fashion."

### KEY-06: Play the alert sound when Tab fails to move keyboard focus, where possible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "When possible, play the alert sound when tab fails to move keyboard focus."

### KEY-07: Support the standard navigation keys in custom UI.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Custom UI should support the standard navigation keys."

Tab and Shift+Tab move focus; Ctrl+Tab and Shift+Ctrl+Tab move focus where Tab has another function (text entries); Return activates the focused control or content item; Space toggles the state of a control; F10 opens the primary or secondary menu; Menu or Shift+F10 opens the context menu for the focused location; Esc closes the current transient container (menus, popovers, dialogs).

### KEY-08: Close a transient container (menu, popover, dialog) with Esc.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Close the current container, if it is transient (applies to menus, popovers and dialogs)"

### KEY-09: Open the context menu of the focused location with Menu or Shift+F10.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Open context menu for focused location"

### KEY-10: Open the primary or secondary menu with F10.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Open primary or secondary menu"

## Access keys

### KEY-11: Give an access key (mnemonic) to every labelled control as far as possible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "As far as possible, all labelled components should have an access key."

`use-underline` on labels, buttons and rows with `_` before the letter.

### KEY-12: Choose easy-to-remember access keys, normally the first letter of the label.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Normally this means using the first letter of the label."

### KEY-13: Avoid access keys on thin letters (i, l) or letters with descenders (g, y).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Avoid assigning access keys to “thin” letters"

### KEY-14: When access keys are scarce, give them to the most frequently used controls first, and prefer consonants to vowels.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Only assign vowels once no consonants are available."

### KEY-15: Translate access keys together with their strings and check them for conflicts in each translation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "access keys have to be translated together with the strings that they are taken from"

## Shortcut keys

### KEY-16: Use the standard GNOME shortcut for a function the app supports.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Use the standard GNOME shortcut keys if your app supports those functions."

The standard shortcuts are KEY-24 to KEY-31.

### KEY-17: Assign shortcuts to the most commonly used actions, but not to everything.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "don't assign shortcuts for everything"

### KEY-18: Build non-standard shortcuts from Ctrl and a letter.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Try to use Ctrl in combination with a letter."

### KEY-19: Use Shift+Ctrl and a letter for a shortcut that reverses or extends another function.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Shift+Ctrl and a letter is the recommended pattern for shortcuts that reverse or extend another function."

### KEY-20: Make shortcuts mnemonic.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Shortcuts should be as mnemonic as possible"

### KEY-21: Do not use Alt for shortcut keys; it conflicts with access keys.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Do not use Alt for shortcut keys, as this may conflict with access keys."

### KEY-22: Do not use the Super key in app shortcuts; the system reserves it.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Super should therefore not be used by apps."

### KEY-23: Avoid awkward reaches; prefer shortcuts usable with one hand for common operations.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/keyboard.html, "Don't assign awkward reaches."

## Standard shortcuts

### KEY-24: Use the standard basic shortcuts: Close Ctrl+W, Quit Ctrl+Q, Help F1, Side Pane F9, Menu F10, Keyboard Shortcuts Ctrl+?, Preferences Ctrl+,.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Closes the app, including all its windows."

Close closes the current tab or window; Quit closes the app with all its windows; F1 opens the help app on the page for the app; F9 toggles the utility pane; F10 opens the primary or secondary menu; Ctrl+? opens the keyboard shortcuts dialog; Ctrl+, opens the preferences window. In `AdwApplication`: `app.quit` with `<Control>q`, `win.show-help-overlay` with `<Control>question`, `app.preferences` with `<Control>comma`.

### KEY-25: Use the standard content and file shortcuts: New Ctrl+N, Open Ctrl+O, Save Ctrl+S, Save As Shift+Ctrl+S, Print Ctrl+P, Print Preview Shift+Ctrl+P, Send Ctrl+M, Properties Alt+Return.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Saves the current content item. In some cases this requires showing the save as dialog."

### KEY-26: Use the standard editing shortcuts: Undo Ctrl+Z, Redo Shift+Ctrl+Z, Cut Ctrl+X, Copy Ctrl+C, Paste Ctrl+V, Paste Special Shift+Ctrl+V, Duplicate Ctrl+U, Select All Ctrl+A, Deselect All Shift+Ctrl+A.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Reverts the last taken action."

### KEY-27: Use the standard search shortcuts: Find Ctrl+F, Find Next Ctrl+G, Find Previous Shift+Ctrl+G, Replace Ctrl+H.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Shows and focuses a find/search UI."

### KEY-28: Use the standard view shortcuts: Zoom In Ctrl++, Zoom Out Ctrl+-, Normal Size Ctrl+0, Reload Ctrl+R.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Resets the zoom level to the default."

### KEY-29: Use the standard formatting shortcuts: Bold Ctrl+B, Italic Ctrl+I, Underline Ctrl+U.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Toggles bold formatting for the current text selection."

### KEY-30: Use the standard bookmarking shortcuts: Add Bookmark Ctrl+D, Edit Bookmarks Ctrl+Alt+D.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Adds a bookmark for the current location."

### KEY-31: Use the standard navigation shortcuts: Back Alt+Left, Forward Alt+Right, Up Alt+Up, Home Alt+Home, Enter Location Ctrl+L, Previous Page PageUp, Next Page PageDown, First Page Ctrl+Home, Last Page Ctrl+End.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Navigates to the parent location."

### KEY-32: Do not use the legacy system shortcuts for app actions: Alt+Tab, Alt+F4, Alt+F5 to F8, Ctrl+Alt+Tab, Alt+Space, Ctrl+Alt+Delete and their Shift variants.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "The following shortcuts should be avoided by apps, since they are used by the system."

## Keyboard shortcuts dialog

### KEY-33: Provide a keyboard shortcuts dialog listing the app's shortcuts, opened with Ctrl+?.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "Opens the keyboard shortcuts dialog."

Use `AdwShortcutsDialog` (libadwaita 1.8) with `AdwShortcutsSection` and `AdwShortcutsItem`; set an `accelerator` or an `action-name` on each item so the keys stay in sync with the action.

### KEY-34: Categorize shortcuts in the dialog into sections that follow menu bar conventions, with general shortcuts in General rather than File.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "shortcuts should be categorized into sections"

### KEY-35: Split a section that gets too long into groups with unnamed sections.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/reference/keyboard.html, "it can be further subdivided using unnamed sections"

An `AdwShortcutsSection` without a `title`.

### KEY-36: Load `AdwShortcutsDialog` through the automatic resource loading of `AdwApplication`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ShortcutsDialog.html, "The recommended way to use `AdwShortcutsDialog` is via `AdwApplication`‘s automatic resource loading."

Put it in `gtk/help-overlay.ui` in the app's resource base path.

## General pointer and touch

### POINT-01: Design the UI to be easy to use with the full range of pointing devices, and say so if a specific device is required.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "If an app requires a specific type of device in order to be used, this expectation should be clearly communicated to the user."

### POINT-02: Design for contexts where pointer accuracy and control is low.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "design for contexts where pointer accuracy and control is low"

### POINT-03: Make click targets large enough to be comfortable with different pointing devices and abilities.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Click targets should be large enough to be comfortably used with different pointing devices and physical abilities."

### POINT-04: Do not rely exclusively on buttons or controls that only some pointing devices offer.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Buttons and controls which are only available on some pointing devices should not be exclusively relied upon for particular actions."

### POINT-05: Avoid physically challenging actions such as double-clicking and chording.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Actions which are physically challenging to accomplish, such as double-clicking or chording"

### POINT-06: Do not name specific input devices or their buttons in the UI text ("move the mouse").

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "text should not instruct users to "move the mouse""

### POINT-07: Do not rely on pointer hover to reveal actions or essential information.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Pointer hover should not be relied upon for revealing actions or essential information."

Hover-only buttons and tooltip-only information fail on touchscreens.

### POINT-08: Make every action that works with a pointing device possible with the keyboard.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "all actions which can be accomplished with a pointing device should also be possible with a"

## Primary and secondary actions

### POINT-09: Make the primary action activate, open or select.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "The primary action activates, opens or selects."

### POINT-10: Make the secondary action show additional actions for the target, typically a context menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "The secondary action should display additional actions for whatever is being pointed at, typically through a context menu."

`GtkGestureClick` with button 3 and a long press on touch; `GtkPopoverMenu`.

### POINT-11: Do not put alternative actions such as delete or remove on the secondary action alone.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "not be used for additional alternative actions, such as delete or remove"

### POINT-12: Show a context menu only if there is a set of relevant menu items to expose.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "only provide a context menu if there is a set of relevant menu items to expose"

### POINT-13: Make the secondary action available from the keyboard.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "be accessible with a"

### POINT-14: Do not use the middle mouse button in app designs.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "it is not recommended to make use of this in app designs"

## Scrolling, panning and zooming

### POINT-15: In a view that scrolls, use the scroll wheel (mouse), two-finger drag (touchpad) and single-finger drag (touchscreen) to scroll, and Ctrl+scroll wheel or pinch to zoom.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Views which scroll and don't pan should use the following behaviors:"

### POINT-16: In a view that pans, use click+drag (mouse), click+drag or tap then drag (touchpad) and single-finger drag (touchscreen) to pan, and the scroll wheel, two-finger drag or pinch to zoom.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "views which pan rather than scroll should use the following behaviors:"

## Cancelling and reserved gestures

### POINT-17: Cancel a pointer operation in progress, such as drag and drop or drawing a shape, with Esc.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "Pressing Esc while a pointer operation is in progress should cancel it."

### POINT-18: Do not use three and four finger gestures or drags from the top and bottom screen edges; the system reserves them.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/pointer-touch.html, "three and four finger gestures are reserved for use by the system, so these should be avoided by apps"

Two-finger gestures and drags from the left and right screen edge are free to use.
