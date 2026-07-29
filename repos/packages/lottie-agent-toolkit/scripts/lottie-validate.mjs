import { statSync } from 'node:fs';
import { DotLottieReader } from '@lottiefiles/dotlottie-io';
import {
  extension,
  parseArgs,
  printResult,
  readJson,
  requireFile,
  validateLottieObject,
} from './_lottie-common.mjs';

const args = parseArgs(process.argv);
const input = requireFile(args[0]);
const jsonMode = args.includes('--json');
const ext = extension(input);

let result;

if (ext === '.json') {
  try {
    const { raw, value } = readJson(input);
    const validation = validateLottieObject(value, Buffer.byteLength(raw));
    result = {
      ok: validation.errors.length === 0,
      type: 'lottie-json',
      path: input,
      ...validation,
    };
  } catch (error) {
    result = { ok: false, type: 'lottie-json', path: input, errors: [error.message], warnings: [], info: {} };
  }
} else if (ext === '.lottie') {
  const errors = [];
  const warnings = [];
  const info = { bytes: statSync(input).size, animations: [] };

  try {
    const reader = DotLottieReader.open(input);
    const manifest = JSON.parse(reader.getManifestJson());
    const ids = reader.animationIds();

    info.manifest = manifest;
    info.animationIds = ids;
    info.themeIds = reader.themeIds();
    info.stateMachineIds = reader.stateMachineIds();

    if (ids.length === 0) errors.push('dotLottie package contains no animations.');

    for (const id of ids) {
      const json = reader.getAnimationJson(id);
      if (!json) {
        errors.push(`Manifest animation '${id}' is missing from the archive.`);
        continue;
      }
      try {
        const parsed = JSON.parse(json);
        const validation = validateLottieObject(parsed, Buffer.byteLength(json));
        info.animations.push({ id, ...validation.info });
        errors.push(...validation.errors.map((message) => `[${id}] ${message}`));
        warnings.push(...validation.warnings.map((message) => `[${id}] ${message}`));
      } catch (error) {
        errors.push(`[${id}] Invalid animation JSON: ${error.message}`);
      }
    }

    result = { ok: errors.length === 0, type: 'dotlottie', path: input, errors, warnings, info };
  } catch (error) {
    result = { ok: false, type: 'dotlottie', path: input, errors: [error.message], warnings, info };
  }
} else {
  result = {
    ok: false,
    path: input,
    errors: [`Unsupported extension: ${ext}`],
    warnings: [],
    info: {},
  };
}

printResult(result, jsonMode);
if (!result.ok) process.exit(1);
