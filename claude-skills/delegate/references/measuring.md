# Ledger, artifacts and measuring

What each run records, how to read a run back, and how to tell whether delegating paid.

Every foreground run is recorded in `.agent-delegate/ledger.jsonl` in the repository: harness, model, effort, scope, read block, base commit, the handoff's hash, tokens, time, tool calls, and the guard's and the check's verdicts, and the run's size: the handoff's characters against the lines and characters the run wrote. `ledger.py list` shows their ratio as `lever`, the characters of code written per character of handoff. The handoff itself is kept in `.agent-delegate/handoffs/<sha256>.md` on this machine only: `.agent-delegate/.gitignore` keeps `handoffs/` and `runs/` out of git, since a handoff can quote plans that must not reach a public history (`--no-handoff` records the run without keeping it). The unit's commit carries the ledger line, which names the handoff by its hash. To compare settings on the same task:

```sh
python3 scripts/delegate.py --replay <id> [--model <m>] [--effort <e>] [--no-read-block] [--setup "npm ci"]
python3 scripts/ledger.py compare <id>
python3 scripts/ledger.py list
python3 scripts/ledger.py stats
```

`stats` groups the runs by engine, model and tier: units, passed, passed on the first round, sent back to Claude, mean rounds. `python3 scripts/claude_usage.py --since <start> [--until <end>]` estimates what the orchestrating session itself spent in that window, from its Claude Code transcript and its subagents, and divides it by the units that passed: the figure to lower. `python3 scripts/history.py stats` joins the ledger with git history, per model and tier: units, passed, first try, sent back to Claude, landed, reverted, fixed, suspected, tokens and cost per passed unit. Reverted (`This reverts commit …`) and fixed (a `Fixes-Delegation: <id>` trailer, which `--fixes <id>` or a contract's `fixes` adds) are confirmed. Suspected is a later `fix:` commit on a file the unit changed: a lead to check, never counted as the model's failure. `history.py show <id>` lists one delegation's commits and what came after. Compare models within a tier, not across tiers.

`--replay` runs the recorded handoff again in a temporary worktree at its base commit, with the top-level ignored files (`local.properties`, `.env.local`) copied in and `--setup` run first, and records the new run with `replay_of`. The other delegate skill writes the same ledger, so `compare` lines up both harnesses on one task.
