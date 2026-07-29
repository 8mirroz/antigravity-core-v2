import { statSync } from 'node:fs';
import { DotLottieReader } from '@lottiefiles/dotlottie-io';
import { extension, parseArgs, readJson, requireFile, validateLottieObject } from './_lottie-common.mjs';

const args = parseArgs(process.argv);
const input = requireFile(args[0]);
const ext = extension(input);

if (ext === '.json') {
  const { raw, value } = readJson(input);
  const validation = validateLottieObject(value, Buffer.byteLength(raw));
  console.log(JSON.stringify({
    type: 'lottie-json',
    path: input,
    ...validation.info,
    errors: validation.errors,
    warnings: validation.warnings,
  }, null, 2));
} else if (ext === '.lottie') {
  const reader = DotLottieReader.open(input);
  const manifest = JSON.parse(reader.getManifestJson());
  const animations = [];
  for (const id of reader.animationIds()) {
    const json = reader.getAnimationJson(id);
    if (!json) continue;
    const parsed = JSON.parse(json);
    const validation = validateLottieObject(parsed, Buffer.byteLength(json));
    animations.push({ id, ...validation.info, errors: validation.errors, warnings: validation.warnings });
  }

  console.log(JSON.stringify({
    type: 'dotlottie',
    path: input,
    bytes: statSync(input).size,
    manifest,
    animationIds: reader.animationIds(),
    themeIds: reader.themeIds(),
    stateMachineIds: reader.stateMachineIds(),
    animations,
  }, null, 2));
} else {
  throw new Error(`Unsupported extension: ${ext}`);
}
