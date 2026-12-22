#!/usr/bin/env node
// Export a game as a Cocos project the creator can open and keep working on.
//
//   node tools/export.mjs <game.ts> [--out <file.zip>] [--work <dir>] [--assets <dir>]
//
// What it does: builds the game first (a project that does not build is not handed out), then packs
// the Cocos project behind that build: scene, game code, middle engine, asset files and settings.
// Caches and build output stay out; Cocos makes them again when the project is opened.
//
// Needs the `zip` program (part of macOS and of the build image).

import { spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

function fail(message) {
  console.error('export: ' + message);
  process.exit(1);
}

const args = process.argv.slice(2);
const at = args.indexOf('--out');
const outArg = at >= 0 ? args.splice(at, 2)[1] : undefined;
const workAt = args.indexOf('--work');
const workArg = workAt >= 0 ? args[workAt + 1] : undefined;
const gameFile = args[0] && !args[0].startsWith('--') ? resolve(args[0]) : null;
if (!gameFile || !existsSync(gameFile)) fail('usage: node tools/export.mjs <game.ts> [--out <file.zip>] [--work <dir>] [--assets <dir>]');

// Same naming as build.mjs: games/<name>/main.ts is named after its folder.
const name = basename(gameFile) === 'main.ts' ? basename(dirname(gameFile)) : basename(gameFile).replace(/\.ts$/, '');
const work = resolve(workArg ?? join(root, '.work', name));
const out = resolve(outArg ?? join(root, 'dist', name + '-cocos.zip'));

// 1. Build. The build output itself goes to a throwaway folder; only the project is wanted here.
const temp = mkdtempSync(join(tmpdir(), 'game-export-'));
const built = spawnSync(process.execPath, [join(root, 'tools', 'build.mjs'), ...args, '--out', join(temp, 'web')], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
if (built.status !== 0) { rmSync(temp, { recursive: true, force: true }); fail(`the game does not build, so it is not exported.\n${(built.stdout ?? '') + (built.stderr ?? '')}`.trimEnd()); }

// 2. Copy what belongs to the project.
const project = join(work, 'project');
const folder = join(temp, name + '-cocos');
mkdirSync(folder);
for (const part of ['assets', 'settings', 'package.json', 'tsconfig.json']) {
  if (existsSync(join(project, part))) cpSync(join(project, part), join(folder, part), { recursive: true });
}
// The project was created under a working name; give it the game's.
const pkg = JSON.parse(readFileSync(join(folder, 'package.json'), 'utf8'));
pkg.name = name;
writeFileSync(join(folder, 'package.json'), JSON.stringify(pkg, null, 4) + '\n');
writeFileSync(join(folder, '.gitignore'), ['library/', 'temp/', 'local/', 'build/', 'profiles/', 'native/', 'node_modules/', ''].join('\n'));
writeFileSync(join(folder, 'README.md'), `# ${name}

A Cocos 4 project (2D), exported from SpareNets Game.

## What is inside

| Path | What it is |
|---|---|
| \`assets/main.scene\` | The one scene. It is empty on purpose: the game builds everything in code. |
| \`assets/game/\` | The game. \`main.ts\` is where it starts. This is the part to edit. |
| \`assets/engine/api/\` | The small API the game is written against (scenes, actors, input, sound, save, UI). |
| \`assets/engine/cocos/\` | How that API is carried out on Cocos. Change it only when you need something the API does not offer. |
| \`assets/resources/\` | Pictures, sounds and data files the game loads by name. |
| \`settings/\` | Project settings. Only the engine modules the game needs are switched on; switch on more there when you add features such as 3D or physics. |

## Opening and building

Open the folder with Cocos Creator 4, or build it from the command line with the Cocos CLI:

    cocos build --project <this folder> --platform web-mobile

The first time, Cocos imports the assets and makes its \`library\` and \`temp\` folders; that takes a minute or two.

## Outside the platform

Leaderboards, ads and purchases are services of the SpareNets Game site. In a project you run yourself those calls
do nothing and return at once, so the game plays normally. Connect your own services in \`assets/engine/cocos/\`.
`);

// 3. Pack.
mkdirSync(dirname(out), { recursive: true });
rmSync(out, { force: true });
const zip = spawnSync('zip', ['-r', '-q', '-X', out, basename(folder)], { cwd: temp, encoding: 'utf8' });
rmSync(temp, { recursive: true, force: true });
if (zip.error) fail(`the zip program could not be started: ${zip.error.message}`);
if (zip.status !== 0) fail(`zip failed:\n${zip.stdout}${zip.stderr}`);
console.log(`export: ${name} → ${out} (${(statSync(out).size / 1024).toFixed(0)} KB)`);
