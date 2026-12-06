---
name: new-model
description: Scaffold a new dbt model (staging, intermediate, or core) in ztc-core with the right directory, naming, colocated property file, and contract/test config to pass this project's checks. Use when adding, creating, or scaffolding a new dbt model, or promoting one between layers.
---

# New model

1. **Pick the layer** by what the model does, not what you'd like to call it:
   - `staging` — one model per source table, no joins. Must stay 1:1 with its
     source (`checks/lineage/staging_models_are_one_to_one_with_sources.sql`).
     Use the `new-staging-model` skill for this one; it's codegen-driven and
     more specific than this step.
   - `intermediate` — a reusable building block, not exposed outside the project.
   - `core` — a fact or dim, public, contracted.

2. **Name and place it** by copying the pattern of an existing model in the
   same layer, not by inventing a new directory shape. Then confirm against:
   - `checks/naming/naming_conventions.sql` — prefix pattern per layer
   - `checks/naming/model_directory_layout.sql` and `model_schema_names.sql`
   - `checks/naming/property_files_are_colocated.sql` — in practice this means
     adding your model to the layer's one shared property file
     (`_stg__models.yml`, `_int__models.yml`, `_core__models.yml`), not
     writing a new per-model `.yml`. The check only requires same directory,
     but every model in this project is documented that way — don't be the
     first exception.

3. **For a `core` model**, declare the primary key at **column level** with
   `warn_unenforced: false` — not a model-level `constraints:` block, which
   emits a second `PRIMARY KEY` clause and breaks the `CREATE TABLE` on
   Snowflake (`checks/contracts/core_models_declare_a_primary_key.sql`;
   `checks/README.md` → "Considered and rejected" has the full story on why
   `check_model_has_constraints` was rejected). It also needs a contract and
   must clear `checks/access/core_models_are_public_and_contracted.sql`.

4. **Add tests** to clear `checks/testing/test_coverage.sql`'s floor.

5. **Validate before calling it done:**
   ```bash
   dbt parse --write-metadata --no-manage-state
   dbt check --no-manage-state
   ```
   Both must pass — it's the same gate `.github/workflows/checks.yml` runs on
   the PR. When one fails, open the named check's file under `checks/` and
   read its query rather than guessing at the fix.
