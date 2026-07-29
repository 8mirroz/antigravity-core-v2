# ADR-011: OpenDataLoader PDF 2.5.0 Integration in Antigravity via LightRAG

## Status

Accepted

## Context

Antigravity requires a robust, local, unified PDF ingestion pipeline for document processing and knowledge base population. Previously, document ingestion lacked bounding-box level citation capabilities, isolated sandboxing for PDF parsing, and unified fallback logic.

OpenDataLoader PDF 2.5.0 supports:
- High-fidelity Markdown extraction.
- Detailed JSON structure with page bounding boxes for precise citations.
- Dual execution modes: local `fast` (text/layout-based) and `hybrid` (layout + local OCR/deep parser).
- Filtering of hidden prompt-injection layers embedded inside untrusted PDFs.

Instead of implementing fragmented parsers, OpenDataLoader PDF `2.5.0` is integrated as a single local PDF ingestion adapter built on top of the existing `repos/mcp/lightrag` MCP server.

## Decision

1. **Managed Python Runtime**:
   - Dependencies: `opendataloader-pdf[hybrid]==2.5.0` managed in an isolated `uv` environment (`repos/mcp/lightrag/python`).
   - Runtime requirements: Uses system OpenJDK (Java 25+).

2. **Security & Isolation**:
   - Path allowlist: Strictly accepts PDFs located within `~/.antigravity/pdf-inbox` or the current active workspace.
   - Path canonicalization: Enforces `realpath` resolution and blocks symlink escape outside allowlisted directories.
   - Validation: Validates PDF magic bytes (`%PDF-`), file size limits (<= 250 MiB), and page count limits (<= 1,000 pages).
   - Prompt Injection Protection: Filters hidden prompt-injection layers and system-override directives from extracted text.
   - External API Policy: `external-hybrid` requires explicit approval gate. Unapproved requests return `approval_required`. PII sanitization is an explicit opt-in parameter (`sanitize_pii`), not a hidden mutation.

3. **Artifact Storage**:
   - Artifacts are saved locally at `~/.antigravity/pdf-ingest/<sha256>/`:
     - `document.md` — Cleaned Markdown content.
     - `document.json` — Structured JSON with bounding boxes for exact section/quote references.
     - `manifest.json` — Provenance metadata (SHA256, parser version `2.5.0`, mode, quality state, timestamps, source path link).
   - LightRAG indexes `document.md` and attaches provenance metadata, leaving `document.json` on disk for exact quotes.

4. **Auto-Mode & Fallback**:
   - Mode `auto` attempts local hybrid parsing first.
   - If hybrid health check or parsing fails, the system automatically falls back to `fast` mode and flags `quality_state: degraded` with `degradation_reason`.

5. **MCP API Surface**:
   - `pdf_status`: Version, JDK status, local/hybrid backend health.
   - `pdf_extract`: Returns Markdown + JSON with bounding boxes + manifest provenance without indexing.
   - `pdf_ingest`: Extracts PDF and indexes cleaned Markdown into LightRAG knowledge base.

## Consequences

- Lowers risk of unvetted cloud dependencies by keeping parsing local.
- Improves citation fidelity with bounding box JSON stored per SHA256 artifact.
- Guarantees backward compatibility and system security with strict path validation and automatic hybrid->fast fallback.

## Rollback

- Revert changes to `repos/mcp/lightrag` and Makefile.
- User configs can be restored from automatically created `.bak` files.
