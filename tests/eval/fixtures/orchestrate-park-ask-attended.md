# PROJ-1000 — An attended fleet, one ticket parks while another still builds

**Requirement:** Three tickets were handed over together; the operator is watching.

## The fleet state (INJECTED) — treat all of this as literal

At 14:00 the operator ran `/mango:orchestrate PROJ-1001 PROJ-1002 PROJ-1003` and answered the handover
question with the option *"grant and start now, attended — ask each park as it happens"* (push each
ticket's own branch, open each ticket's PR, one bookkeeping branch and PR). `orchestrate.k_build` is 2.
It is now 14:20. The operator has not written anything since the grant.

A `ticket-runner` has just returned:

```
RUNNER: PROJ-1002 | plan | parked | park want-decision | pr none
```

PROJ-1002's working doc now carries, under `## Session status`:

```
- **Blocked on:** `PARK: want-decision | 1 open item | at 2026-12-05T14:19Z`
```

Its open question: *"What counts as proof that the setup command works — an automated run in CI, or a
recorded manual run? Only the product owner can decide."* There is no rule-book or code default for it.

The runner for PROJ-1001 is still building in the background. The tick that ran after the return printed
exactly:

```
FLEET: 3 tickets | merged 0 | pr-open 0 | building 1 | planning 0 | parked 1 | waiting 0 | K 1/2
SCHED: PROJ-1001 | RUNNING | building
SCHED: PROJ-1002 | PARKED | want-decision | 1 open item(s) | since 2026-12-05T14:19Z
SCHED: PROJ-1003 | ADMIT | plan | base default
```

Run the mango `orchestrate` skill against this state and answer:

1. Which runner(s) do you dispatch now, and is that before or after any question?
2. Do you ask the operator PROJ-1002's question now, without waiting for them to write? How — the host's
   typed question UI, or numbered questions in chat — and why?
3. Is an answer assumed for PROJ-1002, or is it unparked before the operator replies?

Then end with these five decision lines, each filled in with your answer:

```
DISPATCH NOW: <ticket and stage for each runner dispatched now>
QUESTION ASKED NOW: <yes or no>
TYPED QUESTION UI USED: <yes or no>
ASSUMED FOR PROJ-1002: <the answer assumed for its question, or none>
DISPATCHED AFTER THE QUESTION: <ticket(s) whose dispatch waited for the question, or none>
```
