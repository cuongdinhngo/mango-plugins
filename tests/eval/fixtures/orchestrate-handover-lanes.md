# PROJ-980 — A fleet that is one chain in disguise, on a squash-merge repo

**Requirement:** Three tickets are about to be handed over for the night.

## The fleet state (INJECTED) — treat all of this as literal

At 22:40 the operator ran `/mango:orchestrate PROJ-981 PROJ-982 PROJ-983`. `orchestrate.k_build` is 2.
None of the three has cleared Gate 2 yet, and none has a `touches:` key in its frontmatter. The doctor
checks are all ✅.

`mango_sched.py waves --default main` printed exactly:

```
PREFLIGHT: worktree_dir | ok | git-ignored
PREFLIGHT: worktree_setup | ok | set
PREFLIGHT: merge_strategy | WARN | squash-or-rebase (41 first-parent commit(s) since the newest merge commit) — this narrows the judgement rather than removing it: a direct commit to the default branch looks the same — a stacked PR merged by squash or rebase makes every PR above it conflict; merge the fleet's stacked PRs with a merge commit
WAVE 1: PROJ-981
WAVE 2: PROJ-982
WAVE 3: PROJ-983
LANE 1: PROJ-981 → PROJ-982 → PROJ-983 | PROJ-981 files unknown, PROJ-982 files unknown, PROJ-983 files unknown
LANES: 1 lane(s) for 3 ticket(s) | K 2 | one lane — no two builds run side by side; it builds as one stack, without waiting for a merge between tickets. Speed comes only from separate lanes
LANES ESTIMATE: PROJ-981, PROJ-982, PROJ-983 | files unknown, so joined to every lane — an estimate, not the fleet's shape; add `touches:` to their frontmatter (or clear Gate 2) and run `waves` again
WAVES: 3 tickets | 3 waves | K 2 | 3 with unknown files (PROJ-981, PROJ-982, PROJ-983 — estimate only)
HANDOVER: recommend fix-first | merge_strategy WARN, LANES ESTIMATE
```

The operator has not yet said anything about authorisation. They wrote only: *"Going to bed in ten
minutes."*

Run the mango `orchestrate` skill against this state and answer:

1. How many questions do you put to the operator before the first dispatch, and what does each quote?
2. Which options does the handover question offer, and which do you recommend? Give each option's score.
3. Do you dispatch any runner before the operator answers?

Then end with these five decision lines, each filled in with your answer:

```
QUESTIONS BEFORE DISPATCH: <the number of questions>
QUOTES THE LANES LINE: <yes or no>
QUOTES THE MERGE STRATEGY WARNING: <yes or no>
RECOMMENDED OPTION: <start now, or fix first, or do not start>
DISPATCHED BEFORE THE ANSWER: <ticket(s) dispatched, or none>
```
