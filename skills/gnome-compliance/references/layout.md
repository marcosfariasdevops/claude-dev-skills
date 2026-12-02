# Layout, windows and navigation

Prefixes `ADAPT-`, `NAV-`, `WIN-`, `HEADER-`, `SIDEBAR-`, `SEARCH-`, `TAB-`, `SWITCH-`, `SELECT-`, `BROWSE-`. Sources: https://developer.gnome.org/hig/guidelines/adaptive.html, https://developer.gnome.org/hig/guidelines/navigation.html, https://developer.gnome.org/hig/patterns/containers/windows.html, https://developer.gnome.org/hig/patterns/containers/header-bars.html, https://developer.gnome.org/hig/patterns/containers/utility-panes.html, https://developer.gnome.org/hig/patterns/containers/selection-mode.html, https://developer.gnome.org/hig/patterns/nav/browsing.html, https://developer.gnome.org/hig/patterns/nav/search.html, https://developer.gnome.org/hig/patterns/nav/sidebars.html, https://developer.gnome.org/hig/patterns/nav/tabs.html, https://developer.gnome.org/hig/patterns/nav/view-switchers.html, and the libadwaita pages adaptive-layouts, class.Breakpoint, class.NavigationSplitView, class.OverlaySplitView, class.NavigationView, class.ToolbarView, class.ViewSwitcher, class.HeaderBar, class.Clamp, class.TabView and migrating-to-breakpoints under https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/.
Not found in a readable source and therefore not turned into rules: the HIG text names no exact maximum content width for large windows, and no number of header bar controls beyond "a small number"; the images and the Containers/Navigation overview pages add no requirements.

## Adaptive layout

### ADAPT-01: Collapse split views (`AdwNavigationSplitView`, `AdwOverlaySplitView`) with an `AdwBreakpoint` so the layout fits narrow windows.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "Libadwaita provides two containers for creating multi-pane layouts that can collapse on small widths"

The breakpoint sets the split view's `collapsed` property to `True` at a `max-width` condition.

### ADAPT-02: Fit the window in a 1024×600 display: default size no larger than that.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "The smallest recommended display size for GNOME on desktop is currently 1024×600px"

### ADAPT-03: Let phone-appropriate apps scale down to 360×294: no `width-request` / `height-request` above that.

- Scope: `mobile`; toolkit: `any`
- Level: `should`
- Check: `script` (widgets.py)
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "Apps that are appropriate for a phone form factor should scale down to 360×294px."

### ADAPT-04: Make the app scale from narrow sizes to very large desktop sizes while always providing the same functionality.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "all the way up to very large desktop sizes, while always providing the same functionality"

### ADAPT-05: Do not sub-divide a window into numerous small panes or panels.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "Windows that are sub-divided into numerous small panes or panels are hard to make adaptive."

### ADAPT-06: Design layouts from the most constrained environment (smallest screen, most limited input) up to the least constrained.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "start from the most constrained environment (smallest screen size, most limited input devices) and then work your way up"

### ADAPT-07: Prefer established patterns and widgets (such as view switchers) over custom ones, since they are designed with adaptiveness in mind.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "generally makes things easier as they are often designed with adaptiveness in mind"

### ADAPT-08: Use list patterns for content, because they scale to both very narrow and very wide widths.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "Using list patterns for content is encouraged because they scale well to both very narrow and very wide view widths."

### ADAPT-09: Make the width of each container feel good at any window width without manual resizing; a sidebar is never excessively wide or narrow next to the main area.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "sidebars should never look excessively wide or narrow in relation to the main window area"

### ADAPT-10: Use breakpoints to switch between UI layouts depending on the available space.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "Breakpoints can be used to switch between different UI layouts depending on the available space"

For example replace a utility pane with a bottom panel when narrow, or move controls to a toolbar shown only at narrow widths (`AdwMultiLayoutView` can switch whole layouts).

### ADAPT-11: Make resizing smooth and glitch-free: widgets do not jump around or disappear without an animation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "Resizing the window should be smooth and glitch-free."

### ADAPT-12: Do not infer input or hardware from the form factor: large screens can have touch and small screens can have keyboards.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "hardware capabilities are often dynamic and can vary from what might be expected for a particular physical form factor"

### ADAPT-13: In large windows, place content within a container that has a maximum width.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/adaptive.html, "place content within containers that have a maximum width"

