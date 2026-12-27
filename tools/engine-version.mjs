#!/usr/bin/env node
// The versions of the middle engine that games on the platform run on (docs/引擎保护方案.md, section 16).
//
// A game without its engine (tools/build.mjs --split) keeps the engine it was built with: the platform hands out
// every engine file that a game still asks for, so a new engine never forces a game to be built again. A version
// is a name for one such engine: "1.3" stands for one hash of engine/, written down in tools/engine-versions.json
// the first time a release builds games with it. States of the engine that no release used get no number.
//
//   node tools/engine-version.mjs                 the versions, and which built games (.work/online) run on which
//   node tools/engine-version.mjs --cut           gives the engine as it lies on disk its number, if it has none yet
//
// The list is never rewritten: a number, once given, stays with its hash.

import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const FILE = join(root, 'tools', 'engine-versions.json');

/** All versions, oldest first: { version, hash, commit, date }. */
export function engineVersions() {
  return existsSync(FILE) ? JSON.parse(readFileSync(FILE, 'utf8')) : [];
}

/** The version that stands for this hash of engine/, or null when it has none. */
export function versionOf(hash) {
  return engineVersions().find((v) => v.hash === hash)?.version ?? null;
}

/** Gives an engine its number, the next one after the last, and returns it; the one it has when it has one already. */
export function cutVersion({ hash, commit, dirty }) {
  const all = engineVersions(), known = all.find((v) => v.hash === hash);
  if (known) return known.version;
  if (dirty) throw new Error('engine/ has changes that are not committed: such an engine gets no version');
  const last = all.at(-1)?.version ?? '1.-1', [major, minor] = last.split('.').map(Number);
  const version = `${major}.${minor + 1}`;
  all.push({ version, hash, commit, date: new Date().toISOString().slice(0, 10) });
  writeFileSync(FILE, '[\n' + all.map((v) => '  ' + JSON.stringify(v).replace(/([{,])"/g, '$1 "').replace(/":/g, '": ').replace(/}$/, ' }')).join(',\n') + '\n]\n');
  return version;
}

// engine-state.mjs reads this file too, so it is fetched only once this one stands.
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) import('./engine-state.mjs').then(({ engineState }) => {
  const now = engineState();
  if (process.argv.includes('--cut')) {
    try { console.log(`engine ${now.hash} (${now.commit}) is version ${cutVersion(now)}`); } catch (e) { console.error(e.message); process.exit(1); }
  } else {
    const builds = join(root, '.work', 'online'), by = new Map();
    for (const entry of existsSync(builds) ? readdirSync(builds, { withFileTypes: true }) : []) {
      if (!entry.isDirectory() || entry.name.startsWith('.')) continue;
      try { const hash = JSON.parse(readFileSync(join(builds, entry.name, 'build.json'), 'utf8')).engine.hash; by.set(hash, [...(by.get(hash) ?? []), entry.name]); } catch { /* not a finished build */ }
    }
    for (const v of engineVersions()) {
      const games = by.get(v.hash) ?? [];
      console.log(`${v.version.padEnd(5)} ${v.hash}  ${v.commit}  ${v.date}  ${games.length} games${games.length && games.length <= 8 ? ': ' + games.join(' ') : ''}`);
      by.delete(v.hash);
    }
    for (const [hash, games] of by) console.log(`none  ${hash}  ${games.length} games built on an engine without a version: ${games.slice(0, 8).join(' ')}`);
    console.log(`on disk now: ${now.hash} (${now.commit})${now.dirty ? ', with uncommitted changes' : ''}, ${versionOf(now.hash) ? 'version ' + versionOf(now.hash) : 'no version yet'}`);
  }
});
