# CLAUDE.md — SQLite / Cloudflare D1 Zero-Downtime Migrations

> Copy this file to your repository root as `CLAUDE.md` (or `AGENTS.md`). Edit the command names and folder paths to match your exact repo before committing.

## Project Scope
Expand-and-contract schema evolution, composite indexing, and fast rollbacks for SQLite and Cloudflare D1 databases.

## Core Commands
```bash
sqlite3 local.db '.schema'
sqlite3 local.db 'EXPLAIN QUERY PLAN SELECT ...'
wrangler d1 migrations list <db> --remote
wrangler d1 migrations apply <db> --local
```

## Directory Layout
```text
migrations/0001_init.sql     # Base schema & indexes
migrations/0002_add_col.sql  # Additive nullable column
migrations/0003_backfill.sql # Chunked safe update
scripts/verify-indexes.sql   # EXPLAIN checks for hot queries
```

## Engineering Rules
- Follow expand-and-contract: add new nullable columns first, deploy dual-read code, backfill data, then switch writes; drop obsolete columns only in a later release.
- Create composite indexes matching exact leftmost-prefix order of `WHERE` equality filters, followed by range/sort (`ORDER BY`) columns.
- Avoid wrapping indexed columns in functions (`LOWER(email)`, `DATE(created_at)`) or leading wildcards (`LIKE '%foo'`) unless an identical expression index exists.
- Always snapshot or export a backup before applying irreversible migrations against production.
- Test every migration file against a local clone populated with representative row counts.

## Common Mistakes to Avoid
- Using `CREATE INDEX` without checking existing indexes adds unnecessary write overhead on insert-heavy tables.
- Adding `NOT NULL` without a `DEFAULT` fails on tables containing existing rows.
- Mixing schema changes and huge unbatched updates inside one SQLite migration risks lock timeouts.

## Security & Data Safety
- Restrict foreign-key cascades carefully so deleting one child/parent test row never wipes billing history.
- Ensure personally identifiable fields are excluded from diagnostic query logs.

## Definition of Done
Verify migration applies cleanly locally, inspect `EXPLAIN QUERY PLAN` for `SEARCH ... USING INDEX` (no unexpected `SCAN`), and confirm backup exists.
- Keep diffs tightly scoped to the user's request; do not refactor unrelated files.
- Never invent test results, fake metrics, or mock data presented as live production output.
- Do not modify existing secrets, `.env` files, or unrelated lockfiles unless requested.
