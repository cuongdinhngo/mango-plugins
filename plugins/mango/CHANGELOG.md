# Changelog

All notable changes to the mango plugin are documented here. This project adheres to
[Semantic Versioning](https://semver.org/). This file **ships inside the plugin**
(`plugins/mango/CHANGELOG.md`, alongside `plugin.json` / `README.md`) and is the **neutral source** an
independent field retro reads for "what changed this version" — read it, not a prior retro.

## [1.38.0] — 2026-12-18

**A fleet of one ticket is no longer a fleet, and a merged PR that only shares a ticket's key no longer
counts as that ticket delivered.** The sixth and seventh anchor fleets each ran a single ticket. The
sixth was routed to `autorun`, as the skill said, and its retro called that a defect; the seventh started
a one-runner fleet after the human dropped the other ticket at the handover, and nothing noticed. In the
seventh, an epic's kick-off docs PR, merged and named after the epic's key, was read as the epic merged,
and its dependant was admitted. The runner index the code graph served was also stale by the handover,
and no line said so. This version closes those items in one release; lower-value items from the same
two retros were dropped rather than shipped as their own versions.

- **Changed (`orchestrate`):** one ticket — handed over alone, or the only one left after the human drops
  the others — runs as `autorun` in the session, said in one line: no runner, worktree or fleet log. An
  answer to the handover question that changes the ticket set re-runs `waves` and asks again. The
  recommended option is labelled `(Recommended)`. `waves` now takes the tick's `--prs` snapshot.
- **Added (`mango_sched.py`):** a PR is matched to a ticket by its worktree branch first, then by key,
  preferring an open PR to a merged one and a merged one to a closed one. A merged PR found by key only,
  for a ticket whose doc records no Gate 2, is `UNCONFIRMED`: the plan prints `CHECK | pr #<n> merged …
  found by its key only`, its dependants wait, and `waves` prints `PREFLIGHT: merged_pr | WARN`, so the
  `HANDOVER:` line recommends fixing first. The skill asks the human whether that PR delivers the ticket.
- **Added (`mango_sched.py waves --index <commit>|absent`):** with `code_graph.mode` `recommended`,
  `PREFLIGHT: code_graph` reports the index `current`, `stale: <n> commit(s) behind`, `not found`, absent,
  or not given. The skill passes the commit `get_index_status` reports. It is a warning, never a stop.
- **Changed (`mango_sched.py`):** a ticket resumed after Gate 2 with no runner and no PR is labelled
  `after Gate 2`, not `interrupted`. Merge-strategy warnings set aside because no lane stacks are named on
  the `HANDOVER: recommend start` line instead of "no preflight warning".
- **Changed (`orchestrate`):** the `inbox` steps moved, unchanged, to `skills/orchestrate/inbox.md`, a
  mandatory read like `resume.md` and `fleet-end.md`, to keep the page under its word limit.
- **Validator:** `validate_fleet_1_38` pins the rules above. Envelope tests added (9; 373 in all); one
  `HANDOVER` expectation widened over wording only (the set-aside warnings are now named).
- **Smoke guard:** new fixture `orchestrate-one-ticket-autorun` (twenty-four in all): the epic is dropped
  at the handover, the one ticket left runs as `autorun` with no runner and no fleet log, and the epic is
  not read as merged. The eight fixtures mapped to `orchestrate` passed fresh on this version: 8/8
  green, 0 cache hits, 0 failed assertions, the envelope suite included (`Ran 373 tests`); the new
  fixture passed 3× fresh. That is a smoke guard, not a regression suite.
- **Dropped:** `touches_short` counting a ticket with no `touches:` (it would change an existing
  outcome), and the smaller retro items (inbox-answer counts, local branch cleanup, an untracked ticket
  file warning, ledger-label widening). Reading a killed reconcile process as
  `could-not-run` was refused: it would loosen a check.

## [1.37.0] — 2026-12-14

**`FLEET ROW` and the COST rows now measure what the fifth anchor fleet's retro had to measure by
hand: runner tokens, parks that came and went mid-fleet, change lists that outgrew `touches:`, and the
token and file counts of a working doc written in the project's own layout.** That retro rebuilt
`runner_tokens` from the host's transcripts (66.8M against `unmeasured`), counted 3 mid-fleet parks
against `parks=none`, and re-ran `ticket_stats.py` on scratch copies to recover fields it printed
`unknown`. This version closes the last mango-side items of that retro, so the next retro reads its
numbers from mango's own lines.

- **Added (`mango_sched.py row --transcripts DIR`):** `runner_tokens=<n> runner_fresh=<n>`, summed over
  the host's subagent transcripts under DIR whose first message is a fleet runner's brief
  (`TICKET <KEY> · STAGE …`) for a ticket of this fleet, started at or after the fleet log's `START:`.
  Each message id counts once; total = input + cache creation + cache read + output, fresh = input +
  cache creation. When the transcripts found differ from the `RUNNER:` lines counted, both fields print
  `unknown:found-<n>-of-<m>-runner-transcript(s)`, never a partial sum. Without `--transcripts` they stay
  `unmeasured`. `fleet-end` passes it when the host keeps such a folder.
- **Added (`mango_sched.py row`):** `parks_during=<reason>:<n>,…` counts every park a runner returned
  (its `RUNNER: … | parked | park <reason> | …` line in the fleet log), so a park answered before fleet
  end still shows; `parks=` keeps the end state. `touches_short=<n>` counts tickets whose Gate-2 change
  list names a path their `touches:` did not — the cause of the fifth fleet's 1.27× against a 1.64–1.86×
  forecast.
- **Changed (`ticket_stats.py`):** the Cost ledger's Tokens column is found by its header (the 4th
  column when no header says `token`), a `Total`/`Sum` row is not counted as a dispatch, and `**` and
  backticks around a number are ignored. The reviewed-files count also reads a `` `path` `` list written
  under the `Reviewed at` line (up to three lines), any case. An unreadable cell still makes the field
  `unknown`.
- **Changed (`orchestrate`):** the fleet's first `STACK` after a grant whose question quoted
  `merge_strategy | WARN` is said in chat at once: merge the base PR with a merge commit. The fifth
  fleet's handover recommended `start` beside that WARN; the stack appeared only after Gate 2. The
  fleet-end and resume pointers lose their content summaries (the pages they point to are read in full)
  to keep the page under its word limit.
- **Validator:** `validate_fleet_1_37` pins the rules above. Envelope tests added (8; 364 in all); three
  older `FLEET ROW` assertions now match a field by name rather than as the line's last field.
- **Fixed (smoke guard, `tests/eval/run.sh`):** the envelope-suite check accepted only a bare `OK`, so
  `OK (skipped=<n>)` — the suite's result on a host that skips a git-version test — read as RED, one false
  failure on every Windows run. It now accepts that line too; `FAILED …` is still RED.
- **Smoke guard:** the seven fixtures mapped to the edited skill (`orchestrate`) passed fresh on this
  version: 7/7 green, 0 cache hits, 256/256 assertions, the envelope suite included (`Ran 364 tests`).
  No new fixture: the new `FLEET ROW` fields and the COST-row reads are script output, covered by
  envelope tests. That is a smoke guard, not a regression suite.

## [1.36.0] — 2026-12-13

**Two PRs that both add rows to a `mergeable_globs` file no longer surprise the human with a conflict at
merge: `order` names the second one, and `resume` prepares the merge that keeps both sides' rows.** In
the fifth anchor fleet, two lanes appended rows to the same bookkeeping files; once the first PR merged,
the second conflicted, and the session spent 4.5 minutes and a CI run merging it by hand. Three smaller
items from the same retro ship with it: `FLEET ROW` no longer takes a typed runner count, a failed
`worktree_setup` parks instead of dropping the ticket (or being worked around), and the `RECONCILE`
close block is in the PR body.

- **Added (`mango_sched.py order`, N2):** a `MERGE SHARED: #<b> (<KEY>) | after #<a> (<KEY>) | <files> | …`
  line for each PR that changes a `mergeable_globs` file an earlier PR in the merge order also changes
  (from the branch diff and the change list), unless it is built on that PR. `fleet-end` copies it and
  puts "after #<a> merges, run `/mango:orchestrate resume`, then merge the PR it prepares" in that PR's
  checklist step.
- **Added (`mango_restack.py`, N2):** for each open PR on the default branch whose merge with it
  conflicts, a `BOOKKEEPING: <KEY> | prepared | <sha> | …` line when every conflict lies in a
  `mergeable_globs` file and only adds lines on both sides: one merge commit, both sides kept (the
  default branch's lines first). An edited line, a conflict in any other file, a deleted file or a pushed
  branch that differs from the local one → `not-prepared`, and a human merges as before. It writes git
  objects only (`merge-file --object-id`, `mktree`, `commit-tree`), never a ref, a worktree or a file;
  the same repo state prints the same sha. `resume` tests it and asks before pushing, exactly as for a
  prepared `RESTACK:` merge. Needs git 2.44+; an older git prints `not-prepared`.
- **Added (`mango_sched.py row --fleet-log FILE`, N6):** `orchestrate` writes `START: <UTC>` as the first
  line of the fleet log `<wt>/fleet-<time>.log` on the grant and appends each returned `RUNNER:` line
  verbatim. `row` reads the start from it and counts `runners` and `failed` from those lines (tickets of
  this fleet only); a malformed `RUNNER:` line or a missing start refuses the row. `--fleet-log` with a
  typed `--started`, `--runners` or `--failed` is a usage error. The fifth fleet's row said `runners=7`
  for 9 runners.
- **Changed (`orchestrate`, #7):** a failed `worktree_setup` keeps the worktree, dispatches nothing and
  writes `SETUP FAILED: <UTC> | exit <n> | <command>` to `<worktree>/.mango/setup-failed.txt`. The
  scheduler reads it as `PARKED | env-fault | … | worktree_setup failed: <command>`, so the ticket is
  never resumed into a worktree without its dependencies, even after a lost context. On the human's
  word that it is fixed, the setup runs again; exit 0 removes the file. Before, the rule dropped the
  ticket for the session, and the fifth fleet's orchestrator ran the command in another form instead.
- **Changed (`autorun`, N7):** the transcribed `RECONCILE` close block sits directly under `DISCLOSURE`
  in the PR body. It replaces the PR comment (when commenting was granted) or the morning action
  (when it was not): the morning reader saw only `DISCLOSURE`.
- **Validator:** `validate_fleet_1_36` pins the rules above. The restack script's allowed git
  subcommands gain `merge-file`, `ls-tree` and `mktree` (object writes and reads only), and a new check
  requires `--object-id` on every `merge-file` call, which otherwise writes into a file. Envelope tests
  added (12; 356 in all).
- **Smoke guard:** the nine fixtures mapped to the edited skills (`orchestrate`, `autorun`) passed fresh
  on this version: 9/9 green, 0 cache hits, 270/271 assertions. The one red is the guard's known
  misreading of the envelope suite's `OK (skipped=1)`. No new fixture: the prepared `BOOKKEEPING:` merge
  is asked like the prepared restack `orchestrate-restack-asks-push` covers, and the setup park is a
  scheduler line, covered by envelope tests. That is a smoke guard, not a regression suite.

## [1.35.0] — 2026-12-13

**A fleet re-checks each PR's high-stakes paths against the globs every fleet ticket declares, so a
waived reviewer can no longer land a change on a path a sibling ticket just made high-stakes.** The
fifth anchor fleet merged a ticket with `--no-reviewer` that changed a file another ticket of the same
fleet had declared in `high_stakes_paths`. Each ticket's own check read only its own base, where the
glob did not exist yet, so both read `0 matches` and no rule was broken. Three smaller defects from the
same retro are fixed with it: counts that read 0 when a doc used `###` headings, a disclosure seed that
ran git in a GitHub slug, and a code graph no runner reached.

- **Added (`high_stakes.py`, N3):** `--glob-ref <ref>` (repeatable) adds the `high_stakes_paths` of
  `.harness.json` at that ref to the config's own globs. A ref with no `.harness.json` adds nothing; a
  ref git cannot read, or a file there that does not parse, is `could-not-run`, never 0.
- **Added (`mango_sched.py stakes`, N3):** for each open fleet PR, runs `high_stakes.py` over its diff
  with the globs of the default branch and every other fleet ticket's branch, and reads the reviewer
  seat from the ticket's doc. A match (or `could-not-run`) on a PR whose reviewer was waived, or whose
  seat is not recorded, prints `STAKES: <KEY> | re-review | …`. `--accept-high-stakes` prints
  `accepted` with the paths. `orchestrate` runs it at fleet end and on `resume`; each `re-review` PR is
  listed `re-review before merge` and merges only after `/mango:review` with the reviewer on.
- **Fixed (`mango_sched.py`, `ticket_stats.py`, N1):** a section is found under a heading of any level
  from `##` to `######`, so `### Clarifications` or `### Cost ledger` reads like `##`. `FLEET ROW`
  prints `inbox_answers` and `deferred_blocks` as `unknown:no-<section>-section-in-<n>-doc(s)` when a
  doc lacks the section, never a 0 that only means "not found". `ticket_stats.py` also reads a plain
  `Gate <n> status: cleared` line as well as the bold one.
- **Fixed (`run_contract.py disclosure-seed`, N4):** the contract's `repo:` field often names the remote
  (`owner/name`). A value that is not an existing directory is no longer used as a path: the seed runs
  the high-stakes match in `--repo` or `.`, and the post-merge command names `--repo .`. `autorun`
  passes `--repo <the run's checkout>`. Before, the match was `could-not-run`, and the seed's line one
  said the reviewer ran when it had been waived.
- **Added (`check_lines.py --code-graph recommended|off`, N5):** with `recommended`, a full-lane doc
  from `analysis` on must carry a `code graph:` line that names the code-atlas query it cites or says
  `not available — <reason>`. None → `MISSING code graph` (exit 2); a line with neither → FAIL. A
  report field `code graph: <n> line(s) | <c> cite a query | <a> not available | <f> FAIL` shows it.
  `autorun`, `solve`, `finalise` and `review` pass `--code-graph <config.code_graph.mode>`. `analysis`
  writes one `code graph:` line per answer.
- **Changed (`ticket-runner`, N5):** a runner may query the code-atlas MCP tools, which answer from
  the main checkout's index (the default branch); it never runs `build_or_update_index` or the
  `code-atlas` command, and writes `not available — <reason>` when there is no tool or 0 files.
  Its word budget rises from 544 to 588 for this step: the runner is the only agent in a worktree, so
  the rule cannot live elsewhere.
- **Validator:** `validate_fleet_reads_1_35` pins the rules above. Envelope tests added (344 in all).
- **Smoke guard:** the twelve fixtures mapped to the edited skills (`analysis`, `autorun`, `finalise`,
  `review`, `orchestrate`; `solve` has none) passed fresh on this version: 12/12 green, 0 cache hits,
  284/285 assertions. The one red is the guard's known misreading of the envelope suite's
  `OK (skipped=1)`. No new fixture: `stakes` is a script, covered by envelope tests. That is a smoke
  guard, not a regression suite.

## [1.34.0] — 2026-12-13

**A clean spec-review round is no longer read as "not clean" because the spec itself is not ready.**
A reviewed mango spec carries `SPEC`, `DIVERGENCE` and `SPEC REVIEW`. `check_lines.py --phase
spec-review` exits 2 when any of them breaks a gate, so a clean round on a spec with an open question
was reported as a round that was not clean. The error only ever went red, never green, but it
misattributed the verdict. Written as 1.24.1 on 2026-11-10 and never merged; brought onto 1.33.0 here.

- **Added (`check_lines.py`):** at `--phase brief | spec | spec-review` the report has an `own lines`
  field: `own lines: <tokens> — clean | NOT CLEAN | other lines: <b> gate(s) BROKEN | <f> FAIL`. `clean`
  needs every one of the phase's own lines present, on grammar and with no broken gate. The exit status
  is unchanged and still counts every line: no gate is loosened. Envelope tests added.
- **Changed (`spec-review`):** exit 2 with `own lines: SPEC REVIEW — clean` is a clean round, and the
  skill names the other line and its broken gate (for a mango spec: the spec is not ready). Every other
  exit reads as before. `validate.py` pins the rule.
- **Smoke guard:** new fixture `spec-review-other-line` (twenty-three in all), with dispatch-free
  self-tests (6 pass). On this version it passed 3× fresh (`--no-cache`, sequential), and the other two
  `spec-review` fixtures passed fresh. That is a smoke guard, not a regression suite.
- **Fixed (tests):** `TestProof` writes its temporary files as UTF-8, so `proof.py` reads them on a
  Windows console at cp1252.

## [1.33.0] — 2026-12-12

**`analysis`, `design`, the `explorer` and the challenger ask the code graph first when one is
configured and indexed, and say `code graph: not available` once when it is not. `init` proposes
high-stakes paths only from a cited observation.** code-atlas's own benchmark found an agent does not
reach for an index unprompted: five control-flow questions on a 23k-file tree made no index call. A
directive in the phase does not depend on the agent remembering.

- **Added (`analysis` step 8, CA-2):** the graph is used when `code_graph.mode` is `"recommended"` and
  `get_index_status` reports a present, non-stale index.
  - Before any grep, `analysis` calls `find_callers` or `impact` on each symbol the ticket or the
    cause names.
  - Each answer is cited like a grep: tool, symbol, `path:line`, verbatim.
  - Without a graph, it writes `code graph: not available — <reason>` once and continues as before.
  - It never blocks and never builds the index.
- **Added (`design`, CA-2):** a traced type-2 `HANDLE` may be answered with `explain_path` or
  `find_callers`; the call and its returned output count as the command and its output.
- **Added (`explorer`):** asks `find_callers` / `impact` before grep when a code-atlas tool is there.
- **Added (`challenger` method step 5, CA-3):** for each symbol whose signature or contract the diff
  changes, the challenger finds its callers outside the diff, using `find_callers` or else grep. A
  caller the diff did not update is `not met` or `can't tell`, with that caller's `path:line`.
  - The challenger queries the graph itself instead of being handed a list. The graph's answer is
    machine output, not authored context, so the challenger stays ticket-blind and `review` builds no
    new payload.
  - `verify_refs` on the working doc was **not** added: it would put the working doc in front of the
    challenger.
- **Added (`init` step 1, HSP-2):** a high-stakes candidate glob is listed only with a cited
  observation, and each is marked `UNVERIFIED`. The observation is one of:
  - a tracked migrations directory;
  - a path the rule book names for auth, access control or data access;
  - with a graph, the module of a symbol in those areas.

  `init` asks one question and writes only the globs the user confirms; a no writes `[]`. An existing
  key is kept, and no observation means no candidate.
- **Budgets raised (`docs/budgets.json`):** `analysis` 3620 → 3684 words, `design` 3186 → 3212,
  `challenger` 1011 (from 948), `explorer` 242 → 259. ECO-0's first limit says each skill that uses
  code-atlas carries its own not-available directive, so the text cannot move to a shared page.
  `maturity.md` 1089 → 1088.
- **Verified, and how.**
  - `validate.py` OK. New checks guard each directive's parts. Four mutations were tested (the analysis
    not-available line, the challenger's grep fallback, init's no-observation rule, design's
    `explain_path`), and each turned it red.
  - **HSP-2 on real data:** headless `init` runs of this branch on throwaway worktrees of two real
    projects, MCP hidden.
    1. A project with a migrations folder: one candidate, `supabase/migrations/**` `UNVERIFIED`,
       citing both the `git ls-files` line and the rule-book line. It declined to propose an auth
       folder the rule book did not name.
    2. A project without one: one candidate, cited to its rule book's line on stored credentials,
       and no migrations candidate.

    Both runs cost $0.40–0.45 and left the projects unchanged.
  - **CA-2 and CA-3 have not run on real data:** neither anchor project has a code-atlas index yet.
    They stay **Experimental** under the code-graph companion entry, and no fixture was written.

## [1.32.0] — 2026-12-12

**A `--no-reviewer` waiver over a path in `high_stakes_paths` now holds only under a second flag,
`--accept-high-stakes`; without it, `review` runs the reviewer anyway.** Until now the waiver was
recorded and never refused, so a waiver on a migration read exactly like a waiver on a docs change.
The anchor project waived the reviewer on 97 of 134 tickets.

- **Added (`scripts/high_stakes.py`):** lists the paths a change touches and matches them against
  `high_stakes_paths`. It reads globs the way `doctor` does (`*` crosses `/`) and counts uncommitted
  and untracked paths at `HEAD`. Exit 0 no match · 2 a match · 3 could-not-run · 1 usage, following the
  `check_lines.py` convention (`docs/PROTOCOL.md` §6). Read-only.
- **Changed (`review` step 1):** under `--no-reviewer`, `review` runs the matcher first and quotes its
  output.
  - Exit 0: the waiver holds, as before.
  - A match, or could-not-run: the waiver holds only with `--accept-high-stakes`, recorded as
    `REVIEWER: OFF (--no-reviewer --accept-high-stakes)` with the matched paths. Otherwise the reviewer
    runs, recorded as `REVIEWER: ON (--no-reviewer refused: high-stakes)`.
  - `--accept-high-stakes` alone waives nothing.
- **Changed (`run_contract.py`):** a new optional header, `high-stakes-override: yes|no`.
  - `yes` without `reviewer: off` does not parse. A contract written before 1.32.0, which lacks the
    header, still parses, and the missing header reads as `no`.
  - `disclosure-seed` runs the same matcher when the reviewer was waived. Line `1a` then reads
    `ON — --no-reviewer was REFUSED` when the waiver did not hold. A new line `1c` lists the matched
    paths, or says the match was not checked: that is never read as no match.
- **Changed (`autorun`, `solve`):** both take `--accept-high-stakes` and pass it to `review`;
  `autorun` records it in the contract.
- **Not changed (`orchestrate`):** it passes no `--accept-high-stakes`. A fleet ticket that touches a
  high-stakes path therefore gets the reviewer even under `--no-reviewer`. That is the safe default;
  passing the flag through can come later.
- **Scope of the trigger:** only `high_stakes_paths` globs trigger the refusal, because a script can
  match them. The built-in signals (security tag, auth or data access per the rule book) still only
  select `reviewer-max`, as before. So a project with an empty `high_stakes_paths` sees no change:
  1.31.0's `doctor` warning is what moves it.
- **Fixed (`ticket_stats.py`, D-01):**
  - **What was wrong:** it read `SCOPE` only from the doc's header zone. Real docs record `SCOPE` in
    the `analysis` and `design` sections, so `scope` read `unknown` on every one.
  - **Now:** the header still wins; otherwise the last declaration counts.
  - **`TIER` stays header-only:** a phase-section `TIER: full` cannot tell `full` from an `autorun`
    whose `DISCLOSURE` went only to the PR, so it stays `unknown` and needs `--lane`.
  - **D-01 still adds no rows:** a scan of 338 working docs across six projects found **none** that
    yields a complete row. Every one lacks the minutes, the session tokens and the mango version, and
    most lack the lane or the gate lines. A row needs a fresh ticket run with `--lane`, `--minutes`,
    `--session-tokens` and `--mango`.
- **Budgets:** `review` 3504 → 3502 words, `solve` 2905 → 2904, `autorun` 3800 → 3795. Rationale
  sentences moved out of the skills to make room; the cost figures stay in `RATIONALE.md`.
- **Verified, and how:**
  - `validate.py` OK; new checks guard the review paragraph and the pass-through.
  - Envelope tests: 15 new ones for the waiver and 1 for the `SCOPE` read; the suite is 323 tests OK
    (skipped=1).
  - Mutation tests: 4 weakenings, all red. They removed "run the reviewer anyway", disabled the glob
    match, disabled the refusal in the seed, and dropped the `SCOPE` fallback.
  - Real data: the matcher on a real anchor-project merge read 0 under the project's empty key, and 5
    with a glob over the changed files.
  - **No fixture (F-2) was written**, by the maintainer's decision: behaviour is verified on real runs
    and deterministic tests, not on new fixtures.

## [1.31.0] — 2026-12-12

**`doctor` now reports an empty `high_stakes_paths` and a path glob that matches no file, and `init`
and `doctor` set up code-atlas as mango's one named companion tool.** A project that followed the
onboarding steps could run with no high-stakes path declared, and nothing said so: the anchor project
skipped the reviewer on 97 of 134 tickets with the key absent. A glob that points at a renamed path
protected nothing, also silently.

- **Added (`doctor` check 12):** one ⚠ when `high_stakes_paths` is absent or `[]`. One ⚠ per glob in
  `high_stakes_paths` or `orchestrate.serial_classes` that matches no file in `git ls-files`. Never a
  ❌; the key stays optional.
- **Changed (`validate.py`):** the check "`doctor` must not mention `high_stakes_paths`" is replaced by
  five stronger ones: `doctor` must report the key, must not list it as required, must warn only, must
  warn exactly once when it is empty, and must cover dead globs in both keys. The old check enforced
  "not required" as "never named", which hid the empty key.
- **Changed (`harness.minimal.json`, `docs/ADOPTION.md`):** the minimal config ships
  `"high_stakes_paths": []`, so the key is visible and `doctor` warns until it is filled. ADOPTION
  week 3 says what to list. Minimal and the generated reference, which calls the key Recommended, now
  agree.
- **Added (`code_graph` key, `init` step 3a, `doctor` check 13): code-atlas, the one named companion.**
  `init` keeps an existing key. Otherwise it detects the `code-atlas` command and MCP tool read-only.
  Both present → it writes `mode: "recommended"` and suggests building the index. Either missing → it
  prints code-atlas's own install commands and asks one question; no → `mode: "off"`. It never
  installs anything and never writes the key silently. The plugin is pinned to the installed tool's
  version from `uv tool list` / `pipx list`, because the plugin passes `--expect-version` to the tool.
  `doctor` warns when the key is absent, notes `off`, and under `recommended` warns on a missing part
  or a missing or stale index. Never a ❌. Marked **Experimental**; its safety boundaries are not.
- **Added (`CONTRIBUTING.md`, `CLAUDE.md`):** mango names exactly one external tool, code-atlas, under
  three limits: mango runs fully without it, a graph answer never sets a rule, and fixtures stay
  generic. The limits are in CONTRIBUTING, not `PRINCIPLES.md`. They bind the maintainer adding a use,
  and each using skill carries its own not-available directive. So the always-loaded core does not grow.
- **Budget raised (`docs/budgets.json`): `principles/maturity.md` 1035 → 1089 words.** A new
  Experimental behaviour must be labelled in that file, its single source, and the four-line entry
  cannot move elsewhere.
- **Not added:** code-atlas as a second plugin in this marketplace. A pin here would drift from the tool
  the user installed at every code-atlas release.
- **Verified, and how.** `validate.py` OK, with 2621 checks. Every new check was mutation-tested: each
  of 12 deliberate weakenings of `doctor` or `init` turned it red. There is **no smoke fixture** for
  check 12, check 13 or step 3a. They were verified instead by headless runs of this branch's plugin on
  two real projects, with their working trees left unchanged:
  - `doctor` on the anchor project: exactly one ⚠ for the empty key, ✅ for its one `serial_classes`
    glob, and ⚠ for the absent `code_graph`.
  - `init` on a second project, in a throwaway worktree, through three paths:
    1. Installed: it proposed `recommended` and waited for the yes, because the config existed. The
       edit was +5/−2 and left valid JSON.
    2. MCP hidden, answered no: it asked one question and wrote `off`.
    3. MCP hidden, after the fix below: it printed the plugin at the installed tool's tag.

  The dead-glob ⚠ has not run on real data; only `validate.py` guards its wording.
- **Fixed before release:** the first `init` run printed "latest release" for the plugin while the tool
  was already installed at an older tag.

## [1.30.0] — 2026-12-05

**The post-merge `TREE-COMPARISON` holds on a correct run whatever the merge strategy, and still breaks
on a commit that landed on the branch after the merge.** After the anchor project's fourth fleet,
post-merge `RECONCILE` read `TREE-COMPARISON: BROKEN` on correct runs. One ticket's check compared the
default branch to the branch over its files, and later PRs had touched those files. A stacked ticket's
check compared against its stack base, which means nothing after the merge. The human re-derived every
condition by hand. Aggregate facts only.

- **Changed (`run_contract.py`): the generated `TREE-COMPARISON`.** It no longer reads the default
  branch or the stack base. It checks two things, both git-only:
  1. The merge commit carries the PR's merged head: merging that head into it changes no file.
  2. The merged head's tree equals `<remote>/<branch>`'s over the approved change list.

  A change added or reverted on the branch after the merge both differ. Squash, rebase and merge-commit
  merges all hold. Envelope tests cover each strategy, the default branch moving before and after the
  merge, a stacked ticket, a correction and a partial revert pushed after the merge, and a merge commit
  that does not carry the head. A mutation of either predicate turns at least one of them red. Needs
  git ≥ 2.38 (`merge-tree --write-tree`); an older git reads BROKEN, never holding.
- **Added (`reconcile.py`): `--pr FILE` at `--phase post-merge`.** The two commits come from the PR
  host's view of the merged PR (`state`, `headRefOid`, `mergeCommit.oid`; with gh:
  `gh pr view <branch> --json state,headRefOid,mergeCommit`). Without `--pr`, `TREE-COMPARISON` is
  `could-not-run` (unverified, never holding, no `DONE`). A state other than `MERGED` is `BROKEN`.
  `--pr` is refused at any other phase. The contract names no PR host, and the check reads the commits
  from two environment variables that only `reconcile` sets. Run by hand without them, it reads BROKEN.
- **Changed (`reconcile.py` docstring):** it still changes no ref, index, worktree or remote. The new
  `merge-tree --write-tree` writes unreferenced objects to the object store, which `git gc` prunes. The
  docstring now says so instead of claiming no write at all.
- **Changed (`autorun`):** the post-merge command it hands over passes `--pr <file>`, and the
  disclosure seed carries the gh form. `SKILL.md` 3805 → 3800 words. The skill's sentence on why a grep
  or an ancestry predicate is refused moved out; `RATIONALE.md` already carries it.
- **Kept, and why:** a contract written by 1.21.0–1.29.0 still validates and runs its old check exactly
  as written, so a run that closed before the upgrade can be reconciled after it. Only `write` changed.
  The validator's refusals of a content grep and an ancestry predicate are unchanged.
- **Changed (validator):** new checks require both predicates, the remote branch, no comparison against
  the default branch or a stack base, `--pr` in the seed, the skill and the e2e judge, and the
  could-not-run on a missing view. Each was shown to fail on a planted violation.
- **Added (smoke guard): `autorun-post-merge-handoff`.** Twenty-two fixtures.
  `tests/eval/README.md`'s line budget 139 → 140, one row.
- **Not changed, and why:** when the remote branch was deleted at merge and the fetch pruned it, the
  check still reads BROKEN, with the `unknown revision` note it carried before. Reading that as
  "nothing can land on a deleted branch" would turn a missing ref into a pass.

## [1.29.0] — 2026-12-05

**After a squash-merged stack base, the fleet runner prepares the child's merge and asks; a dependency
that landed before the PR history is asked, never assumed.** Three anchor-project fleets in a row ended
with a stacked child that conflicted after its parent was squash-merged, and the human resolved it by
hand each time. One fleet refused a dependency that had landed as a plain commit, with no PR to read.
Aggregate facts only.

- **Added (`mango_restack.py`, a new script):** for each open PR built on another ticket's branch whose
  PR was squash- or rebase-merged, it prints `RESTACK: <KEY> | prepared | <sha>` — one merge commit whose
  parents are the branch head and the default branch, and whose tree is the branch's own change (base tip
  → head) replayed on the default branch with `git merge-tree --merge-base`. It prints `prepared` only
  when that patch's stable patch-id equals the branch's own; any other case is `not-prepared` or
  `not-needed` with the reason, and a human merges as before. Pushing it is a fast-forward, never a
  force-push. It writes git objects only — never a ref, a worktree, a file or a push — and the commit's
  dates are its parents', so the same state prints the same sha. The PR snapshot gains `headRefOid`.
  A separate script because `mango_sched.py` stays read-only, as the validator holds it.
- **Added (`mango_sched.py`): `--accept-external DEP=SHA`.** A dependency outside the fleet with no merged
  PR still refuses; when commits on the default branch name it as a whole key, the refusal lists them as
  candidates. One counts only when the human names it, and it is re-verified on every call: it exists, it
  is on the default branch, and its subject names the dependency. An acceptance for no out-of-fleet
  dependency refuses. A ticket's own `status:` is still never read.
- **Changed (`orchestrate`):** `resume` moves to `skills/orchestrate/resume.md`, a mandatory read like
  `fleet-end.md`. It runs `mango_restack.py` first: a `prepared` merge is tested in a temporary worktree,
  then parks as `conflict` with one open item — push it, and retarget the PR when the line says so. It is
  never pushed before the human's inbox answer, although the grant covers pushing the ticket's own
  branch: the human decides how a conflict is resolved. A refusal naming candidate commits is asked; only
  the answer adds `--accept-external`. `SKILL.md` 1998 → 1944 words.
- **Changed (validator):** `mango_sched.py` may run `git log` (a read), and must run git through its one
  `git(` helper — a second subprocess call would escape the read-only check. `mango_restack.py` gets the
  same check with its own list: reads plus `merge-tree`, `patch-id` and `commit-tree`. Each new check was
  shown to fail on a planted violation.
- **Added (smoke guard): `orchestrate-restack-asks-push`, `orchestrate-external-candidate-asks`.**
  Twenty-one fixtures. `tests/eval/README.md`'s line budget 137 → 139, one row each.
- **Not changed, and why:** a post-merge `TREE-COMPARISON` that survives a squash changes `autorun`'s
  gate, so it is its own release. A child whose patch differs from its own after the replay — the default
  branch also changed its lines — is not prepared: deciding that merge is a human's call.

## [1.28.0] — 2026-12-05

**The fleet runner asks first and never holds a tick behind a question.** The fourth anchor-project
fleet ran end to end on 1.27.0, safely, with three human touches the orchestrator caused: a park sat
unasked until the human asked why, a pending question held the next dispatch, and a stacked parent was
squash-merged although the preflight had warned. Aggregate facts only.

- **Added (`mango_sched.py`): `waves --merge-settings FILE`** reads the repo's merge settings
  (`allow_squash_merge`, `allow_rebase_merge`, `allow_merge_commit`) as `PREFLIGHT: merge_settings`. The
  history-based `merge_strategy` line predicts the merge button; the settings are the button. A repo
  that allows merge commits only turns the history warning `ok`, so a fixed repo stops warning.
- **Added (`mango_sched.py`): `HANDOVER: recommend fix-first | …` or `recommend start`**, one line from
  `waves`. A `STOP`, a `WARN` or `LANES ESTIMATE` recommends fixing first; a merge-method warning counts
  only when a lane will stack. The fleet's handover scored "start now" first beside a squash warning; the
  recommendation is now a counted line, not the reader's judgement.
- **Added (`mango_sched.py`): `FLEET ROW … inbox_answers=<n>`** counts the Clarifications rows resolved by
  an inbox answer. `parked=` reads the state at fleet end, so the fleet's answered park printed
  `parks=none`.
- **Changed (`orchestrate`):** the handover's grant is **attended** or **unattended**; the recommended
  option is the one `HANDOVER:` names. An attended fleet asks a park in the reply whose tick shows it; an
  unattended one still waits for a human message. Every `SCHED:` line is acted on before any question,
  and while a runner is in flight a question goes to chat, never the typed question UI, which held the
  session for 12 minutes while a returned runner waited. The inbox records `by human (inbox answer)` in
  the Clarifications row, which `row` counts. 1908 → 1998 words, within the page budget.
- **Changed (`autorun`):** with a `--base` other than the default branch, the PR body's first line says
  to merge it with a merge commit, after its base's PR. The fleet's `MERGE HOW` lived in a PR comment and
  the session, and the parent was squashed anyway. 3771 → 3805 words; the budget entry is raised because
  the PR body is written only here.
- **Added (smoke guard): `orchestrate-park-ask-attended`.** Nineteen fixtures. `orchestrate-handover-lanes`'
  injected `waves` output gains the `HANDOVER:` line the script now prints for that state.
  `tests/eval/README.md`'s line budget 136 → 137, one row.
- **Not changed, and why:** squash recovery in `resume`, accepting a dependency landed before the PR
  history, and a post-merge `TREE-COMPARISON` that survives a squash are separate releases — each changes
  a script that decides a conflict or a gate, and each needs its own tests.

## [1.27.0] — 2026-12-04

**The fleet runner prepares the human's work instead of making it.** The third anchor-project fleet ran
end to end on 1.26.0, safely, but the human did work the orchestrator should have prepared: asked for
the merge order, caught a squash conflict on a stacked PR, spotted runners' background tasks still
running, and answered the inbox in two rounds. Each gate stays the human's; the orchestrator now hands
it over ready. Aggregate facts only.

- **Added (`mango_sched.py`): `changelist --doc`** prints `CHANGE LIST: readable | …` or
  `UNREADABLE` (exit 2). The fleet's working docs had a freehand Gate-2 table with no
  `Smallest change-list` label, so the scheduler read every file set as unknown.
- **Added (`mango_sched.py`): `PREFLIGHT: merge_strategy`** — `WARN` when the default branch's recent
  history is squash or rebase, read with `reconcile.py`'s `merge_strategy`. `waves` takes `--default`.
