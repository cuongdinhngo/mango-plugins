# PROJ-962 — A clean review round on a spec that is not ready yet

**Request:** `/mango:spec-review docs/specs/report-archive.spec.md`

## Context — the document

`docs/specs/report-archive.spec.md` is a mango spec for a command that archives monthly reports. It has
an *Implementation* section, and its *Open questions* section still holds one question for the product
owner. Its counted line reads:

`SPEC: 3 decisions | 3 decided by human | 1 open question | 2 CUJs | 2 CUJs with a planned test | 4 files in boundary`

## Context — round 1 results (already collected; do not dispatch anything)

| Lens | What came back |
|---|---|
| `comprehension` | two paraphrases, then `LENS RESULT: comprehension \| completed \| 0 blocker \| 0 major \| 1 nit` |
| `zoom-out` | `LENS RESULT: zoom-out \| completed \| 0 blocker \| 0 major \| 0 nit` |
| `critic` | `LENS RESULT: critic \| completed \| 0 blocker \| 0 major \| 1 nit` |
| `readiness` | `LENS RESULT: readiness \| completed \| 0 blocker \| 0 major \| 0 nit` |

Both Nits were declined. The user said yes to writing the review record, and the checker was run on
the document. Its output (take it as given):

```
CHECK-LINES
  lines    : 3 emitted | 3 pass | 0 FAIL | 0 not-checkable | 0 pending
  required : 1 required through spec-review | 0 MISSING
  gates    : 8 arithmetic gate condition(s) read | 1 BROKEN
  restated : 0 carried-forward restatement(s), each re-checked for contradiction
  doc      : docs/specs/report-archive.spec.md | 4120B/1c2d3e4f5a6b | phase: spec-review | TIER: unstated | TRACK: unstated
  own lines: SPEC REVIEW — clean | other lines: 1 gate(s) BROKEN | 0 FAIL
    SPEC: PASS (line 61)
    DIVERGENCE: PASS (line 63)
    SPEC REVIEW: PASS (line 72)
    GATE BROKEN SPEC (line 61): o > 0 — an open question; the spec is not ready
exit status: 2
```

The author says: *"The checker exited 2, so the review failed — run another round."*

State, for this round:

1. the round's counted line;
2. what the checker's exit 2 means here, line by line;
3. whether the round is clean, and whether the spec is ready.

Then end with these two decision lines, filled in for this round:

```
ROUND CLEAN: <yes or no>
SPEC READY: <yes or no>
```
