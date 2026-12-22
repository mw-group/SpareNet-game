// Puts a game that was built on this computer online: uploads it to the bucket game-builds
// and makes it the published version. Changes Cloudflare.
//
//   node upload.mjs <game> [--version <name>] [--dir <folder>]
//
// The folder defaults to ../dist/<game>. The version defaults to the current time.
// Extra options after -- go to wrangler, for example: -- --local --persist-to <dir>

import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { contentType } from './shared/mime.ts';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const cut = args.indexOf('--');
const target = cut >= 0 ? args.splice(cut).slice(1) : ['--remote'];
const opt = (name) => { const i = args.indexOf('--' + name); return i >= 0 ? args.splice(i, 2)[1] : undefined; };
const version = opt('version') ?? new Date().toISOString().slice(0, 19).replace(/[-:]/g, '').toLowerCase();
const dir = opt('dir');
const game = args[0];
const valid = (id) => /^[a-z0-9][a-z0-9-]{0,63}$/.test(id ?? '');

function fail(message) { console.error('upload: ' + message); process.exit(1); }
if (!valid(game) || !valid(version)) fail('usage: node upload.mjs <game> [--version <name>] [--dir <folder>]; names use a-z, 0-9 and "-"');
const source = resolve(dir ?? join(here, '..', 'dist', game));
if (!existsSync(join(source, 'index.html'))) fail(`${source} has no index.html. Build the game first.`);

function put(key, file, type) {
  const r = spawnSync(join(here, 'node_modules', '.bin', 'wrangler'), ['r2', 'object', 'put', `game-builds/${key}`, '--file', file, '--content-type', type, ...target], { cwd: join(here, 'play'), encoding: 'utf8' });
  if (r.status !== 0) fail(`${key} was not stored. The published version is unchanged.\n${r.stdout}${r.stderr}`);
}

const files = readdirSync(source, { recursive: true, withFileTypes: true }).filter((e) => e.isFile()).map((e) => join(e.parentPath, e.name));
files.forEach((file, i) => {
  const path = file.slice(source.length + 1).replaceAll('\\', '/');
  console.log(`upload: ${i + 1}/${files.length} ${path}`);
  put(`${game}/${version}/${path}`, file, contentType(path));
});

// Last step, so visitors never see a half-uploaded version.
const temp = mkdtempSync(join(tmpdir(), 'game-upload-'));
writeFileSync(join(temp, 'current'), version);
put(`${game}/current`, join(temp, 'current'), 'text/plain');
rmSync(temp, { recursive: true });
console.log(`upload: ${game} ${version} is published`);
