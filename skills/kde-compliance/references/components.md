# Components

Prefix `LIST-`, `VIEW-`, `TAB-`, `TABLE-`, `HELP-`, `BUTTON-`, `INPUT-`, `DIALOG-`, `LINK-`, `MSG-`, `NOTIFY-`. Sources: KDE HIG pages https://develop.kde.org/hig/displaying_content/, https://develop.kde.org/hig/getting_input/ and https://develop.kde.org/hig/status_changes/ (without its Color section), and the Kirigami tutorial pages https://develop.kde.org/docs/getting-started/kirigami/components-dialogs/, components-inlinemessages/, components-listview/, components-scrollablepages_listviews/, components-actiontoolbar/, components-formlayouts/ and components-controls/.
Not found in a readable source and therefore not turned into rules: numeric sizes or limits for dialogs, tooltip delay or text length, and passive notification duration. The Color section of the status page belongs to another file.

## Lists and grids

### LIST-01: Show multiple items in a `ListView` or `GridView`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "display them in a"

Use `QtQuick.ListView` or `QtQuick.GridView`, not a `Column` or `Flow` of repeated items.

### LIST-02: Use a list for mostly textual content and a grid for mostly visual content.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Lists are faster to visually scan and handle long text better."

Grids fit wide views, large items and content where scrolling is undesirable. Letting the user pick, or switching by window width, is reasonable.

### LIST-03: Build list and grid items from the standard QtQuick.Controls delegates (`ItemDelegate`, `CheckDelegate`, `RadioDelegate`, `SwitchDelegate`, `SwipeDelegate`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "which makes them inherit the common KDE styling automatically."
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-listview/, "You should prefer using the upstream Qt delegates where possible."

### LIST-04: When the Qt delegates are not enough, use the Kirigami delegates (`SubtitleDelegate`, `CheckSubtitleDelegate`, `RadioSubtitleDelegate`, `SwitchSubtitleDelegate`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "If the content is more complex than what the Qt `Delegate` items provide, use one of the pre-made"
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-listview/, "Kirigami provides its own equivalents, with the added functionality of subtitles and icons:"

`Kirigami.TitleSubtitle` and `Kirigami.IconTitleSubtitle` go into a Qt delegate's `contentItem`.

### LIST-05: Custom delegates override `contentItem` of a standard delegate instead of starting from a bare `Item`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "If none of these are sufficient, override the"

This keeps hover, press and focus styling. See LINK-03.

### LIST-06: Put the controls that add items to a list or grid in `Kirigami.Action`s on a `Kirigami.InlineViewHeader`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Implement controls used to add content to list or grid views as"

### LIST-07: Put the control that removes a list or grid item on the item itself, and keep it visible without hover.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Place controls used to remove list or grid items inline, on the items themselves. Make them visible, rather than appearing on hover."

A hover-only remove button is unreachable by touch and keyboard.

### LIST-08: Show the selected or actively used list or grid item in bold text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Use bold text for the selected or actively-used list or grid item."

### LIST-09: Set `Kirigami.Theme.useAlternateBackgroundColor: true` on list items that have extra items at their right side.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "For list items with extra items on their right sides, use alternating background colors by setting"

The alternating background helps the eye pair the right-hand content with the left-hand content.

### LIST-10: A delegate sets its own width from the view with `ListView.view.width`, not `anchors.fill: parent`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-listview/, "you will probably never want to use `anchors.fill: parent`."

A delegate does not need the view's height; only the width. Inside a `Kirigami.ScrollablePage` the view needs no `anchors.fill` either.

### LIST-11: Do not put a `ScrollView` inside a `Kirigami.ScrollablePage`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "are already inside a `ScrollView`."

Put the `ListView` directly in the page.

### LIST-12: Show a `Kirigami.PlaceholderMessage` in a list view that can be empty.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "with some instructions in case the list view is empty."

Declare it inside the `ListView`, centered, with `visible: count === 0`.

### LIST-13: Put a list's search field in the page header (`titleDelegate` or `header`) as a `Kirigami.SearchField`, and filter with `KSortFilterProxyModel`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-scrollablepages_listviews/, "A search field is often added to a"

See INPUT-18.

## Views

### VIEW-01: Do not use `Kirigami.OverlaySheet` to get input (a `TextField`, `ComboBox` and the like inside it); use a Kirigami dialog.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/displaying_content/, "Don't use it for getting input or if the content is never tall enough to be scrollable."

