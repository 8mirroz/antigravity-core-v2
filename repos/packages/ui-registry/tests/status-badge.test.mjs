import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

test("status badge uses semantic tokens and no network APIs", () => {
  const source = readFileSync(new URL("../src/status-badge.tsx", import.meta.url), "utf8");
  assert.match(source, /--ag-success/);
  assert.doesNotMatch(source, /fetch\(|XMLHttpRequest|https?:\/\//);
});
