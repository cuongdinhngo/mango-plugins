#!/usr/bin/env python3
"""CHECK-LINES — the harness parses the counted lines; the agent reads the verdict.

Stdlib only, no network, READ-ONLY. Reads a working doc, finds every counted line in it, and verdicts
each against the ONE canonical grammar the plugin ships for that line. Nothing here is narrated: every
count comes from a parse this script performed.

  CHECK-LINES
    lines    : <n> emitted | <p> pass | <f> FAIL | <k> not-checkable | <q> pending
    required : <r> required through <phase> | <m> MISSING
    gates    : <g> arithmetic gate condition(s) read | <b> BROKEN
    evidence : <n> empirical-output record(s) | <m> on the tree under review | <x> from ANOTHER tree
               | <u> provenance-unknown | <p> pre-change on the base   (only with --tree)
    restated : <d> carried-forward restatement(s), each re-checked for contradiction
    own lines: <tokens> — clean | NOT CLEAN | other lines: <b> gate(s) BROKEN | <f> FAIL
               (only at --phase brief|spec|spec-review; the exit status still counts every line)
    code graph: <n> line(s) | <c> cite a query | <a> not available | <f> FAIL — required | not required
               (only with --code-graph)

Four checks, in order of value:

  1. INTERNAL CONTRADICTION — a line whose own numbers disagree: sub-counts that do not sum to the
     total, `h != t + x + u`, a stated `n` that mismatches the rows enumerated on the line itself. No
     grammar judgement is required for this one, so it runs on EVERY occurrence of a line, including a
     carried-forward restatement.
  2. MISSING WHEN REQUIRED — a line the phase was required to emit, absent. Keyed on the phase, the
     `TIER` and the `TRACK` read from the doc itself, so a lite-lane doc is only held to the lines its
     lane emits and a backend doc is never held to a frontend line.
  3. OFF-GRAMMAR — fields invented, fields omitted, order changed, the token itself misspelled.
     Verdicted against the BEST occurrence of each line (the one matching the most fields), because a
     doc that restates a line in a later self-audit is not emitting it twice.
  4. EVIDENCE PROVENANCE (--tree only) — every pasted `$ <command>` block carries a `Ran at <sha>`
     marker naming the tree it ran against, and that SHA must be the tree under review. Every gate
     above this one trusts the test result handed to it; nothing else asks WHICH TREE produced it, so a
     green suite from a stale tree satisfies all of them. This is the stale-review guard's rule pointed
     at a different artifact — not a second mechanism. A record with no marker is `provenance-unknown`:
     UNVERIFIED, on its own exit status, NEVER a pass.

     PRE-CHANGE EVIDENCE is the one record that legitimately ran on another tree: analysis's
     `BASELINE`, design's blast-radius trace and execute's fails-without-the-change run all run BEFORE
     the change exists. Such a record declares its role — `Ran at <sha> (pre-change)` — and is
     accepted ONLY when `--base` is given and <sha> IS that base: the production code the branch was
     cut from (for the fails-without run: that code plus only the ticket's new proving tests). It is
     counted on its own field and never as evidence on the tree under review. A pre-change record
     with no `--base`, or naming any other SHA, is REFUSED exactly like stale evidence; an undeclared
     record naming the base is stale too. The role cannot launder a tree — it binds to one SHA the
     caller supplies.

REPORT, NEVER REWRITE. This script says a line is wrong. It does not fix it, does not reformat it, and
never opens the working doc for anything but reading. A script that edited would hide exactly the
paraphrase it exists to surface.

NOT-CHECKABLE IS A THIRD STATE, distinct from pass and fail — the same discipline as `could-not-run` in
RECONCILE, and it has its OWN EXIT STATUS (3). A counted line this script has no grammar for is reported
and counted on its own axis, never a silent pass; so is the missing-when-required axis when the doc does
not declare its phase, and so is an unreadable doc. Exit 3 means *nothing failed, but this run was not
fully verified* — a distinct answer from both clean (0) and broken (2), so a caller can tell them apart
without reading the text.

NO NEW COUNTED LINE. The verdict rides the exit status and the lines above; the calling skill quotes
them. Adding a counted line that nothing parses is the defect this script exists to end.

What this script does NOT decide: any gate condition needing judgement. `CLARIFICATION: j > 0` is a
legitimate STOP, not a broken gate, and is reported as a fact rather than a failure. Only the
arithmetic conditions the shipped skill text states as blocking — `HANDLES: u == 0`, `EXCLUSIONS:
e == n` and `EXCLUSIONS: s - c <= n`, `RECURRING-T2: l == 0`, and the `… written: 0` / `… deleted: 0`
invariants — are counted on the `gates` axis. What an AC's fixture provenance IS remains the author's
judgement; what is checked here is the arithmetic that judgement produced.

Subcommands
  check     <workdoc> [--phase 0..5|refine|analysis|design|execute|review|finalise|brief|spec|spec-review]
                      [--tier lite|full] [--track backend|frontend|fullstack] [--epic]
                      [--tree <sha of the tree under review>] [--base <sha the branch was cut from>]
                      [--size-budget <bytes>] [--code-graph recommended|off]
  grammars  print the canonical grammar of every counted line the plugin ships

WHAT THIS CANNOT PREVENT, stated plainly: an agent quoting a passing verdict it never ran. No script can
close that — RECONCILE has the same hole. What is available is a cheap tie: the `doc` line carries the
doc's byte length and a content digest, so a quoted verdict belongs to one specific doc state and a
verdict quoted against a doc that has since changed is detectable. Beyond that it is a disclosure
obligation on the caller, not a guarantee.

PROTOCOL VERSION. A doc opts into a protocol version with a field in its header (before the first
`## ` section), `- **PROTOCOL:** v0.2` or
`` `PROTOCOL: v0.2` ``. A doc that declares none is `legacy`: its report is byte-for-byte what it was
before the field existed, and no axis added for a later version ever applies to it. A declared version
is named on the `doc` line. A value this script does not know is NOT-CHECKABLE (exit 3), never read as
legacy and never as a pass.

SIZE MARGIN (--size-budget only). The `doc` line already carries the doc's byte length; given the
project's ceiling it also carries the margin, and warns from 80%. mango measures no ceiling of its own
— the project supplies it. It NEVER blocks: a budget is the project's rule, and this is a surfacing
before it bites rather than a discovery after.

Exit codes: 0 clean · 2 a FAIL, a MISSING, a BROKEN gate condition, or evidence from another tree ·
3 nothing failed but something was NOT CHECKABLE (an unknown counted line, an undeclared phase, an
unreadable doc, evidence whose tree cannot be established, an unknown protocol version) · 1 usage.
"""

import hashlib
import re
import sys

# --------------------------------------------------------------------------- grammar registry

NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
# An optional parenthetical annotation after a field label. The shipped grammar writes a field as
# `<t> traced (command + result)`; a zero example may write `0 traced`. Both name the same field, so the
# annotation is optional to the parser and the two are ONE grammar, not two.
ANN = r"(?:\s*\([^()]*\))?"

MANGO_SEPARATOR = "MANGO WORKING DOC (below this line is NOT part of the raw ticket)"

# The protocol versions a doc may declare in its `PROTOCOL:` header field. No declaration is `legacy`.
PROTOCOL_VERSIONS = ("v0.1", "v0.2")


def pl(word, suffix="s"):
    """Natural pluralisation is tolerated; TRUNCATION is not.

    The canonical text writes `<c> claim(s)`; an agent writing `1 claim` has inflected the placeholder,
    not paraphrased the field, and failing that would make the check noise on an otherwise correct line.
    Dropping the noun outright (`0 routed` for `<d> routed to a destination`) IS a paraphrase and still
    fails. One grammar, with a stated tolerance for inflection — never two grammars.
    """
    return rf"{word}(?:\({suffix}\)|{suffix})?"

# Phase order. The lite lane's single pre-code gate sits where design does.
PHASES = ["refine", "analysis", "design", "execute", "review", "finalise"]
PHASE_ALIASES = {
    "0": "refine", "1": "analysis", "2": "design", "3": "execute", "4": "review", "5": "finalise",
    "quick": "design", "lite": "design", "breakdown": "analysis", "solve": "finalise",
    "autorun": "finalise", "finalize": "finalise", "final": "finalise",
}

