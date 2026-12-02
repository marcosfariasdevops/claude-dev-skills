# Text, naming and translation

Prefixes `TEXT-` (writing style), `CAPS-` (capitalization), `TYPE-` (typography), `NAME-` (app naming), `I18N-` (translation). Sources: https://developer.gnome.org/hig/guidelines/writing-style.html, https://developer.gnome.org/hig/guidelines/typography.html, https://developer.gnome.org/hig/guidelines/app-naming.html, https://developer.gnome.org/documentation/guidelines/localization.html, https://developer.gnome.org/documentation/guidelines/localization/practices.html, https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html (typography section).
Not found in a readable source and therefore not turned into rules: the "Choosing a Name" brainstorming process on the app naming page (a process, not a requirement); the localization overview page gives no concrete requirement beyond the practices page.

## Writing style

### TEXT-01: Use an ellipsis (…) at the end of a label when further input or confirmation is required before the action can be carried out.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (text.py)
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Use an ellipsis (…) at the end of a label if further input or confirmation is required"

Examples: Save As…, Find…, Delete…. Use the single character U+2026, not three dots.

### TEXT-02: Do not add an ellipsis to labels such as Properties or Preferences.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Do not add an ellipsis to labels such as"

The label does not specify an action.

### TEXT-03: Keep UI text short and to the point, without losing meaning.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "User interface text should be short and to the point"

### TEXT-04: Use a neutral perspective and tone; avoid pronouns such as "you" and "my", and prefer "your" to "my" where ownership must be shown.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Pronouns like “you” or “my” should generally be avoided"

### TEXT-05: Use words and concepts familiar to the app's users, not terms from the underlying system.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Use words, phrases, and concepts that are familiar to the people who will be using your app"

### TEXT-06: Name parts of the user interface with the standard GNOME terms ("pointer", "window").

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "use the standard GNOME terms, such as “pointer” and “window”"

### TEXT-07: Do not construct sentences from the text of several controls.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Avoid constructing sentences from text in several controls"

### TEXT-08: Do not use Latin abbreviations such as "i.e." or "e.g."; write "for example".

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Latin abbreviations such as “i.e.” or “e.g.” should be avoided"

### TEXT-09: Write headings in the standard form: no complete sentence, no auxiliary verbs or articles ("Three Documents Updated").

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Headings follow a standard form and do not form complete sentences"

### TEXT-10: A heading written as an informal sentence uses sentence capitalization and a bold font style.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Write the heading as a sentence, including auxillary verbs and articles."

### TEXT-11: Do not end text with a period, in headings, descriptions or single complete sentences.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Text generally shouldn't end with a period"

Use periods only to separate several sentences in a paragraph or in multi-paragraph text.

## Capitalization

### CAPS-01: Use header capitalization for headings, header bar and view titles, tab titles, button and switch labels, menu items and tooltips.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (text.py)
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Header capitalization should be used for any headings"

Header capitalization: first letter of words with four or more letters, verbs, nouns, the first and last word and hyphenated words ("Find and Replace").

### CAPS-02: Use sentence capitalization for check box, radio button, slider, text entry, field and combobox labels, and for body text in dialogs and notifications.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Sentence capitalization should be used for labels that form sentences or that run on to other text"

### CAPS-03: Capitalize only the first word and words normally capitalized in sentences (proper nouns) under sentence capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "Capitalize the first letter of the first word and any words that are normally capitalized in sentences"

## Typography

### TYPE-01: Set text size and weight with the typography style classes (`.title-1` … `.title-4`, `.heading`, `.body`, `.caption`, `.numeric`, …), not font sizes in CSS.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `script` (css.py)
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Don't hard-code font styles or sizes, since this can interfere with accessibility features."

Where no class fits, express sizes as relative values (`em`, `%`). Classes: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html

### TYPE-02: Use the default system font; do not set a font family for general UI text.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "use the default system fonts as provided by the distribution or operating system"

### TYPE-03: Do not place text over graphical backgrounds or textures.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Do not position text over graphical backgrounds or textures"

### TYPE-04: Keep the number of font sizes and weights to a minimum.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Make an effort to minimize the number of font sizes and weights."

### TYPE-05: Use smaller or lighter text for less important information and heavier or darker text for important text.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Use smaller and/or lighter text for less important information"

### TYPE-06: Avoid italic and oblique faces.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Avoid the use of italic or oblique faces"

### TYPE-07: Do not capitalize every letter (all caps).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Do not capitalize every letter (all caps)."

### TYPE-08: Use `.body` for text within the UI such as descriptions or dialog body, and not for non-wrapping text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It should be used for text within the UI, such as descriptions or dialog body"

Avoid `.body` for non-wrapping text.

