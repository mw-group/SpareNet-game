#!/usr/bin/env node
// Play many whole runs without drawing them, to see whether the game can be won and how hard it is.
//
//   node games/subgame/paper-duel/check-runs.mjs [runs per level]
//
// "careful" looks a few plays ahead and knows what the enemy means to do; "simple" plays whatever
// looks best one card at a time and picks new cards at random. Neither knows the next cards.

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\.?\/\w+$/.test(name) ? name + '.ts' : name, context) });
const R = await import('./rules.ts');
const { Battle, BREATH, cardOf, costOf, enemyOf, fightScore, HEART, newRun, offer, REST, strengthOf, valueOf } = R;
const LEVELS = (await import('./content/levels.ts')).default;
R.lay((await import('./content/table.ts')).default);

const runs = Number(process.argv[2] ?? 40);

function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), s | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** How good the table looks once the turn has been ended. */
function worth(battle, rnd) {
  const b = battle.copy(rnd);
  if (!b.over) b.end();
  if (b.over === 'won') return 10000 + b.heart * 10;
  if (b.over === 'lost') return -10000;
  let v = b.heart * 3 - (b.foe + b.armour * 0.5) * 1.1 - b.power * 4;
  b.desk.forEach((x, i) => { if (x) v += Math.min(x.str, 12) * 0.8 + b.might(i) * (x.card.id === 'hedgehog' ? 1 : 2.4) + x.creases + (x.card.id === 'owl' ? 5 : 0) + (x.card.id === 'peacock' ? 3 : 0); });
  return v;
}

function plays(b) {
  const out = [], seen = new Set();
  b.hand.forEach((c, i) => {
    const key = c.id + c.up;
    if (seen.has(key)) return;
    seen.add(key);
    const need = cardOf(c.id).need;
    if (c.id === 'soggy') return;
    if (need === 'none') { if (b.canPlay(i)) out.push([i, -1]); } else for (let p = 0; p < 3; p++) if (b.canPlay(i, p)) out.push([i, p]);
  });
  return out;
}

function turn(b, rnd, width, depth) {
  let beam = [{ b: b.copy(rnd), path: [], v: worth(b, rnd) }];
  let best = beam[0];
  for (let d = 0; d < depth; d++) {
    const next = [];
    for (const node of beam) for (const [i, p] of plays(node.b)) {
      const t = node.b.copy(rnd);
      t.play(i, p);
      next.push({ b: t, path: [...node.path, [i, p]], v: worth(t, rnd) + rnd() * 0.1 });
    }
    if (!next.length) break;
    next.sort((x, y) => y.v - x.v);
    beam = next.slice(0, width);
    if (beam[0].v > best.v) best = beam[0];
    if (best.v > 9999) break;
  }
  return best.path;
}

const LIKE = { swan: 8, dragon: 9, whale: 8, owl: 7, peacock: 7, turtle: 5, penguin: 5, rabbit: 6, snail: 7, wasp: 5, fish: 5, butterfly: 5, confetti: 6, parade: 6, press: 5, hedgehog: 4, carbon: 6, letter: 4, unfold: 4, tape: 4, spare: 4, gold: 3, weight: 5, glue: 3, dog: 3, fox: 4 };

const tally = {};
function play(level, seed, careful) {
  const rnd = seeded(seed), guess = seeded(seed + 55555);
  R.open(LEVELS[level - 1]);
  const run = newRun(level, rnd), ROAD = R.LEVEL.road;
  const fights = [];
  for (; run.at < ROAD.length; run.at++) {
    if (ROAD[run.at].stop === 'desk') {
      if (run.heart <= HEART - REST + 2 && (careful ? run.heart < 26 : true)) run.heart = Math.min(HEART, run.heart + REST);
      else {
        const plain = run.deck.filter((c) => !c.up);
        const c = careful ? plain.sort((x, y) => (LIKE[y.id] ?? 2) - (LIKE[x.id] ?? 2))[0] : plain[Math.floor(guess() * plain.length)];
        if (c) run.deck[run.deck.indexOf(c)] = { id: c.id, up: true };
      }
      continue;
    }
    const id = run.enemies[run.at];
    const b = new Battle(run.deck, enemyOf(id), run.heart, rnd);
    b.record = false;
    b.begin();
    while (!b.over && b.turn < 60) {
      if (careful) { for (const [i, p] of turn(b, guess, 5, 6)) b.play(i, p); } else for (;;) { const path = turn(b, guess, 1, 1); if (!path.length) break; b.play(...path[0]); if (b.over) break; }
      b.end();
    }
    const t = (tally[id] ??= { n: 0, won: 0, turns: 0, lost: 0 });
    t.n++; t.turns += b.turn; t.lost += run.heart - b.heart;
    if (b.over !== 'won') return { won: false, at: run.at, id, score: run.score, fights };
    t.won++;
    run.heart = Math.min(HEART, b.heart + BREATH);
    run.score += fightScore(b);
    fights.push(b.turn);
    if (run.at < ROAD.length - 1) {
      const three = offer(run, rnd);
      const pick = careful ? three.sort((x, y) => (LIKE[y.id] ?? 0) - (LIKE[x.id] ?? 0))[0] : three[Math.floor(guess() * 3)];
      run.deck.push(pick);
    }
  }
  return { won: true, at: run.at, heart: run.heart, score: run.score, fights };
}

let never = 0;
for (let level = 1; level <= LEVELS.length; level++) {
  for (const careful of [true, false]) {
    for (const k in tally) delete tally[k];
    const all = Array.from({ length: runs }, (_, i) => play(level, level * 100000 + i, careful));
    const won = all.filter((x) => x.won);
    if (careful && !won.length) never++;
    const mean = (l, f) => (l.reduce((s, x) => s + f(x), 0) / Math.max(1, l.length)).toFixed(1);
    console.log(`level ${level} ${careful ? 'careful' : 'simple '}  won ${((won.length / runs) * 100).toFixed(0).padStart(3)}%  heart left ${mean(won, (x) => x.heart)}  turns ${mean(won, (x) => x.fights.reduce((a, b) => a + b, 0))}  score ${mean(all, (x) => x.score)}`);
    if (level === 1) for (const e of LEVELS[0].foes) { const t = tally[e.id]; if (t) console.log(`    ${e.id.padEnd(9)} fights ${String(t.n).padStart(3)}  won ${((t.won / t.n) * 100).toFixed(0).padStart(3)}%  turns ${(t.turns / t.n).toFixed(1)}  heart lost ${(t.lost / t.n).toFixed(1)}`); }
  }
}
if (never) { console.error(`${never} level(s) were never won`); process.exit(1); }
