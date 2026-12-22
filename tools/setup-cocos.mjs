#!/usr/bin/env node
// Install the Cocos command-line build tool into .tools/cocos-cli (not tracked by git).
//
//   node tools/setup-cocos.mjs
//
// Downloads three pinned sources from GitHub, installs their npm packages and compiles
// them. Takes roughly 10 minutes and 2.5 GB. Safe to run again: finished steps are skipped.
// To remove everything it installed, delete the .tools folder.

import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const tools = join(root, '.tools');
const cli = join(tools, 'cocos-cli');
const engine = join(cli, 'packages', 'engine');
const external = join(engine, 'native', 'external');
const marks = join(tools, 'setup-done');

// Versions that were built and tested together.
const CLI_REPO = 'https://github.com/cocos/cocos-cli.git';
const CLI_COMMIT = '0de21fba4b1c49a0db731bf19a64cd93aa67b64a';
const ENGINE_REPO = 'https://github.com/cocos/cocos4.git';
const ENGINE_TAG = '4.0.0-beta.4';
const EXTERNAL_REPO = 'https://github.com/cocos/cocos-engine-external.git';
const EXTERNAL_TAG = 'v4.0.0-10';

function fail(message) {
  console.error('setup: ' + message);
  process.exit(1);
}

function run(cmd, args, cwd, env = {}) {
  console.log(`setup: $ ${cmd} ${args.join(' ')}`);
  const r = spawnSync(cmd, args, { cwd, stdio: 'inherit', env: { ...process.env, GIT_TERMINAL_PROMPT: '0', ...env } });
  if (r.error) fail(`could not start ${cmd}: ${r.error.message}`);
  if (r.status !== 0) fail(`${cmd} ${args[0]} failed with exit code ${r.status}. Fix the cause and run this script again; finished steps are skipped.`);
}

/** Run a step once. A step that failed half-way runs again from its start. */
function step(name, title, body) {
  const mark = join(marks, name);
  if (existsSync(mark)) {
    console.log(`setup: [skip] ${title}`);
    return;
  }
  const started = Date.now();
  console.log(`\nsetup: ${title}`);
  body();
  writeFileSync(mark, new Date().toISOString() + '\n');
  console.log(`setup: done in ${Math.round((Date.now() - started) / 1000)} s`);
}

function has(cmd) {
  return spawnSync(cmd, ['--version'], { stdio: 'ignore' }).status === 0;
}

/** Every package-lock.json and .npmrc below dir, skipping installed packages and git data. */
function findFiles(dir, found = []) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === 'node_modules' || entry.name === '.git') continue;
    const path = join(dir, entry.name);
    if (entry.isDirectory()) findFiles(path, found);
    else if (entry.name === 'package-lock.json' || entry.name === '.npmrc') found.push(path);
  }
  return found;
}

const major = Number(process.versions.node.split('.')[0]);
if (major < 22) fail(`Node.js 22 or newer is needed; this is ${process.versions.node}.`);
if (!has('git')) fail('git is not installed.');
if (!has('npm')) fail('npm is not installed.');

mkdirSync(marks, { recursive: true });

step('1-cli', 'download the Cocos CLI source', () => {
  if (existsSync(cli)) fail(`${cli} exists but is incomplete. Delete the .tools folder and run again.`);
  run('git', ['clone', '--no-checkout', CLI_REPO, cli], tools);
  run('git', ['checkout', '--detach', CLI_COMMIT], cli);
});

step('2-engine', 'download the Cocos 4 engine source', () => {
  if (existsSync(engine) && readdirSync(engine).length) fail(`${engine} exists but is incomplete. Delete the .tools folder and run again.`);
  run('git', ['clone', '--depth', '1', '--branch', ENGINE_TAG, ENGINE_REPO, engine], cli);
});

step('3-external', 'download the engine web modules', () => {
  if (existsSync(external) && readdirSync(external).length) fail(`${external} exists but is incomplete. Delete the .tools folder and run again.`);
  // Only the emscripten folder is needed for web builds; the rest is native libraries.
  run('git', ['clone', '--depth', '1', '--branch', EXTERNAL_TAG, '--filter=blob:none', '--sparse', EXTERNAL_REPO, external], engine);
  run('git', ['sparse-checkout', 'set', 'emscripten'], external);
});

step('4-registry-v2', 'point npm at the official registry', () => {
  // The sources are pinned to mirrors in China. Use registry.npmjs.org everywhere instead.
  let changed = 0;
  for (const file of findFiles(cli)) {
    const before = readFileSync(file, 'utf8');
    let after;
    if (file.endsWith('.npmrc')) {
      after = 'registry=https://registry.npmjs.org/\n';
    } else {
      after = before.replace(/"resolved": "https?:\/\/[^"/]*(?:npmmirror\.com|huaweicloud\.com|taobao\.org)[^"]*"/g, (line) =>
        line
          .replace(/https?:\/\/registry\.npmmirror\.com\//, 'https://registry.npmjs.org/')
          .replace(/https?:\/\/[^"/]*huaweicloud\.com\/repository\/npm\//, 'https://registry.npmjs.org/')
          .replace(/https?:\/\/registry\.npm\.taobao\.org\//, 'https://registry.npmjs.org/')
          .replace('/download/', '/-/')
          .replace(/\?cache=[^"]*/, ''),
      );
      // Some mirror entries repeat the scope in the file name (/-/@scope/name-1.0.0.tgz).
      // The official registry only serves /-/name-1.0.0.tgz.
      after = after.replace(/("resolved": "https:\/\/registry\.npmjs\.org\/[^"]*\/-\/)@[^"/]+\//g, '$1');
    }
    if (after !== before) {
      writeFileSync(file, after);
      changed++;
    }
  }
  console.log(`setup: rewrote ${changed} file(s)`);
});

step('5-cli-packages', 'install the CLI packages', () => {
  run('npm', ['ci'], cli, { COCOS_SKIP_POSTINSTALL_PREPARE: 'true' });
});

step('6-engine-packages', 'install the engine packages', () => {
  run('npm', ['run', 'install:engine'], cli);
});

step('7-compile-engine', 'compile the engine', () => {
  run(process.execPath, ['--max-old-space-size=8192', 'workflow/compiler-engine.js', '--engine-path', 'packages/engine'], cli);
  run(process.execPath, ['workflow/build-cc-module.js'], cli);
});

step('8-compile-cli', 'compile the CLI', () => {
  run('npm', ['run', 'build'], cli);
});

if (!existsSync(join(cli, 'dist', 'entry', 'cli.js'))) fail('the CLI was compiled but dist/entry/cli.js is missing.');
console.log('\nsetup: ready. Build a game with: node tools/build.mjs games/<name>/main.ts');
