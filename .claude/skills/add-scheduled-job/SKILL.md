---
name: add-scheduled-job
description: Add, modify, or adopt a dbt platform scheduled job in jobs.yml via dbt-jobs-as-code, following this repo's adopt/validate/plan sequence. Use when asked to add a job, change a job's schedule, or bring an existing dbt platform job under version control.
---

# Add or change a scheduled job

Full background is in README.md → "dbt platform jobs as code" — read it once;
this skill is the sequence and the gotchas, not a restatement.

1. **Adopting a job that already exists in the platform UI?** Run
   `dbt-jobs-as-code link jobs.yml --dry-run` first and show the user the
   renames before applying `link` for real. Skipping this duplicates the job
   on the next sync instead of adopting it.

2. **Adding a new job:** copy an existing block in `jobs.yml`, give it a new
   key (letters, digits, `_`, `-` only — that key is the job's identifier),
   and drop `linked_id`, which only exists for adoption.

3. **Validate, then plan — never sync locally:**
   ```bash
   export DBT_BASE_URL=https://de392.us1.dbt.com
   export DBT_API_KEY=<service token with Job Admin>
   dbt-jobs-as-code validate jobs.yml
   dbt-jobs-as-code plan jobs.yml --limit-projects-envs-to-yml
   ```
   `--limit-projects-envs-to-yml` is required: this account holds four
   projects, and without it `plan` reads every sibling project's job as a
   deletion. `.claude/hooks/guard_bash.py` blocks `sync` outright — it writes
   to the platform with no review, and CI already runs it on merge
   (`.github/workflows/dbt-jobs.yml`).

4. Open the PR. CI comments the `plan` diff; `sync` runs automatically once
   it merges to `main`.
