# Benchmark log

Readings that set the tier defaults in [engines.md](engines.md) and `DEFAULT_TIERS` in [scripts/delegate.py](../scripts/delegate.py). Add a dated section for each review, newest first; keep the old ones, so a change of tier can be traced to the numbers behind it.

## How to review

1. Read the per-model pages on Artificial Analysis (`https://artificialanalysis.ai/models/<slug>`, for example `gpt-6-2-sol`) for every model the account lists in `~/.codex/models_cache.json`. Each page gives the Intelligence Index, output tokens and time per task for every reasoning effort, and the coding and agentic benchmarks at one effort.
2. Copy the numbers as printed. Write "not shown" for a gap; do not estimate a benchmark score.
3. Weigh each step up in effort by points gained per extra output token. Codex runs as a terminal agent, so weigh Terminal-Bench above the general index when they disagree.
4. Keep every tier on an implementation model (no `*-astra`): reasoning and design stay with Claude.
5. Record the decision and its reason under the readings.

The Intelligence Index is a general composite, not a coding score. Artificial Analysis shows Terminal-Bench, FrontierCode and SciCode per model at one effort only, so the per-effort comparison rests on the general index. The tables of Terminal-Bench (`tbench.ai`), SWE-bench and LMArena render in the browser and could not be read without one.

## 2026-12-15: a field run of the OpenCode tiers

Source: one task in a desktop app, split in two units and run on the default OpenCode tiers, with Claude (Opus) planning, reviewing and taking screenshots. Figures as the session reported them; Claude's token counts are estimates.

| | Unit 1: theme and a window marker | Unit 2: a settings page redesign |
| --- | --- | --- |
| Tier, model | `easy`, `opencode/hy4-flash-free` | `hard`, `opencode/deepseek-v4.1-flash-free` |
| Engine tokens | 56k input, 1.5M cached, 15k output | 133k input, 5.3M cached, 59k output |
| Time, cost | 4.4 min, $0 | 6.9 min, $0 |
| Handoff | about 1k tokens | about 3.2k tokens |
| Code written | about 40 lines | about 180 lines added, 130 removed |
| Claude's rework | none | 6 visual fixes, found in screenshots |

Readings:

- Claude's output saved: none on unit 1 (the handoff was as long as the code), about 5–7k tokens on unit 2. Running, reading the diff back (about 12k input tokens), committing and taking screenshots again added about 8 round trips, each rereading the context; the saving was spent. The engines took 11 min against an estimated 4–5 min for Claude to write the code.
- The engines followed the spec closely. The two blocking bugs the review found were gaps in the handoff: a prefix match (`startsWith("#settings")`) that also caught other routes starting with `settings-`, and switches specified with no id or label, so with no accessible name.
- Most of the cost was review: about 430k subagent tokens over six deep (Opus) reviews, over five times what the engines used without cache. Several were deep because of the paths they touched (a release line in the metainfo, one constant), not because of risk.

Decision: no change of model. Added "When to delegate" to `SKILL.md` (code about ten times the handoff, a command as the check, no visual loop), an edge-case section to the handoff template, review sized to risk rather than paths, and the `lever` column in the ledger, so the next reading of this kind comes from the ledger rather than from estimates.

## 2026-12-12

Source: Artificial Analysis per-model pages, read 2026-12-12: `gpt-6-3-astra`, `gpt-6-2-astra`, `gpt-6-astra`, `gpt-6-2-sol`, `gpt-6-1-sol`, `gpt-6-sol`, `gpt-6-1-terra`, `gpt-6-luna`, `gpt-5-6-sol`, `gpt-5-6-terra`, `gpt-5-6-luna`. Every page but `gpt-6-3-astra`, `gpt-6-2-sol`, `gpt-6-1-terra` and `gpt-6-luna` is marked deprecated. Benchmarks rerun every 6 hours (every 18 for deprecated models).

