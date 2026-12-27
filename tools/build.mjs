#!/usr/bin/env node
// Build one game into a web bundle.
//
//   node tools/build.mjs <game.ts> [--out <dir>] [--work <dir>] [--assets <dir>]
//
// What it does: makes (or reuses) a Cocos project in the work directory, puts the fixed
// empty scene, the middle engine and the game file into it, runs the Cocos CLI build and
// copies the result to the out directory.
//
// Two rules keep a broken build away from players:
// - Engine and game are type checked first; any fault stops the build. (The Cocos build itself does not check
//   types, so a name that exists nowhere would only fail when the game starts.)
// - The new build is put together beside the old one and takes its place only when it is complete.
//   Until then, and when anything fails, the old build stays exactly as it was.
// Each build carries a build.json that says which engine it was made from; tools/stale.mjs reads it.
//
// Needs the Cocos CLI built from source. Point COCOS_CLI at its folder
// (default: .tools/cocos-cli next to this repo's root files).

import { spawn, spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { engineState, typeCheck } from './engine-state.mjs';
import { buildContent, contentFiles } from './content.mjs';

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
const flag = (name) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && !!args.splice(i, 1);
};
const outArg = opt('out'), workArg = opt('work'), assetsArg = opt('assets'), engineDirArg = opt('engine-dir'), engineUrlArg = opt('engine-url'), seedArg = opt('seed'), mixesArg = opt('mixes');
// The middle engine apart from the games (tools/split.mjs): --engine-pack writes the engine as a file of its own,
// --split builds a game without the engine, whose page fetches that file. Without either a game holds its engine, as always.
// --short-names (with --engine-pack) also writes the engine file with its inner names replaced by short ones
// (tools/names.mjs, tools/rename.mjs): <hash>.m.js, and the table <hash>.m.json that must never be handed out.
// --engine-gate (with --split): the page asks the platform's gate for the engine file instead of fetching it by a plain address.
// --boxes: the small files of the game go into a few large ones, in the order of the game's boxes.json (tools/boxes.mjs).
const packOnly = flag('engine-pack'), split = flag('split'), shortNames = flag('short-names'), engineGate = flag('engine-gate'), heldArg = flag('held'), boxes = flag('boxes');
if (packOnly && !args[0]) args[0] = join(root, 'tools', 'enginepack.ts');
const gameFile = args[0] && resolve(args[0]);
if (!gameFile || !existsSync(gameFile)) fail('usage: node tools/build.mjs <game.ts> [--out <dir>] [--work <dir>] [--assets <dir>] [--split [--engine-dir <dir>] [--engine-url <address>]]\n       node tools/build.mjs --engine-pack [--engine-dir <dir>]');

// games/<name>/main.ts is named after its folder; examples/<name>.ts after the file.
const isMain = basename(gameFile) === 'main.ts';
const name = isMain ? basename(dirname(resolve(gameFile))) : basename(gameFile).replace(/\.ts$/, '');
const work = resolve(workArg ?? join(root, '.work', name));
// The build that only serves to get the engine out of it is not a game to keep.
const out = resolve(outArg ?? (packOnly ? join(work, 'built') : join(root, 'dist', name)));
const engineDir = resolve(engineDirArg ?? (packOnly ? join(root, 'dist', '.engine') : join(dirname(out), '.engine')));
const cliDir = resolve(process.env.COCOS_CLI ?? join(root, '.tools', 'cocos-cli'));
const cli = join(cliDir, 'dist', 'entry', 'cli.js');
if (!existsSync(cli)) fail(`Cocos CLI not found at ${cli}. Run "node tools/setup-cocos.mjs" first, or set COCOS_CLI to a cocos-cli folder.`);

// On Linux the Cocos shader compiler needs a display; use a virtual one when none exists.
const needXvfb = process.platform === 'linux' && !process.env.DISPLAY;
/**
 * For a program that runs this tool and shows a person how far it is (MW_PROGRESS=1): lines "progress <0-100> <stage>".
 * The stages: check, bundles, scripts, assets, settings, files, pictures, done.
 */
let told = '';
const tellProgress = process.env.MW_PROGRESS !== '1' ? () => {} : (percent, stage) => {
  const line = `progress ${Math.round(percent)} ${stage}`;
  if (line !== told) console.log(told = line);
};