### VIEW-02: Push a new page on the page stack when the content takes all or nearly all of the window or view.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Push a new Page on the page stack if the content will take up all or nearly all of the window or view area."

`pageStack.push(...)`.

### VIEW-03: Use `Kirigami.OverlaySheet` only for auxiliary, read-only, narrow, scrollable content.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "to display auxiliary views of read-only narrow scrollable content."

### VIEW-04: Do not use `Kirigami.OverlaySheet` for content that is never tall enough to scroll.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Don't use it for getting input or if the content is never tall enough to be scrollable."

Use a `Kirigami.Dialog` instead. See VIEW-05.

### VIEW-05: For all other on-demand content, including input, use one of the `Kirigami.Dialog` classes.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "For all other uses — including getting input from the user — use one of the"

`Kirigami.Dialog`, `Kirigami.PromptDialog`, `Kirigami.MenuDialog`. See DIALOG-01.

### VIEW-06: Give every popup, box or dialog overlaid on the main content a contrasting outline around its edge.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "add a contrasting outline around the edge of the overlaid element."

Without it the popup blends into the background in a dark color scheme. Kirigami dialogs and menus already do this; check custom `Popup`s.

### VIEW-07: Keep frames, spacing and padding around the main content view to a minimum.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Avoid unnecessary frames, spacing, and padding around content views."

No extra `Frame`, `GroupBox` or card around a `ListView` that already fills the page.

## Tabs

### TAB-01: Use tabs only to switch between related views at the same level of hierarchy in a page or window.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Use tabs to let the user switch between related views sharing the same level of hierarchy within a page or window."

### TAB-02: Build mutable tabs (documents, editable views) with `QtQuick.Controls.TabBar`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "They are used for documents or editable views, and implemented with"

Mutable tabs are the ones the user opens, closes and re-arranges.

### TAB-03: Place the tab bar of mutable tabs above the content view.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Tab bar located above the content view"

### TAB-04: Make mutable tabs re-orderable.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Tabs are re-orderable"

### TAB-05: Make mutable tabs span the available width.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Tabs span the available width"

### TAB-06: Show a visible close button on every mutable tab.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Tabs show visible close buttons"

### TAB-07: Build immutable tabs (grouping settings, contextual tool view pages) with `Kirigami.NavigationTabBar`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "They are for grouping settings or Contextual Toolview pages, and implemented with"

It may sit above or below its view. NAV-01 limits the destination count.

### TAB-08: Give every page of an immutable tab bar its own controls and content.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Make sure every page has unique controls and content."

### TAB-09: In a QtWidgets app, set a `QTabBar` with immutable contents to `expanding` and its `QTabWidget` to `documentMode`.

- Scope: `all`; toolkit: `widgets`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "In QtWidgets applications, set QTabBars with immutable contents to"

### TAB-10: Hide the tab bar when there is only one tab.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "all tabbed views should hide the tab bar when there's only one tab"

### TAB-11: Bind the standard tab-switching shortcuts from `KStandardShortcut`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "implement standard keyboard shortcuts for switching with"

`KStandardShortcut::tabNext` and `tabPrev`. Also see KEY-01 and KEY-02.

### TAB-12: Use a sidebar or another switching control, not tabs, when users will switch between more than 4 or 5 tabs on desktop.

- Scope: `desktop`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "On the desktop, tab views scale poorly beyond 4 or 5 tabs."

### TAB-13: Use no more than two tabs on mobile.

- Scope: `mobile`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "And on mobile, they can become unworkable with more than just two."

## Tables and trees

### TABLE-01: Use a `TableView` for items with three or more pieces of data that the user compares across items.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "to display lists of items with 3 or more pieces of data per list item, where being able to quickly compare the data across list items makes sense."

### TABLE-02: Put each piece of data in its own table column.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Put each piece of data in its own column."

### TABLE-03: Use a list view instead of a table when there would be only two columns, or when sorting a column makes no sense.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "If you would ever end up with a table that has only two columns, or where sorting or reversing the order of any column does not make sense, instead use a list view."

### TABLE-04: Avoid tree views; prefer a list view with collapsible sections.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Minimize the use of tree views, as they tend to be confusing for regular users"

`ListView.section` with a collapsible header.

