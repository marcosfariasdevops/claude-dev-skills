# claude-dev-skills

Agent skills for developers, for [Claude Code](https://claude.com/claude-code), [OpenAI Codex](https://github.com/openai/codex) and other agents that read [Agent Skills](https://agentskills.io). Each one teaches the agent a job it can then do in any project: check a UI against its platform's guidelines, review packaging, or run a repository workflow. The compliance skills keep their rules in `references/`, each with an ID and a quote from its source, and come with scripts that check the mechanical rules for the agent.

## Skills

These work in any agent, in `skills/`.

| Skill | What it does |
| --- | --- |
| `kde-compliance` | Checks KDE apps (Kirigami and QML) against the KDE Human Interface Guidelines, QML and Kirigami conventions, ki18n, and platform integration (desktop file, metainfo, About page, icon theme, window state). |
| `gnome-compliance` | Checks GNOME apps (GTK 4 and libadwaita: `.ui`, Blueprint, CSS, code, metainfo) against the GNOME Human Interface Guidelines, libadwaita and GTK 4 usage, accessibility, and platform integration. |
| `m3-compliance` | Checks Compose Multiplatform UI (Android and desktop) against Material 3, adaptive and Expressive, accessibility, desktop conventions and Compose project conventions. |
| `kmp-compliance` | Reviews Kotlin Multiplatform source sets, dependencies, platform contracts, coroutines, Android integration, Compose resources and target tests. |
| `flatpak-compliance` | Checks Flatpak packaging against the Flatpak and Flathub docs: the manifest, sandbox permissions (the portal or narrowest permission for each need), desktop integration and MetaInfo, toolkit and language specifics, and publishing on Flathub. |
| `linux-build-compliance` | Checks native Linux package builds (.deb, .rpm, Arch) for target distros and images, rootless and confined Podman, build speed, reproducible builds, supply chain, each format's policy (lintian, rpmlint, namcap) and testing in a clean container. |
| `ci-optimization` | Measures where CI spends its time from the runs it already made (GitHub Actions, Forgejo): the critical chain of jobs, slow and outlier steps, matrix skew, failing steps, and the runner minutes that were wasted. Then checks the workflows against rules with official sources (GitHub Actions, Gradle, Kotlin, Cargo, Docker, ccache), and how people and agents use them (batched pushes, stacked and preview branches, reruns, who merges), and ranks the changes by time saved. A ledger committed in the repository records each fix's baseline and later verifies whether it worked, and a benchmark reruns the same commits before and after a change when the usual runs differ too much to compare. |
| `project-cleanup` | Cleans a repo up after its work has landed: branches and worktrees of merged pull requests (squash included), local base branches, issues a merged pull request closes, and a list of what is stale. GitHub and Forgejo. |
| `project-setup` | **Opinionated:** sets a repo up to the author's own standard (`scripts/` layout, a dev toolbox built from the CI image, Conventional Commits hooks, Forgejo CI, AGENTS.md, ADRs) with a `rust-kirigami` profile. Useful as is only if you want that standard; otherwise read it as an example. |

## Claude Code skills

Skills that need Claude Code itself (subagents, its plugins), in `claude-skills/`.

| Skill | What it does |
| --- | --- |
| `parallel-issues` | Works several issues at once with subagents: plans waves with no shared file, asks design questions up front, one worktree and pull request per unit, one CI watcher for all of them. |
| `delegate` | `/delegate`: Claude manages the work, an engine does it: `opencode` (free or subscription models, chosen per tier by a routing profile such as free, go or go-plus) or `codex`. The engine explores and reports in a fixed short form, implements in the same session, runs the unit's check and fixes its own failures, gets past rate limits, timeouts and used-up models, has `hard` units reviewed in a fresh session, and commits a passed unit with `AI-*` trailers, held to the paths it may write and read. Runs in the foreground, as background jobs or as batches over dependencies; Claude gets a few lines back. Every run goes to a ledger in the repository, and `history.py` joins it with git history for per-model rework and cost. |

## Codex skills

Skills for [OpenAI Codex](https://github.com/openai/codex), in `codex-skills/`. They are not in the Claude Code marketplace.

| Skill | What it does |
| --- | --- |
| `claude-delegate` | The inverse of `delegate`: Codex plans, writes the handoff and reviews; Claude Code implements. Picks the Claude implementation model and effort from the task's tier (easy, medium, hard) on Artificial Analysis readings, leaving reasoning and design with Codex, runs `claude -p` in the unit's own worktree, held to the paths the unit may write and read, and escalates a failed unit one tier up. Records every run in the same ledger as `delegate`. |

Copy a folder into `~/.agents/skills/`, or let `sh scripts/install.sh` link it (below).

## Install

### Claude Code plugin marketplace

Add the marketplace once, then install only the skills you want:

```
/plugin marketplace add marcosfariasdevops/claude-dev-skills#main
/plugin install kde-compliance@claude-dev-skills
```

On Claude Code 2.1.275 or later one line does both: `/plugin install kde-compliance --marketplace marcosfariasdevops/claude-dev-skills#main`. The `#main` pins the released branch; without it you get `dev`, the default branch, where work lands before a release. A marketplace added without it moves to `dev` on its next update: remove it (`/plugin marketplace remove claude-dev-skills`) and add it again with `#main`.

Every skill in `skills/` and `claude-skills/` is a plugin of its own, under the name in the tables above. Three bundles install a group:

| Plugin | Skills |
| --- | --- |
| `ui-compliance` | `kde-compliance`, `gnome-compliance`, `m3-compliance` |
| `linux-packaging` | `flatpak-compliance`, `linux-build-compliance` |
| `repo-workflow` | `ci-optimization`, `parallel-issues`, `project-cleanup`, `project-setup`, `delegate` |

`/plugin marketplace update claude-dev-skills` picks up new versions.

### Other agents

The skills follow the [Agent Skills](https://agentskills.io) layout (`skills/<name>/SKILL.md`), so the [`skills`](https://github.com/vercel-labs/skills) installer can put one into Claude Code or another agent that reads skills:

```sh
npx skills add marcosfariasdevops/claude-dev-skills --skill kde-compliance
```

### By hand

Copy a skill's folder into `~/.claude/skills/` for Claude Code, or `~/.agents/skills/` for Codex and other agents (or a project's `.claude/skills/` or `.agents/skills/`):

```sh
git clone https://github.com/marcosfariasdevops/claude-dev-skills.git
cp -r claude-dev-skills/skills/kde-compliance ~/.claude/skills/
```

`sh scripts/install.sh` links the skills of a clone instead, so a `git pull` updates them: `skills/` into `~/.agents/skills/` and `~/.claude/skills/` (Claude Code does not read `~/.agents/skills/`), `claude-skills/` into `~/.claude/skills/` only, `codex-skills/` into `~/.agents/skills/` only. `CLAUDE_HOME` and `AGENTS_HOME` move the targets. It removes its links whose target is gone and its old links in `~/.codex/skills/`, and leaves alone any file that is not one of its links and says so.

## Using a skill

Claude loads a skill when your request matches its description: "does this page follow the KDE HIG?", "review the finish-args of this Flatpak manifest", "clean up the merged branches". You can also call one by name: `/kde-compliance` (installed as a plugin, `/kde-compliance:kde-compliance`). The scripts need Python 3; `project-cleanup`, `parallel-issues` and `ci-optimization` also need `git` and `gh` (or `tea` for Forgejo); `delegate` needs Python 3.11 or later and `opencode` with `bwrap` or `codex` (its [README](claude-skills/delegate/README.md) covers the setup); `codex-delegate` needs the Codex CLI, and Node with the [Codex plugin](https://github.com/openai/codex-plugin-cc) for background runs; `claude-delegate` needs Claude Code on the `PATH`.

## Layout

- `skills/<name>/SKILL.md`: a skill for any agent, with its `references/`, `scripts/`, `templates/` and `tests/` beside it.
- `claude-skills/<name>/SKILL.md`: a skill for Claude Code only, laid out the same way.
- `codex-skills/<name>/SKILL.md`: a skill for Codex only, laid out the same way.
- `.claude-plugin/marketplace.json`: the plugin marketplace; a test checks that it lists every skill in `skills/` and `claude-skills/`, and none in `codex-skills/`.
- `scripts/test.sh`: every test, what CI runs.
- `AGENTS.md`: how to work in this repo, for people and agents.

## Contributing and security

Bugs, wrong or missing rules, and ideas go in the [issues](https://github.com/marcosfariasdevops/claude-dev-skills/issues); read [CONTRIBUTING.md](CONTRIBUTING.md) before a pull request. Security problems go through [SECURITY.md](SECURITY.md), never a public issue. Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence and credits

Code (scripts, tests, templates) is under the [GPL v3 or later](LICENSE). The skill text (`SKILL.md` and `references/`) is under [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt).

The compliance rules quote and summarise documentation by others: the [KDE Human Interface Guidelines](https://develop.kde.org/hig/) and KDE developer docs, the [GNOME Human Interface Guidelines](https://developer.gnome.org/hig/) and libadwaita docs, [Material Design 3](https://m3.material.io/), the [Flatpak](https://docs.flatpak.org/) and [Flathub](https://docs.flathub.org/) docs, and the Debian, Fedora and Arch packaging policies. Each rule names its source; the quoted text stays with its authors under its own licence. This project is not affiliated with or endorsed by any of them.
