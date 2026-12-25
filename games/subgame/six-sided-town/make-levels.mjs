// Draws the levels: starts from random towns and keeps every change that makes the shortest answer more
// interesting. Prints lines for content/towns.ts. Run: node make-levels.mjs [level ...] [--seconds 60]
import { Surface, Town, solve } from './rules.ts';

/**
 * size, what lies about, and what the answer must need: `cross` = edges the parcels go over, `sink` = crates
 * that become bridges, `gate` = walks through an open gate, `slide` = slides over two or more places of ice.
 */
export const PLANS = [
  { size: [3, 3, 3], put: 'aA', steps: [5, 8], cross: [0, 0] },
  { size: [3, 3, 3], put: 'aAtt', steps: [7, 11], cross: [1, 1] },
  { size: [3, 3, 3], put: 'aAtttttt', steps: [12, 18], cross: [2, 9] },
  { size: [3, 1, 3], put: 'aAttt', steps: [12, 22], cross: [2, 9] },
  { size: [3, 3, 3], put: 'aaAAttttt', steps: [18, 28], cross: [2, 9] },
  { size: [2, 3, 2], put: 'abABttt', steps: [18, 32], cross: [3, 9] },
  { size: [2, 2, 2], put: 'aoAwwwwt', steps: [9, 18], cross: [1, 9], sink: 1 },
  { size: [3, 2, 3], put: 'aoAwwwwwwttt', steps: [18, 34], cross: [2, 9], sink: 1 },
  { size: [2, 3, 2], put: 'aooAwwwwwtt', steps: [22, 40], cross: [2, 9], sink: 2 },
  { size: [3, 3, 3], put: 'aAiiiiiitt', steps: [10, 18], cross: [1, 9], slide: 1 },
  { size: [3, 3, 3], put: 'abABiiiiiiiitttt', steps: [20, 36], cross: [3, 9], slide: 2 },
  { size: [4, 1, 4], put: 'aAiiiiiiiitttt', steps: [18, 40], cross: [2, 9], slide: 2 },
  { size: [2, 2, 2], put: 'aAopggttt', steps: [9, 20], cross: [1, 9], gate: 1 },
  { size: [3, 2, 3], put: 'aAopggggttttt', steps: [18, 36], cross: [2, 9], gate: 1 },
  { size: [2, 3, 2], put: 'abABpggttttt', steps: [22, 44], cross: [3, 9], gate: 2 },
  { size: [2, 4, 2], put: 'aoAwwwwiiiitttt', steps: [22, 44], cross: [2, 9], sink: 1, slide: 1 },
  { size: [3, 3, 3], put: 'aaAAiiiiiiittttttt', steps: [28, 50], cross: [3, 9], slide: 2 },
  { size: [3, 2, 3], put: 'aoAwwwwpgggttttt', steps: [24, 48], cross: [2, 9], sink: 1, gate: 1 },
  { size: [4, 1, 4], put: 'abABwwwottttt', steps: [28, 54], cross: [3, 9], sink: 1 },
  { size: [2, 5, 2], put: 'abABiiiiiipggttttt', steps: [28, 56], cross: [4, 9], slide: 1, gate: 1 },
  { size: [3, 3, 3], put: 'abcABCtttttttttt', steps: [34, 60], cross: [5, 9] },
  { size: [3, 2, 3], put: 'abABowwwwiiiitttt', steps: [32, 60], cross: [4, 9], sink: 1, slide: 1 },
  { size: [2, 4, 2], put: 'abABopggwwtttttt', steps: [34, 64], cross: [4, 9], sink: 1, gate: 1 },
  { size: [3, 3, 3], put: 'abABowwwiiiiipggttttttt', steps: [40, 72], cross: [4, 12], sink: 1, slide: 1, gate: 1 },
];

