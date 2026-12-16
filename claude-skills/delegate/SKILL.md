---
name: delegate
description: Hand bounded coding work from Claude Code to an implementer engine, OpenCode (free or subscription models, picked per tier by a routing profile) or OpenAI Codex, so Claude plans and decides while the engine explores, implements, runs the check, fixes its own failures, gets reviewed in a fresh session and commits with AI trailers, held to a file scope, in the foreground or as background jobs and batches, with a compact result back and every run recorded in a ledger for comparing models. Use for /delegate, or when the user wants Claude as planner or orchestrator and another agent as implementer, asks to "delegate this", "send this to OpenCode", "send this to Codex", "let Codex implement it", or to split work between Claude and a cheaper or free model by difficulty. Not for a change about as short as its spec, UI finished by looking at screenshots, or a second opinion on a diff (use /codex:review or /codex:adversarial-review).
---

# delegate

`/delegate <task>` (or "delegate this"): Claude manages the work; an engine does it. Claude settles requirements, design and anything the user must decide; the engine explores, implements, runs the check, fixes what fails and reports in a few lines. Claude does not read code, diffs or logs the result does not point to. Paths below are relative to this skill's directory. Needs Python 3.11 or later and `opencode` with `bwrap` (the default engine) or `codex`. Details: `references/engines.md` (engines, tiers, routing profiles, scope), `references/running.md` (every flag, the failure loop, jobs, contracts, batches, review, commit), `references/measuring.md` (ledger, artifacts, stats).

## When to delegate

A unit costs Claude its handoff, the result it reads and any decision it comes back with; it saves the code, the exploration and the fix rounds Claude does not do. It pays when the code is many times the handoff (about ten times or more), the done-when check is a command, and nothing visual has to be iterated on. A change about as long as its spec (a constant, a string, a fix whose line is known) is Claude's to write; UI finished by looking at screenshots gets an engine draft at most. The `lever` column of `python3 scripts/ledger.py list` shows what past units paid; the readings behind this are in `references/benchmarks.md`.

## Tiers

| Tier | Task |
| --- | --- |
| `easy` | Mechanical and spelled out, repeated across files: a rename, a format, an API swap. |
| `medium` | One module, behaviour and interface given, tests exist or are named: a feature slice, a bug with a known cause. |
| `hard` | Several modules, concurrency, data migration, security, a public API, or a costly wrong step, with design and cause settled by Claude. Reviewed in a fresh session by default. |

Pick the lowest tier that fits every line; one doubt moves it up. A task with no command to check it, or with its cause unknown, is not ready: plan, diagnose or split it first. The models per tier come from the routing profile in `~/.config/delegate/routing.toml` (`free`, `go`, `go-plus` or any other; copy `templates/routing.toml`), else from built-in free OpenCode models; `python3 scripts/delegate.py --show-tiers` prints what is in effect.

## Steps

1. **Rules.** Read `AGENTS.md`, `CLAUDE.md` and the user's instructions for branches, worktrees, commit format and the gate. Engines read `AGENTS.md` themselves; a handoff repeats only what they would miss.
2. **Explore by delegation.** Do not read the code to plan it. Fill `templates/explore.md` and run it with `--explore`: a read-only run that answers with a short fixed report (files, symbols, risks, questions, a check command) and keeps its session.
3. **Plan and split.** From the report, settle the questions and cut the work into units one run can finish, each with a tier, write and read paths, and a check command. Design, cross-module contracts and user decisions stay with Claude.
4. **Worktree and handoff.** A writing unit gets its own worktree and branch, made as the repo's rules say. Fill `templates/handoff.md`: goal, scope, interface, done-when check, edge cases spelled out (the boundary of every match or route, empty and error states, an accessible name for every new control), rules, report. Several units, or work that should go on while you are away: write `templates/unit.toml` contracts instead, with `depends_on`.
5. **Run.** One unit: `python3 scripts/delegate.py <tier> --prompt-file <handoff> --cwd <worktree> --write <path>... [--read <path>...] --check "<cmd>" [--continue <explore id>] [--commit "<subject>" --commit-body "Refs #n"]`, or `--unit <contract>`; several: `--batch <dir> [--parallel N]`. Anything likely over two minutes: add `--submit`, then run `--wait <job>` in a background shell and tell the user what runs; Claude Code reports when it returns, so do not poll. The run fixes failed checks in the same session, retries transient errors, falls back to the profile's next model, resumes after a timeout, reviews `hard` units in a fresh session, and commits a passed unit on its branch with `AI-*` trailers.
6. **Read the result.** It is a few lines; act on its status:

   | Status | Exit | Do |
   | --- | --- | --- |
   | `passed`, `unchecked` | 0 | Accept. Glance at the changed files; open the diff (`ledger.py show <id> --diff`) only for security, stored data or a public API. |
   | `check_failed`, `no_progress` | 5 | Decide: a small fix Claude writes (commit with `--trailers <id>` lines and `Fixes-Delegation`), a sharper handoff, or one tier up (`on_fail = "next-tier"` does it once per tier). |
   | `review_failed` | 7 | Read the blocking findings in the result; same choices. |
   | `scope_breach` | 4 | The unit needs another scope or a split: a planning decision. |
   | `engine_error`, `timeout` | other, 124 | Limits and network were already retried; switch profile or engine, or wait. |
   | commit not made | 6 | Passed, but on a protected branch or a hook failed: the result says which. |

7. **Report.** Per unit: tier, model, status, commit, anything that still needs a person. Open pull requests as the rules say.

## Rules

- Never hand an engine a decision the user has not made, credentials, or a push, merge or release.
- One unit, one worktree, one engine session at a time. Do not let two runs write the same files.
- Do not send an engine anything the user asked to keep private beyond what the repo already holds; a private repository stays on zero-retention models.
- Committing `.agent-delegate/handoffs/<sha256>.md` with the unit is expected, not a leak: with the ledger line it lets `--replay` and `compare` rerun the task from any checkout. Only `runs/` is ignored. Do not add `handoffs/` to a .gitignore or drop the file from the commit; a handoff the repository must not publish runs with `--no-handoff`, decided before the run.
- An engine's report is a claim; the guard, the check, the review and the diff are the evidence.