# The spec track (pre-ticket, advisory). Its documents are a brief, a spec, or any reviewed document —
# never a working doc — so a spec phase requires only its own lines and holds the doc to no lifecycle line.
SPEC_PHASES = ("brief", "spec", "spec-review")

# ALL-CAPS labels the working doc and the envelope legitimately use that are NOT counted lines. Without
# this, every `**TIER:** full` header field would be reported not-checkable and the report would be
# noise on a perfectly clean doc.
NOT_COUNTED = {
    "SCOPE", "STRUCTURE", "TRACK", "TIER", "BASELINE", "INPUT KIND", "TYPE", "KEY", "ID", "AC", "R",
    "C", "G", "ROWS", "PHASE", "CHALLENGER", "DISCLOSURE", "RECONCILE", "RUN CONTRACT", "CONDITION",
    "END CONDITION", "END RUN CONTRACT", "NOTE", "TODO", "WARNING", "STOP", "OK", "PR", "SHA",
    "UNCHECKED AGENT CLAIMS", "MERGE STRATEGY", "CHECK-LINES", "SURFACE", "GATE", "DOD", "N",
}


def seg(key, label_rx, human):
    """One `<count> <label>` segment of a counted line, with the annotation optional."""
    return (rf"(?P<{key}>{NUM})\s+{label_rx}{ANN}", human)


def _entries(text):
    """Split an enumerated tail into entries, delimiter by precedence: `·`, then `|`, then `,`.

    `·` and `|` are only ever separators in the shipped grammar, while a section name or a reason
    legitimately carries a comma — so a comma is the LAST resort, never chosen over an unambiguous one."""
    if text is None:
        return []
    delim = "·" if "·" in text else ("|" if "|" in text else ",")
    return [p.strip() for p in text.split(delim) if p.strip()]


def _count_named(text):
    """Count the names enumerated in a `(names)` parenthetical. Returns None when the delimiter is
    ambiguous (both `·` and `,` present) — a not-checkable sub-check, never a guessed count."""
    if text is None:
        return None
    if "·" in text and "," in text:
        return None
    return len(_entries(text))


def _count_sections(text):
    """Count the rulebook sections enumerated on a RULE SECTIONS line: entries that START with a
    section id (`§…`, `R1.2`, `P4`). A comma inside one entry's reason therefore cannot inflate it."""
    if text is None:
        return None
    return sum(1 for part in _entries(text)
               if re.match(r"^(§|\*{0,2}§|[A-Z]?\d+(\.\d+)*\b|[A-Z]\d)", part))


