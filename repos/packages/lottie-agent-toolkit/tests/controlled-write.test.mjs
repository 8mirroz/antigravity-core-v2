import assert from 'node:assert/strict';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';

const toolkitRoot = resolve(import.meta.dirname, '..');
const fixture = join(toolkitRoot, 'assets/lottie/minimal.json');

test('pack rejects an output outside LOTTIE_WORKSPACE_ROOT', () => {
  const outside = mkdtempSync(join(tmpdir(), 'lottie-toolkit-test-'));
  const output = join(outside, 'output.lottie');

  try {
    const result = spawnSync(
      process.execPath,
      ['scripts/lottie-pack.mjs', fixture, output, 'fixture'],
      {
        cwd: toolkitRoot,
        encoding: 'utf8',
        env: { ...process.env, LOTTIE_WORKSPACE_ROOT: toolkitRoot },
      },
    );

    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /inside LOTTIE_WORKSPACE_ROOT/);
    assert.equal(existsSync(output), false);
  } finally {
    rmSync(outside, { recursive: true, force: true });
  }
});

test('normalize rejects an output outside LOTTIE_WORKSPACE_ROOT', () => {
  const outside = mkdtempSync(join(tmpdir(), 'lottie-toolkit-test-'));
  const output = join(outside, 'output.json');

  try {
    const result = spawnSync(
      process.execPath,
      ['scripts/lottie-normalize.mjs', fixture, output],
      {
        cwd: toolkitRoot,
        encoding: 'utf8',
        env: { ...process.env, LOTTIE_WORKSPACE_ROOT: toolkitRoot },
      },
    );

    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /inside LOTTIE_WORKSPACE_ROOT/);
    assert.equal(existsSync(output), false);
  } finally {
    rmSync(outside, { recursive: true, force: true });
  }
});

test('pack validates and writes inside LOTTIE_WORKSPACE_ROOT', () => {
  const workspace = mkdtempSync(join(toolkitRoot, '.lottie-toolkit-test-'));
  const output = join(workspace, 'output.lottie');

  try {
    const result = spawnSync(
      process.execPath,
      ['scripts/lottie-pack.mjs', fixture, output, 'fixture'],
      {
        cwd: toolkitRoot,
        encoding: 'utf8',
        env: { ...process.env, LOTTIE_WORKSPACE_ROOT: toolkitRoot },
      },
    );

    assert.equal(result.status, 0, result.stderr);
    assert.equal(existsSync(output), true);
  } finally {
    rmSync(workspace, { recursive: true, force: true });
  }
});

test('validate-tree is safe to invoke from a project without Lottie assets', () => {
  const project = mkdtempSync(join(tmpdir(), 'lottie-project-test-'));

  try {
    const result = spawnSync(
      process.execPath,
      [join(toolkitRoot, 'scripts/lottie-validate-tree.mjs'), 'assets/lottie'],
      { cwd: project, encoding: 'utf8' },
    );

    assert.equal(result.status, 0, result.stderr);
    assert.match(result.stdout, /No Lottie files found/);
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});
