# Canonical Scraper

**Purpose:** Minimal web scraping template with Playwright for Antigravity workspace.

This is a reference implementation demonstrating the standard structure for web scraping projects using TypeScript and Playwright.

## Structure

```
canonical-scraper/
├── package.json          # Dependencies (Playwright, TypeScript)
├── tsconfig.json         # TypeScript configuration
├── src/
│   ├── index.ts          # Main scraper entry point
│   └── lib/
│       ├── logger.ts     # Minimal colored logger
│       └── storage.ts    # JSONL storage utility
├── data/
│   └── .gitkeep          # Results directory
└── README.md             # This file
```

## Installation

```bash
npm install
npx playwright install chromium
```

## Usage

### Default Scrape (example.com)
```bash
npm run scrape
```

### Custom URL
```bash
npm run scrape https://github.com
```

Or using tsx directly:
```bash
npm run dev https://news.ycombinator.com
```

## What It Does

1. Opens the URL in headless Chromium browser
2. Extracts page title
3. Collects first 5 links from the page
4. Saves results to `data/results.jsonl` (one JSON object per line)
5. Prints summary to console

## Example Output

```
[2026-02-14T14:25:08.123Z] INFO    Starting scrape: https://example.com
[2026-02-14T14:25:09.456Z] INFO    Page title: Example Domain
[2026-02-14T14:25:09.789Z] INFO    Found 1 links
[2026-02-14T14:25:09.890Z] SUCCESS Saved to ./data/results.jsonl

==================================================
📊 Scraping Summary
==================================================
URL:    https://example.com
Title:  Example Domain
Links:  1
Saved:  ./data/results.jsonl
==================================================
```

## Customization

### Change Target URL
Edit the `DEFAULT_URL` constant in `src/index.ts` or pass URL as argument.

### Modify Extraction Logic
Update the `scrape()` function in `src/index.ts` to extract different data:

```typescript
// Example: Extract all paragraphs
const paragraphs = await page.evaluate(() => {
  return Array.from(document.querySelectorAll("p"))
    .map(p => p.textContent?.trim())
    .filter(Boolean);
});
```

### Change Output Format
Modify `src/lib/storage.ts` to save as CSV, JSON array, or other formats.

## Dependencies

- **Playwright** - Headless browser automation
- **TypeScript** - Type-safe JavaScript
- **tsx** - TypeScript execution for development

## Standards

This template follows the [Antigravity Workspace Standard](../../configs/rules/WORKSPACE_STANDARD.md):
- ✅ Located in `sandbox/` for experimental work
- ✅ Minimal, focused dependencies
- ✅ Type-safe with strict TypeScript
- ✅ Structured logging and error handling
- ✅ Complete documentation
- ✅ Ready for validation before promotion to `repos/data/`