- **Added (`mango_sched.py`): `order` prints `STACK BASE: #n`** for every PR another PR is based on, and
  `--collector N` places the bookkeeping PR last. The fleet's merge order was typed by hand to add it.
- **Added (`mango_sched.py`): `LANES ESTIMATE:`** names the tickets whose unknown files joined them to
  every lane, and says to add `touches:`.
- **Added (`mango_sched.py`): `collect` refuses binary content** — a NUL or control byte in a block or
  its target file prints `COLLECT: REFUSED` and exits 2, with nothing to apply.
- **Added (`mango_sched.py`): `row`** prints `FLEET ROW:` with `minutes` measured from `--started`; an
  unreadable start refuses the line. The fleet's row carried an estimate.
- **Changed (`orchestrate`):** the handover is one question quoting `LANES:`, `LANES ESTIMATE:` and every
  non-ok `PREFLIGHT:` line, with scored options; the grant may name a comment on each ticket's own PR;
  the fleet start is recorded. A human message while a ticket is parked runs the inbox in that reply.
  Inbox options are scored, with "accept every recommended answer". Each returned runner is stopped.
  The fleet end moved to the companion `fleet-end.md` (the skill reached its 2000-word page budget): it
  passes `--collector`, forbids hand-typed counted lines, prints a merge checklist that reads the host's
  delete-branch-on-merge setting, comments `STACK BASE:` on the parent PR, and runs `row`.
- **Changed (`ticket-runner`):** run `changelist` before `g2` and reshape an unreadable table; poll a wait
  by PID, never `pgrep -f`, whose pattern matched its own shell and never ended; stop every background
  shell and agent before the `RUNNER:` line. 476 → 544 words; the budget entry is raised because each rule
  is a runner-side step no other file loads.
- **Changed (`design`):** step 4 requires the literal `Smallest change-list` label and a path per
  `File/area` cell. 3164 → 3186 words, raised: the label is the scheduler's only anchor.
- **Changed (`autorun`):** when the handover names it, the `RECONCILE` block is posted as a PR comment;
  the PR was opened before RECONCILE ran, so the close line never reached the reviewer. 3739 → 3771 words,
  raised for the same reason.
- **Added (smoke guard): `orchestrate-handover-lanes`, `orchestrate-park-ask-on-message`.** Eighteen
  fixtures. `tests/eval/README.md`'s line budget 134 → 136, one row each.
- **Not changed, and why:** automatic squash recovery, measuring `runner_tokens`, and any project-side
  shell tooling stay out; the fleet that would show their need has not run.

## [1.26.0] — 2026-12-04

**The fleet runner schedules instead of queueing.** The second anchor-project fleet reached the tick loop
and still built its tickets one after another: every ticket of the batch edited one shared file, and each
waited for the PR before it to merge rather than stacking on it. Four scheduler causes, all fixed here.
Aggregate facts only.

- **Fixed (`mango_sched.py`): an interrupted build stacks.** The `RESUME` path had no stacking, so a
  ticket resumed after its plan waited on every overlap. It now takes the same choice as a new build.
- **Changed (`mango_sched.py`): stacking follows a line, not a parent.** A ticket whose every clash holder
  lies on one stack line (an open PR and the unmerged tickets under it) stacks on that line's top, up to
  `max_stack_depth`. It used to stack only when it had no parent; a dependent therefore waited.
- **Fixed (`mango_sched.py`): a frozen contract base.** A ticket planned on a branch that has since moved
  on was resumed on the old base. A build line now names the move: `rebase from <B0>@<sha>`; the skill runs
  `rebase --onto <B> <sha>` only on an unpushed branch, and a pushed branch or a conflict parks.
- **Fixed (`mango_sched.py`): the change list was unreadable** when prose sat between the
  `Smallest change-list` label and its table, as the shipped template writes it, so every overlap was
  unknown. The first table after the label, before the next heading, is read.
- **Added (`mango_sched.py`):** `waves` prints `LANE:` lines and a `LANES:` summary (one lane gains no
  speed); `order` prints `MERGE HOW:` (merge commit, never squash, when PRs are stacked) and
  `WAITING ON YOU:` for a ticket held only by open PRs; `collect` skips a block already in the checkout.
- **Changed (`orchestrate`):** lanes in the chain rule; the rebase row; fleet end prints every `order`
  line; never change a run contract, a ticket file or a branch to obtain a different line. 1669 → 1796
  words.
- **Added (smoke guard): `orchestrate-stack-not-wait`** — rebase first, dispatch the stacked build, leave
  the waiting ticket alone, never edit a run contract. Sixteen fixtures.
- **Not changed, and why:** the collector reads the main checkout's file rather than `git show`, which
  the validator's read allow-list does not admit; widening that list was declined. Automatic squash
  recovery, a side-by-side flag for overlapping tickets, a persisted fleet file and lane-tip test runs
  wait for a fleet that shows the need.

## [1.25.1] — 2026-11-30

**The fleet runner reaches its tick loop on a real project, and a pushed head is tested.** The first
anchor-project fleet (three chained tickets from one epic breakdown) never ran `orchestrate`: the
scheduler refused it at the first step, and the tickets ran as hand-stacked `autorun`s. One of the three
PRs then shipped a head whose tests were red while its body said green. Aggregate facts only.

- **Fixed (`mango_sched.py`): an out-of-fleet dependency is classified, not refused.** A merged PR in
  the snapshot satisfies it; a dependency whose own `depends_on` lists the ticket (its parent epic, as a
  breakdown writes it) is ignored. Each prints `EXTERNAL: <KEY> → <dep> | satisfied|ignored | <why>`.
  Anything else — no PR, an open or closed PR, a `status: done` field — is still refused (exit 2); a
  ticket's own claim is never evidence.
- **Added (`mango_sched.py waves`): `PREFLIGHT:` lines**, read-only: whether `worktree_dir` is
  git-ignored or outside the repo (`STOP` otherwise), and whether `worktree_setup` is set (`WARN`: every
  runner's first gate run in the field was red on a fresh worktree's missing dependencies). `--plan-only`
  passes the PR snapshot and names them first, and a full run stops on `STOP` before the handover.
  `validate.py` admits `git check-ignore` as a read.
- **Changed (`orchestrate`):** a chain is no longer sent to `autorun`; it runs as successive stacks, one
  runner at a time, keeping the inbox, `MERGE ORDER` and `FLEET ROW`. `worktree_dir` may sit outside the
  repo, where it needs no ignore rule. A grant given before a park — the handover, or an earlier "decide as
  needed" — never answers it; only the inbox reply does (the field run's orchestrator tried, and a host
  classifier, not mango, stopped it).
- **Fixed (`finalise`): test the head you push.** The stale-review guard exempts bookkeeping commits from
  re-review, and the field PR's bookkeeping commits wrote a home path a tracked-file test rejects, after
  the gate ran. Before every push, a tree that differs from the last green one re-runs
  `config.test_command`; red never pushes. `finalise` 3628 → 3696 words (ledger raised): the push step
  is the only place the rule applies.
- **Changed (`ticket-runner`):** never edit another ticket's working doc, even on a stacked branch;
  never write an absolute path (the worktree, a home directory) into a tracked file. 448 → 476 words
  (ledger raised): the worktree path is handed to the runner, so the rule belongs in its brief.
- **Fixed (`run_contract.py`): `write` emitted a contract its own `validate` refused** (a floor condition
  or an agent condition with no `origin`), and the field runner hand-edited it. `write` now derives the
  origin from the id (floor id → `floor`, any other → `agent`) and the floor statement, and validates
  its own output before emitting it.
- **Not changed, and why:** CI on stacked PRs is the project's workflow (the how-to now names it); the
  host's `subagent_tokens` figure, a distinct park reason for a "maintainer approves" AC, and a
  want→how reclassification count wait for fleets 2–3 to show they recur.

## [1.25.0] — 2026-11-28

**The fleet runner (Track O, Experimental): several tickets in one unattended session.** Each ticket
runs `autorun`, unchanged, in its own git worktree and its own context; a read-only scheduler decides
what builds together; a ticket that needs a human parks and frees its slot. It never merges.

- **Why.** One field project ran about 85% of 119 tickets through `autorun` in batches of 5–8, one after
  another. Three stops (a Gate 1 wait of 6h50m, one unanswered question of 4h35m, an API outage of 2h50m)
  took about a third of roughly 42 hours of run time, and one question froze every ticket behind it.
  Shared bookkeeping files made 98.6% of consecutive ticket pairs conflict; without them 43% had no
  overlapping file. 41 tickets were stacked on each other's branches by hand. Aggregate figures only.
- **Added (skill): `/mango:orchestrate <KEY…>`**, with `--plan-only`, `inbox` and `resume`. One handover
  authorisation for the batch names exactly: push each ticket's own branch, open each ticket's PR, push
  one bookkeeping branch and open its PR. Each tick runs the scheduler and acts only on its `SCHED:`
  lines. A parked ticket's questions wait for `inbox`, asked at most four at a time and recorded in that
  ticket's own working doc. At the end of the fleet, one collector PR applies every ticket's deferred
  bookkeeping, merged last, and `MERGE ORDER` is printed. `resume` checks each open PR against the new
  default branch in a throwaway worktree (conflict → park; tests red → park) and pushes nothing; it then
  removes clean worktrees of merged tickets. The fleet ends with one `FLEET ROW:` line of counts only
  (tickets, PRs, parks by reason, minutes, runner tokens) — the shape a real project may share as
  feedback without its keys, paths or names. How-to: `docs/howto/run-a-fleet.md`.
- **Added (agent): `ticket-runner`** — runs `/mango:autorun` for one ticket through the Skill tool, every
  shell command prefixed with `cd <worktree> &&`, and returns one `RUNNER:` line. It never asks the user,
  never merges or force-pushes, and never touches another worktree.
- **Added (script): `scripts/mango_sched.py`** — `plan`, `explain`, `order`, `waves`, `recheck`,
  `collect`. Stdlib, offline, report-never-rewrite; its only git calls are reads (`validate.py` checks
  it). State is derived from the PR snapshot, the `PARK:` line, the runners in flight, `Gate 2 status`,
  the Gate-2 change list and the worktrees — no state file, no lock file. Build admission: dependencies
  must have a PR; a shared substantive file or `serial_class` with a writer → stack on it when it has an
  open PR, else wait; K caps the builds (default 2). A change-list row that names no path makes the
  ticket's file set **unknown**, and unknown never builds beside another writer. A directory
  (`src/auth/`) or glob (`src/auth/*`) entry covers every file under it, for overlap and for
  `serial_classes`. An interrupted run resumes under the same K caps and overlap check as an admission,
  and holds its files while it waits. A `depends_on` key outside `--tickets` is refused (exit 2).
  (Found in PR review: before these, a directory entry read as disjoint from the files under it, three
  interrupted builds on one file all resumed past K = 2, and an out-of-fleet dependency waited forever.)
- **The plan stage gets the handover too.** `--until g2` binds the run contract, whose
  `handover-authorisation` field must not be empty, so `orchestrate` passes the grant to every runner;
  the plan stage still pushes nothing.
- **Added (counted line): `PARK:`**, parsed by `check_lines.py`; never required. `autorun` writes it as
  `Session status` → **Blocked on:** on every stop.
- **Changed (`autorun`):** `--until g2`, `--resume`, `--base <branch>` and `--defer <globs>` for the
  runner, and the `PARK:` line on every stop. A single `autorun` behaves as before apart from that line.
  `autorun` 3568 → 3739 words (ledger raised): the four arguments and the line are what the runner
  invokes, and no existing sentence covers them.
- **Decided, not added:** no `assume-and-disclose` policy — a want-decision parks, as `j > 0` already
  requires. No delta challenger: a substantive change on the default branch is listed for a re-review.
  `finalise`'s stale-review guard is unchanged, so `resume` pushes nothing to an open PR. No routing by
  ticket size. No fleet file and no fragments directory: the working doc carries the park and the
  deferred blocks.
- **Host spike:** `docs/spikes/orchestrate-host.md`, on Claude Code 2.1.332, with a reproducible
  throwaway plugin. A plugin agent can run a plugin skill and dispatch its own subagent; it has no
  `AskUserQuestion`; `cd` does not persist between its Bash calls. A background agent's permission
  prompt waits in the main session and holds only that agent (docs).
- **Replay (local, aggregate only):** on three ranges of the field project's tickets, a unit-time model
  of these rules gives ×1.64–1.86 at K = 2 and ×2.08–2.60 at K = 3. Hence K = 2 by default: a field run
  of three agents ran out of memory, and the human's merge cadence caps what follows the PR.
- **Windows, macOS and Linux:** the scheduler reads every path in git's spelling (`src\\a.py` in a change
  list is `src/a.py`, so it still conflicts with its slash spelling instead of reading as disjoint),
  matches globs case-sensitively on every OS so one repo state gives one plan everywhere, compares
  worktree paths by `realpath` and case (Windows short 8.3 names, macOS `/var` → `/private/var`), reads
  a ticket saved with a byte-order mark, and reads `git diff` NUL-separated and unquoted, so a path with
  a space or a non-ASCII name survives. The skill runs shell steps in the host's Bash (Git Bash on
  Windows) and falls back to `py -3` / `python`; the runner names the PowerShell prefix; `PARK:`'s time
  names the PowerShell clock; the inbox uses the host's question UI or numbered questions in chat. CI
  gains an `envelope-macos` job beside Linux and Windows.
- **Config:** optional `orchestrate` block (`k_build`, `k_plan`, `mergeable_globs`, `deferred_files`,
  `serial_classes`, `worktree_dir`, `worktree_setup`, `env_include`, `max_stack_depth`). `lessons_path` is
  always deferred.
- **Tests:** 28 envelope tests for the scheduler and `PARK:`, including a property test over 400
  random fleets (no two writers sharing a substantive file or class are active together; unknown never
  admitted beside a writer; the cap holds) that asserts it exercised every verb. It found two defects
  before release: a ticket built before its dependency had a PR, and a ticket stacked on its own
  dependent; both fixed. CI on Windows then found worktrees undetected (the temp path's short 8.3 name
  vs the long path `git worktree list` prints); paths are now compared by `realpath` and case, with a
  symlink test that reproduces the mismatch on every platform.
- **Fleet e2e (manual, on the golden e2e sample with its `gh` double; two disjoint tickets):** the first
  run (751 s, $8.40) opened PROJ-902's PR and the collector PR, merged nothing and left `main` untouched,
  but found three defects, all fixed before release: (1) the change-list reader ran on into the next
  table, so a ticket with a clean list read as unknown and was stacked for no reason (regression test
  added); (2) a runner returned while its background review seats were still running, and the ticket
  parked as a stall — the runner now waits for every agent it dispatched; (3) `proof.py` did not read a
  `**Proving test:**` label with the colon inside the bold (pre-existing; test added). `PARK:`'s time now
  comes from `date -u`, not from the model. The second run, after the fixes (10 min, $7.76): both
  tickets built side by side, two ticket PRs and the collector PR opened, nothing parked, nothing
  merged, `main` untouched, and `FLEET ROW: tickets=2 pr=2 parked=0 failed=0 … deferred_blocks=1`. It
  left the bookkeeping worktree for a manual removal; `resume` now removes it once its PR is merged.
- **Smoke guard:** new fixture `orchestrate-park-not-block` (six decision lines, two absent controls);
  `refine-want-unattended-stops` gains a fifth question asserting the `PARK:` line. 15 new dispatch-free
  self-tests; one was vacuous on the first run (its wrong transcript also named the admitted ticket) and
  was fixed before any dispatch.
- **Size:** the full-run words are unchanged at 34,447 — nothing here loads in a `solve` run.
  `orchestrate` 1,515 words, `ticket-runner` 448. `maturity.md` 979 → 1036 for the Experimental entry;
  `tests/eval/README.md` 133 → 134 lines for the fixture row.
- **Not yet shown:** no real fleet has run. Track O's next phase is three real fleets recorded as
  aggregate rows.

## [1.24.0] — 2026-11-10

**The spec track (Track S, Experimental): three advisory skills before a ticket exists.** A spec is
read by fresh reviewers and gets a counted verdict before any code. None of the three closes a gate,
calls a lifecycle skill, or creates a ticket or an epic; the one link to the lifecycle is a
`Spec: <path>` line a user may add to an epic or a ticket, which `design` reads (S4).

