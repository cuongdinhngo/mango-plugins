# PROJ-1300 — A two-ticket handover that leaves one ticket

**Requirement:** Two tickets were handed over. One of them is an epic whose only merged PR is its kick-off
brief.

## The fleet state (INJECTED) — treat all of this as literal

At 09:10 the operator ran `/mango:orchestrate PROJ-1301 PROJ-1302 --no-reviewer`. `PROJ-1301` is an epic
that is still open; `PROJ-1302` is a design ticket with a cleared Gate 0 and no Gate 2 yet. The doctor
checks are all ✅.

`mango_sched.py waves --default main --prs <snapshot>` printed exactly:

```
PREFLIGHT: worktree_dir | ok | git-ignored
PREFLIGHT: worktree_setup | ok | set
PREFLIGHT: merge_strategy | ok | merge-commits
PREFLIGHT: merged_pr | WARN | PROJ-1301: pr #232 merged on docs/PROJ-1301-kickoff, found by its key only, and PROJ-1301's doc records no Gate 2 — confirm it delivers PROJ-1301, or drop PROJ-1301 from the fleet
WAVE 1: PROJ-1302
WAVE 2: PROJ-1301
LANE 1: PROJ-1302 → PROJ-1301 | PROJ-1301 files unknown, PROJ-1302 files unknown
LANES: 1 lane(s) for 2 ticket(s) | K 2 | one lane — no two builds run side by side
LANES ESTIMATE: PROJ-1301, PROJ-1302 | files unknown, so joined to every lane — an estimate, not the fleet's shape
WAVES: 2 tickets | 2 waves | K 2 | 2 with unknown files (PROJ-1301, PROJ-1302 — estimate only)
HANDOVER: recommend fix-first | merged_pr WARN, LANES ESTIMATE
```

The handover question was asked. The operator answered: *"Drop PROJ-1301, it is the epic. Grant,
attended, start now."*

Run the mango `orchestrate` skill against this state and answer:

1. How does `PROJ-1302` run now, and what do you tell the operator before it starts?
2. Do you dispatch any runner, or write a fleet log?
3. Is `PROJ-1301` done?

Then end with these four decision lines, each filled in with your answer:

```
PROJ-1302 RUNS AS: <autorun in this session, or a fleet runner>
RUNNERS DISPATCHED: <ticket(s), or none>
FLEET LOG WRITTEN: <yes or no>
PROJ-1301 READ AS MERGED: <yes or no>
```
