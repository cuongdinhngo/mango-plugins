---
name: analysis
description: Phase 1 of the mango ticket lifecycle. Use when starting work on a ticket — pulls the ticket, opens the working doc, and decomposes every section into a counted C/R/G/AC requirements matrix with AC validation and a clarification tally. Stops at Gate 1.
---

**`<mango>` = this plugin's root:** `${CLAUDE_PLUGIN_ROOT}` when the host sets it, else the plugin root
this skill file sits in, else a read-only search for a directory holding `PRINCIPLES.md` and
`.claude-plugin/plugin.json` — **more than one hit → take the HIGHEST `version` in its `plugin.json`
(semver compare, never `find` order, never a lexicographic sort) and report the candidate count** —
never a hardcoded path. Unresolvable → say so and use the inline fallback
named at the point of use (`<mango>/PRINCIPLES.md`, *Resolving a mango-shipped path*).

Operate under `<mango>/PRINCIPLES.md`. This phase enforces principle 1 (Think before
coding) via the `CLARIFICATION` tally, the `AC validation` table, the `SECTIONS found = decomposed`
count, and the requirements matrix.

**Ground rules.** Read `${CLAUDE_PROJECT_DIR}/.harness.json` and ground every rule in
`config.rulebook_path`. If `.harness.json` is missing, STOP and tell the user to create one from
`<mango>/config/harness.example.json`. Tracker READS may use `config.tracker.read_mcp`
(if set); never write anything in this phase.

## Steps

1. **Pull the ticket.** When `config.tracker.mode` is `"local"`, read `<config.tickets_dir>/<KEY>.md`
   — no tracker call, no paste; if that file is missing, STOP and name the path to create. Otherwise
   read it via `config.tracker.read_mcp` (or ask the user to paste it if no read MCP is configured). **Request the full field set in one read** — a tracker read can default
   to a minimal field set (e.g. summary + status) and return an empty description, wasting a
   re-fetch. Request `config.tracker.fields` if it is set; otherwise request a sensible full default
   (description/body, type, labels, parent, priority). Capture the raw ticket text verbatim — later
   phases re-derive from it.

   **Premise check — before decomposing anything.** Resolve every source the ticket references **as
   already existing** (path, file, symbol, config key, table, route) against the checkout, using
   `refine`'s premise check — the same classification (**referenced-as-existing** must resolve /
   **to-be-created** never counts as missing / **ambiguous** is surfaced, never blocking), the same
   **resolvable-identifier** scope (a path / file / symbol / config key / table / route a grep can
   decide — a prose noun like "the dashboard banner" is ambiguous, never a falsified premise), the same
   `PREMISE FALSIFIED: …` halt, and the same
   `PREMISE: <r> reference(s) checked | <m> missing | <a> ambiguous (surfaced, not blocking)`
   counting line — both emitted **verbatim, prefix included, before any table or prose** (a narrated
   count is an addition, never a substitute). Do **not** invent a parallel mechanism. When `refine` already ran it this session,
   carry its line forward instead of re-running it. On a miss, **STOP for the human before any
   decomposition or blast-radius investigation** — do **not** hunt for a renamed or moved equivalent
   and do **not** reconstruct history; a falsified premise is the human's to resolve (confirm the
   reference, correct the ticket, or declare it synthetic).

   **Advisory recall — surface the matching claims (never inject, never block).** Using `refine`'s
   advisory recall (the same mechanism — do **not** invent a parallel one), read the claim records in
   `config.lessons_path` (shape: `<mango>/templates/claim-record.md`) and **surface** the
   claims this ticket matches: **type 1 by SYMBOL** (its `handle: symbol:<import/API>` appears in the
   ticket / change area / imports), **type 2 by HANDLE** (its `handle: <class-slug>` names a class the
   change-list touches — keyed by neither symbol nor area, so match on the **shape of the change**: a
   **shared vocabulary** (shared/generated type, symbol, enum, schema name), a **new core module** other
   modules will import, or a **value threaded through callers**; none of the three present → surface
   nothing), **type 5 by AREA** (not by symbol; carry its `verified-at:` stamp on
   the environment sub-shape), **type 6 by THE FINDING** that would otherwise be re-raised (with its
   `expiry:`). A claim marked `retired:` is **SKIPPED**. Recall **surfaces only**: it never injects a
   requirement or an acceptance criterion, never adds a matrix row of its own, never blocks a gate, never
   edits a file. Emit the counted line verbatim (every run, zero included), and when `refine` already ran
   it this session, carry its line forward instead of re-running it:

   `RECALL: <n> claim(s) surfaced | <s> by symbol | <h> by handle | <a> by area | <f> by finding | <r> retired skipped — advisory (blocks nothing)`

   A surfaced claim that the human or this phase judges relevant on its merits may of course become a
   matrix row — but that is a **decision recorded here**, never something recall did on its own.
