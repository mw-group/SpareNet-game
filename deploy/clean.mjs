// Deletes from the bucket game-builds what the listed games no longer use: all their versions but the published one,
// and engine files that no published game asks for. What it deletes is gone for good, so it only ever runs on the
// owner's word, and without --delete it only tells what it would do.
//
//   node clean.mjs             the list, also written to ../.work/clean-<time>.txt
//   node clean.mjs --delete    the same, then deletes exactly that list
//
// Untouched: the engine of the generation service, games that are not on the list (server/games.json), everything in the database, and this computer.

import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { erase, list, read, savedKey } from './shared/s3.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const fail = (message) => { console.error('clean: ' + message); process.exit(1); };
const key = savedKey() ?? fail('no key on this computer; see set-key.mjs');
const mb = (list) => (list.reduce((sum, o) => sum + o.size, 0) / 1048576).toFixed(0) + ' MB';

const all = await list(key, ''), names = new Set(all.map((o) => o.name));
const games = JSON.parse(readFileSync(join(root, 'server', 'games.json'), 'utf8')).map((g) => g.id);
const gone = [], engines = new Set();
/** The version online now, whole and with the engine it asks for. Anything unclear ends this before a file is touched. */
async function online(game) {
  const version = (await read(key, `${game}/current`)).trim();
  if (!/^[a-z0-9][a-z0-9-]{0,63}$/.test(version) || !names.has(`${game}/${version}/index.html`)) fail(`${game}: the published version ${version} is not there`);
  const hash = /HASH = "([a-f0-9]{8,40})"/.exec(await read(key, `${game}/${version}/index.html`))?.[1];
  if (hash && !names.has(`.engine/${hash}.js`)) fail(`${game}: its engine file ${hash} is not there`);
  if (hash) engines.add(hash);
  return version;
}
const now = new Map();
for (const game of games) now.set(game, await online(game));
// Games made on the site keep their engine too, in each of their versions, and so does the generation service.
for (const o of all) if (/^[a-z0-9-]+\/[a-z0-9-]+\/index\.html$/.test(o.name) && !now.has(o.name.split('/')[0])) { const hash = /HASH = "([a-f0-9]{8,40})"/.exec(await read(key, o.name))?.[1]; if (hash) engines.add(hash); }
const box = join(root, 'deploy', 'builder', '.engine');
for (const file of existsSync(box) ? readdirSync(box) : []) engines.add(file.split('.')[0]);
const old = new Map();
for (const o of all) {
  const [top, version, ...rest] = o.name.split('/');
  if (top === '.engine') { if (!engines.has(version.split('.')[0])) gone.push(o); continue; }
  if (!now.has(top) || !rest.length || version === now.get(top)) continue;
  gone.push(o);
  old.set(top, (old.get(top) ?? new Set()).add(version));
}
const kept = all.filter((o) => !gone.includes(o));
const others = [...new Set(all.map((o) => o.name.split('/')[0]).filter((top) => top !== '.engine' && !now.has(top)))];
console.log(`in the bucket: ${all.length} files, ${mb(all)}\nto delete: ${gone.length} files, ${mb(gone)}: ${[...old.values()].reduce((n, v) => n + v.size, 0)} old versions of ${old.size} games, ${gone.filter((o) => o.name.startsWith('.engine/')).length} engine files\nstays: ${kept.length} files, ${mb(kept)}; engines in use: ${[...engines].join(', ') || 'none'}; games not on the list, untouched: ${others.join(', ') || 'none'}`);
mkdirSync(join(root, '.work'), { recursive: true });
const file = join(root, '.work', `clean-${new Date().toISOString().replace(/[:.]/g, '-')}.txt`);
writeFileSync(file, [...now].map(([game, version]) => `keep ${game}/${version}`).concat(gone.map((o) => `delete ${o.name} ${o.size}`)).join('\n') + '\n');
console.log(file);
if (!process.argv.includes('--delete') || !gone.length) process.exit(0);

// Somebody may have published meanwhile.
for (const [game, version] of now) if ((await read(key, `${game}/current`)).trim() !== version) fail(`${game} was published just now; start again. Nothing was deleted.`);
const waiting = [...gone];
await Promise.all(Array.from({ length: 24 }, async () => { for (let o = waiting.pop(); o; o = waiting.pop()) await erase(key, o.name); }));
const left = new Set((await list(key, '')).map((o) => o.name));
const lost = kept.filter((o) => !left.has(o.name)), stayed = gone.filter((o) => left.has(o.name));
console.log(`deleted ${gone.length - stayed.length} of ${gone.length}; the bucket holds ${left.size} files`);
if (lost.length || stayed.length) fail(`not as planned: ${lost.length} files that should stay are missing, ${stayed.length} are still there`);
