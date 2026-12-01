# Design principles

Prefix `FLOW-`, `SAFE-`, `SET-`, `KEY-`. Sources: the KDE HIG pages Simple by default, Powerful when needed and Layout and navigation (laptop guidance), and the Kirigami drawers tutorial page.
Not found in a readable source and therefore not turned into rules: the icon names for destructive actions (they live on the HIG icons page, not read for this file).

## First run, workflows and progress

### FLOW-01: Show something actionable when the app first launches and guide the user through the primary flow.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Show something actionable when the app is first launched, and guide the user through the app's initial or primary interaction flow."

### FLOW-02: Do not make the user hunt for the obvious next step or decide something they do not understand yet.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Don't waste the user's time by requiring them to hunt around for the obvious"

### FLOW-03: Show a `Kirigami.PlaceholderMessage` in empty views.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "to display placeholder messages in empty views."

### FLOW-04: Give a `Kirigami.PlaceholderMessage` an icon, explanation text and ideally a `helpfulAction` button.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Include an icon, explanation text, and ideally a"

### FLOW-05: In a content viewer, show a placeholder that opens a file or folder; show recent content when there is no privacy concern.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "show a placeholder message to open a file, point to a folder full of files, or otherwise get the user's content into the app"

### FLOW-06: In a front-end for an online service, store credentials with KWallet and log in automatically on later launches.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Remember the account's credentials using"
- Source: https://develop.kde.org/hig/simple_by_default/, "log the user in automatically on subsequent launches"

### FLOW-07: In a utility app, show the primary function at once, with no configuration needed first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "show the UI for the primary function as simply and obviously as possible without making the user configure anything or hunt for the “do it” button"

### FLOW-08: For a specialized app or unfamiliar feature, write a sentence or two saying what it is used for.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "write a sentence or two of text explaining what the app or feature is used for"

### FLOW-09: Use a first-run wizard only in a complex app, for mandatory setup or as an optional, skippable tutorial.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Only use a first-run wizard in a complex app, for one of the following:"

### FLOW-10: Do not ask for preferences or optional settings in a wizard.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Don't ask the user to express preferences or make decisions about optional settings in a wizard"

### FLOW-11: Preselect the last-used or most likely choice (such as a device) instead of asking every time; skip the step when there is only one.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "preselect the last-used device or the one most likely to be useful"

### FLOW-12: Let the user rename files and folders inline, not in a separate modal dialog.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Allow the user to rename files and folders inline, rather than with a separate modal dialog box."

### FLOW-13: Do not show controls that are not relevant in the current context.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "don't bombard the user with extraneous UI controls that aren't interactive or relevant in their current context"

### FLOW-14: Condense related buttons into a single button that opens a menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Condense related buttons into a single one that opens a menu."

### FLOW-15: Show only contextually relevant actions with `Kirigami.Page.actions` and context drawers.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "which show only actions contextually relevant to the visible content"

See NAV-08.

### FLOW-16: Keep the most important functionality visible by default; do not hide it behind menus, hover-only controls, shortcuts or gestures.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "keep it visible by default; don't hide it behind menus, controls that appear on hover, keyboard shortcuts, or gestures"

See KEY-03.

### FLOW-17: Show a progress indicator for tasks that take longer than one second.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Display a progress indicator for tasks that take longer than a second."

### FLOW-18: Use `QtQuick.Controls.BusyIndicator` when progress is inherently indeterminate.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "If the progress is inherently indeterminate, use a"

### FLOW-19: Use `Kirigami.LoadingPlaceholder` for progress that is always determinate or switches between determinate and indeterminate.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "for progress that is always determinate or can vary between determinate and indeterminate"

### FLOW-20: Prefer determinate progress when the remaining count or time is known.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Prefer determinate progress indication when an exact count of remaining tasks or time is known."

### FLOW-21: Avoid custom styling and minimize custom components; use the standard controls and units.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Avoid custom styling and minimize the use of custom components."

See COLOR-01, SPACE-01, ICON-01, MOTION-01.

### FLOW-22: Tune default settings for new users unfamiliar with the app.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Optimize default settings for new users unfamiliar with the app"

### FLOW-23: In large project-based apps and file-based apps, restore the active view, open files and scroll positions on relaunch.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "it also makes sense to remember the active view, set of open files, and scroll positions within documents"

The window size and position are APP-07.

### FLOW-24: In small utility apps and viewers, do not restore state; show recent files from `KRecentDocument` instead.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Don't remember state and open files in small utility apps"

### FLOW-25: Add files opened outside the standard Open dialog to the recent files list with `KRecentDocument`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "manually add them to the recent files list using `KRecentDocument`"

