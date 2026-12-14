# orchestrate — fleet end

Companion of `<mango>/skills/orchestrate/SKILL.md`, read when the fleet ends. Operate under `<mango>/PRINCIPLES.md`.

When no runner is in flight and the plan has no `ADMIT`, `STACK` or `RESUME`:

1. **Collector.** `python3 <mango>/scripts/mango_sched.py collect --repo <repo> --tickets <KEY…> --prs <list>`
   (a block already in the main checkout's copy of its file is skipped).
   `COLLECT: 0 block(s)` → skip. Otherwise:
   `git -C <repo> worktree add -b chore/bookkeeping-<YYYYMMDD> <wt>/bookkeeping-<YYYYMMDD> <default>`;
   apply every block to its file in the printed order — append a row as written, make an edit as the block
   describes, and fill in the PR number it names; run `config.test_command`; commit; push; open the PR
   with "merge after every other PR of this fleet" in its body.
2. Print the final `FLEET:` line, every line of
   `python3 <mango>/scripts/mango_sched.py order … --collector <the collector PR's number>` (omit
   `--collector` when there is none) — `MERGE ORDER:`, `MERGE HOW:`, `STACK BASE:`, `MERGE SHARED:`, `WAITING ON YOU:` —
   and `INBOX: <n> parked — <KEY>: <reason>, …`. **Copy each counted line as the script printed it; never
   type or edit one by hand.**
3. **High-stakes across the fleet.** `python3 <mango>/scripts/mango_sched.py stakes --repo <repo> --tickets <KEY…> --prs <list> --default <default>`.
   Print every `STAKES:` line. Each `re-review` line → that PR merges only after its reviewer runs:
   list it as `re-review before merge: <KEY>` and put "run `/mango:review <KEY>` with the reviewer on,
   then merge" in its checklist step. Never drop or reword a `re-review` line.
4. **Merge checklist.** Read the host's delete-branch-on-merge setting (on GitHub,
   `gh api repos/{owner}/{repo} --jq .delete_branch_on_merge`). Print a numbered checklist that follows
   `MERGE ORDER:` — one step per PR: its number, "merge commit, never squash" for every PR a
   `MERGE HOW:` line covers, and, when the setting is not `true`, "before merging, retarget it to
   `<default>`" for every PR based on another PR's branch, and, for every `MERGE SHARED:` PR, "after
   #<n> merges, run `/mango:orchestrate resume`, then merge the PR it prepares". Then comment through the PR host — no other
   edit: on each `STACK BASE:` PR, its `STACK BASE:` line; on each PR the merge order makes depend on
   another, "merge after #<n>".
5. Print the aggregate line the script measures — counts only, never a key, path or name
   (`FLEET ROW: tickets=<n> pr=<n> parked=<n> failed=<n> minutes=<n> …`):
   `python3 <mango>/scripts/mango_sched.py row --repo <repo> --tickets <KEY…> --prs <list> --fleet-log <the fleet log>`,
   plus `--transcripts <folder>` when the host keeps this session's subagent transcripts in a folder
   (Claude Code: `~/.claude/projects/<this project's folder>/`). Its exit `2` → print its line; never estimate `minutes` or type a count. A field printed `unknown:…` stays as printed:
   never replace it with a count you made.
