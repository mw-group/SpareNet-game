#!/usr/bin/env node
// Proves that every case is fair, without drawing it.
//
//   node games/subgame/red-pencil/check-cases.mjs
//
// For each case the file check-worlds.mjs says in plain logic what every card claims. A "world" is one way the night
// may have gone. From that this script shows, by going through all worlds:
//   1. two cards that the game counts as a contradiction can never be true together, and
//      every other sentence can be true together with every other card (no fair stroke is called wrong);
//   2. what is left when the false lines are struck out allows exactly one last sentence, and it is the game's;
//   3. every wrong choice of the last sentence has its answer, every text exists in three languages;
//   4. everything can be reached, whatever is done first: thousands of nights played at random all come to the end;
//   5. a player who only follows hints comes to the end as well.

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { default: CASES } = await import('./content/cases.ts');
const { Night } = await import('./rules.ts');
const { PERSON, SIZES, SPOTS } = await import('./look.ts');
const { WORLDS } = await import('./check-worlds.mjs');

let faults = 0;
const fault = (text) => { faults++; console.log('  FAULT ' + text); };

/**
 * Whether some world satisfies all claims; with `count` and `keys` all different values of those keys.
 * A claim is [names, test]: it is tested as soon as all its names have a value.
 */
function worlds(vars, claims, keys = null) {
  const names = Object.keys(vars), found = new Set();
  // Names that are asked for come first, so that the search can stop once their values are known to be possible.
  const order = keys ? [...keys, ...names.filter((n) => !keys.includes(n))] : names;
  const used = new Set(claims.flatMap(([n]) => n));
  const need = order.filter((n) => used.has(n) || keys?.includes(n));
  const at = need.map((_n, i) => claims.filter(([ns]) => ns.every((x) => need.indexOf(x) <= i) && ns.some((x) => need.indexOf(x) === i)));
  const w = {};
  const go = (i) => {
    if (i === need.length) return true;
    for (const v of vars[need[i]]) {
      w[need[i]] = v;
      if (!at[i].every(([ns, test]) => test(...ns.map((x) => w[x])))) continue;
      if (keys && i === keys.length - 1) { if (go(i + 1)) found.add(keys.map((k) => w[k]).join(' / ')); }
      else if (go(i + 1)) { if (!keys || i >= keys.length) return true; }
    }
    delete w[need[i]];
    return false;
  };
  const any = go(0);
  return keys ? [...found] : any;
}

