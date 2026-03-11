/**
 * Canonical Antigravity Scraper
 * Minimal web scraping template with Playwright
 */

import { chromium } from "playwright";
import { logger } from "./lib/logger.js";
import { saveToJsonl, type ScrapedData } from "./lib/storage.js";

const DEFAULT_URL = "https://example.com";
const OUTPUT_FILE = "./data/results.jsonl";

async function scrape(url: string): Promise<ScrapedData> {
    logger.info(`Starting scrape: ${url}`);

    const browser = await chromium.launch({ headless: true });
    const page = await browser.newPage();

    try {
        await page.goto(url, { waitUntil: "domcontentloaded" });

        // Extract title
        const title = await page.title();
        logger.info(`Page title: ${title}`);

        // Extract first 5 links
        const links = await page.evaluate(() => {
            const anchors = Array.from(document.querySelectorAll("a[href]"));
            return anchors
                .slice(0, 5)
                .map((a) => (a as HTMLAnchorElement).href)
                .filter((href) => href.startsWith("http"));
        });

        logger.info(`Found ${links.length} links`);

        return {
            url,
            timestamp: new Date().toISOString(),
            title,
            links,
        };
    } finally {
        await browser.close();
    }
}

async function main(): Promise<void> {
    const url = process.argv[2] || DEFAULT_URL;

    try {
        const data = await scrape(url);
        saveToJsonl(OUTPUT_FILE, data);

        // Print summary
        console.log("\n" + "=".repeat(50));
        console.log("📊 Scraping Summary");
        console.log("=".repeat(50));
        console.log(`URL:    ${data.url}`);
        console.log(`Title:  ${data.title}`);
        console.log(`Links:  ${data.links.length}`);
        console.log(`Saved:  ${OUTPUT_FILE}`);
        console.log("=".repeat(50) + "\n");
    } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        logger.error(`Scraping failed: ${message}`);
        process.exit(1);
    }
}

main();
