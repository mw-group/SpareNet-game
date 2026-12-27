// Puts engine files where only the play Worker can read them: the bucket game-builds, below ".engine/", an address no
// visitor can ask for. Changes Cloudflare. Games built without an engine get the file from the gate (server/gate.ts).
//
//   node upload-engine.mjs <folder with the engine files> <hash> [<hash> ...]
//
// Goes before the games that need it. For each hash these are sent: <hash>.js, <hash>.m.js (short names), the mixed
// files <hash>.m0.js ... and their list <hash>.mixes.json, which goes last. The tables of the replaced names,
// <hash>.m.json and <hash>.m<n>.json, must never leave this computer and are not touched here.
// Extra options after -- go to wrangler, for example: -- --local --persist-to <dir>

import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { savedKey, store } from './shared/s3.mjs';
import { WRANGLER } from './shared/wrangler.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const cut = args.indexOf('--');
const target = cut >= 0 ? args.splice(cut).slice(1) : ['--remote'];
const [dir, ...hashes] = args;

function fail(message) { console.error('upload-engine: ' + message); process.exit(1); }
if (!dir || !hashes.length || !hashes.every((h) => /^[a-f0-9]{8,40}$/.test(h))) fail('usage: node upload-engine.mjs <folder with the engine files> <hash> [<hash> ...]');
if (!WRANGLER) fail('wrangler was not found. Run "npm install" in deploy/ first.');
const MAKE = `Make it with: node tools/build.mjs --engine-pack --short-names --mixes 12 --held --engine-dir ${dir}`;
const files = hashes.flatMap((h) => {
  const list = join(dir, `${h}.mixes.json`);
  if (!existsSync(list)) fail(`${list} is missing. ${MAKE}`);
  const mixes = JSON.parse(readFileSync(list, 'utf8')).files;
  if (!mixes?.length || !mixes.every((f) => /^[a-f0-9]+\.m\d+\.js$/.test(f) && f.startsWith(h + '.'))) fail(`${list} names no mixed files, or something else than them`);
  return [`${h}.js`, `${h}.m.js`, ...mixes, `${h}.mixes.json`];
});
for (const name of files) if (!existsSync(join(dir, name))) fail(`${join(dir, name)} is missing. ${MAKE}`);

const key = target.includes('--remote') ? savedKey() : null;
for (const name of files) {
  const file = resolve(dir, name), to = `.engine/${name}`, type = name.endsWith('.json') ? 'application/json' : 'text/javascript; charset=utf-8';
  if (key) {
    try { await store(key, to, readFileSync(file), type); } catch (e) { fail(`not stored. ${e.message}`); }
  } else {
    const r = spawnSync(WRANGLER, ['r2', 'object', 'put', `game-builds/${to}`, '--file', file, '--content-type', type, ...target], { cwd: join(here, 'play'), encoding: 'utf8' });
    if (r.status !== 0) fail(`${name}: not stored.\n${((r.stdout ?? '') + (r.stderr ?? '')).trim().slice(-2000)}`);
  }
}
console.log(`upload-engine: ${hashes.join(', ')} stored (${files.length} files)`);