/** What the shortest answer is like. */
export function study(level, ways) {
  const t = new Town(level), s = { steps: ways.length, pushes: 0, cross: 0, bends: 0, sink: 0, gate: 0, slide: 0, sides: new Set(), swaps: 0 };
  let last = -1, lastWay = -1;
  for (const w of ways) {
    const m = t.step(w);
    s.sides.add(t.surface.at[m.to].side);
    if (t.ground[m.to] === 'g') s.gate++;
    if (!m.pushed) { lastWay = -1; continue; }
    const p = m.pushed;
    s.pushes++;
    if (p.thing !== last) { s.swaps++; last = p.thing; } else if (lastWay === -1) s.bends++;
    lastWay = p.ways[0];
    if (p.sank) s.sink++;
    if (p.path.length > 2) s.slide++;
    if (t.things[p.thing].kind !== 'o') for (let i = 1; i < p.path.length; i++) if (t.surface.at[p.path[i]].side !== t.surface.at[p.path[i - 1]].side) s.cross++;
  }
  if (!t.done) throw new Error('the answer does not work');
  return s;
}

const args = process.argv.slice(2), at = args.indexOf('--seconds'), SECONDS = at >= 0 ? Number(args.splice(at, 2)[1]) : 60;
if (process.argv[1].endsWith('make-levels.mjs')) for (const number of args.length ? args.map(Number) : PLANS.map((_, i) => i + 1)) {
  const plan = PLANS[number - 1], places = new Surface(plan.size).at, n = places.length, things = '@' + plan.put;
  let q = number * 7919 + 1;
  const rnd = (k) => { q = (q * 48271) % 2147483647; return q % k; };
  const text = (list) => ({ size: plan.size, map: list.join('') });
  const worth = (list) => {
    const level = text(list), ways = solve(level, 250000);
    if (!ways || ways === 'much') return -1e9;
    const s = study(level, ways), lack = (v, [a, b]) => (v < a ? a - v : v > b ? v - b : 0);
    let v = s.bends * 3 + s.swaps * 2 + s.sides.size + s.cross * 0.7 - (s.steps - s.pushes) * 0.12;
    v -= lack(s.steps, plan.steps) * 4 + lack(s.cross, plan.cross) * 8;
    for (const k of ['sink', 'gate', 'slide']) if (plan[k]) v -= Math.max(0, plan[k] - s[k]) * 12;
    return v;
  };
  let best = null, top = -1e9;
  const end = Date.now() + SECONDS * 1000;
  while (Date.now() < end) {
    // A fresh start, then changes one at a time until nothing has helped for a while.
    let list = Array(n).fill('.');
    for (const c of things) { let i; do i = rnd(n); while (list[i] !== '.'); list[i] = c; }
    let v = worth(list), dull = 0;
    while (dull < 260 && Date.now() < end) {
      const next = [...list];
      for (let k = rnd(3); k >= 0; k--) { const i = rnd(n), j = rnd(n); [next[i], next[j]] = [next[j], next[i]]; }
      const w = worth(next);
      if (w >= v) { dull = w > v ? 0 : dull + 1; list = next; v = w; } else dull++;
    }
    if (v > top) { top = v; best = list; }
  }
  // Take away what changes nothing in the shortest answer.
  let steps = solve(text(best)).length;
  for (let i = 0; i < n; i++) if ('twig'.includes(best[i])) {
    const next = [...best]; next[i] = '.';
    const w = solve(text(next));
    if (Array.isArray(w) && w.length === steps && worth(next) >= top - 0.01) best = next;
  }
  const answer = solve(text(best)), s = study(text(best), answer);
  let map = '', side = 0;
  best.forEach((c, i) => { if (places[i].side !== side) { map += ' '; side = places[i].side; } map += c; });
  console.log(`  { size: [${plan.size}], map: '${map}', answer: '${answer.join('')}' }, // ${number}: steps ${s.steps} pushes ${s.pushes} bends ${s.bends} swaps ${s.swaps} cross ${s.cross} sides ${s.sides.size} sink ${s.sink} gate ${s.gate} slide ${s.slide} worth ${top.toFixed(1)}`);
}