### TABLE-05: Use a tree view only in an app for technical users whose content is inherently a tree.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Only use a tree view in an app meant for technical users where the content being shown already has an inherent tree-like structure"

Example from the source: a tree of system processes. `QtQuick.TreeView`.

## Help

### HELP-01: Put help text of one brief sentence inline, below the control it explains.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "place it inline below the control it affects."

A `Controls.Label` under the control, or `Kirigami.FormData` subtitle text.

### HELP-02: Put help text of up to two sentences that describes a whole page inline at the top of the page.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "place the text inline, at the top of the page."

### HELP-03: Use a tooltip for help only where there is no space for inline text (a menu item, for example).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "If there is no space in the current context (e.g. for a menu item), place the text in a tooltip."

`QQC2.ToolTip.text`, `QQC2.ToolTip.visible`.

### HELP-04: Do not put important text in a tooltip that appears on hover.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Don't put any truly important text in a tooltip that appears on hover."

Touchscreen users cannot hover, and many mouse users never do.

### HELP-05: Use `Kirigami.ContextualHelpButton` for help longer than a sentence, or help the user must read.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "If the tooltip's text is longer than a sentence, or it's important that the user reads it, use a"

In QtWidgets: `KContextualHelpButton`.

### HELP-06: Use `Kirigami.ContextualHelpButton` when several inline descriptions would make the UI look overrun.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Using this component can also be a good idea even for shorter explanations if the UI would otherwise look overrun with multiple inline descriptions."

### HELP-07: Put the help text in a collapsed section with a “Details” or “Show More” button when it is unclear what a help button refers to or the user may want it open.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "put the text in a collapsed section."

### HELP-08: Do not rely on a manual for an app of low to moderate complexity; improve the UI instead.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "A well-designed app of low to moderate complexity does not require written documentation to use."

### HELP-09: Ship a manual only for highly technical, specialized professional apps, and first try to make the app usable without it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Manuals and formal documentation are acceptable for highly technical and specialized professional apps"

### HELP-10: In a QtWidgets app, set `setToolTip()` for short help and `setWhatsThis()` for detailed help, and make What's This discoverable with `KToolTipHelper`.

- Scope: `all`; toolkit: `widgets`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/displaying_content/, "Make the `whatsThis()` help text discoverable for users by using the"

`KToolTipHelper` is already on when the main window inherits `KMainWindow`, and it adds action shortcuts to tooltips.

## Buttons

### BUTTON-01: Avoid checkable buttons (`checkable: true` on `Button` or `ToolButton`); use a `Switch` or `CheckBox`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/getting_input/, "Avoid making buttons checkable (by setting their `checkable` property to `true`)"
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-controls/, "a different control might be more user friendly."

### BUTTON-02: Use a `ToolButton` in a toolbar (floating, or in the header or footer of a window, page or scrollable view).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Use a ToolButton on a toolbar."
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-controls/, "There is a specific button type meant for use in toolbars,"

### BUTTON-03: Use a `RoundButton` only as a fixed, floating button over a scrollable content view, especially an image view.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Use a RoundButton overlaid in a fixed “floating” position over a scrollable content view, especially an image view."

### BUTTON-04: Give a `RoundButton` an icon and no text, and choose an icon that conveys the action without ambiguity.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "This kind of button never has text, so choose an icon that"

See A11Y-01 for the screen-reader label.

### BUTTON-05: Use a plain `Button` everywhere else.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "For all other cases, use a Button."

### BUTTON-06: If a checkable button is unavoidable, treat it as a checkbox that looks like a button, or use a normal button whose text and icon change with the state.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "treat it as a checkbox that happens to look like a button"

The text must describe what happens on press, not the current state.

### BUTTON-07: Use `Kirigami.ActionToolBar` for a custom toolbar so actions that do not fit move to an overflow menu.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-actiontoolbar/, "will display as many of them as possible, providing an overflow menu for the ones that don't fit."

Assign `Kirigami.Action`s to `actions`. Do not hand-build a `RowLayout` of `ToolButton`s that clips.

### BUTTON-08: Put a custom `Kirigami.ActionToolBar` near the top or bottom of the page and spread it across the width.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-actiontoolbar/, "it is usually a good idea to stick to UI conventions and put your toolbar near the top or bottom of your page and to have it spread width wise."

## Two-state and multi-choice controls

### INPUT-01: Use a `Switch` for a setting that takes effect immediately.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Use a Switch for “instant apply” controls that take effect immediately."

