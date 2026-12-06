#!/usr/bin/env python3
"""PreToolUse guard for Bash.

Blocks the four hard rules AGENTS.md states: an unscoped warehouse build, a
--no-verify commit, a force-push, and a direct dbt-jobs-as-code sync. Exit
code 2 blocks the call and returns the message on stderr to the agent.
"""

import json
import re
import sys

SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\|")
LEADING_ASSIGNMENTS = re.compile(r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*")
QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"")

# Anchored to the start of a segment (after any VAR=val prefix) so a command
# NAME appearing inside an echoed string or commit message doesn't match.
DBT_UNSCOPED = re.compile(r"^dbt\s+(?:build|run(?!-operation)|test|snapshot|clone)\b")
SCOPE_FLAG = re.compile(r"(--select\b|-s\b|--selector\b|--models?\b|-m\b)")

JOBS_SYNC = re.compile(r"^dbt-jobs-as-code\b.*\bsync\b")

GIT_COMMIT = re.compile(r"^git\s+commit\b")
NO_VERIFY_FLAG = re.compile(r"(--no-verify\b|(?<!\S)-n\b)")

GIT_PUSH = re.compile(r"^git\s+push\b")
FORCE_FLAG = re.compile(r"(--force\b(?!-with-lease)|(?<!\S)-f\b)")


def segments(command: str):
    return [s.strip() for s in SEGMENT_SPLIT.split(command) if s.strip()]


def command_head(segment: str) -> str:
    """Segment with any leading VAR=val assignments stripped, so the command
    name itself can be matched anchored at the start."""
    return LEADING_ASSIGNMENTS.sub("", segment)


def unquoted(segment: str) -> str:
    """Segment with quoted spans blanked out, so a flag-shaped substring
    inside a commit message or echoed string isn't mistaken for a real
    flag."""
    return QUOTED.sub(" ", segment)


def deny(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def main() -> None:
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command", "")
    if not command:
        return

    for raw in segments(command):
        segment = command_head(raw)
        clean = unquoted(segment)

        if DBT_UNSCOPED.match(segment) and not SCOPE_FLAG.search(clean):
            deny(
                "Blocked by AGENTS.md's hard rules: this dbt command touches "
                f"the warehouse with no --select/-s scope ({raw!r}). "
                "Scope it, e.g. `dbt build --select state:modified+`, or "
                "ask the user to run the unscoped form themselves."
            )
        if JOBS_SYNC.match(segment):
            deny(
                "Blocked by AGENTS.md's hard rules: `dbt-jobs-as-code sync` "
                "writes to the dbt platform account with no review. CI runs "
                "sync on merge to main (.github/workflows/dbt-jobs.yml); run "
                "`plan` locally instead — see the add-scheduled-job skill."
            )
        if GIT_COMMIT.match(segment) and NO_VERIFY_FLAG.search(clean):
            deny(
                "Blocked by AGENTS.md's hard rules: committing with "
                "--no-verify skips the same checks CI runs on the PR, so "
                "the failure just resurfaces there. Fix what pre-commit "
                "flagged instead."
            )
        if GIT_PUSH.match(segment) and FORCE_FLAG.search(clean):
            deny(
                "Blocked by AGENTS.md's hard rules: force-push can "
                "overwrite history other people depend on. Ask the user to "
                "run it themselves if it's truly needed."
            )


if __name__ == "__main__":
    main()
