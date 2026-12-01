# Text, typography and translation

Prefix `TEXT-`, `TYPE-`, `I18N-`. Sources: https://develop.kde.org/hig/text_and_labels/, https://develop.kde.org/docs/getting-started/kirigami/style-typography/, the ki18n programmer's guide (https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md).
Not found in a readable source and therefore not turned into rules: an explicit ban on literal font sizes (TYPE-02 rests on the page naming `Kirigami.Theme.defaultFont`), and any ki18n text on `qsTr` (I18N-04 rests on the HIG's advice to use `i18nc`).

## Writing style

### TEXT-04: Put the most important information first in longer text.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Front-load the most important information in longer text."

### TEXT-05: Use plain language and minimize technical jargon.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use plain language and minimize technical jargon."

Prefer “folder” over “directory”.

### TEXT-06: Write in a neutral, informative tone.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use a neutral, informative tone: not informal, boring, exciting, or harsh."

### TEXT-07: Label actions that remove files on disk “Delete”.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use the word “Delete” for actions that remove files on disk."

See ICON-07 for the matching icon.

### TEXT-08: Assign accelerator keys manually only in buttons, radio buttons, checkboxes and switches.

- Scope: `desktop`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "only for text in buttons, radio buttons, checkboxes, and switches (in other places, they are auto-generated)"

Put `&` before the accelerator letter in the translated label, for example `i18n("&Save")`.

### TEXT-09: Use `KStandardActions` for standard actions so they get the standard text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "so that it gets standard text automatically"

## Capitalization and punctuation

### TEXT-10: Use sentence case for text that ends with a period or colon, sentences, subtitles, tooltips, transient status messages, placeholders, and labels of radio buttons, checkboxes, combobox items or `Kirigami.FormData.label`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use sentence case when:"

### TEXT-11: Use title case for all other interface text, such as button, menu item and window titles.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Otherwise, use title case."

### TEXT-12: Use a serial comma when a sentence lists three or more items.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "when mentioning three or more list items in a sentence"

### TEXT-13: Put spaces around em dashes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Put spaces around"

## Mood and tone

### TEXT-14: Start labels of buttons, menu items, checkboxes and switches with an action verb in the imperative mood.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use the imperative mood when providing instructions or suggestions to the user"

“Apply” instead of “Yes”, “Show Info” instead of “Info”, “Raise Maximum Volume” instead of “Maximum Volume Raising”.

### TEXT-15: Describe what a control does when enabled instead of what it prevents when disabled.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use positive phrasing; describe what controls will do when enabled, not what they won’t do when disabled"

“Allow the system to go to sleep.” instead of “When disabled, prevent the system from going to sleep.”

## Word ordering and length

### TEXT-16: Keep the label of an interactive control no longer than “Configure Keyboard Shortcuts”.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Anything longer than “Configure Keyboard Shortcuts” in an interactive control is too long."

### TEXT-17: Limit lines of multi-sentence text to about 85 characters (about 450px).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "try to limit line length to 85 characters or less"

If that leaves too much empty space in wide windows, move elements beside the text or move the text into a `Kirigami.ContextualHelpButton`.

### TEXT-18: Omit the subject from a label when the surrounding context makes it clear.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "A strategy for minimizing length is to omit the subject when the context makes it clear"

“Re-Assign Shortcut” instead of “Re-Assign Key Binding to this Action”.

### TEXT-19: When a control’s label is shortened because of nearby context, set `Accessible.name` to the full text with verb and subject.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "always set `Accessible.name` to the full text including the verb and subject"

Does not apply to a static label.

## Acronyms

### TEXT-20: Avoid acronyms; use human-readable words instead.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Avoid the use of acronyms, as many users will not know what they mean."

PC → System, OS → Operating system, URL → Link, RAM → Memory. Common terms such as “USB” are exceptions.

### TEXT-21: Capitalize every letter of an acronym you do use.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "When you do use an acronym, capitalize all the letters."

## Ellipses

### TEXT-01: Use the “…” character (U+2026), not three periods.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "Use the real “…” ellipsis character (`U+2026` in Unicode), not three periods."

### TEXT-22: End an action’s label with “…” if the action always needs more user input before it completes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "End an action’s label with an ellipsis if it always requires additional user input before it completes."

“Save As…”, not “Save As”.

### TEXT-23: Mark a labeled button that directly opens a pop-up menu with a downward-pointing arrow, not an ellipsis.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "use a downward-pointing arrow to indicate this instead of an ellipsis"

## Window and dialog titles

### TEXT-24: Give every window a short, distinctive title describing its visible content.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Give every window a distinctive title briefly describing its visible content."

Not “Main Window”. “Inbox — `konqi@kde.org`” is good.

### TEXT-25: Do not put the app’s vendor or version number in a window title.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Don’t include the app’s vendor or version number."

### TEXT-26: Avoid file paths in window titles.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Avoid showing file paths, which can be long and hard to parse."

Disambiguate identically named files by parent folder: “CMakeLists.txt — library”.

### TEXT-27: Start a dialog title with an imperative verb that describes the action.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "For dialog titles, describe the action being performed starting with an imperative mood verb"

“Save File”, not “Details”.

### TEXT-28: Echo the label of the button or menu item that opened a dialog in the dialog title.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "If the dialog was opened from a button or menu item, echo its label in the dialog title."

“Save…” opens “Save File”.

## Placeholders

### TEXT-29: Use `Kirigami.PlaceholderMessage` for the message of an empty view.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "For placeholder messages in empty views, use"

### TEXT-30: In a text field with a label beside it, make `placeholderText` an example of the expected input, or omit it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "write the placeholder text as an example of the sort of text the user is expected to type into it"

### TEXT-31: In a text field without a label, make `placeholderText` a very short imperative sentence such as “Enter file name”.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "write the placeholder text as a very short sentence starting with an imperative mood verb"

### TEXT-02: Placeholder text in text fields does not end with an ellipsis.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "Don’t end with an ellipsis character, as it would contradict the meaning of the character in the context of buttons and menu items."

### TEXT-32: Use `Kirigami.SearchField` for search fields, which includes the standard placeholder text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "For search fields, use"

## Impersonal phrasing

### TEXT-03: Phrase text impersonally: no “Are you sure” and no sentence starting with “You”.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "Phrase longer text impersonally. Avoid the word “you” in sentences that instruct the user to do something"

“Permanently delete all items from the Trash?” instead of “Are you sure you want to permanently delete all items from the Trash?”.

## Symbols

### TEXT-33: Use the proper Unicode symbol instead of an ASCII approximation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use appropriate Unicode symbols rather than handmade approximations."

Find them with KCharSelect.

### TEXT-34: Use → (U+2192) instead of `->`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "`→` (`U+2192`)"

### TEXT-35: Use ÷, × and − (U+00F7, U+00D7, U+2212) in mathematical expressions instead of `/`, `x` and `-`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "`÷` (`U+00F7`), `×` (`U+00D7`), and `−` (`U+2212`)"

`−1`, `2×`, `10÷5`.

### TEXT-36: Write dimensions with “ × ” (U+00D7), not “x”.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "` × ` (`U+00D7`) instead of `x` for dimensions"

`1920 × 1080`.

### TEXT-37: Use typographic quotation marks and apostrophes (’ ‘ ’ “ ”), not `'` and `"`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "`’` (`U+2019`) instead of `'` for apostrophes"

### TEXT-38: Use an en dash (–) for ranges and an em dash (—) for interjections, not a hyphen.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "`–` (`U+2013`) instead of `-` for"

`2020–2024`; “Inbox — konqi”.

### TEXT-39: Use ©, ™ and ® instead of `(C)`, `TM` and `(R)`.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "instead of `(C)`, `TM`, and `(R)`"

## Units

### TEXT-40: Write out unit names in full unless space is extremely limited; then use an internationally accepted abbreviation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Prefer whole words when writing out units, unless space is extremely limited"

“200 milliseconds” is better than “200 ms”; never “200msec”.

### TEXT-41: Put a space between a number and its unit.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "**Good**: 200 ms"

## Brand names

### TEXT-42: Give the app a one-word name, preferably related to its purpose.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Use only a single word, preferably one related to the app’s purpose"

### TEXT-43: Do not name the app with a generic common word such as “Files” or “Photos”.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Don’t use common words like “Files” or “Photos.”"

### TEXT-44: Do not just prefix an existing word with “K” to make an app name.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Don’t simply add a “K” onto the beginning of an existing word."

### TEXT-45: Describe features with user-friendly terms, not internal codenames.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Describe Plasma features with user-friendly descriptive terminology, not their internal codenames."

“Power Management”, not “Powerdevil”.

## Label, Heading and fonts

### TYPE-01: Use `QtQuick.Controls.Label` or `Kirigami.Heading`, not `QtQuick.Text` (it ignores the system font settings).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "as it doesn’t respect the system’s font settings"

### TYPE-02: No literal `font.pixelSize`/`font.pointSize`; use `Kirigami.Heading` levels or `Kirigami.Theme` fonts (`defaultFont`, `smallFont`).

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (tokens.py)
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-typography/, "`Kirigami.Theme.defaultFont.pointSize` in your application"

The system font size is `Kirigami.Theme.defaultFont.pointSize`. The sources name `defaultFont`; they do not explicitly forbid literal sizes.

### TYPE-03: Use `QtQuick.Controls.Label` for normal-sized text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/docs/getting-started/kirigami/style-typography/, "Text elements should use the"

### TYPE-04: Use `Kirigami.Heading` with a `level` that fits the context for page titles, section titles and other larger header text.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "for larger header text"

Levels 1 to 5 exist. See TYPE-01.

## Basics

### I18N-01: Every user-visible string goes through ki18n (`i18n`, `i18nc`, `i18np`, `i18ncp`); no bare string literals in `text`, `title`, `placeholderText`, `ToolTip.text`, `Kirigami.FormData.label` and the like.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (text.py)
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "expose every user-visible text for translation"

Includes proper names and strings with no letters. The QML context setup is APP-04.

### I18N-04: Use ki18n (`i18nc` with context), not `qsTr`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "to provide translation context to your strings"

### I18N-05: Never pass an empty string to `i18n`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "an empty string should never be wrapped with"

## Contexts

### I18N-06: Give every message that is a single standalone adjective a context with `i18nc`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "every message which is a standalone adjective should have context"

`i18nc("new file", "New")`.

### I18N-07: Explain in the context what each placeholder stands for when the text alone does not show it.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "this should be explained in the context"

`i18nc("%1 old file path, %2 new file path", "Cannot move '%1' to '%2'.", oldPath, newPath)`.

### I18N-08: Start the context with a UI marker (`@action:button`, `@title:window`, `@info:tooltip`, `@label:textbox`, `@item:inlistbox` ...) saying where the text appears.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "the context string starts with an *UI marker*"

`i18nc("@action:inmenu create new file", "New")`.

### I18N-09: Give a context to a message that only joins values with punctuation, such as `"%1: %2"`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "Letter-free compositions should also normally be equipped with context"

`i18nc("album name: play count", "%1: %2", albumName, playCount)`.

### I18N-10: Use the same context for lists of related items so they are translated in one style.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "Lists of related items typically benefit from having the same context"

## Plurals, placeholders and numbers

### I18N-03: Text that refers to a number uses `i18np`/`i18ncp`, not “(s)”.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `script` (text.py)
- Source: https://develop.kde.org/hig/text_and_labels/, "function for any text that refers to a number, as plurals are handled differently in different languages"

`i18np("%1 image in album %2", "%1 images in album %2", n, name)`.

### I18N-11: Use the plural call even when the number is known to be greater than 1.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "the plural call must be used nevertheless"

Some languages use the singular form for numbers other than 1.

### I18N-12: In QML, pass the count as the first argument after the plural strings in `i18np`/`i18ncp`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "In QML code, due to some limitations, always the first argument"

It is the plural-deciding argument and must be an integer or a round double.

### I18N-02: Never build a translated message by concatenating strings; use placeholders (`%1`).

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `script` (text.py)
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "rather than string concatenation"

`i18n("File %1 not found.", filePath)`, not `i18n("File ") + filePath + i18n(" not found.")`.

### I18N-13: Number placeholders `%1`, `%2` ... without gaps so translators can reorder them.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "Placeholders directly index arguments"

The same placeholder number is replaced by the same argument everywhere in the message.

### I18N-14: Pass numbers to `i18n*` as numbers; do not format them yourself.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "arguments should not be formatted in a custom way"

The call localizes them (decimal separator, thousands separator).

### I18N-15: Convert integer identifiers such as port numbers to strings before passing them.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "it should be manually converted into `QString` beforehand"

`i18n("Listening on port %1.", String(port))`; otherwise they are formatted as an amount.

## Whole sentences

### I18N-16: Keep sentences whole; do not assemble them from separately translated pieces.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "keep sentences together and clearly structured"

See I18N-02.

### I18N-17: Write one complete message per variant instead of inserting a translated word through a placeholder.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "This contact is now online."

`isOnline ? i18n("This contact is now online.") : i18n("This contact is now offline.")`.

### I18N-18: Avoid leading and trailing spaces in messages that are composed into another message.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "composition-significant leading and trailing whitespace should be avoided"

When one message is inserted into another, add a context.

### I18N-19: Pass proper names shown in the UI (such as credits) through `i18n` too.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "Proper names too may need localization"

## Markup

### I18N-20: Use semantic markup (KUIT, `xi18nc`) with tags such as `<filename>`, `<command>`, `<application>`, `<interface>`, `<shortcut>`, `<emphasis>`, `<link>` instead of HTML tags like `<b>`, `<i>`, `<tt>`.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "instead of HTML"

`xi18nc("@info", "Cannot read <filename>%1</filename>.", path)`.

### I18N-21: Keep markup inside the translated message; do not wrap a translated string in markup outside the call.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "typographical modifiers should always be left in"

`i18n("<b>Disk almost full:</b>")`, not `"<b>" + i18n("Disk almost full:") + "</b>"`.

### I18N-22: Keep markup in each message well-formed: close every tag.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "try and keep it well-formed in XML sense on the level of standalone message"

`<p>Some sentence.</p><p>Another sentence.</p>`.

### I18N-23: Insert values of tag attributes, such as link targets, through placeholders.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "should be inserted through placeholders"

### I18N-24: In `xi18n*` messages, escape `<` and `>` as `&lt;` and `&gt;`.

- Scope: `all`; toolkit: `qml`
- Level: `must`
- Check: `review`
- Source: https://invent.kde.org/frameworks/ki18n/-/blob/master/docs/programmers-guide.md, "for `*xi18n*` calls well-formedness is mandatory"

## Translatability

### I18N-25: Leave room for strings to grow 50% or more when translated.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Leave enough room for strings to become 50% longer or more when translated"

Do not size a control to the English text only.

### I18N-26: Format units, dates and times with the system locale.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Respect system-wide locale settings for units, date and time formats, etc."

### I18N-27: Run the app with `LANGUAGE=ar_AR` and check that everything is mirrored and fits.

- Scope: `all`; toolkit: `qml`
- Level: `should`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Test your app in right-to-left mode by running it in Arabic"

### I18N-28: Do not use internet memes or culture-specific colloquialisms in UI text.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://develop.kde.org/hig/text_and_labels/, "Don’t use internet memes or culture-specific colloquialisms, expressions, and references."