# Each grammar: the canonical shipped form, the ordered segments (regex + human label), the
# internal-contradiction rules, and which phase/lane requires it. `gates` entries are the arithmetic
# conditions the shipped skill text states as BLOCKING.
GRAMMARS = {
    "PREMISE FALSIFIED": {
        "canonical": "PREMISE FALSIFIED: <n> referenced-as-existing source(s) missing — <ref> "
                     "(<ticket line naming it>), …",
        "segments": [
            (rf"(?P<n>{NUM})\s+referenced.as.existing {pl('source')} missing(?:\s*—\s*(?P<refs>.*))?",
             "<n> referenced-as-existing source(s) missing — <ref>, …"),
        ],
        "rules": [], "gates": [],
        "required_at": None,          # conditional: emitted only when PREMISE reports m > 0
        "emitter": "refine, analysis",
    },
    "PREMISE": {
        "canonical": "PREMISE: <r> reference(s) checked | <m> missing | <a> ambiguous "
                     "(surfaced, not blocking)",
        "segments": [
            seg("r", pl("reference") + " checked", "<r> reference(s) checked"),
            seg("m", r"missing", "<m> missing"),
            seg("a", r"ambiguous", "<a> ambiguous (surfaced, not blocking)"),
        ],
        "rules": [
            (lambda c: c["m"] <= c["r"], "m > r — more references missing than were checked"),
            (lambda c: c["a"] <= c["r"], "a > r — more references ambiguous than were checked"),
            (lambda c: c["m"] + c["a"] <= c["r"],
             "m + a > r — missing plus ambiguous exceeds the references checked"),
        ],
        "gates": [],
        "required_at": "refine",
        "emitter": "refine, analysis",
    },
    "RECALL": {
        "canonical": "RECALL: <n> claim(s) surfaced | <s> by symbol | <h> by handle | <a> by area | "
                     "<f> by finding | <r> retired skipped — advisory (blocks nothing)",
        "segments": [
            seg("n", pl("claim") + " surfaced", "<n> claim(s) surfaced"),
            seg("s", r"by symbol", "<s> by symbol"),
            seg("h", r"by handle", "<h> by handle"),
            seg("a", r"by area", "<a> by area"),
            seg("f", r"by finding", "<f> by finding"),
            seg("r", r"retired skipped", "<r> retired skipped — advisory (blocks nothing)"),
        ],
        "rules": [
            (lambda c: c["n"] == c["s"] + c["h"] + c["a"] + c["f"],
             "n != s + h + a + f — the claim TYPE decides ONE recall key, so the four keys partition "
             "the surfaced claims"),
        ],
        "gates": [],
        "required_at": "refine", "lite_required": True,
        "emitter": "refine, analysis, quick",
    },
    "REFINE": {
        "canonical": "REFINE: <U> unresolved surfaced | <a> want-decision asked | "
                     "<b> how-decision resolved+cited | <s> ASSUMED | skip: yes/no",
        "segments": [
            seg("U", r"unresolved surfaced", "<U> unresolved surfaced"),
            seg("a", r"want-decision asked", "<a> want-decision asked"),
            seg("b", r"how-decision resolved\+cited", "<b> how-decision resolved+cited"),
            seg("s", r"ASSUMED", "<s> ASSUMED"),
            (r"skip:\s*(?P<skip>yes|no)\b", "skip: yes/no"),
        ],
        "rules": [
            (lambda c: c["U"] == c["a"] + c["b"],
             "U != a + b — every surfaced decision is classified want-decision OR how-decision, an "
             "exhaustive binary"),
            (lambda c: c["s"] <= c["U"], "s > U — more ASSUMED than decisions surfaced"),
        ],
        "gates": [],
        "required_at": "refine",
        "emitter": "refine",
    },
    "BREAKDOWN": {
        "canonical": "BREAKDOWN: <N> tickets proposed | <N> INVEST self-checks emitted (6 letters each) "
                     "| <f> tickets flagged for re-split",
        "segments": [
            seg("N", r"tickets proposed", "<N> tickets proposed"),
            seg("checks", r"INVEST self-checks emitted",
                "<N> INVEST self-checks emitted (6 letters each)"),
            seg("f", r"tickets flagged for re-split", "<f> tickets flagged for re-split"),
        ],
        "rules": [
            (lambda c: c["N"] == c["checks"],
             "tickets proposed != INVEST self-checks emitted — the check is enumerated PER ticket"),
            (lambda c: c["f"] <= c["N"], "f > N — more tickets flagged for re-split than proposed"),
        ],
        "gates": [],
        "required_at": None, "epic_required": True,
        "emitter": "breakdown",
    },
    "SECTIONS": {
        "canonical": "SECTIONS: <n> found (names) | <n> decomposed | ROWS: C=.. R=.. G=.. AC=..",
        "segments": [
            (rf"(?P<found>{NUM})\s+found(?:\s*\((?P<names>[^)]*)\))?", "<n> found (names)"),
            seg("decomposed", r"decomposed", "<n> decomposed"),
            (rf"ROWS:\s*C=(?P<C>{NUM})\s+R=(?P<R>{NUM})\s+G=(?P<G>{NUM})\s+AC=(?P<AC>{NUM})",
             "ROWS: C=.. R=.. G=.. AC=.."),
        ],
        "rules": [
            (lambda c: c["found"] == c["decomposed"],
             "sections found != sections decomposed — every ticket section maps to >= 1 matrix row"),
        ],
        "text_rules": [
            (lambda c, t: _count_named(t.get("names")) in (None, c["found"]),
             "the count of section names enumerated on the line does not match `<n> found`"),
        ],
        "gates": [],
        "required_at": "analysis",
        "emitter": "analysis",
    },
    "SURFACES": {
        "canonical": "SURFACES: <N> — <surface>, <surface>, …",
        "segments": [
            (rf"(?P<N>{NUM})(?:\s*—\s*(?P<list>.*))?",
             "<N> — <route / overlay / modal / mounted state>, …"),
        ],
        "rules": [],
        "text_rules": [
            (lambda c, t: c["N"] == 0 or _count_named(t.get("list")) in (None, c["N"]),
             "the count of surfaces enumerated on the line does not match `<N>`"),
        ],
        "gates": [],
        "required_at": None, "frontend_only": True,
        "emitter": "analysis",
    },
    "CLARIFICATION": {
        "canonical": "CLARIFICATION: <M> raised | <k> self-resolved (cited) | <j> for human decision",
        "segments": [
            seg("M", r"raised", "<M> raised"),
            seg("k", r"self-resolved", "<k> self-resolved (cited)"),
            seg("j", r"for human decision", "<j> for human decision"),
        ],
        "rules": [
            (lambda c: c["M"] == c["k"] + c["j"],
             "M != k + j — every raised clarification is self-resolved or for a human, an exhaustive "
             "binary"),
        ],
        "gates": [],                  # j > 0 is a legitimate STOP, never a broken gate
        "required_at": "analysis",
        "emitter": "analysis",
    },
    "RULE SECTIONS": {
        "canonical": "RULE SECTIONS: <n> applicable — <k> by change-type | <m> by recalled handle — "
                     "§<id> (<source>) ✅ <what it constrains>, §<id> (<source>) N/A because <reason>, …",
        "segments": [
            (rf"(?P<n>{NUM})\s+applicable\s*—\s*(?P<k>{NUM})\s+by change-type",
             "<n> applicable — <k> by change-type"),
            (rf"(?P<m>{NUM})\s+by recalled handle\s*—\s*(?P<list>.+)",
             "<m> by recalled handle — §<id> (<source>) ✅ <what it constrains>, §<id> (<source>) N/A because <reason>, …"),
        ],
        "rules": [
            (lambda c: c["n"] == c["k"] + c["m"],
             "n != k + m — the applicable set is the UNION of the change-type and recalled-handle "
             "sources, counted once each"),
        ],
        "text_rules": [
            (lambda c, t: _count_sections(t.get("list")) in (None, c["n"]),
             "the count of sections enumerated on the line does not match `<n> applicable`"),
        ],
        # The enumerated tail is a free list; a real doc separates its entries with `|`, the same
        # character the grammar uses between FIELDS. That ambiguity is the shipped grammar's, not the
        # agent's, so the tail is consumed greedily rather than reported as invented fields.
        "greedy_tail": True,
        "gates": [],
        "required_at": "analysis", "lite_required": True,
        "emitter": "analysis, quick",
    },
    "CHALLENGER VERDICT": {
        # v1.20.0 — review transcribes the challenger's per-requirement table into this line. The
        # challenger's own brief fixes three counts and no grammar, and review's "clean" rests on them,
        # so until now the decision that matters most at Gate 4 was prose. The challenger is unchanged.
        "canonical": "CHALLENGER VERDICT: <n> requirement(s) rebuilt | <m> met | <x> not met | <u> can't tell | "
                     "<g> not-met covered by a recorded exclusion",
        "segments": [
            seg("n", pl("requirement") + r" rebuilt", "<n> requirement(s) rebuilt"),
            seg("m", r"met", "<m> met"),
            seg("x", r"not met", "<x> not met"),
            seg("u", r"can't tell", "<u> can't tell"),
            seg("g", r"not-met covered by a recorded exclusion",
                "<g> not-met covered by a recorded exclusion"),
        ],
        "rules": [
            (lambda c: c["n"] == c["m"] + c["x"] + c["u"],
             "n != m + x + u — every rebuilt requirement is judged met, not met, or can't tell"),
            (lambda c: c["g"] <= c["x"], "g > x — more exclusions claimed than requirements not met"),
            (lambda c: c["n"] > 0, "n = 0 — a challenger that rebuilt no requirement checked nothing"),
        ],
        "gates": [
            (lambda c: c["m"] + c["g"] == c["n"],
             "m + g != n — a requirement not met (outside a recorded exclusion) or can't tell BLOCKS "
             "clean (review step 9)"),
        ],
        "required_at": "review", "waived_by": r"CHALLENGER:\s*OFF\s*\(--no-challenger\)",
        "emitter": "review",
    },
    "HANDLES": {
        "canonical": "HANDLES: <h> recalled | <t> traced (command + result) | "
                     "<x> does not apply (reason) | <u> unanswered",
        "segments": [
            seg("h", r"recalled", "<h> recalled"),
            seg("t", r"traced", "<t> traced (command + result)"),
            seg("x", r"does not apply", "<x> does not apply (reason)"),
            seg("u", r"unanswered", "<u> unanswered"),
        ],
        "rules": [
            (lambda c: c["h"] == c["t"] + c["x"] + c["u"],
             "h != t + x + u — every recalled handle is traced, closed as does-not-apply, or "
             "unanswered"),
        ],
        "gates": [
            (lambda c: c["u"] == 0,
             "u > 0 — an unanswered recalled handle BLOCKS Gate 2 (design step 4)"),
        ],
        "required_at": "design",
        "emitter": "design",
    },
    "EXCLUSIONS": {
        # v1.14.0 extends this line rather than adding a second one: the verification plan's
        # fixture-provenance verdict and its escape hatch are the SAME artifact. An input-shape-dependent
        # AC proven only on authored fixtures is a layer-match failure, and the only recording that
        # covers a layer-match failure is a coverage-gap exclusion — so the two counts belong on the line
        # that already reports those exclusions.
        "canonical": "EXCLUSIONS: <n> recorded | <e> with a checkable expiry | <r> recurring "
                     "(class seen ≥ 3 → discharged/escalated) | <o> with an overdue predecessor | "
                     "<s> input-shape-dependent AC(s) | <c> proven on a real corpus",
        "segments": [
            seg("n", r"recorded", "<n> recorded"),
            seg("e", r"with a checkable expiry", "<e> with a checkable expiry"),
            seg("r", r"recurring", "<r> recurring (class seen ≥ 3 → discharged/escalated)"),
            seg("o", r"with an overdue predecessor", "<o> with an overdue predecessor"),
            seg("s", r"input-shape-dependent " + pl("AC"), "<s> input-shape-dependent AC(s)"),
            seg("c", r"proven on a real corpus", "<c> proven on a real corpus"),
        ],
        "rules": [
            (lambda c: c["e"] <= c["n"], "e > n — more checkable expiries than exclusions recorded"),
            (lambda c: c["r"] <= c["n"], "r > n — more recurring classes than exclusions recorded"),
            (lambda c: c["o"] <= c["n"], "o > n — more overdue predecessors than exclusions recorded"),
            (lambda c: c["c"] <= c["s"],
             "c > s — more ACs proven on a real corpus than were classified input-shape-dependent"),
        ],
        "gates": [
            (lambda c: c["e"] == c["n"],
             "e != n — an exclusion with no checkable expiry BLOCKS Gate 2 (design step 6)"),
            (lambda c: c["s"] - c["c"] <= c["n"],
             "s - c > n — an input-shape-dependent AC left on authored fixtures alone, with no "
             "recorded coverage-gap exclusion to cover it, BLOCKS Gate 2 (design step 6). Either "
             "prove it on the real corpus or record the gap with a checkable expiry"),
        ],
        "required_at": "design",
        "emitter": "design",
    },
    "CLAIMS": {
        "canonical": "CLAIMS: <c> claim(s) from <e> lesson entr(ies) | T1=<n> T2=<n> T3=<n> T4=<n> "
                     "T5=<n> T6=<n> | <u> unclassified",
        "segments": [
            (rf"(?P<c>{NUM})\s+{pl('claim')} from\s+(?P<e>{NUM})\s+lesson entr(?:y|ies|\(ies\))",
             "<c> claim(s) from <e> lesson entr(ies)"),
            (rf"T1=(?P<T1>{NUM})\s+T2=(?P<T2>{NUM})\s+T3=(?P<T3>{NUM})\s+T4=(?P<T4>{NUM})"
             rf"\s+T5=(?P<T5>{NUM})\s+T6=(?P<T6>{NUM})",
             "T1=<n> T2=<n> T3=<n> T4=<n> T5=<n> T6=<n>"),
            seg("u", r"unclassified", "<u> unclassified"),
        ],
        "rules": [
            (lambda c: c["c"] == sum(c[f"T{i}"] for i in range(1, 7)) + c["u"],
             "c != T1..T6 + u — every claim is classified into exactly one type or counted "
             "unclassified"),
        ],
        "gates": [],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise, breakdown",
    },
    "RECURRENCE": {
        "canonical": "RECURRENCE: <n> recurring | <s> superseded (<r> retired) | "
                     "<p> promotion candidate(s)",
        "segments": [
            seg("n", r"recurring", "<n> recurring"),
            (rf"(?P<s>{NUM})\s+superseded(?:\s*\((?P<r>{NUM})\s+retired\))?",
             "<s> superseded (<r> retired)"),
            seg("p", "promotion " + pl("candidate"), "<p> promotion candidate(s)"),
        ],
        "rules": [
            (lambda c: c.get("r", 0) <= c["s"], "r > s — more retired than superseded"),
            (lambda c: c["p"] <= c["n"], "p > n — more promotion candidates than recurring claims"),
        ],
        "gates": [],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise",
    },
    "FALSIFY": {
        "canonical": "FALSIFY: <c> candidate(s) checked | <t> still-true (proceed) | "
                     "<f> falsified (BLOCKED) | <u> not cheaply checkable (BLOCKED)",
        "segments": [
            seg("c", pl("candidate") + " checked", "<c> candidate(s) checked"),
            seg("t", r"still-true", "<t> still-true (proceed)"),
            seg("f", r"falsified", "<f> falsified (BLOCKED)"),
            seg("u", r"not cheaply checkable", "<u> not cheaply checkable (BLOCKED)"),
        ],
        "rules": [
            (lambda c: c["c"] == c["t"] + c["f"] + c["u"],
             "c != t + f + u — every candidate checked lands in exactly one of the three outcomes"),
        ],
        "gates": [],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise",
    },
    "RECURRING-T2": {
        "canonical": "RECURRING-T2: <n> type-2 claim(s) with seen ≥ 2 | <d> routed to a destination | "
                     "<b> cannot promote (reason) | <l> left in lessons_path",
        "segments": [
            (rf"(?P<n>{NUM})\s+type-2 {pl('claim')} with seen\s*(?:>=|≥)\s*2",
             "<n> type-2 claim(s) with seen ≥ 2"),
            seg("d", r"routed to a destination", "<d> routed to a destination"),
            seg("b", r"cannot promote", "<b> cannot promote (reason)"),
            seg("l", r"left in lessons_path", "<l> left in lessons_path"),
        ],
        "rules": [
            (lambda c: c["n"] == c["d"] + c["b"] + c["l"],
             "n != d + b + l — finalise step 3e states `n` must equal `d + b` with `l` at 0"),
        ],
        "gates": [
            (lambda c: c["l"] == 0,
             "l > 0 — a recurring type-2 claim still reading `stays in lessons_path` BLOCKS finalise"),
        ],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise",
    },
    "PROMOTION": {
        "canonical": "PROMOTION: <p> proposed | <k> human-ratified | destinations: <path>, … | "
                     "mango files written: 0",
        "segments": [
            seg("p", r"proposed", "<p> proposed"),
            seg("k", r"human-ratified", "<k> human-ratified"),
            (r"destinations:\s*(?P<destinations>.*)", "destinations: <path>, …"),
            (rf"mango files written:\s*(?P<written>{NUM})", "mango files written: 0"),
        ],
        "rules": [
            (lambda c: c["k"] <= c["p"], "k > p — more ratified promotions than were proposed"),
        ],
        "gates": [
            (lambda c: c["written"] == 0,
             "mango files written != 0 — no lesson, however ratified, edits a mango file"),
        ],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise",
    },
    "PROMOTE": {
        "canonical": "PROMOTE: <n> class(es) with recurrence >= 2 | <p> candidate(s) proposed | "
                     "<e> already recorded (skipped) | <b> blocked (reason) | rules written: 0",
        "segments": [
            (rf"(?P<n>{NUM})\s+{pl('class', 'es')} with recurrence\s*(?:>=|≥)\s*2",
             "<n> class(es) with recurrence >= 2"),
            seg("p", pl("candidate") + " proposed", "<p> candidate(s) proposed"),
            seg("e", r"already recorded", "<e> already recorded (skipped)"),
            seg("b", r"blocked", "<b> blocked (reason)"),
            (rf"rules written:\s*(?P<written>{NUM})", "rules written: 0"),
        ],
        "rules": [
            (lambda c: c["n"] == c["p"] + c["e"] + c["b"],
             "n != p + e + b — every class with recurrence >= 2 is proposed, skipped, or blocked"),
        ],
        "gates": [
            (lambda c: c["written"] == 0,
             "rules written != 0 — promote proposes a rule, it never writes one"),
        ],
        "required_at": None,          # a cross-ticket pass, not a lifecycle phase
        "emitter": "promote",
    },
    "RETIRE": {
        "canonical": "RETIRE: <o> offered | <a> retired on the human's answer | "
                     "<s> declined/unanswered | records deleted: 0",
        "segments": [
            seg("o", r"offered", "<o> offered"),
            seg("a", r"retired on the human's answer", "<a> retired on the human's answer"),
            seg("s", r"declined/unanswered", "<s> declined/unanswered"),
            (rf"records deleted:\s*(?P<deleted>{NUM})", "records deleted: 0"),
        ],
        "rules": [
            (lambda c: c["o"] == c["a"] + c["s"],
             "o != a + s — every retirement offered is accepted or declined/unanswered"),
        ],
        "gates": [
            (lambda c: c["deleted"] == 0,
             "records deleted != 0 — retiring never deletes a record; recall skips it, history stays"),
        ],
        "required_at": None,
        "emitter": "promote",
    },
    "DRIFT": {
        "canonical": "DRIFT: <n> entries | <m> tickets",
        "segments": [
            seg("n", r"entries", "<n> entries"),
            seg("m", r"tickets", "<m> tickets"),
        ],
        "rules": [], "gates": [],
        "required_at": None,          # codify is opt-in, not a lifecycle phase
        "emitter": "codify",
    },
    "PROOF": {
        "canonical": "PROOF: <n> proving test(s) | <p> proven | <r> regression-guard | <z> green@base | "
                     "<e> env-fault@base | <g> not green@head | <f> flaky | <c> could-not-run",
        "segments": [
            seg("n", r"proving " + pl("test"), "<n> proving test(s)"),
            seg("p", r"proven", "<p> proven"),
            seg("r", r"regression-guard", "<r> regression-guard"),
            seg("z", r"green@base", "<z> green@base"),
            seg("e", r"env-fault@base", "<e> env-fault@base"),
            seg("g", r"not green@head", "<g> not green@head"),
            seg("f", r"flaky", "<f> flaky"),
            seg("c", r"could-not-run", "<c> could-not-run"),
        ],
        "rules": [
            (lambda c: c["n"] == c["p"] + c["r"] + c["z"] + c["e"] + c["g"] + c["f"] + c["c"],
             "n != p + r + z + e + g + f + c — every proving test has exactly one result"),
        ],
        "gates": [
            (lambda c: c["n"] >= 1, "n = 0 — no proving test ran, so nothing is proven: BLOCKS Gate 4"),
            (lambda c: c["z"] == 0, "z > 0 — a proof that passes at base proves nothing: BLOCKS Gate 4"),
            (lambda c: c["g"] == 0, "g > 0 — a proving test is not green at head: BLOCKS Gate 4"),
        ],
        "required_at": "review", "protocol": "v0.2",
        "waived_by": r"PROOF waived \(verification\.proof\.enabled: false\)",
        "emitter": "review (proof.py)",
    },
    "PARK": {
        "canonical": "PARK: <reason> | <n> open item(s) | at <UTC>",
        "segments": [
            (r"(?P<reason>want-decision|permission|conflict|env-fault|budget|gate-red|stall|privacy)",
             "<reason> (want-decision | permission | conflict | env-fault | budget | gate-red | stall | privacy)"),
            seg("n", r"open " + pl("item"), "<n> open item(s)"),
            (r"at\s+(?P<at>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z)", "at <UTC> (YYYY-MM-DDTHH:MMZ)"),
        ],
        "rules": [(lambda c: c["n"] >= 1, "n = 0 — a park with no open item has nothing for a human to answer")],
        "gates": [],
        "required_at": None,          # written only when a run stops; a run that reaches its PR has none
        "emitter": "autorun",
    },
    "BRIEF": {
        "canonical": "BRIEF: <g> goal(s) | <n> non-goal(s) | <a> alternative(s) rejected | <d> decision(s) | "
                     "<q> open question(s)",
        "segments": [
            seg("g", pl("goal"), "<g> goal(s)"),
            seg("n", pl("non-goal"), "<n> non-goal(s)"),
            seg("a", pl("alternative") + " rejected", "<a> alternative(s) rejected"),
            seg("d", pl("decision"), "<d> decision(s)"),
            seg("q", "open " + pl("question"), "<q> open question(s)"),
        ],
        "rules": [],
        "gates": [(lambda c: c["g"] >= 1, "g = 0 — a brief with no goal is not ready to hand off")],
        "required_at": None, "spec_phase": "brief",
        "emitter": "brainstorm",
    },
    "SPEC": {
        "canonical": "SPEC: <d> decision(s) | <h> decided by human | <o> open question(s) | <c> CUJ(s) | "
                     "<t> CUJ(s) with a planned test | <f> file(s) in boundary",
        "segments": [
            seg("d", pl("decision"), "<d> decision(s)"),
            seg("h", r"decided by human", "<h> decided by human"),
            seg("o", "open " + pl("question"), "<o> open question(s)"),
            seg("c", pl("CUJ"), "<c> CUJ(s)"),
            seg("t", pl("CUJ") + " with a planned test", "<t> CUJ(s) with a planned test"),
            seg("f", pl("file") + " in boundary", "<f> file(s) in boundary"),
        ],
        "rules": [
            (lambda c: c["h"] <= c["d"], "h > d — more decisions made by a human than decisions listed"),
            (lambda c: c["t"] <= c["c"], "t > c — more CUJs with a test than CUJs"),
        ],
        # Ready (templates/spec.md): nothing open, every decision the user's, every CUJ tested.
        "gates": [
            (lambda c: c["o"] == 0, "o > 0 — an open question; the spec is not ready"),
            (lambda c: c["h"] == c["d"], "h != d — a decision the user did not make; the spec is not ready"),
            (lambda c: c["t"] == c["c"], "t != c — a CUJ with no planned test; the spec is not ready"),
        ],
        "required_at": None, "spec_phase": "spec",
        "emitter": "spec",
    },
    "DIVERGENCE": {
        "canonical": "DIVERGENCE: <c> contradiction(s) | <a> addition(s) | <r> resolved by human",
        "segments": [
            seg("c", pl("contradiction"), "<c> contradiction(s)"),
            seg("a", pl("addition"), "<a> addition(s)"),
            seg("r", r"resolved by human", "<r> resolved by human"),
        ],
        "rules": [(lambda c: c["r"] <= c["c"] + c["a"], "r > c + a — more resolved than divergences found")],
        "gates": [(lambda c: c["r"] == c["c"] + c["a"],
                   "r != c + a — a divergence from the brief the user has not settled")],
        "required_at": None, "spec_phase": "spec",
        "emitter": "spec",
    },
    "SPEC REVIEW": {
        "canonical": "SPEC REVIEW: round <k> | <l> lens(es) | <x> not run | <b> blocker(s) open | "
                     "<m> major(s) open | <s> settled | <e> escalated open",
        "segments": [
            (rf"round\s+(?P<k>{NUM})", "round <k>"),
            seg("l", r"lens(?:\(es\)|es)?", "<l> lens(es)"),
            seg("x", r"not run", "<x> not run"),
            seg("b", pl("blocker") + " open", "<b> blocker(s) open"),
            seg("m", pl("major") + " open", "<m> major(s) open"),
            seg("s", r"settled", "<s> settled"),
            seg("e", r"escalated open", "<e> escalated open"),
        ],
        "rules": [
            (lambda c: c["k"] >= 1, "round 0 — rounds count from 1"),
            (lambda c: c["l"] >= 1, "l = 0 — a round with no lens reviewed nothing"),
            (lambda c: c["x"] <= c["l"], "x > l — more lenses not run than were dispatched"),
        ],
        # A clean round (principles/spec-review.md): no lens `not run`, no open Blocker, Major or ESCALATE.
        "gates": [
            (lambda c: c["x"] == 0, "x > 0 — a lens `not run` is never zero findings; the round is not clean"),
            (lambda c: c["b"] == 0, "b > 0 — an open Blocker; the round is not clean"),
            (lambda c: c["m"] == 0, "m > 0 — an open Major; the round is not clean"),
            (lambda c: c["e"] == 0, "e > 0 — an open ESCALATE waits for a human; the round is not clean"),
        ],
        "required_at": None, "spec_phase": "spec-review",
        "emitter": "spec-review",
    },
    "LEDGER TOTAL": {
        "canonical": "LEDGER TOTAL: <tokens> · top cost driver: <phase/subagent>",
        "segments": [
            (r"(?P<total>[^·]+?)\s*·\s*top cost driver:\s*(?P<driver>.+)",
             "<tokens> · top cost driver: <phase/subagent>"),
        ],
        "rules": [], "gates": [],
        "required_at": "finalise", "lite_required": True,
        "emitter": "finalise",
    },
}

