# Layout and navigation

Prefix `SPACE-`, `LAYOUT-`, `MENU-`, `NAV-`, `RTL-`. Sources: the KDE HIG pages Layout and navigation, Simple by default, and the Kirigami tutorial pages on page rows and page stacks and on drawers.
Not found in a readable source and therefore not turned into rules: numeric values for `IconSizes` beyond the names in the HIG table, and a rule for the position of the navigation tab bar on tablets.

## Spacing and sizes

### SPACE-01: Use `Kirigami.Units` spacing (`smallSpacing`, `mediumSpacing`, `largeSpacing`) for spacing, margins and padding, not pixel literals.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/hig/simple_by_default/, "Standard spacing units with:"
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between groups of controls or text"

The values for each case are SPACE-04 to SPACE-10.

### SPACE-02: Make fixed sizes, including default and minimum window sizes, multiples of `Kirigami.Units.gridUnit`, not pixel literals.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/hig/layout_and_nav/, "Fixed-size UI elements, including default and minimum window sizes"

`gridUnit` is 18px; multiply it as needed (`Kirigami.Units.gridUnit * 30`).

### SPACE-03: Use `Kirigami.Units.cornerRadius` for rounded corners.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/hig/layout_and_nav/, "Corner radius for rounded UI elements"

### SPACE-04: Use no spacing (`0`) between a title and its subtitle.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between title and subtitle text"

### SPACE-05: Use `Kirigami.Units.smallSpacing` between a title/subtitle group and the content below it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between title/subtitle groups and other content below them"

### SPACE-06: Use `Kirigami.Units.smallSpacing` between directly related items and between controls sharing a logical group.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between other directly related items, or controls sharing a logical group"

### SPACE-07: Use `Kirigami.Units.largeSpacing` between groups of controls or text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between groups of controls or text"

### SPACE-08: Use `Kirigami.Units.mediumSpacing` between items in a toolbar, such as buttons and text fields.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Spacing between items in a toolbar"

### SPACE-09: Use no padding (`0`) between the window or page edges and frameless container views such as a full-bleed list.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Padding between window/page edges and"

### SPACE-10: Use `Kirigami.Units.largeSpacing` as padding between the window or page edges and all other UI elements.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Padding between window/page edges and all other UI elements"

### SPACE-11: Size icons in menu items and raised buttons with `Kirigami.Units.iconSizes.small`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Size of icons in menu items and raised buttons"

See ICON-01.

### SPACE-12: Size icons in flat and toolbar buttons, and in list items without a subtitle, with `Kirigami.Units.iconSizes.smallMedium`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Size of icons in flat/toolbar buttons and list items without subtitles"

### SPACE-13: Size icons in list items that have a subtitle with `Kirigami.Units.iconSizes.medium`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Size of icons in list items with subtitles"

## Positioning, grouping and responsive layout

### LAYOUT-01: Place items in the reading order of the user's language, most important first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Convey importance and workflow by placing items in the order that people read words in their language."

Leading item first: top-left in English, top-right in Arabic. Use layouts and anchors that mirror, not fixed `x` offsets. See RTL-02.

### LAYOUT-02: On a phone, put the most used tools in a bottom toolbar.

- Scope: `mobile`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "where the most commonly used tools live in a bottom toolbar"

### LAYOUT-03: Group related items together: titles with subtitles, similar actions (cut, copy, paste), opposite actions (back/forward, undo/redo), status icons sharing a container.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Group related items together."

### LAYOUT-04: Show grouping with spacing: less space between related items, more between groups, with separators or frames only if they do not look overwhelming.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Reducing the spacing between related items"
- Source: https://develop.kde.org/hig/layout_and_nav/, "Increasing the spacing between groups"

### LAYOUT-05: Do not make unrelated items look grouped.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Make sure items that _look_ grouped are in fact logically related."

### LAYOUT-06: Adapt window content to the window size and shape (maximized, tiled, narrow); do not assume the size it was designed at.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Adapt the app's window content in sane and sensible ways when maximized, tiled, or otherwise used at a different size or shape than how it was originally designed."

