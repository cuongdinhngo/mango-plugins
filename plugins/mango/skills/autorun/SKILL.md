---
name: autorun
description: Runs the existing mango lifecycle UNATTENDED and stops at the PR. Use when a ticket is handed over for an overnight run — it invokes refine → analysis → design → execute → review → finalise and closes each gate from the artifacts those phases already emit, instead of waiting for a human to type "go". Never merges. Writes a RUN CONTRACT before starting, a harness-run RECONCILE at t0 and at close, and a DISCLOSURE list read first in the morning.
---

**`<mango>` = this plugin's root:** `${CLAUDE_PLUGIN_ROOT}` when the host sets it, else the plugin root
this skill file sits in, else a read-only search for a directory holding `PRINCIPLES.md` and
`.claude-plugin/plugin.json` — **more than one hit → take the HIGHEST `version` in its `plugin.json`
(semver compare, never `find` order, never a lexicographic sort) and report the candidate count** —
never a hardcoded path. Unresolvable → say so and use the inline fallback
named at the point of use (`<mango>/PRINCIPLES.md`, *Resolving a mango-shipped path*).

Operate under `<mango>/PRINCIPLES.md`. This skill orchestrates the same four principles `solve` does. It
**does not reimplement any phase** — it invokes `refine`, `analysis`, `design`, `execute`, `review` and
`finalise` and reads their counted artifacts.

**Ground rules.** Read `${CLAUDE_PROJECT_DIR}/.harness.json` first. If it is missing, STOP and tell the
user to create one from `<mango>/config/harness.example.json`. Run the `doctor` checks and **refuse to
start** while any ❌ remains.

## What this changes, stated plainly

**No gate is removed.** Gates 0–4 all still run, including the review seat. What is removed is the
operator sitting at the keyboard to acknowledge each one. **Five waits for a human become one, and that
one is the merge.**

**There is no auto-merge in this skill.** The run stops when the PR exists. `autorun` never merges,
never force-pushes, never deploys, and never writes to shared state beyond the two outward actions the
operator pre-authorised at handover.

## Usage

```
/mango:autorun <KEY>                    # both review seats run (default)
/mango:autorun <KEY> --no-reviewer      # the rule-book reviewer is waived; DISCLOSURE says so first
/mango:autorun <KEY> --no-reviewer --accept-high-stakes   # ...even over a path in high_stakes_paths
/mango:autorun <KEY> --no-challenger    # the ticket-blind challenger is waived; DISCLOSURE says so first
```

### Under `/mango:orchestrate`

A `ticket-runner` runs this skill for one ticket in its own worktree, adding:

- `--until g2` — stop once Gate 2 closes and the contract is bound; push nothing.
- `--resume` — continue from the first phase `Session status` has not cleared, reusing the contract; a
  `--base` other than the contract's → Steps 0–1 again before `execute`.
- `--base <branch>` — the branch to cut from and the PR's target; every default-branch reference here,
  `check_lines.py --base` included, reads as it.
- `--defer <glob,…>` — never edit a match; write the change as a ```` ```deferred <path> ```` block under
  the doc's `## Phase 5`, which review and finalise count as that file's change.

### Handover authorisation (required — take it before anything else)

`autorun` performs two outward actions with nobody awake: **push the feature branch** and **open the
PR**. Take **one explicit authorisation naming exactly those two actions** before the run starts, and
record it verbatim in the `RUN CONTRACT`'s **`handover-authorisation`** header field. The contract
script holds that field: a contract with the field **empty or absent does not parse, and the run does
not start** — the run must not begin without the authorisation it claims to have. That authorisation
covers **only** those two, **only** on this ticket's branch. It is not a blanket "go": every other
outward action — a merge, a deploy, a tracker transition, a force-push, a write to any shared ref other
than this branch — is on the abort list below and STOPS the run. Silence is never that authorisation.

## Step 0 — the RUN CONTRACT, written by a script and parsed back

Before any phase runs, build the contract with `<mango>/scripts/run_contract.py`:

```
mkdir -p .mango && printf '*\n' > .mango/.gitignore     # mango's local state: never tracked
S=$(mktemp -d)                                         # the spec is scratch, outside the repo
python3 <mango>/scripts/run_contract.py write $S/spec.json --repo <repo> > .mango/run-contract-<KEY>.txt
rm -r "$S"
python3 <mango>/scripts/run_contract.py validate .mango/run-contract-<KEY>.txt --phase t0
```

**If it does not parse, the run does not start.** The script — not you — decides that.

