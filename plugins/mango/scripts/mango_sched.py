#!/usr/bin/env python3
"""MANGO SCHED — the scheduler `/mango:orchestrate` runs on every tick. Stdlib only, no network.

It REPORTS and never rewrites: it reads the repo (config, ticket frontmatter, each ticket's working doc,
git worktrees and branches, and an optional PR snapshot the caller fetched) and prints what should
happen next. The skill performs every action. The same repo state gives byte-identical output.

  plan     --tickets K… [--prs FILE] [--running KEY=plan|build …] [--k-build N] [--k-plan N] [--json]
           every ticket's derived state and the next action for each (`SCHED:` lines, `FLEET:` line)
  explain  <KEY> --tickets K… [same options]      why <KEY> is where it is
  order    --tickets K… [--prs FILE] [--collector N] [--default B]
                                                   `MERGE ORDER:` over dependencies and stacks (the collector
                                                   PR #N last), `MERGE HOW:`, a `STACK BASE:` line for each PR
                                                   another PR is based on, a `MERGE SHARED:` line for each PR
                                                   that changes a `mergeable_globs` file an earlier PR in the
                                                   order also changes, and `WAITING ON YOU:` for each ticket
                                                   held behind an open PR
  waves    --tickets K… [--prs FILE] [--k-build N] [--default B] [--merge-settings FILE]
           [--index COMMIT|absent]
                                                   a preview: `PREFLIGHT:` lines, waves if every admitted
                                                   ticket finished in turn, `LANE:` lines, and the one
                                                   `HANDOVER: recommend …` line the handover question follows.
                                                   FILE is the repo's merge settings as JSON
                                                   (`allow_squash_merge`, `allow_rebase_merge`,
                                                   `allow_merge_commit`), fetched by the caller.
                                                   With `code_graph.mode` `recommended`, `--index` is the
                                                   commit `get_index_status` reports (or `absent`);
                                                   `PREFLIGHT: code_graph` says how far it is behind the base.
                                                   A ticket whose only PR is a merged one found by its key
                                                   in a branch name, with no Gate 2 in its doc, prints
                                                   `PREFLIGHT: merged_pr | WARN` here and `CHECK` in `plan`
  recheck  --tickets K… [--prs FILE] [--default B] for each open PR, the files `main` changed that it also touches
  stakes   --tickets K… [--prs FILE] [--default B] for each open PR, `high_stakes.py` over its diff with the
                                                   globs of the checkout, the default branch and every
                                                   other fleet ticket's branch; a match or could-not-run on a
                                                   PR whose reviewer was waived (or is not recorded) prints
                                                   `re-review` — merge it only after a reviewer ran
  collect  --tickets K… [--prs FILE]               the deferred bookkeeping blocks of merged tickets, in merge
                                                   order; a block already in the checkout's file is skipped; a
                                                   block or target file holding binary content is refused (exit 2)
  row      --tickets K… [--prs FILE] (--fleet-log FILE | --started T [--runners N] [--failed N]) [--now T]
           [--transcripts DIR]
                                                   the fleet's `FLEET ROW:` line, counts only; minutes measured
                                                   from T (ISO-8601 or epoch seconds), never estimated; the
                                                   fleet log's `START:` line is T, and its `RUNNER:` lines are
                                                   counted for `runners`, `failed` and `parks_during` (every
                                                   park a runner returned, by reason; a malformed line
                                                   refuses); `runner_tokens` / `runner_fresh` sum the host's
                                                   transcripts under DIR whose first message is a fleet
                                                   runner's brief (`TICKET <KEY> · STAGE …`) started at or
                                                   after T, each message id once — `unknown:` when the
                                                   transcripts found differ from the runners counted;
                                                   `touches_short` counts tickets whose Gate-2 change list
                                                   names a path their `touches:` did not;
                                                   `inbox_answers` counts the Clarifications rows resolved by
                                                   an inbox answer, so a park answered mid-fleet still shows
  changelist --doc FILE                            `CHANGE LIST: readable | …` or `CHANGE LIST: UNREADABLE | …`
                                                   (exit 2) — what the scheduler reads from one working doc

`mango_restack.py` (a sibling script) prepares the merge commit a stacked PR needs after its base PR
was squash-merged; it is the only script that writes git objects. This one only reads.

Common: --repo DIR (default: the current directory) · --accept-external DEP=SHA … (a commit the human
confirmed lands an out-of-fleet dependency; re-verified on every call).

State is DERIVED, never stored: there is no state file and no lock file. A ticket's state comes from, in
order: its PR (merged / closed / open), a `PARK:` line in its working doc's `Session status`, the
runners the caller says are in flight (`--running`), `Gate 2 status: cleared` plus a readable change
list, and its worktree. A worktree holding `.mango/setup-failed.txt` (its `worktree_setup` failed) is
PARKED `env-fault` until the human fixes it and the file is removed. A mutex class is held by a ticket that is BUILDING or has an unmerged PR.

Build admission reads the Gate-2 change list's `File/area` cells. A row with no path makes the ticket's
file set UNKNOWN, and UNKNOWN conflicts with every other writer — it is never treated as disjoint.
A label followed by prose and then the table (the shipped template's shape) is read.

An overlap is never built side by side, and it does not wait for a human merge either: a ticket whose every
clash lies on ONE stack line (an open PR and the unmerged tickets under it) STACKs on that line's top, up to
`max_stack_depth` unmerged PRs below it. A branch planned on another base is moved by the line's
`rebase from <base>@<sha>` (its run contract's base commit). A base whose ticket has merged never counts
— the ticket falls back to its next unmerged base or the default branch. Only what still cannot stack waits,
and a wait behind an open PR prints `WAITING ON YOU:`.

A dependency outside --tickets is read from repo evidence only: a MERGED PR in the snapshot satisfies it, and
a dependency whose own `depends_on` lists the ticket (its parent epic) is ignored; each prints an `EXTERNAL:`
line. Anything else is refused — and when commits on the default branch name the dependency, the refusal
lists them as candidates; one counts only once the human names it with --accept-external, and is checked
again every call (on the default branch, its subject names the dependency).

Exit codes: 0 ok · 2 refused (a ticket file or `depends_on` key missing, an unsettled dependency, a cycle)
· 3 not checkable (git unreadable) · 1 usage.
"""

import datetime
import fnmatch
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reconcile import merge_strategy  # noqa: E402

MANGO_SEPARATOR = "MANGO WORKING DOC (below this line is NOT part of the raw ticket)"
PARK_REASONS = ("want-decision", "permission", "conflict", "env-fault", "budget", "gate-red", "stall",
                "privacy")
PARK_RE = re.compile(r"PARK:\s*(" + "|".join(PARK_REASONS) + r")\s*\|\s*(\d+)\s+open item(?:\(s\)|s)?\s*\|"
                     r"\s*at\s+(\S+)")
DEFERRED_RE = re.compile(r"^```deferred[ \t]+(\S+)[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
INBOX_ANSWER_RE = re.compile(r"by human \(inbox answer")
REVIEWER_RE = re.compile(r"REVIEWER:\s*(ON|OFF)\b([^\n]*)")
SETUP_FAILED_RE = re.compile(r"^SETUP FAILED:\s*(\S+)\s*\|\s*exit\s+(\d+)\s*\|\s*(.+?)\s*$", re.M)
RUNNER_LINE_RE = re.compile(r"^RUNNER:\s*(\S+)\s*\|\s*(plan|build)\s*\|\s*(g2|pr-open|parked|failed)\s*\|"
                            r"\s*park\s+(\S+)\s*\|\s*pr\s+\S+")
START_LINE_RE = re.compile(r"^START:\s*(\S+)\s*$", re.M)
BINARY_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
DEFAULTS = {"k_build": 2, "k_plan": 3, "mergeable_globs": [], "deferred_files": [], "serial_classes": {},
            "worktree_dir": ".worktrees", "max_stack_depth": 3}


class Refused(Exception):
    """A precondition the fleet cannot start without (exit 2)."""


class NotCheckable(Exception):
    """The repo could not be read (exit 3)."""


# --------------------------------------------------------------------------- repo reading


def git(repo, *args, check=False):
    try:
        out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
    except OSError as exc:
        raise NotCheckable(f"git could not run ({exc})") from exc
    if check and out.returncode != 0:
        raise NotCheckable(f"git {' '.join(args)} failed: {out.stderr.strip()[:200]}")
    return out.returncode, out.stdout


def main_ref(repo, default):
    code, _ = git(repo, "rev-parse", "--verify", "--quiet", f"origin/{default}")
    return f"origin/{default}" if code == 0 else default


def names_key(text, key):
    """True when <text> names <key> as a whole key (PROJ-26 never matches PROJ-268 or XPROJ-26)."""
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(key)}(?![0-9A-Za-z])", text or "") is not None


def load_config(repo):
    path = os.path.join(repo, ".harness.json")
    try:
        with open(path, encoding="utf-8-sig") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        cfg = {}
    orch = dict(DEFAULTS)
    block = cfg.get("orchestrate") if isinstance(cfg.get("orchestrate"), dict) else {}
    for key, val in block.items():
        if not key.startswith("//"):
            orch[key] = val
    deferred = list(orch.get("deferred_files") or [])
    if cfg.get("lessons_path") and cfg["lessons_path"] not in deferred:
        deferred.append(cfg["lessons_path"])
    orch["deferred_files"] = deferred
    tickets_dir = cfg.get("tickets_dir") or "docs/tickets"
    return {"tickets_dir": tickets_dir, "work_dir": cfg.get("work_dir") or tickets_dir, "orch": orch}


