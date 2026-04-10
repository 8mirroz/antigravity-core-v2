# Wiki-Core Agent Rules

Wiki-core follows the raw sources -> markdown wiki -> local search -> agent skills -> writeback pattern.

## Fixed Folders
- `raw/` is immutable source of truth. Agents may read raw files but must not edit, summarize in place, or delete them.
- `wiki/` is derived LLM-maintained markdown. Agents may create and update pages here when provenance is preserved.
- `schema/` defines page types, naming, citations, freshness, and writeback rules.
- `manifests/` records source hashes, ingest logs, and provenance state.
- `search/qmd/` stores qmd index state and adapter metadata only.
- `.skills/` stores source skills that can be published into `.agent/skills/wiki-*`.

## Query Protocol
Search `wiki/` first through qmd. If qmd is unavailable, use the local fallback search and report that fallback was used. Only inspect `raw/` when the wiki layer is missing, stale, or explicitly insufficient.

## Ingest Protocol
New source files enter through `raw/inbox/`. Ingest creates or updates a derived page in `wiki/_briefs/`, records SHA256 provenance in `manifests/sources.csv`, and appends `manifests/ingest-log.md`.

## Writeback Protocol
Write useful final answers to `wiki/` as derived pages. Never write answer synthesis into `raw/`. Every writeback page must include frontmatter with `page_type`, `created_at`, and `source`.

## Zera Policy
Zera may search wiki-core and write derived memory/brief pages. Project claims must separate evidence, inference, and uncertainty. Zera must not edit raw sources.