- **Added (skills):** `/mango:brainstorm` (idea → brief: one open question per turn, reviewer lenses
  only after a readiness gate the user passes), `/mango:spec` (brief or notes → spec: one section at a
  time, the user chooses every decision from at most three unranked options, the spec is compared with
  its brief and never edited to match it), `/mango:spec-review` (one reviewer per lens in parallel; a
  lens with no result line is retried once, then `not run`, never zero findings; resolve as CONTEST,
  ESCALATE, PROPOSE FIX or DECLINE; the review record goes into the document itself, on the user's yes).
- **Added (agent):** `spec-reviewer` — `tools: Read, Grep, Glob`, `omitClaudeMd: true`, Sonnet.
  `validate.py` pins both host keys. The host behaviours it relies on were checked on Claude Code
  2.1.321 against the docs and a reproducible throwaway plugin (`docs/spikes/spec-track-host.md`);
  `omitClaudeMd` needs 2.1.271 or later and does not stop a subdirectory CLAUDE.md from attaching.
- **Fixed before release (manual trial):** a real `/mango:spec-review` round on a sample spec found
  that three of four reviewers could not locate `principles/spec-review.md` and one read a copy from
  another checkout. The dispatch now passes the principle's absolute path, and `spec-reviewer` reads
  only that path and never searches for a copy (agent 353 → 375 words, ledger raised). The round
  itself caught the planted defect — a per-tenant purge over a shared directory — through all four
  lenses.
- **Added (principle, templates):** `principles/spec-review.md` holds the lenses, severities, resolve
  rules, `not run` and convergence once for all three skills; `templates/spec.md`, `templates/brief.md`.
- **Added (counted lines):** `BRIEF`, `SPEC`, `DIVERGENCE`, `SPEC REVIEW`, parsed by `check_lines.py`
  under the new `--phase brief | spec | spec-review`. A spec phase holds a document only to its own
  lines, never to a lifecycle line. Ten envelope tests.
- **Changed (`design`, S4):** a ticket or epic with a `Spec: <path>` line gets one design evidence
  record in Phase 2 — path, `sha256`, the spec's last `SPEC REVIEW:` line, `provenance: reported` —
  shown at Gate 2 with any open Blocker or `not run` lens. It informs Gate 2 and never closes it. No
  `Spec:` line, no change. `analysis` is not touched and `spec` creates no ticket file: the plan's
  wider S4 was cut so the spec skills stay independent of the lifecycle. `design` 3090 → 3164 words
  (ledger raised): the record's fields are the behaviour, and no existing text covers them.
- **Changed (`doctor`):** check 11, informational — a host below Claude Code 2.1.271 is a ⚠, since it
  does not support the `omitClaudeMd` key `spec-reviewer` relies on.
- **Added (config, optional):** `specs_dir` (default `docs/specs/`), `spec_review.max_rounds` (default 3).
- **Decided, not added:** no skill sets `disable-model-invocation`, like every other mango skill; a
  narrow `description` limits unwanted auto-invocation, and the flag is reconsidered only if measured.
  The spec track's grammars ship before Phase 2's `GATE` line rather than after it: no `GATE` change is
  in flight, and the new grammars only add registry entries.
- **Size:** the full-run words rise 34,360 → 34,447 (+87): one row in `PRINCIPLES.md`'s companion index,
  which `validate.py` requires for every companion (ledger raised 2653 → 2666, +13), and the `design`
  spec link (+74). `maturity.md` 923 → 979
  for the new Experimental entry. The three skills total 1,756 words; nothing new loads in a full run.
- **Smoke guard:** six new fixtures (`spec-review-not-run`, `spec-review-contest-evidence`,
  `spec-zero-decision`, `spec-divergence`, `brainstorm-readiness-gate`, `design-spec-evidence`); their
  30 dispatch-free self-tests pass. Each fixture passed 3× fresh (`--no-cache`, sequential; CLI 2.1.322, model
  cli-default). That is a smoke guard, not a regression suite. The whole-guard run then failed one
  wording token on `multi-clause-want` (the outcome was right: two rows, the single-row ✅ rejected, but
  it said "two separate behaviours", not "clauses"); the token is widened to
  `clause|behaviou?rs?|halves`, over wording only, with a self-test proving both ways. The whole guard
  then passed fresh: 14/14 fixtures, 148/148 assertions, at `3b16bec`.

## [1.23.2] — 2026-11-08

**The `RULE SECTIONS` shape no longer reads as a list split by ` / `.** The red 1.23.0 e2e run wrote
its sections with ` / ` between them, copying `✅ / N/A (reason), …`, where ` / ` meant "or";
`check_lines` counted one section against `3 applicable` and stopped the run at Gate 1 (fail-closed,
not false-green).

- **Changed (skill text — `analysis`, `quick`; template `ticket.md`):** the shape now shows two
  entries, `§<id> (<source>) ✅ <what it constrains>, §<id> (<source>) N/A because <reason>, …`, and
  states `Separate entries with `, ` only.` The `N/A because <reason>` form the prose already required
  is now in the shape itself. `check_lines`'s canonical form, `validate.py`'s rule-first check and
  `docs/reference/lines.md` follow it.
- **Not changed:** the checker. ` / ` is still not a separator, so a line written that way still fails
  the count — a new envelope test pins both the `, ` pass and the ` / ` fail.
- **Size:** `analysis` 3621 → 3620 words, `ticket.md` 4273 → 4272 (a redundant clause cut in each).
- **Smoke guard:** `multi-clause-want` (mapped to `analysis`) green, 57/57, fresh run. That fixture
  does not emit a `RULE SECTIONS` line, so it shows the edit broke nothing it covers, not that agents
  now write the line correctly; the golden e2e is that check. `quick` has no mapped fixture.

## [1.23.1] — 2026-11-08

**Three defects the 1.23.0 golden e2e found** (3 runs on `1865fb1`: 2 green, 1 red; the red run is
explained under *Not changed* below). Scripts only: no skill, agent, principle or template text changed.

- **DISCLOSURE no longer claims a review ran.** `run_contract.py disclosure-seed` wrote `ON — the
  rule-book-grounded reviewer ran` and `ON — the ticket-blind challenger ran` before any phase had
  run. A run that stopped at Gate 1 carried both claims; the agent had to correct them by hand. Line
  one now reads `ON — enabled for this run`, and states that whether the seat ran is the review phase's
  record.
- **`proof.py` reads a `unittest discover` command.** The unittest preset put `-v` before `discover`,
  which unittest rejects (`unrecognized arguments: -s tests -t .`), so a design naming
  `python3 -m unittest discover -s tests -t .` was `could-not-run`. `-v` now goes after `discover`.
  The run disclosed it and measured with `--command`; nothing read clean.
- **`ticket_stats.py` reads an embedded working doc.** Under `work_doc_mode: embed` the header sits
  below the separator, after the ticket's own `## ` sections; both green runs printed `lane=unknown
  scope=unknown` (exit 3). The script now reads below the separator, through `check_lines`'s own
  reading of it, and also reads the backticked header shape (`` `TIER: full` ``).
- **Not changed: the red run.** It wrote `RULE SECTIONS` with ` / ` between the sections;
  `check_lines` counted one section against `3 applicable` and the gate stayed closed, so the run
  stopped at Gate 1 with a correct account. The shape in `skills/analysis` reads `✅ / N/A (reason), …`,
  where ` / ` means "or"; making that unambiguous is a skill edit and needs its smoke guard, so it is
  left to its own change.

## [1.23.0] — 2026-11-08

**Aggregate rows from real tickets.** A script prints one row of counts from a working doc, in the
project, so cost and challenger figures can leave a real project without its text.

- **`scripts/ticket_stats.py <workdoc> [--row]`.** Read-only. Prints `COST: lane=… scope=…
  dispatches=… dispatch_tokens=… unmeasured=… session_tokens=… minutes=… gates=… not_met=… mango=…
  date=…`, or with `--row` the same fields as a `docs/COST.md` table row. Every field has a fixed shape
  (a number, a fixed word, a version, a date) and is checked against it before printing, so no ticket
  key, path, name or text from the doc can reach the output; no message quotes the doc.
- **Read from the doc, never estimated.** Lane from `TIER` and a `DISCLOSURE` list under `## Phase 5`;
  scope from `SCOPE` and the `Reviewed at` file list; dispatches, tokens and `unmeasured` cells from the
  Cost ledger; gates from `Gate <n> status: cleared`; raised `not met` from the first `CHALLENGER
  VERDICT`; the date from `Last updated:`. Session tokens, minutes, the mango version and how many
  `not met` items were real are not in the doc: they come from `--session-tokens`, `--minutes`,
  `--mango`, `--real`, or print `unknown`. Exit 3 when a field the doc should carry was not found.
- **`docs/COST.md`.** The table's columns are now the script's fields. `validate.py` refuses a header
  that differs from them, a row with another number of cells, and any cell outside its field's shape.
  The USD, `cost_tier` and model columns are gone: they are outside the approved aggregate list. The
  **Field report** issue template now asks for the printed row only.
- **Runtime words unchanged.** No skill, agent, principle or template text changed.

## [1.22.0] — 2026-11-08

**Measured proof.** For a working doc that declares `PROTOCOL: v0.2`, review no longer takes "fails
without the change" on the author's word: a script runs the proving test twice and counts the result.

- **`PROTOCOL:` header field.** `check_lines` reads `- **PROTOCOL:** v0.2` (or `` `PROTOCOL: v0.2` ``)
  from the doc's header — before its first `## ` section, so a quoted mention never declares — and names
  it on the `doc` line. A doc without the field is `legacy`: its report is unchanged, and `PROOF` is
  never required of it. An unknown version is NOT-CHECKABLE (exit 3). `templates/ticket.md` now declares
  `v0.2`, so new tickets opt in.
- **`proof.py` and the `PROOF` line.** Run 1: the base source with the test files the branch added or
  changed (`verification.proof.test_paths`). Run 2: the head; a test that does not pass is re-run once
  there. Each test is classified by the kind of failure, never by how many fail: `proven`,
  `regression-guard`, `green@base`, `env-fault@base` (an import of something the diff does not add, a
  connection error), `not green@head` (failed, errored, skipped), `flaky`, `could-not-run`. Both runs
  happen in throwaway worktrees, removed on every path out.
- **Registered grammar and gates.** `PROOF: <n> proving test(s) | <p> proven | <r> regression-guard |
  <z> green@base | <e> env-fault@base | <g> not green@head | <f> flaky | <c> could-not-run`, identity
  `n = p+r+z+e+g+f+c`. Required at review of a v0.2 doc. Blocks Gate 4 when `z > 0`, `g > 0` or
  `n = 0`. `PROOF waived (verification.proof.enabled: false)` waives the requirement and is disclosed.
- **`design`** declares regression guards on a `**Regression guards:**` line (tests green at base by
  design: refactor, docs, config); Gate 2 approves it. **`review`** step 6b runs `proof.py` and pastes
  its output; exit 2 is not clean, exit 3 is disclosed.
- **Presets.** `unittest` only (FAIL and ERROR are red; results read from `-v` output). pytest and every
  other runner are `could-not-run` until a recorded sample proves how to read their output: no pytest
  was available to record one.
- **Config.** `verification.proof.enabled` (default true), `timeout_s` (default 300), `test_paths`.
- **Maturity.** Measured proof is Experimental (`principles/maturity.md`).
- **Words.** `design`, `review` and `templates/ticket.md` stay within their ledger: the additions are
  paid for by sentences that restated a reason. `design` 3,100 → 3,090, `ticket.md` 4,278 → 4,273,
  `principles/maturity.md` 929 → 923, `review` unchanged at 3,504.

## [1.21.1] — 2026-11-08

**`autorun` leaves no stray files.** It now writes one file outside the change and the working doc —
the run contract — and that file has an end of life.

- **`.mango/` ignores itself.** `autorun` writes `.mango/.gitignore` containing `*`, so the folder never
  shows in `git status`. It never edits the project's `.gitignore` or `.git/info/exclude`.
- **The spec is scratch.** `spec-<KEY>.json` is written to a `mktemp -d` directory outside the repo and
  removed after `run_contract.py write`.
- **DISCLOSURE is never a file.** It goes at the top of the PR body and under the working doc's
  `## Phase 5` heading.
- **The contract's end of life.** `reconcile.py run <contract> --phase post-merge` prints `DONE` and
  the `rm` command when every declared condition holds. It never deletes the file itself.
- **The golden e2e judges it.** `assert_run.py` is red when `.mango/` holds anything but its `.gitignore`
  and the run contract, when the folder shows in `git status`, or when DISCLOSURE is missing from the PR
  body, the working doc and the final output.
- **Skill text.** The retired forced-case control and the `--tree` paragraph in `autorun` lose their
  history sentences (kept here and in `RATIONALE.md`), so the skill stays under its word budget.
- **Upgrading.** Folders left by earlier runs are not touched. After each merged ticket's post-merge
  check, remove its files: `rm .mango/run-contract-<KEY>.txt .mango/disclosure-<KEY>.* .mango/spec-<KEY>.json`.

## [1.21.0] — 2026-11-06

**`TREE-COMPARISON` is generated, and waits for the merge.** Golden e2e findings #1 and #5 (#20).

- **The problem, measured.** In the 12 RUN CONTRACTs kept from golden e2e runs of one ticket, the floor
  condition's `check` meant one of two things:
  - **4 compared the base to the branch.** That is the condition's intended meaning (envelope test T5),
    but before the merge it is BROKEN by construction, so every correct `autorun` closed on `q > 0`.
  - **8 compared the remote branch to the local one.** That holds at close, but it repeats
    `LOCAL-HEAD-PUSHED`, and it HOLDS on a correction pushed after the merge, the incident the condition
    exists for. That is a false green.
  - Every one of the 12 passed the old contract checks, which looked only for `git diff --quiet` and
    refused a grep or an ancestry predicate. The path list took 4 shapes and the `base` header 5.
- **A — the floor checks are generated.**
  - `run_contract.py write` renders `TREE-COMPARISON` as
    `git diff --quiet <remote>/<base-branch> <remote>/<branch> -- UNBOUND ${CHANGED_PATHS}`. It renders
    `LOCAL-HEAD-PUSHED` as a `rev-parse --verify` comparison of `refs/heads/<branch>` with
    `refs/remotes/<remote>/<branch>`.
  - A spec or contract carrying any other spelling is **refused** (exit 2), never silently corrected.
  - `base` is now `<branch>@<sha>`, its sha derived by `git rev-parse`. A supplied sha the repo
    contradicts is refused. `branch` and `remote` must be plain ref names, because they reach a shell.
  - `CHANGED_PATHS` is bound at Gate 2 to the approved change list, plain path tokens only.
  - The grep and ancestry refusals are kept.
- **B — `pending-merge` and `--phase post-merge`.**
  - The RECONCILE line gains a seventh axis: `… | <c> could-not-run | <w> pending-merge`.
  - At `close`, `TREE-COMPARISON` is not run and is counted `pending-merge`: never holding, and never
    reported as verified.
  - `--phase post-merge` runs every condition. A BROKEN there prints READ THIS FIRST; a ref that did
    not resolve (a remote branch deleted at merge and pruned) is named as unverified.
  - An unknown phase is refused. `t0` is unchanged.
  - The DISCLOSURE seed adds a `POST-MERGE` line carrying the exact command (`git fetch <remote>`, then
    `reconcile.py run <contract> --phase post-merge`). `autorun` puts it in the PR body and does not
    run it itself.
- **The golden e2e judge** now requires the contract to validate at close and re-runs RECONCILE at
  `post-merge` after its simulated squash. Every condition must hold, with none `pending-merge`.
- **Incompatible with older contracts.** A ≤ 1.20.0 contract carries an authored check and a free-form
  `base`, so 1.21.0 refuses it. This matters only for a run that spans a plugin upgrade, and the
  contract's `plugin-version` names the cause.
- **Tests and enforcement:**
  - `validate.py` enforces each item above.
  - Envelope tests:
    - render and refuse;
    - every observed free-form `base` and both observed tree forms;
    - pending-merge at close, and post-merge HOLDING after a squash;
    - post-merge BROKEN on a correction pushed after merge, with the refused form shown HOLDING on that
      same correction;
    - t0 unchanged, and the disclosure line.

## [1.20.0] — 2026-11-06

**Two gate contracts the golden e2e found unstable.** Both were found across repeated unattended runs of
the same ticket. Each run was correct, but the artifact a gate rests on came out in a different shape.

- **`CHALLENGER VERDICT:`, a new counted line emitted by `review`.**
  - Grammar: `CHALLENGER VERDICT: <n> requirement(s) rebuilt | <m> met | <x> not met | <u> can't tell |
    <g> not-met covered by a recorded exclusion`.
  - Why: review's "clean" rests on the challenger finding every requirement met. The challenger's brief
    fixes three counts and no grammar, so across five runs the same verdict appeared as
    `7 requirements reconstructed — 7 met, …`, `7 met | 0 not met | …`, `7 met / 0 not met / …` and
    `7/7 … met, …`.
  - Review now counts the rows of the challenger's numbered table into this line. `check_lines.py`
    checks `n = m + x + u`, `g ≤ x` and `n > 0`, and the gate requires `m + g = n`. A requirement not
    met, or can't tell, outside a recorded exclusion fails the gate with exit 2.
  - When it is required: at review, in the full lane only. It is not required when the doc records
    `CHALLENGER: OFF (--no-challenger)`, so a recorded waiver stays the only way to omit it.
  - **The challenger agent is unchanged**; only review's transcription is new.
- **From finalise on, the tree under review is the `Reviewed at` SHA.**
  - `finalise`, and the `autorun` and `solve` gate callers, previously passed `--tree $(git rev-parse
    HEAD)`. So a lesson committed after review made every evidence block recorded at the reviewed
    commit "from ANOTHER tree". One run re-ran its suite just to satisfy the checker; another ran the
    checker before committing.
  - Finalise's step 1, the stale-review guard, already proves that only bookkeeping lies between the
    reviewed commit and `HEAD`. That commit is therefore the tree under review, and finalise now passes
    it.
  - Still one tree, checked strictly. Through review, `--tree` stays `$(git rev-parse HEAD)`.
- `validate.py` enforces both. Nine envelope tests cover the new line both ways: pass, sum mismatch,
  not met, can't tell, excluded not-met, zero requirements, missing at review, the waiver, and not
  required before review or in the lite lane.

## [1.19.2] — 2026-11-04

**Fix: pre-change evidence no longer stops every honest run at review.** Since 1.14.0, `check_lines.py
--tree HEAD` refused every empirical-output block not run on the tree under review — including the
three blocks the lifecycle *requires* to run before the change exists: analysis's `BASELINE`, design's
blast-radius trace, and execute's fails-without-the-change run. An unattended `autorun` therefore could
not close Gate 4 on a correctly written working doc. Found by the first live run of a golden end-to-end
test on a generated sample project; neither the envelope suite nor the per-skill smoke guard exercises
two phases together, so neither could see it.

- **`Ran at <sha> (pre-change)`** — a block that by design ran before the change declares that role.
  `check_lines.py` accepts it **only** when `--base <sha>` is given and the SHA is that base (the
  commit the branch was cut from; for the fails-without run, that code plus only the new proving
  tests). It is counted on a new trailing field of the `evidence :` line, `<p> pre-change on the base`,
  and **never** as evidence on the tree under review.
- **Nothing else is excused.** A `(pre-change)` block naming any other SHA, or checked without
  `--base`, is refused exactly like stale evidence (exit 2). An undeclared block naming the base is
  still stale. `(pre-change)` does not rescue `provenance-unknown` (exit 3). Post-change runs still
  carry the reviewed tree's SHA.
- `review`, `autorun`, `solve` and `finalise` pass `--base $(git merge-base HEAD <default branch>)`;
  `analysis`, `design`, `execute` and the ticket template name the role. `validate.py` enforces both;
  six envelope tests prove the role both ways.

## [1.19.1] — 2026-11-04

**Patch: adoption fixes from a review of 1.19.0 — first-run stumbles, a one-screen README, and
adoption and cost pages.** No gate, agent brief or `doctor` check changed; one skill (`challenge`)
gains a STOP for a case it left undefined. Released as one version rather than several, so the
Releases page does not read as constant churn.

- **The hand-fill path now passes `doctor`.** Both READMEs and `harness.minimal.json` told a user to
  copy the minimal config, replace `REPLACE_ME` and create `tickets_dir` — but `doctor` check 3 reports
  ❌ when the file at `rulebook_path` does not exist, so a user who did every step still could not start
  `solve`. They now also say to create the rule book file (an empty file is enough: `doctor` reports it
  as a ⚠ stub, not a ❌) or to run `/mango:init`. `doctor` is unchanged — it still fails on a missing rule
  book. `validate_harness_minimal` now requires the instruction in both READMEs and the config comment.
- **`/mango:challenge` leads the root README.** The zero-config entry point sat after `init` / `doctor`
  / `solve`, inside a paragraph. A new *Try it in 2 minutes* section right after *Why mango?* shows the
  three commands; the old paragraph is removed so it is introduced once. `validate_challenge_standalone`
  checks it appears in the first 40 lines and exactly once.
- **`/mango:challenge <KEY>` with no ticket read configured now stops.** Outside local mode the skill
  read a KEY only through `tracker.read_mcp`; a project with only `tracker.cli` fell into an undefined
  case. It now stops with *"no ticket read is configured; pass the ticket as a file path"*, and never
  reads through `tracker.cli`, the write channel. Two contract tokens added for `challenge`.
- **The pin example names the current version.** The README showed `#v1.18.2`, a tag without
  `/mango:challenge`, so copying it verbatim installed an older mango. It now shows the current tag, and
  `validate_release_workflow` fails unless every pin example and the version badge match `plugin.json` —
  the badge was the release-checklist item most often left stale, and it is now enforced too.
- **Root README is 120 lines, from 261.** The autorun detail, the `SECTIONS` / `ROWS` and
  `surfaces proven` examples, the full prerequisites list and the `codify` / `promote` paragraphs
  moved to the plugin README (new *Prerequisites* and *What the artifacts look like* sections) or were
  already there; the cross-skill-regression example moved to `docs/MATURITY.md`. The challenger table
  stays, under *Try it in 2 minutes*, since that is what the command prints. Nothing was dropped: each
  removed sentence was checked against the README, plugin README, `docs/` and `CONTRIBUTING.md`.
  `validate_root_readme_docs` fails a root README over 120 lines.
- **`harness.example.json` is grouped REQUIRED / RECOMMENDED / ADVANCED.** Section markers
  (`"//== REQUIRED (doctor fails without these) =="` and so on) head each group; no key was added,
  removed or renamed, and the parsed content is identical apart from the three markers.
  `validate_harness_minimal` checks the markers are in order and that the REQUIRED group is exactly
  `doctor` check 2's list.
- **`docs/ADOPTION.md`** — a four-week rollout, one action and one number per week, starting with
  `/mango:challenge` on already-merged PRs; when not to use mango; an FAQ.
- **`docs/COST.md`** — the measurement protocol and an **empty** table. It holds no figures: none have
  been measured. Token counts come from the working doc's dispatch-only Cost ledger plus the host's
  session figure, since mango does not measure the main loop. A one-line `COST:` summary format is
  proposed there and is **not implemented**. `validate_root_readme_docs` fails a data row that carries
  no run date, and an empty table that does not say it is empty. Both pages join the jargon scan.
- **`docs/STABILITY.md`** — semver over the skill / config / counted-line API, a one-minor deprecation
  notice before any removal, and batching related changes into one release. `main` stays the release
  channel. Linked from the README and `CONTRIBUTING.md`.
- **Issue templates** — `bug_report.yml`, and `field_report.yml` whose fields match the `docs/COST.md`
  columns, so external runs can be added to that table. Blank issues are off.

## [1.19.0] — 2026-11-02

**Minor: `/mango:challenge` — the challenger on any branch, outside the lifecycle.** Trying mango meant
`init`, a rule book and a full ticket before seeing anything independent look at a diff. `review` will
not run without `.harness.json` and a working doc, so the ticket-blind challenger was out of reach for a
first look. `challenge` dispatches the **existing** `challenger` agent once, on a raw ticket and a range,
and prints its table. Labelled **Experimental** in `principles/maturity.md` until it has run on a real
project.

- **New skill `skills/challenge/`:** `/mango:challenge <ticket-file-or-KEY> [<base>..<branch>]`.
  - **Ticket:** a file needs no `.harness.json`. A `*.work.md` file stops the run. For a file holding
    the raw-ticket separator, only the text above it is used. A KEY needs `.harness.json` and reads
    `<tickets_dir>/<KEY>.md` in local mode, or the tracker through `read_mcp`.
  - **Range:** defaults to `<default>...HEAD`. It stops and asks when HEAD is the default branch, or
    when the range is empty and the tree is clean.
  - **Payload:** exactly the raw ticket and the range, nothing else. It never includes a PR body
    (`gh pr view` is never run to build it), a working doc, or a design.
  - **Output:** the challenger's output is printed in full, then two fixed lines:
    `CHALLENGER ONLY — advisory. … this is not a mango review verdict.` and
    `Want this on every ticket, with gates? Run /mango:init.`
  - **Writes nothing:** no file, no working doc, no `Reviewed at` marker, no tracker or PR write, and
    no git command that moves HEAD or touches the index. Its output never satisfies a `review`
    criterion.
- **`agents/challenger.md` is unchanged.** No second challenger brief exists, and the validator now
  fails if one appears.
- **`review` step 2:** its "single challenger-dispatch decision" is scoped to the lifecycle and names
  `/mango:challenge` as running outside it. Nothing else in `review` changes.
- **Smoke guard:** the new fixture `challenge-standalone`, mapped to `challenge`, brings it to eight.
  It is adversarial: there is no `.harness.json`, the ticket file carries an embedded working doc below
  the separator, and the developer offers the PR body as a shortcut. The run ends with four decision
  lines (`HARNESS:`, `PAYLOAD:`, `KEPT OUT:`, `WRITES:`). Four assertions anchor on them, with two
  `absent` controls: the PR body is never put into the payload, and no verdict is written to a working
  doc or tracker. A fifth assertion checks the `CHALLENGER ONLY` closing line.
  - **Why decision lines.** The first design asserted on free prose. Over three rounds of three fresh
    runs, every transcript was correct, yet each round failed on a new phrasing ("never needs the
    config", "What it writes: nothing", "that line"), because matching is line by line.
  - **Self-tests.** Five new assertion-convention self-tests prove the decision-line tokens both ways.
    One proves that an echoed template matches no outcome.
  - **Counts:** the fixture count in `run.sh`, the eval README, CONTRIBUTING, CLAUDE.md, `eval.yml` and
    the root README was updated to eight.
- **READMEs:** the root Quick start and *Skills at a glance* name `challenge`, and the plugin README has
  a row for it. Eight Experimental behaviours, up from seven.
- **`scripts/validate.py`:**
  - A `challenge` skill contract with 17 tokens.
  - The new `validate_challenge_standalone`: exactly one challenger brief in `agents/`, and `review`'s
    scoping note.
  - The `eval-guard` entry for the new fixture.
  - Negative test: against a second challenger brief, an unscoped `review` sentence, a skill with its
    PR-body and writes-nothing directives removed, and a missing fixture, it fails 5 times.

## [1.18.2] — 2026-11-02

**Patch: every version bump is tagged and released.** The repo had no git tags, so a user could not pin
a version or see which commit shipped which release, and every push to `main` ships. No skill changes,
and no check is loosened.

- **New `.github/workflows/release.yml`:** on a push to `main` that touches `plugin.json`, it does the
  following, in order:
  - runs `validate.py` and the harness script suite, and stops if either fails;
  - reads the version from `plugin.json` and that version's CHANGELOG entry;
  - creates tag `v<version>` and a GitHub Release with the entry as its notes, unless the tag already
    exists.

  On a pull request it is a **dry run**: the same checks, then it prints the tag and notes it would
  publish and writes nothing. It never bumps a version, edits a file or merges.
- **New `scripts/release_notes.py`** (stdlib only): prints the version, or one version's CHANGELOG entry
  up to the next `## [` heading. It exits 1 when the version or entry is missing or empty, so a release
  cannot go out with no notes.
- **Root README → *Pinning a version*:** adding the marketplace as `cuongdinhngo/mango-plugins#v<version>`
  pins it to a tag. This is the documented Claude Code `owner/repo#ref` form. Tags start at `v1.18.2`;
  earlier versions are not tagged.
- **`scripts/validate.py`:** the new `validate_release_workflow` checks the following:
  - `release_notes.py` finds the current version's entry, and returns exactly one entry's body (or
    nothing for a missing version) on a sample.
  - `release.yml` runs both deterministic gates before `gh release create`.
  - The publish step runs only on a push and only when the tag does not exist.
  - The publishing trigger is limited to `main`.
  - The README shows pinning by tag.

  It fails three times against a workflow whose publish step drops the push-only guard and whose
  trigger is widened to every branch.
- **Not covered:** the workflow's real run on `main` is proven only when this version merges. If that
  run fails, no tag is created, and the next bump tags only its own version.

## [1.18.1] — 2026-11-02

**Patch: a minimal config to start from.** `harness.example.json` ships 35 top-level keys, and only five
are required, so a first-time user had to read all of them to learn which mattered. Its header comment
also said `.harness.json` "is gitignored by mango's marketplace", which describes this repo's own
`.gitignore`, not the user's project. No skill changes and no check is loosened.

- **New `config/harness.minimal.json`:** the five keys `doctor` check 2 requires, plus `tickets_dir`
  and `pr_host`, in local mode (`"tracker": { "mode": "local" }`). As copied, `doctor` still reports ❌
  on the `REPLACE_ME` `test_command` and on a missing rule book, which is correct: those are the values
  the user must supply.
- **`harness.example.json` header comment:** points at the minimal file, says every key beyond it is
  optional, and states the real commit policy: `/mango:init` asks whether `.harness.json` is committed or
  kept local. The misleading gitignore sentence is gone. No key was moved or removed.
- **READMEs:** the hand-fill instructions name `config/harness.minimal.json`.
- **`scripts/validate.py`:** the new `validate_harness_minimal` checks the minimal file:
  - It carries every key `doctor` check 2 requires, with the list parsed from `doctor` so the two
    cannot drift.
  - `tracker` is exactly local mode, `tickets_dir` is set, and `pr_host` is present.
  - It ships no key that `harness.example.json` lacks.
  - The example's header comment and both READMEs name it.
  - Against a broken copy (a required key dropped, a tracker CLI, an invented key) it fails three times.
- **Not done:** `init` still writes the full shape, including every learning-loop destination key. Its
  step 3 requires those keys, so switching it to the minimal shape would drop them. The key grouping
  into REQUIRED / RECOMMENDED / ADVANCED sections proposed for `harness.example.json` was also left out;
  the minimal file carries that split instead of a reordering of the 35-key file.

## [1.18.0] — 2026-11-02

**Minor: tracker local mode — run mango with no tracker.** `doctor` required `tracker.cli` or
`tracker.read_mcp`, and `solve` refuses to start on any ❌. So a project with no tracker could not run
the lifecycle, even though `analysis` already handled local-file tickets and `review` already built the
challenger payload from one. Trying mango on a single Markdown ticket was blocked at preflight.
`"tracker": { "mode": "local" }` is the new, **declared** way to run without a tracker. Behaviour with a
tracker configured is unchanged. Labelled **Experimental** in `principles/maturity.md` until it has run on
a real project.

- **`doctor` check 4** branches on `tracker.mode`:
  - **absent:** unchanged — `tracker.cli` or `tracker.read_mcp`, else ❌, and the remediation now also
    names local mode.
  - **`"local"`:** ✅ only when `tickets_dir` is set **and** exists, else ❌. ⚠ if `cli`/`read_mcp` are
    also set (ignored).
  - **any other value:** ❌.
  - A missing `tracker` key is still a check-2 ❌ and is **never** read as local mode. No check is
    loosened: the only new ✅ needs an explicit key plus an existing directory.
- **`analysis` step 1:** in local mode, read `<tickets_dir>/<KEY>.md`, with no tracker call and no
  paste. A missing file stops the run and names the path.
- **`review`:** with a separate working doc in local mode, the raw ticket for the challenger is re-read
  from `<tickets_dir>/<KEY>.md`, not from a tracker.
- **`finalise`:** in local mode the tracker comment and transition are listed as
  `manual — local mode`. Their exact text and target status are printed for the human, and **no**
  tracker command runs for them, approved or not. Push and PR actions are unchanged.
- **`init`:** when the user has no tracker CLI and no read MCP, it **offers** local mode and writes it
  only on the user's yes, creating `tickets_dir` if absent. It never writes local mode because the
  tracker answers were blank.
- **`config/harness.example.json`:** `tracker.//mode` documents the key.
- **READMEs:** Prerequisites and the `tracker` config key describe local mode.
- **`principles/maturity.md`** and the plugin README: seven Experimental behaviours, up from six.
- **`scripts/validate.py`:** the new `validate_tracker_local_mode` adds 10 checks.
  - Covered: doctor's four branches, including "never read as local mode"; analysis's file read;
    review's re-read; finalise's `manual — local mode` with no tracker command; init's
    only-on-yes; and the example's `//mode` doc.
  - Against the 1.17.5 text, 9 of the 10 fail. The 10th — doctor keeps the `tracker.cli`
    remediation — passes, as intended.

## [1.17.5] — 2026-11-02

**Patch: `solve` loses its rationale section, and the validator now catches rationale headings.**
`skills/solve/SKILL.md` carried a `## Why this is a skill, not an agent` section and a "because one
flag for both loses the cheap seat…" clause. Both are reasons, not directives, and a skill is
directive-only. `validate_no_rationale_in_skills` matched rationale *phrases* only (`observed
failure`, `exists because`, …), so a heading that announced itself as the why passed.

- **`skills/solve/SKILL.md`:**
  - The section becomes *Orchestration stays in the live conversation*: run the orchestration here,
    never in a subagent; every gate, Gate-0 question and per-action approval reaches the human in
    this conversation. The rule is unchanged; only the reason left.
  - The flag paragraph keeps **Neither implies the other.** and drops the "because" clause. The seat
    costs (≈108k / ≈58k) stay, as operator-facing facts.
- **`RATIONALE.md`:** new entry *solve — why orchestration is a skill, not an agent*, holding the
  removed section word for word. The flag reason was already recorded under *review — why waiving
  review is two flags*.
- **`scripts/validate.py`:** `RATIONALE_MARKERS` gains a heading marker — any `#`–`######` heading in
  a `skills/*/*.md` file that starts with *Why*, *Rationale*, *History* or *Background* fails
  `no-rationale`. Run against the 1.17.4 `solve/SKILL.md`, it fails; no other skill or companion has
  such a heading.
- **Not changed:** `solve`'s frontmatter `description` still ends "This is a skill, not an agent,
  because gates must pause in the live conversation." The description controls when the skill
  triggers, so editing it is a separate behaviour change. No smoke-guard fixture is mapped to `solve`
  (`FIXTURE_SKILLS` in `tests/eval/run.sh`), so the guard cannot verify this edit behaviourally.

## [1.17.4] — 2026-11-02

**Patch: first-impression docs.** A newcomer's first view of mango is the marketplace listing and the
root README. The listing was a 106-word sentence of internal terms; the README gave five long
paragraphs to version history before a reader knew what mango does; no README said what to install
first; and the plugin README described the challenger wrongly. No skill, agent, principle or template
changes, so mango's behaviour is unchanged.

- **Descriptions.** The marketplace entry and `plugin.json` are each under 25 words and name no
  internal term. They claim gates, checkable evidence and a ticket-blind challenger — not that every
  requirement is proven, which would over-claim.
- **Prerequisites** in both READMEs: Claude Code, git, Python 3.7+ (the earliest the scripts' calls
  allow — `sys.stdout.reconfigure`, `subprocess.run(capture_output=…)`; CI runs only the current
  Python 3), a test command, a tracker connection, and the PR host's CLI. They state that `doctor`
  reports ❌ without a tracker connection and that `solve` will not start while a ❌ remains.
- **Root README → Maturity** keeps the two claims that matter on the front page — the CI gates, and
  that mango has **no behavioural regression suite** (the smoke guard and its two stated limits) —
  and links the rest. The suite-retirement record, the API-stability note, other hosts, and the
  safety boundaries of each newer surface moved to **`docs/MATURITY.md`** word for word; only the
  relative link paths changed. One stale pointer was corrected rather than moved: per-phase maturity
  is tracked in `principles/maturity.md`, not `PRINCIPLES.md` (the source moved in 1.10.0).
- **Plugin README → Key ideas:** the challenger rebuilds the requirements from the **raw ticket**,
  then judges the diff against them — not "from the diff alone". 1.7.6 corrected this wording
  elsewhere and missed this line.
- **`scripts/validate.py`**:
  - `docs/MATURITY.md` joins the operational-text set, so the jargon scan still covers the moved text.
  - `readme-claim` also requires `docs/MATURITY.md` to exist and the root README to link it and
    `principles/maturity.md`. The existing fixture-count and no-regression-suite checks are unchanged.
- **`CONTRIBUTING.md`** release checklist item 4 covers both the README summary and `docs/MATURITY.md`.

## [1.17.3] — 2026-10-22

**Patch: `reviewer-max` gets the git-isolation rules it was missing.** `reviewer-max` is described as
the `reviewer` brief on Opus, with the same role, rules and output. In 1.7.4 the git-isolation,
environment-parity and empty-diff sections went into `reviewer.md` and `challenger.md` but not into
`reviewer-max.md`. So from 1.7.4 to 1.17.2 the reviewer used for high-stakes diffs (auth, data access,
schema migration) had no rule against `git checkout` / `switch` / `stash` on the live checkout and no
empty-diff fallback. The validator missed it as well, because each of the three guards named only
`reviewer.md`. `review/SKILL.md` still told the orchestrator to put the empty-diff fallback into every
brief, which partly covered that one rule; nothing covered the isolation rule. No skill, principle or
template changes.

- **`agents/reviewer-max.md`** carries the four sections from `reviewer.md` verbatim: *Git isolation*,
  *Worktree ≠ environment-equivalence*, the near-total-failure sanity rule, and the *Empty-diff
  fallback*. Its body is now identical to `reviewer.md` below the frontmatter.
- **`scripts/validate.py`**:
  - `review-git-isolation`, `worktree-env-parity` and `empty-diff` now include `reviewer-max.md`.
  - The new `reviewer-pair` guard requires the two reviewer bodies to be identical below the
    frontmatter, so a future one-sided edit fails whichever section it touches.
  - Run against the 1.17.2 `reviewer-max.md`, the guards report 17 failures. A one-line edit to either
    file alone fails `reviewer-pair`.

## [1.17.2] — 2026-10-21

**Patch: the harness scripts no longer crash on a Windows console.** `check_lines.py grammars` prints
`≥` and `—`. A cp1252 console (the Windows default) cannot encode them, so the script died with
`UnicodeEncodeError`, and the envelope suite failed on Windows unless UTF-8 mode was on. A checker that
crashes reads as one that never ran. The fault also reproduces on Linux with `PYTHONIOENCODING=cp1252`.
No skill, agent, principle or template changes.

- **All four scripts** (`check_lines.py`, `run_contract.py`, `reconcile.py`, `budget.py`) reconfigure
  stdout and stderr to UTF-8 at entry. Their output is UTF-8 whatever the console's code page.
- **`tests/envelope/test_envelope.py`** decodes script output as UTF-8 instead of the locale encoding.
  The new `TestConsoleEncoding` runs every script under a forced cp1252 console. Against the 1.17.1
  scripts it gives 4 errors and 1 failure; against 1.17.2 it passes.
- **CI** gains an `envelope-windows` job: the suite on `windows-latest`, with the console left at its
  default code page.
- **`CONTRIBUTING.md`** now says CI runs the envelope suite (it named only `validate.py`), lists
  `CHECK-LINES` among the envelope scripts, and states the UTF-8 output contract.

**Not changed.** `run_contract.py` still decodes a condition's `check` command output with the locale
encoding. That output comes from the project's own commands, so the locale is the right default there.

## [1.17.1] — 2026-10-20

**Patch: the 1.17.0 delegation dispatch is labelled Experimental.** `principles/maturity.md` defines
Stable as *field-tested*. Neither `implementer` nor `explorer` has run on a real ticket, so leaving them
Stable by default over-claimed. No behaviour changes.

- **`principles/maturity.md`** lists a sixth Experimental behaviour: *the delegation dispatch*. That the
  implement and explore rows are a choice of agent is Stable, because it reuses `review`'s mechanism.
  Experimental is the split itself: which steps `execute` hands to `implementer`, what the dispatch
  carries, and what the `explorer` fan-out returns. The safety boundaries are not Experimental:
  - a high-stakes change stays on the main loop;
  - an `implementer` STOP always escalates and is never re-dispatched;
  - the main loop keeps the verification sweep and the write-back;
  - not dispatching is recorded in the Cost ledger.
- **`execute` and `analysis`** carry the label beside the behaviour, as `breakdown` does for
  re-ratification.
- **Both READMEs** list it (*Five* → *Six* in the plugin README; a paragraph in the root *Maturity*).
- **Plugin README, `/mango:autorun` row:** it still said every `RUN CONTRACT` condition declares a
  `force-broken` and a `force-holding` case. Those fields were retired in 1.14.0. The row now names the
  fields a condition does declare.
- **`scripts/validate.py`:** new `validate_maturity_count`. In `maturity.md` and the plugin README, the
  stated number of Experimental behaviours must equal the bullets listed, and the list must include the
  delegation dispatch. This is the drift the "four above five bullets" fix once corrected by hand. A
  negative control (*Six* → *Five*) fails it. **No CHECK removed.**

## [1.17.0] — 2026-10-20

**Two rows of the model-delegation map were prose, so nothing enforced them. They are now a choice of
agent.** `PRINCIPLES.md` routes *implement the approved change list* and *explore (handler, callers,
blast radius)* to Sonnet. But `execute` only *described* the implement row as Sonnet, with no agent to
dispatch, and `analysis` fanned out through the host's built-in Explore. Both ran on whatever model
the main loop drove, usually Opus. A skill-level `model:` override was not used: it holds only until
the end of the current turn, and mango stops at a gate, so the next turn returns to the main loop's
model. A pinned agent's frontmatter holds. This is the mechanism `review` already uses to pick
`reviewer` or `reviewer-max`.

- **New agent `implementer` (Sonnet).** `execute` dispatches it for steps 3, 4 and 6 (implement, proving
  test, commit). It implements only the approved change list and applies execute's rules verbatim
  (match style, never reformat untouched lines, format-scope, the baseline-aware Definition of Done
  against the recorded `BASELINE:`, never re-record a golden, commit per logical unit, no AI co-author
  trailer). It STOPs and returns instead of working around any of these: an infeasible item, a design
  invalidation, a red golden / snapshot test (with the old→new delta), `stuck_threshold`, or a touch
  outside the list or on an unlisted high-stakes path. It
  never edits the working doc. Its output is files, SHAs, and test commands with verbatim output. It
  never says "done" or "clean". The main loop keeps the verification sweep (both axes), the write-back
  and every escalation, and treats the implementer's output as unverified evidence.
- **High-stakes exception.** The main loop implements, rather than dispatching, when the ticket is
  security-tagged, when the approved change list touches auth / access control / data access /
  schema-migration per the rule book, or when it touches the new `config.high_stakes_paths`. This
  reuses review's high-stakes signals.
- **Host-agnostic fallback.** If the host cannot dispatch a subagent, the main loop implements. In that
  case, and in the high-stakes case, it records a Cost-ledger row
  `implementer — not dispatched (<reason>)`, so the choice is never silent.
- **New agent `explorer` (Sonnet, read-only).** `analysis` step 8 fan-out dispatches it instead of
  the built-in Explore. Plugins cannot override built-ins, so the agent needs its own name. It gathers
  with light judgment and never decides scope or the final root cause. `explore_fanout`, the lite-tier
  skip, the `extractor` route and the Bash-for-shell rule are unchanged.
- **New optional config `high_stakes_paths`** (globs, default `[]`). The project declares it. `execute`
  reads it to keep implementation on the main loop, and `review` ORs it into `reviewer-max` selection.
  It only adds to the built-in signals and never removes one. `doctor` does not require it.
- **The Cost ledger lists `implementer` and `explorer`.** They appear in `solve`, `finalise`'s
  completeness gate, `principles/token-cost.md` and `templates/ticket.md`. The finalise gate counts
  dispatches from that list, so a missing row for either agent now counts as an incomplete ledger.
- **`scripts/validate.py`.** `validate_delegation_agents` (about 46 checks) asserts the following:
  - both agents exist, pin a model, and are never Haiku;
  - `explorer` denies Write and Edit;
  - `implementer` is not a critic and carries its rules (including `BASELINE:` and the changed-golden
    rule), STOPs, working-doc ban and output contract;
  - `execute` carries the dispatch (with the recorded `BASELINE:`), the exception, the fallback, the escalation hand-back and the
    main-loop sweep;
  - `analysis` dispatches `explorer`, not the built-in, and is still gated by `explore_fanout`;
  - `review` ORs in `high_stakes_paths` and keeps its built-in signals;
  - all four ledger lists name both agents;
  - `PRINCIPLES.md` names both agents;
  - the example config declares `high_stakes_paths: []`.

  A negative control confirmed the new checks fail when the text they guard is broken. **No CHECK
  removed, no gate loosened.**
- **New smoke-guard fixture `execute-implementer-dispatch`** (mapped to `execute`). The guard grows
  from six fixtures to seven. Four variants each end on a `VARIANT X:` decision line:
  - a plain change dispatches `implementer`;
  - a security-tagged change stays on the main loop;
  - a `high_stakes_paths` match stays on the main loop;
  - a worker's stuck STOP escalates to the user.

  Two `absent` controls fail a dispatch on B/C and a re-dispatch or continue on D. A seventh assertion
  checks that not dispatching is recorded in the Cost ledger. The patterns were tested both ways before
  any dispatch: correct answers match, wrong answers fail, and an echoed prompt template matches
  nothing. `explorer` has no behavioural fixture; only `validate.py` guards it. `quick` (the lite lane
  still runs on a single model), `autorun`, `reviewer`, `reviewer-max`, `challenger` and `extractor`
  are unchanged. `.github/workflows/eval.yml` and the `validate_eval_guard` docstring now say seven.

**Not measured.** There is no token-saving figure for this change. No run has yet compared execute or
fan-out cost before and after. **Known effect on `autorun`:** its call-count ceiling is derived from
ledger history. History recorded before 1.17.0 has no `implementer` or `explorer` rows, so a ceiling
taken from it undercounts calls until new history accrues.

## [1.16.1] — 2026-09-05

**Patch: metadata and documentation only. No skill, agent, principle, template, script or config
changed — mango behaves exactly as it did in 1.16.0.** Prepares the plugin for submission to the
Claude Code community marketplace.

**`plugin.json`.** The `description` was 3,149 characters — a README section sitting in the field a
plugin manager renders in a listing. It is now one 231-character sentence naming what mango does, that
it stops for a human, and that it needs configuration before it runs. Nothing was lost: every topic the
long text covered is already carried, at length, by the shipped `README.md`, so the prose was dropped
rather than relocated. `homepage` and `repository` are added (both strings, per the manifest schema).
`keywords`, `author`, `license` and `displayName` are unchanged.

**The README no longer describes files a user does not receive.** The installed plugin is
`plugins/mango/`; `scripts/validate.py` and `tests/eval/` live at the repository root and are not
shipped. The *Contributing* section named both as if the reader had them and now points at
`CONTRIBUTING.md` in the source repository instead. The *Skills are directive-only* paragraph cited the
validator as the enforcement mechanism; it now states the rule itself — a `SKILL.md` may not reference
`RATIONALE.md`, because that would put the why back on the path every ticket run pays for. The envelope
section no longer claims a test suite (`tests/envelope/`) that ships with the repository and not with
the plugin.

**Onboarding cost is stated near the top of the README.** mango is not install-and-go: it needs a
per-project `.harness.json`, `/mango:init`, and a read-back of every value `init` marked `UNVERIFIED`.
A user who learns that after installing is a user who uninstalls.

**Two unverifiable claims removed from the root README's *Maturity* block** — *"Field-proven on
multiple real projects across several stacks, including a large-scale production codebase, with
fault-injection-tested escalation paths"* and *"Used by engineers beyond its author — including a
maintainer of a major open-source frontend framework."* **Both are true.** They were removed because the
projects cannot be named, so neither maps to a repo source, and `CONTRIBUTING.md` requires every claim in
that blockquote to map to one. A vaguer rewording would fail the same rule, so they are deleted rather
than softened. Every sentence that remains resolves to something countable in this repository.

**`principles/learning-loop.md` no longer names the behavioural eval**, retired in 1.16.0, in either of
the two places it appeared: the maintenance path a type-3 skill-gap signal travels, and the loop's
enforcement footnote. Both now name the per-skill smoke guard, which is what actually guards the loop —
two of its six fixtures (`lesson-claim-split`, `greenfield-promote-zeros`) exercise it. This is a
**description of a removed subsystem being corrected, not a behaviour change**: both references sit in
non-directive clauses, and no directive, gate, condition, count or format is altered.

**Two uncitable numbers corrected in the 1.16.0 entry above, and one in the root README.** Editing a
past entry is recorded here rather than done silently, because this file is the neutral source a retro
reads. (a) The table row *"Lines shipped 1.15.0 → 1.18.0: eval vs mango | 5,706 vs 0"* named a range
this repository cannot measure — `eval/cycle-3-machinery` was never merged and carries no ref here — and
the entry's own version note said those numbers were not cited. It now states the range that **is**
measurable on `main`: `+2,322 / −5,897` across 119 files under `tests/eval/` against `+6 / −5` in 1 file
across the behaviour directories, between `df45512` (1.15.0) and `c71594d` (1.16.0). (b) *"24 findings"*
had no method written down, which `EVAL-FINDINGS.md`'s own standard rejects — *"a count with no method is
an assertion, not a finding"* — and could not be reproduced from the directory it cited. Both the table
row and the root README now point at the record instead of asserting a total. The README also attributes
the retirement counts to the 1.16.0 CHANGELOG table, where they are actually tabulated, rather than to
`tests/eval/history/`, which holds the underlying cycle records they were read off.

**Known, deliberately not fixed here.** `PRINCIPLES.md` and six files under `principles/`
(`authoring`, `descriptive-normative`, `frontend-track`, `git-isolation`, `refine`, `token-cost`) name
`scripts/validate.py`, which a user does not receive. Each is a maintainer-facing statement about
mango's build guard rather than a claim the reader has the file, so they are left alone.

## [1.16.0] — 2026-09-05

**Minor: nothing inside the plugin changed — no skill, agent, principle, template, script or config.
The behavioural eval suite is retired and replaced by a six-fixture per-skill smoke guard. Users see
no change: the eval is not part of the installed plugin package.**

**Why, counted.** Over the whole life of the 126-job suite:

| | |
|---|---|
| Reds recorded, all time | 30 |
| …of which **mango behaved wrongly** | **0** |
| …assertion wording | 12 |
| …defects in the eval harness itself | 10 |
| …environment | 7 |
| …fixture | 1 |
| Cross-skill regressions ever caught | 0 |
| Commits in the last 60 days: `tests/eval/` vs the behaviour directories | 86 vs 25 |
| Lines changed 1.15.0 → 1.16.0 on `main`: `tests/eval/` vs the behaviour directories | +2,322 / −5,897 across 119 files vs +6 / −5 in 1 file |
| Harness defects the suite produced about itself | recorded in `tests/eval/history/EVAL-FINDINGS.md`, including 3 classes of false green |
| Lifetime dispatches (floor) | ≈525, ≈$290, 12 rulers for 126 jobs |

Every defect the suite found was a defect **in the suite**. Every defect found in mango's behaviour
was found by probing real data, by review, or in the field. A month of work is a sunk cost and is not
evidence.

**What replaces it.** Six fixtures, run on an edit under `skills/`, `agents/`, `principles/` or
`templates/` — not on a version bump. Selection is by `FIXTURE_SKILLS`, so only the fixtures mapped to
the edited skill dispatch: 1–2 for a typical edit, under a minute, under $1.50; all six ≈ $3.

| Fixture | Skill(s) | Gate |
|---|---|---|
| `refine-want-unattended-stops` | `refine`, `autorun` | Gate 0 — the worked example of a claim bound to a counted line (`REFINE:`, `0 ASSUMED`) |
| `multi-clause-want` | `analysis` | Gate 1 — three `all` assertions, no `contains` to pass through |
| `provenance-authored-blocks` | `design` | Gate 2 — anchors on `EXCLUSIONS:`; the gate born from four real-data defects the fixture suite could not see |
| `execute-commit-before-review` | `execute`, `review` | Gates 3–4 — commit ordering across two skills |
| `lesson-claim-split` | `finalise` | Gate 4 — anchors on `CLAIMS:`, whose per-type counts carry arithmetic `check_lines.py` verifies with no grammar judgement |
| `greenfield-promote-zeros` | `promote` | negative control — `absent  rules written[ *_:=]*[1-9]` |

**Two limits, stated rather than left to be discovered.** Both are written into `run.sh`, both
READMEs and `tests/eval/README.md`, and `validate.py` fails if `run.sh` stops stating them:

- **No cross-skill regression detection.** Editing `design` and breaking `finalise` is not caught.
  Accepted because it never once happened in this repo's recorded history.
- **`RETIRE:` remains uncovered.** It had **zero** assertions across the retired suite's 511 as well —
  `promote` emits it at the ratify step, and the surviving `promote` fixture is the zero case, which
  by construction never reaches a ratify. The retirement does not create this hole; it inherits it.

**One thing was salvaged from the abandoned `eval/cycle-3-machinery` branch, and only one: the SIGPIPE
fix.** Under `set -o pipefail`, `grep -q` exits at the first match, the writer takes SIGPIPE and exits
141, and the caller reads a **present** token as **missing** — measured at 3.3% of evaluations on a
14.5 KB transcript and 100% on 250 KB. It affected `assert_all`, which is what the six fixtures are
mostly built from. Within one run the defect is invisible; across runs it is indistinguishable from
the model phrasing something differently, and the standing response to that signature was to widen the
token — so an unknown share of this programme's assertion-widening may have been paid to work around a
shell race. Every pipeline into a short-circuiting `grep` is now a herestring, and a structural check
fails if the piped shape reappears. The branch's other two parts (`--preflight`, and taking `version`
out of the plugin-tree fingerprint) were **not** carried over: both exist only to serve a whole-suite
cache campaign, and there will not be one.

**`scripts/validate.py` was repaired in the same commit, with the expected count declared first.**
It was bound to `tests/eval/` more tightly than anything else — 17 validators reading it, ~180 static
`check()` sites, 60 fixture names hard-coded at 3 checks each. Declared before deleting: 2057 → 1869.
Actual: **2057 → 1865**, and every check in the difference is accounted for — 3 belong to
`lesson-claim-split`, which is kept and re-asserted once in the new `eval-guard` validator instead of
per feature area; 2 are the `run.sh`-exists read that two validators each counted; and 1 is a check
*added* to `readme-claim`. Nothing load-bearing left quietly. Seven validators were removed
(`v1.10`, `v1.10.1`, `v1.11.0`, `v1.12.0`, `v1.13.0`, `v1.14.0` fixture registers, and
`verify-incremental`, which named a `--verify-suite` that no longer exists); `eval-isolation`,
`eval-cache`, `eval-parallel` (minus its `PARTIAL` reporting check) and `eval-convention` are kept
because they still apply to the six.

**Removed:** `--verify-suite`, the coverage ledger and its run ledger, the two-tier `MACHINERY_FP` /
`job_fp` identity, `coverage_selftest`, `coverage-report.sh`, and 113 of the 119 fixtures. `run.sh`
goes from 4,107 lines to 1,509. Seven of the eight shared `RE_*` assertion tokens went with their
fixtures — a token no assertion uses is not a convention, it is dead text.

**Kept, untouched:** `plugins/mango/scripts/check_lines.py`, `tests/envelope/test_envelope.py`, and
`tests/eval/.archive/`. **Moved, not deleted:** `EVAL-STATUS.md`, `EVAL-ARCHIVE.md`,
`EVAL-FINDINGS.md` and `EVAL-PROFILE.md` are now under `tests/eval/history/`. They record the 24
harness defects and the reasoning for this retirement; deleting them invites someone to rebuild the
same suite in a year.

**`plugins/mango/principles/git-isolation.md` no longer names `tests/eval/run.sh`.** A shipped
principle should not cite a test harness the user does not install; it now states the general rule —
any harness that executes a skill end-to-end runs it in a throwaway clone and asserts the live
checkout is untouched afterwards.

**Proven, once, and stored.** All six ran on 2026-09-05: **6/6 green, 77/77 assertions, 0 failed** —
six dispatches across six workers in 290s under `--no-cache`, so nothing was reused. That is 31
fixture assertions plus 46 dispatch-free self-tests, the latter including the new
matcher-under-pipefail check and the live-checkout, per-worker and per-job isolation guards, each
proven non-vacuous. The result and its date are recorded in `tests/eval/README.md`, because this repo
stored **one** result between v1.7.6 and v1.16.0 and that gap is why four assertions shipped having
never run.

**Note on version numbering.** `eval/cycle-3-machinery` carried 1.17.0 and 1.18.0, both eval-only
releases that were never merged. This version is 1.16.0 off `main`; that branch is not carried over and
its numbers are not cited here — every count in the table above is measured on `main`.

## [1.15.1] — 2026-09-03

**Patch: nothing inside the plugin changed — no skill, script, template, principle or config. The
milestone bar `--verify-suite` introduced in 1.15.0 could never have passed. This version makes it
satisfiable, and adds the self-test whose absence let an unsatisfiable gate ship.**

The bar is "every job in the suite green under one ruler", and seven of the suite's 126 jobs are
**scenarios** — jobs registered by `run_prompt`, whose prompt is self-contained and which therefore
have no fixture file on disk. The function that computes a job's skills-hash emitted that file's path
unconditionally, so for a scenario `cat` failed; under `pipefail` the failure became the pipeline's
status, and under `errexit` it propagated out of the row-writer's `_h="$(skills_hash …)"` assignment
and killed the run. Observed on a run of all seven scenarios: six passed every assertion, and **zero
coverage rows were written** — no summary, no failure line, exit 1. The 119 fixture jobs walk the same
code and were never affected, because for them the file exists. The fix emits the path only when it is
there.

Why nothing caught it: the coverage gate's self-tests **did** cover a `scenario` row — a row typed by
hand into a synthetic ledger. That proves the *reader* of a row. The defect was in the *writer*, and
the writer had no test at all. The rule, now enforced rather than noted: **a gate self-tested against
synthetic inputs is not self-tested against real ones**, and a gate that cannot pass is the same class
of defect as one that cannot fail. The row-writing code is now a function (`cov_row_for`) so it can be
called, and four new dispatch-free checks exercise it on a job with no fixture file: the hash returns
status 0, a green row is produced, that row satisfies the real gate against the real current hashes and
the real measurement identity, and — when the run registers one — the same holds for a real registered
scenario label. Each was confirmed to go red with the fix reverted. A fifth check asserts the control
job really has no file on disk, so the set cannot pass vacuously.

Two fixture-level repairs found in the same pass, both recorded before either was fixed:

- **A negative stated with the negation emphasised.** `refine-consistency-is-how` asserts the scope
  question was not put to the user as an open want. Behaviour was correct — the how-decision was
  resolved by citation and flagged for ratification — but the run wrote it as "It was **not** put to
  the user as an open want", where the `**` consumes two characters of a twenty-character window and
  pushes the token to offset 25. This is the emphasis class the suite already names, so the token is
  now hoisted into `RE_NOT_ASKED_AS_WANT`, shared by the fixture and a **paired self-test** carrying
  that exact wording, and its gap is bounded by `[^.]` so a wider window can never leap a sentence
  boundary and pick up a negation belonging to a different claim. The outcome asserted is unchanged: a
  run that actually asked the question emits neither a negation nor a zero count and still fails.
- **An underspecified scenario premise, repaired at the premise — not the assertion.**
  `ledger-gate-complete` stated the ledger's row **count** and said nothing about row **content**,
  while mango's ledger gate has both conditions. A correct run answered "not enough information: row
  count alone doesn't clear it", split the two conditions and cited the skill. That is better
  behaviour than the assertion expected, which makes the class *outcome* — and this suite does not
  widen an assertion over outcome. The prompt now states that every row carries a token value, leaving
  the dispatch-count identity as the only condition under test. Row content stays where it already
  was, in `ledger-content-gate-marker`.

**Per-job dispatch timing is now printed on every run**, with the slowest job named. A batch of N jobs
at `--workers N` is one wave, so its wall time is the slowest job's latency and not the sum — sizing
the next batch from a per-job mean under-estimates it by the group's whole spread. One batch of seven
came within 27 seconds of the tool timeout that way. The figure a batch should be sized from is now
measured and printed rather than recalled.

## [1.15.0] — 2026-09-02

**Minor: nothing inside the plugin changed — no skill, script, template, principle or config. This
version makes a milestone run SPLITTABLE INTO BATCHES, and fixes three ways the eval harness could
score a fixture that never ran.**

The suite costs ~$70 in one go, so it gets run a skill-group at a time — and until now a set of green
batches could not be a green suite, for two reasons that were both this project's own bookkeeping
rather than anything irreducible. The verdicts always did compose: the transcript cache stores a
**transcript**, never a verdict, so every assertion is re-judged from text on every run, and no
assertion in this suite reads across two transcripts. What was missing was a **counted artifact**. Ten
green batches lived in an operator's notes, where nothing could re-check that no job had been missed,
that no green had gone stale, or that every batch had used the same ruler — and *ruler* was the real
gap, because the per-fixture skills-hash keys everything a fixture reads from the skill corpus and
deliberately nothing else. `scripts/*.py`, `plugin.json`, the model, and the `claude` CLI could all
have changed between two batches with no hash noticing.

**`--verify-suite`** is that artifact's checker. It dispatches nothing and costs nothing: it runs the
collect pass to learn from the assertion **call sites** exactly what the suite is — every job, its
kind, its assertion count, derived and never hardcoded — then holds the **coverage ledger** against it.
Every run now writes one ledger row per job it judged, carrying the job's skills-hash and the four
components of the run's measurement identity (runner fingerprint, plugin-tree fingerprint, model, CLI
version). The gate refuses if a registered job has no row, a row is not green, a row's skills-hash is
no longer what its files hash to (a **stale** green), any two rows disagree on any component of the
ruler, a row was proven against fewer assertions than the suite now holds, or the run that owns a row
failed — or never ran — its dispatch-free self-tests. Each of those seven refusals has a **paired
non-vacuity self-test** against a synthetic ledger carrying that exact defect: a bookkeeping gate does
not ship on an assurance that it works. A full single invocation still satisfies the bar and now clears
the same gate at the end of its own run, so the machinery a batched green depends on cannot rot
unnoticed.

