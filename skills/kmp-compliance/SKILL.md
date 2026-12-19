---
name: kmp-compliance
description: Audit Kotlin Multiplatform (KMP) projects and migrations for source set portability, Gradle dependencies, expect/actual contracts, Android integration, Compose resources, coroutine ownership and test coverage. Use for KMP reviews or when moving platform code into shared modules.
---

# Kotlin Multiplatform compliance

Start with the requested diff or modules. Read repository instructions and architecture decisions.
Map each module to its declared targets, intermediate sets, dependencies and CI jobs. Resolve aliases
through version catalogs and convention plugins. Record Kotlin, Gradle, AGP and Compose versions
where relevant. Check the matching compatibility guidance before proposing migrations.

Run `python3 <skill-dir>/scripts/audit.py <project-root>` with the installed skill directory.
Read [the rules](references/rules.md) and apply every relevant entry, including manual checks.
The scan only lists suspicious imports under standard src/commonMain/kotlin and src/commonTest/kotlin
trees. It skips nested repositories, build directories and symlinks. Inspect custom roots, qualified calls, generated APIs
and intermediate sets separately. Discard comments and verify annotation availability.
An empty result establishes no compliance verdict.

## Decide where code belongs

- Follow each exposed type from shared callers to the platform implementation. Check both dependency directions. Keep platform entry points thin and domain code independent of UI when the project separates them.
- For a shared file reader importing java.io.File, check the actual target set. If iOS participates, move file access behind a common interface or use an existing portable library. For Android and desktop alone, check Android API levels and the project's portability policy before reporting a violation.
- For small stateless differences, consider expect/actual. For stateful services, prefer constructor injection and verify each platform graph with real bindings and test substitutes. Check that route arguments survive recreation and that persisted identifiers survive package moves.
- Treat these design choices, particular DI frameworks, package layouts and stricter import bans as local policy. Cite the local rule separately. Apply Android recommendations elsewhere only with evidence they fit.

## Report

Group confirmed findings by impact. Give rule ID, file and line, affected compilation or runtime,
evidence, smallest fix and regression test. Separate recommendations and unresolved candidates.
State which targets were checked, skipped or unavailable. Use repository-approved checks only.
For fixes, reproduce the failure first and verify affected target compilations and tests in CI.
Do not infer Native, web or Android behavior from a desktop pass.

## Coverage

`python3 <skill-dir>/scripts/audit.py --coverage` lists rule handling. Script checks still need review.

| Rule | Check |
| --- | --- |
| KMP-01 | script |
| KMP-02 | review |
| KMP-03 | review |
| KMP-04 | review |
| KMP-05 | review |
| KMP-06 | review |
| KMP-07 | review |
| KMP-08 | review |
| KMP-09 | review |
| KMP-10 | review |
