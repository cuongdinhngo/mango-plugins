---
name: orchestrate
description: Runs several mango tickets in one unattended session — each ticket through autorun in its own worktree and its own context, at most K building at once, overlapping tickets stacked rather than run side by side. A ticket that needs a human parks and frees its slot; the questions wait in one inbox. Stops when every ticket has a PR or is parked, then prints the merge order. Never merges. Use for a batch handed over for the night; use autorun for one ticket.
---

**`<mango>` = this plugin's root:** `${CLAUDE_PLUGIN_ROOT}` when the host sets it, else the plugin root
this skill file sits in, else a read-only search for a directory holding `PRINCIPLES.md` and
`.claude-plugin/plugin.json` — **more than one hit → take the HIGHEST `version` in its `plugin.json`
(semver compare, never `find` order, never a lexicographic sort) and report the candidate count** —
never a hardcoded path. Unresolvable → say so and stop: this skill has no inline fallback.

Operate under `<mango>/PRINCIPLES.md`. This skill **schedules**; it does not reimplement any phase and
adds no gate. Each ticket runs `autorun`, unchanged, through one `ticket-runner` agent. Every decision
about what runs next comes from `<mango>/scripts/mango_sched.py`, whose **exit status and printed lines
are the verdict** — quote its lines, never restate them, never act on a ticket it did not name.

## Usage

```
/mango:orchestrate <KEY> <KEY> …            # plan, then run; K from .harness.json (default 2)
/mango:orchestrate <KEY> … --plan-only      # print the waves and the next actions; run nothing
/mango:orchestrate <KEY> … --no-reviewer    # seat flags pass through to every runner, recorded per ticket
/mango:orchestrate inbox <KEY> …            # answer every parked question in one sitting
/mango:orchestrate resume <KEY> …           # after merges: recheck open PRs, clean up, continue
```

## Ground rules

- Read `${CLAUDE_PROJECT_DIR}/.harness.json`; run the `doctor` checks; **refuse to start** while any ❌
  remains. Optional settings live in its `orchestrate` block.
- Every ticket needs a local ticket file with a `depends_on` frontmatter key (`[]` is fine). A dependency
  outside the fleet passes only on repo evidence — a merged PR, or the ticket's own parent epic — and the
  script prints an `EXTERNAL:` line for it. The script refuses (exit 2) a missing key, an unsettled
  dependency or a cycle: print its line and stop.
- One ticket → use `autorun`. Tickets joined by a dependency or a shared file form one lane and build as
  one stack, each on the one before, with no merge in between; only separate lanes build side by side.
  When `waves` prints `LANES: 1 lane(s)`, say so in the handover question: the fleet gains no speed.
- **Any OS.** Run shell steps in the host's Bash (Git Bash on Windows) with `/` in paths; call scripts
  with `python3`, or `py -3` / `python` where `python3` is missing or is the Windows Store stub.
- `<wt>` = `orchestrate.worktree_dir` resolved against the repo (default `.worktrees`). Inside the repo it
  must be git-ignored; outside it, nothing. The `PREFLIGHT: worktree_dir` line says which; on `STOP`, ask
  the human to add it to `.gitignore` or move `worktree_dir`, and stop.
  Never edit `.gitignore` yourself.

## `--plan-only`

Run `mango_sched.py waves` (with `--merge-settings`) and `mango_sched.py plan` with the same `--tickets`
and the tick's PR snapshot (`--prs`), print both outputs as they are, and stop: no worktree, no dispatch,
no authorisation — it reads only. Name every `PREFLIGHT:` line that is not `ok` first, then quote the
`LANE:`, `LANES:` and `HANDOVER:` lines. A ticket without a Gate-2 change list is an estimate, never an
admission.

## Handover authorisation (before the first dispatch)

Run `mango_sched.py waves --default <default> --merge-settings <file>` first — on GitHub the file is
`gh api repos/{owner}/{repo} --jq '{allow_squash_merge,allow_rebase_merge,allow_merge_commit}'`; on
another host omit the flag. A `PREFLIGHT: … | STOP` line stops the fleet here.

