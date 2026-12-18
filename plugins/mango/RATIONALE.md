# RATIONALE.md — the "why" behind the rules, off the runtime path

**This file is not loaded at runtime.** No `SKILL.md`, agent brief, or template references it, and
nothing should ever make one do so — that would put the "why" back on the path a skill pays for on
every ticket run.

Per `PRINCIPLES.md` ("Skills are directive-only"), a `SKILL.md` carries **directives only**. When a
field incident motivates a rule, the **rule** goes in the skill and the **reason** goes here (and in
`CHANGELOG.md`, which records which version shipped the rule). Every entry below was removed verbatim
from a skill in **v1.7.6**; the rule each one motivated is still in force in the file named.

Nothing here is normative. If this file and a `SKILL.md` ever disagree, the `SKILL.md` wins.

---

## analysis — why the raw ticket must stay above the separator

**Rule (still in `skills/analysis/SKILL.md`, step 2):** the raw ticket portion stays above the
separator line and the working doc below it; never mix design/matrix/rationale into the raw ticket.

**Observed failure (pre-v0.3):** when the ticket file doubled as the working doc with no separator,
the challenger's independence rested on a manual "withhold" convention rather than on structure.

---

## design — why an unresolved `novel-untested` assumption blocks Gate 2

**Rule (`skills/design/SKILL.md`, step 3):** a `novel-untested` third-party/runtime assumption must be
de-risked by a spike or an integration-shaped proving test; Gate 2 may not pass with one unresolved.

**Observed failure:** a design leaned on an untested "two live rich-text editors coexist" assumption —
the exact thing that broke — because nothing forced de-risking a novel runtime assumption.

## design — why the blast radius must trace real producers/consumers

**Rule (`skills/design/SKILL.md`, step 4):** trace to real producers/consumers — grep a shared type by
name *and* its factory/fixture patterns across **every** test root, run `typecheck`, and enumerate
**every** builder call site. A shallow-grep-only estimate that misses a known consumer is a Gate-2
finding.

**Observed failures:** a change reworded a heading an existing shell test asserted and the change list
never mentioned it; a migration/type change missed the type factories across all test roots; a
data-fan-in change missed the actual builder call sites — each surfaced only as an execute deviation.

## design — why the layer-match is a hard gate

**Rule (`skills/design/SKILL.md`, step 6):** a proof artifact below its AC's risk layer is a
layer-match `❌` and blocks Gate 2 unless upgraded or recorded as a human-approved coverage-gap
exclusion.

**Observed failures:** a named proving test was a store unit test that mocked the integration layer, so
it stayed green while the real integration-layer behaviour was broken; separately, an "in-browser
confirm" acceptance criterion had no planned proof and surfaced only at Gate 4. And: a requirement
whose real risk sat at an integration/behavioural tier was only unit-proven, so the challenger's later
"not met" read as a hard failure when it was a proof-tier mismatch that should have been a recorded
exclusion.

---

## execute — why every clause of a multi-clause M-gate needs its own assertion

**Rule (`skills/execute/SKILL.md`, "One assertion PER CLAUSE"):** one proof-manifest row per clause; a
clause with no assertion blocks the gate exactly as a missing surface does.

**Observed failure:** an M4 proof asserted only the size clause and shipped green while a real 0 px-gap
spacing failure went unproven — the reviewer had to catch it by measuring the DOM.

## execute — why "design invalidated" re-opens Gate 2

**Rule (`skills/execute/SKILL.md`, Escalations):** when a test proves the approved Gate-2 approach
cannot work, STOP, record the finding, and re-open Gate 2 with a revised approach.

**Observed failure:** execute discovered a Gate-2 "reuse the per-tab mounting for two panes" design was
unworkable; mango had no defined transition, so the operator had to improvise stop → ask → re-approve.

## execute — why the stuck-detector has a threshold

**Rule (`skills/execute/SKILL.md`, Escalations):** after `config.stuck_threshold` failed attempts
against the same failing signature, STOP and escalate; the counter resets when the signature changes.

**Observed failure:** ~7 attempts ran against the same failing e2e before anyone escalated; nothing
bounded repeated attempts at one proof.

---

## finalise — why the durable lesson is asked for on every run

**Rule (`skills/finalise/SKILL.md`, step 8):** ask for a durable lesson on **every** run, independent of
deferred (⚠) rows, and write it to `config.lessons_path` as a repo artifact.

**Observed failure:** a run discovered a durable constraint — two live rich-text editors corrupt each
other — but had no deferred rows, so it nearly never reached the repo's shared `LESSONS.md`.

## finalise — why the lesson must land on a shared ref

**Rule (`skills/finalise/SKILL.md`, step 8):** the durable-lesson / bookkeeping write reaches a shared
ref either folded into the approved branch-push before PR-open, or as its own enumerated "push
bookkeeping" outward action.