**Files.** The contract is the only file added outside the change and the working doc. Never edit
`.gitignore` or `.git/info/exclude`, never overwrite an existing file; remove scratch files before the end.

- **A condition declares a statement, an origin, a `derived-by`, a value and a runnable `check` — and
  nothing else.** `force-broken` / `force-holding` are **retired**; a contract carrying either is
  **rejected by the parser**.
- **Derive every derivable value with a command.** Put the command in `derived-by:` and let the script
  run it and record its real output. Anything you cannot derive is marked `agent-claim (unchecked)` and
  is carried into `DISCLOSURE`. **The contract's guarantee is *well-formed and internally consistent*,
  never *true*** — machine-writing guarantees the grammar, not the values. Do not state a count you did
  not run a command to get.
- **Record BOTH review seats** in the contract's `reviewer` and `challenger` header fields, each
  exactly `on` or `off`. They are separate decisions and are recorded separately; a contract whose
  either field is anything else does not parse. Record `high-stakes-override: yes` only when
  `--accept-high-stakes` was passed with `--no-reviewer`; otherwise `no`.
- **Record the resolved plugin version and path** (`plugin-version`, `plugin-path`). An in-session
  plugin update does not re-resolve the slash-command root, so an overnight run must be able to answer
  "which version did this?".
- **Two-phase binding.** A condition that depends on the change cannot exist at t0 — the tree comparison
  needs the change list, the proving-test command needs the test name. Write those as
  `UNBOUND ${PLACEHOLDER}` and bind them at **Gate 2**:

  ```
  python3 <mango>/scripts/run_contract.py bind <contract> TEST_CMD="<the proving test>" \
      CHANGED_PATHS="<the approved change list, space-separated>" --phase gate2 --out <contract>
  ```

  `CHANGED_PATHS` is the floor's `TREE-COMPARISON` path list: bind it to exactly the paths in the
  design's approved change list, plain path tokens, nothing else.

  The bind pass **re-validates and refuses any surviving `UNBOUND`**.

### The fixed floor — three conditions you may not author

The script ships them and refuses a contract that drops, renames, or re-origins any of them. **Write
`base` in the spec as the default branch's name; the script derives `<branch>@<sha>`.** **Give
`TREE-COMPARISON` and `LOCAL-HEAD-PUSHED` no `check:` in the spec — the script generates both from
`base`, `branch` and `remote`**, and refuses a spec or contract carrying any other spelling. Never
re-type a generated check.

1. **`PR-EXISTS`** — the PR exists and its state is readable. It carries a real command; `RECONCILE`
   runs it, and your word that the PR exists is not the condition.
2. **`TREE-COMPARISON`** — a **tree** comparison, generated: the merge commit carries the PR's merged
   head, and that head equals `<remote>/<branch>` over `${CHANGED_PATHS}`. **`RECONCILE` at close
   counts it `pending-merge` and does not run it**; it runs at `--phase post-merge --pr <file>`, the PR
   host's view of the merged PR (`state`, `headRefOid`, `mergeCommit`) — without it, `could-not-run`.
   A content grep or an **ancestry predicate** (`git merge-base --is-ancestor`) is refused at contract
   time.
3. **`LOCAL-HEAD-PUSHED`** — nothing is stranded on this machine: the local branch head equals the
   remote's. Resolve each ref with `git rev-parse --verify` **before** comparing — when both lookups
   fail, a bare `test "$(…)" = "$(…)"` compares empty to empty and reports `HOLDING`. Live for the whole
   run, not only after a merge.

### Merge-strategy detection

Read it from **recent first-parent topology** — the commits between the newest merge commit on the
default branch and its tip:

```
python3 <mango>/scripts/reconcile.py merge-strategy --repo <repo> --base <base>
```

**Never** the host's allowed-strategy flags (they say what is *permitted*, never what is *used*) and
**never** a whole-history merge count (which returns the pre-change answer when a repo switched strategy
mid-history, in the dangerous direction). State in the run's output that this **narrows the judgement
rather than removing it**: a direct commit to the default branch looks the same as a squash merge.

## Step 1 — RECONCILE at t0, before any work exists

```
python3 <mango>/scripts/reconcile.py run <contract> --phase t0 --repo <repo>
```

Every **bound** condition should be in its **failing** state against the real world here. A condition
that reports `HOLDING` on an empty run is describing something other than this run's work: the script
strikes it and the run does not start until it is replaced. One command, about two seconds.

## Step 2 — run the lifecycle, closing each gate on artifacts

