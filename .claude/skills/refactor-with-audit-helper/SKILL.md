---
name: refactor-with-audit-helper
description: Prove a model refactor in ztc-core produces identical output using dbt-labs/audit_helper, before treating it as done. Use when asked to refactor, rewrite, restructure, or clean up the logic of an existing model without changing its results.
---

# Refactor with audit_helper

`packages.yml` installs `audit_helper` for exactly this: the dataset here is
static (2022–2023 club activity, not appended to), so two builds of the same
logic must be byte-identical. "Looks right" isn't the bar — `match_pct: 100`
is.

1. **Before changing anything**, note the model's current schema (its
   `+schema` config, from `dbt_project.yml`'s layer block or the model's own
   config) and its primary key column. You need both for step 3.

2. **Make the refactor** in the model's `.sql` file.

3. **Build only that model, scoped** — `dbt build --select <model>` (already
   required by `.claude/hooks/guard_bash.py`). This materializes the
   refactored version into *your own* dev schema; the production relation
   the old logic built stays untouched, which is what makes the comparison
   possible.

4. **Write a one-off analysis** comparing the untouched production relation
   against your dev build:
   ```sql
   -- analyses/audit_<model>.sql — throwaway, delete once the audit passes
   {% set old_relation = adapter.get_relation(
       database=target.database,
       schema='<model's real prod schema>',
       identifier='<model>'
   ) %}

   {{ audit_helper.compare_relations(
       a_relation=old_relation,
       b_relation=ref('<model>'),
       primary_key='<model's primary key column>'
   ) }}
   ```

5. **Run it and read `match_pct`** — e.g. `dbt show --select audit_<model>`.
   Anything under 100% needs an explanation, not a shrug: on a frozen
   dataset there's no "mostly the same," only an intended change (say what
   it is) or a bug in the refactor.

6. **Delete the analysis** once it's done its job. `analyses/` stays empty
   otherwise — it's a proof, not a permanent asset.

7. **Validate the model itself the normal way:**
   ```bash
   dbt parse --write-metadata --no-manage-state
   dbt check --no-manage-state
   ```