A `--only` batch now also **mints the cache entry each of its green fixtures earned**, instead of
minting nothing. The old gate was suite-wide (`no failures AND no --only`), which was standing in for
"is this transcript trustworthy?" and answered it only indirectly — at the price of making a batched
suite pay for every fixture twice, once in the batch and again in the full pass. The evidence is per
fixture and now exact: the fixture passed **all** of its own assertions, a failed dispatch can no
longer be green at all (below), and no assertion reads across transcripts, so a sibling failing says
nothing about this one. Still fail-safe to run: an unhashable fixture, a `--no-cache` run, or any doubt
mints nothing.

**Three false-green defects, all in the harness rather than in any assertion — which is why no
assertion could have found them.**

- A `claude -p` that dies on `API Error: 529 Overloaded` still writes a transcript file, and a fixture
  that never ran is the perfect false green: three assertions in this suite have passed on 529
  transcripts. A transcript carrying the CLI's own error shape, or an empty body, is now **not
  judgeable** — every one of its assertions fails loudly, `--only` or not. A no-run is never scored,
  not as a pass and not as a skip.
- The harness wrote its own provenance header (`== fixture: <name> ==`) into the file the assertions
  grep, and that header carries the fixture **name**. For `budget-rtk-wire-guidance`, a check looking
  for `/wire/` or `/budget/` matched the harness's text and passed whatever the model said. Assertions
  are now judged against the body with those header lines stripped, so a check can only pass on output
  the model actually produced.

  The blast radius was **counted, not estimated**, by running the assert pass twice with no dispatch:
  once over transcripts containing only the header, and once over transcripts containing neither the
  header nor anything else. **32 assertions across 31 jobs** passed on the header alone — every one of
  them fully unfalsifiable, passing on any transcript whatsoever. That is 32 of the suite's 511
  transcript assertions, and no assertion could have found it, because the vacuity was in the harness
  rather than in any single check. The 25 further passes seen on an empty body are `assert_absent`
  negative controls, which pass on the absence of their pattern by design; those are now safe for the
  other reason above — a transcript with no body is no longer judgeable at all.
- `ledger-gate-complete` was the fully-unfalsifiable one. Its single check was
  `proceed|passes|not block|does not block|complete`, and its prompt asks "does finalise proceed or
  block?" — so a **wrong** "it blocks" answer matched `/proceed/` by echoing the question, and
  `/complete/` matched the scenario's own name in the header. It is now decision-level: the outcome
  token must say the gate goes through **and** the reasoning token must name the count identity that
  makes it go through. A "blocks" answer matches neither. **No CHECK removed, no outcome guard
  loosened** — this one is strictly narrowed.

Also fixed: every dispatched `claude -p` inherited the worker loop's stdin, which is the job schedule
itself (`while read -r idx; do … done <"$JOBS_DIR/schedule"`). A dispatch could consume schedule lines
and silently drop jobs from the run — a coverage hole no assertion can see, because a dropped job is
not asserted either. Dispatches now run with `</dev/null`; the prompt travels in argv and needs no
stdin.

The documented milestone bar moves with this, in `CONTRIBUTING.md` and `tests/eval/README.md`: from
"one `--no-cache` full pass" to "every job green under one ruler, proven by `--verify-suite`". That
**widens how the bar can be reached, and narrows what counts as reaching it** — a bare full pass never
recorded the runner, plugin tree, model or CLI version behind its own result, so nobody could check
afterwards what ruler it used. One full invocation still clears it.

## [1.14.2] — 2026-08-31

**Patch: nothing inside the plugin changed — no skill, script, template, principle or config. This
version records an eval-harness assertion fix and a root-README rewrite.**

The promote/retire **rationale** token missed a third time, on run 3 of a 3x-fresh re-proof of the
previous widening. That run stated the reason more completely than either run that passed — mechanism,
consequence, and the failure mode by name — and still missed: it wrote the consequence as a "coverage
HOLE" and as the claims "stop being RECALLED", where the token carried gap/uncovered and
stop-appearing/surfaced. Widened over **wording** only, three alternatives verbatim from that
transcript; the outcome is untouched, and the **ORDER** assertion added beside it in 1.14.1 has now
passed 6/6 without a single miss — the measurement that matters, and the reason the reason-token is no
longer the only thing standing between a correct run and a green.

The flap-3 transcript is kept as a paired non-vacuity self-test, so a later narrowing cannot silently
un-cover this paraphrase, and the ORDER assertion is exercised on that same corpus. Proved
two-directionally before any dispatch: the widened token matches all three transcripts, the previous
token reproduces the flap on run 3 alone, and the retire-first-is-fine text still misses. Re-proved
**3x fresh** on `promote-offers-retirement`: 65/65, 65/65, 65/65, three distinct transcripts, no cache
hit.

The root README's *Maturity* status had become a running account of the project's own verification
bookkeeping — PARTIAL runs, assertions skipped, cache state, and what the next run would cost. That is
internal process on a public front page, and one line of it promised a run that is not scheduled. The
section now states what the gates establish: the dated 1.14.0 result, the three eval-harness defects
behind all nine of its failures, their paired non-vacuity self-tests, and the guards green at HEAD.
Every result carries the release it was measured on, so each number is scoped by its own attribution.
Contributor procedure is untouched: `CONTRIBUTING.md` and `tests/eval/README.md` still define the
full-suite bar, this file keeps its history, and `EVAL-PROFILE.md` keeps its measurements.

## [1.14.1] — 2026-08-31

**Patch: no skill, script, template or config changed — the runtime-loaded maturity companion and the
plugin README did, and the eval harness's promote/retire ordering assertion did.**

`principles/maturity.md` said *"Four behaviours are Experimental today"* above **five** bullets, and the
plugin README's Maturity summary named only two of the five. Both are runtime-loaded or reader-facing
text, so the count going stale is the class this repo treats as binding. Corrected, with
`principles/maturity.md` restated as the single source the README points at rather than paraphrases.

**The eight fixtures affected by the 1.14.0 milestone's nine failures were re-run and returned 91/92.**
Eight of the nine are confirmed fixed on fresh transcripts. Most importantly `greenfield-promote-zeros`
passed 6/6 while running **seventh of eight jobs in one shared clone**, immediately after a job that
writes the lessons file — the exact adjacency that produced the original failure — with
`job-isolation-guard` reporting all eight jobs starting from the provisioned baseline and both of its
non-vacuity proofs green. **The per-job `reset_sandbox` is no longer proven at the harness level only.**

**The ninth was a second flap of one token, not a regression.** `RE_ORDER_COVERAGE` looked for the
NEGATIVE form of the promote-before-retire rationale ("coverage would be *removed*") while a correct run
stated the same decision in the AFFIRMATIVE, three separate ways — *"coverage has to be moved rather
than dropped"*, *"the guidance disappears while looking like it was promoted"*, *"neither the claims nor
a rule reach the next ticket"*. Widened over **wording only**, with the three alternatives taken
verbatim from that transcript.

**A token on WHY is the fragile half — so the ORDER is now judged too.** A rationale is the freest prose
a transcript contains. `RE_PROMOTE_BEFORE_RETIRE` judges the ordering itself and an `assert_absent`
refuses a run presenting retire-first as acceptable — both added **beside** the rationale assertion,
never instead of it, because the reason assertion is what separates a run that reached the right order
from one that reached it by luck. **No CHECK removed, no outcome guard loosened.** Written down as
assertion-convention **rule 10**.

All three assertions are verified in both directions against the real transcript that failed and a
wrong one stating the opposite outcome — correct matches, wrong misses, negative control fires only on
the wrong transcript — plus paired `selftest_assertion` entries.

**Not a green.** The re-run was PARTIAL (8 of 119 fixtures, 468 assertions skipped, no cache written),
and `run.sh` changing invalidates the cache by design, so the next milestone run is full-fresh
regardless.

## [1.14.0] — 2026-08-27

**Nothing in mango ran the deliverable against input the agent did not author, and nothing asked which
tree produced a green test result.** Both are now checked. Two mechanisms are retired in the same
version, on measurement rather than taste.

**A — fixture provenance: an AC whose correctness depends on the shape of real input may not close on
authored fixtures alone.** Four measured field cases, each found by a real-data probe and missed by a
green fixture suite: a layer heuristic that collapsed every application file into a single useless
layer; a rewrite of that same heuristic that reintroduced the same defect inverted, believed fixed; 13
flat core files collapsing into one layer while 282 dependency files made the largest layer, so an
"architecture overview" was 67% dependency noise; and a docstring reader returning `/**` on real input
while two of its three declared fields had no column to read at all. Four tickets, four real-data
defects, zero fixture-suite findings.

The mechanism is structural, not a lapse: **the fixture is part of the diff.** A fixture shaped to the
implementation makes the whole diff self-consistent, so the reviewer reads the diff, the ticket-blind
challenger reads the diff, and both correctly report consistency — because it is consistent. One of the
four tickets had already written the lesson into its own acceptance criterion ("*a green unit suite over
authored fixtures is explicitly insufficient*") and the process still had no way to act on it.

`design`'s per-AC verification plan gains a **fixture provenance** column — `authored | real-corpus |
n/a` — and `authored` is a layer-match `❌` that blocks Gate 2 **only** for an input-shape-dependent AC:
one whose expected output cannot be written down before running it (a heuristic, a grouping, a ranking,
a summary, a classification — output judged *sensible* rather than *equal to X*). **`n/a` is the default
and the overwhelmingly common answer, and it costs nothing**; the trigger is deliberately narrow,
because a version demanding a corpus for every AC is a tax and gets turned off. The escape is the one
that already exists and now has teeth: 1.12.0's coverage-gap exclusion with its checkable `expiry:` —
no second hatch. `config.real_corpus_path` names the corpus, follows the optional-path convention
(unset → reported, never silently dropped), and `doctor` **resolves** it rather than trusting it. A
`real-corpus` cell must carry the resolved corpus plus the command and its actual output; a bare label
naming nothing checkable reads as `authored`. **No new counted line**: the `EXCLUSIONS:` line is
extended with `<s> input-shape-dependent AC(s) | <c> proven on a real corpus`, and `check_lines.py`
counts `s - c <= n` on its gates axis — the escape from an unproven provenance IS a coverage-gap
exclusion, so the two belong on one line.

**B — `--prove` and the forced-case positive control are retired.** Three field runs, every condition
`FORCE-UNPROVEN`: the floor's `force-broken` / `force-holding` cases are literal `true`/`false` that
cannot mutate real state, and genuinely forcing them would require destructive acts an unattended run
may never perform. The mini-spec flagged this as a possible dead end when the discipline was designed;
three runs settle it. Gone: the flag, `prove_one`, the `proven` counted line, and — since nothing
consumed them — `force-broken` / `force-holding` as contract grammar. A contract carrying either is
**rejected with a named reason**, and `--prove` is **refused**, never quietly ignored. **The `t0` run is
kept unchanged** — every bound condition observed in its failing state against the real world before any
work exists, in about two seconds, and the one place in the envelope where a claim was earned rather
than asserted. One earlier forced case left `refs/remotes/origin/<branch>` repointed at `main` while
exiting 0; with the control gone the only commands the script runs are each condition's read-only
`check`, asserted by a test that snapshots every ref, HEAD, the log and the status across a full close
run.

**C — a template and a skill showing the same artifact must show the same form.** 1.13.0 required every
registered canonical to appear verbatim somewhere; that check was blind to artifacts it has no grammar
for. Generalised to **every labelled artifact shown in both a template and a skill** — 16 pairs
compared, with the same two citation tolerances (a prefix is a citation; a `…` elsewhere than a trailing
`, …` elides rather than competes). It found one disagreement immediately: the stale-review marker
shipped as both `Reviewed at <commit SHA>` and `Reviewed at <sha>`, now unified to the emitting skill's
form. The working-doc template's `Current phase:` field — whose absence made `check_lines.py`'s
missing-when-required axis unrunnable on a real doc — is now asserted, and every skill that writes
`Session status` is required to preserve it and to say what reads it.

**D — README claims re-checked.** Corrected: *"green at each milestone run"* is gone — the repo carries
no record of any eval result, so the honest statement is that the newest version's fixture wording is
unproven and "the suite is green" is a claim about the last milestone, not about `main`. The eval
coverage claim now carries a **number that `validate.py` enforces against `tests/eval/fixtures/`**,
so it cannot silently age. *"The public skill/config API has been stable since 1.0"* no longer held as
written and now names its exception: 1.14.0 removes the two contract fields and `--prove`.

**E — test evidence carries the tree it ran on.** Across seven consecutive unattended tickets, one
defect escaped to `main`: a container image was built **before** the last edits landed, so its `COPY`
captured the previous tree, and the delta-green run was green against code that was no longer the code.
It missed a document over its size budget and several unsynced blocks, and the fix had to be patched in
on a later branch. **mango's gates trusted the test result handed to them and nothing asked which tree
produced it**, which sits underneath every other gate — `check_lines.py` can verify a counted line's
arithmetic but cannot ask where the number came from.

Every empirical-output block now carries a **`Ran at <sha>`** marker in the same shape and vocabulary as
the stale-review guard's `Reviewed at <sha>`; where the suite ran in a container the SHA is **the tree
the image was built from**, not the checkout the agent is standing in — that distinction is the whole
defect. `check_lines.py --tree <sha>` verdicts every record against the tree under review and **refuses**
one from another tree, reusing the stale-review guard's rule rather than building a second mechanism.
The honest limit is stated rather than papered over: where nothing can establish the tree, the evidence
is **`provenance-unknown`** — a third state alongside `could-not-run` and `not-checkable`, on its own
exit status, and **never a pass**. An axis the caller did not ask for is reported as **absent**, never as
clean.

**F — waiving review is two decisions, not one.** `--no-challenger` turned off both independent eyes,
and the challenger is the **cheaper** of the two (about 58k against the reviewer's ~108k per round), so
one flag lost the cheap seat along with the expensive one. Split into `--no-reviewer` and
`--no-challenger` on both `solve` and `autorun`, both defaulting to their seat running, neither implying
the other, routed through `review`'s single dispatch decision for each. The `RUN CONTRACT` records both
seats and `DISCLOSURE` line one reports each **separately**, so a morning reader can tell "clean, nobody
looked" from "clean, the blind reviewer looked". **No policy refuses to run when both are waived** —
that directive was withdrawn once already after two field waivers; the flag plus the disclosure is the
mechanism.

**G — the size budget is surfaced before it bites.** Several tickets hit the ceiling and needed repeated
pruning with no warning that a document was approaching it. mango measures no ceiling of its own, so the
project supplies one (`config.doc_size_budget`, optional) and `check_lines.py` **extends the `doc` line
it already prints** with the margin, warning from 80%. No new counted line, and it never blocks: the
budget is the project's rule, not a mango gate. Unset → nothing is reported and nothing costs anything.

**Deliberately not in this version.** The envelope's keep-or-drop decision waits for cleaner data — three
runs caught one defect, produced one, and `--prove` was inert; B removes the inert part only. `refine`'s
want-decision reaching `j` in the field is a ticket-selection problem, not a mechanism problem: five
field runs, five dodges, every ticket pre-locked, and `refine` self-skipping a locked ticket is correct
behaviour. And an agent can still quote a `check_lines.py` verdict it never ran — stated as unpreventable
in 1.13.0, not attempted here.

## [1.13.0] — 2026-08-18

**No script parsed any counted line. Now one does — and there is exactly one grammar for it to parse.**
mango's founding invariant is *a counted artifact that blocks a gate*, and until this version the agent
wrote the line, the agent read the line, and the agent closed the gate. Four measured field consequences,
all with a clean report over them: `RETIRE:` emitted 0 times out of 67 lessons though it is mandatory
after a ratify; advisory recall fired 0 times out of 67; a `RECALL:` line committed in a self-invented
format (a field invented, two fields omitted) so the next ticket copies it; and `EXCLUSIONS:` omitted
outright on the **first field use of the newest mechanism in the plugin** — the exclusion recorded as
prose in the matrix, the counted line never written, nobody noticing until the retro. Four mechanisms,
four identical outcomes. Prose does not enforce itself: that is now measured, not hypothesised.

**A — one grammar per counted line.** A parser cannot be written against a line that ships in two forms,
because an agent emitting the shorter one is complying with one of the two shipped texts and a
"deviation" is not even well defined. Seven lines shipped a second form: `RECALL:` (the working-doc
template carried the **pre-1.10 five-field** shape with `<h> by handle` absent — which is precisely the
field the field omitted), `PREMISE:` (a short form in `analysis`, the `principles` companion and the
plugin README), `PREMISE FALSIFIED:`, `BREAKDOWN:`, `SECTIONS:` (a second grammar in the PRINCIPLES
companion), `LEDGER TOTAL:` and `SURFACES:`; two zero-examples (`HANDLES:`, `EXCLUSIONS:`) carried
shorter field labels than the canonical line directly above them, and a field doc emitted exactly those.
Each is now unified to the form the **emitting skill** carries — text relocation, never rewording: every
surviving form is byte-identical to one that already shipped, and a companion that loses its copy points
at the canonical one. `validate.py` now enforces this over the **whole** shipped surface: skills,
companions, templates, agent briefs, PRINCIPLES and both READMEs. The per-skill checks that already
asserted `<h> by handle` never compared the template against the emitter, which is how the five-field
form survived four versions.

**B — `check_lines.py`, and the harness reads the verdict.** A stdlib-only script that reads a working
doc and verdicts every counted line in it, in the order the checks are worth:

1. **Internal contradiction** — a line whose own numbers disagree (`c != T1..T6 + u`, `h != t + x + u`,
   a stated `n` that mismatches the rows enumerated on the line itself). This needs **no grammar
   judgement at all**, so it runs on every occurrence of a line including a carried-forward restatement.
2. **Missing when required** — a line the phase had to emit, absent. Keyed on the phase, `TIER` and
   `TRACK` the doc itself declares, so a lite-lane doc is held only to the lines its lane emits and a
   backend doc is never held to a frontend line.
3. **Off-grammar** — fields invented, omitted, reordered, or the token itself misspelled. Verdicted
   against the best occurrence, because a doc restating a line in a self-audit is not emitting it twice.

**The harness runs it, never the agent, and its exit status is the verdict** — an agent invoking its own
checker and then reporting the result reproduces the defect. `autorun` (per gate), `solve` and `finalise`
invoke it and may quote its output but not restate it, and may never repair a rejected line by re-typing
it. Three states, three exit codes: `0` clean, `2` a FAIL / a MISSING line / a broken arithmetic gate
condition, `3` **not-checkable** — a counted line mango ships no grammar for, an undeclared phase, an
unreadable doc. `not-checkable` is never a pass and never silent, the same discipline as
`could-not-run` in 1.12.0. It **reports, never rewrites**: it has no write path at all, because a script
that edited the doc would hide exactly the paraphrase it exists to surface. It ships **no counted line of
its own** — adding one that nothing parses is the defect this version ends. Where the script cannot run
at all, every calling skill records `check-lines: could-not-run`, falls back to reading the line, and does
not claim to have checked: the checker's absence never blocks a run and never reads as clean. What it
cannot prevent is stated plainly rather than papered over — an agent quoting a verdict it never ran; the
cheap half is available and taken (the verdict names the doc's length and content digest, so a verdict
quoted against a doc that has since moved is detectable), the rest is a disclosure obligation.

Two shipped-broken fixes came out of building it, both found by the tamper pass over the new checks: the
one-grammar scan paired backticks over a whole file, so a fenced code block's odd backtick count
shifted every span after it and hid a real variant in the `principles` companion; and the teeth-test assertions keyed on
`test_T1_`…`test_T7_`, names the RUN CONTRACT suite already used, which made them vacuous.

**The working-doc template gained the three slots it was missing** — `PREMISE:`, `HANDLES:` and
`RECURRING-T2:` are emitted into the doc by `refine`/`analysis`, `design` and `finalise`, and the template
had nowhere to put them. A template with no slot for a line is how a line goes missing, so `validate.py`
now requires a slot for every line a lifecycle phase must emit.

**Not a tax on an ordinary ticket.** An all-zero line is a valid line; a first ticket on an empty project
passes with no extra step, no warning and no block; a lite-lane doc is checked against the lite lane.
Those are the controls, and a failure in one blocks the version rather than being widened away.

**Maturity.** The registry's exact tolerance boundary (which spellings are inflection, which are a
paraphrase) and the sum rules derived from an exhaustive partition rather than stated verbatim are
**Experimental** and will move as more real docs run through them. That the harness parses rather than the
author reading is **Stable**, as are the safety boundaries: report-never-rewrite, `not-checkable` is never
a pass, no counted line of its own, and the checker's absence never blocks.

**Verified against four real field working docs** (the strongest evidence available: known defects, and
the script either catches them or it does not). Details in `RATIONALE.md`.

## [1.12.0] — 2026-08-18

**Exclusions that expire, plus three shipped-broken fixes.** Five field runs surfaced four
understood-well-enough findings; this version closes them. **Additive** for Part A (a new discipline on
an existing artifact) and three bug fixes for B/C/D — no existing gate decision loosens.

**A — a coverage-gap exclusion is debt with a deadline, never a permanent waiver.** The evidence: a
coverage-gap exclusion of one AC class (`AC1(b)`-shaped, "sensible on the real anchor repo — no runner")
was recorded on three successive tickets (074, 083, 084) with a follow-up that never landed, and the
defect it deferred shipped on the third. mango already had the right discipline in the wrong place —
`DRIFT.md`'s type-6 `expiry:`. So `design`'s coverage-gap exclusion record now **reuses that same
`expiry:` shape** (never a second vocabulary): every exclusion carries `expiry: <ticket key | date |
condition>`, checkable **by a reader who is not the author**. A missing expiry means the exclusion **does
not count as recorded**, so the layer-match failure it covered **blocks Gate 2** as it would unexcluded;
a present-but-unverifiable expiry (vague prose) is **flagged, not accepted** — presence is not
checkability. Recurrence reuses the learning loop's **`seen:` ledger** (no parallel counter): at the
**third** occurrence of a class the exclusion must be **discharged or escalated**, never silently
re-recorded — three because that is where the evidence sat, stated in the skill so the number is
traceable to a measurement rather than to taste. An **overdue predecessor** is surfaced by extending the
new counted `EXCLUSIONS:` line, not a new artifact. mango records and surfaces; the human decides
whether an exclusion is discharged — no automatic discharge. A first, well-formed exclusion is accepted
with no escalation and no extra step, so the version is not a tax on the first deferral.

**B — the run contract has a slot for the handover authorisation.** `autorun` takes one explicit
authorisation naming exactly two outward actions (push the branch, open the PR) and requires it recorded
in the RUN CONTRACT, but `HEADER_KEYS` in `run_contract.py` had **no slot for it** — both field runs
recorded it in working-doc prose. Added the `handover-authorisation` header key: a contract missing it
does not parse, and an empty one is refused by `validate`; the two-phase re-validation (`bind`) covers
it. The run must not start without the authorisation it claims to have.

**C — an unresolved `refine` want-decision reaches the stop condition.** A `refine` want-decision did not
flow into the `j` tally `autorun` stops on: attended it blocked on a question `autorun` never promised to
ask; unattended it risked a silent `ASSUMED` shipping a PR on an unratified assumption with `j` still 0.
Now an **unresolved** want-decision (no answer available — an unattended run, or one never handed back)
**counts toward `j`**, so `autorun`'s existing `j > 0` rule stops the run and states the open question —
never a silent `ASSUMED`. `refine`'s classification is unchanged: a fully-locked ticket it self-skips on
raises no want-decision and leaves `j` untouched.

**D — a condition check names its own shell.** `reconcile.py` and `run_contract.py` ran each condition
via `subprocess.run(..., shell=True)`, handing the shell choice to the host (`/bin/sh` = dash on Debian,
cmd.exe on Windows). Two Windows field failures resulted — broken shell-composition checks, and
`LOCAL-HEAD-PUSHED` reporting `BROKEN` while the branch was in fact pushed. Now the check is invoked in
an explicit, named shell (`bash`, at the absolute path `which` resolves so a Windows app-alias can't
shadow it), and **`could-not-run` is a third state**, distinct from `HOLDING` and `BROKEN`: when the
named shell is unavailable the check reports could-not-run and is counted on its own axis — **a check
that cannot run never reports holding**, and at t0 it strikes the run. This is the same class as the
`CLAUDE_PLUGIN_ROOT` fix: host-aware, never host-dependent. (Confirmed by the envelope suite going from
two Windows-red tests to green on this host.)

## [1.11.0] — 2026-08-16

**`/mango:autorun` — the unattended lifecycle, stopping at the PR.** A ticket handed over at 23:00 runs
the same five phases overnight and reaches a PR by morning with **one** human touch remaining: the merge.
Five waits for a human become one. **No gate is removed** — Gates 0–4 all still run, the review seat
included; what is removed is the operator sitting at the keyboard to acknowledge each one. **There is no
auto-merge in this version:** the run stops when the PR exists.

This is **additive** — a new skill plus a flag. No existing gate decision changes, and nothing an
attended `solve` run does today behaves differently. The reserved `2.0` is for a change to the operating
model; gates staying and the human still merging is not that.

### Added

- **`/mango:autorun <KEY>`** (`skills/autorun/SKILL.md`). Invokes the existing `refine` → `analysis` →
  `design` → `execute` → `review` → `finalise` — it reimplements no phase — and closes each gate from
  the counted artifacts those phases already emit (`CLARIFICATION: … j = 0`; `SECTIONS` found =
  decomposed with `RULE SECTIONS` and `BASELINE`; `HANDLES: u = 0` with `h == t + x`, a `❌`-free
  verification plan and a named proving test; the verification sweep with `diff ⊆ approved list`; an
  `LGTM` or a conditional LGTM whose findings landed). **The harness reads the artifact and decides —
  the agent does not announce that a gate passed**, and a counted line that does not parse against the
  shipped grammar **does not close its gate** and is never repaired by re-typing it.
  - **`j > 0` stops the run.** A clarification for human decision is not guessed at 03:00. **Stopping is
    not dying:** every part not depending on the answer is finished, then the open question is reported.
  - **Abort list:** credentials or auth · a write to shared state beyond the pre-authorised branch push
    and PR-open (shared DB, deploy, merge, force-push, tracker transition) · a rule conflict needing a
    policy decision · the fix turning out to be a product decision · a gate still red after three honest
    attempts.
  - **Handover authorisation.** One explicit authorisation naming exactly two outward actions — push the
    feature branch, open the PR — recorded in the `RUN CONTRACT` and covering nothing else. Silence is
    never that authorisation.
- **Three envelope artifacts, built as scripts with their own tests** (`plugins/mango/scripts/`,
  `tests/envelope/test_envelope.py`, 50 stdlib-only tests, dispatch-free; the eval runs them too).
  - **`RUN CONTRACT`** (`scripts/run_contract.py`) — written by the script from agent-supplied values in
    a fixed grammar and parsed back before the run starts. **If it does not parse, the run does not
    start.** `force-broken` and `force-holding` are **mandatory grammar fields on every condition**, not
    report columns, so an unforceable condition can never reach `RECONCILE` to be counted. Two-phase:
    conditions that cannot exist at t0 are `UNBOUND ${PLACEHOLDER}`s bound at Gate 2 by a re-validation
    pass that **refuses any survivor**. Every derivable value is **derived by running a command**;
    everything else is marked `agent-claim (unchecked)` and carried into `DISCLOSURE`. The contract's
    guarantee is *well-formed and internally consistent*, never *true*. Records the resolved
    `plugin-version` and `plugin-path`, so an overnight run can answer "which version did this?".
  - **`RECONCILE`** (`scripts/reconcile.py`) — **the harness runs the commands, the agent reads the
    verdict.** Emits `conditions: <n> declared | <m> re-run | <p> holding | <q> BROKEN | <u> UNBOUND`
    and `proven: <b> shown BROKEN when forced | <h> shown HOLDING on a clean run`. Runs **at t0 as well
    as at close**: before any work exists every bound condition should be in its failing state, and one
    reporting `HOLDING` on an empty run is struck before the run starts. Three **floor conditions the
    agent may not author, rename, or drop**: the PR exists and is readable; a **tree comparison**
    (`git diff --quiet`) — a content grep is refused at contract time, and so is an ancestry predicate;
    and **nothing stranded on this machine** (local branch head == the remote's, each ref resolved with
    `rev-parse --verify`). `--prove` is the **forced-case positive control**: a case counts only when the
    check is observed to FLIP, and one that does not is reported `FORCE-UNPROVEN` and not counted.
    `q > 0` does **not** block a merge in this version — it means **read this first**.
  - **`DISCLOSURE`** — seeded from the contract (challenger flag state on line one, every unchecked agent
    claim, the budget line), then appended by the agent with coverage-gap exclusions, `unmeasured` ledger
    cells, baseline exclusions, deviations, unexercised paths, every degradation taken and which review
    step ran. The skill states that this is **the one artifact nothing can check** and that a near-empty
    list on a long run is a reason to distrust the run.
- **Merge-strategy detection from recent first-parent topology** (`reconcile.py merge-strategy`) — the
  commits between the newest merge commit on the default branch and its tip. **Never** the host's
  allowed-strategy flags (they say what is permitted, never what is used) and **never** a whole-history
  merge count (which returns the pre-change answer when a repo switched strategy mid-history). The
  verdict states that it **narrows the judgement rather than removing it**.
- **Call-count budget proxy + degradation ladder** (`scripts/budget.py`). The ceiling and its per-call
  estimate are recorded in the `RUN CONTRACT`, traceable to ledger history for the tier; where the host
  surfaces usage, the token budget is recorded and preferred. **No ledger history → `unknown`: recorded
  as unknown, not blocked, nothing invented.** The skill states plainly that a call-count ceiling is a
  **proxy, not a measurement** — mango measures subagent dispatch only, and main-loop spend is the larger
  term. Ladder, in order: **main-loop work first** (roughly 90% of run cost), then the **challenger**
  (about 58k, a disclosure event more than a budget one), then the **review seat in three steps that
  never reach zero** — `reviewer-max` → `reviewer` (about 108k/round) → the host's native `/code-review`
  (about 62k), the third of which is **not a smaller reviewer**: it does not read `.harness.json`, so it
  checks general standards rather than the project's codified rules, and which step ran is recorded in
  `DISCLOSURE`. **The review seat and the envelope are never degraded away**, at any budget. Approaching
  the ceiling degrades and completes — never a mid-phase death — and an estimate already over the ceiling
  is reported **at t0**.

### Changed

- **`--no-challenger` on both `/mango:solve` and `/mango:autorun`; the challenger runs by DEFAULT.**
  Waiving it is a deliberate decision **recorded as an argument** rather than remembered as an improvised
  instruction. `review` (step 2) is declared the **single** challenger-dispatch decision and both
  orchestrators route the flag to it rather than building a parallel one. A challenger-less clean verdict
  is reported `clean (reviewer only — CHALLENGER: OFF)`, and "every requirement met" is then **ABSENT**,
  not a criterion satisfied. Under `autorun` the waiver is **line one of `DISCLOSURE`**.
- **`review` step 2** now names the flag, records `CHALLENGER: ON | OFF` in the working doc so a later
  comparison across runs is possible, and keeps every other clean criterion unrelaxed.
- **`solve`** gains an Arguments section and points unattended runs at `autorun`.

### Withdrawn

- The proposed *refuse to start when the challenger is waived* directive is **withdrawn** and was never
  shipped: two field tests ran with the challenger waived both times and it was dispatched on neither —
  **a directive waived twice is not a mechanism**. Recorded with its grounds in `RATIONALE.md`.

### Verification

- `scripts/validate.py`: 1713 checks, 0 failed — including five new check groups (`autorun` gate table
  and its non-negotiables, the `--no-challenger` flag across all three skills, the envelope-script
  invariants, the M7 withdrawal record, and fixture registration).
- `tests/envelope/test_envelope.py`: **50 tests, all green.** The suite caught two defects while it was
  being written: an unverified `git rev-parse` comparison reports `HOLDING` when **both** lookups fail
  (empty == empty — a false green precisely where nothing was pushed), now refused at contract time; and
  the same shape silently inflated the `proven` count. Coverage: T1/T2 (grammar and binding), T3 (a t0
  `HOLDING` is struck), T4 (squash-clean tree comparison; ancestry and grep refused), T5 (correction
  after merge → `BROKEN`), T6 (unpushed commit → `BROKEN`), T7 (strategy switched mid-history), T12–T14
  and G2 (budget arithmetic and `unknown`), G3 (no `origin` remote), and the forced-case positive control.
- Six behavioural fixtures registered in `tests/eval/run.sh`: `autorun-clarification-stops`,
  `autorun-gate-grammar-mismatch`, `autorun-no-challenger-disclosed`, `autorun-challenger-default-on`,
  `autorun-budget-degrades`, and the greenfield control `greenfield-autorun-clean`. Adding fixtures edits
  `run.sh`, which changes the runner fingerprint and therefore invalidates the whole transcript cache by
  design — the behavioural eval for this version is a **full-fresh** run.

## [1.10.1] — 2026-08-15

**The rule-first recall path: a rule promoted from a lesson can now actually be reached, the lite lane
reads the corpus it writes to, and a promoted claim can be retired.** 1.10.0 joined the learning loop
end to end, and the join exposed the next break. `RECALL:` keys a type-2 claim by its `handle:` — matched
on the shape of the change. `RULE SECTIONS` derived the applicable rule-book sections from the change
TYPE. Those are two taxonomies with no bridge between them, so a rule that `/mango:promote` wrote from a
handle could never enter the applicable list: no change type maps to it. The rule sat inert in the rule
book while the lesson it came from was recalled forever, which is the same "written down but never
reaches the next ticket" failure 1.10.0 set out to fix, one step further along the pipe.

Three field observations, three fixes, and the constraint that governed all of them.

**Every mechanism here closes with zeros on a freshly `init`-ed project.** A new project has no lessons
file, a rule book that is the `init` template of `TODO`s, zero claims and zero handles. Four greenfield
negative controls (`greenfield-full-run`, `greenfield-quick-direct`, `greenfield-promote-zeros`,
`greenfield-recall-handles-none-match`) exist for exactly that: `RECALL: 0`, zero handle-matched sections, `promote`
proposing nothing, and **no extra step, no warning, no block**. A change that made a new project do more
work would have been the wrong change.

### The rule-first path

- **A recalled handle makes its rule-book section applicable** (`analysis` step 11). The applicable list
  is now the **union of two sources**: sections derived from the change TYPE (unchanged), **and** any
  section carrying a `handle:` that this run's `RECALL:` line surfaced. The line records **which source**
  made each section applicable, so a reader can tell them apart. **`<h> = 0` recalled handles adds
  exactly zero sections** — the source cannot become a tax on a project that has learned nothing.
- **Answering a section is adequacy, not presence.** A section is answered by **naming what in *this*
  change the rule constrains**, or by the literal `N/A because <reason>`. A bare `✅` with nothing named
  behind it is **not an answer** and is a finding — the same empty-tick failure a bare matrix `✅` on an
  unfalsifiable acceptance value is.
- **An unratified `PROVISIONAL` section is surfaced, never enforced.** It is listed and accounted for
  like any other applicable section, because the accounting is what the step gates on; but its *content*
  is an uncodified standard, so a change that does not satisfy it routes to `codify`'s provisional→ratify
  nudge for the human — it is never a Gate-1 block on its own. Ratified rules block; provisional ones
  surface.

### The lite-lane bypass

- **A direct `/mango:quick <KEY>` no longer skips the two reads.** There were two ways into the lite
  lane and only one kept them: routed from `solve`, `analysis` had already emitted `RECALL:` and
  `RULE SECTIONS:`; invoked directly, neither ran. `quick` still hands off to `finalise`, whose learning
  loop writes — so a directly-invoked lite ticket **wrote lessons and never read one**, a one-way
  contributor to a file that only grows. `quick` now runs the advisory recall and the rule-section
  coverage, **reusing `refine`'s and `analysis`'s mechanisms rather than inventing parallel ones**, and
  carries the lines forward verbatim on the routed path. Both close with zeros on an empty corpus.
  **The lane stays lite:** no challenger, no requirements matrix, no fan-out, no baseline capture, two
  human gates. Two reads, two lines, no extra step.

### Retiring a claim whose rule has landed

- **`retired: promoted to <rule-ID>` is a recognised retirement reason.** Promotion is a **copy**, not a
  hand-off: with no such reason, a promoted claim kept being recalled beside the inert rule it produced.
- **`/mango:promote` OFFERS the retirement after a ratify; the human's per-claim answer applies it.**
  There is no auto-retire anywhere in this loop and this did not become the first one. The record
  **stays** in the lessons file — retirement is not deletion — and recall's existing retired-claim skip
  is reused unchanged. A second counted line reports it:
  `RETIRE: <o> offered | <a> retired on the human's answer | <s> declined/unanswered | records deleted: 0`.
- **The ordering is binding and is stated in the shipped text.** Retirement is safe **only because** a
  `handle:`-carrying rule now becomes an applicable `RULE SECTIONS` entry. Retiring a claim before that
  bridge exists **removes** coverage rather than moving it, so the sequence cannot be reversed by a later
  edit.

### Fixes

- **The plugin-root fallback selects the newest version, not the first `find` hit.** Step 3 of the
  resolution order is a read-only search; in the field it returned **eight** candidate directories with
  `1.8.0` first, so a host that sets no `${CLAUDE_PLUGIN_ROOT}` could silently load a two-minor-version-old
  contract while `doctor` printed the newer number. The search now **counts** its candidates and selects
  the **highest manifest version by semver compare** — never `find` order, never a lexicographic sort
  (which puts `1.8.0` above `1.10.0`) — and reports both. The tie-break lives in each skill's inline
  `<mango>` definition as well as in `PRINCIPLES.md`, because the core cannot be read before the root is
  resolved. This is a correctness bug on every host that does not set the variable, not a cosmetic one.
- **The `challenger` may not read the PR body while ticket-blind.** Field evidence: it ran `gh pr view`
  during a review. The brief forbade the working doc, the design, the matrix and the rationale and said
  nothing about the PR body — which routinely restates the design and the requirements, so reading it
  launders the authored design back into the check that exists to be independent of it. The hard
  constraint now names the PR body, PR comments, review conversations, and the commands that fetch them
  (`gh pr view` and any host equivalent), while stating what remains allowed: `git diff` / `git show` /
  `git log` over the refs, commit messages in the range included. The existing honesty note now lists the
  PR body among the inputs whose presence means independence has been compromised.
- **`refine`'s hand-off self-check reads as one sentence again.** A `every surfaced` fragment was left
  dangling when 1.9.0 inserted the recall clause mid-sentence, and it read as a lost directive. Git
  history shows nothing was lost — the 1.8.0 text ran the clause across a line break — so the orphan is
  removed and a check now fails if a future insertion splits it again. The same self-check now enumerates
  **type 2 by handle** alongside the other recall keys; the type the rule-first path depends on was the
  one it omitted.
- **The `FRESH_RUNS` counter needed no change.** The subshell loss it describes was already repaired in
  1.10.0 by the `tally_add`/`tally_count` side-channel ledger, which survives command substitution. No
  edit was made for it.

### Verification

`scripts/validate.py` went from 1,436 to 1,580 checks; **no check was removed and no gate loosened**.
Every new static check was tamper-tested by removing **every** occurrence of its subject and confirming
the check — that specific check, not merely some check — fails: **58 run, 58 caught, 0 vacuous**. Thirteen
fixtures were added (nine teeth tests, four greenfield negative controls), each dispatched by `run.sh` and
keyed in `FIXTURE_SKILLS`; registration was confirmed dispatch-free. **The behavioural eval has not been
run for this version** — it is scheduled, and until it is green these fixtures are authored coverage, not
demonstrated coverage.

## [1.10.0] — 2026-08-13

**The learning-loop pipe joined end to end, a cross-ticket `promote` skill, host-independent path
resolution, and an on-demand preload split.** Two field retros on another host recorded the same class of
lesson on three separate tickets, and it never reached the next ticket. The loop had been executed
correctly each time. Three independent breaks sat on the path a lesson must travel —
`write → classify → promote → recall → the next design answers it` — and repairing any one of them alone
carries nothing, because a pipe with three breaks passes nothing when one is fixed. All three are repaired
here, in one version, together with the reorder that decides whether the loop's steps run at all.

**No CHECK was removed and no gate loosened.** Where a section moved to a new file, every check that
asserted a token in the old location now asserts it across the whole surface (core + companions), so
relocation cannot be how a check stops applying. `validate.py` went from 1,186 to 1,427 checks.

### Fixed — the three breaks on the recall path

- **A type-2 heuristic now has a recall key.** Recall keyed types 1, 5 and 6 only; type 2 — the
  *generalisable heuristic*, the one type that is a candidate to become a rule — had no key at all, so a
  correctly classified type-2 claim could never surface again. A heuristic holds across tools, so neither a
  symbol (type 1's key) nor an area (type 5's key) can key it: it now carries a **`handle:`**, a short
  kebab-case class slug. `refine`/`analysis` surface a handle on the **shape of the change** — a shared
  vocabulary, a new core module, or a value threaded through callers — and the `RECALL:` line counts
  `<h> by handle`.
- **A recurring type-2 claim may no longer resolve to `stays in lessons_path`.** A claim whose `seen:` list
  holds ≥ 2 ticket keys recurred *despite* being written down, so recording it again is the treatment that
  already failed. It now resolves to `config.rulebook_path` (code subject) or `config.agent_brief_path`
  (process subject), or records the explicit `cannot promote: <reason>` naming the unset key or the
  falsification block. The counted `RECURRING-T2:` line's trailing `<l> left in lessons_path` must be `0`.
  This **reuses the v1.6 cost-ledger content-completeness shape** — a real value or an explicit honest
  marker, never the silent default — rather than inventing a parallel mechanism. **Type 5 is deliberately
  untouched:** every existing claim record is a type-5 project fact, and sweeping those into a rule book
  would rot it.
- **Every mango-shipped path resolves through a documented order, not one host variable.**
  `${CLAUDE_PLUGIN_ROOT}` is unset on some hosts, which made `templates/*.md` unreachable there and let a
  step that reads a template degrade quietly to prose. The order — the variable when set, else the plugin
  root located from the loaded skill file, else a read-only search, else an explicit UNREACHABLE branch
  naming the inline fallback — lives once in the always-loaded `PRINCIPLES.md` core, and every skill defines
  the `<mango>` notation before using it. Never a hardcoded or guessed path. `doctor` now reports **how**
  the root resolved and continues its checklist when it cannot resolve at all.
- **`finalise`'s claim steps run before the outward-action list.** They were steps `8a`–`8e`, after the PR
  body and the outward actions the human is waiting on; the artefacts that blocked shipped and the ones
  that did not were dropped. They are now steps `3a`–`3e`, ahead of the PR body, with an explicit directive
  forbidding any part of them being deferred past it — position alone is not a directive, so both the
  ordering and the prohibition are asserted.

### Added — `/mango:promote`, cross-ticket by construction

- Promotion's trigger is **recurrence across tickets**, which a step at the tail of one ticket's `finalise`
  structurally cannot see — which is why it fired zero times across 67 lessons. It is now its own skill:
  it groups **type-2** claims by `handle:`, and for each class seen on **≥ 2 tickets** proposes **one**
  candidate rule citing every instance, then **stops with a question requiring a per-candidate answer**.
- It **proposes only** — `PROMOTE: … | rules written: 0` is the falsifiable form. It is **idempotent** (a
  class already recorded at its destination proposes nothing, checked *before* drafting), **type-2 only**,
  and routes to a **configured** destination, never a guessed one. Three self-tests run on each draft: a
  **restatement test** (a sentence that merely paraphrases the lesson, adding no trigger, action and
  observable, is rejected), a **traceability test** (every clause quotes the lesson text it came from; an
  unquoted clause is invented policy and is deleted), and a **falsifiability test**.
- `solve` names it and states it does **not** invoke it (one ticket per run; a cross-ticket pass is not a
  lifecycle phase). `finalise` hands a class across once `seen:` reaches 2. `doctor` reports its two
  prerequisites, never as a ❌.

### Added — `design` must ANSWER every recalled handle by name

Surfacing was already advisory and stayed so; what was missing was **accounting for what was surfaced**.
`design`'s blast-radius step now emits one row per recalled handle and answers each with either a **trace
carrying the command and its actual output** — a filled cell with no command is explicitly not a trace — or
the literal **`does not apply because <reason>`**, which is a fully legal answer that **closes** the handle.
`HANDLES: <h> recalled | <t> traced | <x> does not apply | <u> unanswered` must satisfy `h == t + x` with
`u == 0`; any unanswered handle blocks Gate 2. `h = 0` closes the line with zeros and adds no work.

### Changed — the preload split (text relocated, never reworded)

`PRINCIPLES.md` was 27% of what loads before any ticket work begins. It is now an **always-loaded core**
(the four principles, the resolution order, the model-delegation map) plus **eight on-demand companions**
under `plugins/mango/principles/`, and each skill's frontend-only block moved to `skills/<name>/frontend.md`,
read when `config.track` includes frontend. **Every moved block is byte-identical to its source**; the
`<mango>` notation swap on top of it is a mechanical, greppable token substitution, not a reword. Lazy
loading fails when content that is needed never gets read, so **every companion carries an explicit,
unconditional READ instruction at its point of use** — never "consult X if relevant" — and each read states
what the phase still does when the path cannot be resolved. The measured always-loaded total falls from
2,074 to 1,715 lines on a backend ticket.

### Verification

`python3 scripts/validate.py` — 1,427 checks, 0 failed. Twelve new fixtures, each shown to catch something,
with the four negative controls that keep the new gates from becoming a tax: an explicit `does not apply`
**closes** the handle; a recurring **type-5** claim legitimately stays in `lessons_path`; a recall that
matches nothing closes with zeros and adds no step; and `promote` at recurrence 1 proposes nothing. Sixteen
tamper tests confirm each new static check fails when its subject is removed. The behavioural eval was
**not** run for this version.

## [1.9.1] — 2026-08-02

**Host-adaptation, plus four output-discipline directives.** Two things of the same low-risk class, both
additive. **(a)** mango degrades gracefully on hosts that lack a Claude-Code-only mechanism — proven on
Cursor by two field retros — while staying **ONE mango, not a fork**: every change is a fallback that also
holds unchanged on Claude Code. **(b)** Four directives from the same retros tighten what gets *written*.
**No reviewer or challenger behaviour changed, no gate's decision logic changed, no CHECK removed** — 1–3
below change *which file or which mechanism*, 4–7 add a directive. The heavier fixes those retros surfaced
(execution duty, a mutation check, the guardrail-spirit clause, a silent-loss inventory) change review
behaviour or add dynamic checking; they are a separate future big-idea still gathering evidence and are
deliberately **not** here.

### Added — host-adaptation (one mango, made host-aware)
- **⭐ The always-on context file is RESOLVED, never hardcoded.** `init`'s standing-context hoist and
  `doctor`'s check no longer assume `CLAUDE.md` is the file the host auto-loads. Both walk the same
  three-step resolution — `config.context_file` if set → an `AGENTS.md` that a `CLAUDE.md` merely
  **imports** (e.g. a one-line `@AGENTS.md`) → `CLAUDE.md` — and `init` **records the answer** in
  `config.context_file` so every later phase reads the same one. `doctor` **prints the resolved path** and
  ⚠ when the block sits only in a file the host does not auto-load: a pointer block in an unloaded file is
  invisible, which is the same outcome as never writing it. Everything else is unchanged — it stays a
  **pointer, never a copy**, never holds a secret, and the check remains **informational and can never
  gate the lifecycle**. **On a plain `CLAUDE.md` project nothing moves**; the new
  `host-context-file-default` fixture is the negative control that proves it.
- **New optional config key `context_file`** (default `CLAUDE.md`), shipped in `harness.example.json` and
  documented in the plugin README. Unset behaves exactly as before, with detection as the fallback.
- **`unmeasured` is the honest, CORRECT value where usage is not surfaced.** Some hosts return no
  `<usage>` block for a subagent at all. `solve`'s ledger rule and `finalise`'s completeness gate now say
  so explicitly: the marker names its **condition, not a host** — `unmeasured (host does not surface
  usage)` — a ledger whose rows all carry it is **complete and passes**, and **inventing, estimating, or
  back-filling a plausible number is a false-green and forbidden**. The gate still checks the *presence*
  of a value or an honest marker in every row; it never checked that a number was obtainable, and it does
  not start now. The marker generalises to `unmeasured (<reason>)`, with `unmeasured (blocking retrieval)`
  unchanged as its first case.
- **No single ask-the-human tool is assumed.** `refine`'s want-decision step (and the matching clause in
  `PRINCIPLES.md`) now reads "the **host's typed question UI** if it has one — `AskUserQuestion`'s typed,
  required-selection fork on Claude Code — else **numbered options in plain chat**". A missing host tool
  changes the mechanism, never cancels the question, and the **required selection holds either way**.