### TYPE-09: Use `.heading` for UI headings at the default text size, such as window titles or boxed list labels.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "is the standard style for UI headings using the default text size"

### TYPE-10: Use `.caption` and `.caption-heading` for sub-text that accompanies regular body text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "to differentiate sub-text which accompanies text in the regular body style"

### TYPE-11: Use `.document` for the app's main content (such as chat messages) and `.body` for other long text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "It should be used for the app’s main content, such as messages in a chat app"

### TYPE-12: Use `.monospace` for code, logs and shell commands.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This can be useful when displaying code, logs or shell commands."

### TYPE-13: Use `.numeric` for vertically aligned labels and for numbers that change quickly, such as time or progress.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "This style is useful in situations where multiple labels are vertically aligned"

### TYPE-14: Use the larger title styles (`.title-1` … `.title-4`) only in big views with plenty of whitespace around them.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/style-classes.html, "the larger styles are intended to be used in bigger views with plenty of whitespace around them"

### TYPE-15: Use `.title-1` (not the deprecated `.large-title`) for display headings in greeters or assistants, with large amounts of white space.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "infrequently used for display headings in greeters or assistants"

### TYPE-16: Use the proper Unicode characters: curly quotes “ ”, the multiplication sign × (1024×768), the apostrophe ’, the bullet •, the en dash – for ranges.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "Unicode provides a wide variety of characters which, when used correctly, can dramatically improve the impression"

### TYPE-17: Put a narrow no-break space (U+202F) between a number and its unit (32 GB).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/typography.html, "U+202F Narrow no-break space"

## App naming

### NAME-01: Name the app with one or two simple nouns.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Consist of one or two simple nouns."

### NAME-02: Choose a name related to the app's domain.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Be related to the app’s domain"

### NAME-03: Keep the app name short (under 15 characters) and easy to pronounce.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Be short (less than 15 characters)."

### NAME-04: Choose a name that pairs easily with an app icon, for example by referencing a physical object.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Be easily paired with a good app icon, such as by referencing a physical object."

### NAME-05: Write the app name with header capitalization (Icon Preview, not Icon preview).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Use header capitalization"

### NAME-06: Do not use trademarks or the names of other projects in the app name.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Using trademarks or names of other projects"

### NAME-07: Do not give the app name a "G" prefix.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Having a “G” prefix"

### NAME-08: Avoid overly complicated names and acronyms, puns and inside jokes, and made-up words.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Overly complicated names and/or acronyms."

### NAME-09: Do not use non-standard punctuation or whitespace in the app name (SuperWriter).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Non-standard punctuation or whitespace"

### NAME-10: Check that the chosen app name is not already in use.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/guidelines/app-naming.html, "Search the web, app platforms and hosting sites to see if any of your shortlisted names are already in use."

## Translation

### I18N-01: Mark every user-visible string for translation (`translatable="yes"` in `.ui`, `_()` in Blueprint and code).

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `script` (text.py)
- Source: https://developer.gnome.org/hig/guidelines/writing-style.html, "User interface text is typically written in US English and then translated into other languages."
- Source: https://developer.gnome.org/documentation/guidelines/localization.html, "you as a developer only have to enable localization in the software"

Strings not marked for translation cannot be localized.

### I18N-02: Write original strings in American English ("color", "center").

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Messages should be written using American English."

### I18N-03: Use clear, simple and consistent language and terminology in messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Using clear, simple and consistent language and terminology is very important."

### I18N-04: Do not use slang, and avoid abbreviations ("application" for "app", "information" for "info").

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "never use slang, and avoid using abbreviations"

### I18N-05: Use one spelling and terminology for the same thing throughout the app, following the GNOME Word List.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Avoid using different terminology or different spellings in different places in your software."

### I18N-06: Keep white space in messages consistent: no trailing spaces or newlines, no space before colons, question marks or exclamation marks.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "try to avoid trailing spaces and newlines if possible"

### I18N-07: Do not use tabs inside translatable messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Also avoid using tabs inside messages."

### I18N-08: Use the well-known acronym (PNG), not its expanded name, in messages.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "avoid using the fully expanded names in your application's messages"

### I18N-09: Put a comment starting with "Translators" before a string that needs context (a verb or a noun, for example).

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "prefix the comment with "Translators""

In `.ui`: `comments="Translators: …"`; in code: `/* Translators: … */` right before the `_()` call; in Blueprint: `/* Translators: … */`.

### I18N-10: Keep translatable strings in plain ASCII or UTF-8.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Try to always keep messages marked for translation in the plain 7-bit ASCII or"

### I18N-11: Do not mark empty strings for translation.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "marking empty strings for translation will not work as expected"

### I18N-12: Do not hard-code line breaks in translatable strings.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/guidelines/localization/practices.html, "Do not hard-code line breaks"

