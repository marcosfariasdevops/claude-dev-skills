# Icons

Prefix `ICON-`. Sources: https://develop.kde.org/hig/icons/, https://develop.kde.org/hig/icons/localization/. Rules on drawing icon artwork (colorful and monochrome icon pages) are left out; only choosing and using icons in an app is covered.
Not found in a readable source: a rule on which icon sizes `Kirigami.Units.iconSizes` offers beyond `small`, `smallMedium` and `medium` named in the HIG.

## Choosing an icon

### ICON-01: Icon sizes use `Kirigami.Units.iconSizes`, not pixel literals.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/hig/icons/, "any context where the icon size is not automatically chosen for you"

`Kirigami.Units.iconSizes.small`, `smallMedium`, `medium`, `large`.

### ICON-02: Take icons from the icon theme by name (`icon.name`), not bundled image files (`icon.source` with a path).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/icons/, "Don't bundle custom icons with your app or specify pixmaps for your icons."

In C++ use `QIcon::fromTheme()`. Call `KIconTheme::initTheme()` first (APP-06).

### ICON-03: Prefer universal icons (`list-add`, `edit-delete-remove`) to specific ones.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Prefer universal icons where possible"

### ICON-04: Use a universal icon when it has a text label or when the surrounding context makes its target obvious.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Icon is accompanied by a text label explaining its function"

### ICON-05: Use specific icons (`folder-add`, `bookmark-remove`) when several items in one toolbar or menu would otherwise share one icon.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Sharing a toolbar or menu with any other items that would have the same icon if they all used Universal icons"

### ICON-06: Check the app with the Breeze icon theme.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "ensure your app looks perfect with Breeze"

The user may switch themes; Breeze is the reference.

## Destructive actions

### ICON-07: Use `edit-delete` for actions that delete files or destroy user content.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Use a red trash can via the `edit-delete` icon for actions that delete files or destroy content the user has created."

### ICON-08: Use `edit-delete-remove` for actions that remove abstract or standard items in a way that can be restored.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Use a red X via the `edit-delete-remove` icon"

### ICON-09: Do not use icons with red elements or X symbols for non-destructive actions.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Avoid the use of icons with red elements or X symbols for non-destructive actions."

### ICON-10: Use `trash-empty` for “Move to Trash” actions and put “move to trash” in the label.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "use a black trash can via the `trash-empty` icon"

## Icon-only buttons

### ICON-11: Show text on buttons by default.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Most buttons should also include text."

See ICON-12 for exceptions.

### ICON-12: Use an icon-only button only to save horizontal space for content, for groups of related icons that explain each other, or for actions outside the core workflow.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Only use an icons-only button in the following situations"

### ICON-13: Omit button text only if the icon is instantly recognizable.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "only proceed with the plan to omit text if an icon can be found that uses instantly recognizable imagery common across all operating systems and apps"

Examples: `list-add`, `configure`, `go-previous`, `print`, `go-home`, `search`, `edit-delete`, `media-playback-start`, `open-menu`.

### ICON-14: Show the button text when in doubt.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "If in doubt, show the button's text."

If that is too many buttons, show fewer, use `Kirigami.ActionToolBar` with overflow, or merge into one menu button.

### ICON-15: Hide the text of an icon-only button with `display: AbstractButton.IconOnly`, and keep `text` set.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Always set the"

See A11Y-01 and A11Y-02.

## Icons on buttons, menus and lists

### ICON-16: Set an icon on every button and menu item that has text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Set an icon on every button and menu item"

### ICON-17: Do not use the same icon for several visible buttons or menu items.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "making sure not to use the same icon for multiple visible buttons or menu items"

Pick other icons or more specific ones.

### ICON-18: Give a parent menu item or menu button an icon that fits all of its children.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "For icons on parent menu items or buttons that open menus, use symbolism relevant to all child menu items."

### ICON-19: Vary the leading icons of list items; if they cannot differ, show none.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "If this is impossible, don't show any icons."

### ICON-20: Put at most two icon-only action buttons at the end of a list item, preferably none.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Keep the number of buttons to two at most, and prefer zero to one."

Use simple universal icons for obvious actions (delete, edit).

### ICON-21: For many or complex per-item actions, open a sub-page when the item is clicked instead of inline buttons.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "don't use inline actions. Instead, push a sub-page"

## Symbolic and full-colour icons

### ICON-22: Use symbolic icons at `small` size, and almost always at `smallMedium`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "`small` (16x16) | Symbolic"

Full-color at `smallMedium` is acceptable only in lists with very few items.

### ICON-23: Use full-color icons at `medium` size and larger.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "`medium` (32x32) and larger | Full-color"

### ICON-24: Ask for a symbolic icon by appending `-symbolic` to the icon name.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "append `-symbolic` to the name of the icon you're asking the icon theme to provide"

This is only a preference; the icon theme decides.

### ICON-25: Overlay icons on content or other icons only if their names begin with `emblem-`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "only use overlay icons whose names begin with `emblem-`"

### ICON-26: Use `KStandardActions` for standard actions so they get the standard icon.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "so that it gets a standard icon, too"

## Application icon

### ICON-27: Ship an application icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/, "Every app needs a great icon."

See APP-01.

## Right-to-left

### ICON-28: Check that forward and back icons follow the reading direction in right-to-left locales.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/localization/, "Navigational icons are the most important icons in your interface when localizing"

Test with `LANGUAGE=ar_AR` (I18N-27).

### ICON-29: Do not mirror media playback icons or progress bars in right-to-left locales.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/localization/, "Media playback icons (and progress bars) should be represented in the same direction in LTR and RTL."

### ICON-30: Do not mirror icons that show handedness, such as a magnifying glass.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/localization/, "Leave icons depicting handedness unmirrored when localizing them."

### ICON-31: Do not mirror clock and circular-time icons.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/icons/localization/, "Clocks always turn clockwise to represent the forward progression of time."
