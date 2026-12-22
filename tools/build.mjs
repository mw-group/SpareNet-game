#!/usr/bin/env node
// Build one game into a web bundle.
//
//   node tools/build.mjs <game.ts> [--out <dir>] [--work <dir>] [--assets <dir>]
//
// What it does: makes (or reuses) a Cocos project in the work directory, puts the fixed
// empty scene, the middle engine and the game file into it, runs the Cocos CLI build and
// copies the result to the out directory.
//
// Needs the Cocos CLI built from source. Point COCOS_CLI at its folder
// (default: .tools/cocos-cli next to this repo's root files).

import { spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

function fail(message) {
  console.error('build: ' + message);
  process.exit(1);
}

const args = process.argv.slice(2);
const opt = (name) => {
  const i = args.indexOf('--' + name);
  return i >= 0 ? args.splice(i, 2)[1] : undefined;
};
const outArg = opt('out'), workArg = opt('work'), assetsArg = opt('assets');
const gameFile = args[0] && resolve(args[0]);
if (!gameFile || !existsSync(gameFile)) fail('usage: node tools/build.mjs <game.ts> [--out <dir>] [--work <dir>] [--assets <dir>]');

// games/<name>/main.ts is named after its folder; examples/<name>.ts after the file.
const isMain = basename(gameFile) === 'main.ts';
const name = isMain ? basename(dirname(resolve(gameFile))) : basename(gameFile).replace(/\.ts$/, '');
const out = resolve(outArg ?? join(root, 'dist', name));
const work = resolve(workArg ?? join(root, '.work', name));
const cliDir = resolve(process.env.COCOS_CLI ?? join(root, '.tools', 'cocos-cli'));
const cli = join(cliDir, 'dist', 'entry', 'cli.js');
if (!existsSync(cli)) fail(`Cocos CLI not found at ${cli}. Run "node tools/setup-cocos.mjs" first, or set COCOS_CLI to a cocos-cli folder.`);

// On Linux the Cocos shader compiler needs a display; use a virtual one when none exists.
const needXvfb = process.platform === 'linux' && !process.env.DISPLAY;
function cocos(cliArgs, label) {
  const cmd = needXvfb ? 'xvfb-run' : process.execPath;
  const full = [...(needXvfb ? ['-a', process.execPath] : []), cli, '--no-interactive', ...cliArgs];
  const started = Date.now();
  const r = spawnSync(cmd, full, { cwd: cliDir, encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 });
  const log = (r.stdout ?? '') + (r.stderr ?? '');
  mkdirSync(work, { recursive: true });
  writeFileSync(join(work, label + '.log'), log);
  if (r.error) fail(`${label}: ${r.error.message}`);
  if (r.status !== 0) fail(`${label} failed (exit ${r.status}). Log: ${join(work, label + '.log')}`);
  return Date.now() - started;
}

// 1. Project skeleton, made once per work directory and reused for faster rebuilds.
const project = join(work, 'project');
if (!existsSync(join(project, 'package.json'))) {
  mkdirSync(work, { recursive: true });
  cocos(['create', '--project', project, '--type', '2d'], 'create');
}

// 2. Fixed scene, middle engine, the game and its asset files.
const assets = join(project, 'assets');
const scene = join(cliDir, 'packages', 'engine', 'editor', 'assets', 'default_file_content', 'scene', 'scene-2d.scene');
if (!existsSync(join(assets, 'main.scene'))) cpSync(scene, join(assets, 'main.scene'));
for (const dir of ['engine', 'game']) {
  // Keep the .meta files Cocos wrote, so asset ids stay the same between builds.
  mkdirSync(join(assets, dir), { recursive: true });
}
cpSync(join(root, 'engine', 'api'), join(assets, 'engine', 'api'), { recursive: true });
cpSync(join(root, 'engine', 'cocos'), join(assets, 'engine', 'cocos'), { recursive: true });

// The game imports the engine by a path relative to where it lives in this repo.
// Inside the project it always sits at assets/game/main.ts, next to assets/engine.
const source = readFileSync(gameFile, 'utf8').replace(/from\s+(['"])(?:\.\.?\/)+engine\/api\//g, 'from $1../engine/api/');
const foreign = [...source.matchAll(/(?:from|import)\s+['"]([^'"]+)['"]/g)].map((m) => m[1]).filter((p) => !p.startsWith('../engine/api/'));
if (foreign.length) fail(`a game may import only from engine/api, but imports: ${foreign.join(', ')}`);
writeFileSync(join(assets, 'game', 'main.ts'), source);

// Asset files (images, sounds) go where the engine loads them from.
const gameAssets = assetsArg ? resolve(assetsArg) : join(dirname(gameFile), isMain ? 'assets' : name + '.assets');
if (existsSync(gameAssets)) cpSync(gameAssets, join(assets, 'resources'), { recursive: true });

// 3. Build and collect.
// Build options. No engine splash screen: the site shows its own loading screen around the game.
const config = join(work, 'build-config.json');
writeFileSync(config, JSON.stringify({ useSplashScreen: false }, null, 2) + '\n');
const ms = cocos(['build', '--project', project, '--platform', 'web-mobile', '--build-config', config], 'build');
const built = join(project, 'build', 'web-mobile');
if (!existsSync(join(built, 'index.html'))) fail('build finished but produced no index.html');
rmSync(out, { recursive: true, force: true });
cpSync(built, out, { recursive: true });
console.log(`build: ${name} → ${out} (${(ms / 1000).toFixed(1)} s)`);