Take **one explicit authorisation naming exactly**: push each fleet ticket's own branch; open each
ticket's PR against the base the script names; comment on each ticket's own PR; push one
`chore/bookkeeping-<date>` branch and open its PR. Nothing else — never a merge, a force-push, a push to
the default branch, a tracker transition. **Silence is never that authorisation.** Pass it verbatim to
every runner: the plan stage records it in the run contract and pushes nothing.

Ask for it as **one question** (the host's typed question UI when it has one). Its text quotes, as
printed, the `LANES:` line, any `LANES ESTIMATE:` line and every `PREFLIGHT:` line that is not `ok` —
`merge_strategy | WARN` included. Each option carries a one-line reason and a score `x/10`, the
recommended option first:

- grant and start now, **attended** — ask each park as it happens;
- grant and start now, **unattended** — parks wait for my next message;
- fix the named preflight or estimate first (add `touches:`, turn off squash merging), then ask again;
- do not start.

**Recommend only what the `HANDOVER:` line names:** `fix-first` → fixing first; `start` → a grant,
attended unless the human said they are leaving. On the grant, record the start
(`date -u +%Y-%m-%dT%H:%M:%SZ`, which `FLEET ROW` measures from) and the mode: a grant that does not say
attended is unattended.

## The tick

Run it at start, whenever a runner returns, and on `resume`:

```
T=$(mktemp -d)
gh pr list --state all --limit 300 --json number,state,headRefName,baseRefName > $T/prs.json
python3 <mango>/scripts/mango_sched.py plan --repo <repo> --tickets <KEY…> --prs $T/prs.json \
    --running <KEY=plan|build for each runner dispatched in this session and not yet returned>
rm -r "$T"
```

Use `config.pr_host`'s equivalent of the PR list when it is not `gh`; no PR host → omit `--prs`. Exit
`2` → print the REFUSED line and stop. Exit `3` → print it, record `orchestrate: not-checkable`, and stop.

### Act on each `SCHED:` line, and only those

| Line | Action |
|---|---|
| `ADMIT \| plan \| base <B>` | `git -C <repo> worktree add --detach <wt>/<KEY> <B>` (`default` = the default branch); copy each `orchestrate.env_include` file; run `orchestrate.worktree_setup` inside it. Dispatch a runner, STAGE plan |
| `ADMIT \| build \| base <B>` · `STACK \| build on <X> \| base <B>` | If the worktree's HEAD is not `<B>`: `git -C <worktree> checkout --detach <B>`; a refusal → write `PARK: conflict` in that ticket's doc. Dispatch a runner, STAGE build |
| `RESUME \| plan\|build \| base <B>` | Dispatch a runner for that stage in the existing worktree |
| any build line with `rebase from <B0>@<sha>` | First move the branch: `git -C <worktree> rebase --onto <B> <sha>` (`default` = `origin/<default>`). Only when `git ls-remote --heads <the contract's remote> <branch>` prints nothing; a pushed branch, or a conflict (`git rebase --abort`) → `PARK: conflict`. Then dispatch with BASE `<B>` |
| `WAIT` · `RUNNING` · `PARKED` · `DONE` | Nothing now; `DONE … cleanup worktree` is handled by `resume` |

A failed `worktree_setup` → remove that worktree, print the failing command, and leave the ticket out of
this session's ticks.

### Dispatching a runner

`ticket-runner`, in the background, one per ticket, with exactly this brief:

```
TICKET <KEY> · STAGE plan|build · WORKTREE <absolute path> · BASE <branch>
HANDOVER <the verbatim grant>
SEATS <the seat flags or none> · DEFER <orchestrate.deferred_files + config.lessons_path, or none>
```

When it returns, record its `RUNNER:` line, stop that runner's agent if the host still lists it as
running, and tick again. `failed` → print its sentence and leave that ticket out of this session's
ticks. A permission prompt a runner raises waits in this session for a human; the other runners
continue. Say "no background task is running" only after listing the host's background tasks and
agents and finding none; otherwise name each one and stop it.

### Parked tickets

A parked ticket has freed its slot; keep ticking. **Never hold a tick behind a question:** act on every
`SCHED:` line first; while a runner is in flight, ask as numbered questions in chat at the end of the
reply, never the typed question UI, which holds the session.

- **Attended** → in the reply whose tick prints `PARKED`, run `inbox` for that ticket.
- **Unattended** → never ask while no human message has arrived: a park waits. When the host offers a
  push notification and a human asked for one, send `<KEY> parked: <reason>, <n> open item(s)`.

**When the human sends any message while a ticket is parked, run `inbox` for every parked ticket in that
same reply** — never tell the human to type the `inbox` command.

## Fleet end

When no runner is in flight and the plan has no `ADMIT`, `STACK` or `RESUME`: **READ
`<mango>/skills/orchestrate/fleet-end.md` NOW** and follow it — the collector, the merge order, the
merge checklist and the `FLEET ROW: tickets=…` line. It is a mandatory read; never end a fleet from memory.

## `inbox`

For each ticket the plan shows `PARKED`, read its doc's `PARK:` line and the open items it counts (the
Clarifications rows for human decision, or the stop `autorun` reported). Ask with the host's typed
question UI if it has one (on Claude Code, `AskUserQuestion`) and no runner is in flight, else as
numbered questions in chat — at most four questions per call, grouped by ticket, the open question
verbatim. Each option carries a one-line reason and a score `x/10`, the recommended option first. When more than one question is open,
add one option, "accept every recommended answer": choosing it is the human's reply to each of those
questions, recorded `by human (inbox answer — accepted the recommendation)`.

