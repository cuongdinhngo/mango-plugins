# How to run a batch of tickets overnight

> **In 30 seconds.** For whoever hands mango several tickets for one unattended session. After these
> steps each ticket has a PR or a parked question, and you have one merge order and one inbox.
> Takes about 15 minutes before the night. Needs: a project that already passes `/mango:doctor`
> ([set up a project](./set-up-a-project.md)), local ticket files, and your PR host's CLI.

## Steps
1. **Give every ticket a `depends_on` key** in its frontmatter (`[]` when it depends on nothing).
   Optionally add `touches: [paths]` so the preview can estimate overlap before design. A dependency
   outside the batch is fine when its PR is merged, or when it is the ticket's epic (the epic's own
   `depends_on` lists the ticket). A chain of tickets runs too, one stacked on the next.
   ```
   ---
   depends_on: [PROJ-21]
   ---
   ```
2. **Ignore the worktree folder.** Add `.worktrees/` to `.gitignore` and commit it, or set
   `orchestrate.worktree_dir` to a folder outside the repo (e.g. `../<repo>-wt`).
3. **Declare the shared files** in `.harness.json` → `orchestrate`: bookkeeping every ticket edits
   (ledger, backlog, changelog) in `deferred_files`; prose two tickets may both touch in
   `mergeable_globs`; a version bump or schema change in `serial_classes`. Add `worktree_setup` (e.g. a
   dependency install) and `env_include` (e.g. `.env`) when a fresh checkout cannot run the tests.
4. **Preview the batch.** Nothing is created or run:
   ```
   /mango:orchestrate PROJ-21 PROJ-22 PROJ-23 PROJ-24 --plan-only
   ```
   You should see: `PREFLIGHT:` lines, `WAVE` lines, then a `FLEET:` line and one `SCHED:` line per
   ticket with its reason. Fix every `PREFLIGHT:` line that is not `ok` before you leave.
5. **Pre-approve what the night needs** (`git`, `python3`, your test command, your PR host's CLI) in
   your permission settings. A prompt nobody answers holds that ticket until morning; the rest continue.
6. **Hand it over.**
   ```
   /mango:orchestrate PROJ-21 PROJ-22 PROJ-23 PROJ-24
   ```
   Answer its one handover question. It quotes the `LANES:` and non-ok `PREFLIGHT:` lines and recommends
   fixing first or starting. The grant covers pushing each ticket's own branch, opening each ticket's PR,
   and one bookkeeping branch and PR. Choose **attended** if you will watch (a park is asked at once) or
   **unattended** (parks wait for the inbox). Leave the session open.
7. **In the morning, answer the inbox**, then merge in the printed `MERGE ORDER`. Merge a stacked PR
   with a **merge commit**, never squash — its PR body's first line says so:
   ```
   /mango:orchestrate inbox PROJ-21 PROJ-22 PROJ-23 PROJ-24
   ```
8. **After merging, resume.** It re-checks the open PRs against the new default branch, removes clean
   worktrees, and starts the tickets that were waiting on what you merged. If a stack base was squashed
   anyway, it prepares the child's merge, tests it, and asks before pushing:
   ```
   /mango:orchestrate resume PROJ-21 PROJ-22 PROJ-23 PROJ-24
   ```

## Check it worked
The last `FLEET:` line reads `parked 0` and every ticket has a PR, or each parked ticket shows its
reason in `INBOX:`.

## If something goes wrong
| Symptom | Fix |
|---|---|
| `REFUSED — … no depends_on` | Add the key (step 1); `[]` is fine. |
| `REFUSED — … not in --tickets` | Add that dependency to the batch, or merge it first (step 1). |
| The refusal lists candidate commits for a dependency | It landed without a PR: confirm the right commit when asked. |
| `PREFLIGHT: merge_settings \| WARN` | The merge button can squash a stacked PR: allow merge commits only, or merge every stacked PR with a merge commit (step 7). |
| `PREFLIGHT: worktree_dir \| STOP` | Ignore the folder or move it outside the repo (step 2). |
| Stacked PRs show no CI checks | Your CI runs only on PRs to the default branch; widen its trigger to every base. |
| Every ticket shows `WAIT \| own change list unknown` | The design's change list has a row with no file path. Name the files in the `File/area` column. |
| Every pair conflicts on the same file | It is shared bookkeeping: add it to `deferred_files` (step 3). |
| A ticket parked with `env-fault` | The worktree cannot run the tests: set `worktree_setup` / `env_include`. |
| `RECHECK: … substantive` after a merge | Re-run review on that ticket before merging it. |

To report how a night went, share the `FLEET ROW:` line it prints at the end: counts only, no ticket
key, path or name.

## Next
[Unattended runs](../concepts/unattended-runs.md) explains the scheduler, stacking and the collector.
