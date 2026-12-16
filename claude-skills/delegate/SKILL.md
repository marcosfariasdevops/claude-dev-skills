---
name: delegate
description: Hand bounded coding tasks from Claude Code to an implementer engine, OpenCode on its free models (the default) or OpenAI Codex, held to a file scope it may write and read, at a model picked from the task's tier (easy, medium, hard), with Claude planning, writing the handoff, and reviewing the result, and every run recorded in a ledger in the repository so the same task can be rerun with other settings and compared. Use for /delegate, or when the user wants Claude as planner or orchestrator and another agent as implementer, asks to "delegate this", "send this to OpenCode", "send this to Codex", "let Codex implement it", or to split work between Claude and a cheaper or free model by difficulty. Not for a change about as short as its spec, UI finished by looking at screenshots, or a second opinion on a diff (use /codex:review or /codex:adversarial-review).
---

# delegate

`/delegate <task>` (or "delegate this"): Claude plans, writes the handoff and reviews; an engine writes the code. The engine is the implementer only: reasoning, design and diagnosis stay with Claude, so a hard task reaches it as an implementation plan, not as an open question. Paths below are relative to this skill's directory. Needs Python 3.11 or later and one engine:

| Engine | Runs | Needs | Models |
| --- | --- | --- | --- |
| `opencode` (default; `--engine opencode`, or `DELEGATE_ENGINE`) | `opencode run --standalone --format json` inside bubblewrap | `opencode` and `bwrap` on `PATH`, OpenCode logged in | Only the free models of the OpenCode account, so a run spends no quota that costs money. `--show-models` lists them; any other model is refused unless `--allow-paid`. |
| `codex` (`--engine codex`) | `codex exec` with a permission profile | `codex` on `PATH`, logged in; `--background` also needs the Codex plugin (`openai/codex-plugin-cc`, `/codex:setup`) and Node | The tier's Codex model and effort; no tier uses Codex's top reasoning model. |

Free models are weaker than a paid implementer. Keep the handoff narrow, name the check, and expect to escalate. The free list rotates; `--show-models` shows what exists today, and a tier whose model is gone fails with the engine's own error: override it in the tiers file.

## When to delegate

A delegated unit costs Claude the handoff, the round trips to run it, and the review of its diff; it saves only the code Claude does not write. It pays when all three hold:

- The code is many times the handoff, about ten times or more: a migration across many files, a new test suite, a repetitive refactor.
- The done-when check is a command, not a look.
- Nothing visual has to be iterated on.

It does not pay for a change about as long as its spec (a constant, a string, a short fix whose line is known): writing the handoff costs what writing the code would, so Claude writes it. Nor for UI that is finished by looking at screenshots: the engine writes a first draft, and the look-and-fix loop stays with Claude. The `lever` column of `python3 scripts/ledger.py list` shows what past units paid: a unit near 1x would have cost less written directly. The readings behind this are in `references/benchmarks.md`.

## Tiers

| Tier | Task | Default model (OpenCode), model and effort (Codex) |
| --- | --- | --- |
| `easy` | Mechanical, the change is spelled out and repeats: a rename, a format or an API swap across many files, the same edit applied many times. (One string, one constant, one fix with its line known is shorter written than specified: Claude writes it.) | OpenCode `opencode/hy4-flash-free`; Codex `gpt-6.2-sol`, `low` |
| `medium` | One module, the behaviour and interface are given, tests exist or are named: a feature slice, a bug with a known cause, a refactor inside a module. | OpenCode `opencode/deepseek-v4.1-flash-free`; Codex `gpt-6.2-sol`, `medium` |
| `hard` | Several modules, concurrency, data migration, security, a public API, or a change where a wrong step is costly to undo, with its design and cause already settled by Claude. | OpenCode `opencode/deepseek-v4.1-flash-free`; Codex `gpt-6.2-sol`, `high` |

**Routing profiles.** Which models a tier gets depends on what the user subscribes to, so the table can come from a routing file instead: `~/.config/delegate/routing.toml` (or `$DELEGATE_ROUTING`), copied from `templates/routing.toml`. Providers name the engine that runs their models and how they bill: `free`, `flat` (a subscription with a usage limit, such as OpenCode Go or a ChatGPT plan) or `metered` (per token, refused unless `--allow-paid`). Profiles (`free`, `go`, `go-plus`, or any other name) map each tier, and `explore`, to an ordered list of `"provider:model"` entries (`{provider, model, effort}` for Codex): the first runs, the rest are its fallbacks, all on one engine. The profile is `--plan`, else `$DELEGATE_PLAN`, else the file's `active`; the run takes its engine from the tier, and the ledger records the profile and the provider. A provider from another company is a few lines in this file when an existing engine can run it. Model names go in only once the account lists them (`opencode models`); the sample's `<model>` placeholders are refused until filled in. With no routing file, or with `--tiers`, the table below and the tiers file apply as before.