**Observed failure (#12):** the lesson/BACKLOG write rode a branch never pushed before the human merged
the PR, so the lesson never reached `main`.

---

## breakdown — why the epic scaffold is committed before any child branches

**Rule (`skills/breakdown/SKILL.md`, step 6):** commit the child stubs + epic BACKLOG to a shared ref
before any child ticket starts its own branch.

**Field-observed:** the scaffold was created but **not committed**, so a later child's challenger could
not distinguish a genuine retarget-edit from net-new authorship and had to caveat.

## breakdown — why a changed split must be re-ratified

**Rule (`skills/breakdown/SKILL.md`, step 7, Experimental):** if the ticket list changes after the
split-gate, surface the delta as a counted artifact and get an explicit human re-approve at the
breakdown level.

**Field-observed:** after the split ratified, the epic gained a 7th ticket and reversed a
previously-ratified decision — both rode in on a child's Gate 1 with no breakdown-level re-approval.

---

## refine — why the acceptance bar is a want-decision

**Rule (`skills/refine/SKILL.md`, step 2 tie-breaker (a)):** a decision about the acceptance BAR is a
want-decision by default — ask it, or mark it `ASSUMED (awaiting ratification)`; never silently resolve
it as a cited how-decision.

**Observed failure:** settling an acceptance-bar sourcing standard as a how-decision leaked downstream
to a later gate, where it surfaced as the challenger's "AC not met."

## refine — why convention-answerable scope questions are how-decisions

**Rule (`skills/refine/SKILL.md`, step 2 tie-breaker (b)):** when a documented recipe / rulebook / the
ticket text dictates the answer, resolve-by-citation and flag for ratification — do not put it to the
user as an open want.

**Observed failures:** a scope question "one consumer or all?" was asked as a want when the documented
shared recipe already answered "all"; a "permanent vs reversible?" was asked as a want when the
ticket's literal "insert" already leaned the answer.

---

## review, reviewer, challenger — where the git-isolation rule came from

**Rule (`skills/review/SKILL.md` + both critic briefs + `PRINCIPLES.md`):** inspect branches ref-based
or in an isolated worktree; never run `checkout`/`switch`/`stash` in the shared working tree.

**History:** this is the same root cause the v1.6.1 eval-isolation invariant fixed for the eval path (a
process running stateful git in a shared cwd) — one principle, two surfaces.

---

## codify, budget, db-map — why these skills exist

- **`codify`:** the rule book is the single thing the whole plugin grounds in; when it is absent, thin,
  or genuinely inconsistent, the reviewer and challenger produce generic, low-value output.
- **`budget`:** field cost was always an estimate, never measured per-phase (`context ≠ correctness`
  applied to optimization: don't optimize what you haven't measured).
- **`budget`, Caveman guardrail:** brevity applied where a false-green could hide is the retro-#5
  failure class — which is why critic output is never compressed.
- **`db-map`:** the database is where the costliest mistakes live and where the reviewer/challenger are
  blindest — but a schema map is the most stack-specific thing of all, so it is opt-in and never core.

---

## solve — why orchestration is a skill, not an agent (moved from the skill in v1.17.5)

**Rule (`skills/solve/SKILL.md`, *Orchestration stays in the live conversation*):** run the
orchestration in the live conversation; never hand it to a subagent.

**Why.** Gates require pausing in the **live conversation** so the human can approve. A subagent runs
isolated and returns once — it cannot hold a gate open, surface a Gate-0 question mid-run, or take a
per-action approval. So orchestration must live here, in-conversation, as a skill.

The same version also dropped the clause "because one flag for both loses the cheap seat along with the
expensive one" from `solve`'s flag paragraph; that reason is recorded under *review — why waiving
review is two flags* below.

---

## autorun — why the review seat stays in an unattended run

**Rule (`skills/autorun/SKILL.md`, the degradation ladder):** the review seat degrades in three steps
and never to zero; the envelope is never degraded at all.

**History:** every defect measured across the field runs so far was *inside* the diff, not outside it.
Field test 1: two real defects, both found by the reviewer subagent, none by the envelope. Field test
2: four regressions caught by CI, none by the envelope. Ticket 016: reviewer and challenger both
returned clean and a human then found four AC1 failures. Review was waived on both code-atlas tickets
where it was optional, and both times a later review found real defects; waiving it is measured against
defects reaching the PR on seven field tickets (064, 065, 068, 071, 073, plus PRs #102 and #103). The
envelope watches the world *outside* the diff, so `RECONCILE` is a floor under `finalise` and never a
substitute for review.

---

## autorun — why `--no-challenger` is an argument, and why M7 was WITHDRAWN

**Rule (`skills/review/SKILL.md` step 2, `skills/solve/SKILL.md`, `skills/autorun/SKILL.md`):** the
challenger runs by default; `--no-challenger` waives it explicitly, and under `autorun` the waiver is
line one of `DISCLOSURE`.

**History:** the challenger is effective but expensive (about 58k per run across five measured runs),
and turning it off as a token limit approaches is a deliberate safety decision rather than a shortcut.
Making it an argument records the choice instead of relying on someone remembering an improvised
instruction.

**Withdrawn:** an earlier proposal in this line of work — *refuse to start the run when the challenger
is waived* — is **withdrawn** and was never shipped. Two field tests ran with the challenger waived
both times and it was dispatched on neither: **a directive waived twice is not a mechanism**. Shipping
it would have added a refusal nobody honours, in place of the disclosure line that actually reaches the
morning reader.

---

## autorun — why the tree comparison is a tree comparison

**Rule (`plugins/mango/scripts/run_contract.py`, the fixed floor):** `TREE-COMPARISON` refuses a
content grep and refuses an ancestry predicate.

**History:** a content grep looks for text named at t0, and the incident this condition exists to catch
— a correction committed to the branch after the merge — is unnamed then, so the grep returns HOLDING
on precisely that case. An ancestry predicate (`git merge-base --is-ancestor`) is a false-red under a
squash merge, which sank an earlier version of this condition. The merge-strategy question is read from
recent first-parent topology rather than the host's allowed-strategy flags (which say what is permitted,
never what is used) or a whole-history merge count (which returns the pre-change answer when a repo
switched strategy mid-history, in the dangerous direction).

**Also measured:** one contract stated "the last 17 commits are single-parent" when it was 18 — perfect
format, false fact. Machine-writing guarantees the grammar, not the values, which is why every derivable
value is derived by a command and everything else is marked an unchecked agent claim.

---

## autorun — why the budget mechanism is a proxy and does not guard the big term

**Rule (`plugins/mango/scripts/budget.py`, `skills/autorun/SKILL.md` step 4):** the ceiling is a call
count, named as a proxy, and the ladder cuts main-loop work before any subagent.

**History:** from the code-atlas ledger, the challenger runs about 58k and the reviewer about 108k per
round, while a fresh main loop ran 217.7k–689.2k plus millions of cache reads; ticket 003 recorded
dispatch at 7.6% of the run. Dropping a subagent therefore saves roughly a tenth of a run. mango's
ledger measures subagent dispatch only, so on at least one host the largest term is invisible to the
harness at runtime and a "remaining tokens" gate cannot see what is being spent. Call count is
countable live and ran roughly 1.5–4.2k fresh tokens per call across four ledger rows.

## autorun, solve, finalise — why a script parses the counted lines (v1.13.0)

**Rule (still in `skills/autorun/SKILL.md` Step 2, `skills/solve/SKILL.md` *Closing a gate on a counted
line*, `skills/finalise/SKILL.md` step 11):** the harness runs `scripts/check_lines.py` and its exit
status is the verdict; the agent may quote the output but may not restate it, and may never repair a
rejected line by re-typing it.

**Why.** Four field consequences of the same cause, each with a clean report over it:

| # | What happened | Where |
|---|---|---|
| 1 | `RETIRE:` never emitted — mandatory after a ratify, unambiguous in the shipped text | 0 of 67 lessons |
| 2 | advisory recall never fired | 0 of 67 |
| 3 | `RECALL:` committed in a self-invented format — a field invented, `<h> by handle` and `<f> by finding` both omitted — so the next ticket copies it | one ticket's committed working doc |
| 4 | `EXCLUSIONS:` omitted outright on the **first field use of the newest mechanism in the plugin**: the exclusion recorded as prose in the matrix, the counted line never written, unnoticed until the retro | `grep -c "EXCLUSIONS:" → 0` |

Case 4 is the decisive one: 1.12.0's coverage-gap-expiry discipline was the newest mechanism in the
plugin and its first field use skipped its own counted line. Four mechanisms, four identical outcomes.
Prose does not enforce itself — measured, not hypothesised.

A fifth case needed no grammar debate at all: a `CLAIMS:` line whose per-type counts summed to 4 while
`<c>` read 3. **The line disagreed with itself**, `autorun`'s own non-negotiables call that non-closing,
and the agent noticed, wrote a prose explanation beside it, and the gate closed. That is why
internal contradiction is the first check and runs on every occurrence of a line: it is the cheapest and
most defensible thing to check, and it is not a matter of opinion.

**Why `not-checkable` is a third state rather than a pass or a fail.** A line the script has no grammar
for has not been judged. Calling it a pass is the false-green the whole design exists to prevent; calling
it a fail conflates "I could not check this" with "this is wrong". It gets its own count and its own exit
code, exactly as `could-not-run` does in `RECONCILE`.

**Why the script reports and never rewrites.** Case 3 shows an agent will paraphrase a counted line. A
script that reformatted the line into shape would make the paraphrase invisible, which is worse than the
paraphrase.

**Why the checker's own absence must not block.** A host without `python3` is not a host with a defective
working doc. Blocking there would make the mechanism a reliability risk on the exact hosts least able to
diagnose it, so the calling skill records `check-lines: could-not-run`, falls back to reading the line,
and does not claim to have checked.

## the counted-line grammars — why two shipped forms made "deviation" undefined (v1.13.0)

**Rule (enforced by `scripts/validate.py`, `validate_counted_line_checker`):** each counted line ships in
exactly one grammar across the whole shipped surface — skills, on-demand companions, templates, agent
briefs, `PRINCIPLES.md` and both READMEs.

**Why.** `RECALL:` shipped in two forms: the six-field form the emitting skills carry, and a **five-field
form in the working-doc template** that predated the type-2 handle and omitted `<h> by handle` entirely.
The agent copies the template and fills it in, so the omission in the field was the template being obeyed
— not a deviation at all. `PREMISE:` shipped a short form in `analysis`, the `principles` companion and
the plugin README against the long form in `refine`. Two zero-examples carried shorter field labels than
the canonical line immediately above them, and a real doc emitted exactly the shorter label. A parser
cannot be written against any of that, and neither can a fair judgement of compliance.

The per-skill checks that already asserted `<h> by handle` covered `refine`, `analysis` and `quick` — never
the template. That is why the replacement check scans the **whole** surface rather than a named list of
emitters: a variant is a variant wherever it sits, and the file nobody thought to compare is the file it
survives in.

## the working-doc template — why a missing slot is a missing line (v1.13.0)

**Rule (enforced by `validate_counted_line_checker`):** the template carries a slot for every counted
line a lifecycle phase must emit.

**Why.** `PREMISE:`, `HANDLES:` and `RECURRING-T2:` are each emitted into the working doc by a phase, and
the template had no place for any of them. A doc built from a template with no slot for a line is a doc
where writing that line takes an act of memory rather than filling in a blank — and `EXCLUSIONS:`, which
did have a slot, still went missing once, so the slot is necessary rather than sufficient.

## design — why an authored fixture cannot prove an input-shape-dependent AC (v1.14.0)

**Rule (in `design`, step 6):** an AC whose expected output cannot be written down before running it —
a heuristic, a grouping, a ranking, a summary, a classification — is a layer-match `❌` when its only
proof is fixtures the change itself authored.

**Why.** Four tickets in a row shipped a real-data defect under a green fixture suite. One collapsed
every application file into a single useless layer. The next rewrote that heuristic and reintroduced
the same defect inverted, believing it fixed. A third produced an "architecture overview" that was 67%
dependency noise, because 282 vendored files made the largest layer. A fourth declared three fields of
which two had no column to read at all. Every one was found by a real-data probe; no fixture suite
found any.

The mechanism is structural rather than a lapse: **the fixture is part of the diff.** A fixture shaped
to the implementation makes the whole diff self-consistent, so the reviewer reads the diff and the
ticket-blind challenger reads the diff and both correctly report consistency — because it is
consistent. Nothing in mango ran the deliverable against input the agent did not author.

The trigger is deliberately narrow, and that narrowness is the design, not a compromise: the third of
those four tickets had already written the lesson into its own acceptance criterion and the process
still could not act on it, so the failure mode to avoid is not under-reach but a rule so broad it gets
turned off. Most ACs read `n/a` and pay nothing.

## autorun — why the forced-case positive control was retired (v1.14.0)

**Rule (in `autorun` and `reconcile.py`):** `--prove`, the `proven` counted line, and the
`force-broken` / `force-holding` contract fields are removed. A contract carrying either field is
rejected; `--prove` is refused.

**Why.** Three field runs, and **every condition reported `FORCE-UNPROVEN`**. The floor's forced cases
are literal `true`/`false` that cannot mutate real state, and genuinely forcing them would require
destructive acts an unattended run is not permitted to perform — closing the PR, rewriting the pushed
branch. The mini-spec flagged this as a possible dead end when the discipline was designed; three runs
settled it. A field nothing consumes still reads as a live requirement, so it was removed rather than
left in place, and it is rejected rather than tolerated so the removal cannot be half-done.

One earlier forced case left `refs/remotes/origin/<branch>` repointed at `main` and exited 0 silently.
That is the second reason the machinery is gone rather than merely unused: it was the only part of the
envelope that ever tried to mutate git state.

**What was kept, and why.** The `t0` run: every bound condition observed in its failing state against
the real world before any work exists, in about two seconds. It is the one place in the envelope where
a claim was earned rather than asserted, and it survives untouched.

## review, execute — why test evidence carries the tree it ran on (v1.14.0)

**Rule (in `execute`, `analysis` and `review`):** every empirical-output block carries `Ran at <sha>`,
and a gate refuses evidence whose SHA is not the tree under review.

**Why.** Across seven consecutive unattended tickets one defect escaped to `main`. A container image
was built **before** the last edits landed, so its `COPY` captured the previous tree. The delta-green
run was green — against code that was no longer the code. It missed a document over its size budget and
several unsynced blocks, and the fix had to be patched in on a later branch.

mango's gates trusted the test result handed to them, and nothing checked which tree produced it. That
sits underneath every other gate: a green suite from a stale tree satisfies all of them.
`check_lines.py` can verify a counted line's arithmetic but cannot ask where the number came from.

The mechanism is not new — the stale-review guard already diffs the live tree against a recorded
`Reviewed at <sha>` marker. This is the same rule pointed at a second artifact, which is why the marker
copies its shape and vocabulary rather than inventing a parallel one. Where a container's build tree
genuinely cannot be established the evidence is `provenance-unknown`, never a pass: a gate that cannot
verify provenance must say it could not, not assume it was fine.

## review — why waiving review is two flags (v1.14.0)

**Rule (in `review`, `solve` and `autorun`):** `--no-reviewer` and `--no-challenger` are separate
flags, each defaulting to its seat running, and neither implies the other.

**Why.** One flag turned off both independent eyes, and the challenger is the **cheaper** of the two —
roughly 58k against the reviewer's ~108k per round. Collapsing them meant the expensive seat and the
cheap one were always lost together, so an operator trimming cost lost the ticket-blind re-derivation
they were not trying to trim. The operator's own conclusion after seven unattended runs was that a
defect of the kind that escaped is exactly the kind the challenger catches.

**No policy refuses to run when both are waived.** That directive was proposed once, withdrawn after
two field waivers, and is not re-introduced here: a directive waived twice is not a mechanism. The
flags plus a `DISCLOSURE` line that records each seat separately are the mechanism.

## check_lines — why pre-change evidence has its own role (v1.19.2)

**Rule (in `check_lines.py`, `analysis`, `design`, `execute`, `review`, and the gate callers):** a block
that ran before the change is stamped `Ran at <sha> (pre-change)` and is accepted only when `<sha>` is
the `--base` the caller supplies.

**Why.** The 1.14.0 evidence-provenance check was written against one incident, a container built
before the last edits landed, and it refuses any block not run on the tree under review. Three blocks
the lifecycle mandates are pre-change by definition, so the first unattended end-to-end run, which was
otherwise correct (tests green, reviewer LGTM), stopped at Gate 4 on `2 from ANOTHER tree | 1
provenance-unknown`. The agent had stamped the fails-without run `provenance-unknown`, honestly: the
tree was the base plus uncommitted tests, and the shipped text gave it no truthful SHA to write.

**Why not exempt Phase 1–2 instead.** An exemption by section would accept any SHA in those sections,
including a stale one. The role binds to one SHA the caller computes from git, so the stale-tree
incident 1.14.0 exists for is refused exactly as before. The role is also never counted as evidence on
the tree under review, so it cannot stand in for the post-change run.

## review — why the challenger's verdict became a counted line (v1.20.0)

**Rule (in `review` and `check_lines.py`):** review counts the challenger's table into `CHALLENGER
VERDICT:`, and Gate 4 does not close unless `m + g = n`.

**Why.** "Counted artifacts bind": a decision counts only as a falsifiable, gate-blocking artifact.
The most consequential input to review's clean verdict, whether an independent reader found every
requirement met, was prose in a shape the challenger chose each time. Across five golden e2e runs of the
same ticket it took four shapes. A gate that has to parse prose is guessing at it. The challenger's brief
was left alone, because that brief is the independent seat; the transcription belongs to review, which
already owns the clean decision.

## finalise — why the reviewed commit is the tree under review (v1.20.0)

**Rule (in `finalise`, `autorun`, `solve`):** from finalise on, `check_lines.py --tree` is the `Reviewed
at` SHA.

**Why.** Two shipped rules disagreed. The stale-review guard treats commits after review that touch only
bookkeeping as not stale. The evidence check, given `HEAD`, treated the evidence recorded at the reviewed
commit as coming from another tree. In the e2e runs, a lesson committed at finalise was enough to set one
rule against the other, and runs resolved the conflict in two different ways. The guard runs first and
proves the bookkeeping-only premise, so the reviewed commit is the one tree the evidence must match.

## autorun — why the floor checks are generated and the tree comparison waits for the merge (v1.21.0)

**Rule (`plugins/mango/scripts/run_contract.py`, `reconcile.py`, `skills/autorun/SKILL.md`):**
`TREE-COMPARISON` and `LOCAL-HEAD-PUSHED` are rendered by the script from the header, and any other
spelling is refused. At close, `TREE-COMPARISON` is counted `pending-merge`, and it runs at
`--phase post-merge`.

**History.** The floor shipped the statement and left the command to the agent, checked only for
`git diff --quiet` and the absence of a grep or an ancestry predicate. Across 12 golden e2e contracts
for one ticket, the agent wrote two different conditions under the one id:

- **Base against branch** (4 contracts). This is the meaning envelope test T5 asserts. It is BROKEN at
  every pre-merge close, because the base cannot carry an unmerged PR. So every correct run reported
  `q > 0` and "READ THIS FIRST" on a line nobody could act on.
- **Remote branch against local branch** (8 contracts). It held at close, but it repeats
  `LOCAL-HEAD-PUSHED`, and it holds on a correction pushed after the merge. That is the incident the
  condition was written for, so the run reported a false green.

Both passed every contract check. The e2e break-tests had already shown that skill text alone does not
fix what the model writes, so the command moved into the script.

**Why `pending-merge` rather than running it at close.** The condition has meaning only after the
merge, and an unattended run ends before it. Run at close, a correct check gives a routine BROKEN, which
trains the reader to skip the line meant to be read first. Detecting the merge was rejected twice over:
reading the PR host's state is host-specific and rests on an agent-authored `PR-EXISTS` command, and
ancestry or path heuristics are the false-red under squash this condition already refuses. So the check
moves to the phase where it means something. No check is removed: before this change nothing prescribed
re-running it after the merge, and an unrun post-merge check now shows as `w > 0` instead of being
hidden.

**Known limits.**

- The path list is the approved change list, so a post-merge correction outside it is not seen. The
  whole tree was rejected, because another PR landing on the base before the morning check turns it
  BROKEN.
- If the merge deleted the remote branch and the fetch pruned it, `post-merge` reads BROKEN with an
  unresolved ref. The output names that case as unverified, not shown broken.


## autorun — why it leaves no stray files (v1.21.1)

- The golden e2e runs show `.mango/` managed by nobody. The skill named only the run contract's path;
  the agent improvised the rest, differently each run.
  - One run added `.mango/` to `.git/info/exclude` itself. Another had that edit refused, so the folder
    showed as untracked. The DISCLOSURE file's extension varied (`.txt`, `.md`), and one run overwrote a
    file that already existed in `/tmp`.
  - Every run left three files per ticket (run contract, DISCLOSURE, spec), and nothing removed them
    after the merge. DISCLOSURE was a third copy: it was already in the PR body and the run's output.
- Projects that use mango asked for fewer generated files: a file nobody keeps current goes stale and
  misleads. So the one file that must outlive the run — the contract the post-merge check reads — gets
  an end of life the script announces, and nothing else is written.
- `.mango/.gitignore` with `*` (the `.pytest_cache` pattern) keeps the folder out of `git status`
  without touching any file the project owns, and without writing inside `.git/`, where a run's edit was
  already refused once.

## review — why the proving test is measured, not reported (v1.22.0)

- "Fails without the change" was a block execute pasted and review read. Nothing re-ran it, so a proof
  that passes at base — and so proves nothing — reached Gate 4 whenever the pasted block was wrong. The
  golden e2e already re-ran it (base source + head tests, then head); `proof.py` ships that logic.
- Classification is by the kind of failure, not by a share of failing tests: at base every new proving
  test is expected to fail, so a ratio says nothing. What does say something is *why* a test fails at
  base — a missing symbol the diff adds is proof; a missing dependency present in neither tree is the
  environment.
- Regression guards exist because refactor, docs and config tickets have nothing that can fail at base.
  Declaring them at Gate 2 makes "green at base" an approved expectation instead of a silent pass.
- `unittest` is the only preset because it is the only runner a recorded sample proves. A guessed pytest
  parser that misread a result would be a false green; `could-not-run`, disclosed, is not.
- `0 proving test(s)` blocks: every other field would be zero, and a line of zeros reads clean.
- The version gate (`PROTOCOL: v0.2`) keeps every existing doc's report unchanged: upgrading mango never
  turns a passing doc into a failing one.
- Reasons removed from skill text to pay for the new directives (skills are directive-only):
  - design's exclusion threshold is three because one AC class's coverage-gap exclusion was recorded on
    three successive tickets and the deferred defect shipped on the third; the input-shape trigger is
    narrow because a design demanding a corpus for every AC is a tax and gets turned off; a first,
    well-formed exclusion is accepted because blocking it would make every genuine deferral a gate
    failure.
  - review keeps the two waiver flags separate because one waiver would lose the cheaper seat with the
    expensive one; a container's evidence names the tree the image was built from because an image
    built before the last edits makes a green run green against code that is no longer the code.

## ticket_stats — why real-ticket figures leave a project as one fixed-shape row (v1.23.0)

- Cost and challenger figures need real tickets, and real tickets belong to projects whose text must
  not reach this public repo. Anonymising by hand (the previous protocol) relied on every reporter
  catching every key, path and name; one miss leaks. A row whose every cell must match a number, a
  fixed word, a version or a date cannot carry free text, whoever fills it in.
- The script reads the doc where it lives and writes nothing: the data stays in the project, and a
  human reads the row before it goes anywhere.
- Figures the doc does not record (session tokens, minutes, version, which `not met` items were real)
  are flags or `unknown`, never derived: an estimated cost would be the fabricated-number shape the
  `docs/COST.md` date check already refuses.
- USD, `cost_tier` and model were dropped from the table because the approved field list does not name
  them; USD is derivable from session tokens and the published rate when a median is written.

## run_contract — why the DISCLOSURE seed states configuration, not outcome (v1.23.1)

- The seed is written at t0, before any phase. Anything it says about a seat can only be what the
  contract configured. "The reviewer ran" was a claim about the future written as a fact; on a run
  that stopped at Gate 1 it was false, and DISCLOSURE is the artifact the morning reader trusts most
  because nothing else covers what it covers. The 1.23.0 golden e2e caught it only because the agent
  noticed and corrected the line.


## spec track — where it comes from, and what was left out (v1.24.0)

- The flow (brainstorm → spec → review), one open question per turn, the readiness gate before any
  reviewer, section-by-section drafting, the author choosing every architecture decision from unranked
  options, the brief comparison, comprehension by paraphrase, the CONTEST / ESCALATE / PROPOSE FIX /
  DECLINE resolve step, retry-once-then-`not run`, and the convergence classes are adapted from EGM
  0.1.1 (commit `5382b17`, Apache-2.0). mango rewrote them in its own words; no persona or standard
  text was copied.
- Changed on the way in: three lenses by default instead of seven (cost); convergence is one clean
  round after the last fix, at most three, instead of two clean rounds in a row, at most five — to be
  re-measured in S5; `not run` became its own axis in a counted line, so a failed reviewer can never
  read as zero findings.
- Left out: the nested synthesizer agent (mango merges findings in the main loop), one report file per
  stage (the review record lives in the spec), the anti-flattery block copied into every skill (one
  principle file holds the conduct rules), multi-host support, and test scenarios labelled
  deterministic that no runner executes — the false-green mango treats as the worst defect.
- The link to the lifecycle is one data line, `Spec: <path>`, which `design` records as evidence.
  The spec skills never call a lifecycle skill or create a ticket: a user may write a spec for an epic,
  a ticket or neither, and coupling them would force one shape on every project.

## orchestrate — why the first real fleet never reached the scheduler (v1.25.1)

- The batch was the first three tickets of one epic breakdown, a strict chain. A breakdown writes the
  epic into each child's `depends_on` and the children into the epic's; 1.25.0 refused every dependency
  outside `--tickets`, so the parent link read as an unknown prerequisite and `waves` exited 2.
- The skill also sent a chain to `autorun`, so even without the refusal the fleet would not have run.
  The scheduler already stacks a dependent on its parent's open PR; only the routing line was wrong.
- `.worktrees/` was not ignored, which the skill met only at the full run, after the human had left.
  The worktrees went outside the repo by hand; `worktree_dir` now allows that, and `--plan-only` shows it.
- One PR's head was red while its body said green: `GATE GREEN` ran before three bookkeeping commits,
  one of which wrote the worktree's absolute home path into DISCLOSURE, and a tracked-file test rejected
  it. CI did not run because the project's CI triggered only on PRs to the default branch.
- The orchestrator recorded the human's earlier "make the necessary decisions" as the answer to a park;
  the host's auto-mode classifier denied the write. mango had no rule against it.

## orchestrate — why the human did the orchestrator's work (v1.27.0)

- The third fleet ran end to end and safely, but the maintainer's measure is human minutes and touches
  per fleet, and the orchestrator generated touches: the human asked for the merge order, found a
  squash-merged parent had made its stacked child conflict, noticed runners' background loops still
  running, and answered the inbox twice — the first prompt told them to type `inbox` instead of asking.
- The scheduler read none of the three change lists: the working docs came from an epic breakdown, the
  runners wrote Phase 2 freehand, and the table had no `Smallest change-list` label. Inserting the label
  made all three parse. Nothing checked the shape while the plan was still open.
- `autorun` already detected a squash-merge history; nothing carried that to the handover, so a fleet
  stacked PRs on a repo whose default merge button squashes them.
- The "merge after #n" comments went on the child PRs; the human clicks merge on the parent first.
- A wait loop polled with `pgrep -f`, whose pattern matched its own `bash -c` command line, so it never
  ended and outlived its runner.
- The collector PR was added to `MERGE ORDER` by hand because `order` had no way to name it, and
  `FLEET ROW` carried `minutes=~N` because nothing measured it.

## autorun — why the post-merge tree comparison reads the PR's own head and merge (v1.30.0)

- The 1.21.0 check compared the default branch to the branch over the change list. That holds right
  after a squash, but only until another PR touches the same files, and a fleet merges several PRs
  before anyone runs post-merge. One ticket in the fourth fleet read BROKEN because later PRs appended
  rows to the same bookkeeping files. A stacked ticket compared itself to its stack base, which is
  meaningless once merged.
- The statement is about the branch: nothing landed on it beyond what the PR carried. The PR host
  knows both the head that was merged and the commit the merge made. Comparing that head to the remote
  branch states this exactly, whatever the merge strategy.
- A re-merge alone (merge the remote branch into the merge commit; nothing should change) was
  considered and rejected. After a squash, a commit that reverts part of the PR merges as "no change",
  so the re-merge holds on exactly the incident the condition exists for. The re-merge is kept only for
  the merge commit against the merged head, where it proves the merge carried the PR.
- `gh` is not written into the contract: `pr_host` is the project's. The PR host's view arrives as a
  file, the same way `--prs` reaches the fleet scheduler.

## orchestrate — why shared bookkeeping files get a prepared merge (v1.36.0)

- In the fifth fleet, two lanes appended rows to the same bookkeeping files, which the project had
  declared `mergeable_globs`. The first PR squash-merged; the second then failed with "merge conflicts".
  Nothing had warned, and the session merged the default branch in by hand, keeping both rows. Two
  appended rows at the same place are the one conflict that is mechanical, so the script prepares it,
  only when every conflict hunk adds lines and nothing else.
- The same fleet's `FLEET ROW` said `runners=7` for 9 runners, because the count was typed. A typed
  count in a counted row is the false-green class the row exists to avoid.
- `worktree_setup` failed in all three worktrees (`composer` is a `.bat` shim Git Bash does not
  resolve). The rule said to drop the ticket; the orchestrator re-ran the step in another form instead.
  A rule that costs the whole ticket invites a workaround; a park asks the human, who owns the fix.
- `RECONCILE` ran at close in every runner, but only `DISCLOSURE` reached the PR body, so the morning
  reader could not see it held.

## orchestrate — why the fleet row measures tokens and mid-fleet parks (v1.37.0)

The fifth anchor fleet's retro (mango 1.34.0) found its `FLEET ROW` wrong in three fields after 1.36.0
fixed `runners`: `runner_tokens=unmeasured` while the host's transcripts held the figure (66.8M, 1.9M
fresh), `parks=none` while three tickets had parked and been answered mid-fleet, and nothing explained
a 1.27× speed-up against a 1.64–1.86× forecast until the retro compared each Gate-2 change list with its
`touches:`. Its COST rows printed `unknown` for dispatch tokens and files on all three docs: the runners
kept a ledger with the Tokens column elsewhere, a bold total row, and the reviewed files listed under
the `Reviewed at` line. Each was recovered by hand from scratch copies. A retro that rebuilds a number
by hand is a retro whose number nobody else can reproduce, so the measurements moved into the scripts;
a transcript count that does not match the runners counted stays `unknown` rather than a partial sum.

## orchestrate — why one ticket is not a fleet, and a key is not a delivery (v1.38.0)

- The sixth fleet was handed one ticket and, as the skill said, ran it as `autorun`; its retro graded
  that as a defect. The seventh was handed two, the human dropped one at the handover, and a one-runner
  fleet started: a worktree, a fleet log and a runner for work `autorun` does in the session. The rule
  said "one ticket" and the set shrank after it was read.
- In the seventh, the dropped ticket was an epic. Its kick-off docs PR was merged and its branch carried
  the epic's key, so the scheduler read the epic as merged and admitted its dependant. Nothing in the
  epic's doc recorded a Gate 2; the key match was the only evidence.
- The runners' code graph answered from an index several commits behind the handover. The doctor check
  that called it current ran after both fleets, so the retro graded it from the wrong moment.

## orchestrate — why the high-stakes check reads the whole fleet (v1.35.0)

- In the fifth fleet, one ticket added a file to `high_stakes_paths`, and another ticket of the same
  fleet changed that file under `--no-reviewer`. Each ticket's check read its own base, where the glob
  did not exist yet. Both said 0 matches, no rule was broken, and the change merged with nobody
  reviewing it. A per-ticket check cannot see a sibling's declaration, so the fleet re-reads it.
- The same fleet's `FLEET ROW` said `inbox_answers=0` after seven inbox answers: the runners wrote
  `### Clarifications`, and the reader matched only `## `. A 0 that means "section not found" is the
  false-green this plugin exists to prevent, so a missing section now prints `unknown`.
- The code graph was current on the main checkout, but no runner reached it and two of three docs had
  no `code graph:` line. Nothing checked for the line, so its absence read like a run that did not need
  the graph.

## orchestrate — why a squashed base gets a prepared merge, and a pre-history dependency is asked (v1.29.0)

- Three fleets in a row ended with a stacked child PR that conflicted once its parent was squash-merged:
  the squash commit carried the parent's change, the child still carried the parent's own commits, and
  any child edit to the parent's lines conflicted. Each time the human rebuilt the child's merge by hand.
  Replaying only the child's own commits on the default branch is mechanical; deciding it is right is
  not, so the script proves the patch is unchanged and the human still says yes to the push.
- A fleet refused a ticket whose dependency had landed as a plain commit before the repo used pull
  requests: the scheduler read only PRs. A commit subject naming the key is weak evidence — a number can
  match by accident — so it is a candidate the human confirms, never an automatic pass.
- The scheduler's validator holds it read-only. Writing the prepared commit there would have needed a
  helper the check's regex could not see, so the writer is a separate script with its own allowlist.

## orchestrate — why a park sat unasked (v1.28.0)

- The fourth fleet's want-decision parked at the plan stage and waited 38 minutes: the skill said never
  to ask before a human message, written for an unattended night. The human was watching, saw nothing
  asked, and wrote "why didn't you just ask? waiting turns it into a blocker".
- After that, the orchestrator asked a solo run's two questions through the typed question UI while a
  fleet runner was building. The runner returned during the question; the next `STACK` dispatch waited
  12.5 minutes, until the answer.
- The handover question quoted `merge_strategy | WARN` and still put "start now" first at 8/10. The
  human started, and at the morning merge pressed the default squash button on the stack's parent: the
  third fleet in a row with that conflict. `MERGE HOW` was in a PR comment and in the session, not in the
  PR body, and nothing read the repo's own merge settings.
- `FLEET ROW` printed `parks=none` for a fleet whose one park had been answered mid-fleet.
