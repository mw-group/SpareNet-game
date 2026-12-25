#!/usr/bin/env node
// Plays the story's fights without drawing them, in the order of the story, with only what the story itself gives.
//
//   node games/subgame/unfallen-snow/check-fights.mjs
//
// "plain" strikes the weakest foe, guards when a blow would be too much and heals when low; it never gives a word.
// "clever" looks at every act and word of the round and takes the best. Both leave out the fights that can be
// walked around. Plain must win everything on the normal strength, or a point of the story would need grinding.

import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { Battle, FOE, levelOf, ACTS } = await import('./rules.ts');
const { default: FOES } = await import('./content/foes.ts'), { default: GOODS } = await import('./content/goods.ts'), { default: TRIAL } = await import('./content/hold.ts');
(await import('./store.ts')).fill(FOES, GOODS, TRIAL);
const { ROAD } = await import('./road.ts');

const worth = (b) => {
  if (b.over === 'won') return 1e4 + b.heroes.reduce((s, h) => s + h.hp, 0);
  if (b.over === 'lost') return -1e4;
  let v = b.knots * 3;
  for (const h of b.heroes) v += h.hp > 0 ? 25 + Math.min(h.hp, h.max) : 0;
  for (const f of b.foes) if (f.hp > 0) v -= f.hp * 1.6 + 12 + (f.word ? 25 - f.word.hurt * 0.5 : 0);
  return v;
};
const after = (b) => { const c = b.copy(); c.end(); return worth(c); };

function plain(b) {
  for (let i = 0; i < b.heroes.length && !b.over; i++) {
    if (!b.ready(i)) continue;
    const h = b.heroes[i], coming = b.threat().filter((t) => t.to < 0 || t.to === i).reduce((s, t) => s + t.n, 0);
    const low = b.living().sort((x, y) => b.heroes[x].hp / b.heroes[x].max - b.heroes[y].hp / b.heroes[y].max)[0];
    const heal = b.acts(i).filter((a) => a.ok && (a.act.id === 'stitch' || a.act.id === 'mail'))[0];
    if (heal && b.heroes[low].hp < b.heroes[low].max * 0.5) { b.do(i, heal.act.id, low); continue; }
    if (coming >= h.hp) { b.do(i, 'guard'); continue; }
    const k = b.standing().sort((x, y) => b.foes[x].hp - b.foes[y].hp)[0];
    b.do(i, 'strike', FOE + k);
  }
  b.end();
}

function clever(b) {
  // Every order is not tried: heroes in order, a word first, a few best lines kept.
  let beam = [b.copy()];
  for (let i = 0; i < b.heroes.length; i++) {
    const next = [];
    for (const s of beam) {
      const starts = [s];
      for (const v of s.vows(i)) if (v.ok) for (const to of v.vow.need === 'foe' ? s.standing().map((k) => FOE + k) : [0]) { const c = s.copy(); if (c.give(i, v.vow.id, to)) starts.push(c); }
      for (const c0 of starts) {
        if (!c0.ready(i)) { next.push(c0); continue; }
        for (const a of c0.acts(i)) if (a.ok) for (const to of a.act.need === 'foe' ? c0.standing().map((k) => FOE + k) : a.act.need === 'ally' ? c0.living() : [0]) { const c = c0.copy(); if (c.do(i, a.act.id, to)) next.push(c); }
      }
    }
    next.sort((x, y) => after(y) - after(x));
    beam = next.slice(0, 12);
  }
  const best = beam[0];
  best.end();
  return best;
}

let bad = 0, xp = 0, chapter = 0;
for (const f of ROAD) {
  if (f.chapter !== chapter) { chapter = f.chapter; console.log(`\nchapter ${chapter}`); }
  const level = levelOf(xp), line = [];
  for (const [mode, force] of [['plain', 1], ['clever', 1], ['clever', 1.3]]) {
    let b = new Battle(f.party.map((id) => ({ id, gear: { weapon: '', coat: '', charm: '', ...(f.gear?.[id] ?? {}) } })), f.foes, { level, force, has: (x) => f.flags.includes(x), cordless: f.cordless });
    while (!b.over && b.round < 60) { if (mode === 'plain') plain(b); else b = clever(b); }
    const life = Math.round((b.heroes.reduce((s, h) => s + h.hp, 0) / b.heroes.reduce((s, h) => s + h.max, 0)) * 100);
    line.push(`${mode}${force > 1 ? ' harsh' : ''}: ${b.over || 'endless'} in ${b.round}, life ${life}%`);
    if (b.over !== 'won' && !(mode === 'clever' && force > 1 && false)) { bad++; line.push('<<<'); }
  }
  console.log(`  level ${String(level).padStart(2)}  ${f.foes.join('+').padEnd(34)} ${line.join('   ')}`);
  xp += f.foes.reduce((s, id) => s + FOES[id].xp, 0);
}
if (bad) { console.error(`\n${bad} fights not won`); process.exit(1); }
