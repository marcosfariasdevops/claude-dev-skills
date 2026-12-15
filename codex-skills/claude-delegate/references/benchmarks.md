# Benchmark log

Readings that set the tier table in `SKILL.md` and `DEFAULT_TIERS` in [scripts/delegate.py](../scripts/delegate.py). Add a dated section for each review, newest first; keep the old ones, so a change of tier can be traced to the numbers behind it.

## How to review

1. Read the per-model pages on Artificial Analysis (`https://artificialanalysis.ai/models/<slug>`, for example `claude-opus-5-5`) for every current Claude model; `https://artificialanalysis.ai/providers/anthropic` lists them. Each page gives the Intelligence Index, output tokens and time per task for every effort, and the coding and agentic benchmarks at one effort.
2. Copy the numbers as printed. Write "not shown" for a gap; do not estimate a benchmark score.
3. Weigh each step up in effort by points gained per extra output token and per extra minute. Claude Code runs as a terminal agent, so weigh Terminal-Bench above the general index when they disagree at the same effort.
4. Keep every tier on an implementation model (not `claude-fable-*`): reasoning and design stay with Codex.
5. Record the decision and its reason under the readings.

The Intelligence Index is a general composite, not a coding score. Artificial Analysis shows Terminal-Bench, FrontierCode and SciCode per model at max only, so the per-effort comparison rests on the general index.

## 2026-12-15

Source: Artificial Analysis per-model pages `claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5` and the Anthropic provider page, read 2026-12-15. The index and output tokens per task are unchanged from 2026-12-12; this reading adds the full cost per Intelligence Index task ("Cost per Intelligence Index task", input tokens included) at every effort. Prices are unchanged and match Anthropic's pricing page.

| Model, effort | Index | Output tokens per task | Time per task (min) | Cost per task |
| --- | --- | --- | --- | --- |
| Fable 5.2, max | 65 | 274k | 42.5 | $26.54 |
| Fable 5.2, xhigh | 62 | 162k | 25.2 | $14.83 |
| Fable 5.2, high | 62 | 97.8k | 15.4 | $9.08 |
| Fable 5.2, medium | 56 | 43.1k | 6.7 | $3.80 |
| Fable 5.2, low | 54 | 35.9k | 5.5 | $3.10 |
| Opus 5.5, max | 59 | 173k | 25.7 | $10.04 |
| Opus 5.5, xhigh | 58 | 103k | 15.4 | $6.05 |
| Opus 5.5, high | 52 | 60.1k | 8.9 | $3.46 |
| Opus 5.5, medium | 48 | 43.8k | 6.9 | $2.45 |
| Opus 5.5, low | 35 | 19.1k | 3.0 | $0.98 |
| Sonnet 5.5, max | 55 | 285k | 31.9 | $10.02 |
| Sonnet 5.5, xhigh | 50 | 122k | 14.1 | $4.09 |
| Sonnet 5.5, high | 41 | 58.4k | 6.6 | $1.64 |
| Sonnet 5.5, medium | 31 | 30.7k | 3.6 | $0.78 |
| Sonnet 5.5, low | 26 | 20.9k | 2.5 | $0.51 |
| Haiku 5.5, max | 37 | 226k | 14.8 | $1.87 |
| Haiku 5.5, xhigh | 35 | 136k | 9.4 | $1.09 |
| Haiku 5.5, high | 30 | 88.1k | 6.3 | $0.66 |
| Haiku 5.5, medium | 25 | 53.3k | 4.0 | $0.34 |
| Haiku 5.5, low | 19 | 28.2k | 2.1 | $0.12 |

Readings:

- Input tokens make up most of the bill: Opus 5.5 at medium costs $2.45 a task against the $0.88 output-only estimate, Sonnet 5.5 at high $1.64 against $0.58.
- Opus 5.5 at medium costs half again as much as Sonnet 5.5 at high ($2.45 against $1.64) for 7 more points. Opus 5.5 at low (35, $0.98) scores more than Sonnet 5.5 at medium (31, $0.78).
- Haiku 5.5 at medium (25, $0.34) costs a third less than Sonnet 5.5 at low (26, $0.51) for one point less, but takes longer and scores 33.3% on Terminal-Bench at max.
- Fable 5.2 at medium (56, $3.80) comes close to Opus 5.5 at xhigh (58, $6.05) for 37% less; Fable 5.2 at high (62, $9.08) beats Opus 5.5 at max (59, $10.04).

Decision: no change of tier. The 2026-12-12 choices rest on points per token and per minute, and the full cost ranks the efforts the same way; Fable stays off Claude's side.

## 2026-12-12