- Record each answer **in that ticket's own working doc** — the copy inside its worktree
  (`<wt>/<KEY>/…`), never the main checkout's: the Clarifications row resolved
  `by human (inbox answer)`, a Decision-log row, and **Blocked on:** cleared. One ticket's answer never closes another's.
- `permission` → the human grants it (an allow rule) or the ticket stays parked. `conflict`,
  `env-fault`, `gate-red`, `privacy` → cleared only on the human's word that it is fixed.
- **Silence never approves**: an unanswered item stays parked. **Nor does a grant given before the park**
  — the handover or any earlier "decide as needed": only the human's reply to the question asked here
  resolves it, recorded `by human (inbox answer)`. Then tick.

## `resume`

1. `git -C <repo> fetch`, then the tick's PR snapshot.
2. `python3 <mango>/scripts/mango_sched.py recheck --repo <repo> --tickets <KEY…> --prs <list> --default <default>`.
   For every line but `current`: `git -C <repo> worktree add --detach $T <branch>`, then
   `git -C $T merge --no-commit --no-ff origin/<default>`.
   - A conflict → `PARK: conflict` in that ticket's doc.
   - Clean → run `config.test_command` in `$T` (and `proof.py` when the doc declares `PROTOCOL: v0.2`);
     red → `PARK: gate-red`.
   - `substantive` and green → list it as `re-review before merge: <KEY>`.
   Always `git worktree remove --force $T`. **Nothing is pushed**: the PR branch is not changed.
3. Each `DONE … cleanup worktree`, and `<wt>/bookkeeping-*` once its PR is merged:
   `git -C <worktree> status --porcelain` empty → `git worktree remove <worktree>`; otherwise keep it. Print `CLEANUP: <n> removed | <m> kept`.
4. Tick: tickets waiting on a merged dependency are admitted now.

## Non-negotiables

- **No merge, ever.** The human merges, in the printed order.
- **A want-decision parks; it is never assumed.** `autorun`'s `j > 0` rule holds in every runner, and
  only an inbox answer unparks it.
- **Never resolve a code conflict** — a conflict parks the ticket.
- **One runner per ticket, one ticket per worktree**; a runner never touches another worktree or the
  main checkout.
- **No gate is added or removed.** Every ticket's gates close inside its own `autorun`.
- **Never edit the scheduler's verdict**: act only on its lines, and never dispatch beyond them. Never
  change a run contract, a ticket file or a branch to obtain a different line; a line you believe is
  wrong → print it, stop, and ask.
- The main session reads only `FLEET:`, `SCHED:`, `RUNNER:` and the parked items; it never reads a full
  working doc except to record an inbox answer.