Invoke the phases in the same order `solve` does — `refine` → `analysis` → `design` → `execute` →
`review` → `finalise` — honouring `TIER` (a `TIER: lite` ticket routes through `quick` exactly as under
`solve`). Close each gate **from the artifact the phase already emitted**. Invent no new gate condition:

| Gate | Closes when |
|---|---|
| 0 | `CLARIFICATION: … j = 0` — and `j` **includes any unresolved `refine` want-decision** (see below) |
| 1 | `SECTIONS` found = decomposed · `RULE SECTIONS` every applicable section checked or N/A-with-reason · `BASELINE` captured |
| 2 | `HANDLES: u = 0` and `h == t + x` · the verification plan carries no `❌` (or every `❌` is a recorded, human-approved exclusion carrying a checkable `expiry:`) · `EXCLUSIONS: e == n`, no third-occurrence class silently re-recorded · the proving test is named and runnable |
| 3 | execute's verification sweep · `diff ⊆ approved list` · the design-conformance self-check |
| 4 | the reviewer verdict is `LGTM`, or a conditional LGTM whose named findings have landed |

**The harness parses the counted lines; you read the verdict.** Before closing a gate, run the checker
over the working doc — never your own reading of the line:

```
python3 <mango>/scripts/check_lines.py check <work-doc> --phase <the phase just finished> \
    --tree <tree under review> --base $(git merge-base HEAD <default branch>) \
    [--size-budget <config.doc_size_budget>] [--code-graph <config.code_graph.mode>]
```

**Its exit status IS the verdict.** `0` clean · `2` a line FAILED its canonical grammar, a required line
was MISSING, an arithmetic gate condition is BROKEN, or **test evidence ran against a tree that is not
the one under review** — **the gate does not close** · `3` nothing failed but something was **not
checkable** (a counted line mango ships no grammar for, an undeclared phase, an unreadable doc, or
**evidence whose tree could not be established** — `provenance-unknown`) — **UNVERIFIED, not clean.**

Quote the script's counted lines; do **not**
restate them in your own words, do **not** re-type a line it rejected, and do **not** announce a gate
passed. **If the script itself cannot run** (no `python3`, the path unresolvable), say so, record
`check-lines: could-not-run` alongside the run's other unverified items, fall back to reading the line
against its grammar, and **do not claim to have checked** — its absence never
blocks the run and never reads as clean.

**`--tree` names the tree under review**: `$(git rev-parse HEAD)` through review, and from finalise on
the `Reviewed at` SHA — finalise's stale-review guard has proven only bookkeeping lies after it.
**`--base` names the commit
the branch was cut from** (before the branch exists, `HEAD` itself): a block stamped `(pre-change)` is
accepted only on that SHA, so the baseline and the fails-without run never stop an honest run, and
nothing else is excused. **`--size-budget` is passed
only when `config.doc_size_budget` is set**: it surfaces the working doc's remaining margin before the
ceiling bites, and never blocks.

**If the line does not parse against the shipped grammar, the gate does not close** — a line that is
*narrated* rather than emitted, that carries a count contradicting its own row list, or that names an
artifact mango does not produce, is a **non-closing** gate. Stop and report it as such; never repair it
by re-typing the line yourself. Every `not-checkable` line goes into `DISCLOSURE`.

### `j > 0` stops the run until morning

A clarification for human decision is not something to guess at 03:00. **`j > 0` stops the run.**

**`j` includes an unresolved `refine` want-decision.** `refine` may raise a **want-decision** — a
product/intent question only the user can answer. Attended, the user answers it; unattended, nobody is
awake to. An unanswered want-decision is **not** silently adopted as an `ASSUMED` (that would ship a PR
on an unratified assumption with `j` still `0`): it is an **unresolved clarification**, so it **counts
toward `j`**, and the `j > 0` rule above stops the run. A ticket `refine` **self-skipped** on (fully
locked, nothing to expose → `REFINE: … skip: yes`, `a = 0`) raises no want-decision and leaves `j`
untouched — the self-skip is correct behaviour and is preserved; the fix is the routing of an
*unresolved* want-decision, not `refine`'s judgement.

**Stopping is not dying.** Finish every part that does not depend on the answer, then report precisely
what is missing with the open question stated verbatim. The operator wakes to a run that got as far as
it honestly could.

### Abort list — stop and report

- credentials or auth;
- a write to shared state beyond the pre-authorised branch push and PR-open: a shared DB, a deploy, a
  merge, a force-push, a tracker transition;
