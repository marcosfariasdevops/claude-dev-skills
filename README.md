# claude-toolkit

Versioned Claude Code skills and agents.

- `skills/<name>/SKILL.md`: a skill, with its `references/`, `scripts/` and `tests/` beside it.
- `agents/<name>.md`: a subagent.
- `AGENTS.md`: how to work in this repo.
- `sh scripts/install.sh` links every skill into `~/.claude/skills/` and every agent into `~/.claude/agents/` (`CLAUDE_HOME` moves the target). Edit here; the links pick it up.

## Skills

- `project-setup`: sets a repo up to one standard (scripts/ layout, a dev toolbox built from the CI image, hooks, Forgejo CI, AGENTS.md, ADRs) with a stack profile (`rust-kirigami`), and keeps it there: `check` reports drift, `sync` fixes it.
- `parallel-issues`: works several issues at once with subagents: plans waves with no shared file, asks design questions up front, one worktree and pull request per unit, one CI watcher for all of them.
- `kde-compliance`: checks KDE apps (Kirigami and QML) against the KDE Human Interface Guidelines, QML and Kirigami conventions, ki18n, and platform integration (desktop file, metainfo, About page, icon theme, window state).
- `gnome-compliance`: checks GNOME apps (GTK 4 and libadwaita: `.ui`, Blueprint, CSS, code, metainfo) against the GNOME Human Interface Guidelines, libadwaita and GTK 4 usage, accessibility, and platform integration (app ID, desktop file, AppStream and Flathub quality, app icons, About dialog, gettext, window state, shortcuts dialog).
- `flatpak-compliance`: checks Flatpak packaging against the Flatpak and Flathub docs: the manifest, sandbox permissions (and the portal or narrowest permission for each need), desktop integration and MetaInfo, toolkit and language specifics, and publishing on Flathub.
- `linux-build-compliance`: checks native Linux package builds (.deb, .rpm, Arch) against rules for target distros and images, rootless and confined Podman, build speed, reproducible builds, security and supply chain, each format's policy (lintian, rpmlint, namcap) and testing in a clean container. Flatpak is left to its own skill.
- `community-files`: gives a public GitHub repo its community files (Contributor Covenant, SECURITY.md with private vulnerability reporting, CONTRIBUTING.md, issue forms, a pull request template, LICENSE, a README that links them) and the settings that go with them; `check` reports what is missing or unfilled.
- `m3-compliance`: checks Compose Multiplatform UI code against Material 3 (adaptive and Expressive), accessibility, desktop and Compose project conventions.

## Workflow

Issue first, branch `<type>/<n>-<slug>` from `dev`, Conventional Commits, pull request into `dev`. `main` gets merges from `dev`.
Tests, per skill: `cd skills/<name> && python3 -m unittest discover -s tests -t tests`.
