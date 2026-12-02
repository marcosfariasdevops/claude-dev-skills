# Feedback

Prefixes `DIALOG-`, `BANNER-`, `NOTIFY-`, `TOAST-`, `EMPTY-`, `PROGRESS-`, `SPINNER-`, `TIP-`. Sources: https://developer.gnome.org/hig/patterns/feedback/ (banners, dialogs, notifications, placeholders, progress-bars, spinners, toasts, tooltips), https://developer.gnome.org/documentation/tutorials/notifications.html, and the libadwaita pages class.AlertDialog, class.Dialog, class.Toast, class.ToastOverlay, class.Banner, class.StatusPage, class.Spinner and migrating-to-adaptive-dialogs.
Not found in a readable source and therefore not turned into rules: nothing from the assigned pages was left out except pure API description (CSS nodes, signals, code samples) and artwork advice on illustrations.

## Dialogs

### DIALOG-01: Use an alert dialog only when the user must see and answer the message, and weigh the alternatives first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Alert dialogs are an appropriate choice when it is essential that the user sees and responds to a message."

### DIALOG-02: Give an alert dialog one to three response buttons.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "along with between one and three buttons with which to respond"

`AdwAlertDialog` responses.

### DIALOG-03: Back every destructive action with a confirmation dialog or an offer to undo it.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Destructive actions should always be accompanied by either a confirmation dialog or an offer to undo the action"

### DIALOG-04: Prefer undo, typically in a toast, to a confirmation dialog.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "undo is typically a better option than a confirmation dialog"

### DIALOG-05: Where undo is impossible, ask for confirmation naming the action and giving a cancel button.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "to alert the user to the risk, to clarify which action will be taken, and to give them the opportunity to cancel"

### DIALOG-06: Give a confirmation dialog two buttons, one to confirm the action and one to cancel it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "They have two buttons: one to confirm that the action should be carried out and one to cancel the action."

### DIALOG-07: Mark the confirming response of a destructive action with the destructive appearance.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.AlertDialog.html, "each response can be enabled or disabled, and can have a suggested or destructive appearance"

`ADW_RESPONSE_DESTRUCTIVE`, or `appearance="destructive"` on the `<response>`.

### DIALOG-08: Avoid error dialogs; use a toast for simple non-critical errors.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Error dialogs should be avoided where possible, since they are disruptive."

### DIALOG-09: Prefer inline controls to an action dialog where the work fits the main window.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "inline controls or actions are often preferable"

### DIALOG-10: Give an action dialog a header bar, a heading naming the action, and two buttons: carry out and cancel.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Action dialogs have a header bar, a heading which describes the action, and two primary buttons"

### DIALOG-11: Label the affirmative button with a specific imperative verb such as Save or Print, not OK or Done.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Label the affirmative button with a specific imperative verb"

### DIALOG-12: Keep the affirmative button insensitive until the required options are chosen.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "the affirmative dialog button should be insensitive until the required options have been selected"

### DIALOG-13: Never show a dialog unexpectedly; open it only in response to a deliberate user action.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Never pop up a dialog window unexpectedly."

### DIALOG-14: Give every dialog a parent window to which it is modal.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Dialogs should always have a parent window, to which they are modal."

`adw_dialog_present (dialog, parent)`.

### DIALOG-15: Set initial keyboard focus on the component the user is expected to use first.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "provide initial keyboard focus to the component that you expect users to operate first"

`AdwDialog:focus-widget`.

### DIALOG-16: Put the cancel button before the affirmative button.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Always ensure that the cancel button appears first, before the affirmative button."

### DIALOG-17: Make Return activate the affirmative button, but set no default if its action is irreversible or destructive.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Assign the return key to activate the affirmative button."

`AdwAlertDialog:default-response`; for a destructive response set it to the cancel response or leave it unset.

### DIALOG-18: Make Esc activate the cancel button.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/dialogs.html, "Ensure that the Esc key activates the cancel button, if there is one."

`AdwAlertDialog:close-response` set to the cancel response.

### DIALOG-19: Use `AdwAlertDialog`, `AdwDialog`, `AdwPreferencesDialog` and `AdwAboutDialog` in place of the deprecated message, preferences and about windows.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-adaptive-dialogs.html, "The old widgets have been deprecated."

