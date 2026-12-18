# CLAUDE.md

## Authoring AGENTS.md files

Applies whenever you create or update a repository's project instructions, whether via /init or manually.

* Put all project instructions in AGENTS.md.
* Don't create a CLAUDE.md: Claude Code reads AGENTS.md natively, and a CLAUDE.md in the repo would take precedence over it.
* Respect an already-established different convention in a repo instead of forcing this one.
* Title AGENTS.md with a top-level heading matching its own filename: `# AGENTS.md`.
* Place a GitLab `[TOC]` macro directly below the H1, with a blank line above and below it.
* Write prose as one sentence per line (semantic linebreaks); never wrap mid-sentence.
* Never join two clauses in a sentence with an em dash.
  End the first clause as its own sentence with a period and start a new sentence instead.
  If the part after the dash is only a short qualifier rather than a full clause, use parentheses instead of a dash.
* In lists, use a colon between a term and its description instead of a dash.
* List items and code fences are otherwise unaffected by the one-sentence-per-line rule.
* Before finishing, run `markdownlint -c ~/.markdownlintrc <file>` and fix every finding until it prints nothing.

## Working preferences (all repos)

* Refactor commits: if an implementation forces a real refactor, put it in its own commit before the feature commit.
* Empirical checks: verify infra assumptions by running things (`tofu plan`, provider schemas, a throwaway repro in a scratch dir) instead of only reasoning about them.
* Skill corrections: when a correction to skill output reveals a structural gap in the skill's template, also patch the SKILL.md in the same turn.
  Don't turn one-off editorial choices into rules.
* Worktrees: make repo changes in a dedicated git worktree (`git worktree add ../<repo>-<branch> -b <branch>`), not in the main checkout.
  Parallel sessions share the main checkout and pick up each other's half-finished changes.
  A fresh worktree lacks gitignored files, so symlink local config such as `.env` from the main checkout and rerun the repo's init steps (for example `task init`) before using it.
  Remove the worktree when you are done with it.
* Version pins: use the latest version or a compatible range for tools, and pin exactly only when asked.

## Subagents

* Delegate CI log triage, dependency changelog research and broad code searches to subagents.
* Subagents return at most 15 lines: finding, file:line, recommendation.
* Keep a change to one feature within a single agent.

@~/.claude-personal/RTK.md
