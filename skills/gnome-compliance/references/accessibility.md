# Accessibility

Prefix `A11Y-`. Sources: https://developer.gnome.org/hig/guidelines/accessibility.html, https://developer.gnome.org/documentation/guidelines/accessibility.html, https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, https://docs.gtk.org/gtk4/section-accessibility.html, https://docs.gtk.org/gtk4/iface.Accessible.html. The testing list of the HIG page (high contrast, large text, screen reader, on-screen keyboard) is covered by rules that name the mode to try.
Not found in a readable source and therefore not turned into rules: a minimum contrast ratio or a minimum target size in pixels (the HIG gives none).

## Names, descriptions and relations

### A11Y-01: Give every icon-only button an accessible name: a tooltip or an accessible label (`GTK_ACCESSIBLE_PROPERTY_LABEL`, `<accessibility><property name="label">`).

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "For components that don't display a short string (such as an image button), specify a name for it by setting the ``GTK_ACCESSIBLE_PROPERTY_LABEL``"

Applies to image-only buttons, `AdwSplitButton` and `GtkMenuButton` with only an icon, and toggle buttons. A `tooltip-text` also counts as the name.

### A11Y-02: Give every interface element a descriptive accessible name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "All interface elements should have descriptive, accessible names."

### A11Y-03: Override the default accessible name with a more helpful, app-specific one where the default is poor.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "Consider overriding the defaults with more helpful or app-specific descriptions where possible."

### A11Y-04: Keep accessible names short and descriptive.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "Accessible names should be short and descriptive."

### A11Y-05: Name groups, panels and text areas that have no short visible string with `GTK_ACCESSIBLE_PROPERTY_LABEL`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "You might want to do this for image-only buttons, panels that provide logical groupings, text areas, and so on."

### A11Y-06: Where no tooltip is possible, give the element an accessible description (`GTK_ACCESSIBLE_PROPERTY_DESCRIPTION`).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "If you can't provide a tooltip for an UI element, use"

In a UI file: `<accessibility><property name="description" translatable="yes">...</property></accessibility>`.

### A11Y-07: Link a label to the control it describes with the `GTK_ACCESSIBLE_RELATION_LABELLED_BY` relation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "Whenever you have a label that describes another component, use the"

In a UI file: `<accessibility><relation name="labelled-by">label_id</relation></accessibility>`. Rows of `AdwEntryRow` and `AdwActionRow` do this themselves.

### A11Y-08: Put components that form a logical group in one container.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "If several components form a logical group, try to put them in one container."

### A11Y-09: Do not break the accessibility of standard widgets, for example by making a container inaccessible.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "If your application has an inaccessible container, any components inside that container may become inaccessible."

## Custom widgets

### A11Y-10: Make every custom widget support accessibility, overriding inherited accessibility information where needed.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/coding-guidelines.html, "If you create a custom widget, make sure it supports accessibility."

### A11Y-11: Give a custom widget the accessible role that fits its feature set and function.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, "determine which accessible role a custom widget should provide, according to the widget's feature set and function"

The role cannot change after construction; a part of the UI that changes role must be replaced by another widget (`GtkAccessibleRole`).

### A11Y-12: Update the accessible properties of a custom widget when its content changes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, "update the appropriate accessible properties when the widget's content change"

### A11Y-13: Update the accessible states of a custom widget when its state changes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, "update the appropriate accessible states when the widget's state changes"

`gtk_accessible_update_state()`.

### A11Y-14: Update the accessible relations between a custom widget and its children.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, "update the appropriate accessible relations between the custom widget and its children"

### A11Y-15: Assess a custom widget against the HIG that applies to it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/accessibility/custom-widgets.html, "assess a custom widget according to the applicable"

### A11Y-16: Give an accessible object that does not correspond to a widget a parent, and set the accessible parent and next sibling of its children.

- Scope: `all`; toolkit: `gtk`
- Level: `must`
- Check: `review`
- Source: https://docs.gtk.org/gtk4/iface.Accessible.html, "which means that you must always have a parent accessible object."

`gtk_accessible_set_accessible_parent()` and `gtk_accessible_update_next_accessible_sibling()`.

## Testing

### A11Y-17: Check that all of the UI renders correctly in high-contrast mode.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "All parts of the UI should be correctly rendered in the high-contrast style."

Enable it in GTK Inspector or in the Accessibility settings.

### A11Y-18: Check that the UI looks correct and all labels can be read with large text enabled.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "Does the UI look correct with it enabled? Can all labels be read?"

### A11Y-19: Check that the app can be used with a screen reader: each element is read aloud and the names are accurate.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "Is each UI element read aloud? Are the accessible names accurate?"

### A11Y-20: Check that the app can be used with the on-screen keyboard, every text entry included.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/accessibility.html, "Can every text entry be successfully used with it?"
