#!/usr/bin/env python3
"""MANGO RESTACK — prepares, never pushes, the merge commit a stacked PR needs once its base PR was
squash- or rebase-merged. Stdlib only, no network. `/mango:orchestrate resume` runs it.

  mango_restack.py --tickets K… --prs FILE [--default B] [--accept-external DEP=SHA …] [--repo DIR]

For each open PR built on another ticket's branch (its run contract's `base:`), when that base's PR is
MERGED and its last commit (`headRefOid` in FILE) is not on the default branch, it prints one line:

  RESTACK: <KEY> | prepared | <sha> | a fast-forward of <branch>: …   one merge commit — parents: the
                                                                      branch head and the default branch;
                                                                      tree: the branch's own change (base
                                                                      tip → head) replayed on the default
                                                                      branch — printed only when that
                                                                      patch equals the branch's own patch
  RESTACK: <KEY> | not-prepared | <reason>                            a human merges, as before
  RESTACK: <KEY> | not-needed | <reason>                              a plain merge applies

For each open PR on the default branch whose merge with the default branch conflicts, it prints one line:

  BOOKKEEPING: <KEY> | prepared | <sha> | a fast-forward of <branch>: …   one merge commit — parents: the
                                                                          branch head and the default
                                                                          branch; every conflict lies in an
                                                                          `orchestrate.mergeable_globs` file
                                                                          and only adds lines on both sides,
                                                                          so both are kept (the default
                                                                          branch's lines first)
  BOOKKEEPING: <KEY> | not-prepared | <reason>                            a human merges, as before

It writes git OBJECTS only (`merge-tree --write-tree`, `merge-file --object-id`, `mktree`, `commit-tree`):
never a ref, a worktree, a file or a push. The commit's dates
are the later of its parents', so the same repo state prints the same sha.

Exit codes: 0 ok · 2 refused · 3 not checkable · 1 usage — as `mango_sched.py`.
"""

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mango_sched as ms  # noqa: E402
from mango_sched import NotCheckable, Refused, derive, git, main_ref  # noqa: E402


def git_io(repo, *args, env=None, inp=None):
    """git with stdin and extra environment; returns (code, stdout, stderr)."""
    try:
        out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8",
                             errors="replace", input=inp, env={**os.environ, **(env or {})})
    except OSError as exc:
        raise NotCheckable(f"git could not run ({exc})") from exc
    return out.returncode, out.stdout, out.stderr


def patch_id(repo, a, b):
    """The stable patch-id of `git diff a b`, or "" when the diff is empty."""
    _, diff, _ = git_io(repo, "diff", "--no-color", "--full-index", "--binary", a, b)
    if not diff.strip():
        return ""
    _, out, _ = git_io(repo, "patch-id", "--stable", inp=diff)
    return out.split()[0] if out.split() else ""


