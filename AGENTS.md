# AGENTS.md

ZTC Court Usage is a dbt demo project — see [README.md](README.md) for setup.
This file is the standing briefing for a coding agent; human contributors
already have the README and `checks/README.md`.

## Hard rules

- **Scope every warehouse-mutating dbt command.** `dbt build`, `dbt run`,
  `dbt test`, `dbt snapshot`, `dbt clone` always take `--select`/`-s`. An
  unscoped run touches the whole warehouse.
  `.claude/hooks/guard_bash.py` blocks the unscoped form — don't route
  around it by piping through a subshell or similar.
- **Never bypass pre-commit.** No `git commit --no-verify`/`-n`. It skips the
  same checks CI runs, so the failure just resurfaces there.
- **Never force-push.** Ask the user to run it themselves if it's truly
  needed.
- **Never run `dbt-jobs-as-code sync` directly.** It writes to the dbt
  platform account with no review. CI runs it on merge to `main`
  ([`dbt-jobs.yml`](.github/workflows/dbt-jobs.yml)); use `plan` locally —
  see the `add-scheduled-job` skill for the full sequence.
- **Credentials stay out of the repo.** `~/.dbt/dbt_cloud.yml` only — see
  [README.md](README.md#2-install-and-authenticate-the-dbt-platform-cli).

## Where conventions live

This project enforces far more than the rules above, and the enforcement is
the documentation — don't restate it here, read it:

| Need | Source |
|---|---|
| Naming, layering, contracts, access, docs, test coverage | [`checks/README.md`](checks/README.md) and `checks/*/` |
| SQL style | [`.sqlfluff`](.sqlfluff) |
| What gates a PR, and why | [`.github/workflows/`](.github/workflows/) — each file's header explains its approach |
| Local setup, scheduled jobs | [`README.md`](README.md) |

Before calling a change done, it should pass the same fast, credential-free
gate CI runs: `dbt parse --write-metadata --no-manage-state && dbt check
--no-manage-state` (see `checks/README.md`). The Stop hook already runs this
when dbt files changed — re-run it yourself after fixing anything it flags.

## The agent-specific layer

- **Skills** (`.claude/skills/`): `new-model` scaffolds an intermediate or
  core model against this project's checks; `new-staging-model` does the
  same for staging, codegen-driven; `document-with-codegen` fills in column
  descriptions from a generated column list instead of memory;
  `refactor-with-audit-helper` proves a refactor's output is unchanged
  before it's called done; `add-scheduled-job` walks the jobs.yml
  add/adopt/validate flow.
- **Hooks** (`.claude/settings.json`): enforce the hard rules above and lint
  touched SQL on save — read each script's header comment for what it does.
- **MCP** (`.mcp.json`): the [dbt MCP server](https://github.com/dbt-labs/dbt-mcp)
  — use it for real lineage, model metadata, and Semantic Layer lookups
  instead of guessing from file names. Needs `uv` and a local
  `.env.dbt-mcp` (copy `.env.dbt-mcp.example` and fill in your own values).