Test by resizing the window narrow on the desktop.

### LAYOUT-07: Put the toolbar above the content on desktop and below it on mobile or narrow windows.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Toolbar | Above the content area | Below the content area"

### LAYOUT-08: Put the sidebar before the content area; when narrow, make it visible on demand or the first page of the page stack.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Visible on demand in the leading position, or the first page in a page stack"

### LAYOUT-09: Put a contextual preview or tool view after the content area, visible on demand when narrow.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Contextual preview/tool view | Trailing the content area | Visible on demand in the trailing position"

### LAYOUT-10: Put the navigation tab bar above the content on desktop and below it on mobile.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Navigation tab bar | Above the content area | Below the content area"

### LAYOUT-11: Put the status bar below the content on desktop and omit it on mobile.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Status bar | Below the content area | Omitted"

### LAYOUT-12: Make a `Kirigami.GlobalDrawer` sidebar always visible on desktop with `modal: false`, and pull-out on demand when narrow.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "can be made always visible in widescreen/desktop mode by setting `modal: false`"

Typically `modal: !Kirigami.Settings.isMobile` or a width check. See NAV-07.

### LAYOUT-13: Give phones a mobile UI of their own; do not only scale down the desktop UI.

- Scope: `mobile`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Phones (even large ones) need an optimized mobile UI; do not just scale down a desktop UI."

Detect with `Kirigami.Settings.isMobile`; test with `QT_QUICK_CONTROLS_MOBILE=1`.

### LAYOUT-14: In tablet mode, enlarge small UI elements and hide menubars.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "by enlarging small UI elements and hiding menubars"

Detect with `Kirigami.Settings.tabletMode`; enable it for testing in System Settings, General Behavior.

### LAYOUT-15: Put view-specific controls that do not fit the main toolbar in a secondary toolbar under it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "place them in a secondary toolbar underneath the main toolbar"

### LAYOUT-16: Show contextual toolviews (previews, extra tools) in addition to the global navigation, not instead of it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Show these views in addition to the global-scope navigation UI; don't replace it."

Exception: when the navigation is itself contextual (a page thumbnail view), it may live in a tabbed sidebar of contextual views.

### LAYOUT-17: Make the main window large enough to show all labels and controls with no elision or overflow menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/simple_by_default/, "Make sure the app's main window is large enough to show its UI labels and controls with no elision or overflow menus."

Set `width`, `height`, `minimumWidth` from `Kirigami.Units.gridUnit` (SPACE-02).

### LAYOUT-18: In a QtWidgets app, build the basic layout with KXmlGui and sidebars with `QDockWidget`.

- Scope: `all`; toolkit: `widgets`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "In a QtWidgets app, KDE's basic GUI layout library in"

## Menus

### MENU-01: Do not add menu structures to a small or focused app; show actions in contextual toolbars or inline on content items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Small or focused apps often need no menu structures at all"

### MENU-02: Open a hamburger menu from a toolbar button with the `application-menu` icon.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "a menu that appears when clicking on a button located on the app's toolbar with the `application-menu` icon"

### MENU-03: Keep hamburger menu contents static and globally scoped; disable irrelevant items instead of hiding them.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Its contents are static and globally-scoped, with contextually irrelevant items disabled rather than being hidden."

### MENU-04: Do not put standard app and window management actions (Quit, Minimize) in a hamburger menu.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Don't put standard app and window management actions like"

### MENU-05: Show a hamburger menu by default only with about 15 items or fewer.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Only show a hamburger menu by default if its contents can be kept to about 15 items or fewer."

### MENU-06: For more than about 15 actions, use a menubar between the titlebar and the toolbar instead of a hamburger menu.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "place a real menubar between the titlebar and toolbar"

### MENU-07: Keep menubar items static; disable irrelevant items instead of hiding them.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "its contents are static and disabled when not relevant, rather than hidden"

### MENU-08: Make the menubar list all actions in the app so any can be reached at any time.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "the menubar shows all possible actions in the app, so users can access any of them at any time"