Source: Artificial Analysis per-model pages, read 2026-12-12: `claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, and the Anthropic provider page. No page is marked deprecated. Default effort as shown: Fable 5.2 high, Opus 5.5 medium, Sonnet 5.5 high, Haiku 5.5 medium.

Older models on the provider page (Fable 5.1, Fable 5, Opus 5, Sonnet 5, Opus 4.5 to 4.8, Sonnet 4.6, Claude 4.5 Haiku) score less than the current ones where an index is shown (Fable 5.1 max 49, Opus 5 max 44, Claude 4.5 Haiku 7) and no index for the rest, so they were not read further.

### Intelligence Index per effort

| Model, effort | Index | Output tokens per task | Time per task (min) | Output cost per task (estimate) |
| --- | --- | --- | --- | --- |
| Fable 5.2, max | 65 | 274k | 42.1 | $10.96 |
| Fable 5.2, xhigh | 62 | 162k | 25.0 | $6.48 |
| Fable 5.2, high | 62 | 97.8k | 15.3 | $3.91 |
| Fable 5.2, medium | 56 | 43.1k | 6.7 | $1.72 |
| Fable 5.2, low | 54 | 35.9k | 5.6 | $1.44 |
| Opus 5.5, max | 59 | 173k | 24.8 | $3.46 |
| Opus 5.5, xhigh | 58 | 103k | 15.4 | $2.06 |
| Opus 5.5, high | 52 | 60.1k | 9.2 | $1.20 |
| Opus 5.5, medium | 48 | 43.8k | 6.8 | $0.88 |
| Opus 5.5, low | 35 | 19.1k | 3.0 | $0.38 |
| Sonnet 5.5, max | 55 | 285k | 32.4 | $2.85 |
| Sonnet 5.5, xhigh | 50 | 122k | 14.5 | $1.22 |
| Sonnet 5.5, high | 41 | 58.4k | 7.0 | $0.58 |
| Sonnet 5.5, medium | 31 | 30.7k | 3.7 | $0.31 |
| Sonnet 5.5, low | 26 | 20.9k | 2.5 | $0.21 |
| Haiku 5.5, max | 37 | 226k | 14.6 | $0.11 |
| Haiku 5.5, xhigh | 35 | 136k | 9.7 | $0.07 |
| Haiku 5.5, high | 30 | 88.1k | 6.5 | $0.04 |
| Haiku 5.5, medium | 25 | 53.3k | 4.1 | $0.03 |
| Haiku 5.5, low | 19 | 28.2k | 2.2 | $0.01 |

The cost column is output tokens times the output price; it leaves out input tokens, so it ranks efforts but understates the bill (Sonnet 5.5 at max reads 49.7M input tokens per task). Full cost per task at max, as shown: Fable 5.2 $26.54, Opus 5.5 $10.04, Sonnet 5.5 $10.02, Haiku 5.5 $1.87. On a subscription the cost is usage limits rather than dollars, and the same ranking holds.

### Coding and agentic benchmarks

All at max.

| Model | Terminal-Bench 4.1 | FrontierCode-AA 2.0 | SciCode | AutomationBench-AA |
| --- | --- | --- | --- | --- |
| Fable 5.2 | 61.6% | 48.8% | 67.7% | 76.4% |
| Opus 5.5 | 59.1% | 46.9% | 66.9% | 69.5% |
| Sonnet 5.5 | 65.2% | 41.9% | 61.0% | 71.8% |
| Haiku 5.5 | 33.3% | 34.9% | 55.0% | 35.4% |

### Prices per 1M tokens

| Model | Input | Output |
| --- | --- | --- |
| Fable 5.2 | $8.00 | $40.00 |
| Opus 5.5 | $4.00 | $20.00 |
| Sonnet 5.5 | $2.00 | $10.00 |
| Haiku 5.5 | $0.10 | $0.50 |

### Decision

- `easy`: `claude-sonnet-5-5`, `low` (26, 20.9k tokens, 2.5 min). Haiku 5.5 scores 33.3% on Terminal-Bench even at max, half of Sonnet's 65.2%, so it is likely to fail as a terminal agent and cost an escalation; at medium (25) it also takes longer than Sonnet at low. Opus 5.5 at low (35, 3.0 min) is the step up if Sonnet at low fails easy units often.
- `medium`: `claude-opus-5-5`, `medium` (48, 43.8k, 6.8 min). It beats Sonnet 5.5 at high (41, 58.4k, 7.0 min) by 7 points for fewer tokens in the same time, and comes close to Sonnet at xhigh (50) for a third of its tokens and half its time. Sonnet's lead on Terminal-Bench is measured at max only, where it costs 285k tokens and 32 min a task.
- `hard`: `claude-opus-5-5`, `xhigh` (58, 103k, 15.4 min). Medium to high gains 4 points; high to xhigh gains 6 more for 71% more tokens and time, a premium worth paying where a wrong step is costly. Max gains 1 point for 68% more tokens.
- Not adopted: Fable 5.2 at low (54) or medium (56) scores more than Opus at high, in less time. It is the top reasoning model, which the skill keeps off Claude's side; a user who wants it can override a tier.
- Not adopted: Sonnet 5.5 at xhigh or max. Opus reaches the same index with fewer tokens and less time at each step.
