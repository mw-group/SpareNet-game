#!/usr/bin/env node
// Proves that every guest can be dressed, without drawing anybody.
//
//   node games/subgame/cloud-tailor/check-guests.mjs
//
//   1. nobody arrives with a wish already met, so that nothing is won without doing anything;
//   2. with only what the shelves hold when the guest comes, all three wishes can be met together;
//   3. each wish alone can be met and can be missed; a random outfit meets all three only seldom;
//   4. every text exists in three languages and every parcel holds things that were not there before.
import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { met, complete } = await import('./guests.ts');
const { default: GUESTS } = await import('./content/guests.ts');
const { anyLook, later, GARMENTS, DYES, STUFF_NAMES, PATTERNS, TRIMS } = await import('./wardrobe.ts');

let seed = 7, faults = 0;
const pick = (n) => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) >>> 8) % n;
const fault = (text) => { faults++; console.log('FAULT', text); };
const locked = new Set(later());

/** Changes one thing at random; keeps it if it does not make the look worse. */
function climb(g, open) {
  let look = anyLook(pick, open), score = met(g, look).filter(Boolean).length;
  for (let i = 0; i < 4000 && score < 3; i++) {
    const other = pick(6) === 0 ? anyLook(pick, open) : JSON.parse(JSON.stringify(look)), from = anyLook(pick, open);
    const places = ['dress', 'top', 'bottom', 'outer', 'shoes', 'hat', 'neck'], p = places[pick(7)];
    if (from[p] && !(p === 'dress' ? other.top : ['top', 'bottom'].includes(p) && other.dress)) other[p] = from[p]; else if (['outer', 'hat', 'neck'].includes(p)) delete other[p];
    const v = met(g, other).filter(Boolean).length;
    if (v >= score) { look = other; score = v; }
  }
  return { look, score };
}

GUESTS.forEach((g, n) => {
  const open = (id) => !locked.has(id);
  if (!complete(g.own)) fault(g.id + ' arrives half dressed');
  if (met(g, g.own).some(Boolean)) fault(g.id + ' arrives with a wish met: ' + met(g, g.own));
  let best = 0, tries = 0;
  while (best < 3 && tries++ < 20) best = Math.max(best, climb(g, open).score);
  if (best < 3) fault(g.id + ' cannot be fully dressed with what is on the shelves');
  const hits = [0, 0, 0], N = 6000; let all = 0;
  for (let i = 0; i < N; i++) { const m = met(g, anyLook(pick, open)); m.forEach((v, k) => { if (v) hits[k]++; }); if (m.every(Boolean)) all++; }
  hits.forEach((h, k) => { if (h === N) fault(g.id + ' wish ' + (k + 1) + ' is always met'); });
  if (all / N > 0.12) fault(g.id + ' is dressed by chance too often');
  for (const id of g.gift) { if (!locked.has(id)) fault(g.id + ' sends ' + id + ', which was there before'); locked.delete(id); }
  const texts = [g.name, g.place, g.card, ...g.talk, ...g.there, ...g.wishes.flatMap((w) => [w.note, w.hint, w.glad])];
  if (texts.some((t) => t.length !== 3 || t.some((v) => !v))) fault(g.id + ' lacks a text');
  console.log(`${String(n + 1).padStart(2)} ${g.id.padEnd(9)} wishes by chance ${hits.map((h) => (h / N * 100).toFixed(0) + '%').join(' ')}, all three ${(all / N * 100).toFixed(1)}%`);
});
for (const id of locked) fault('nobody ever sends ' + id);
for (const v of [...GARMENTS, ...DYES, ...STUFF_NAMES, ...PATTERNS, ...TRIMS]) if (v.name.length !== 3) fault(v.id + ' lacks a name');
console.log(faults ? faults + ' faults' : 'every guest is fair');
process.exit(faults ? 1 : 0);
