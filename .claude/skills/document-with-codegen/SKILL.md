---
name: document-with-codegen
description: Document an existing model's columns in ztc-core by generating its real column list with dbt-codegen first, then writing descriptions as a second pass — never from memory of what the columns are probably called. Use when asked to document a model, add column descriptions, or fill in a property file for staging, intermediate, or core models.
---

# Document with codegen first

Same rule as the dbt-codegen skill: structure comes from codegen, content
comes from you, and only content you can justify from what's actually on the
page. That skill covers sources and new staging models; this one covers
documenting any model that already exists — intermediate and core included,
where codegen's own skill doesn't reach.

1. **Generate the real column list** — don't retype it from memory, even for
   a model you just wrote:
   ```bash
   dbt --quiet run-operation generate_model_yaml --args '{"model_names": ["<model>"]}'
   ```

2. **Merge it into that layer's one shared property file**, not a new file —
   `_stg__models.yml`, `_int__models.yml`, or `_core__models.yml` depending
   on where `<model>` lives. If the model already has a block there, update
   it in place; don't create a second entry.

3. **Write descriptions, evidence-based only** — from the column name, its
   type, or an upstream model's existing description for the same column.
   An empty description is honest; a guessed one is a bug `dbt check` won't
   catch, because it only checks for length, not truth. The floors it does
   enforce:
   - Every column needs a non-empty description
     (`checks/documentation/columns_are_documented.sql`).
   - Model descriptions need 50+ characters, source table descriptions 30+
     (`checks/documentation/documentation_is_substantive.sql`) — a one-word
     description fails this and is worse than none: it looks documented and
     defeats the point.

4. **Validate:**
   ```bash
   dbt parse --write-metadata --no-manage-state
   dbt check --no-manage-state
   ```