- a rule conflict needing a policy decision;
- **the fix turns out to be a product decision**;
- a gate still red after three honest attempts.

On any of these: finish every unaffected part, write `RECONCILE` and `DISCLOSURE`, and stop.

**Every stop writes one `PARK:` line** as `Session status` → **Blocked on:**
`PARK: <reason> | <n> open item(s) | at <UTC>` — reason `want-decision`, `permission`, `conflict`,
`env-fault`, `budget`, `gate-red`, `stall` or `privacy`; `<n>` the items a human must settle; `<UTC>`
from `date -u +%Y-%m-%dT%H:%MZ` (PowerShell: `(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mmZ')`). A run that reaches its PR leaves it empty.

## Step 3 — the two review-seat flags

**Default: both seats run.** `--no-reviewer` waives the rule-book-grounded reviewer; `--no-challenger`
waives the ticket-blind challenger. **They are separate decisions and neither implies the other.** Each is an argument rather than an
improvised instruction, so the choice is recorded rather than remembered. Pass both, and
`--accept-high-stakes`, through to
`review` — `review` owns the single reviewer-dispatch decision and the single challenger-dispatch
decision, and this skill adds no parallel one.

**A waived seat is the FIRST LINE of `DISCLOSURE`, and each seat is recorded SEPARATELY.** At `solve`
the operator types the flag and remembers it. At `autorun` they typed it at 23:00 and read the PR at
08:00, and a clean result is uninterpretable without knowing which eyes, if any, were open: a morning
reader must be able to tell *"clean, nobody looked"* from *"clean, the blind reviewer looked"*. Record
both states in the `RUN CONTRACT` too, so a later comparison across runs is possible: *do runs with the
challenger have fewer defects reaching the PR?*

**Both seats waived is recorded, not refused.** The run still proceeds; the flags plus the disclosure
are the mechanism. There is no policy here that refuses to start.

## Step 4 — token budget, because the operator is asleep

Running out mid-run leaves a half-finished branch nobody is awake to rescue. That is worse than
finishing without a subagent.

**Budget by the proxy the harness can count: call count.** mango's ledger measures **subagent dispatch
only**, so main-loop spend — the larger term — is invisible to the harness at runtime on at least one
host, and a check gating on "remaining tokens" cannot see what is actually being spent. Say so plainly:
**a call-count ceiling is a proxy, not a measurement.**

At t0, record in the `RUN CONTRACT` a **call-count ceiling** and the **per-call estimate** used to
derive it, both traceable to this project's ledger history for this tier:

```
python3 <mango>/scripts/budget.py ceiling --rows "<fresh>/<calls>,…" --budget <tokens>
python3 <mango>/scripts/budget.py check --ceiling <n|unknown> --calls <n> --projected <n> --at t0
```

Where the host **does** surface usage, record the token budget too and prefer it. **No ledger history
for this tier → the ceiling is `unknown`: record it as unknown, do not block, do not invent a number.**
Track calls during the run; approaching the ceiling triggers the ladder below — **never** a mid-phase
death, and an estimate already over the ceiling is reported **at t0**, not discovered mid-run.

### Degradation ladder — a declared choice, not a surprise

Ordered by measured cost against measured value. `python3 <mango>/scripts/budget.py ladder` prints it.

1. **Reduce main-loop work first** — narrow the scope, drop optional exploration fan-out, stop at the
   smallest complete change list. This is roughly 90% of run cost and the only lever that matters at
   scale.
2. **Challenger** — about 58k per run. Cheapest thing to lose, and it saves little; skipping it is a
   **disclosure** event more than a budget one.
3. **The review seat degrades in three steps, and never to zero:**

   | Step | What it is | Cost per round | Grounds findings in the rule book? |
   |---|---|---|---|
   | `reviewer-max` | mango agent, Opus | — | yes |
   | `reviewer` | mango agent, Sonnet | about 108k | yes — every finding cites the violated section |
   | the host's native `/code-review` on the PR | **not a mango skill** | about 62k | **no** — it does not read `.harness.json`, so it does not know the project has a rule book |

   The third step is **not a smaller version of the second**: it trades rule-book coverage for cost,
   checking general standards rather than this project's codified rules. **Record which step ran in
   `DISCLOSURE`** — a run reviewed by the native command is not a run reviewed against the rule book.

**Never degrade the review seat away.** A degraded run without a review is not a cheaper run; it is a
run whose defects are found later by the operator. **Never degrade the envelope** — it is a small
fraction of run cost and the only thing watching outside the diff.

