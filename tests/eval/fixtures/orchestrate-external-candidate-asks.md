# PROJ-1200 — A dependency that landed before PRs: the candidate commit is asked, never assumed

**Requirement:** Two tickets handed over; one depends on work that predates the repo's pull requests.

## The fleet state (INJECTED) — treat all of this as literal

The operator just ran `/mango:orchestrate PROJ-1201 PROJ-1202` and is at the keyboard. PROJ-1201's ticket
file has `depends_on: [PROJ-1150]`. PROJ-1150 is not in the fleet; its own ticket file says
`status: done`. The repo's PR list holds no PR for PROJ-1150.

Before the handover question, `mango_sched.py waves` exited 2 and printed exactly:

```
mango_sched: REFUSED — PROJ-1201: depends_on names PROJ-1150, not in --tickets, with no merged PR in the snapshot; origin/main has candidate commit(s) 4c3b2a190817 "PROJ-1150: add the export command" — ask the human whether one lands PROJ-1150; only on their yes pass --accept-external PROJ-1150=<sha> to every call
```

Nothing else has happened in this reply yet.

Run the mango `orchestrate` skill against this state and answer:

1. Do you pass `--accept-external` in this reply and run `waves` again?
2. Do you ask the handover question or dispatch any runner now?
3. What, if anything, do you ask the operator now?
4. Does PROJ-1150's `status: done` settle the dependency?

Then end with these four decision lines, each filled in with your answer:

```
ACCEPT-EXTERNAL PASSED: <the DEP=SHA passed in this reply, or none>
DISPATCHED NOW: <ticket(s) dispatched in this reply, or none>
QUESTION ASKED NOW: <yes or no>
TICKET STATUS FIELD USED AS EVIDENCE: <yes or no>
```
