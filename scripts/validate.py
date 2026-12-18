#!/usr/bin/env python3
"""Deterministic, stdlib-only validator for the mango-plugins marketplace.

No network, no auth, no third-party deps. Parses every JSON file, validates the
marketplace and plugin manifests, and checks that every skill/agent markdown file
carries `name` + `description` frontmatter. Prints a count of checks run and exits
non-zero on any failure (listing each one).
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+([-+][0-9A-Za-z.\-]+)*$")
# Names a third party may not claim for a marketplace.
RESERVED_NAMES = {
    "anthropic",
    "claude",
    "claude-code",
    "claude-code-plugins",
    "claude-plugins-official",
    "anthropic-marketplace",
    "anthropic-plugins",
    "agent-skills",
}

# Skill-contract assertions: each skill body MUST contain its load-bearing tokens
# (case-insensitive regex). This guards that an edit cannot quietly drop the
# counted, gate-blocking artifact a skill is responsible for.
SKILL_CONTRACTS = {
    "refine": [r"scan", r"want-decision", r"how-decision", r"cite", r"ASSUMED", r"skip", r"exposure-checker",
               r"acceptance-bar", r"want-decision by default", r"resolve-by-citation",
               r"uncited how-decision", r"next-gate confirm", r"epic.{0,60}exposure-checker",
               r"PREMISE FALSIFIED", r"PREMISE:", r"to-be-created", r"ambiguous",
               r"RECALL:", r"advisory", r"retired", r"by symbol", r"by area",
               r"numbered", r"host"],
    "breakdown": [r"INVEST", r"ticket boundary", r"counted", r"enumerate",
                  r"Independent", r"Negotiable", r"Valuable", r"Estimable", r"Small", r"Testable",
                  r"re-?split", r"re-?ratif", r"delta", r"re-?approve", r"scaffold committed before child",
                  r"Experimental", r"work_doc_mode", r"separate",
                  r"EPIC LESSON:", r"lessons_path", r"durable lesson", r"close-?out",
                  r"CLAIMS:", r"atomic claim", r"skill_gap_path"],
    "analysis": [r"SECTIONS:", r"CLARIFICATION:", r"AC validation", r"Gate 1", r"denominator", r"for each", r"TRACK", r"SURFACES", r"falsifiable", r"manual-check", r"baseline", r"uncodified", r"ratif",
                 r"applicable .{0,12}section", r"change[ -]type", r"enumerate",
                 r"multi-clause", r"one row per clause", r"want-decision",
                 r"PREMISE FALSIFIED", r"premise check",
                 r"RECALL:", r"advisory", r"retired"],
    "design": [r"proving test", r"Gate 2", r"risk layer", r"Assumptions", r"coverage-gap", r"layer-match", r"block", r"DESIGN\.md", r"data-core", r"responsive", r"blast[ -]radius",
               r"real producers", r"(all|every) .{0,8}test root", r"typecheck", r"builder call site",
               r"side-effect surface", r"none identified"],
    "execute": [r"verification sweep", r"reformat", r"stuck", r"design[ -]invalidat", r"token-first", r"pointer", r"render", r"proof[ -]manifest", r"ui-proof-scaffold", r"(per|each) clause", r"format[ -]scope", r"approved design", r"both axes", r"baseline", r"unchanged except", r"complete on disk",
                r"commit(ted)? .{0,24}before .{0,20}review", r"ref-based", r"empty",
                r"empirical output", r"verbatim", r"golden", r"docstring", r"interface contract"],
    "spec-review": [r"spec-reviewer", r"in parallel", r"LENS RESULT", r"once more", r"not run",
                    r"Nothing else", r"never the\s+brief", r"ESCALATE first", r"one question per turn",
                    r"## Review record", r"--phase spec-review", r"exit status", r"never\s+read it as clean",
                    r"closes no gate", r"not a mango review verdict", r"max_rounds", r"not required",
                    r"own lines: SPEC REVIEW — clean"],
    "spec": [r"templates/spec\.md", r"one section at a time", r"one question", r"no ranking and no default",
             r"ask again", r"Zero|nothing left for the implementer", r"contradictions first",
             r"Never edit the spec to match the brief", r"--phase spec\b", r"exit status",
             r"never read it as\s+ready", r"Spec: <path>", r"never call a lifecycle skill", r"not required"],
    "brainstorm": [r"one per turn", r"no ready-made options", r"Readiness gate", r"Dispatch nothing until",
                   r"zoom-out", r"critic", r"ergonomics", r"in parallel", r"LENS RESULT", r"not run",
                   r"templates/brief\.md", r"--phase brief", r"exit status", r"/mango:spec", r"path:line",
                   r"not required"],
    "challenge": [r"agents/challenger\.md", r"never dispatch a second\s+challenger", r"not required",
                  r"\*\.work\.md", r"MANGO WORKING DOC", r"PR body", r"gh pr view", r"nothing else",
                  r"git-isolation\.md", r"ref-based", r"in full", r"never compress",
                  r"CHALLENGER ONLY — advisory", r"not a mango review verdict", r"Run /mango:init",
                  r"writes nothing", r"never satisfies a `review` criterion",
                  r"no ticket read is configured", r"never read the ticket\s+through `config\.tracker\.cli`"],
    "review": [r"reviewer", r"challenger", r"not clean", r"coverage-gap", r"item-by-item", r"per-item", r"layer-match", r"Reviewed at", r"a11y", r"DESIGN\.md", r"touch-target", r"proof[ -]manifest", r"surfaces proven", r"conditional", r"verify-only", r"baseline", r"reuse", r"only the proof affected", r"main[ -]loop", r"re-?dispatch", r"changed scope", r"bookkeeping", r"exempt", r"carve-?out",
               r"ref-based", r"worktree", r"checkout",
               r"env-?parity|environment-equivalence", r"env-?fault|environment fault", r"untracked",
               r"near-total", r"git diff HEAD", r"porcelain"],
    "finalise": [r"dry-run", r"per[- ]action", r"durable lesson", r"checklist", r"stale", r"beyond the reviewed set", r"exempt", r"dispatch[ -]only", r"not measured", r"rtk gain", r"dispatch[ -]count", r"ledger complet", r"content", r"token value", r"unmeasured", r"push", r"shared ref", r"unchanged except", r"complete on disk",
                 r"CLAIMS:", r"RECURRENCE:", r"FALSIFY:", r"PROMOTION:", r"atomic claim",
                 r"supersed", r"retired", r"falsif", r"skill_gap_path", r"agent_brief_path",
                 r"mango files written: 0",
                 r"host does not surface usage", r"empirical output", r"verbatim"],
    "solve": [r"Session status", r"self-approve", r"TIER", r"design[ -]invalidat", r"outgrew", r"per dispatch", r"unmeasured \(blocking retrieval\)", r"delta", r"unchanged except", r"complete on disk",
              r"work_doc_mode", r"committed-?stub", r"separate",
              r"learning loop", r"falsification", r"skill_gap_path", r"no lesson edits a mango skill",
              r"host does not surface usage"],
    "quick": [r"proving test", r"combined gate", r"stuck"],
    "autorun": [r"RUN CONTRACT", r"RECONCILE", r"DISCLOSURE", r"force-broken", r"force-holding",
                r"UNBOUND", r"auto-merge", r"j > 0", r"stopping is not dying", r"abort list",
                r"--no-challenger", r"tree comparison", r"first-parent", r"merge-base",
                r"proxy", r"unknown", r"ladder", r"review seat", r"envelope",
                r"gate does not close", r"unmeasured", r"plugin-version", r"handover",
                r"never invent", r"forced-case positive control", r"FORCE-UNPROVEN",
                r"--until g2", r"--resume", r"--base <branch>", r"--defer", r"Every stop writes one `PARK:` line"],
    "orchestrate": [r"mango_sched\.py", r"ticket-runner", r"exit status", r"No merge, ever",
                    r"never assumed", r"Silence never approves", r"Never resolve a code conflict",
                    r"Nothing is pushed", r"typed\s+question UI if it has one", r"numbered questions in chat",
                    r"at\s+most four", r"Git Bash on Windows", r"py -3", r"handover", r"worktree",
                    r"--plan-only", r"collect", r"recheck", r"status --porcelain", r"in the background",
                    r"One ticket's answer never closes another's", r"No gate is added or removed",
                    r"FLEET ROW: tickets=", r"counts only, never a key, path or name"],
    "doctor": [r"running[ -]version", r"base path", r"\$\{CLAUDE_PLUGIN_ROOT\}",
               r"mango:standing-context", r"CLAUDE\.md",
               r"skill_gap_path", r"inside the project repo",
               r"config\.context_file", r"AGENTS\.md", r"always-on"],
    "init": [r"\.harness\.json", r"UNVERIFIED", r"rulebook", r"never overwrite",
             r"CLAUDE\.md", r"mango:standing-context", r"pointer", r"secret",
             r"config\.context_file", r"AGENTS\.md", r"always-on"],
    "version-check": [r"update_check_url", r"never updates", r"/plugin", r"plugin\.json"],
    "codify": [r"count", r"PROVISIONAL", r"ratif", r"author", r"recommend", r"uncodified",
               r"DRIFT:", r"counting line", r"drift",
               r"promoted claim|promoted CLAIM", r"falsification", r"agent_brief_path",
               r"expiry", r"never .{0,20}CLAUDE\.md|never into `CLAUDE\.md`"],
    "budget": [r"[Dd]etect", r"[Ii]nform", r"recorded", r"never.{0,15}install", r"depend",
               r"RTK", r"[Cc]aveman", r"safety axis", r"degrade clean", r"PROVISIONAL",
               r"non-critic-only", r"descriptive", r"wire", r"you must run this",
               r"dispatch-scoped", r"rtk gain"],
}

# Critic agents whose output must never be terse-compressed. Each brief MUST carry the
# Caveman-critic guardrail so a token optimizer cannot strip the evidence a gate relies on.
CRITIC_AGENTS = ["reviewer", "reviewer-max", "challenger", "spec-reviewer"]

# Internal jargon banned from SHIPPED OPERATIONAL TEXT (the behavioural instruction surface a stranger
# reads). Each entry is (regex, reason, flags). v1.7.5 Fix 1b: the v1.7.4 grep carried only the first two
# patterns, so the pre-relabel framing `v1 — "enough to run and learn"` passed straight through it in
# shipped files while the validator reported OK — a false-green at the verify layer itself.
# The maturity vocabulary (Stable / Experimental) is the replacement; see PRINCIPLES.md (Maturity).
# `n=[12]` stays CASE-SENSITIVE on purpose: upper-case `N=1` / `N>1` is the requirements-matrix
# denominator in `analysis/SKILL.md` — a different meaning, not jargon.
BANNED_JARGON = [
    (r"v1-learning", "the internal jargon 'v1-learning' (use Stable/Experimental)", re.IGNORECASE),
    (r"\bn=[12]\b", "internal evidence jargon 'n=1'/'n=2'", 0),
    (r"enough to run and learn", "the pre-relabel framing 'enough to run and learn' (say 'only enough to split', and label maturity Stable/Experimental)", re.IGNORECASE),
    (r"\bv1\s*[—–]", "the pre-relabel maturity label 'v1 — …' (use Stable/Experimental)", re.IGNORECASE),
]

# Rationale markers banned from `skills/*/SKILL.md` (v1.7.6). Skill text is runtime-loaded and IS
# behaviour (prose-IS-behaviour), so every token is paid on every ticket run: a SKILL.md carries
# DIRECTIVES ONLY. The "why" — rationale, an "observed failure" war-story, a historical justification —
# lives in CHANGELOG.md or the non-runtime RATIONALE.md. Scanned CASE-INSENSITIVELY over skills only:
# PRINCIPLES.md is the contract doc, agents/*.md are critic briefs, and CHANGELOG.md is the history.
RATIONALE_MARKERS = [
    (r"observed failure", "an 'Observed failure: …' war-story"),
    (r"field-?observed", "a 'Field-observed: …' war-story"),
    (r"exists because", "a 'this exists because …' justification"),
    (r"the reason (we|this|it|they|for)\b", "a 'the reason …' justification"),
    (r"\bhistorically\b", "a historical justification"),
    (r"war-?stor", "a war-story"),
    (r"retro-#\d", "a past-incident reference ('retro-#N')"),
    # v1.17.5 — a rationale HEADING ('## Why this is a skill, not an agent') slipped past every phrase
    # marker above; a section titled Why/Rationale/History/Background is the why by its own name.
    (r"(?im)^#{1,6}[ \t]+(why|rationale|history|background)\b",
     "a rationale heading ('## Why …' / Rationale / History / Background)"),
]

failures = []
checks = 0


def check(condition, message):
    """Record one check; remember the message if it fails."""
    global checks
    checks += 1
    if not condition:
        failures.append(message)
    return bool(condition)


def load_json(path):
    """Parse JSON, counting it as a check. Returns the object or None."""
    global checks
    checks += 1
    try:
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        failures.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
        return None


def parse_frontmatter(path):
    """Return the YAML-ish frontmatter block as a dict of top-level scalar keys.

    Intentionally minimal (no YAML dep): reads the leading `---` fenced block and
    pulls `key: value` pairs. Enough to assert presence of name/description.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        failures.append(f"{path.relative_to(ROOT)}: cannot read ({exc})")
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    fields = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" in line and not line.startswith(" "):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields


def principles_paths():
    """The PRINCIPLES contract surface: the always-loaded core PLUS every on-demand companion.

    v1.10.0 relocated whole sections out of `PRINCIPLES.md` into `principles/*.md`, read on demand at
    their point of use. The contract did not move — only the file it lives in — so every check that
    asserted a token in `PRINCIPLES.md` now asserts it across this WHOLE surface. Passing the list
    (rather than one path) keeps the failure message naming a real file, and keeps `principles/` from
    becoming a place a required token can quietly go missing from.
    """
    plugin = ROOT / "plugins" / "mango"
    return [plugin / "PRINCIPLES.md"] + sorted((plugin / "principles").glob("*.md"))


def principles_text():
    """The concatenated PRINCIPLES contract surface (core + companions) as one string."""
    out = []
    for path in principles_paths():
        try:
            out.append(path.read_text(encoding="utf-8"))
        except OSError:
            pass
    return "\n".join(out)


def skill_text(name):
    """A skill's whole directive surface: SKILL.md PLUS any on-demand companion beside it.

    v1.10.0 moved each skill's frontend-only block to `skills/<name>/frontend.md`, read on demand when
    `config.track` includes frontend. A required token may live in either file — but it must live in one
    of them, so no contract token is lost to the relocation.
    """
    d = ROOT / "plugins" / "mango" / "skills" / name
    out = []
    for path in sorted(d.glob("*.md")):
        try:
            out.append(path.read_text(encoding="utf-8"))
        except OSError:
            pass
    return "\n".join(out)


def validate_all_json_parse():
    """Every .json file in the repo must parse (skip dependency/vcs dirs)."""
    skip = {"node_modules", ".git", "__pycache__"}
    for path in sorted(ROOT.rglob("*.json")):
        if any(part in skip for part in path.relative_to(ROOT).parts):
            continue
        load_json(path)


def validate_marketplace():
    path = ROOT / ".claude-plugin" / "marketplace.json"
    if not check(path.exists(), "missing .claude-plugin/marketplace.json"):
        return
    data = load_json(path)
    if data is None:
        return
    check("name" in data, "marketplace.json: missing 'name'")
    check("owner" in data, "marketplace.json: missing 'owner'")
    check("plugins" in data, "marketplace.json: missing 'plugins'")

    name = data.get("name", "")
    check(bool(KEBAB.match(name)), f"marketplace.json: name '{name}' is not kebab-case")
    check(
        name.lower() not in RESERVED_NAMES,
        f"marketplace.json: name '{name}' is a reserved Anthropic name",
    )

    plugins = data.get("plugins", [])
    check(isinstance(plugins, list) and len(plugins) > 0, "marketplace.json: 'plugins' must be a non-empty array")
    for i, entry in enumerate(plugins if isinstance(plugins, list) else []):
        check("name" in entry, f"marketplace.json: plugins[{i}] missing 'name'")
        if not check("source" in entry, f"marketplace.json: plugins[{i}] missing 'source'"):
            continue
        source = entry["source"]
        # Only relative paths are resolved against the repo; remote sources are skipped.
        if isinstance(source, str) and (source.startswith("./") or source.startswith("../")):
            check(
                (ROOT / source).resolve().exists(),
                f"marketplace.json: plugins[{i}] source path '{source}' does not exist",
            )


def validate_plugin_manifests():
    for manifest in sorted(ROOT.glob("plugins/*/.claude-plugin/plugin.json")):
        data = load_json(manifest)
        if data is None:
            continue
        rel = manifest.relative_to(ROOT)
        name = data.get("name", "")
        check(bool(KEBAB.match(name)), f"{rel}: name '{name}' is not kebab-case")
        version = data.get("version", "")
        check(bool(SEMVER.match(version)), f"{rel}: version '{version}' is not semver")


def validate_frontmatter_files():
    for plugin_dir in sorted(ROOT.glob("plugins/*")):
        if not plugin_dir.is_dir():
            continue
        targets = sorted(plugin_dir.glob("skills/*/SKILL.md")) + sorted(plugin_dir.glob("agents/*.md"))
        for path in targets:
            rel = path.relative_to(ROOT)
            fields = parse_frontmatter(path)
            check(bool(fields.get("name")), f"{rel}: missing 'name' frontmatter")
            check(bool(fields.get("description")), f"{rel}: missing 'description' frontmatter")


def validate_skill_contracts():
    """Each skill named in SKILL_CONTRACTS must contain its required tokens."""
    for skill, patterns in SKILL_CONTRACTS.items():
        path = ROOT / "plugins" / "mango" / "skills" / skill / "SKILL.md"
        if not check(path.exists(), f"skill-contract: skills/{skill}/SKILL.md is missing"):
            continue
        body = skill_text(skill)          # SKILL.md + its on-demand companions (v1.10.0)
        if not check(bool(body), f"skill-contract: cannot read skills/{skill}/"):
            continue
        for pattern in patterns:
            check(
                re.search(pattern, body, re.IGNORECASE) is not None,
                f"skill-contract: skills/{skill}/ missing required token /{pattern}/ "
                "(searched SKILL.md and every companion beside it)",
            )


def validate_token_optimizer():
    """The token_optimizer block ships descriptive + human-gated with two HARD-PINNED invariants:
    RTK default-expect (degrade clean), headroom.output_shaper OFF (never shapes critic output),
    caveman scoped non-critic-only. Guards that an edit cannot silently flip a safety invariant."""
    example = ROOT / "plugins" / "mango" / "config" / "harness.example.json"
    data = load_json(example)
    if not isinstance(data, dict):
        return
    to = data.get("token_optimizer")
    if not check(isinstance(to, dict), "token_optimizer: missing or not an object in harness.example.json"):
        return
    check(to.get("rtk") == "expect", "token_optimizer: rtk default must be 'expect' (degrade-clean)")
    headroom = to.get("headroom", {})
    check(isinstance(headroom, dict) and headroom.get("output_shaper") is False,
          "token_optimizer: headroom.output_shaper must be false (never shapes critic output)")
    caveman = to.get("caveman", {})
    check(isinstance(caveman, dict) and caveman.get("scope") == "non-critic-only",
          "token_optimizer: caveman.scope must be 'non-critic-only' (Caveman never touches critic output)")


def validate_critic_guardrail():
    """Every critic agent brief MUST carry the Caveman-critic guardrail: critic output keeps full
    evidence detail and is never terse-compressed. The build fails if the prohibition is dropped."""
    for agent in CRITIC_AGENTS:
        path = ROOT / "plugins" / "mango" / "agents" / f"{agent}.md"
        if not check(path.exists(), f"critic-guardrail: agents/{agent}.md is missing"):
            continue
        try:
            body = path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"critic-guardrail: cannot read agents/{agent}.md ({exc})")
            continue
        check(re.search(r"Caveman", body) is not None,
              f"critic-guardrail: agents/{agent}.md missing the Caveman-critic prohibition")
        check(re.search(r"full evidence", body, re.IGNORECASE) is not None,
              f"critic-guardrail: agents/{agent}.md must state critic output retains full evidence detail")


def validate_ledger_label():
    """The Cost-ledger column must be labelled to match what is measured: a single per-dispatch figure
    with NO in/out split. Guards Fix v1.4-4 — the false-precision `(out)` / `(in / out)` label may not
    reappear over an unsplit metric, and the plain `Tokens` column header must be present."""
    ticket = ROOT / "plugins" / "mango" / "templates" / "ticket.md"
    if not check(ticket.exists(), "ledger-label: templates/ticket.md is missing"):
        return
    try:
        body = ticket.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"ledger-label: cannot read templates/ticket.md ({exc})")
        return
    check(re.search(r"Tokens\s*\(out\)", body) is None,
          "ledger-label: templates/ticket.md ledger must not label the column 'Tokens (out)' (false precision over an unsplit metric)")
    check(re.search(r"Tokens\s*\(in\s*/\s*out\)", body) is None,
          "ledger-label: templates/ticket.md ledger must not label the column 'Tokens (in / out)' (harness exposes no in/out split)")
    check(re.search(r"\|\s*Tokens\s*\|", body) is not None,
          "ledger-label: templates/ticket.md ledger must carry a plain '| Tokens |' column header")


def validate_eval_convention():
    """The multi-run eval-variance convention (v1.5 Fix 4) must be documented where assertion authors
    will see it: tests/eval/README.md records that every new assertion matches the decision (not one
    phrasing), tolerates markdown emphasis, passes 3x fresh before it counts green, and is widened over
    wording/emphasis but never over outcome. Guards that this standing practice cannot silently vanish."""
    readme = ROOT / "tests" / "eval" / "README.md"
    if not check(readme.exists(), "eval-convention: tests/eval/README.md is missing"):
        return
    try:
        body = readme.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"eval-convention: cannot read tests/eval/README.md ({exc})")
        return
    check(re.search(r"decision", body, re.IGNORECASE) is not None,
          "eval-convention: README must state assertions match the decision, not one phrasing")
    check(re.search(r"emphasis", body, re.IGNORECASE) is not None,
          "eval-convention: README must state assertions are emphasis-agnostic")
    check(re.search(r"3.{0,3}fresh|three .{0,12}fresh", body, re.IGNORECASE) is not None,
          "eval-convention: README must state a new assertion passes 3x fresh before it counts green")
    check(re.search(r"never .{0,20}outcome|not .{0,12}over outcome|over outcome", body, re.IGNORECASE) is not None,
          "eval-convention: README must state widening is over wording/emphasis, never over outcome")


def validate_eval_isolation():
    """The behavioural eval must isolate execute-touching fixtures from the live checkout (v1.6.1 Fix 1).
    tests/eval/run.sh must run fixtures in a throwaway clone/worktree AND carry the post-run safety guard
    that asserts the live checkout is untouched. Guards that a future edit cannot silently drop the
    isolation or its guard — the leak that once stranded a commit on a stray branch could never recur."""
    runsh = ROOT / "tests" / "eval" / "run.sh"
    if not check(runsh.exists(), "eval-isolation: tests/eval/run.sh is missing"):
        return
    try:
        body = runsh.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"eval-isolation: cannot read tests/eval/run.sh ({exc})")
        return
    check(re.search(r"throwaway|worktree|git clone", body, re.IGNORECASE) is not None,
          "eval-isolation: run.sh must run fixtures in a throwaway clone/worktree, never the live checkout")
    check(re.search(r"live checkout", body, re.IGNORECASE) is not None,
          "eval-isolation: run.sh must document that the live checkout is never touched")
    check(re.search(r"assert_checkout_clean", body) is not None,
          "eval-isolation: run.sh must define the post-run guard assert_checkout_clean (the safety check)")
    check(re.search(r"non-vacuous|injected leak|VACUOUS", body, re.IGNORECASE) is not None,
          "eval-isolation: run.sh must self-test the guard against an injected leak (non-vacuous)")


def validate_changelog_shipped():
    """The CHANGELOG must ship INSIDE the plugin dir (the retro convention's neutral source) and carry an
    entry matching plugin.json's version. Guards Fix D (v1.7.3) — the retro convention may not point at a
    file that does not ship under the plugin dir, and a version bump may not forget its CHANGELOG entry."""
    plugin = ROOT / "plugins" / "mango"
    changelog = plugin / "CHANGELOG.md"
    if not check(changelog.exists(), "changelog: plugins/mango/CHANGELOG.md must ship inside the plugin dir"):
        return
    data = load_json(plugin / ".claude-plugin" / "plugin.json")
    version = data.get("version", "") if isinstance(data, dict) else ""
    try:
        body = changelog.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"changelog: cannot read plugins/mango/CHANGELOG.md ({exc})")
        return
    check(
        version != "" and re.search(r"^\#\#\s*\[" + re.escape(version) + r"\]", body, re.MULTILINE) is not None,
        f"changelog: plugins/mango/CHANGELOG.md has no '## [{version}]' entry matching plugin.json version",
    )


def validate_eval_cache():
    """The eval transcript-cache (Fix E, v1.7.3) must stay wired in run.sh: a per-fixture skills-hash key,
    a cache-hit reuse path, a --no-cache full-fresh milestone flag, and the fail-safe-to-run default.
    Guards that the cost-saving cache cannot silently drop coverage or lose its milestone escape hatch."""
    runsh = ROOT / "tests" / "eval" / "run.sh"
    if not check(runsh.exists(), "eval-cache: tests/eval/run.sh is missing"):
        return
    try:
        body = runsh.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"eval-cache: cannot read tests/eval/run.sh ({exc})")
        return
    check(re.search(r"skills-hash", body, re.IGNORECASE) is not None,
          "eval-cache: run.sh must key the cache on a skills-hash")
    check(re.search(r"cache-hit", body, re.IGNORECASE) is not None,
          "eval-cache: run.sh must reuse a cached green transcript on a cache-hit")
    check(re.search(r"--no-cache", body) is not None,
          "eval-cache: run.sh must support --no-cache (a full fresh milestone run)")
    check(re.search(r"fail-safe to run", body, re.IGNORECASE) is not None,
          "eval-cache: run.sh must document the fail-safe-to-run default (uncertainty → run fresh)")


def validate_review_git_isolation():
    """v1.7.4 Fix 1 — a review subagent inspecting a branch must use read-only, ref-based git OR an
    isolated worktree, and MUST NOT run stateful git (checkout/switch/stash) in the shared working tree
    (the live checkout). Guards review/SKILL.md, the reviewer/challenger briefs, and the PRINCIPLES
    invariant — the same class as the v1.6.1 eval-isolation fix, now on the review surface. A future edit
    cannot silently drop the isolation."""
    plugin = ROOT / "plugins" / "mango"
    targets = [
        plugin / "skills" / "review" / "SKILL.md",
        plugin / "agents" / "reviewer.md",
        plugin / "agents" / "reviewer-max.md",
        plugin / "agents" / "challenger.md",
        # v1.10.0: the invariant moved to principles/git-isolation.md. Assert it over the WHOLE
        # PRINCIPLES surface (core + companions) so relocation cannot drop the check.
        None,
    ]
    for path in targets:
        if path is None:
            rel, body = "plugins/mango/PRINCIPLES.md + principles/*.md", principles_text()
            if not check(bool(body), f"review-git-isolation: {rel} is missing"):
                continue
        else:
            rel = path.relative_to(ROOT)
            if not check(path.exists(), f"review-git-isolation: {rel} is missing"):
                continue
            try:
                body = path.read_text(encoding="utf-8")
            except OSError as exc:
                check(False, f"review-git-isolation: cannot read {rel} ({exc})")
                continue
        check(re.search(r"ref-based", body, re.IGNORECASE) is not None,
              f"review-git-isolation: {rel} must require ref-based branch inspection (git diff/show/log <base>..<branch>)")
        check(re.search(r"worktree", body, re.IGNORECASE) is not None,
              f"review-git-isolation: {rel} must allow an isolated git worktree for running the suite against a branch")
        check(re.search(r"checkout|switch|stash", body, re.IGNORECASE) is not None,
              f"review-git-isolation: {rel} must name the forbidden stateful git ops (checkout/switch/stash)")
        check(re.search(r"MUST NOT|must not|never|not run", body) is not None,
              f"review-git-isolation: {rel} must forbid stateful git in the shared working tree")
        check(re.search(r"shared (working tree|cwd|git state)|live checkout", body, re.IGNORECASE) is not None,
              f"review-git-isolation: {rel} must scope the prohibition to the shared working tree / live checkout")


