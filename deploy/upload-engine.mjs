// Puts engine files where only the play Worker can read them: the bucket game-builds, below ".engine/", an address no
// visitor can ask for. Changes Cloudflare. Games built without an engine get the file from the gate (server/gate.ts).
//
//   node upload-engine.mjs <folder with the engine files> <hash> [<hash> ...]
//
// Goes before the games that need it. For each hash both forms are sent, <hash>.js and <hash>.m.js. The table of the
// replaced names, <hash>.m.json, must never leave this computer and is not touched here.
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
const TYPE = 'text/javascript; charset=utf-8';

function fail(message) { console.error('upload-engine: ' + message); process.exit(1); }
if (!dir || !hashes.length || !hashes.every((h) => /^[a-f0-9]{8,40}$/.test(h))) fail('usage: node upload-engine.mjs <folder with the engine files> <hash> [<hash> ...]');
if (!WRANGLER) fail('wrangler was not found. Run "npm install" in deploy/ first.');
const files = hashes.flatMap((h) => [`${h}.js`, `${h}.m.js`]);
for (const name of files) if (!existsSync(join(dir, name))) fail(`${join(dir, name)} is missing. Make it with: node tools/build.mjs --engine-pack --short-names --engine-dir ${dir}`);

const key = target.includes('--remote') ? savedKey() : null;
for (const name of files) {
  const file = resolve(dir, name), to = `.engine/${name}`;
  if (key) {
    try { await store(key, to, readFileSync(file), TYPE); } catch (e) { fail(`not stored. ${e.message}`); }
  } else {
    const r = spawnSync(WRANGLER, ['r2', 'object', 'put', `game-builds/${to}`, '--file', file, '--content-type', TYPE, ...target], { cwd: join(here, 'play'), encoding: 'utf8' });
    if (r.status !== 0) fail(`${name}: not stored.\n${((r.stdout ?? '') + (r.stderr ?? '')).trim().slice(-2000)}`);
  }
}
console.log(`upload-engine: ${hashes.join(', ')} stored`);
