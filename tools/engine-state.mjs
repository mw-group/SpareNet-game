// What a build needs to know about the middle engine it was made from, and the check that keeps a
// half-written engine or game out of a build. Used by tools/build.mjs and tools/stale.mjs.

import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { versionOf } from './engine-version.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');

/** Every source file (.ts, or a shader of our own) under a folder, sorted, as paths from the repository root with forward slashes. */
function sourcesOf(dir) {
  const found = [];
  const walk = (d) => {
    for (const entry of readdirSync(d, { withFileTypes: true })) {
      if (entry.name.startsWith('.')) continue;
      if (entry.isDirectory()) walk(join(d, entry.name));
      else if (entry.name.endsWith('.ts') || entry.name.endsWith('.effect')) found.push(relative(root, join(d, entry.name)).replace(/\\/g, '/'));
    }
  };
  walk(dir);
  return found.sort();
}

/**
 * The engine as it lies on disk now: `hash` changes whenever any file of engine/api, engine/cocos or engine/effects changes,
 * `commit` is the last commit that touched the engine and `dirty` says whether it has changes that are not
 * committed (both null when git cannot say). `version` is the number this hash goes by on the platform (tools/engine-version.mjs),
 * null for an engine that no release has used.
 */
export function engineState() {
  const sum = createHash('sha1');
  for (const file of ['api', 'cocos', 'effects'].flatMap((part) => sourcesOf(join(root, 'engine', part)))) {
    sum.update(file + '\n');
    sum.update(readFileSync(join(root, file)));
  }
  const git = (args) => {
    const r = spawnSync('git', args, { cwd: root, encoding: 'utf8' });
    return r.status === 0 ? r.stdout : null;
  };
  const commit = git(['log', '-1', '--format=%h', '--', 'engine'])?.trim() || null;
  const changed = git(['status', '--porcelain', '--', 'engine']);
  const hash = sum.digest('hex').slice(0, 12);
  return { hash, commit, dirty: changed === null ? null : changed.trim() !== '', version: versionOf(hash) };
}

/**
 * Type check of the whole middle engine together with the files of one game. The base engine's build does not
 * check types, so without this a name that exists nowhere is only found when the game runs.
 * Returns the list of faults, empty when all is well.
 */
export function typeCheck({ cliDir, work, files }) {
  const tsc = join(root, 'node_modules', 'typescript', 'bin', 'tsc');
  if (!existsSync(tsc)) return [`the type checker is not installed (${tsc}). Run "npm install" in ${root}.`];
  const types = join(cliDir, 'packages', 'engine', 'bin', '.declarations', 'cc.d.ts');
  if (!existsSync(types)) return [`the base engine's type file is missing (${types}). Run "node tools/setup-cocos.mjs".`];
  const dir = join(work, 'check');
  mkdirSync(dir, { recursive: true });
  // Build-time switches of the base engine that the middle engine reads.
  writeFileSync(join(dir, 'env.d.ts'), 'declare module "cc/env" { export const DEV: boolean; export const EDITOR: boolean; export const PREVIEW: boolean; export const BUILD: boolean; export const TEST: boolean; export const NATIVE: boolean; export const JSB: boolean; export const HTML5: boolean; }\n');
  // boot.ts is left out: it imports the game from where the build puts it (assets/game/main), a place that does not exist here.
  const engine = sourcesOf(join(root, 'engine', 'cocos')).filter((f) => !f.endsWith('/boot.ts')).map((f) => join(root, f));
  writeFileSync(join(dir, 'tsconfig.json'), JSON.stringify({
    compilerOptions: {
      strict: true, noEmit: true, target: 'ES2020', module: 'ESNext', moduleResolution: 'Bundler', skipLibCheck: true,
      lib: ['ES2020', 'DOM'], experimentalDecorators: true, paths: { cc: [types], 'cc/env': [join(dir, 'env.d.ts')] },
    },
    files: [join(dir, 'env.d.ts'), ...engine, ...files],
  }, null, 2) + '\n');
  const r = spawnSync(process.execPath, [tsc, '-p', join(dir, 'tsconfig.json'), '--pretty', 'false'], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.error) return [`the type checker did not start: ${r.error.message}`];
  if (r.status === 0) return [];
  // Faults inside the base engine's own files are not ours to fix and do not reach a game.
  const lines = ((r.stdout ?? '') + (r.stderr ?? '')).split('\n').filter((line) => /error TS\d+/.test(line) && !line.includes('.declarations'));
  if (lines.length === 0 && r.status !== 0 && !/error TS\d+/.test(r.stdout ?? '')) return [`the type checker ended with code ${r.status}: ${(r.stderr || r.stdout || '').trim().split('\n')[0]}`];
  return lines.map((line) => line.replace(root + '/', ''));
}