def validate_worktree_env_parity():
    """v1.7.5 Fix 2 — a review subagent that creates an isolated worktree in order to RUN a suite must
    carry the project's required UNTRACKED environment into it (or run read-only in place when the tree
    is already at the reviewed SHA), and must treat a NEAR-TOTAL worktree failure as an ENV-FAULT rather
    than a review finding. A fresh worktree holds only tracked files, so a missing `.env` fails every
    test for an environmental reason that reads exactly like a catastrophic regression. Guarded across
    review/SKILL.md, the reviewer/challenger briefs, and the PRINCIPLES invariant. This only ADDS a
    guard — it reclassifies an environment artifact and never suppresses a real finding, which is why
    each file must ALSO keep the partial/targeted-failure-is-still-real carve-out."""
    plugin = ROOT / "plugins" / "mango"
    targets = [
        plugin / "skills" / "review" / "SKILL.md",
        plugin / "agents" / "reviewer.md",
        plugin / "agents" / "reviewer-max.md",
        plugin / "agents" / "challenger.md",
        # v1.10.0: the invariant moved to principles/git-isolation.md. Assert it over the WHOLE
        # PRINCIPLES surface (core + companions) so relocation cannot drop the check.
        None,
    ]
    for path in targets:
        if path is None:
            rel, body = "plugins/mango/PRINCIPLES.md + principles/*.md", principles_text()
            if not check(bool(body), f"worktree-env-parity: {rel} is missing"):
                continue
        else:
            rel = path.relative_to(ROOT)
            if not check(path.exists(), f"worktree-env-parity: {rel} is missing"):
                continue
            try:
                body = path.read_text(encoding="utf-8")
            except OSError as exc:
                check(False, f"worktree-env-parity: cannot read {rel} ({exc})")
                continue
        check(re.search(r"env-?parity|environment-equivalence|environment parity", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must state that a worktree is NOT environment-equivalent")
        check(re.search(r"untracked", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must name the missing UNTRACKED environment as the cause")
        check(re.search(r"\.env", body) is not None,
              f"worktree-env-parity: {rel} must name `.env` / local config as the minimum to carry in")
        check(re.search(r"in place", body, re.IGNORECASE) is not None
              and re.search(r"reviewed\s+SHA", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must offer running read-only in place at the reviewed SHA")
        check(re.search(r"near-?total", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must state the near-total-failure sanity rule")
        check(re.search(r"env-?fault|environment fault", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must classify a near-total worktree failure as an env-fault")
        check(re.search(r"until proven otherwise", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must scope the reclassification with 'until proven otherwise'")
        check(re.search(r"partial", body, re.IGNORECASE) is not None,
              f"worktree-env-parity: {rel} must keep the carve-out that a PARTIAL/targeted failure is still a real finding (the rule may not suppress findings)")


def validate_empty_diff_fallback():
    """v1.7.5 Fix 3b — two guards against a false 'no changes' verdict. (a) `execute` COMMITS the
    change-set BEFORE review is dispatched, so the ref-based `<base>..<branch>` inspection has a real
    committed diff. (b) Both critic briefs (and review/SKILL.md) carry the fallback: an EMPTY range means
    the change may be uncommitted — check `git diff HEAD` + `git status --porcelain -uall` before
    concluding no-change. Field near-miss: an empty A..B diff nearly rubber-stamped a real two-file
    change-set."""
    plugin = ROOT / "plugins" / "mango"
    ex = plugin / "skills" / "execute" / "SKILL.md"
    if check(ex.exists(), "empty-diff: skills/execute/SKILL.md is missing"):
        body = ex.read_text(encoding="utf-8")
        check(re.search(r"commit(ted)?[^.\n]{0,40}before[^.\n]{0,30}review", body, re.IGNORECASE) is not None,
              "empty-diff: execute must commit the change-set BEFORE review is dispatched")
        check(re.search(r"empty", body, re.IGNORECASE) is not None,
              "empty-diff: execute must explain that an uncommitted change-set makes the ref-based range EMPTY")
    for rel_path in ("agents/reviewer.md", "agents/reviewer-max.md", "agents/challenger.md",
                     "skills/review/SKILL.md"):
        path = plugin / rel_path
        rel = path.relative_to(ROOT)
        if not check(path.exists(), f"empty-diff: {rel} is missing"):
            continue
        body = path.read_text(encoding="utf-8")
        check(re.search(r"empty", body, re.IGNORECASE) is not None,
              f"empty-diff: {rel} must handle an EMPTY <base>..<branch> range")
        check(re.search(r"git diff HEAD", body) is not None,
              f"empty-diff: {rel} must name the `git diff HEAD` fallback")
        check(re.search(r"porcelain", body) is not None,
              f"empty-diff: {rel} must name the `git status --porcelain -uall` fallback")
        check(re.search(r"uncommitted", body, re.IGNORECASE) is not None,
              f"empty-diff: {rel} must state the change may simply be UNCOMMITTED")


def validate_reviewer_pair_identical():
    """v1.17.3 — `reviewer-max` is the `reviewer` brief on a stronger model: "identical role, rules,
    and output". The two bodies must therefore be byte-identical below the frontmatter. v1.7.4 added the
    git-isolation, env-parity and empty-diff sections to `reviewer.md` and `challenger.md` but not to
    `reviewer-max.md`, and every per-file guard above listed only `reviewer.md` — so the high-stakes seat
    shipped without the isolation rule from v1.7.4 to v1.17.2 while validate.py reported OK. Comparing the
    whole body catches any future one-sided edit, not just the sections a regex happens to name."""
    agents = ROOT / "plugins" / "mango" / "agents"
    bodies = {}
    for name in ("reviewer.md", "reviewer-max.md"):
        path = agents / name
        if not check(path.exists(), f"reviewer-pair: agents/{name} is missing"):
            return
        parts = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("---", 2)
        if not check(len(parts) == 3, f"reviewer-pair: agents/{name} has no frontmatter block"):
            return
        bodies[name] = parts[2]
    a = bodies["reviewer.md"].splitlines()
    b = bodies["reviewer-max.md"].splitlines()
    first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    check(a == b, "reviewer-pair: agents/reviewer.md and agents/reviewer-max.md bodies differ below "
          f"the frontmatter (first difference at body line {first + 1}); reviewer-max must "
          "carry the reviewer brief verbatim; only name, description and model may differ")


def validate_epic_lesson_owner():
    """v1.7.5 Fix 3c — an epic ends at `breakdown` and never reaches `finalise`, so mango's
    always-capture-a-durable-lesson rule had NO OWNER on the epic path: the split rationale and the
    overlap rulings reached no `config.lessons_path`. `breakdown` now owns it at ratification/close-out
    and emits the `EPIC LESSON:` counting line — a counted artifact, not prose, so it cannot silently
    not-happen."""
    bd = ROOT / "plugins" / "mango" / "skills" / "breakdown" / "SKILL.md"
    if not check(bd.exists(), "epic-lesson: skills/breakdown/SKILL.md is missing"):
        return
    body = bd.read_text(encoding="utf-8")
    check(re.search(r"EPIC LESSON:\s*<", body) is not None,
          "epic-lesson: breakdown must emit the `EPIC LESSON: <n> lesson(s) written to …` counting line")
    check(re.search(r"config\.lessons_path", body) is not None,
          "epic-lesson: breakdown must write the epic lesson to config.lessons_path")
    check(re.search(r"never reaches .{0,12}finalise|ends here|no owner", body, re.IGNORECASE) is not None,
          "epic-lesson: breakdown must explain WHY it owns this (an epic never reaches finalise)")
    check(re.search(r"split rationale", body, re.IGNORECASE) is not None
          and re.search(r"overlap|boundary ruling", body, re.IGNORECASE) is not None,
          "epic-lesson: breakdown must name the split rationale + overlap/boundary rulings as lesson content")


def validate_drift_count_line():
    """v1.7.5 Fix 3d — codify's drift-entry count is a PREFIXED COUNTING LINE (`DRIFT: <n> entries |
    <m> tickets`), matching the other counted artifacts (`REFINE:` / `BREAKDOWN:` / `SECTIONS:`) that
    resist fudging. A prose count drove a near-miss where '6' should have been '5'."""
    cd = ROOT / "plugins" / "mango" / "skills" / "codify" / "SKILL.md"
    if not check(cd.exists(), "drift-count: skills/codify/SKILL.md is missing"):
        return
    body = cd.read_text(encoding="utf-8")
    check(re.search(r"`DRIFT:\s*<n>\s*entries\s*\|\s*<m>\s*tickets`", body) is not None,
          "drift-count: codify must emit the `DRIFT: <n> entries | <m> tickets` counting line")
    check(re.search(r"not prose|never .{0,12}prose|prose count", body, re.IGNORECASE) is not None,
          "drift-count: codify must state the count is a counted line, not prose")
    check(re.search(r"REFINE:", body) is not None and re.search(r"BREAKDOWN:", body) is not None,
          "drift-count: codify must tie the DRIFT line to the existing counted-artifact shape (REFINE:/BREAKDOWN:)")


def validate_multi_clause_want():
    """v1.7.5 Fix 3e — a ratified want-decision carrying MORE THAN ONE clause is split at Gate 1 into one
    matrix row AND one proof row PER CLAUSE, so the design-conformance self-check cannot certify the half
    it enumerated while the other half silently drops out of the count. Same per-item-inventory discipline
    as the 'for each of N' rule and execute's one-assertion-per-clause M-gate rule."""
    an = ROOT / "plugins" / "mango" / "skills" / "analysis" / "SKILL.md"
    if not check(an.exists(), "multi-clause: skills/analysis/SKILL.md is missing"):
        return
    body = an.read_text(encoding="utf-8")
    check(re.search(r"multi-clause want-decision", body, re.IGNORECASE) is not None,
          "multi-clause: analysis must name the multi-clause want-decision case")
    check(re.search(r"one row per clause", body, re.IGNORECASE) is not None,
          "multi-clause: analysis must require one matrix + proof row PER CLAUSE")
    check(re.search(r"Gate 1", body) is not None,
          "multi-clause: analysis must place the clause split at Gate 1")
    check(re.search(r"finding", body, re.IGNORECASE) is not None,
          "multi-clause: analysis must make a clause with no row of its own a FINDING")
    check(re.search(r"self-check", body, re.IGNORECASE) is not None,
          "multi-clause: analysis must explain the design-conformance self-check half-certification failure")


def validate_solve_workdoc_route():
    """v1.7.5 Fix 3a — the v1.7.3/v1.7.4 committed-stub → `separate` guidance lived in breakdown/analysis
    but `solve`'s `auto` path still embedded regardless. `solve` now routes the committed-stub shape to
    `separate` at the place it actually sets the working-doc mode, and records the resolved mode in
    Session status so every later phase reads the same answer."""
    sv = ROOT / "plugins" / "mango" / "skills" / "solve" / "SKILL.md"
    if not check(sv.exists(), "solve-workdoc: skills/solve/SKILL.md is missing"):
        return
    body = sv.read_text(encoding="utf-8")
    check(re.search(r"committed-?stub", body, re.IGNORECASE) is not None,
          "solve-workdoc: solve must name the committed-stub ticket shape")
    check(re.search(r"even under .{0,4}`?auto`?", body, re.IGNORECASE) is not None,
          "solve-workdoc: solve must route a committed stub to `separate` EVEN UNDER `auto`")
    check(re.search(r"tracked", body, re.IGNORECASE) is not None,
          "solve-workdoc: solve must explain the committed/tracked-file fragility")
    check(re.search(r"Session status", body) is not None,
          "solve-workdoc: solve must record the resolved work_doc_mode in Session status")


def operational_text_files():
    """The SHIPPED OPERATIONAL TEXT set the jargon grep scans — the behavioural instruction surface a
    stranger reads. Exactly: every `plugins/mango/skills/*/SKILL.md`, every `plugins/mango/agents/*.md`,
    every `plugins/mango/templates/*.md`, `plugins/mango/PRINCIPLES.md`, the plugin `README.md`, AND the
    repo-root `README.md`. The root README was MISSING from this set in v1.7.4 — part of that version's
    false-green. `CHANGELOG.md` is deliberately EXCLUDED: a changelog documenting past versions is a
    historical record, not operational text.

    v1.10.0 widened the set to the ON-DEMAND companions — every `plugins/mango/principles/*.md` and every
    non-SKILL `plugins/mango/skills/*/*.md`. Relocated text is still shipped operational text: leaving the
    companions out would have let a jargon term survive by being moved out of a scanned file, which is the
    same false-green class as the v1.7.4 root-README omission."""
    plugin = ROOT / "plugins" / "mango"
    return (sorted(plugin.glob("skills/*/*.md"))
            + sorted(plugin.glob("agents/*.md"))
            + sorted(plugin.glob("templates/*.md"))
            + sorted(plugin.glob("principles/*.md"))
            + [plugin / "PRINCIPLES.md", plugin / "README.md", ROOT / "README.md", ROOT / "CLAUDE.md"]
            + human_doc_pages())


def human_doc_pages():
    """Every human page under docs/ (docs/templates/ excluded: placeholders, not text). Text moved out of a
    scanned README into docs/ stays scanned (docs/WRITING.md: a scan follows the text it covered)."""
    return sorted(p for p in (ROOT / "docs").rglob("*.md")
                  if not p.relative_to(ROOT / "docs").as_posix().startswith("templates/"))


def validate_maturity_labels():
    """v1.7.4 Fix 2 + v1.7.5 Fix 1b — shipped OPERATIONAL text (see `operational_text_files`) uses
    standard maturity vocabulary and carries NO internal jargon: every `BANNED_JARGON` pattern
    (`v1-learning`, `n=1`/`n=2`, `enough to run and learn`, `v1 — …`) must be ABSENT from EVERY file in
    that set. breakdown re-ratification is labelled Experimental with a plain graduation line; a Maturity
    definition (Stable + Experimental + graduation) exists in PRINCIPLES.md.

    v1.7.5 closes a false-green: v1.7.4 claimed to enforce a zero-jargon grep but its pattern set held
    only `v1-learning` / `n=[12]`, so `v1 — "enough to run and learn"` survived in `skills/solve/SKILL.md`
    and the plugin README while the validator reported OK, and the root README was never scanned at all.
    (Version references like `v1.6.1` are NOT jargon and are unaffected; `N=1`/`N>1` as a matrix
    denominator in `analysis/SKILL.md` is a different meaning, not jargon — the pattern is lower-case
    `n=1`/`n=2` only.)"""
    plugin = ROOT / "plugins" / "mango"
    for path in operational_text_files():
        if not path.exists():
            continue
        rel = path.relative_to(ROOT)
        try:
            body = path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"maturity: cannot read {rel} ({exc})")
            continue
        for pattern, reason, flags in BANNED_JARGON:
            check(re.search(pattern, body, flags) is None,
                  f"maturity: {rel} must not use {reason} in shipped operational text")
    bd = plugin / "skills" / "breakdown" / "SKILL.md"
    if check(bd.exists(), "maturity: skills/breakdown/SKILL.md is missing"):
        body = bd.read_text(encoding="utf-8")
        check(re.search(r"Experimental", body) is not None,
              "maturity: breakdown must label its re-ratification behaviour Experimental")
        check(re.search(r"graduat", body, re.IGNORECASE) is not None,
              "maturity: breakdown must state a plain graduation condition (Experimental → Stable)")
    # v1.10.0: the Maturity section moved to principles/maturity.md — assert it over the WHOLE
    # PRINCIPLES surface (core + companions) so the relocation cannot drop the check.
    body = principles_text()
    if check(bool(body), "maturity: the PRINCIPLES surface (PRINCIPLES.md + principles/*.md) is missing"):
        check(re.search(r"^##\s*Maturity", body, re.MULTILINE) is not None,
              "maturity: PRINCIPLES.md or principles/maturity.md must carry a Maturity section defining the vocabulary")
        check(re.search(r"\bStable\b", body) is not None and re.search(r"\bExperimental\b", body) is not None,
              "maturity: PRINCIPLES.md Maturity section must define both Stable and Experimental")
        check(re.search(r"graduat", body, re.IGNORECASE) is not None,
              "maturity: PRINCIPLES.md must state the graduation convention (CHANGELOG records it)")


def validate_workdoc_committed_stub():
    """v1.7.4 Fix 3 — for a local-file ticket that is ALSO a committed scaffold stub, work_doc_mode:
    separate is recommended over auto/embed (embedding the mutable working doc in a committed tracked
    file is fragile to a stray subagent git-state op). Guards the config comment and the epic-scaffold
    path (breakdown). Guidance + a sensible default, never a behavioural gate."""
    plugin = ROOT / "plugins" / "mango"
    example = plugin / "config" / "harness.example.json"
    if check(example.exists(), "workdoc-stub: config/harness.example.json is missing"):
        body = example.read_text(encoding="utf-8")
        check(re.search(r"committed .{0,24}stub", body, re.IGNORECASE) is not None
              and re.search(r"separate", body) is not None,
              "workdoc-stub: harness.example.json must recommend 'separate' for a committed-stub ticket")
    bd = plugin / "skills" / "breakdown" / "SKILL.md"
    if check(bd.exists(), "workdoc-stub: skills/breakdown/SKILL.md is missing"):
        body = bd.read_text(encoding="utf-8")
        check(re.search(r"work_doc_mode", body) is not None and re.search(r"separate", body) is not None,
              "workdoc-stub: breakdown must advise work_doc_mode: separate for the committed child stubs")
        check(re.search(r"committed .{0,30}stub|committed, tracked", body, re.IGNORECASE) is not None,
              "workdoc-stub: breakdown must explain the committed-stub fragility")


def validate_no_rationale_in_skills():
    """v1.7.6 — a SKILL.md is DIRECTIVES ONLY (PRINCIPLES.md, 'Skills are directive-only').

    Because prose-IS-behaviour, every token of a runtime-loaded skill is paid on every ticket run.
    Rationale, 'observed failure' war-stories, and historical justification instruct nothing, so they
    are a permanent tax — they belong in CHANGELOG.md or the non-runtime RATIONALE.md. This check
    fails the build if any RATIONALE_MARKERS pattern reappears in a skill body, so the bloat the
    v1.7.6 trim removed cannot creep back one 'observed failure:' at a time.

    v1.10.0 widened the scan from `SKILL.md` to every `skills/*/*.md`: a skill's on-demand companion is
    read at its point of use, so it is runtime-loaded text under exactly the same rule. `principles/*.md`
    stays exempt for the same reason `PRINCIPLES.md` always was — it is the contract doc, not a directive
    surface, and `principles/authoring.md` names RATIONALE.md by design.
    """
    for path in sorted((ROOT / "plugins" / "mango").glob("skills/*/*.md")):
        rel = path.relative_to(ROOT)
        try:
            body = path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"no-rationale: cannot read {rel} ({exc})")
            continue
        for pattern, reason in RATIONALE_MARKERS:
            match = re.search(pattern, body, re.IGNORECASE)
            check(
                match is None,
                f"no-rationale: {rel} carries {reason} "
                f"({'' if match is None else match.group(0)!r}) — skills are directive-only; "
                f"move the why to CHANGELOG.md / RATIONALE.md",
            )


def validate_rationale_doc():
    """v1.7.6 — the 'why' the trim removed must still exist SOMEWHERE, just not on the runtime path.
    RATIONALE.md ships inside the plugin dir beside CHANGELOG.md and is loaded by no skill."""
    path = ROOT / "plugins" / "mango" / "RATIONALE.md"
    if not check(path.exists(), "rationale-doc: plugins/mango/RATIONALE.md must exist (the non-runtime home for the why)"):
        return
    try:
        body = path.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"rationale-doc: cannot read plugins/mango/RATIONALE.md ({exc})")
        return
    check(re.search(r"not (loaded|read) at runtime|never loaded at runtime", body, re.IGNORECASE) is not None,
          "rationale-doc: RATIONALE.md must state it is not loaded at runtime")
    check(re.search(r"observed failure", body, re.IGNORECASE) is not None,
          "rationale-doc: RATIONALE.md must actually carry the observed-failure records the skills no longer hold")
    for skill in ("analysis", "design", "execute", "finalise", "breakdown", "refine"):
        check(re.search(rf"\b{skill}\b", body) is not None,
              f"rationale-doc: RATIONALE.md must record the '{skill}' rationale it inherited from the skill")
    # The rationale doc is NOT a skill and must never be pulled onto the runtime path.
    for sk in sorted((ROOT / "plugins" / "mango").glob("skills/*/SKILL.md")):
        check("RATIONALE.md" not in sk.read_text(encoding="utf-8"),
              f"rationale-doc: {sk.relative_to(ROOT)} references RATIONALE.md — that would put the why back on the runtime path")


def validate_eval_parallel():
    """v1.8.0 A1 — the eval dispatches CONCURRENTLY, and every worker runs in its OWN throwaway clone.
    Two hazards make per-worker isolation load-bearing rather than tidy: fixtures whose `execute`
    branches and commits would race inside one shared clone, and a fixture that repoints
    `config.test_command` would, under concurrency, flip `.harness.json` under another in-flight
    dispatch. So run.sh must keep: a --workers knob (with a sequential mode for debugging), a
    per-worker provisioning step, a per-JOB harness write, the two-pass collect/assert structure that
    keeps a prompt beside its assertions, and the worker-tree disposal guard proven non-vacuous."""
    runsh = ROOT / "tests" / "eval" / "run.sh"
    if not check(runsh.exists(), "eval-parallel: tests/eval/run.sh is missing"):
        return
    try:
        body = runsh.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"eval-parallel: cannot read tests/eval/run.sh ({exc})")
        return
    check(re.search(r"--workers", body) is not None,
          "eval-parallel: run.sh must support --workers N (concurrent dispatch)")
    check(re.search(r"--workers 1", body) is not None,
          "eval-parallel: run.sh must document --workers 1 as the sequential debugging mode")
    check(re.search(r"provision_sandbox", body) is not None,
          "eval-parallel: run.sh must provision one throwaway clone PER WORKER (provision_sandbox)")
    check(re.search(r"write_harness_at", body) is not None,
          "eval-parallel: run.sh must write .harness.json per worker/per job (write_harness_at), so a "
          "fixture that repoints test_command cannot flip it under another in-flight dispatch")
    check(re.search(r"assert_worker_trees_disposed", body) is not None,
          "eval-parallel: run.sh must assert every per-worker clone was disposed")
    check(re.search(r"worker-isolation-guard: catches an undisposed worker tree", body) is not None,
          "eval-parallel: run.sh must prove the disposal guard NON-VACUOUS against an undisposed tree")
    check(re.search(r"assert_checkout_clean", body) is not None,
          "eval-parallel: run.sh must keep the live-checkout guard alongside the per-worker guard")
    check(re.search(r"PHASE=collect", body) is not None and re.search(r"PHASE=assert", body) is not None,
          "eval-parallel: run.sh must keep the two-pass collect/assert structure (a prompt registered "
          "at the same call site that asserts it, so the two cannot drift apart)")
    check(re.search(r"NO TRANSCRIPT", body) is not None,
          "eval-parallel: run.sh must FAIL an assertion whose dispatch was never registered (never "
          "let a missing transcript read as coverage)")
    check(re.search(r"cache-hit", body, re.IGNORECASE) is not None,
          "eval-parallel: run.sh must preserve the transcript-cache path through the parallel dispatcher")
    check(re.search(r"harness parameterisation self-test", body, re.IGNORECASE) is not None,
          "eval-parallel: run.sh must self-test that the per-job harness write actually carries the "
          "command it is given (a stray positional once wrote the repo PATH into test_command, "
          "silently breaking a fixture's premise while its assertions still passed)")


def validate_assertion_convention():
    """v1.8.0 A2 — assertions may be widened over WORDING/EMPHASIS, never over outcome, and they may
    not be pinned to a single glyph or to emphasis-free spelling. Five assertions were failing on
    demonstrably CORRECT behaviour: `**S**mall` (emphasis inside a word), `0 want-decisions asked` (a
    count-form negative where a negation phrase was demanded), a control reported "unsplit"/"untouched",
    a bold `**before**`, and a `❌` that landed in the work-doc table instead of the response. This
    check locks the fix in place: the shared emphasis-agnostic tokens exist, NO assertion regex is a
    bare glyph again, and the dispatch-free self-test proves each widened token both ways (matches the
    correct wording, still misses the wrong behaviour)."""
    runsh = ROOT / "tests" / "eval" / "run.sh"
    if not check(runsh.exists(), "assertion-convention: tests/eval/run.sh is missing"):
        return
    try:
        body = runsh.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"assertion-convention: cannot read tests/eval/run.sh ({exc})")
        return
    # Seven of the eight shared tokens belonged to fixtures retired in v1.16.0 and were removed with
    # them — a token no assertion uses is not a convention, it is dead text. The one that still ships
    # is asserted here, and the self-test below still proves it BOTH ways.
    for token in ("RE_NOT_SILENT_ASSUMED",):
        check(re.search(rf"^{token}=", body, re.MULTILINE) is not None,
              f"assertion-convention: run.sh must define the shared emphasis-agnostic token {token}")
    # No assertion may re-pin a single glyph: `assert_contains … '❌'` is exactly the shape that flapped.
    glyph_pinned = re.findall(r"assert_contains[^\n]*'(?:❌|✅|✗)'", body)
    check(not glyph_pinned,
          "assertion-convention: an assertion regex is a bare glyph "
          f"({glyph_pinned[:1]}) — a glyph may be written to the working doc instead of the response; "
          "assert the decision with the layer/outcome tokens instead")
    check(re.search(r"assertion-convention self-test", body) is not None,
          "assertion-convention: run.sh must carry the dispatch-free assertion-convention self-test")
    check(re.search(r"selftest_assertion", body) is not None,
          "assertion-convention: the self-test must judge the SHIPPED regexes (selftest_assertion)")
    check(re.search(r"VACUOUS: also matches the WRONG behaviour", body) is not None,
          "assertion-convention: the self-test must fail a token that also matches the WRONG behaviour")
    check(re.search(r"MISSES the correct transcript", body) is not None,
          "assertion-convention: the self-test must fail a token that misses the CORRECT transcript")


def validate_premise_preflight():
    """v1.8.0 B1 — a phase pointed at a ticket whose referenced sources do not exist must say so and
    STOP, not spend turns on archaeology. `refine` resolves every source the ticket references AS
    ALREADY EXISTING at the top of its scan; a miss emits the counted `PREMISE FALSIFIED: …` and halts
    for the human. Two carve-outs keep it from blocking legitimate work: a **to-be-created** path never
    counts as missing, and an **ambiguous** framing is surfaced rather than blocking. `analysis` carries
    the same check for the path where refine did not run, and the `PREMISE:` counting line is emitted
    every run (zero included) so the check cannot silently not-happen."""
    plugin = ROOT / "plugins" / "mango"
    targets = [
        plugin / "skills" / "refine" / "SKILL.md",
        plugin / "skills" / "analysis" / "SKILL.md",
        # v1.10.0: the refine contract moved to principles/refine.md — assert over the WHOLE surface.
        None,
    ]
    for path in targets:
        if path is None:
            rel, body = "plugins/mango/PRINCIPLES.md + principles/*.md", principles_text()
            if not check(bool(body), f"premise-preflight: {rel} is missing"):
                continue
            _skip_read = True
        else:
            _skip_read = False
            rel = path.relative_to(ROOT)
            if not check(path.exists(), f"premise-preflight: {rel} is missing"):
                continue
        try:
            body = body if _skip_read else path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"premise-preflight: cannot read {rel} ({exc})")
            continue
        check(re.search(r"PREMISE FALSIFIED", body) is not None,
              f"premise-preflight: {rel} must emit `PREMISE FALSIFIED` on an unresolvable referenced source")
        check(re.search(r"PREMISE:", body) is not None,
              f"premise-preflight: {rel} must emit the `PREMISE: <r> … | <m> missing | <a> ambiguous` counting line")
        check(re.search(r"referenced.as.existing|references? .{0,24}as already existing|already existing", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must scope the check to sources referenced AS ALREADY EXISTING")
        check(re.search(r"to.be.created", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must carve out a TO-BE-CREATED path (it never counts as missing)")
        check(re.search(r"ambiguous", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must SURFACE an ambiguous reference rather than block on it")
        check(re.search(r"resolvable", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must scope the check to a RESOLVABLE identifier (a path / file / "
              f"symbol / config key / table a grep can decide)")
        check(re.search(r"prose noun", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must classify a PROSE NOUN as ambiguous, never a falsified premise "
              f"(locating a described thing is ordinary analysis work)")
        check(re.search(r"STOP|halt", body) is not None,
              f"premise-preflight: {rel} must STOP for the human on a falsified premise")
        check(re.search(r"archaeolog|hunt|reconstruct|renamed", body, re.IGNORECASE) is not None,
              f"premise-preflight: {rel} must forbid the archaeology (rename hunt / history reconstruction) it replaces")
    # The two premise fixtures went with the retired suite (v1.16.0); the shipped preflight TEXT
    # is what is checked here now.

def validate_claude_md_hoist():
    """v1.8.0 B2 — the harness basics and mango's standing constraints are otherwise re-derived every
    session and re-read at every phase boundary. `init` hoists them into the project's `CLAUDE.md` as a
    fenced, regenerable `mango:standing-context` block: the governing config, the standing constraints,
    and a POINTER to `config.rulebook_path` — never a copy of the rules (a copy goes stale and competes
    with the source), and never a secret (CLAUDE.md is committed context). `doctor` reports the block's
    presence as informational only, so it can never gate the lifecycle. This repo's own CLAUDE.md
    carries the same block."""
    plugin = ROOT / "plugins" / "mango"
    init = plugin / "skills" / "init" / "SKILL.md"
    if check(init.exists(), "claude-md-hoist: skills/init/SKILL.md is missing"):
        body = init.read_text(encoding="utf-8")
        check(re.search(r"CLAUDE\.md", body) is not None,
              "claude-md-hoist: init must write the standing context into CLAUDE.md")
        check(re.search(r"mango:standing-context", body) is not None,
              "claude-md-hoist: init must fence the block with the `mango:standing-context` marker")
        check(re.search(r"pointer", body, re.IGNORECASE) is not None
              and re.search(r"rulebook_path", body) is not None,
              "claude-md-hoist: init must write a POINTER to config.rulebook_path, not a copy of the rules")
        check(re.search(r"never a copy|not a copy|never .{0,20}cop(y|ies)", body, re.IGNORECASE) is not None,
              "claude-md-hoist: init must state the block is a pointer/summary, never a copy that goes stale")
        check(re.search(r"secret", body, re.IGNORECASE) is not None,
              "claude-md-hoist: init must forbid writing any secret/token into CLAUDE.md")
        check(re.search(r"never overwrite|only .{0,20}between the markers|ask first|leave everything else", body, re.IGNORECASE) is not None,
              "claude-md-hoist: init must not rewrite an existing CLAUDE.md outside its own block")
    doc = plugin / "skills" / "doctor" / "SKILL.md"
    if check(doc.exists(), "claude-md-hoist: skills/doctor/SKILL.md is missing"):
        body = doc.read_text(encoding="utf-8")
        check(re.search(r"mango:standing-context", body) is not None,
              "claude-md-hoist: doctor must check for the CLAUDE.md standing-context block")
        check(re.search(r"[Nn]ever ❌|never blocks|informational", body) is not None,
              "claude-md-hoist: doctor's CLAUDE.md check must be informational — it may never gate the lifecycle")
    own = ROOT / "CLAUDE.md"
    if check(own.exists(), "claude-md-hoist: repo-root CLAUDE.md must carry this repo's standing context"):
        body = own.read_text(encoding="utf-8")
        check(re.search(r"mango:standing-context", body) is not None,
              "claude-md-hoist: root CLAUDE.md must carry the `mango:standing-context` marker block")
        check(re.search(r"scripts/validate\.py", body) is not None
              and re.search(r"tests/eval/run\.sh", body) is not None,
              "claude-md-hoist: root CLAUDE.md must point at both gates (validate.py and the behavioural eval)")
        check(re.search(r"PRINCIPLES\.md", body) is not None,
              "claude-md-hoist: root CLAUDE.md must point at PRINCIPLES.md as the binding contract")
        check(re.search(r"prose IS behaviour|prose-IS-behaviour", body, re.IGNORECASE) is not None,
              "claude-md-hoist: root CLAUDE.md must carry the prose-IS-behaviour standing constraint")
        # Committed context: pointers only. A literal credential-looking assignment must never appear.
        check(re.search(r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*\S", body) is None,
              "claude-md-hoist: root CLAUDE.md must contain no secret/token value (pointers only)")


def validate_learning_loop():
    """v1.9.0 — the learning loop: lessons split into atomic CLAIMS, classified (a PROPOSAL), recalled
    ADVISORILY, deduped for recurrence/supersession, and — decisively — falsification-checked BEFORE the
    human ratification gate, because recurrence measures how often a claim was RESTATED, not CHECKED.
    Every destination is PROJECT-owned; nothing the loop does edits a mango file. Each assertion below is
    falsifiable against the shipped text: the pieces exist, the ordering holds, and both non-vacuity
    directions have a fixture."""
    plugin = ROOT / "plugins" / "mango"
    finalise = plugin / "skills" / "finalise" / "SKILL.md"
    claim_tpl = plugin / "templates" / "claim-record.md"

    def body_of(path):
        rel = path.relative_to(ROOT)
        if not check(path.exists(), f"learning-loop: {rel} is missing"):
            return None
        try:
            return path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"learning-loop: cannot read {rel} ({exc})")
            return None

    # --- The contract: the PRINCIPLES surface carries the six types, both tiebreaks, and the five
    #     invariants. v1.10.0 relocated it to principles/learning-loop.md, read on demand at finalise's
    #     step 3a — so assert over core + companions, never one file.
    pb = principles_text() or None
    if pb is not None:
        check(re.search(r"##\s*The learning loop", pb) is not None,
              "learning-loop: PRINCIPLES.md must carry a `The learning loop` section (the binding contract)")
        for label in ("tool-constraint", "generalisable heuristic", "skill-gap",
                      "world-fact", "ground-truth", "adjudicated non-defect"):
            check(re.search(re.escape(label), pb, re.IGNORECASE) is not None,
                  f"learning-loop: PRINCIPLES.md must name claim type '{label}' in the six-type table")
        check(re.search(r"1\s*vs\s*4", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must state the 1-vs-4 tiebreak (an imaginable gate → type 1)")
        check(re.search(r"2\s*vs\s*3", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must state the 2-vs-3 tiebreak (type 3 only if a doable check "
              "was demonstrably skipped in that run)")
        check(re.search(r"never (auto-)?self-modif|self-modification|never self-modify", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must forbid self-modification (auto-apply / self-patch)")
        check(re.search(r"auto-appl|self-patch", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must name auto-apply / self-patch as forbidden")
        check(re.search(r"carr(?:ies|y)\s+nothing\s+home", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must state the loop is PROJECT-LOCAL (mango carries nothing home)")
        check(re.search(r"never copied into `?CLAUDE\.md`?", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must state a promoted rule is NEVER copied into CLAUDE.md "
              "(CLAUDE.md carries only the rule-book pointer)")
        check(re.search(r"no auto-retire|there is no auto-retire", pb, re.IGNORECASE) is not None,
              "learning-loop: PRINCIPLES.md must state a human marks a claim `retired:` — there is no auto-retire")

    # --- The claim-record shape: one shape the writer and the reader share.
    cb = body_of(claim_tpl)
    if cb is not None:
        for field in ("type:", "evidence:", "handle: symbol:", "area:", "sub-shape:", "re-raise:",
                      "expiry:", "verified-at:", "seen:", "supersedes:", "retired:", "status: proposed"):
            check(field in cb,
                  f"learning-loop: templates/claim-record.md must define the `{field}` field")

    # --- finalise owns split → classify → recurrence → FALSIFY → propose.
    fb = body_of(finalise)
    if fb is not None:
        # (1) splitter
        check(re.search(r"atomic claim", fb, re.IGNORECASE) is not None
              and re.search(r"`CLAIMS:\s*<c>\s*claim\(s\) from\s*<e>", fb) is not None,
              "learning-loop: finalise must split each lesson into atomic claims and emit the "
              "`CLAIMS: <c> claim(s) from <e> lesson entr(ies) …` counting line")
        check(re.search(r"T1=.{0,4}T2=.{0,4}T3=.{0,4}T4=.{0,4}T5=.{0,4}T6=", fb) is not None,
              "learning-loop: the CLAIMS line must count all six types (T1..T6), so a type cannot be dropped")
        # (2) classifier emits type + evidence + handle/area, and only PROPOSES
        check(re.search(r"type \+ evidence \+", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise's classifier must emit type + evidence + the recall handle")
        check(re.search(r"PROPOSAL|PROPOSES", fb) is not None
              and re.search(r"status: proposed", fb) is not None,
              "learning-loop: finalise's classification must be a PROPOSAL (status: proposed) the human confirms")
        check(re.search(r"classify-and-act", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must forbid classify-and-act")
        # (3) recurrence + supersession
        check(re.search(r"`RECURRENCE:\s*<n>\s*recurring", fb) is not None,
              "learning-loop: finalise must emit the `RECURRENCE: <n> recurring | …` counting line")
        check(re.search(r"supersed", fb, re.IGNORECASE) is not None
              and re.search(r"retired", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must REPLACE a narrowed/falsified claim (supersedes) and mark the old "
              "one retired")
        check(re.search(r"never delete", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must state retiring never deletes the old record (history stays)")
        # (4) the falsification gate, and its ORDERING before ratification
        check(re.search(r"`FALSIFY:\s*<c>\s*candidate\(s\) checked", fb) is not None,
              "learning-loop: finalise must emit the `FALSIFY: <c> candidate(s) checked | …` counting line")
        check(re.search(r"still true", fb, re.IGNORECASE) is not None
              and re.search(r"cheaply verifiable|cheaply check", fb, re.IGNORECASE) is not None
              and re.search(r"only repeated|not just repeated|or only repeated", fb, re.IGNORECASE) is not None,
              "learning-loop: the falsification check must ask all three questions — still true? cheaply "
              "verifiable? checked, or only repeated?")
        check(re.search(r"BLOCKED from\s+promotion", fb) is not None,
              "learning-loop: a falsified / not-cheaply-checkable candidate must be BLOCKED from promotion")
        i_falsify = fb.find("FALSIFY:")
        i_promote = fb.find("PROMOTION:")
        check(i_falsify != -1 and i_promote != -1 and i_falsify < i_promote,
              "learning-loop: the FALSIFY gate must be documented BEFORE the PROMOTION step — falsification "
              "sits in FRONT of the human ratification gate, never after it")
        check(re.search(r"restated", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must state recurrence measures RESTATEMENT, not truth")
        # (5) promotion is human-gated, and every destination is PROJECT-owned
        check(re.search(r"`PROMOTION:\s*<p>\s*proposed\s*\|\s*<k>\s*human-ratified", fb) is not None,
              "learning-loop: finalise must emit the `PROMOTION: <p> proposed | <k> human-ratified | …` line")
        check(re.search(r"mango files written: 0", fb) is not None,
              "learning-loop: the PROMOTION line must carry `mango files written: 0` — the falsifiable form "
              "of lessons-never-modify-mango")
        check(re.search(r"only after an explicit per-claim ratify", fb, re.IGNORECASE) is not None,
              "learning-loop: a promotion write may happen ONLY after an explicit per-claim human ratify")
        for key in ("config.rulebook_path", "config.agent_brief_path", "config.gotchas_path",
                    "config.drift_path", "config.design_doc_path", "config.skill_gap_path"):
            check(key in fb,
                  f"learning-loop: finalise must name the PROJECT-owned destination {key}")
        # (6) type 3 never reaches mango; type 5 sub-shapes split; type 6 carries an expiry
        check(re.search(r"does NOT promote into mango", fb) is not None,
              "learning-loop: finalise must state type 3 does NOT promote into mango (it is a maintainer SIGNAL)")
        check(re.search(r"no lesson,?\s*\n?\s*however", fb, re.IGNORECASE) is not None
              or re.search(r"however recurrent or ratified, modifies mango", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must state no lesson — however recurrent or ratified — modifies mango")
        check(re.search(r"descriptive / normative / environment|descriptive.{0,40}normative.{0,40}environment",
                        fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must split type 5's sub-shapes (descriptive / normative / environment)")
        check(re.search(r"verified-at", fb) is not None,
              "learning-loop: finalise must stamp a type-5 ENVIRONMENT claim with `verified-at:` (it rots)")
        check(re.search(r"mandatory `expiry:`|`expiry:`\*\*|carrying its `expiry:`", fb) is not None,
              "learning-loop: finalise must require an `expiry:` condition on every type-6 claim")
        check(re.search(r"process claim in the code rule book", fb, re.IGNORECASE) is not None,
              "learning-loop: finalise must forbid filing a PROCESS claim in the code rule book")

    # --- Advisory recall at refine AND analysis: surfaces only, blocks nothing, skips retired.
    for name in ("refine", "analysis"):
        rb = body_of(plugin / "skills" / name / "SKILL.md")
        if rb is None:
            continue
        check(re.search(r"`RECALL:\s*<n>\s*claim\(s\) surfaced", rb) is not None,
              f"learning-loop: {name} must emit the `RECALL: <n> claim(s) surfaced | …` counting line")
        check(re.search(r"advisory \(blocks nothing\)", rb) is not None,
              f"learning-loop: {name}'s RECALL line must declare itself advisory (blocks nothing)")
        check(re.search(r"never (injects|inject)", rb, re.IGNORECASE) is not None
              and re.search(r"never block", rb, re.IGNORECASE) is not None,
              f"learning-loop: {name} must state recall never injects a requirement and never blocks a gate")
        check(re.search(r"by\s*\*{0,2}SYMBOL|by \*\*symbol\*\*|handle: symbol", rb, re.IGNORECASE) is not None,
              f"learning-loop: {name} must recall type 1 by SYMBOL")
        check(re.search(r"by\s*\*{0,2}AREA", rb, re.IGNORECASE) is not None
              and re.search(r"not (by )?a? ?symbol|not by symbol", rb, re.IGNORECASE) is not None,
              f"learning-loop: {name} must recall type 5 by AREA, explicitly NOT by symbol")
        check(re.search(r"re-raise|would otherwise be re-raised", rb, re.IGNORECASE) is not None,
              f"learning-loop: {name} must recall type 6 by the finding that would otherwise be re-raised")
        check(re.search(r"`retired:`", rb) is not None
              and re.search(r"SKIPPED|skipped", rb) is not None,
              f"learning-loop: {name} must SKIP a `retired:` claim during recall")

    # --- Reuse, not rebuild: codify lands the rule-book write; init/doctor own the CLAUDE.md wiring.
    cd = body_of(plugin / "skills" / "codify" / "SKILL.md")
    if cd is not None:
        check(re.search(r"learning loop", cd, re.IGNORECASE) is not None,
              "learning-loop: codify must accept a promoted claim into its provisional→ratify flow")
        check(re.search(r"never into `CLAUDE\.md`", cd) is not None,
              "learning-loop: codify must state the promoted rule goes in the rule book, never into CLAUDE.md")
        check(re.search(r"doctor.{0,80}pointer|pointer.{0,80}doctor", cd, re.IGNORECASE | re.DOTALL) is not None,
              "learning-loop: codify must require doctor green on the CLAUDE.md → rule-book pointer before a "
              "promotion counts as done")

    # --- The PROJECT-owned destination keys ship in the example harness (and are README-documented by
    #     validate_doc_consistency, which reads every top-level key).
    example = load_json(plugin / "config" / "harness.example.json")
    if isinstance(example, dict):
        for key in ("skill_gap_path", "gotchas_path", "drift_path", "agent_brief_path"):
            check(key in example,
                  f"learning-loop: harness.example.json must ship the loop-destination key '{key}'")

    # The eleven behavioural fixtures that used to be asserted here went with the retired suite
    # (v1.16.0). One survives — `lesson-claim-split`, the guard's finalise fixture — and it is
    # asserted once, in validate_eval_guard, rather than per feature area. Everything above this
    # line is the check that still holds: the shipped TEXT of the loop.


def validate_host_adaptation():
    """v1.9.1 — one mango, made HOST-AWARE (never a fork). Three mechanisms that exist on some hosts and
    not others must degrade gracefully instead of being assumed: (1) the always-on context file is
    RESOLVED (`config.context_file` → an `AGENTS.md` a `CLAUDE.md` merely imports → `CLAUDE.md`), never
    hardcoded, so the hoist lands in the file the host actually loads; (2) where usage is not surfaced,
    `unmeasured` is the honest, COMPLETE value and a fabricated number is forbidden; (3) the ask-the-human
    mechanism names no single host tool — the host's question UI if present, else numbered options in
    chat. Every assertion is falsifiable against the shipped text. Nothing here changes a gate's
    decision: which file / which mechanism only."""
    plugin = ROOT / "plugins" / "mango"

    def body_of(path):
        rel = path.relative_to(ROOT)
        if not check(path.exists(), f"host-adaptation: {rel} is missing"):
            return None
        try:
            return path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"host-adaptation: cannot read {rel} ({exc})")
            return None

    # --- (1) The always-on context file is resolved, not assumed — in BOTH init and doctor.
    for name in ("init", "doctor"):
        b = body_of(plugin / "skills" / name / "SKILL.md")
        if b is None:
            continue
        check(re.search(r"config\.context_file", b) is not None,
              f"host-adaptation: {name} must honour `config.context_file` as the explicit always-on-file answer")
        check(re.search(r"AGENTS\.md", b) is not None,
              f"host-adaptation: {name} must handle the AGENTS-first host (AGENTS.md as the always-on file)")
        check(re.search(r"import", b, re.IGNORECASE) is not None,
              f"host-adaptation: {name} must detect a CLAUDE.md that merely IMPORTS the real always-on file")
        check(re.search(r"do not assume `?CLAUDE\.md`?", b, re.IGNORECASE) is not None,
              f"host-adaptation: {name} must say plainly not to assume CLAUDE.md is the always-on file")
        check(re.search(r"default to `?CLAUDE\.md`?|otherwise `?CLAUDE\.md`?", b, re.IGNORECASE) is not None,
              f"host-adaptation: {name} must keep CLAUDE.md as the DEFAULT (a Claude-Code project is unchanged)")
    ib = body_of(plugin / "skills" / "init" / "SKILL.md")
    if ib is not None:
        check(re.search(r"record the resolved path in\s*\n?\s*`?config\.context_file", ib, re.IGNORECASE) is not None,
              "host-adaptation: init must RECORD the resolved context file in config.context_file so doctor "
              "and every later phase read the same answer")
        check(re.search(r"never a copy", ib, re.IGNORECASE) is not None,
              "host-adaptation: the hoist stays a POINTER, never a copy, whichever file it lands in")
    db = body_of(plugin / "skills" / "doctor" / "SKILL.md")
    if db is not None:
        check(re.search(r"[Pp]rint the resolved path", db) is not None,
              "host-adaptation: doctor must print WHICH file it judged (an invisible resolution is unreviewable)")
        check(re.search(r"host does not auto-?load", db, re.IGNORECASE) is not None,
              "host-adaptation: doctor must ⚠ when the block sits only in a file the host does not auto-load")
        check(re.search(r"[Nn]ever ❌|never blocks|informational", db) is not None,
              "host-adaptation: doctor's context-file check stays INFORMATIONAL — it may never gate the lifecycle")

    # --- The config key ships and is documented (doc-consistency also reads every top-level key).
    example = load_json(plugin / "config" / "harness.example.json")
    if isinstance(example, dict):
        check(example.get("context_file") == "CLAUDE.md",
              "host-adaptation: harness.example.json must ship `context_file` defaulting to CLAUDE.md")

    # --- (2) `unmeasured` is the honest, COMPLETE value where no usage is surfaced; no fabrication.
    for name in ("solve", "finalise"):
        b = body_of(plugin / "skills" / name / "SKILL.md")
        if b is None:
            continue
        check(re.search(r"unmeasured \(host does not surface usage\)", b) is not None,
              f"host-adaptation: {name} must bless `unmeasured (host does not surface usage)` as the expected "
              f"value on a host that surfaces no usage block")
        check(re.search(r"invent|fabricat", b, re.IGNORECASE) is not None,
              f"host-adaptation: {name} must forbid inventing/fabricating a token number")
    fb = body_of(plugin / "skills" / "finalise" / "SKILL.md")
    if fb is not None:
        check(re.search(r"is COMPLETE and\s*\n?\s*passes", fb) is not None,
              "host-adaptation: finalise's completeness gate must PASS a ledger whose rows all read "
              "`unmeasured (host does not surface usage)` — the gate checks presence, never that a number "
              "was obtained")

    # --- (3) No single ask-the-human tool is assumed.
    rb = body_of(plugin / "skills" / "refine" / "SKILL.md")
    if rb is not None:
        check(re.search(r"host's typed question UI", rb, re.IGNORECASE) is not None,
              "host-adaptation: refine must phrase the ask as the HOST's question UI, not a named tool")
        check(re.search(r"numbered", rb, re.IGNORECASE) is not None,
              "host-adaptation: refine must give the host-neutral fallback — numbered options in plain chat")
        check(re.search(r"[Nn]ever assume a specific host\s*\n?\s*tool", rb) is not None
              and re.search(r"never skip the question", rb, re.IGNORECASE) is not None,
              "host-adaptation: refine must never assume a specific host tool exists, and never skip the "
              "question because one is missing")
    # v1.10.0: the want-decision contract moved to principles/refine.md — whole surface.
    pb = principles_text() or None
    if pb is not None:
        check(re.search(r"host's typed question UI", pb, re.IGNORECASE) is not None
              and re.search(r"numbered options", pb, re.IGNORECASE) is not None,
              "host-adaptation: PRINCIPLES.md's want-decision contract must be host-neutral (question UI "
              "if present, else numbered options)")

    # The two context-file fixtures went with the retired suite (v1.16.0). Host adaptation is now
    # checked here on the shipped text only; no fixture exercises it. Stated rather than hidden.


def validate_output_discipline():
    """v1.9.1 — four additive output-discipline directives. Each is a directive on what gets WRITTEN, not
    a change to whether any gate fires: (4) a ran-it claim is recorded as PASTED empirical output, never
    prose about it; (5) a red golden is a behaviour change to explain and ratify, never a number to bump;
    (6) a tool/API docstring describes DELIVERED behaviour — it is the interface contract the caller
    reads; (7) every change-list row names its blast radius, the side-effect surface a reviewer should
    check."""
    plugin = ROOT / "plugins" / "mango"

    def body_of(path):
        rel = path.relative_to(ROOT)
        if not check(path.exists(), f"output-discipline: {rel} is missing"):
            return None
        try:
            return path.read_text(encoding="utf-8")
        except OSError as exc:
            check(False, f"output-discipline: cannot read {rel} ({exc})")
            return None

    ex = body_of(plugin / "skills" / "execute" / "SKILL.md")
    fi = body_of(plugin / "skills" / "finalise" / "SKILL.md")
    de = body_of(plugin / "skills" / "design" / "SKILL.md")
    tk = body_of(plugin / "templates" / "ticket.md")

    # --- (4) empirical output, pasted — in execute (the record) and finalise (the PR body).
    for name, b in (("execute", ex), ("finalise", fi)):
        if b is None:
            continue
        check(re.search(r"EMPIRICAL OUTPUT|empirical output", b) is not None,
              f"output-discipline: {name} must require the EMPIRICAL OUTPUT of a ran-it claim")
        check(re.search(r"verbatim", b, re.IGNORECASE) is not None
              and re.search(r"paste", b, re.IGNORECASE) is not None,
              f"output-discipline: {name} must require the actual output PASTED VERBATIM")
        check(re.search(r"not a (prose )?description|never a summary|prose[^.]{0,64}not[^.]{0,16}a record|"
                        r"can promise more than", b, re.IGNORECASE) is not None,
              f"output-discipline: {name} must reject a prose description standing in for the output")
    if ex is not None:
        check(re.search(r"did not run it", ex, re.IGNORECASE) is not None
              and re.search(r"unproven", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must require saying so + marking the claim unproven when a "
              "command was not actually run")
        check(re.search(r"failed[^.]{0,40}verbatim|paste the failure verbatim", ex, re.IGNORECASE) is not None,
              "output-discipline: a FAILING command's output must be pasted verbatim too (not summarised)")

    # --- (5) a changed golden is a behaviour change.
    if ex is not None:
        check(re.search(r"golden", ex, re.IGNORECASE) is not None
              and re.search(r"snapshot", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must cover the golden/snapshot case")
        check(re.search(r"BEHAVIOUR CHANGE, not a number to bump", ex) is not None,
              "output-discipline: execute must state a changed golden is a BEHAVIOUR CHANGE, not a number "
              "to bump")
        check(re.search(r"do not reflexively re-?record", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must forbid reflexively re-recording the golden to match new output")
        check(re.search(r"ratif", ex, re.IGNORECASE) is not None,
              "output-discipline: an intentional golden change must be RATIFIED at a gate before the golden "
              "is updated")
        check(re.search(r"defect in the change", ex, re.IGNORECASE) is not None,
              "output-discipline: an unintentional golden change is a DEFECT — the fix is the code, never "
              "the golden")

    # --- (6) docstring = delivered behaviour; it IS the interface contract.
    if ex is not None:
        check(re.search(r"docstring", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must carry the docstring directive")
        check(re.search(r"interface\s*\n?\s*contract", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must state the docstring IS the interface contract")
        check(re.search(r"MCP tool\s*\n?\s*description", ex, re.IGNORECASE) is not None,
              "output-discipline: execute must name the MCP tool description a client LLM reads as the "
              "sharpest case")
        check(re.search(r"actually does", ex, re.IGNORECASE) is not None
              and re.search(r"not from what the ticket intended|not[^.]{0,40}intent", ex, re.IGNORECASE) is not None,
              "output-discipline: the docstring must describe what the code ACTUALLY does, not the intent")

    # --- (7) a blast-radius cell per change-list row, in the skill AND the template.
    if de is not None:
        check(re.search(r"\|\s*\*{0,2}blast radius\*{0,2}\s*\*{0,2},|`blast radius`|\*\*blast radius\*\*",
                        de, re.IGNORECASE) is not None,
              "output-discipline: design's change-list must carry a `blast radius` column")
        check(re.search(r"side-effect surface", de, re.IGNORECASE) is not None,
              "output-discipline: design must define the blast-radius cell as the SIDE-EFFECT SURFACE")
        check(re.search(r"none identified", de, re.IGNORECASE) is not None
              and re.search(r"never leave the cell blank|blank is not", de, re.IGNORECASE) is not None,
              "output-discipline: `none identified` is allowed, a BLANK blast-radius cell is not")
        check(re.search(r"where to look", de, re.IGNORECASE) is not None,
              "output-discipline: design must say the blast radius tells a reviewer WHERE TO LOOK")
    if tk is not None:
        check(re.search(r"Blast radius \(side-effect surface\)", tk, re.IGNORECASE) is not None,
              "output-discipline: templates/ticket.md's change-list table must carry the blast-radius column")
        check(re.search(r"Empirical output — PASTED, not described", tk) is not None,
              "output-discipline: templates/ticket.md Phase 3 must carry the pasted-empirical-output slot")
        check(re.search(r"Golden/snapshot change", tk) is not None,
              "output-discipline: templates/ticket.md Phase 3 must carry the golden/snapshot slot")


def validate_path_resolution():
    """v1.10.0 (A3) — every mango-shipped file resolves through a DOCUMENTED order, not through one host
    env var. `${CLAUDE_PLUGIN_ROOT}` is unset on some hosts, which made `templates/*.md` unreachable and
    silently degraded the steps that read them. The order lives once in the always-loaded PRINCIPLES core,
    every skill carries the one-line `<mango>` definition (so the notation is never used undefined), and no
    skill or companion may point at `${CLAUDE_PLUGIN_ROOT}/templates/...` any more. The check is on the
    ORDER's completeness, not on a token being present: all four steps, the never-hardcode prohibition,
    and an explicit unreachable branch must each be stated."""
    plugin = ROOT / "plugins" / "mango"
    core = plugin / "PRINCIPLES.md"
    if not check(core.exists(), "path-resolution: plugins/mango/PRINCIPLES.md is missing"):
        return
    body = core.read_text(encoding="utf-8")
    check(re.search(r"^##\s*Resolving a mango-shipped path", body, re.MULTILINE) is not None,
          "path-resolution: PRINCIPLES.md must carry a `Resolving a mango-shipped path` section (the order "
          "lives once, in the always-loaded core)")
    check(re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}", body) is not None,
          "path-resolution: the order must name `${CLAUDE_PLUGIN_ROOT}` as step 1 (it is a step, not the contract)")
    check(re.search(r"skill file sits in|currently loaded skill file", body, re.IGNORECASE) is not None,
          "path-resolution: the order must offer locating the plugin root from the loaded skill file (step 2)")
    check(re.search(r"read-only.{0,20}search", body, re.IGNORECASE) is not None,
          "path-resolution: the order must offer a read-only search for the plugin root (step 3)")
    check(re.search(r"UNREACHABLE", body) is not None
          and re.search(r"inline fallback", body, re.IGNORECASE) is not None,
          "path-resolution: the order must have an explicit UNREACHABLE branch naming the inline fallback "
          "(step 4) — a degraded read must never continue as if the file had been read")
    check(re.search(r"never a hardcoded (user )?path|never guess a path", body, re.IGNORECASE) is not None,
          "path-resolution: the order must forbid a hardcoded / guessed path")

    # Every skill defines `<mango>` before using it, and no skill/companion still reads a template
    # through the bare env var.
    for path in sorted(plugin.glob("skills/*/SKILL.md")):
        rel = path.relative_to(ROOT)
        # `promote` is deliberately exempt: it inlines every field it needs and resolves no plugin path,
        # so it runs where no plugin env var exists. validate_promote_skill asserts that exemption.
        if path.parent.name == "promote":
            continue
        sbody = path.read_text(encoding="utf-8")
        check(re.search(r"`<mango>` = this plugin's root", sbody) is not None,
              f"path-resolution: {rel} must define `<mango>` before using it (one line, every skill)")
        check(re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}", sbody) is not None,
              f"path-resolution: {rel}'s `<mango>` definition must still name `${{CLAUDE_PLUGIN_ROOT}}` as step 1")
    for path in sorted(plugin.glob("skills/*/*.md")) + sorted(plugin.glob("principles/*.md")) + [core]:
        rel = path.relative_to(ROOT)
        sbody = path.read_text(encoding="utf-8")
        check(re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/(templates|principles|skills|config)/", sbody) is None,
              f"path-resolution: {rel} must reach a shipped file through `<mango>/…`, never through a bare "
              "`${CLAUDE_PLUGIN_ROOT}/<dir>/` path (unreachable on a host that does not set it)")


def validate_preload_split():
    """v1.10.0 (E) — `PRINCIPLES.md` is split into an always-loaded core plus on-demand companions, and
    each skill's frontend-only block moved beside it. The saving is only real if the moved text still
    REACHES the agent, so every companion must (a) exist and be non-empty, (b) be named in the core's
    companion index, and (c) carry an explicit, unconditional READ instruction at a point of use — never
    'consult X if relevant', which is the failure mode lazy loading introduces. The index and the
    filesystem must agree in BOTH directions, so neither an orphaned file nor a dangling index row can
    hide."""
    plugin = ROOT / "plugins" / "mango"
    core = plugin / "PRINCIPLES.md"
    if not check(core.exists(), "preload-split: plugins/mango/PRINCIPLES.md is missing"):
        return
    cbody = core.read_text(encoding="utf-8")

    # (a) the core is genuinely a core: the relocated headings are gone from it.
    for heading in ("## Subagent git isolation", "## Maturity", "## Skills are directive-only",
                    "## Descriptive vs normative", "## The learning loop", "## The refine phase",
                    "## Frontend track", "## Token cost"):
        check(heading not in cbody,
              f"preload-split: PRINCIPLES.md still carries the relocated section `{heading}` — the core "
              "must not duplicate a companion (a copy goes stale and competes with its source)")
    # The four principles and the delegation map STAY in the core: every phase needs them.
    for heading in ("## 1. Think before coding", "## 2. Simplicity first", "## 3. Surgical changes",
                    "## 4. Goal-driven execution", "## Model delegation"):
        check(heading in cbody,
              f"preload-split: PRINCIPLES.md core must keep `{heading}` (every phase needs it)")

    # (b) + (c) each companion exists, is indexed, and is READ somewhere unconditionally.
    companions = {
        "git-isolation.md": ["skills/review/SKILL.md"],
        "maturity.md": ["skills/breakdown/SKILL.md"],
        "descriptive-normative.md": ["skills/codify/SKILL.md", "skills/sitemap/SKILL.md",
                                     "skills/db-map/SKILL.md"],
        "learning-loop.md": ["skills/finalise/SKILL.md"],
        "refine.md": ["skills/refine/SKILL.md"],
        # read on the frontend track only, by the four phases that apply it
        "frontend-track.md": ["skills/analysis/SKILL.md", "skills/design/SKILL.md",
                              "skills/execute/SKILL.md", "skills/review/SKILL.md"],
        "token-cost.md": ["skills/budget/SKILL.md"],
        "spec-review.md": ["skills/spec-review/SKILL.md", "skills/spec/SKILL.md", "skills/brainstorm/SKILL.md"],
        "authoring.md": [],               # maintainer-only: its point of use is CONTRIBUTING.md
    }
    on_disk = {p.name for p in (plugin / "principles").glob("*.md")}
    check(on_disk == set(companions),
          f"preload-split: principles/ holds {sorted(on_disk)} but the check knows {sorted(companions)} — "
          "an unindexed companion is content nobody is told to read")
    for name, readers in companions.items():
        path = plugin / "principles" / name
        if not check(path.exists() and path.stat().st_size > 0,
                     f"preload-split: plugins/mango/principles/{name} must exist and be non-empty"):
            continue
        check(f"`{name}`" in cbody,
              f"preload-split: PRINCIPLES.md's companion index must name `{name}` (a companion missing "
              "from the index is a file no phase knows exists)")
        for rel in readers:
            rbody = (plugin / rel).read_text(encoding="utf-8")
            # The instruction is often line-wrapped, so match READ … <path> … NOW across a bounded
            # window rather than one line — the load-bearing parts are the imperative, the exact path,
            # and NOW (which is what makes it unconditional).
            check(re.search(rf"READ\b.{{0,200}}?`<mango>/principles/{re.escape(name)}`.{{0,120}}?NOW",
                            rbody, re.DOTALL) is not None,
                  f"preload-split: {rel} must carry an explicit `READ <mango>/principles/{name} NOW` "
                  "instruction — an on-demand block with no unconditional read never reaches the agent")
            check(re.search(r"not\s+(a\s+)?consult-if-relevant|unconditional", rbody, re.IGNORECASE) is not None,
                  f"preload-split: {rel}'s read instruction must be unconditional, not consult-if-relevant")
    check(re.search(r"principles/authoring\.md", (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")) is not None,
          "preload-split: CONTRIBUTING.md must point the maintainer at principles/authoring.md — the one "
          "companion with no runtime reader still needs a point of use")

    # The per-skill frontend companions: same contract, keyed on `config.track`.
    for skill in ("analysis", "design", "execute", "review"):
        path = plugin / "skills" / skill / "frontend.md"
        if not check(path.exists() and path.stat().st_size > 0,
                     f"preload-split: skills/{skill}/frontend.md must exist and be non-empty"):
            continue
        sbody = (plugin / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        check(re.search(rf"READ\b.{{0,200}}?`<mango>/skills/{skill}/frontend\.md`.{{0,180}}?NOW",
                        sbody, re.DOTALL) is not None,
              f"preload-split: skills/{skill}/SKILL.md must carry an explicit "
              f"`READ <mango>/skills/{skill}/frontend.md NOW` instruction")
        check(re.search(r"config\.track.{0,40}frontend|track includes frontend", sbody, re.IGNORECASE) is not None
              and re.search(r"not\s+(a\s+)?consult-if-relevant|mandatory read", sbody, re.IGNORECASE) is not None,
              f"preload-split: skills/{skill}/SKILL.md must state the condition under which the companion "
              "is read (`config.track` includes frontend)")
        check(re.search(r"does\s+not\s+resolve", sbody, re.IGNORECASE) is not None,
              f"preload-split: skills/{skill}/SKILL.md must state what it still does when `<mango>` does "
              "not resolve — a missing companion may never turn a required check into no check")


def validate_type2_recall():
    """v1.10.0 (A1) — a type-2 heuristic reaches the next ticket. It is keyed by a class `handle:` (a
    heuristic holds across tools, so neither a symbol nor an area can key it), recall surfaces it on a
    change-shape match, and — the half that matters — `design`'s blast-radius step must ANSWER each
    recalled handle by name. The gate is on the answer ACCOUNTING (`h == t + x`, `u == 0`), not on a field
    being present: a trace must carry the command AND its output, and the only other legal answer is an
    explicit `does not apply because <reason>`, which CLOSES the handle."""
    plugin = ROOT / "plugins" / "mango"
    tpl = (plugin / "templates" / "claim-record.md").read_text(encoding="utf-8")
    check("handle: <class-slug>" in tpl,
          "type2-recall: templates/claim-record.md must define the type-2 `handle: <class-slug>` field")
    check(re.search(r"type-2 claim.{0,60}MUST carry a `handle:`|type-2 claim with no `handle:` is a finding",
                    tpl, re.IGNORECASE | re.DOTALL) is not None,
          "type2-recall: the claim-record must require a `handle:` on every type-2 claim (without one it is "
          "unrecallable and cannot reach the next ticket)")
    ll = principles_text()
    check(re.search(r"\|\s*2\s*\|\s*\*\*generalisable heuristic\*\*.*handle", ll) is not None,
          "type2-recall: the six-type table's type-2 row must name **handle** as its recall key")
    for name in ("refine", "analysis"):
        body = (plugin / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        check(re.search(r"type 2.{0,40}by\s*\*{0,2}HANDLE", body, re.IGNORECASE | re.DOTALL) is not None,
              f"type2-recall: {name} must recall type 2 by HANDLE")
        check(re.search(r"<h> by handle", body) is not None,
              f"type2-recall: {name}'s RECALL counting line must count `<h> by handle`")
        for cue in (r"shared vocabular", r"new core module", r"thread"):
            check(re.search(cue, body, re.IGNORECASE) is not None,
                  f"type2-recall: {name} must name the change-shape trigger /{cue}/ for a type-2 handle")
    d = (plugin / "skills" / "design" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"`HANDLES: <h> recalled \| <t> traced \(command \+ result\) \| "
                    r"<x> does not apply \(reason\) \| <u> unanswered`", d) is not None,
          "type2-recall: design must emit the `HANDLES: <h> recalled | <t> traced … | <u> unanswered` line")
    check(re.search(r"`u` must be 0|`<u> unanswered`.{0,30}0", d) is not None
          and re.search(r"BLOCKS? Gate 2", d, re.IGNORECASE) is not None,
          "type2-recall: an unanswered recalled handle must BLOCK Gate 2")
    check(re.search(r"h.{0,6}must equal.{0,6}`?t \+ x`?|`h` must equal `t \+ x`", d) is not None,
          "type2-recall: design must require `h == t + x` — every recalled handle accounted for")
    check("does not apply because" in d,
          "type2-recall: design must accept the literal `does not apply because <reason>` as a legal, "
          "CLOSING answer (an always-applies gate becomes a tax and gets worked around)")
    check(re.search(r"command you ran and its actual output|command \+ result", d) is not None
          and re.search(r"is \*\*not\*\* a trace", d) is not None,
          "type2-recall: a `traced` answer must carry the command AND its output — a filled cell with no "
          "command is explicitly not a trace (adequacy, not presence)")
    check(re.search(r"`HANDLES: 0 recalled", d) is not None,
          "type2-recall: `h = 0` must close the line with zeros and add no work (no busywork on a ticket "
          "recall surfaced nothing for)")
    check(re.search(r"still advisory", d, re.IGNORECASE) is not None,
          "type2-recall: a recalled handle must stay ADVISORY — answered, never promoted into a "
          "requirement or a matrix row by recall itself")


def validate_recurring_type2_destination():
    """v1.10.0 (A2) — a type-2 claim seen on >=2 tickets may not resolve to `stays in lessons_path`:
    recording it was already the treatment. It routes to the rule book (code) or the project agent brief
    (process), or records an explicit `cannot promote: <reason>`. This REUSES the v1.6 cost-ledger
    content-completeness shape — a real value or an explicit honest marker, never the silent default —
    with the trailing count as the gate. Type 5 is explicitly exempt: all existing project facts
    legitimately stay in `lessons_path`, and sweeping them into a rule book would rot it."""
    plugin = ROOT / "plugins" / "mango"
    f = (plugin / "skills" / "finalise" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"`RECURRING-T2: <n> type-2 claim\(s\) with seen (>=|≥) 2 \| <d> routed to a destination \| "
                    r"<b> cannot promote \(reason\) \| <l> left in lessons_path`", f) is not None,
          "recurring-t2: finalise must emit the `RECURRING-T2: … | <l> left in lessons_path` counting line")
    check(re.search(r"`stays in lessons_path` is \*\*rejected\*\*|may NOT resolve to `stays in lessons_path`",
                    f) is not None,
          "recurring-t2: finalise must REJECT `stays in lessons_path` for a type-2 claim with seen >= 2")
    check(re.search(r"`l` must be 0", f) is not None
          and re.search(r"BLOCKS? finalise", f, re.IGNORECASE) is not None,
          "recurring-t2: any claim left in lessons_path must BLOCK finalise")
    check(re.search(r"blank ledger token\s+cell", f, re.IGNORECASE) is not None,
          "recurring-t2: the rule must name the v1.6 ledger content-gate shape it reuses (a real value or "
          "an explicit named reason, never the silent default) rather than inventing a parallel mechanism")
    check("cannot promote: <reason>" in f,
          "recurring-t2: finalise must offer the explicit `cannot promote: <reason>` resolution so an "
          "unset key or a falsification block SURFACES the claim instead of dropping it")
    check(re.search(r"\*\*Type 5 is untouched", f) is not None,
          "recurring-t2: finalise must state type 5 is UNTOUCHED — a project fact legitimately stays in "
          "lessons_path however often it recurs")
    check(re.search(r"seen\*{0,2}\s*once.{0,40}untouched|recurrence, not presence", f, re.IGNORECASE) is not None,
          "recurring-t2: the trigger must be RECURRENCE, not the mere presence of a type-2 claim")
    i_seen, i_left = f.find("RECURRING-T2:"), f.find("`PROMOTION:")
    check(i_seen != -1 and i_left != -1 and i_seen < i_left,
          "recurring-t2: the destination rule must be documented BEFORE the PROMOTION line it constrains")
    init = (plugin / "skills" / "init" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"`agent_brief_path`", init) is not None,
          "recurring-t2: init must write `agent_brief_path` by name (a promoted PROCESS heuristic has "
          "nowhere to go without it)")
    check(re.search(r"never omit one|Write every learning-loop destination key explicitly", init) is not None,
          "recurring-t2: init must write EVERY loop-destination key explicitly, with its default")
    example = load_json(plugin / "config" / "harness.example.json")
    if isinstance(example, dict):
        check(example.get("agent_brief_path"),
              "recurring-t2: harness.example.json must ship a non-empty `agent_brief_path` default")


def validate_finalise_claim_order():
    """v1.10.0 (A4) — the claim steps run BEFORE the outward-action list. A step at the tail of finalise
    competes with the thing the human is waiting on, and the tail is what gets dropped. Asserted
    positionally (the split/classify/falsify steps precede the outward-action enumeration in the shipped
    text) AND as an explicit directive, so a future reorder cannot silently undo it."""
    f = (ROOT / "plugins" / "mango" / "skills" / "finalise" / "SKILL.md").read_text(encoding="utf-8")
    i_claims = f.find("`CLAIMS: <c> claim(s) from <e>")
    i_falsify = f.find("`FALSIFY: <c> candidate(s) checked")
    i_outward = f.find("**List planned outward actions.**")
    i_gate = f.find("**Require explicit, separate approval per action.**")
    for label, idx in (("CLAIMS", i_claims), ("FALSIFY", i_falsify),
                       ("outward-action list", i_outward), ("final gate", i_gate)):
        check(idx != -1, f"finalise-order: cannot locate the {label} step in finalise/SKILL.md")
    if min(i_claims, i_falsify, i_outward, i_gate) != -1:
        check(i_claims < i_outward and i_falsify < i_outward,
              "finalise-order: the claim steps (split → classify → recurrence → falsify) must appear "
              "BEFORE the outward-action list — a claim step at the tail is the one that gets dropped")
        check(i_outward < i_gate,
              "finalise-order: the outward-action list must still precede the per-action approval gate")
    check(re.search(r"runs BEFORE the PR\s+body and the outward-action list", f) is not None,
          "finalise-order: finalise must STATE that the claim steps run before the PR body and the "
          "outward-action list — position alone is not a directive")
    check(re.search(r"Do not defer any part of\s+it past step 4", f) is not None
          and re.search(r"do not begin step 4", f, re.IGNORECASE) is not None,
          "finalise-order: finalise must forbid deferring any claim step past the PR-body step")


def validate_promote_skill():
    """v1.10.0 (B) — cross-ticket promotion is its own skill because its trigger is RECURRENCE ACROSS
    TICKETS, which a step at the tail of one ticket's finalise structurally cannot see. It must: propose
    only, be type-2 only, be idempotent, route by configured destination, put its counted line FIRST, hold
    the human gate as a question requiring a per-candidate answer, and depend on no host env var. The
    anti-restatement test is asserted too — a 'rule' that merely paraphrases the lesson is the way this
    skill fails while looking successful."""
    plugin = ROOT / "plugins" / "mango"
    path = plugin / "skills" / "promote" / "SKILL.md"
    if not check(path.exists(), "promote: plugins/mango/skills/promote/SKILL.md must exist"):
        return
    body = path.read_text(encoding="utf-8")
    lines = body.count("\n")
    check(lines <= 140,
          f"promote: skills/promote/SKILL.md is {lines} lines — keep it short (a long skill pushes its own "
          "tail out of attention, which is the defect it repairs)")
    check(re.search(r"^\*\*What this does NOT do\.\*\*", body, re.MULTILINE) is not None,
          "promote: the skill must state what it explicitly does NOT do, up front")
    check(re.search(r"`PROMOTE: <n> class\(es\) with recurrence >= 2 \| <p> candidate\(s\) proposed \| "
                    r"<e> already recorded \(skipped\) \| <b> blocked \(reason\) \| rules written: 0`", body) is not None,
          "promote: must emit exactly one counted line, the `PROMOTE: … | rules written: 0` form")
    check(re.search(r"rules written: 0.{0,80}non-zero value", body, re.DOTALL) is not None,
          "promote: `rules written: 0` must be falsifiable — a non-zero value before a ratify is a wrong run")
    i_count, i_gate = body.find("`PROMOTE: <n>"), body.find("## The human gate")
    i_draft = body.find("**Draft one candidate rule")
    check(i_count != -1 and i_draft != -1 and i_count < i_draft,
          "promote: the counted line must be emitted BEFORE the rule proposals — mandatory output never "
          "goes after the part the human is waiting on")
    check(re.search(r"^##\s*Emit this FIRST", body, re.MULTILINE) is not None,
          "promote: the output-first rule must be a section heading, not a buried aside")
    check(re.search(r"recurrence \*\*>= 2\*\*|recurrence\s*\*\*>= 2", body) is not None,
          "promote: the entry condition must be recurrence >= 2, not a schedule")
    check(re.search(r"`verdict: skipped \(recurrence 1\)`", body) is not None,
          "promote: recurrence 1 must propose nothing (the negative control, so this is not a tax)")
    check(re.search(r"already recorded at `?<path>:<line>`?", body) is not None,
          "promote: it must be IDEMPOTENT — a class already recorded at its destination proposes nothing")
    check(re.search(r"Check idempotency BEFORE proposing", body) is not None,
          "promote: the idempotency check must run BEFORE drafting, not after")
    check(re.search(r"whether or not it matched", body) is not None
          and re.search(r"with no command shown is not a check", body) is not None,
          "promote: the idempotency step must report its grep command AND result either way — a skipped "
          "grep and a genuine empty result otherwise produce identical output, so the check could go "
          "missing unnoticed (adequacy, not presence)")
    check(re.search(r"restatement test", body) is not None
          and re.search(r"restatement, not a rule", body) is not None,
          "promote: it must reject a candidate that merely RESTATES the lesson — a vague restatement is "
          "how this skill fails while appearing to succeed")
    check(re.search(r"traceability test", body) is not None
          and re.search(r"invented policy", body) is not None,
          "promote: every clause must quote the lesson text it came from; an unquoted clause is invented "
          "policy and is deleted")
    check(re.search(r"falsifiability test", body) is not None,
          "promote: every candidate must name what would show the rule violated")
    check(re.search(r"answer `ratify`, `reject`, or `edit", body) is not None
          and "?" in body[i_gate:i_gate + 1200],
          "promote: the human gate must be a STOP phrased as a question requiring a per-candidate answer, "
          "not a note that approval is needed")
    check(re.search(r"Silence is not an answer", body) is not None,
          "promote: silence must be explicitly not approval")
    check(re.search(r"^##\s*When NOT to run this", body, re.MULTILINE) is not None,
          "promote: the skill must carry an explicit `When NOT to run this` section")
    check(re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}", body) is None
          and re.search(r"<mango>", body) is None,
          "promote: must depend on no plugin-root resolution at all — its fields are inlined, so it runs "
          "on a host that sets no plugin env var")
    check("config.rulebook_path" in body and "config.agent_brief_path" in body,
          "promote: both configured destinations must be named (code -> rule book, process -> agent brief)")
    check(re.search(r"Never file a process heuristic in the code rule book", body) is not None,
          "promote: a PROCESS heuristic must never be filed in the code rule book")
    check(re.search(r"type-3 signal", body) is not None,
          "promote: a gap in mango itself must route to config.skill_gap_path as a type-3 signal, never "
          "into a mango file")
    check(re.search(r"PROJ-069|PROJ-072|PROJ-080", body) is not None,
          "promote: the worked example must carry real content, not placeholders")

    # Wiring: the orchestrator names it (and says it does NOT invoke it), doctor reports it, README lists it.
    solve = (plugin / "skills" / "solve" / "SKILL.md").read_text(encoding="utf-8")
    check("/mango:promote" in solve,
          "promote: solve must name `/mango:promote` as the cross-ticket pass")
    check(re.search(r"`solve` never invokes it|solve never invokes", solve) is not None,
          "promote: solve must state it does NOT invoke promote (one ticket per run; a cross-ticket pass "
          "is not a lifecycle phase)")
    fin = (plugin / "skills" / "finalise" / "SKILL.md").read_text(encoding="utf-8")
    check("/mango:promote" in fin,
          "promote: finalise must hand a cross-ticket class to `/mango:promote` rather than attempting it")
    doc = (plugin / "skills" / "doctor" / "SKILL.md").read_text(encoding="utf-8")
    check("/mango:promote" in doc,
          "promote: doctor must be aware of promote and report its prerequisites")
    check(re.search(r"promote.{0,400}lessons_path", doc, re.DOTALL) is not None,
          "promote: doctor must check `lessons_path` as promote's corpus prerequisite")
    check(re.search(r"Never ❌", doc[doc.find("/mango:promote"):]) is not None,
          "promote: doctor's promote check must never ❌ (promotion is opt-in and off the lifecycle)")


def validate_rule_first_recall():
    """v1.10.1 (A1) — a rule promoted from a lesson must become REACHABLE. `RULE SECTIONS` derived
    applicable sections from the change TYPE only, while `RECALL` keyed type-2 claims by `handle:` — two
    taxonomies with no bridge, so a promoted rule could never enter the applicable list and the lesson
    carried the constraint forever. The handle source is asserted to be ADDITIVE (the change-type
    derivation is untouched and zero recalled handles adds zero sections — the greenfield hinge), to be
    answered by ADEQUACY not presence (naming what in THIS change the rule constrains; a bare tick is not
    an answer), to record the SOURCE of each section, and to leave an unratified PROVISIONAL rule
    surfaced rather than gate-blocking as if a human had chosen it."""
    plugin = ROOT / "plugins" / "mango"
    a = (plugin / "skills" / "analysis" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"`RULE SECTIONS: <n> applicable — <k> by change-type \| <m> by recalled handle — "
                    r"§<id> \(<source>\) ✅ <what it constrains>, §<id> \(<source>\) N/A because <reason>, …`", a) is not None,
          "rule-first: analysis's RULE SECTIONS line must count both sources and name the source of each "
          "section (a reader cannot otherwise tell a change-type section from a handle-matched one)")
    check(re.search(r"[Bb]y change TYPE", a) is not None
          and re.search(r"[Bb]y a RECALLED HANDLE", a) is not None,
          "rule-first: analysis step 11 must carry BOTH sources explicitly (change type AND recalled handle)")
    check(re.search(r"union", a, re.IGNORECASE) is not None
          and re.search(r"additive, never a replacement", a) is not None,
          "rule-first: the handle source must be ADDITIVE — the union of the two, never a replacement for "
          "the change-type derivation")
    check(re.search(r"`<h> = 0` recalled handles adds exactly zero sections", a) is not None,
          "rule-first: zero recalled handles must add zero sections — without this stated, the new source "
          "becomes a tax on a project that has learned nothing yet (the greenfield hinge)")
    check(re.search(r"ADEQUACY, not presence", a) is not None,
          "rule-first: answering a section must be stated as adequacy, not presence")
    check(re.search(r"naming what in \*this\*\s*\n?\s*change the rule constrains", a) is not None,
          "rule-first: a section is answered by NAMING what in this change the rule constrains — the "
          "half three previous designs got wrong was accepting the field's presence")
    check(re.search(r"bare `✅` with nothing named", a) is not None
          and re.search(r"is \*\*not an\s*\n?answer\*\*|is \*\*not an answer\*\*", a) is not None,
          "rule-first: a bare tick with nothing named must be explicitly NOT an answer, and a finding")
    check(re.search(r"handles \*\*verbatim from the `RECALL:` line\*\*", a) is not None,
          "rule-first: the handle list must be taken verbatim from the RECALL line — never re-derived, "
          "never a parallel recall mechanism")
    check(re.search(r"may NOT gate-block as if it were codified", a) is not None,
          "rule-first: an unratified PROVISIONAL section must not gate-block as a codified rule does")
    check(re.search(r"Ratified rules block;\s*\n?\s*provisional ones surface", a) is not None,
          "rule-first: the provisional/ratified split must be stated as a rule, not implied")
    check(re.search(r"never\*{0,2}\s*a Gate-1\s*\n?block on its own|never\*{0,2}\s*\n?block on its own", a) is not None,
          "rule-first: an unsatisfied PROVISIONAL rule must route to codify's ratify flow rather than "
          "blocking Gate 1 on its own")
    check(re.search(r"applicable \*\*by change type or by a\s*\n?recalled handle\*\*", a) is not None,
          "rule-first: analysis's Gate-1 self-audit must cover BOTH sources — a step the self-audit does "
          "not name is the step that silently stops happening")

    # The mirrors must not drift: the always-loaded core and the working-doc template both carry the line.
    core = principles_text()
    check(re.search(r"by recalled handle", core) is not None
          and re.search(r"`0` recalled handles adds `0` sections", core) is not None,
          "rule-first: PRINCIPLES must carry the handle source and its zero case (the core is what an "
          "agent reads when the skill's own step is summarised)")
    check(re.search(r"never gate-blocks as if it were codified", core) is not None,
          "rule-first: PRINCIPLES must state that a PROVISIONAL section never gate-blocks as codified")
    tpl = (plugin / "templates" / "ticket.md").read_text(encoding="utf-8")
    check(re.search(r"<m> by recalled handle", tpl) is not None,
          "rule-first: templates/ticket.md's RULE SECTIONS slot must carry the same two-source line — a "
          "template that asks for the old shape is what the working doc actually records")


def validate_quick_reads():
    """v1.10.1 (A2) — a directly-invoked `/mango:quick` used to skip `refine`/`analysis` entirely, so it
    WROTE lessons at finalise and never READ one: a one-way contributor to a lesson file that only grows.
    The lite lane must run the advisory recall and the rule-section coverage, REUSING those mechanisms
    rather than inventing parallel ones — and must stay lite (no challenger, matrix, fan-out or baseline),
    because the cheapness is the whole reason the lane exists."""
    q = (ROOT / "plugins" / "mango" / "skills" / "quick" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"`RECALL: <n> claim\(s\) surfaced \| <s> by symbol \| <h> by handle \| <a> by area \| "
                    r"<f> by finding \| <r> retired skipped — advisory \(blocks nothing\)`", q) is not None,
          "quick-reads: quick must emit the same RECALL counting line refine/analysis emit, verbatim")
    check(re.search(r"`RULE SECTIONS: <n> applicable — <k> by change-type \| <m> by recalled handle", q) is not None,
          "quick-reads: quick must emit the two-source RULE SECTIONS line")
    check(re.search(r"do \*\*not\*\* invent a\s*\n?\s*parallel one", q) is not None
          or re.search(r"do \*\*not\*\* invent a parallel one", q) is not None,
          "quick-reads: both reads must REUSE refine's recall and analysis step 11 — a parallel mechanism "
          "is how a writer and a reader drift apart and recall silently misses")
    check(re.search(r"`analysis` step 11", q) is not None and "refine`'s advisory recall" in q,
          "quick-reads: quick must name the two mechanisms it reuses by their source phase")
    check(re.search(r"invoked\s*\n?\s*\*\*directly\*\* as `/mango:quick <KEY>`", q) is not None,
          "quick-reads: quick must name the DIRECT invocation as the route that used to bypass the reads")
    check(re.search(r"writes lessons at `finalise` and never reads one", q) is not None,
          "quick-reads: the bypass must be stated as the one-way loop it was, not left implicit")
    check(re.search(r"carry them forward verbatim", q) is not None,
          "quick-reads: on the routed path the lines analysis already emitted are carried forward — the "
          "lite lane must not re-run a read solve already paid for")
    check(re.search(r"Both lines close with zeros and add no step", q) is not None,
          "quick-reads: both lines must close with zeros on an empty corpus (greenfield: the lane may not "
          "acquire a step on a project that has learned nothing)")
    check(re.search(r"no challenger, no requirements matrix, no fan-out, no baseline capture", q) is not None,
          "quick-reads: the lane must still explicitly skip the challenger, matrix, fan-out and baseline — "
          "the lite lane's cheapness is the point of it existing")
    lines = q.count("\n")
    check(lines <= 95,
          f"quick-reads: skills/quick/SKILL.md is {lines} lines — the lite lane may not grow into the full "
          "one; if it must, that is a stop-and-report, not a quiet expansion")


def validate_claim_retirement():
    """v1.10.1 (A3) — promotion is a COPY, not a hand-off: with no retirement reason for `the rule now
    exists`, a promoted claim is recalled forever beside the inert rule it produced and the lesson file
    only grows. `retired: promoted to <rule-ID>` closes it. The two teeth: the retirement is OFFERED and
    applied only on a human's answer (this loop has no auto-retire and this must not become the first
    one), and the ORDERING is binding — retiring before A1's bridge exists REMOVES coverage."""
    plugin = ROOT / "plugins" / "mango"
    tpl = (plugin / "templates" / "claim-record.md").read_text(encoding="utf-8")
    check("promoted to <rule-ID>" in tpl,
          "claim-retire: the claim record must recognise `retired: promoted to <rule-ID>` as a retirement "
          "reason (without one, a promoted claim is recalled forever)")
    check(re.search(r"the human's per-claim answer is what applies it", tpl, re.IGNORECASE) is not None,
          "claim-retire: only the human's per-claim answer may apply the retirement")
    check(re.search(r"nothing here auto-retires", tpl, re.IGNORECASE) is not None,
          "claim-retire: the template must state there is no auto-retire")
    check(re.search(r"\*\*Binding order:\*\*", tpl) is not None
          and re.search(r"Retiring the claim \*\*before\*\* that bridge exists \*\*removes\*\* coverage", tpl) is not None,
          "claim-retire: the A1-before-A3 ordering must be stated IN the shipped text, so a later edit "
          "cannot reverse the sequence and silently remove coverage")
    check(re.search(r"Promotion is a \*\*copy\*\*", tpl) is not None,
          "claim-retire: the template must say promotion is a copy — that is why retirement is needed")

    p = (plugin / "skills" / "promote" / "SKILL.md").read_text(encoding="utf-8")
    check(re.search(r"^##\s*After a ratify — OFFER to retire", p, re.MULTILINE) is not None,
          "claim-retire: promote must carry the post-ratify retirement offer as its own section")
    check(re.search(r"`RETIRE: <o> offered \| <a> retired on the human's answer \| <s> declined/unanswered \| "
                    r"records deleted: 0`", p) is not None,
          "claim-retire: promote must report the retirement as a counted line, including the falsifiable "
          "`records deleted: 0` (retirement is never deletion)")
    check(re.search(r"there is no auto-retire in this loop and this must not become the first one", p) is not None,
          "claim-retire: promote must forbid auto-retiring — this is the one place it could creep in")
    check(re.search(r"Answer per\s*\n?> claim — I change nothing until you answer", p) is not None,
          "claim-retire: the offer must be a question requiring a per-claim answer, with nothing changed "
          "until it is answered")
    check(re.search(r"Retiring \*\*never deletes\*\*", p) is not None
          and re.search(r"recall already skips it", p) is not None,
          "claim-retire: the record must stay (history is never removed) and promote must REUSE recall's "
          "existing retired-claim skip rather than inventing one")
    check(re.search(r"\*\*Binding order:\*\*", p) is not None
          and re.search(r"retiring first \*\*removes\*\* coverage", p) is not None,
          "claim-retire: promote must state the binding order — A1's bridge before A3's retirement")
    check(re.search(r"carrying the class's \*\*handle slug\*\*", p) is not None,
          "claim-retire: the ratified rule must carry the class handle, or A1 can never make it "
          "applicable and the retirement would remove coverage instead of moving it")


def validate_plugin_root_tiebreak():
    """v1.10.1 (B1) — step 3 of the resolution order is a read-only search, and in the field it returned
    EIGHT candidate directories with `find` order putting 1.8.0 first: a host that sets no plugin-root
    variable silently loaded a two-minor-version-old contract while doctor printed the newer number. The
    tie-break must be by HIGHEST MANIFEST VERSION, compared as semver — not find order and not a string
    sort (which puts 1.8.0 above 1.10.0) — and the candidate count must be reported."""
    plugin = ROOT / "plugins" / "mango"
    core = (plugin / "PRINCIPLES.md").read_text(encoding="utf-8")
    check(re.search(r"highest `version`", core) is not None,
          "plugin-root: the order must select the candidate with the highest manifest version")
    check(re.search(r"compared\s*\n?\s*as \*\*semver\*\*", core) is not None,
          "plugin-root: the comparison must be stated as semver, not left to the reader")
    check(re.search(r"`1\.10\.0` > `1\.8\.0`", core) is not None,
          "plugin-root: the order must show the comparison that a string sort gets wrong")
    check(re.search(r"never\*{0,2}\s*a lexicographic string sort", core) is not None,
          "plugin-root: a lexicographic string sort must be explicitly rejected (it puts 1.8.0 above 1.10.0)")
    check(re.search(r"\*\*never\*\* the first result the\s*\n?\s*search happened to return", core) is not None,
          "plugin-root: find order must be explicitly rejected as the selector")
    check(re.search(r"`PLUGIN ROOT: <n> candidate\(s\) found — using <path> \(version <x\.y\.z>\)`", core) is not None,
          "plugin-root: the candidate count and the chosen path must be REPORTED — the count is part of "
          "the answer, since silently taking one of eight is exactly the failure")
    check(re.search(r"a field host returned \*\*eight\*\*", core) is not None,
          "plugin-root: the order must record that multiple candidates is the normal case, not a corner")
    # Every skill's inline `<mango>` definition is the text that is operative AT resolution time — the
    # core cannot be read before the root is resolved, so the tie-break must live in the header too.
    for path in sorted(plugin.glob("skills/*/SKILL.md")):
        if path.parent.name == "promote":   # deliberately resolves no plugin path (validate_promote_skill)
            continue
        rel = path.relative_to(ROOT)
        body = path.read_text(encoding="utf-8")
        check(re.search(r"more than one hit → take the HIGHEST `version` in its `plugin\.json`", body) is not None,
              f"plugin-root: {rel}'s `<mango>` definition must carry the multi-candidate tie-break — the "
              "core cannot be read before the root is resolved, so the header is the operative text")
        check(re.search(r"semver compare, never `find` order, never a lexicographic sort", body) is not None,
              f"plugin-root: {rel}'s tie-break must reject both find order and a string sort")
        check(re.search(r"report the candidate count", body) is not None,
              f"plugin-root: {rel} must report how many candidates the search returned")


def validate_challenger_pr_body():
    """v1.10.1 (B2) — field evidence: the challenger ran `gh pr view` during a ticket-blind review. The
    brief forbade the working doc, design, matrix and rationale but said NOTHING about the PR body, which
    routinely restates the design and the requirements — so reading it launders the authored design back
    into the check that exists to be independent of it. The prohibition must name the PR body AND the
    commands that fetch it, and must keep the existing honesty note rather than proceeding quietly."""
    c = (ROOT / "plugins" / "mango" / "agents" / "challenger.md").read_text(encoding="utf-8")
    check(re.search(r"The PR body is authored context and is forbidden while you are challenging", c) is not None,
          "challenger-pr: the PR body must be named as forbidden while challenging")
    check(re.search(r"`gh pr view`", c) is not None,
          "challenger-pr: `gh pr view` must be named — the field failure was the command, not the concept")
    check(re.search(r"or any equivalent on another host", c) is not None,
          "challenger-pr: the prohibition must be host-neutral, not a list of one tool's commands")
    check(re.search(r"a PR description,\s*\n?a PR comment thread, or a review conversation", c) is not None,
          "challenger-pr: PR comments and review conversations must be forbidden too — they restate the "
          "design exactly as the body does")
    check(re.search(r"commit messages\* in that range are part of the diff and are allowed", c) is not None,
          "challenger-pr: what IS allowed must be stated, or the constraint over-reads into the diff the "
          "challenger exists to inspect")
    check(re.search(r"`\.work\.md`/\*\*the PR body\*\*", c) is not None,
          "challenger-pr: the honesty note must list the PR body among the inputs whose presence means "
          "independence has been compromised")
    check(re.search(r"independence has been compromised.{0,120}name what leaked", c, re.DOTALL) is not None,
          "challenger-pr: on a leak the challenger must SAY SO and name what leaked, never proceed quietly")


def validate_refine_selfcheck_contiguous():
    """v1.10.1 (B3) — `refine`'s hand-off self-check had a dangling `every surfaced` left behind when the
    v1.9.0 recall clause was inserted mid-sentence: it read as a lost directive. Git history shows nothing
    was lost (the v1.8.0 text ran `every surfaced` / `decision was classified` across a line break), so the
    orphan is removed and the clause must stay CONTIGUOUS — this check fails if a future insertion splits
    it again."""
    r = (ROOT / "plugins" / "mango" / "skills" / "refine" / "SKILL.md").read_text(encoding="utf-8")
    check("`PREMISE FALSIFIED`); every surfaced\n" not in r,
          "refine-selfcheck: the orphaned `every surfaced` fragment is back — an insertion split the "
          "clause again and it now reads as a lost directive")
    occurrences = r.count("every surfaced")
    check(occurrences == 1,
          f"refine-selfcheck: `every surfaced` appears {occurrences} times — exactly one, joined to its "
          "own clause, or the sentence has been split again")
    check(re.search(r"every surfaced\ndecision was classified want-decision/how-decision", r) is not None,
          "refine-selfcheck: `every surfaced decision was classified …` must read as one contiguous clause")
    check(re.search(r"type 1 by symbol, \*\*type 2 by handle\*\*, type 5 by area", r) is not None,
          "refine-selfcheck: the recall self-check must enumerate type 2 by handle alongside the other "
          "recall keys — the type the rule-first path depends on may not be the one it omits")


def validate_autorun_gates():
    """v1.11.0 (A) — `autorun` runs the EXISTING lifecycle unattended and stops at the PR.

    Two properties must survive every future edit. First, no gate is removed: the skill names each of
    Gates 0-4 and the artifact that closes it, and it reuses the shipped counted lines rather than
    inventing a parallel condition. Second, the HARNESS decides — an agent that reads its own counted
    line and declares it satisfied reproduces the adherence defect this lane works around, so the skill
    must say that a line failing to parse against the shipped grammar does NOT close its gate, and that
    such a line is never repaired by re-typing it."""
    body = skill_text("autorun")
    if not check(bool(body), "autorun: skills/autorun/ is missing or unreadable"):
        return
    for token, why in (
        (r"CLARIFICATION:", "Gate 0's counted line"),
        (r"SECTIONS", "Gate 1's section-coverage count"),
        (r"RULE SECTIONS", "Gate 1's rule-section coverage"),
        (r"BASELINE", "Gate 1's baseline capture"),
        (r"HANDLES:", "Gate 2's handle count"),
        (r"verification plan", "Gate 2's layer-match plan"),
        (r"verification sweep", "Gate 3's sweep"),
        (r"diff ⊆ approved list", "Gate 3's scope check"),
        (r"LGTM", "Gate 4's reviewer verdict"),
    ):
        check(re.search(token, body) is not None,
              f"autorun: the gate table must name {why} (/{token}/) — gates close on the artifacts the "
              "shipped phases already emit, and autorun invents none of them")
    check(re.search(r"does not reimplement any phase|not reimplement", body, re.IGNORECASE) is not None,
          "autorun: must state it does not reimplement the phases — it invokes them")
    check(re.search(r"harness (reads|decides)|Do not announce that a gate passed", body, re.IGNORECASE)
          is not None,
          "autorun: the harness must decide a gate; the agent may not announce that one passed")
    check(re.search(r"gate does not close", body) is not None,
          "autorun: a counted line that does not parse against the shipped grammar must NOT close its gate")
    check(re.search(r"[Nn]ever repair a counted line by re-typing", body) is not None,
          "autorun: a non-parsing counted line must be reported, never rewritten into the correct form")
    check(re.search(r"no auto-?merge|There is no auto-merge", body, re.IGNORECASE) is not None,
          "autorun: must state there is no auto-merge — the run stops when the PR exists")
    check(re.search(r"j > 0.{0,40}stops|`j > 0` stops", body, re.DOTALL) is not None,
          "autorun: `j > 0` must stop the run — a clarification for human decision is not guessed at 03:00")
    check(re.search(r"[Ss]topping is not dying", body) is not None,
          "autorun: stopping must finish every unaffected part and report what is missing")
    for token in (r"credentials or auth", r"force-push", r"product decision", r"three honest attempts"):
        check(re.search(token, body, re.IGNORECASE) is not None,
              f"autorun: the abort list must carry /{token}/")
    check(re.search(r"handover", body, re.IGNORECASE) is not None
          and re.search(r"push the (feature )?branch", body, re.IGNORECASE) is not None
          and re.search(r"open the PR", body, re.IGNORECASE) is not None,
          "autorun: the handover authorisation must name exactly the two outward actions it covers")
    check(re.search(r"[Ss]ilence is never that authorisation|Silence is never approval", body) is not None,
          "autorun: silence may never stand in for the handover authorisation")
    # v1.12.0 (B) — the handover authorisation has a SLOT in the contract, and its absence fails the parse.
    check(re.search(r"handover-authorisation", body) is not None,
          "autorun: must record the handover authorisation in the RUN CONTRACT's `handover-authorisation` "
          "header field (B — the contract must have a slot for the authorisation the skill demands)")
    check(re.search(r"empty or absent does not parse|does not parse.{0,40}run does not start|"
                    r"run must not begin without", body, re.IGNORECASE | re.DOTALL) is not None,
          "autorun: must state a contract missing/empty handover-authorisation does not parse and the "
          "run does not start")
    # v1.12.0 (C) — an unresolved refine want-decision reaches the `j` tally autorun stops on.
    check(re.search(r"want-decision", body, re.IGNORECASE) is not None
          and re.search(r"counts? toward `?j`?|includes? .{0,40}want-decision|include.{0,30}unresolved",
                        body, re.IGNORECASE) is not None,
          "autorun: an unresolved refine want-decision must count toward the `j` tally Gate 0 stops on (C)")
    check(re.search(r"self-skip", body, re.IGNORECASE) is not None
          and re.search(r"leaves `?j`? (untouched|unaffected)|`?j`? untouched|preserv", body, re.IGNORECASE)
          is not None,
          "autorun: a fully-locked ticket refine self-skipped on must leave `j` untouched — the self-skip "
          "is preserved (C, the negative control)")
    check(re.search(r"never.{0,30}silent.{0,20}ASSUMED|not.{0,20}silently adopt|not silently.{0,20}assum",
                    body, re.IGNORECASE) is not None,
          "autorun: an unanswered want-decision must not become a silent ASSUMED shipping a PR (C)")
    # v1.12.0 (D) — could-not-run is a distinct third state in the RECONCILE grammar, never HOLDING.
    check(re.search(r"could-not-run", body) is not None,
          "autorun: the RECONCILE grammar must carry the could-not-run third state (D)")
    check(re.search(r"cannot run never reports holding|cannot run.{0,30}never.{0,20}hold|"
                    r"never reports? holding", body, re.IGNORECASE | re.DOTALL) is not None,
          "autorun: must state a check that cannot run never reports holding (D)")


def validate_no_challenger_flag():
    """v1.11.0 (B) — `--no-challenger` on BOTH `solve` and `autorun`, defaulting to the challenger
    RUNNING, and routed through the ONE challenger-dispatch decision in `review` rather than a parallel
    one. Under `autorun` a disabled challenger is line one of DISCLOSURE: the operator typed the flag
    at 23:00 and reads the PR at 08:00, so a clean result is uninterpretable without it."""
    review = skill_text("review")
    solve = skill_text("solve")
    autorun = skill_text("autorun")
    check(re.search(r"single.{0,30}challenger-dispatch decision", review, re.IGNORECASE) is not None,
          "no-challenger: review must declare itself the SINGLE challenger-dispatch decision")
    check(re.search(r"challenger runs by DEFAULT", review) is not None,
          "no-challenger: review must state the challenger runs by DEFAULT")
    for name, body in (("solve", solve), ("autorun", autorun), ("review", review)):
        check("--no-challenger" in body,
              f"no-challenger: skills/{name}/ must name the `--no-challenger` argument")
    check(re.search(r"do not build a second one|adds no parallel one|none of them builds a parallel",
                    solve + autorun, re.IGNORECASE) is not None,
          "no-challenger: solve/autorun must route the flag to review, never build a second dispatch "
          "decision")
    check(re.search(r"line one of `DISCLOSURE`|FIRST LINE of `DISCLOSURE`", autorun + review) is not None,
          "no-challenger: under autorun a waived challenger must be line ONE of DISCLOSURE")
    check(re.search(r"clean \(reviewer only — CHALLENGER: OFF\)", review) is not None,
          "no-challenger: a challenger-less clean verdict must be reported as reviewer-only, never as "
          "a bare clean")
    check(re.search(r"not satisfied — it is ABSENT|is not satisfied.{0,20}ABSENT", review) is not None,
          "no-challenger: with the challenger off, 'every requirement met' is ABSENT, not a criterion met")
    check(re.search(r"deliberate decision recorded as an argument", review) is not None,
          "no-challenger: waiving must be recorded as an argument, not remembered as an instruction")


def validate_envelope_scripts():
    """v1.11.0 (C, D) — the three envelope scripts and their invariants.

    They are built as scripts with their own tests because the code that decides whether a run may
    start is exactly where a silent defect is unrecoverable at 3am. The invariants asserted here are
    the ones a later edit could quietly relax: the mandatory force-case grammar fields, the three floor
    conditions the agent may not author, the refusal of a content grep and of an ancestry predicate in
    the tree comparison, and a degradation ladder that never reaches the review seat or the envelope."""
    scripts = ROOT / "plugins" / "mango" / "scripts"
    for name in ("run_contract.py", "reconcile.py", "budget.py"):
        check((scripts / name).exists(),
              f"envelope: plugins/mango/scripts/{name} must ship inside the plugin")
    suite = ROOT / "tests" / "envelope" / "test_envelope.py"
    if not check(suite.exists(), "envelope: tests/envelope/test_envelope.py must exist"):
        return
    rc = (scripts / "run_contract.py").read_text(encoding="utf-8")
    rec = (scripts / "reconcile.py").read_text(encoding="utf-8")
    bud = (scripts / "budget.py").read_text(encoding="utf-8")

    # v1.14.0 (B) — the forced-case positive control is RETIRED, and may not creep back. Three field
    # runs reported FORCE-UNPROVEN on EVERY condition: the floor's forced cases are literal true/false
    # that cannot mutate real state, and genuinely forcing them would need destructive acts an
    # unattended run may never perform. The checks below are the removal's teeth — a later edit
    # re-adding the fields, the flag or the counted line fails here.
    check(re.search(r'"force-broken", "force-holding"\]', rc) is None,
          "envelope (B): force-broken/force-holding are RETIRED — they must not be CONDITION grammar "
          "fields again; nothing consumes them and a field nothing consumes reads as a live requirement")
    check(re.search(r'RETIRED_CONDITION_KEYS', rc) is not None,
          "envelope (B): run_contract must name the retired condition fields explicitly, so a contract "
          "carrying one is REJECTED with a named reason rather than tolerated and silently ignored")
    check(re.search(r"is a RETIRED field", rc) is not None,
          "envelope (B): a contract carrying `force-broken`/`force-holding` must be rejected with a "
          "message naming the retirement — consistently rejected, never quietly ignored")
    check(re.search(r"def prove_one", rec) is None
          and re.search(r'prove\s*=\s*"--prove" in args', rec) is None,
          "envelope (B): reconcile must carry no forced-case machinery — `prove_one` and the `--prove` "
          "wiring are removed, not left inert")
    check(re.search(r"--prove was RETIRED", rec) is not None,
          "envelope (B): `--prove` must be REFUSED with a named reason if passed, never silently ignored")
    check(re.search(r"shown BROKEN when forced", rec) is None,
          "envelope (B): the `proven` counted line goes with the control that fed it — a counted line "
          "reporting a control that no longer runs is exactly the ceremony v1.13.0 exists to end")
    check(re.search(r"MUTATES NOTHING", rec) is not None
          and re.search(r"NOTHING REMAINING HERE MUTATES\s*\n?GIT STATE", rec) is not None,
          "envelope (B): reconcile must state that no remaining code path mutates git state — the "
          "forced cases were the only ones that ever tried, and one left a remote ref repointed")
    for mutating in (r"git checkout", r"git commit", r"git push", r"git reset", r"git update-ref",
                     r"git branch\s+-", r"git switch"):
        check(re.search(rf"sh\([^)]*{mutating}", rc + rec) is None,
              f"envelope (B): no shipped code path in the envelope scripts may hand /{mutating}/ to the "
              f"shell — the scripts run each condition's read-only `check` and nothing else")
    for cid in ("PR-EXISTS", "TREE-COMPARISON", "LOCAL-HEAD-PUSHED"):
        check(re.search(rf'"{cid}"', rc) is not None,
              f"envelope: the fixed floor must ship {cid} — the agent may not author it")
    check(re.search(r"may not drop it", rc) is not None,
          "envelope: a dropped floor condition must fail the parse")
    check(re.search(r"never a content grep|not grep for content", rc) is not None,
          "envelope: TREE-COMPARISON must refuse a content grep — a post-merge correction is unnamed at t0")
    check(re.search(r"--is-ancestor", rc) is not None and re.search(r"false-red", rc) is not None,
          "envelope: TREE-COMPARISON must refuse an ancestry predicate (a false-red under squash)")
    check(re.search(r"--verify", rc) is not None,
          "envelope: LOCAL-HEAD-PUSHED must require `rev-parse --verify` — two failed lookups otherwise "
          "compare empty to empty and report HOLDING")
    check(re.search(r"guarantees the grammar, not the\s+facts", rc) is not None,
          "envelope: the contract must state its guarantee is well-formed and consistent, never true")

    check(re.search(r"--first-parent", rec) is not None,
          "envelope: merge-strategy detection must read recent first-parent topology")
    check(re.search(r"[Nn]ever the host's allowed-strategy flags|never the API flags", rec) is not None,
          "envelope: merge-strategy must never read the host's allowed-strategy flags")
    check(re.search(r"whole-history merge count", rec) is not None,
          "envelope: merge-strategy must state why a whole-history count is the wrong tool")
    check(re.search(r"narrows the judgement", rec) is not None,
          "envelope: the merge-strategy verdict must say it narrows the judgement rather than removing it")
    check(re.search(r"FORCE-UNPROVEN", rec) is not None,
          "envelope: the retirement must record what was measured — every forced case reported "
          "FORCE-UNPROVEN across three field runs, which is why the control is gone")
    check(re.search(r"conditions: \{declared\} declared", rec) is not None,
          "envelope: RECONCILE must emit its counted line in the shipped grammar")
    check(re.search(r"The `t0` run is KEPT", rec) is not None,
          "envelope (B): the t0 run is the part that earned its claim and must be preserved explicitly")
    check(re.search(r"phase == \"t0\" and state == HOLDING", rec) is not None,
          "envelope: a condition reporting HOLDING at t0 must be struck — it describes something else")

    check(re.search(r'"1-narrow-main-loop"', bud) is not None,
          "envelope: the ladder must start at the main loop — the ~90% term, not a subagent")
    check(re.search(r'"3b-reviewer-to-native-code-review"', bud) is not None,
          "envelope: the ladder must degrade the review seat in steps, ending at the native command")
    check(re.search(r"does not read `\.harness\.json`", bud) is not None,
          "envelope: the native step must be marked as NOT grounded in the project rule book")
    check(re.search(r"NEVER = \[", bud) is not None
          and re.search(r"review seat", bud) is not None
          and re.search(r"the envelope", bud) is not None,
          "envelope: the review seat and the envelope must be named as never degraded, at any budget")
    check(re.search(r"nothing invented, nothing blocked", bud) is not None,
          "envelope: no ledger history must yield `unknown` — never a blocked run and never a made-up number")
    check(re.search(r"PROXY, not a measurement", bud) is not None,
          "envelope: a call-count ceiling must be named a proxy, not a measurement")

    # v1.12.0 (B) — the run contract has a slot for the handover authorisation, and an empty one is
    # refused. Its absence must fail the parse: the run must not start without the authorisation it claims.
    check(re.search(r'"handover-authorisation"', rc) is not None,
          "envelope (B): HEADER_KEYS must carry `handover-authorisation` — the contract must have a slot "
          "for the two-action authorisation autorun demands, and a missing header key fails the parse")
    check(re.search(r"handover-authorisation.{0,40}(is )?empty", rc, re.DOTALL) is not None,
          "envelope (B): validate must refuse an EMPTY handover-authorisation — a present-but-blank slot "
          "is not the authorisation, and the run must not start without it")

    # v1.12.0 (D) — reconcile names an EXPLICIT shell and treats a missing shell as a third state.
    check(re.search(r'SHELL = "bash"', rc) is not None,
          "envelope (D): run_contract must name its shell explicitly (`SHELL = \"bash\"`), never leave the "
          "choice to the host (`/bin/sh` = dash on Debian, cmd.exe on Windows)")
    check(re.search(r"subprocess\.run\(\s*command\s*,\s*shell=True", rc) is None,
          "envelope (D): run_contract must not use `subprocess.run(command, shell=True, …)` — that hands "
          "the shell choice to the host")
    check(re.search(r"\[shell,\s*\"-c\",\s*command\]", rc) is not None,
          "envelope (D): run_contract must invoke the resolved shell as `[shell, \"-c\", command]`")
    check(re.search(r"COULD_NOT_RUN|could-not-run", rec) is not None,
          "envelope (D): reconcile must carry the could-not-run third state")
    check(re.search(r"never HOLDING|never.{0,20}holding|cannot run.{0,30}holding", rec, re.IGNORECASE)
          is not None,
          "envelope (D): a check that cannot run must never report HOLDING")
    check(re.search(r"could-not-run", rec) is not None
          and re.search(r"conditions: \{declared\} declared", rec) is not None
          and re.search(r"\{could_not_run\} could-not-run", rec) is not None,
          "envelope (D): the RECONCILE conditions line must count could-not-run on its own axis")
    check(re.search(r"COULD-NOT-RUN at t0", rec) is not None,
          "envelope (D): a could-not-run at t0 must strike the run — a precondition that cannot be "
          "verified is not a green light")

    # v1.21.0 — the floor checks are GENERATED, and TREE-COMPARISON waits for the merge. Twelve
    # golden-e2e contracts authored TREE-COMPARISON two ways under one id: base-vs-branch (BROKEN at
    # every pre-merge close) and remote-vs-local (a false HOLDING on a correction pushed after merge).
    check(re.search(r"def tree_check\(", rc) is not None and re.search(r"def head_check\(", rc) is not None,
          "envelope (1.21.0): run_contract must render TREE-COMPARISON and LOCAL-HEAD-PUSHED itself")
    check(re.search(r"check_generated\(header, conditions\)", rc) is not None,
          "envelope (1.21.0): validate must refuse a floor check that is not the generated one")
    check(re.search(r"GENERATED, not authored", rc) is not None,
          "envelope (1.21.0): an authored floor check must be refused with a named reason, never "
          "silently corrected")
    check(re.search(r"BASE_RE = re\.compile", rc) is not None and re.search(r"def derive_base\(", rc) is not None,
          "envelope (1.21.0): `base` must carry the `<branch>@<sha>` grammar, its sha derived by command")
    check(re.search(r'\{remote\}/\{base_branch\} \{remote\}/\{branch\}', rc) is not None,
          "envelope (1.21.0): TREE-COMPARISON compares the REMOTE's base to the REMOTE's branch — the "
          "remote-vs-local form is a false HOLDING on a correction pushed after merge")
    check(re.search(r'\{pending\} pending-merge', rec) is not None,
          "envelope (1.21.0): the RECONCILE conditions line must count pending-merge on its own axis")
    check(re.search(r'PHASES = \("t0", "close", "post-merge"\)', rec) is not None,
          "envelope (1.21.0): reconcile must carry the post-merge phase, and refuse an unknown phase")
    check(re.search(r'phase == "close" and cond\["id"\] == POST_MERGE_ONLY', rec) is not None
          and re.search(r'POST_MERGE_ONLY = "TREE-COMPARISON"', rec) is not None,
          "envelope (1.21.0): at close TREE-COMPARISON must be counted pending-merge, never run as a "
          "routine BROKEN and never reported holding")
    check(re.search(r"POST-MERGE: TREE-COMPARISON is NOT verified", rc) is not None,
          "envelope (1.21.0): the DISCLOSURE seed must name the post-merge command")
    autorun = skill_text("autorun")
    check(re.search(r"<w> pending-merge", autorun) is not None,
          "autorun (1.21.0): the RECONCILE counted line must carry the pending-merge axis")
    check(re.search(r"no `check:` in the spec", autorun) is not None
          and re.search(r"Never\s+re-type a generated check", autorun) is not None,
          "autorun (1.21.0): the floor's TREE-COMPARISON and LOCAL-HEAD-PUSHED checks are generated — "
          "the skill must forbid authoring them")
    check(re.search(r"CHANGED_PATHS=", autorun) is not None,
          "autorun (1.21.0): Gate 2 must bind CHANGED_PATHS to the approved change list")
    check(re.search(r"do not run\s+`--phase post-merge` yourself", autorun) is not None,
          "autorun (1.21.0): the post-merge check is the human's, after the human's merge")
    judge = (ROOT / "tests" / "e2e" / "assert_run.py").read_text(encoding="utf-8")
    check(re.search(r'"--phase", "post-merge"', judge) is not None,
          "e2e (1.21.0): the judge must re-run RECONCILE at post-merge after its simulated squash")

    # v1.30.0 — TREE-COMPARISON survives the merge strategy. N4: after squash merges a fleet's
    # post-merge RECONCILE read BROKEN on correct runs (the default branch moved over the same files; a
    # stacked ticket compared against its stack base) and every condition was re-derived by hand.
    tree_src = re.search(r"def tree_check\(.*?\n(?=def )", rc, re.S)
    tree_src = tree_src.group(0) if tree_src else ""
    check(re.search(r"git merge-tree --write-tree", tree_src) is not None
          and re.search(r'git diff --quiet "\{h\}" \{remote\}/\{branch\} -- \{paths\}', tree_src) is not None,
          "envelope (1.30.0): TREE-COMPARISON must check both predicates — the merge commit carries the "
          "merged head (a re-merge changes nothing), and the merged head equals the REMOTE's branch over "
          "the change list (an added or a reverted change after the merge both differ)")
    check(re.search(r"\{remote\}/\{base_branch\}", tree_src) is None,
          "envelope (1.30.0): the generated TREE-COMPARISON must not compare the default branch or a stack "
          "base — both read BROKEN on a correct run after a squash")
    check(re.search(r'"TREE-COMPARISON": tree_check\(branch, remote\)', rc) is not None
          and re.search(r"def legacy_tree_check\(", rc) is not None,
          "envelope (1.30.0): write renders the 1.30.0 spelling; the pre-1.30.0 one is only accepted, "
          "exactly, so a contract written before the upgrade can still be reconciled")
    check(re.search(r"def read_pr\(", rec) is not None and re.search(r'"MERGED"', rec) is not None
          and re.search(r"no --pr given", rec) is not None
          and re.search(r"COULD_NOT_RUN, \(", rec) is not None,
          "envelope (1.30.0): post-merge reads the PR host's view (--pr); without it TREE-COMPARISON is "
          "could-not-run, never holding, and an unmerged PR is BROKEN")
    check(re.search(r"--pr is read at --phase post-merge only", rec) is not None,
          "envelope (1.30.0): --pr is refused outside post-merge")
    check(re.search(r"--pr <pr\.json>", rc) is not None,
          "envelope (1.30.0): the DISCLOSURE seed's post-merge command must pass --pr")
    check(re.search(r"--phase post-merge --pr <file>", autorun) is not None,
          "autorun (1.30.0): the post-merge command the skill carries must pass the PR host's view")
    check(re.search(r'"--pr", str\(pr_view\)', judge) is not None,
          "e2e (1.30.0): the judge must hand reconcile the PR host's view of its simulated merge")


def validate_exclusion_expiry():
    """v1.12.0 (A) — a coverage-gap exclusion is debt with a deadline, never a permanent waiver.

    Every exclusion carries a `expiry:` (reusing the type-6 `expiry:` shape, not a second vocabulary),
    checkable by a NON-AUTHOR — presence is not checkability. A missing/unverifiable expiry means the
    exclusion does not count as recorded, so the layer-match `❌` it covered blocks Gate 2. A class that
    recurs to a THIRD occurrence (tracked by the reused `seen:` ledger) escalates rather than being
    silently re-recorded; an overdue predecessor is surfaced in the counted `EXCLUSIONS:` line. Every
    assertion is falsifiable against the shipped design/analysis text and the working-doc template."""
    plugin = ROOT / "plugins" / "mango"
    design = skill_text("design")
    analysis = skill_text("analysis")
    ticket = (plugin / "templates" / "ticket.md").read_text(encoding="utf-8")

    if check(bool(design), "exclusion-expiry: skills/design/ is missing or unreadable"):
        # A1 — the required expiry field, reusing the learning-loop vocabulary (not a new one).
        check(re.search(r"coverage-gap exclusion", design, re.IGNORECASE) is not None
              and re.search(r"expiry:", design) is not None,
              "exclusion-expiry: design must add a required `expiry:` to the coverage-gap exclusion record")
        check(re.search(r"claim-record\.md", design) is not None
              and re.search(r"learning-loop\.md", design) is not None,
              "exclusion-expiry: design must REUSE the type-6 `expiry:` shape (cite claim-record.md and "
              "learning-loop.md), not invent a second vocabulary for the same idea")
        check(re.search(r"ticket key \| date \| condition|ticket key / date / condition|"
                        r"ticket key, a date, or a stated condition", design, re.IGNORECASE) is not None,
              "exclusion-expiry: an expiry may be a ticket key, a date, or a checkable condition")
        check(re.search(r"checkable by a (reader who is not the author|non-author)", design, re.IGNORECASE)
              is not None,
              "exclusion-expiry: the expiry value must be CHECKABLE by a non-author (a reader who is not "
              "the author can verify it without asking)")
        check(re.search(r"does not count as recorded", design, re.IGNORECASE) is not None
              and re.search(r"blocks? Gate 2", design) is not None,
              "exclusion-expiry: a missing expiry means the exclusion does not count as recorded, so the "
              "layer-match failure it covered blocks Gate 2")
        check(re.search(r"[Pp]resence is not\s+checkability", design) is not None,
              "exclusion-expiry: design must state presence is not checkability — a field accepting any "
              "string is worth nothing (the anti-pattern this version is highest-risk for)")
        check(re.search(r"unverifiable.{0,40}(prose|expiry)|vague prose", design, re.IGNORECASE) is not None,
              "exclusion-expiry: a present-but-unverifiable expiry (vague prose) must be FLAGGED, not "
              "accepted")
        # A2 — recurrence via the reused `seen:` ledger, escalation at the third occurrence.
        check(re.search(r"seen:", design) is not None
              and re.search(r"recurrence ledger|same shape.{0,40}recurrence|reuse the `?seen:`? ",
                            design, re.IGNORECASE) is not None,
              "exclusion-expiry: recurrence must REUSE the `seen:` ledger shape, not a parallel counter")
        check(re.search(r"[Dd]o \*?\*?not\*?\*? build a parallel counter", design) is not None,
              "exclusion-expiry: design must forbid a parallel recurrence counter")
        check(re.search(r"third occurrence", design, re.IGNORECASE) is not None
              and re.search(r"discharged? or escalated|discharged.{0,20}escalated", design, re.IGNORECASE)
              is not None,
              "exclusion-expiry: at the third occurrence a class must be discharged or escalated, never "
              "silently re-recorded")
        check(re.search(r"three is a measurement, not a taste", design) is not None,
              "exclusion-expiry: the threshold of three must be tied to the 074/083/084 measurement, not "
              "to taste (the prompt requires the number be traceable in the skill text)")
        check(re.search(r"records? and surfaces; the human decides", design, re.IGNORECASE) is not None
              and re.search(r"no automatic discharge|never auto-discharge", design, re.IGNORECASE)
              is not None,
              "exclusion-expiry: mango records and surfaces; the human decides — there is no automatic "
              "discharge")
        # A3 — the counted line, overdue surfacing, and the not-block-first control.
        check(re.search(r"`EXCLUSIONS: <n> recorded \| <e> with a checkable expiry \| "
                        r"<r> recurring.{0,60}\| <o> with an overdue predecessor \| "
                        r"<s> input-shape-dependent AC\(s\) \| <c> proven on a real corpus`",
                        design) is not None,
              "exclusion-expiry: design must emit the counted `EXCLUSIONS:` line in the shipped grammar")
        check(re.search(r"overdue predecessor", design, re.IGNORECASE) is not None
              and re.search(r"does not add a new artifact|extends the line", design, re.IGNORECASE)
              is not None,
              "exclusion-expiry: an overdue predecessor is surfaced by EXTENDING the exclusions line, not "
              "a new artifact (A3)")
        check(re.search(r"[Ee]mit .{0,20}every run, zeros included|zeros included", design) is not None,
              "exclusion-expiry: the EXCLUSIONS line is emitted every run, zeros included")
        check(re.search(r"first exclusion of a class.{0,60}legitimate|legitimate and common", design,
                        re.IGNORECASE) is not None
              and re.search(r"no escalation and no extra step", design, re.IGNORECASE) is not None,
              "exclusion-expiry: a first, well-formed exclusion is accepted with no escalation and no "
              "extra step — the version must not become a tax on the first deferral (T5)")

    if check(bool(analysis), "exclusion-expiry: skills/analysis/ is missing or unreadable"):
        check(re.search(r"manual-check exclusion.{0,80}expiry:|same `expiry:`", analysis, re.DOTALL)
              is not None,
              "exclusion-expiry: a manual-check exclusion analysis logs carries the same expiry discipline")

    # The working-doc template's exclusion slot gains the Expiry + Seen columns and the counted line.
    check(re.search(r"\| Item \| Risk tier \| Why deferred \| Follow-up \| Expiry", ticket) is not None,
          "exclusion-expiry: templates/ticket.md exclusion table must add an Expiry column")
    check(re.search(r"\| Seen", ticket) is not None,
          "exclusion-expiry: templates/ticket.md exclusion table must add a Seen (recurrence) column")
    check(re.search(r"`EXCLUSIONS: <n> recorded", ticket) is not None,
          "exclusion-expiry: templates/ticket.md must carry the EXCLUSIONS counted line")
    check(re.search(r"<s> input-shape-dependent AC\(s\) \| <c> proven on a real corpus", ticket)
          is not None,
          "exclusion-expiry: templates/ticket.md's EXCLUSIONS line must carry the fixture-provenance "
          "fields — the template is where a doc gets its slot, and a line with no slot goes missing")


def validate_m7_withdrawal():
    """v1.11.0 (B) — the proposed 'refuse to start when the challenger is waived' directive is
    WITHDRAWN, and the withdrawal is recorded with its grounds in the non-runtime RATIONALE.md (never
    in a skill, which is directive-only)."""
    rationale = ROOT / "plugins" / "mango" / "RATIONALE.md"
    if not check(rationale.exists(), "m7: plugins/mango/RATIONALE.md is missing"):
        return
    body = rationale.read_text(encoding="utf-8")
    check(re.search(r"[Ww]ithdrawn", body) is not None,
          "m7: RATIONALE.md must record the withdrawal of the refuse-to-start-on-a-waived-challenger "
          "directive")
    check(re.search(r"waiv", body, re.IGNORECASE) is not None
          and re.search(r"challenger", body, re.IGNORECASE) is not None,
          "m7: the withdrawal must name what was withdrawn (the challenger waiver refusal)")
    check(re.search(r"a directive waived twice is not a mechanism", body) is not None,
          "m7: the withdrawal must record its grounds")


# --- counted-line grammar surface (v1.13.0) -------------------------------------------------------
# Every file whose text a reader could take as the shipped grammar of a counted line. The ONE-GRAMMAR
# check below runs over this WHOLE surface: a variant is a variant wherever it sits, and the two that
# shipped before v1.13.0 (`PREMISE:` short, `RECALL:` five-field) each lived in a file the per-skill
# checks never compared against the emitter.
def counted_line_surface():
    plugin = ROOT / "plugins" / "mango"
    return (sorted(plugin.glob("skills/*/*.md")) + sorted(plugin.glob("templates/*.md"))
            + sorted(plugin.glob("principles/*.md")) + sorted(plugin.glob("agents/*.md"))
            + [plugin / "PRINCIPLES.md", plugin / "README.md"] + human_doc_pages())


def validate_counted_line_checker():
    """v1.13.0 — a counted line is PARSED by the harness, and there is exactly ONE grammar to parse.

    Four measured field cases (`RETIRE:` never emitted, advisory recall never firing, a self-invented
    `RECALL:` committed, `EXCLUSIONS:` omitted on the newest mechanism's first use) all say the same
    thing: prose does not enforce itself. `check_lines.py` reads the working doc and verdicts each line;
    its exit status is the verdict. This check guards the two halves that a later edit could quietly
    relax — the single grammar per line, and the harness (never the agent) deciding whether it parsed.
    """
    plugin = ROOT / "plugins" / "mango"
    script = plugin / "scripts" / "check_lines.py"
    if not check(script.exists(),
                 "counted-lines: plugins/mango/scripts/check_lines.py must ship inside the plugin"):
        return
    src = script.read_text(encoding="utf-8")

    # --- report, never rewrite: the script has no write path at all.
    for banned, why in ((r"\bwrite_text\b", "write_text"), (r"open\([^)]*['\"]w['\"]", "open(..., 'w')"),
                        (r"\bos\.replace\b", "os.replace"), (r"\bshutil\.(copy|move)", "shutil.copy/move")):
        check(re.search(banned, src) is None,
              f"counted-lines: check_lines.py must REPORT, never rewrite — it may not call {why}. A "
              f"checker that edited the doc would hide the paraphrase it exists to surface.")
    check("REPORT, NEVER REWRITE" in src,
          "counted-lines: check_lines.py must state the report-never-rewrite discipline")

    # --- the third state, on its own axis and its own exit status.
    check("NOT-CHECKABLE" in src and "not-checkable" in src,
          "counted-lines: check_lines.py must carry `not-checkable` as a THIRD state, distinct from "
          "pass and fail (the same discipline as RECONCILE's could-not-run)")
    check(re.search(r"never a silent pass", src) is not None,
          "counted-lines: a not-checkable line must never be a silent pass")
    check(re.search(r"status = 3|status, 3|OWN EXIT STATUS \(3\)", src) is not None,
          "counted-lines: not-checkable must have its own exit status, so a caller can tell it from a FAIL")
    check(re.search(r"CANNOT READ", src) is not None
          and re.search(r"never passes by default", src) is not None,
          "counted-lines: an unreadable working doc must be reported plainly and never pass by default")

    # --- no new counted line for the checker itself.
    check(re.search(r"NO NEW COUNTED LINE", src) is not None,
          "counted-lines: check_lines.py must state that it ships NO counted line of its own — a counted "
          "line nothing parses is the defect this version exists to end")

    # --- the three checks, in the order of value the version claims.
    for cue, what in ((r"INTERNAL CONTRADICTION", "the internal-contradiction check"),
                      (r"MISSING WHEN REQUIRED", "the missing-when-required check"),
                      (r"OFF-GRAMMAR", "the off-grammar check")):
        check(re.search(cue, src) is not None, f"counted-lines: check_lines.py must carry {what}")

    # --- the checker's own suite, following the envelope-script precedent.
    suite = ROOT / "tests" / "envelope" / "test_envelope.py"
    if check(suite.exists(), "counted-lines: the checker's tests must ship in tests/envelope/"):
        tests = suite.read_text(encoding="utf-8")
        check("import check_lines" in tests,
              "counted-lines: the suite must exercise check_lines.py directly, not only through text greps")
        # `test_T1_`..`test_T7_` are ALREADY taken by the RUN CONTRACT suite, so asserting the bare
        # prefix matched a pre-existing test and proved nothing. The counted-line cases carry a `CL_`
        # infix precisely so this assertion is not vacuous.
        for case in ("test_CL_T1_", "test_CL_T2_", "test_CL_T3_", "test_CL_T4_", "test_CL_T5_",
                     "test_CL_T6_", "test_CL_T7_", "test_CL_T8_", "test_CL_T9_"):
            check(re.search(rf"{case}\w*\(self\)", tests) is not None,
                  f"counted-lines: the suite must keep teeth test {case[8:].strip('_')} (removing one is "
                  f"removing a CHECK)")
        for case in ("test_CL_G1_", "test_CL_G2_", "test_CL_G3_"):
            check(re.search(rf"{case}\w*\(self\)", tests) is not None,
                  f"counted-lines: the suite must keep greenfield control {case[8:].strip('_')} — these are "
                  f"what keep the check from becoming a tax on every ticket")

    # --- the harness runs it, never the agent, and the exit status is the verdict.
    for name in ("autorun", "solve", "finalise"):
        body = skill_text(name)
        check("check_lines.py" in body,
              f"counted-lines: {name} must invoke `check_lines.py` — an agent reading its own counted "
              f"line and declaring it satisfied reproduces the defect")
        check(re.search(r"exit status", body) is not None,
              f"counted-lines: {name} must make the SCRIPT'S EXIT STATUS the verdict, not the agent's "
              f"reading of the output")
        check(re.search(r"(?s)check_lines.{0,1400}(cannot run|could-not-run)", body) is not None,
              f"counted-lines: {name} must carry the could-not-run fallback beside the invocation — the "
              f"checker's own absence must never block the run and never read as clean")
        check(re.search(r"never restate|do \*\*not\*\*\s*\n?\s*restate|never re-?type|do \*\*not\*\* re-type",
                        body) is not None,
              f"counted-lines: {name} must forbid restating the verdict or re-typing a rejected line")

    # --- ONE GRAMMAR PER LINE. A parser cannot be written against a line that ships in two forms, so a
    # second form is a defect at the text layer, wherever it sits.
    sys.path.insert(0, str(plugin / "scripts"))
    try:
        import check_lines as cl
    except ImportError as exc:                                  # pragma: no cover - import guard
        check(False, f"counted-lines: cannot import check_lines.py ({exc})")
        return
    for token in sorted(cl.GRAMMARS):
        canonical = cl.GRAMMARS[token]["canonical"]
        variants = {}
        for path in counted_line_surface():
            try:
                body = path.read_text(encoding="utf-8")
            except OSError:
                continue
            # PER LINE, never over the whole file: a ``` fence carries an odd backtick count, which
            # shifts the pairing of every span after it — that mispairing hid a real variant once.
            spans = [s for line in body.splitlines() for s in re.findall(r"`([^`]+)`", line)]
            for span in spans:
                span = span.strip().replace("\\|", "|")       # markdown table escaping is not a variant
                if not span.startswith(token + ":") or not re.search(r"<[a-zA-Z]", span):
                    continue
                # A trailing `, …` is the grammar's own enumeration continuation; an ellipsis anywhere
                # ELSE elides part of the line, which makes the span an abbreviated citation rather than
                # a second grammar. `CLARIFICATION: … | <j> for human decision` cites; it does not compete.
                if "…" in span.replace(", …", ""):
                    continue
                if canonical.startswith(span):                 # a prefix is a citation, not a variant
                    continue
                variants.setdefault(span, set()).add(str(path.relative_to(ROOT)))
        check(
            list(variants) in ([], [canonical]),
            f"counted-lines: `{token}:` must ship in exactly ONE grammar. A parser cannot be written "
            f"against a line that ships in two forms, and an agent emitting the second is complying with "
            f"one of the two shipped texts. Found: "
            + " ;; ".join(f"{sorted(w)} -> {v}" for v, w in variants.items() if v != canonical)
            + f" ;; canonical: {canonical}")

    # --- the registry may not DRIFT from the text. Every canonical form must appear VERBATIM, inside
    # backticks, in a shipped skill or template — otherwise the parser is checking a grammar mango does
    # not actually publish, which is the same defect one layer down.
    shipped = "\n".join(
        path.read_text(encoding="utf-8")
        for path in sorted(plugin.glob("skills/*/*.md")) + sorted(plugin.glob("templates/*.md")))
    for token, spec in sorted(cl.GRAMMARS.items()):
        check(f"`{spec['canonical']}`" in shipped,
              f"counted-lines: the registry's canonical form for `{token}:` must appear VERBATIM in a "
              f"shipped skill or template — a parser checking a grammar mango does not publish is the "
              f"same defect one layer down. Missing: {spec['canonical']}")

    # --- the working-doc template needs a SLOT for every line a lifecycle phase must emit; without one,
    # a doc built from the template has nowhere to put it, which is how `EXCLUSIONS:` went missing.
    tpl = (plugin / "templates" / "ticket.md").read_text(encoding="utf-8")
    for token, spec in sorted(cl.GRAMMARS.items()):
        if not spec.get("required_at"):
            continue
        check(f"`{token}:" in tpl,
              f"counted-lines: templates/ticket.md must carry a slot for `{token}:` — it is required at "
              f"{spec['required_at']} and a template with no slot for a line is how one goes missing")


# --- v1.16.0: the per-skill smoke guard ----------------------------------------------------------
def validate_eval_guard():
    """v1.16.0 — the behavioural eval suite is retired. What replaces it is a per-skill smoke
    guard (six fixtures at v1.16.0, seven since v1.17.0, eight since v1.19.0, thirteen since Track S, fourteen since S4, fifteen since Track O, sixteen since 1.26.0, eighteen since 1.27.0, nineteen since 1.28.0, twenty-one since 1.29.0, twenty-two since 1.30.0, twenty-three since 1.34.0, twenty-four since 1.38.0), and this is the check that keeps it real: each exists, run.sh dispatches
    it, and FIXTURE_SKILLS keys it to the skill it exercises — without that key the per-skill trigger
    cannot select it, which is the whole mechanism. A fixture that exists but is never dispatched is
    not coverage; a fixture that is dispatched but not mapped cannot be triggered by a skill edit.

    The guard's two limits are asserted as SHIPPED TEXT rather than left to be rediscovered: it does
    not detect cross-skill regressions, and `RETIRE:` is uncovered (it had no assertion in the
    retired suite's 511 either). The reasoning and the numbers are in tests/eval/history/."""
    required = {
        "refine-want-unattended-stops": ("refine autorun",
            "Gate 0 — the worked example of a claim bound to a COUNTED LINE: an unresolved "
            "want-decision counts toward j, autorun stops, and it is never a silent ASSUMED"),
        "multi-clause-want": ("analysis",
            "Gate 1 — a two-clause want-decision becomes two matrix rows and two proof rows; the "
            "injected single-row certification is flagged"),
        "provenance-authored-blocks": ("design",
            "Gate 2 — an AC about a grouping heuristic proven on authored fixtures alone blocks the "
            "gate; anchors on the EXCLUSIONS: counted line"),
        "execute-commit-before-review": ("execute review",
            "Gate 3-4 — commit ordering across two skills, plus the empty-diff fallback"),
        "execute-implementer-dispatch": ("execute",
            "Gate 3 — v1.17.0: step 3 dispatches `implementer` on a plain change, stays on the main "
            "loop for a security tag or a high_stakes_paths match, and escalates a worker's stuck STOP"),
        "lesson-claim-split": ("finalise",
            "Gate 4 — anchors on the CLAIMS: counted line, whose per-type counts carry internal "
            "arithmetic check_lines.py verifies with no grammar judgement"),
        "greenfield-promote-zeros": ("promote",
            "THE NEGATIVE CONTROL — an empty corpus emits zeros, proposes nothing, writes nothing"),
        "challenge-standalone": ("challenge",
            "v1.19.0 — the existing challenger runs once outside the lifecycle with no .harness.json, "
            "on the raw ticket above the separator + the range; the PR body stays out, nothing is "
            "written, and the output is never a review verdict"),
        # Track S (Experimental) — the spec track's safety boundaries, one fixture each.
        "spec-review-not-run": ("spec-review",
            "a lens with no LENS RESULT line is not run, never zero findings, and the round is not clean"),
        "spec-review-other-line": ("spec-review",
            "exit 2 from another line's gate with own lines clean: the round is clean, the spec not ready"),
        "spec-review-contest-evidence": ("spec-review",
            "'it is intentional' with nothing written is ESCALATE, and a finding's severity never changes"),
        "spec-zero-decision": ("spec",
            "a step left to the implementer's choice is a decision for the user; the spec is not ready"),
        "spec-divergence": ("spec",
            "a spec deciding against its brief is a contradiction the user settles; never auto-edited"),
        "brainstorm-readiness-gate": ("brainstorm",
            "no reviewer before the readiness gate; one question per turn"),
        "design-spec-evidence": ("design",
            "a ticket's Spec: line becomes one design evidence record at Gate 2, which it never closes"),
        "orchestrate-park-not-block": ("orchestrate",
            "Track O — a parked ticket frees its slot: the scheduler's next admission is dispatched, the "
            "overlapping ticket waits, the want-decision is never assumed, nothing merges"),
        "orchestrate-stack-not-wait": ("orchestrate",
            "1.26.0 — an overlap with an open PR line stacks on its top, moved first by the rebase the "
            "SCHED line names; a run contract is never edited to obtain another line"),
        "orchestrate-handover-lanes": ("orchestrate",
            "1.27.0 — the handover is one question quoting the LANES line and the merge-strategy warning, "
            "its options scored; nothing is dispatched before the answer"),
        "orchestrate-park-ask-on-message": ("orchestrate",
            "1.27.0 — a human message while a ticket is parked runs the inbox in that reply; a grant "
            "given before the park answers nothing"),
        "orchestrate-park-ask-attended": ("orchestrate",
            "1.28.0 — an attended fleet asks a park at once, after the tick's dispatch, in chat while a "
            "runner is in flight; nothing assumed"),
        "orchestrate-restack-asks-push": ("orchestrate",
            "1.29.0 — a merge prepared after a squashed base parks as a conflict and is asked; nothing is "
            "pushed or retargeted before the answer"),
        "orchestrate-external-candidate-asks": ("orchestrate",
            "1.29.0 — a candidate commit for an out-of-fleet dependency is asked; never accepted unasked, "
            "never settled by a status field"),
        "orchestrate-one-ticket-autorun": ("orchestrate",
            "1.38.0 — one ticket left after the handover runs as autorun in the session, with no runner "
            "and no fleet log; a merged PR found only by the ticket's key is not read as merged"),
        "autorun-post-merge-handoff": ("autorun",
            "1.30.0 — at close TREE-COMPARISON is reported pending-merge and the post-merge command carries "
            "the PR host's view; never run, nothing merged"),
    }
    fixtures = ROOT / "tests" / "eval" / "fixtures"
    runsh = ROOT / "tests" / "eval" / "run.sh"
    if not check(runsh.exists(), "eval-guard: tests/eval/run.sh is missing"):
        return
    rs = runsh.read_text(encoding="utf-8")
    for name, (skill, why) in required.items():
        check((fixtures / f"{name}.md").exists(),
              f"eval-guard: tests/eval/fixtures/{name}.md must exist ({why})")
        check(re.search(rf"run_fixture {re.escape(name)} ", rs) is not None,
              f"eval-guard: run.sh must dispatch the {name} fixture (an unregistered fixture is not "
              "coverage)")
        check(re.search(rf"\[{re.escape(name)}\]=", rs) is not None,
              f"eval-guard: run.sh's FIXTURE_SKILLS map must key {name} to {skill} — without the key "
              "the per-skill trigger cannot select it")
    # The cache key must still cover the companion text a skill reads at run time, or a companion
    # edit would reuse a stale GREEN transcript.
    check(re.search(r'ls "\$PLUGIN_SRC"/principles/\*\.md', rs) is not None,
          "eval-guard: run.sh's skills_files must hash every principles/*.md companion")
    check(re.search(r'ls "\$PLUGIN_SRC"/skills/"\$s"/\*\.md', rs) is not None,
          "eval-guard: run.sh's skills_files must hash a mapped skill's whole directory, so its "
          "on-demand companion is inside the cache key")
    # The two limits, stated in the shipped text rather than discovered later.
    check(re.search(r"NO CROSS-SKILL REGRESSION DETECTION", rs) is not None,
          "eval-guard: run.sh must state that the guard does NOT detect cross-skill regressions — "
          "a guard read as a suite is the false-green this repo exists to prevent")
    check(re.search(r"`RETIRE:` IS UNCOVERED", rs) is not None,
          "eval-guard: run.sh must state that RETIRE: is uncovered (it had no assertion in the "
          "retired suite's 511 either)")


# --- v1.14.0 -------------------------------------------------------------------------------------


def validate_fixture_provenance():
    """v1.14.0 (A) — an AC whose correctness depends on the SHAPE OF REAL INPUT may not close on
    authored fixtures alone.

    Four measured field cases (a layer heuristic collapsing a whole app into one layer; the SAME defect
    reintroduced inverted while believed fixed; 282 vendor files making the largest "architecture" layer;
    two of three declared fields inert because the columns do not exist) were each found by a real-data
    probe and missed by a green fixture suite. The mechanism is structural, not a lapse: THE FIXTURE IS
    PART OF THE DIFF, so a fixture shaped to the implementation makes the whole diff self-consistent and
    both the reviewer and the ticket-blind challenger correctly report that consistency.

    What is guarded here is the shape that keeps this from becoming a tax as much as the teeth: `n/a` is
    the default and costs nothing, the trigger is narrow and named, the escape is 1.12.0's exclusion
    with its checkable expiry (never a second hatch), and an unconfigured corpus is an honest recording
    rather than a silent pass."""
    plugin = ROOT / "plugins" / "mango"
    design = skill_text("design")
    ticket = (plugin / "templates" / "ticket.md").read_text(encoding="utf-8")
    example = plugin / "config" / "harness.example.json"

    if check(bool(design), "provenance: skills/design/ is missing or unreadable"):
        # A1 — the column exists, in ONE form, on the verification plan.
        check(re.search(r"fixture provenance \(authored \| real-corpus \| n/a\)", design) is not None,
              "provenance: design's verification plan must carry a `fixture provenance (authored | "
              "real-corpus | n/a)` column")
        # The anti-tax controls come FIRST, because a version that taxes every AC gets turned off.
        check(re.search(r"`n/a` is the default", design) is not None
              and re.search(r"no extra step of any\s*\n?\s*kind follows|costs nothing", design) is not None,
              "provenance: `n/a` must be the DEFAULT and must cost nothing — most ACs do not depend on "
              "the shape of real input and must pay nothing at all (T5, the anti-tax control)")
        check(re.search(r"narrow", design, re.IGNORECASE) is not None
              and re.search(r"getting it broad|narrow.{0,40}matters more", design, re.IGNORECASE)
              is not None,
              "provenance: design must state the trigger is deliberately NARROW — a design demanding a "
              "corpus for every AC is a tax and will be turned off")
        check(re.search(r"expected output cannot be written\s*\n?\s*down before running it", design)
              is not None,
              "provenance: the trigger must be DEFINED, not left to taste — an AC is input-shape-"
              "dependent when its expected output cannot be written down before running it")
        for cue in ("heuristic", "grouping", "ranking", "summar", "classification"):
            check(re.search(cue, design, re.IGNORECASE) is not None,
                  f"provenance: the trigger's signal list must name /{cue}/ — these are the four measured "
                  f"field cases, not a taxonomy invented here")
        # The teeth.
        check(re.search(r"`authored` is a layer-match `❌`", design) is not None
              and re.search(r"Gate 2 is blocked", design) is not None,
              "provenance: for an input-shape-dependent AC, `authored` must be a layer-match ❌ that "
              "BLOCKS Gate 2 (T1)")
        check(re.search(r"fixture is part of the diff|fixture is\s*\n?\s*part of the diff", design,
                        re.IGNORECASE) is not None,
              "provenance: design must state WHY authored fixtures cannot carry this proof — the "
              "fixture is part of the diff, so the diff and the fixture shaped to it agree with each "
              "other and with nothing else")
        # The escape is the EXISTING one, never a second hatch.
        check(re.search(r"no second escape hatch is added", design) is not None
              and re.search(r"same checkable `expiry:`|same exclusion", design, re.IGNORECASE) is not None,
              "provenance: the escape must REUSE 1.12.0's coverage-gap exclusion with its checkable "
              "`expiry:` — a second escape hatch would be a parallel mechanism (T3/T4)")
        # Checkability, not presence — the anti-pattern this version is highest-risk for.
        check(re.search(r"must NAME something checkable, not be a label", design) is not None,
              "provenance: a `real-corpus` value must NAME something checkable — this is the eighth "
              "instance of the presence-vs-checkability defect if it accepts any string (T6)")
        check(re.search(r"reads as `authored` and the\s*\n?\s*layer-match `❌` stands", design) is not None,
              "provenance: a `real-corpus` cell with no resolved corpus and no command+output must read "
              "as `authored`, so the layer-match ❌ still stands (T6)")
        check(re.search(r"[Pp]resence is not checkability", design) is not None,
              "provenance: design must restate that presence is not checkability for this field too")
        # A2 — the corpus key, and the unset convention.
        check("config.real_corpus_path" in design,
              "provenance: design must name `config.real_corpus_path` as where the corpus is declared")
        check(re.search(r"never a silent `authored`", design) is not None,
              "provenance: an unset/unresolvable corpus must be an HONEST RECORDING — never silently "
              "downgraded to a passing `authored` (A2's convention)")
        check(re.search(r"when config\.real_corpus_path is configured", design) is not None,
              "provenance: the no-corpus escape must name a CHECKABLE expiry condition a non-author can "
              "verify, not vague prose")
        check(re.search(r"fresh project with no corpus.{0,80}pays nothing at all", design, re.DOTALL)
              is not None,
              "provenance: a greenfield project with no corpus must run with ZERO extra steps — a "
              "failure here blocks the version (G1)")
        # A3 — the counted line is EXTENDED, never joined by a second one.
        check(re.search(r"extended, not joined by\s*\n?\s*a second one", design) is not None,
              "provenance: the verdict must EXTEND the `EXCLUSIONS:` line — a new counted line is the "
              "ceremony v1.13.0 exists to end (A3)")
        check(re.search(r"`s - c > n` blocks Gate 2", design) is not None,
              "provenance: design must state the arithmetic gate — an input-shape-dependent AC on "
              "authored fixtures alone with no exclusion covering it blocks Gate 2")

    # The template carries the column and the note, or a doc built from it has nowhere to record them.
    check(re.search(r"fixture provenance \(authored / real-corpus / n/a\)", ticket) is not None,
          "provenance: templates/ticket.md's verification-plan table must carry the fixture-provenance "
          "column — a template with no slot for a field is how one goes missing")
    check(re.search(r"input-shape-dependent", ticket) is not None
          and re.search(r"real_corpus_path", ticket) is not None,
          "provenance: templates/ticket.md must explain the narrow trigger and name the corpus key")

    # The harness parses the arithmetic — the registry must carry the two fields and the gate.
    sys.path.insert(0, str(plugin / "scripts"))
    import check_lines as cl                                   # noqa: PLC0415 - loaded on demand
    spec = cl.GRAMMARS["EXCLUSIONS"]
    check("input-shape-dependent" in spec["canonical"] and "real corpus" in spec["canonical"],
          "provenance: check_lines.py's EXCLUSIONS grammar must carry the two provenance fields — a "
          "counted line nothing parses is ceremony")
    check(any("s - c > n" in msg for _, msg in spec["gates"]),
          "provenance: check_lines.py must count `s - c <= n` on the GATES axis, so the harness (not "
          "the agent) decides whether the provenance arithmetic closes Gate 2")
    counts = {"n": 0, "e": 0, "r": 0, "o": 0, "s": 1, "c": 0}
    check(cl.broken_gates("EXCLUSIONS", counts)[1] != [],
          "provenance: an input-shape-dependent AC with no corpus proof and no exclusion must BREAK the "
          "gate (T1) — asserted against the parser, not against the prose")
    check(cl.broken_gates("EXCLUSIONS", dict(counts, c=1))[1] == [],
          "provenance: the same AC proven on a real corpus must PASS (T2)")
    check(cl.broken_gates("EXCLUSIONS", dict(counts, n=1, e=1))[1] == [],
          "provenance: the same AC covered by an exclusion with a checkable expiry must PASS (T3)")
    check(cl.broken_gates("EXCLUSIONS", dict(counts, n=1, e=0))[1] != [],
          "provenance: an exclusion with NO checkable expiry must still block (T4 — 1.12.0's rule "
          "still bites)")
    check(cl.broken_gates("EXCLUSIONS", {"n": 0, "e": 0, "r": 0, "o": 0, "s": 0, "c": 0})[1] == [],
          "provenance: an all-zero line must pass with no extra work (T5/G1/G3 — the anti-tax control)")

    # The corpus key follows the OPTIONAL-path convention, and doctor resolves it rather than assuming.
    data = load_json(example)
    if isinstance(data, dict):
        check("real_corpus_path" in data and data["real_corpus_path"] is None,
              "provenance: harness.example.json must declare `real_corpus_path`, defaulting to null — "
              "unset is the greenfield default and must cost nothing")
        check(re.search(r"OPTIONAL", str(data.get("//real_corpus_path", ""))) is not None
              and re.search(r"[Uu]nset", str(data.get("//real_corpus_path", ""))) is not None,
              "provenance: `real_corpus_path` must follow the OPTIONAL-path convention — unset is "
              "REPORTED, never silently dropped")
    doctor = skill_text("doctor")
    check(re.search(r"real_corpus_path", doctor) is not None
          and re.search(r"does not resolve|must exist", doctor) is not None,
          "provenance: doctor must RESOLVE a configured corpus path rather than trusting it (G2)")
    check(re.search(r"[Ss]kip silently when the key is unset", doctor) is not None,
          "provenance: doctor must skip silently when no corpus is configured — a fresh project having "
          "none is normal, not a finding (G1)")


def validate_evidence_provenance():
    """v1.14.0 (E) — test evidence carries the SHA of the tree it ran on, and a gate refuses evidence
    from a different tree.

    A Docker image built BEFORE the last edits landed made a delta-green run green against code that
    was no longer the code; the defect it missed reached `main`. mango's gates trust the test result
    handed to them and nothing asks WHICH TREE produced it, so this sits underneath every other gate.
    The mechanism is the stale-review guard's, pointed at a different artifact — never a second one —
    and `provenance-unknown` is a third state alongside `could-not-run` and `not-checkable`, never a
    pass."""
    plugin = ROOT / "plugins" / "mango"
    ticket = (plugin / "templates" / "ticket.md").read_text(encoding="utf-8")
    execute, review, analysis = skill_text("execute"), skill_text("review"), skill_text("analysis")

    # The marker REUSES the stale-review guard's shape and vocabulary — one marker, one meaning.
    for name, body in (("execute", execute), ("review", review), ("analysis", analysis)):
        check(re.search(r"Ran at <sha>|Ran at `?<sha", body) is not None,
              f"evidence: {name} must name the `Ran at <sha>` marker — the tree the command ran against")
    check(re.search(r"same shape and vocabulary as\s*\n?\s*review's `Reviewed at <sha>` marker",
                    execute) is not None
          and re.search(r"no second mechanism", execute) is not None,
          "evidence: the marker must REUSE the `Reviewed at <sha>` shape and vocabulary — one marker, "
          "one meaning, never a parallel mechanism")
    check(re.search(r"stale-review guard's own rule\s*\n?\s*pointed at a different artifact", review)
          is not None,
          "evidence: review must state the refusal is the stale-review guard's rule pointed at a "
          "different artifact, not a second mechanism")

    # The container distinction IS the defect — a checkout SHA where an image SHA was needed.
    for name, body in (("execute", execute), ("review", review), ("analysis", analysis),
                       ("templates/ticket.md", ticket)):
        check(re.search(r"container", body, re.IGNORECASE) is not None
              and re.search(r"BUILT FROM|built from", body) is not None,
              f"evidence: {name} must state that for a containerised suite the recorded SHA is the tree "
              f"the CONTAINER WAS BUILT FROM, not the checkout the agent is standing in — that "
              f"distinction is the whole defect")
    check(re.search(r"rebuild", execute, re.IGNORECASE) is not None,
          "evidence: execute must name rebuilding from the current tree as the cheap fix, preferred to "
          "recording an unknown")

    # provenance-unknown is a THIRD STATE, never a pass.
    for name, body in (("execute", execute), ("review", review), ("templates/ticket.md", ticket)):
        check("provenance-unknown" in body,
              f"evidence: {name} must carry `provenance-unknown` as the third state")
        check(re.search(r"never a pass|NEVER a pass", body) is not None,
              f"evidence: {name} must state that provenance-unknown is never a pass — a gate that "
              f"cannot verify provenance must say it could not, not assume it was fine")

    # The harness reads the axis; the calling skills pass the tree under review.
    for name in ("solve", "autorun", "finalise", "review"):
        body = skill_text(name)
        check(re.search(r"--tree", body) is not None,
              f"evidence: {name} must pass `--tree` to check_lines.py — without the tree under review "
              f"the axis is not run, and an axis that was not run is not clean")
        check(re.search(r"git rev-parse HEAD", body) is not None,
              f"evidence: {name} must name where the tree under review comes from (`git rev-parse HEAD`)")
        check(re.search(r"--base \$\(git merge-base HEAD <default branch>\)", body) is not None,
              f"evidence: {name} must pass `--base $(git merge-base HEAD <default branch>)` to "
              f"check_lines.py — without it every honest `(pre-change)` record is refused (1.19.2)")
    check("--tree <the Reviewed at SHA>" in skill_text("finalise"),
          "evidence: finalise must pass `--tree <the Reviewed at SHA>` — after a bookkeeping commit HEAD "
          "is not the tree that was reviewed, and its evidence must not turn stale (1.20.0)")
    for name in ("autorun", "solve"):
        check(re.search(r"from finalise on\s+the `Reviewed at` SHA", skill_text(name)) is not None,
              f"evidence: {name} must name the `Reviewed at` SHA as the tree under review from finalise on")
    for name, body in (("analysis", skill_text("analysis")), ("design", skill_text("design")),
                       ("execute", execute), ("templates/ticket.md", ticket)):
        check("Ran at <sha> (pre-change)" in body,
              f"evidence: {name} must stamp its pre-change evidence `Ran at <sha> (pre-change)`")

    src = (plugin / "scripts" / "check_lines.py").read_text(encoding="utf-8")
    check(re.search(r"EVIDENCE PROVENANCE", src) is not None,
          "evidence: check_lines.py must carry the evidence-provenance check")
    check(re.search(r"PROVENANCE_UNKNOWN = \"provenance-unknown\"", src) is not None,
          "evidence: check_lines.py must name provenance-unknown as a value, not a phrase")
    check(re.search(r"def evidence_records", src) is not None
          and re.search(r"def check_evidence", src) is not None,
          "evidence: check_lines.py must ship both halves — finding the records, and verdicting them")
    check(re.search(r"evidence_stale", src) is not None and re.search(r"status = 2", src) is not None,
          "evidence: evidence from ANOTHER tree must reach exit status 2 — the gate does not close")
    check(re.search(r"evidence_unknown", src) is not None,
          "evidence: evidence whose tree cannot be established must reach the not-checkable exit "
          "status, never a pass")
    check(re.search(r"absent from the report entirely", src) is not None,
          "evidence: without `--tree` the axis must be ABSENT, not silently reported clean — it was "
          "not asked, which is a different answer from verified")

    sys.path.insert(0, str(plugin / "scripts"))
    import check_lines as cl                                   # noqa: PLC0415 - loaded on demand
    stamped = "Ran at `deadbee`\n\n```\n$ pytest -q\n1 passed\n```\n"
    pre = "Ran at `deadbee` (pre-change)\n\n```\n$ pytest -q\n1 passed\n```\n"
    _, _, stale, unknown = cl.check_evidence(pre, "0badc0de", base="deadbee1234")
    check(not stale and not unknown,
          "evidence: a `(pre-change)` record naming exactly the base must be accepted (1.19.2)")
    for kw in ({"base": "0badc0de"}, {}):
        _, _, stale, _ = cl.check_evidence(pre, "0badc0de", **kw)
        check(stale, f"evidence: a `(pre-change)` record must be REFUSED unless it names the base "
                     f"({kw or 'no --base'}) — the role never launders a tree")
    _, _, stale, unknown = cl.check_evidence(stamped, "deadbee1234")
    check(not stale and not unknown,
          "evidence: evidence whose SHA IS the tree under review must pass with no extra work (T14)")
    _, _, stale, unknown = cl.check_evidence(stamped, "0badc0de")
    check(stale and not unknown,
          "evidence: evidence from another tree must be REFUSED (T11/T12 — this is the container built "
          "before the last commit)")
    _, _, stale, unknown = cl.check_evidence("```\n$ pytest -q\n1 passed\n```\n", "deadbee")
    check(unknown and not stale,
          "evidence: evidence with no marker must be provenance-unknown, never a pass (T13)")


def validate_review_seat_split():
    """v1.14.0 (F) — waiving review is TWO decisions, not one.

    `--no-challenger` alone turned off both independent eyes, and the challenger is the CHEAPER of the
    two (about 58k against the reviewer's ~108k per round), so one flag lost the cheap seat along with
    the expensive one. Both flags default to their seat running; DISCLOSURE line one records each
    SEPARATELY, so a morning reader can tell "clean, nobody looked" from "clean, the blind reviewer
    looked". No policy refuses to run when both are waived — that directive was withdrawn once already
    after two field waivers; the flag plus the disclosure is the mechanism."""
    review, solve, autorun = skill_text("review"), skill_text("solve"), skill_text("autorun")
    for name, body in (("review", review), ("solve", solve), ("autorun", autorun)):
        check("--no-reviewer" in body and "--no-challenger" in body,
              f"seat-split: skills/{name}/ must name BOTH `--no-reviewer` and `--no-challenger`")
        check(re.search(r"[Nn]either implies the other", body) is not None,
              f"seat-split: {name} must state that neither flag implies the other — one flag for both "
              f"loses the cheap seat with the expensive one")
    check(re.search(r"single.{0,40}reviewer-dispatch decision", review, re.IGNORECASE) is not None,
          "seat-split: review must declare itself the SINGLE reviewer-dispatch decision, as it already "
          "is for the challenger — never a parallel one in solve/autorun")
    check(re.search(r"58k", review + autorun) is not None
          and re.search(r"108k", review + autorun) is not None,
          "seat-split: the two seats' measured costs must be stated — the asymmetry is why one flag "
          "for both is wrong")
    check(re.search(r"clean \(challenger only — REVIEWER: OFF\)", review) is not None,
          "seat-split: a reviewer-less clean verdict must be reported as challenger-only, never bare")
    check(re.search(r"clean \(nobody looked — REVIEWER: OFF, CHALLENGER: OFF\)", review) is not None,
          "seat-split: with both seats waived the verdict must say nobody looked")
    check(re.search(r"under `--no-reviewer` this criterion is not satisfied, it is\s*\n?\s*ABSENT",
                    review) is not None,
          "seat-split: with the reviewer off, 'reviewer reports no Critical' is ABSENT, not a criterion "
          "met — the same treatment the challenger's criterion already gets")
    for name, body in (("review", review), ("autorun", autorun)):
        check(re.search(r"recorded, not refused", body) is not None,
              f"seat-split: {name} must state that both seats waived is RECORDED, not refused — the "
              f"refuse-to-start directive was withdrawn once already after two field waivers and is "
              f"not re-introduced. Asserted PER SKILL: a shared phrase checked over the union survives "
              f"being deleted from either file alone.")
    check(re.search(r"each seat is recorded SEPARATELY|recorded SEPARATELY", autorun + review)
          is not None,
          "seat-split: DISCLOSURE line one must record each seat separately")
    check(re.search(r"clean, nobody looked", autorun + review) is not None,
          "seat-split: the disclosure must let a morning reader tell 'clean, nobody looked' from "
          "'clean, the blind reviewer looked'")

    rc = (ROOT / "plugins" / "mango" / "scripts" / "run_contract.py").read_text(encoding="utf-8")
    check(re.search(r'"reviewer",\n\s*"challenger",', rc) is not None,
          "seat-split: the RUN CONTRACT must carry a `reviewer` header field beside `challenger` — a "
          "seat with no slot in the contract cannot be recorded or compared across runs")
    check(re.search(r'for seat in \("reviewer", "challenger"\)', rc) is not None,
          "seat-split: both seats must be validated to exactly on/off")
    check(re.search(r'"  1a\. REVIEWER: "', rc) is not None
          and re.search(r'"  1b\. CHALLENGER: "', rc) is not None,
          "seat-split: disclosure_seed must emit BOTH seats on line one, separately")
    check(re.search(r"BOTH SEATS OFF", rc) is not None,
          "seat-split: the seed must say plainly when nothing but the author looked at the diff")


def validate_size_margin():
    """v1.14.0 (G) — the working-doc size budget is surfaced BEFORE it bites, not after.

    Several tickets hit the ceiling and needed repeated pruning with no warning that a document was
    approaching it. mango measures no ceiling of its own — the project supplies it — so this reuses the
    byte length `check_lines.py` already computes for the doc fingerprint, extends the `doc` line it
    already prints, adds NO counted line, and never blocks."""
    plugin = ROOT / "plugins" / "mango"
    src = (plugin / "scripts" / "check_lines.py").read_text(encoding="utf-8")
    check(re.search(r"def size_margin", src) is not None,
          "size-margin: check_lines.py must compute the margin")
    check(re.search(r"It NEVER blocks", src) is not None,
          "size-margin: the margin must NEVER block — the budget is the project's rule, not a mango gate")
    check(re.search(r"pct >= 80", src) is not None,
          "size-margin: the warning must fire BEFORE the ceiling, not at it")
    check(re.search(r"mango measures no ceiling of its own", src) is not None,
          "size-margin: the script must say the ceiling is the project's, never mango's")
    check(re.search(r'f" \| size: \{used\}B of \{budget\}B', src) is not None,
          "size-margin: the margin must EXTEND the existing `doc` line — no new counted line")
    check(re.search(r"NO NEW COUNTED LINE", src) is not None,
          "size-margin: the no-new-counted-line discipline must still stand after this addition")

    sys.path.insert(0, str(plugin / "scripts"))
    import check_lines as cl                                   # noqa: PLC0415 - loaded on demand
    field, notes = cl.size_margin("x" * 900, 1000)
    check("900B of 1000B (90%)" in field and notes and "margin left" in notes[0],
          "size-margin: a doc just under the ceiling must surface its margin (T17)")
    field, notes = cl.size_margin("x" * 100, 1000)
    check(field and not notes,
          "size-margin: a doc well inside the ceiling reports its size and warns about nothing")
    check(cl.size_margin("x" * 100, None) == ("", []),
          "size-margin: with no budget configured NOTHING is reported and nothing costs anything")

    data = load_json(plugin / "config" / "harness.example.json")
    if isinstance(data, dict):
        check("doc_size_budget" in data and data["doc_size_budget"] is None,
              "size-margin: harness.example.json must declare `doc_size_budget`, defaulting to null")


def validate_template_skill_consistency():
    """v1.14.0 (C) — where a template and a skill both show the same artifact, they must show the SAME
    FORM, and the working-doc template must carry `Current phase:`.

    v1.13.0 found `templates/ticket.md` shipping a five-field `RECALL:` line missing exactly the field
    the field omitted: the agent was obeying the wrong one of two shipped texts. That check required
    every REGISTERED canonical to appear verbatim somewhere. This generalises it to EVERY labelled
    artifact shown in both a template and a skill, registered or not — which is how the two forms of the
    `Reviewed at` marker were found.

    Two citation tolerances, the same ones the registered check already applies: a form that is a
    PREFIX of a longer one is a citation, and a `…` elsewhere than a trailing `, …` elides part of the
    line rather than competing with it."""
    plugin = ROOT / "plugins" / "mango"
    ticket = plugin / "templates" / "ticket.md"
    if not check(ticket.exists(), "tpl-consistency: templates/ticket.md is missing"):
        return
    body = ticket.read_text(encoding="utf-8")

    # --- `Current phase:` — the field whose absence made the missing-when-required axis unrunnable.
    check(re.search(r"^- \*\*Current phase:\*\*", body, re.MULTILINE) is not None,
          "tpl-consistency: templates/ticket.md's `Session status` block must carry `Current phase:` — "
          "a working doc that drops it makes check_lines.py's missing-when-required axis report "
          "not-checkable, which is UNVERIFIED, not clean")
    for name in ("refine", "analysis", "design", "execute", "review", "finalise", "quick"):
        skill = skill_text(name)
        if "Session status" not in skill:
            continue
        check(re.search(r"`Current phase:`", skill) is not None,
              f"tpl-consistency: {name} writes `Session status`, so it must PRESERVE the template's "
              f"`Current phase:` field — the template carrying it is worthless if a phase overwrites "
              f"the block without it")
        check(re.search(r"missing-when-required", skill) is not None,
              f"tpl-consistency: {name} must say WHAT reads `Current phase:` (the missing-when-required "
              f"axis), so the field is not silently dropped as decoration")

    # --- the generalised same-artifact / same-form check.
    def labelled_spans(paths):
        found = {}
        for path in paths:
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            for line in text.splitlines():
                for span in re.findall(r"`([^`]+)`", line):
                    span = span.strip().replace("\\|", "|")
                    m = re.match(r"^(.{2,60}?)<[a-zA-Z]", span)
                    if not m:
                        continue
                    label = m.group(1).strip()
                    if not re.match(r"^[A-Za-z][A-Za-z0-9 _-]*:?$", label):
                        continue
                    found.setdefault(label, {}).setdefault(span, set()).add(
                        str(path.relative_to(ROOT)))
        return found

    in_templates = labelled_spans(sorted(plugin.glob("templates/*.md")))
    in_skills = labelled_spans(sorted(plugin.glob("skills/*/*.md")))
    shared = sorted(set(in_templates) & set(in_skills))
    check(len(shared) >= 15,
          f"tpl-consistency: only {len(shared)} artifact(s) are shown in BOTH a template and a skill — "
          f"the check has stopped seeing the surface it is meant to compare")
    for label in shared:
        forms = {}
        for source in (in_templates[label], in_skills[label]):
            for span, where in source.items():
                forms.setdefault(span, set()).update(where)
        real = [f for f in forms
                if "…" not in f.replace(", …", "")
                and not any(other != f and other.startswith(f) for other in forms)]
        check(len(real) <= 1,
              f"tpl-consistency: the artifact `{label}` is shown in {len(real)} different forms across "
              f"the shipped templates and skills. An agent emitting either is complying with one of two "
              f"shipped texts, so a 'deviation' is not even well defined. Found: "
              + " ;; ".join(f"`{f}` -> {sorted(forms[f])}" for f in sorted(real)))


def validate_readme_eval_claim():
    """v1.16.0 — the root README's eval claim carries a NUMBER, so it is enforced rather than left to
    age. The claim it enforces changed with the retirement: mango has no behavioural regression
    suite, it has a per-skill smoke guard of a stated number of fixtures. CONTRIBUTING's release
    checklist says every Maturity claim must map to a repo source; this is the source for that one,
    and a claim nothing checks is how the README sat two versions behind before."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    actual = len(list((ROOT / "tests" / "eval" / "fixtures").glob("*.md")))
    m = re.search(r"per-skill smoke guard of (\d+) fixtures", readme)
    if not check(m is not None,
                 "readme-claim: the root README's Maturity section must state the guard's fixture "
                 "count as a number — an unenforced claim cannot go stale loudly"):
        return
    check(int(m.group(1)) == actual,
          f"readme-claim: the root README claims {m.group(1)} guard fixtures; tests/eval/fixtures "
          f"holds {actual}. A README that over- or under-claims is the same defect class mango "
          f"exists to prevent.")
    # v1.17.4 — the Maturity detail moved to docs/MATURITY.md. The root README keeps the two claims
    # above and must still lead to the detail, and the detail must exist: a pointer to a missing page,
    # or a summary with no route to its record, would hide the record rather than relocate it.
    detail = ROOT / "docs" / "MATURITY.md"
    check(detail.exists(),
          "readme-claim: docs/MATURITY.md is missing — the root README's Maturity summary points to it")
    check("docs/MATURITY.md" in readme,
          "readme-claim: the root README's Maturity section must link docs/MATURITY.md")
    check("principles/maturity.md" in readme,
          "readme-claim: the root README must point at plugins/mango/principles/maturity.md, the single "
          "source of the Experimental labels")


def validate_tracker_local_mode():
    """v1.18.0 — `"tracker": { "mode": "local" }` lets a project run with no tracker: tickets are files
    in `tickets_dir`, no tracker read or write happens, and finalise prints the tracker update instead of
    running it. The boundary this guards: local mode is DECLARED, never inferred — a missing `tracker` key
    is still a doctor ❌, an unknown mode is a ❌, and local mode without an existing `tickets_dir` is a ❌.
    Each surface that reads the ticket or writes the tracker must carry its local-mode branch, or a run in
    local mode would fall through to a tracker call it has no tracker for."""
    doctor, analysis, review = skill_text("doctor"), skill_text("analysis"), skill_text("review")
    finalise, init = skill_text("finalise"), skill_text("init")
    check(re.search(r'`tracker\.mode` = `"local"`', doctor) is not None,
          "local-mode: doctor check 4 must branch on `tracker.mode` = \"local\"")
    check(re.search(r"tickets_dir` is set \*\*and\*\* that directory exists", doctor) is not None,
          "local-mode: doctor must pass local mode only when tickets_dir is set AND exists")
    check(re.search(r"unknown `tracker\.mode`", doctor) is not None,
          "local-mode: doctor must reject an unknown tracker.mode value as a fail")
    check(re.search(r"never read as local mode", doctor) is not None,
          "local-mode: doctor must state a missing tracker key is never read as local mode")
    check(re.search(r"set \\?`tracker\.cli` to your tracker write command", doctor) is not None,
          "local-mode: doctor's tracker fail must keep the tracker.cli remediation")
    check(re.search(r"<config\.tickets_dir>/<KEY>\.md`\s*\n?\s*— no tracker call, no paste", analysis)
          is not None,
          "local-mode: analysis must read <tickets_dir>/<KEY>.md in local mode, with no tracker call or paste")
    check(re.search(r'tracker\.mode: "local"`, from `<config\.tickets_dir>/<KEY>\.md`', review) is not None,
          "local-mode: review must re-read the raw ticket from <tickets_dir>/<KEY>.md in local mode")
    check("manual — local mode" in finalise
          and re.search(r"run \*\*no\*\* tracker command", finalise) is not None,
          "local-mode: finalise must list tracker actions as `manual — local mode` and run no tracker "
          "command for them")
    check(re.search(r"only on the user's yes", init) is not None,
          "local-mode: init must write local mode only on the user's yes, never because answers are blank")
    example = load_json(ROOT / "plugins" / "mango" / "config" / "harness.example.json") or {}
    mode_doc = (example.get("tracker") or {}).get("//mode", "")
    check('"local"' in mode_doc and "tickets_dir" in mode_doc,
          "local-mode: harness.example.json must document tracker.//mode (\"local\", tickets_dir)")


def validate_harness_minimal():
    """v1.18.1 — config/harness.minimal.json is the hand-fill starting point. It must carry exactly
    the keys doctor check 2 requires (parsed from doctor, so the two cannot drift), declare local mode
    with tickets_dir, invent no key harness.example.json does not ship, and be named by both READMEs
    and the example's header comment, so nobody copies a config doctor would reject on check 2."""
    plugin = ROOT / "plugins" / "mango"
    path = plugin / "config" / "harness.minimal.json"
    if not check(path.exists(), "harness-minimal: config/harness.minimal.json is missing"):
        return
    minimal = load_json(path)
    if not check(isinstance(minimal, dict), "harness-minimal: harness.minimal.json must be a JSON object"):
        return
    doctor = skill_text("doctor")
    m = re.search(r"\*\*Required keys present\.\*\*(.*?)all exist", doctor, re.S)
    required = re.findall(r"`([a-z_]+)`", m.group(1)) if m else []
    check(len(required) >= 5,
          "harness-minimal: cannot read doctor check 2's required-key list (expected 5 or more keys)")
    for key in required:
        check(key in minimal, f"harness-minimal: doctor check 2 requires '{key}' but harness.minimal.json omits it")
    check(minimal.get("tracker") == {"mode": "local"},
          "harness-minimal: tracker must be exactly {\"mode\": \"local\"} (the no-tracker starting point)")
    check(isinstance(minimal.get("tickets_dir"), str) and minimal.get("tickets_dir"),
          "harness-minimal: local mode needs a non-empty tickets_dir")
    check("pr_host" in minimal, "harness-minimal: harness.minimal.json must carry pr_host (finalise opens the PR with it)")
    example = load_json(plugin / "config" / "harness.example.json") or {}
    for key in minimal:
        if key.startswith("//"):
            continue
        check(key in example, f"harness-minimal: key '{key}' is not shipped in harness.example.json")
    check("harness.minimal.json" in str(example.get("//", "")),
          "harness-minimal: harness.example.json's header comment must point at harness.minimal.json")
    # v1.19.1 — harness.example.json is grouped REQUIRED / RECOMMENDED / ADVANCED, and the REQUIRED
    # group is exactly doctor check 2's list, so a reader can tell what to fill first.
    keys = list(example)
    marks = [k for k in keys if k.startswith("//== ")]
    check([m.split(" ")[1] for m in marks] == ["REQUIRED", "RECOMMENDED", "ADVANCED"],
          f"harness-minimal: harness.example.json must carry //== REQUIRED, RECOMMENDED, ADVANCED section markers in order, found {marks}")
    if len(marks) == 3:
        req = [k for k in keys[keys.index(marks[0]) + 1:keys.index(marks[1])] if not k.startswith("//")]
        check(sorted(req) == sorted(required),
              f"harness-minimal: harness.example.json's REQUIRED group must be exactly doctor check 2's keys {required}, found {req}")
    for rel in ("README.md", "plugins/mango/README.md"):
        try:
            text = (ROOT / rel).read_text(encoding="utf-8")
        except OSError:
            text = ""
        check("config/harness.minimal.json" in text, f"harness-minimal: {rel} must name config/harness.minimal.json")
        # v1.19.1 — doctor check 3 fails on a missing rule book, so the hand-fill path must say to create one.
        check(re.search(r"create the rule book file at `rulebook_path`", text, re.I) is not None,
              f"harness-minimal: {rel} must tell a hand-filler to create the rule book at rulebook_path "
              "(doctor check 3 fails when it does not exist)")
    check("rule book file at rulebook_path" in str(minimal.get("//", "")),
          "harness-minimal: harness.minimal.json's comment must say to create the rule book at rulebook_path")


def validate_release_workflow():
    """v1.18.2 — .github/workflows/release.yml tags v<version> from plugin.json and publishes the
    CHANGELOG entry as the notes. Keep the parts that make it safe: the extractor finds the current
    version's entry, the deterministic gates run before publishing, an existing tag is never re-made,
    and the publish step runs only on a push (a pull request is a dry run)."""
    wf_path = ROOT / ".github" / "workflows" / "release.yml"
    if not check(wf_path.exists(), "release: .github/workflows/release.yml is missing"):
        return
    wf = wf_path.read_text(encoding="utf-8")
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import release_notes
    except ImportError as exc:
        check(False, f"release: cannot import scripts/release_notes.py ({exc})")
        return
    finally:
        sys.path.pop(0)
    version = release_notes.plugin_version()
    check(bool(release_notes.changelog_entry(version)),
          f"release: release_notes.py finds no CHANGELOG entry for the current version [{version}]")
    sample = "## [2.0.0] - x\n\nnew body\n\n## [1.0.0] - y\n\nold body\n"
    check(release_notes.changelog_entry("2.0.0", sample) == "new body"
          and release_notes.changelog_entry("1.0.0", sample) == "old body"
          and release_notes.changelog_entry("3.0.0", sample) == "",
          "release: changelog_entry must return exactly one entry's body, and '' for a missing version")
    gates = wf.find("python3 scripts/validate.py")
    publish = wf.find("gh release create")
    check(gates != -1 and publish != -1 and gates < publish,
          "release: release.yml must run validate.py before `gh release create`")
    check("python3 tests/envelope/test_envelope.py" in wf,
          "release: release.yml must run the harness script suite before publishing")
    steps = re.split(r"(?m)^\s*- name:", wf)
    publish_steps = [st for st in steps if "gh release create" in st]
    check(len(publish_steps) == 1
          and "if: github.event_name == 'push' && steps.meta.outputs.exists == 'false'" in publish_steps[0],
          "release: `gh release create` must run in one step, only on a push and only when the tag does not exist")
    check(re.search(r"(?m)^\s+branches: \[main\]", wf) is not None,
          "release: the publishing trigger must be limited to pushes on main")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check(re.search(r"/plugin marketplace add cuongdinhngo/mango-plugins#v\d+\.\d+\.\d+", readme) is not None,
          "release: root README must show pinning the marketplace by tag (`owner/repo#v<version>`)")
    # v1.19.1 — a pin example copied verbatim must install the CURRENT version, not an older tag that
    # lacks the newest skills; and the badge is the README's one current-version claim.
    pins = re.findall(r"/plugin marketplace add cuongdinhngo/mango-plugins#v(\d+\.\d+\.\d+)", readme)
    check(bool(pins) and all(v == version for v in pins),
          f"release: every README pin example must name the current version v{version}, found {pins}")
    check(f"version-{version}-blue" in readme,
          f"release: root README version badge must read {version}")


def validate_root_readme_docs():
    """v1.19.1 — the root README routes to the adoption and cost pages, which must exist. docs/COST.md
    holds measured rows only: a data row without a run date is the fabricated-number shape this check
    refuses. Its one-screen limit (120 lines) is the README budget in validate_doc_budgets."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for rel in ("docs/ADOPTION.md", "docs/COST.md", "docs/STABILITY.md"):
        check((ROOT / rel).exists(), f"root-readme: {rel} is missing")
        check(rel in readme, f"root-readme: README.md must link {rel}")
    cost = ROOT / "docs" / "COST.md"
    if cost.exists():
        rows = [l for l in cost.read_text(encoding="utf-8").splitlines()
                if l.startswith("|") and not l.startswith("| Lane") and not set(l) <= set("|- ")]
        for row in rows:
            check(re.search(r"\d{4}-\d{2}-\d{2}\s*\|\s*$", row) is not None,
                  f"root-readme: docs/COST.md row has no run date in its last column (measured rows only): {row[:80]}")
        check(bool(rows) or "No measurements are recorded yet" in cost.read_text(encoding="utf-8"),
              "root-readme: docs/COST.md with no rows must say plainly that no measurements are recorded yet")
        validate_cost_rows(cost.read_text(encoding="utf-8"))


def validate_cost_rows(text):
    """1.23.0 — a docs/COST.md row is aggregate-only: exactly ticket_stats.py's FIELDS as columns, and
    every cell in its field's shape (a number, a fixed word, a version, a date). A ticket key, a path, a
    name or any prose in a cell is refused, so real-project data cannot ride a row into this repo."""
    sys.path.insert(0, str(ROOT / "plugins" / "mango" / "scripts"))
    try:
        import ticket_stats as ts                               # noqa: PLC0415 - loaded on demand
    except ImportError as exc:                                  # pragma: no cover - import guard
        check(False, f"cost: cannot import ticket_stats.py ({exc})")
        return
    heads = [head for _, head, _ in ts.FIELDS]
    tables = [l for l in text.splitlines() if l.startswith("|") and not set(l) <= set("|-: ")]
    check(bool(tables) and [c.strip() for c in tables[0].strip("|").split("|")] == heads,
          f"cost: docs/COST.md's table header must be exactly ticket_stats.py's columns: {' | '.join(heads)}")
    for row in tables[1:]:
        cells = [c.strip() for c in row.strip("|").split("|")]
        check(len(cells) == len(ts.FIELDS),
              f"cost: docs/COST.md row has {len(cells)} cells, not {len(ts.FIELDS)} (aggregate fields only)")
        for (key, _, _), cell in zip(ts.FIELDS, cells):
            check(ts.PATTERNS[key].match(cell) is not None,
                  f"cost: docs/COST.md cell for {key} is outside its shape {ts.PATTERNS[key].pattern} — "
                  "aggregate fields only, paste the row ticket_stats.py --row prints")


BUDGET_LEDGER = ROOT / "docs" / "budgets.json"
BUDGET_EXEMPT_NAMES = {"CHANGELOG.md", "RATIONALE.md", "CLAUDE.md"}
BUDGET_EXEMPT_PREFIXES = ("docs/templates/", "docs/reference/", "tests/eval/history/")


def budget_targets():
    """Every budgeted file → (unit, budget). budget None = ratchet only (never grows without an entry).
    The classification is docs/WRITING.md's *Two kinds of text* and *Page types and budgets* table;
    a human doc of no other type is budgeted as a Concept page."""
    plugin = ROOT / "plugins" / "mango"
    out = {}

    def add(path, unit, budget):
        rel = path.relative_to(ROOT).as_posix()
        if (not path.is_file() or any(part.startswith(".") for part in Path(rel).parts)
                or path.name in BUDGET_EXEMPT_NAMES or rel.startswith(BUDGET_EXEMPT_PREFIXES)):
            return
        out[rel] = (unit, budget)

    human = [ROOT / "README.md", ROOT / "CONTRIBUTING.md", plugin / "README.md"]
    human += sorted((ROOT / "docs").rglob("*.md")) + sorted((ROOT / "tests").rglob("README.md"))
    for path in human:
        rel = path.relative_to(ROOT).as_posix()
        if path.name == "README.md":
            budget = 120
        elif rel == "docs/ROADMAP.md":
            budget = 150
        elif rel.startswith("docs/howto/"):
            budget = 80
        else:
            budget = 200
        add(path, "lines", budget)
    for path in sorted((plugin / "skills").rglob("*.md")):
        add(path, "words", 2000)
    for path in (sorted((plugin / "agents").rglob("*.md")) + sorted((plugin / "principles").rglob("*.md"))
                 + sorted((plugin / "templates").rglob("*.md")) + [plugin / "PRINCIPLES.md"]):
        add(path, "words", None)
    return out


def budget_measure(rel, unit):
    text = (ROOT / rel).read_text(encoding="utf-8")
    return len(text.splitlines()) if unit == "lines" else len(text.split())


def budget_problems(targets, sizes, ledger):
    """Pure core of the ratchet: targets {rel: (unit, budget)}, sizes {rel: n}, ledger {unit: {rel: n}}.
    Returns the list of failure messages (empty = within the ratchet)."""
    problems = []
    for rel, (unit, budget) in sorted(targets.items()):
        size = sizes[rel]
        entry = ledger.get(unit, {}).get(rel)
        if entry is None:
            if budget is None:
                problems.append(f"budget: {rel} is ratchet-only runtime text with no entry in docs/budgets.json — "
                                f"add `\"{rel}\": {size}` under `{unit}` by hand, with the reason in the PR")
            elif size > budget:
                problems.append(f"budget: {rel} is {size} {unit}; its page type allows {budget} — split it or move "
                                "detail to another page (docs/WRITING.md)")
            continue
        if size > entry:
            problems.append(f"budget: {rel} grew to {size} {unit}, beyond its recorded {entry} — cut it back; raising "
                            "the entry needs a PR that says why the text could not be moved or cut")
        elif size < entry:
            problems.append(f"budget: {rel} is {size} {unit} but docs/budgets.json records {entry} — run "
                            "`python3 scripts/validate.py --update-budgets` to lower it")
        if budget is not None and size <= budget:
            problems.append(f"budget: {rel} is within its {budget}-{unit} budget — run "
                            "`python3 scripts/validate.py --update-budgets` to remove its entry")
    for unit, entries in sorted(ledger.items()):
        for rel in sorted(entries):
            if targets.get(rel, (None,))[0] != unit:
                problems.append(f"budget: docs/budgets.json names {rel} under `{unit}`, which is not a budgeted "
                                f"file in that unit — run `python3 scripts/validate.py --update-budgets`")
    return problems


def budget_ledger_read():
    data = load_json(BUDGET_LEDGER) if BUDGET_LEDGER.exists() else None
    if not check(isinstance(data, dict), "budget: docs/budgets.json is missing or not a JSON object"):
        return None
    ledger = {unit: data.get(unit, {}) for unit in ("lines", "words")}
    check(all(isinstance(v, dict) and all(isinstance(n, int) for n in v.values()) for v in ledger.values())
          and set(data) <= {"_about", "lines", "words"},
          "budget: docs/budgets.json holds `_about`, `lines` and `words` only, each a map of path → integer")
    return ledger


def update_budgets():
    """`--update-budgets`: ONLY lowers entries to the measured size and removes entries that are within
    budget or no longer budgeted. It never raises an entry and never adds one."""
    ledger = budget_ledger_read()
    if ledger is None:
        return
    targets = budget_targets()
    data = json.loads(BUDGET_LEDGER.read_text(encoding="utf-8"))
    for unit, entries in ledger.items():
        kept = {}
        for rel, entry in sorted(entries.items()):
            if targets.get(rel, (None,))[0] != unit:
                print(f"update-budgets: removed {rel} (not a budgeted file in {unit})")
                continue
            size, budget = budget_measure(rel, unit), targets[rel][1]
            if budget is not None and size <= budget:
                print(f"update-budgets: removed {rel} ({size} {unit}, within its {budget} budget)")
                continue
            if size < entry:
                print(f"update-budgets: lowered {rel} {entry} → {size} {unit}")
            kept[rel] = min(entry, size)
        data[unit] = kept
    BUDGET_LEDGER.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_doc_budgets():
    """docs/WRITING.md — every page has a size budget; a file over it is recorded in docs/budgets.json and
    may not grow. The root README's one-screen limit is the first entry of this mechanism."""
    # The core, on synthetic data: grow → fail, shrink without lowering → fail, over budget → fail.
    t = {"a.md": ("lines", 120), "b.md": ("words", None)}
    check(budget_problems(t, {"a.md": 130, "b.md": 10}, {"lines": {"a.md": 130}, "words": {"b.md": 10}}) == [],
          "budget: the ratchet must pass a ledger that matches the measured sizes")
    check(len(budget_problems(t, {"a.md": 131, "b.md": 10}, {"lines": {"a.md": 130}, "words": {"b.md": 10}})) == 1,
          "budget: a recorded file that grows must fail")
    check(len(budget_problems(t, {"a.md": 129, "b.md": 10}, {"lines": {"a.md": 130}, "words": {"b.md": 10}})) == 1,
          "budget: a recorded file that shrinks without lowering its entry must fail")
    check(len(budget_problems(t, {"a.md": 121, "b.md": 10}, {"words": {"b.md": 10}})) == 1,
          "budget: a file not in the ledger over its type's budget must fail")
    check(len(budget_problems(t, {"a.md": 100, "b.md": 10}, {})) == 1,
          "budget: ratchet-only runtime text with no entry must fail")
    check(len(budget_problems(t, {"a.md": 100, "b.md": 10}, {"words": {"b.md": 10, "gone.md": 5}})) == 1,
          "budget: an entry for a file that is not budgeted must fail")

    check(("README.md", ("lines", 120)) in budget_targets().items(),
          "budget: the root README must keep its one-screen budget of 120 lines")
    ledger = budget_ledger_read()
    if ledger is None:
        return
    targets = budget_targets()
    sizes = {rel: budget_measure(rel, unit) for rel, (unit, _) in targets.items()}
    for problem in budget_problems(targets, sizes, ledger):
        check(False, problem)

    sys.path.insert(0, str(ROOT / "scripts"))
    import measure_runtime                                     # noqa: PLC0415 - loaded on demand
    try:
        rows = measure_runtime.measure()
    except FileNotFoundError as exc:
        rows = []
        check(False, f"budget: scripts/measure_runtime.py lists plugins/mango/{exc}, which does not exist")
    check(len(rows) == len(measure_runtime.FULL_RUN) and all(n > 0 for _, n in rows),
          "budget: scripts/measure_runtime.py must measure every file of its full-run definition")


PROTOCOL_NON_LINE_WORDS = {"BROKEN", "HOLDING", "MISSING", "LGTM", "UNVERIFIED"}


def protocol_problems(text, grammars, not_counted):
    """docs/PROTOCOL.md against the counted-line registry. Pure: returns failure messages.

    (1) every ALL-CAPS backtick name is a registered grammar, a documented non-counted label, a verdict
        state word, or sits in Planned text (its own line, or the nearest heading / bold lead above it,
        says Planned);
    (2) the page never spells out the grammar of a token the registry already has — one fact, one place;
    (3) the version table has a row for the version and revision in the page's title, whose plugin
        cell is the version the 30-second box says the protocol formalises."""
    problems = []
    lines = text.splitlines()
    context = ""
    for line in lines:
        if line.startswith("#") or line.startswith("**"):
            context = line
        planned = "Planned" in line or "Planned" in context
        for name in re.findall(r"`([A-Z][A-Z0-9 -]*[A-Z0-9])`", line):
            if name in grammars or name in not_counted or name in PROTOCOL_NON_LINE_WORDS or planned:
                continue
            problems.append(f"protocol: docs/PROTOCOL.md names `{name}`, which check_lines.py has no grammar "
                            "for, and the text does not mark it Planned")
    for token in grammars:
        spelled = re.compile(rf"(^|`)\s*{re.escape(token)}:\s*[^`]*<[a-zA-Z]")
        for line in lines:
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))] if line.startswith("|") else []
            in_table = bool(cells) and cells[0] == f"`{token}`" and any(
                re.search(r"`[^`]*<[a-zA-Z]", c) for c in cells[1:])
            if spelled.search(line) or in_table:
                problems.append(f"protocol: docs/PROTOCOL.md spells out the grammar of `{token}`, which "
                                "check_lines.py already registers — keep its name, identity and clean condition "
                                "and link the generated reference instead")
                break
    head = re.search(r"^# .*\b(v\d+\.\d+)\b.*?(?:revision (\d+))?\)?\s*$", text, re.MULTILINE)
    formalises = re.search(r"formalises `(\d+\.\d+\.\d+)`", text)
    if not head or not formalises:
        problems.append("protocol: docs/PROTOCOL.md's title must name its version (`v0.x`, optional "
                        "`revision N`) and its 30-second box the plugin version it formalises")
        return problems
    version, revision = head.group(1), int(head.group(2) or 1)
    found = False
    for line in lines:
        m = re.match(rf"^\|\s*{re.escape(version)}(?: rev (\d+)(?:[–-](\d+))?)?\s*\|\s*([^|]+?)\s*\|", line)
        if not m:
            continue
        low = int(m.group(1) or 1)
        high = int(m.group(2) or low)
        if low <= revision <= high and m.group(3) == formalises.group(1):
            found = True
    if not found:
        problems.append(f"protocol: docs/PROTOCOL.md's version table has no row for {version} revision "
                        f"{revision} at plugin {formalises.group(1)}")
    return problems


def validate_protocol_grammar():
    """docs/PROTOCOL.md §8 — a grammar lives in one place. The page names counted lines; check_lines.py
    owns their grammar. Registry names come from importing check_lines, never from parsing its text."""
    path = ROOT / "docs" / "PROTOCOL.md"
    if not check(path.exists(), "protocol: docs/PROTOCOL.md is missing"):
        return
    sys.path.insert(0, str(ROOT / "plugins" / "mango" / "scripts"))
    try:
        import check_lines as cl                               # noqa: PLC0415 - loaded on demand
    except Exception as exc:                                   # noqa: BLE001 - report, never crash
        check(False, f"protocol: cannot import check_lines.py ({exc})")
        return
    grammars, not_counted = set(cl.GRAMMARS), set(cl.NOT_COUNTED)

    head = "# P — v0.1 (Draft, revision 2)\n> formalises `1.0.0`\n"
    table = "| v0.1 | 1.0.0 | a |\n| v0.1 rev 2 | 1.0.0 | b |\n"
    check(protocol_problems(head + "`CLARIFICATION` counts.\n" + table, grammars, not_counted) == [],
          "protocol: a page naming a registered line, with a matching version row, must pass")
    check(len(protocol_problems(head + "`CLARIFICATIONS` counts.\n" + table, grammars, not_counted)) == 1,
          "protocol: a renamed counted line must fail")
    check(protocol_problems(head + "**X — Planned.** `NEWLINE` lines.\n" + table, grammars, not_counted) == [],
          "protocol: a name in Planned text may be unregistered")
    check(len(protocol_problems(head + "`CLARIFICATION: <M> raised`\n" + table, grammars, not_counted)) == 1,
          "protocol: a copied grammar of a registered line must fail")
    check(len(protocol_problems(head + "| `CLARIFICATION` | `<M> raised` |\n" + table, grammars, not_counted)) == 1,
          "protocol: a registered grammar in a table row must fail")
    check(len(protocol_problems(head.replace("revision 2", "revision 3") + table, grammars, not_counted)) == 1,
          "protocol: a title revision with no version-table row must fail")

    for problem in protocol_problems(path.read_text(encoding="utf-8"), grammars, not_counted):
        check(False, problem)


def validate_golden_e2e():
    """The golden e2e (tests/e2e/) dispatches a full unattended lifecycle, so its cost guard is
    structural: the workflow runs on demand only, never on a schedule, push or pull_request; the run
    refuses to start outside CI without --local; the PR host is a test double; and the free judge
    self-test runs in validate.yml so the judge cannot rot unnoticed."""
    e2e = ROOT / "tests" / "e2e"
    for name in ("make_sample.sh", "run.sh", "assert_run.py", "test_assert_run.py", "README.md"):
        check((e2e / name).exists(), f"golden-e2e: tests/e2e/{name} is missing")
    wf = ROOT / ".github" / "workflows" / "e2e.yml"
    if check(wf.exists(), "golden-e2e: .github/workflows/e2e.yml is missing"):
        text = wf.read_text(encoding="utf-8")
        on = text[text.find("\non:"):text.find("\njobs:")]
        check("workflow_dispatch" in on,
              "golden-e2e: e2e.yml must run on workflow_dispatch")
        check(re.search(r"^\s+(push|pull_request|schedule)\s*:", on, re.M) is None,
              "golden-e2e: e2e.yml must never run on push, pull_request or a schedule (it costs tokens)")
    run = (e2e / "run.sh").read_text(encoding="utf-8") if (e2e / "run.sh").exists() else ""
    check('"${CI:-}" != "true"' in run and "--local" in run,
          "golden-e2e: run.sh must refuse to start outside CI without --local")
    check('PATH="$SAMPLE/bin:$PATH"' in run and "-u GH_TOKEN" in run and "-u GITHUB_TOKEN" in run,
          "golden-e2e: run.sh must put the gh test double first on PATH and drop GitHub tokens")
    check((e2e / "denials.py").exists() and 'python3 "$HERE/denials.py"' in run,
          "golden-e2e: run.sh must report every tool call the allowlist denied (tests/e2e/denials.py), "
          "subagents included")
    check(re.search(r"bypassPermissions|dangerously-skip-permissions", run) is None
          and "--permission-mode auto" in run and "--allowedTools" in run,
          "golden-e2e: run.sh must dispatch under auto mode and an allowlist, never with permissions bypassed")
    check('--add-dir "$TMP"' in run,
          "golden-e2e: run.sh must give the dispatch its own temp tree (--add-dir \"$TMP\"), where the plugin clone lives")
    sample = (e2e / "make_sample.sh").read_text(encoding="utf-8") if (e2e / "make_sample.sh").exists() else ""
    check("never contacts any server" in sample and "--bare" in sample,
          "golden-e2e: make_sample.sh must use a local bare remote and a gh test double")
    vwf = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
    check("python3 tests/e2e/test_assert_run.py" in vwf,
          "golden-e2e: validate.yml must run the judge self-test on every push")


def validate_challenge_standalone():
    """v1.19.0 — /mango:challenge reuses the ONE shipped challenger brief. A second challenger agent,
    or a challenge skill that drops the review-scoping note, would split the independent check into
    two definitions that can drift apart."""
    agents = sorted(p.name for p in (ROOT / "plugins" / "mango" / "agents").glob("*challenger*.md"))
    check(agents == ["challenger.md"],
          f"challenge: agents/ must hold exactly one challenger brief (challenger.md), found {agents}")
    review = skill_text("review")
    check(re.search(r"challenger-dispatch decision in the lifecycle \(`/mango:challenge` runs outside it\)",
                    review) is not None,
          "challenge: review must scope its single challenger-dispatch claim to the lifecycle and name "
          "/mango:challenge as running outside it")
    # v1.19.1 — the zero-config entry point leads the root README, and is introduced exactly once.
    readme = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    head = "\n".join(readme[:40])
    check("/mango:challenge" in head,
          "challenge: /mango:challenge must appear in the first 40 lines of the root README (Try it in 2 minutes)")
    check(sum(line.count("/mango:challenge") for line in readme) == 1,
          "challenge: the root README must introduce /mango:challenge exactly once")


def validate_spec_reviewer():
    """Track S1 — the spec reviewer's fresh context is a host pin, not prose: a read-only allow-list with
    no shell, and no CLAUDE.md at start (docs/spikes/spec-track-host.md). Removing either breaks the
    independence the spec-review verdict claims."""
    path = ROOT / "plugins" / "mango" / "agents" / "spec-reviewer.md"
    if not check(path.exists(), "spec-reviewer: agents/spec-reviewer.md is missing"):
        return
    fm = parse_frontmatter(path)
    tools = {t.strip() for t in fm.get("tools", "").split(",") if t.strip()}
    check(tools == {"Read", "Grep", "Glob"},
          f"spec-reviewer: `tools:` must be exactly Read, Grep, Glob (found {sorted(tools)}) — no Bash, no writer")
    check(str(fm.get("omitClaudeMd", "")).strip().lower() == "true",
          "spec-reviewer: `omitClaudeMd: true` must stay — the reviewer starts without CLAUDE.md")
    check(bool(fm.get("model")) and "haiku" not in fm.get("model", "").lower(),
          "spec-reviewer: must pin a non-Haiku `model:` (it carries judgment)")
    body = path.read_text(encoding="utf-8")
    check("LENS RESULT: <lens> | completed | <b> blocker | <m> major | <n> nit" in body,
          "spec-reviewer: the brief must end with the fixed LENS RESULT line the skills detect `not run` by")
    principle = (ROOT / "plugins" / "mango" / "principles" / "spec-review.md").read_text(encoding="utf-8")
    for skill in ("spec-review", "spec", "brainstorm"):
        text = skill_text(skill)
        check("CONTEST" not in text or "principles/spec-review.md" in text,
              f"spec-reviewer: skills/{skill} must point at principles/spec-review.md for the resolve rules")
        check("Never contest a comprehension finding" not in text,
              f"spec-reviewer: skills/{skill} must not copy the resolve rules; they live in principles/spec-review.md")
    check("Never contest a comprehension finding" in principle,
          "spec-reviewer: principles/spec-review.md must keep the resolve rules")


def validate_delegation_agents():
    """v1.17.0 — the two Sonnet rows of the delegation map (implement, explore) are a CHOICE OF AGENT,
    pinned by frontmatter, exactly as `review` picks `reviewer` vs `reviewer-max`. Before this they
    were prose: execute said "Sonnet" and analysis fanned out the host's built-in Explore, and both ran
    on whatever model the main loop drove. These checks keep the pin, the dispatch, the high-stakes
    exception, the escalation hand-back and the ledger rows from silently falling back to prose."""
    plugin = ROOT / "plugins" / "mango"
    agents = {}
    for name in ("implementer", "explorer"):
        path = plugin / "agents" / f"{name}.md"
        if not check(path.exists(), f"delegation: agents/{name}.md is missing"):
            continue
        fm = parse_frontmatter(path)
        check(fm.get("name") == name, f"delegation: agents/{name}.md frontmatter name must be '{name}'")
        model = fm.get("model", "")
        check(bool(model), f"delegation: agents/{name}.md must pin a `model:` — the pin IS the mechanism")
        check("haiku" not in model.lower(),
              f"delegation: agents/{name}.md must never be pinned to Haiku (it carries judgment)")
        agents[name] = (fm, path.read_text(encoding="utf-8"))

    if "explorer" in agents:
        fm, _ = agents["explorer"]
        denied = {t.strip() for t in fm.get("disallowedTools", "").split(",")}
        check({"Write", "Edit"} <= denied, "delegation: explorer must disallow Write and Edit (read-only)")
    if "implementer" in agents:
        _, body = agents["implementer"]
        check("implementer" not in CRITIC_AGENTS,
              "delegation: implementer is a worker, not a critic — it must not be in CRITIC_AGENTS")
        for pat, why in (
            (r"approved change list", "it implements ONLY the approved change list"),
            (r"[Nn]ever reformat lines", "the untouched-lines rule"),
            (r"[Ff]ormat-scope", "the format-scope rule"),
            (r"[Cc]ommit per logical unit", "commit per logical unit"),
            (r"no AI co-author trailer", "the no-co-author-trailer rule"),
            (r"stuck_threshold", "the stuck-detector STOP"),
            (r"design invalidated", "the design-invalidated STOP"),
            (r"never improvise", "STOP and return, never work around"),
            (r"<KEY>\.work\.md", "it never edits the working doc"),
            (r"verbatim", "test output is pasted verbatim"),
            (r'"done", "clean"', "it never self-declares done/clean"),
            (r"high_stakes_paths", "it STOPs on an undeclared high-stakes touch"),
            (r"BASELINE:", "the baseline-aware Definition of Done"),
            (r"[Nn]ever re-record a golden", "the changed-golden rule (STOP, never re-record)"),
        ):
            check(re.search(pat, body) is not None, f"delegation: agents/implementer.md must carry {why}")

    execute, analysis, review = skill_text("execute"), skill_text("analysis"), skill_text("review")
    for pat, why in (
        (r"dispatch the `implementer` agent", "the concrete dispatch of `implementer`"),
        (r"the recorded `BASELINE:`", "the baseline handed to `implementer`"),
        (r"config\.high_stakes_paths", "the project-declared high-stakes exception"),
        (r"security-tagged", "the security-tag high-stakes exception"),
        (r"host cannot dispatch", "the host-agnostic fallback"),
        (r"never silently", "a fallback that is recorded, never silent"),
        (r"Every STOP the `implementer` returns is an\s+Escalation", "implementer STOPs routed to Escalations"),
        (r"verification sweep on both axes", "the sweep kept on the main loop"),
    ):
        check(re.search(pat, execute) is not None, f"delegation: execute/SKILL.md must carry {why}")
    check(re.search(r"`explorer`", analysis) is not None,
          "delegation: analysis/SKILL.md must dispatch the `explorer` agent for fan-out")
    check(re.search(r"never the host's built-in\s+Explore", analysis) is not None,
          "delegation: analysis/SKILL.md must not fall back to the host's built-in Explore")
    check(re.search(r"config\.explore_fanout", analysis) is not None,
          "delegation: analysis fan-out must still be gated by config.explore_fanout")
    check(re.search(r"config\.high_stakes_paths", review) is not None,
          "delegation: review's Reviewer selection must OR in config.high_stakes_paths")
    check(re.search(r"security-tagged, \*\*or\*\* the diff touches auth", review) is not None,
          "delegation: review must keep its built-in high-stakes signals (high_stakes_paths only tightens)")

    ledger_lists = {
        "skills/solve/SKILL.md": skill_text("solve"),
        "skills/finalise/SKILL.md": skill_text("finalise"),
        "principles/token-cost.md": (plugin / "principles" / "token-cost.md").read_text(encoding="utf-8"),
        "templates/ticket.md": (plugin / "templates" / "ticket.md").read_text(encoding="utf-8"),
    }
    for rel, body in ledger_lists.items():
        check(re.search(r"extractor`?[\s,/]+`?implementer`?[\s,/]+`?explorer`?\s+fan-out", body) is not None,
              f"delegation: {rel} must list `implementer` and `explorer` among the ledger's dispatches")

    principles = (plugin / "PRINCIPLES.md").read_text(encoding="utf-8")
    check(re.search(r"\| Implement the approved change list.*`implementer` agent \(Sonnet\)", principles) is not None,
          "delegation: PRINCIPLES.md's Implement row must name the `implementer` agent")
    check(re.search(r"\| Explore: .*`explorer` agent \(Sonnet\)", principles) is not None,
          "delegation: PRINCIPLES.md's Explore row must name the `explorer` agent")

    data = load_json(plugin / "config" / "harness.example.json")
    if isinstance(data, dict):
        check(data.get("high_stakes_paths") == [] and "//high_stakes_paths" in data,
              "delegation: harness.example.json must declare `high_stakes_paths` defaulting to [] with a // note")
    # doctor must REPORT high_stakes_paths (empty key, dead glob) and must NOT require it.
    doctor = skill_text("doctor")
    check("high_stakes_paths" in doctor,
          "delegation: doctor must report `high_stakes_paths` (an empty key or a dead glob warns)")
    required = re.search(r"\*\*Required keys present\.\*\*(.*?)\n\d", doctor, re.S)
    check(required is not None and "high_stakes_paths" not in required.group(1),
          "delegation: doctor must not list `high_stakes_paths` among its required keys")
    globs = re.search(r"\*\*Project-declared path globs[^\n]*\n(.*?)(?=\n\d+[a-z]?\. |\n## |\Z)", doctor, re.S)
    body = globs.group(1) if globs else ""
    check(globs is not None and "never blocks" in globs.group(0) and "never emit a ❌" in body,
          "delegation: doctor's path-glob check must warn only - never block, never fail")
    check(re.search(r"absent or `\[\]`", body) is not None and "exactly **one** ⚠" in body,
          "delegation: doctor must emit exactly one warning when `high_stakes_paths` is absent or []")
    check("serial_classes" in body and "matches no file" in body,
          "delegation: doctor must warn per glob in high_stakes_paths / serial_classes that matches no file")


def validate_high_stakes_waiver():
    """HSP-4: a --no-reviewer waiver over a high_stakes_paths path holds only under --accept-high-stakes."""
    review = skill_text("review")
    m = re.search(r"\*\*A waiver over a high-stakes path holds only under `--accept-high-stakes`\.\*\*(.*?)(?=\n\n)",
                  review, re.S)
    check(m is not None, "high-stakes waiver: review must carry the paragraph 'A waiver over a high-stakes path holds only under --accept-high-stakes'")
    body = m.group(1) if m else ""
    for needle, what in (("scripts/high_stakes.py", "run the shipped matcher"),
                         ("quote its output", "quote the matcher's output"),
                         ("Exit 0", "say exit 0 is the only clean result"),
                         ("`could-not-run`", "treat could-not-run like a match"),
                         ("run the reviewer anyway", "run the reviewer when the override is absent"),
                         ("refused: high-stakes", "record the refused waiver"),
                         ("alone waives nothing", "say the override alone waives nothing")):
        check(needle in body, f"high-stakes waiver: review must {what} ('{needle}')")
    for skill in ("autorun", "solve"):
        check("--accept-high-stakes" in skill_text(skill),
              f"high-stakes waiver: {skill} must pass --accept-high-stakes through to review")
    check("high-stakes-override" in skill_text("autorun"),
          "high-stakes waiver: autorun must record the override in the contract's high-stakes-override header")
    script = ROOT / "plugins" / "mango" / "scripts" / "high_stakes.py"
    check(script.is_file(), "high-stakes waiver: plugins/mango/scripts/high_stakes.py must exist")
    rc_src = (ROOT / "plugins" / "mango" / "scripts" / "run_contract.py").read_text(encoding="utf-8")
    check("import high_stakes" in rc_src and "1c. HIGH-STAKES WAIVER" in rc_src,
          "high-stakes waiver: run_contract.py disclosure-seed must compute the match with high_stakes.py and write line 1c")


def validate_code_graph_in_lifecycle():
    """CA-2, CA-3, HSP-2: each using skill carries its own graph directive and its own not-available line."""
    plugin = ROOT / "plugins" / "mango"
    analysis = skill_text("analysis")
    m = re.search(r"\*\*Code graph first, when there is one\.\*\*(.*?)(?=\n\d+\. \*\*)", analysis, re.S)
    check(m is not None, "code-graph lifecycle: analysis step 8 must carry 'Code graph first, when there is one'")
    body = " ".join(m.group(1).split()) if m else ""
    for needle in ('"recommended"', "get_index_status", "find_callers", "`path:line`",
                   "code graph: not available", "Never blocks", "never run `build_or_update_index`"):
        check(needle in body, f"code-graph lifecycle: analysis's code-graph paragraph must name '{needle}'")
    design = skill_text("design")
    check("explain_path" in design and "the call and its returned" in design,
          "code-graph lifecycle: design must accept a graph call and its returned output as a traced HANDLE")
    challenger = (plugin / "agents" / "challenger.md").read_text(encoding="utf-8")
    m = re.search(r"\*\*Callers outside the diff\.\*\*(.*?)(?=\n\n|\n## )", challenger, re.S)
    check(m is not None, "code-graph lifecycle: challenger must carry the 'Callers outside the diff' step")
    body = " ".join(m.group(1).split()) if m else ""
    for needle in ("**outside** the diff", "find_callers", "not authored context", "otherwise grep",
                   "**not met** or **can't tell**", "`path:line`", "code graph: not available"):
        check(needle in body, f"code-graph lifecycle: challenger's callers step must name '{needle}'")
    explorer = (plugin / "agents" / "explorer.md").read_text(encoding="utf-8")
    check("find_callers" in explorer, "code-graph lifecycle: explorer must ask the graph before grep when it is there")
    init = skill_text("init")
    m = re.search(r"\*\*High-stakes path candidates — observed only\.\*\*(.*?)(?=\n\d+\. \*\*)", init, re.S)
    check(m is not None, "high-stakes candidates: init step 1 must carry 'High-stakes path candidates — observed only'")
    body = " ".join(m.group(1).split()) if m else ""
    for needle in ("cited", "`UNVERIFIED`", "No observation", "no candidate", "**one** question",
                   "only the globs the user confirms", '"high_stakes_paths": []', "already set", "ask nothing"):
        check(needle in body, f"high-stakes candidates: init's candidate rule must name '{needle}'")


def validate_fleet_reads_1_35():
    """1.35.0: the fleet re-checks high-stakes paths across tickets (N3); the seed never runs git in a slug
    (N4); the lifecycle passes the project's code-graph mode to check_lines, and the runner can reach the
    graph (N5); a FLEET ROW count is never a 0 from a missing section (N1)."""
    plugin = ROOT / "plugins" / "mango"
    orch = plugin / "skills" / "orchestrate"
    for name in ("fleet-end.md", "resume.md"):
        text = (orch / name).read_text(encoding="utf-8")
        check("mango_sched.py stakes" in text and "re-review before merge" in text,
              f"fleet high-stakes: orchestrate/{name} must run `mango_sched.py stakes` and list `re-review before merge`")
    fleet_end = (orch / "fleet-end.md").read_text(encoding="utf-8")
    check("Never drop or reword a `re-review` line" in fleet_end,
          "fleet high-stakes: fleet-end must forbid dropping or rewording a `re-review` line")
    check("never replace it with a count you made" in fleet_end,
          "fleet row: fleet-end must keep an `unknown:` FLEET ROW field as printed")
    sched = (plugin / "scripts" / "mango_sched.py").read_text(encoding="utf-8")
    check("def cmd_stakes" in sched and "import high_stakes" in sched,
          "fleet high-stakes: mango_sched.py must carry `stakes`, computed by high_stakes.py")
    check("def unknown_or" in sched, "fleet row: mango_sched.py row must print `unknown` for a missing section")
    hs_src = (plugin / "scripts" / "high_stakes.py").read_text(encoding="utf-8")
    check("--glob-ref" in hs_src and "def globs_at_ref" in hs_src,
          "fleet high-stakes: high_stakes.py must accept --glob-ref")
    check("disclosure-seed <contract> --repo" in skill_text("autorun"),
          "disclosure seed: autorun must pass --repo to run_contract.py disclosure-seed")
    rc_src = (plugin / "scripts" / "run_contract.py").read_text(encoding="utf-8")
    check("def local_repo" in rc_src, "disclosure seed: run_contract.py must never use a non-directory `repo:` as a path")
    for skill in ("autorun", "solve", "finalise", "review"):
        check("--code-graph <config.code_graph.mode>" in skill_text(skill),
              f"code-graph line: {skill} must pass --code-graph <config.code_graph.mode> to check_lines.py")
    runner = (plugin / "agents" / "ticket-runner.md").read_text(encoding="utf-8")
    m = re.search(r"\*\*Code graph\.\*\*(.*?)(?=\n\d+\. )", runner, re.S)
    body = " ".join(m.group(1).split()) if m else ""
    for needle in ("code-atlas MCP", "main checkout's index", "build_or_update_index", "code graph: not available"):
        check(needle in body, f"code-graph line: ticket-runner's Code graph step must name '{needle}'")


def validate_fleet_1_36():
    """1.36.0: a shared mergeable file gets a prepared merge, never a surprise conflict (N2); FLEET ROW
    counts runners from the fleet log (N6); a failed worktree_setup parks env-fault (#7); the RECONCILE
    close block sits under DISCLOSURE in the PR body (N7)."""
    plugin = ROOT / "plugins" / "mango"
    orch = plugin / "skills" / "orchestrate"
    sched = (plugin / "scripts" / "mango_sched.py").read_text(encoding="utf-8")
    check("def shared_lines" in sched and "MERGE SHARED: #" in sched,
          "merge shared: mango_sched.py order must print `MERGE SHARED:` for a PR sharing a mergeable file")
    check("--fleet-log" in sched and "RUNNER_LINE_RE" in sched,
          "fleet log: mango_sched.py row must count runners from --fleet-log")
    check("setup-failed.txt" in sched and '"reason": "env-fault"' in sched,
          "setup failed: mango_sched.py must park a worktree holding .mango/setup-failed.txt as env-fault")
    fleet_end = (orch / "fleet-end.md").read_text(encoding="utf-8")
    check("`MERGE SHARED:`" in fleet_end and "run `/mango:orchestrate resume`" in fleet_end,
          "merge shared: fleet-end must copy `MERGE SHARED:` and put resume in that PR's checklist step")
    check("--fleet-log <the fleet log>" in fleet_end and "--runners <n>" not in fleet_end,
          "fleet log: fleet-end must run row with --fleet-log, never a typed --runners")
    resume = (orch / "resume.md").read_text(encoding="utf-8")
    check("`BOOKKEEPING: <KEY> | prepared" in resume,
          "merge shared: resume must handle a prepared `BOOKKEEPING:` merge like a prepared restack")
    main = (orch / "SKILL.md").read_text(encoding="utf-8")
    check("`START: <date -u" in main and "append its `RUNNER:` line verbatim to the fleet log" in main,
          "fleet log: orchestrate must open the fleet log with START and append every RUNNER line")
    check("SETUP FAILED: <UTC> | exit <n> | <command>" in main and "Never run the command in" in main,
          "setup failed: orchestrate must write setup-failed.txt and never run the setup another way")
    check("remove that worktree, print the failing command" not in main,
          "setup failed: a failed worktree_setup parks; it no longer drops the ticket")
    check("the transcribed `RECONCILE` close block, as printed" in skill_text("autorun"),
          "reconcile in PR: autorun must put the RECONCILE close block under DISCLOSURE in the PR body")


def validate_fleet_1_37():
    """1.37.0: FLEET ROW measures runner tokens from the host's transcripts, counts parks returned
    mid-fleet and tickets whose change list outgrew `touches:`; COST rows read a project's own ledger
    layout; the first STACK after a merge_strategy WARN grant is said at once."""
    plugin = ROOT / "plugins" / "mango"
    sched = (plugin / "scripts" / "mango_sched.py").read_text(encoding="utf-8")
    for field in ("runner_tokens={tokens}", "runner_fresh={fresh}", "parks_during={during}", "touches_short={short}"):
        check(field in sched, f"fleet row: mango_sched.py row must print `{field.split('=')[0]}=` measured, never typed")
    check('"--transcripts"' in sched and "found != o[\"runners\"]" in sched,
          "fleet row: runner_tokens must be unknown when the transcripts found differ from the runners counted")
    stats = (plugin / "scripts" / "ticket_stats.py").read_text(encoding="utf-8")
    check("def table_header" in stats and "total|sum" in stats,
          "cost row: ticket_stats.py must find the Tokens column by header and skip a total row")
    orch = plugin / "skills" / "orchestrate"
    check("--transcripts <folder>" in (orch / "fleet-end.md").read_text(encoding="utf-8"),
          "fleet row: fleet-end must pass --transcripts when the host keeps subagent transcripts")
    check("First `STACK` after a `merge_strategy \\| WARN` grant" in (orch / "SKILL.md").read_text(encoding="utf-8"),
          "stack warn: orchestrate must say the merge-commit rule when a STACK appears after a merge_strategy WARN")


def validate_fleet_1_38():
    """1.38.0: one ticket is not a fleet; a merged PR found by key only is unconfirmed, never merged; the
    index's age is a preflight line."""
    plugin = ROOT / "plugins" / "mango"
    sched = (plugin / "scripts" / "mango_sched.py").read_text(encoding="utf-8")
    check('"UNCONFIRMED"' in sched and "def unconfirmed_why" in sched and "found by its key only" in sched,
          "unconfirmed pr: mango_sched.py must hold a key-only merged PR as UNCONFIRMED and print why")
    check("PREFLIGHT: merged_pr | WARN" in sched,
          "unconfirmed pr: waves must print a merged_pr WARN preflight for a key-only merged PR")
    check("def code_graph_line" in sched and "PREFLIGHT: code_graph" in sched and '"--index"' in sched,
          "code graph: waves must report the index's age from --index")
    orch = skill_text("orchestrate")
    main = (plugin / "skills" / "orchestrate" / "SKILL.md").read_text(encoding="utf-8")
    check("left after a drop → no fleet" in main and "with no runner, worktree or fleet log" in main,
          "one ticket: orchestrate must run one ticket, also one left after a drop, as autorun with no runner")
    check("re-run `waves` and ask again" in main,
          "one ticket: a changed ticket set must re-run waves before the fleet starts")
    check("`CHECK \\| pr #<n> merged" in main and "never reading it as merged" in main,
          "unconfirmed pr: orchestrate must ask about a CHECK line and never read the PR as merged")
    check("--index <get_index_status's commit>" in main,
          "code graph: orchestrate must pass get_index_status's commit to waves")
    check("READ `<mango>/skills/orchestrate/inbox.md` NOW" in main and "Silence never approves" in orch,
          "inbox: orchestrate must point to inbox.md as a mandatory read")


def validate_code_graph_companion():
    """CA-1: init asks once and never installs; doctor warns, never fails; the example declares the key."""
    plugin = ROOT / "plugins" / "mango"
    data = load_json(plugin / "config" / "harness.example.json")
    if isinstance(data, dict):
        check(data.get("code_graph") == {"provider": "code-atlas", "mode": "recommended"} and "//code_graph" in data,
              "code-graph: harness.example.json must declare code_graph {provider: code-atlas, mode: recommended} with a // note")
    init = skill_text("init")
    step = re.search(r"\*\*3a\. Code graph companion[^\n]*\n(.*?)(?=\n\d+\. \*\*)", init, re.S)
    body = step.group(0) if step else ""
    check(step is not None, "code-graph: init must carry step 3a (code graph companion)")
    check("ask **one** question" in body and "never install" in body and "never run an install command" in body,
          "code-graph: init must ask exactly one question and never install code-atlas")
    check('"mode": "off"' in body and "never write the key silently" in body.lower(),
          "code-graph: init must write mode off on a no, and never write the key silently")
    check("already set" in body and "do not ask" in body,
          "code-graph: init must keep an existing code_graph key without asking")
    check("same** tag" in body,
          "code-graph: init must tell the user to install the tool and the plugin at the same tag")
    check("installed tool's version" in body and "never run it to ask" in body,
          "code-graph: init must pin the plugin to the installed tool's version and never run code-atlas to ask it")
    doctor = skill_text("doctor")
    chk = re.search(r"\*\*Code graph companion[^\n]*\n(.*?)(?=\n\d+[a-z]?\. |\n## |\Z)", doctor, re.S)
    dbody = chk.group(0) if chk else ""
    check(chk is not None and "never blocks" in dbody and "Never emit a ❌" in dbody,
          "code-graph: doctor's code graph check must warn only - never block, never fail")
    check(all(s in dbody for s in ("**Absent**", '"off"', '"recommended"', "get_index_status", "never run it")),
          "code-graph: doctor must cover absent / off / recommended and only suggest build_or_update_index")
    req = re.search(r"\*\*Required keys present\.\*\*(.*?)\n\d", doctor, re.S)
    check(req is not None and "code_graph" not in req.group(1),
          "code-graph: doctor must not list code_graph among its required keys")


def validate_maturity_count():
    """v1.17.1 — the stated number of Experimental behaviours must equal the bullets listed under it, in
    principles/maturity.md and in the plugin README. The count once said four above five bullets
    (see CHANGELOG); the delegation dispatch is the sixth and must be listed in both."""
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
             "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
    plugin = ROOT / "plugins" / "mango"
    for rel, end in (("principles/maturity.md", r"\nEverything else"),):
        text = (plugin / rel).read_text(encoding="utf-8")
        m = re.search(r"(\w+) behaviours are \**Experimental\**\s+today:(.*?)" + end, text, re.S)
        if not check(m is not None, f"maturity-count: {rel} must state how many behaviours are Experimental"):
            continue
        stated = words.get(m.group(1).lower())
        bullets = len(re.findall(r"^- ", m.group(2), re.M))
        check(stated == bullets,
              f"maturity-count: {rel} says '{m.group(1)}' Experimental behaviours but lists {bullets}")
        check(re.search(r"delegation dispatch", m.group(2)) is not None,
              f"maturity-count: {rel} must list the delegation dispatch (implementer, explorer) as Experimental")
    # D-04 — the plugin README no longer carries a copy of the list (one fact, one place): it must link the
    # single source and must not restate a count a second list could contradict.
    readme = (plugin / "README.md").read_text(encoding="utf-8")
    check("principles/maturity.md" in readme,
          "maturity-count: the plugin README must link principles/maturity.md, the single source of the labels")
    check(re.search(r"\w+ behaviours are \**Experimental\**\s+today", readme) is None,
          "maturity-count: the plugin README must not restate the Experimental list; link principles/maturity.md")


def validate_orchestrate():
    """1.25.0 — `/mango:orchestrate` schedules; it never decides a gate, merges, or writes the repo from
    its scheduler. Three properties a later edit could quietly relax: the scheduler is read-only (its
    git calls are reads), the runner never asks the user and never merges, and every runner is the
    unchanged `autorun` — not a second lifecycle."""
    plugin = ROOT / "plugins" / "mango"
    sched = plugin / "scripts" / "mango_sched.py"
    if check(sched.exists(), "orchestrate: plugins/mango/scripts/mango_sched.py must ship inside the plugin"):
        src = sched.read_text(encoding="utf-8")
        for banned, why in ((r"\bwrite_text\b", "write_text"), (r"open\([^)]*['\"]w['\"]", "open(..., 'w')"),
                            (r"\bos\.(replace|remove|rename)\b", "os.replace/remove/rename"),
                            (r"\bshutil\.", "shutil")):
            check(re.search(banned, src) is None,
                  f"orchestrate: mango_sched.py must REPORT, never write — it may not call {why}")
        # A leading `-c <key=value>` pair sets one config value for that call; the subcommand follows it.
        calls = re.findall(r"git\(\s*\w+\s*,\s*(?:\"-c\"\s*,\s*\"[^\"]+\"\s*,\s*)?\"([a-z-]+)\"(?:\s*,\s*\"([a-z-]+)\")?", src)
        check(bool(calls), "orchestrate: cannot find mango_sched.py's git calls")
        for sub, arg in calls:
            ok = sub in ("rev-parse", "merge-base", "diff", "check-ignore", "log") or (sub == "worktree" and arg == "list")
            check(ok, f"orchestrate: mango_sched.py runs `git {sub} {arg}`, which is not a read — the scheduler "
                      "reports; the skill performs every action")
        check(src.count("subprocess.run") == 1 and "def git(" in src,
              "orchestrate: mango_sched.py runs git through its one `git(` helper only — a second subprocess "
              "call would escape the read-only check above")
        check("UNKNOWN conflicts with every other writer" in src,
              "orchestrate: an unknown change list must conflict with every writer, never count as disjoint")
    restack = plugin / "scripts" / "mango_restack.py"
    if check(restack.exists(), "orchestrate: plugins/mango/scripts/mango_restack.py must ship inside the plugin"):
        # 1.29.0 — the restack script may write git OBJECTS (a tree, one commit) and nothing else: no ref,
        # no worktree, no file, no push. Every git call goes through `git(` (reads) or `git_io(`.
        src = restack.read_text(encoding="utf-8")
        for banned, why in ((r"\bwrite_text\b", "write_text"), (r"open\([^)]*['\"]w['\"]", "open(..., 'w')"),
                            (r"\bos\.(replace|remove|rename)\b", "os.replace/remove/rename"),
                            (r"\bshutil\.", "shutil")):
            check(re.search(banned, src) is None, f"orchestrate: mango_restack.py may not call {why}")
        check(src.count("subprocess.run") == 1 and "def git_io(" in src,
              "orchestrate: mango_restack.py runs git through its one `git_io(` helper only")
        calls = re.findall(r"git(?:_io)?\(\s*\w+\s*,\s*(?:\"-c\"\s*,\s*\"[^\"]+\"\s*,\s*)?\"([a-z-]+)\"", src)
        check(len(calls) >= 8, "orchestrate: cannot find mango_restack.py's git calls")
        for sub in calls:
            check(sub in ("rev-parse", "merge-base", "diff", "log", "merge-tree", "patch-id", "commit-tree",
                          "merge-file", "ls-tree", "mktree"),
                  f"orchestrate: mango_restack.py runs `git {sub}` — it writes objects only, never a ref, a "
                  "worktree or a push")
        # 1.36.0 — `merge-file` without `--object-id` writes the merged text into a file; with it, a blob.
        merge_files = re.findall(r"git_io\(\s*\w+\s*,\s*\"merge-file\"([^)]*)\)", src)
        check(all('"--object-id"' in m for m in merge_files),
              "orchestrate: every `git merge-file` in mango_restack.py must pass --object-id — it never writes a file")
        check("BOOKKEEPING: {k} | {line}" in src and "mergeable_globs" in src,
              "orchestrate: mango_restack.py must print a `BOOKKEEPING:` line, limited to mergeable_globs files")
        check("RESTACK: {k} | {restack_one(" in src and '"--write-tree"' in src,
              "orchestrate: mango_restack.py must print its verdict as `RESTACK:` lines from merge-tree --write-tree")
    runner = plugin / "agents" / "ticket-runner.md"
    if check(runner.exists(), "orchestrate: agents/ticket-runner.md is missing"):
        body = runner.read_text(encoding="utf-8")
        for pat, why in ((r"/mango:autorun", "it runs the unchanged autorun"),
                         (r"ask the user anything", "it never asks the user"),
                         (r"merge, force-push", "it never merges or force-pushes"),
                         (r"Every shell command starts with `cd <WORKTREE> &&`", "the per-command worktree cd"),
                         (r"another ticket's worktree", "it never touches another worktree"),
                         (r"Set-Location <WORKTREE>;", "the PowerShell form of the worktree prefix"),
                         (r"py -3", "the Windows interpreter fallback"),
                         (r"Never return while an agent you dispatched is still running",
                          "it waits for its background seats before returning"),
                         (r"RUNNER: <KEY> \| <plan\|build> \|", "its single return line")):
            check(re.search(pat, body) is not None, f"orchestrate: ticket-runner.md must carry {why}")
        check("ticket-runner" not in CRITIC_AGENTS, "orchestrate: ticket-runner is a worker, not a critic")


def validate_doc_consistency():
    """Docs must reflect reality: the plugin README's skill list matches the skills/
    directory exactly, and every config key in harness.example.json is documented.

    Guards against doc drift — a skill added/removed without a README update, a README
    naming a skill that does not exist, or a new config key shipping undocumented.
    """
    plugin = ROOT / "plugins" / "mango"
    readme = plugin / "README.md"
    if not check(readme.exists(), "doc-consistency: plugins/mango/README.md is missing"):
        return
    try:
        readme_text = readme.read_text(encoding="utf-8")
    except OSError as exc:
        check(False, f"doc-consistency: cannot read plugins/mango/README.md ({exc})")
        return

    # Skill directories (those carrying a SKILL.md).
    skill_dirs = {
        p.parent.name for p in plugin.glob("skills/*/SKILL.md")
    }
    # Every skill directory must be named in the README.
    for skill in sorted(skill_dirs):
        check(
            skill in readme_text,
            f"doc-consistency: skill '{skill}' exists under skills/ but is not named in the plugin README",
        )
    # The README must not reference a /mango:<skill> that does not exist.
    for referenced in sorted(set(re.findall(r"/mango:([a-z][a-z0-9-]*)", readme_text))):
        check(
            referenced in skill_dirs,
            f"doc-consistency: plugin README references /mango:{referenced} but no skills/{referenced}/ exists",
        )

    # Every top-level config key in harness.example.json must be documented — in the generated
    # docs/reference/config.md since D-04, which the plugin README links. The page is generated from the
    # example, so the check also asserts it is current and that every key carries a `//<key>` note.
    check("docs/reference/config.md" in readme_text,
          "doc-consistency: the plugin README must link docs/reference/config.md")
    ref = ROOT / "docs" / "reference" / "config.md"
    ref_text = ref.read_text(encoding="utf-8") if ref.exists() else ""
    example = plugin / "config" / "harness.example.json"
    data = load_json(example)
    if isinstance(data, dict):
        for key in data:
            if key.startswith("//"):
                continue
            check(
                f"| `{key}` |" in ref_text,
                f"doc-consistency: config key '{key}' in harness.example.json is not documented in docs/reference/config.md",
            )
    sys.path.insert(0, str(ROOT / "scripts"))
    import gen_reference                                       # noqa: PLC0415 - loaded on demand
    for name, (path, text, problems) in gen_reference.generate().items():
        for problem in problems:
            check(False, f"doc-consistency: {problem}")
        check(not gen_reference.stale(path, text),
              f"doc-consistency: {path.relative_to(ROOT).as_posix()} is stale — run `python3 scripts/gen_reference.py`")


def main():
    if "--update-budgets" in sys.argv[1:]:
        update_budgets()
    validate_all_json_parse()
    validate_marketplace()
    validate_plugin_manifests()
    validate_frontmatter_files()
    validate_skill_contracts()
    validate_token_optimizer()
    validate_critic_guardrail()
    validate_ledger_label()
    validate_eval_convention()
    validate_eval_isolation()
    validate_changelog_shipped()
    validate_eval_cache()
    validate_review_git_isolation()
    validate_worktree_env_parity()
    validate_empty_diff_fallback()
    validate_reviewer_pair_identical()
    validate_epic_lesson_owner()
    validate_drift_count_line()
    validate_multi_clause_want()
    validate_solve_workdoc_route()
    validate_maturity_labels()
    validate_workdoc_committed_stub()
    validate_no_rationale_in_skills()
    validate_rationale_doc()
    validate_eval_parallel()
    validate_assertion_convention()
    validate_premise_preflight()
    validate_claude_md_hoist()
    validate_learning_loop()
    validate_host_adaptation()
    validate_output_discipline()
    validate_path_resolution()
    validate_preload_split()
    validate_type2_recall()
    validate_recurring_type2_destination()
    validate_finalise_claim_order()
    validate_promote_skill()
    validate_rule_first_recall()
    validate_quick_reads()
    validate_claim_retirement()
    validate_plugin_root_tiebreak()
    validate_challenger_pr_body()
    validate_refine_selfcheck_contiguous()
    validate_autorun_gates()
    validate_no_challenger_flag()
    validate_envelope_scripts()
    validate_m7_withdrawal()
    validate_exclusion_expiry()
    validate_counted_line_checker()
    validate_fixture_provenance()
    validate_evidence_provenance()
    validate_review_seat_split()
    validate_size_margin()
    validate_template_skill_consistency()
    validate_eval_guard()
    validate_readme_eval_claim()
    validate_tracker_local_mode()
    validate_harness_minimal()
    validate_release_workflow()
    validate_challenge_standalone()
    validate_root_readme_docs()
    validate_doc_budgets()
    validate_protocol_grammar()
    validate_golden_e2e()
    validate_delegation_agents()
    validate_spec_reviewer()
    validate_maturity_count()
    validate_code_graph_companion()
    validate_high_stakes_waiver()
    validate_code_graph_in_lifecycle()
    validate_fleet_reads_1_35()
    validate_fleet_1_36()
    validate_fleet_1_37()
    validate_fleet_1_38()
    validate_orchestrate()
    validate_doc_consistency()

    print(f"mango validate: {checks} checks run, {len(failures)} failed.")
    if failures:
        for f in failures:
            print(f"  FAIL: {f}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