Pick the lowest tier that fits every line of the row; one doubt moves it up. A task too vague to write a done-when check for, or whose cause is still unknown, is not ready to delegate: Claude plans or diagnoses it first, or splits it.

The defaults come from the benchmark readings in `references/benchmarks.md`; recheck them there when a new model ships, and add the new readings as a dated section. Model names change: `python3 scripts/delegate.py --show-tiers [--engine <e>]` prints the table in effect. Override a tier per engine in `~/.config/delegate/tiers.json` (or `$DELEGATE_TIERS`, or `--tiers`), for example `{"opencode": {"hard": {"model": "opencode/<free-model>"}}, "codex": {"hard": {"model": "<model>", "effort": "xhigh"}}}` (a file without engine keys is Codex's, as before); keep every tier on an implementation model. The OpenCode tiers take no effort. The OpenCode defaults are zero-retention models only, chosen from the readings in `references/benchmarks.md`: several free models keep or train on what they receive, so they stay out of the defaults, and a private repository should not override them with those. Efforts: `low`, `medium`, `high`, `xhigh`, `max`; `ultra` (hands work on to sub-agents) and `persistent` (open-ended runs) are refused, since a delegated unit is bounded. `~/.codex/models_cache.json` lists the models the account has.

## Scope, check and ledger

A writing unit should get a scope: the paths it may write and the paths it may read besides them, directories or files relative to the repository root. Give them inline (`--write <path>`, `--read <path>`, both repeatable) or by name (`--scope <name>`) from `.agent-scopes.toml` at the repository root:

```toml
[scope.android]
write = ["androidApp"]
read = ["sharedLogic", "sharedUI"]
check = "./gradlew :androidApp:compileDebugKotlin --offline -q"
```

The scope is enforced, not only asked for: the handoff states it, and the run also holds the engine to it. For OpenCode, whose v2 permission rules were not applied in tests, the run is wrapped in bubblewrap: the root is read-only, only the write paths (and existing build outputs) are writable, the read-blocked paths are masked, and OpenCode's own state directories stay writable. A write outside the scope fails inside the run, or lands in a mask and is lost; the model may still report it as done, so the diff is the evidence. `--no-sandbox` drops bubblewrap and leaves only the post-run guard; `--no-read-block` lifts the read limit. For Codex, a permission profile (`default_permissions`, `[permissions.delegate.filesystem]`) makes only the write paths writable in the worktree, at the OS level, `apply_patch` included. Every tracked path outside `write` and `read` is denied to reads as well, so a weaker model cannot wander through the repository; top-level files stay readable, and `--no-read-block` lifts the read limit. Build outputs that already exist next to a Gradle, Node, Cargo or Python manifest stay writable. No scope keeps the plain sandbox below.

Hiding files breaks builds, so the build does not run in the sandbox. With Codex, `--check <cmd>` (or the scope's `check`) offers the unit's check to Codex as the `run_check` tool, an MCP server that runs that one command outside the sandbox, with no arguments from the model, and returns its exit code and last lines. Name it in the handoff as the way to verify the unit, not as a way around the scope: a model told it bypasses a limit refuses it. OpenCode has no such tool: its unit is checked after each round, outside the sandbox.

After each round the script checks the result: a change outside `write` fails the unit (exit 4), and the check runs outside the sandbox. A failed check goes back to the same engine session with the filtered check output (error lines and the last lines), for up to `--max-attempts` rounds (3 by default, the first run included); the loop stops early when the same failure comes back twice. A check still failing after that exits 5. Changes already uncommitted before the run do not count unless the run touches them again.

Every foreground run is recorded in `.agent-delegate/ledger.jsonl` in the repository: harness, model, effort, scope, read block, base commit, the handoff's hash, tokens, time, tool calls, and the guard's and the check's verdicts, and the run's size: the handoff's characters against the lines and characters the run wrote. `ledger.py list` shows their ratio as `lever`, the characters of code written per character of handoff. The handoff itself is kept in `.agent-delegate/handoffs/<sha256>.md` (`--no-handoff` records the run without it; the repository may be public). Commit both with the unit. To compare settings on the same task:

```sh
python3 scripts/delegate.py --replay <id> [--model <m>] [--effort <e>] [--no-read-block] [--setup "npm ci"]
python3 scripts/ledger.py compare <id>
python3 scripts/ledger.py list
python3 scripts/ledger.py stats
```

`stats` groups the runs by engine, model and tier: units, passed, passed on the first round, sent back to Claude, mean rounds. `python3 scripts/claude_usage.py --since <start> [--until <end>]` estimates what the orchestrating session itself spent in that window, from its Claude Code transcript and its subagents, and divides it by the units that passed: the figure to lower.

`--replay` runs the recorded handoff again in a temporary worktree at its base commit, with the top-level ignored files (`local.properties`, `.env.local`) copied in and `--setup` run first, and records the new run with `replay_of`. The other delegate skill writes the same ledger, so `compare` lines up both harnesses on one task.

## Steps

1. **Read the repo's rules.** `AGENTS.md`, `CLAUDE.md`, the user's global instructions: branches and worktrees, commit format and trailers, what must not run locally, the gate. Codex and OpenCode read `AGENTS.md` themselves; the handoff repeats only what it would miss (`CLAUDE.md`-only rules, the user's instructions). Done when you know where the work goes and how it is committed.

2. **Explore by delegation, then plan and split.** Do not read the code to plan it when an engine can: copy `templates/explore.md` to the scratchpad, write the question and the task it prepares, and run it with `--explore` (step 5). The run is read-only and answers with a short report in a fixed shape (summary, files, symbols, risks, questions, a check command; Codex fills it through `--output-schema`), and its session is kept. Read the report, settle its questions, then break the work into units one engine run can finish, each with the paths it writes, the paths it needs to read, and a check that proves it done (a command, for `--check`). The unit that follows the exploration continues its session with `--continue <id>`, so the engine does not read the same code again. Keep design decisions, cross-module contracts and anything the user must decide on Claude's side. A unit that fails the test in "When to delegate" is Claude's to write, not the engine's. Done when every unit has a tier from the table, a scope and a done-when check, or is marked for Claude.

3. **Give each unit a worktree.** A unit that edits files runs in its own worktree on its own branch, made the way the repo's rules say, so parallel units and the user's checkout stay apart. Read-only units (diagnosis, research) can share one. Done when each writing unit has a path.

4. **Write the handoff.** Copy `templates/handoff.md` to the scratchpad and fill it in: goal, scope (the same write and read paths the run gets), interface, done-when check, edge cases, rules, what to report. Spell out the edge cases: a weaker model follows the spec closely and does not think past it. Name the boundary of every match or route (an exact match or a prefix, and what must not match: `#settings` and `#settings/<page>` but not `#settings-foo`), the empty and error states, and an accessible name for every new control. In a measured run both blocking bugs were gaps of this kind in the handoff, not errors of the engine. Done when someone with no access to this conversation could do the unit from the file alone.

   For more than one unit, or a unit that may run while you are away, write it as a contract instead of a command line: `templates/unit.toml` holds the tier, the handoff (a file, or inline), the scope, the check, the limits (`max_attempts`, `timeout`), `review`, `on_fail` (`stop`, or `next-tier`: one more run a tier up after a failed check or review, with the failure added to the handoff), `commit`, `continue` (another unit's id, to continue its session) and `depends_on`. `python3 scripts/delegate.py --unit <file>` runs it; flags beside it win. Static rules stay in `AGENTS.md` and the handoff points there instead of repeating them.

5. **Run.**

   ```sh
   python3 scripts/delegate.py <easy|medium|hard> --prompt-file <scratchpad>/<unit>.md --cwd <worktree> \
     [--engine opencode|codex] [--scope <name> | --write <path>... --read <path>...] [--check "<cmd>"] [--no-read-block] \
     [--model <m>] [--effort <e>] [--max-attempts <n>] [--read-only | --explore] [--continue <id>] [--json] [--full] [--no-ledger] [--no-handoff] [--background] [--dry-run]
   ```

   With `--engine opencode` (the default) this runs `opencode run --standalone --auto` on the tier's free model inside bubblewrap, and prints a short result. With `--engine codex` it runs `codex exec` with the tier's model and effort and `approval_policy="never"`. Writes are allowed unless `--read-only`. Without a scope the engine can write the worktree; with one, only its scope (the profile above). Either way it cannot write the repository's `.git`, so it cannot commit; it leaves its changes uncommitted. Codex also has no network; OpenCode needs it for the model. `--dry-run` prints the command. `--continue <id>` runs the handoff in the engine session of that ledger entry (same engine, and its tier and model unless given), so an implementation keeps what its exploration read. The result is a few lines: the status (`passed`, `unchecked`, or a reason it needs Claude: `check_failed`, `no_progress`, `scope_breach`, `timeout`, `engine_error`), the rounds, the check, the guard, the files changed with their line counts and the engine's error when it failed (a usage limit, a lost connection), and the first lines of the engine's report (`--full` prints all of it; an exploration prints its whole report).

The run gets past what a wait or another model can fix, so those failures do not come back to Claude. A round that runs past `--timeout` (1800 s by default) is stopped and resumed once to finish. A transient engine error (a rate limit, a 5xx, a lost connection) is retried up to `--max-retries` times (2), after the engine's own retry-after or 30 s, then 120 s; a wait longer than `--max-wait` (300 s) is not waited out. A used-up model (a free-usage or quota limit), or a transient error that outlasts its retries, moves to the tier's next `fallback` model in the tiers file (`{"opencode": {"medium": {"fallback": ["<model>", ...]}}}`; on OpenCode each must be free unless `--allow-paid`). A lost session restarts fresh with the handoff and the last failure. Anything else ends the run as `engine_error` with the engine's message. The engine events, the report, the check output and the diff stay in `.agent-delegate/runs/<id>/`, which git ignores; read one only when the result calls for it: `python3 scripts/ledger.py show <id> --diff` (or `--log`, `--check`, `--report`). Exit 4 means a change outside the scope, exit 5 a failed check. A unit likely to run over two minutes runs in a background shell of your own, so the ledger still gets its line; tell the user what runs. `--background` (Codex only) hands the unit to the Codex plugin instead (follow it with `/codex:status` and `/codex:result`): the plugin cannot take a permission profile (issue #76), so it refuses a scope and records nothing. Independent units can run at once, one worktree each. Done when every run finished or was stopped.

6. **Review.** The run reviews `hard` units itself (`--review auto`, the default; `always` for any unit, `never` to skip): once the check passes, a fresh read-only session, not the one that wrote the code, gets the handoff, the check and the diff and answers with a verdict and its blocking findings (Codex through `--output-schema`). Blocking findings go back to the implementing session once, the check runs again and so does the review; a review that still blocks ends as `review_failed` (exit 7) with the findings in the result. The `review` tier of a routing profile picks the reviewer's model; without one it is the unit's model. Start from the result: a `passed` unit with a clean guard and a passing review needs a glance at the changed files, not a second deep review. Read the diff (`ledger.py show <id> --diff`) when the result or the unit's risk calls for it: security, stored data, a public API. A review that costs more than the run says the unit should not have been delegated. Done when each unit is accepted or has a named failure.

7. **Escalate or fix.** The run has already fed failed checks back to the engine, so a unit that still fails needs a decision, not another identical round. A failed unit with a small, clear fix: Claude fixes it, or resumes the thread (Codex: `codex exec resume <session_id> "<fix>"`; OpenCode: `opencode run --standalone -s <session_id> "<fix>"`, both in the worktree, the id from the ledger entry). A unit that keeps failing on a free model can go to `--engine codex` before it goes back to Claude, if the user allows the spend. A unit that failed on understanding: rerun it fresh one tier up (`python3 scripts/delegate.py --next <tier>`) with the failure added to the handoff. Escalate once per tier; a `hard` unit that fails goes back to Claude. Done when every unit is accepted.

8. **Land and report.** Let the run commit: `--commit "<subject>" [--commit-body "Refs #n"] [--orchestrator <name>]` commits a unit that passed (or ran with no check), on its own branch only (never `main`, `master`, `dev` or a detached HEAD), with its changes, its ledger line and its handoff, as the user, with trailers taken from the run: `AI-Executor`, `AI-Model` (provider and model, one per model used), `AI-Orchestrator`, `AI-Delegation-ID`, `AI-Attempts`, `AI-Validation`, and `Co-authored-by` only for a model or provider with an email under `[identities."<provider or model>"]` in the routing file. `git interpret-trailers` adds them, so trailers already in the message stay and none repeats. Files the repository ignores (caches the check made) stay out. A commit made by hand (a fix Claude wrote, a squash) gets the same lines from `python3 scripts/delegate.py --trailers <id>`. Set the orchestrator once with `DELEGATE_ORCHESTRATOR` (for example `claude-code/opus`). Exit 6 means the unit passed but the commit was not made (a protected branch, a hook that failed); the result says why. Open pull requests as the rules say. Tell the user, per unit, the tier and model that did it, any escalation, and what still needs a person.

## Rules

- Never hand an engine a decision the user has not made, credentials, or a push, merge or release.
- One unit, one worktree, one engine thread. Do not let two runs write the same files.
- Do not send an engine anything the user asked to keep private beyond what the repo already holds.
