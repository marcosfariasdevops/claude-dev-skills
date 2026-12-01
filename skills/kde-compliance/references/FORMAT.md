# Rule format

Every reference file lists rules in this shape, grouped under `##` headings:

### PREFIX-NN: one imperative sentence

- Scope: `all` | `desktop` | `mobile`; toolkit: `any` | `qml` | `widgets`
- Level: `must` (the source says must/never/always, or a hard requirement) | `should` (recommended)
- Check: `script` (name of the script that checks it) | `review` (judgement, runtime, or not yet scripted)
- Source: <URL>, "short quote from that page"

Optional body: one or two lines with the concrete value or API (`Kirigami.Units.largeSpacing`, `Kirigami.PromptDialog`).

`desktop` and `mobile` follow the HIG's own split (`Kirigami.Settings.isMobile`, a narrow window); `all` applies to both. `toolkit` says which UI technology the rule is written for: `qml` is QtQuick with Kirigami, `widgets` is QtWidgets, `any` is both. The scripts read QML only.