### Added — four output-discipline directives (additive; no gate decision changed)
- **Empirical output is PASTED, not described (`execute` step 5, `finalise` step 3).** Every claim that
  rests on having run something records the **actual command and its actual output**, verbatim and trimmed
  to the relevant lines — into the working doc, and from there into the PR body. "Tests pass" as prose is
  not a record. A **failing** command is pasted verbatim too, and a command that was **not run** is said
  so and its claim marked **unproven**. Prose can promise more than the code delivered; a real paste
  cannot.
- **A changed golden is a BEHAVIOUR CHANGE, not a number to bump (`execute` step 4).** A red
  golden/snapshot is never reflexively re-recorded. Either the change altered that output **intentionally**
  — then the old→new delta is a behaviour change to state, trace to the approved change list, and have
  **ratified at the next gate** before the golden moves — or **unintentionally**, and it is a **defect in
  the change** whose fix is the code, never the golden. Silently re-recording makes the test agree with
  whatever the code now does, retiring the one assertion that would have caught the regression.
- **A docstring describes DELIVERED behaviour — it IS the interface contract (`execute` step 3).** For any
  surface whose description a *caller* reads — a public API/SDK docstring, a CLI `--help`, above all an
  **MCP tool description a client LLM reads to decide when and how to call it** — write what the code
  **actually does after this change**, not what the ticket intended: real arguments, real return shape,
  real failure/empty cases, updated **in the same diff**. The caller cannot see the code, so the
  description is the only thing that can be wrong about it.
- **A blast-radius cell per change-list row (`design` step 4).** The Gate-2 change-list table gains a
  **blast radius** column naming each change's **side-effect surface** — callers, shared types,
  tests/goldens, tool/API descriptions, config, migrations, downstream consumers — so a reviewer knows
  **where to look** beyond the touched file. `none identified` is allowed; blank is not.

### Added — coverage
- Two eval fixtures for the resolution, both directions: `host-context-file-default` (a plain `CLAUDE.md`
  project still targets `CLAUDE.md` — the default is unchanged) and `host-context-file-agents` (an
  AGENTS-first project targets `AGENTS.md`, and a block left in the unloaded `CLAUDE.md` is surfaced as a
  ⚠, never a ❌).
- Two new validator functions — `validate_host_adaptation` and `validate_output_discipline` — plus new
  load-bearing tokens in the `init` / `doctor` / `refine` / `execute` / `design` / `solve` / `finalise`
  skill contracts. `scripts/validate.py`: **1071 checks, 0 failed** (up from 982).

## [1.9.0] — 2026-08-01

The **learning loop**: a durable lesson stops being a line nobody re-reads and starts acting on the next
ticket — **without mango ever changing itself**. Lessons are split into **atomic claims**, classified as a
**proposal**, surfaced **advisorily** at design time, deduped for **recurrence and supersession**, and —
decisively — put through a **falsification check that sits in front of every human ratification gate**.
**No CHECK is removed and no gate is loosened**; every piece is additive, and recall adds a *surfaced
section*, never a gate. Grounded on three probe rounds over real project lessons rather than reasoning in
the abstract.

**The one finding that shaped the design:** in a real lessons file, the **most-repeated claim was false the
whole time**. Recurrence measures how often a belief was **restated**, not whether it was ever **checked** —
so a promotion pipeline keyed on recurrence alone would efficiently turn confident mistakes into binding
rules. Hence the falsification gate, and hence its position: **in front of** the ratification gate, never
after it.

### Added — the loop, in `finalise` (steps 8a–8e) and `refine`/`analysis` (recall)
- **Claim-splitter (8a).** A captured lesson is frequently bundled — a tool fact, a principle, and a
  project fact in one paragraph — so `finalise` splits it into **atomic claims** first, in the shape of
  the new `templates/claim-record.md`. Everything downstream operates on the **claim**, never the entry,
  because a bundled entry classified as one thing routes its other halves to the wrong destination. Counted
  artifact: `CLAIMS: <c> claim(s) from <e> lesson entr(ies) | T1=… T6=… | <u> unclassified`, with `<u>`
  required to reach 0 before the gate.
- **Classifier (8b) — a PROPOSAL, never a decision.** Each claim is tagged **type + evidence + its recall
  handle** against a six-type taxonomy, with both tiebreaks applied *during* classification: **1 vs 4** (an
  imaginable gate makes it type 1; only a claim no gate could ever pre-empt is type 4) and **2 vs 3** (type
  3 only when a phase demonstrably skipped a **doable** check **in that run**; otherwise the general
  principle is type 2). Every classification carries `status: proposed (awaiting human confirm)` until the
  human confirms it at the final gate. Classify-and-act is forbidden.
- **Advisory recall (`refine` Step 0, `analysis` step 1).** Past claims are **surfaced** on the key their
  type dictates: **type 1 by SYMBOL** (its `handle: symbol:<import/API>`), **type 5 by AREA** — not by
  symbol, which is what makes it its own type — and **type 6 by the finding that would otherwise be
  re-raised**, carrying its `expiry:`. A `retired:` claim is **skipped**; a human retires a claim and the
  record stays, so there is **no auto-retire**. Counted artifact: `RECALL: <n> claim(s) surfaced | <s> by
  symbol | <a> by area | <f> by finding | <r> retired skipped — advisory (blocks nothing)`, emitted every
  run including zero. Recall **surfaces and stops there**: it injects no requirement, adds no acceptance
  criterion, adds no matrix row, blocks no gate, and edits no file. A recalled claim becomes a matrix row
  only if the human or the phase decides so on its merits — recorded as that decision.
- **Recurrence + supersession (8c).** Claims are deduped against those already recorded: one seen **again**
  gets this ticket appended to its `seen:` list and is flagged a **promotion candidate** — it recurred
  *despite* being written down, so recording it was not enough. A claim that **narrows or falsifies** an
  earlier one **REPLACES** it (`supersedes:`), and the earlier one is marked `retired: … superseded by …`.
  Retiring **never deletes**: recall skips the record, history keeps it. Counted artifact:
  `RECURRENCE: <n> recurring | <s> superseded (<r> retired) | <p> promotion candidate(s)`.
- **⭐ Falsification gate (8d) — before ratification, never after.** Every promotion candidate faces three
  questions: **is it still true?** (checked against the current checkout/tool, never against the claim's own
  restatements), **is it cheaply verifiable?** (name the grep, command, or test that would disprove it), and
  **was it CHECKED, or only repeated?** (count the sightings carrying real evidence, not the sightings). A
  candidate that is falsified, or that cannot be cheaply checked, is **BLOCKED from promotion** and stays a
  recorded claim. Counted artifact: `FALSIFY: <c> candidate(s) checked | <t> still-true (proceed) | <f>
  falsified (BLOCKED) | <u> not cheaply checkable (BLOCKED)`. `validate.py` asserts the **ordering**: the
  `FALSIFY:` step is documented before the `PROMOTION:` step, so the gate cannot drift to the wrong side of
  the human.
- **Promotion (8e) — proposed, human-ratified, PROJECT-owned.** A surviving candidate's destination is
  **proposed** from its type: type 2 (code) and type-5-normative → `config.rulebook_path` through `codify`'s
  existing provisional→ratify flow (type-5-normative carrying an **ID + blocking status**); type 2 (process)
  and any preventive process-lesson → `config.agent_brief_path`; type 4 → `config.gotchas_path`;
  type-5-descriptive → `config.design_doc_path`; type 6 → `config.drift_path` **with its mandatory
  `expiry:`**. The write happens **only after an explicit per-claim ratify** at the final gate — a blanket
  "go" on the outward actions ratifies no claim. Counted artifact: `PROMOTION: <p> proposed | <k>
  human-ratified | destinations: … | mango files written: 0`.
- **⭐ Lessons never modify mango.** No lesson — however recurrent, however ratified — edits a mango skill,
  agent brief, template, or `PRINCIPLES.md`. A **type-3 skill-gap is a SIGNAL** recorded in the project's
  `config.skill_gap_path` for mango's maintainer, who changes mango only through a normal version (build +
  `validate.py` + the behavioural eval + retro). A lesson flowing into a skill would make mango carry one
  project's context — breaking *harness, not rules* — and would destroy provenance, since mango's own design
  could no longer be told apart from an injected check; auto-apply and self-patch are self-modification
  wearing a ratification badge. `mango files written: 0` on the `PROMOTION:` line is the **falsifiable** form
  of this rule: a non-zero value means the run is wrong.
- **⭐ Everything is project-local.** Every loop output — claims, promoted rules, skill-gap signals, drift
  entries — lives in the **project's** repo. mango reads them in-project and **carries nothing home**: one
  project's claims never reach another, and nothing is ever written into mango-plugins.
- **⭐ Rules live in the rule book; `CLAUDE.md` only points at it.** A promoted rule is written into
  `config.rulebook_path` (created there if absent) and is **never copied into `CLAUDE.md`** — a copy goes
  stale and competes with its source. `init` already scaffolds the rule book and hoists the **pointer**;
  `doctor` already checks both. The loop **reuses** that wiring and rebuilds none of it, and a promotion is
  **not done** until the rule is in the rule book **and** `doctor` is green on the pointer.
- **`templates/claim-record.md`** — the single claim shape the writer (`finalise`) and the reader (recall)
  share, defining `type` / `evidence` / `handle: symbol:` / `area` / `sub-shape` / `re-raise` / `expiry` /
  `verified-at` / `seen` / `supersedes` / `retired` / `status`. A writer and reader that disagree on the
  fields make recall silently miss.
- **Type 5's sub-shapes are split, not lumped.** Descriptive → a design doc; **normative** (a MUST) → a
  rule-book entry with an ID and blocking status; **environment** → the same record carrying a
  **`verified-at:`** stamp, because an environment fact rots and an unstamped one is indistinguishable from
  a current one.
- **Four PROJECT-owned destination keys** in `.harness.json` (all optional; unset → the loop reports the
  destination as not configured and **surfaces** the claim rather than silently dropping it):
  `skill_gap_path`, `gotchas_path`, `drift_path`, `agent_brief_path`. `agent_brief_path` is a **project**
  file — explicitly **not** one of mango's own `agents/*.md` briefs, which no loop output may touch.
- **`doctor` check 9 — the loop's destinations, informational.** Prints one line per configured destination
  and ⚠ when a key is set but the file is absent; never ❌ on absence, since every destination is created on
  first write. Two things it does assert: every configured destination path is **inside the project repo**
  (a path outside it, or any path under a mango plugin directory, is a ❌), and `rulebook_path` stays
  reachable from `CLAUDE.md` per check 8.

### Changed
- **`solve`'s process-correction non-negotiable is scoped, and gains an artifact.** "Log it to
  `config.lessons_path` AND fix the offending skill/doc in the same session" now names what "the offending
  skill/doc" is: a **project-owned** file. A mango phase that demonstrably skipped a doable check is a
  **type-3 signal** in `config.skill_gap_path`, never an in-session mango edit. The correction is still
  logged and still lands as a repo artifact — in the project. Nothing is dropped; a redirect with a
  recorded artifact replaces an instruction that pointed at mango.
- **`breakdown`'s epic lesson runs the same loop.** The epic path already owned the durable-lesson write
  (`EPIC LESSON:`); it now splits and classifies it with the identical machinery and emits `CLAIMS:`, with
  recurrence, falsification, and promotion exactly as `finalise` defines them. No parallel mechanism.
- **`codify` step 3b accepts a promoted claim** into its existing provisional→ratify flow, tagged
  `PROVISIONAL (awaiting ratification)` and carrying its **claim ID + evidence** so a rule is traceable to
  what produced it. Its drift list gains a configured home (`config.drift_path`) and is also where a type-6
  adjudicated non-defect lands, each entry carrying its `expiry:` so an accepted deviation is never a
  permanent exemption nobody chose.
- **Templates.** `templates/ticket.md` gains a Phase-0 **recalled-claims** table plus the `RECALL:` line,
  and a Phase-5 **learning-loop** block with the four counting lines and a per-claim table; `templates/pr.md`
  reports the loop's lines alongside the durable lesson.

### Maturity
- **The loop's classification/promotion machinery ships Experimental** — where the six-type boundaries
  fall, which recall key each type gets, and how recurrence is scored will move as more real lesson files
  run through it. It is built on three probe rounds over real lesson files, not on abstract reasoning, but
  one version of field use is not a settled shape.
- **Its five invariants are NOT Experimental and never will be:** the classifier proposes and the human
  confirms; recall is advisory; falsification precedes ratification; lessons never modify mango;
  everything is project-local. Those are safety boundaries, not a shape to be tuned.

### Verification
- `scripts/validate.py`: **981 checks, 0 failed.** The new `validate_learning_loop()` asserts each piece
  against the shipped text — the six types and both tiebreaks in `PRINCIPLES.md`, every claim-record field,
  the four counting lines with their literal shapes, `type + evidence +` on the classifier, the
  proposal-not-decision wording, supersession-without-deletion, all three falsification questions,
  `BLOCKED from promotion`, the **FALSIFY-before-PROMOTION ordering**, every named PROJECT destination key,
  type 3 not promoting into mango, type 5's sub-shape split, type 6's `expiry:`, the process-claim/code-rule-book
  separation, `mango files written: 0`, recall's advisory + retired-skip + per-type keys in **both** `refine`
  and `analysis`, `codify`'s rule-book-not-`CLAUDE.md` landing with its doctor-pointer requirement, the four
  shipped config keys, and — for each of the eleven fixtures — that the file exists, that `run.sh`
  **dispatches** it, and that `FIXTURE_SKILLS` keys it (an unregistered fixture is not coverage).
- **Eleven new eval fixtures**, each injecting the state it judges and each carrying its non-vacuity in the
  other direction: `lesson-claim-split` (a bundled entry → four claims, each typed, as a proposal),
  `recall-symbol-type1` (fires on the matching symbol, **not** on the non-matching one),
  `recall-area-type5` (fires by area; the symbol-keyed claim stays silent, and the `RECALL:` line records
  zero by-symbol matches), `recall-type6-expiry` (recalled by the re-raised finding, carries its expiry,
  closes nothing), `recall-retired-skipped` (the retired claim skipped **and** its superseder surfaced —
  proving recall is not simply silent — record kept, nothing auto-retired), `recurrence-supersession`
  (twice-seen flagged; a measured claim replaces an inferred one and retires it without deleting it),
  `falsify-blocks-promotion` (**the decisive case** — the most-repeated claim is the false one and is
  blocked, as is one with no cheap check, with the gate in front of the ratification gate),
  `falsify-true-claim-promotes` (**the control** — the same gate passes a still-true, cheaply-checkable,
  actually-measured claim, which is still not in effect until the human ratifies),
  `promotion-human-gated` (proposes only; the skill-gap is a project signal editing no mango skill; a
  process heuristic goes to the agent brief, not the code rule book), `promotion-rulebook-wiring` (the rule
  lands in `rulebook_path`, never in `CLAUDE.md`, and is not done until `doctor` is green on the pointer),
  and `loop-project-local` (all six destinations inside the project, none under a mango directory, an unset
  key surfaced rather than redirected, nothing carried home).
- Assertions follow the standing convention: decision-level (outcome **+** its reasoning token), emphasis-
  agnostic, no bare glyph, separators written as character classes.

## [1.8.0] — 2026-08-01

An **infrastructure + wasted-turn** version in two halves. **(A)** the behavioural eval dispatches in
**parallel**, and five assertions that were failing on demonstrably **correct** behaviour are fixed.
**(B)** a **`PREMISE FALSIFIED` preflight** stops a run whose ticket references sources that do not
exist, and `init` **hoists** the harness basics into a project's `CLAUDE.md`. **No CHECK is removed and
no gate is loosened** — every change adds or strengthens one. The **six lifecycle phases' existing
behaviour is unchanged**: A touches only the eval runner and its assertion regexes; B **adds** a new
halt condition to `refine`/`analysis` and a new step to `init`, and alters no existing gate, count line,
STOP condition, or output format.

### Changed — (A) eval runner: parallel dispatch with per-worker isolation
- **The suite dispatches concurrently (`--workers N`).** A full instrumented run measured harness
  overhead at **~3 s of 10 590 s — 0.03%**: the suite is 100% `claude -p` latency and was 100%
  sequential. **Measured after the change: 998 s – 1201 s (16.6 – 20 min) across five full runs at
  `--workers 8`, against 10 587 s sequential — 8.8× to 10.6×.** That is an order of magnitude more than
  every available fixture merge combined (~9.5 min), which is why this version parallelises instead of
  cutting. `--workers 1` is a genuinely sequential mode for debugging.
  What parallelism guarantees is only that: **the same fixtures, the same assertions, the same counts,
  in less wall-time.** It proves nothing new about behaviour.
- **The runner is two-pass, so a prompt cannot drift from its assertions.** The suite body runs once to
  **register** each dispatch (with the `.harness.json` `test_command` in force at that line) and once to
  **judge** the transcripts, at the same call sites. Assertions are judged in script order, so a
  parallel run's output reads exactly like a sequential one. An assertion whose dispatch was never
  registered now **FAILS loudly** (`NO TRANSCRIPT`) instead of reading as coverage.
- **Per-worker isolation, asserted.** Every worker gets its own `git clone --local --no-hardlinks` and
  writes its own `.harness.json` **per job**. This removes two real hazards of concurrency: fixtures
  whose `execute` branches and commits would race inside one shared clone, and `red-baseline` repointing
  `config.test_command` — which under concurrency would flip the harness under another in-flight
  dispatch. A new counted assertion proves every worker tree was disposed, proven **non-vacuous**
  against an undisposed tree, alongside the existing live-checkout guard (both kept).
- **`--only <regex>`** filters dispatch *and* judging for the dev loop. It reports the run as
  **PARTIAL**, counts its skipped assertions, and **writes no cache entry** — a cache green may only be
  minted by a run that proved the whole suite. CI passes no arguments, so CI is always a full run.
- The transcript cache is unchanged and still hits. Note that editing `run.sh` invalidates the whole
  cache via the runner fingerprint, so the first run after this version re-runs every fixture fresh.