for (const c of CASES) {
  console.log(`\n${c.id}: ${c.title[0]}`);
  const world = WORLDS[c.id];
  if (!world) { fault('no world written for this case'); continue; }
  const { vars, rules, claims, answer } = world;
  const cards = new Map(c.cards.map((k) => [k.id, k]));
  const of = (id) => claims[id] ?? [];

  // ── texts and names ──
  const seen = new Set();
  const walk = (v, path) => {
    if (Array.isArray(v) && v.every((x) => typeof x === 'string') && (v.length === 3 || v.length === 4) && !/need|gives|by|people|rooms/.test(path)) {
      v.slice(-3).forEach((x, i) => { if (!x.trim()) fault(`${path}: text ${['en', 'ja', 'zh'][i]} is empty`); });
      if (v.length === 4 && /[\u3040-\u30ff]/.test(v[3])) fault(`${path}: kana in the Chinese text`);
      if (v.length === 3 && /[\u3040-\u30ff]/.test(v[2])) fault(`${path}: kana in the Chinese text`);
      if (/[\u3040-\u9fff]/.test(v[v.length - 3])) fault(`${path}: the English text is not English`);
    } else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) walk(x, path + '.' + k);
  };
  walk(c, c.id);
  const marks = new Set([...c.cards, ...c.topics, ...c.clashes].map((x) => { if (seen.has(x.id)) fault(`${x.id} is there twice`); seen.add(x.id); return x.id; }));
  for (const x of [...c.cards, ...c.topics]) for (const n of x.need ?? []) if (!marks.has(n)) fault(`${x.id} needs ${n}, which does not exist`);
  for (const x of [...c.topics, ...c.clashes]) for (const g of x.gives ?? []) if (!cards.has(g)) fault(`${x.id} gives ${g}, which does not exist`);
  for (const id of Object.keys(claims)) if (!cards.has(id)) fault(`the world speaks of ${id}, which is no card`);
  for (const k of c.cards) if (!claims[k.id] && !world.plain.includes(k.id)) fault(`the world says nothing about ${k.id}`);

  // ── 1. contradictions ──
  if (!worlds(vars, rules)) fault('the rules alone cannot be true');
  let pairs = 0, clash = 0;
  const says = c.cards.filter((k) => k.kind === 'say');
  for (const a of says) for (const b of c.cards) {
    if (a.id === b.id || (b.kind === 'say' && b.id < a.id)) continue;
    pairs++;
    const possible = worlds(vars, [...rules, ...of(a.id), ...of(b.id)]);
    const game = c.clashes.some((x) => (x.strikes === a.id && x.by.includes(b.id)) || (x.strikes === b.id && x.by.includes(a.id)));
    if (!possible) clash++;
    // What somebody says after giving in naturally speaks against what was struck out before: by then it is struck.
    const later = c.clashes.some((x) => [[a, b], [b, a]].some(([p, q]) => x.strikes === p.id && (x.gives ?? []).includes(q.id)));
    if (!possible && !game && !later) fault(`${a.id} and ${b.id} cannot both be true, but the game calls that stroke wrong`);
    if (possible && game) fault(`the game counts ${a.id} against ${b.id}, but both could be true`);
  }

  // ── everything in a room can be seen: nothing behind a person, nothing over another thing, nothing off the picture ──
  for (const room of Object.keys(c.rooms)) {
    const people = c.people[room] ?? [], floor = -388;
    const boxes = people.map((p, i) => { const [w, h] = SIZES[p], x = SPOTS[room][people.length === 1 ? 0 : i + 1]; return [p, x - w * PERSON * 0.4, floor, x + w * PERSON * 0.4, floor + h * PERSON]; });
    for (const k of c.cards.filter((q) => q.room === room)) {
      const [w, h] = SIZES[k.icon ?? k.id] ?? [0, 0], half = (k.size / w) * h / 2;
      if (!w) { fault(`${k.id} has no size in look.ts`); continue; }
      const box = [k.id, k.x - k.size / 2, k.y - half, k.x + k.size / 2, k.y + half];
      if (box[1] < -350 || box[3] > 350 || box[2] < -330 || box[4] > 340) fault(`${k.id} hangs over the edge of the ${room}`);
      for (const b of boxes) if (Math.min(b[3], box[3]) - Math.max(b[1], box[1]) > 12 && Math.min(b[4], box[4]) - Math.max(b[2], box[2]) > 12) fault(`${room}: ${k.id} and ${b[0]} cover each other`);
      boxes.push(box);
    }
  }

  // ── 2. one solution ──
  const lies = new Set(c.clashes.map((x) => x.strikes));
  const truths = c.cards.filter((k) => !lies.has(k.id)).flatMap((k) => of(k.id));
  const keys = answer.map(([k]) => k);
  const before = worlds(vars, rules, keys).length;
  const left = worlds(vars, [...rules, ...truths], keys);
  const wanted = answer.map(([, v]) => v).join(' / '), game = c.slots.map((s) => s.right).join(' / ');
  if (left.length !== 1) fault(`${left.length} last sentences are possible: ${left.slice(0, 6).join('  |  ')}`);
  if (left[0] !== wanted || wanted !== game) fault(`the page leads to ${left[0]}, the game wants ${game}`);
  c.slots.forEach((s, i) => {
    const ids = s.options.map((o) => o.id);
    if (!ids.includes(s.right)) fault(`gap ${i + 1} does not offer the right answer`);
    if (ids.some((id) => !vars[keys[i]].includes(id)) || ids.length !== vars[keys[i]].length) fault(`gap ${i + 1} offers other choices than the world knows`);
    for (const o of s.options) if ((o.id === s.right) === !!o.no) fault(`gap ${i + 1}, ${o.id}: ${o.no ? 'the right answer is spoken against' : 'nothing speaks against it'}`);
  });
  // Which cards decide it: without them more than one sentence would be left.
  const deciding = c.cards.filter((k) => !lies.has(k.id) && of(k.id).length && worlds(vars, [...rules, ...c.cards.filter((q) => q !== k && !lies.has(q.id)).flatMap((q) => of(q.id))], keys).length > 1).map((k) => k.id);

  // ── 4. nights at random ──
  let longest = 0;
  for (let round = 0; round < 3000; round++) {
    const n = new Night(c);
    let steps = 0;
    for (; steps < 2000 && !n.clean; steps++) {
      const can = [];
      for (const r of n.rooms()) {
        for (const t of n.things(r)) if (!n.has(t.id)) can.push(() => n.look(t));
        for (const p of n.people(r)) for (const t of n.topics(p)) if (!n.has(t.id)) can.push(() => n.ask(t));
      }
      for (const x of n.open) for (const b of x.by) if (n.has(x.strikes) && n.has(b)) can.push(() => { if (typeof n.strike(b, x.strikes) === 'string') fault('a right stroke was refused'); });
      if (!can.length) { fault(`stuck with ${n.open.map((x) => x.id).join(', ')} open`); break; }
      can[Math.floor(Math.random() * can.length)]();
    }
    longest = Math.max(longest, steps);
    if (n.lost) { fault('time was lost without a mistake'); break; }
    if (n.write(c.slots.map((s) => s.right)) !== null) { fault('the right sentence was refused'); break; }
    if (faults > 20) break;
  }
  // Everything can be seen at all.
  const all = new Night(c);
  for (let i = 0; i < 50; i++) {
    for (const r of all.rooms()) { for (const t of all.things(r)) all.look(t); for (const p of all.people(r)) for (const t of all.topics(p)) all.ask(t); }
    for (const x of all.open) for (const b of x.by) if (all.has(x.strikes) && all.has(b)) all.strike(x.strikes, b);
  }
  for (const id of marks) if (!all.has(id)) fault(`${id} can never be reached`);

  // ── 5. only hints ──
  const h = new Night(c);
  let hints = 0;
  for (; hints < 400 && !h.clean; hints++) {
    const { hint, exact } = h.hint();
    if (!exact) continue;
    if (hint.kind === 'clash') h.strike(hint.proof.id, hint.say.id);
    else if (hint.kind === 'find') { h.room = hint.room; h.look(hint.card); }
    else if (hint.kind === 'ask') h.ask(hint.topic);
  }
  if (!h.clean) fault('hints alone do not lead to the end');

  const words = (lang) => JSON.stringify([c.intro, c.topics, c.clashes, c.end, c.cards.map((k) => k.look)], (_k, v) => (Array.isArray(v) && v.length === 4 && v.every((x) => typeof x === 'string') ? v[lang] : v));
  const english = words(1).split(/\s+/).length;
  console.log(`  ${c.cards.length} cards, ${c.topics.length} questions, ${c.clashes.length} false lines; about ${english} English words to read (${Math.round(english / 180)} min aloud)`);
  console.log(`  ${pairs} pairs looked at, ${clash} cannot both be true; last sentences: ${before} at first, ${left.length} at the end (${left[0]})`);
  console.log(`  cards without which it would stay open: ${deciding.join(', ') || 'none, everything is shown twice'}`);
  console.log(`  3000 random nights came to the end, the longest in ${longest} steps; with hints only in ${hints} hints`);
}
console.log(faults ? `\n${faults} faults` : '\nall cases are fair');
process.exit(faults ? 1 : 0);