No Apply or OK button behind it.

### INPUT-02: Use a `CheckBox` for every other two-state setting, including toggle-able list items.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Use a CheckBox for everything else — including for toggle-able list items."

For a toggle-able list row use `CheckDelegate` or `Kirigami.CheckSubtitleDelegate`.

### INPUT-03: Use a `Switch` or `CheckBox` only when both states are obvious from a single label.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "are both used for two-state settings where both states are obvious with a single label."

If the opposite state is not obvious, use RadioButtons (INPUT-05).

### INPUT-04: Do not change the label or icon of a `Switch` or `CheckBox` when its state changes.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Don’t change the label or icon when the state changes"

### INPUT-05: Use `RadioButton`s for three or fewer options with short text when vertical space is plentiful.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "For 3 or fewer options with short text where vertical space is plentiful, use RadioButtons."

### INPUT-06: Use a `ComboBox` for up to 10 options, or when vertical space is limited.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "For up to 10 items, or where vertical space is limited, use a ComboBox."

### INPUT-07: Use a scrollable list view for more than 10 options.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "For more than 10 options, use a scrollable"

### INPUT-08: Order options logically, or alphabetically when no logical order exists.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "In all cases, arrange items in a logical order; if none exists, alphabetical is a good default."

### INPUT-09: Parent each group of `RadioButton`s to its own item.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-controls/, "Radio buttons are exclusive by default: only one button can be checked in the same parent item."

Two unrelated groups sharing one parent exclude each other.

## Sliders and spin boxes

### INPUT-10: Use a `Slider` for bounded input where speed matters more than precision.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "for bounded input where fast interaction is more important than precision."

### INPUT-11: Use a `SpinBox` where precision matters more than speed.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "where precision is more important than speed of interaction."

### INPUT-12: Put a `SpinBox` after a `Slider` when users need both quick and precise changes.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "use a Slider with a SpinBox trailing it:"

Bind both to the same value.

## Text fields and forms

### INPUT-13: Ask for input with a text field only when no control that validates itself fits.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Only ask for input using a text field when it's not possible to use a control that automatically validates input."

Prefer `SpinBox`, `ComboBox`, a date picker or `Slider`.

### INPUT-14: Validate text field input yourself.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "you must validate the input text yourself."

Use `validator`, `acceptableInput`, or a check in the model.

### INPUT-15: Show invalid text with a `Kirigami.InlineMessage` and disable the control that confirms or sends it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "When the current text is invalid, indicate this using a"

Disable the dialog's OK button (`standardButton(...).enabled`) or the submit `Button`. See MSG-13.

### INPUT-16: Offer auto-complete in text fields where it helps the user enter valid input.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "If possible, implement an auto-complete feature to help the user enter valid input."

### INPUT-17: Use `Kirigami.ActionTextField` for a text field with inline actions at its trailing side, such as a clear button.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "when you need to add inline actions in the trailing position"

### INPUT-18: Use `Kirigami.SearchField` for search fields.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "to implement a search field."

### INPUT-19: Use `Kirigami.PasswordField` for password prompts.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "to display password prompts."

### INPUT-20: Lay out forms and settings with `Kirigami.FormLayout` and label each control with `Kirigami.FormData.label`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-formlayouts/, "They are optimal for settings dialogs and for large groups of controls and input fields that are related to each other."

The label goes to the left of the control in wide windows and above it in narrow ones.

### INPUT-21: Start a new form section with a `Kirigami.Separator` (with `Kirigami.FormData.isSection: true`), not an empty item.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-formlayouts/, "components are best suited for starting new sections."

A `Kirigami.Separator` with `Kirigami.FormData.label` gives a section header text.

## Dialogs

### DIALOG-01: Use Kirigami dialogs (`Kirigami.Dialog`, `Kirigami.PromptDialog`, `Kirigami.MenuDialog`) instead of `QtQuick.Controls.Dialog` or `QtQuick.Dialogs.MessageDialog`; `FileDialog` is fine.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/getting_input/, "For getting other kinds of input, use one of the Kirigami `Dialog` types:"

### DIALOG-02: Keep dialogs to a minimum.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Minimize their use, as they can be considered annoying"

### DIALOG-03: Interrupt with a dialog only when the user must decide before the app can go on, or to show progress of a task the app must finish first.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Only interrupt the user with a dialog window for one of two reasons:"