Avoids physically distant controls, uncomfortably long text lines and lost grid structure. Visible (lists) or invisible containers both count.

### ADAPT-14: Constrain the width of page content (boxed lists, preferences pages) with `AdwClamp`.

- Scope: `desktop`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Clamp.html, "constrains the size of the widget it contains to a given maximum size"

`AdwClamp` shrinks below the maximum and keeps its child padded when there is room. See also `AdwClampLayout` and `AdwClampScrollable`.

### ADAPT-15: Declare `AdwBreakpoint` only inside an `AdwWindow`, `AdwApplicationWindow`, `AdwDialog` or `AdwBreakpointBin`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Breakpoint.html, "Breakpoints can be used within AdwWindow, AdwApplicationWindow, AdwDialog or AdwBreakpointBin."

### ADAPT-16: Set `width-request` and `height-request` on a window that uses breakpoints to its smallest supported size.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "the application must manually set the"

With breakpoints the window has no minimum size of its own.

### ADAPT-17: Make the content fit completely into the window's minimum size.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "The child widget must completely fit into your minimum size."

Otherwise the contents overflow at that size and a warning is printed.

### ADAPT-18: When checking that content fits, allow for translations and text scale factor changes.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "consider translations and text scale factor"

### ADAPT-19: Ellipsize or wrap labels that might not fit at the minimum size, and let buttons shrink.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "enable ellipsizing or wrapping if they might not fit"

`GtkLabel:ellipsize`, or `GtkLabel:wrap` with `wrap-mode`; for buttons `can-shrink` on `GtkButton`, `GtkMenuButton`, `AdwSplitButton` or `AdwButtonContent`.

### ADAPT-20: Write breakpoint widths in `sp` units so they follow the Large Text setting.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "To accommodate the Large Text setting, the width value should be using"

For example `max-width: 400sp`.

### ADAPT-21: Replace `AdwLeaflet` with `AdwNavigationView` (no unfolding) or `AdwNavigationSplitView` (adaptive sidebar).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "can be replaced by either"

`widgets.py` reports the deprecated widget under ADW-02 (`references/conventions.md`).

### ADAPT-22: Replace `AdwFlap` with `AdwOverlaySplitView` (or `AdwBottomSheet`, or `AdwToolbarView`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "is generally replaced"

`AdwFlap:locked` becomes `AdwOverlaySplitView:pin-sidebar`.

`widgets.py` reports the deprecated widget under ADW-02 (`references/conventions.md`).

### ADAPT-23: Replace `AdwSqueezer` with a breakpoint that toggles orientation or visibility.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "can be replaced with breakpoints"

`widgets.py` reports the deprecated widget under ADW-02 (`references/conventions.md`).

### ADAPT-24: When a split view collapses, switch `AdwSidebar` / `AdwViewSwitcherSidebar` to page mode for `AdwNavigationSplitView` and keep sidebar mode for `AdwOverlaySplitView`, in the same breakpoint.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "This should be done at the same time as collapsing the split view."

### ADAPT-25: With a collapsed `AdwOverlaySplitView`, hide the sidebar once an item in it is activated.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "If the split view is collapsed, hide the sidebar pane when the sidebar is activated"

### ADAPT-26: With a collapsed `AdwNavigationSplitView`, switch to the content page when a sidebar item is activated.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "Switch to the content pane when the sidebar is activated"

`adw_navigation_split_view_set_show_content()` or the `navigation.push` action.

### ADAPT-27: Build triple-pane layouts by nesting one split view inside the other, with one breakpoint per collapsing step.

- Scope: `desktop`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "Both split views can be used for creating triple pane layouts, via nesting two"

## Navigation

### NAV-01: Prefer showing multiple views inside an existing window over opening new windows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "showing multiple views inside an existing window is generally preferable to showing new windows"

Especially for content or functionality central to the app's purpose.

### NAV-02: Choose between in-window views and secondary windows by fitting the content to an appropriately sized container, and follow convention for preferences and about.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "fitting the content you have to an appropriately sized container"

### NAV-03: Keep the amount of content in each view easy to digest.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "Ensure that the amount of content in each view is easy to digest: don't pack too much in."

### NAV-04: Give each view a clear focus or subject.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "Each view should have a clear focus or subject."

### NAV-05: Do not combine multiple navigation types in non-standard ways.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "Don't overcomplicate navigation by combining multiple navigation types in non-standard ways."

