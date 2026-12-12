# Benchmark log

Readings that set the tier table in `SKILL.md` and `DEFAULT_TIERS` in `scripts/delegate.py`. Add a dated section for each review, newest first; keep the old ones, so a change of tier can be traced to the numbers behind it.

## How to review

1. Read the per-model pages on Artificial Analysis (`https://artificialanalysis.ai/models/<slug>`, for example `gpt-6-2-sol`) for every model the account lists in `~/.codex/models_cache.json`. Each page gives the Intelligence Index, output tokens and time per task for every reasoning effort, and the coding and agentic benchmarks at one effort.
2. Copy the numbers as printed. Write "not shown" for a gap; do not estimate a benchmark score.
3. Weigh each step up in effort by points gained per extra output token. Codex runs as a terminal agent, so weigh Terminal-Bench above the general index when they disagree.
4. Keep every tier on an implementation model (no `*-astra`): reasoning and design stay with Claude.
5. Record the decision and its reason under the readings.

The Intelligence Index is a general composite, not a coding score. Artificial Analysis shows Terminal-Bench, FrontierCode and SciCode per model at one effort only, so the per-effort comparison rests on the general index. The tables of Terminal-Bench (`tbench.ai`), SWE-bench and LMArena render in the browser and could not be read without one.

## 2026-12-12

Source: Artificial Analysis per-model pages for `gpt-6-3-astra`, `gpt-6-2-sol`, `gpt-6-1-terra` and `gpt-6-luna`, read 2026-12-12. Benchmarks rerun every 6 hours; speed averaged over 5 days.

### Intelligence Index per effort

| Model, effort | Index | Output tokens per task | Time per task (min) | Output cost per task (estimate) |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra, max | 64 | 44.6k | 12.5 | $1.78 |
| GPT-6.3 Astra, xhigh | 62 | 20.2k | 5.6 | $0.81 |
| GPT-6.3 Astra, high | 61 | 14k | 4.1 | $0.56 |
| GPT-6.3 Astra, medium | 57 | 7.94k | 2.2 | $0.32 |
| GPT-6.3 Astra, low | 43 | 3.13k | 1.0 | $0.13 |
| GPT-6.2 Sol, max | 57 | 40.4k | 12.2 | $0.40 |
| GPT-6.2 Sol, xhigh | 56 | 24.3k | 7.2 | $0.24 |
| GPT-6.2 Sol, high | 55 | 20.2k | 6.2 | $0.20 |
| GPT-6.2 Sol, medium | 52 | 13.7k | 4.0 | $0.14 |
| GPT-6.2 Sol, low | 41 | 5.98k | 1.8 | $0.06 |
| GPT-6.1 Terra, max | 51 | 59.9k | 16.1 | $0.30 |
| GPT-6.1 Terra, xhigh | 45 | 26.2k | 7.1 | $0.13 |
| GPT-6.1 Terra, high | 43 | 16.7k | 4.5 | $0.08 |
| GPT-6.1 Terra, medium | 38 | 10.9k | 3.1 | $0.05 |
| GPT-6.1 Terra, low | 29 | 4.42k | 1.3 | $0.02 |
| GPT-6 Luna, max | 28 | 75.3k | 8.4 | $0.04 |
| GPT-6 Luna, xhigh | 23 | 43.9k | 5.1 | $0.02 |
| GPT-6 Luna, high | 21 | 32.8k | 4.1 | $0.02 |
| GPT-6 Luna, medium | 18 | 19.8k | 2.5 | $0.01 |
| GPT-6 Luna, low | 10 | 3.3k | 0.5 | $0.002 |

The cost column is output tokens times the output price; it leaves out input tokens, so it ranks efforts but understates the bill. Artificial Analysis gives the full cost only at max: Astra $6.13, Sol $1.01, Terra $0.96, Luna $0.20.

### Coding and agentic benchmarks (one effort per model)

| Model (effort evaluated) | Terminal-Bench 4.1 | FrontierCode-AA 2.0 | SciCode | AutomationBench-AA |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra (persistent) | 63.6% | 48.1% | not shown | 74.8% |
| GPT-6.2 Sol (max) | 60.1% | 44.4% | not shown | 71.3% |
| GPT-6.1 Terra (max) | 56.6% | 42.1% | 55.1% | 60.2% |
| GPT-6 Luna (max) | 12.6% | 25.2% | 54.6% | 53.2% |

### Prices per 1M tokens

| Model | Input | Output |
| --- | --- | --- |
| GPT-6.3 Astra | $8.00 | $40.00 |
| GPT-6.2 Sol | $2.00 | $10.00 |
| GPT-6.1 Terra | $1.00 | $5.00 |
| GPT-6 Luna | $0.10 | $0.50 |

### Decision

- `easy`: `gpt-6-luna`, `low` to `gpt-6.2-sol`, `low`. Luna scores 10 on the index and 12.6% on Terminal-Bench even at max, so it is likely to fail as a terminal agent and cost an escalation. Sol at low scores 41 for about $0.06 of output per task. Terra at low (29, $0.02) is the cheaper fallback if Sol's usage becomes the constraint.
- `medium`: `gpt-6.2-sol`, `medium`, kept. Low to medium gains 11 points for 7.7k more tokens, the best step on the curve.
- `hard`: `gpt-6.2-sol`, `high`, kept. Medium to high gains 3 points for 47% more tokens and 55% more time: a small premium for the tier where a wrong step is costly. xhigh (+1 for +20% tokens) and max (+1 more for twice the tokens) are not worth it.
- Not adopted: GPT-6.3 Astra at medium scores 57, as much as Sol at max, for fewer tokens and in 2.2 min against 12.2. It is the top reasoning model, which the skill keeps off Codex's side.
