# Rule format

Every reference file lists rules in this shape, grouped under `##` headings:

### PREFIX-NN: one imperative sentence

- Applies: `all` | `github` | `forgejo` | `rust` | `gradle` | `containers` | `release` (comma-separated where it applies to more than one)
- Level: `must` (skipping it costs minutes on most runs, or makes a cache or a check wrong) | `should` (worth it once measured)
- Source: <URL of the official documentation the rule rests on>

Then one to three lines: the concrete setting, flag or snippet, and **Pitfall:** where practice showed a way to get it wrong. **Not when:** names the case where the rule does not pay or does harm.

A rule about how the pipeline is used, or any rule whose advice the official page does not give, carries two more fields under `Source` and always has a **Not when:** line:

- Basis: measurement. <what was observed, over how much work, without naming the repository>
- Measure: <the number that shows whether this repository has the problem>

There `Source` documents only the mechanism the rule relies on, and `Basis` says the advice itself comes from measured runs. A number from one repository shows that the cost exists, not how large it is elsewhere: take `Measure` before ranking the rule. An advice with neither an official page nor a measurement is not a rule yet.
 A rule keeps its ID for good; a dropped rule leaves a gap in the numbering.