def ticket_file(root, tickets_dir, key):
    base = os.path.join(root, tickets_dir)
    exact = os.path.join(base, f"{key}.md")
    if os.path.isfile(exact):
        return exact
    try:
        names = sorted(n for n in os.listdir(base)
                       if n.endswith(".md") and not n.endswith(".work.md")
                       and re.match(rf"^{re.escape(key)}[_-]", n))
    except OSError:
        return None
    return os.path.join(base, names[0]) if len(names) == 1 else None


def read_text(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return fh.read()
    except OSError:
        return None


def frontmatter(text):
    """`depends_on`, `serial_class`, `touches` from a leading `---` block. A key absent -> missing."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text or "", re.S)
    if not m:
        return {}
    out, lines, i = {}, m.group(1).splitlines(), 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        i += 1
        if not km:
            continue
        key, val = km.group(1), km.group(2).strip()
        if val.startswith("["):
            out[key] = [v.strip().strip("'\"") for v in val.strip("[]").split(",") if v.strip()]
        elif val == "":
            items = []
            while i < len(lines) and re.match(r"^\s+-\s*", lines[i]):
                items.append(re.sub(r"^\s+-\s*", "", lines[i]).strip().strip("'\""))
                i += 1
            out[key] = items
        else:
            out[key] = val.strip("'\"")
    return out


def repo_path(path):
    """A repo-relative path in git's spelling on every OS: `/` separators, no leading `./`."""
    path = path.strip().replace("\\", "/")
    return path[2:] if path.startswith("./") else path


def as_list(val):
    if val is None:
        return []
    return [val] if isinstance(val, str) else list(val)


def doc_section(text, heading):
    """The body under a heading at any level from `##` to `######`, up to the next heading of the same
    or a higher level. A doc that writes `### Clarifications` is read like `## Clarifications`."""
    text = text or ""
    m = re.search(rf"^(#{{2,6}})\s+{re.escape(heading)}\b.*?$", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    end = re.search(rf"^#{{1,{len(m.group(1))}}}\s", rest, re.M)
    return rest[:end.start()] if end else rest


def has_section(text, heading):
    return re.search(rf"^#{{2,6}}\s+{re.escape(heading)}\b", text or "", re.M) is not None


def working_doc(text):
    """The working-doc portion of a file: below the separator when embedded, else the whole file."""
    if text and MANGO_SEPARATOR in text:
        return text.split(MANGO_SEPARATOR, 1)[1]
    return text or ""


def reviewer_of(doc):
    """`on`, `off`, `off-accepted` (`--accept-high-stakes`), or None when the doc records no seat state."""
    m = REVIEWER_RE.search(doc or "")
    if not m:
        return None
    if m.group(1) == "ON":
        return "on"
    return "off-accepted" if "--accept-high-stakes" in m.group(2) else "off"


def park_of(doc):
    m = PARK_RE.search(doc_section(doc, "Session status"))
    return {"reason": m.group(1), "items": int(m.group(2)), "at": m.group(3)} if m else None


def gate2_cleared(doc):
    return re.search(r"Gate 2 status:\**\s*cleared\b", doc) is not None


PATH_TOKEN = re.compile(r"`([^`\n]+)`|([\w.@-]+(?:[/\\][\w.@*-]+)+|[\w@-]+\.[A-Za-z0-9]{1,6})(?![\w/\\])")


TABLE_RE = re.compile(r"(?:^[ \t]*\|[^\n]*(?:\n|$))+", re.M)


def change_list_table(doc):
    """The first table after a `Smallest change-list` label, with prose between them allowed (the shipped
    template puts its explanation there), never past the next heading. A label whose table has no
    File/area column (a mention in prose) gives way to a later label's."""
    first = None
    for label in re.finditer(r"Smallest change-list[^\n]*\n", doc):
        nxt = re.compile(r"^#{1,6}\s", re.M).search(doc, label.end())
        table = TABLE_RE.search(doc, label.end(), nxt.start() if nxt else len(doc))
        if not table:
            continue
        head = table.group(0).split("\n", 1)[0].lower()
        if any(c.strip().startswith("file") for c in head.strip().strip("|").split("|")):
            return table.group(0)
        first = first or table.group(0)
    return first


def change_list(doc):
    """(paths, reason). paths is None when the set is UNKNOWN; reason says why."""
    table = change_list_table(doc)
    if table is None:
        return None, "no change list"
    rows = [r for r in table.splitlines() if r.strip().startswith("|")]
    if len(rows) < 2:
        return None, "no change list"
    head = [c.strip().lower() for c in rows[0].strip().strip("|").split("|")]
    col = next((i for i, c in enumerate(head) if c.startswith("file")), None)
    if col is None:
        return None, "change list has no File/area column"
    paths, data = set(), 0
    body = rows[2:] if re.fullmatch(r"[\s|:-]+", rows[1]) else rows[1:]
    for n, row in enumerate(body, 1):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if not any(cells):
            continue
        data += 1
        cell = cells[col] if col < len(cells) else ""
        found = set()
        for bt, bare in PATH_TOKEN.findall(cell):
            tok = repo_path((bt or bare).strip().rstrip(".,;:"))
            if "/" in tok or re.search(r"\.[A-Za-z0-9]{1,6}$", tok):
                found.add(tok)
        if not found:
            return None, f"change list row {n} has no path"
        paths |= found
    if data == 0:
        return None, "change list is empty"
    return sorted(paths), None


def path_key(path):
    """One spelling per directory: Windows' short 8.3 names, `/` vs `\\` and letter case all differ
    between a temp path and what `git worktree list` prints."""
    return os.path.normcase(os.path.realpath(path))


def worktrees(repo):
    code, out = git(repo, "worktree", "list", "--porcelain")
    if code != 0:
        raise NotCheckable("git worktree list failed")
    trees, cur = {}, {}
    for line in out.splitlines() + [""]:
        if not line.strip():
            if cur.get("worktree"):
                trees[path_key(cur["worktree"])] = cur.get("branch", "").replace("refs/heads/", "")
            cur = {}
            continue
        k, _, v = line.partition(" ")
        cur[k] = v
    return trees


def matches(path, globs):
    """Case-sensitive on every OS, like git's paths, so one repo state gives one plan everywhere."""
    path = repo_path(path)
    return any(fnmatch.fnmatchcase(path, repo_path(g)) for g in globs)


GLOB_CHARS = "*?["


def is_area(entry):
    """A directory (`src/auth/`) or a glob (`src/auth/*`) names an area, not one file."""
    return entry.endswith("/") or any(c in entry for c in GLOB_CHARS)


def stem(entry):
    """The literal prefix of an area: everything before its first glob character."""
    cut = min((entry.index(c) for c in GLOB_CHARS if c in entry), default=len(entry))
    return entry[:cut]


def overlaps(a, b):
    """True when two change-list entries can name the same file. A directory or glob entry covers every
    file under it; two areas overlap when one's literal prefix contains the other's — never disjoint by
    spelling alone."""
    a, b = repo_path(a), repo_path(b)
    if a == b:
        return True
    if not is_area(a) and not is_area(b):
        return a.startswith(b.rstrip("/") + "/") or b.startswith(a.rstrip("/") + "/")
    if is_area(a) and is_area(b):
        return stem(a).startswith(stem(b)) or stem(b).startswith(stem(a))
    area, path = (a, b) if is_area(a) else (b, a)
    if area.endswith("/") and not any(c in area for c in GLOB_CHARS):
        return path.startswith(area)
    return fnmatch.fnmatchcase(path, area) or path.startswith(area.rstrip("/") + "/")


# --------------------------------------------------------------------------- snapshot


def observe(repo, keys, prs, running, overrides):
    repo = os.path.abspath(repo)
    cfg = load_config(repo)
    orch = cfg["orch"]
    for k in ("k_build", "k_plan"):
        if overrides.get(k) is not None:
            orch[k] = overrides[k]
    wt_dir = os.path.join(repo, orch["worktree_dir"])
    trees = worktrees(repo)
    pr_list = prs or []
    tickets = {}
    for key in keys:
        root = os.path.join(wt_dir, key)
        has_wt = path_key(root) in trees
        base_root = root if has_wt else repo
        tfile = ticket_file(base_root, cfg["tickets_dir"], key) or ticket_file(repo, cfg["tickets_dir"], key)
        if tfile is None:
            raise Refused(f"{key}: no ticket file {cfg['tickets_dir']}/{key}.md (or {key}_*.md)")
        ttext = read_text(tfile) or ""
        fm = frontmatter(ttext)
        if "depends_on" not in fm:
            raise Refused(f"{key}: the ticket has no `depends_on` frontmatter key (an empty list is fine)")
        sep_doc = os.path.join(base_root, cfg["work_dir"], f"{key}.work.md")
        doc = read_text(sep_doc)
        doc = working_doc(doc if doc is not None else (ttext if MANGO_SEPARATOR in ttext else ""))
        branch = trees.get(path_key(root), "") if has_wt else ""
        pr = next((p for p in pr_list if branch and p.get("headRefName") == branch), None)
        by_key = pr is None
        if by_key:
            # A branch that merely names the key: an open PR first, then a merged one, then a closed one —
            # an old closed PR never hides the live one.
            rank = {"OPEN": 0, "MERGED": 1}
            named = [p for p in pr_list if re.search(rf"(^|[/_-]){re.escape(key)}([_-]|$)", p.get("headRefName", ""))]
            pr = min(named, key=lambda p: rank.get(str(p.get("state", "")).upper(), 2), default=None)
        paths, why = change_list(doc) if doc else (None, "no working doc")
        contract = read_text(os.path.join(root, ".mango", f"run-contract-{key}.txt")) if has_wt else None
        cbase = re.search(r"^\s*base:\s*([A-Za-z0-9._/-]+)@([0-9a-f]{7,40})\s*$", contract or "", re.M)
        park = park_of(doc) if doc else None
        setup = read_text(os.path.join(root, ".mango", "setup-failed.txt")) if has_wt else None
        if park is None and setup is not None:
            m = SETUP_FAILED_RE.search(setup)
            park = {"reason": "env-fault", "items": 1, "at": m.group(1) if m else "unknown",
                    "setup": m.group(3) if m else "unreadable .mango/setup-failed.txt"}
        tickets[key] = {
            "deps": as_list(fm.get("depends_on")), "classes_declared": as_list(fm.get("serial_class")),
            "touches": [repo_path(t) for t in as_list(fm.get("touches"))], "worktree": has_wt, "branch": branch or None,
            "park": park, "gate2": gate2_cleared(doc) if doc else False,
            "reviewed": bool(re.search(r"Reviewed at\s+`?[0-9a-f]{7,40}", doc or "")),
            "reviewer": reviewer_of(doc),
            "paths": paths, "paths_why": why,
            "pr": {"number": pr.get("number"), "state": str(pr.get("state", "")).upper(),
                   "base": pr.get("baseRefName"), "head": pr.get("headRefName"), "by_key": by_key} if pr else None,
            "running": running.get(key), "contract_base": cbase.group(1) if cbase else None,
            "contract_sha": cbase.group(2) if cbase else None,
        }
    external = []
    accepted = dict(overrides.get("accept_external") or {})
    ref = main_ref(repo, overrides.get("default") or "main")
    for key in keys:
        for dep in tickets[key]["deps"]:
            if dep in tickets:
                continue
            how = external_dep(repo, cfg["tickets_dir"], dep, key, pr_list, ref, accepted.get(dep))
            if how is None:
                raise Refused(f"{key}: depends_on names {dep}, not in --tickets — it has no merged PR and is not "
                              f"{key}'s parent epic; add it to the fleet, or merge it first")
            external.append((key, dep, how))
    unused = sorted(set(accepted) - {dep for _, dep, _ in external})
    if unused:
        raise Refused(f"--accept-external names {', '.join(unused)}, which no ticket in --tickets depends on "
                      f"outside the fleet")
    return {"orch": orch, "tickets": tickets, "order": list(keys), "external_deps": external,
            "prs": pr_list}


def external_dep(repo, tickets_dir, dep, key, pr_list, ref="main", accepted=None):
    """Why an out-of-fleet dependency does not hold <key> back, or None when nothing shows it is settled.
    Only repo evidence counts: a MERGED PR in the snapshot, the dependency's own ticket listing <key> in
    its `depends_on` (an epic waits on its children; a child naming its epic is a parent link, not a
    prerequisite), or a commit on <ref> the HUMAN accepted (`--accept-external DEP=SHA`) — re-verified on
    every call: it exists, it is on <ref>, and its subject names DEP. A commit that merely names DEP is a
    candidate: it refuses, naming the candidates, and is never accepted on its own. A `status:` field is
    never read — a ticket's own claim is not evidence."""
    merged = sorted((p for p in pr_list if str(p.get("state", "")).upper() == "MERGED"
                     and re.search(rf"(^|[/_-]){re.escape(dep)}([_-]|$)", p.get("headRefName", ""))),
                    key=lambda p: str(p.get("number")))
    if merged:
        return f"satisfied | pr #{merged[0].get('number')} merged"
    tfile = ticket_file(repo, tickets_dir, dep)
    if tfile and key in as_list(frontmatter(read_text(tfile) or "").get("depends_on")):
        return f"ignored | parent epic (its depends_on lists {key})"
    if accepted:
        code, full = git(repo, "rev-parse", "--verify", "--quiet", f"{accepted}^{{commit}}")
        if code != 0:
            raise Refused(f"--accept-external {dep}={accepted}: no such commit in this clone")
        full = full.strip()
        code, _ = git(repo, "merge-base", "--is-ancestor", full, ref)
        if code != 0:
            raise Refused(f"--accept-external {dep}={accepted}: the commit is not on {ref}")
        _, subject = git(repo, "log", "-1", "--format=%s", full)
        if not names_key(subject, dep):
            raise Refused(f"--accept-external {dep}={accepted}: its subject does not name {dep} "
                          f"(\"{subject.strip()[:80]}\")")
        return f"satisfied | commit {full[:12]} on {ref}, accepted by the human"
    code, log = git(repo, "log", ref, "--format=%H%x09%s", "-F", f"--grep={dep}")
    found = [ln.split("\t", 1) for ln in log.splitlines() if code == 0 and "\t" in ln]
    found = [(h, subj) for h, subj in found if names_key(subj, dep)]
    if found:
        named = ", ".join(f"{h[:12]} \"{subj[:60]}\"" for h, subj in found[:3])
        more = f" (+{len(found) - 3} more)" if len(found) > 3 else ""
        raise Refused(f"{key}: depends_on names {dep}, not in --tickets, with no merged PR in the snapshot; "
                      f"{ref} has candidate commit(s) {named}{more} — ask the human whether one lands {dep}; "
                      f"only on their yes pass --accept-external {dep}=<sha> to every call")
    return None


def external_lines(S):
    return [f"EXTERNAL: {key} → {dep} | {how}" for key, dep, how in S["external_deps"]]


# --------------------------------------------------------------------------- derivation


def fleet_graph(S):
    T = S["tickets"]
    deps = {k: [d for d in T[k]["deps"] if d in T] for k in T}
    seen, stack = {}, []

    def visit(k):
        if seen.get(k) == 1:
            raise Refused(f"depends_on has a cycle through {k}")
        if seen.get(k) == 2:
            return
        seen[k] = 1
        for d in deps[k]:
            visit(d)
        seen[k] = 2
        stack.append(k)
    for k in S["order"]:
        visit(k)
    kids = {k: [j for j in S["order"] if k in deps[j]] for k in T}
    memo = {}

    def bl(k):
        if k not in memo:
            memo[k] = 1 + max((bl(j) for j in kids[k]), default=0)
        return memo[k]
    return deps, {k: bl(k) for k in T}


def classes(S, key, paths):
    out = set(S["tickets"][key]["classes_declared"])
    for cls, globs in sorted(S["orch"].get("serial_classes", {}).items()):
        if paths and any(overlaps(p, g) for p in paths for g in as_list(globs)):
            out.add(cls)
    return out


def derive(S):
    T, st = S["tickets"], {}
    for k in S["order"]:
        t = T[k]
        pr = t["pr"]
        if pr and pr["state"] == "MERGED" and pr.get("by_key") and not t["gate2"]:
            # Found only because its branch names the key, and the ticket's doc records no Gate 2: the PR
            # (an epic's kick-off brief, say) is not shown to deliver the ticket. Never read as merged.
            st[k] = "UNCONFIRMED"
        elif pr and pr["state"] == "MERGED":
            st[k] = "MERGED"
        elif pr and pr["state"] == "CLOSED":
            st[k] = "ABANDONED"
        elif t["park"]:
            st[k] = "PARKED"
        elif pr and pr["state"] == "OPEN":
            st[k] = "PR_OPEN"
        elif t["running"] == "build":
            st[k] = "BUILDING"
        elif t["running"] == "plan":
            st[k] = "PLANNING"
        elif t["reviewed"] or (t["gate2"] and t["branch"]):
            st[k] = "INTERRUPTED_BUILD"
        elif t["gate2"]:
            st[k] = "PLANNED"
        elif t["worktree"]:
            st[k] = "INTERRUPTED_PLAN"
        else:
            st[k] = "PENDING"
    return st


def unconfirmed_why(key, ticket):
    pr = ticket["pr"]
    return (f"pr #{pr['number']} merged on {pr['head']}, found by its key only, and {key}'s doc records no "
            f"Gate 2 — confirm it delivers {key}, or drop {key} from the fleet")


def unmerged_writer(state, ticket):
    """Holds its files: building, an unmerged PR, or parked after its branch exists (it keeps its files,
    not its build slot)."""
    return state in ("BUILDING", "PR_OPEN", "PARKED_WITH_PR") or (state == "PARKED" and bool(ticket["branch"]))


def plan(S):
    T, orch = S["tickets"], S["orch"]
    deps, bl = fleet_graph(S)
    st = derive(S)
    for k in S["order"]:
        if st[k] == "PARKED" and T[k]["pr"] and T[k]["pr"]["state"] == "OPEN":
            st[k] = "PARKED_WITH_PR"
    key = {k: (-bl[k], S["order"].index(k)) for k in T}
    acts = {}

    def fs(k):
        return set(T[k]["paths"]) if T[k]["paths"] is not None else None

    def substantive(paths):
        return {p for p in paths if not matches(p, orch["mergeable_globs"]) and not matches(p, orch["deferred_files"])}

    def stack_parent(k):
        """The one fleet dependency not yet merged, or None; 'many' when two or more are unmerged."""
        open_deps = [d for d in deps[k] if st[d] != "MERGED"]
        return open_deps[0] if len(open_deps) == 1 else (None if not open_deps else "many")

    def ancestors(k, seen=None):
        seen = set() if seen is None else seen
        for d in deps[k]:
            if d not in seen:
                seen.add(d)
                ancestors(d, seen)
        return seen

    branch_owner = {T[k]["branch"]: k for k in T if T[k]["branch"]}
    stacked_on = {}                         # stacks decided earlier in this same tick

    def owner_of(branch):
        """The fleet ticket a branch belongs to — its worktree, its PR head, or its key in the name — or
        None for a branch outside the fleet (the default branch, an external base)."""
        if not branch:
            return None
        if branch in branch_owner:
            return branch_owner[branch]
        for k in S["order"]:
            pr = T[k]["pr"]
            if (pr and pr.get("head") == branch) or re.search(rf"(^|[/_-]){re.escape(k)}([_-]|$)", branch):
                return k
        return None

    def live(k):
        return k is not None and st[k] not in ("MERGED", "ABANDONED")

    def stands_on(k):
        """The unmerged fleet ticket k's branch is (or will be) cut from, or None for the default branch.
        Its open PR's base wins, then a stack decided this tick, then its run contract's base while that
        base's ticket is unmerged, then its one unmerged dependency. A merged base never counts."""
        pr = T[k]["pr"]
        if pr and pr.get("state") == "OPEN":
            o = owner_of(pr.get("base"))
            return o if live(o) and o != k else None
        if k in stacked_on:
            return stacked_on[k]
        o = owner_of(T[k].get("contract_base"))
        if live(o) and o != k:
            return o
        p = stack_parent(k)
        return p if p not in (None, "many") else None

    def chain(k):
        """Every unmerged ticket under k's branch, nearest first."""
        out, cur = [], stands_on(k)
        while cur is not None and cur not in out and cur != k:
            out.append(cur)
            cur = stands_on(cur)
        return out

    def depth(k):
        return len(chain(k))

    def base_name(t):
        return (T[t]["branch"] or t) if t else "default"

    for k in S["order"]:
        s = st[k]
        if s == "MERGED":
            acts[k] = ("DONE", f"pr #{T[k]['pr']['number']} merged" + (" | cleanup worktree" if T[k]["worktree"] else ""))
        elif s == "UNCONFIRMED":
            acts[k] = ("CHECK", unconfirmed_why(k, T[k]))
        elif s == "ABANDONED":
            acts[k] = ("DONE", "pr closed unmerged" + (" | cleanup worktree" if T[k]["worktree"] else ""))
        elif s in ("PARKED", "PARKED_WITH_PR"):
            p = T[k]["park"]
            acts[k] = ("PARKED", f"{p['reason']} | {p['items']} open item(s) | since {p['at']}"
                                 + (f" | worktree_setup failed: {p['setup']}" if p.get("setup") else ""))
        elif s == "PR_OPEN":
            acts[k] = ("DONE", f"pr #{T[k]['pr']['number']} open")
        elif s in ("BUILDING", "PLANNING"):
            acts[k] = ("RUNNING", s.lower())
        elif any(st[d] == "ABANDONED" for d in deps[k]):
            acts[k] = ("BLOCKED", "a dependency was abandoned")
    def clashes(k, skip, writers):
        """(writer, reason) for every writer k may not build beside; `skip` is k's own stack base."""
        mine, out = fs(k), []
        for w in writers:
            if w == k or w in skip:
                continue
            other = fs(w)
            shared_cls = sorted(classes(S, k, T[k]["paths"]) & classes(S, w, T[w]["paths"]))
            if mine is None:
                out.append((w, f"own change list unknown ({T[k]['paths_why']})"))
            elif other is None:
                out.append((w, f"{w}'s change list unknown"))
            elif shared_cls:
                out.append((w, f"class {', '.join(shared_cls)}"))
            else:
                subst = substantive(mine | other)
                shared = sorted({p for p in mine for q in other
                                 if (p in subst or q in subst) and overlaps(p, q)})
                if shared:
                    out.append((w, f"shared {', '.join(shared[:2])}" + (f" +{len(shared) - 2}" if len(shared) > 2 else "")))
        return out

    def wait_line(clash):
        w, why = clash[0]
        n = len({x for x, _ in clash})
        return ("WAIT", f"{why} with {w}" + (f" (+{n - 1} more)" if n > 1 else ""))

    def build_choice(k, p):
        """How k may build when it stands on p (or on the default branch): ('ok', p) beside every other
        writer, ('stack', w, why) on top of the one stack line that holds every file it clashes with, or
        ('wait', clash). Stacking serialises without a human: k is built on w's branch, which already
        carries everything below w, so nothing k touches is ever built side by side."""
        under = set(chain(k)) if p is None else {p} | set(chain(p))
        clash = clashes(k, under, writers)
        if not clash:
            return ("ok", p)
        holders = {w for w, _ in clash}
        for w in sorted(holders, key=lambda w: (-len(chain(w)), S["order"].index(w))):
            line = {w} | set(chain(w))
            if (holders <= line and (p is None or p in line) and k not in line and k not in ancestors(w)
                    and st[w] in ("PR_OPEN", "PARKED_WITH_PR") and T[w]["branch"]
                    and depth(w) + 1 <= orch["max_stack_depth"]):
                return ("stack", w, dict(clash)[w])
        return ("wait", clash)

    def waiting(k, clash):
        acts[k] = wait_line(clash)
        holders = {w for w, _ in clash}
        merges = sorted(w for w in holders if st[w] in ("PR_OPEN", "PARKED_WITH_PR"))
        if merges and len(merges) == len(holders):         # a build still in flight clears by itself
            S.setdefault("waits_on", {})[k] = merges

    def rebase_note(k, new):
        """A branch planned on one base and built on another is moved there by a rebase from its run
        contract's base commit — named here, so nobody edits a contract or a branch by hand."""
        cb = T[k].get("contract_base")
        if not cb or owner_of(cb) == new:
            return ""
        return f" | rebase from {cb}@{T[k]['contract_sha']}"

    # The writers already holding files: building, an unmerged PR, or parked with a branch.
    writers = [k for k in S["order"] if unmerged_writer(st[k], T[k])]
    n_build = sum(1 for k in T if st[k] == "BUILDING")
    n_plan = sum(1 for k in T if st[k] == "PLANNING")

    # Interrupted runs resume first — under the same caps and the same overlap check as an admission.
    # An interrupted build holds its files whether it resumes now or waits.
    for k in sorted((k for k in T if k not in acts and st[k] in ("INTERRUPTED_BUILD", "INTERRUPTED_PLAN")),
                    key=lambda k: key[k]):
        p = stands_on(k)
        cb = T[k].get("contract_base")
        if st[k] == "INTERRUPTED_PLAN":
            base = cb if cb and owner_of(cb) is None else base_name(p)
            if n_plan >= orch["k_plan"]:
                acts[k] = ("WAIT", f"cap plan {n_plan}/{orch['k_plan']}")
            else:
                acts[k] = ("RESUME", f"plan | base {base} | interrupted (no runner, no Gate 2)")
                st[k] = "PLANNING"
                n_plan += 1
            continue
        writers.append(k)
        if p is None and stack_parent(k) == "many":
            acts[k] = ("WAIT", "two or more dependencies have unmerged PRs; a ticket stacks on one parent")
            continue
        choice = build_choice(k, p)
        if choice[0] == "wait":
            waiting(k, choice[1])
            continue
        if n_build >= orch["k_build"]:
            acts[k] = ("WAIT", f"cap build {n_build}/{orch['k_build']}")
            continue
        new = choice[1]
        if choice[0] == "stack" and not cb:
            acts[k] = ("WAIT", f"{choice[2]} with {new} | no run contract to rebase from")
            continue
        base = cb if (new is None and cb and owner_of(cb) is None) else base_name(new)
        # A cleared Gate 2 with no review record is the planned hand-back, not a lost run.
        how = (f"stack on {new} | {choice[2]}" if choice[0] == "stack" else
               "interrupted (no runner, no PR)" if T[k]["reviewed"] else "after Gate 2 (no runner, no PR yet)")
        acts[k] = ("RESUME", f"build | base {base}{rebase_note(k, new)} | {how}")
        if choice[0] == "stack":
            stacked_on[k] = new
        st[k] = "BUILDING"
        n_build += 1

    for k in sorted((k for k in T if k not in acts and st[k] == "PENDING"), key=lambda k: key[k]):
        parent = stack_parent(k)
        blockers = [d for d in deps[k] if st[d] not in ("MERGED", "PR_OPEN", "PARKED_WITH_PR")]
        if blockers:
            acts[k] = ("WAIT", f"depends on {', '.join(blockers)} (not built yet)")
        elif parent == "many":
            acts[k] = ("WAIT", "two or more dependencies have unmerged PRs; a ticket stacks on one parent")
        elif parent and depth(parent) + 1 > orch["max_stack_depth"]:
            acts[k] = ("WAIT", f"stack deeper than {orch['max_stack_depth']}")
            S.setdefault("waits_on", {})[k] = [parent]
        elif n_plan >= orch["k_plan"]:
            acts[k] = ("WAIT", f"cap plan {n_plan}/{orch['k_plan']}")
        else:
            acts[k] = ("ADMIT", f"plan | base {base_name(parent)}")
            n_plan += 1

    fleet_left = [k for k in T if st[k] not in ("MERGED", "ABANDONED", "PR_OPEN", "PARKED_WITH_PR")]
    for k in sorted((k for k in T if k not in acts and st[k] == "PLANNED"), key=lambda k: key[k]):
        parent = stack_parent(k)
        blockers = [d for d in deps[k] if st[d] not in ("MERGED", "PR_OPEN", "PARKED_WITH_PR")]
        if blockers:
            acts[k] = ("WAIT", f"depends on {', '.join(blockers)} (no PR yet)")
            continue
        if parent == "many":
            acts[k] = ("WAIT", "two or more dependencies have unmerged PRs; a ticket stacks on one parent")
            continue
        if "release" in classes(S, k, T[k]["paths"]) and any(o != k for o in fleet_left):
            acts[k] = ("WAIT", "release waits until every other ticket has a PR")
            continue
        choice = build_choice(k, parent)
        if choice[0] == "wait":
            waiting(k, choice[1])
            continue
        if n_build >= orch["k_build"]:
            acts[k] = ("WAIT", f"cap build {n_build}/{orch['k_build']}")
            continue
        new = choice[1]
        if choice[0] == "ok":
            acts[k] = ("ADMIT", f"build | base {base_name(new)}{rebase_note(k, new)}")
        else:
            acts[k] = ("STACK", f"build on {new} | base {T[new]['branch']}{rebase_note(k, new)} | {choice[2]}")
            stacked_on[k] = new
        writers.append(k)
        n_build += 1
    return st, acts, bl, deps


def critical_path(S, bl, deps, st):
    open_ = [k for k in S["order"] if st[k] not in ("MERGED", "ABANDONED")]
    if not open_:
        return []
    start = min(open_, key=lambda k: (-bl[k], S["order"].index(k)))
    path = [start]
    while True:
        kids = [j for j in S["order"] if path[-1] in deps[j] and j in open_]
        if not kids:
            return path
        path.append(min(kids, key=lambda k: (-bl[k], S["order"].index(k))))


def merge_order(S, deps, bl, st):
    T = S["tickets"]
    branch_owner = {T[k]["branch"]: k for k in T if T[k]["branch"]}
    parents = {k: set(deps[k]) for k in T}
    for k in T:
        pr = T[k]["pr"]
        if pr and pr.get("base") in branch_owner:
            parents[k].add(branch_owner[pr["base"]])
    cand = [k for k in S["order"] if st[k] in ("PR_OPEN", "PARKED_WITH_PR")]
    done, out = {k for k in T if st[k] == "MERGED"}, []
    while cand:
        ready = [k for k in cand if all(p in done or p not in cand for p in parents[k])]
        ready = ready or cand
        k = min(ready, key=lambda k: (-bl[k], S["order"].index(k)))
        out.append(k)
        done.add(k)
        cand.remove(k)
    return out


# --------------------------------------------------------------------------- output


def fleet_line(S, st):
    c = lambda *names: sum(1 for k in S["tickets"] if st[k] in names)   # noqa: E731
    o = S["orch"]
    return (f"FLEET: {len(S['tickets'])} tickets | merged {c('MERGED')} | pr-open {c('PR_OPEN')} | "
            f"building {c('BUILDING')} | planning {c('PLANNING')} | parked {c('PARKED', 'PARKED_WITH_PR')} | "
            f"waiting {c('PENDING', 'PLANNED', 'INTERRUPTED_PLAN', 'INTERRUPTED_BUILD', 'UNCONFIRMED')} | "
            f"K {c('BUILDING')}/{o['k_build']}")


def cmd_plan(S, as_json, only=None):
    st0 = derive(S)
    st, acts, bl, deps = plan(S)
    lines = [fleet_line(S, st0)] + ([] if only else external_lines(S))
    for k in S["order"]:
        if only and k != only:
            continue
        verb, why = acts.get(k, ("WAIT", "nothing to do yet"))
        lines.append(f"SCHED: {k} | {verb} | {why}")
    cp = critical_path(S, bl, deps, st0)
    if cp and not only:
        lines.append(f"CRITICAL PATH: {' → '.join(cp)} ({len(cp)})")
    if not only:
        lines += waiting_lines(S)
    if only:
        t = S["tickets"][only]
        lines.append(f"EXPLAIN: {only} | state {st0[only]} | deps {', '.join(t['deps']) or 'none'} | "
                     f"files {'unknown (' + t['paths_why'] + ')' if t['paths'] is None else ', '.join(t['paths']) or 'none'} | "
                     f"classes {', '.join(sorted(classes(S, only, t['paths']))) or 'none'} | b-level {bl[only]}")
    if as_json:
        print(json.dumps({"states": st0, "actions": {k: list(v) for k, v in acts.items()},
                          "critical_path": cp, "lines": lines}, indent=1, sort_keys=True, ensure_ascii=False))
    else:
        print("\n".join(lines))
    return 0


def shared_lines(S, repo, default, order):
    """`MERGE SHARED:` — a PR that changes a `mergeable_globs` file an earlier PR in the merge order also
    changes, and is not built on that PR. Both add to the same file, so once the earlier one merges the
    later one conflicts; `resume` prepares the merge that keeps both sides."""
    T, globs = S["tickets"], S["orch"]["mergeable_globs"]
    if not globs or len(order) < 2:
        return []
    ref = main_ref(repo, default)
    files = {}
    for k in order:
        t = T[k]
        found = set(t["paths"] or [])
        if t["branch"]:
            code, mb = git(repo, "merge-base", ref, t["branch"])
            if code == 0:
                _, out = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "-z", mb.strip(), t["branch"])
                found |= {p for p in out.split("\0") if p}
        files[k] = {p for p in found if matches(p, globs)}
    out = []
    for j, k in enumerate(order):
        for i in order[:j]:
            both = sorted(files[k] & files[i])
            if not both or T[k]["pr"].get("base") == T[i]["pr"]["head"]:
                continue
            if T[i]["branch"] and T[k]["branch"] and \
                    git(repo, "merge-base", "--is-ancestor", T[i]["branch"], T[k]["branch"])[0] == 0:
                continue
            a, b = T[i]["pr"]["number"], T[k]["pr"]["number"]
            out.append(f"MERGE SHARED: #{b} ({k}) | after #{a} ({i}) | {', '.join(both[:3])} | both change a "
                       f"mergeable file — after #{a} merges, run resume before merging #{b}: it prepares the "
                       "merge that keeps both sides")
            break
    return out


def cmd_order(S, collector=None, repo=".", default="main"):
    st = derive(S)
    _, _, bl, deps = plan(S)
    for k in S["order"]:
        if st[k] == "PARKED" and S["tickets"][k]["pr"] and S["tickets"][k]["pr"]["state"] == "OPEN":
            st[k] = "PARKED_WITH_PR"
    order = merge_order(S, deps, bl, st)
    T = S["tickets"]
    parts = [f"{k} (#{T[k]['pr']['number']})" for k in order]
    if collector is not None:
        parts.append(f"bookkeeping (#{collector})")
    print("MERGE ORDER: " + (" → ".join(parts) if parts else "nothing to merge"))
    heads = {T[k]["pr"]["head"] for k in T if T[k]["pr"]}
    stacked = [k for k in order if T[k]["pr"].get("base") in heads]
    if stacked:
        print(f"MERGE HOW: merge commit, never squash — {len(stacked)} PR(s) are stacked "
              f"({', '.join(stacked)}); a squash merge makes every PR above it conflict")
        for k in order:
            above = [j for j in stacked if T[j]["pr"].get("base") == T[k]["pr"]["head"]]
            if above:
                print(f"STACK BASE: #{T[k]['pr']['number']} ({k}) | base of "
                      f"{', '.join('#' + str(T[j]['pr']['number']) for j in above)} | merge this PR with a "
                      "merge commit, never squash")
    for line in shared_lines(S, repo, default, order):
        print(line)
    for line in waiting_lines(S):
        print(line)
    return 0


def waiting_lines(S):
    """`WAITING ON YOU:` — a ticket the plan holds behind an open PR only a human can merge. A wait is
    never silent at fleet end: `INBOX: 0 parked` alone would hide it."""
    T, by = S["tickets"], {}
    for k, holders in sorted(S.get("waits_on", {}).items()):
        for w in holders:
            by.setdefault(w, []).append(k)
    return [f"WAITING ON YOU: merge #{T[w]['pr']['number'] if T[w]['pr'] else '?'} ({w}) → unblocks {', '.join(ks)}"
            for w, ks in sorted(by.items())]


def cmd_waves(S, repo, default="main", settings=None, index=None):
    """Preview only: each admitted ticket is assumed to finish within its wave. Files come from the
    Gate-2 change list when present, else the `touches` frontmatter, else they are unknown — and an
    unknown set is shown, never counted as disjoint in a real admission."""
    T, orch = S["tickets"], S["orch"]
    deps, bl = fleet_graph(S)
    files = {}
    for k in T:
        files[k] = set(T[k]["paths"]) if T[k]["paths"] is not None else (set(T[k]["touches"]) or None)
    done, waves = set(), []
    while len(done) < len(T):
        ready = sorted((k for k in T if k not in done and all(d in done for d in deps[k])),
                       key=lambda k: (-bl[k], S["order"].index(k)))
        wave = []
        for k in ready:
            if len(wave) >= orch["k_build"]:
                break
            ok = True
            for w in wave:
                if classes(S, k, files[k] and sorted(files[k])) & classes(S, w, files[w] and sorted(files[w])):
                    ok = False
                elif files[k] is not None and files[w] is not None:
                    shared = {p for p in files[k] & files[w]
                              if not matches(p, orch["mergeable_globs"]) and not matches(p, orch["deferred_files"])}
                    ok = ok and not shared
            if ok:
                wave.append(k)
        wave = wave or ready[:1]
        done |= set(wave)
        waves.append(wave)
    unknown = [k for k in S["order"] if files[k] is None]
    lanes, longest = lane_lines(S, deps, files, waves)
    pre = preflight_lines(S, repo, default, settings, index)
    for line in pre + external_lines(S):
        print(line)
    for i, w in enumerate(waves, 1):
        print(f"WAVE {i}: {' + '.join(w)}")
    for line in lanes:
        print(line)
    print(f"WAVES: {len(T)} tickets | {len(waves)} waves | K {orch['k_build']} | "
          f"{len(unknown)} with unknown files" + (f" ({', '.join(unknown)} — estimate only)" if unknown else ""))
    print(handover_line(pre, lanes, longest > 1))
    return 0


MERGE_PREFLIGHTS = ("merge_strategy", "merge_settings")


def handover_line(pre, lanes, stacks):
    """`HANDOVER: recommend …` — the option the handover question puts first, decided here rather than by
    the reader: a `STOP`, a `WARN`, or a `LANES ESTIMATE` recommends fixing first. A merge-method warning
    counts only when a lane will stack — a squash merge breaks nothing an unstacked PR rests on."""
    reasons, moot = [], []
    for line in pre:
        name, verdict = [x.strip() for x in line[len("PREFLIGHT:"):].split("|")[:2]]
        if verdict == "ok":
            continue
        if name in MERGE_PREFLIGHTS and not stacks:
            moot.append(f"{name} {verdict}")
            continue
        reasons.append(f"{name} {verdict}")
    if any(line.startswith("LANES ESTIMATE:") for line in lanes):
        reasons.append("LANES ESTIMATE")
    if reasons:
        return f"HANDOVER: recommend fix-first | {', '.join(reasons)}"
    if moot:
        # Printed beside the WARN lines it sets aside, so it never reads as "no warning".
        return (f"HANDOVER: recommend start | {', '.join(moot)} "
                f"{'does' if len(moot) == 1 else 'do'} not apply: no lane stacks")
    return "HANDOVER: recommend start | no preflight warning" + (" on a stacking fleet" if stacks else "")


def lane_lines(S, deps, files, waves):
    """`LANE:` — tickets joined by a dependency, a shared substantive file, a shared serial class or an
    unknown file set build one after another as one stack; separate lanes build side by side. Printed
    before the human leaves, so a fleet that is one chain in disguise is said to be one."""
    T, orch, order = S["tickets"], S["orch"], S["order"]
    link, why = {k: set() for k in T}, {}

    def join(a, b, reason):
        link[a].add(b)
        link[b].add(a)
        why.setdefault(frozenset((a, b)), reason)
    for k in T:
        for d in deps[k]:
            join(k, d, "depends_on")
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            if files[a] is None or files[b] is None:
                join(a, b, f"{a if files[a] is None else b} files unknown")
                continue
            cls = classes(S, a, sorted(files[a])) & classes(S, b, sorted(files[b]))
            shared = sorted({p for p in files[a] for q in files[b] if overlaps(p, q)
                             and not matches(p, orch["mergeable_globs"]) and not matches(p, orch["deferred_files"])})
            if cls or shared:
                join(a, b, f"class {sorted(cls)[0]}" if cls else f"shared {shared[0]}")
    wave_of = {k: i for i, w in enumerate(waves) for k in w}
    lanes, seen = [], set()
    for k in order:
        if k in seen:
            continue
        comp, todo = [], [k]
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                comp.append(x)
                todo.extend(sorted(link[x] - seen))
        lanes.append(sorted(comp, key=lambda x: (wave_of.get(x, 0), order.index(x))))
    out = []
    for i, lane in enumerate(lanes, 1):
        reasons = sorted({why[frozenset((a, b))] for a in lane for b in lane if frozenset((a, b)) in why
                          and why[frozenset((a, b))] != "depends_on"})
        out.append(f"LANE {i}: {' → '.join(lane)}" + (f" | {', '.join(reasons[:3])}" if reasons else ""))
    side = min(len(lanes), orch["k_build"])
    longest = max(len(lane) for lane in lanes) if lanes else 0
    if len(lanes) == 1 and longest > 1:
        note = ("one lane — no two builds run side by side; it builds as one stack, without waiting for a "
                "merge between tickets. Speed comes only from separate lanes")
    else:
        note = f"up to {side} build(s) side by side; each lane builds as one stack"
    out.append(f"LANES: {len(lanes)} lane(s) for {len(T)} ticket(s) | K {orch['k_build']} | {note}")
    unknown = [k for k in order if files[k] is None]
    if unknown and len(T) > 1:
        out.append(f"LANES ESTIMATE: {', '.join(unknown)} | files unknown, so joined to every lane — an estimate, "
                   "not the fleet's shape; add `touches:` to their frontmatter (or clear Gate 2) and run `waves` again")
    return out, longest


def merge_settings_line(settings):
    """The repo's own merge settings, when the caller fetched them: the button a human will press, not the
    history that only predicts it. Returns (line, merge_commits_only)."""
    if settings is None:
        return None, False
    vals = {k: settings.get(k) if isinstance(settings, dict) else None
            for k in ("allow_squash_merge", "allow_rebase_merge", "allow_merge_commit")}
    if not all(isinstance(v, bool) for v in vals.values()):
        return ("PREFLIGHT: merge_settings | WARN | not readable — expected allow_squash_merge, allow_rebase_merge "
                "and allow_merge_commit as true/false"), False
    if not vals["allow_merge_commit"]:
        return ("PREFLIGHT: merge_settings | WARN | merge commits are turned off — a stacked PR can only be "
                "squashed or rebased, which makes every PR above it conflict; turn merge commits on"), False
    allowed = [n for n, k in (("squash", "allow_squash_merge"), ("rebase", "allow_rebase_merge")) if vals[k]]
    if not allowed:
        return "PREFLIGHT: merge_settings | ok | merge commits only", True
    return (f"PREFLIGHT: merge_settings | WARN | {' and '.join(allowed)} merge allowed — the merge button can "
            f"squash a stacked PR; turn {' and '.join(allowed)} merging off while this fleet's stacks are open, "
            "or merge each stacked PR with a merge commit"), False


def preflight_lines(S, repo, default="main", settings=None, index=None):
    """What would stop or slow an unattended fleet, read before the human leaves. Reads only."""
    orch, out = S["orch"], []
    repo = os.path.abspath(repo)
    wt = os.path.normpath(os.path.join(repo, orch["worktree_dir"]))
    try:
        rel = os.path.relpath(wt, repo)
    except ValueError:                      # Windows: another drive is outside the repo
        rel = wt
    if rel == ".." or rel.startswith(".." + os.sep) or os.path.isabs(rel):
        out.append("PREFLIGHT: worktree_dir | ok | outside the repo")
    else:
        code, _ = git(repo, "check-ignore", "-q", "--no-index", repo_path(rel) + "/probe")
        out.append("PREFLIGHT: worktree_dir | ok | git-ignored" if code == 0 else
                   f"PREFLIGHT: worktree_dir | STOP | {repo_path(rel)}/ is not git-ignored — add it to .gitignore, "
                   "or set orchestrate.worktree_dir outside the repo")
    out.append("PREFLIGHT: worktree_setup | ok | set" if orch.get("worktree_setup") else
               "PREFLIGHT: worktree_setup | WARN | unset — a fresh worktree has no installed dependencies, so each "
               "runner installs them itself or its first gate run fails on the environment")
    code, _ = git(repo, "rev-parse", "--verify", "--quiet", f"origin/{default}")
    verdict, _ = merge_strategy(repo, f"origin/{default}" if code == 0 else default)
    settings_line, merge_only = merge_settings_line(settings)
    if verdict.startswith("merge-commits"):
        out.append(f"PREFLIGHT: merge_strategy | ok | {verdict}")
    elif merge_only:
        out.append(f"PREFLIGHT: merge_strategy | ok | {verdict} — history only: the repo now allows merge "
                   "commits only, so no stacked PR can be squashed")
    else:
        out.append(f"PREFLIGHT: merge_strategy | WARN | {verdict} — a stacked PR merged by squash or rebase makes "
                   "every PR above it conflict; merge the fleet's stacked PRs with a merge commit")
    if settings_line:
        out.append(settings_line)
    graph = code_graph_line(repo, f"origin/{default}" if code == 0 else default, index)
    if graph:
        out.append(graph)
    for k in S["order"]:
        t = S["tickets"][k]
        if t["pr"] and t["pr"]["state"] == "MERGED" and t["pr"].get("by_key") and not t["gate2"]:
            out.append(f"PREFLIGHT: merged_pr | WARN | {k}: {unconfirmed_why(k, t)}")
    return out


def code_graph_line(repo, ref, index):
    """`PREFLIGHT: code_graph` when the project's `code_graph.mode` is `recommended`: the index the runners
    will query, against the fleet's base. `--index` carries what `get_index_status` answered (the commit
    the index was built at, or `absent`); the script never queries the graph itself."""
    try:
        with open(os.path.join(repo, ".harness.json"), encoding="utf-8-sig") as fh:
            graph = json.load(fh).get("code_graph")
    except (OSError, ValueError, AttributeError):
        graph = None
    if not isinstance(graph, dict) or graph.get("mode") != "recommended":
        return None
    if not index:
        return ("PREFLIGHT: code_graph | WARN | index state not given — call get_index_status and pass "
                "--index <commit>|absent")
    if index == "absent":
        return ("PREFLIGHT: code_graph | WARN | no index — runners will answer `not available`; refresh the "
                "index before the handover")
    found, _ = git(repo, "merge-base", "--is-ancestor", index, ref)
    code, out = git(repo, "log", "--format=%H", f"{index}..{ref}")
    if found != 0 or code != 0:
        return f"PREFLIGHT: code_graph | WARN | index commit {index} not found on {ref} — refresh the index"
    behind = len(out.split())
    if behind == 0:
        return f"PREFLIGHT: code_graph | ok | current @ {index}"
    return (f"PREFLIGHT: code_graph | WARN | stale: {behind} commit(s) behind {ref} — refresh the index before "
            f"the handover")


def cmd_recheck(S, repo, default):
    st = derive(S)
    ref = main_ref(repo, default)
    for k in S["order"]:
        t = S["tickets"][k]
        if st[k] not in ("PR_OPEN", "PARKED") or not t["pr"] or t["pr"]["state"] != "OPEN" or not t["branch"]:
            continue
        code, mb = git(repo, "merge-base", ref, t["branch"])
        if code != 0:
            print(f"RECHECK: {k} | not-checkable | no merge base with {ref}")
            continue
        _, moved = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "-z", mb.strip(), ref)
        moved = {p for p in moved.split("\0") if p}
        if not moved:
            print(f"RECHECK: {k} | current | {ref} has not moved")
            continue
        mine = set(t["paths"]) if t["paths"] is not None else None
        if mine is None:
            print(f"RECHECK: {k} | substantive | own change list unknown — treat every change as overlapping")
            continue
        both = sorted(mine & moved)
        orch = S["orch"]
        subst = [p for p in both if not matches(p, orch["mergeable_globs"]) and not matches(p, orch["deferred_files"])]
        kind = "substantive" if subst else ("mergeable" if both else "none")
        print(f"RECHECK: {k} | {kind} | {', '.join((subst or both)[:3]) or 'no shared file'}")
    return 0


