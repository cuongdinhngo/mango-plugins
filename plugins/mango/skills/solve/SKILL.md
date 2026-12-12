---
name: solve
description: Orchestrator for the full mango ticket lifecycle. Use to run analysis → design → execute → review → finalise in order on one ticket, holding every gate. Resumes from the working-doc Session status. This is a skill, not an agent, because gates must pause in the live conversation.
---

**`<mango>` = this plugin's root:** `${CLAUDE_PLUGIN_ROOT}` when the host sets it, else the plugin root
this skill file sits in, else a read-only search for a directory holding `PRINCIPLES.md` and
`.claude-plugin/plugin.json` — **more than one hit → take the HIGHEST `version` in its `plugin.json`
(semver compare, never `find` order, never a lexicographic sort) and report the candidate count** —
never a hardcoded path. Unresolvable → say so and use the inline fallback
named at the point of use (`<mango>/PRINCIPLES.md`, *Resolving a mango-shipped path*).

Operate under `<mango>/PRINCIPLES.md`. This phase orchestrates all four principles by
running each gated phase in order and refusing to cross any gate on your behalf.

**Ground rules.** Read `${CLAUDE_PROJECT_DIR}/.harness.json` first. If it is missing, STOP and tell
the user to create one from `<mango>/config/harness.example.json`.

State up front, verbatim: **"I stop and wait for you at every ✋ gate."**

## Arguments

`/mango:solve <KEY> [--no-reviewer [--accept-high-stakes]] [--no-challenger]`

**Waiving review is TWO decisions, not one — two flags, each defaulting to its seat RUNNING.**
`--no-reviewer` waives the rule-book-grounded reviewer; `--no-challenger` waives
the ticket-blind challenger. **Neither implies the other.** Waiving is a **deliberate decision recorded as an
argument**, never an improvised mid-run instruction: pass both flag states to `review`, which owns the
**single** reviewer-dispatch decision (step 1) and the **single** challenger-dispatch decision (step 2)
— do not build a second one here; pass `--accept-high-stakes` through too. Record `REVIEWER: ON | OFF (--no-reviewer)` and
`CHALLENGER: ON | OFF (--no-challenger)` in the working doc, **separately**, and report the resulting
clean verdict as `clean (reviewer only — CHALLENGER: OFF)`, `clean (challenger only — REVIEWER: OFF)`,
or `clean (nobody looked — REVIEWER: OFF, CHALLENGER: OFF)` rather than a bare clean. Both waived is
**recorded, not refused**: the flags plus the record are the mechanism.

**Unattended runs use `/mango:autorun <KEY>` instead of this skill.** `solve` holds every gate in the
live conversation and waits for a human; `autorun` runs the same phases and closes each gate from the
artifacts they emit, stopping at the PR. Same two flags, same defaults.

## Orchestration stays in the live conversation

Run the orchestration here, in the **live conversation** — never hand it to a subagent. Every gate,
every Gate-0 question, and every per-action approval must reach the human in this conversation.

## Preflight (fail-fast)

Before starting the pipeline, run the `doctor` checks against `${CLAUDE_PROJECT_DIR}/.harness.json`.
**Refuse to start** while any ❌ remains — name exactly what to fix (point the user at `/mango:doctor`
and `/mango:init`). No partial run on a broken config.

## Order

Run, in strict order, holding the gate at each step. After analysis declares `TIER`, **honour it**:

- **`TIER: lite`** → route the rest of the work through the `quick` skill (single combined pre-code
  gate → execute → reviewer-only check → final gate). No challenger, no full matrix, no fan-out.
- **`TIER: full`** → the existing five-phase flow below.

A user may invoke `/mango:quick <KEY>` directly to force the lite lane.

**Phase 0 — `refine` runs FIRST (branch on what it finds).** Before analysis, run `refine` on the raw
input. It scans the project, TRIES to expose the unresolved product-decisions, and its count IS the
branch:

- **premise-falsified (a source the ticket references as ALREADY EXISTING does not resolve)** →
  `refine`'s premise check emits `PREMISE FALSIFIED: …` and the lifecycle **STOPS there**, before
  analysis and before any investigation. Do not route it into archaeology; the human confirms the
  reference, corrects the ticket, or declares it synthetic. A **to-be-created** path never triggers
  this, and an ambiguous one is surfaced rather than blocking.

- **skip (0 unresolved product-decisions)** → refine records `refine skipped: 0 unresolved
  product-decisions` and hands straight to `analysis`. refine must **not** be a tax on a clear ticket.