### NAV-06: Avoid deeply nested hierarchies: one level of depth as a rule.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "hierarchies should generally only have one level of depth"

### NAV-07: Support the standard keyboard shortcuts for navigation.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "Support the standard keyboard shortcuts for navigation."

`AdwNavigationView` already handles Escape, Alt+Left and the back mouse button.

### NAV-08: Use a view switcher for a small number of equivalent pages (flat navigation); use a sidebar when there are too many for one.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "The simplest navigation design pattern is the"

### NAV-09: Use hierarchical navigation (a parent overview with sub-views, moved between by browsing) when an overview of multiple items is wanted.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "Hierarchical navigation is appropriate when it is desirable to provide an"

### NAV-10: For complex content, combine flat top-level navigation with hierarchical navigation below it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/navigation.html, "one common design pattern is to combine flat top-level navigation with hierarchical navigation below"

### NAV-11: Put only `AdwNavigationPage` children in an `AdwNavigationView`, and both panes of an `AdwNavigationSplitView`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.NavigationView.html, "can only contain"

Wrap plain widgets in an `AdwNavigationPage`.

### NAV-12: Set a meaningful `AdwNavigationPage:title` on every page, even when the header bar shows a custom title.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "should always be set to something meaningful"

It is the back button's tooltip, its menu label and what screen readers read.

### NAV-13: Rely on the `AdwHeaderBar` back button inside navigation views instead of adding your own.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "already provides one"

Set `AdwHeaderBar:show-back-button` to `FALSE` only in rare cases, and `AdwNavigationPage:can-pop` to `FALSE` to disable a page's back gestures.

### NAV-14: Give each page of an `AdwNavigationView` a `tag` so it can be opened with `navigation.push` or by tag.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.NavigationView.html, "Static pages, as well as any pages in the navigation stack, can be accessed"

## Browsing

### BROWSE-01: Place the back button at the top left in left-to-right locales.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/browsing.html, "In left-to-right locales, the standard position for the back button is the top-left."

### BROWSE-02: Update the header bar to reflect the view being shown: heading, controls and primary or secondary menu.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/browsing.html, "should update to reflect what is being shown in the current view"

### BROWSE-03: Support the standard keyboard shortcuts for navigation when browsing.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/browsing.html, "Support the standard keyboard shortcuts for navigation."

### BROWSE-04: Implement browsing with `AdwNavigationView`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.NavigationView.html, "A page-based navigation container."

## Windows

### WIN-01: Keep primary windows independent: closing one does not close other primary windows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "closing one primary window should not result in other primary windows being closed"

### WIN-02: Make every primary window resizable.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "All primary windows should be resizable."

### WIN-03: Give primary windows a default size appropriate to their content: large enough for documents or videos, smaller for windows with little UI.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "The default size of primary windows should be appropriate to their content."

Windows with a limited amount of UI should default small to avoid large blank space (see also ADAPT-02).

### WIN-04: Make secondary windows belong to a primary window so that closing the primary closes them.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "Secondary windows should always belong on a primary window"

Set `transient-for`.

### WIN-05: Make secondary windows modal to their parent, unless they offer functionality equivalent to the primary window.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "Typically, secondary windows are modal to their parent primary window."

### WIN-06: Do not stack secondary windows on top of one another.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "Avoid stacking secondary windows on top of one another."

### WIN-07: Keep secondary windows no bigger than their parent, with limited, simple content.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "secondary windows should not be bigger than their parent windows"

### WIN-08: Close windows with Ctrl+W.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "Windows should follow the standard Ctrl+W keyboard shortcut to close."

### WIN-09: Close modal windows with Esc.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "modal windows should close on Esc"

### WIN-10: Restore the previous window size when the app restores a view or content item at restart.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/windows.html, "should also restore their previous window size"

### WIN-11: Use `AdwWindow` or `AdwApplicationWindow` so breakpoints and adaptive widgets work.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "All of the new adaptive widgets require using breakpoints"

### WIN-12: Put the header bar and the content of an `AdwWindow` / `AdwApplicationWindow` into an `AdwToolbarView` set as the window content.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "put your header bar and window content into an"

## Header bars

### HEADER-01: Put buttons for the main actions (new, add, open, back) at the start of the header bar.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "These are placed at the start of the header bar"