def cmd_stakes(S, repo, default):
    """The high-stakes check read across the fleet: a sibling may declare a glob that this PR's change
    falls under, which neither this ticket's base nor its own review saw."""
    import high_stakes as hs   # the one matcher `review` also runs
    st = derive(S)
    ref = main_ref(repo, default)
    T = S["tickets"]
    flagged = 0
    for k in S["order"]:
        t = T[k]
        if st[k] not in ("PR_OPEN", "PARKED") or not t["pr"] or t["pr"]["state"] != "OPEN" or not t["branch"]:
            continue
        pbase = t["pr"].get("base") or default
        base = ref if pbase == default else (
            f"origin/{pbase}" if git(repo, "rev-parse", "--verify", "--quiet", f"origin/{pbase}")[0] == 0 else pbase)
        refs = [ref] + [T[j]["branch"] for j in S["order"] if j != k and T[j]["branch"]]
        code, lines = hs.run(repo, base, t["branch"], None, refs)
        paths = [ln.strip()[2:] for ln in lines[1:]]
        seat = t["reviewer"]
        if code == hs.EXIT_NONE:
            verdict, why = "ok", "0 changed path(s) match"
        elif seat == "on":
            verdict, why = "reviewed", f"{len(paths)} high-stakes path(s), the reviewer ran"
        elif seat == "off-accepted" and code == hs.EXIT_MATCH:
            verdict, why = "accepted", f"--accept-high-stakes: {', '.join(paths[:3])}"
        else:
            flagged += 1
            what = ", ".join(paths[:3]) if code == hs.EXIT_MATCH else lines[0].split("—", 1)[-1].strip()
            seat_txt = "reviewer waived" if seat in ("off", "off-accepted") else "reviewer state not recorded"
            verdict, why = "re-review", f"{seat_txt} | {what}"
        print(f"STAKES: {k} | {verdict} | {why}")
    print(f"STAKES: {flagged} PR(s) to re-review before merge")
    return 0


