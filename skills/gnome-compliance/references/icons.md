# Icons

Prefixes `ICON-` (UI icons), `APPICON-` (the app icon). Sources: https://developer.gnome.org/hig/guidelines/ui-icons.html, https://developer.gnome.org/hig/guidelines/app-icons.html, https://developer.gnome.org/documentation/tutorials/themed-icons.html.
Not found in a readable source and therefore not turned into rules: artwork-drawing technique (symbolic icon creation, app icon metaphor drawing, perspective, material and lighting, detail, nightly-variant art); the sizes at which GNOME shows application icons beyond the 256×256 grid icon.

## UI icons

### ICON-01: Use symbolic icons (`*-symbolic`) for UI icons on buttons, rows, menus and status pages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (icons.py)
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "GNOME UI icons use the “symbolic” style."

`icon-name="document-open-symbolic"`. Full-color icons are for large icons that are the focus of attention, such as file icons in a file manager.

### ICON-02: Use symbolic icons only at their drawn sizes (16×16px, 32×32px, 64×64px, 128×128px).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "Avoid other sizes to prevent fuzzy rendering."

### ICON-03: Reuse existing symbolic icons (GTK's set, the Icon Dev Kit, browsable in Icon Library) instead of creating new ones.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "it is recommended to reuse these existing icons, as opposed to creating your own"

### ICON-04: Identify a control with either a label or an icon, not both, except in sidebars and view switchers.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "controls should be identified with either a label or an icon, and not both"

Exceptions: sidebars and view switchers.

### ICON-05: Use an icon in place of a label on a button only if users will recognize the icon; otherwise use a text label.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "this should be only done if the icon will be recognized by your users"

### ICON-06: Use only conventional icons (search, menu, forward, back, share), or icons frequently used in other apps, for icon-only buttons.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "If you are in doubt, only use icons which are frequently used in other apps."

### ICON-07: Provide icons that are recognized only as a set or pair together (play/pause/stop, add/remove).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/ui-icons.html, "some icons will only be recognized as part of a set or pair"

### ICON-08: Load UI icons by name through the icon theme (`icon-name`, `gtk_image_new_from_icon_name()`), not from a file or resource path, so they are recolored.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "Only symbolic icons loaded via their icon name through"

`GtkIconTheme` recolors only icons loaded by name from the theme directory structure.

### ICON-09: Name symbolic icons with a `-symbolic` suffix.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "symbolic icons are named with a ``-symbolic`` suffix"

Install private icons following the freedesktop icon naming specification.

### ICON-10: Ship app-specific icons that the theme lacks as GResources under a path matching the hicolor layout (`/<prefix>/icons/scalable/actions/`), and add the prefix with `gtk_icon_theme_add_resource_path()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "resources (recommended)"

`GtkApplication` already searches `/<application id as a path>/icons`.

### ICON-11: When installing private icons as files, put them in a directory below `hicolor` and add it with `gtk_icon_theme_append_search_path()`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "since the icons are installed into a directory below 'hicolor'"

### ICON-12: Name the RTL variant of an icon that needs one with an `-rtl` suffix on the file base name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "you should append the"

## The app icon

### APPICON-01: Give the app its own unique icon; do not reuse an existing icon as the app identity.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Reusing existing icons for app identities is strongly discouraged."

### APPICON-02: Base the app icon on a simple, recognizable metaphor related to the app name or function.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Each app icon should have a simple, recognizable metaphor."

### APPICON-03: Do not use unrelated metaphors, characters or mascots, or logos that rely on a specific visual style.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Avoid metaphors that are unrelated to the name or function of the app"

### APPICON-04: Draw the app icon within a 128×128px area without filling it, following the app icon template.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "App icons are drawn within a 128×128px area, but shouldn't fill this space."

### APPICON-05: Do not draw shadows outside the main silhouette of the app icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Do not draw shadows outside the main silhouette of the icon"

### APPICON-06: Avoid fine detail in the app icon, since it is viewed at 64×64px and scaled down to 32×32px.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "avoid adding too much detail, as this will be lost at small sizes"

### APPICON-07: Use the GNOME color palette as the base for app icon colors.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Use the standard color palette as a base for colors."

### APPICON-08: Provide a symbolic version of the app icon (`<app-id>-symbolic`) in addition to the full-color icon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "Each app should have an additional symbolic version of its app icon"

Use the same metaphor as the full-size icon where possible.

### APPICON-09: Give a nightly or beta build its own app icon variant so it can be told apart.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-icons.html, "create a specific version of the app icon for it so it is possible to tell them apart"

### APPICON-10: Name the application icon after the application ID and install it in the hicolor theme (`hicolor/48x48/apps/` or `hicolor/scalable/apps/`), not in a GResource.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "This icon should be named to match the application"

Application icons cannot be added to a GResource because the desktop file references them and the desktop loads them.

### APPICON-11: Provide a 256×256 application icon, the size GNOME uses in the application grid.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "you're **strongly** encouraged to provide one"

### APPICON-12: Install the symbolic app icon as `<app-id>-symbolic.svg` in `hicolor/symbolic/apps/`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/themed-icons.html, "Applications are also encouraged to install a symbolic version of the"

The symbolic icon is used in the HighContrast theme.

