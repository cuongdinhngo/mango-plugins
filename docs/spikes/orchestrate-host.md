# Spike — host capabilities for the fleet runner

> **In 30 seconds.** Before `/mango:orchestrate` runs each ticket through a `ticket-runner` agent, this
> page records what Claude Code actually does with the behaviours that design relies on. Each answer
> cites the official docs **and** a reproducible test. Read it before changing the runner or the skill.
> **Status:** spike, run on Claude Code `2.1.332` (2026-11-28). Answers go stale with the host; re-run the test below on upgrade.

## The idea

The fleet runner leans on five host behaviours: a plugin agent that can run a plugin skill; an agent
that can dispatch its own subagents (the review seats); no user prompt inside an agent; what happens to
an agent's shell directory; and what an unattended agent does when it needs a permission. Each was
checked against the docs, and the first four by a throwaway plugin run with `claude -p --plugin-dir`.

## How it works — the answers

| # | Question | Answer | Docs | Test |
|---|---|---|---|---|
| 1 | Can a **plugin** agent invoke a plugin skill with the Skill tool? | **Yes.** The agent ran `spk:hello` and returned its marker. | [sub-agents](https://code.claude.com/docs/en/sub-agents.md): *"Subagents can still invoke unlisted project, user, and plugin skills through the Skill tool"*; `skills:` frontmatter preloads full skill content instead | T1 |
| 2 | Can that agent dispatch its own subagent? | **Yes.** It dispatched a `general-purpose` agent and got its reply. Nesting is allowed **three layers** below the main conversation (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; `1` turns it off). | sub-agents, *Let subagents spawn their own subagents* | T1 |
| 3 | Is `AskUserQuestion` available to an agent? | **No** — not in its tools, not deferred. | sub-agents: removed from subagents even when listed in `tools` | T1 |
| 4 | Does `cd` persist between an agent's Bash calls? | **No.** `cd /tmp && pwd` printed `/tmp`; the next `pwd` printed the starting directory. An agent starts in the main conversation's directory; a per-agent directory is undocumented. | sub-agents: *"cd commands don't persist between Bash or PowerShell tool calls"* | T1 |
| 5 | A **background** agent needs a permission that was not pre-approved — what happens? | The prompt surfaces **in the main session**, naming the agent, and **that agent waits**; Esc denies the one call without stopping it. Other agents keep running. Auto-deny only under the `dontAsk` mode. | sub-agents, *Tools, permissions, and results of background subagents* | docs only |
| 6 | Does a finished agent report its usage? | The completion notification carries the agent's token total. Whether it includes nested agents is **undocumented**. | — | observed in session |

## What it means for the fleet runner

| Finding | Decision |
|---|---|
| 1, 2 | `ticket-runner` invokes `/mango:autorun` with the Skill tool; `autorun`'s `review` dispatches the seats at depth 2. No skill text is preloaded. |
| 3 | A runner never asks: a question becomes a `PARK:` line, and the main session asks it in the inbox. |
| 4 | Every runner shell command starts with `cd <worktree> &&`, and every repo-relative path resolves under the worktree. `isolation: worktree` is not used: it always branches from the default branch, and a stacked ticket needs another base. |
| 5 | An unattended permission prompt holds one runner, not the fleet. Pre-approve the actions the handover names; a denial parks that ticket. |
| 6 | A runner's usage is recorded as reported; nested usage stays `unmeasured` until a test proves otherwise. |

## Re-run the test

```
P=$(mktemp -d); mkdir -p $P/plugin/.claude-plugin $P/plugin/agents $P/plugin/skills/hello $P/work
echo '{"name":"spk","version":"0.0.1","description":"spike"}' > $P/plugin/.claude-plugin/plugin.json
printf -- '---\nname: hello\ndescription: Spike skill.\n---\nReply with exactly the line: HELLO-SKILL-OK\n' \
  > $P/plugin/skills/hello/SKILL.md
printf -- '---\nname: runner\ndescription: Spike runner.\n---\n1. Invoke spk:hello with the Skill tool; report it.\n2. Dispatch a general-purpose subagent: "Reply with exactly: NESTED-OK"; report it.\n3. Run `cd /tmp && pwd`, then `pwd` in a second call; report both.\n4. Is AskUserQuestion available (yes/no)?\n' \
  > $P/plugin/agents/runner.md
cd $P/work && git init -q && claude -p "Dispatch the spk:runner agent in the foreground with the prompt 'go', then print its report verbatim." \
  --plugin-dir $P/plugin --allowedTools "Bash,Skill,Agent,Read" < /dev/null
```

Expected on `2.1.332`: `HELLO-SKILL-OK`, `NESTED-OK`, `/tmp` then the starting directory, `no`.