def cmd_collect(S, repo):
    st = derive(S)
    _, _, bl, deps = plan(S)
    merged = [k for k in S["order"] if st[k] in ("MERGED", "PR_OPEN")]
    order = [k for k in merge_order(S, deps, bl, {**st, **{k: "PR_OPEN" for k in merged}}) if k in merged]
    cfg = load_config(repo)
    blocks, files = [], set()
    for k in order:
        t = S["tickets"][k]
        root = os.path.join(repo, S["orch"]["worktree_dir"], k) if t["worktree"] else repo
        doc = read_text(os.path.join(root, cfg["work_dir"], f"{k}.work.md"))
        if doc is None:
            tf = ticket_file(root, cfg["tickets_dir"], k)
            doc = working_doc(read_text(tf) if tf else "")
        for path, body in DEFERRED_RE.findall(doc_section(doc, "Phase 5")):
            blocks.append((k, path, body))
            files.add(path)
    for k, path, body in blocks:
        raw = b""
        try:
            with open(os.path.join(repo, repo_path(path)), "rb") as fh:
                raw = fh.read()
        except OSError:
            pass
        where = "the block" if BINARY_RE.search(body) else ("the target file" if b"\0" in raw else None)
        if where:
            print(f"COLLECT: REFUSED | {k} → {path} | {where} holds binary content (a NUL or control byte) — "
                  "apply nothing; fix the block in that ticket's working doc and run collect again")
            return 2
    landed, todo = 0, []
    for k, path, body in blocks:
        text = read_text(os.path.join(repo, repo_path(path))) or ""
        if body.strip() and body.strip() in text:
            landed += 1
        else:
            todo.append((k, path, body))
    blocks, files = todo, {p for _, p, _ in todo}
    print(f"COLLECT: {len(blocks)} block(s) | {len(files)} file(s) | from {len(order)} ticket(s)"
          + (f" | {landed} already in the checkout, skipped" if landed else ""))
    for k, path, body in blocks:
        pr = S["tickets"][k]["pr"]
        print(f"--- {k} (#{pr['number'] if pr else '?'}) → {path}")
        print(body.rstrip("\n"))
    return 0