- **ticket-refine (≥1 unresolved, single deliverable)** → refine resolves the HOW (how-decision, cited),
  asks the WANT (want-decision, want-language), marks any handed-back want-decision `ASSUMED (awaiting
  ratification)` (mandatory tag + explicit next-gate confirm), runs the 1-dispatch exposure-checker,
  emits the refined ticket as counted artifacts, then → `analysis`
  (the refined ticket is its input).
- **epic-path (the exposed work spans multiple independent deliverables)** → run the **epic path**:
  `analysis(epic) → design(epic) → breakdown → N× ticket-lifecycles`. `analysis(epic)`/`design(epic)`
  are **deliberately thin** (architecture-level: vet the DIRECTION, estimate epic-wide blast radius,
  map which modules/layers change — **only enough to split**, never per-ticket or line-level).
  `breakdown` then emits a **counted** ticket list with a per-ticket INVEST self-check and **holds a
  ✋ human gate — the human ratifies the split before any ticket executes.** Each ratified ticket then
  runs its **own** full lifecycle (one ticket per run). **Epic-path maturity:** `breakdown`'s
  **re-ratification** behaviour is **Experimental** and its exact boundary sizing is expected to be
  refined by retro; the rest of the path is **Stable** (see `<mango>/PRINCIPLES.md`,
  Maturity).

refine holds **no gate of its own** — its want-decision questions are its interaction, and its output is
challenged at Gate 1. It **exposes for the human to decide and never authors intent** (the same
descriptive/normative boundary `codify` holds for rules).

