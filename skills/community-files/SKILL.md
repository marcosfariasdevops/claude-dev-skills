---
name: community-files
description: Give a public repository its community files the way kanata-gui and usbguard-gui have them - CODE_OF_CONDUCT.md (Contributor Covenant 2.1), SECURITY.md (GitHub private vulnerability reporting, scope, supported versions), CONTRIBUTING.md, issue forms and a pull request template, a LICENSE, a README that links them, and the GitHub settings that go with them (private vulnerability reporting, description, topics, wiki, labels). Use when the user asks to organise a repo for the public, add a code of conduct, a security policy, contributing guidelines, issue or PR templates or a licence, to raise GitHub's community profile, or to bring a repo that moved to GitHub in line with the others. Not for the build, CI and scripts standard (project-setup does that).
---

# community-files

A public repo gets the same set of files and settings. `scripts/community.py` writes the files from `templates/` and checks a repo against the set. Paths below are relative to this skill's directory. The models are `~/Projects/kanata-gui` and `~/Projects/usbguard-gui`: read their versions of a file before writing the project's own parts of it.

## The set

| File | What | Project's own part |
| --- | --- | --- |
| `CODE_OF_CONDUCT.md` | Contributor Covenant 2.1, verbatim; reports go to the maintainer's GitHub profile or to GitHub | none: never reword it |
| `SECURITY.md` | Private vulnerability reporting, what to send, credit, the answer time, scope, the upstream's security page, supported versions | what the project can touch, the scope list, the upstream; a "Verifying a release" section when releases are signed |
| `CONTRIBUTING.md` | Issues first, the docs to read, build and check commands, commits and pull requests into `dev`, licence | the docs to read, the commands, extra sections (translations, REUSE) the repo needs |
| `.github/ISSUE_TEMPLATE/bug_report.yml` | Bug form, label `bug` | the steps placeholder, where to read the version, the system fields, how to get a log and what private data it can show; dropdowns where the answer is one of a few (install source, a service's state) |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | Problem, idea, workaround; label `enhancement` | the workaround example |
| `.github/ISSUE_TEMPLATE/config.yml` | Blank issues off, the security link | a link to the upstream's issues when the project drives one |
| `.github/pull_request_template.md` | `Closes #`, how it was tested | the gate command, project checks (a translation, a manual try) |
| `LICENSE` | The licence's text from GitHub's API, so GitHub detects it | the licence is the user's choice: ask, recommending the one the user's other projects use (GPL-3.0-or-later) |
| `README.md` | A public README: what it is, status, install, build from source, docs, "Contributing and security", licence and credits | all of it; `community.py` only checks it links the four files |

Settings, on GitHub: private vulnerability reporting on (every SECURITY.md and form links to it), a description, topics, the wiki off (docs live in the repo), the `bug` and `enhancement` labels (the forms set them), and a homepage when the project has a page.

## Steps

1. **Read.** The repo's `AGENTS.md`, `README.md`, the build and test commands, CI, what the program touches (root helpers, polkit, network, user data, an upstream it drives), how it is released. Then the models' versions of each file. Ask the user only what the repo cannot tell: the licence when there is none, the homepage. Done when every "project's own part" above has an answer.
2. **Branch.** Follow the repo's git rules: an issue (`docs: community files and a public README`), a worktree off `dev`.
3. **Write the templates.**

   ```sh
   python3 scripts/community.py new <repo> --title "<Display Name>" --license <SPDX|none> [--maintainer <login>] [--default-branch main]
   ```

   It writes only what is missing and says what it kept. Owner and repo come from the github.com `origin`. An existing file is the project's: compare it with the set and add what it lacks by hand.
4. **Fill in the project's parts.** Every `TODO(community)` marker, in the voice of the models: plain sentences, concrete names (the helper's binary, the polkit action, the env var), no marketing. Add what the template lacks and the project needs. Set the licence in the build metadata too (`license = "GPL-3.0-or-later"` in `pyproject.toml`, `Cargo.toml`). Rewrite the README for a stranger, with a "Contributing and security" section linking the files. Commit per step: the files, the README.
5. **Check.** `python3 scripts/community.py check <repo>` until it prints nothing. It finds missing files, unfilled markers, links to a sibling repo left from a copy, and README lines that do not link the files.
6. **Pull request** into `dev` by the repo's rules; CI is the gate.
7. **Settings.** `python3 scripts/community.py check <repo> --forge` prints each setting that is off with the command that fixes it. These change a public repo: run them when the user asked to apply the skill, and say which ran. GitHub reads the community files and the licence from the default branch, so the community profile (`gh api repos/<o>/<r>/community/profile`) reaches 100% only after `dev` reaches `main`; say so instead of merging into `main` unasked.

## Stopping

Stop and ask when the licence is unknown, when an existing file contradicts the set (a different code of conduct, a security contact by email), or when the repo is private (the set is for public repos).
