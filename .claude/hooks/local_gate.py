#!/usr/bin/env python3
"""Stop hook.

Before the agent hands control back, run the same fast, credential-free
gate .github/workflows/checks.yml runs — `dbt parse` then `dbt check` — if
any dbt-relevant file has uncommitted changes. See checks/README.md for
what dbt check enforces and why it needs no warehouse connection. Blocks
the stop on failure so the agent fixes it before reporting done.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

DBT_PATHS = (
    "models/",
    "macros/",
    "snapshots/",
    "seeds/",
    "tests/",
    "checks/",
    "analyses/",
    "dbt_project.yml",
    "packages.yml",
)


def changed_dbt_files(cwd: Path) -> bool:
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    for line in result.stdout.splitlines():
        path = line[3:]
        if path.startswith(DBT_PATHS):
            return True
    return False


def main() -> None:
    payload = json.load(sys.stdin)
    if payload.get("stop_hook_active"):
        return

    cwd = Path(payload.get("cwd", ".")).resolve()
    if not shutil.which("dbt") or not changed_dbt_files(cwd):
        return

    # DBT_PROJECT_DIR (and DBT_PROFILES_DIR) override cwd for dbt's own
    # project resolution. A stray export of either in the shell — e.g. left
    # over from a different local dbt project — silently points this gate
    # at the wrong project. Force both to this repo so the gate can't be
    # derailed by whatever the shell happens to have set.
    env = dict(os.environ, DBT_PROJECT_DIR=str(cwd))
    env.pop("DBT_PROFILES_DIR", None)

    parse = subprocess.run(
        ["dbt", "parse", "--write-metadata", "--no-manage-state"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )
    if parse.returncode != 0:
        print(
            "Blocked: `dbt parse` failed on the changed files.\n\n"
            + parse.stdout[-4000:]
            + parse.stderr[-2000:],
            file=sys.stderr,
        )
        sys.exit(2)

    check = subprocess.run(
        ["dbt", "check", "--no-manage-state"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )
    if check.returncode != 0:
        print(
            "Blocked: `dbt check` found a project-convention violation — "
            "see checks/README.md for what each check enforces.\n\n"
            + check.stdout[-4000:]
            + check.stderr[-2000:],
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
