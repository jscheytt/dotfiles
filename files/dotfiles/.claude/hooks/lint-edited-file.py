#!/usr/bin/env python3
"""PostToolUse hook (Edit|Write): report lint errors in the edited file to Claude before CI finds them.

YAML: yamllint errors (not warnings), run from the git root so the repo's .yamllint* applies,
else the user config ~/.config/yamllint/config.
Helm `templates/` are skipped: Go templating is not YAML.
Python: black and `isort --profile black` in check mode, the MegaLinter python flavor's formatters.
A formatter is skipped for a file whose committed version already fails it: that repo does not enforce it.
Reports only and never rewrites the file. Missing tools and any error are a silent no-op.
Exit 2 feeds stderr back to Claude.
"""

import json
import os
import shutil
import subprocess
import sys


def run(args, cwd, stdin=None):
    return subprocess.run(
        args, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=30
    )


def git_root(path):
    result = run(["git", "rev-parse", "--show-toplevel"], os.path.dirname(path))
    return result.stdout.strip() if result.returncode == 0 else None


def committed(path, root):
    """The file's content at HEAD, or None when it is new or outside a repo."""
    if not root:
        return None
    result = run(["git", "show", f"HEAD:./{os.path.relpath(path, root)}"], root)
    return result.stdout if result.returncode == 0 else None


def lint_yaml(path, root):
    if f"{os.sep}templates{os.sep}" in path or not shutil.which("yamllint"):
        return []
    result = run(["yamllint", "-f", "parsable", path], root or os.path.dirname(path))
    return [line for line in result.stdout.splitlines() if "[error]" in line]


def lint_python(path, root):
    cwd = root or os.path.dirname(path)
    old = committed(path, root)
    checks = [
        (["black", "--check", "--diff", "-q"], "black"),
        (
            ["isort", "--check-only", "--diff", "--profile", "black"],
            "isort --profile black",
        ),
    ]
    problems = []
    for args, fix in checks:
        if not shutil.which(args[0]):
            continue
        if old is not None and run(args + ["-"], cwd, stdin=old).returncode != 0:
            continue  # committed version already fails: not enforced here
        result = run(args + [path], cwd)
        if result.returncode != 0:
            problems.append(
                f"{args[0]} would reformat it; run `{fix} {path}`.\n{result.stdout.strip()}"
            )
    return problems


def main():
    payload = json.load(sys.stdin)
    path = payload.get("tool_input", {}).get("file_path", "")
    if not os.path.isfile(path):
        return 0
    root = git_root(path)
    if path.endswith((".yml", ".yaml")):
        problems = lint_yaml(path, root)
    elif path.endswith(".py"):
        problems = lint_python(path, root)
    else:
        return 0
    if not problems:
        return 0
    print(f"Lint problems in {path} (CI would fail on these):", file=sys.stderr)
    print("\n".join(problems), file=sys.stderr)
    print(
        "Fix the ones your edit introduced; leave unrelated pre-existing lines alone.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
