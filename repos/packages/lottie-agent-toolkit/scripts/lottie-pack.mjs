import { existsSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { basename, extname, resolve } from 'node:path';
import { DotLottieBuilder, DotLottieReader } from '@lottiefiles/dotlottie-io';
import { parseArgs, requireControlledOutput, validateLottieObject } from './_lottie-common.mjs';

const [inputArg, outputArg, idArg] = parseArgs(process.argv);
if (!inputArg || !outputArg) {
  throw new Error('Usage: pnpm run lottie:pack -- input.json output.lottie [animation-id]');
}

const input = resolve(inputArg);
const output = requireControlledOutput(outputArg);
if (extname(input).toLowerCase() !== '.json') throw new Error('Input must be a .json file.');
if (extname(output).toLowerCase() !== '.lottie') throw new Error('Output must use the .lottie extension.');
if (existsSync(output)) throw new Error(`Output already exists: ${output}`);

const animationId = idArg ?? basename(input, extname(input)).replace(/[^a-zA-Z0-9_-]/g, '-');
const jsonBuffer = readFileSync(input);
const animation = JSON.parse(jsonBuffer.toString('utf8'));
const inputValidation = validateLottieObject(animation, jsonBuffer.length);
if (inputValidation.errors.length > 0) {
  throw new Error(`Input validation failed: ${inputValidation.errors.join('; ')}`);
}

const builder = new DotLottieBuilder();
builder.generator('lottie-agent-toolkit/1.0.0');
builder.initialAnimation(animationId);
builder.addAnimation(animationId, jsonBuffer);

const dotlottie = builder.build();
const bytes = dotlottie.toBytes();
const temporaryOutput = `${output}.${process.pid}.tmp`;

try {
  writeFileSync(temporaryOutput, bytes, { flag: 'wx' });
  const reader = DotLottieReader.open(temporaryOutput);
  const packaged = reader.getAnimationJson(animationId);
  if (!packaged) throw new Error(`Packaged animation '${animationId}' is missing.`);
  const outputValidation = validateLottieObject(JSON.parse(packaged), Buffer.byteLength(packaged));
  if (outputValidation.errors.length > 0) {
    throw new Error(`Packaged output validation failed: ${outputValidation.errors.join('; ')}`);
  }
  renameSync(temporaryOutput, output);
} catch (error) {
  rmSync(temporaryOutput, { force: true });
  throw error;
}

console.log(JSON.stringify({
  input,
  output,
  animationId,
  bytesBefore: jsonBuffer.length,
  bytesAfter: bytes.length,
}, null, 2));
