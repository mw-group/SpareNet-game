#!/usr/bin/env node
// Lists the built games (dist/<id>) and says which were made from another engine than the one on disk now.
//
//   node tools/stale.mjs          a line per build; exit code 1 when any needs a rebuild
//   node tools/stale.mjs --ids    only the ids that need a rebuild, to hand to build-all:
//                                 node tools/build-all.mjs $(node tools/stale.mjs --ids)
//
// A build needs a rebuild when its engine differs from the current one, when the engine had uncommitted
// changes while it was built, when it was built without the type check, or when it has no build.json at all
// (built before this record existed).

import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { engineState } from './engine-state.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const dist = join(root, 'dist');
const onlyIds = process.argv.includes('--ids');
const now = engineState();
const rows = [];
for (const entry of existsSync(dist) ? readdirSync(dist, { withFileTypes: true }) : []) {
  if (!entry.isDirectory() || entry.name.startsWith('.') || entry.name.startsWith('_') || /\.(next|old)$/.test(entry.name)) continue;
  if (!existsSync(join(dist, entry.name, 'index.html'))) continue;
  const file = join(dist, entry.name, 'build.json');
  let why = '';
  let info = null;
  try { info = JSON.parse(readFileSync(file, 'utf8')); } catch { why = 'no build.json (built before builds were recorded)'; }
  if (info) {
    if (info.engine?.hash !== now.hash) why = `engine ${info.engine?.commit ?? '?'} (${info.engine?.hash ?? '?'}), now ${now.commit ?? '?'} (${now.hash})`;
    else if (info.engine?.dirty) why = 'the engine had uncommitted changes at build time';
    else if (info.checked === false) why = 'built without the type check';
  }
  rows.push({ id: entry.name, why, built: info?.built ?? '' });
}
const stale = rows.filter((r) => r.why);
if (onlyIds) console.log(stale.map((r) => r.id).join(' '));
else {
  console.log(`engine now: ${now.commit ?? 'no commit known'} (${now.hash})${now.dirty ? ', with uncommitted changes' : ''}`);
  for (const r of rows) console.log(`  ${r.why ? 'REBUILD' : 'ok     '}  ${r.id.padEnd(24)} ${r.why || r.built}`);
  console.log(`${stale.length} of ${rows.length} builds need a rebuild`);
}
process.exit(stale.length ? 1 : 0);
