# Design principles

Prefix `PRIN-`. Sources: https://developer.gnome.org/hig/principles.html, https://developer.gnome.org/hig/index.html.
Not found in a readable source and therefore not turned into rules: the Guidelines and Patterns overview pages (https://developer.gnome.org/hig/guidelines.html, https://developer.gnome.org/hig/patterns.html) only list their sub-pages and hold no requirements; the "Design for People" and "Make it Simple" opening paragraphs are philosophy and only their bulleted or imperative statements are turned into rules.

## Platform

### PRIN-01: Target recent versions of the GNOME platform, in particular GTK 4 and libadwaita.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/index.html, "intended to be used in conjunction with recent versions of the GNOME platform, in particular GTK 4 and Libadwaita"

## Design for people

### PRIN-02: Be inclusive: accommodate different physical abilities, cultures and device form factors.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "This means accommodating different physical abilities, cultures, and device form factors."

### PRIN-03: Require little specialist knowledge or technical ability.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Our software requires little specialist knowledge and technical ability."

## Make it simple

### PRIN-04: Make the app do one thing and do it well.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "The best apps do one thing and do it well."

### PRIN-05: Apply simplicity to every view and element, and to the app as a whole.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "The principle of simplicity applies to each view and element of your app"

### PRIN-06: Do not try to build an app that suits all people in all situations: focus on one situation and one type of experience.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Resist the pull to try and make an app that suits all people in all situations."

### PRIN-07: Do not overwhelm people with too many elements at once; use progressive disclosure and navigation structures for a guided experience.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Don't overwhelm people with too many elements at once."

### PRIN-08: Keep frequently used actions close at hand and less important actions further away.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Frequently used actions should be close at hand, with less important actions being further away."

## Reduce user effort

### PRIN-09: Do automatically whatever can be done automatically.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "If something can be done automatically, do it automatically."

### PRIN-10: Minimize the number of steps a task needs.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Try to minimize the number of steps required to perform a task."

### PRIN-11: Reduce what people must remember: use tabs, recently used lists and automatic suggestions.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Reduce the amount of information that people need to remember while using your app"

### PRIN-12: Keep text short and to the point.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Keep text short and to the point."

### PRIN-13: Anticipate user needs, based on insight into the situations and people the app is for.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "This often means anticipating user needs"

## Be considerate

### PRIN-14: Anticipate and prevent mistakes.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Try to anticipate and prevent mistakes."

### PRIN-15: Allow destructive actions to be undone instead of asking for confirmation.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Allow destructive actions to be undone instead of asking for confirmation."

Use an `AdwToast` with an Undo button where undo is possible.

### PRIN-16: Respect people's time and attention: do not interrupt or distract them unnecessarily.

- Scope: `all`; toolkit: `any`
- Level: `should`
- Check: `review`
- Source: https://developer.gnome.org/hig/principles.html, "Respect people's time and attention. Don't interrupt or distract them unnecessarily."
