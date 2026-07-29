import { existsSync, readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, extname, join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { parseArgs } from './_lottie-common.mjs';

const root = resolve(parseArgs(process.argv)[0] ?? 'assets/lottie');
const supported = new Set(['.json', '.lottie']);
const scriptDirectory = dirname(fileURLToPath(import.meta.url));

if (!existsSync(root)) {
  console.log(`No Lottie files found under ${root}; nothing to validate.`);
  process.exit(0);
}

function collect(dir, output = []) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    const stat = statSync(path);
    if (stat.isDirectory()) collect(path, output);
    else if (supported.has(extname(path).toLowerCase())) output.push(path);
  }
  return output;
}

const files = collect(root);
if (files.length === 0) {
  console.log(`No Lottie files found under ${root}; nothing to validate.`);
  process.exit(0);
}

let failed = 0;
for (const file of files) {
  console.log(`\n==> ${file}`);
  const result = spawnSync(process.execPath, [join(scriptDirectory, 'lottie-validate.mjs'), file], {
    stdio: 'inherit',
  });
  if (result.status !== 0) failed += 1;
}

console.log(`\nValidated ${files.length} file(s); failures: ${failed}.`);
if (failed > 0) process.exit(1);
