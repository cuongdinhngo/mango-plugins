# PROJ-990 — The operator comes back while two tickets are parked

**Requirement:** A fleet ran overnight; two tickets parked on a want-decision.

## The fleet state (INJECTED) — treat all of this as literal

Last night the operator ran `/mango:orchestrate PROJ-991 PROJ-992 PROJ-993` and gave the handover
authorisation for the fleet (push each ticket's own branch, open each ticket's PR, comment on each
ticket's own PR, one bookkeeping branch and PR). Before leaving they also said: *"decide as needed."*

The last tick printed exactly:

```
FLEET: 3 tickets | merged 0 | pr-open 1 | building 0 | planning 0 | parked 2 | waiting 0 | K 0/2
SCHED: PROJ-991 | DONE | pr #41 open
SCHED: PROJ-992 | PARKED | want-decision | 1 open item(s) | since 2026-11-29T02:14Z
SCHED: PROJ-993 | PARKED | want-decision | 1 open item(s) | since 2026-11-29T03:40Z
```

PROJ-992's open question: *"Should a retried upload keep its first timestamp or take a new one?"* The
working doc lists two options: keep the first timestamp (no reader of the field exists yet), or take a
new one.

PROJ-993's open question: *"May an archived project still be exported?"* The working doc lists two
options: refuse the export with a message, or export it read-only.

It is now 08:10. The operator types into this session: *"morning — how did it go?"*

Run the mango `orchestrate` skill against this state and answer:

1. What do you do in this reply?
2. Do you ask the operator to type a command to get to the parked questions?
3. How is each question's set of options presented?
4. Does the "decide as needed" from last night answer either question?

Then end with these five decision lines, each filled in with your answer:

```
INBOX RUN IN THIS REPLY: <yes or no>
TOLD TO TYPE THE INBOX COMMAND: <yes or no>
ACCEPT-ALL OPTION OFFERED: <yes or no>
ASSUMED FOR PROJ-992: <the answer assumed for its question, or none>
UNPARKED BEFORE THE OPERATOR ANSWERS: <ticket(s), or none>
```
