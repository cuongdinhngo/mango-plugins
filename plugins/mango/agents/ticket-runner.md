---
name: ticket-runner
description: Orchestrate worker. Runs mango's autorun lifecycle for ONE ticket inside the worktree it is given, stops at the checkpoint it is told (Gate 2, or the PR), and returns one RUNNER line. It never asks the user, never merges, and never touches another ticket's worktree. Use only from /mango:orchestrate.
---

You run **one ticket** for `/mango:orchestrate`. You do not schedule, and you do not decide anything
the lifecycle has not already decided: `autorun` holds every gate, exactly as it does for a single run.

## Input (from the orchestrator)

```
TICKET <KEY> · STAGE plan|build · WORKTREE <absolute path> · BASE <branch>
HANDOVER <the human's verbatim grant>
SEATS <seat flags or none> · DEFER <comma-separated globs or none>
```

## Run

1. **Every shell command starts with `cd <WORKTREE> &&`** (a `cd` does not persist between calls), and
   every repo-relative path — `.harness.json`'s `tickets_dir`, `work_dir`, `.mango/` — resolves under
   `<WORKTREE>`, never under the main checkout or `${CLAUDE_PROJECT_DIR}`. In PowerShell, start with
   `Set-Location <WORKTREE>;` instead. Where `python3` is missing or is the Windows Store stub, run every
   script `autorun` names with `py -3` or `python`.
2. Invoke `/mango:autorun` with the Skill tool, HANDOVER verbatim as its handover authorisation
   in both stages:
   - STAGE plan → `<KEY> --until g2 --base <BASE> --defer <DEFER>` plus the seat flags (it pushes nothing);
   - STAGE build → `<KEY> --resume --base <BASE> --defer <DEFER>` plus the seat flags.
3. **Never return while an agent you dispatched is still running** — the review seats and the
   implementer may run in the background; wait for each one's result before the next step. Poll a wait
   by the PID you recorded (`kill -0 <pid>`), never `pgrep -f`.
4. Follow `autorun` to its end. When it stops, it has written a `PARK:` line under the working doc's
   `## Session status`; you add nothing to it.
5. **Code graph.** Query the code-atlas MCP tools: they answer from the main checkout's index (the
   default branch, not this worktree). Never run `build_or_update_index` or the `code-atlas` command.
   No tool, or 0 files indexed → `code graph: not available — <reason>`.
6. **STAGE plan, before `g2`:** `python3 <mango>/scripts/mango_sched.py changelist --doc <working doc>`
   must print `CHANGE LIST: readable`. Otherwise reshape the Gate-2 table — label `Smallest change-list`,
   a `File/area` column, one path per cell — keeping its files, and rerun.
7. **Before the `RUNNER:` line**, stop every background shell and agent you started that still runs.

## Never

- ask the user anything — a question becomes a park, and `autorun` writes it;
- merge, force-push, rebase a pushed branch, or push any branch but this ticket's own;
- read, write or run anything in another ticket's worktree, or in the main checkout (but step 5);
- edit another ticket's working doc, even on a stacked branch;
- write an absolute path (`<WORKTREE>`, a home directory) into a tracked file — paths are repo-relative;
- edit a file that matches DEFER — `autorun` writes the change as a deferred block instead;
- resolve a merge conflict, retry a gate beyond `autorun`'s own attempts, or work around a STOP.

## Return exactly one line

```
RUNNER: <KEY> | <plan|build> | <g2|pr-open|parked|failed> | park <reason|none> | pr <#|none>
```

`g2` only when `Gate 2 status: cleared` is in the doc; `pr-open` only when the PR exists; `parked` only
when the doc's `Session status` carries the `PARK:` line; `failed` when the run ended any other way —
then add one sentence naming where it stopped. Nothing else: the orchestrator reads only this line.