`AdwMessageDialog`, `AdwPreferencesWindow`, `AdwAboutWindow` are the old ones.

### DIALOG-20: Use `AdwWindow` or `AdwApplicationWindow` as the parent window of an `AdwDialog`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-adaptive-dialogs.html, "your parent window must be an instance of either"

Put the headerbar in an `AdwToolbarView` top bar.

### DIALOG-21: Use `AdwHeaderBar`, not `GtkHeaderBar`, inside an `AdwDialog`.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-adaptive-dialogs.html, "Since GtkHeaderBar doesn’t do this, the dialog will not behave correctly."

### DIALOG-22: Do not handle Esc to close an `AdwDialog` by hand.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-adaptive-dialogs.html, "AdwDialog can be closed by pressing Esc."

Remove any Close shortcut.

### DIALOG-23: Size an `AdwDialog` with `content-width`, `content-height` or `follows-content-size`, not as a resizable window.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Dialog.html, "AdwDialog is not resizable."

### DIALOG-24: Guard closing an `AdwDialog` with `can-close` and the `close-attempt` signal, not `close-request`.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/migrating-to-adaptive-dialogs.html, "To have a close confirmation, use the AdwDialog::close-attempt signal."

`adw_dialog_force_close()` closes after the confirmation.

### DIALOG-25: Set the width and height request by hand on an `AdwDialog` that uses breakpoints.

- Scope: `all`; toolkit: `adw`
- Level: `must`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Dialog.html, "properties must be set manually"

`GtkWidget:width-request`, `GtkWidget:height-request`.

## Banners

### BANNER-01: Use a banner only for a persistent state or location-specific information, not an event or short-lived state.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/banners.html, "Don't use a banner to communicate events, one-time messages, or short-lived states"

`AdwBanner`; use a toast or notification instead.

### BANNER-02: Use a banner only for important information.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/banners.html, "should therefore only be used to communicate important information"

### BANNER-03: Give a banner one short, factual title in an informal heading style.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/banners.html, "Banners have a single title, which should be short and to the point"

Examples: Working offline; Unlock to change settings.

### BANNER-04: Do not explain at length in a banner.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/banners.html, "Try to avoid lengthy explanations, and instead stick to precise factual statements."

## System notifications

### NOTIFY-01: Send a notification only for an event the user needs while using another app; use a toast otherwise.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "If a message is only relevant while the sender app is being used, toasts are a better option."

### NOTIFY-02: Do not distract with needless notifications.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Be careful not to needlessly distract users with notifications"

### NOTIFY-03: Limit how often an app with many events notifies, for example with a periodic summary.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "It is often desirable to place restrictions on how frequently notifications are shown."

### NOTIFY-04: Let users disable or reduce notifications.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Provide an option for users to disable and/or reduce the number of notifications."
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "If your application uses notifications, you should allow users to disable them."

Add `X-GNOME-UsesNotifications=true` to the desktop file so the app appears in the Notifications panel.

### NOTIFY-05: Withdraw a notification that is no longer valid.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Ensure that your app removes notifications that are no longer valid."

`g_application_withdraw_notification()`.

### NOTIFY-06: Show in the app window everything a notification says; do not rely on notifications alone.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "The app window should independently communicate all the information contained in notifications."
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "You should not rely exclusively on notifications."

### NOTIFY-07: Write a notification title as a short summary in header capitalization, understandable alone.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "The notification should be understandable from the title alone."
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "Note that the title should be short"

### NOTIFY-08: Write the optional notification body as a sentence in sentence capitalization.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "An optional sentence which gives extra detail about the notification"

### NOTIFY-09: Make a notification's default action dismiss it and show the relevant part of the app.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "This should dismiss the notification and show the relevant part of the source app window."

`g_notification_set_default_action()`.

### NOTIFY-10: Give a notification at most three action buttons.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Each notification can include up to three buttons."

### NOTIFY-11: Add notification actions only for functions that are often needed and related to the notification.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Only use notification actions when the functionality that they provide is often required."
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Notification actions should be related to the content of the notification."

### NOTIFY-12: Keep every notification action available in the app's own windows.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "it should be possible to take the same actions from your app’s windows"

### NOTIFY-13: Do not repeat the default action as an action button.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/notifications.html, "Notification actions should not duplicate the default action."