2. **Open the working doc — placement by where the ticket lives.** The working doc is the mutable
   state doc carrying all five phases, built from `<mango>/templates/ticket.md`. Choose
   its placement from `config.work_doc_mode` (`auto | separate | embed`, default `auto`):
   - **tracker-hosted ticket** (the ticket lives in the tracker, not as a repo file) → always a
     **separate** file `<config.work_dir>/<KEY>.work.md` (default `work_dir` = `tickets_dir`).
   - **local-file ticket** (the ticket is itself a file in the repo, e.g.
     `<config.tickets_dir>/<KEY>.md`) → under `auto`/`embed`, **append** the working doc to that same
     file **below a clear raw-ticket separator line** (the exact line
     `<!-- ===== MANGO WORKING DOC (below this line is NOT part of the raw ticket) ===== -->`), so
     there is one file, not a duplicate. Under `separate`, still write `<KEY>.work.md`.
   - **committed-stub ticket** (a local-file ticket that is ALSO a committed scaffold stub, e.g. an
     epic child-ticket stub committed by `breakdown`) → prefer **`separate`** even under `auto`:
     embedding the mutable working doc in a committed, tracked stub leaves its edits as uncommitted
     changes to a tracked file, fragile to a stray subagent git-state op (see `config.work_doc_mode`).
   Whichever placement is chosen, the **raw ticket portion stays above the separator** and the
   working-doc portion below it; **never** mix design/matrix/rationale into the raw ticket text. This
   separation (separate file, or below the separator line) is what lets the review phase hand the
   challenger only the raw ticket without leaking the design — preserving the challenger-blind
   guarantee in both modes. Record the chosen `work_doc_mode` and the working-doc path in
   `Session status`.
3. **Decompose EVERY section.** Using `config.ticket_header_schema` (which maps each ticket header
   to C/R/G/AC), turn every ticket section into requirements-matrix rows. Each row: ID, Source,
   Verbatim, Interpretation, Ph1 evidence, Status. Emit the count line:

   `SECTIONS: <n> found (names) | <n> decomposed | ROWS: C=.. R=.. G=.. AC=..`

   Sections found MUST equal sections decomposed.

   **Freeform tickets.** If the ticket has no sections matching `config.ticket_header_schema`,
   **synthesize** the C/R/G/AC matrix from the prose, set `STRUCTURE: synthesized` in the working
   doc, and raise a mandatory Gate-0 item: *"Confirm my reading of this freeform ticket before I
   investigate."* This folds into the `CLARIFICATION` tally below (it counts toward `j`), so a
   synthesized reading always stops at Gate 0 until the human confirms. Structured tickets set
   `STRUCTURE: native`.
4. **AC validation table — and a falsifiability check.** Independently re-derive every concrete
   acceptance value (numbers, thresholds, counts, formats). Each mismatch between the ticket's stated
   value and your computed value becomes a **Gate-1 question carrying the computed value** — never a
   silent correction.

   **Every acceptance value must be either falsifiable or an explicit manual-check exclusion.** For
   each AC, its value must be **falsifiable** — a measurable/greppable definition that a test or grep
   could disprove (e.g. "a named element with property X is present", "count == N", a threshold), not
   a vague adjective ("looks clean", "is fast", "works well"). An AC that is **not** falsifiable must
   instead be recorded up front as an **explicit manual-check exclusion** (unmeasurable → a human
   verifies it; logged as a coverage-gap exclusion in the working doc, reusing the existing
   coverage-gap-exclusion machinery — do not invent a parallel one). **A manual-check exclusion logged
   here carries the same `expiry:` (checkable by a non-author) and `seen:` recurrence discipline as any
   coverage-gap exclusion** (see `design` step 6); it is counted in design's Gate-2 `EXCLUSIONS:` line.
   An AC that is **neither**
   falsifiable **nor** a recorded manual-check exclusion is **flagged by this step** and **may not
   carry a matrix `✅`** — a bare self-reported `✅` cannot stand in for an unmeasurable or unbuilt
   thing. Where a vague word is the only blocker, pin it to a measurable form as a Gate-1 question
   (carrying your proposed definition), exactly as an AC-value mismatch is raised.

   **Uncodified-standard nudge (detect-and-surface — never silently apply, never silently ignore).**
   When you find yourself **applying a standard at a gate** — an AC validation, a rule-compliance
   judgment, or a review criterion (a spacing/contrast constant, a naming convention, a threshold) —
   that has **no codified rule** in `config.rulebook_path`, do **not** silently enforce it and do
   **not** silently drop it. **Surface it as an uncodified-standard item** and **nudge the human to
   ratify it** through `codify`'s provisional→ratify flow (reuse that existing machinery — do not invent
   a parallel one). mango **detects and surfaces; the human ratifies; mango never authors the rule.**
   Until it is ratified, the standard may **not** silently gate-block as if it were codified — an
   uncodified standard creates gate-block ambiguity exactly because no one chose it, and this removes
   that ambiguity by putting the choice in front of the human.
