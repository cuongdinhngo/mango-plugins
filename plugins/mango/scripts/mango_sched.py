#!/usr/bin/env python3
"""MANGO SCHED — the scheduler `/mango:orchestrate` runs on every tick. Stdlib only, no network.

It REPORTS and never rewrites: it reads the repo (config, ticket frontmatter, each ticket's working doc,
git worktrees and branches, and an optional PR snapshot the caller fetched) and prints what should
happen next. The skill performs every action. The same repo state gives byte-identical output.

  plan     --tickets K… [--prs FILE] [--running KEY=plan|build …] [--k-build N] [--k-plan N] [--json]
           every ticket's derived state and the next action for each (`SCHED:` lines, `FLEET:` line)
  explain  <KEY> --tickets K… [same options]      why <KEY> is where it is
  order    --tickets K… [--prs FILE]               `MERGE ORDER:` over dependencies and stacks
  waves    --tickets K… [--prs FILE] [--k-build N] a preview: `PREFLIGHT:` lines, then waves if every admitted
                                                   ticket finished in turn
  recheck  --tickets K… [--prs FILE] [--default B] for each open PR, the files `main` changed that it also touches
  collect  --tickets K… [--prs FILE]               the deferred bookkeeping blocks of merged tickets, in merge order

Common: --repo DIR (default: the current directory).

State is DERIVED, never stored: there is no state file and no lock file. A ticket's state comes from, in
order: its PR (merged / closed / open), a `PARK:` line in its working doc's `Session status`, the
runners the caller says are in flight (`--running`), `Gate 2 status: cleared` plus a readable change
list, and its worktree. A mutex class is held by a ticket that is BUILDING or has an unmerged PR.

Build admission reads the Gate-2 change list's `File/area` cells. A row with no path makes the ticket's
file set UNKNOWN, and UNKNOWN conflicts with every other writer — it is never treated as disjoint.

A dependency outside --tickets is read from repo evidence only: a MERGED PR in the snapshot satisfies it, and
a dependency whose own `depends_on` lists the ticket (its parent epic) is ignored; each prints an `EXTERNAL:`
line. Anything else is refused.

Exit codes: 0 ok · 2 refused (a ticket file or `depends_on` key missing, an unsettled dependency, a cycle)
· 3 not checkable (git unreadable) · 1 usage.
"""

import fnmatch
import json
import os
import re
import subprocess
import sys

MANGO_SEPARATOR = "MANGO WORKING DOC (below this line is NOT part of the raw ticket)"
PARK_REASONS = ("want-decision", "permission", "conflict", "env-fault", "budget", "gate-red", "stall",
                "privacy")
PARK_RE = re.compile(r"PARK:\s*(" + "|".join(PARK_REASONS) + r")\s*\|\s*(\d+)\s+open item(?:\(s\)|s)?\s*\|"
                     r"\s*at\s+(\S+)")
