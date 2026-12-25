#!/usr/bin/env node
// Walks through the whole story without drawing it, trying everything in every place, and proves that it ends.
//
//   node games/subgame/unfallen-snow/check-story.mjs [--write]
//
// Finds: places nobody can reach, flags asked for that nothing sets, unknown speakers, goods, foes, pictures and
// memories, texts missing in a language, and talks that go on too long without something to do.
// --write puts the fights on the way into road.ts, for check-fights.mjs.

import { writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { default: CHAPTERS } = await import('./content/chapters.ts'), { default: FOES } = await import('./content/foes.ts'), { default: GOODS } = await import('./content/goods.ts'), { default: TRIAL } = await import('./content/hold.ts');
const { PLACES, MEMORIES, holds, addChapter } = await import('./chapters.ts');
CHAPTERS.forEach(addChapter);
(await import('./store.ts')).fill(FOES, GOODS, TRIAL);
const { NAMES, WORDS, ARTS, VOWS_TEXT } = await import('./words.ts');
const { SIZES } = await import('./look.ts');

const faults = new Set(), bad = (t) => faults.add(t), sets = new Set(), asked = new Set();
const three = (l, where) => { if (!l || l.length !== 3 || l.some((t) => typeof t !== 'string' || !t.trim())) bad(`${where}: not in three languages: ${JSON.stringify(l)}`); };
const cond = (w) => { for (const f of (w ?? '').split('&')) if (f.trim()) asked.add(f.trim().replace('!', '')); };

// ───────── everything that is written ─────────
let boxes = 0;
const count = { en: 0, ja: 0, zh: 0 };
function read(steps, where) {
  for (const s of steps ?? []) {
    if (Array.isArray(s)) {
      const [who, mood] = s[0].split(':');
      boxes++;
      if (who && !NAMES[who]) bad(`${where}: unknown speaker ${who}`);
      if (mood && !SIZES[`p-${who}-${mood}`]) bad(`${where}: no picture p-${who}-${mood}`);
      three(s.slice(1), where);
      count.en += s[1].split(' ').length; count.ja += s[2].length; count.zh += s[3].length;
    }
    if (s.set) sets.add(s.set);
    if (s.calm) sets.add(s.calm);
    if (s.memory) { sets.add(s.memory); if (!MEMORIES[s.memory]) bad(`${where}: unknown memory ${s.memory}`); }
    if (s.give && !GOODS[s.give]) bad(`${where}: unknown thing ${s.give}`);
    for (const n of s.shop ?? []) if (!GOODS[n]?.price) bad(`${where}: ${n} has no price`);
    for (const f of s.fight ?? []) if (!FOES[f]) bad(`${where}: unknown foe ${f}`); else if (!SIZES[FOES[f].pic]) bad(`${where}: no picture ${FOES[f].pic}`);
    if (s.go && !PLACES[s.go]) bad(`${where}: unknown place ${s.go}`);
    if (s.goal) three(s.goal, where);
    if (s.when !== undefined) cond(s.when);
    if (s.ask) { s.ask.forEach((l) => three(l, where)); if (s.ask.length !== s.then.length) bad(`${where}: answers and what follows do not match`); s.then.forEach((t) => read(t, where)); }
    else if (s.then) { read(s.then, where); read(s.else, where); }
  }
}
for (const [id, p] of Object.entries(PLACES)) {
  three(p.name, id);
  if (!SIZES[p.pic]) bad(`${id}: no picture ${p.pic}`); else if (SIZES[p.pic][0] !== p.width) bad(`${id}: picture is ${SIZES[p.pic][0]} wide, place ${p.width}`);
  const ids = p.things.map((t) => t.id);
  ids.forEach((t, i) => { if (ids.indexOf(t) !== i) bad(`${id}: two things called ${t}`); });
  for (const t of p.things) { cond(t.when); if (t.pic && !SIZES[t.pic]) bad(`${id}/${t.id}: no picture ${t.pic}`); if (t.x > p.width) bad(`${id}/${t.id}: outside`); read(t.do, `${id}/${t.id}`); }
  for (const f of p.first ?? []) { cond(f.when); read(f.do, `${id}/first ${f.id}`); }
  for (const w of p.ways ?? []) { cond(w.when); if (!PLACES[w.to]) bad(`${id}: way to unknown ${w.to}`); read(w.no, id); read(w.do, id); }
}
for (const [k, l] of Object.entries({ ...NAMES, ...WORDS })) three(l, 'words ' + k);
for (const [k, g] of Object.entries(GOODS)) { three(g.name, k); three(g.note, k); }
for (const [k, f] of Object.entries(FOES)) { three(f.name, k); three(f.promise, k); if (f.told) three(f.told, k); for (const m of f.moves) if (m.say) three(m.say, k); }
for (const [k, a] of Object.entries({ ...ARTS, ...VOWS_TEXT })) { three(a[0], k); three(a[1], k); }
for (const f of asked) if (!sets.has(f)) bad(`nothing sets the flag ${f}`);

// ───────── walking ─────────
const flags = new Set(), has = (f) => flags.has(f), road = [], used = new Set(), visited = new Set();
let party = ['iori'], place = CHAPTERS[0].start, chapter = 1, over = false, moves = 0, row = 0, long = [], plan = [], gear = {}, bag = {}, choice = 0;
const talk = (n, where) => { row = n; if (row > 9) { const l = long.filter((x) => x[0] === where)[0]; if (l) l[1] = Math.max(l[1], row); else long.push([where, row]); } };
/** 'left' when the event went to another place, 'end' at the end. */
function play(steps, where) {
  for (const s of steps) {
    if (Array.isArray(s)) { talk(row + 1, where); continue; }
    if (s.set) flags.add(s.set);
    else if (s.ask) { row = 0; const r = play(s.then[choice++ % s.then.length], where); if (r) return r; }
    else if (s.when !== undefined) { const r = play(holds(s.when, has) ? s.then : s.else ?? [], where); if (r) return r; }
    else if (s.memory) flags.add(s.memory);
    else if (s.give) bag[s.give] = (bag[s.give] ?? 0) + (s.n ?? 1);
    else if (s.join) { if (!party.includes(s.join)) party = [...party, s.join]; row = 0; }
    else if (s.part) party = party.filter((p) => p !== s.part);
    else if (s.chapter) { chapter = s.chapter; row = 0; }
    else if (s.fight) { road.push({ chapter, foes: s.fight, party, flags: ['doranWord', 'piriWord'].filter(has), ...(s.cordless ? { cordless: true } : {}) }); row = 0; if (s.calm) flags.add(s.calm); }
    else if (s.shop || s.walk || s.hold || s.newword) row = 0;
    else if (s.go) { come(s.go); return 'left'; }
    else if (s.end) { over = true; return 'end'; }
  }
}
function come(id) {
  place = id; visited.add(id); row = 0;
  if (++moves > 4000) return;
  const f = (PLACES[id].first ?? []).find((x) => !flags.has(`f:${id}:${x.id}`) && holds(x.when, has));
  if (f) { flags.add(`f:${id}:${f.id}`); play(f.do, `${id}/first ${f.id}`); }
}
come(place);
let calm = 0;
while (!over && moves < 4000 && calm < 60) {
  const here = place, p = PLACES[place], before = flags.size;
  let left = false;
  // Everything that can be done here, from left to right, until nothing new comes of it.
  for (const t of [...p.things].sort((a, b) => a.x - b.x)) {
    if (!t.do || !holds(t.when, has) || t.verb === 'enter') continue;
    const once = `d:${here}:${t.id}`;
    if ((t.foe || t.near) && flags.has(once)) continue;
    if (t.foe || t.near) flags.add(once);
    used.add(`${here}/${t.id}`); row = 0; moves++; if (!plan.slice(-40).includes(t.id) || t.foe) plan.push(t.id);
    const r = play(t.do, `${here}/${t.id}`);
    if (over) break;
    if (r === 'left') { left = true; break; }
  }
  if (over || left) { calm = 0; continue; }
  if (flags.size > before) { calm = 0; continue; }
  calm++;
  // Then on: a door or an edge, the ones less used first.
  const outs = [...p.things.filter((t) => t.verb === 'enter' && t.do && holds(t.when, has)).map((t) => ({ key: `${here}/${t.id}`, go: () => { plan.push(t.id); return play(t.do, `${here}/${t.id}`); } })),
    ...(p.ways ?? []).filter((w) => holds(w.when, has)).map((w) => ({ key: `${here}>${w.side}`, go: () => { plan.push((w.side === 'left' ? '<' : '>') + w.to); return w.do ? play(w.do, here) : come(w.to); } }))];
  if (!outs.length) { bad(`${here}: no way out`); break; }
  outs.sort((a, b) => (used[a.key] ?? 0) - (used[b.key] ?? 0));
  used[outs[0].key] = (used[outs[0].key] ?? 0) + 1;
  outs[0].go();
}
if (!over) bad(`the story does not end: stuck around ${place}, flags ${[...flags].filter((f) => !/^[fd]:/.test(f)).join(' ')}`);
for (const id of Object.keys(PLACES)) if (!visited.has(id)) bad(`${id} is never reached`);
for (const [id, p] of Object.entries(PLACES)) for (const t of p.things) if (t.do && t.verb !== 'enter' && !used.has(`${id}/${t.id}`)) console.log(`note: ${id}/${t.id} was never used on this walk`);
for (const [w, n] of long.sort((a, b) => b[1] - a[1])) console.log(`note: ${n} lines in a row in ${w}`);

console.log(`${CHAPTERS.length} chapters, ${Object.keys(PLACES).length} places, ${road.length} fights, ${boxes} lines; en ${count.en} words, ja ${count.ja}, zh ${count.zh} characters`);
// The way through as a list for a test player: things by name, edges with < or >.
if (process.argv.includes('--plan')) console.log(plan.join(' '));
if (process.argv.includes('--write')) {
  writeFileSync(new URL('./road.ts', import.meta.url), `// The Unfallen Snow: the fights on the way, in the order of the story, for check-fights.mjs.
// Written by check-story.mjs --write from the chapters; do not change by hand.
import type { HeroId } from './rules';
export const ROAD: { chapter: number; foes: string[]; party: HeroId[]; flags: string[]; cordless?: boolean; gear?: Record<string, Record<string, string>> }[] = [
${road.map((r) => '  ' + JSON.stringify(r).replace(/"(\w+)":/g, '$1: ').replace(/"/g, "'").replace(/,(?=\S)/g, ', ')).join(',\n')},
];
`);
  console.log('road.ts written');
}
if (faults.size) { console.error([...faults].join('\n')); process.exit(1); }
console.log('ok');
