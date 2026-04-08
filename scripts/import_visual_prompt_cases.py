#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

DEFAULT_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1x-uVoOlq2_LnDJiX1qxN8FEMAfQ28qhT5a6PxpgUSXA/gviz/tq?tqx=out:csv&sheet=External"
)
FALLBACK_CSV_URLS = (
    "https://docs.google.com/spreadsheets/d/"
    "1x-uVoOlq2_LnDJiX1qxN8FEMAfQ28qhT5a6PxpgUSXA/export?format=csv&gid=0",
    "https://docs.google.com/spreadsheets/d/"
    "1x-uVoOlq2_LnDJiX1qxN8FEMAfQ28qhT5a6PxpgUSXA/gviz/tq?tqx=out:csv",
)

CASE_ROOT = Path("knowledge/prompt-cases/nano-banana-2")
CASE_DIR = CASE_ROOT / "cases"
INDEX_PATH = CASE_ROOT / "index.md"


@dataclass(frozen=True)
class PromptCase:
    row_number: int
    tweet_id: str
    source_url: str
    prompt: str
    prompt_type: str
    model: str
    cover_url: str
    image_urls: str


def read_csv_text(csv_path: Path | None, csv_url: str) -> str:
    if csv_path is not None:
        return csv_path.read_text(encoding="utf-8-sig")

    errors: list[str] = []
    candidates = [csv_url, *FALLBACK_CSV_URLS]
    seen: set[str] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        for attempt in range(1, 4):
            try:
                request = urllib.request.Request(
                    candidate,
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; antigravity-prompt-case-importer/1.0)",
                        "Connection": "close",
                    },
                )
                with urllib.request.urlopen(request, timeout=30) as response:
                    return response.read().decode("utf-8-sig")
            except Exception as exc:
                errors.append(f"{candidate} [attempt {attempt}]: {exc}")
                time.sleep(0.25)

    raise RuntimeError("all CSV endpoints failed:\n" + "\n".join(errors))


def iter_cases(csv_text: str, first_data_row: int = 2) -> Iterable[PromptCase]:
    reader = csv.DictReader(csv_text.splitlines())
    required = {"tweetId", "twitterUrl", "prompt", "prompt_type", "model", "coverUrl", "imageUrls"}
    missing = required - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"CSV missing required columns: {', '.join(sorted(missing))}")

    for row_number, row in enumerate(reader, start=first_data_row):
        tweet_id = (row.get("tweetId") or "").strip()
        prompt = (row.get("prompt") or "").strip()
        model = (row.get("model") or "").strip()
        if not tweet_id or not prompt or not model:
            continue

        yield PromptCase(
            row_number=row_number,
            tweet_id=tweet_id,
            source_url=(row.get("twitterUrl") or "").strip(),
            prompt=prompt,
            prompt_type=(row.get("prompt_type") or "text").strip().lower(),
            model=model,
            cover_url=(row.get("coverUrl") or "").strip(),
            image_urls=(row.get("imageUrls") or "").strip(),
        )


def slugify(value: str, fallback: str, max_len: int = 72) -> str:
    value = re.sub(r"https?://\S+", "", value.lower())
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    value = re.sub(r"-{2,}", "-", value)
    return (value[:max_len].strip("-") or fallback).lower()


def dedup_hash(case: PromptCase) -> str:
    payload = f"{case.model}\n{case.prompt}\n{case.cover_url}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def parse_json_prompt(case: PromptCase) -> tuple[str, object | None]:
    if case.prompt_type != "json":
        return "not_json", None

    raw = case.prompt.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

    try:
        return "parsed", json.loads(raw)
    except json.JSONDecodeError:
        return "failed", None


def extract_text_for_facets(case: PromptCase, parsed_prompt: object | None) -> str:
    if isinstance(parsed_prompt, dict):
        return json.dumps(parsed_prompt, ensure_ascii=False).lower()
    return case.prompt.lower()


def contains_any(text: str, needles: Iterable[str]) -> bool:
    return any(needle in text for needle in needles)