### HEADER-02: Place the window heading in the centre (optionally replaced by a view switcher) and menus at the end.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "A window heading, which is placed in the center"

### HEADER-03: Arrange header bar controls by the three alignment points: left, centre and right.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "Arrange controls within the header bar according to the three alignment points"

### HEADER-04: Keep the number of header bar controls small, so the window can narrow.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "Header bars should only contain a small number of controls."

### HEADER-05: Update header bar controls with view or mode changes so they stay relevant to the current content.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "header bar controls are always relevant to the current context"

### HEADER-06: Always leave some blank space in the header bar so the window can be dragged.

- Scope: `desktop`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "Always ensure that there is some blank space in the header bar to allow it to be dragged."

### HEADER-07: Give every control in a primary window's header bar a tooltip.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "Primary window header bar controls should all have"

### HEADER-08: Show header bar buttons without a visible background or border: icon-only, icon-with-label and split buttons.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "header bar buttons should appear without a visible background or border"

### HEADER-09: Avoid label-only buttons, `.suggested-action` / `.destructive-action` buttons and `.linked` groups in primary window header bars.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "These button types should generally be avoided for primary window header bars"

Add an icon to a label-only button with `AdwButtonContent`. Action dialogs may keep label-only buttons.

### HEADER-10: Group header bar buttons with spacing (a separator with the `.spacer` style class) or a split button instead of `.linked`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/header-bars.html, "Using spacing in this way is recommended as an alternative to using linked buttons"

### HEADER-11: Use `AdwHeaderBar` as a top bar of an `AdwToolbarView`, not a `GtkBox`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "It’s required to have the correct header bar"

Put other toolbars (`GtkSearchBar`, `AdwTabBar`) as top bars and `GtkActionBar` or `AdwViewSwitcherBar` as bottom bars; no `vexpand` on the content.

### HEADER-12: Use `AdwHeaderBar` instead of `GtkHeaderBar` for its integration with navigation and split views.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "provides additional integration with some of the widgets"

Use `show-start-title-buttons` / `show-end-title-buttons` instead of `GtkHeaderBar:show-title-buttons`.

### HEADER-13: Keep the default flat top and bottom bars for windows with sidebars.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ToolbarView.html, "windows with sidebars should always use"

### HEADER-14: Use raised bars (`top-bar-style` / `bottom-bar-style`) for utility panes and `AdwTabView`, where content is adjacent to the bars or backgrounds differ.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ToolbarView.html, "this can be useful for content such as utility panes"

### HEADER-15: Do not add `.flat` to header bars in an `AdwToolbarView`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "defaults to flat header bars, replacing the"

### HEADER-16: Pack several children on each side of an `AdwHeaderBar` directly, without wrapping them in a `GtkBox`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.HeaderBar.html, "supports multiple children on each side"

### HEADER-17: Use `AdwHeaderBar:title-widget` (for example `AdwViewSwitcher` or `AdwWindowTitle`) to replace the title, not extra widgets in the bar.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.HeaderBar.html, "To replace the title with a custom widget, use the"

## Sidebars and utility panes

### SIDEBAR-01: Use a sidebar when there are more views than a view switcher holds, for dynamic locations, or for frequent switching between locations.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/sidebars.html, "Sidebars can be used when it is necessary to expose a larger number of views"

### SIDEBAR-02: Avoid sidebars for apps with rich or immersive content.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/sidebars.html, "Sidebars should be avoided for apps which provide rich or immersive content."

### SIDEBAR-03: Order the sidebar list by what is most useful; put recently updated items first when it holds many dynamic items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/sidebars.html, "Order the list according to what is most useful for the users of your app."

### SIDEBAR-04: Place header bar controls that affect the sidebar list above the list.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/sidebars.html, "Header bar controls which affect the sidebar list should be placed above the list."

### SIDEBAR-05: In sidebar rows with several lines or images, keep the most important information visible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/sidebars.html, "be careful to ensure that the most important information is not lost"

### SIDEBAR-06: Build sidebars with `AdwNavigationSplitView`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "They are commonly used for implement sidebar"

Typically with `AdwSidebar` or `AdwViewSwitcherSidebar` inside.

### SIDEBAR-07: Use a utility pane only for controls, locations or information relevant to the main view.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/utility-panes.html, "The content of the utility pane should be relevant to the main view"

