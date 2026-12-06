---
name: new-staging-model
description: Create a new staging model in ztc-core by introspecting the real source table with dbt-codegen, then conforming the output to this project's single-source, shared-property-file layout. Use when asked to stage, onboard, or add a staging model for a raw table.
---

# New staging model

This is the dbt-codegen skill's "Part 2: Staging models" procedure, with
ztc-core's deviations from its generic defaults. Read that skill for the
macro mechanics (exact `run-operation` commands, the casting/renaming/boolean
cleanup pass) and the reasoning for codegen-first — it isn't repeated here.

Where this project differs from that skill's generic defaults:

1. **One source, so stay flat.** `models/staging/` has no per-source
   subdirectories and no `stg_<source>__<entity>` prefix — just
   `stg_<table>.sql`, matching every existing file there. The generic skill
   already says a single-source project can do this; it's not an exception,
   it's the rule here.

2. **Source and model YAML are shared files, not one per table.** This
   project keeps one source block (`models/staging/_ztc__sources.yml`) and
   one models file (`models/staging/_stg__models.yml`) for the whole
   directory. Run `generate_source` / `generate_model_yaml` exactly as the
   dbt-codegen skill describes, but merge the generated table/model block
   into the existing file's `tables:`/`models:` list — never write a new
   `<table>.yml` or `stg_<table>.yml`.

3. **Documentation floors are enforced, not optional:** every column needs a
   non-empty description (`checks/documentation/columns_are_documented.sql`),
   the model description needs 50+ characters, and the source table
   description needs 30+ (`checks/documentation/documentation_is_substantive.sql`).
   A codegen-generated blank description will fail `dbt check`, not just look
   incomplete.

4. **Validate with this project's actual gate**, not bare `dbt parse`:
   ```bash
   dbt parse --write-metadata --no-manage-state
   dbt check --no-manage-state
   ```
   `dbt check` is what catches a missed description or a model that drifted
   from 1:1 with its source
   (`checks/lineage/staging_models_are_one_to_one_with_sources.sql`).