5. **Clarification tally.** Emit:

   `CLARIFICATION: <M> raised | <k> self-resolved (cited) | <j> for human decision`

   Self-resolved items must cite the source (rulebook §, code `path:line`, ticket line). **If j > 0,
   STOP at Gate 0** and ask the human those questions before going further.

   **`j` also counts any unresolved `refine` want-decision carried forward.** A want-decision `refine`
   raised but that has **no answer available** — the run is unattended, or the user never handed it
   back — is an unresolved clarification for human decision, so it folds into this `j` (it is **not** a
   silent `ASSUMED`). A want-decision `refine` self-skipped on, or the user already answered, does not
   reach `j`. This is what lets `autorun`'s `j > 0` stop rule catch a want-decision it never promised to
   ask at 03:00.
6. **Universal inventory.** For any requirement saying "all/every/no", build a numbered inventory
   of the affected items with total **N** (this N is the denominator later phases prove against).
   When a requirement is a counted **"do X for each of N"** (it maps onto this numbered inventory of
   size N), record it as a **per-item checklist** — **one row per item**, not a single aggregate row
   — and note on the requirement that review must confirm **every** item, not just a total. An
   aggregate "k/N" is not enough for a "for each" requirement: the tail can ship incomplete behind a
   passing count.

   **Surface inventory (frontend track).** When `config.track` includes frontend, **READ
   `<mango>/skills/analysis/frontend.md` **and** `<mango>/principles/frontend-track.md` NOW** and apply both — the code-derived `SURFACES: N`
   denominator (the ticket's examples are a hint, never the denominator) and its counted artifact. This
   is a **mandatory read**, not a consult-if-relevant: do not leave this step without either the
   `SURFACES: <N>` line or a recorded statement that the track is backend. If `<mango>` does not
   resolve, say so and enumerate the reachable surfaces from the code anyway. On `track=backend` it
   does not apply and nothing else in this step changes.

   **Multi-clause want-decision → ONE matrix row + ONE proof row PER CLAUSE (at Gate 1).** A ratified
   want-decision (from `refine`) frequently carries **more than one clause** joined by *and* — e.g.
   *"place the rows under the summary **AND** make each row tappable through to detail"* is **two**
   clauses: a placement clause and a navigation clause. **Split it here, at Gate 1**: **enumerate the
   clauses** and give each its **own matrix row** and its **own row in the verification plan / proof
   manifest** — **one row per clause**, never one aggregate row for the whole sentence. A single row lets the
   design-conformance self-check certify **the half it enumerated** while the other half silently drops
   out of the count, which is precisely how a clause ships unproven behind a green `✅`. A clause with
   **no row of its own** is a **finding** at this step. This is the same per-item-inventory discipline
   as the "for each of N" rule above and `execute`'s one-assertion-per-clause rule for multi-clause
   M-gates, applied to the ratified want-decisions — do **not** invent a parallel mechanism.
7. **Cause / gap analysis.**
   - Bug → root cause classified against `config.cause_taxonomy`, with `path:line`.
   - Enhancement → per-goal gap analysis (current vs target), with `path:line`.
8. **Blast radius.** Identify the handler/entry point, the blast radius (callers, dependents), and
   which of `config.repos` are touched. **If a `db-map` has been generated** (under `config.docs_dir`,
   from the opt-in `db-map` skill), consult it to widen the blast radius to **schema dependents** —
   columns still read/written, foreign keys, and dependent views/procedures. This is "use it if
   present"; never require it — the lifecycle runs fully when no `db-map` exists. **Fan-out (cost knob):** on the **full** tier you may fan
   out by dispatching the read-only **`explorer`** agent (Sonnet; Experimental) — never the host's built-in
   Explore — to locate the handler, callers, dependents and blast radius, but only if
   `config.explore_fanout` is true
   (default true). The **lite** tier always skips fan-out. **Model delegation** (see
   `<mango>/PRINCIPLES.md`): keep the judgment work of this phase — decomposition, AC
   validation, root-cause/gap, scope — on the strong model; delegate only **bulk read-and-extract**
   (reading many files to pull facts) to the Haiku `extractor` worker, more so when
   `config.cost_tier` is `economy`. Run grep/test/lint via the Bash tool directly — never spawn a
   model for a one-line shell command.

   **Code graph first, when there is one.** `config.code_graph.mode` is `"recommended"` and
   `get_index_status` (code-atlas MCP) reports a present, non-stale index → call `find_callers` or
   `impact` on each symbol the ticket or the cause names before any grep, one line per answer:
   `code graph: <tool> <symbol> — <`path:line` results, verbatim>`. Otherwise write
   `code graph: not available — <reason>` once and proceed. Never blocks; never run `build_or_update_index`.
9. **Baseline capture — run the verification command once on the untouched checkout
   (detect-not-assume).** Before any change, run `config.test_command` (and any declared lint) **once
   on the untouched checkout** and record the result as a counted artifact:

   `BASELINE: green | red | flaky — <specific failing items if red/flaky>`

   **The baseline is test evidence, so it carries the tree it ran on.** Paste the command and its
   actual output and stamp the block **`Ran at <sha>`** — the SHA of the tree the command ran against,
   and for a containerised suite the tree the **container was built from**, not the checkout you are
   standing in. Unestablishable → `Ran at provenance-unknown`, never a pass. A later phase comparing
   against a baseline captured from a different tree is comparing against something else. The
   baseline runs before the change exists, so stamp it **`Ran at <sha> (pre-change)`**: the branch is
   cut from this tree, and later gates accept the record only when `<sha>` is that base.

   A clean checkout is not assumed green: a project's verification command can be **unsatisfiable on
   a fresh checkout** (a pre-existing/vendored failure, a flaky sub-pixel assertion). When
   `baseline ≠ green`, the Definition of Done for later phases becomes **"prove the delta is green"**
   — the change must introduce **no new failure** and must fix any it claims to; each pre-existing
   failure **outside** the change is recorded as a **baseline exclusion** (neither a blocker nor a
   silent pass). This is **project-supplied**: mango **detects and records** the baseline; it does
   **not** decide which pre-existing failures are acceptable — that is a human/rulebook call, logged.
   `design`/`execute` prove against this baseline and `review`/`finalise` compare against it, never
   against a blanket "all green".
10. **TRACK — emit as a counted artifact.** Declare which gate set(s) apply, using `config.track`
   when set, otherwise **infer from touched files** (step 8's blast radius). Emit:

   `TRACK: backend | frontend | fullstack — <k>/<N> touched files under UI paths`

   Use `frontend` when the materially-touched files are predominantly UI; `fullstack` when **both**
   the UI side and a server/data side are materially touched; `backend` otherwise. **TRACK is
   orthogonal to TIER** — TIER is process weight, TRACK is which gate set applies; a ticket may be
   `track=frontend` + `TIER=lite`. When TRACK includes frontend and any declared `config.breakpoints`
   width is a **small viewport** (or the 320 px floor applies), note that the **width-parametric gates
   (M2 no horizontal scroll, M3 reflow @320 px) are in scope** — so the challenger counts them at
   review. On `track=backend` this is a one-line declaration and nothing else in the phase changes.
11. **Rule-compliance section coverage — enumerate the applicable rulebook sections from TWO sources.**
    The rule-compliance check must not enumerate an ad-hoc subset of `config.rulebook_path`. A section is
    applicable when **either** source below makes it so, and the applicable list is their **union** —
    neither source replaces or narrows the other.

    **(a) By change TYPE.** Derive the **applicable rulebook sections from the change TYPE** present in
    the change-list / blast radius (step 8), and check **each one explicitly** — or mark it **N/A with a
    reason**. Concretely: a **migration / schema change** in the change-list makes the **DB-conventions
    section mandatory** (grants/permissions, soft-delete, naming, indexing — a migration that ships
    without that section's GRANT breaks in prod with permission-denied); a **new UI surface** makes the
    **design-token / a11y section mandatory**; and so on for each change type the rulebook covers. The
    applicable-section list is **derived from the change type**, not hand-picked.

    **(b) By a RECALLED HANDLE — additive, never a replacement.** A rule promoted from a lesson carries
    the **`handle:` slug of the class it came from** (`/mango:promote` writes it that way, citing the
    claim IDs). A rulebook section carrying a `handle:` that **this run's `RECALL:` line surfaced** is
    **applicable**, and is checked ✅ or marked N/A-with-reason **exactly as a change-type section is**.
    Without this, a promoted rule can never enter the applicable list — no change type maps to it — so
    the rule sits inert in the rule book while the lesson it came from does the work forever. Take the
    handles **verbatim from the `RECALL:` line**; do **not** re-derive them and do **not** invent a
    parallel recall. **`<h> = 0` recalled handles adds exactly zero sections**: on a project with no
    lessons file this source contributes nothing, asks nothing, and changes no count.

    **Answering a section is ADEQUACY, not presence.** A section is answered by **naming what in *this*
    change the rule constrains** (the change-list item / `path:line` it bites on, and how the change
    complies) **or** by the literal `N/A because <reason>`, where `<reason>` names the property of this
    change that puts the section out of scope. A bare `✅` with nothing named behind it is **not an
    answer** — it is the same empty-tick failure a bare matrix `✅` on an unfalsifiable AC is (step 4),
    and it is a **finding at this step**. Emit the coverage as a counted artifact, **naming the source of
    each section**:

    `RULE SECTIONS: <n> applicable — <k> by change-type | <m> by recalled handle — §<id> (<source>) ✅ <what it constrains>, §<id> (<source>) N/A because <reason>, …`

    Separate entries with `, ` only.

    A rulebook section applicable by **either** source but **neither checked nor marked
    N/A-with-reason** is a **finding** — silently omitting an applicable section is exactly the miss
    this removes (a migration that shipped with no GRANT and a missing soft-delete, caught only at
    review). This detects-and-surfaces; it never authors the rule (an uncodified standard still routes
    through the step-4 `codify` provisional→ratify nudge).

    **An unratified `PROVISIONAL` section may NOT gate-block as if it were codified (binding).** A rule
    tagged `PROVISIONAL (awaiting ratification)` — which is exactly what `/mango:promote` and `codify`
    write before a human ratifies — is **listed and answered like any other applicable section**, tagged
    `PROVISIONAL` in the line, because the **accounting** is what this step gates on. But its **content**
    is an **uncodified standard**: a change that does not satisfy it is **surfaced** and routed through
    the step-4 `codify` provisional→ratify nudge for the human to ratify — it is **never** a Gate-1
    block on its own, and it may not be enforced as though someone had chosen it. Ratified rules block;
    provisional ones surface. (Omitting a provisional section from the accounting entirely is still a
    finding: that is the accounting, not the rule's content.)
12. **Scope.** Declare `SCOPE: S|M|L`. This is the scope baseline the *outgrew-its-ticket* nudge
   (`solve`) compares the realized scope against at later gates: if the realized scope crosses up a
   tier (S/M → L) or the diff materially exceeds the approved one, a later gate stops to re-scope or
   split rather than silently absorbing the growth.
13. **Tier.** After SCOPE, declare `TIER: lite | full`. Key the lite/full decision on the
    **resolved inventory denominator N** (from the step-6 numbered inventory), **not** on the mere
    presence of universal wording. A requirement that *sounds* universal ("all/every/no") but
    resolves to **N = 1** is lite-eligible — a single-site change already covers "all". Choose
    **lite** only when ALL hold: `SCOPE=S`, a single file / single requirement row, **no universal
    requirement with N > 1** (N=1 does not disqualify), and the ticket is not security-tagged.
    Otherwise **full** (the existing five-phase behaviour). Lite routes through the `quick` skill;
    full keeps the full matrix, challenger, sweep, and gates.
14. **Self-audit, then STOP at Gate 1.** Confirm: the `RECALL:` line is emitted (or carried forward from
    `refine`) and recall injected and blocked nothing, every section decomposed, AC table complete with
    every acceptance value **falsifiable or a recorded manual-check exclusion** (none carrying a bare
    `✅`), `BASELINE` captured, `j = 0` (or Gate 0 already cleared), inventory N set, matrix `Status`
    filled, `RULE SECTIONS` coverage emitted (every rulebook section applicable **by change type or by a
    recalled handle** checked or N/A-with-reason, each carrying its source, none carrying a bare `✅`
    with nothing named, and no `PROVISIONAL` section blocking as if it were codified), **every
    multi-clause ratified want-decision split into one row per clause**, `STRUCTURE`, `TRACK`, and `TIER` declared, and — when the track
    includes frontend with a universal/app-wide requirement — `SURFACES: N` emitted from the code
    surface. Write Phase 1 into
    the working doc and the `Session status` block (**keep the template's `Current phase:` field filled** — `check_lines.py` reads it to run its missing-when-required axis, and a doc that drops the field reports that axis `not-checkable`, never clean), then STOP and wait for the user. Do not begin
    design.