1. `analysis` → **Gate 1** (and Gate 0 if `j > 0`) — STOP for approval; declares `TIER`.
2. `design` → **Gate 2** — STOP for approval.
3. `execute` → Phase 3 (autonomous) → flows into review.
   - **`execute → (design-invalidated) → design re-gate`:** if execute hits its *design-invalidated*
     escalation (a test proves the approved Gate-2 approach cannot work), it STOPS instead of
     flowing to review. Surface the options, then **re-open Gate 2** with a revised approach (which
     must re-pass design's Assumptions check and verification plan) before any further execute. Never
     continue with a known-broken approach.
   - **stuck-detector:** if execute hits `config.stuck_threshold` failed attempts at the same
     failing signature, it STOPS and escalates to the user rather than retrying further.
4. `review` → **Gate 4** — STOP only if not clean; loop back as needed. On a clean verdict, `review`
   records a `Reviewed at <sha>` marker (commit SHA + reviewed files). **Carry that reviewed SHA
   across the review→finalise transition.** If `execute` or `design` runs **again** after a clean
   review (a loop-back), the review is **stale** — drop the marker and require a fresh review before
   finalise.
5. `finalise` → **final gate** — STOP; one separate approval per outward action. **Stale-review
   guard (mechanical, file-set — never commit count):** before any outward action, finalise diffs the
   live tree against the `Reviewed at` marker, **exempts** the working doc / bookkeeping paths, and
   **refuses** the PR (routing back to `review`) iff any *remaining* source file changed **beyond the
   reviewed set** — the working-doc/marker bump alone never trips it, and a bare "go" does not override
   it. Always captures a **durable lesson** (independent of deferred rows) to `config.lessons_path`, and
   runs the **learning loop** on it: split into atomic claims → classify (a **proposal**) → recurrence /
   supersession → the **falsification check in front of** the ratification gate → **propose** each
   promotion into a **PROJECT** file. Every classification and promotion is ratified **per claim** at the
   final gate; a type-3 skill-gap is a **signal** in `config.skill_gap_path`, and **no lesson edits a
   mango skill**.

**Cross-ticket promotion runs OUTSIDE this orchestrator — `/mango:promote`.** A step at the tail of one
ticket's `finalise` sees only that ticket's claims, so promotion whose trigger is **recurrence across
tickets** cannot live there. `finalise` still classifies, dedups, falsifies and proposes **this** ticket's
claims (steps `3a`–`3e`). When a claim's `seen:` list crosses **2 ticket keys**, `finalise` states at the
final gate that `/mango:promote` is the cross-ticket pass — and **the human runs it between tickets**.
`solve` never invokes it: it holds gates in this conversation and runs **one ticket per run**, and a
cross-ticket pass is neither. `promote` proposes only; nothing is written without a per-candidate ratify.

**Resume** from the working-doc `Session status` block: read it, determine the current phase, and
continue from there rather than restarting. The working doc's placement follows
`config.work_doc_mode` (default `auto`) — a **separate** `<config.work_dir>/<KEY>.work.md` for a
tracker-hosted ticket, or **appended below a raw-ticket separator line** inside a local-file ticket.
Either way the raw ticket portion stays above the separator and is never mixed with the design, so
the challenger payload (`review`) can always exclude the working-doc portion.

**Set the mode here, and route the committed-stub shape to `separate` even under `auto`.** `auto` does
**not** mean "always embed into a local file". Before the first phase writes anything, classify the
ticket and set the working-doc mode accordingly:

- **tracker-hosted ticket** → **`separate`** (`<config.work_dir>/<KEY>.work.md`).
- **committed-stub ticket** — a local-file ticket that is **ALSO a committed, tracked scaffold stub**
  (e.g. an epic child-ticket stub committed by `breakdown`) → **`separate`**, even under `auto`.
  Embedding the mutable working doc inside a committed tracked file leaves every phase's edits as
  uncommitted changes to a **tracked** file, fragile to any stray subagent git-state op.
- **plain local-file ticket** (untracked, or a tracked file that is not a scaffold stub) → embed below
  the separator, as `auto` describes above.

Record the resolved `work_doc_mode` and the working-doc path in `Session status` so every later phase
(and the challenger payload construction in `review`) reads the same answer. This is **guidance + a
sensible default**, matching `analysis` and `breakdown` — not a behavioural gate.

## Closing a gate on a counted line

**The harness parses the counted lines; you read the verdict.** Before closing a gate, run the checker
over the working doc — never your own reading of the line:

```
python3 <mango>/scripts/check_lines.py check <work-doc> --phase <the phase just finished> \
    --tree <tree under review> --base $(git merge-base HEAD <default branch>) \
    [--size-budget <config.doc_size_budget>]
```

**Its exit status IS the verdict.** `0` clean · `2` a line FAILED its canonical grammar, a required line
was MISSING, an arithmetic gate condition is BROKEN, or **test evidence ran against a tree that is not
the one under review** — **the gate does not close** · `3` nothing failed but something was **not
checkable** (a counted line mango ships no grammar for, an undeclared phase, an unreadable doc, or
**evidence whose tree could not be established** — `provenance-unknown`) — **UNVERIFIED, not clean.**

Quote the counted lines the script printed; do **not**
restate them in your own words, do **not** re-type a line it rejected, and do **not** announce a gate
passed. **If the script itself cannot run** (no `python3`, the path unresolvable), say so plainly, record
`check-lines: could-not-run` alongside the run's other unverified items, fall back to reading the line
against its shipped grammar, and **do not claim to have checked** — the checker's own absence never
blocks the run and never reads as clean.

**`--tree` names the tree under review**: `$(git rev-parse HEAD)` through review, and from finalise on
the `Reviewed at` SHA — finalise's stale-review guard has proven only bookkeeping lies after it. So evidence a phase recorded against a different tree — a
container built before the last edits landed — is refused rather than trusted. This is the
stale-review guard's rule pointed at test evidence, not a second mechanism. **`--base` names the commit
the branch was cut from** (before the branch exists, `HEAD` itself): a block stamped `(pre-change)` is
accepted only on that SHA, and nothing else is excused. **`--size-budget` is passed
only when `config.doc_size_budget` is set**; it surfaces the working doc's remaining margin before the
ceiling bites and never blocks.

The human still holds every gate: the checker decides whether the *artifact* is well-formed, never
whether the work is approved. A clean verdict is a precondition for putting the gate to the human, not a
substitute for their answer.

## Non-negotiables

- **Never skip or self-approve a gate.** Silence ≠ approval.
- **A counted line closes a gate only when the harness parsed it.** Run `check_lines.py` and let its
  exit status answer; never restate its verdict and never repair a rejected line by re-typing it.
- **No outward action without explicit per-action approval.**
- **Writes via CLI, not MCP** (`config.tracker.cli`).
- **Do not widen scope.** Stay inside the approved change list.
- **"Outgrew its ticket" nudge — never auto-absorb an expansion.** Track the declared `SCOPE`/`TIER`.
  If at any gate the **realized** scope crosses **up a tier** (especially S/M → L), or the
  change-list / diff materially exceeds the approved one, **stop at the next gate** and surface that
  the card has **outgrown its original scope**. Ask the human to either formally **re-scope** (update
  the working-doc `SCOPE`, and the branch/PR type if the change type drifted from the branch type) or
  **split** the excess into a follow-up ticket. Flag any **branch/PR-type drift** (e.g. a `fix`
  branch now carrying a feature). Record the re-declaration in the Decision log. Never silently
  absorb the growth into the working doc.
- A mid-run **"do the full thing"** instruction **resets coverage to the literal ticket text**:
  re-derive every matrix row from scratch; prior deferrals expire.
- **One ticket per run.**
- **Reject any phase that reaches a gate with an unfilled matrix column.**
- **Process corrections become repo artifacts.** When the user corrects how a phase behaves, log it
  to `config.lessons_path` AND fix the offending skill/doc in the same session — where "the offending
  skill/doc" means a **PROJECT-owned** file (the rule book, the project's agent brief, a project doc).
  **A mango skill is never the in-session fix:** a mango phase that demonstrably skipped a doable check
  is a **type-3 skill-gap SIGNAL** recorded in `config.skill_gap_path` for mango's maintainer, who
  changes mango only through a normal version. No lesson edits a mango skill (see `PRINCIPLES.md`, The
  learning loop) — the correction is still logged and still lands as a repo artifact, in the project.
- **Emit a Cost-ledger row per dispatch return (mechanical, not narrated).** The ledger is **not**
  bookkeeping to remember "as you go" — a thing the model can silently forget (an unenforced artifact
  is a coin flip). Instead: **when a subagent dispatch returns** (reviewer, challenger, extractor,
  implementer, explorer fan-out, each review round), **append one ledger row from that return's usage block** — phase,
  dispatch name, round, tokens — as an **immediate, non-optional by-product of dispatching**. The rule
  is mechanical: **a ledger row is emitted per dispatch return; a run that dispatched N subagents ends
  with N rows.** (This is the ledger's "teeth" — not a gate that blocks, but a mechanical emission so it
  can't silently not-happen; the harness surfaces each subagent's token usage on return, so the row is
  transcribed from that, not invented.) **Every row carries a value or an honest marker — never a
  silent blank.** A dispatch retrieved by **blocking** on its result (a synchronous `TaskOutput`-style
  retrieval) can return **no `<usage>` block**, whereas one that lands as a **`task-notification`
  carries it** — and the orchestrator **blocks on its first dispatch**, so that one row systematically
  loses its tokens if nothing recovers them. To keep every row honest, in priority order: **(a)** prefer
  a retrieval path that carries `<usage>` — let a dispatch complete as a `task-notification`, or
  **re-query the completed task's usage record** after a blocking return — so even a blocked dispatch
  gets a real number; **(b)** only if the environment truly cannot surface usage for a blocked dispatch,
  record that cell as the explicit value **`unmeasured (blocking retrieval)`** — never a fabricated
  number and never a silent blank. Every dispatch row thus ends with either a real token count or an
  explicit `unmeasured (<reason>)` marker naming the reason.

  **`unmeasured` is the EXPECTED, CORRECT value on a host that does not surface subagent usage at
  all.** Not every host returns a `<usage>` block; where none is available for any dispatch, **every**
  row honestly reads `unmeasured (host does not surface usage)` and that ledger is **complete** — the
  marker names the condition, not a host by name, and mango neither degrades nor blocks because of it.
  Writing the marker is the **right** outcome there; **inventing, estimating, or back-filling a
  plausible number is a false-green and is forbidden**, as is leaving the cell blank. The ledger stays **descriptive**: it records facts and never
  itself decides to cut a check, a gate, a critic, or evidence detail. It measures **subagent dispatch
  only** — main-loop output noise is **not** measured by mango (see `finalise`). `finalise` surfaces the
  one-line summary (total + top cost driver). See `/mango:budget` for the safety axis and the
  human-gated `token_optimizer` adoption; mango tolerates RTK's compact Bash output but **never depends
  on it** — RTK absent, the run is identical.
- **Emit deltas into the response, not full artifacts (response-token discipline).** The working doc on
  disk is the **single source of truth** and stays **complete on disk**. When you report a **partial
  update** into the conversation — a new ledger row, a just-filled matrix cell, a new decision-log line —
  emit **only that changed portion** (the **delta**) and **reference the unchanged rest** ("ledger
  **unchanged except** row N"; "matrix **unchanged except** AC-3"). Do **not** reprint the whole ledger /
  matrix / proof-manifest / working doc into the response on each update — that is the dominant
  output-vs-input cost and adds no signal. This changes **only what is re-printed into the response**,
  never what is **written to disk**: the full artifact is written **complete on disk** and the v1.6
  **content-completeness gate** still runs unchanged (emit-less-into-the-response ≠ store-less-on-disk).
  **Never** drop a row, cell, or evidence detail to save tokens — a delta references the rest, it does
  not delete it.
