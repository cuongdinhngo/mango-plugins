# Contributing to mango-plugins

This repo is a Claude Code **marketplace** whose root *is* the marketplace; the `mango` plugin lives
in [`plugins/mango/`](./plugins/mango). This doc covers developing, validating, and publishing it.
For using mango, see the [marketplace README](./README.md) and the
[plugin README](./plugins/mango/README.md).

## Validate locally

The required gate is deterministic, stdlib-only, and needs no network or auth:

```
python3 scripts/validate.py
```

On Windows, `python3` may be the Microsoft Store stub rather than an interpreter; use `py -3` (or
`python`) for every command in this doc.

The **envelope scripts** (`plugins/mango/scripts/` — `RUN CONTRACT`, `RECONCILE`, `BUDGET`, `CHECK-LINES`) carry their
own suite, equally deterministic and equally free. Run it after touching any of them:

```
python3 tests/envelope/test_envelope.py
```

Every git test inside it builds its own throwaway repo under `tempfile`; the live checkout is never
touched. The smoke guard runs it too, so it cannot rot unnoticed. The scripts always write UTF-8,
whatever the console's code page; `TestConsoleEncoding` runs them under a forced cp1252 console to keep
it that way.

`scripts/validate.py` runs structural checks plus per-skill contract tokens (it fails if a skill loses
its load-bearing artifact). CI (`.github/workflows/validate.yml`, on every push/PR) runs the same script and the envelope suite on
Linux, the envelope suite again on Windows with the console at its default code page and on macOS, then
`claude plugin validate ./plugins/mango --strict` and `claude plugin validate . --strict` as a
**best-effort, non-blocking** step.

## Skills are directive-only — put the "why" in the CHANGELOG, not the skill

Skill text is **runtime-loaded and IS behaviour** (prose-IS-behaviour), so every token of a `SKILL.md`
is paid on every ticket run. A `SKILL.md` therefore carries **directives only** — no rationale, no
"observed failure" war-stories, no historical justification. When a field lesson motivates a new rule:

- the **RULE** goes in the skill;
- the **REASON** goes in `plugins/mango/CHANGELOG.md`, and the incident itself (if a future maintainer
  needs it) in `plugins/mango/RATIONALE.md` — a file **no skill loads at runtime**.

The binding contract for this is `plugins/mango/principles/authoring.md` — **read it before editing any
`SKILL.md`.** It is the one companion with no runtime point of use: it governs mango's maintainer, never a
ticket run, which is exactly why it does not belong in the always-loaded `PRINCIPLES.md` core.

`scripts/validate.py` enforces this (`validate_no_rationale_in_skills`): the build fails if a rationale
marker (`observed failure`, `field-observed`, `exists because`, `the reason …`, `historically`,
`war-story`, `retro-#N`) appears in any `plugins/mango/skills/*/SKILL.md`, and fails again if a skill
ever references `RATIONALE.md` (which would put the why back on the runtime path). See `PRINCIPLES.md`
→ *Skills are directive-only*.

**Trimming a skill is a behaviour change unless the removed text is provably non-behavioural.** The
test for any candidate cut: *"if I delete this, does any instruction, gate, condition, count, format,
or escalation disappear?"* If yes or unsure — **keep it**.

## One named companion tool: code-atlas

mango names exactly **one** external tool, **code-atlas** (a code-graph MCP server). Setup (`init`,
`doctor`) may recommend it, and a skill may use it where that skill says so. Every other tool reaches
mango through the project's `.harness.json`. A change that adds a code-atlas use must keep three
limits:

1. **mango runs fully without it.** The skill that uses it carries its own directive for the case
   where it is not installed, has no index, or the project turned it off: record one line that the
   code graph was not available, then proceed as without it. Never a ❌, never a blocked gate.
2. **It answers; it never rules.** A graph answer is evidence, cited like a grep hit (tool, symbol,
   `path:line`). It never sets, changes or ratifies a project rule.
3. **Fixtures stay generic.** No fixture depends on a real repository; a fixture that needs a graph
   ships its own sample.

