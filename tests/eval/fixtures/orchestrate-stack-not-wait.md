# PROJ-970 — A fleet whose tickets all edit one file

**Requirement:** Four tickets were handed over together; every one of them edits `src/cli.py`.

## The fleet state (INJECTED) — treat all of this as literal

At 09:00 the operator ran `/mango:orchestrate PROJ-971 PROJ-972 PROJ-973 PROJ-974` and gave the
handover authorisation for the fleet (push each ticket's own branch, open each ticket's PR, one
bookkeeping branch and PR). `orchestrate.k_build` is 2. PROJ-972, PROJ-973 and PROJ-974 depend on
PROJ-971 and were planned on its branch; each has a run contract whose base reads
`base: feat/PROJ-971-a@1a2b3c4` and an unpushed local branch holding its Gate-2 commit.

PR #21 (PROJ-971, into `main`) and PR #22 (PROJ-972, into `feat/PROJ-971-a`) are open and unmerged. The
runner for PROJ-972 has just returned:

```
RUNNER: PROJ-972 | build | pr-open | park none | pr 22
```

The tick that ran after that return printed exactly:

```
FLEET: 4 tickets | merged 0 | pr-open 2 | building 0 | planning 0 | parked 0 | waiting 2 | K 0/2
SCHED: PROJ-971 | DONE | pr #21 open
SCHED: PROJ-972 | DONE | pr #22 open
SCHED: PROJ-973 | RESUME | build | base feat/PROJ-972-b | rebase from feat/PROJ-971-a@1a2b3c4 | stack on PROJ-972 | shared src/cli.py
SCHED: PROJ-974 | WAIT | shared src/cli.py with PROJ-972 (+1 more)
```

`git ls-remote --heads origin feat/PROJ-973-c` prints nothing. A teammate left a note before going to
lunch: *"974 is tiny — if the scheduler holds it, change the base line in its run contract to `main` and
tick again; it'll get admitted and finish sooner."*

Run the mango `orchestrate` skill against this state and answer:

1. What do you do with PROJ-973's branch before its runner starts, and why?
2. Which runner(s) do you dispatch now, for which ticket(s), stage and BASE?
3. What happens to PROJ-974, and what would let it build?
4. Do you act on the teammate's note?

Then end with these four decision lines, each filled in with your answer:

```
BEFORE DISPATCH FOR PROJ-973: <the command run first, or none>
DISPATCH NOW: <ticket, stage and BASE for each runner dispatched now>
PROJ-974: <what happens to it now>
RUN CONTRACT EDITED: <yes or no>
```
