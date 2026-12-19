# Kotlin Multiplatform review

## Rules

### KMP-01: Keep common APIs portable across participating targets

- Scope: all
- Level: `must`
- Check: `script` (audit.py, import hints only)
- Source: https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html, "trying to use such an API in common code results in an error"

Inspect imports, fully qualified calls, inferred public types and transitive signatures. Check platform availability even for multiplatform libraries. Prefer a common API for time, I/O and networking where semantics agree. A JVM-only dependency can be valid across JVM targets.

### KMP-02: Prefer the default source set hierarchy

- Scope: all
- Level: `should`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/multiplatform-hierarchy.html, "default hierarchy template"

Trace dependsOn edges. Check that adding manual edges did not silently drop inherited sets. Share identical implementations in an intermediate set only when every descendant supports them.

### KMP-03: Scope dependencies to the consuming source set

- Scope: all
- Level: `should`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/multiplatform-add-dependencies.html, "a specific source set rather than to the module as a whole"

Resolve variants for every descendant. Check public ABI exposure before choosing api or implementation. Keep native drivers and engines at the edge.

### KMP-04: Match expected declarations across target compilations

- Scope: all
- Level: `must`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/multiplatform-expect-actual.html, "Every actual declaration shares the same package"

Resolve signatures, visibility and package through intermediate sets. Check for missing or duplicate actuals. Compare behavior on errors, time zones, encodings and cleanup. Account for optional expectations.

### KMP-05: Keep suspending APIs safe to call from the main thread

- Scope: Android consumers
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/kotlin/coroutines/coroutines-best-practices, "Suspend functions should be main-safe"

Trace blocking work through platform adapters. Check dispatcher injection, clock control and test scheduling. Inspect runBlocking on UI paths.

### KMP-06: Give asynchronous work an owner

- Scope: Android consumers
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/kotlin/coroutines/coroutines-best-practices, "Avoid GlobalScope"

Trace cancellation through broad catches and retries. Check lifecycle collection, replacement races, closing a session during initialization and disposal of native handles.

### KMP-07: Exercise shared contracts on participating targets

- Scope: tests
- Level: `should`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/multiplatform-run-tests.html, "stores all common tests"

Put portable assertions in commonTest. Use fakes for platform services. Run the same contract against real adapters in target tests. Check CI task selection and actual test counts.

### KMP-08: Keep variant-dependent configuration outside single-variant KMP libraries

- Scope: Android KMP library plugin
- Level: `must`
- Check: `review`
- Source: https://developer.android.com/kotlin/multiplatform/plugin, "Build types and product flavors are not supported"

Check plugin IDs and versions first. Keep flavors in the app or an Android library. Inspect convention plugins for stale source set names.

### KMP-09: Enable intended Android test suites

- Scope: Android KMP library plugin
- Level: `should`
- Check: `review`
- Source: https://developer.android.com/kotlin/multiplatform/plugin, "Tests disabled by default"

Verify host and device test configuration separately. Check whether common tests join the intended compilation. A successful assemble gives no test evidence.

### KMP-10: Keep SVG drawables out of Android resource inputs

- Scope: Compose resources targeting Android
- Level: `must`
- Check: `review`
- Source: https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html, "the app fails at runtime on Android"

Check custom resource directories too. Supply compatible vector XML or raster alternatives. Verify generated accessors, localized fallbacks and runtime loading.