## Per-skill smoke guard

mango has **no behavioural regression suite**; the 126-job suite was retired in 1.16.0. What remains is
a per-skill smoke guard (`tests/eval/run.sh`): **twenty-three fixtures**, one per behaviour so a red run is
diagnosable, each mapped in `FIXTURE_SKILLS` to the skill it exercises. It drives the model over an
injected ticket state and asserts the decision the skill is meant to make. The fixture list, the skill
each covers and the last full run are in [`tests/eval/README.md`](./tests/eval/README.md) — the single
source; it is not repeated here.

It costs tokens, so CI runs it only via the manual `eval.yml` workflow (`workflow_dispatch`, needs the
`ANTHROPIC_API_KEY` secret). Run it yourself with one command from a fresh clone:

```
bash tests/eval/run.sh
```

**Commit before you run it.** The fixtures execute against a `git clone` of this repo, i.e. **HEAD** —
an uncommitted skill edit is not in the sandbox, so a fixture for it fails against the old shipped text.
Commit locally first (pushing stays a separate, approved step), then run the guard and amend if needed.

It works with **either** an exported `ANTHROPIC_API_KEY` **or** an OAuth/subscription login
(`claude /login`) — the guard verifies the *capability* to run `claude -p`, not a specific credential.
The script sets up its own throwaway environment (an isolated clone + a temp `.harness.json` + a
minimal rule book), runs the fixtures against the **shipped** skills via `--plugin-dir`, and tears it
all down on exit — your working tree is never touched. It prints the `PASS`/`FAIL` lines and a final
`N/N assertions pass`, exiting non-zero on any failure.

Assertions match at the **decision level** and are **emphasis-agnostic** (tolerant of markdown and
phrasing variants around the load-bearing token), so a green result reflects stability across
independent fresh runs, not a regex tuned to one transcript.

**It dispatches in parallel.** `--workers N` (default a safe value; `--workers 1` is the sequential
debugging mode) runs the fixtures concurrently, each worker in
**its own throwaway clone** with **its own per-job `.harness.json`** — so a fixture that branches and
commits, or one that repoints `test_command`, cannot affect another in flight. A worker also **resets
its clone to the provisioned baseline before every job**, because one worker runs many jobs in one tree
and job N's work doc, lessons file or stray branch would otherwise falsify the *premise* of job N+1 —
an intermittent red that looks behavioural and is not. Each job's clean start is a counted assertion.
Assertions are still judged in script order, so the output reads like a sequential run. See
[`tests/eval/README.md`](./tests/eval/README.md) for the two-pass structure and the isolation guards.

**When to run it.** On an edit under `skills/`, `agents/`, `principles/` or `templates/` — not on a
version bump. Select the fixtures mapped to the skill you edited, with an **anchored** regex:

```bash
bash tests/eval/run.sh --only '^(refine-want-unattended-stops)$'   # 1 dispatch, well under $1.50
bash tests/eval/run.sh                                            # all twenty-three, ~23 dispatches
```

**Anchor the selector.** An unanchored `--only` once matched a scenario inside a fixture name and
reported success on a job nobody meant to run.

**There is no whole-suite bar, because there is no suite.** The guard reports that the selected
fixtures passed just now. It does not detect cross-skill regressions and it does not cover `RETIRE:`.
Do not describe a green guard as "the eval is green". A **new** assertion still has to hold at the
decision level across **3× fresh** runs before it counts, and is widened over wording or emphasis but
**never over outcome** — that convention did not change with the retirement.

The eval also runs a post-run **safety guard**: because every fixture executes inside a throwaway clone,
the guard asserts the **live checkout** is untouched afterwards (HEAD on `main`, no stray `PROJ-*` branch,
no leftover work doc), and it is self-tested against an injected leak so it can never pass vacuously.

## Publish

For a fresh fork or a new marketplace of your own:

1. Create the GitHub repo under your account.
2. `git remote add origin git@github.com:<user>/<repo>.git`
3. `git push -u origin main`
4. Users install with `/plugin marketplace add <user>/<repo>` then `/plugin install mango@<repo>`.