TOKEN_RE = re.compile(r"^([A-Z][A-Z0-9]*(?:[ -][A-Z0-9]+)*):\s*(.+)$")

PASS, FAIL, NOT_CHECKABLE = "PASS", "FAIL", "NOT-CHECKABLE"


def canonical_token(token):
    """The canonical token a near-miss names, or None. `CLARIFICATIONS` -> `CLARIFICATION`."""
    if token in GRAMMARS:
        return token
    squashed = re.sub(r"[^A-Z0-9]", "", token)
    for known in GRAMMARS:
        k = re.sub(r"[^A-Z0-9]", "", known)
        if squashed == k or squashed == k + "S" or squashed + "S" == k:
            return known
    return None


# --------------------------------------------------------------------------- extraction


def working_doc_body(text):
    """The working-doc portion and its 0-based line offset in the file.

    Under `work_doc_mode: embed` the doc sits below the separator line; a doc without one is scanned
    whole (fail-safe to scanning MORE, never less)."""
    idx = text.find(MANGO_SEPARATOR)
    if idx == -1:
        return text, 0
    return text[idx:], text.count("\n", 0, idx)


def _join_wrapped(lines):
    """Rejoin a backtick-quoted counted line that markdown wrapped across source lines.

    Yields (0-based index, joined text). The join is attempted ONLY on a line whose unterminated
    backtick span opens with a counted-line token, so ordinary prose carrying an odd backtick count is
    never allowed to swallow the lines after it.
    """
    opens = re.compile(r"`\s*[A-Z][A-Z0-9]*(?:[ -][A-Z0-9]+)*:")
    out, i = [], 0
    while i < len(lines):
        buf, first, j = lines[i], i, i
        if buf.count("`") % 2 == 1 and opens.search(buf):
            while buf.count("`") % 2 == 1 and j + 1 < len(lines) and j - i < 4:
                j += 1
                buf = buf + " " + lines[j].strip()
        out.append((first, buf))
        i = j + 1
    return out


