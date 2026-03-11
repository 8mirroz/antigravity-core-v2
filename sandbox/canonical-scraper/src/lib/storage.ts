/**
 * Storage utility for saving scraping results to JSONL
 */

import { appendFileSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { logger } from "./logger.js";

export interface ScrapedData {
    url: string;
    timestamp: string;
    title: string;
    links: string[];
}

/**
 * Save data to JSONL file (one JSON object per line)
 */
export function saveToJsonl(filepath: string, data: ScrapedData): void {
    try {
        // Ensure directory exists
        const dir = dirname(filepath);
        mkdirSync(dir, { recursive: true });

        // Append as single line JSON
        const jsonLine = JSON.stringify(data) + "\n";
        appendFileSync(filepath, jsonLine, "utf-8");

        logger.success(`Saved to ${filepath}`);
    } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        logger.error(`Failed to save data: ${message}`);
        throw error;
    }
}