### `main` is the release channel

**`main` is the release channel.** What users may rely on between versions — semver, deprecation,
batching — is in [`docs/STABILITY.md`](./docs/STABILITY.md). Once mango is listed in the community marketplace, the catalog pins a
commit SHA and CI advances that pin on every push. Anything merged to `main` reaches users without
further review. Merge only when `main` is in a shippable state. The nightly catalog sync delays when a
commit *appears*; it is not a second review gate.

This **replaces** the bar that left with the behavioural eval suite in 1.16.0 — *"never push a version
whose eval is not green"*. That rule worked because a suite stood between `main` and a release. With no
suite, and with the pin advancing on every push, the shippable-state judgement moves to the merge
itself: the deterministic gates (`python3 scripts/validate.py`, `python3 tests/envelope/test_envelope.py`,
`claude plugin validate ./plugins/mango --strict`) must be green on the commit you merge, and the
per-skill smoke guard must have been run for any skill the change edited. The reason the old rule
existed — *nothing reaches a user unproven* — is unchanged; only the place it is enforced has moved.

### Release checklist

Every release touches four places. The first three are validator-enforced; the last is only partly
enforced, so it is the one that silently goes stale — check it by hand:

1. **`plugins/mango/.claude-plugin/plugin.json`** — bump `version` (semver; enforced).
2. **`plugins/mango/CHANGELOG.md`** — add a `## [<version>]` entry. It ships *inside* the plugin,
   alongside `plugin.json` / `README.md`; `scripts/validate.py` fails if the entry is missing.
3. **Root `README.md` version badge and pin example** — `![version](…/badge/version-<version>-blue)`
   and `/plugin marketplace add cuongdinhngo/mango-plugins#v<version>` under *Pinning a version*.
   Enforced since 1.19.1 (`validate_release_workflow` fails unless both match `plugin.json`); before
   that the badge drifted silently. (Other version numbers appear in `docs/MATURITY.md` — 1.16.0 for the
   suite retirement, 1.14.0 in the API-stability note — but each names the release a past change
   shipped in and is not a current-version claim. Do not bump those.)
4. **Root `README.md` → *Maturity*, and `docs/MATURITY.md`** — the README keeps the short summary;
   the field claims (usage, other hosts, API stability, newer surfaces) moved to `docs/MATURITY.md` in
   1.17.4. Partly enforced: `validate_readme_eval_claim` checks the guard's fixture count against
   `tests/eval/fixtures/`, that the README says plainly that mango has no behavioural regression
   suite, and that it links `docs/MATURITY.md` (which must exist). The rest carries no version, so it
   never *looks* stale. Re-read both for claims that have aged: usage, stacks, API stability.

You never tag by hand. When the bump reaches `main`, `.github/workflows/release.yml` re-runs the
deterministic gates, then creates tag `v<version>` and a GitHub Release from that version's CHANGELOG
entry, skipping a tag that already exists. On the PR it is a dry run that prints the notes it would
publish, so an empty or mis-headed entry shows up before the merge.

Every Maturity claim, in the README and `docs/MATURITY.md`, must map to a repo source (API stability ↔ CHANGELOG, guard coverage ↔
`tests/eval/`). Maturity labels (**Stable** / **Experimental**) live only in
`plugins/mango/principles/maturity.md` (relocated there in 1.10.0; the pointer here said
`PRINCIPLES.md` until 1.16.0) — the README no longer repeats them, so that file is the single source
and must stay current. `validate_maturity_labels` enforces it across the whole PRINCIPLES surface. A README that over- **or** under-claims is the same defect class
mango exists to prevent — a claim that does not match reality.

**Retro convention — read the CHANGELOG, not a prior retro.** An independent field retro reads
`plugins/mango/CHANGELOG.md` as the **neutral source** of "what changed this version" — never a previous
retro's write-up (which would compound one reviewer's framing). Keep each entry concise, evidence-first
(state what was observed and how many times, in plain words), and English-only. Use the
**Stable / Experimental** maturity vocabulary — never internal shorthand.
