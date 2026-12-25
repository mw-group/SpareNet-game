// Puts a game that was built on this computer online: uploads it to the bucket game-builds
// and makes it the published version. Changes Cloudflare.
//
//   node upload.mjs <game> [--version <name>] [--dir <folder>] [--content <file>]
//
// The folder defaults to ../dist/<game>. The version defaults to a fingerprint of the files, so a
// build that is online already is not sent again. Files that shrink well are stored compressed.
// Content the game keeps on the platform (../.data/content/<game>.json) goes into the database, never into the bucket.
// With a key from set-key.mjs the files take the fast way (shared/s3.mjs), otherwise wrangler's slow one.
// Extra options after -- go to wrangler, for example: -- --local --persist-to <dir>

import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { packFile } from '../tools/content.mjs';
import { contentSql } from './shared/content.mjs';
import { contentType, worthPacking } from './shared/mime.ts';
import { savedKey, store } from './shared/s3.mjs';
import { WRANGLER } from './shared/wrangler.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const cut = args.indexOf('--');
const target = cut >= 0 ? args.splice(cut).slice(1) : ['--remote'];
const opt = (name) => { const i = args.indexOf('--' + name); return i >= 0 ? args.splice(i, 2)[1] : undefined; };
const wanted = opt('version'), dir = opt('dir'), contentFile = opt('content');
const game = args[0];
const valid = (id) => /^[a-z0-9][a-z0-9-]{0,63}$/.test(id ?? '');

function fail(message) { console.error('upload: ' + message); process.exit(1); }
if (!WRANGLER) fail('wrangler was not found. Run "npm install" in deploy/ first.');
if (!valid(game) || (wanted !== undefined && !valid(wanted))) fail('usage: node upload.mjs <game> [--version <name>] [--dir <folder>]; names use a-z, 0-9 and "-"');
const source = resolve(dir ?? join(here, '..', 'dist', game));
if (!existsSync(join(source, 'index.html'))) fail(`${source} has no index.html. Build the game first.`);

// A build knows the names of its sets; without the content behind them the game could not begin.
const packPath = contentFile ?? (dir ? undefined : packFile(game));
const pack = packPath && existsSync(packPath) ? readFileSync(packPath, 'utf8') : undefined;

// The local stand-in of R2 is one database file, which takes only one writer at a time.
const PARALLEL = target.includes('--remote') ? '20' : '1';
const ATTEMPTS = 3;
// Cloudflare allows one account user 1,200 API calls in five minutes, every stored file is one call, and going over
// closes the API for five minutes, also for the other projects of that user. So files go out in portions, slowly enough to stay below.
// The S3 interface has no such limit.
const PORTION = 100;
const PER_SECOND = target.includes('--remote') ? 3.5 : Infinity;
const CLOSED_FOR = 330;
const sleep = (seconds) => new Promise((done) => setTimeout(done, seconds * 1000));
/** How files are packed is part of the fingerprint: raise this when it changes. */
const PACKING = '1';
const key = target.includes('--remote') ? savedKey() : null;
const AT_ONCE = 24;

const wrangler = (list) => {
  const r = spawnSync(WRANGLER, [...list, ...target], { cwd: join(here, 'play'), encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.error) fail(r.error.message);
  return { ok: r.status === 0, text: r.stdout ?? '', out: (r.stdout ?? '') + (r.stderr ?? '') };
};
async function put(what, list) {
  let result;
  for (let i = 0; i < ATTEMPTS; i++) {
    result = wrangler(list);
    if (result.ok) return;
    if (/\b429\b|too many requests/i.test(result.out)) { console.log(`upload: too many requests, waiting ${CLOSED_FOR} s`); await sleep(CLOSED_FOR); }
  }
  fail(`${what}: not stored. The published version is unchanged.\n${result.out.trim().slice(-3000)}`);
}

// build.json holds the time of the build, which must not make an unchanged game look new.
const files = readdirSync(source, { recursive: true, withFileTypes: true }).filter((e) => e.isFile())
  .map((e) => join(e.parentPath, e.name).slice(source.length + 1).replaceAll('\\', '/')).filter((path) => path !== 'build.json').sort();
const sum = createHash('sha256').update(PACKING);
for (const path of files) sum.update(`\n${path}\n`).update(createHash('sha256').update(readFileSync(join(source, path))).digest());
// The content belongs to the build: changed levels are a new version, even when no file of the game changed.
if (pack) sum.update('\ncontent\n').update(pack);
const version = wanted ?? 'b' + sum.digest('hex').slice(0, 16);

const now = wrangler(['r2', 'object', 'get', `game-builds/${game}/current`, '--pipe']);
if (now.ok && now.text.trim() === version) { console.log(`upload: ${game} ${version} is online already`); process.exit(0); }

const temp = mkdtempSync(join(tmpdir(), 'game-upload-'));
process.on('exit', () => rmSync(temp, { recursive: true, force: true }));
// One wrangler call sends many files, but only with the same content type and encoding.
const groups = new Map();
for (const path of files) {
  const type = contentType(path), packed = worthPacking(path);
  let file = join(source, path);
  if (packed) {
    file = join(temp, 'packed', path);
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, gzipSync(readFileSync(join(source, path)), { level: 9 }));
  }
  const kind = `${type}|${packed}`;
  if (!groups.has(kind)) groups.set(kind, { type, packed, list: [] });
  groups.get(kind).list.push({ key: `${game}/${version}/${path}`, file });
}
if (key) {
  const waiting = [...groups.values()].flatMap(({ type, packed, list }) => list.map((f) => ({ ...f, type, packed })));
  console.log(`upload: ${waiting.length} files through the S3 interface`);
  const worker = async () => { for (let f = waiting.pop(); f; f = waiting.pop()) await store(key, f.key, readFileSync(f.file), f.type, f.packed ? 'gzip' : undefined); };
  try { await Promise.all(Array.from({ length: AT_ONCE }, worker)); } catch (e) { fail(`not stored. The published version is unchanged.\n${e.message}`); }
} else for (const { type, packed, list } of groups.values()) {
  console.log(`upload: ${list.length} × ${type}${packed ? ', compressed' : ''}`);
  const names = join(temp, 'list.json');
  for (let i = 0; i < list.length; i += PORTION) {
    const portion = list.slice(i, i + PORTION), began = Date.now();
    writeFileSync(names, JSON.stringify(portion));
    await put(type, ['r2', 'bulk', 'put', 'game-builds', '--filename', names, '--content-type', type, '--concurrency', PARALLEL, ...(packed ? ['--content-encoding', 'gzip'] : [])]);
    await sleep(Math.max(0, portion.length / PER_SECOND - (Date.now() - began) / 1000));
  }
}

// Before the switch: the new version asks for its content at once.
if (pack) {
  const file = join(temp, 'content.sql');
  writeFileSync(file, contentSql(JSON.parse(pack), version));
  await put('content', ['d1', 'execute', 'game-db', '--yes', '--file', file]);
}

// Last step, so visitors never see a half-uploaded version.
writeFileSync(join(temp, 'current'), version);
await put('current', ['r2', 'object', 'put', `game-builds/${game}/current`, '--file', join(temp, 'current'), '--content-type', 'text/plain']);
console.log(`upload: ${game} ${version} is published`);