DEFERRED_RE = re.compile(r"^```deferred[ \t]+(\S+)[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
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
    m = re.search(rf"^##\s+{re.escape(heading)}\b.*?$(.*?)(?=^##\s|\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def working_doc(text):
    """The working-doc portion of a file: below the separator when embedded, else the whole file."""
    if text and MANGO_SEPARATOR in text:
        return text.split(MANGO_SEPARATOR, 1)[1]
    return text or ""


def park_of(doc):
    m = PARK_RE.search(doc_section(doc, "Session status"))
    return {"reason": m.group(1), "items": int(m.group(2)), "at": m.group(3)} if m else None


def gate2_cleared(doc):
    return re.search(r"Gate 2 status:\**\s*cleared\b", doc) is not None


PATH_TOKEN = re.compile(r"`([^`\n]+)`|([\w.@-]+(?:[/\\][\w.@*-]+)+|[\w@-]+\.[A-Za-z0-9]{1,6})(?![\w/\\])")


def change_list(doc):
    """(paths, reason). paths is None when the set is UNKNOWN; reason says why."""
    m = re.search(r"Smallest change-list[^\n]*\n(?:[ \t]*\n)*((?:[ \t]*\|[^\n]*(?:\n|$))+)", doc)
    if not m:
        return None, "no change list"
    rows = [r for r in m.group(1).splitlines() if r.strip().startswith("|")]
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
        pr = next((p for p in pr_list if branch and p.get("headRefName") == branch), None) or \
            next((p for p in pr_list if re.search(rf"(^|[/_-]){re.escape(key)}([_-]|$)", p.get("headRefName", ""))), None)
        paths, why = change_list(doc) if doc else (None, "no working doc")
        contract = read_text(os.path.join(root, ".mango", f"run-contract-{key}.txt")) if has_wt else None
        cbase = re.search(r"^\s*base:\s*([A-Za-z0-9._/-]+)@[0-9a-f]{7,40}\s*$", contract or "", re.M)
        tickets[key] = {
            "deps": as_list(fm.get("depends_on")), "classes_declared": as_list(fm.get("serial_class")),
            "touches": [repo_path(t) for t in as_list(fm.get("touches"))], "worktree": has_wt, "branch": branch or None,
            "park": park_of(doc) if doc else None, "gate2": gate2_cleared(doc) if doc else False,
            "reviewed": bool(re.search(r"Reviewed at\s+`?[0-9a-f]{7,40}", doc or "")),
            "paths": paths, "paths_why": why,
            "pr": {"number": pr.get("number"), "state": str(pr.get("state", "")).upper(),
                   "base": pr.get("baseRefName"), "head": pr.get("headRefName")} if pr else None,
            "running": running.get(key), "contract_base": cbase.group(1) if cbase else None,
        }
    external = []
    for key in keys:
        for dep in tickets[key]["deps"]:
            if dep in tickets:
                continue
            how = external_dep(repo, cfg["tickets_dir"], dep, key, pr_list)
            if how is None:
                raise Refused(f"{key}: depends_on names {dep}, not in --tickets — it has no merged PR and is not "
                              f"{key}'s parent epic; add it to the fleet, or merge it first")
            external.append((key, dep, how))
    return {"orch": orch, "tickets": tickets, "order": list(keys), "external_deps": external}


def external_dep(repo, tickets_dir, dep, key, pr_list):
    """Why an out-of-fleet dependency does not hold <key> back, or None when nothing shows it is settled.
    Only repo evidence counts: a MERGED PR in the snapshot, or the dependency's own ticket listing <key> in
    its `depends_on` (an epic waits on its children; a child naming its epic is a parent link, not a
    prerequisite). A `status:` field is never read — a ticket's own claim is not evidence."""
    merged = sorted((p for p in pr_list if str(p.get("state", "")).upper() == "MERGED"
                     and re.search(rf"(^|[/_-]){re.escape(dep)}([_-]|$)", p.get("headRefName", ""))),
                    key=lambda p: str(p.get("number")))
    if merged:
        return f"satisfied | pr #{merged[0].get('number')} merged"
    tfile = ticket_file(repo, tickets_dir, dep)
    if tfile and key in as_list(frontmatter(read_text(tfile) or "").get("depends_on")):
        return f"ignored | parent epic (its depends_on lists {key})"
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
        if pr and pr["state"] == "MERGED":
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

    def depth(k, seen=()):
        p = stack_parent(k)
        if p in (None, "many") or p in seen:
            return 0
        return 1 + depth(p, seen + (k,))

    for k in S["order"]:
        s = st[k]
        if s == "MERGED":
            acts[k] = ("DONE", f"pr #{T[k]['pr']['number']} merged" + (" | cleanup worktree" if T[k]["worktree"] else ""))
        elif s == "ABANDONED":
            acts[k] = ("DONE", "pr closed unmerged" + (" | cleanup worktree" if T[k]["worktree"] else ""))
        elif s in ("PARKED", "PARKED_WITH_PR"):
            p = T[k]["park"]
            acts[k] = ("PARKED", f"{p['reason']} | {p['items']} open item(s) | since {p['at']}")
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

    # The writers already holding files: building, an unmerged PR, or parked with a branch.
    writers = [k for k in S["order"] if unmerged_writer(st[k], T[k])]
    n_build = sum(1 for k in T if st[k] == "BUILDING")
    n_plan = sum(1 for k in T if st[k] == "PLANNING")

    # Interrupted runs resume first — under the same caps and the same overlap check as an admission.
    # An interrupted build holds its files whether it resumes now or waits.
    for k in sorted((k for k in T if k not in acts and st[k] in ("INTERRUPTED_BUILD", "INTERRUPTED_PLAN")),
                    key=lambda k: key[k]):
        p = stack_parent(k)
        base = T[k].get("contract_base") or ((T[p]["branch"] or p) if p not in (None, "many") else "default")
        if st[k] == "INTERRUPTED_PLAN":
            if n_plan >= orch["k_plan"]:
                acts[k] = ("WAIT", f"cap plan {n_plan}/{orch['k_plan']}")
            else:
                acts[k] = ("RESUME", f"plan | base {base} | interrupted (no runner, no Gate 2)")
                st[k] = "PLANNING"
                n_plan += 1
            continue
        skip = {p} | {w for w in T if T[w]["branch"] and T[w]["branch"] == T[k].get("contract_base")}
        clash = clashes(k, skip, writers)
        if clash:
            acts[k] = wait_line(clash)
        elif n_build >= orch["k_build"]:
            acts[k] = ("WAIT", f"cap build {n_build}/{orch['k_build']}")
        else:
            acts[k] = ("RESUME", f"build | base {base} | interrupted (no runner, no PR)")
            st[k] = "BUILDING"
            n_build += 1
        writers.append(k)

    for k in sorted((k for k in T if k not in acts and st[k] == "PENDING"), key=lambda k: key[k]):
        parent = stack_parent(k)
        blockers = [d for d in deps[k] if st[d] not in ("MERGED", "PR_OPEN", "PARKED_WITH_PR")]
        if blockers:
            acts[k] = ("WAIT", f"depends on {', '.join(blockers)} (not built yet)")
        elif parent == "many":
            acts[k] = ("WAIT", "two or more dependencies have unmerged PRs; a ticket stacks on one parent")
        elif parent and depth(k) > orch["max_stack_depth"]:
            acts[k] = ("WAIT", f"stack deeper than {orch['max_stack_depth']}")
        elif n_plan >= orch["k_plan"]:
            acts[k] = ("WAIT", f"cap plan {n_plan}/{orch['k_plan']}")
        else:
            base = (T[parent]["branch"] or parent) if parent else "default"
            acts[k] = ("ADMIT", f"plan | base {base}")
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
        clash = clashes(k, {parent}, writers)
        holders = sorted({w for w, _ in clash})
        stackable = bool(clash) and (len(holders) == 1 and parent is None
                                     and k not in ancestors(clash[0][0])
                                     and st[clash[0][0]] in ("PR_OPEN", "PARKED_WITH_PR")
                                     and depth(clash[0][0]) + 1 <= orch["max_stack_depth"]
                                     and bool(T[clash[0][0]]["branch"]))
        if clash and not stackable:
            w, why = clash[0]
            acts[k] = ("WAIT", f"{why} with {w}" + (f" (+{len(holders) - 1} more)" if len(holders) > 1 else ""))
            continue
        if n_build >= orch["k_build"]:
            acts[k] = ("WAIT", f"cap build {n_build}/{orch['k_build']}")
            continue
        if not clash:
            base = (T[parent]["branch"] or parent) if parent else "default"
            acts[k] = ("ADMIT", f"build | base {base}")
            writers.append(k)
            n_build += 1
            continue
        w, why = clash[0]
        acts[k] = ("STACK", f"build on {w} | base {T[w]['branch']} | {why}")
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
            f"waiting {c('PENDING', 'PLANNED', 'INTERRUPTED_PLAN', 'INTERRUPTED_BUILD')} | "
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


def cmd_order(S):
    st = derive(S)
    _, _, bl, deps = plan(S)
    for k in S["order"]:
        if st[k] == "PARKED" and S["tickets"][k]["pr"] and S["tickets"][k]["pr"]["state"] == "OPEN":
            st[k] = "PARKED_WITH_PR"
    order = merge_order(S, deps, bl, st)
    parts = [f"{k} (#{S['tickets'][k]['pr']['number']})" for k in order]
    print("MERGE ORDER: " + (" → ".join(parts) if parts else "nothing to merge"))
    return 0


def cmd_waves(S, repo):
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
    for line in preflight_lines(S, repo) + external_lines(S):
        print(line)
    for i, w in enumerate(waves, 1):
        print(f"WAVE {i}: {' + '.join(w)}")
    print(f"WAVES: {len(T)} tickets | {len(waves)} waves | K {orch['k_build']} | "
          f"{len(unknown)} with unknown files" + (f" ({', '.join(unknown)} — estimate only)" if unknown else ""))
    return 0


def preflight_lines(S, repo):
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
    return out


def cmd_recheck(S, repo, default):
    st = derive(S)
    code, _ = git(repo, "rev-parse", "--verify", "--quiet", f"origin/{default}")
    main_ref = f"origin/{default}" if code == 0 else default
    for k in S["order"]:
        t = S["tickets"][k]
        if st[k] not in ("PR_OPEN", "PARKED") or not t["pr"] or t["pr"]["state"] != "OPEN" or not t["branch"]:
            continue
        code, mb = git(repo, "merge-base", main_ref, t["branch"])
        if code != 0:
            print(f"RECHECK: {k} | not-checkable | no merge base with {main_ref}")
            continue
        _, moved = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "-z", mb.strip(), main_ref)
        moved = {p for p in moved.split("\0") if p}
        if not moved:
            print(f"RECHECK: {k} | current | {main_ref} has not moved")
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
    print(f"COLLECT: {len(blocks)} block(s) | {len(files)} file(s) | from {len(order)} ticket(s)")
    for k, path, body in blocks:
        pr = S["tickets"][k]["pr"]
        print(f"--- {k} (#{pr['number'] if pr else '?'}) → {path}")
        print(body.rstrip("\n"))
    return 0


# --------------------------------------------------------------------------- CLI


def parse(argv):
    cmd, rest = argv[0], list(argv[1:])
    opts = {"repo": ".", "tickets": [], "prs": None, "running": {}, "k_build": None, "k_plan": None,
            "json": False, "default": "main", "key": None}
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
        if a == "--json":
            opts["json"] = True
        elif a in ("--repo", "--prs", "--default"):
            opts[a[2:]] = rest[i + 1]
            i += 1
        elif a in ("--k-build", "--k-plan"):
            opts[a[2:].replace("-", "_")] = int(rest[i + 1])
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
    if cmd not in ("plan", "explain", "order", "waves", "recheck", "collect"):
        print(f"mango_sched: unknown subcommand '{cmd}'", file=sys.stderr)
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
            return cmd_order(S)
        if cmd == "waves":
            return cmd_waves(S, o["repo"])
        if cmd == "recheck":
            return cmd_recheck(S, o["repo"], o["default"])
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