def find_emissions(text):
    """Every counted-line EMISSION in the doc, as a list of dicts.

    An emission is a line that STARTS with `<TOKEN>:` — inside backticks, or bare when the token is one
    this script has a grammar for. A token merely MENTIONED mid-prose is not an emission: the shipped
    text is explicit that a narrated count is an addition, never a substitute.

    An unknown ALL-CAPS token only qualifies when it is quoted AND its body carries both a `|` field
    separator and a digit — the shape of a counted line. Without that discriminator every `**TIER:**
    full` header field would be reported not-checkable, and a clean doc would produce noise.
    """
    body, offset = working_doc_body(text)
    found = []
    for idx, raw in _join_wrapped(body.splitlines()):
        lineno = offset + idx + 1
        spans = re.findall(r"`([^`]+)`", raw)
        stripped = re.sub(r"^[\s>]*(?:[-*+]|\d+\.)?\s*\*{0,2}", "", raw).rstrip()
        for cand, quoted in [(s, True) for s in spans] + [(stripped, False)]:
            cand = cand.strip().strip("*").strip()
            m = TOKEN_RE.match(cand)
            if not m:
                continue
            token, tail = m.group(1).strip(), m.group(2).strip()
            known = canonical_token(token)
            if known is None:
                if not quoted or token in NOT_COUNTED:
                    continue
                if "|" not in tail or not re.search(r"\d", tail):
                    continue
            found.append({"line": lineno, "token": token, "canonical": known, "body": tail})
            break
    return found


