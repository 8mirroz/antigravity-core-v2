/**
 * Minimal logger utility
 */

type LogLevel = "info" | "success" | "error" | "warn";

const colors = {
    info: "\x1b[36m",    // Cyan
    success: "\x1b[32m", // Green
    error: "\x1b[31m",   // Red
    warn: "\x1b[33m",    // Yellow
    reset: "\x1b[0m",
};

function log(level: LogLevel, message: string): void {
    const timestamp = new Date().toISOString();
    const color = colors[level];
    const levelStr = level.toUpperCase().padEnd(7);
    console.log(`${color}[${timestamp}] ${levelStr}${colors.reset} ${message}`);
}

export const logger = {
    info: (message: string) => log("info", message),
    success: (message: string) => log("success", message),
    error: (message: string) => log("error", message),
    warn: (message: string) => log("warn", message),
};
