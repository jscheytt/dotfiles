#!/usr/bin/env python3
"""PreToolUse hook (Bash): deny `git push` to a branch whose GitLab MR is already merged.

Pushing to such a branch adds commits nobody will merge.
Denies only when the branch has a merged MR and no open one, since branch names get reused.
Fails open: any parse, git or glab error allows the push.
"""

import json
import os
import re
import shlex
import subprocess
import sys

# git push options that take a separate value argument.
VALUE_OPTS = {"--repo", "-o", "--push-option", "--receive-pack", "--exec"}
SKIP_OPTS = {"-d", "--delete", "--tags", "--all", "--mirror", "--dry-run", "-n"}


def run(args, cwd):
    return subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, timeout=15, check=True
    ).stdout.strip()


def pushes(command, cwd):
    """Yield (directory, branch) for each `git push` in a shell command line."""
    for segment in re.split(r"&&|\|\||;|\||\n", command):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            continue
        while tokens and (
            re.match(r"^\w+=", tokens[0]) or tokens[0] in ("rtk", "command", "env")
        ):
            tokens.pop(0)
        if not tokens:
            continue
        if tokens[0] == "cd" and len(tokens) > 1:
            cwd = os.path.join(cwd, os.path.expanduser(tokens[1]))
            continue
        if tokens[0] != "git":
            continue
        args, gitdir = tokens[1:], cwd
        while args and args[0].startswith("-"):
            opt = args.pop(0)
            if opt == "-C" and args:
                gitdir = os.path.join(gitdir, os.path.expanduser(args.pop(0)))
            elif opt == "-c" and args:
                args.pop(0)
        if not args or args[0] != "push":
            continue
        positional, rest = [], args[1:]
        while rest:
            arg = rest.pop(0)
            if arg in SKIP_OPTS:
                positional = None
                break
            if arg in VALUE_OPTS and rest:
                rest.pop(0)
            elif not arg.startswith("-"):
                positional.append(arg)
        if positional is None:
            continue
        refspecs = positional[1:] or ["HEAD"]
        for refspec in refspecs:
            src, _, dst = refspec.lstrip("+").partition(":")
            if _ and not dst:
                continue  # `:branch` deletes
            branch = dst or src
            if branch == "HEAD":
                branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], gitdir)
            yield gitdir, branch.removeprefix("refs/heads/")


def merged_mr(gitdir, branch):
    """Return the iid of a merged MR for branch, or None when it has an open MR or no merged one."""
    if "gitlab" not in run(["git", "remote", "-v"], gitdir):
        return None
    mrs = json.loads(
        run(
            ["glab", "mr", "list", "--all", "--source-branch", branch, "-F", "json"],
            gitdir,
        )
        or "[]"
    )
    if any(mr["state"] == "opened" for mr in mrs):
        return None
    merged = [mr["iid"] for mr in mrs if mr["state"] == "merged"]
    return max(merged) if merged else None


def main():
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command", "")
    if "push" not in command:
        return
    for gitdir, branch in pushes(command, payload.get("cwd") or os.getcwd()):
        try:
            iid = merged_mr(gitdir, branch)
        except Exception:  # fail open: network, auth, not a repo, unknown glab output
            continue
        if iid:
            reason = (
                f"Branch '{branch}' belongs to MR !{iid}, which is already merged. "
                "Commits pushed there will never be merged. "
                "Create a new branch from the default branch, cherry-pick the commits and open a new MR."
            )
            print(
                json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": "PreToolUse",
                            "permissionDecision": "deny",
                            "permissionDecisionReason": reason,
                        }
                    }
                )
            )
            return


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # fail open
