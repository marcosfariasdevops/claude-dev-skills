# Foundations: color, type, shape, elevation, motion, Expressive

Sources: m3.material.io pages (color roles, how-the-system-works, type-scale-tokens, corner-radius-scale, applying-elevation, motion tokens-specs, building-with-m3-expressive) are a JS app and rendered empty, so each rule cites the developer.android.com Compose pages and the Material Components Android theming docs (GitHub), which carry the same token values. Quotes are verbatim from pages read.

## Color

### COLOR-01: Read colors from `MaterialTheme.colorScheme`, never from `Color(0x...)` literals in UI code.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (tokens.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "You can access Material theme colors in your app via `MaterialTheme.colorScheme`"

Literals belong only in the theme file that builds the `ColorScheme`.

### COLOR-02: Pair `onPrimary` content with a `primary` container.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (contrast.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Use on-primary on top of primary, and on-primary-container on top of primary-container, and the same for other accent and neutral colors to provide accessible contrast to the user."

### COLOR-03: Pair `onPrimaryContainer` content with a `primaryContainer` container; the same on-X/X rule holds for secondary, tertiary and error.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (contrast.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Use on-primary on top of primary, and on-primary-container on top of primary-container"

### COLOR-04: Never mix roles across families, such as `primaryContainer` content on a `tertiaryContainer` background.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "The use of a tertiary container on top of primary gives the user a poor contrast button"

The source marks `containerColor = tertiaryContainer` with `contentColor = primaryContainer` as the bad example.

### COLOR-05: Use `onSurface` or `onSurfaceVariant` for text and icons on `surface` and the `surfaceContainer*` roles.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "surface can be used with on-surface-variant and surface-variant can be used with on-surface to provide different levels of emphasis."

### COLOR-06: Use the `surfaceContainerLowest`..`surfaceContainerHighest`, `surfaceDim` and `surfaceBright` roles to separate containers, not hand-tinted surfaces.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Color.md, "Material3 components will use the following tonal surface color roles by default (instead of elevation overlays"

Roles: `surfaceContainerLowest`, `surfaceContainerLow`, `surfaceContainer`, `surfaceContainerHigh`, `surfaceContainerHighest`, `surfaceDim`, `surfaceBright`.

### COLOR-07: Use `outline` for borders that must be seen (text field outline) and `outlineVariant` for dividers and decorative strokes.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Color.md, "Outline Variant           | colorOutlineVariant"

The Color table lists `colorOutline` and `colorOutlineVariant` as separate roles (light baseline neutral_variant50 and neutral_variant80).

### COLOR-08: Use `error`/`onError` and `errorContainer`/`onErrorContainer` for error state, as pairs.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Color.md, "Error Container           | colorErrorContainer"

Table pairs `colorError` with `colorOnError`, `colorErrorContainer` with `colorOnErrorContainer`.

### COLOR-09: Use `primary` for the main action and tint of active states; use `secondary` for less prominent components and `tertiary` for contrasting accents.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Primary is the base color, used for main components like prominent buttons, active states, and the tint of elevated surfaces."

### COLOR-10: Provide both a `lightColorScheme` and a `darkColorScheme`, and select with `isSystemInDarkTheme()`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "To support light and dark themes, use `isSystemInDarkTheme()`."

### COLOR-11: Offer dynamic color on Android 12+ via `dynamicLightColorScheme`/`dynamicDarkColorScheme`, gated by an SDK check.

- Scope: `android`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Dynamic color is available on Android 12 and above."

`Build.VERSION.SDK_INT >= Build.VERSION_CODES.S`.

### COLOR-12: Fall back to a custom light or dark `ColorScheme` when dynamic color is unavailable (API below 31, desktop).

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "If not, you should fall back to using a custom light or dark `ColorScheme`."

### COLOR-13: Express disabled state as the on-color with alpha, not a new literal color.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "For disabled states in M3, it's still acceptable to use "on-x" (where x can be primary, secondary, surface etc.) colors with alpha values."

### COLOR-14: Customize component colors through the `*Defaults.colors(...)` builders using `MaterialTheme.colorScheme` roles.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Most components, like cards and buttons, provide a default object exposing color and elevation interfaces that can be modified to customize your component"

e.g. `CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)`.

### COLOR-15: Keep every foreground/background pair at WCAG contrast: 4.5:1 for text, 3:1 for icons and non-text UI.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Dynamic color is designed to meet accessibility standards for color contrast."

Custom schemes must keep the standard tone gaps; check the list under `## Color role pairs`.

## Typography

### TYPE-01: Set text style from `MaterialTheme.typography.<role>`, not from ad-hoc `TextStyle(fontSize = ...)`.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (tokens.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "You can retrieve the typography provided to the M3 `MaterialTheme` composable by using `MaterialTheme.typography`"

### TYPE-02: Choose among the 15 roles display, headline, title, body, label, each in large, medium, small.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "The naming and grouping have been simplified to: display, headline, title, body, and label, with large, medium, and small sizes for each."