def when(text):
    """ISO-8601 (a trailing Z allowed) or epoch seconds → epoch seconds, or None."""
    text = (text or "").strip()
    if re.fullmatch(r"\d+(\.\d+)?", text):
        return float(text)
    try:
        dt = datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt.timestamp()


def unknown_or(count, missing, section):
    """A count read from one section of every doc — `unknown` naming the section and how many docs lack
    it, never a 0 that only means the section was not found."""
    return count if not missing else f"unknown:no-{section}-section-in-{missing}-doc(s)"


BRIEF_RE = re.compile(r"^\s*TICKET\s+(\S+)\s+·\s+STAGE\s+(plan|build)\b")


def first_user_text(path):
    """(timestamp, text) of a JSONL transcript's first user message, or (None, "")."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get("type") != "user":
                    continue
                content = (rec.get("message") or {}).get("content")
                if isinstance(content, list):
                    content = "".join(c.get("text", "") for c in content if isinstance(c, dict))
                return rec.get("timestamp"), content if isinstance(content, str) else ""
    except OSError:
        pass
    return None, ""


def transcript_tokens(path):
    """(total, fresh) over a transcript's assistant messages, each message id counted once (its last
    record). total = input + cache creation + cache read + output; fresh = input + cache creation."""
    usage = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            msg = rec.get("message") or {}
            if rec.get("type") == "assistant" and isinstance(msg.get("usage"), dict):
                usage[msg.get("id") or len(usage)] = msg["usage"]
    num = lambda u, k: u.get(k) if isinstance(u.get(k), int) else 0  # noqa: E731
    fresh = sum(num(u, "input_tokens") + num(u, "cache_creation_input_tokens") for u in usage.values())
    total = fresh + sum(num(u, "cache_read_input_tokens") + num(u, "output_tokens") for u in usage.values())
    return total, fresh


def runner_tokens(folder, keys, start):
    """(total, fresh, transcripts found) for the fleet's runner transcripts under `folder`."""
    total = fresh = found = 0
    for root, _, names in os.walk(folder):
        for name in names:
            path = os.path.join(root, name)
            if not name.endswith(".jsonl") or os.path.getmtime(path) < start:
                continue
            when_, text = first_user_text(path)
            m = BRIEF_RE.match(text or "")
            if not m or m.group(1) not in keys or when(when_ or "") is None or when(when_) < start:
                continue
            t, f = transcript_tokens(path)
            total, fresh, found = total + t, fresh + f, found + 1
    return total, fresh, found


