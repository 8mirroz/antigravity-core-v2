import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { parseArgs, requireControlledOutput, validateLottieObject } from './_lottie-common.mjs';

const [inputArg, outputArg] = parseArgs(process.argv);
if (!inputArg || !outputArg) {
  throw new Error('Usage: pnpm run lottie:normalize -- input.json output.json');
}

const input = resolve(inputArg);
const output = requireControlledOutput(outputArg);

if (input === output) throw new Error('Output must differ from input.');
if (existsSync(output)) throw new Error(`Output already exists: ${output}`);

const raw = readFileSync(input, 'utf8');
const value = JSON.parse(raw);
const validation = validateLottieObject(value, Buffer.byteLength(raw));
if (validation.errors.length > 0) {
  throw new Error(`Input validation failed: ${validation.errors.join('; ')}`);
}
const normalized = `${JSON.stringify(value)}\n`;
const outputValidation = validateLottieObject(JSON.parse(normalized), Buffer.byteLength(normalized));
if (outputValidation.errors.length > 0) {
  throw new Error(`Normalized output validation failed: ${outputValidation.errors.join('; ')}`);
}
writeFileSync(output, normalized, { flag: 'wx' });

console.log(JSON.stringify({
  input,
  output,
  bytesBefore: Buffer.byteLength(raw),
  bytesAfter: Buffer.byteLength(normalized),
  reductionBytes: Buffer.byteLength(raw) - Buffer.byteLength(normalized),
}, null, 2));
