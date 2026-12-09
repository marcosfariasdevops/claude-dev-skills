---
name: ci-optimization
description: Find where a repository's CI spends its time and what to change, measured from the runs it already made and ranked by the time each change saves on the critical path. A script reads the last runs (GitHub Actions through gh, Forgejo/Gitea through tea) and prints wall time, the chain of jobs that sets it, per-job and per-step medians, outlier steps, matrix variants far slower than their siblings and the steps that fail; a rule catalogue with official sources (GitHub Actions, Gradle's performance guide, Kotlin, Cargo, Docker, ccache) covers the workflow graph, caches, CI images, Rust, Gradle/Kotlin, release pipelines and code scanning. Use when the user asks why CI is slow, to speed up or optimise CI or a workflow, to cut runner minutes or cache usage, to review a workflow for performance, or to compare CI timings before and after a change.
---

# ci-optimization

Numbers first, then rules. All paths below are relative to this skill's directory; run the script from the repository's checkout.

## Steps

1. **Measure.**

   ```sh
   python3 scripts/timings.py [--limit 30] [--workflow ci.yml] [--branch dev] [--event pull_request] --save <scratchpad>/runs.json
   python3 scripts/timings.py --load <scratchpad>/runs.json --workflow ci.yml   # later looks, no API calls
   ```

   The repository and the forge come from `origin` (`--repo OWNER/NAME --forge github|forgejo` to override). GitHub gives jobs and steps; Forgejo's API gives jobs only. Per workflow it prints: runs by conclusion; wall time median and p90 (cancelled runs left out); the **critical chain** of the median run (inferred from timestamps: the job that ended last, back through the job that ended last before it started); every job's median, p90, max and total; the slowest steps by total time; `outlier` steps (max ≥ 3× median and ≥ 60 s); `matrix skew` (the same step ≥ 3× slower in one matrix variant); `failing` steps. Measure the workflows that gate merges and the release workflow apart: pass `--event pull_request` for the first. Done when you have the output of every workflow that matters.

2. **Read what the numbers point at.** The workflows, the CI image's Containerfile, the build tool's settings (`gradle.properties`, `settings.gradle.kts`, `.cargo/config.toml`, `[profile.*]`), the change-detection scripts, and the repo's ADRs and docs on CI (an earlier decision may explain a choice that looks slow). Done when you can say, for each job on the critical chain and each step over a minute, what it does and why.

3. **Check against the catalogue.**

   | The run shows or the repo has | Read |
   |---|---|
   | triggers, concurrency, skipped or duplicated work, job graph, timeouts, tests | `references/workflow.md` |
   | cache steps, cache keys, cache quota, ccache/sccache | `references/cache.md` |
   | `Initialize containers`, `apt-get`/`dnf` in a job, a CI image, setup actions | `references/images.md` |
   | Cargo | `references/rust.md` |
   | Gradle, Kotlin, Kotlin/Native | `references/gradle.md` |
   | a release workflow, a matrix, a reproducibility rebuild, CodeQL | `references/release.md` |

   Each rule has an ID, a level and its official source (`references/FORMAT.md`). Done when every rule that applies has a verdict: met, partly met, not met, or not applicable with the reason.

4. **Rank.** For each rule not met, estimate the seconds it saves on the critical chain (from the step and job times, not a guess) and how often that path runs (runs per week from the run list). Sort by saved wall time × frequency for the gate, by runner minutes for cost. A change off the critical chain saves runner minutes, not waiting time: say which. Done when every finding has an estimate and a source line.

5. **Report**, one row per finding, highest first:

   ```
   | # | Rule | Where | Now | Change | Saves (est.) |
   | 1 | IMG-01 | release.yml flatpak/tools (x86_64) | 15-17 min apt-get update | tools in the image | ~30 min per release |
   ```

   then what is already done well (so it is not "fixed" later), and the measurements behind each estimate. If the user wants changes, file one issue per change (the repo's own process), each with its numbers and rule source.

6. **Re-measure** after a change lands: the same command with `--branch` / `--event` scoped to the runs after it. Report before and after medians; a change that did not move the median is not a win, whatever the theory says.

## Pitfalls

- A job's `Set up job`, `Initialize containers` and cache restore are real time on the critical path; a split job pays them twice (WF-06).
- A run on a pull request that changes the CI image or the lockfile misses the caches; leave such runs out (or look at them apart) when you measure the steady state.
- Failures look like slowness: a job that fails at minute 2 is fast but wasted. The `failing:` lines tell you which step to move earlier (WF-05) or which test is flaky.
- Caches written by every pull request evict the integration branch's (CACHE-01); check the repository's cache usage (`gh api repos/OWNER/NAME/actions/cache/usage`) before adding a cache.