### DIALOG-04: Request input or show information inline and non-modally for everything else.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "don't use a dialog; request input or display information inline in a non-modal fashion."

`Kirigami.InlineMessage` (MSG-13) or a form on the page.

### DIALOG-05: Use `QtQuick.Dialogs.FileDialog` with the right `fileMode` to open and save files, and do not build a custom file chooser.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Don't implement a custom file-choosing UI."

### DIALOG-06: Use `Kirigami.PromptDialog` for a do-it or do-not-do-it choice.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "for a “do it/don't do it” type of choice."

Add `standardButtons` and set the text in `subtitle`.

### DIALOG-07: Use `Kirigami.PromptDialog` with a `TextField` inside it to ask for a line of text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "to get text input from the user."

### DIALOG-08: Use `Kirigami.MenuDialog` to let the user pick one action from a set.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "to let the user choose from among a set of actions."

Assign `Kirigami.Action`s to `actions`.

### DIALOG-09: Keep `Kirigami.PromptDialog` for simple yes or no prompts and brief input requests; use `Kirigami.Dialog` for complex content such as views.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-dialogs/, "This type of dialog is supposed to be used only for simple yes/no prompts or brief requests for user input."

### DIALOG-10: Do not show more than one dialog at a time.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Don't display more than one dialog at a time."

### DIALOG-11: Do not open a dialog from a dialog.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Never use a dialog to create more dialogs."

## Links and interactivity

### LINK-01: Use the pointing-hand cursor (`Qt.PointingHandCursor`) only for web-style links.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/getting_input/, "Only use the pointing finger cursor to signal interactivity for underlined web-style links."

### LINK-02: Use standard controls so they inherit the Breeze hover, focus and press feedback.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Use standard controls as much as possible to automatically inherit this style of visual interactivity."

### LINK-03: When a custom control is needed, override `contentItem` of a standard control and keep its background.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "prefer to override the `contentItem` property of standard controls so that only the content is custom"

### LINK-04: A fully custom control shows hover effects to signal that it is interactive.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "re-implement interactivity signaling using hover effects."

Use `HoverHandler` and `Kirigami.Theme` colors.

### LINK-05: Open a URL with an underlined web-style link, not a button.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "To open URLs, use underlined web-style links, not buttons."

`Kirigami.UrlButton`, or a `Label` with `onLinkActivated: Qt.openUrlExternally(link)`.

### LINK-06: Do not use links for navigation inside the app.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/getting_input/, "Don’t use links for internal navigation within your app."

## Status messages and errors

### MSG-01: Do not send a status message for routine success; change something on screen related to the task instead.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Minimize unnecessary status messages. Indicate success by visually changing something on the screen related to the task that succeeded"

Long-running tasks the user may have forgotten are the exception.

### MSG-02: Prevent errors: accept data in structured input fields, validate before entry, and recover from internal failures automatically.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only accept data in structured input fields, validate inputs before entry, and automatically recover from internal failures."

### MSG-03: Make every error message actionable: say in plain language what happened and what the user can do about it.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "All error messages must be actionable."

### MSG-04: Offer a “Fix it” action with the description when the fix has consequences the user must know about.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Description of what went wrong with some kind of “Fix it” action"

Put the fix in `Kirigami.InlineMessage.actions`.

### MSG-05: Do not show an error that only describes what went wrong.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only a description of what went wrong | Never"

Add how the user can proceed (MSG-03).

### MSG-06: Do not show only technical text (exception text, error codes) as an error.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only technical gibberish | Never ever"

### MSG-07: Do not fail silently.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Silent failure | Never ever ever"

### MSG-08: Link to the support forum or bug tracker from the error message when the user is expected to go there.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "show a link to the appropriate location in the UI displaying the error message."

### MSG-09: Say when a failure comes from third-party software or a web service.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Ensure that failures originating with third-party software or web services are communicated to the user as such."

### MSG-10: Do not let the user blame the app for a problem outside its control.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Never let the user blame your app for a problem that's outside of your control!"

## In-app notifications

### MSG-11: Use in-app notifications, not system notifications, while the main window is in the foreground.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Avoid sending system notifications while your app's main window is in the foreground, as they can appear where the user is not looking."

### MSG-12: Use `showPassiveNotification()` for ignorable or low-importance messages.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "For ignorable or low-importance messages, use"