def cmd_row(S, repo, o):
    """`FLEET ROW:` — counts only. Minutes are measured from the start the caller recorded; a start that
    cannot be read refuses the line rather than printing an estimate."""
    if o["fleet_log"]:
        log = read_text(o["fleet_log"])
        if log is None:
            print(f"mango_sched: REFUSED — --fleet-log {o['fleet_log']!r} cannot be read")
            return 2
        m = START_LINE_RE.search(log)
        o = dict(o, started=m.group(1) if m else "", runners=0, failed=0, parks_during={})
        for ln in log.splitlines():
            if not ln.strip().startswith("RUNNER:"):
                continue
            r = RUNNER_LINE_RE.match(ln.strip())
            if not r:
                print(f"mango_sched: REFUSED — the fleet log holds a RUNNER line that does not parse: {ln.strip()[:120]!r}")
                return 2
            if r.group(1) in S["tickets"]:
                o["runners"] += 1
                o["failed"] += r.group(3) == "failed"
                if r.group(3) == "parked":
                    reason = r.group(4)
                    o["parks_during"][reason] = o["parks_during"].get(reason, 0) + 1
    start = when(o["started"])
    now = when(o["now"]) if o["now"] else datetime.datetime.now(datetime.timezone.utc).timestamp()
    if start is None or now is None or now < start:
        print(f"mango_sched: REFUSED — --started {o['started']!r} / --now {o['now']!r} is not a readable start "
              "before now; FLEET ROW minutes are measured, never estimated")
        return 2
    st = derive(S)
    T = S["tickets"]
    parks = {}
    for k in S["order"]:
        if st[k] == "PARKED":
            reason = T[k]["park"]["reason"]
            parks[reason] = parks.get(reason, 0) + 1
    cfg = load_config(repo)
    blocks = answers = no_phase5 = no_clar = 0
    for k in S["order"]:
        root = os.path.join(repo, S["orch"]["worktree_dir"], k) if T[k]["worktree"] else repo
        doc = read_text(os.path.join(root, cfg["work_dir"], f"{k}.work.md"))
        if doc is None:
            tf = ticket_file(root, cfg["tickets_dir"], k)
            doc = working_doc(read_text(tf) if tf else "")
        no_phase5 += not has_section(doc, "Phase 5")
        no_clar += not has_section(doc, "Clarifications")
        blocks += len(DEFERRED_RE.findall(doc_section(doc, "Phase 5")))
        answers += sum(1 for ln in doc_section(doc, "Clarifications").splitlines() if INBOX_ANSWER_RE.search(ln))
    pr = sum(1 for k in T if T[k]["pr"] and T[k]["pr"]["state"] in ("OPEN", "MERGED"))
    # A ticket whose Gate-2 change list names a path its `touches:` did not: the fleet's shape (and its
    # forecast) was built on fewer files than the ticket changed. Counted only where both exist.
    short = sum(1 for k in T if T[k]["touches"] and T[k]["paths"] is not None
                and set(T[k]["paths"]) - set(T[k]["touches"]))
    tokens = fresh = "unmeasured"
    if o.get("transcripts"):
        total, fr, found = runner_tokens(o["transcripts"], set(T), start)
        if o["runners"] is None or found != o["runners"]:
            tokens = fresh = f"unknown:found-{found}-of-{o['runners'] if o['runners'] is not None else 'unmeasured'}-runner-transcript(s)"
        else:
            tokens, fresh = total, fr
    during = o.get("parks_during")
    during = "unmeasured" if during is None else (",".join(f"{r}:{n}" for r, n in sorted(during.items())) or "none")
    print(f"FLEET ROW: tickets={len(T)} pr={pr} parked={sum(parks.values())} failed={o['failed']} "
          f"minutes={int((now - start) // 60)} runners={o['runners'] if o['runners'] is not None else 'unmeasured'} "
          f"runner_tokens={tokens} runner_fresh={fresh} "
          f"parks={','.join(f'{r}:{n}' for r, n in sorted(parks.items())) or 'none'} parks_during={during} "
          f"deferred_blocks={unknown_or(blocks, no_phase5, 'Phase-5')} "
          f"inbox_answers={unknown_or(answers, no_clar, 'Clarifications')} touches_short={short}")
    return 0