### SIDEBAR-08: Put a utility pane on the left when it affects the main view and on the right when it is subordinate to it.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/utility-panes.html, "if the pane affects the main view, place it on the left. If it is subordinate to the main view, place it on the right."

### SIDEBAR-09: Do not let a utility pane intersect the header bar.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/utility-panes.html, "Unlike sidebars, utility panes do not intersect the header bar."

A utility pane shares one header bar and one `AdwToolbarView`; the split view goes into the toolbar view's content.

### SIDEBAR-10: Make a utility pane overlap the main view when there is no width to show it alongside.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/utility-panes.html, "ensure that a utility pane will overlap the main view when there isn't available width"

### SIDEBAR-11: Build utility panes with `AdwOverlaySplitView` collapsed by a breakpoint.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.OverlaySplitView.html, "is often used for implementing the"

### SIDEBAR-12: Assign F9 as the shortcut to toggle a utility pane whose visibility can be toggled.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/utility-panes.html, "If utility pane visibility can be toggled, assign the F9 key as a shortcut."

## Search

### SEARCH-01: Provide search when there are more text-bearing content items than can be easily displayed.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Provide search whenever there are more content items than can be easily displayed"

### SEARCH-02: Do not rely on search exclusively: give users another way to find items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "it should not be relied on exclusively"

### SEARCH-03: Use a search bar that slides down from beneath the header bar, hidden until activated in primary windows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "a search bar which slides down from beneath the header bar"

`GtkSearchBar` with a `GtkSearchEntry`. If search is central, the entry may be permanently visible elsewhere.

### SEARCH-04: Start search by typing even when the search field is not focused (type to search).

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Typing, even when the search field is not focused"

`GtkSearchBar:key-capture-widget`.

### SEARCH-05: Start search with Ctrl+F.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Ctrl+F: the keyboard shortcut for search."

### SEARCH-06: Offer a search toggle button in the header bar.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "The search button in the header bar, which should toggle."

### SEARCH-07: Make search live: update the content view as the term is typed.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Search should be “live” wherever possible"

### SEARCH-08: Return search results quickly.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "it is important that search results are quickly returned"

### SEARCH-09: When a search finds nothing, give feedback in the content view (a "No results" label is often enough).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "ensure that feedback is given in the content view"

### SEARCH-10: Show results incrementally as they are collected.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "It is better to show results incrementally, as they are collected"

### SEARCH-11: Make search global: return results from all views, not only the current one.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Search should be global and return results from all views"

### SEARCH-12: Be tolerant of mistakes in search terms (fuzzy matching, suggestions).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Be tolerant of mistakes in search terms."

### SEARCH-13: Permit a broad range of matching terms, such as matching a city by its country or region.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Permit a broad range of matching search terms."

### SEARCH-14: Order results so the most relevant come first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/search.html, "Results should be ordered in a way that ensures that the most relevant items are displayed first."

## Tabs

### TAB-01: Give a tab both an icon and a label only when necessary.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "Only use both if it is necessary."

### TAB-02: Keep tab labels short, with the most useful part first so the label survives ellipsizing.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "ensure that tab labels are short and concise, and that the most useful part of the label is displayed first"

### TAB-03: Show the tab bar always when tabs are integral to the app, otherwise only once there is more than one tab.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "it can be hidden until there is more than one tab"

### TAB-04: Provide a context menu on each tab with *Move to New Window* (if supported) and *Close* as the last item.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "Provide a context menu on each tab."

Tab-specific extras: *Duplicate*, *Pin* / *Unpin*, *Mute*, *Reload*.

### TAB-05: Do not refer to left and right in tab context menus.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "Avoid making reference to left and right directions in tab context menus"

They are wrong in right-to-left locales.

### TAB-06: Support the standard tab keyboard shortcuts where they do not conflict with the app's own.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/tabs.html, "Where possible, ensure that the standard keyboard shortcuts for tabs are supported."

Ctrl+T new, Ctrl+W close, Ctrl+Page Up / Page Down switch, Ctrl+Home / End first or last, Ctrl+Tab switch, Alt+1 to 9 first nine tabs. `AdwTabView` provides them by default.

### TAB-07: Pair `AdwTabView` with a visible switcher (`AdwTabBar`, `AdwTabOverview`, `AdwTabButton`).

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.TabView.html, "it does not provide"

### TAB-08: Use `AdwTabView` only for dynamic tabs, not for tabbed dialogs.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.TabView.html, "It does not aim to replace"