### MENU-09: On a narrow or mobile layout, replace the menubar with a hamburger menu button on the toolbar.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Menubar | Above the toolbar | Hamburger menu button on the toolbar"

### MENU-10: In a QtWidgets app with both a menubar and a hamburger menu, use `KHamburgerMenu` with a curated list of the most important actions.

- Scope: `all`; toolkit: `widgets`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "to give a medium-to-large app both a menu bar and a hamburger menu"

### MENU-11: On the desktop, set `isMenu: true` on a `Kirigami.GlobalDrawer` with few actions so it shows as a menu.

- Scope: `desktop`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "While panel-style global drawers can be useful in mobile environments, they might be too large on the desktop, especially when the application has few actions."
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "they turn into more traditional menus only on the desktop"

In menu mode headers and banners are not shown.

## Navigation

### NAV-01: Use `Kirigami.NavigationTabBar` only with five or fewer destinations; use a `Kirigami.GlobalDrawer` for more.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/layout_and_nav/, "With five or fewer destinations, use a"
- Source: https://develop.kde.org/hig/layout_and_nav/, "Otherwise, use a"

### NAV-02: For destinations that are not in a linear flow, provide a dedicated navigation control (tab bar or drawer).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "implement a dedicated navigational control to let the user jump from one destination to another"

### NAV-03: For a step-by-step flow, navigate with the Kirigami page stack, with breadcrumbs and back/forward buttons in the toolbar.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "mechanism built into Kirigami for this navigation model, with breadcrumbs and back/forward buttons in the toolbar for navigation"

### NAV-04: Represent the launch view as the first item of the navigation control.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "ensure that the view your app shows at launch is represented as its first item so users can easily get there again"

### NAV-05: Use the window's `pageStack` instead of your own `Kirigami.PageRow`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-pagerow_pagestack/, "In general you'll want to use a `pageStack` rather than implement your own"

From a page in another file, reach it with `applicationWindow().pageStack`.

### NAV-06: Add pages with `initialPage` or `push()`, remove them with `pop()`, and move between them with `goBack()` and `goForward()`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-pagerow_pagestack/, "There are only two ways of adding pages to a page row"
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-pagerow_pagestack/, "To delete a page from the page row, you should use"

### NAV-07: Put main-menu functions that are not specific to the current page in the `globalDrawer` of the `Kirigami.ApplicationWindow`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "any functions that are not specific to the current page but still significant to general navigation or interaction within the application"

### NAV-08: Show page-specific actions through a `Kirigami.ContextDrawer` (the page `actions`), not the global drawer.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "should be used to display actions that are only relevant in certain contexts"

On a wide window they appear in the top toolbar; when narrow they fold into a hamburger menu.

### NAV-09: Use a `Kirigami.OverlayDrawer` for a small list of options opened by long press or right click.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-drawers/, "you may want to use this kind of drawer when you want a small list of options to appear on a long press or right click"

`modal: true` darkens and dismisses on outside click; `modal: false` is an inline drawer.

## Right-to-left languages

### RTL-01: Check the layout in a right-to-left language by running with `LANGUAGE=ar_AR`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "you can test your app in right-to-left mode by running it in Arabic with `LANGUAGE=ar_AR [app_executable]`"

### RTL-02: Position items with anchors or `RowLayout`/`ColumnLayout` so they reverse in right-to-left languages.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "This works automatically for items using anchor-based positioning or Qt Layout objects such as `RowLayout` and `ColumnLayout`"

### RTL-03: Make text alignment reverse with the layout in right-to-left languages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "make sure text alignment has reversed too"

### RTL-04: Reverse custom progress or directional controls (star ratings, custom sliders) by hand.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Manually reverse any custom controls that show progress of directionality"

### RTL-05: For icons that show direction, layout or text, use the `-rtl` variants in right-to-left languages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "use the reversed versions that are suffixed with `-rtl`"

### RTL-06: Do not mirror images.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/layout_and_nav/, "Don't mirror images."
