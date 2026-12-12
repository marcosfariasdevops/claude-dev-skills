---
name: codex-delegate
description: Hand bounded coding tasks from Claude Code to OpenAI Codex through the official Codex plugin, at a model and reasoning effort picked from the task's tier (easy, medium, hard), with Claude planning, writing the handoff, and reviewing the result. Use when the user wants Claude as planner or orchestrator and Codex as implementer, asks to "delegate to Codex", "send this to Codex", "let Codex implement it", or to split work between Claude and Codex by difficulty. Not for a second opinion on a diff (use /codex:review or /codex:adversarial-review).
---

# codex-delegate

Claude plans, writes the handoff and reviews; Codex writes the code. Codex is the implementer only: reasoning, design and diagnosis stay with Claude, so no tier uses Codex's top reasoning model, and a hard task reaches Codex as an implementation plan, not as an open question. Paths below are relative to this skill's directory. Needs the Codex plugin for Claude Code (`openai/codex-plugin-cc`, checked with `/codex:setup`), Python 3 and Node.

## Tiers

| Tier | Task | Default model, effort |
| --- | --- | --- |
| `easy` | Mechanical, one or two files, the change is spelled out: rename, typo, string, format, a constant, a small fix with its line known. | `gpt-6.2-sol`, `low` |
| `medium` | One module, the behaviour and interface are given, tests exist or are named: a feature slice, a bug with a known cause, a refactor inside a module. | `gpt-6.2-sol`, `medium` |
| `hard` | Several modules, concurrency, data migration, security, a public API, or a change where a wrong step is costly to undo, with its design and cause already settled by Claude. | `gpt-6.2-sol`, `high` |

Pick the lowest tier that fits every line of the row; one doubt moves it up. A task too vague to write a done-when check for, or whose cause is still unknown, is not ready to delegate: Claude plans or diagnoses it first, or splits it.

The defaults come from the benchmark readings in `references/benchmarks.md`; recheck them there when a new model ships, and add the new readings as a dated section. Model names change: `python3 scripts/delegate.py --show-tiers` prints the table in effect. Override a tier in `~/.config/codex-delegate/tiers.json` (or `$CODEX_DELEGATE_TIERS`, or `--tiers`), for example `{"hard": {"model": "<model>", "effort": "xhigh"}}`; keep every tier on an implementation model. Efforts: `low`, `medium`, `high`, `xhigh`, `max`; `ultra` (hands work on to sub-agents) and `persistent` (open-ended runs) are refused, since a delegated unit is bounded. `~/.codex/models_cache.json` lists the models the account has.

## Steps

1. **Read the repo's rules.** `AGENTS.md`, `CLAUDE.md`, the user's global instructions: branches and worktrees, commit format and trailers, what must not run locally, the gate. Codex reads `AGENTS.md` itself; the handoff repeats only what it would miss (`CLAUDE.md`-only rules, the user's instructions). Done when you know where the work goes and how it is committed.

2. **Plan and split.** Break the work into units one Codex run can finish, each with files it owns and a check that proves it done. Keep design decisions, cross-module contracts and anything the user must decide on Claude's side. Done when every unit has a tier from the table and a done-when check.

3. **Give each unit a worktree.** A unit that edits files runs in its own worktree on its own branch, made the way the repo's rules say, so parallel units and the user's checkout stay apart. Read-only units (diagnosis, research) can share one. Done when each writing unit has a path.

4. **Write the handoff.** Copy `templates/handoff.md` to the scratchpad and fill it in: goal, files, interface, done-when check, rules, what to report. Done when someone with no access to this conversation could do the unit from the file alone.

5. **Run.**

   ```sh
   python3 scripts/delegate.py <easy|medium|hard> --prompt-file <scratchpad>/<unit>.md --cwd <worktree> [--read-only] [--background] [--dry-run]
   ```

   Writes are allowed unless `--read-only`. Codex runs in its `workspace-write` sandbox: it writes the worktree and temp, has no network, and cannot write the repository's `.git`, so it cannot commit; it leaves its changes uncommitted. A unit likely to run over two minutes goes `--background`; tell the user what runs and follow it with `/codex:status` and `/codex:result`. Independent units can run at once, one worktree each. Done when every run finished or was cancelled (`/codex:cancel`).

6. **Review.** Read the uncommitted diff in the worktree (`git diff`, `git status` for new files) against the done-when check and the repo's rules; run the checks the repo allows locally. Codex's report is a claim, the diff and the check are the evidence. Done when each unit is accepted or has a named failure.

7. **Escalate or fix.** A failed unit with a small, clear fix: Claude fixes it, or resumes the thread (`/codex:rescue --resume <fix>`). A unit that failed on understanding: rerun it fresh one tier up (`python3 scripts/delegate.py --next <tier>`) with the failure added to the handoff. Escalate once per tier; a `hard` unit that fails goes back to Claude. Done when every unit is accepted.

8. **Land and report.** Commit each accepted unit as the repo's rules say, with the trailer it asks for naming the Codex model that wrote the code. Open pull requests as the rules say. Tell the user, per unit, the tier and model that did it, any escalation, and what still needs a person.

## Rules

- Never hand Codex a decision the user has not made, credentials, or a push, merge or release.
- One unit, one worktree, one Codex thread. Do not let two runs write the same files.
- Do not send Codex anything the user asked to keep private beyond what the repo already holds.
