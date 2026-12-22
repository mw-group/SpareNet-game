// A game's manual: games/<...>/<game>/manual.json next to main.ts, copied to dist/<game>/manual.json where the site reads it.
//
//   { "en": { "goal": "...", "steps": ["..."], "controls": [{ "input": "...", "does": "..." }], "tips": ["..."] }, "ja": {...}, "zh": {...} }
//
// "en" with a goal and at least one step is required; "controls" and "tips" may be left out.
//   node tools/manual.mjs            checks and copies the manual of every built game
//   node tools/manual.mjs <id> ...   only these games
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const LANGS = ['en', 'ja', 'zh'];

/** What is wrong with a manual, as a list of sentences; empty when it is fine. */
export function manualFaults(manual) {
  const faults = [];
  if (!manual || typeof manual !== 'object') return ['it is not an object'];
  if (!manual.en) faults.push('"en" is missing');
  for (const lang of Object.keys(manual)) {
    if (!LANGS.includes(lang)) { faults.push(`unknown language "${lang}"`); continue; }
    const m = manual[lang];
    const text = (v) => typeof v === 'string' && v.trim().length > 0;
    if (!text(m.goal)) faults.push(`${lang}: "goal" must be a sentence`);
    if (!Array.isArray(m.steps) || !m.steps.length || !m.steps.every(text)) faults.push(`${lang}: "steps" must be a list of sentences`);
    if (m.controls !== undefined && !(Array.isArray(m.controls) && m.controls.every((c) => c && text(c.input) && text(c.does)))) faults.push(`${lang}: every entry of "controls" needs "input" and "does"`);
    if (m.tips !== undefined && !(Array.isArray(m.tips) && m.tips.every(text))) faults.push(`${lang}: "tips" must be a list of sentences`);
  }
  return faults;
}

/** Copies the manual of the game in gameDir to the built game in out. Returns 'copied', 'missing' or 'faulty'. */
export function copyManual(gameDir, out) {
  const file = join(gameDir, 'manual.json');
  if (!existsSync(file)) return 'missing';
  let faults;
  try { faults = manualFaults(JSON.parse(readFileSync(file, 'utf8'))); } catch (e) { faults = [e.message]; }
  if (faults.length) { console.warn(`manual: ${file} was not copied:\n  ${faults.join('\n  ')}`); return 'faulty'; }
  writeFileSync(join(out, 'manual.json'), readFileSync(file));
  return 'copied';
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const only = process.argv.slice(2);
  const folders = [];
  for (const base of ['games', 'games/subgame']) {
    const dir = join(root, base);
    if (!existsSync(dir)) continue;
    for (const name of readdirSync(dir)) if (existsSync(join(dir, name, 'main.ts'))) folders.push([name, join(dir, name)]);
  }
  let bad = 0;
  for (const [name, dir] of folders) {
    if (only.length && !only.includes(name)) continue;
    const out = join(root, 'dist', name);
    if (!existsSync(out)) { if (only.length) console.log(`manual: ${name} is not built yet`); continue; }
    const r = copyManual(dir, out);
    if (r === 'faulty') bad++;
    if (r !== 'missing' || only.length) console.log(`manual: ${name} ${r}`);
  }
  process.exit(bad ? 1 : 0);
}
