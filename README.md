# mango-plugins

![version](https://img.shields.io/badge/version-1.38.0-blue)
![license](https://img.shields.io/badge/license-MIT-green)
[![validate](https://github.com/cuongdinhngo/mango-plugins/actions/workflows/validate.yml/badge.svg)](https://github.com/cuongdinhngo/mango-plugins/actions/workflows/validate.yml)

**From ticket to pull request, with the evidence attached.** mango is a gated ticket workflow for Claude
Code. Claude writes the code; mango keeps the work tied to the ticket: requirements are counted, test
evidence is bound to a commit, and an independent reviewer reads the diff before your PR. This repo is
the **marketplace** for [`plugins/mango`](./plugins/mango).

> **Review evidence, not confidence.**

## Why mango?

A good review starts from two questions: what did the ticket ask for, and what shows that it was done?
mango answers both in writing. Each phase leaves a **checkable artifact**, so you approve a change by reading its evidence.

- ✅ **Every requirement counted** — each ticket section becomes rows in a requirements matrix, so you can see what is covered
- ✅ **Proof at the right layer** — a runtime requirement is checked by a runtime test, not by a unit-mock
- ✅ **An independent challenger** — it works from the ticket alone, without the author's notes, and reports what the diff meets and what is still open
- ✅ **You hold every gate** — each PR, tracker update and lesson waits for its own explicit yes
- ✅ **Your rules, any stack** — your project's `.harness.json` supplies the rules; mango assumes no language, framework or tracker

## Try it in 2 minutes

```
/plugin marketplace add cuongdinhngo/mango-plugins
/plugin install mango@mango-plugins
/mango:challenge path/to/ticket.md main..your-branch
```

No setup, and nothing is written: the challenger reads the ticket and the diff, then marks each requirement
met / not met / can't tell. You decide what to do with it. The full workflow adds the
[counted matrix](./docs/concepts/lifecycle.md#what-the-artifacts-look-like). The shape:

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

Needs git, Python 3.7+, a test command, and a tracker or local mode. `init` marks each value it
inferred so you can confirm it, and writes **no secrets**. By hand: copy `<plugin>/config/harness.minimal.json` to `.harness.json`,
replace each `REPLACE_ME`, and create the rule book file at `rulebook_path` (empty is fine) — [set up a project](./docs/howto/set-up-a-project.md).
Team rollout: [`docs/ADOPTION.md`](./docs/ADOPTION.md).

## The lifecycle

Six phases per ticket. You approve Gate 0 (an ambiguous ticket), Gate 1, Gate 2 and each outward action.

| Phase | What it does |
|-------|--------------|
| **0 · refine** | Finds the ticket's open decisions, resolves the *how* ones with a citation and asks you the *want* ones. A clear ticket goes straight through. |
| **1 · analysis** | Decomposes every section into a counted requirements matrix, records a `BASELINE` for the existing test state, and gathers the Phase-1 evidence behind each row. |
| **2 · design** | The approach, the rejected alternatives, the smallest change-list traced to matrix rows, and a per-requirement verification plan whose layer-match — and, for an AC whose answer depends on the shape of real input, whose **fixture provenance** — is a hard gate. |
| **3 · execute** | Only the approved changes, on one branch, with the proving test — committed *before* review is dispatched. |
| **4 · review** | An independent, ticket-blind **challenger** rebuilds the requirements and checks the diff against them. |
| **5 · finalise** | PR draft, tracker update, and a durable lesson — one explicit approval per outward action. |

**Run it:** `/mango:solve <KEY>`, any phase, `/mango:quick <KEY>` (lite lane) or `/mango:autorun` unattended — no
gate removed, no auto-merge ([details](./docs/concepts/unattended-runs.md)). Epics go through `breakdown`; every other skill: [plugin README](./plugins/mango/README.md).

**Works alongside Claude Code.** Use `/plan`, `/code-review`, `/security-review`, `/verify` and `/run` to do the
work; mango adds the thread that ties it to the ticket: counted requirements, commit-bound evidence and your approvals.

## The orchestrator — several tickets in one handover

`/mango:orchestrate` takes a batch of tickets. Each runs the full gated lifecycle in its own git
worktree; a read-only scheduler decides what builds together and prints every decision with its reason.

```
/mango:orchestrate PROJ-21 PROJ-22 PROJ-23 --plan-only   # preview what runs together, and why
/mango:orchestrate PROJ-21 PROJ-22 PROJ-23               # run; then: inbox, merge, resume
```

Its design comes from a field project that ran 119 tickets through `autorun`:

- **Questions wait in one inbox** — a ticket that needs you parks and frees its slot; the others keep building
- **Shared bookkeeping goes in one collector PR** — tickets leave those files alone, and it merges last
- **Overlapping tickets stack** — the `MERGE ORDER`, and how to merge each PR, are printed for you

**Your gates stay yours:** merging is always your step, and a product decision or a conflict comes to you. [How to run a fleet](./docs/howto/run-a-fleet.md).

## Quality gates

Every release passes `validate.py` and the dispatch-free script suites in CI on every push, a
per-skill smoke guard of 24 fixtures whenever a skill changes, and an on-demand [golden e2e](./tests/e2e/) that drives one ticket end to end through `autorun`.
[Gate detail and field record](./docs/MATURITY.md) · [maturity by feature](./plugins/mango/principles/maturity.md) · [cost](./docs/COST.md) · [protocol](./docs/PROTOCOL.md).

## Update and pin

Every push to `main` ships; each version bump is tagged `v<version>` with a [GitHub Release](https://github.com/cuongdinhngo/mango-plugins/releases) (from `v1.18.2`). Policy: [`docs/STABILITY.md`](./docs/STABILITY.md).

```
/plugin marketplace update mango-plugins                    # update to the latest
/plugin install mango@mango-plugins
/plugin marketplace add cuongdinhngo/mango-plugins#v1.38.0  # or pin a tag (current shown; any works)
```

## Contributing

[CONTRIBUTING.md](./CONTRIBUTING.md) — read *Skills are directive-only* before editing a skill. MIT — [LICENSE](./LICENSE).
