# System Conventions

## Folder Semantics
- `configs/registry/` - Canonical files. NO runtime-specific prompts allowed here.
- `configs/adapters/` - Strictly mapping definitions between Canonical ID and Runtime ID.

## Naming Rules
- **Agents**: `<category>-<role>` (e.g. `research-repo-scout`)
- **Skills**: `<verb>-<object>` (e.g. `analyze-repository`)
- **Workflows**: `<input>-to-<output>` (e.g. `repo-scout-to-shortlist`)
- **Personas**: `<mode>` (e.g. `executive`, `critic`)

## Metadata Rules
All YAML schemas must be strictly enforced via `$schema` validation before deploying.