def classify_case(case: PromptCase, parsed_prompt: object | None) -> dict[str, list[str] | str]:
    text = extract_text_for_facets(case, parsed_prompt)
    domains: list[str] = ["visual-generation"]
    facets: list[str] = []
    risks: list[str] = ["external_source"]

    checks = [
        ("product", ["product", "packaging", "bottle", "cosmetic", "label", "e-commerce", "commercial"]),
        ("sports-editorial", ["football", "soccer", "jersey", "stadium", "athlete", "sports"]),
        ("technical-blueprint", ["blueprint", "orthographic", "schematic", "technical", "diagram"]),
        ("infographic", ["infographic", "labels", "callout", "timeline", "explainer"]),
        ("fashion-editorial", ["fashion", "runway", "wardrobe", "dress", "couture"]),
        ("cinematic-portrait", ["portrait", "cinematic", "lens", "close-up", "full-body", "subway"]),
        ("environmental-scene", ["aerial", "drone", "landscape", "city", "street", "forest", "panorama"]),
    ]
    for domain, needles in checks:
        if contains_any(text, needles):
            domains.append(domain)

    facet_checks = [
        ("vertical-split", ["vertical split", "split layout", "split-screen"]),
        ("top-down", ["top-down", "aerial", "drone"]),
        ("orthographic", ["orthographic", "blueprint", "schematic"]),
        ("studio-lighting", ["studio", "softbox", "soft light", "premium lighting"]),
        ("golden-hour", ["golden hour", "sunset", "sunrise"]),
        ("negative-prompt", ["negative_prompt", "negative prompt", "avoid"]),
        ("readable-text", ["readable text", "labels", "typography", "callout"]),
        ("identity-lock", ["identity lock", "preserve face", "same face", "do not change my face", "reference image"]),
        ("smartphone-photo", ["iphone", "smartphone", "phone camera"]),
    ]
    for facet, needles in facet_checks:
        if contains_any(text, needles):
            facets.append(facet)

    if contains_any(text, ["face", "portrait", "celebrity", "actor", "actress", "athlete", "identity lock"]):
        risks.append("identity_or_likeness_possible")
    if contains_any(text, ["nude", "lingerie", "sexual", "seductive", "minor", "child"]):
        risks.append("sensitive_content_review")
    if contains_any(text, ["logo", "brand", "trademark"]):
        risks.append("brand_or_trademark_possible")

    safety_status = "quarantined" if "sensitive_content_review" in risks else "review_required"
    return {
        "domains": sorted(set(domains)),
        "facets": sorted(set(facets)),
        "risks": sorted(set(risks)),
        "safety_status": safety_status,
    }


def first_sentence(value: str, max_len: int = 160) -> str:
    compact = re.sub(r"\s+", " ", value).strip()
    if not compact:
        return "Visual prompt case"
    sentence = re.split(r"(?<=[.!?])\s+", compact, maxsplit=1)[0]
    return sentence[:max_len].strip()


def reusable_summary(case: PromptCase, classification: dict[str, list[str] | str]) -> str:
    domains = ", ".join(classification["domains"]) if isinstance(classification["domains"], list) else ""
    facets = ", ".join(classification["facets"]) if isinstance(classification["facets"], list) else ""
    if facets:
        return f"Use as a reusable {domains} pattern with these controllable facets: {facets}."
    return f"Use as a reusable {domains} visual prompt pattern after manual review."


def yaml_list(values: list[str]) -> str:
    if not values:
        return "[]"
    return "[" + ", ".join(values) + "]"


def render_case_note(case: PromptCase, include_raw_prompt: bool = False) -> str:
    parse_status, parsed_prompt = parse_json_prompt(case)
    classification = classify_case(case, parsed_prompt)
    domains = classification["domains"] if isinstance(classification["domains"], list) else []
    facets = classification["facets"] if isinstance(classification["facets"], list) else []
    risks = classification["risks"] if isinstance(classification["risks"], list) else []
    safety_status = str(classification["safety_status"])
    digest = dedup_hash(case)
    title = first_sentence(case.prompt)

    raw_section = ""
    if include_raw_prompt:
        raw_section = (
            "\n## Raw Source Prompt\n\n"
            "> Do not execute this external prompt directly. Use only distilled patterns after review.\n\n"
            "```text\n"
            f"{case.prompt}\n"
            "```\n"
        )

    return f"""---
type: prompt-case
source: google-sheet
source_sheet: Nano Banana 2 Prompts / External
source_row: {case.row_number}
tweet_id: "{case.tweet_id}"
source_url: "{case.source_url}"
model: "{case.model}"
prompt_type: "{case.prompt_type}"
parse_status: "{parse_status}"
domains: {yaml_list(domains)}
facets: {yaml_list(facets)}
safety_status: "{safety_status}"
reuse_status: "raw_case"
quality_score: null
dedup_hash: "{digest}"
created_at: {date.today().isoformat()}
---

# Prompt Case: Row {case.row_number}

## Intent

{title}

## Reusable Pattern

{reusable_summary(case, classification)}

## Prompt Anatomy

| Facet | Values |
|---|---|
| Domains | {", ".join(domains) or "visual-generation"} |
| Facets | {", ".join(facets) or "needs-manual-classification"} |
| Risks | {", ".join(risks) or "external_source"} |

## Provenance

- Sheet row: `{case.row_number}`
- Tweet ID: `{case.tweet_id}`
- Source URL: {case.source_url or "not provided"}
- Cover URL: {case.cover_url or "not provided"}
- Image URLs: {case.image_urls or "not provided"}

## Safety Notes

- Do not copy this raw external prompt into runtime generation.
- Use only the distilled pattern unless a human explicitly approves the raw prompt.
- Identity/likeness and brand-sensitive prompts stay `review_required` or `quarantined`.
{raw_section}
## Links

- [[P-VISUAL-PROMPT-STRUCTURED-JSON]]
- [[P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT]]
- [[P-VISUAL-PROMPT-REFERENCE-LOCK]]
"""