### TYPE-03: Default sizes (sp/line height): display 57/64, 45/52, 36/44; headline 32/40, 28/36, 24/32; title 22/28, 16/24, 14/20.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "| `titleLarge` | `New- Roboto Medium 22/28` |"

Source table: displayLarge `Roboto 57/64`, headlineLarge `Roboto 32/40`, titleMedium `Roboto Medium 16/24`.

### TYPE-04: Default body sizes are 16/24, 14/20, 12/16; label sizes are 14/20, 12/16, 11/16. Use body for reading text and label for controls and captions.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "| `bodyLarge` | `Roboto 16/24` |"

Source table: labelLarge `Roboto Medium 14/20`, labelSmall `Roboto Medium, 11/16`.

### TYPE-05: Size text in `sp`, never `dp`, so it follows user font scale.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (a11y.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "fontSize = 22.sp,"

The source's `Typography` examples set `fontSize` and `lineHeight` in `.sp`.

### TYPE-06: Set a custom font through `fontFamily` on the `Typography` styles in the theme, not per `Text`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "the M3 `Typography` class doesn't currently include a `defaultFontFamily` parameter. You'll need to use the `fontFamily` parameter in each of the individual `TextStyles` instead."

### TYPE-07: Vary emphasis by font weight on a role, or by `onSurface`/`onSurfaceVariant`, not by a new size.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Using different font weights for text."

### TYPE-08: Limit the app to the roles it needs; do not define styles outside the scale.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Your product will likely not need all 15 default styles from the Material Design type scale."

## Shape

### SHAPE-01: Take corner shapes from `MaterialTheme.shapes`, not inline `RoundedCornerShape(n.dp)` in UI code.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `script` (tokens.py)
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Card(shape = MaterialTheme.shapes.medium) { /* card content */ }"

Inline radii belong only in the theme `Shapes(...)` definition.

### SHAPE-02: Use the scale steps extraSmall 4dp, small 8dp, medium 12dp, large 16dp, extraLarge 28dp (Compose default for extraLarge is 28dp).

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Shape.md, "Corner Size Extra Large           | shapeCornerSizeExtraLarge          | 28dp"

Source: ExtraSmall 4dp, Small 8dp, Medium 12dp, Large 16dp, ExtraLarge 28dp.

### SHAPE-03: The scale also has largeIncreased 20dp, extraLargeIncreased 32dp, extraExtraLarge 48dp, and full (circle); use them via `Shapes`, not by guessing radii.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Shape.md, "`ShapeAppearance.Material3.Corner.ExtraExtraLarge`     | Shape with extra extra large corner size"

