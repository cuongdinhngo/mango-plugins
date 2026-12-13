# orchestrate — `resume`

Run after the human merged PRs. `<mango>`, `<repo>`, `<wt>` and `<default>` are as in `SKILL.md`; pass every
`--accept-external` the human gave to each script call. **Nothing is pushed** except where step 2 says.

1. `git -C <repo> fetch`, then the tick's PR snapshot.
2. `python3 <mango>/scripts/mango_restack.py --repo <repo> --tickets <KEY…> --prs <list> --default <default>`.
   For each `RESTACK: <KEY> | prepared | <sha> | …`: `git -C <repo> worktree add --detach $T <sha>`, run
   `config.test_command` in `$T` (and `proof.py` when the doc declares `PROTOCOL: v0.2`), then
   `git worktree remove --force $T`.
   - Green → write `PARK: conflict | 1 open item` in that ticket's doc. The open item, quoting the line:
     "push the prepared merge `<sha>` (a fast-forward of `<branch>`, no force-push)" plus, when the line
     says retarget, "and retarget `#<n>` to `<default>`" — recommended yes. The inbox asks it like any park.
   - Red → `PARK: gate-red`.
   Each `BOOKKEEPING: <KEY> | prepared | <sha> | …` line is handled the same way; its open item: "push the
   prepared merge `<sha>` (a fast-forward of `<branch>` keeping both sides' added lines, no force-push)".
   - **Never push the prepared merge before the human's inbox answer.** On their yes:
     `git -C <worktree> merge --ff-only <sha>`, `git -C <worktree> push <the contract's remote> <branch>`,
     then the retarget the answer named (`gh pr edit <n> --base <default>`).
   A `not-prepared` or `not-needed` line of either kind changes nothing here; step 3 handles that ticket.
3. `python3 <mango>/scripts/mango_sched.py recheck --repo <repo> --tickets <KEY…> --prs <list> --default <default>`.
   Skip each ticket step 2 parked. For every other line but `current`:
   `git -C <repo> worktree add --detach $T <branch>`, then `git -C $T merge --no-commit --no-ff origin/<default>`.
   - A conflict → `PARK: conflict` in that ticket's doc, with the `RESTACK:` line's reason when it printed one.
   - Clean → run `config.test_command` in `$T` (and `proof.py` when the doc declares `PROTOCOL: v0.2`);
     red → `PARK: gate-red`.
   - `substantive` and green → list it as `re-review before merge: <KEY>`.
   Always `git worktree remove --force $T`. The PR branch is not changed.
3b. `python3 <mango>/scripts/mango_sched.py stakes --repo <repo> --tickets <KEY…> --prs <list> --default <default>`.
   Print every `STAKES:` line; each `re-review` → list it as `re-review before merge: <KEY>`.
4. Each `DONE … cleanup worktree`, and `<wt>/bookkeeping-*` once its PR is merged:
   `git -C <worktree> status --porcelain` empty → `git worktree remove <worktree>`; otherwise keep it.
   Print `CLEANUP: <n> removed | <m> kept`.
5. Tick: tickets waiting on a merged dependency are admitted now.