/** Runs the Cocos tool to its end. `onLine` gets every line it prints, while it runs. */
async function cocos(cliArgs, label, onLine) {
  const cmd = needXvfb ? 'xvfb-run' : process.execPath;
  const full = [...(needXvfb ? ['-a', process.execPath] : []), cli, '--no-interactive', ...cliArgs];
  const started = Date.now();
  let log = '', open = '';
  const child = spawn(cmd, full, { cwd: cliDir });
  const take = (text) => {
    log += text;
    if (!onLine) return;
    const lines = (open + text).split(/\r?\n|\r/);
    open = lines.pop();
    for (const line of lines) onLine(line);
  };
  child.stdout.setEncoding('utf8').on('data', take);
  child.stderr.setEncoding('utf8').on('data', take);
  const status = await new Promise((done) => { child.on('error', done); child.on('close', done); });
  mkdirSync(work, { recursive: true });
  writeFileSync(join(work, label + '.log'), log);
  if (status instanceof Error) fail(`${label}: ${status.message}`);
  // The Cocos tools hold parts built for one Node version; another Node cannot load them.
  if (status !== 0 && /compiled against a different Node\.js version|NODE_MODULE_VERSION/.test(log)) {
    fail(`${label}: the Cocos tools were installed with another Node version than this one (${process.version}). Run the build with the Node that ran tools/setup-cocos.mjs (for example "nvm use 24"), or run the setup again with this Node.`);
  }
  if (status !== 0) fail(`${label} failed (exit ${status}). Log: ${join(work, label + '.log')}`);
  return Date.now() - started;
}

// 1. Project skeleton, made once per work directory and reused for faster rebuilds.
const project = join(work, 'project');
if (!existsSync(join(project, 'package.json'))) {
  mkdirSync(work, { recursive: true });
  await cocos(['create', '--project', project, '--type', '2d'], 'create');
}

// The files of the game. Collected first, because what the game imports decides what is built in.
const gameDir = dirname(gameFile);
const sources = new Map(); // path relative to the game folder → absolute path
if (isMain) {
  const walk = (dir, rel) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      // content/ holds what the platform keeps for the game (tools/content.mjs): it must not be built into the game.
      if (entry.name.startsWith('.') || (rel === '' && (entry.name === 'assets' || entry.name === 'content'))) continue;
      const path = rel ? rel + '/' + entry.name : entry.name;
      if (entry.isDirectory()) walk(join(dir, entry.name), path);
      else if (entry.name.endsWith('.ts') && !entry.name.endsWith('.d.ts') && !entry.name.endsWith('.test.ts')) sources.set(path, join(dir, entry.name));
    }
  };
  walk(gameDir, '');
} else sources.set('main.ts', gameFile);
// Ten threads build on one computer: wait for a turn (at most two heavy jobs on the machine at once), where the
// turnstile of the game threads is there. The place is given back when this process ends.
try {
  const { turn } = await import('../games/subgame/art-tool/heavy.mjs');
  await turn('build ' + name);
} catch (e) { if (e?.code !== 'ERR_MODULE_NOT_FOUND') throw e; }
tellProgress(2, 'check');
// Type check before anything is built. MW_SKIP_CHECK=1 leaves it out; such a build is marked as unchecked.
const checked = process.env.MW_SKIP_CHECK !== '1';
if (checked) {
  const faults = typeCheck({ cliDir, work, files: [...sources.values(), ...(isMain ? contentFiles(gameDir).values() : [])] });
  if (faults.length) {
    console.error(`build: ${name} was NOT built, the type check found ${faults.length} fault${faults.length === 1 ? '' : 's'}:`);
    for (const line of faults.slice(0, 30)) console.error('  ' + line);
    if (faults.length > 30) console.error(`  ... and ${faults.length - 30} more`);
    fail('fix these first. The old build, if there is one, was left as it is.');
  }
}
// What the game keeps on the platform is put together now, so that a fault in it stops the build like any other.
let contentSets = [];
if (isMain) {
  try {
    const made = await buildContent(gameDir, name);
    if (made) contentSets = Object.keys(made.sets);
    if (made) console.log(`build: content kept on the platform: ${Object.entries(made.sets).map(([n, c]) => `${n} (${c})`).join(', ')}`);
  } catch (e) { fail(e.message + '. The old build, if there is one, was left as it is.'); }
}
// The engine as it is now, before the minute the build takes: this is what goes into the game.
const engine = engineState();