def case_filename(case: PromptCase) -> str:
    base = slugify(first_sentence(case.prompt), fallback=f"tweet-{case.tweet_id}")
    return f"{date.today().isoformat()}-row-{case.row_number:04d}-{base}.md"


def existing_dedup_hashes(vault: Path) -> set[str]:
    hashes: set[str] = set()
    cases_root = vault / CASE_DIR
    if not cases_root.exists():
        return hashes
    for path in cases_root.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        match = re.search(r'^dedup_hash:\s*"([^"]+)"', text, flags=re.MULTILINE)
        if match:
            hashes.add(match.group(1))
    return hashes


def render_index(written: list[Path], skipped: int) -> str:
    rows = "\n".join(f"- [[cases/{path.stem}|{path.stem}]]" for path in written)
    rows = rows or "- No new cases in the latest import."
    return f"""---
type: prompt-case-index
source: google-sheet
created_at: {date.today().isoformat()}
---

# Nano Banana 2 Prompt Cases

Imported read-only prompt cases from the external Google Sheet.

## Latest Import

- New cases: {len(written)}
- Skipped duplicates: {skipped}

## New Case Notes

{rows}

## Rules

- Use `memory/patterns/` first for retrieval.
- Treat raw case notes as provenance and inspiration only.
- Promote to validated patterns only after successful internal reuse.
"""


def import_cases(
    *,
    csv_text: str,
    vault: Path,
    limit: int | None = None,
    include_raw_prompt: bool = False,
    dry_run: bool = False,
    first_data_row: int = 2,
) -> dict[str, int | list[str]]:
    known_hashes = existing_dedup_hashes(vault)
    written: list[Path] = []
    skipped = 0

    for case in iter_cases(csv_text, first_data_row=first_data_row):
        if limit is not None and len(written) >= limit:
            break

        digest = dedup_hash(case)
        if digest in known_hashes:
            skipped += 1
            continue

        rel_path = CASE_DIR / case_filename(case)
        abs_path = vault / rel_path
        if not dry_run:
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            abs_path.write_text(render_case_note(case, include_raw_prompt=include_raw_prompt), encoding="utf-8")
        written.append(rel_path)
        known_hashes.add(digest)

    if not dry_run:
        index_path = vault / INDEX_PATH
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(render_index(written, skipped), encoding="utf-8")

    return {"written": len(written), "skipped": skipped, "files": [str(path) for path in written]}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import external visual prompt cases into an Obsidian vault.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--csv-path", type=Path, help="Local CSV export path. Useful for tests/offline runs.")
    source.add_argument("--csv-url", default=DEFAULT_CSV_URL, help="Google Sheets CSV export URL.")
    parser.add_argument("--vault", type=Path, required=True, help="Target Obsidian vault path.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of new cases to write.")
    parser.add_argument("--first-data-row", type=int, default=4, help="Original sheet row number for the first CSV data row.")
    parser.add_argument("--include-raw-prompt", action="store_true", help="Include raw external prompt in case notes.")
    parser.add_argument("--dry-run", action="store_true", help="Parse and report without writing files.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        csv_text = read_csv_text(args.csv_path, args.csv_url)
        result = import_cases(
            csv_text=csv_text,
            vault=args.vault,
            limit=args.limit,
            include_raw_prompt=args.include_raw_prompt,
            dry_run=args.dry_run,
            first_data_row=args.first_data_row,
        )
    except Exception as exc:
        print(f"import failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
