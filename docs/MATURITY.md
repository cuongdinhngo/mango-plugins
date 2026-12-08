# Maturity — detail

The short version is in the [root README](../README.md#quality-gates). Every release is gated by
`validate.py` and the dispatch-free script suites in CI; every skill edit is checked by a per-skill smoke
guard; and the [golden e2e](../tests/e2e/) drives one ticket end to end through `autorun` on demand — on
its first run it caught a real cross-skill regression (record below). The smoke guard is scoped to its
mapped skill: cross-skill coverage comes from the golden e2e, and the `RETIRE:` line is not yet asserted.
This page holds the record behind that summary. Which behaviours are **Experimental** is tracked only in
[`plugins/mango/principles/maturity.md`](../plugins/mango/principles/maturity.md).

**Why mango replaced its behavioural suite (1.16.0).** The 126-job behavioural suite that preceded it produced 30
reds over its whole life, of which **zero** were mango behaving wrongly: 12 were assertion wording,
10 were defects in the eval harness itself, 7 were environment, 1 was a fixture. It never caught a
cross-skill regression. Over the last 60 days it absorbed 86 commits against 25 to the behaviour
directories. Every defect it did find was a defect in itself; every defect found in mango's behaviour
was found by probing real data, by review, or in the field. The counts above are tabulated in the
1.16.0 entry of [`plugins/mango/CHANGELOG.md`](../plugins/mango/CHANGELOG.md), and the cycle records and
harness defects they were read off — every one with the method that found it — are kept in
[`tests/eval/history/`](../tests/eval/history/), so the decision is auditable rather than repeated.

The public skill/config API has been stable since 1.0 **with one exception, in 1.14.0**: the `RUN
CONTRACT`'s `force-broken` / `force-holding` condition fields and `reconcile.py --prove` are removed.
Three field runs measured the forced-case control inert — every condition reported `FORCE-UNPROVEN` —
so it was retired rather than left as ceremony. A contract carrying either field is rejected with a
named reason, and `--prove` is refused rather than silently ignored.

Though written for Claude Code, mango is not locked to it: it has run its full lifecycle on other
hosts — including Cursor, driving real tasks to merged pull requests on a production codebase, with a
different underlying model.

The **unattended lane** (`/mango:autorun`, 1.11.0) is marked **Experimental**: its gate conditions are
the shipped, field-tested ones, and it has now driven real tickets to a pull request unattended — what
stays Experimental is the exact condition set a `RUN CONTRACT` should carry and the call-count budget
proxy — with one part of the condition set now settled and removed: the forced-case positive control
was measured inert across three runs and is retired. Its safety boundaries are not Experimental — no gate is removed, the review seat is never degraded
away, and there is no auto-merge.

The **fleet runner** (`/mango:orchestrate`, 1.25.0) is marked **Experimental**: **four real fleets have run on the
anchor project, the third and fourth end to end**, but both of those were a single lane, so its speed is
unmeasured. What exists: the scheduler's unit and property tests, seven smoke fixtures, and a manual run of
two tickets on the golden e2e sample, where the first run found three defects and the second opened both
PRs and the collector PR with nothing parked and nothing merged (`CHANGELOG.md`, 1.25.0). Its first
real-project attempt never reached the scheduler's tick loop; 1.25.1 fixes the refusal that stopped it.
The second reached it but built its tickets one at a time; 1.26.0 fixes the four scheduler causes. The
third ran end to end on 1.26.0 — three PRs and the collector PR, one park answered in the inbox, nothing
merged by the fleet — but its tickets were one lane, so the speed claim is still untested; 1.27.0 cuts
the human work it needed. The fourth ran end to end on 1.27.0 — two PRs and the collector PR, one park,
nothing merged by the fleet — again one lane; 1.28.0 cuts the three human touches it caused, and 1.29.0
prepares the merge a squash-merged stack base leaves behind and asks about a dependency that predates the
PR history; 1.30.0 stops its post-merge `TREE-COMPARISON` reading BROKEN on a correct squash-merged run.
No fleet has run on 1.28.0 or later yet. Its safety
boundaries are not Experimental — it never merges, a want-decision parks, a conflict parks.

The **counted-line checker** (`scripts/check_lines.py`, 1.13.0): that the harness
parses a counted line rather than its author reading it is settled and is the point; **Experimental** is
the grammar registry's tolerance boundary — which spellings are inflection and which are a paraphrase.
Its safety boundaries are not Experimental: it reports and never rewrites, `not-checkable` is never a
pass, it adds no counted line of its own, and where it cannot run the run says so instead of claiming to
have checked.

**Evidence provenance** (1.14.0) builds on it: test evidence records the SHA of the tree
it ran against — for a containerised suite, the tree the **image was built from** — and a gate refuses
evidence from a different tree, reusing the stale-review guard's rule rather than building a second one.
Settled and not Experimental: `provenance-unknown` is a third state and never a pass, and an axis the
caller did not ask for is reported as absent rather than as clean. **Experimental** is how much of a
project's evidence the marker reaches: it binds the shipped `$ <command>` empirical-output shape, and
evidence recorded in some other shape is counted `provenance-unknown` rather than silently skipped.

The **delegation dispatch** (1.17.0): `execute` hands implementation to the
Sonnet `implementer` agent and `analysis` fans out to the Sonnet `explorer` agent. That these rows are a
choice of agent is settled; **Experimental** is the split itself, since neither agent has yet run on a
real ticket. Its safety boundaries are not Experimental: a high-stakes change stays on the main loop,
every `implementer` STOP escalates and is never re-dispatched, and not dispatching is recorded in the
Cost ledger.

**Tracker local mode** (1.18.0) lets a project with no tracker run from Markdown ticket files in
`tickets_dir`, declared as `"tracker": { "mode": "local" }`. **Experimental** is the exact surface — how
`finalise` presents the tracker update it does not run, and which phases read the ticket file — since it
has not yet run on a real project. Its safety boundaries are not Experimental: local mode is only ever
declared, never inferred from a missing key; `doctor` still fails on a missing `tracker`, an unknown
`mode` or a missing `tickets_dir`; and in local mode mango runs no tracker command at all.

The **standalone challenger** (`/mango:challenge`, 1.19.0) is the newest surface: it runs the existing
`challenger` once on a raw ticket and a range, outside the lifecycle and with no `.harness.json`.
**Experimental** is the entry surface — how the ticket and the default range are resolved — since it has
not yet run on a real project. Its safety boundaries are not Experimental: it dispatches the one shipped
`challenger` brief unmodified, its payload is the raw ticket and the range and nothing else (never a PR
body or a working doc), it writes nothing, and its output is labelled advisory and never satisfies a
review criterion or a gate.

**Releases are tagged** from 1.18.2 on: every version bump that reaches `main` gets a `v<version>` tag
and a GitHub Release carrying its CHANGELOG entry, so a version can be pinned. Earlier versions are not
tagged.

**The golden e2e (added after 1.19.2).** One unattended `/mango:autorun` on a generated sample project,
judged on artifacts by a harness-side judge (`tests/e2e/`). What it has shown so far, from the runs on
2026-11-04 to 2026-11-06 (each about $4.7–5.5 and 8–11 minutes, read from the dispatch's own result):

- **It found one real cross-skill regression on its first run.** Under 1.19.1, the evidence-provenance
  check refused the pre-change evidence that `analysis`, `design` and `execute` are required to record,
  so `autorun` stopped at Gate 4 on a correct working doc. Fixed in 1.19.2. Neither the envelope suite
  nor the smoke guard could see it: each exercises one phase.
- **After the fix: 3 consecutive fresh runs green** (22/22 assertions each) at one commit, with no
  judge change between them. The five runs between the fix and those were red only on the judge's own
  assumptions (where the working doc lives, the DISCLOSURE's file name, the wording of the
  challenger's summary). Each was corrected over wording or location, never outcome, and re-judged
  from the kept sample.
- **Break-tests.** Shipping the 1.19.1 checker under the 1.19.2 skill text turned it red for the right
  reason: the gate refused the evidence, so nothing was pushed and no PR was opened. Two breaks of the
  skill text only (dropping `--base` from the gate commands, then restoring the whole 1.19.1 skill
  text) stayed **green**: the model read the contract from the checker's own docstring and error
  output and complied anyway. So the e2e catches a regression the run cannot route around, not every
  edit that removes an instruction.
- **Not covered:** one ticket, one stack, one lane. The challenger's Bash was denied by the run's tool
  allowlist in every run, so its verdicts were by reading only.
