"""Offline policy check for agent pull requests (OUR practice, not a Databricks or GitHub feature).
Input: the list of changed paths (`git diff --name-only origin/main...HEAD`) and, optionally, the unified diff text.
Rule of thumb: a builder agent may change code, tests and evaluation data; it may not change who is allowed to do what.
CODEOWNERS plus branch protection is the enforcing layer; this check gives the PR author an early, readable failure.
Usage:  git diff --name-only origin/main...HEAD | python tools/policy_check.py
        git diff origin/main...HEAD > changes.diff
        git diff --name-only origin/main...HEAD | python tools/policy_check.py --diff changes.diff
Without --diff only the PATH rules run: the line rules (permissions, run_as, ...) need the diff, so CI must always pass it."""
import argparse
import re
import sys
from fnmatch import fnmatch

FORBIDDEN_PATHS = [
    ".github/*",            # workflows, CODEOWNERS when kept there
    "CODEOWNERS",
    "docs/CODEOWNERS",
    "AGENTS.md",            # the policy file itself
    "**/AGENTS.md",
    "**/policy/*",          # policy templates (anywhere)
    "policy/*",             # ... and at the repository root (`**/policy/*` needs a folder before `policy`)
    "tools/*",              # this check and its tests: an agent must not weaken the check in the same PR
    "**/tools/policy_check.py",
    "databricks.yml",       # the bundle root decides targets, run_as and permissions
    "**/databricks.yml",
    "*.env", ".env*",       # secrets never belong in a PR
]
# Added lines in bundle files that change who may do what, or where we deploy.
RISKY_ADDED = re.compile(r"^\+\s*(permissions:|run_as:|mode:\s*production|service_principal_name:|group_name:|user_name:)")
RISKY_FILES = (".yml", ".yaml")   # only bundle and workflow files carry these keys; a sentence in a README is not a grant


def check_paths(paths: list[str]) -> list[str]:
    bad = []
    for p in paths:
        p = p.strip().replace("\\", "/")
        if p and any(fnmatch(p, pat) for pat in FORBIDDEN_PATHS):
            bad.append(f"forbidden path: {p}")
    return bad


def check_diff(diff_text: str) -> list[str]:
    bad = []
    current = ""   # the file the following lines belong to (from the "+++ b/<path>" header)
    for line in diff_text.splitlines():
        if line.startswith("+++"):
            current = line[4:].strip().removeprefix("b/")
            continue
        if current and not current.endswith(RISKY_FILES):
            continue
        if RISKY_ADDED.match(line):
            bad.append(f"risky change needs a human owner: {current or '?'}: {line[1:].strip()}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--diff", help="file with the unified diff")
    a = ap.parse_args()
    problems = check_paths(sys.stdin.read().splitlines())
    if a.diff:
        with open(a.diff, encoding="utf-8") as f:
            problems += check_diff(f.read())
    for p in problems:
        print(p)
    print("POLICY FAILED" if problems else "POLICY OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