### NOTIFY-14: Use `app.` actions for notification buttons and default action.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "You can not use any other actions in GNotifications"

`GNotification`, `g_notification_add_button()`.

### NOTIFY-15: Send notifications from a `GApplication` with a desktop file named by the application id and D-Bus activation.

- Scope: `all`; toolkit: `any`
- Level: `must`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "provide a valid desktop file with the same name as your application id"
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "ensure that your application can be activated via D-Bus"

### NOTIFY-16: Give each notification an id, so a later one with the same id updates it.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "You need to provide an id for your notification here."

`g_application_send_notification (app, id, notification)`.

### NOTIFY-17: Choose a notification icon that stays readable at small size.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/documentation/tutorials/notifications.html, "The icon may be displayed at a small size (say, 24×24)"

## Toasts

### TOAST-01: Use a toast for an event in the context of the app window, often after a user action.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "Toasts can be used to show messages and actions in the context of using an app."

`AdwToastOverlay`, `adw_toast_overlay_add_toast()`.

### TOAST-02: Offer undo in a toast after a destructive action.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "One common use for toasts is to show an undo button after a destructive action."

### TOAST-03: Use a banner, not a toast, for an ongoing state.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "The latter are better served by banners."

### TOAST-04: Use a notification, not a toast, for a message that should be visible when the app is not in use.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "a notification is probably a better choice"

### TOAST-05: Give a toast a short, simple title in an informal heading style.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "Each toast should have a short and simple title."

### TOAST-06: Add a toast button only when it is directly relevant to the message and generally useful.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "Only include one if it is directly relevant to the message that is being communicated, and will be generally useful."

`AdwToast:button-label` with `AdwToast:action-name`.

### TOAST-07: Place a toast near the bottom of its window, horizontally centred, not over a particular area.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/toasts.html, "Toasts should be positioned towards the bottom of their parent window, and should be horizontally centered."

`AdwToastOverlay` does this; do not build a custom toast.

### TOAST-08: Set `use-markup` to `FALSE` on a toast whose title holds text that is not markup.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Toast.html, "Toast titles use Pango markup by default, set AdwToast:use-markup to FALSE if this is unwanted."

### TOAST-09: For stacking undo toasts, keep the toast and update its title instead of showing new ones.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Toast.html, "A common use case for this is using toasts as undo prompts that stack with each other"

Delete for good in the `dismissed` handler.

## Placeholder pages

### EMPTY-01: Use an illustration placeholder for the app's initial view only when the empty state cannot be avoided.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "placeholder pages should only be used for the initial view of an app when the initial empty state is unavoidable"

### EMPTY-02: Use a symbolic placeholder for other spaces that are empty, such as empty folders or search results.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "Symbolic placeholder pages should be used in other spaces that might often contain content"

`AdwStatusPage` with an icon name.

### EMPTY-03: Give every placeholder a heading that states the empty state and guides, for example Empty Folder.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "All placeholders should include a heading which communicates the empty state and provides guidance."

### EMPTY-04: Add a description saying how to fill the view when that helps.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "It is often helpful to include a description which provides additional guidance"

### EMPTY-05: Add buttons for relevant actions to a placeholder, and the suggested style where it fits.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "It can also be a good idea to include controls for relevant actions"

A `.pill` `.suggested-action` button as the status page child.

### EMPTY-06: Make an onboarding illustration placeholder rich, colourful and positive in tone.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "the image should be rich and colorful, and the text should be positive and upbeat"

### EMPTY-07: Keep a symbolic placeholder subtle: default symbolic icon colour and neutral text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/placeholders.html, "Symbolic placeholders should aim to be subtle and not attract undue attention."

### EMPTY-08: Use `.compact` on a status page placed in a small space such as a sidebar or popover.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.StatusPage.html, "when it needs to fit into a small space such a sidebar or a popover"

## Progress bars

### PROGRESS-01: Use a progress bar for tasks of about 30 seconds or more, and a spinner for shorter ones.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "as a rule of thumb, tasks that take over 30 seconds"

`GtkProgressBar`.

### PROGRESS-02: Let the bar show how much of the task remains, and handle misestimates by pausing at 100% with a note or skipping ahead.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "overestimation can be handled by having progress pause at 100%"

