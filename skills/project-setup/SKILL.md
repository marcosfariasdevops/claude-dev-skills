---
name: project-setup
description: Set up a new repository to one standard, or bring an existing one back to it - organized scripts/ (dev, check, ci, hooks), a dev box (a toolbox built from the CI job's own image, so no tooling on the host), Conventional Commits hooks, Forgejo CI, AGENTS.md, ADRs and docs/testing.md, plus a stack profile (rust-kirigami for now). Use when the user starts a new project or repo ("create a new project", "set up the repo", "scaffold"), asks to standardise, align or update a repo's tooling, scripts, hooks or CI to the standard, or changes the standard itself and wants it rolled out ("sync the standard", "update all projects"). Not for KMP/Gradle repos like tyba, which keep their own setup.
---

# project-setup

One standard for every repo: the same `scripts/` layout, the same dev box, the same hooks and CI shape, the same docs. `scripts/project.py` writes it into a repo (`new`), reports where a repo drifted (`check`) and puts it back (`sync`). Paths below are relative to this skill's directory.

## What a repo gets

| Path | Owner | What |
| --- | --- | --- |
| `scripts/dev/setup.sh`, `scripts/dev/box` | standard | Once per machine: tea and its login, hooks, the image, the toolbox. `box <cmd>` runs a command in the toolbox |
| `scripts/check/*` | standard | Conventional Commits, lint of the repo's own shell scripts, workflows, Containerfiles and spelling (`lint.sh`), docs links and paths, the ADR index, the stack's gate (`rust.sh`) |
| `scripts/ci/image.sh`, `scripts/hooks/*` | standard | Builds the one image CI and the box share; commit-msg and pre-commit (gitleaks) |
| `scripts/ci/target.sh` (rust-kirigami) | standard | A CI job's own build directory on the runner's cache volume, linked to `/ci-target`, and the pruning of unused ones |
| `.forgejo/ci.Containerfile`, `.forgejo/workflows/ci.yml` | repo, with standard blocks | The image and the pull request pipeline |
| `AGENTS.md`, `README.md`, `scripts/README.md` | repo, with standard blocks | Agent rules and the workflow; the project's own lines stay its own |
| `.forgejo/zizmor.yml` | repo, with a standard block | zizmor's config for the Forgejo workflows alone: no `permissions:` audit, since Forgejo ignores the key and warns on every job |
| `docs/adr/`, `docs/testing.md`, source tree | repo | Seeded once: ADR 0001 (dev box), 0002 (stack), the test guide, a buildable skeleton |
| `.standard.toml` | repo | Profile and values, the frontends and the blocks the repo owns; `sync` renders from it |

**Managed** means `sync` overwrites it: every file the standard ships under `scripts/` except `scripts/README.md`, and every `standard:begin <name>` ... `standard:end <name>` block in any file, except the blocks `.standard.toml` lists in `own`. Everything else is the repo's after `new`: `sync` writes a missing file back only when it is managed or has blocks, so a seeded file the repo deleted or moved (`crates/app`) stays gone. A repo-specific script goes in `scripts/` under a name the standard does not ship.

Profiles: `python3 scripts/project.py profiles`. `rust-kirigami`: a Cargo workspace, `crates/core` (plain Rust, no Qt, the tests) and `crates/app` (CXX-Qt bridges, QML/Kirigami UI), clippy `all` + `pedantic` as errors, qmllint.

## New repo

1. Create the repo on the forge (`tea repos create --owner <org> --name <name> --description ...`), clone it to `~/Projects/<name>`, `git switch -c master` if it is empty.
2. `python3 scripts/project.py new ~/Projects/<name> --profile rust-kirigami --name <name> --title <Title> --app-id <reverse.dns.AppName> --description "<one line>"`. It refuses files that already exist; move them away first.
3. Fill in what only the project knows: the "What it is" line and any project rules in `AGENTS.md` (outside the blocks), the README intro, the tool's packages in the Containerfile below the standard blocks (bump the image tag in `ci.yml`).
4. `sh scripts/dev/setup.sh` (the first image build takes minutes: run it in the background and tell the user), then `sh scripts/dev/box sh scripts/check/<stack>.sh` must pass. For rust-kirigami, `sh scripts/dev/box cargo generate-lockfile` first and commit `Cargo.lock`.
5. The first commit (`chore: scaffold ...`) goes to `master`, then `git push -u origin master` and `git push origin master:dev`. From here on the repo's `AGENTS.md` git rules apply.

## Existing repo

- `python3 scripts/project.py check <repo>` lists each drift: `missing <path>`, `changed <path>` (a managed file), `not executable <path>`, `block <names> in <path>`. Exit 1 when there is any, 2 on a setup error.
- To fix it, follow the repo's git rules (issue, branch, pull request), run `python3 scripts/project.py sync <repo>`, read `git diff`, run the stack's check in the box, commit `chore: sync the project-setup standard`.
- A block whose text is the repo's (its own crates in `stack`, a script of its own in `table`) goes in `.standard.toml` as `own = ["AGENTS.md:stack", "scripts/README.md:table"]`: `check` and `sync` leave it as it is, or missing. An entry the standard does not ship is an error. An owned block stops following the standard, so when the standard changes that block, carry the change over by hand.
- A repo with no `.standard.toml` was never set up: move the conflicting files aside, run `new`, then carry the project's content back into the seeded files by hand.

## Frontends

`new` writes one image and one UI crate (`crates/app`). A repo whose UI grew into toolkit frontends over toolkit-free shared crates (one `crates/frontend-<toolkit>` each; a profile's `frontends` in `profile.toml` says which it knows) lists them in `.standard.toml`, as `frontends = ["kde"]`. Then:

- `rust.sh shared`, the `rust-steps` block, checks every crate but those; with no `frontends` it is the whole workspace. `rust.sh <toolkit>` checks one frontend's crate.
- `image.sh` builds each stage `ci.yml` names as `localhost/<name>-ci-<stage>:<n>` (`--target <stage>`), then the last stage as the box's `localhost/<name>-ci:<n>`; every tag carries the same `<n>`.
- The split itself is the repo's, outside the blocks: the Containerfile's stages (`base` holds the `base` and `rust` blocks, `FROM base AS kde` the `kirigami` block, a last `FROM kde AS box`), and a CI job per frontend in its stage's image, with the `rust-env` values (its own `TARGET_DIR` suffix), a target step and a rust step that takes the same `flock -o` and `touch` as `rust-steps` and runs `rust.sh <toolkit>`. Its `AGENTS.md` `stack` block names its own crates, so it goes in `own`.

## Changing the standard

The standard lives here, so a change is a claude-dev-skills pull request, then a rollout:

1. Edit `templates/base/` (every profile) or `templates/<profile>/`. A profile file replaces base's at the same path; `blocks/<file>` are only included (`{{include:blocks/<file>}}`), and `{{value}}` takes `name`, `title`, `app_id`, `description`, `date`, `crate` (the name with `_`), `qml_uri` or `qml_path`. Managed files take no values, so they are byte-identical across repos.
   To rename or split a block, list the old name in the profile's `retired_blocks` (`profile.toml`): `sync` removes it and puts the new blocks where it was.
2. Add or adjust a test in `tests/test_project.py`; run `python3 -m unittest discover -s tests -t tests`.
3. Roll out: find the repos with `ls ~/Projects/*/.standard.toml`, then per repo a branch, `sync`, the stack check in the box, a pull request. When `sync` changes `.forgejo/ci.Containerfile` it bumps the one number of every `localhost/<name>-ci[-<stage>]` tag in `.forgejo/workflows/` (`image tag <n> in <path>`); build the images on the runner's host (`scripts/ci/image.sh`) before that pull request merges.

A new profile is a new `templates/<profile>/` with `profile.toml` (`description`; optional `frontends`, `retired_blocks`), the `blocks/` that base includes (`agents-stack.md`, `readme-stack.md`, `scripts-checks.md`, `scripts-ci.md`, `containerfile`, `ci-env.yml`, `ci-steps.yml`), its gate in `scripts/check/`, `docs/adr/0002-stack.md`, `docs/testing.md` and the source skeleton. Prove it with `new` into a scratch repo and the gate in the box before using it on a real one.

## Gotchas

- `lint.sh` fails on a missing tool instead of skipping it, so a Containerfile that lost one of ShellCheck, hadolint, codespell, actionlint or zizmor fails the gate. The base image is pinned by digest; to take a newer one, read the digest with `skopeo inspect --format '{{.Digest}}' docker://registry.fedoraproject.org/fedora-toolbox:45` and bump the image tag in each repo. A repo keeps its codespell words in `.codespell-ignore`, and its runner labels for actionlint in `.github/actionlint.yaml`.
- The local Forgejo runner takes `localhost/<name>-ci:<n>` from this host's podman: build the image (`setup.sh` or `scripts/ci/image.sh`) before the first pull request, or CI cannot start.
- `scripts/dev/box` resets `PATH` to the image's, so a rustup or other host toolchain in `~/.cargo/bin` does not shadow the box's. `toolbox enter` (no command) keeps your shell's `PATH`.
- CI runs pull requests side by side (rust-kirigami): each job builds in `/ci-cache/<name>/target/<pr-n or branch>-<job>` (`TARGET_DIR`), which `scripts/ci/target.sh` links to `/ci-target`, through sccache (`/ci-cache/<name>/sccache`, its server on a socket in the job's container). The cargo command sets `CARGO_TARGET_DIR=/ci-target` itself, since the runner's `runner.envs` wins over a job's `env:`, so every job has the same path and sccache's keys match across pull requests. Runs of one pull request share its directory, so each cargo step takes `flock -o <dir>.lock` and touches the tracked files: `-o` keeps the lock from the sccache server, which outlives the step and would hold it for its 10-minute idle timeout. `target.sh` removes directories unused for two days on every job; a repo with a schedule can also run `target.sh --prune /ci-cache/<name>/target`.
- A pull request stays `WIP:` until it is ready: the stack's steps skip it, so its pushes run only the quick checks.