# --------------------------------------------------------------------------- parsing one line


PLACEHOLDER_RE = re.compile(r"<[A-Za-z][A-Za-z0-9 _/+()-]*>|\.\.(?!\d)")


def parse_line(token, body):
    """Match one emission body against its canonical grammar.

    Returns (counts, texts, problems). `problems` is a list of off-grammar findings — an omitted field,
    an invented field, a reordering, or an unfilled template placeholder.
    """
    spec = GRAMMARS[token]
    expected = spec["segments"]
    limit = len(expected) - 1 if spec.get("greedy_tail") else -1
    segments = [s.strip() for s in body.split("|", limit)]
    problems, counts, texts = [], {}, {}

    if PLACEHOLDER_RE.search(body):
        return counts, texts, ["unfilled template placeholder — the line was copied, not emitted"]

    def compile_seg(pattern, last):
        return re.compile("^" + pattern + (r"(?:\s*[—·].*)?$" if last else "$"))

    def absorb(match):
        for key, val in match.groupdict().items():
            if val is None:
                continue
            if re.fullmatch(NUM, val):
                counts[key] = int(val.replace(",", ""))
            else:
                texts[key] = val.strip()

    if len(segments) == len(expected):
        # Positional: one clean message per bad field, and no field is double-reported as invented.
        for idx, (pattern, human) in enumerate(expected):
            m = compile_seg(pattern, idx == len(expected) - 1).match(segments[idx])
            if m:
                absorb(m)
            else:
                problems.append(
                    f"field {idx + 1} off-grammar: expected `{human}`, found `{segments[idx][:70]}`")
        return counts, texts, problems

    problems.append(f"field count off-grammar: the canonical line has {len(expected)} field(s), this "
                    f"one has {len(segments)}")
    used, order = [False] * len(segments), []
    for idx, (pattern, human) in enumerate(expected):
        rx = compile_seg(pattern, idx == len(expected) - 1)
        hit = next(((si, rx.match(s)) for si, s in enumerate(segments)
                    if not used[si] and rx.match(s)), None)
        if hit is None:
            problems.append(f"field omitted: `{human}`")
            continue
        si, m = hit
        used[si], _ = True, order.append(si)
        absorb(m)
    for si, sgm in enumerate(segments):
        if not used[si] and sgm:
            problems.append(f"field invented: `{sgm[:70]}` is not part of the canonical grammar")
    if order and order != sorted(order):
        problems.append("field order changed from the canonical grammar")
    return counts, texts, problems


def contradictions(token, counts, texts):
    """Every internal-contradiction finding for one occurrence. Needs no grammar judgement."""
    spec, out = GRAMMARS[token], []
    for predicate, message in spec.get("rules", []) :
        try:
            if not predicate(counts):
                out.append(message)
        except KeyError:
            pass                      # a field the parse never reached; off-grammar reports that
    for predicate, message in spec.get("text_rules", []):
        try:
            if not predicate(counts, texts):
                out.append(message)
        except (KeyError, TypeError):
            pass
    return out


def broken_gates(token, counts):
    """The arithmetic gate conditions the shipped skill text states as BLOCKING, and their verdict."""
    read, broken = 0, []
    for predicate, message in GRAMMARS[token].get("gates", []):
        try:
            ok = predicate(counts)
        except KeyError:
            continue
        read += 1
        if not ok:
            broken.append(message)
    return read, broken


# --------------------------------------------------------------------------- required set


def read_header(text):
    """Read the doc's own declared phase / TIER / TRACK / PROTOCOL. Absent -> None, never a guess."""
    body, _ = working_doc_body(text)
    out = {"phase": None, "tier": None, "track": None, "epic": False, "protocol": None}
    m = re.search(r"\*\*(?:Current phase|Phase)\s*:?\*\*\s*:?\s*([^\n·|]+)", body)
    if m:
        raw = m.group(1).strip().strip("*").lower()
        for key, val in PHASE_ALIASES.items():
            if re.search(rf"(?<![\w.]){re.escape(key)}(?![\w.])", raw):
                out["phase"] = val
                break
        if out["phase"] is None:
            out["phase"] = next((n for n in PHASES if n in raw), None)
    for key, field in (("tier", "TIER"), ("track", "TRACK")):
        # Both shipped shapes: the template's `- **TIER:** full`, and the backticked `` `TIER: full` ``
        # a real doc writes on a `·`-joined header line.
        for pattern in (rf"\*\*{field}:?\*\*:?\s*(\w+)", rf"`{field}:\s*(\w+)`"):
            m = re.search(pattern, body)
            if m:
                out[key] = m.group(1).strip().lower()
                break
    # Read from the header only — the lines before the first `## ` section — so prose quoting the
    # field later in the doc (a recalled lesson, a pasted note) never declares a version.
    head = re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]
    for pattern in (r"\*\*PROTOCOL:?\*\*:?[ \t]*([^\s`*<]+)", r"`PROTOCOL:[ \t]*([^\s`]+)`"):
        m = re.search(pattern, head)
        if m:
            out["protocol"] = m.group(1).strip()
            break
    if re.search(r"INPUT KIND:\s*epic|\bepic path\b", body, re.IGNORECASE):
        out["epic"] = True
    return out


def required_tokens(phase, tier, track, epic, body="", protocol=None):
    """The lines this doc was required to emit, through `phase`. None when the phase is undeclared.

    Keyed on the doc's own lane so the check is never a tax: a `TIER: lite` doc is held only to the two
    reads the lite lane makes plus the learning-loop set, and a backend doc is never held to a
    frontend-only line.
    """
    if phase is None:
        return None
    if phase in SPEC_PHASES:
        return [token for token, spec in GRAMMARS.items() if spec.get("spec_phase") == phase]
    reached, out = PHASES[: PHASES.index(phase) + 1], []
    for token, spec in GRAMMARS.items():
        if spec.get("epic_required"):
            if epic:
                out.append(token)
            continue
        at = spec.get("required_at")
        if at is None or at not in reached:
            continue
        if tier == "lite" and not spec.get("lite_required"):
            continue
        if spec.get("frontend_only") and (track or "backend") == "backend":
            continue
        if spec.get("protocol") and spec["protocol"] != protocol:
            continue        # a line a later protocol version added: required only of a doc declaring it
        if spec.get("waived_by") and re.search(spec["waived_by"], body):
            continue        # a seat waived by its recorded flag emits no line for that seat
        out.append(token)
    return out


# --------------------------------------------------------------------------- the check


# --------------------------------------------------------------------------- evidence provenance

# The marker a phase writes beside a pasted command + output, in the SHAPE AND VOCABULARY the
# stale-review guard already uses (`Reviewed at <sha>`). One marker, one meaning: the SHA of the tree
# the command actually ran against — for a containerised suite, the tree the IMAGE WAS BUILT FROM, not
# the checkout the agent is standing in. That distinction is the whole defect this axis exists for.
EVIDENCE_MARKER_RE = re.compile(
    r"Ran\s+at\s*:?\s*[`*]*\s*(?P<sha>[0-9a-fA-F]{7,40}|provenance-unknown)[`*]*"
    r"(?P<pre>\s*\(pre-change\))?", re.IGNORECASE)
PRE_CHANGE = "pre-change"
FENCE_RE = re.compile(r"^\s*(```+|~~~+)")
PROVENANCE_UNKNOWN = "provenance-unknown"


def evidence_records(text):
    """Every EMPIRICAL-OUTPUT record in the doc, with the tree SHA it claims to have run against.

    An empirical-output record is the shipped shape `execute` mandates: a fenced block whose first
    non-empty line is a `$ <command>` prompt. Its provenance marker is a `Ran at <sha>` on the fence
    line, inside the block, or on one of the three lines immediately before the opening fence.

    A record with NO marker is `provenance-unknown` — the same third state as `could-not-run` and
    `not-checkable`, and never a pass. A gate that cannot establish which tree produced a green suite
    must say it could not.
    """
    body, offset = working_doc_body(text)
    lines = body.splitlines()
    records, i = [], 0
    while i < len(lines):
        if not FENCE_RE.match(lines[i]):
            i += 1
            continue
        fence = FENCE_RE.match(lines[i]).group(1)[:3]
        start, j = i, i + 1
        block = []
        while j < len(lines) and not lines[j].lstrip().startswith(fence):
            block.append(lines[j])
            j += 1
        first = next((b for b in block if b.strip()), "")
        if first.strip().startswith("$ "):
            context = "\n".join(lines[max(0, start - 3):start + 1] + block)
            m = EVIDENCE_MARKER_RE.search(context)
            records.append({
                "line": offset + start + 1,
                "command": first.strip()[:70],
                "sha": (m.group("sha").lower() if m else None),
                "pre": bool(m and m.group("pre")),
            })
        i = j + 1
    return records


