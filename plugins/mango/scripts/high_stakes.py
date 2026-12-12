#!/usr/bin/env python3
"""HIGH-STAKES — which changed paths match the project's `high_stakes_paths` globs.

Stdlib only, no network, READ-ONLY. Lists the paths a diff changes (`git diff --name-only
<base>...<head>`, plus uncommitted and untracked paths when <head> is HEAD) and matches each against
`high_stakes_paths` in the project's `.harness.json`. A glob is read as `fnmatch` reads it, so `*`
also crosses `/` — the same reading `doctor` uses for a glob that matches no file.

This is the one deterministic decision behind a `--no-reviewer` waiver: `review` waives the reviewer
only when this script prints `HIGH-STAKES: 0`, or when `--accept-high-stakes` was passed.

Usage
  high_stakes.py --base <ref> [--head <ref>] [--repo DIR] [--config FILE]

  --head    default HEAD. --config default <repo>/.harness.json.

Output: `HIGH-STAKES: <n> changed path(s) match high_stakes_paths`, then one `  - <path> (<glob>)` per
match; or `HIGH-STAKES: could-not-run — <reason>`, which is never 0.

Exit codes (the `check_lines.py` convention): 0 no changed path matches · 2 at least one matches ·
3 could-not-run (git or the config unreadable) · 1 usage.
"""

import fnmatch
import json
import os
import subprocess
import sys

EXIT_NONE, EXIT_MATCH, EXIT_COULD_NOT_RUN, EXIT_USAGE = 0, 2, 3, 1   # the check_lines.py convention


class CouldNotRun(Exception):
    pass


def load_globs(config_path):
    """The `high_stakes_paths` list. Absent or empty → []. Unreadable or malformed → CouldNotRun."""
    try:
        with open(config_path, encoding="utf-8") as fh:
            config = json.load(fh)
    except (OSError, ValueError) as exc:
        raise CouldNotRun(f"cannot read {os.path.basename(config_path)}: {exc.__class__.__name__}")
    globs = config.get("high_stakes_paths", [])
    if not isinstance(globs, list) or not all(isinstance(g, str) for g in globs):
        raise CouldNotRun("high_stakes_paths is not a list of strings")
    return [g for g in globs if g.strip()]


def _git(repo, *args):
    proc = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise CouldNotRun(f"git {args[0]} failed (exit {proc.returncode})")
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def changed_paths(repo, base, head="HEAD"):
    """Every path the change touches. At HEAD this includes the uncommitted and untracked ones."""
    paths = set(_git(repo, "diff", "--name-only", f"{base}...{head}"))
    if head == "HEAD":
        paths.update(_git(repo, "diff", "--name-only", "HEAD"))
        paths.update(_git(repo, "ls-files", "--others", "--exclude-standard"))
    return sorted(paths)


def match(paths, globs):
    """[(path, first glob it matches)], in path order."""
    out = []
    for path in paths:
        for glob in globs:
            if fnmatch.fnmatchcase(path, glob):
                out.append((path, glob))
                break
    return out


def run(repo, base, head="HEAD", config=None):
    """(exit code, report lines). Never raises: a failure is could-not-run."""
    repo = repo or "."
    try:
        globs = load_globs(config or os.path.join(repo, ".harness.json"))
        found = match(changed_paths(repo, base, head), globs) if globs else []
    except CouldNotRun as exc:
        return EXIT_COULD_NOT_RUN, [f"HIGH-STAKES: could-not-run — {exc}"]
    except OSError as exc:
        return EXIT_COULD_NOT_RUN, [f"HIGH-STAKES: could-not-run — {exc.__class__.__name__}"]
    lines = [f"HIGH-STAKES: {len(found)} changed path(s) match high_stakes_paths"]
    if not globs:
        lines[0] += " (the key is empty: only the built-in signals apply)"
    lines += [f"  - {path} ({glob})" for path, glob in found]
    return (EXIT_MATCH if found else EXIT_NONE), lines


def main(argv):
    args = argv[1:]

    def opt(name, default=None):
        if name not in args:
            return default
        i = args.index(name)
        return args[i + 1] if i + 1 < len(args) else None

    base = opt("--base")
    if not base:
        print(__doc__)
        return EXIT_USAGE
    code, lines = run(opt("--repo", "."), base, opt("--head", "HEAD") or "HEAD", opt("--config"))
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