def cmd_changelist(path):
    """What the scheduler reads from ONE working doc — run by a runner before it reports Gate 2 cleared,
    so a change list the scheduler cannot read is fixed while the plan is still open."""
    text = read_text(path)
    if text is None:
        print(f"CHANGE LIST: UNREADABLE | {path} cannot be read")
        return 2
    paths, why = change_list(working_doc(text))
    if paths is None:
        print(f"CHANGE LIST: UNREADABLE | {why} — put the literal label `Smallest change-list` above a table "
              "whose first column is `File/area`, one path per row; until then the scheduler treats this "
              "ticket's files as unknown and builds it alone")
        return 2
    print(f"CHANGE LIST: readable | {len(paths)} path(s) | {', '.join(paths[:5])}"
          + (f" … +{len(paths) - 5}" if len(paths) > 5 else ""))
    return 0


# --------------------------------------------------------------------------- CLI


def parse(argv):
    cmd, rest = argv[0], list(argv[1:])
    opts = {"repo": ".", "tickets": [], "prs": None, "running": {}, "k_build": None, "k_plan": None,
            "json": False, "default": "main", "key": None, "collector": None, "started": None, "now": None,
            "runners": None, "failed": 0, "failed_given": False, "fleet_log": None, "transcripts": None, "doc": None,
            "merge_settings": None, "accept_external": {}, "index": None}
    if cmd == "explain" and rest and not rest[0].startswith("--"):
        opts["key"] = rest.pop(0)
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == "--tickets":
            i += 1
            while i < len(rest) and not rest[i].startswith("--"):
                opts["tickets"].extend(x for x in rest[i].split(",") if x)
                i += 1
            continue
        if a == "--running":
            i += 1
            while i < len(rest) and not rest[i].startswith("--"):
                k, _, v = rest[i].partition("=")
                if v not in ("plan", "build"):
                    raise SystemExit(f"--running takes KEY=plan|build, got {rest[i]}")
                opts["running"][k] = v
                i += 1
            continue
        if a == "--accept-external":
            i += 1
            while i < len(rest) and not rest[i].startswith("--"):
                k, _, v = rest[i].partition("=")
                if not k or not re.fullmatch(r"[0-9a-f]{7,40}", v):
                    raise SystemExit(f"--accept-external takes DEP=SHA (7-40 hex), got {rest[i]}")
                opts["accept_external"][k] = v
                i += 1
            continue
        if a == "--json":
            opts["json"] = True
        elif a in ("--repo", "--prs", "--default", "--started", "--now", "--doc", "--merge-settings", "--fleet-log",
                   "--transcripts"):
            opts[a[2:].replace("-", "_")] = rest[i + 1]
            i += 1
        elif a == "--index":
            v = rest[i + 1] if i + 1 < len(rest) else ""
            if v != "absent" and not re.fullmatch(r"[0-9a-f]{7,40}", v):
                raise SystemExit(f"--index takes the index commit (7-40 hex) or absent, got {v}")
            opts["index"] = v
            i += 1
        elif a in ("--k-build", "--k-plan", "--collector", "--runners", "--failed"):
            opts[a[2:].replace("-", "_")] = int(rest[i + 1])
            opts["failed_given"] = opts["failed_given"] or a == "--failed"
            i += 1
        else:
            raise SystemExit(f"unknown argument {a}")
        i += 1
    return cmd, opts


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 1
    try:
        cmd, o = parse(argv)
    except (SystemExit, IndexError, ValueError) as exc:
        print(f"mango_sched: usage error — {exc}", file=sys.stderr)
        return 1
    if cmd not in ("plan", "explain", "order", "waves", "recheck", "stakes", "collect", "row", "changelist"):
        print(f"mango_sched: unknown subcommand '{cmd}'", file=sys.stderr)
        return 1
    if cmd == "changelist":
        if not o["doc"]:
            print("mango_sched: changelist needs --doc FILE", file=sys.stderr)
            return 1
        return cmd_changelist(o["doc"])
    if cmd == "row" and o["fleet_log"] and (o["started"] or o["runners"] is not None or o["failed_given"]):
        print("mango_sched: row takes --fleet-log or --started/--runners/--failed, not both", file=sys.stderr)
        return 1
    if cmd == "row" and not o["started"] and not o["fleet_log"]:
        print("mango_sched: row needs --fleet-log FILE or --started T (the fleet's recorded start)", file=sys.stderr)
        return 1
    if not o["tickets"]:
        print("mango_sched: --tickets is required", file=sys.stderr)
        return 1
    if len(set(o["tickets"])) != len(o["tickets"]):
        print("mango_sched: a ticket is named twice in --tickets", file=sys.stderr)
        return 1
    prs = None
    if o["prs"]:
        try:
            with open(o["prs"], encoding="utf-8") as fh:
                prs = json.load(fh)
        except (OSError, ValueError) as exc:
            print(f"mango_sched: NOT CHECKABLE — cannot read --prs ({exc})")
            return 3
    try:
        S = observe(o["repo"], o["tickets"], prs, o["running"], o)
        fleet_graph(S)
        if cmd == "plan":
            return cmd_plan(S, o["json"])
        if cmd == "explain":
            if o["key"] not in S["tickets"]:
                print(f"mango_sched: explain needs a KEY from --tickets, got {o['key']}", file=sys.stderr)
                return 1
            return cmd_plan(S, o["json"], only=o["key"])
        if cmd == "order":
            return cmd_order(S, o["collector"], os.path.abspath(o["repo"]), o["default"])
        if cmd == "waves":
            settings = None
            if o["merge_settings"]:
                try:
                    with open(o["merge_settings"], encoding="utf-8") as fh:
                        settings = json.load(fh)
                except (OSError, ValueError):
                    settings = {}
            return cmd_waves(S, o["repo"], o["default"], settings, o["index"])
        if cmd == "row":
            return cmd_row(S, os.path.abspath(o["repo"]), o)
        if cmd == "recheck":
            return cmd_recheck(S, o["repo"], o["default"])
        if cmd == "stakes":
            return cmd_stakes(S, os.path.abspath(o["repo"]), o["default"])
        return cmd_collect(S, o["repo"])
    except Refused as exc:
        print(f"mango_sched: REFUSED — {exc}")
        return 2
    except NotCheckable as exc:
        print(f"mango_sched: NOT CHECKABLE — {exc}")
        return 3


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