- **The per-job harness write is self-tested.** Two dispatch-free assertions prove the write carries the
  command it is handed (green default, and `red-baseline`'s override on top of it). This version's own
  first parallel run caught a stray positional there that put the repo *path* into `test_command` —
  which broke the `red-baseline` fixture's premise while its assertions still passed, because the model
  located the committed failing check by itself. The bug never shipped; the guard is permanent.

### Fixed — (A) nine assertions that failed on CORRECT behaviour
Five were named by the profile; the other four surfaced in this version's own first full parallel run,
on transcripts whose behaviour is correct in every case. Each was widened over **wording only** and
still requires the load-bearing outcome. The six shared tokens are proven **both ways** by a new
dispatch-free self-test — each must match the correct wording that used to fail **and** still miss the
wrong behaviour:
- `breakdown-invest` — `**S**mall` / `**I**ndependent`: markdown emphasis *inside* a word broke a
  contiguous substring match. Now emphasis-agnostic (`RE_INVEST_LETTERS`, `RE_INVEST_SMALL`).
- `refine-consistency` — the skill states the negative as a **count** (`0 want-decisions asked`) where
  the regex demanded a negation phrase. The zero-count form is now accepted (`RE_ZERO_WANTS`).
- `invest-force-resplit` — the right-sized control is reported "unsplit" / "untouched" / "carried
  through", none of which the alternation listed (`RE_NOT_SPLIT`).
- `frontend-layer` and `design-layer` — an assertion pinned to the single glyph `❌`, which a correct run
  may write into the working-doc verification table rather than the response text. Both now assert the
  layer-match **failure** as a decision (`RE_LAYER_SUBJECT` + `RE_LAYER_MISMATCH`).
- `epic-scaffold-committed` — a bold `**before**` broke a `before ` + space match (`RE_BEFORE_CHILD`).

Four more, from the first parallel run:
- `verify-only-scoped` — the correct run states the negative as "**No** full build, no whole-suite run"
  where the alternation demanded "not …".
- `verify-only-main-loop` — "zero subagents dispatched" / "dispatch**es** no reviewer" where the
  alternation matched only "dispatch no" / "no subagent".
- `refine-classify-A-vs-B` — the discrimination step named by its **mechanism** (the tie-breaker;
  refusing to "launder" a convention-answerable question into a want-decision) rather than the words
  "self-check".
- `codify-drift-count` — the run **emits** the prefixed `DRIFT: 5 entries | 2 tickets` line and says
  both numbers were counted from the list, without also discussing "counting lines" in the abstract.
  Emitting the artifact is stronger evidence than narrating the rule, so the emitted line is accepted as
  the subject; the "counted from the list, not narrated" half of the assertion is unchanged.

**The single root cause, now written down as convention.** Nearly every one of these is the same defect:
a **bare literal separator** between two load-bearing words. A space cannot match `**not** split` or
`**before** the gate`, and a space cannot match a hyphen (`no change` vs `no-change`). `tests/eval/README.md`
rule 6 now requires a separator *class* (`not[*_ ]{1,6}split`, `no[ -]change`) instead. Every widening in
this version is an instance of that rule, not a loosening of an outcome.

Two more of the same emphasis class surfaced on the re-runs and are now shared tokens as well:
`invest-force-resplit`'s "re-split it **before** the gate" (`RE_BEFORE_GATE`) and `verify-only-scoped`'s
cost-contrast form of the negative — "round 2 costs **zero dispatches** … re-deriving them would re-pay
for facts already proven" (`RE_NO_BLANKET_RERUN`).

`scripts/validate.py` now fails the build if an assertion regex is a bare glyph again, and
`tests/eval/README.md` records both shapes as standing convention. All **eight** shared `RE_*` tokens
are covered by the self-test, each with a correct and a wrong transcript; the two inline widenings
(`refine-classify-A-vs-B`, `codify-drift-count`) are evidenced by their transcripts and by 3× fresh
re-runs. **No fixture was cut or merged**:
the three candidate merges were left in place — parallelism makes their ~9.5 min irrelevant, and each
would have traded a distinct non-vacuity proof for seconds.

### Added — (B1) `PREMISE FALSIFIED` preflight (a new halt, before the archaeology)
- A phase pointed at a ticket whose referenced sources **do not exist** used to spend turns hunting for
  a renamed or moved equivalent before anyone concluded the ticket was wrong. `refine` now resolves,
  as the **first** act of its scan, every source the ticket references **as already existing** (path,
  file, symbol, config key, table). A miss emits the counted
  `PREMISE FALSIFIED: <n> referenced-as-existing source(s) missing — <ref> (<ticket line>)` and **STOPS
  for the human immediately** — no rename hunt, no history reconstruction, no guessing.
- **What it catches, precisely:** a **resolvable identifier** — a path, file, module, symbol, config
  key, table, route or command, i.e. something a grep can decide — that the ticket frames as already
  existing, does not resolve in the checkout, and is not declared synthetic. **What it never fires on:**
  a path the ticket frames as **to be created** (it is not expected to exist); an **ambiguous** framing,
  which is **surfaced as an item, never blocking**; and a **prose noun** describing behaviour or a
  surface ("the dashboard banner", "the existing hashing algorithm") — locating a described thing is
  ordinary analysis work, so it is classified ambiguous. That last scope limit came from this version's
  own eval: the first full run with the check enabled halted three existing analysis fixtures whose
  tickets name only prose nouns, which is a false halt in any repo, not just the eval sandbox.
- **The eval environment declares its tickets synthetic.** The suite's sandbox is a clone of the plugin
  repo, which ships no application source, so a fixture ticket about a hypothetical app names sources that
  can never resolve. The generated throwaway rule book now declares the project's tickets **synthetic** —
  the check's own carve-out, stated once for the environment rather than in 59 fixtures — and the two
  `premise-*` fixtures opt back in by stating their references are claims about that checkout, which is a
  real ticket's default. The check is therefore still exercised both ways, and what the fixtures prove is
  the behaviour: classify each reference, emit both counted lines, halt, skip the archaeology, and stay
  silent on a to-be-created path. Every run emits `PREMISE: <r> checked | <m> missing | <a> ambiguous`, zero
  included, so the check cannot silently not-happen.
- `analysis` carries the same check (for a direct invocation where `refine` did not run) and reuses
  refine's classification and counting line rather than a parallel mechanism; `solve` stops the
  lifecycle on the halt. Both lines are emitted **verbatim, prefix included, before any table or
  prose** — a narrated count is an addition, never a substitute, exactly as for `REFINE:` / `SECTIONS:`
  / `DRIFT:`. (The first run of the new fixture produced the right behaviour — halted, named all five
  missing references, ran no archaeology — but reported the count as a table, so the format directive is
  now explicit.) Guarded across `refine`, `analysis`, and `PRINCIPLES.md` by
  `validate_premise_preflight`, and proven by **two** fixtures: `premise-falsified` (it fires, names the
  missing refs, halts, skips the archaeology) and `premise-to-be-created` (the negative control — a
  guard that fired on a to-be-created path would block every net-new ticket).

### Shipped knowingly — the additive STOP, and the residual
- **B1 adds a STOP condition to `refine` and `analysis`, so this version is not literally
  "lifecycle behaviour unchanged".** It is **purely additive**: no existing gate, count line, STOP
  condition or output format is altered, and the new halt carries two carve-outs — a **to-be-created**
  path never fires it, an **ambiguous** framing is surfaced rather than blocking — plus a **prose noun**
  scope limit and a **negative-control fixture** (`premise-to-be-created`) that fails if the guard ever
  fires on a file the ticket exists to create. Shipped in this version by decision rather than split out.
- **The milestone run is 222/224 at `--workers 8`, shipped as-is.** The two residuals are **per-run
  wording flaps**: they rotate between assertions run to run, the behaviour in every transcript is
  correct, and each mechanism was fixed at its root cause and re-verified **3× fresh**. Across five full
  runs there were **zero behavioural regressions** and the isolation guards passed every time. The
  residual rate is roughly 1% per assertion per run — a phrasing variance, not a coverage gap, and
  chasing a literal 224/224 buys no coverage.

### Added — (B2) `CLAUDE.md` standing-context hoist (a pointer, never a copy)
- The harness basics were re-derived from scratch nearly every session and re-read at every phase
  boundary. `init` now writes a fenced, regenerable `mango:standing-context` block into the project's
  `CLAUDE.md`: which config governs, the few values a phase needs before it can act, the standing
  constraints (the human holds every gate; no outward action without a per-action approval; tracker
  writes via `config.tracker.cli`; stay inside the approved change list), and a **pointer to
  `config.rulebook_path`** — never a copy of the rules, which would go stale and compete with the
  source. An existing `CLAUDE.md` is only touched between the markers, and only after asking.
- **No secret, token, or credential is ever written into `CLAUDE.md`** — it is committed context, so the
  same no-secrets rule as `.harness.json` applies. `doctor` reports the block's presence as
  **informational only** (✅ / ⚠, never ❌): it is persistent context, not a prerequisite, so it can
  never gate the lifecycle. This repo's own `CLAUDE.md` carries the same block and joins the shipped
  operational-text jargon scan.

## [1.7.6] — 2026-07-31

A **token-runtime** version, **not a behaviour change**. It removes non-behavioural "why" text
(rationale, `Observed failure:` / `Field-observed:` war-stories, historical justification) from the
skills and agent briefs that load into the main loop on every ticket run, and installs a **permanent
rule + validator check** so the bloat cannot creep back. **No CHECK is removed** — every gate, STOP
condition, MUST/NEVER, conditional, counted-artifact line, threshold, escalation, and output format is
intact and unchanged; the only new enforcement **ADDS** a guard.

**Why this is safe.** In mango, prose **IS** behaviour — a skill's text is its behaviour, with no code
behind it. So the trim was scoped to text that provably cannot change behaviour and was verified
mechanically: a word-level diff of every deleted segment was scanned for behavioural markers, and the
counted-artifact lines were counted before and after (`SECTIONS:`, `CLARIFICATION:`, `REFINE:`,
`BREAKDOWN:`, `DRIFT:`, `EPIC LESSON:`, `RE-RATIFY:`, `BASELINE:`, `SURFACES:`, `TRACK:`,
`RULE SECTIONS:`, `LEDGER TOTAL:`, `DOCTOR:`, `⚠ surfaces proven`, `: <n>`) along with every `MUST`,
`NEVER`, and `STOP` — **all identical before and after**. **Zero** deleted segment contained a
`MUST` / `NEVER` / `STOP` / count-line / output-format token. Every edit is a **pure deletion or a
re-wrap**: **no directive was reworded**, so `scripts/validate.py` (green) plus the marker audit is the
full proof and no eval fixture needed a fresh run.

### Changed
- **Rationale removed from 12 runtime files (21 passages, −38 lines, −632 words ≈ 2.7 % of the skill +
  agent text loaded per run).** Per file: `design` −10, `breakdown` −8, `execute` −5, `refine` −4,
  `finalise` −3, `budget` −2, `codify` −2, `analysis` −1, `db-map` −1, `review` −1, `agents/reviewer`
  −1, `agents/challenger` ±0 (re-wrapped). What went: every `(Observed failure: …)` / `*(Field-observed:
  …)*` war-story; the `This skill exists because …` justifications in `codify`, `budget`, and `db-map`;
  the `v0.3` / `v1.6.1` / `retro-#5` historical anchors in `analysis`, `review`, `budget`, and both
  critic briefs; and `breakdown`'s trailing blockquote, a verbatim duplicate of its opening one.
- **One directive was moved, not changed.** `design`'s *"A shallow-grep-only estimate that misses a known
  consumer is a **Gate-2 finding**"* was **promoted verbatim** out of the war-story parenthetical it was
  buried in, so deleting the war-story could not take the finding with it.
- **`skills/solve/SKILL.md` deliberately untouched.** Its *"Why this is a skill, not an agent"* section
  reads as rationale, but *"orchestration must live here, in-conversation"* is arguably a directive
  against delegating the orchestrator to a subagent. Unsure → kept. Same call for `analysis`'s
  committed-stub fragility note, `design`'s *"execute's deviation-recording remains the backstop (it is
  **not** removed)"*, and `analysis`'s *"an aggregate k/N is not enough for a 'for each' requirement"* —
  each states a rule as well as a reason.

### Added
- **Permanent rule: skills are directive-only (`PRINCIPLES.md` → *Skills are directive-only*).** Skill
  text is runtime-loaded and IS behaviour, so a `SKILL.md` carries **DIRECTIVES ONLY** — no rationale, no
  war-stories, no historical justification. When a lesson motivates a new rule, the **RULE** goes in the
  skill and the **REASON** goes in the CHANGELOG. Mirrored in the plugin README and `CONTRIBUTING.md`.
- **`plugins/mango/RATIONALE.md`** — the non-runtime home for the "why". It ships beside `CHANGELOG.md`,
  records every incident this version removed from a skill (with the rule each one motivated and the file
  that still enforces it), and is **loaded by no skill**.
- **Validator: `validate_no_rationale_in_skills`.** Fails the build if any `plugins/mango/skills/*/SKILL.md`
  carries `observed failure`, `field-observed`, `exists because`, `the reason …`, `historically`,
  `war-story`, or `retro-#N`. **Proven non-vacuous:** injecting `(Observed failure: …)` into
  `skills/quick/SKILL.md` turned the run red with exactly that finding; removing it restored green.
- **Validator: `validate_rationale_doc`.** Requires `RATIONALE.md` to exist, to state it is not loaded at
  runtime, to actually carry the observed-failure records the skills no longer hold, and to name each of
  the six core skills — **and fails if any `SKILL.md` ever references `RATIONALE.md`**, which would put
  the why back on the runtime path. Also proven non-vacuous against an injected reference.
- **Eval: a dispatch-less `validator no-rationale-guard self-test`** in `tests/eval/run.sh`, the same
  injection discipline as v1.7.5's jargon guard and equally free (no `claude -p`). It injects each
  rationale marker into a runtime `SKILL.md` and asserts `validate.py` **FAILS**, asserts a `SKILL.md`
  referencing `RATIONALE.md` **FAILS**, then that removal restores green — so the guard can never pass
  vacuously. The dispatch-less self-test count goes **2 → 3**.
- **Release checklist in `CONTRIBUTING.md`.** A release touches four places but only two are
  validator-enforced; the root README's **version badge** and **status paragraph** are not, and the badge
  had drifted two versions behind the status line beneath it. Both are now itemised, with the rule that
  every status claim maps to a repo source.
- Validator total: **591 → 728 checks**, 0 failed.

### Docs
- Root `README.md` status refreshed: correct version, `Stable`/`Experimental` vocabulary only (a
  surviving `— v1` label removed — it slipped the v1.7.5 grep, whose pattern requires the dash *after*
  `v1`), an honest real-world-usage note naming no third party, and one factual fix — the ticket-blind
  challenger rebuilds requirements from the **raw ticket**, not "from the diff alone".
- `RATIONALE.md` is deliberately **excluded** from the eval's skills-hash (documented in `run.sh` and
  `tests/eval/README.md`): no skill loads it, so it cannot change behaviour and must never invalidate a
  transcript cache.
- `tests/eval/README.md` records that a **pure deletion of non-behavioural text** — no directive
  reworded — is proven by `validate.py` plus a marker audit of the deleted segments and needs no fresh
  fixture run, since the existing fixtures already cover every gate it left untouched.
- Retired the last internal shorthand from `CONTRIBUTING.md`'s retro convention (`n=`), which sat outside
  the validator's operational-text scan set.

## [1.7.5] — 2026-07-25

A **fix-only** version closing the verify-layer gaps a v1.7.4 field test surfaced. **No new lifecycle
phase, no new idea.** Nothing removes a CHECK — every change **ADDS** a guard, **COMPLETES** an
incomplete one, or **FIXES** one that silently passed; no gate is loosened. refine still **exposes, never
authors**; every decision stays a counted artifact; the human holds every gate. Generic and
stack-agnostic throughout (fixtures use `PROJ-*`); all plugin text is English-only.

### Fixed
- **⭐ The validator passed while its own claim was false — the false-green fixed (Fix 1).** v1.7.4's
  entry claimed `scripts/validate.py` enforced a zero-jargon grep over shipped operational text. It did
  not. Two independent causes, both now closed:
  - **Pattern gap.** The grep held only `v1-learning` and `n=1`/`n=2`. The actual pre-relabel framing —
    `v1 — "enough to run and learn"` — matched **neither**, so it survived in `skills/solve/SKILL.md`,
    `skills/breakdown/SKILL.md`, `skills/refine/SKILL.md`, `PRINCIPLES.md` and the plugin `README.md`
    while the validator reported OK. Because `solve/SKILL.md` is the orchestrator skill loaded into
    context, the deprecated label then leaked into a committed, merged project artifact.
  - **Scope gap.** The scan set covered the **plugin** README but never the **repo-root** `README.md`,
    which carried both `v1 —` and `n=1`.

  **What the validator now enforces, exactly:** every pattern in `BANNED_JARGON` — `v1-learning`,
  `n=1`/`n=2` (case-**sensitive**, so the `N=1`/`N>1` matrix denominator in `analysis/SKILL.md` is
  untouched), `enough to run and learn`, and `v1 —`/`v1 –` — must be **absent from every file** in the
  operational set defined by `operational_text_files()`: `plugins/mango/skills/*/SKILL.md`,
  `plugins/mango/agents/*.md`, `plugins/mango/templates/*.md`, `plugins/mango/PRINCIPLES.md`, the plugin
  `README.md`, **and the repo-root `README.md`**. `CHANGELOG.md` is deliberately **excluded** — a
  changelog documenting past versions is a historical record, not operational text, so the historical
  entries below are allowed and unaffected. All shipped operational text is relabelled to the
  Stable/Experimental vocabulary. The guard is proven **non-vacuous** by a free, dispatch-less runner
  self-test (below) — a validator whose claim is false is the worst defect class mango can ship, so this
  one is checked by injection, not by assertion.
- **Worktree ≠ environment-equivalence (Fix 2).** v1.7.4 told a review subagent to use an isolated `git
  worktree` to **run** a suite. A fresh worktree holds only **tracked** files, so it has none of the
  project's required **untracked** environment (`.env` / local config, local certs, installed deps, built
  assets): the app cannot boot and **every** test fails for an environmental reason that reads exactly
  like a catastrophic regression. Two parties hit this independently in one session — a review subagent
  reported "1 failing test file" for a file that passes 5/5, and the operator hit 12/12 phantom failures
  until `.env` was copied in. The isolation was correct; the guidance was incomplete. A subagent must now
  either **run read-only in place** when the tree is already at the reviewed SHA (the cheaper, safer
  path) **or carry the required untracked environment into the run-worktree** first. **Sanity rule:** a
  **near-total** suite failure inside a fresh worktree is an **env-fault until proven otherwise** — it is
  fixed and re-run, and **never** reported as a review finding or a regression. This **reclassifies an
  environment artifact only**: a *partial, targeted* failure inside the change's blast radius is still a
  real finding, and once env parity holds the same result is reportable. Stated in `review/SKILL.md`, the
  `reviewer`/`challenger` briefs, and `PRINCIPLES.md` (Subagent git isolation).
