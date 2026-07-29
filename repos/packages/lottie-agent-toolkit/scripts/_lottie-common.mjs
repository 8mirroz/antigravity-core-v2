import { readFileSync, statSync } from 'node:fs';
import { extname, isAbsolute, relative, resolve } from 'node:path';

export function parseArgs(argv) {
  const args = argv.slice(2);
  return args[0] === '--' ? args.slice(1) : args;
}

export function requireFile(pathValue) {
  if (!pathValue) throw new Error('Input path is required.');
  const path = resolve(pathValue);
  const stat = statSync(path);
  if (!stat.isFile()) throw new Error(`Not a file: ${path}`);
  return path;
}

export function requireControlledOutput(pathValue) {
  if (!pathValue) throw new Error('Output path is required.');

  const output = resolve(pathValue);
  const workspace = resolve(process.env.LOTTIE_WORKSPACE_ROOT ?? process.cwd());
  const relation = relative(workspace, output);
  if (!relation || relation.startsWith('..') || isAbsolute(relation)) {
    throw new Error(`Output must be inside LOTTIE_WORKSPACE_ROOT: ${workspace}`);
  }

  return output;
}

export function readJson(path) {
  const raw = readFileSync(path, 'utf8');
  return { raw, value: JSON.parse(raw) };
}

export function extension(path) {
  return extname(path).toLowerCase();
}

export function walkObject(value, visitor, path = '$', depth = 0) {
  if (depth > 2048) throw new Error('Maximum inspection depth exceeded.');
  visitor(value, path);
  if (Array.isArray(value)) {
    value.forEach((item, index) => walkObject(item, visitor, `${path}[${index}]`, depth + 1));
  } else if (value && typeof value === 'object') {
    for (const [key, child] of Object.entries(value)) {
      walkObject(child, visitor, `${path}.${key}`, depth + 1);
    }
  }
}

export function validateLottieObject(value, bytes = 0, budgets = {}) {
  const errors = [];
  const warnings = [];
  const info = {};

  const b = {
    jsonBytesWarn: 524288,
    jsonBytesFail: 2097152,
    canvasWarn: 2048,
    canvasFail: 4096,
    layersWarn: 150,
    layersFail: 400,
    durationWarn: 30,
    durationFail: 120,
    fpsWarn: 60,
    fpsFail: 120,
    ...budgets,
  };

  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    errors.push('Root must be a JSON object.');
    return { errors, warnings, info };
  }

  if (typeof value.v !== 'string') errors.push('Missing or invalid `v` version string.');
  if (!Number.isFinite(value.w) || value.w <= 0) errors.push('Missing or invalid positive `w`.');
  if (!Number.isFinite(value.h) || value.h <= 0) errors.push('Missing or invalid positive `h`.');
  if (!Number.isFinite(value.fr) || value.fr <= 0) errors.push('Missing or invalid positive `fr`.');
  if (!Number.isFinite(value.ip)) errors.push('Missing or invalid numeric `ip`.');
  if (!Number.isFinite(value.op)) errors.push('Missing or invalid numeric `op`.');
  if (Number.isFinite(value.ip) && Number.isFinite(value.op) && value.op <= value.ip) {
    errors.push('`op` must be greater than `ip`.');
  }
  if (!Array.isArray(value.layers)) errors.push('Missing or invalid `layers` array.');

  const layerCount = Array.isArray(value.layers) ? value.layers.length : 0;
  const durationSeconds =
    Number.isFinite(value.fr) && value.fr > 0 && Number.isFinite(value.ip) && Number.isFinite(value.op)
      ? (value.op - value.ip) / value.fr
      : null;

  info.version = value.v ?? null;
  info.width = value.w ?? null;
  info.height = value.h ?? null;
  info.fps = value.fr ?? null;
  info.durationSeconds = durationSeconds;
  info.layers = layerCount;
  info.assets = Array.isArray(value.assets) ? value.assets.length : 0;
  info.bytes = bytes;

  if (bytes > b.jsonBytesFail) errors.push(`JSON size ${bytes} exceeds fail budget ${b.jsonBytesFail}.`);
  else if (bytes > b.jsonBytesWarn) warnings.push(`JSON size ${bytes} exceeds warning budget ${b.jsonBytesWarn}.`);

  const maxDimension = Math.max(Number(value.w) || 0, Number(value.h) || 0);
  if (maxDimension > b.canvasFail) errors.push(`Canvas dimension ${maxDimension} exceeds fail budget ${b.canvasFail}.`);
  else if (maxDimension > b.canvasWarn) warnings.push(`Canvas dimension ${maxDimension} exceeds warning budget ${b.canvasWarn}.`);

  if (layerCount > b.layersFail) errors.push(`Layer count ${layerCount} exceeds fail budget ${b.layersFail}.`);
  else if (layerCount > b.layersWarn) warnings.push(`Layer count ${layerCount} exceeds warning budget ${b.layersWarn}.`);

  if (durationSeconds !== null) {
    if (durationSeconds > b.durationFail) errors.push(`Duration ${durationSeconds.toFixed(2)}s exceeds fail budget ${b.durationFail}s.`);
    else if (durationSeconds > b.durationWarn) warnings.push(`Duration ${durationSeconds.toFixed(2)}s exceeds warning budget ${b.durationWarn}s.`);
  }

  if (Number.isFinite(value.fr)) {
    if (value.fr > b.fpsFail) errors.push(`FPS ${value.fr} exceeds fail budget ${b.fpsFail}.`);
    else if (value.fr > b.fpsWarn) warnings.push(`FPS ${value.fr} exceeds warning budget ${b.fpsWarn}.`);
  }

  let expressions = 0;
  let remoteAssets = 0;
  walkObject(value, (node) => {
    if (!node || typeof node !== 'object' || Array.isArray(node)) return;
    if (typeof node.x === 'string' && node.x.trim()) expressions += 1;
    if (typeof node.u === 'string' && /^https?:\/\//i.test(node.u)) remoteAssets += 1;
    if (typeof node.p === 'string' && /^https?:\/\//i.test(node.p)) remoteAssets += 1;
  });

  info.expressionFields = expressions;
  info.remoteAssetReferences = remoteAssets;
  if (expressions > 0) warnings.push(`Detected ${expressions} expression field(s); verify target renderer support.`);
  if (remoteAssets > 0) warnings.push(`Detected ${remoteAssets} remote asset reference(s); embed or explicitly allow them for release.`);

  return { errors, warnings, info };
}

export function printResult(result, jsonMode = false) {
  if (jsonMode) {
    console.log(JSON.stringify(result, null, 2));
    return;
  }
  console.log(`STATUS: ${result.ok ? 'PASS' : 'FAIL'}`);
  if (result.info) console.log(`INFO: ${JSON.stringify(result.info)}`);
  for (const warning of result.warnings ?? []) console.warn(`WARN: ${warning}`);
  for (const error of result.errors ?? []) console.error(`ERROR: ${error}`);
}