def same_sha(a, b):
    return bool(a and b) and (a == b[: len(a)] or b == a[: len(b)])


def check_evidence(text, tree, base=None):
    """Verdict every empirical-output record against the tree under review.

    Returns (counted_line, details, has_stale, has_unknown). Reuses the stale-review guard's rule,
    pointed at a different artifact: evidence recorded against a tree that is not the one under review
    is REFUSED, exactly as a review scoped to a superseded SHA is. The one exception is a record that
    DECLARES itself pre-change and names exactly the `base` the caller supplies — counted on its own
    field, never as evidence on the tree under review."""
    tree = (tree or "").strip().lower()
    base = (base or "").strip().lower()
    records = evidence_records(text)
    matching, stale, unknown, pre, details = 0, 0, 0, 0, []
    for rec in records:
        sha = rec["sha"]
        if rec["pre"] and sha not in (None, PROVENANCE_UNKNOWN):
            if same_sha(sha, base):
                pre += 1
            else:
                stale += 1
                why = ("no --base was given, so the base it claims cannot be checked" if not base
                       else f"it is NOT the base the branch was cut from ({base})")
                details.append(
                    f"    EVIDENCE: FAIL (line {rec['line']}) — `{rec['command']}` declares itself "
                    f"{PRE_CHANGE} at {sha}, but {why}. Pre-change evidence binds to the base only; "
                    f"this evidence is REFUSED.")
        elif sha is None or sha == PROVENANCE_UNKNOWN:
            unknown += 1
            details.append(
                f"    EVIDENCE: {PROVENANCE_UNKNOWN.upper()} (line {rec['line']}) — `{rec['command']}` "
                f"carries no `Ran at <sha>` marker, so the tree that produced this output cannot be "
                f"established. UNVERIFIED, never a pass.")
        elif same_sha(sha, tree):
            matching += 1
        else:
            stale += 1
            details.append(
                f"    EVIDENCE: FAIL (line {rec['line']}) — `{rec['command']}` ran against tree "
                f"{sha}, which is NOT the tree under review ({tree}). A green suite from a tree that "
                f"is no longer the code satisfies every gate above it; this evidence is REFUSED.")
    line = (f"  evidence : {len(records)} empirical-output record(s) | {matching} on the tree under "
            f"review | {stale} from ANOTHER tree | {unknown} {PROVENANCE_UNKNOWN} | "
            f"{pre} {PRE_CHANGE} on the base")
    return line, details, stale > 0, unknown > 0


def doc_fingerprint(text):
    """Byte length plus a short content digest, so a QUOTED verdict belongs to one doc state.

    This does not prove who ran the script — nothing here can. It does make a verdict quoted against a
    doc that has since changed detectable, which is the cheap half of the problem."""
    raw = text.encode("utf-8")
    return f"{len(raw)}B/{hashlib.sha256(raw).hexdigest()[:12]}"


def size_margin(text, budget):
    """The doc's size against the project's ceiling, from the byte length already computed here.

    A budget that is only ever reported AFTER it bites costs a round of pruning nobody was warned about.
    mango measures no ceiling of its own — the project supplies it (`config.doc_size_budget`) — so with
    no budget given this returns nothing and costs nothing. It NEVER blocks: the margin is a surfacing,
    on the line that already reports the doc."""
    try:
        budget = int(str(budget).strip())
    except (TypeError, ValueError):
        return "", []
    if budget <= 0:
        return "", []
    used = len(text.encode("utf-8"))
    pct = (used * 100) // budget
    field = f" | size: {used}B of {budget}B ({pct}%)"
    if used > budget:
        return field, [f"    SIZE: over budget by {used - budget}B ({pct}% of {budget}B) — prune. "
                       f"Reported, not blocked: the ceiling is the project's, not mango's."]
    if pct >= 80:
        return field, [f"    SIZE: {budget - used}B of margin left ({pct}% of {budget}B) — approaching "
                       f"the ceiling. Surfaced now rather than after it bites; nothing is blocked."]
    return field, []


# The code-graph line. With `--code-graph recommended` (the project's `config.code_graph.mode`), a full-lane
# doc from analysis on carries at least one `code graph:` line, and each one either names the code-atlas
# query it cites or says `not available — <reason>`. A doc with neither never reads as "the graph was
# consulted": the absence is MISSING, not a pass.
CODE_GRAPH_RE = re.compile(r"^[\s>*`-]*code graph:\**`?\s*(?P<body>.*)$", re.I | re.M)
CODE_GRAPH_QUERY_RE = re.compile(
    r"\b(find_callers|find_references|find_implementations|impact|impact_modules|search_symbol|"
    r"read_symbol|explain_path|file_outline|include_graph|trace_capability|reachable_from|"
    r"subtree_dependencies)\b")
CODE_GRAPH_NA_RE = re.compile(r"^`?not available`?\s*(?:—|--|-)\s*\S")


def check_code_graph(text, phase, tier, mode):
    """(report line or "", detail lines, required 0|1, missing 0|1, fail count)."""
    if mode is None:
        return "", [], 0, 0, 0
    required = (mode == "recommended" and phase in PHASES and PHASES.index(phase) >= PHASES.index("analysis")
                and (tier or "full") != "lite")
    found, cite, na, details = 0, 0, 0, []
    for m in CODE_GRAPH_RE.finditer(text):
        found += 1
        body = m.group("body").strip()
        lineno = text.count("\n", 0, m.start()) + 1
        if CODE_GRAPH_NA_RE.match(body):
            na += 1
        elif CODE_GRAPH_QUERY_RE.search(body):
            cite += 1
        else:
            details.append(f"    code graph: {FAIL} (line {lineno}) — names no code-atlas query "
                           "(find_callers, impact, …) and is not `not available — <reason>`")
    fails = found - cite - na
    missing = 1 if required and found == 0 else 0
    if missing:
        details.append("    MISSING code graph: required through "
                       f"{phase} (`--code-graph recommended`) and not written anywhere in the doc — write "
                       "`code graph: <query> <symbol> — <results>` for each query, or "
                       "`code graph: not available — <reason>` once (emitted by analysis, design, review)")
    line = (f"  code graph: {found} line(s) | {cite} cite a query | {na} not available | {fails} FAIL — "
            f"{'required' if required else 'not required'}")
    return line, details, int(required), missing, fails


