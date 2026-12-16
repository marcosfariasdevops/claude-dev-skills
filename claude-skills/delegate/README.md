# delegate

A Claude Code skill that splits coding work between a planner and an implementer. Claude settles the requirements and the design, cuts the work into units and writes a short handoff for each one. An implementer engine does the rest: [OpenCode](https://opencode.ai) on free or subscription models, or [OpenAI Codex](https://github.com/openai/codex). The engine explores the code, implements, runs the unit's check, fixes its own failures, gets reviewed in a fresh session when the unit is risky and commits on the unit's branch. Claude gets a few lines back.

The aim is to spend the planner's tokens on decisions, not on reading code and fixing typos. Every run is recorded in a ledger in the repository, so you can see which models and tiers pay off.

This page is for people. Agents load [SKILL.md](SKILL.md), which holds the workflow, and the files in [references/](references/) hold the details.

## Requirements

- Claude Code. The skill orchestrates from a Claude Code session.
- Python 3.11 or later. The scripts use only the standard library.
- Git. Each writing unit runs in its own worktree and branch.
- One engine, or both:
  - **OpenCode** (the default engine): `opencode` and [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) on `PATH`, and an OpenCode account logged in. Bubblewrap is the sandbox that holds the engine to the unit's files. It is Linux only.
  - **Codex**: `codex` on `PATH` and logged in, for example with a ChatGPT plan. Codex background runs (`--background`) also need Node and the [Codex plugin for Claude Code](https://github.com/openai/codex-plugin-cc).

## Install

From the plugin marketplace:

```
/plugin marketplace add marcosfariasdevops/claude-dev-skills#main
/plugin install delegate@claude-dev-skills
```

It is also part of the `repo-workflow` bundle. From a clone, `sh scripts/install.sh` links it into `~/.claude/skills/`. See the [repository README](../../README.md#install) for both.

## First-time setup

Run these from the skill's folder (`claude-skills/delegate` in a clone, or wherever the plugin put it).

1. Check the tools:

   ```sh
   python3 --version        # 3.11 or later
   opencode --version
   bwrap --version
   codex --version          # only if you will use Codex
   ```

2. Log in to the engines you will use:

   ```sh
   opencode auth login      # opencode auth list shows what is stored
   codex login              # codex login status checks it
   ```

3. See which model each tier gets, and which free models your OpenCode account has today:

   ```sh
   python3 scripts/delegate.py --show-tiers
   python3 scripts/delegate.py --show-models
   ```

That is all the setup the skill needs. With no further setup it runs on the free OpenCode models built into the script. They are zero-retention models chosen from the readings in [references/benchmarks.md](references/benchmarks.md), so no run spends money.

### Optional: a routing profile

A routing profile picks the models for each tier from what you subscribe to, such as OpenCode Go or a ChatGPT plan through Codex. Each tier takes an ordered list of models; the ones after the first are fallbacks for when it is used up or keeps failing.

```sh
mkdir -p ~/.config/delegate
cp templates/routing.toml ~/.config/delegate/routing.toml
```

Then edit the file:

- `active` picks the profile: `free`, `go`, `go-plus`, `codex` or one you add. `--plan <profile>` or `$DELEGATE_PLAN` overrides it for a run.
- Replace each `<model>` placeholder with a name from `opencode models`. A profile that still has placeholders is refused.
- A provider with `billing = "metered"` (billed per token) is refused unless you pass `--allow-paid`.
- `[identities."<provider>"]` adds a `Co-authored-by` trailer to that provider's commits. Leave it out to name the model only in the `AI-Model` trailer.

Run `--show-tiers` again to check what the profile resolves to. [references/engines.md](references/engines.md) covers profiles, the tiers file (`~/.config/delegate/tiers.json`) and the environment variables (`DELEGATE_ROUTING`, `DELEGATE_ENGINE`, `DELEGATE_TIERS`, `DELEGATE_ORCHESTRATOR`).

## Using it

In a Claude Code session, inside a git repository:

```
/delegate add a --since flag to the export command, with tests
```

Asking in plain words works too: "delegate this", "send this to OpenCode", "let Codex implement it". Claude then:

1. Reads the repository's rules (`AGENTS.md`, `CLAUDE.md`) for branches, commits and the gate.
2. Sends a read-only exploration to the engine, which answers with a short report: the files, symbols, risks, open questions and a check command.
3. Settles the open questions with you and splits the work into units. Each unit gets a tier, the paths it may write and read, and a check command.
4. Makes a worktree and branch for each unit and writes its handoff.
5. Runs the engine. Units likely to take more than two minutes go to the background, and Claude tells you what is running.
6. Reads the result and acts on it: it accepts the unit, writes a small fix itself, sharpens the handoff, or moves the unit one tier up.
7. Reports each unit's tier, model, status and commit, and opens pull requests as the repository's rules say.

### Tiers

| Tier | Work |
| --- | --- |
| `easy` | Mechanical and spelled out, repeated across files: a rename, a format, an API swap. |
| `medium` | One module with its behaviour and interface given, and tests that exist or are named. |
| `hard` | Several modules, concurrency, migrations, security or a public API, with the design settled by Claude. A fresh session reviews these units by default. |

### When it pays

Delegating pays when the code to write is many times longer than the handoff (roughly ten times or more) and a command can tell whether the unit is done. Claude writes the change itself when it is about as short as its description, and UI finished by looking at screenshots gets an engine draft at most. A task with no check command, or a bug with an unknown cause, has to be planned or diagnosed before it can be delegated.

### What the engine is held to

- **File scope.** OpenCode runs inside bubblewrap, so only the unit's write paths are writable. Codex runs with a permission profile that does the same. Paths outside the scope are hidden from reads as well. A change outside the scope fails the unit.
- **No git access.** The engine cannot write `.git`, so it cannot commit, push or merge. The script commits a passed unit itself: on its own branch only (never `main`, `master` or `dev`), as you, with `AI-*` trailers.
- **Free models first.** On OpenCode, paid models are refused unless a routing profile marks them as a subscription or you pass `--allow-paid`.

## Running it by hand

Claude normally runs the script, but you can run it yourself:

```sh
python3 scripts/delegate.py medium --prompt-file handoff.md --cwd ../repo.worktrees/feat-42 \
  --write src/export --read src/cli --check "python3 -m pytest tests/test_export.py" \
  --commit "feat(export): add --since" --commit-body "Refs #42"
```

The templates in [templates/](templates/) are the starting points: `explore.md` and `handoff.md` for prompts, `unit.toml` for a contract that a batch can run with dependencies. [references/running.md](references/running.md) lists every flag, background jobs (`--submit`, `--wait`, `--jobs`), batches and the exit codes.

## Measuring

```sh
python3 scripts/ledger.py list           # every run; "lever" = code written per character of handoff
python3 scripts/ledger.py stats          # per engine, model and tier: passed, first-round passes, sent back
python3 scripts/ledger.py show <id> --diff
python3 scripts/history.py stats         # joins the ledger with git history: reverts, fixes, cost per passed unit
```

The ledger lives in `.agent-delegate/ledger.jsonl` in the repository you delegate in, and each run's artifacts in `.agent-delegate/runs/` (ignored by git). [references/measuring.md](references/measuring.md) explains the fields, `--replay` and `claude_usage.py`.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `bwrap` not found | Install bubblewrap from your distribution's packages. `--no-sandbox` runs without it, held only by the check after the run. |
| A tier's model fails with the engine's own error | The free model list changes. Check `--show-models` and override the tier in `~/.config/delegate/tiers.json` or your routing profile. |
| A profile is refused | It still has `<model>` placeholders, or a metered provider without `--allow-paid`. |
| `engine_error` or `timeout` | Rate limits and lost connections were already retried and fallbacks tried. Wait, switch the profile or switch the engine. |
| Exit 6, commit not made | The unit passed, but it ran on a protected branch or a hook failed; the result says which. |

## Files

- [SKILL.md](SKILL.md): the workflow the agent follows.
- [references/](references/): engines, tiers and scope; running; measuring; benchmark readings.
- [scripts/](scripts/): `delegate.py` (runs units), `ledger.py` and `history.py` (reading the record), `jobs.py`, `scope.py`, `claude_usage.py`.
- [templates/](templates/): handoff, exploration, unit contract and routing profile.
- [tests/](tests/): `python3 -m unittest discover -s tests -t tests`.

## Licence

The scripts, tests and templates are under GPL-3.0-or-later; this text, `SKILL.md` and `references/` under CC-BY-SA-4.0. See the [repository README](../../README.md#licence-and-credits).
