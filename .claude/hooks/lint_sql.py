#!/usr/bin/env python3
"""PostToolUse guard for Edit/Write.

Lints a touched SQL file with the same sqlfluff config CI and pre-commit
use (see .sqlfluff), so a style violation surfaces right after the edit
instead of at commit time. Mirrors the scope of
.github/workflows/sqlfluff.yml: models/, macros/, tests/generic/ — not
snapshots/ or checks/, which sqlfluff can't parse (see that workflow's
header comment).
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

LINTED_DIRS = ("models/", "macros/", "tests/generic/")


def main() -> None:
    payload = json.load(sys.stdin)
    file_path = payload.get("tool_input", {}).get("file_path", "")
    if not file_path or not file_path.endswith(".sql"):
        return

    cwd = Path(payload.get("cwd", ".")).resolve()
    try:
        rel = Path(file_path).resolve().relative_to(cwd)
    except ValueError:
        return
    if not str(rel).startswith(LINTED_DIRS):
        return

    sqlfluff = shutil.which("sqlfluff")
    if not sqlfluff:
        return  # dev tooling not installed yet; CI still catches it

    result = subprocess.run(
        [sqlfluff, "lint", str(rel)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(result.stdout or result.stderr, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