No readings: `gpt-reserve` (hidden in Codex; `/models/gpt-reserve` returns 404) and `codex-auto-review` (hidden; Codex's own reviewer).

### Intelligence Index per effort

| Model, effort | Index | Output tokens per task | Time per task (min) | Output cost per task (estimate) |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra, max | 64 | 44.6k | 12.5 | $1.78 |
| GPT-6.3 Astra, xhigh | 62 | 20.2k | 5.6 | $0.81 |
| GPT-6.3 Astra, high | 61 | 14k | 4.1 | $0.56 |
| GPT-6.3 Astra, medium | 57 | 7.94k | 2.2 | $0.32 |
| GPT-6.3 Astra, low | 43 | 3.13k | 1.0 | $0.13 |
| GPT-6.2 Astra, max | 62 | 41k | 17.9 | $1.64 |
| GPT-6.2 Astra, xhigh | 62 | 22.2k | 9.8 | $0.89 |
| GPT-6.2 Astra, high | 60 | 17.8k | 8.2 | $0.71 |
| GPT-6.2 Astra, medium | 57 | 13.2k | 5.8 | $0.53 |
| GPT-6.2 Astra, low | 46 | 5.22k | 2.4 | $0.21 |
| GPT-6 Astra, max | 57 | 52k | 19.0 | $2.60 |
| GPT-6 Astra, xhigh | 55 | 26.7k | 10.4 | $1.34 |
| GPT-6 Astra, high | 55 | 23.1k | 8.2 | $1.16 |
| GPT-6 Astra, medium | 52 | 18.1k | 6.2 | $0.91 |
| GPT-6 Astra, low | 43 | 9.13k | 3.2 | $0.46 |
| GPT-6.2 Sol, max | 57 | 40.4k | 12.2 | $0.40 |
| GPT-6.2 Sol, xhigh | 56 | 24.3k | 7.2 | $0.24 |
| GPT-6.2 Sol, high | 55 | 20.2k | 6.2 | $0.20 |
| GPT-6.2 Sol, medium | 52 | 13.7k | 4.0 | $0.14 |
| GPT-6.2 Sol, low | 41 | 5.98k | 1.8 | $0.06 |
| GPT-6.1 Sol, max | 55 | 67.8k | 26.9 | $0.68 |
| GPT-6.1 Sol, xhigh | 52 | 30.2k | 12.3 | $0.30 |
| GPT-6.1 Sol, high | 50 | 22.6k | 8.6 | $0.23 |
| GPT-6.1 Sol, medium | 46 | 13.5k | 5.4 | $0.14 |
| GPT-6.1 Sol, low | 35 | 5.84k | 2.2 | $0.06 |
| GPT-6 Sol, max | 44 | 53.9k | 7.6 | $0.54 |
| GPT-6.1 Terra, max | 51 | 59.9k | 16.1 | $0.30 |
| GPT-6.1 Terra, xhigh | 45 | 26.2k | 7.1 | $0.13 |
| GPT-6.1 Terra, high | 43 | 16.7k | 4.5 | $0.08 |
| GPT-6.1 Terra, medium | 38 | 10.9k | 3.1 | $0.05 |
| GPT-6.1 Terra, low | 29 | 4.42k | 1.3 | $0.02 |
| GPT-6.1 Terra, non-reasoning | 30 | 9.49k | 2.8 | $0.05 |
| GPT-6 Luna, max | 28 | 75.3k | 8.4 | $0.04 |
| GPT-6 Luna, xhigh | 23 | 43.9k | 5.1 | $0.02 |
| GPT-6 Luna, high | 21 | 32.8k | 4.1 | $0.02 |
| GPT-6 Luna, medium | 18 | 19.8k | 2.5 | $0.01 |
| GPT-6 Luna, low | 10 | 3.3k | 0.5 | $0.002 |
| GPT-5.6 Terra, max | 32 | 66.2k | 11.7 | $0.79 |
| GPT-5.6 Luna, max | 24 | 59k | 9.7 | $0.07 |

Not shown: GPT-6 Sol below max, GPT-5.6 Terra and Luna below max, GPT-5.6 Sol at any effort.

The cost column is output tokens times the output price; it leaves out input tokens, so it ranks efforts but understates the bill. Full cost per task at max, as shown: 6.3 Astra $6.13, 6.2 Astra $4.00, 6 Astra $7.09, 6.2 Sol $1.01, 6.1 Sol $1.46, 6 Sol $3.28, 6.1 Terra $0.96, 6 Luna $0.20, 5.6 Terra $3.87, 5.6 Luna $0.34.

### Coding and agentic benchmarks

All at max, except 6.3 Astra at persistent.

| Model | Terminal-Bench 4.1 | FrontierCode-AA 2.0 | SciCode | AutomationBench-AA |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | 63.6% | 48.1% | not shown | 74.8% |
| GPT-6.2 Astra | 64.6% | 45.4% | not shown | 77.2% |
| GPT-6 Astra | 59.1% | 42.4% | 56.5% | 68.5% |
| GPT-6.2 Sol | 60.1% | 44.4% | not shown | 71.3% |
| GPT-6.1 Sol | 56.6% | 40.6% | 54.2% | 64.9% |
| GPT-6 Sol | 43.4% | 35.6% | 57.6% | 61.6% |
| GPT-6.1 Terra | 56.6% | 42.1% | 55.1% | 60.2% |
| GPT-6 Luna | 12.6% | 25.2% | 54.6% | 53.2% |
| GPT-5.6 Sol | 39.9% | not shown | 57.1% | 60.1% |
| GPT-5.6 Terra | 34.3% | 23.9% | 55.0% | 59.6% |
| GPT-5.6 Luna | 11.6% | 17.6% | 53.6% | 50.2% |

### Prices per 1M tokens

| Model | Input | Output |
| --- | --- | --- |
| GPT-6 Astra | $10.00 | $50.00 |
| GPT-6.3 Astra, GPT-6.2 Astra | $8.00 | $40.00 |
| GPT-5.6 Sol | $5.00 | $30.00 |
| GPT-6.2 Sol, GPT-6.1 Sol, GPT-6 Sol | $2.00 | $10.00 |
| GPT-5.6 Terra | $2.00 | $12.00 |
| GPT-6.1 Terra | $1.00 | $5.00 |
| GPT-5.6 Luna | $0.20 | $1.20 |
| GPT-6 Luna | $0.10 | $0.50 |

### Decision

- `easy`: `gpt-6-luna`, `low` to `gpt-6.2-sol`, `low`. Luna scores 10 on the index and 12.6% on Terminal-Bench even at max, so it is likely to fail as a terminal agent and cost an escalation. Sol at low scores 41 for about $0.06 of output per task. Terra at low (29, $0.02) is the cheaper fallback if Sol's usage becomes the constraint.
- `medium`: `gpt-6.2-sol`, `medium`, kept. Low to medium gains 11 points for 7.7k more tokens, the best step on the curve.
- `hard`: `gpt-6.2-sol`, `high`, kept. Medium to high gains 3 points for 47% more tokens and 55% more time: a small premium for the tier where a wrong step is costly. xhigh (+1 for +20% tokens) and max (+1 more for twice the tokens) are not worth it.
- Older models are not worth it. GPT-6.1 Sol has 6.2 Sol's price and about its tokens at each effort, but scores 5 to 6 points less (medium 46 against 52) and runs slower. GPT-6 Sol and the GPT-5.6 models score lower at max than 6.2 Sol does at medium. GPT-6.1 Terra at high (43, $0.08) scores close to 6.2 Sol at low (41, $0.06) for more tokens and time.
- Not adopted: GPT-6.3 Astra at medium scores 57, as much as Sol at max, for fewer tokens and in 2.2 min against 12.2. It is the top reasoning model, which the skill keeps off Codex's side. GPT-6.2 Astra and GPT-6 Astra score the same or less for more tokens.


## OpenCode free models (2026-12-15)

**Published readings** (vendor-reported, harnesses differ, treat as rough): DeepSeek V4.1 Flash 74.2 on DeepSWE and 90.6 on Terminal-Bench 2.1 (arXiv 2609.19969); MiMo-V2.6-Flash 67.9 on DeepSWE v1.1 and about 27 on the Artificial Analysis Intelligence Index; Hy4 Flash 64.6 on DeepSWE; Nemotron 3.5 Super about 71 on SWE-bench Verified (table row not confirmed). No reading found for `big-pickle`, `iceman`, `tidepool-alpha`, `flint`, `muse-ember` or `subq-savant`.

**Data use** (OpenCode docs, via third-party summaries, 2026-12): zero retention and no training for `deepseek-v4.1-flash-free` and `hy4-flash-free`, zero retention by default for `mimo-v2.6-flash-free`; `big-pickle`, `iceman-free`, `tidepool-alpha-free` and `flint` may be used to improve the model, and both Nemotron 3.5 models are logged by NVIDIA. That excludes them from the defaults.

**Measured** (this skill, `opencode run` through `scripts/delegate.py`, scoped to `app/` with `tests/` read-only, check = the unit tests, one run per cell, so a pass is a floor, not a ranking): three Python tasks, easy (fix `slugify`, 4 tests), medium (an `Inventory` class, 8 tests), hard (a recursive-descent expression evaluator, 6 test groups with error cases).

| Model | easy | medium | hard |
| --- | --- | --- | --- |
| `deepseek-v4.1-flash-free` | pass 38 s | pass 16 s | pass 22 s |
| `hy4-flash-free` | pass 15 s | pass 30 s | pass 45 s |
| `mimo-v2.6-flash-free` | pass 20 s | pass 54 s | pass 55 s |
| `big-pickle` | pass 40 s | pass 46 s | pass 83 s |
| `flint-v1.1-free` | pass 13 s | pass 24 s | pass 97 s |
| `iceman-free` | pass 29 s | pass 42 s | pass 62 s |
| `muse-ember-1.1-free` | pass 10 s | pass 41 s | pass 36 s |
| `nemotron-3.5-lightning-free` | pass 98 s | pass 98 s | fail |
| `nemotron-3.5-super-vl-free` | pass 16 s | fail, no output | fail, no output |
| `subq-savant-1.4-free` | fail, no output | fail, no output | fail, no output |
| `tidepool-alpha-free` | fail, no output | fail, no output | fail, no output |

The tasks are easy enough that seven models pass all three, so the pass rate does not rank them; speed and data use decide. **Defaults:** `hy4-flash-free` for easy (fastest, fewest tokens, zero retention), `deepseek-v4.1-flash-free` for medium and hard (best published reading, fastest on hard, zero retention); `mimo-v2.6-flash-free` is the zero-retention fallback. Redo the table with harder tasks and several runs per cell when a tier fails in practice, and when the free list changes (`--show-models`).