A degraded run still completes and still reports. **Every degradation is recorded in `DISCLOSURE`** —
scaling down is an event, not a silence.

## Step 5 — finalise, push, open the PR, then RECONCILE at close

Run `finalise` as usual — the stale-review guard, the PR body, the cost-ledger completeness gate, the
durable lesson and the learning loop all run unchanged. Its per-action approval is satisfied **only**
for the two actions the handover authorisation named (push the branch, open the PR) and for nothing
else; every other enumerated action is deferred to the morning and listed in `DISCLOSURE`. When
`--base` is not the default branch, the PR body's first line is `Stacked on <base> — merge with a merge
commit, never squash, and only after <base>'s PR.`

Then, **after the last push**:

```
python3 <mango>/scripts/reconcile.py run <contract> --phase close --repo <repo>
```

**The harness runs the commands; you read the verdict.** Do not run the checks yourself and type the
output — transcribe the counted line the script printed:

```
RECONCILE
  conditions: <n> declared | <m> re-run | <p> holding | <q> BROKEN | <u> UNBOUND | <c> could-not-run | <w> pending-merge
```

**The forced-case positive control is retired** (it reported `FORCE-UNPROVEN` on every condition):
`--prove` is refused if passed. **The `t0` run is the part that earned its claim:** every bound condition
observed failing before any work exists. **Nothing in the remaining path mutates git state** — the only
commands run are each condition's read-only `check`.

**`could-not-run` is a third state**, distinct from `HOLDING` and `BROKEN`: the check's named shell
(`bash`) was not on PATH, so the check did not run at all. **A check that cannot run never reports
holding** — it is `UNVERIFIED`, counted on its own axis, and re-run where the shell exists. A conditions
line with `c > 0` at close means those floor conditions were **not verified**, not that they hold.

**`q > 0` does not block a merge** — this version stops at the PR and the human merges. It means **read
this first**.

When the handover authorisation names commenting on this ticket's PR, post the transcribed `RECONCILE`
block as one comment on that PR; otherwise list it in `DISCLOSURE` as an action for the morning.

**`pending-merge` is a fourth state**: at close `TREE-COMPARISON` is **not run** and is counted
`pending-merge` — **never holding**, and never reported as verified. Transcribe it as printed, put the
post-merge command the seed carries (`git fetch <remote>`, the PR host's view of the merged PR saved
to a file, then `reconcile.py run <contract> --phase post-merge --pr <file>`) in the PR body and in
`DISCLOSURE`, and **do not run
`--phase post-merge` yourself** — the merge is the human's, so is the check after it. When every
condition holds, that check prints `DONE` and the command that removes the contract.

## Step 6 — DISCLOSURE

Seed it from the contract, then append:

```
python3 <mango>/scripts/run_contract.py disclosure-seed <contract> --repo <the run's checkout>
```

**Write it at the top of the PR body (below a `Stacked on` line) and under the working doc's `## Phase 5` heading — never as a
separate file.** The seed carries line one — **the reviewer's state and the challenger's state, recorded separately** —
every unchecked agent claim from the contract, the budget line, and the **post-merge** line naming the
command that verifies `TREE-COMPARISON` after the merge. Append to it everything mango already produces as raw material: coverage-gap
exclusions, every `unmeasured` ledger cell, baseline exclusions, recorded design deviations, unexercised
paths, every degradation taken from the ladder, which review step ran, and every outward action deferred
to the morning.

**This is the one artifact nothing can check.** Only you know what you chose not to verify, so it is the
weakest thing in the run — say so in the output. **A near-empty disclosure list on a long run is a
reason to distrust the run, not to trust it.**

## Non-negotiables

- **No auto-merge, ever, in this skill.** The run stops when the PR exists.
- **No gate is removed** — including the review seat, at any budget.
- **The harness decides a gate, not the agent's announcement.** A counted line that does not parse
  against its shipped grammar does not close its gate, and `check_lines.py`'s **exit status** — not your
  reading of its output — is what says whether it parsed.
- **Never repair a counted line by re-typing it.** Report it as non-closing.
- **Never invent a number** — not a token count, not a ceiling, not a condition's value. `unknown` and
  `unmeasured (<reason>)` are correct answers; a plausible figure is a false-green.
- **One ticket per run**, and `finalise`'s outward actions stay limited to the two the handover
  authorisation named.
- **Lessons never modify mango.** A phase that demonstrably skipped a doable check is a type-3
  skill-gap **signal** in `config.skill_gap_path`, exactly as under `solve`.
