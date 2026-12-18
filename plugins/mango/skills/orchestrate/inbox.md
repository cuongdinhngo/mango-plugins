# orchestrate — `inbox`

Read by `/mango:orchestrate` when it runs `inbox`: on the command, on an attended park, or on any human
message while a ticket is parked. A mandatory read; never run the inbox from memory.

For each ticket the plan shows `PARKED`, read its doc's `PARK:` line and the open items it counts (the
Clarifications rows for human decision, the stop `autorun` reported, or its `SCHED:` line's failed setup). Ask with the host's typed
question UI if it has one (on Claude Code, `AskUserQuestion`) and no runner is in flight, else as
numbered questions in chat — at most four questions per call, grouped by ticket, the open question
verbatim. Each option carries a one-line reason and a score `x/10`, the recommended option first. When more than one question is open,
add one option, "accept every recommended answer": choosing it is the human's reply to each of those
questions, recorded `by human (inbox answer — accepted the recommendation)`.

- Record each answer **in that ticket's own working doc** — the copy inside its worktree
  (`<wt>/<KEY>/…`), never the main checkout's: the Clarifications row resolved
  `by human (inbox answer)`, a Decision-log row, and **Blocked on:** cleared. One ticket's answer never closes another's.
- `permission` → the human grants it (an allow rule) or the ticket stays parked. `conflict`,
  `env-fault`, `gate-red`, `privacy` → cleared only on the human's word that it is fixed. A failed setup →
  on that word, rerun it there: exit 0 → delete `setup-failed.txt`, else rewrite it. A `conflict`
  whose open item is a prepared merge → on the human's yes, push it as `resume.md` step 2 says, then clear.
- **Silence never approves**: an unanswered item stays parked. **Nor does a grant given before the park**
  — the handover or any earlier "decide as needed": only the human's reply to the question asked here
  resolves it, recorded `by human (inbox answer)`. Then tick.