// Models made in Blender are stored as plain bytes: the middle engine reads .glb files itself (engine/cocos/glb.ts),
// and the base engine's own importer would turn them into its own kind of asset and pull in more engine parts.
function copyAssets(from, to) {
  mkdirSync(to, { recursive: true });
  const kept = new Set();
  for (const entry of readdirSync(from, { withFileTypes: true })) {
    if (entry.name.startsWith('.')) continue;
    const source = join(from, entry.name);
    if (entry.isDirectory()) { copyAssets(source, join(to, entry.name)); kept.add(entry.name); continue; }
    const name = /\.glb$/i.test(entry.name) ? entry.name.replace(/\.glb$/i, '-glb.bin') : entry.name;
    if (/\.(blend|blend1|gltf|py)$/i.test(entry.name)) continue;
    cpSync(source, join(to, name));
    kept.add(name);
  }
  // What the game no longer has must not stay from an earlier build: an old x.wav would even win over a new x.mp3.
  // The base engine writes a .meta beside every file; it stays only as long as its file does.
  for (const entry of readdirSync(to, { withFileTypes: true })) {
    if (!kept.has(entry.name.replace(/\.meta$/i, ''))) rmSync(join(to, entry.name), { recursive: true, force: true });
  }
}

// The 3D stage needs the 3D part of the base engine, so it is only built in for games that ask for it.
const usesPhysics3d = [...sources.values()].some((file) => /engine\/api\/physics3d['"]/.test(readFileSync(file, 'utf8')));
const uses3d = usesPhysics3d || [...sources.values()].some((file) => /engine\/api\/stage3d['"]/.test(readFileSync(file, 'utf8')));
// A game may keep its sounds at a lower rate (GameDef.soundRate). The page has to know before the base engine
// makes its sound output, long before the game's own code runs, so the number is read from the source.
const soundRate = Number([...sources.values()].map((file) => /\bsoundRate:\s*(\d+)\b/.exec(readFileSync(file, 'utf8'))?.[1]).find(Boolean) ?? 0);
if (soundRate && (soundRate < 22050 || soundRate > 48000)) fail(`soundRate must lie between 22050 and 48000, not ${soundRate}`);
// The same for real physics (Box2D). The general layer stands on it, so a game that imports the kit gets it too.
const usesPhysics = [...sources.values()].some((file) => /engine\/api\/(physics|kit)['"]/.test(readFileSync(file, 'utf8')));

// Only the parts of the base engine the middle engine uses go into a game. With everything on
// (3D, physics, spine, video, ...) a game is about 29 MB; with this list about 12 MB.
// The first build after this list changes recompiles the engine and takes about a minute longer.
// With the 3D stage a game is about 1 MB bigger.
const MODULES = ['base', 'gfx-webgl', '2d', ...(uses3d ? ['3d'] : []), 'ui', 'graphics', 'audio', ...(usesPhysics ? ['physics-2d-box2d'] : []), ...(usesPhysics3d ? ['physics-cannon'] : [])];
const settingsFile = join(project, 'settings', 'cocos.config.json');
// A new project has no settings file yet. Without the version the tool takes ours for an old one and resets it.
const settings = existsSync(settingsFile) ? JSON.parse(readFileSync(settingsFile, 'utf8')) : { version: '1.0.0' };
settings.engine ??= {};
settings.engine.configs ??= {};
const engineConfig = settings.engine.configs[settings.engine.globalConfigKey ??= 'defaultConfig'] ??= {};
if (JSON.stringify(engineConfig.includeModules) !== JSON.stringify(MODULES)) {
  engineConfig.includeModules = MODULES;
  mkdirSync(dirname(settingsFile), { recursive: true });
  writeFileSync(settingsFile, JSON.stringify(settings, null, 4) + '\n');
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
// Modules that need more of the base engine than the list above: left out of games that do not use them,
// because Cocos compiles every script of a project, imported or not.
const extras = { stage3d: uses3d, physics: usesPhysics, kit: usesPhysics, physics3d: usesPhysics3d };
for (const [file, used] of Object.entries(extras)) if (!used) for (const f of [file + '.ts', file + '.ts.meta']) rmSync(join(assets, 'engine', 'cocos', f), { force: true });
// A built script carries the id of its source file, and the names the compressor gives inside a module follow the
// letters it finds there. For the engine apart from the games every build must give the same engine modules letter
// for letter, so their ids are fixed here after their paths instead of being drawn anew in each build folder.
if (packOnly || split) {
  const { fixIds } = await import('./split.mjs');
  fixIds(join(assets, 'engine'));
}
const imports = Object.entries(extras).filter(([, used]) => used).map(([file]) => `import './${file}';\n`).join('');
writeFileSync(join(assets, 'engine', 'cocos', 'extras.ts'), imports || 'export {};\n');

// The game's own code. A game in a folder may split itself into several files: main.ts may import
// other .ts files of its folder ("./levels", "./enemies/boss"). Nothing else can be imported:
// only the engine's api, never the base engine or a package.
const target = join(assets, 'game');
for (const [rel, file] of sources) {
  const depth = rel.split('/').length;
  // Inside the project the game sits at assets/game, next to assets/engine, however deep it is in this repo.
  const source = readFileSync(file, 'utf8').replace(/(from\s+|import\s+)(['"])(?:\.\.?\/)+engine\/api\//g, `$1$2${'../'.repeat(depth)}engine/api/`);
  if (/\bimport\s*\(|\brequire\s*\(/.test(source)) fail(`${rel}: import(...) and require(...) are not allowed in a game`);
  for (const m of source.matchAll(/(?:from|import)\s+['"]([^'"]+)['"]/g)) {
    const spec = m[1];
    if (/^(\.\.\/)+engine\/api\//.test(spec)) continue;
    const local = spec.startsWith('.') ? join(dirname(rel), spec).replace(/\\/g, '/') : null;
    const known = local && !local.startsWith('..') && (sources.has(local + '.ts') || sources.has(local + '/index.ts'));
    if (!known) fail(`${rel}: a game may import only from engine/api and from its own folder, but imports "${spec}"`);
  }
  mkdirSync(dirname(join(target, rel)), { recursive: true });
  writeFileSync(join(target, rel), source);
}
// Files that are no longer part of the game must not stay in the project from an earlier build.
const stale = (dir, rel) => {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = rel ? rel + '/' + entry.name : entry.name;
    if (entry.isDirectory()) stale(join(dir, entry.name), path);
    else if (entry.name.endsWith('.ts') && !sources.has(path)) { rmSync(join(dir, entry.name)); rmSync(join(dir, entry.name + '.meta'), { force: true }); }
  }
};
stale(target, '');

// The engine learns the game's name here, so saves and control layouts of different games never mix.
writeFileSync(join(assets, 'engine', 'cocos', 'gameid.ts'), `export const GAME_ID = ${JSON.stringify(name)};\nexport const CONTENT_SETS: string[] = ${JSON.stringify(contentSets)};\n`);

// Asset files (images, sounds) go where the engine loads them from.
const gameAssets = assetsArg ? resolve(assetsArg) : join(dirname(gameFile), isMain ? 'assets' : name + '.assets');
if (existsSync(gameAssets)) copyAssets(gameAssets, join(assets, 'resources'));
else rmSync(join(assets, 'resources'), { recursive: true, force: true });
// Shaders of our own, only for the games that name them (assets.effects).
for (const file of readdirSync(join(root, 'engine', 'effects'))) {
  const wanted = new RegExp(`\\beffects:\\s*\\[[^\\]]*['"]${file.replace('.effect', '')}['"]`);
  if (![...sources.values()].some((s) => wanted.test(readFileSync(s, 'utf8')))) continue;
  mkdirSync(join(assets, 'resources', 'effects'), { recursive: true });
  cpSync(join(root, 'engine', 'effects', file), join(assets, 'resources', 'effects', file));
}

// Cut fonts must hold every character the game shows; texts may have changed since they were cut.
{
  const { staleReason } = await import('./fonts.mjs');
  const why = staleReason(dirname(gameFile));
  if (why) console.warn(`build: WARNING, the game's fonts are out of date (${why}). Such characters show in the device's own font. Run: node tools/fonts.mjs ${dirname(gameFile)}`);
}

// 3. Build and collect.
// Build options. No engine splash screen: the site shows its own loading screen around the game.
// No source maps: by default they are written into the scripts themselves, which made every game about
// 12 MB bigger to download and handed out the engine's source with it.
const config = join(work, 'build-config.json');
writeFileSync(config, JSON.stringify({ useSplashScreen: false, sourceMaps: false }, null, 2) + '\n');
// The Cocos tool prints how far it is ("38% - Build Assets start"); that becomes this tool's own progress, between
// the type check before it and the picture work after it. Its tasks stand at fixed places of its own count.
const stageAt = (percent) => (percent < 28 ? 'bundles' : percent < 38 ? 'scripts' : percent < 48 ? 'assets' : percent < 70 ? 'settings' : 'files');
const ms = await cocos(['build', '--project', project, '--platform', 'web-mobile', '--build-config', config], 'build', (line) => {
  const m = /\]\s*(\d+)% - /.exec(line);
  if (m) tellProgress(8 + Number(m[1]) * 0.84, stageAt(Number(m[1])));
});
const built = join(project, 'build', 'web-mobile');
if (!existsSync(join(built, 'index.html'))) fail('build finished but produced no index.html');
// The game's frame is not tied to the window: the engine sizes it itself, to the part of the screen that a phone's
// notch, round corners and home bar leave free (keepInSafeArea in engine/cocos/runtime.ts).
const builtSettingsFile = join(built, 'src', 'settings.json');
const builtSettings = JSON.parse(readFileSync(builtSettingsFile, 'utf8'));
if (!builtSettings.screen) fail('build finished but its settings have no screen part');
builtSettings.screen.exactFitScreen = false;
writeFileSync(builtSettingsFile, JSON.stringify(builtSettings));
// Put together beside the old build; `out` itself is touched only at the very end.
const next = out + '.next', old = out + '.old';
rmSync(next, { recursive: true, force: true });
cpSync(built, next, { recursive: true });
// The loading screen every game shows until its first scene is drawn: one look for the whole platform (engine/loading).
{
  const page = join(next, 'index.html'), html = readFileSync(page, 'utf8');
  if (!html.includes('<body>')) fail('build finished but its index.html has no <body> to put the loading screen into');
  // Every sound output the page makes from here on is made at the game's rate, unless its maker names one.
  const rate = soundRate ? `<script>(function(r){var A=window.AudioContext||window.webkitAudioContext;if(!A)return;function W(o){o=Object.assign({},o);if(!o.sampleRate)o.sampleRate=r;try{return new A(o)}catch(e){return new A()}}W.prototype=A.prototype;window.AudioContext=W;if(window.webkitAudioContext)window.webkitAudioContext=W})(${soundRate})</script>\n` : '';
  writeFileSync(page, html.replace('<body>', '<body>\n' + rate + readFileSync(join(root, 'engine', 'loading', 'loading.html'), 'utf8')));
  cpSync(join(root, 'engine', 'loading', 'mark.webp'), join(next, 'loading.webp'));
}
// Pictures leave the build as large PNG files; in dist they become much smaller WebP files that look the same.
// MW_KEEP_PNG=1 switches that off. If the picture library is missing, the build still stands, with its PNG files.
tellProgress(94, 'pictures');
if (process.env.MW_KEEP_PNG !== '1') {
  try {
    const { shrink } = await import('./shrink.mjs');
    const t = await shrink(next, { cli: cliDir });
    const mb = (n) => (n / 1048576).toFixed(1) + ' MB';
    if (t.changed) console.log(`build: pictures ${mb(t.before)} → ${mb(t.after)}`);
  } catch (e) {
    console.warn(`build: WARNING, the pictures were not made smaller (${e.message.split('\n')[0]})`);
  }
}
// The game's cover picture, if it has one, sits next to the built game; the site's lists show it.
const cover = join(dirname(gameFile), 'cover.png');
if (isMain && existsSync(cover)) {
  // Lists show covers small, so a copy of at most 800 pixels is enough and loads much faster than the original.
  // macOS has sips, Linux images usually have Python with Pillow; with neither, the original is used as it is.
  const target = join(next, 'cover.png');
  const tries = [
    ['sips', ['-Z', '800', cover, '--out', target]],
    ['python3', ['-c', 'import sys\nfrom PIL import Image\nim = Image.open(sys.argv[1])\nim.thumbnail((800, 800))\nim.save(sys.argv[2], optimize=True)', cover, target]],
  ];
  if (!tries.some(([cmd, args]) => spawnSync(cmd, args, { stdio: 'ignore' }).status === 0 && existsSync(target))) cpSync(cover, target);
}
// The manual players read on the game's page. A listed game should have one.
if (isMain && (await import('./manual.mjs')).copyManual(dirname(gameFile), next) === 'missing') console.warn(`build: WARNING, ${name} has no manual.json (see tools/manual.mjs)`);
// The engine apart from the game. A fault here leaves the old build as it is, like every fault before.
let enginePack;
if (packOnly || split) {
  const { writeEnginePack, splitGame } = await import('./split.mjs');
  try {
    if (packOnly) {
      const made = writeEnginePack(next, project, engine.hash, engineDir);
      console.log(`build: engine file ${made.file} (${made.modules} modules, ${(made.bytes / 1024).toFixed(0)} KB)`);
      if (shortNames) {
        const { internalNames } = await import('./names.mjs'), { shortNames: replace } = await import('./rename.mjs');
        const names = internalNames({ cliDir }), seed = Number(seedArg ?? Date.now() % 2147483647);
        const done = replace(readFileSync(made.file, 'utf8'), names.names, seed, { cliDir });
        writeFileSync(join(engineDir, engine.hash + '.m.js'), done.text);
        writeFileSync(join(engineDir, engine.hash + '.m.json'), JSON.stringify({ hash: engine.hash, seed, names: done.table }, null, 2) + '\n');
        console.log(`build: engine file with short names ${engine.hash}.m.js (${names.names.length} of ${names.declared} names replaced in ${done.places} places, seed ${seed})`);
        // --held (with --mixes): the engine in the mixed files runs only where the platform let it (engine/cocos/gate.ts).
        // --mixes N: N more files, each with other short names and the heavier layers on top (tools/mix.mjs), for the
        // platform to hand out in turn. Their tables (<hash>.m<n>.json) must never be handed out either.
        const count = Math.floor(Number(mixesArg ?? 0));
        if (count > 0) {
          const { mix } = await import('./mix.mjs'), plain = readFileSync(made.file, 'utf8'), files = [];
          for (let n = 0; n < count; n++) {
            const own = seed + 1 + n, short = replace(plain, names.names, own, { cliDir }), mixed = mix(short.text, own, { toolDir: join(root, '.tools', 'obfuscator'), held: heldArg, stamp: `${engine.hash}.${n}` });
            writeFileSync(join(engineDir, `${engine.hash}.m${n}.js`), mixed.text);
            writeFileSync(join(engineDir, `${engine.hash}.m${n}.json`), JSON.stringify({ hash: engine.hash, seed: own, names: short.table }, null, 2) + '\n');
            files.push(`${engine.hash}.m${n}.js`);
          }
          writeFileSync(join(engineDir, engine.hash + '.mixes.json'), JSON.stringify({ hash: engine.hash, files }, null, 2) + '\n');
          console.log(`build: ${count} mixed engine files ${engine.hash}.m0.js … (${(statSync(join(engineDir, files[0])).size / 1024).toFixed(0)} KB each)`);
        }
      }
    } else {
      enginePack = splitGame(next, project, engine.hash, engineDir, (engineUrlArg ?? '../.engine/{hash}.js').replace('{hash}', engine.hash), engineGate ? name : null);
      console.log(`build: the engine was taken out (${enginePack.taken} modules); the page ${engineGate ? 'asks the gate for it, and without a gate fetches' : 'fetches'} ${enginePack.url}`);
    }
  } catch (e) { rmSync(next, { recursive: true, force: true }); fail(e.message); }
}
// Thousands of small files put into a few boxes, for a game that asks for it.
let boxed;
if (boxes) {
  const { boxUp } = await import('./boxes.mjs');
  try { boxed = boxUp(next, dirname(gameFile)); console.log(`build: ${boxed.boxed} of ${boxed.before} small files → ${boxed.boxes} boxes`); } catch (e) { rmSync(next, { recursive: true, force: true }); fail(e.message); }
}
writeFileSync(join(next, 'build.json'), JSON.stringify({ game: name, built: new Date().toISOString(), engine, checked, ...(enginePack ? { enginePack } : {}), ...(boxed ? { boxes: boxed } : {}) }, null, 2) + '\n');
// The change itself: two renames, so there is no moment in which half a game is served.
rmSync(old, { recursive: true, force: true });
if (existsSync(out)) renameSync(out, old);
renameSync(next, out);
rmSync(old, { recursive: true, force: true });
if (engine.dirty) console.warn(`build: WARNING, the engine has changes that are not committed; this build is listed by "node tools/stale.mjs" until it is built again from a committed engine`);
tellProgress(100, 'done');
console.log(`build: ${name} → ${out} (${(ms / 1000).toFixed(1)} s)`);
