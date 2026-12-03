# AGENTS.md

- What it is: {{description}}
- Read `docs/adr/` for why things are as they are; a change that contradicts an ADR needs a new ADR, not a silent edit. After adding one run `sh scripts/check/adr-index.sh > docs/adr/README.md`. Docs describe the present: no plans or write-ups of finished work in the tree (git history and issues keep them).
- Testing: `docs/testing.md`. Every tool runs with its full standard rule set and the tree holds zero findings. Fix a finding rather than suppress it; a suppression that cannot be avoided carries a `why:` comment.

<!-- standard:begin setup -->
- Setup, once per machine: `sh scripts/dev/setup.sh` installs `tea` (pinned) and a login for this forge, enables the hooks (`scripts/hooks`), builds the image `.forgejo/ci.Containerfile` describes and creates a toolbox from it. Every build, test and check runs in that box: `sh scripts/dev/box <command>` (no command: a shell). It is the CI job's image (with stages, one per frontend, the last one), so what passes in the box passes in CI. Don't install the repo's tooling on the host. A new tool goes in the Containerfile (with stages, the one that needs it), with the image tags in `.forgejo/workflows/ci.yml` bumped (they share one number); the next `scripts/dev/box` rebuilds the box.
<!-- standard:end setup -->
{{include:blocks/agents-stack.md}}
<!-- standard:begin git -->
- Git: file an issue first if there is none (`tea issues create`). Never commit to `dev` or `master`. Branch from `dev` as `<type>/<n>-<slug>` (`git switch -c feat/3-device-list origin/dev`; for parallel work a worktree: `git worktree add -b <branch> ../{{name}}.worktrees/<type>-<n>-<slug> origin/dev`, removed with `git worktree remove` once merged). The hooks hold the header to Conventional Commits and add `Refs #n` from the branch (commit-msg) and scan the staged change with gitleaks (pre-commit). Commit per step. Push and open a pull request into `dev` with `tea pulls create --base dev --head <branch> --title ... --description ...` (`Closes #n` in the body; a `WIP:` title while not ready). The merge happens on Forgejo (`tea pulls merge --style merge <n>`), not locally. On a conflict, merge `dev` into the branch; do not rebase a pushed branch. `dev` goes into `master` only by a pull request, when asked.
- CI is the gate: `.forgejo/workflows/ci.yml` runs on every pull request, in the box's image: the Conventional Commits lint over its commits (`scripts/check/commits.sh`), gitleaks over the same commits (over the whole history on a push to `dev` or `master`), `scripts/check/lint.sh` (ShellCheck, actionlint, zizmor, hadolint, codespell; the tools are in the box), `scripts/check/docs.sh` (links and backticked paths in the docs, the ADR index), then the stack's checks (skipped while the title starts with `WIP:`). A newer push cancels the running job. Read a job's log with `GET /api/v1/repos/<owner>/{{name}}/actions/runs/<run>/jobs`, then `/actions/jobs/<job>/logs`.
<!-- standard:end git -->
<!-- standard:begin standard -->
- This repo follows the project-setup standard (claude-toolkit, `skills/project-setup`, recorded in `.standard.toml`). The files under `scripts/` that the standard ships and every `standard:begin`/`standard:end` block are managed: change them in the skill and run its sync, not here. Everything else belongs to this repo.
<!-- standard:end standard -->