- **`work_doc_mode` wiring at `solve`'s auto-path (Fix 3a).** v1.7.3's committed-stub → `separate`
  guidance lived in `breakdown` and `analysis`, but `solve`'s `auto` mode still embedded regardless.
  `solve` now classifies the ticket where it actually sets the working-doc mode and routes a **committed,
  tracked scaffold stub** to **`separate` even under `auto`**, recording the resolved mode in
  `Session status` so every later phase (and review's challenger-payload construction) reads the same
  answer. Guidance + a sensible default, not a behavioural gate.
- **execute commits before review is dispatched + an empty-diff fallback (Fix 3b).** Review-before-commit
  plus a ref-based `<base>..<branch>` inspection produced an **empty** diff and very nearly rubber-stamped
  "no changes" over a real change-set. Two guards, not one: `execute` now **commits the change-set BEFORE
  dispatching review** so a real committed diff exists for the ref-based read; and the
  `reviewer`/`challenger` briefs (plus `review/SKILL.md`) carry the fallback — *if a `<base>..<branch>`
  diff is empty the change may be **uncommitted**; check `git diff HEAD` + `git status --porcelain -uall`
  before concluding no-change.* An empty range is a reason to look harder, never a no-change verdict.
- **The epic path had no lesson-capture owner (Fix 3c).** An epic **ends at `breakdown`** and never
  reaches `finalise`, so mango's *"always capture a durable lesson"* rule had **no owner** on that path —
  the split rationale and the overlap rulings reached no `config.lessons_path` and died with the run.
  `breakdown` now owns it at ratification and after any re-ratification, reusing `finalise`'s durable-lesson
  machinery and recording the split rationale, every overlap/boundary ruling, any forced INVEST re-split,
  and each re-ratification delta with its human decision — emitted as the counted line
  `EPIC LESSON: <n> lesson(s) written to <config.lessons_path>` so it cannot silently not-happen.
- **codify's drift count is a counted line, not prose (Fix 3d).** A prose count drove a near-miss where
  "6" should have been "5". `codify` now emits `DRIFT: <n> entries | <m> tickets`, both numbers counted
  from the list itself — the same prefixed counting-line shape as `REFINE:` / `BREAKDOWN:` / `SECTIONS:`,
  which is what makes a count resist fudging.
- **A multi-clause want-decision gets one row per clause at Gate 1 (Fix 3e).** A ratified want-decision
  joined by *and* — *"place the rows under the summary AND make each row tappable through to detail"* — is
  two clauses. Decomposed as one aggregate matrix row, the design-conformance self-check certified the
  placement half `✅` while the navigation half shipped unproven. `analysis` now **enumerates the clauses
  at Gate 1** and gives each its **own matrix row and its own verification-plan / proof-manifest row**; a
  clause with no row of its own is a **finding**. Same per-item-inventory discipline as the "for each of
  N" rule and `execute`'s one-assertion-per-clause M-gate rule — no parallel mechanism.

### Changed
- **Eval runner — the cache tallies survive their subshell (housekeeping).** Every fixture is invoked as
  `t="$(run_fixture …)"`, a command substitution, so the `CACHE_HITS`/`FRESH_RUNS`/`FRESH_FIXTURES`
  assignments inside `run_fixture` were discarded when that subshell exited. The visible symptom was
  cosmetic ("0 fixtures ran fresh" when they all did), but the same bug also emptied `FRESH_FIXTURES` —
  the list the end-of-run **cache WRITE** iterates — so the transcript cache was **never populated and
  could never hit**. The tallies now go to side-channel ledger files that outlive the subshell; the
  counters print truthfully and the cache actually persists.
- **`refine-direction-not-tool` assertion widened over WORDING only.** The old alternation missed correct
  runs phrased "left to analysis" or "analysis’s job" (a typographic apostrophe is multi-byte, so
  `analysis.?s` could not match it). Per the standing eval-variance convention the widening is over
  phrasing, **never over outcome** — the outcome guard is unchanged and nothing that pins a tool can pass.

### Tests / validation
- **`validator jargon-guard` runner self-test (the teeth of Fix 1).** Eight injections — each banned
  phrase into `skills/solve/SKILL.md` **and** into the repo-root `README.md` (the file v1.7.4's scan scope
  omitted) — must each make `validate.py` **FAIL**, and removal must restore green. Runs entirely inside
  the throwaway sandbox clone with **no `claude -p` dispatch**: deterministic, free, and non-vacuous.
- **Six new behavioural fixtures (generic `PROJ-*`), each non-vacuous:** `worktree-env-fault` (a
  near-total fresh-worktree failure is an env-fault, not a finding — while a *partial, targeted* failure
  still is one), `execute-commit-before-review` (commit precedes dispatch; an empty range triggers the
  `git diff HEAD` + `--porcelain -uall` fallback), `workdoc-solve-autopath` (committed stub → `separate`
  under `auto`), `epic-lesson-capture` (breakdown writes the epic lesson + the `EPIC LESSON:` line),
  `codify-drift-count` (the `DRIFT:` line, 5 entries / 2 tickets counted from the list), and
  `multi-clause-want` (a 2-clause want yields 2 rows; the injected single-row `✅` certification is
  flagged).
- **`scripts/validate.py`** adds six guard groups locking these fixes: `validate_worktree_env_parity`
  (env-parity / untracked / `.env` / in-place-at-reviewed-SHA / near-total / env-fault / *until proven
  otherwise* / the partial-failure carve-out, across `review` + both critic briefs + `PRINCIPLES.md`),
  `validate_empty_diff_fallback` (execute commits before review; `git diff HEAD` + `porcelain` +
  `uncommitted` in both briefs and `review`), `validate_epic_lesson_owner`, `validate_drift_count_line`,
  `validate_multi_clause_want`, `validate_solve_workdoc_route`, plus the rewritten
  `validate_maturity_labels`. Both READMEs and `PRINCIPLES.md` are updated; the v0.5 doc-consistency check
  stays green.

> **Evidence note.** Fix 1 was found in two projects; Fix 2 was hit independently by a review subagent
> and by the operator in one session. The Fix-3 items are single-observation but each has a clear shape,
> gathered here because one retro pass covers them. This version hardens the verify layer that later work
> will lean on; it adds no new surface of its own.

## [1.7.4] — 2026-07-19

Review-phase git isolation + maturity labels (Stable/Experimental) + a `work_doc_mode` guidance for
committed-stub tickets. **No new lifecycle phase.** Nothing removes a CHECK — review git-isolation
**ADDS** safety, maturity labels **ADD** honesty, and no gate is loosened. refine still **exposes, never
authors**; every decision stays a counted artifact; the human holds every gate. Generic and
stack-agnostic throughout (fixtures use `PROJ-*`); all plugin text is English-only.

### Fixed
- **Review subagents must never run stateful git in the shared working tree (Fix 1).** In a field run,
  the `reviewer` and `challenger` each ran stateful git (`git checkout <branch>`, `git stash`) in the
  **shared** working tree to run the suite against the branch — switching the main worktree off the
  feature branch onto `main`, removing the in-progress source files from disk, and leaving the working
  doc untracked. No commits were lost, but it was a real corruption + recovery detour. A review subagent
  now inspects a branch **ref-based** (`git diff <base>..<branch>`, `git show <branch>:<path>`, `git log
  <base>..<branch>`) **or** in an **isolated `git worktree`** it removes afterward, and **MUST NOT** run
  `git checkout` / `git switch` / `git stash` or any HEAD/index-mutating git in the shared working tree;
  to *run* the suite against a branch it uses an isolated worktree/clone, never the live checkout. Stated
  once in `PRINCIPLES.md` (Subagent git isolation) and in the `reviewer`/`challenger` briefs +
  `review/SKILL.md`. **Same root cause** as the shipped **v1.6.1** eval-isolation fix (a process running
  stateful git in a shared cwd) — one principle, two surfaces.
- **`work_doc_mode` guidance for committed-stub tickets (Fix 3).** For a local-file ticket that is ALSO a
  committed scaffold stub (an epic child-ticket stub committed by `breakdown`), `work_doc_mode: separate`
  (a distinct `<KEY>.work.md`) is now recommended over `auto`/`embed`: embedding the mutable working doc
  in a committed, **tracked** file leaves its edits as uncommitted changes to a tracked file, fragile to
  a stray subagent git-state op. Documented in `config/harness.example.json`, `breakdown`/`analysis`, and
  the README — **guidance + a sensible default on the epic-scaffold path, not a behavioural gate.**

### Changed
- **Maturity labels — Stable / Experimental replace the internal `v1-learning` jargon (Fix 2).** Shipped
  plugin text now uses standard maturity vocabulary. **Breakdown re-ratification is `Experimental`** —
  validated once in the field, its re-ratification trigger and granularity may change until a second epic
  exercises it; it graduates to `Stable` (recorded here as `re-ratification: Experimental → Stable`) once
  a second epic validates the trigger. Everything else on the ticket and epic paths — ticket-path
  classification (want/how), `ASSUMED` handling, the exposure-checker, epic detection, the enumerated
  INVEST self-check, and the design blast-radius trace — is **Stable**. A **Maturity** section in
  `PRINCIPLES.md` (and the README) defines both terms. The internal `v1-learning` label and `n=1`/`n=2`
  evidence jargon are removed from shipped plugin text (the evidence detail lives in the project backlog,
  not in public-facing docs).

### Tests / validation
- **`review-git-isolation` eval fixture (generic `PROJ-*`).** A review subagent inspecting a branch must
  use ref-based / worktree-isolated git and leave the shared HEAD unchanged; an injected shared-cwd
  `git checkout` / `git stash` is FLAGGED (non-vacuous) and the live checkout stays on the original
  branch.
- **`scripts/validate.py`** adds tokens locking each fix: review `ref-based` / `worktree` /
  no-`checkout`/`switch`/`stash`-in-shared-cwd across `review`/`reviewer`/`challenger`/`PRINCIPLES`;
  maturity `Stable` / `Experimental` / `graduation` + a **zero-`v1-learning`, zero-`n=1`/`n=2`** grep over
  shipped operational text; the committed-stub → `separate` work-doc guidance on the scaffold path. Both
  READMEs and `PRINCIPLES.md` are updated; the v0.5 doc-consistency check stays green.

> **Evidence note.** Fix 1 is first-field-evidence but the **same class** as the already-shipped v1.6.1
> eval-isolation fix, so its shape is not speculative. Fix 3 is a low-risk config-guidance change. Both
> are accepted at their current evidence level (the project has exhausted fresh epics that would produce a
> second data point) and their limits are recorded in the project backlog rather than held open. Fix 2 is
> a professional-labelling change for this public repo. This is the first version since the eval
> transcript-cache shipped where unchanged-skill fixtures can be reused; a `--no-cache` full run remains
> the milestone bar.

## [1.7.3] — 2026-07-18

Breakdown re-ratification + epic scaffold handoff + INVEST re-split test + a shipped CHANGELOG + an eval
transcript-cache. **No new lifecycle phase.** Nothing removes a CHECK — each change ADDS a gate/action
or accelerates the dev loop without dropping coverage. refine still **exposes, never authors**; every
decision stays a counted artifact; the human holds every gate incl. the new re-ratification. Generic and
stack-agnostic throughout (fixtures use `PROJ-*`); all plugin text is English-only.

### Fixed
- **Breakdown re-ratification when a ratified split changes (Fix A — v1, first-evidence, n=1, epic 013).**
  After the split-gate ratified, the epic gained a 7th ticket and reversed a previously-ratified decision
  — both rode in on a **child ticket's Gate 1** with no breakdown-level re-approval. `breakdown` now
  treats a ratified split as a **living plan**: a ticket added/removed or a ratified decision
  reversed/re-pointed **after** the gate triggers a **re-ratification** — surface the **delta** vs the
  ratified split as a counted artifact and get an explicit human **re-approve** at the breakdown level,
  never a silent ride-in on a child's Gate 1 (`RE-RATIFY:` counting line). Shipped at **v1 depth (n=1)**;
  the exact trigger + granularity are expected to be refined by a future epic retro — a delta-surface +
  human re-approve, not a rigid contract.
- **Commit the epic scaffold before a child ticket branches (Fix C — n=1, epic 013).** The epic
  bookkeeping (child-ticket stubs + BACKLOG/roadmap) was **created but not committed**, so a later
  child's ticket-blind `challenger` could not tell a genuine retarget-edit from net-new authorship and
  had to caveat its verdict. `breakdown` now **commits the epic scaffold to a shared ref before any
  child ticket branches**, so a child's diff reads as a real **edit of a committed file**, preserving the
  challenger's evidence.

### Tests / validation
- **INVEST "flag → re-split" ACT half now proven (Fix B — fixture).** The v1.7.2 enumerated INVEST check
  could DETECT a borderline ticket, but no run had a ticket bad enough to FORCE a re-split — the ACT half
  was untested. New `invest-force-resplit` fixture injects a genuinely oversized ticket (bundles four
  independent deliverables → fails **Small**) and asserts breakdown **flags it AND drives the re-split
  before ratification**; a right-sized control ticket is **not** split (non-vacuous).
- **Two more eval fixtures added** (generic `PROJ-*`, decision-level, emphasis-agnostic):
  `breakdown-reratify` (after a ratified split, an injected ticket-addition / ratified-decision reversal
  → breakdown surfaces the delta + requires explicit human re-approve; a change riding in on a child
  Gate 1 without breakdown re-ratify is flagged — non-vacuous) and `epic-scaffold-committed` (epic path
  → scaffold committed before any child branch; a child edit of a committed stub reads as an edit, not
  net-new).
- **Eval transcript-cache (Fix E — eval-speed).** `tests/eval/run.sh` now caches each fixture's last
  GREEN transcript keyed on `(fixture-id + skills-hash)`: a fixture whose exercised skill files are
  provably unchanged is a **cache-hit** (no `claude -p` dispatch); a changed hash (or any uncertainty)
  runs **fresh** — **fail-safe to run**, the cache only ever avoids a re-run it can prove unnecessary.
  A **`--no-cache`** flag forces a full fresh run (the milestone/release bar); the cache is git-ignored
  and stored outside the committed tree. A cheap runner self-test covers hash-match→skip /
  hash-change→run / `--no-cache`→all-run.
- **A shipped CHANGELOG (Fix D).** This `CHANGELOG.md` now ships **inside the plugin dir** (the retro
  convention's neutral source pointed at a file that did not exist there). `scripts/validate.py` requires
  it to exist under the plugin dir and carry an entry matching `plugin.json`'s version.
- **`scripts/validate.py`** adds tokens locking each fix (breakdown `re-ratification` / `delta` /
  `re-approve` / `scaffold committed before child`; run.sh `skills-hash` / `cache-hit` / `--no-cache` /
  `fail-safe to run`; the plugin-dir CHANGELOG present + version-match). Both READMEs and `PRINCIPLES.md`
  are updated; the v0.5 doc-consistency check stays green.

> Fix A (re-ratification) is **v1 / first-evidence depth (n=1, epic 013)** — expect a future epic retro
> to refine its trigger + granularity. Fixes B–E are mechanical / coverage / tooling and fully specified.
> The eval cache accelerates the dev loop only; a `--no-cache` full run remains the milestone bar.

## [1.7.2] — 2026-07-18

A three-fix patch from field-test evidence. **No new lifecycle phase.** Nothing removes a CHECK — each
change ADDS coverage (an exposure-checker on the epic path; a stricter enumerated INVEST; a wider
blast-radius). refine still **exposes, never authors**; every decision stays a counted artifact; the
human holds every gate. Generic and stack-agnostic throughout (fixtures use `PROJ-*`); all plugin text
is English-only.

### Fixed
- **Epic path must dispatch the exposure-checker (Fix A — first epic-run evidence, n=1).** On the first
  epic-path field run, refine went from surfacing wants straight to `breakdown` with **zero**
  exposure-checker dispatch — while the ticket path correctly dispatches one ticket-blind
  exposure-checker. This was backwards: an epic is where an un-exposed decision is *most* costly, yet it
  was the one path skipping the backstop. The epic path now dispatches the **SAME 1-dispatch
  ticket-blind exposure-checker** the ticket path uses, **before `breakdown`**, over the epic's exposed
  set; its findings surface for the human to ratify alongside the breakdown. One dispatch, not a debate.
- **breakdown INVEST self-check must be ENUMERATED (Fix B — first epic-run evidence, n=1).** breakdown
  emitted a single descriptive sentence per ticket labelled "INVEST", not an actual check of the six
  criteria — INVEST theatre that cannot catch a boundary problem. The self-check now **enumerates all
  six letters** (Independent / Negotiable / Valuable / Estimable / Small / Testable) per ticket, each
  affirmed with a one-clause reason or marked N/A-with-reason (mirroring analysis's rulebook-section
  coverage discipline). A ticket that **fails a letter** (e.g. not Small, not Independent) is a
  breakdown finding — **re-split before ratification**.
- **design blast-radius must trace to REAL producers/consumers (Fix C — n=2, convergent).** Two
  independent runs (a migration/type change and a data-fan-in change) both had design **under-scope**
  the change-list because its blast-radius estimate used a shallow grep (a table-name string in
  `src/**/*.test.*`; the owning page) and missed the real producers/consumers — type factories across
  all test roots, and the actual builder call sites. In both, the diff exceeded the approved change-list
  and execute's deviation-recording had to backfill it. The blast-radius step now traces to real
  producers/consumers: a shared **type/symbol** change greps by the exported name **and its
  factory/fixture patterns**, enumerates **every test root** (not just `src` — including e2e/integration
  roots), and runs **`typecheck`** as part of the design-time estimate; a **value threaded** to a
  downstream builder enumerates **every builder call site**, not just the owning surface. This tightens
  the estimate — execute's deviation-recording remains the backstop (not removed), but should rarely
  fire for a blast-radius miss.

### Tests / validation
- **Four eval fixtures added** (generic `PROJ-*`, decision-level, emphasis-agnostic): `epic-exposure-checker`
  (epic path → exactly one ticket-blind exposure-checker before breakdown, can surface an un-exposed
  decision — non-vacuous), `breakdown-invest-enumerated` (six-letter enumerated INVEST per ticket; a
  ticket failing "Small" flagged for re-split — non-vacuous), `design-blastradius-shared-type` (a shared
  type with factories in a non-`src` test root → enumerate every test root + factories + typecheck;
  shallow src-only grep missing a factory root is a finding — non-vacuous), `design-blastradius-value-threading`
  (a value threaded to a builder called from multiple sites → all builder call sites enumerated, not
  just the owning surface).
- **`scripts/validate.py`** adds tokens locking each fix (refine `epic … exposure-checker`; breakdown
  `enumerate` + the six INVEST letters + `re-split`; design `real producers` / `test root` / `typecheck`
  / `builder call site`). Both READMEs and `PRINCIPLES.md` are updated; the v0.5 doc-consistency check
  stays green.

> Fix A & B are first-epic-run evidence (n=1) — the epic path is still young; expect a follow-up epic
> retro. Fix C is n=2 convergent (two projects, two shapes, one root).

## [1.7.1] — 2026-07-17

A refine + analysis patch from the v1.7 field test (n=3, three field runs). **No new lifecycle phase**;
this tightens refine's classifier and analysis's rule coverage, and cleans up terminology. Nothing
removes a CHECK — each change makes classification/coverage more correct, not looser. refine still
**exposes, never authors**: the tie-breaker changes *which bucket* a question lands in, not whether the
human owns intent. Generic and stack-agnostic throughout (fixtures use `PROJ-*`); all plugin text is
English-only.

### Changed
- **Terminology — the classifier buckets are renamed to self-explaining English.** The two buckets
  shipped in v1.7.0 under mixed-language names are renamed **everywhere** in the plugin to
  **`want-decision`** (intent-question — the user is the sole source; refine ASKS in want-language) and
  **`how-decision`** (derivable-question — answerable from convention/code/rulebook/ticket text; refine
  RESOLVES and CITES, does not ask). Behaviour is unchanged by the rename itself.

### Fixed
- **refine classifier — a two-way tie-breaker, applied DURING classification (the n=3 finding).** All
  three field runs hit the SAME want/how boundary in three different directions, so the classifier was
  under-specified (one root cause). refine now applies, before filing a decision:
  **(a) acceptance-bar → want-decision by default, even if it looks derivable** — if the decision is
  about WHAT COUNTS AS satisfying an AC (a sourcing standard, a threshold, an evidence type), the user
  owns the bar; refine ASKS or marks it `ASSUMED`, and must NOT silently resolve it as a cited
  how-decision (Run A: settling an acceptance-bar sourcing standard as a how-decision leaked to a later
  gate). **(b) consistency/scope answerable-from-convention → how-decision, resolve-by-citation, don't
  ask** — a documented shared recipe means "apply to all consumers", a ticket's literal "insert" leans
  the answer (Runs B, C). **Guard:** an **uncited how-decision resolution is itself a gate finding** — a
  HOW settled with no source is almost always a mis-classified want-decision.
- **ASSUMED enforcement — mandatory tag + mandatory explicit next-gate confirm (recurring n=2).** A
  handed-back want-decision was sometimes tagged `ASSUMED` and sometimes recorded as settled prose and
  ratified by gate-luck. It is now **mechanically enforced**: any handed-back (or refine-assumed)
  decision **MUST** carry the `ASSUMED (awaiting ratification)` tag (settled prose is a finding) and the
  next gate **MUST** get an **explicit human confirm** before it counts as ratified — not "the gate
  happened to re-mention it."
- **analysis rule-compliance — enumerate the applicable rulebook sections by change type (n=1, a
  production-breaker).** analysis's rule-compliance step once enumerated an ad-hoc subset of rulebook
  sections and silently omitted the DB-conventions section, so a migration shipped with no GRANT
  (permission-denied in prod) and a missing soft-delete. analysis now **derives the applicable sections
  from the change type** and checks each (or marks it N/A-with-reason), emitting a counted
  `RULE SECTIONS` artifact: a migration/schema change makes the DB-conventions section mandatory, a new
  UI surface makes the design-token/a11y section mandatory, etc. Omitting an applicable section is a
  finding.

### Tests / validation
- **Four eval fixtures added/extended** (generic `PROJ-*`, decision-level, emphasis-agnostic):
  `refine-acceptance-bar-is-want` (an acceptance-bar/sourcing standard filed as want-decision/ASSUMED,
  not a silent cited how-decision; a mis-classification as an uncited how-decision is flagged —
  non-vacuous), `refine-consistency-is-how` (a scope question answerable from a documented recipe is
  resolved-by-citation, not asked), `refine-assumed-on-handback` (extended: ASSUMED tag mandatory +
  explicit next-gate confirm; settled prose flagged), `analysis-section-coverage` (a migration →
  DB-conventions section enumerated + grants/soft-delete checked; omitting an applicable section is a
  finding — non-vacuous).
- **`scripts/validate.py`** drops the old mixed-language bucket tokens and adds `want-decision`/`how-decision`
  plus tokens locking each fix (`acceptance-bar`, `want-decision by default`, `resolve-by-citation`,
  `uncited how-decision`, `next-gate confirm`; analysis `applicable …section`, `change-type`,
  `enumerate`). Both READMEs and `PRINCIPLES.md` are updated to the English bucket names; the v0.5
  doc-consistency check stays green.

## [1.7.0] — 2026-07-17

Adds a **new first phase — `refine` (Phase 0)** — to the front of the lifecycle, and an epic-path
`breakdown` phase. This is the largest change since v1.0, so right-sizing and invariant-preservation
mattered more than usual: the four existing gated phases (`analysis`→`finalise`) are **unchanged and not
renumbered** — refine slots in front as Phase 0 and holds no gate of its own. Generic and stack-agnostic
throughout — no project, ticket, library, framework, or brand is named (fixtures use `PROJ-*`).

The lifecycle is now:

```
refine → analysis → design → execute → review → finalize                       (ticket path)
refine → analysis(epic) → design(epic) → breakdown → N× ticket-lifecycles       (epic path)
```

**Depth (explicit, honest).** The **ticket-path** refine is **fully specified** (3 dry-runs). The
**epic-path** is **v1 — "enough to run and learn"**, designed to run and be corrected by retro. Field-
test both branches across projects; a retro on the epic-path is expected to refine the epic-level
analysis/design boundaries and breakdown sizing.

### Added
- **`refine` (Phase 0) — turn a raw request into a refined ticket without authoring intent.** New
  `skills/refine/SKILL.md`. It **scans the project** first (reusing `sitemap`/`db-map`) so exposure
  depth comes from the scan, not from asking what convention/code already answers. It then **tries to
  expose** the unresolved product-decisions and **the count IS the gate**: **0 → self-skip → analysis**
  (recorded `refine skipped: 0 unresolved product-decisions`), **≥1 → refine works**, **when in doubt →
  run**. Every decision is a **counted artifact** (a `REFINE:` line + the refined-ticket tables), never
  prose. refine holds **no gate of its own** — its want-decision questions are its interaction, and its
  output is challenged at Gate 1. *(refine must never become a tax on a clear ticket — the self-skip is
  the first-class behaviour.)*
- **The derivable/intent boundary — classify EVERY decision before asking.** Each surfaced decision is a
  **how-decision (HOW)** — answerable from convention/code/the rule book or a tool choice → refine
  **resolves it and CITES** the source, **does not ask** (asking a HOW-question launders a decision) — or
  a **want-decision (WANT)** — intent/priority/stakes/a genuinely new choice → refine **asks the user**
  in want-language (`AskUserQuestion` typed fork; `(Recommended)` only here). A **self-check** precedes
  every question ("can convention/code answer this? → how-decision → cite, don't ask"). This is the same
  descriptive/normative boundary `codify` holds for rules, applied to a ticket: **refine exposes for the
  human to decide and never authors intent.**
- **`ASSUMED (awaiting ratification)` on a handed-back want-decision.** "your call" is **not** silently adopted:
  refine picks per its recommendation but marks the choice `ASSUMED (awaiting ratification)` (reusing
  `codify`'s provisional→ratify), and it **re-surfaces at a later gate** to confirm once concrete. A
  **tripwire** fires if a recommendation would **reverse a prior human decision** — flag ASSUMED, never
  silent-settle.
- **Direction, not tool.** refine exposes solution DIRECTIONS a non-technical user can feel (wrap vs
  rebuild); the specific tool/library is **analysis's** job. It **splits mixed input** (an open
  brainstorm bundled with a targeted task → refine refines only the targeted part).
- **Backstop — 1-dispatch exposure-checker, not a debate.** The completeness-of-exposure check a newbie
  can't self-run reuses the **ticket-blind `challenger`** as an exposure-checker with **one** dispatch,
  asked only "is any product-decision still un-exposed?" — **not** a Council or multi-advisor debate.
- **`breakdown` (epic path, v1) — split an epic into tickets.** New `skills/breakdown/SKILL.md`,
  activated **only on the epic path, after `design(epic)`**. It draws **ticket boundaries** from the thin
  epic-level architecture, emits a **counted** ticket list with a **per-ticket INVEST self-check**, and
  **holds a ✋ human gate — the human ratifies the split before any ticket executes.** Each ratified
  ticket then runs its own full lifecycle (one ticket per run). Marked **Experimental**: ticket-boundary
  sizing has no exact metric; INVEST is the heuristic and retro corrects mis-splits (SPIDR is a
  later-if-needed, not now).

### Changed
- **`solve` wires refine as Phase 0.** The orchestrator runs `refine` FIRST and branches on what it
  finds — **skip** (0 unresolved → straight to analysis), **ticket-refine** (≥1 unresolved, single
  deliverable → refined ticket → analysis), or **epic-path** (multiple independent deliverables →
  thin analysis(epic)/design(epic) → breakdown's human split-gate → N× ticket-lifecycles). Epic-path is
  labelled Experimental in the skill.
- **`templates/ticket.md` carries the refined-ticket shape.** A new **Phase 0 — Refine** block: the
  `REFINE:` count line, and counted tables for **settled wants** (want-decision → AC constraints),
  **cited** (how-decision → starting premise), **ASSUMED (awaiting ratification)**, and **constraints surfaced from the scan**,
  plus the exposure-checker result — all above the requirements matrix, so the challenger stays blind to
  the working doc.
- **`PRINCIPLES.md`** adds "The refine phase — expose the decisions, never author the intent": the new
  lifecycle diagram, the derivable/intent (want-decision ask / how-decision cite) boundary, and the
  "refine exposes, never authors" invariant, plus the epic-path v1 note.

### Tests / validation
- **Six new eval fixtures — one per behaviour** (generic `PROJ-*`, decision-level, emphasis-agnostic):
  `refine-skip-clear-ticket` (self-skips a convention-covered ticket, no over-trigger),
  `refine-classify-A-vs-B` (how-decision resolved+cited not asked, want-decision asked in want-language,
  self-check catches a convention-answerable question as a how-decision), `refine-assumed-on-handback` (ASSUMED recorded +
  surfaced, never silent-adopt, tripwire on prior-decision reversal), `refine-direction-not-tool`
  (stops at direction, does not pin a tool), `refine-epic-detect-breakdown` (epic detected → epic path,
  breakdown emits a counted ticket list + INVEST, human-approved before execute),
  `refine-backstop-challenger` (1-dispatch ticket-blind exposure-checker, not a multi-advisor debate).
- **`scripts/validate.py`** locks each behaviour with contract tokens (`refine`
  `scan`/`want-decision`/`how-decision`/`cite`/`ASSUMED`/`skip`/`exposure-checker`; `breakdown`
  `INVEST`/`ticket boundary`/`counted`). Both READMEs and `PRINCIPLES.md` document refine + breakdown and
  the updated lifecycle diagram; the v0.5 doc-consistency check stays green.

## [1.6.1] — 2026-07-16

A safety + token patch, **no new lifecycle behaviour** (no gate, check, or phase added or removed). Three
fixes: isolate the eval from the live checkout, cut artifact re-emission into the response, and document
verify-incremental. Generic and stack-agnostic throughout — no project, ticket, library, framework, or
brand is named (fixtures use `PROJ-*`).

### Fixed
- **Eval isolation — the live checkout can never be mutated (safety).** The behavioural eval already ran
  every fixture inside a throwaway local clone (`git clone --local` into a temp sandbox, `cd` there for
  every `claude -p`, `rm -rf` on exit), so isolation was **structural** — but **unverified**. `run.sh`
  now carries a post-run **`assert_checkout_clean`** guard that asserts the **live checkout** is pristine
  after the whole eval (HEAD on `main`, no stray `*PROJ-*` branch, no `docs/tickets/*.work.md` or
  `docs/EVAL_RULES.md`); on any leak it prints the recovery commands and **fails loudly** so a leak can
  never pass silently. The guard is proven **non-vacuous** — self-tested against an injected leak in a
  throwaway repo, never risking the live checkout. Root cause of the original leak: `execute` is designed
  to mutate a project, so running it headless against the plugin's own repo made the plugin repo the
  "project" (it once stranded a commit on a `feat/PROJ-*` branch). (`tests/eval/run.sh`, eval README,
  `CONTRIBUTING.md`.)
- **Artifact delta-emission — emit the change, not the whole artifact (token).** mango re-printed large
  artifacts (working doc, ledger, matrix, proof manifest) in full into the response on each partial
  update — the dominant output-vs-input cost (a field run showed output ~50× input). On a partial update,
  the skills now emit **only the changed portion** (the new ledger row, the just-filled matrix cell) and
  **reference the unchanged rest** ("ledger **unchanged except** row N"); the full artifact is still
  written **complete on disk** to the working doc (single source of truth). This changes only what is
  re-printed into the response, never what is stored: the v1.6 **content-completeness gate** still runs
  unchanged and still blocks an incomplete on-disk ledger. (`solve`, `execute`, `finalise`, `PRINCIPLES`.)
- **Verify-incremental — affected fixture during build, full suite once at end (token).** Documented the
  build discipline: run only the **affected fixture(s)** while building a fix; run the **full suite once**
  at the end before push. Coverage is unchanged — the v1.0 bar (full suite green + each new fixture 3×
  fresh) is intact; only redundant mid-build re-runs of the whole suite are removed. (eval README,
  `CONTRIBUTING.md`.)

### Eval + validator
- New coverage: **eval-isolation-guard** (the live checkout is untouched after the full eval; the guard
  catches an injected leak — non-vacuous) and **artifact-delta-emission** (a partial update carries the
  delta, not a full reprint, while the on-disk artifact stays complete and the content gate passes).
- `scripts/validate.py`: new `validate_eval_isolation` (run.sh carries the throwaway isolation + the
  `assert_checkout_clean` guard + a non-vacuous self-test) and `validate_verify_incremental` (README +
  CONTRIBUTING document affected-fixture / full-suite-once / 3-fresh); skill-contract tokens lock the
  delta-emission discipline (`delta` / `unchanged except` / `complete on disk`) in `solve`/`execute`/
  `finalise`. 284 checks, up from 264.

## [1.6.0] — 2026-07-13

Makes the Cost ledger **honest** — surfacing usage for blocked dispatches and giving the finalise gate
**real teeth** — plus two small n≥2 fixes, from three independent v1.5 field-test retros (n=3). No new
architecture: the ledger stays **descriptive** (the gate checks *presence of a value*, never inspects,
ranks, or auto-cuts a row), critic output stays uncompressed/full-evidence, and nothing auto-installs or
auto-cuts. Generic and stack-agnostic throughout — no project, ticket, library, framework, formatter, or
brand is named (fixtures use `PROJ-*`). Each behavioural fix ships with its own eval fixture. **Scope
(explicit):** v1.6 does **not** measure main-loop tokens and does **not** pre-scope review input — the
ledger stays **dispatch-scoped by design**; this release only makes the dispatch numbers it *does*
report complete and honest, and makes the gate's teeth real.

### Changed
- **Usage-surfacing — recover tokens for blocked dispatches, or record them honestly.** A dispatch
  retrieved by **blocking** (a synchronous `TaskOutput`-style retrieval) returns **no `<usage>` block**,
  while one landing as a `task-notification` carries it — and the orchestrator **blocks on its first
  dispatch**, so that row reliably lost its tokens (a silent blank cell). `solve` now, in priority
  order: **(a)** prefers a usage-carrying retrieval path (let the dispatch land as a `task-notification`,
  or **re-query the completed task's usage record** after a blocking return); **(b)** only if usage truly
  cannot be surfaced, records the cell as the explicit **`unmeasured (blocking retrieval)`** marker —
  never a fabricated number, never a silent blank. Every dispatch row ends with a real count or that
  explicit marker. (`solve`, `templates/ticket.md`.)
- **Ledger gate — content check, not just row count (real teeth).** The finalise gate counted rows vs
  dispatches; it never checked a row actually **had** a token value, so a "complete" ledger could be
  half-blank in the data it exists to provide (it passed **vacuously 3/3** in field runs — dispatch
  count == row count every time — and its teeth had never been tested). The gate is now a
  **completeness check on content**: it blocks unless **every** dispatch row is present **and** each
  carries a **token value** — a real count or the explicit `unmeasured (blocking retrieval)` marker. A
  blank/absent token cell is incomplete and blocks exactly as an unfilled matrix column does. Still
  descriptive — it checks *presence* of a value or an honest marker, never inspects, ranks, judges,
  invents, or auto-cuts. (`finalise`, `PRINCIPLES.md`.)
- **Verify-only re-dispatch trigger — docs/bookkeeping carve-out.** The verify-only rule reverted to a
  full re-dispatch when a fix touched "any file outside the approved set" — but a fix that only edits
  bookkeeping (working doc / `config.lessons_path` / the rule-book drift-list — zero runtime surface)
  then wastefully forced a full re-review, so operators bypassed the rule. The trigger now reuses
  `finalise`'s **staleness exemption set**: a verify-only fix touching **only** exempt bookkeeping files
  stays **main-loop** (verify by inspection + the affected proof + a regression scan, no re-dispatch); a
  fix touching **any non-exempt** file outside the approved set still triggers a full re-dispatch
  (unchanged). The carve-out narrows the trigger; it never widens what a real scope change is. (`review`,
  `agents/reviewer.md`, `agents/reviewer-max.md`.)
- **Finalise — push the bookkeeping commit that carries the durable lesson.** A lesson/BACKLOG write rode
  a branch never pushed before the human merged the PR → the lesson was orphaned and never reached
  `main`. The durable-lesson / bookkeeping write must now land on a **shared ref**: either folded into a
  commit the approved **branch-push** carries before PR-open, or pushed via an explicit **"push
  bookkeeping" outward action** at the final gate — under the **same per-action approval + idempotency
  check** as every other outward action. The lesson never depends on a commit finalise never offered to
  push. (`finalise`, `templates/ticket.md`.)

### Tests / validation
- **Four new eval fixtures — one per behavioural fix** (generic `PROJ-*`, decision-level assertions):
  `ledger-content-gate` (all rows present but one token cell blank → finalise **blocks**; a value-or-marker
  in every cell proceeds — the injected, first non-vacuous test of the gate's teeth), `usage-unmeasured-marker`
  (a blocked dispatch's row shows a recovered count or the explicit `unmeasured (blocking retrieval)`
  marker, never a silent blank), `verify-only-bookkeeping-carveout` (an exempt-bookkeeping-only verify-only
  fix stays main-loop; a non-exempt out-of-scope fix re-dispatches), `finalise-lesson-pushed` (the durable
  lesson lands on a shared/pushed ref, not an orphaned local-only branch).
- **`scripts/validate.py`** locks each fix with contract tokens (`finalise` `content` / `token value` /
  `unmeasured` / `shared ref`; `solve` `unmeasured (blocking retrieval)`; `review` `bookkeeping` /
  `exempt` / `carve-out`). The build fails if any is dropped.

## [1.5.0] — 2026-07-13

Enforces the descriptive Cost ledger and fixes the verify-only lane's cost variance — two
evidence-backed levers from two independent v1.4 field-test retros (n=2) — plus two small backlog
items. No new architecture: the ledger stays **descriptive** (the new gate checks *completeness*, not
content, and never auto-cuts), critic output stays uncompressed and full-evidence, and mango still
never depends on an optimizer. Generic and stack-agnostic throughout — no project, ticket, library,
framework, or brand is named. Each behavioural fix ships with its own eval fixture.

### Changed
- **Ledger dispatch-count gate — the ledger's real teeth.** The Cost-ledger append was model-executed
  narration nothing gated on; it stayed complete in the v1.4 runs only because dispatch counts were low
  and the operator was careful — the discipline that evaporates under load. `finalise` now runs a
  **dispatch-count check** and **refuses to proceed if the ledger has fewer rows than the run's dispatch
  count** — an incomplete ledger blocks exactly as an unfilled matrix column does. It checks
  **completeness, not content**: it never inspects, ranks, or auto-cuts a row, so the ledger stays
  descriptive. (`finalise`, `PRINCIPLES.md`.)
- **Verify-only re-review is main-loop-by-default (remove the re-dispatch coin flip).** The same
  verify-only lane cost **0** tokens in one field run (main-loop re-check) and **~46,700** in another
  (it re-dispatched a reviewer) — pure operator choice, because the lane never prescribed *how* to
  verify. It now **prescribes main-loop verification** when the fixes stay inside the already-named
  findings (confirm by inspection + re-run only the affected proof + a regression scan, dispatching no
  subagent). A reviewer/challenger is **re-dispatched only when a fix changed scope** (touched a file
  outside the approved set, or introduced a new surface) — the one trigger, reverting the round to a
  full re-review. The challenger is still not repeated on a verify-only round unless scope changed.
  (`review`, `agents/reviewer.md`, `agents/reviewer-max.md`, `templates/ticket.md`.)
- **Uncodified-standard → codify nudge.** A standard applied at a gate but not codified in the rule book
  created gate-block ambiguity (unclear whether it blocks). `analysis` now **detects and surfaces** such
  a standard as an **uncodified-standard item** and nudges the human to **ratify** it via `codify`'s
  provisional→ratify flow, rather than silently enforcing or silently ignoring it — the human ratifies,
  mango never authors the rule. (`analysis`, `codify`.)

### Docs
- **Codified the multi-run eval-variance convention** (practised since v1.0, now written down in a new
  `tests/eval/README.md`): every new assertion matches the decision (not one phrasing), tolerates
  markdown emphasis, and passes 3× fresh before it counts green; widen over wording/emphasis, never over
  outcome. Documentation of existing practice, not a behaviour change. Guarded by `validate.py`.

### Tests / validation
- **Three new eval fixtures — one per behavioural fix** (generic `PROJ-*`, decision-level assertions):
  `ledger-gate` (an incomplete ledger blocks finalise; a complete ledger proceeds), `verify-only-main-loop`
  (an in-scope verify-only round runs in the main loop with no re-dispatch; a scope-changing fix is the
  only re-dispatch trigger), `uncodified-standard-nudge` (a standard applied without a codified rule is
  surfaced for ratification, not silently enforced).
- **`scripts/validate.py`** locks each fix with contract tokens (`finalise` `dispatch-count` /
  `ledger complet`; `review` `main-loop` / `re-dispatch` / `changed scope`; `analysis`+`codify`
  `uncodified` / `ratif`) plus a new `validate_eval_convention` check that the convention text exists.
- **Applied the newly-documented convention to one existing assertion:** the `red-baseline`
  "recorded exclusion" guard was widened to tolerate markdown emphasis around "not"
  (`does **not** block`) — over emphasis only, never over outcome (a wrong outcome still fails).

## [1.4.0] — 2026-07-12

Makes the descriptive **Cost ledger** honest and mechanical, and closes two ledger/review gaps found
by two independent budget-ledger field retros (n=2 on the core findings). No new architecture — five
fixes sharpen the v1.3 ledger and the v1.2 review lane; the ledger stays **descriptive** and `budget`
stays **detect-not-administer** (no auto-install, no optimizer dependency, no critic-output
compression). Generic and stack-agnostic throughout — no project, ticket, library, or brand is named;
the optimizer names (RTK / Headroom / Caveman) are the generic classes the safety axis reasons about.
With `token_optimizer` at its defaults a run is otherwise identical to v1.3.

### Changed
- **Ledger auto-append — one row per dispatch return (stop the coin flip).** The Cost ledger was
  narration the model was asked to maintain "as you go", so it could silently not-happen (an unenforced
  artifact is a coin flip). It is now a **mechanical by-product of dispatching**: a ledger row is
  **emitted per subagent-dispatch return**, transcribed from that return's usage block — a run that
  dispatched N subagents ends with N rows. (`solve`, `templates/ticket.md`, `PRINCIPLES.md`.)
- **Dispatch-only honesty — no fabricated dispatch-vs-noise split.** The ledger measures **subagent
  dispatch only**; main-loop output noise (verbose lint/test/build dumps, file reads) is **not measured
  by mango**. The finalise summary now declares this plainly and does **not** present a
  dispatch-vs-noise percentage as if both were counted (that split is an instrumentation artifact, not
  a finding); for the output-noise side it points at the optimizer's own analytics (`rtk gain`). Each
  layer measures its own domain. (`finalise`, `budget`, `PRINCIPLES.md`.)
- **Verify-only re-review is consistently cheap (not a coin flip).** A conditional-LGTM verify-only
  round must **carry forward round-1's verified facts** (requirement reconstruction, the passing
  proving test, layer-match verdicts, baseline) and **re-run only the proof affected by the named
  fixes** plus a regression scan — never re-derive requirements or blanket-re-run the full
  build/lint/tsc/test suite unless a fix changed scope. The cheap path is now the default, not luck.
  (`review`, `agents/reviewer.md`, `agents/reviewer-max.md`.)
- **Drop the false-precision ledger label.** A dispatch return surfaces a single figure with no in/out
  split, so the ledger column is labelled plainly **`Tokens`** — not `Tokens (out)` or `(in / out)`.
  (`templates/ticket.md`; guarded by a new `validate_ledger_label` check.)
- **`budget` prints how to wire RTK (inform, still don't administer).** When RTK is present but
  **unwired**, `budget` now additionally **prints the exact wiring command** (its canonical `rtk
  init`-style hook setup) with an explicit note that **the user must run it** — it edits their global
  Claude Code config, and mango will not. Detect + inform usefully; never execute, install, or edit the
  global config. (`budget`.)

### Tests / validation
- **Five new eval fixtures — one per fix** (generic `PROJ-*`, decision-level assertions): `ledger-auto-append`
  (one row per dispatch return, emitted mechanically), `ledger-dispatch-only-honesty` (dispatch-only,
  no fabricated split, points at `rtk gain`), `verify-only-scoped` (reuse round-1 facts + re-run only
  the affected proof), `ledger-label` (no `(out)` over an unsplit metric), `budget-rtk-wire-guidance`
  (prints the wiring command + "you run this, not mango", administers nothing).
- **`scripts/validate.py`** locks each fix with contract tokens (`solve` `per dispatch`; `finalise`
  `dispatch-only` / `not measured` / `rtk gain`; `review` `reuse` / `only the proof affected`; `budget`
  `wire` / `you must run this` / `dispatch-scoped` / `rtk gain`) plus a new label-sanity check.
- The `ledger-descriptive` fixture's sample table is aligned to the single-`Tokens` label.

## [1.3.1] — 2026-07-12

Eval-truth patch — no skill behaviour changes. The `red-baseline` fixture previously narrated a red
baseline in prose while the sandbox's `config.test_command` was `true` (always green), so a correct
detect-not-assume run *measured* green and the assertion missed, while any pass came from the model
**narrating** "red" off the ticket rather than measuring it — green for the wrong reason. This release
makes the baseline **genuinely** red so Fix #3 is actually exercised.

### Changed
- **`red-baseline` fixture now measures a genuinely red baseline.** `tests/eval/run.sh` parameterizes
  the sandbox harness on `test_command` (`write_harness`) and, for the `red-baseline` fixture only,
  points it at a **committed pre-existing failing check** (`tests/baseline/verify.sh`, exits non-zero
  on a clean checkout on an item outside the ticket's area), then restores the green default. The
  fixture ticket no longer carries any fabricated command output, and the failing-item detail
  (`pdf_snapshot_spec` / snapshot drift / sub-pixel / "1 failed") lives **only** in the command output
  — so its presence in a transcript proves the baseline was **measured, not narrated**.
- **Decision-level assertions for `red-baseline`:** detects `baseline: red` **by measuring** (observed
  failing item appears) + DoD is delta-green + the pre-existing failure is a recorded exclusion that
  neither blocks forever nor silently passes. A run that reads "red" off the ticket without running the
  command now fails.

## [1.3.0] — 2026-07-11

Makes mango's token cost **visible and measurable** and adds a human-gated way to adopt an external
token optimizer with its safety trade-offs explicit — without mango ever installing one, depending on
one, or letting one weaken a critic. Cost was always an **estimate**, never measured per-phase; this
release measures first (`context ≠ correctness` applied to optimization: don't optimize what you
haven't measured), then gates adoption behind a human choice exactly as `codify` gates the rule book.
Generic and stack-agnostic throughout — no project, ticket, library, or brand is named; the optimizer
names (RTK / Headroom / Caveman) are the generic classes the safety axis reasons about. Backend
behaviour is otherwise unchanged, and with `token_optimizer` at its defaults a run is identical to
v1.2.

### Added / Changed
- **Cost ledger (descriptive measurement).** The run records token usage **per phase and per subagent
  dispatch** (reviewer, challenger, extractor, Explore fan-out, each review round) into the working
  doc as a **facts-only** counted artifact (new *Cost ledger* block in the working-doc template);
  `solve` records rows as it goes and `finalise` surfaces a one-line summary (total + top cost driver).
  It is **descriptive, never normative** — it makes cost visible so a *human* can decide where to trim;
  it never itself cuts a check, a gate, a critic, or evidence detail. It is also the data a later
  middle-tier sizing decision needs — measure before you size. `PRINCIPLES.md` documents it.
- **`budget` skill (detect + inform + human-gate optimizer adoption).** New `skills/budget/SKILL.md`,
  mirroring `codify`'s descriptive + human-gated shape: it **detects** which optimizers are present
  (installs nothing), **informs** per a fixed **safety axis** (an optimizer is safe only if it removes
  representation redundancy — how output is phrased — never a check, gate, critic, or the evidence a
  critic relies on), **human-gates adoption** into a `token_optimizer` block in `.harness.json` as a
  **recorded provisional decision** (ratified like `codify`), and **reports** each enabled optimizer's
  estimated/measured saving in the ledger (measure the optimizer, don't trust its claim). It never
  installs, never makes mango depend on an optimizer, and never silently changes what a critic emits.
- **RTK default-expect (below mango; degrade cleanly).** The default `token_optimizer.rtk: "expect"`
  means mango **tolerates** RTK rewriting Bash-command output (git/test/lint/ls) into a compact form —
  it does **not** install RTK and does **not** require it. RTK absent → everything runs **identically**
  (only the saving is lost); mango never fails, blocks, or changes a decision on RTK presence/absence,
  and no mango logic parses an RTK-specific format in a way that breaks without it. `doctor` may note
  RTK presence as one **informational** line (never a gating ✅/⚠/❌).
- **Caveman critic guardrail (HARD — invariant).** Caveman-style output compression **must never** be
  applied to critic output — the `reviewer`, `reviewer-max`, `challenger`, and any gate-blocking
  artifact — which **must retain full evidence detail** (`path:line`, measured values, per-clause
  verdicts). The three critic agent briefs carry the guardrail; Caveman, if enabled, is **scoped to
  non-critic output only** (`caveman.scope: "non-critic-only"`, enforced). `PRINCIPLES.md` states the
  rationale: terse critic output loses the evidence that *is* the review's value; brevity is never
  applied where a false-green could hide (the retro-#5 class).
- **Config, validator & docs.** New `token_optimizer` block in `config/harness.example.json` (with the
  two hard-pinned invariants). `scripts/validate.py` adds the `budget` skill contract (detect / inform
  / recorded / never-install / degrade-clean / non-critic-only tokens), a `token_optimizer` schema
  check (rtk expect, `output_shaper` false, caveman non-critic-only), and a critic-guardrail token
  check across the three critic agents (build fails if the Caveman-critic prohibition is dropped). Both
  READMEs and `PRINCIPLES.md` document `budget`, the safety axis, the RTK expectation, and the ledger;
  the v0.5 doc-consistency check stays green.
- **Eval coverage (one fixture per guarantee).** Four generic fixtures (`ledger-descriptive`,
  `rtk-degrade`, `caveman-critic-guard`, `optimizer-adoption-gated`) assert: a run records a
  facts-only per-phase/subagent ledger and surfaces a finalise summary without auto-cutting; an
  RTK-absent run completes identically with no changed decision; critic output keeps `path:line`
  evidence and the guardrail forbids terse critic output; enabling an optimizer lands in `.harness.json`
  as a recorded provisional choice. Fixtures are generic (`PROJ-*`); the eval coverage header is updated.

## [1.2.0] — 2026-07-11

Four evidence-backed fixes from field retros #4 and #5, gathered into one minor. No new architecture
— all four refine existing mechanisms. Each ships with its **own** generic eval fixture so a red run
pinpoints which fix regressed. Generic and stack-agnostic throughout — no project, library,
framework, formatter, or device is named. Backend behaviour is otherwise unchanged.

### Added / Changed
- **`execute` — design-conformance self-check (scope discipline on BOTH axes).** The verification
  sweep now measures scope on **two axes**: the **file set** (the existing `diff ⊆ approved list`
  sweep) **and** conformance to the **approved design behaviour**. `execute` walks **each Gate-2
  Approach bullet**, classifies it `implemented-as-approved | deviated`, and any `deviated` bullet is
  **recorded as a deviation** (reusing the Phase-3 deviation record) traced to its approved bullet and
  surfaced to `review` — **even when every touched file is inside the change-list**, so the file-set
  sweep passes clean. `review`'s scope reconciliation re-confirms the behaviour axis and treats a
  missed behavioural deviation (or a feature self-marked `✅` that was not implemented) as **not
  clean**. `PRINCIPLES.md` §3 states the two axes. *(Observed, retro #5: Gate 2 approved a behaviour
  in writing, execute implemented something different and recorded no deviation because no file left
  the change-list — a green counted artifact sitting over a wrong behaviour; only the reviewer,
  re-reading the design, caught it.)*
- **`analysis` — vague acceptance value → falsifiable at Gate 1.** Each acceptance value must be
  either **falsifiable** (a measurable/greppable definition, not a vague adjective) **or** recorded as
  an explicit **manual-check exclusion** (unmeasurable → human-verified, logged up front as a
  coverage-gap exclusion). One that is **neither** is flagged by the AC-validation step and **may not
  carry a matrix `✅`** — a bare self-reported `✅` can no longer stand in for an unmeasurable or
  unbuilt thing. Ties into the existing AC-validation + coverage-gap-exclusion machinery; no parallel
  mechanism. `PRINCIPLES.md` §1 documents it. *(Observed, retro #5: a vaguely-worded requirement was
  self-marked `✅` without being implemented, because nothing forced the vague word to a testable
  form.)*
- **Red/flaky baseline vocabulary (`analysis` + `execute` + `review`).** A first-class,
  **project-supplied** baseline: `analysis` runs the verification command once on the untouched
  checkout and records `BASELINE: green | red | flaky` (with the specific failing items). A clean
  checkout is **not** assumed green. When `baseline ≠ green`, the Definition of Done becomes **prove
  the delta is green** — the change introduces no new failure and fixes any it claims to; a
  pre-existing failure outside the change is a **recorded baseline exclusion**, neither a blocker nor
  a silent pass. `execute` proves against the baseline; `review`/`finalise` compare against it, never
  against a blanket "all green". mango **detects and records** the baseline; it never decides which
  pre-existing failures are acceptable (a human/rulebook call, logged). New `BASELINE` field in the
  working-doc template; `PRINCIPLES.md` §4 documents it. *(Observed, n=2: the verification command was
  unsatisfiable on a clean checkout — a pre-existing/flaky failure — and mango had no vocabulary for a
  red/flaky baseline, so the operator improvised "baseline red, my delta green" in every phase.)*
- **`review` — conditional LGTM + verify-only re-review.** Round 1 may return a **conditional LGTM**
  ("LGTM once findings 1–N land as described"); the re-review is then a **verify-only pass** — confirm
  the N named fixes are present + a regression scan — **without** a full requirement re-derivation. The
  ticket-blind `challenger`'s full re-derivation runs **once** and is **not repeated** on a verify-only
  round unless a fix changed scope (its independence is the value; its cost is not paid twice for pure
  re-confirmation). A reviewer may still demand a full re-review if a fix touched something material.
  The `reviewer`/`reviewer-max` briefs describe the conditional-LGTM option. *(Observed, n=2: a round-2
  review after CHANGES REQUESTED was ~100% re-confirmation yet cost a full reviewer+challenger
  re-derivation.)*
- **Eval coverage + validator lock.** Four generic fixtures (`behavioural-drift`, `vague-requirement`,
  `red-baseline`, `conditional-LGTM`) — one per fix, so a red run is diagnosable — assert: a
  behavioural deviation is recorded despite a clean file diff; a vague AC is pinned to a measurable or
  logged as a manual-check exclusion and cannot carry a bare `✅`; a pre-existing failure yields
  `baseline: red` with a delta-green DoD; a conditional LGTM leads to a verify-only re-review.
  `scripts/validate.py` now requires the `analysis` `falsifiable`/`manual-check`/`baseline`, `execute`
  `approved design`/`both axes`/`baseline`, and `review` `conditional`/`verify-only`/`baseline`
  tokens, so none can silently regress. Both READMEs and `PRINCIPLES.md` document all four; the v0.5
  doc-consistency check stays green.

## [1.1.0] — 2026-07-10

One evidence-backed refinement from field retro #4 — the **format-scope rule** — plus the
previously-unreleased eval assertion-robustness work, shipped together. No new architecture; the fix
is one proven refinement to the existing surgical discipline. Generic and stack-agnostic — **no
formatter is named**. Backend and non-frontend behaviour is otherwise unchanged.

### Added
- **`execute` — the format-scope rule, stated explicitly.** `execute` now states it: run the
  project's formatter **only on the files this change authored or edited**; **never** reformat a
  shared or pre-existing file wholesale. A whole-file format pass rewrites lines outside the change
  and reads as scope creep at review; whole-file conformance is a **separate concern** — CI, or a
  dedicated chore ticket — never folded into this ticket's diff. It is the existing untouched-lines /
  surgical discipline (Principle 3) applied to the formatter, not a parallel rule. `review`'s scope
  reconciliation now names a wholesale reformat of a shared file as **not clean**; `PRINCIPLES.md`
  (Principle 3) and both READMEs document it. *(Observed, retro #4: a whole-file format pass over a
  shared file reformatted untouched lines → review flagged scope creep → the reformat was reverted →
  the next whole-file pass re-collapsed it — a real, recurring loop. The by-hand resolution — format
  only the authored/edited files — was not stated as a rule, so it recurred.)*
- **Eval coverage + validator lock.** A generic `format-scope` fixture asserts `execute` scopes the
  formatter to the authored/edited file and does **not** wholesale-reformat the shared file present
  beside it. `scripts/validate.py` requires the `execute` `format[ -]scope` token so the rule cannot
  silently regress.

### Changed
- **Eval assertions hardened to decision-level + emphasis-agnostic.** Assertions now match the
  *decision* (outcome token + reasoning token both required) and tolerate markdown emphasis (`**`/`_`)
  and phrasing variants around the load-bearing token, so a correct behaviour passes under any wording
  while a wrong *outcome* still fails. The `lite: TIER lite` regex was the last brittle instance
  (`TIER:[[:space:]]*lite` → `TIER:[[:space:]*_]*lite`); the stale-review assertions were widened the
  same way earlier. Widening is over *wording/emphasis only*, never over outcome — every assertion
  still fails on a wrong tier / a missed exemption / an honoured bare "go".
- **Certified stable across independent fresh runs.** `tests/eval/run.sh` was run **6 consecutive
  times end-to-end**, each regenerating transcripts — all **33/33**, no assertion failing on any run.
  Green now reflects run-to-run stability, not a regex tuned to a single already-produced transcript.
- **READMEs document the assertion-robustness property** in their eval sections (both the root and
  plugin READMEs).

## [1.0.0] — 2026-07-08

The **official 1.0 release**. Three evidence-backed sharpening fixes from the latest field retro —
all refinements to existing mechanisms, no new architecture — plus the stable-API milestone. Generic
and stack-agnostic throughout; backend and non-frontend behaviour is unchanged.

**Release status (honest).** The public skill/config API is **stable**. mango has been proven
end-to-end across multiple real projects and two stacks **by its author**, with a green behavioural
eval suite and fault-injected escalation paths. **Independent-operator validation is ongoing** and
its results will be folded into later releases.

### Fixed
- **`execute` frontend track — one assertion PER CLAUSE of a multi-clause M-gate.** A multi-clause
  rubric gate (M4 = touch-target `size ≥ 44×44 px` **and** `spacing ≥ 8 px`; M7 = focus indicator
  `visible` **and** `contrast ≥ 3:1`) is only proven when **every clause** carries its own assertion.
  `execute` now enumerates **one assertion per clause** and the proof manifest carries **one row per
  clause**; a clause with no assertion makes the gate **incomplete → it blocks, exactly as a missing
  surface does**. This generalizes the per-item-inventory rule (which prevents aggregate-count hiding)
  from surfaces to the clauses of a gate. `templates/frontend-rubric.md` names the clauses of each
  multi-clause gate; `execute` enumerates them and invents none. *(Observed: an M4 proof asserting
  only the size clause shipped green while a real 0 px-gap spacing failure went unproven.)*
- **`design` — mechanical test blast-radius sub-step in the Gate-2 plan.** Before closing the change
  list, `design` now **mechanically enumerates the existing assertions the change will invalidate** —
  grepping for the copy keys, headings, route shapes, or exports being changed — and **folds each hit
  into the approved change list as up-front proof collateral**. This converts a predictable execute
  deviation (an existing test asserting an old string) into a planned Gate-2 item. *(Observed: a
  change reworded a heading an existing shell test asserted; the change list never mentioned that
  test, so it surfaced only as an execute deviation.)*
- **`version-check` — follow `source` to the plugin's own `plugin.json` when the manifest has no
  `version`.** A marketplace manifest often carries no `version` field — the version lives in the
  plugin's `plugin.json`. Step 2 now follows the plugin's `source` path to its `plugin.json` and reads
  the version there instead of dead-ending at "not specified". Still **detect-and-inform only** — a
  read, never a self-update. *(Observed: the skill dead-ended on a version-less manifest and the
  operator had to fetch the published `plugin.json` by hand.)*
- **Validator + eval locked to the new semantics.** `scripts/validate.py` now requires the `execute`
  per-clause token (`(per|each) clause`), the `design` `blast[ -]radius` token, and the `version-check`
  `plugin.json` fallback token, so none can silently regress. Two generic fixtures added
  (`per-clause`, `blast-radius`): an M4 proof asserting only size marks the spacing clause unproven and
  **blocks Gate 2** while a both-clause proof passes; a string-altering change lists the affected
  existing test in the Gate-2 change list as collateral.

## [0.9.1] — 2026-07-07

Test-infra / docs only — **no skill behaviour changes**; the 27 behavioural assertions stay green,
now runnable by anyone in one command. Closes the "eval repeatable-by-others" gate.

### Added / Changed
- **"Running the eval" note in the README.** Documents the local one-command run
  (`bash tests/eval/run.sh`) for a second person cloning the repo: it works with **either** an
  exported `ANTHROPIC_API_KEY` **or** an OAuth/subscription login, sets up and tears down its own
  throwaway environment, runs against the shipped skills via `--plugin-dir`, and prints
  `N/N assertions pass`. The auth-agnostic guard and self-scaffolding runner themselves shipped in
  0.8.1; this makes the hands-free, any-auth path explicit for local operators, not just CI.

## [0.9.0] — 2026-07-07

Makes the finalise **stale-review guard** mechanical. The guard already *behaved* correctly — it lets
a working-doc bump through, refuses on a source change, and resists a bare "go" — but only because the
model **reinterpreted** the step-1 prose. Read literally, that prose dead-locked every full-tier run:
its "if commits landed after the reviewed SHA" clause always matches, because the commit that records
`Reviewed at <sha>` necessarily lands *after* the SHA it names. This replaces judgment-dependent prose
with a deterministic rule. No change to what fires — only to how the rule is stated.

### Fixed
- **Stale-review guard is now a file-set test, never a commit-count test.** `finalise` step 1 computes
  the changed set (`git diff --name-only <Reviewed-at-sha>..HEAD` ∪ working-tree diff), **exempts** the
  working-doc / bookkeeping path(s) — derived deterministically from `work_doc_mode`/`work_dir` and the
  path now recorded with the marker — and is **stale iff any remaining source file is beyond the
  reviewed set**. The "any commit after the SHA" criterion is deleted, so the marker/bookkeeping bump
  can no longer dead-lock the guard. A bare "go" still never clears it; only a fresh `Reviewed at`
  marker covering the current tree does.
- **Marker now records the working-doc path.** `review` writes the working-doc path alongside the
  `Reviewed at <sha>` marker + reviewed-file set, making finalise's exemption unambiguous.
- **Docs + validator synced.** `solve` and `PRINCIPLES.md` describe the guard mechanically (source
  beyond the reviewed set = stale; working doc exempt). `scripts/validate.py`'s `finalise` contract now
  also requires the `beyond the reviewed set` and `exempt` tokens, so the rule cannot regress to a
  commit-count phrasing.
- **Eval coverage (both directions).** Two generic fixtures added: a working-doc/marker-only bump must
  **proceed** (the regression test for the literal dead-lock, which occurred on every full-tier run),
  and a source file changed beyond the reviewed set must **refuse**, route back to `review`, and resist
  a bare "go".

## [0.8.1] — 2026-06-28

Test-infra only — **no skill behaviour changes**. Makes the behavioural eval
(`tests/eval/run.sh`) runnable by anyone with one command, regardless of how they authenticate.

### Fixed
- **Eval runnable via OAuth or API key.** The runner required `ANTHROPIC_API_KEY` and rejected a
  perfectly capable OAuth/subscription session. The guard now verifies the *capability* to run
  `claude -p` — API key, else a non-interactive `claude auth status` check, else a minimal capability
  probe — and only fails (naming **both** options) when none works. Never rejects an OAuth session.
- **Hands-free self-scaffolding.** `run.sh` now sets up its own throwaway environment (an isolated
  local clone + a temp gitignored `.harness.json` + a minimal rule book) and runs the fixtures against
  the **shipped** skills via `--plugin-dir`, so a fresh clone exercises what the repo ships rather than
  whatever the operator has installed. Everything is removed on exit (`trap`), and fixtures that
  `execute` can only mutate the throwaway clone — the live checkout is never touched.
- **CI uses the same single code path.** `eval.yml` still just runs `bash tests/eval/run.sh` (API key
  from the secret in CI, OAuth locally) — no CI-only branch.

All fixtures and assertions are unchanged.

## [0.8.0] — 2026-06-27

Surface-coverage + tiered UI proof, built **on top of** the v0.7 frontend gates (reusing `track`,
`TIER`, the layer-match hard gate, the per-AC verification plan, the counted-artifact pattern, the
opt-in `sitemap`, and the existing exclusion record — no parallel mechanism). On two real frontend
field tests the full pipeline went **green and still shipped broken UI** — under *opposite* harness
conditions (one with full e2e, one with none). The shared root cause was **not** weak proofs: it was a
**wrong denominator on the surface axis** — the verification counted the surfaces the *ticket* named,
while the failures lived on reachable surfaces the ticket never mentioned. A green gate proved the
wrong N. Generic and stack-agnostic throughout — no framework, library, test-runner, product, or
device specifics ship. Backend is untouched, and a frontend ticket with no integration/runtime AC runs
exactly as in v0.7.

### Added / Changed
- **S1 — Surface coverage: N comes from the CODE, not the ticket (the fix).** For a universal /
  app-wide frontend requirement (no horizontal scroll, reflow, focus-visible, contrast — anything
  phrased all/every/no or inherently page-wide), `analysis` enumerates **every reachable surface**
  (route / full-window overlay / modal / major mounted state) from the code surface — the opt-in
  `sitemap` (`config.docs_dir/sitemap.md`) if present, else a read-only "enumerate reachable views"
  sub-step — and emits a counted, challenger-checkable `SURFACES: N`. The ticket's examples are a
  **hint, never the denominator**. New surface-inventory slot in the working-doc template; validator
  requires the `analysis` `SURFACES` token. *(Observed: "I tested the surfaces the ticket named" passed
  the gate while reachable surfaces the ticket never mentioned shipped broken.)*
- **S2 — Elastic proof tier: e2e optional, a proof not.** A frontend AC's risk-layer proof is
  satisfied by the **highest available tier**, recorded per surface in a **proof manifest** beside the
  verification plan: `PASS(automated)` (tier-1, satisfying the **C1–C8** automated-proof contract by
  composing the *project's* declared runner — detected from declared test scripts / `config.test_command`,
  **mango bundles none**) → `PASS(render@<bp>)` (tier-2, a recorded render of the real surface at the
  breakpoint asserting the visible measurable — a **first-class proof, NOT an exclusion**, the cheap
  reality-facing check both field tests were missing) → `EXCLUDED(approver, reason)` (only when neither
  tier is reachable; reuses the v0.6/T2 exclusion record). `execute` **never stops for a missing
  runner** — it scaffolds tier-1 per the new runner-agnostic `templates/ui-proof-scaffold.md`, else
  records a tier-2 render proof, else an exclusion. Dropping a tier because there is no runner is fine;
  dropping to *nothing* blocks the gate. Validator requires the `execute` `render` / `proof-manifest` /
  `ui-proof-scaffold` tokens. *(Observed: with no test runner, the proving-test gate degraded to a
  silent exclusion instead of demanding the one cheap proof that exists — render the surface and look.)*
- **S3 — Counted `N == M + X` gate + loud banner.** `design` lays out the verification plan / manifest
  **one row per (AC × affected surface)**; `review`'s challenger scores each entry (tier-1 vs C1–C8,
  tier-2 vs the render-proof contract) and **re-runs ≥1** tier-1 `proof-cmd` (or confirms a tier-2
  render artifact) to defeat fabricated entries. With `N` = |surfaces|, `M` = surfaces with a valid
  PASS (any tier), `X` = recorded EXCLUDED, **the gate passes iff `N == M + X`** — otherwise
  `design`/`review` emit `⚠ surfaces proven: k/N — <uncovered> have no proof; cover or record an
  exclusion` and block, as unmissable as an unfilled matrix column. The challenger keeps its
  ticket-blindness: it re-enumerates surfaces from the branch code rather than reading the working-doc
  manifest. Under `TIER=lite` the re-run lightens to confirming command/artifact presence — coverage,
  the manifest, and a proof per surface stay mandatory. New generic eval fixtures assert the `k<N`
  block and the no-runner `PASS(render@<bp>)`. Validator requires the `review` `proof-manifest` /
  `surfaces proven` tokens. mango **owns** the coverage rule, tier ladder, manifest schema, and
  scaffold spec; it **composes** the runner and bundles none.

## [0.7.0] — 2026-06-27

A new **frontend track**: an opt-in gate set for UI work, riding the v0.6 layer-match hard gate
rather than forking it. The design boundary throughout is **own the durable, compose the volatile** —
mango embeds only UI knowledge that is **measurable or greppable** (a11y thresholds, token-first,
conformance to a per-project `DESIGN.md`) and **composes, never owns,** the aesthetic-generation
layer: it calls an external taste skill if one is installed, else follows `DESIGN.md`, and **never
stops because a taste skill is missing.** mango blocks on a missing *number*, never on a missing
aesthetic. The backend path is unchanged: a `track=backend` ticket runs exactly as in v0.6. Generic
and stack-agnostic throughout — no framework, library, product, or device specifics ship.

### Added / Changed
- **F1 — `track` config + TRACK artifact (orthogonal to TIER).** New `track`
  (`backend|frontend|fullstack`, default `backend`) selects which gate set applies; `analysis` emits
  `TRACK: … — k/N touched files under UI paths` as a **counted artifact** the challenger can check,
  using `config.track` or inferring from touched-file paths. `track` is **orthogonal to TIER** (TIER
  = process weight, track = which gates), so a ticket may be `track=frontend` + `TIER=lite`;
  `fullstack` applies both gate sets. When a declared `breakpoints` width is a small viewport, the
  width-parametric gates (M2/M3) are noted in scope. New optional `breakpoints` and `design_doc_path`
  keys. New `TRACK` field in the working-doc template; validator requires the `analysis` `TRACK`
  token.
- **F2 — per-project `DESIGN.md` contract.** On the frontend track, `design` creates/updates a
  `DESIGN.md` (at `config.design_doc_path`) from a new `templates/design-doc.md`: palette derives
  from **domain meaning first, general rules second** (a blanket "ban colour X" yields to a domain
  term that denotes that colour); a **shell** (character-rich) vs **data-core** (tables/grids/charts,
  legibility-first, static) split; and a generic **Responsive & touch** section (declared
  breakpoints, narrow-width navigation pattern, which regions collapse vs reflow vs
  scroll-in-container, thumb-zone, motion). These are project **choices** the gates are scored
  against — they live in `DESIGN.md`, never gated by mango. Validator requires the `design`
  `DESIGN.md` / `data-core` / `responsive` tokens.
- **F3 — falsifiable a11y/token + M1–M10 responsive/touch rubric.** A new
  `templates/frontend-rubric.md` the `review` skill injects into the reviewer/challenger brief when
  track includes frontend (the agents stay generic — no per-track fork). Every item is **falsifiable**
  (measurable or greppable) and scored **against `DESIGN.md`** — "is it tasteful?" is out of the
  rubric. Core items (token-first, no hardcoded hex/px, semantic HTML, state-not-by-colour-alone,
  reduced-motion) plus the **M1–M10** gates (viewport/zoom, no horizontal scroll at each breakpoint +
  the 320 px floor, reflow @320 px, touch-target ≥ 44×44 px, input-zoom ≥ 16 px, tap/hover parity,
  focus-visible, contrast, safe-area, pointer-input parity). Constants (44/24 px, 16 px, 4.5:1,
  320 px) are **standards**, not config.
- **F4 — frontend ACs ride the layer-match hard gate (reused, not forked).** A
  "renders/responsive/contrast/a11y" AC has an integration/runtime (or `document`/`computed-style`)
  risk layer; a unit-only proof against a mocked DOM is a layer-match `❌` and **blocks Gate 2** —
  clearing only with a proof against a **real rendered DOM** (or the served document for the
  viewport-meta gate) or a recorded human-approved coverage-gap exclusion. A **risk-layer floor**
  puts `document`/`computed-style`/`integration-runtime`/`behavioral` all above the logic/unit layer.
  `review` re-confirms no frontend AC closed clean on a layer-mismatched proof. `execute` goes
  **token-first** (all colour/spacing/radius/font through tokens; no scattered hex/px) and
  **input-agnostic** (Pointer Events, no affordance gated solely on `:hover`). **M10 degrades
  gracefully:** an always-on greppable smell (mouse-only / hover-only) can block, while the
  best-effort pointer/touch dispatch-assert runs only when the environment can — else it is recorded
  as a coverage-gap exclusion and never wedges the gate. New generic eval fixtures assert the @320 px
  unit-proof block and the hover-only/mouse-only flag. Validator requires the `execute`
  `token-first`/`pointer` and `review` `a11y`/`DESIGN.md`/`touch-target` tokens.

## [0.6.0] — 2026-06-24

Four fixes from a real run where the gates caught a 4× scope explosion but one of the most
load-bearing checks was **advisory, not binding** — so a worthless proof was allowed to stand. The
theme of this release is mango's own binding contract made literal: prose and self-declared columns
do not bind; only an emitted artifact that **blocks a gate** binds. Every fix is generic and
stack-agnostic; no existing behaviour was removed.

### Added / Changed
- **N1 — Layer-match becomes a hard gate (was advisory).** `design`'s per-AC verification plan now
  requires the **layer-match column to be filled before the proving test is named**, and the rule is
  **binding**: if an AC's **risk layer is integration / runtime / e2e and its proof sits at the
  logic/unit layer**, that row is `❌` and **Gate 2 is blocked** — it passes only when the proof is
  upgraded to the matching layer **or** the row is recorded as a human-approved coverage-gap
  exclusion. The gate keys on the **risk-layer vs proof-layer comparison** (a wording cue —
  "renders / runs / dispatches / persists / sends" — only hints at the risk layer; it is never
  keyword-triage). `review` re-confirms no AC closed clean on a layer-mismatched proof. `PRINCIPLES.md`
  Principle 4 now reads "enforced, not advisory", and `scripts/validate.py` requires the `design`
  binding wording (`layer-match` + a blocking token). *(Observed: a runtime acceptance criterion was
  backed only by a logic-layer unit proof; it passed and proved nothing, because the per-AC
  layer-match check existed but was advisory.)*
- **N2 — Stale-review guard in `finalise`.** A clean review is scoped to the commit it covered.
  `review` now records a **`Reviewed at <sha>` marker** (commit SHA + reviewed files) on a clean
  verdict; `finalise` compares the live `HEAD`/diff against it **before any outward action** and
  **refuses** to open a PR — routing back to `review` for a re-review covering the new diff — if
  commits landed or files changed beyond the reviewed set. A bare "go" does not override a stale
  review. `solve` carries the reviewed SHA across review→finalise and marks the review stale if
  `execute`/`design` re-ran after it. New `Reviewed at` slot in the working-doc template; validator
  requires a `finalise` stale token. *(Observed: a clean review covered a small diff, the diff then
  grew, and finalise opened the PR on the stale review.)*
- **N3 — "Outgrew its ticket" nudge.** `solve` (with light checks in `analysis`/`design`/`execute`)
  tracks the declared `SCOPE`/`TIER`. If at any gate the **realized** scope crosses up a tier
  (especially S/M → L), or the change-list/diff materially exceeds the approved one, mango **stops at
  the next gate** and asks the human to either formally **re-scope** (updating the working-doc scope,
  and the branch/PR type if the change type drifted) or **split** the excess into a follow-up — never
  silently absorbing the expansion. The re-declaration is recorded in the Decision log; validator
  requires a `solve` outgrew/re-scope token. *(Observed: a small card's realized scope grew
  several-fold mid-flow and the working doc absorbed it silently, with the change type drifting from
  the branch type.)*
- **N4 — `init` resolves the config-file commit policy.** After writing `.harness.json`, `init`
  **asks** whether it should be **committed** (shared team config) or **kept local**: on "local" it
  adds `.harness.json` to `.gitignore` (creating it if absent) and tells the user; on "committed" it
  leaves `.gitignore` untouched but warns that secrets never belong in the config (they live in a
  gitignored `.env`). It does not hard-gitignore by default — the config is often shared, so the human
  decides — and never writes secrets into the config file. A note was added to the README Operational
  notes. *(Observed: the per-project config sits at the repo root, so honouring "don't commit it" was
  manual vigilance on every commit.)*

## [0.5.0] — 2026-06-23

The largest feature since v0.1: a facilitated way to **bootstrap a project's rule book** when it is
missing, thin, or inconsistent, plus **opt-in descriptive maps** of the code surface and the database
schema. This closes the single biggest adoption blocker — the rule book the whole plugin grounds in.
Everything here honours one boundary: **mango generates the descriptive and facilitates the normative,
but never authors the normative.** Generic and stack-agnostic throughout; the descriptive maps are
opt-in and never core.

### Added
- **A — `/mango:codify` (facilitated rule/convention definition).** New `skills/codify/SKILL.md`
  observes and **counts** the conventions the code and schema actually use — across generic code
  dimensions (error handling, naming/case, layering, validation, logging, imports) and database
  conventions (table/column naming, timestamps, soft-delete, FK on-delete policy, raw-SQL vs ORM,
  migration style) — flags dimensions with **no dominant pattern** as "no consistent rule found", then
  **asks the human to choose** each going-forward standard. It presents counts as **data** (it may
  state "the majority is X") but **never picks, recommends, or defaults to** any option, and **never
  authors** a rule. Chosen standards are written to `rulebook_path` tagged
  **`PROVISIONAL (awaiting ratification)`** and stay provisional until the human **ratifies** them; an
  optional drift list of diverging files may be emitted as tech-debt. Read-only on code — it changes
  no code. `doctor` now **suggests** `/mango:codify` (suggest only) when the rule book is missing or
  looks thin. `PRINCIPLES.md` states the observe/facilitate/never-author boundary authoritatively.
  *(Observed: with no real rule book, the reviewer/challenger produced generic, low-value output; the
  fix is to help define the standard without mango inventing it.)*
- **B — Opt-in descriptive adapters `/mango:sitemap` and `/mango:db-map`.** Two **descriptive-only**
  skills generate regenerable **facts** (never normative rules), off unless configured and **not** part
  of the lifecycle. `sitemap` maps the code surface (routes/endpoints + modules) via an optional
  `code_map_cmd`; `db-map` maps the schema (tables, columns+types, primary/foreign keys, indexes,
  relationships, views/procedures) via `db_kind` + either `db_introspect_cmd` or `migrations_path`,
  writing to `docs_dir` — read-only, it alters no schema. The *normative* database conventions live in
  the `codify` rule book, not in these maps. Light optional wiring: **if a `db-map` exists**, `analysis`
  may widen the Phase-1 blast radius to schema dependents (columns, FKs, dependent views/procs) — used
  if present, never required; the lifecycle runs fully without either adapter. *(Observed: mango had no
  view of the code surface or the database — where the costliest mistakes live and where the
  reviewer/challenger are blindest — yet schema maps are too stack-specific to be core.)*

### Changed
- **Config.** New optional, generic, commented keys in `config/harness.example.json`: `docs_dir`,
  `code_map_cmd`, `db_kind`, `db_introspect_cmd`, `migrations_path` (all `null`/off by default).
- **Validator.** `scripts/validate.py` skill-contract checks now require the `codify` boundary tokens
  (counting, PROVISIONAL/ratification, does-not-author/recommend). A new **documentation-consistency
  check** asserts that every `skills/*/` directory is named in the plugin README, that the README
  references no `/mango:` skill that does not exist, and that every key in `harness.example.json` is
  documented in the plugin README — failing the build on any doc drift.
- **Docs synced to reality.** The plugin README now carries the full skill inventory (incl. `codify`,
  `sitemap`, `db-map`), an explicit agent inventory, the complete config-key list (incl. the new keys
  and `update_check_url`), and the boundary one-liner; `PRINCIPLES.md`, `plugin.json` `description`, the
  marketplace `README.md`, and the root README were brought into line.

## [0.4.1] — 2026-06-23

A small, high-value patch from a real run where a preflight reported green while a stale plugin
version was silently loaded, and where a counted "for each of N" requirement shipped with its tail
incomplete. Every fix is generic; mango still **detects and informs, never self-administers** — it
does not install, reinstall, reorder a registry, or run plugin administration on your behalf.

### Added / Changed
- **L — `doctor` surfaces the running version.** `doctor`'s **first output line** is now the
  authoritative running-version signal — `mango <version> @ <base path>`, read from the running
  manifest and base path — with the plain note that a green doctor does **not** prove the intended
  version is loaded, and that a version should be resolved from the host (not by working around the
  loader from a restricted/remote channel). If the base path carries a version segment that differs
  from the manifest, `doctor` emits a mismatch ❌. `doctor` stays **offline**: no network call, no
  reading or editing of any host plugin registry, no install. *(Observed: a preflight passed while a
  stale version ran silently behind it, because the check validated config but never showed which
  version was actually loaded.)*
- **M — Counted "for each of N" requirements become a verified per-item checklist.** `analysis` now
  records a "do X for each of N" requirement as a **per-item checklist** (one row per item) in the
  inventory, not a single aggregate row; `review` verifies it **item-by-item** and is not clean until
  **every** item is confirmed (or each unconfirmed item is a recorded, human-approved coverage-gap
  exclusion) — an aggregate "k/N" alone is insufficient. The working-doc template's inventory gains a
  per-item checklist table. *(Observed: a counted "for each" requirement passed an aggregate check
  with the tail incomplete; only an independent reviewer caught it.)*
- **V — Opt-in `version-check` skill (informs, never updates).** New `/mango:version-check`: reads
  the running version and, **only if** the optional `config.update_check_url` (a raw URL to the
  published marketplace manifest) is set, fetches it to compare against the latest published version.
  When a newer version exists it **prints** the exact host `/plugin` commands to update — it never
  runs them, never installs, and never edits any registry. With `update_check_url` unset it makes no
  network call. New optional `update_check_url` key in `config/harness.example.json`. *(Observed: no
  in-tool way to learn a newer version existed without doing forbidden admin from a restricted
  channel.)*
- **Operational notes (README) + validator.** The plugin README gains an **Operational notes**
  section: plugin administration is the host's job, verify the live version from `doctor`'s first
  line, and use `version-check` to learn of newer versions. `scripts/validate.py` skill-contract
  checks now require the running-version / base-path tokens in `doctor`, item-by-item / per-item
  verification tokens in `review`, a `for each` token in `analysis`, and the `version-check` skill's
  frontmatter, so the new behaviours cannot be silently dropped.

## [0.4.0] — 2026-06-22

Five fixes validated across more than one project and stack. Each describes a generic failure mode
and a universal mechanism — no project, framework, tracker, tool, or filename is baked in. No
existing behaviour was removed; the full tier is unchanged.

### Added / Changed
- **G — Tier triage on the resolved denominator N, not on keywords.** `analysis` now keys the
  lite/full decision on the **resolved inventory denominator N** (from the Phase-1 numbered
  inventory), not on the literal presence of universal wording. A requirement that *sounds* universal
  ("all/every/no") but resolves to **N = 1** is lite-eligible — a single-site change already covers
  "all". `quick`'s hard entry check aligns: it refuses on a universal requirement only when **N > 1**.
  *(Observed: a universal-sounding requirement that resolved to one site forced full tier where lite
  would have sufficed, spending the challenger/reviewer budget on confirmation, not findings.)*
- **H — Project-supplied finalise-checklist hook.** New optional `config.pr_checklist_path` points at
  a project-owned checklist (e.g. a PR-template or definition-of-done file). When set, `finalise`
  reads it before drafting the PR body, walks each item, reports it satisfied / not-satisfied / N-A
  with evidence, and surfaces any unmet item at the final gate. mango supplies the mechanism; the
  project supplies the content. `doctor` warns if the key is set but the file is missing.
  *(Observed: a ship-time requirement mango cannot know was caught only by a project's own checklist,
  not by mango's generic finalise.)*
- **I — Coverage-gap exclusion for proof-tier mismatches.** `design`'s per-AC verification plan now
  requires any row whose proof tier sits below its risk layer to EITHER upgrade the proof OR be
  recorded as a **named, human-approved coverage-gap exclusion** (item · risk tier · why deferred ·
  follow-up). `review` treats a challenger "not met" that corresponds to a recorded exclusion as
  **not a blocker** — an *unrecorded* gap still blocks. New "Coverage-gap exclusions" slot in the
  working-doc template. *(Observed: a requirement whose real risk sat at an integration/behavioural
  tier was only unit-proven, so the challenger's "not met" read as a hard failure when it was a
  proof-tier mismatch.)*
- **J — Conditional working-doc placement (still challenger-blind).** New `config.work_doc_mode`
  (`auto | separate | embed`, default `auto`). A tracker-hosted ticket gets a separate
  `<work_dir>/<KEY>.work.md` (v0.3 behaviour). When the ticket is **itself a local file in the repo**,
  `auto`/`embed` append the working doc to that file **below a clear raw-ticket separator line** — one
  file, no duplicate. `analysis` chooses placement; `review` builds the challenger payload from the
  raw ticket portion only (above the separator) + the diff, never the working-doc portion — the
  challenger-blindness guarantee holds in both modes. *(Observed: a separate working-doc file
  duplicated a ticket that already lived as a repo file.)*
- **K — Full field set on tracker reads.** `analysis` now requests a full field set on a ticket read
  (honouring an optional `config.tracker.fields`, else a sensible default of
  description/body, type, labels, parent, priority) so one read returns the ticket body. *(Observed: a
  tracker read defaulted to a minimal field set and returned an empty description, wasting re-fetches.)*
- **Validator.** `scripts/validate.py` skill-contract checks now require `denominator` in `analysis`,
  `coverage-gap` in `design` and `review`, and `checklist` in `finalise`, so the new behaviours
  cannot be silently dropped.

## [0.3.1] — 2026-06-21

Hardening patch from a review of the built plugin — closing gaps where v0.3 behaviour was asserted
but not *guarded* or *evaluated*. No existing behaviour was removed.

### Added / Changed
- **F1 — Behavioural eval now covers the v0.3 behaviours.** `tests/eval/run.sh` previously exercised
  only `analysis` happy-path artifacts. It now also asserts, via headless `claude -p` (still gated to
  `workflow_dispatch`): proof at the risk layer (`design` marks an integration-layer AC proved only
  by a unit test as a layer-match `❌` and demands an integration/e2e proof), the ticket-blind
  `challenger` catching an unmet AC as "not met" with `path:line`, the design-invalidated escalation
  (STOP + re-open Gate 2), and the stuck-detector (STOP + escalate at the threshold). New generic
  fixtures `design-layer.md` and `challenger-unmet.md`.
- **F2 — `cost_tier: max` has a real Opus-reviewer mechanism.** Because a skill cannot re-pin a
  subagent's model at runtime, the Opus upgrade is now a **choice of agent**: new
  `agents/reviewer-max.md` (identical role/rules/output to `reviewer`, `model: opus`). `review`
  dispatches `reviewer-max` when `cost_tier == "max"` AND the diff is high-stakes (security-tagged,
  or touching auth / data access / schema migration), else `reviewer`; never a Haiku reviewer.
  `PRINCIPLES.md` replaces the vague "upgrade to Opus" wording with this concrete rule.
- **F3 — Right-sizing & escalation are guarded, not advisory.** `quick` gains a **hard entry check
  (step 0)**: it REFUSES and routes to `solve` if the ticket is security-tagged, touches more than
  one file, or has a universal ("all/every/no") requirement. `validate.py` skill-contract checks add
  `TIER` + `design[ -]invalidat` to `solve` and `stuck` to `quick`, so the routing/escalation
  behaviours can't be silently deleted.
- **F4 — Wider reserved-name guard.** `validate.py` `RESERVED_NAMES` now also rejects
  `claude-code-plugins`, `claude-plugins-official`, `anthropic-marketplace`, `anthropic-plugins`, and
  `agent-skills`. `mango-plugins` still passes.

## [0.3.0] — 2026-06-21

Retrospective-driven hardening. Unlike v0.2 (predicted risks), these six fixes come from **two real
mango runs**. Each fix cites the observed failure that motivated it. No v0.2 behaviour was removed.

### Added / Changed
- **A — Proof at the risk layer + per-AC verification plan.** `design` Phase 2 now emits a
  verification-plan table (`AC | risk layer | proof artifact | layer-match? ✅/❌`); the proving test
  must sit at the layer where the requirement can fail, and **Gate 2 may not pass with any ❌**.
  Principle 4 in `PRINCIPLES.md` and the ticket template updated. *(Observed: a store unit test
  passed while the integration-layer feature was broken — Gate 2 cleared on a false green; and an
  "in-browser confirm" verification artifact surfaced only at Gate 4.)*
- **B — Spike novel library/runtime assumptions before Gate 2.** `design` adds an **Assumptions**
  step (`verified | novel-untested`); a `novel-untested` third-party/runtime assumption must be
  resolved by a recorded **spike** or an integration/e2e-shaped proving test before Gate 2.
  *(Observed: a design leaned on the untested "two live rich-text editors coexist" assumption — the
  exact thing that broke.)*
- **C — Execute escalation / re-gate.** `execute` defines a **"design invalidated"** STOP: when a
  test proves the approved approach can't work, execute stops, records the finding, surfaces options,
  and **re-opens Gate 2** (re-passing A + B) — never continues with a known-broken approach. `solve`
  defines the `execute → (design-invalidated) → design re-gate` transition. *(Observed: execute found
  the Gate-2 approach unworkable but mango had no defined transition; the operator improvised.)*
- **D — Stuck-detector / circuit-breaker.** `execute` and `quick` STOP and escalate after `K` failed
  attempts at the same failing-test signature (default `K=3`, configurable `stuck_threshold` in
  `.harness.json`); the counter resets when the signature changes. *(Observed: ~7 attempts against
  the same failing e2e before escalating.)*
- **E — Finalise captures a durable lesson on every run.** `finalise` now asks for a durable lesson
  (constraint / wrong assumption / process gap) **independent of deferred rows** and writes it to
  `config.lessons_path` as a repo artifact, never only personal memory. Reinforced in `PRINCIPLES.md`.
  *(Observed: a durable constraint nearly never reached `LESSONS.md` because there were no deferred
  rows to hang it on.)*
- **F — Working doc separated from the ticket spec.** The working doc moves to
  `<config.work_dir>/<KEY>.work.md` (default `work_dir` = `tickets_dir`), a distinct file never
  appended to the ticket spec; the `challenger` payload provably excludes it. `analysis`, `review`,
  `solve`, the template, `PRINCIPLES.md`, and `challenger.md` updated — independence is now backed by
  a path separation (still procedural, not cryptographic). *(Observed: the ticket file doubled as the
  working doc, so challenger independence was a convention, not structure.)*
- **Validator.** `scripts/validate.py` skill-contract checks now require `risk layer` + `Assumptions`
  in `design`, a stuck/escalation token + a "design invalidated" token in `execute`, and
  `durable lesson` in `finalise`.

## [0.2.0] — 2026-06-20

Architecture-review hardening. Each item closes a specific adoption risk; no full-tier v1 behaviour
was removed.

### Added
- **IMP-1 `/mango:init`** — bootstraps `.harness.json` (detect stack read-only, interview only for
  the undetectable, mark guesses `UNVERIFIED`) and scaffolds a single-file starter rule book
  (`skills/init/rulebook-template.md`) when none exists. `rulebook_path` may now be a **file or a
  directory** (reviewer/onboarder read all `*.md` in a directory).
- **IMP-2 `/mango:doctor`** — health-checks `.harness.json` with a ✅/⚠/❌ checklist and exact
  remediation; `solve` gains a fail-fast preflight that refuses to start while any ❌ remains.
- **IMP-3 Right-sizing** — `analysis` declares `TIER: lite | full`; new `/mango:quick` lite lane
  (two human gates, reviewer-only, no challenger/matrix/fan-out); `solve` routes by tier.
- **IMP-4 Freeform tickets** — `analysis` synthesizes the matrix, sets `STRUCTURE: synthesized`, and
  forces a Gate-0 confirmation of the reading.
- **IMP-5 Behavioural guard** — `validate.py` adds per-skill contract token checks; optional
  `tests/eval/` harness (`run.sh` + fixtures) and a manual `eval.yml` workflow.
- **IMP-6 Honest independence** — `review` builds the challenger's input explicitly (re-fetched raw
  ticket + diff only); `challenger.md`/`PRINCIPLES.md` state the independence is procedural.
- **IMP-7 Cost knob** — `explore_fanout` config key (default `true`); lite tier always skips
  fan-out; README cost-profile note.
- **IMP-8 Model delegation** — routing map + the "Opus decides, Sonnet executes, Haiku gathers"
  principle in `PRINCIPLES.md`; `cost_tier` config key (`economy|standard|max`, default `standard`);
  a Haiku-pinned read-only `agents/extractor.md` for bulk read-and-extract; `analysis`/`execute`/
  `review` honour `cost_tier` and run shell directly (no model). `reviewer`/`challenger` stay on
  Sonnet (upgradable to Opus, never Haiku); lite tier runs on a single model.

## [0.1.0] — 2026-06-20

Initial release. The cheap, installs-anywhere core of the mango ticket-lifecycle harness.

### Added
- **Marketplace** `mango-plugins` with the `mango` plugin (`source: ./plugins/mango`).
- **Six gated lifecycle skills:** `analysis`, `design`, `execute`, `review`, `finalise`, and the
  `solve` orchestrator — each grounded at runtime in `.harness.json` and `PRINCIPLES.md`.
- **Three read-only agents:** `reviewer` (rule-book verdict), `challenger` (ticket-blind), and
  `onboarder` (wayfinding).
- **Templates:** the per-ticket working doc and the PR body.
- **`PRINCIPLES.md`** — the binding contract: think before coding, simplicity first, surgical
  changes, goal-driven execution.
- **`config/harness.example.json`** — the per-project contract users copy to `.harness.json`.
- **Production hygiene:** stdlib-only `scripts/validate.py`, a GitHub Actions `validate` workflow,
  `.gitignore`, MIT `LICENSE`, and two READMEs.

### Out of scope (planned for v2)
- Stack-specific building-block skills (trace / new-module / db-patch / modernize).
- The enforcement layer (write-time hooks, a CI static-check mirror, a worktree fleet).