Compose: `Shapes.largeIncreased`, `extraLargeIncreased`, `extraExtraLarge` (see https://developer.android.com/reference/kotlin/androidx/compose/material3/Shapes).

### SHAPE-04: Use `RectangleShape` for no radius and `CircleShape` for full rounding.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Rectangle shape is with no border radius and circle shape shows full circled edges"

### SHAPE-05: Override a shape for all components by passing `shapes = Shapes(...)` to the theme.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "You can customize the shape scale for all components in the `MaterialTheme` or you can do it on a per component basis."

### SHAPE-06: Use the same shape role for the same component kind (cards medium, FAB large) on every screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "FloatingActionButton(
    shape = MaterialTheme.shapes.large,"

Source: medium for `Card`, large for `FloatingActionButton`.

## Elevation

### ELEV-01: Separate surfaces by tone (`surfaceContainer*` roles or `Surface(tonalElevation = ...)`), with shadows as a secondary cue.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Material 3 represents elevation mainly using tonal color overlays."

### ELEV-02: Do not draw a primary-tinted overlay or a hand-made dark-theme elevation tint; let `Surface` or the container roles supply it.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "Elevation overlays in dark themes have also changed to tonal color overlays in Material 3. The overlay color comes from the primary color slot."

### ELEV-03: Set elevation through `Surface(tonalElevation, shadowElevation)` or the component `*Defaults.*Elevation(...)`, not `Modifier.shadow` on a plain `Box`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "includes support for both tonal and shadow elevation"

`Surface` is the backing composable of most M3 components.

### ELEV-04: Increase elevation only for a reason (raised, pressed, focused state); give every raised state a distinct value via `CardDefaults.cardElevation(...)`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/develop/ui/compose/designsystems/material3, "defaultElevation = 8.dp,
    pressedElevation = 2.dp,
    focusedElevation = 4.dp"

## Motion

### MOTION-01: Take animation specs from `MaterialTheme.motionScheme`, not literal `tween(...)`/`spring(...)` values.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/MotionScheme, "A motion scheme provides all the `FiniteAnimationSpec`s for a `MaterialTheme`."

Use `fastSpatialSpec()`, `defaultSpatialSpec()`, `slowSpatialSpec()` and the `*EffectsSpec()` equivalents.

### MOTION-02: Use a spatial spec for animations that change position, size or shape, and an effects spec for color and alpha.

- Scope: `all`; window: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/MotionScheme, "For color or alpha animations use the `effects` equivalent which ensures a "non-spatial" motion."

### MOTION-03: Match speed to size: fast for small components, default for partial-screen surfaces (sheet, drawer), slow for full-screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "full screen animations or transitions should use the slow spring, and everything in between should use the default spring."

### MOTION-04: Where literal specs are unavoidable, use the standard easing cubic-bezier(0.2, 0, 0, 1) for utility motion that begins and ends on screen.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "`cubic-bezier: 0.2, 0, 0, 1`  | Easing used for utility focused animations that begin and end on screen."

Compose: `CubicBezierEasing(0.2f, 0f, 0f, 1f)`.

### MOTION-05: Use the emphasized easing family for common M3-styled transitions; decelerate when entering, accelerate when exiting.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "`cubic-bezier: 0.05, 0.7, 0.1, 1` | Easing used for common, M3-styled animations that enter the screen."

Emphasized decelerate `0.05, 0.7, 0.1, 1`; emphasized accelerate `0.3, 0, 0.8, 0.15`; standard decelerate `0, 0, 0, 1`; standard accelerate `0.3, 0, 1, 1`.

### MOTION-06: Use duration tokens in the set 50-1000 ms (short1 50, short2 100, short3 150, short4 200, medium1 250 ... medium4 400, long1 450 ... long4 600, extraLong1 700 ... extraLong4 1000), not arbitrary milliseconds.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "**?attr/motionDurationShort1** | `50ms`"

Source lists 16 duration tokens in 50 ms steps to 200, then 250-400, 450-600, 700-1000.

### MOTION-07: Make duration grow with the area an animation covers.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "duration should increase as the area/traversal of an animation increases."

### MOTION-08: Use the `standard` motion scheme for utilitarian, recurring UI and `expressive` only for prominent and hero elements.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/MotionScheme, "The standard scheme is Material's basic motion scheme for utilitarian UI elements and recurring interactions."

### MOTION-09: Do not hard-code spring values; the theme springs are fast spatial damping 0.9 / stiffness 1400, default spatial 0.9 / 700, slow spatial 0.9 / 300, fast effects 1 / 3800, default effects 1 / 1600, slow effects 1 / 800.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md, "`damping: 0.9, stiffness: 1400`  | Spring for small components like switches and buttons."

## Expressive

### EXPR-01: Wrap an Expressive app in `MaterialExpressiveTheme` (with `ExperimentalMaterial3ExpressiveApi` opt-in) instead of `MaterialTheme`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/package-summary, "| `MaterialExpressiveTheme` | Material Expressive Theming refers to the customization of your Material Design app to better reflect your product's brand. |"

### EXPR-02: Use `expressiveLightColorScheme()` for light and `darkColorScheme()` for dark under `MaterialExpressiveTheme`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/package-summary, "The default color scheme for `MaterialExpressiveTheme`. For dark mode, use `darkColorScheme`."

### EXPR-03: Use `MotionScheme.expressive()` for hero interactions and spring-based motion.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/MotionScheme, "The expressive scheme is Material's recommended motion scheme for prominent UI elements and hero interactions."

### EXPR-04: Take shapes for morphing from `MaterialShapes` and animate with `Morph`/`Morph.toPath`, not hand-built paths.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/package-summary, "Holds predefined Material Design shapes as `RoundedPolygon`s that can be used at various components as they are, or as part of a `Morph`."

### EXPR-05: Use the emphasized type styles (`bodyLargeEmphasized` and siblings) for selection, actions and headlines.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Typography, "The emphasized versions of the baseline styles add dynamism and personality to the baseline styles."

### EXPR-06: Prefer the Expressive components where they fit: `ButtonGroup`, `ToggleButton`, `SplitButtonLayout`, `LoadingIndicator`, wavy progress indicators, `HorizontalFloatingToolbar`, `FlexibleBottomAppBar`, `WideNavigationRail`.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/package-summary, "| `LoadingIndicator` | A Material Design loading indicator. |"

All are listed in the package summary of `androidx.compose.material3`.

### EXPR-07: Use the larger corner steps (`largeIncreased`, `extraLargeIncreased`, `extraExtraLarge`) for Expressive containers.

- Scope: `all`; window: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/reference/kotlin/androidx/compose/material3/Shapes, "A shape style with 4 same-sized corners whose size are bigger than `Shapes.large` and smaller than `Shapes.extraExtraLarge`."

## Color role pairs

- onPrimary on primary
- onPrimaryContainer on primaryContainer
- onSecondary on secondary
- onSecondaryContainer on secondaryContainer
- onTertiary on tertiary
- onTertiaryContainer on tertiaryContainer
- onError on error
- onErrorContainer on errorContainer
- onSurface on surface
- onSurface on surfaceContainerLowest
- onSurface on surfaceContainerLow
- onSurface on surfaceContainer
- onSurface on surfaceContainerHigh
- onSurface on surfaceContainerHighest
- onSurfaceVariant on surface
- onSurfaceVariant on surfaceContainer
- onSurfaceVariant on surfaceVariant
- onBackground on background
- inverseOnSurface on inverseSurface
- inversePrimary on inverseSurface
- primary on surface
- error on surface