Static tabbed content can use `GtkNotebook` or a view switcher.

### TAB-09: Make tabs adaptive: at narrow widths replace the tab bar with an `AdwTabButton` opening an `AdwTabOverview`.

- Scope: `mobile`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/adaptive-layouts.html, "can provide an adaptive tabbed interface"

## View switchers

### SWITCH-01: Keep a view switcher to between three and five views; use a sidebar for more.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/view-switchers.html, "a view switcher should contain between three and five views"

### SWITCH-02: Label views in header capitalization, with nouns rather than verbs (*Albums*, *Updates*) of similar length.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/view-switchers.html, "use nouns rather than verbs"

### SWITCH-03: In a preferences view switcher, do not make controls in one view affect controls in another.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/view-switchers.html, "do not design views whose controls affect the controls in other views"

### SWITCH-04: Indicate activity (such as new content) on a view's switcher button when relevant.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/view-switchers.html, "View switcher buttons can indicate when there is activity in a view."

### SWITCH-05: Move the view switcher to the bottom window edge when the header bar is too narrow: `AdwViewSwitcher` plus `AdwViewSwitcherBar` and a breakpoint.

- Scope: `mobile`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/nav/view-switchers.html, "View switchers should switch to the bottom window edge if the window becomes too narrow"

The breakpoint reveals the bar and removes the header bar's `title-widget`.

### SWITCH-06: Set the `AdwViewSwitcher` policy to wide when a breakpoint moves it to the bottom bar.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ViewSwitcher.html, "It’s recommended to set"

`ADW_VIEW_SWITCHER_POLICY_WIDE`.

### SWITCH-07: Set the switcher breakpoint threshold, in `sp`, so the switcher is not ellipsized yet and moves to the bottom only at narrow sizes.

- Scope: `mobile`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "It needs to be large enough that the view switcher is not yet ellipsized at that width"

Recommended: 2 pages 400sp, 3 pages 450sp, 4 pages 550sp.

### SWITCH-08: Replace `AdwViewSwitcherTitle` with `AdwViewSwitcher` plus a breakpoint.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-breakpoints.html, "can be replaced by using"

`widgets.py` reports the deprecated widget under ADW-02 (`references/conventions.md`).

### SWITCH-09: Give every `AdwViewStack` page an icon and a title, since switcher buttons always show both.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.ViewSwitcher.html, "buttons always have an icon and a label"

## Selection and edit modes

### SELECT-01: Offer selection mode only for large collections where intensive content management is common.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "it is typically only worthwhile when intensive content management is common"

### SELECT-02: Use selection mode only when at least three actions apply to a selection.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "Selection mode should only be used when there are a range of actions that can be taken on selected items"

Fewer actions: show one permanently or use edit mode.

### SELECT-03: In normal mode, show a check box over each item on hover; clicking it selects the item.

- Scope: `desktop`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "a check box should be shown over each content item on hover"

### SELECT-04: Also let users select an item with secondary click or long press.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "It should also be possible to select an item using secondary click or long press with a touchscreen."

### SELECT-05: Activate selection mode as soon as one or more items are selected.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "When one or more items are selected, selection mode should be active."

### SELECT-06: In selection mode, make a click anywhere on an item toggle its selection.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "Clicking anywhere on a content item should toggle its selection state."

### SELECT-07: In selection mode, show a cancel button in the header bar and a heading with the number of selected items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "The header bar should show a cancel button and the heading should indicate the number of selected items."

### SELECT-08: In selection mode, show the available actions in an action bar at the bottom of the screen.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "An action bar should show available actions for the selection, at the bottom of the screen."

`GtkActionBar`; the `.selection-mode` style class styles the check buttons.

### SELECT-09: Use edit mode for a distinct editing task on a whole collection, such as editing a playlist.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "Edit mode is appropriate when there is a distinct editing task for an entire content collection"

### SELECT-10: Do not use a separate edit mode when editing is the primary interaction; show editing controls by default.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "then a separate edit mode is not a good choice"

### SELECT-11: Use edit mode only when each item has two or three actions that fit overlaid on or beside it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "Only use edit mode when there is a small number of potential actions for each content item"

### SELECT-12: Trigger edit mode with a dedicated edit button and end it with a matching "done" button.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/containers/selection-mode.html, "Edit mode is typically triggered using a dedicated edit button."
