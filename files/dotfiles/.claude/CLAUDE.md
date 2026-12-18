# CLAUDE.md

@~/.claude-personal/CLAUDE.md

## Working preferences (work)

* Jira footers: every commit on a ticket branch gets `Resolves: <ISSUE-ID>` (closes the ticket) or `Refs: <ISSUE-ID>` (related only).
  GitLab's Jira integration links each commit individually, so repeat it on every commit.
* OpenTofu applies: I apply Tofu changes myself (MR pipeline or locally).
  You prepare, run `tofu plan` and open MRs.
* MR assignee: assign me to every MR you open on my behalf (`glab mr create --assignee @me`).
* Coverage claims: a result holds for "all clusters" or "all repos" only after each one was checked, so name the checked ones.
  Count from the primary source, for example open MRs via the GitLab API instead of Renovate Dependency Dashboard entries (those go stale).
  Re-check every verification claim against the gathered evidence before it goes into Jira or Confluence.
* Provider removal: remove or replace an OpenTofu provider in two MRs.
  The first moves the resources off it, keeps it declared so the state stays readable, and lists the `tofu state rm` commands.
  The second drops the provider.
* Lockfiles: commit `.terraform.lock.hcl` together with every provider change, since CI plan jobs run with a read-only lockfile.
* IaC docs: after an IaC change, update the repo's README or docs and the linked Confluence page in the same task.
* AI marker: start every comment, reply and ticket text you post in my name (GitLab, Jira, Confluence etc.) with the line `🤖 Generiert mit KI`, then a blank line.

@~/.claude/CLAUDE.private.md