`applicationWindow().showPassiveNotification(i18n("..."))`.

### MSG-13: Use a `Kirigami.InlineMessage` for messages that need attention but must not interrupt the task.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "For messages that should get the user's attention but not interrupt their current task, add a"
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-inlinemessages/, "Inline messages provide an immediate way for you to notify your users about something that happened while using the application."

Put it in the page, set `visible` when it applies.

### MSG-14: Put an `InlineMessage` that concerns the whole page or app in the page header with `position: InlineMessage.Position.Header`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "If the message's scope is specific to the whole page or application, add it to the page header with the"

### MSG-15: Set the `InlineMessage` `type` to match the meaning: `Information`, `Positive`, `Warning` or `Error`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-inlinemessages/, "can be used to tell the user that something has gone wrong."

`Kirigami.MessageType.*`. The default is `Information`.

### MSG-16: Attach `Kirigami.Action`s to an `InlineMessage` through `actions` when the user can act on it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-inlinemessages/, "If your messages need to be interactive, you can attach Kirigami actions to your inline messages."

The fix for MSG-04 goes here.

### MSG-17: Set `showCloseButton: true` on an `InlineMessage` the user may dismiss.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/components-inlinemessages/, "By default, this close button is hidden, but this can be overridden by setting the"

## Notifications

### NOTIFY-01: Make a System Tray icon a last resort: opt-in, and shown only when there is abnormal status to report and no window is open.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (components.py)
- Source: https://develop.kde.org/hig/status_changes/, "Only implement System Tray icons as a last resort, and always follow these rules:"
- Source: https://develop.kde.org/hig/status_changes/, "Make the tray icon opt-in, not opt-out."
- Source: https://develop.kde.org/hig/status_changes/, "Make the tray icon visible only when there is abnormal status to report and the app is not showing a window"

### NOTIFY-02: Implement the integrations that replace a tray icon first: Task Manager badges and progress, and system notifications.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Also implement any of the system integrations mentioned above that make sense."

### NOTIFY-03: Consider a Plasma widget instead of a standalone app for an app that is mainly a background service.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "If your app runs primarily as a background service with any UI or window being of secondary importance"

### NOTIFY-04: Send a system notification (`KNotification`) when the app is in the background and has an actionable event.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "when your app is in the background and needs to inform the user about actionable events"

### NOTIFY-05: Set an urgency (`Low`, `Normal` or `Critical`) on every notification.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "to each notification: Low, Normal, or Critical."

`KNotification::setUrgency()`.

### NOTIFY-06: Avoid Low urgency notifications.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Strongly consider not sending Low importance notifications in the first place."

### NOTIFY-07: Give the persistent flag to normal-urgency notifications the user should not miss.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "to normal-priority notifications that are not critical, but that the user should not miss anyway."

`KNotification::setFlags(KNotification::Persistent)`.

### NOTIFY-08: Use system notifications sparingly.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Use system notifications sparingly."

### NOTIFY-09: Do not send system notifications for expected and ignorable events.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Don't use system notifications to bug the user about expected and ignorable events."

### NOTIFY-10: Do not use notifications to advertise features or ask the user to promote the app.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Never use notifications to advertise new features or prompt the user to promote the app."

### NOTIFY-11: Do not show an OSD from a windowed app; use an in-app or system notification.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only Plasma components should show OSDs; don't show an OSD from a windowed app."

See MSG-12, MSG-13 and NOTIFY-04.

### NOTIFY-12: Show an OSD only for a user-initiated system-level change, and not for an automatic action the user did not start or expect.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Use an on-screen display (OSD) to communicate in a lightweight fashion that a user-initiated system-level action has taken effect"

Applies to Plasma components such as volume and brightness.

### NOTIFY-13: Show the completion percentage of a long, infrequent task on the Task Manager entry with `QGuiApplication::setBadgeNumber()`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "For infrequent yet long-running tasks, also display the completion percentage on the app's Task Manager background using"

### NOTIFY-14: Use the Task Manager progress badge only for jobs the user started.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only use this to show completion percentage for jobs and tasks the user has explicitly initiated."

### NOTIFY-15: Count only actionable items in a Task Manager badge number.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/status_changes/, "Only include actionable tasks in the number; users want to get rid of it!"

Unread messages or open tasks, through the `com.canonical.Unity.LauncherEntry` D-Bus interface.
