#!/usr/bin/env node
// Builds every game the site lists, one after another, and says at the end which built and which failed.
//
//   node tools/build-all.mjs            all games of server/seed.ts
//   node tools/build-all.mjs a b        only the games with these ids
//
// A game that fails does not stop the others. The exit code is 1 when any game failed.

import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const listed = [...readFileSync(join(root, 'server', 'seed.ts'), 'utf8').matchAll(/\{\s*id:\s*'([^']+)',\s*title:/g)].map((m) => m[1]);
const ids = process.argv.length > 2 ? process.argv.slice(2) : listed;
if (ids.length === 0) { console.error('build-all: no games found in server/seed.ts'); process.exit(1); }

const results = [];
const started = Date.now();
for (const [i, id] of ids.entries()) {
  const file = [join(root, 'games', id, 'main.ts'), join(root, 'games', 'subgame', id, 'main.ts')].find((f) => existsSync(f));
  console.log(`\n[${i + 1}/${ids.length}] ${id}`);
  if (!file) { console.log('  no main.ts found in games/ or games/subgame/'); results.push({ id, ok: false, why: 'folder not found', seconds: 0 }); continue; }
  const t = Date.now();
  const run = spawnSync(process.execPath, [join(root, 'tools', 'build.mjs'), file], { cwd: root, stdio: 'inherit' });
  results.push({ id, ok: run.status === 0, why: run.status === 0 ? '' : `build.mjs ended with code ${run.status ?? run.signal}`, seconds: Math.round((Date.now() - t) / 1000) });
}

const good = results.filter((r) => r.ok), bad = results.filter((r) => !r.ok);
console.log(`\n──────── ${good.length} of ${results.length} built in ${Math.round((Date.now() - started) / 1000)} s ────────`);
for (const r of good) console.log(`  built   ${r.id}  (${r.seconds} s)`);
for (const r of bad) console.log(`  FAILED  ${r.id}  ${r.why}`);
process.exit(bad.length ? 1 : 0);
