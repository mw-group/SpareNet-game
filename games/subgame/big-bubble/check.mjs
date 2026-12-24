// Proves the water: the recipes work at every length of a frame, 1-2-4 does not without the leaf, and three kinds of hands play all places.
//   node --experimental-strip-types --no-warnings check.mjs [games]
import { Water, recipe, hold, sizeAt, PLACES, BREATH, TUBE, FEET, LEAF, BELLY, dice } from './rules.ts';
const N = +(process.argv[2] ?? 120);
/** Sends one row of breaths under one guest; returns the sizes that reach the surface. */
function row(sizes, want, things, dt, late = 0) {
  const w = new Water({ guests: 1, sizes: [want], every: 9, wait: 60, need: 1 }, things, 1), out = []; let i = 0, held = 0, gap = 0;
  for (let t = 0; t < 40 && !w.over; t += dt) {
    if (w.came && i < sizes.length) { const c = w.guests.findIndex((g) => g); if (c >= 0 && w.col !== c && w.blow < 0) w.go(c); else if (w.jump <= 0) { gap -= dt; if (w.blow >= 0 && w.blow >= hold(sizes[i], things)) { w.press(false); i++; gap = late; } else if (w.blow < 0 && gap <= 0) w.press(true); } }
    for (const n of w.step(dt)) if (n.type === 'pop' || n.type === 'lift') out.push(n.bubble.size);
  }
  return out;
}
let bad = 0; const say = (ok, t) => { if (!ok) { bad++; console.log('WRONG', t); } };
for (const dt of [1 / 30, 1 / 60, 1 / 120]) for (let things = 0; things < 16; things++) for (const safe of [false, true]) for (let want = 1; want <= 8; want++) { const r = recipe(want, things, safe), got = row(r, want, things, dt); say(got[0] === want, `${want} by ${r.join('-')} with ${things} at ${Math.round(1 / dt)}: ${got}`); }
for (const dt of [1 / 30, 1 / 60, 1 / 120]) { say(row([1, 2, 4], 7, 0, dt)[0] !== 7, '1-2-4 must not reach 7'); say(row([4, 1], 5, 0, dt)[0] === 4, 'a small one never catches'); say(row([2, 2], 4, 0, dt).join() === '2,2', 'equal ones never meet'); }
for (const [t, s] of [[0.1, 1], [0.37, 1], [0.38, 2], [0.63, 3], [0.88, 4], [3, 4]]) say(sizeAt(t, 0) === s, 'size after ' + t);

/** A player who serves the most urgent guest: late hands, a moment to think, three columns. */
export function play(place, things, hand, seed) {
  const [err, think] = hand, w = new Water(place, things, seed), rnd = dice(seed * 7 + 5), bell = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.73, dt = 1 / 60; let plan = null, pause = 0.4;
  while (!w.over && w.t < 1500) {
    if (!plan) { pause -= dt; if (pause <= 0) { let best = null; for (let c = 0; c < 3; c++) { const g = w.guests[c]; if (g && !w.cols[c].length && (!best || g.left < best.left)) best = { c, left: g.left, want: g.want, id: g.id }; } if (best && best.left > 2) plan = { ...best, todo: [...recipe(best.want, things, err > 0.07)], until: 0, gap: 0 }; } }
    if (plan) {
      if (w.guests[plan.c]?.id !== plan.id) { w.press(false); plan = null; pause = think; }
      else if (w.col !== plan.c) w.go(plan.c);
      else if (w.jump <= 0) {
        if (w.blow >= 0) { if (!plan.until) plan.until = Math.max(0.08, hold(plan.todo[0], things) + (plan.todo[0] === 1 ? Math.min(0, bell() * err) : bell() * err)); if (w.blow >= plan.until) { const s = w.size, was = plan.todo.shift(); w.press(false); plan.until = 0; plan.gap = 0.04 + rnd() * err; if (s !== was && plan.todo.length > 1) plan.todo = plan.todo.slice(-1); if (!plan.todo.length) { plan = null; pause = think; } } }
        else { plan.gap -= dt; if (plan.gap <= 0) w.press(true); }
      }
    }
    w.step(dt);
  }
  return w;
}
const HANDS = [[0.05, 0.2], [0.085, 0.45], [0.13, 0.75]], had = (n) => (n >= 3 ? TUBE : 0) | (n >= 5 ? FEET : 0) | (n >= 7 ? LEAF : 0) | (n >= 10 ? BELLY : 0);
if (N) {
  PLACES.forEach((p, n) => { const f = (things) => HANDS.map((h) => { let ok = 0, up = 0; for (let k = 0; k < N; k++) { const w = play(p, things, h, 100 + k); up += w.lifted; if (w.drifted <= p.guests - p.need) ok++; } return `${String(Math.round(ok / N * 100)).padStart(3)}% ${(up / N).toFixed(1)}`; }).join('  '); console.log(String(n + 1).padStart(2), `${p.need}/${p.guests}`.padEnd(6), f(had(n)), ' | bare', f(0)); });
  console.log('long night', HANDS.map((h) => { const l = []; for (let k = 0; k < 41; k++) l.push(play(null, 15, h, 900 + k)); l.sort((a, b) => a.lifted - b.lifted); return `${l[20].lifted} (${(l[20].t / 60).toFixed(1)} min)`; }).join('  '));
}
console.log(bad ? bad + ' wrong' : 'the water is right');
