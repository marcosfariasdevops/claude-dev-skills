# Rule format

Every reference file lists rules in this shape, grouped under `##` headings:

### PREFIX-NN: one imperative sentence

- Scope: `all` | `desktop` | `mobile`; toolkit: `any` | `adw` | `gtk`
- Level: `must` (the source says must/never/always, or a hard requirement) | `should` (recommended)
- Check: `script` (name of the script that checks it) | `review` (judgement, runtime, or not yet scripted)
- Source: <URL>, "short quote from that page"

Optional body: one or two lines with the concrete value or API (`AdwAlertDialog`, `.suggested-action`).

`desktop` and `mobile` follow the HIG's own split (a wide window, or one narrowed to phone size by an `AdwBreakpoint`); `all` applies to both. `toolkit` says which UI technology the rule is written for: `adw` is GTK 4 with libadwaita, `gtk` is GTK 4 without it, `any` is both. The scripts read GtkBuilder `.ui` and Blueprint `.blp` files, CSS, and for the deprecated widgets and the project checks also C, Rust, Python, Vala and JavaScript sources.

Each quote appears verbatim on its page (`python3 scripts/quotes.py` checks them all; markup, typographic quotes and whitespace do not count). developer.gnome.org pages are quoted from their reStructuredText source, which `python3 scripts/gnomepage.py <URL>` prints.