### PROGRESS-03: Avoid activity mode, and use it only when remaining time cannot be estimated.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "Activity mode should be avoided wherever possible, particularly for long periods of time."

`gtk_progress_bar_pulse()`.

### PROGRESS-04: Give a progress bar a label saying how much is done, such as 13 of 19 images rotated.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "Progress bars should have a text label that describes how much of the task has been completed."

### PROGRESS-05: Use the word 'about' when a remaining-time text is an estimate, for example About 3 minutes left.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "If the time remaining is an estimate, use the word"

### PROGRESS-06: For a task in stages, show one composite remaining time; show stages only when users care.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "try to create a single composite calculation of the remaining time for the entire task"

### PROGRESS-07: Keep progress bar mode changes between determinate and activity to a minimum.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "the number of progress bar mode changes should be kept to an absolute minimum"

### PROGRESS-08: For simultaneous subtasks show one combined progress bar, and one per subtask only if that is truly useful.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "it is generally advisable to show a single progress bar that indicates combined progress for all tasks"

### PROGRESS-09: Use a thin progress bar at the bottom of the header bar for background tasks, without text.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "are attached to the bottom of the header bar"

`.osd` on `GtkProgressBar` as a `GtkOverlay` child.

### PROGRESS-10: Add pause or cancel to the progress of a destructive or resource-intensive operation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "consider adding pause and/or cancel buttons to the progress bar"

### PROGRESS-11: Show a progress bar inline, close to the item or control for the task.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "progress bars should be displayed inline, and should have a close visual relationship"

### PROGRESS-12: Do not use a separate progress window.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/progress-bars.html, "In general, progress windows are not recommended"

## Spinners

### SPINNER-01: Indicate progress for any operation that takes more than about three seconds, and none for shorter ones.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "Progress needs to be indicated whenever an operation takes more than around three seconds."

`AdwSpinner` (libadwaita 1.6).

### SPINNER-02: Do not flash a spinner for a very short time; show it only after a delay if the duration varies.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "consider only showing the spinner after a period of time has elapsed"

### SPINNER-03: Place a spinner close to or inside the element it relates to.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "Place progress spinners close to or within the user interface elements they relate to."

### SPINNER-04: Show only one spinner at a time.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "Generally, only one progress spinner should be displayed at once."

### SPINNER-05: Add a label beside a spinner when it clarifies the task.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "A label can be shown next to a spinner"

### SPINNER-06: Add progress text to a spinner that runs for long, such as a percentage or items done.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "If a spinner is displayed for a relatively long time, a label can be added to indicate progress."

### SPINNER-07: Use a progress bar instead of a spinner for tasks likely to take more than 30 seconds.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/spinners.html, "If the task is likely to take more than 30 seconds"

### SPINNER-08: Use `AdwSpinnerPaintable` where a spinner widget does not fit, such as a status page paintable.

- Scope: `all`; toolkit: `adw`
- Level: `should`
- Check: `review`
- Source: https://gnome.pages.gitlab.gnome.org/libadwaita/doc/main/class.Spinner.html, "See AdwSpinnerPaintable for cases where using a widget is impractical or impossible"

## Tooltips

### TIP-01: Give every control in a header bar a tooltip.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `script` (a11y.py)
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "Controls in the header bars of primary windows should all have tooltips."

`tooltip-text`; applies to the header bar of primary windows.

### TIP-02: Use a tooltip elsewhere only when it adds useful information.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "Elsewhere, only use tooltips when they are really useful"

### TIP-03: Do not rely on a tooltip to communicate essential information.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "Don't rely on tooltips to communicate essential information."

### TIP-04: When one control in a container has a tooltip, give all its controls one.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "If a tooltip is provided for one control in a container, all other controls in that container should also have tooltips."

### TIP-05: Write short tooltips in header capitalization as names, for example Grid View, not Switch to grid view.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "Tooltip labels should be short and written in header capitalization."

### TIP-06: On a control with a label, do not repeat the label in the tooltip; add information or rephrase.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "avoid repeating the control label and try to provide useful supplementary information"

### TIP-07: Use the standard tooltips: Back, Search, Main Menu, Menu, New Tab, Bookmarks.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/patterns/feedback/tooltips.html, "Standard tooltip labels include:"

Name the content in Search (Search Documents) and the item in a secondary menu (Document Menu).
