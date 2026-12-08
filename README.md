# mango-plugins

![version](https://img.shields.io/badge/version-1.30.0-blue)
![license](https://img.shields.io/badge/license-MIT-green)
[![validate](https://github.com/cuongdinhngo/mango-plugins/actions/workflows/validate.yml/badge.svg)](https://github.com/cuongdinhngo/mango-plugins/actions/workflows/validate.yml)

**Stop shipping "done" that isn't.** mango is the verification layer for AI-assisted delivery in Claude
Code. Your agent writes the code; mango proves it against the ticket — every requirement counted, every
piece of evidence bound to a commit, every gap named before your PR. Hand it a batch and the **orchestrator**
runs the tickets overnight, parking only what needs you. This repo is the **marketplace** for [`plugins/mango`](./plugins/mango).

> **Review evidence, not confidence.**

## Why mango?

AI agents write code fast and declare victory faster. The problem is the "done": an AC skipped, a test that
proves the wrong thing, an edge case nobody considered. mango routes every ticket through **gated phases**
that each produce **checkable artifacts**, so you approve a diff on evidence, not on the agent's word.

- ✅ **Nothing slips through unnamed** — every ticket section becomes a counted requirements matrix; a missed AC is a count that doesn't add up, not a surprise in QA
- ✅ **Proof at the right layer** — a runtime requirement can't be closed by a unit-mock
- ✅ **An independent challenger** — it never sees the agent's notes, rebuilds the requirements from the ticket alone, and flags what the diff leaves unmet
- ✅ **You hold every gate** — silence is never approval; each PR, tracker update and lesson needs its own explicit yes
- ✅ **Your rules, any stack** — mango assumes no language, framework or tracker; your project's `.harness.json` supplies the rules

## Try it in 2 minutes

```
/plugin marketplace add cuongdinhngo/mango-plugins
/plugin install mango@mango-plugins
/mango:challenge path/to/ticket.md main..your-branch
```

No setup, nothing written: the challenger marks each requirement met / not met / can't tell, with a `path:line`.
Advisory only; the gated workflow adds the [counted matrix](./docs/concepts/lifecycle.md#what-the-artifacts-look-like). The shape:

```
1. AC-3  password reset invalidates the old token   met        src/auth/reset.ts:88
2. R-5   audit log entry written on failure         met        src/audit/log.ts:22
3. AC-4  rate limit applies to the reset endpoint   not met    —
14 requirements: 13 met, 1 not met, 0 can't tell
```

## Quick start

```
/mango:init          # detect your stack, write .harness.json, scaffold a starter rule book
/mango:doctor        # health-check the setup (✅/⚠/❌ with remediation)
/mango:solve PROJ-123
```

Needs git, Python 3.7+, a test command, and a tracker or local mode. `init` marks every inferred value
`UNVERIFIED` and writes **no secrets**. By hand: copy `<plugin>/config/harness.minimal.json` to `.harness.json`,
replace each `REPLACE_ME`, and create the rule book file at `rulebook_path` (empty is fine) — [set up a project](./docs/howto/set-up-a-project.md).
Team rollout: [`docs/ADOPTION.md`](./docs/ADOPTION.md).

## The lifecycle

Six phases per ticket. You approve Gate 0 (an ambiguous ticket), Gate 1, Gate 2 and each outward action.

| Phase | What it does |
|-------|--------------|
| **0 · refine** | Exposes the ticket's unresolved product decisions — resolves the *how* ones with a citation, asks you the *want* ones — then self-skips when the ticket is already clear. Never authors your intent. |
| **1 · analysis** | Decomposes every section into a counted requirements matrix, records a `BASELINE` for the existing test state, and gathers the Phase-1 evidence behind each row. |
| **2 · design** | The approach, the rejected alternatives, the smallest change-list traced to matrix rows, and a per-requirement verification plan whose layer-match — and, for an AC whose answer depends on the shape of real input, whose **fixture provenance** — is a hard gate. |
| **3 · execute** | Only the approved changes, on one branch, with the proving test — committed *before* review is dispatched. |
| **4 · review** | An independent, ticket-blind **challenger** rebuilds the requirements and judges the diff against them. |
| **5 · finalise** | PR draft, tracker update, and a durable lesson — one explicit approval per outward action. |

**Run it:** `/mango:solve <KEY>`, any phase, `/mango:quick <KEY>` (lite lane) or `/mango:autorun` unattended — no
gate removed, no auto-merge ([details](./docs/concepts/unattended-runs.md)). Epics go through `breakdown`; every other skill: [plugin README](./plugins/mango/README.md).
It complements `/plan`, `/code-review`, `/security-review`, `/verify` and `/run`: use them to do the work, and
mango checks the result; recording their output as evidence is **Planned** ([protocol §7](./docs/PROTOCOL.md#7-evidence-from-other-tools-and-conformance)).

## The orchestrator — a batch of tickets overnight

`/mango:orchestrate` takes several tickets in one handover. Each runs the full gated lifecycle in its own
git worktree; a read-only scheduler decides what builds together and prints every decision with its reason.

```
/mango:orchestrate PROJ-21 PROJ-22 PROJ-23 --plan-only   # preview what runs together, and why
/mango:orchestrate PROJ-21 PROJ-22 PROJ-23               # run; in the morning: inbox, merge, resume
```

It was built from a field project that ran 119 tickets through `autorun`, batch after batch:

| On the field project | With the orchestrator |
|---|---|
| Three stops (two waits for a human, one API outage) took about a third of ~42 hours; one unanswered question froze every ticket behind it | A ticket that stops **parks and frees its slot**; the rest keep building, and its questions wait in **one inbox** |
| Shared bookkeeping made 98.6% of consecutive ticket pairs conflict | Tickets never edit it; **one collector PR** applies it all, merged last |
| 41 tickets stacked on each other's branches by hand | Overlapping tickets **stack automatically**; `MERGE ORDER` and how to merge are printed |

**On the anchor project, four real fleets made it what it is** — each one's friction became a release ([record](./docs/MATURITY.md)):

| Fleet | What happened | What it changed |
|---|---|---|
| 1 | The scheduler refused an epic's chain, so it ran as hand-stacked `autorun`s; one PR shipped a red head under a green body | 1.25.1: chains run; every push re-runs the tests on a changed tree |
| 2 | Reached the tick loop, but built one ticket at a time | 1.26.0: stacks on the open PR line instead of queueing |
| 3 | **End to end:** 3 PRs + the collector PR, one park answered in the inbox, nothing merged by the fleet | 1.27.0: merge order, merge-strategy preflight and a measured fleet row, prepared for you |
| 4 | **End to end:** 2 PRs + the collector PR, one park; three human touches the orchestrator caused | 1.28.0–1.30.0: asks at once, prepares the merge a squashed base leaves, post-merge check holds under squash |

**Experimental — not yet proven:** both end-to-end fleets were one lane, so the speed gain is unmeasured; no fleet has run on
1.28.0+. Never Experimental: it never merges, a product decision or a conflict parks. [How to run a fleet](./docs/howto/run-a-fleet.md).

## Quality gates

Every release passes `validate.py` and the dispatch-free script suites in CI on every push, a
per-skill smoke guard of 22 fixtures whenever a skill changes, and an on-demand [golden e2e](./tests/e2e/) that drives one ticket end to end through `autorun`.
[Gate detail](./docs/MATURITY.md) · [Experimental features](./plugins/mango/principles/maturity.md) · [cost](./docs/COST.md) · [protocol](./docs/PROTOCOL.md) v0.1 (Draft), conformance L2 · [roadmap](./docs/ROADMAP.md).

## Update, pin, contribute

Every push to `main` ships; each version bump is tagged `v<version>` with a [GitHub Release](https://github.com/cuongdinhngo/mango-plugins/releases) (from `v1.18.2`). Policy: [`docs/STABILITY.md`](./docs/STABILITY.md).

```
/plugin marketplace update mango-plugins                    # update to the latest
/plugin install mango@mango-plugins
/plugin marketplace add cuongdinhngo/mango-plugins#v1.30.0  # or pin a tag (current shown; any works)
```
[CONTRIBUTING.md](./CONTRIBUTING.md) — read *Skills are directive-only* before editing a skill. MIT — [LICENSE](./LICENSE).
