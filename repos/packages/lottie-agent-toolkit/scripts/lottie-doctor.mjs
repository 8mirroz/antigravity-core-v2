import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, parse } from 'node:path';

const require = createRequire(import.meta.url);
const minimum = [18, 17, 0];
const current = process.versions.node.split('.').map(Number);

function atLeast(version, expected) {
  for (let i = 0; i < expected.length; i += 1) {
    if ((version[i] ?? 0) > expected[i]) return true;
    if ((version[i] ?? 0) < expected[i]) return false;
  }
  return true;
}

function findPackageJson(packageName) {
  let dir = dirname(require.resolve(packageName));
  const root = parse(dir).root;

  while (dir !== root) {
    const candidate = join(dir, 'package.json');
    if (existsSync(candidate)) {
      const pkg = JSON.parse(readFileSync(candidate, 'utf8'));
      if (pkg.name === packageName) return { path: candidate, pkg };
    }
    dir = dirname(dir);
  }
  throw new Error(`Could not locate package.json for ${packageName}`);
}

const packages = [
  '@lottiefiles/dotlottie-io',
  '@lottiefiles/relottie',
  '@lottiefiles/relottie-cli',
  '@lottiefiles/relottie-extract-features',
  '@lottiefiles/relottie-metadata',
];

let failed = false;
console.log(`Node: ${process.versions.node}`);
if (!atLeast(current, minimum)) {
  console.error('Node must be >=18.17.0.');
  failed = true;
}

for (const name of packages) {
  try {
    const { pkg } = findPackageJson(name);
    console.log(`${name}: ${pkg.version}`);
  } catch (error) {
    console.error(`${name}: missing (${error.message})`);
    failed = true;
  }
}

if (failed) process.exit(1);
console.log('Lottie toolkit doctor: PASS');