def restack_one(S, repo, default, ref, k, t):
    """The `RESTACK:` verdict for one open stacked PR whose base PR may have been squash-merged."""
    base = t["contract_base"]
    prs = S.get("prs") or []
    parent = next((p for p in prs if p.get("headRefName") == base), None)
    if parent is None:
        return f"not-prepared | no PR for its base {base} in the snapshot"
    n = parent.get("number")
    if str(parent.get("state", "")).upper() != "MERGED":
        return f"not-needed | its base {base} (#{n}) is not merged"
    tip = parent.get("headRefOid")
    if not tip:
        return f"not-prepared | the PR snapshot has no headRefOid for #{n} — add it to the --json fields"
    code, tip_full = git(repo, "rev-parse", "--verify", "--quiet", f"{tip}^{{commit}}")
    if code != 0:
        return f"not-prepared | #{n}'s last commit {tip[:12]} is not in this clone — fetch it"
    tip = tip_full.strip()
    if git(repo, "merge-base", "--is-ancestor", tip, ref)[0] == 0:
        return f"not-needed | #{n} merged with its own commits — a plain merge of {ref} applies"
    branch = t["branch"]
    _, head = git(repo, "rev-parse", "--verify", "--quiet", branch)
    head = head.strip()
    code, remote = git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}")
    if code == 0 and remote.strip() != head:
        return f"not-prepared | {branch} differs from origin/{branch} — the pushed branch is not the local one"
    if git(repo, "merge-base", "--is-ancestor", tip, head)[0] != 0:
        return f"not-prepared | {branch} is not built on #{n}'s last commit {tip[:12]}"
    code, out, err = git_io(repo, "merge-tree", "--write-tree", "--name-only", "--merge-base", tip, ref, head)
    if code == 1:
        files = out.split("\n\n", 1)[0].splitlines()[1:4]
        return f"not-prepared | replaying its own change on {ref} conflicts in {', '.join(files) or 'a file'}"
    if code != 0:
        return f"not-prepared | git merge-tree --merge-base failed (git 2.40+ needed): {err.strip()[:120]}"
    tree = out.splitlines()[0].strip()
    own = patch_id(repo, tip, head)
    if not own:
        return f"not-prepared | {branch} has no change of its own since #{n}"
    if patch_id(repo, ref, tree) != own:
        _, moved = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "-z", tip, ref)
        _, mine = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "-z", tip, head)
        both = sorted({f for f in moved.split("\0") if f} & {f for f in mine.split("\0") if f})[:3]
        return (f"not-prepared | {ref} also changed {', '.join(both) or 'a file it touches'} — the replayed "
                f"patch differs from its own; a human merges")
    stamp = stamp_of(repo, head, ref)
    _, ref_sha = git(repo, "rev-parse", ref)
    msg = (f"Merge {ref} into {branch}\n\n{base} (#{n}) was squash-merged; this replays {branch}'s own "
           f"change on {ref}.")
    code, sha, err = git_io(repo, "commit-tree", tree, "-p", head, "-p", ref_sha.strip(), "-m", msg,
                            env={"GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
    if code != 0:
        return f"not-prepared | git commit-tree failed: {err.strip()[:120]}"
    retarget = ""
    if t["pr"] and t["pr"].get("base") not in (None, default):
        retarget = f"; retarget #{t['pr']['number']} to {default}"
    return (f"prepared | {sha.strip()} | a fast-forward of {branch}: #{n} was squash-merged, its own change "
            f"replayed on {ref}, same patch{retarget}")


CONFLICT_RE = re.compile(r"^<{7}[^\n]*\n(.*?)^\|{7}[^\n]*\n(.*?)^={7}\n(.*?)^>{7}[^\n]*$", re.M | re.S)


def stamp_of(repo, head, ref):
    _, when = git(repo, "log", "-1", "--format=%ct", head)
    _, when_ref = git(repo, "log", "-1", "--format=%ct", ref)
    return f"{max(int(when.strip() or 0), int(when_ref.strip() or 0))} +0000"


def blob_of(repo, rev, path):
    """The blob id of <rev>:<path>, or None when the path is absent there."""
    code, out, _ = git_io(repo, "rev-parse", "--verify", "--quiet", f"{rev}:{path}")
    return out.strip() if code == 0 else None


def union_blob(repo, base, ours, theirs):
    """`(blob id, None)` when every conflict only adds lines on both sides (its base part is empty), both
    sides kept — `ours` first — and written as one blob object; else `(None, reason)`."""
    code, out, _ = git_io(repo, "merge-file", "-p", "--diff3", "--object-id", ours, base, theirs)
    if code < 0 or code > 127:
        return None, "git merge-file --object-id failed (git 2.44+ needed, or a binary file)"
    hunks = CONFLICT_RE.findall(out)
    if code > 0 and (not hunks or any(h[1].strip() for h in hunks)):
        return None, "a conflict edits a line both sides changed, not only added rows"
    code, out, _ = git_io(repo, "merge-file", "--union", "--object-id", ours, base, theirs)
    if code != 0 or not out.strip():
        return None, "git merge-file --union --object-id failed"
    return out.strip(), None


def with_blob(repo, tree, parts, oid):
    """A tree object equal to <tree> with the blob at <parts> replaced by <oid> (mode kept), or None."""
    code, out, _ = git_io(repo, "ls-tree", "-z", tree)
    if code != 0:
        return None
    entries, hit = [], False
    for entry in out.split("\0"):
        if not entry:
            continue
        meta, _, name = entry.partition("\t")
        mode, kind, sha = meta.split()
        if name == parts[0]:
            hit = True
            if len(parts) == 1 and kind == "blob":
                sha = oid
            elif len(parts) > 1 and kind == "tree":
                sha = with_blob(repo, sha, parts[1:], oid)
                if sha is None:
                    return None
            else:
                return None
        entries.append(f"{mode} {kind} {sha}\t{name}")
    if not hit:
        return None
    code, out, _ = git_io(repo, "mktree", "-z", inp="".join(e + "\0" for e in entries))
    return out.strip() if code == 0 else None


def bookkeeping_one(S, repo, default, ref, t):
    """The `BOOKKEEPING:` verdict for one open PR on the default branch whose merge with <ref> conflicts,
    or None when it merges clean (`recheck` handles that)."""
    branch = t["branch"]
    _, head = git(repo, "rev-parse", "--verify", "--quiet", branch)
    head = head.strip()
    code, out, err = git_io(repo, "merge-tree", "--write-tree", "--name-only", ref, head)
    if code == 0:
        return None
    if code != 1:
        return f"not-prepared | git merge-tree failed (git 2.38+ needed): {err.strip()[:120]}"
    tree, _, rest = out.partition("\n")
    tree = tree.strip()
    files = [f for f in rest.split("\n\n", 1)[0].splitlines() if f]
    other = [f for f in files if not ms.matches(f, S["orch"]["mergeable_globs"])]
    if other or not files:
        return (f"not-prepared | it conflicts with {ref} in {', '.join(other[:3]) or 'a file'}, not only in "
                "mergeable_globs files")
    code, remote = git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}")
    if code == 0 and remote.strip() != head:
        return f"not-prepared | {branch} differs from origin/{branch} — the pushed branch is not the local one"
    code, bases = git(repo, "merge-base", "--all", ref, head)
    bases = bases.split()
    if code != 0 or len(bases) != 1:
        return f"not-prepared | {branch} and {ref} have no single merge base"
    for f in files:
        ids = [blob_of(repo, rev, f) for rev in (bases[0], ref, head)]
        if None in ids:
            return f"not-prepared | {f} is absent on one side or at the merge base"
        oid, why = union_blob(repo, *ids)
        if oid is None:
            return f"not-prepared | {f}: {why}"
        tree = with_blob(repo, tree, f.split("/"), oid)
        if tree is None:
            return f"not-prepared | could not rebuild the tree around {f}"
    stamp = stamp_of(repo, head, ref)
    _, ref_sha = git(repo, "rev-parse", ref)
    msg = (f"Merge {ref} into {branch}\n\nBoth sides added lines to {', '.join(files)} "
           f"(orchestrate.mergeable_globs); both are kept, {ref}'s first.")
    code, sha, err = git_io(repo, "commit-tree", tree, "-p", head, "-p", ref_sha.strip(), "-m", msg,
                            env={"GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp})
    if code != 0:
        return f"not-prepared | git commit-tree failed: {err.strip()[:120]}"
    return (f"prepared | {sha.strip()} | a fast-forward of {branch}: {ref} merged, both sides' added lines kept "
            f"in {', '.join(files[:3])}")


def restack(S, repo, default):
    """For each open PR built on another ticket's branch: when that base was squash- or rebase-merged,
    prepare (never push) one merge commit — parents: the branch head and <ref>; tree: the branch's own
    change replayed on <ref> — and print it only when its patch equals the branch's own patch."""
    st = derive(S)
    ref = main_ref(repo, default)
    for k in S["order"]:
        t = S["tickets"][k]
        if st[k] not in ("PR_OPEN", "PARKED") or not t["pr"] or t["pr"]["state"] != "OPEN" or not t["branch"]:
            continue
        if not t["contract_base"] or t["contract_base"] in (default, f"origin/{default}", "default"):
            if t["pr"].get("base") in (None, default):
                line = bookkeeping_one(S, repo, default, ref, t)
                if line:
                    print(f"BOOKKEEPING: {k} | {line}")
            continue
        print(f"RESTACK: {k} | {restack_one(S, repo, default, ref, k, t)}")
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 1
    try:
        _, o = ms.parse(["restack", *argv])
    except (SystemExit, IndexError, ValueError) as exc:
        print(f"mango_restack: usage error — {exc}", file=sys.stderr)
        return 1
    if not o["tickets"] or not o["prs"]:
        print("mango_restack: --tickets and --prs are required", file=sys.stderr)
        return 1
    try:
        with open(o["prs"], encoding="utf-8") as fh:
            prs = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"mango_restack: NOT CHECKABLE — cannot read --prs ({exc})")
        return 3
    try:
        S = ms.observe(o["repo"], o["tickets"], prs, o["running"], o)
        ms.fleet_graph(S)
        return restack(S, os.path.abspath(o["repo"]), o["default"])
    except Refused as exc:
        print(f"mango_restack: REFUSED — {exc}")
        return 2
    except NotCheckable as exc:
        print(f"mango_restack: NOT CHECKABLE — {exc}")
        return 3


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