## Safety, undo and trash

### SAFE-01: Put data-destroying actions in a menu or sub-page so a stray click cannot trigger them, or ask for confirmation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Use menus or sub-pages to hide features that destroy data or difficult-to-restore content so they can't be triggered by a stray click, or else use a confirmation dialog."

Confirmation text: TEXT-03.

### SAFE-02: Move files to the trash; do not delete them immediately.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Move files to the trash, don't delete them immediately."

### SAFE-03: Make anything easy to remove equally easy to get back.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "The easier something is to remove from the app, the easier it should be to get it back."

### SAFE-04: Offer undo for every action that removes content that is not trivial to re-add.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Offer an undo for every action that removes content not trivial to re-add."

### SAFE-05: When deletion must be immediate, defer the delete until the undo option has been dismissed.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "employ a deferred deletion approach by postponing the underlying delete operation until after the user has dismissed the option to undo it"

### SAFE-06: Make the undo UI dismissable and non-modal.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Make the UI for undo actions dismissable and non-modal so it doesn't annoy the user."

### SAFE-07: Use `showPassiveNotification` for undo when losing the option is not catastrophic.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "is good for cases where losing the option to undo is not catastrophic"

It disappears by itself after a few seconds.

### SAFE-08: Use a `Kirigami.InlineMessage` for undo after truly destructive actions such as deleting files.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "is better for truly destructive actions such as deleting files"

It does not disappear automatically.

### SAFE-09: Mark destructive actions with the standard destructive-action icons.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "standard iconography for destructive actions"

## Settings

### SET-01: Make a setting choose between supported behaviors; do not add settings that only switch a feature on or off.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Settings to simply enable or disable a feature entirely are warning signs of sloppy design."

### SET-02: Do not impair the default experience for visual customization; defer to the platform styling and theming.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Visual customization is of secondary importance, so don't impair the default user experience in pursuit of it."

### SET-03: Do not add settings to avoid a design decision or to work around your own bugs.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Don't use customizability to avoid making design decisions, work around your own bugs"

### SET-04: Do not add settings that override platform settings or styling, except an app-specific copy of a Plasma global setting on non-Plasma platforms.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Don't use customizability to override platform settings or styling"

### SET-05: Build configuration pages with `Kirigami.FormLayout`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "to build your configuration pages."

### SET-06: Apply saved settings immediately; do not require restarting the app.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Apply newly-saved settings immediately; don't require re-launching the app."

### SET-07: Do not hide settings on a page or view named "Advanced".

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Avoid hiding settings on pages or views named"

### SET-08: Use progressive disclosure: show a simple form first, with optional details on a sub-page, separate window or collapsed view.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "What works better is a progressive disclosure model where a view first presents data or settings in a simplified form"

### SET-09: A custom downloader UI for KNewStuff content must warn users that the content is of unknown stability and safety.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "it is your responsibility to warn users that this content represents a digital Wild West"

## Shortcuts and gestures

### KEY-01: Do not use the `Meta` key in app shortcuts.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Don't use the `Meta` key for app-specific shortcuts; this is reserved for global shortcuts."

### KEY-02: Build shortcuts from a modifier and an alphanumeric key, never a function key alone.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/layout_and_nav/, "Set shortcuts using modifier and alphanumeric keys; never just a function key, as these can be hard to access on laptops."

### KEY-03: Treat shortcuts and context menus as accelerators: never the only way to reach a function.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "never rely exclusively on keyboard shortcuts or context menus to access functionality"

Primary workflows and their controls must be visible by default. See FLOW-16.

### KEY-04: Provide keyboard shortcuts and context menus for experts.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Expert users love to streamline their tasks with keyboard shortcuts and context menus, so make sure to implement them!"

### KEY-05: Give every action a keyboard shortcut, or let the user assign shortcuts.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "Either assign a keyboard shortcut to every action that can be performed, or at least make shortcuts assignable by the user."

### KEY-06: Use the standard shortcut for standard actions (`KStandardShortcut`, `StandardKey` in QML).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "For standard actions, use the shortcuts provided by"
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "shortcut: StandardKey.Quit"

### KEY-07: Implement only two-finger gestures, on touchpads and touchscreens.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/powerful_when_needed/, "only implement two-finger gestures in your app"

Three- and four-finger gestures conflict with system gestures.

### KEY-08: Scroll pixel by pixel for touchpad two-finger scrolling, not by a fixed number of rows.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "scrolling for touchpad two-finger scroll gestures, instead of jumping a certain number of rows."
