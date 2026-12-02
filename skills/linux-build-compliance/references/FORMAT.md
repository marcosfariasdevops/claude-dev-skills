# Rule format

Every reference file lists rules in this shape, grouped under `##` headings:

### PREFIX-NN: one imperative sentence

- Scope: `all` | `deb` | `rpm` | `arch` (a comma-separated list where it applies to more than one format but not all)
- Level: `must` (the source says must/never/always, a policy requirement, or a linter error) | `should` (recommended)
- Check: `script` (name of the script that checks it) | `review` (judgement, runtime, or not yet scripted)
- Source: <URL>, "short quote from that page"

Optional body: one or two lines with the concrete value, flag or command (`--userns=keep-id`, `SOURCE_DATE_EPOCH`).

`Scope` is the package format the rule is written for: `deb` (Debian and Ubuntu), `rpm` (Fedora and its relatives), `arch` (Arch Linux and its ports), `all` for every native package. Flatpak is out of scope: `flatpak-compliance` covers it.

Each quote appears verbatim on its page (`python3 scripts/quotes.py` checks them all; markup, typographic quotes and whitespace do not count). `python3 scripts/lbpage.py <URL>` prints the text a quote is checked against.