def check_doc(text, phase=None, tier=None, track=None, epic=False, path="<doc>", tree=None,
              size_budget=None, base=None, code_graph=None):
    """Verdict every counted line in one working doc. Returns (lines, exit_status)."""
    header = read_header(text)
    phase = phase or header["phase"]
    tier = tier or header["tier"]
    track = track or header["track"]
    epic = epic or header["epic"]
    protocol = header["protocol"]
    protocol_known = protocol is None or protocol in PROTOCOL_VERSIONS

    emissions = find_emissions(text)
    by_token = {}
    for em in emissions:
        by_token.setdefault(em["canonical"] or em["token"], []).append(em)

    details, gate_read, gate_broken, verdicts, restated = [], 0, [], {}, 0

    for key in sorted(by_token, key=lambda t: by_token[t][0]["line"]):
        occurrences = by_token[key]
        if key not in GRAMMARS:
            verdicts[key] = NOT_CHECKABLE
            details.append(
                f"    {key}: {NOT_CHECKABLE} (line {occurrences[0]['line']}) — mango ships no grammar "
                f"for this line. Counted on its own axis, never passed silently; a line naming an "
                f"artifact mango does not produce is non-closing (see autorun)."
            )
            continue
        restated += max(0, len(occurrences) - 1)
        parsed, bad_all = [], []
        for em in occurrences:
            counts, texts, problems = parse_line(key, em["body"])
            if em["token"] != key:
                problems = [f"token off-grammar: `{em['token']}:` — the canonical token is `{key}:`"] \
                    + problems
            bad = contradictions(key, counts, texts)
            parsed.append((em, counts, problems))
            bad_all.extend((em["line"], message) for message in bad)
        best = min(parsed, key=lambda p: (len(p[2]), p[0]["line"]))
        em, counts, problems = best
        read, broken = broken_gates(key, counts)
        gate_read += read
        gate_broken.extend(f"{key} (line {em['line']}): {msg}" for msg in broken)
        if problems or bad_all:
            verdicts[key] = FAIL
            for message in problems:
                details.append(f"    {key}: {FAIL} (line {em['line']}) — {message}")
            for lineno, message in bad_all:
                details.append(f"    {key}: {FAIL} (line {lineno}) — contradiction: {message}")
        else:
            verdicts[key] = PASS
            details.append(f"    {key}: {PASS} (line {em['line']})")

    required = required_tokens(phase, tier, track, epic, text, protocol)
    missing = [t for t in (required or []) if t not in verdicts]

    notes = []
    # A frontend doc with no SURFACES line: required only for a universal/app-wide requirement, which is
    # a judgement this script does not make. Counted not-checkable — reported, never a silent pass.
    if (track or "backend") != "backend" and "SURFACES" not in verdicts:
        verdicts["SURFACES"] = NOT_CHECKABLE
        notes.append("    SURFACES: NOT-CHECKABLE — absent on a frontend/fullstack doc. It is required "
                     "only for a universal/app-wide requirement, a judgement this script does not make.")

    pending = [] if phase in SPEC_PHASES else sorted(
        t for t, s in GRAMMARS.items()
        if t not in verdicts and s.get("required_at") and t not in (required or [])
        and s.get("protocol") in (None, protocol))

    # The evidence axis runs ONLY when the caller names the tree under review. Without it the axis is
    # absent from the report entirely — it is not silently "clean", it simply was not asked.
    evidence_line, evidence_details, evidence_stale, evidence_unknown = "", [], False, False
    if tree:
        evidence_line, evidence_details, evidence_stale, evidence_unknown = check_evidence(text, tree, base)
    size_field, size_notes = size_margin(text, size_budget)
    graph_line, graph_details, graph_req, graph_missing, graph_fail = check_code_graph(
        text, phase, tier, code_graph)

    npass = sum(1 for v in verdicts.values() if v == PASS)
    nfail = sum(1 for v in verdicts.values() if v == FAIL)
    nnc = sum(1 for v in verdicts.values() if v == NOT_CHECKABLE)

    lines = [
        "CHECK-LINES",
        f"  lines    : {len(emissions)} emitted | {npass} pass | {nfail} FAIL | "
        f"{nnc} not-checkable | {len(pending)} pending",
        f"  required : {len(required or []) + graph_req} required through {phase or 'UNKNOWN'} | "
        f"{len(missing) + graph_missing} MISSING",
        f"  gates    : {gate_read} arithmetic gate condition(s) read | {len(gate_broken)} BROKEN",
        f"  restated : {restated} carried-forward restatement(s), each re-checked for contradiction",
        f"  doc      : {path} | {doc_fingerprint(text)} | phase: {phase or 'UNKNOWN'} | "
        f"TIER: {tier or 'unstated'} | TRACK: {track or 'unstated'}{size_field}"
        + (f" | protocol: {protocol}" if protocol else ""),
    ]
    if phase in SPEC_PHASES:
        # A spec-track doc can carry another spec phase's lines (a reviewed spec has SPEC and SPEC
        # REVIEW). The exit status still counts every line; this field says whether THIS phase's own
        # lines are clean, so a skill never reads another line's broken gate as its own verdict.
        own = required or []
        own_bad = [t for t in own if verdicts.get(t) != PASS
                   or any(m.startswith(f"{t} (line ") for m in gate_broken)]
        other_broken = sum(1 for m in gate_broken if not any(m.startswith(f"{t} (line ") for t in own))
        other_fail = sum(1 for t, v in verdicts.items() if v == FAIL and t not in own)
        lines.append(f"  own lines: {', '.join(own)} — {'NOT CLEAN' if own_bad else 'clean'} | "
                     f"other lines: {other_broken} gate(s) BROKEN | {other_fail} FAIL")
    if evidence_line:
        lines.insert(4, evidence_line)      # between `gates` and `restated`, as the docstring shows
    if graph_line:
        lines.append(graph_line)
    lines.extend(details)
    lines.extend(graph_details)
    lines.extend(evidence_details)
    lines.extend(size_notes)
    lines.extend(notes)
    for token in missing:
        lines.append(
            f"    MISSING {token}: required through {phase} and not emitted anywhere in the doc — "
            f"canonical form: `{GRAMMARS[token]['canonical']}` (emitted by {GRAMMARS[token]['emitter']})")
    for message in gate_broken:
        lines.append(f"    GATE BROKEN {message}")
    if required is None:
        lines.append(
            "    NOT-CHECKABLE: the doc does not declare its phase, so the missing-when-required axis "
            "did not run. That axis is UNVERIFIED, not clean — declare the phase or pass --phase.")
    if not protocol_known:
        lines.append(
            f"    NOT-CHECKABLE: the doc declares `PROTOCOL: {protocol}`, a version this script does not "
            f"know (known: {', '.join(PROTOCOL_VERSIONS)}). It is not read as legacy and not passed — "
            f"declare a known version, or remove the field for legacy behaviour.")
    if pending:
        lines.append(f"    pending (not yet required at {phase}): {', '.join(pending)}")
    if nfail or missing or gate_broken or evidence_stale or graph_missing or graph_fail:
        status = 2
    elif nnc or required is None or evidence_unknown or not protocol_known:
        status = 3
    else:
        status = 0
    return lines, status


# --------------------------------------------------------------------------- cli


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd, args = argv[1], argv[2:]

    def opt(name, default=None):
        i = args.index(name) if name in args else -1
        return args[i + 1] if 0 <= i < len(args) - 1 else default

    if cmd == "grammars":
        print("CANONICAL COUNTED-LINE GRAMMARS — one form per line, no variants")
        for token in sorted(GRAMMARS):
            spec = GRAMMARS[token]
            at = spec.get("required_at") or (f"--phase {spec['spec_phase']}" if spec.get("spec_phase") else
                                             "epic path" if spec.get("epic_required") else "conditional")
            if spec.get("protocol"):
                at += f" (docs declaring PROTOCOL: {spec['protocol']})"
            print(f"  {token}\n    emitted by : {spec['emitter']}\n    required at: {at}\n"
                  f"    canonical  : {spec['canonical']}")
        return 0

    if cmd != "check":
        print(f"check_lines: unknown subcommand '{cmd}'")
        return 1
    if not args or args[0].startswith("--"):
        print("check_lines: check <workdoc> [--phase P] [--tier T] [--track TR] [--epic] "
              "[--tree SHA] [--base SHA] [--size-budget BYTES] [--code-graph recommended|off]")
        return 1

    path, phase = args[0], opt("--phase")
    if phase:
        phase = PHASE_ALIASES.get(phase.strip().lower(), phase.strip().lower())
        if phase not in PHASES and phase not in SPEC_PHASES:
            print(f"check_lines: unknown --phase (expected one of {', '.join(PHASES + list(SPEC_PHASES))} "
                  "or 0-5)")
            return 1
    code_graph = opt("--code-graph")
    if "--code-graph" in args and code_graph not in ("recommended", "off"):
        print("check_lines: --code-graph takes recommended or off (the project's config.code_graph.mode)")
        return 1
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        # Never a pass by default. An unreadable doc is reported plainly and exits non-zero.
        print("CHECK-LINES")
        print("  lines    : 0 emitted | 0 pass | 0 FAIL | 0 not-checkable | 0 pending")
        print(f"  doc      : {path} — CANNOT READ ({exc})")
        print("    NOT-CHECKABLE: the working doc could not be read, so NOTHING was checked. That is "
              "UNVERIFIED, not clean — it never passes by default.")
        return 3
    lines, status = check_doc(text, phase=phase, tier=opt("--tier"), track=opt("--track"),
                              epic="--epic" in args, path=path, tree=opt("--tree"), base=opt("--base"),
                              size_budget=opt("--size-budget"), code_graph=code_graph)
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    # Output is UTF-8 whatever the console's code page: the grammars carry ≥ and —, which a cp1252
    # console cannot encode, and a crash there would read as a checker that never ran.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
