# Engines, tiers and scope

How a run reaches a model, which model each tier gets, and how a unit is held to its files. `SKILL.md` has the flow.

## Engines

| Engine | Runs | Needs | Models |
| --- | --- | --- | --- |
| `opencode` (default; `--engine opencode`, or `DELEGATE_ENGINE`) | `opencode run --standalone --format json` inside bubblewrap | `opencode` and `bwrap` on `PATH`, OpenCode logged in | Only the free models of the OpenCode account, so a run spends no quota that costs money. `--show-models` lists them; any other model is refused unless `--allow-paid`. |
| `codex` (`--engine codex`) | `codex exec` with a permission profile | `codex` on `PATH`, logged in; `--background` also needs the Codex plugin (`openai/codex-plugin-cc`, `/codex:setup`) and Node | The tier's Codex model and effort; no tier uses Codex's top reasoning model. |

Free models are weaker than a paid implementer. Keep the handoff narrow, name the check, and expect to escalate. The free list rotates; `--show-models` shows what exists today, and a tier whose model is gone fails with the engine's own error: override it in the tiers file.

## Tiers and routing

Built-in defaults, used when there is no routing file:

| Tier | OpenCode model | Codex model, effort |
| --- | --- | --- |
| `easy` | `opencode/hy4-flash-free` | `gpt-6.2-sol`, `low` |
| `medium` | `opencode/deepseek-v4.1-flash-free` | `gpt-6.2-sol`, `medium` |
| `hard` | `opencode/deepseek-v4.1-flash-free` | `gpt-6.2-sol`, `high` |

**Routing profiles.** Which models a tier gets depends on what the user subscribes to, so the table can come from a routing file instead: `~/.config/delegate/routing.toml` (or `$DELEGATE_ROUTING`), copied from `templates/routing.toml`. Providers name the engine that runs their models and how they bill: `free`, `flat` (a subscription with a usage limit, such as OpenCode Go or a ChatGPT plan) or `metered` (per token, refused unless `--allow-paid`). Profiles (`free`, `go`, `go-plus`, or any other name) map each tier, and `explore`, to an ordered list of `"provider:model"` entries (`{provider, model, effort}` for Codex): the first runs, the rest are its fallbacks, all on one engine. The profile is `--plan`, else `$DELEGATE_PLAN`, else the file's `active`; the run takes its engine from the tier, and the ledger records the profile and the provider. A provider from another company is a few lines in this file when an existing engine can run it. Model names go in only once the account lists them (`opencode models`); the sample's `<model>` placeholders are refused until filled in. With no routing file, or with `--tiers`, the defaults above and the tiers file apply as before.

The defaults come from the benchmark readings in `references/benchmarks.md`; recheck them there when a new model ships, and add the new readings as a dated section. Model names change: `python3 scripts/delegate.py --show-tiers [--engine <e>]` prints the table in effect. Override a tier per engine in `~/.config/delegate/tiers.json` (or `$DELEGATE_TIERS`, or `--tiers`), for example `{"opencode": {"hard": {"model": "opencode/<free-model>"}}, "codex": {"hard": {"model": "<model>", "effort": "xhigh"}}}` (a file without engine keys is Codex's, as before); keep every tier on an implementation model. The OpenCode tiers take no effort. The OpenCode defaults are zero-retention models only, chosen from the readings in `references/benchmarks.md`: several free models keep or train on what they receive, so they stay out of the defaults, and a private repository should not override them with those. Efforts: `low`, `medium`, `high`, `xhigh`, `max`; `ultra` (hands work on to sub-agents) and `persistent` (open-ended runs) are refused, since a delegated unit is bounded. `~/.codex/models_cache.json` lists the models the account has.

## Scope

A writing unit should get a scope: the paths it may write and the paths it may read besides them, directories or files relative to the repository root. Give them inline (`--write <path>`, `--read <path>`, both repeatable) or by name (`--scope <name>`) from `.agent-scopes.toml` at the repository root:

```toml
[scope.android]
write = ["androidApp"]
read = ["sharedLogic", "sharedUI"]
check = "./gradlew :androidApp:compileDebugKotlin --offline -q"
```

The scope is enforced, not only asked for: the handoff states it, and the run also holds the engine to it. For OpenCode, whose v2 permission rules were not applied in tests, the run is wrapped in bubblewrap: the root is read-only, only the write paths (and existing build outputs) are writable, the read-blocked paths are masked, and OpenCode's own state directories stay writable. A write outside the scope fails inside the run, or lands in a mask and is lost; the model may still report it as done, so the diff is the evidence. `--no-sandbox` drops bubblewrap and leaves only the post-run guard; `--no-read-block` lifts the read limit. For Codex, a permission profile (`default_permissions`, `[permissions.delegate.filesystem]`) makes only the write paths writable in the worktree, at the OS level, `apply_patch` included. Every tracked path outside `write` and `read` is denied to reads as well, so a weaker model cannot wander through the repository; top-level files stay readable, and `--no-read-block` lifts the read limit. Build outputs that already exist next to a Gradle, Node, Cargo or Python manifest stay writable. No scope keeps the plain sandbox: the engine can write the whole worktree but not its `.git` (`references/running.md`).

Hiding files breaks builds, so the build does not run in the sandbox. With Codex, `--check <cmd>` (or the scope's `check`) offers the unit's check to Codex as the `run_check` tool, an MCP server that runs that one command outside the sandbox, with no arguments from the model, and returns its exit code and last lines. Name it in the handoff as the way to verify the unit, not as a way around the scope: a model told it bypasses a limit refuses it. OpenCode has no such tool: its unit is checked after each round, outside the sandbox.
