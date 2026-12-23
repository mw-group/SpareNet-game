// Shows flights: do strokes land where they should, how long does the other side have, does the same stroke end the same.
import { fly, shoot, spot, TABLE } from './ball.ts';
const show = (name, from, s, serve) => { const b = shoot(from, 0, s, undefined, serve), p = fly(b, 0, serve), q = p.land && spot(p, p.best), l = p.land && spot(p, p.last);
  console.log(name.padEnd(22), p.land ? `lands ${p.land.x.toFixed(2)} ${p.land.z.toFixed(2)} at ${p.land.t.toFixed(2)} s, best ${p.best.toFixed(2)} (${(p.best - p.land.t).toFixed(2)} later) at z ${q.z.toFixed(2)} h ${(q.y - TABLE).toFixed(2)}, until ${p.last.toFixed(2)} z ${l.z.toFixed(2)}` : 'NOT GOOD ' + p.marks.map((m) => m.kind + m.z.toFixed(2)).join(' '), 'speed', Math.hypot(b.vx, b.vy, b.vz).toFixed(1)); return p; };
const mid = { x: 0.2, y: 1.05, z: -1.9 }, high = { x: 0, y: 1.35, z: -1.7 }, low = { x: -0.4, y: 0.75, z: -2.2 };
const n = { aim: 0, deep: 0.75, pace: 0.35, top: 0.35, side: 0 };
show('rally', mid, n); show('soft', mid, { ...n, pace: 0 }); show('hard', mid, { ...n, pace: 1, top: 0.6 }); show('loop', low, { ...n, pace: 0.6, top: 1 });
show('smash', high, { ...n, pace: 1, top: 0.1 }); show('chop', low, { ...n, pace: 0.2, top: -1 }); show('drop', mid, { ...n, deep: 0, pace: 0.1, top: -0.6 }); show('curve', mid, { ...n, side: 1, aim: 0.8 }); show('corner', mid, { ...n, aim: -1, deep: 0.9, pace: 0.8 });
const sv = { x: 0.3, y: 1.0, z: -1.6 };
show('serve', sv, n, true); show('serve fast', sv, { ...n, pace: 1, deep: 1 }, true); show('serve short back', sv, { ...n, pace: 0.1, deep: 0.1, top: -1 }, true); show('serve side', sv, { ...n, side: 1, aim: -0.9 }, true);
// Every wish must be good when the hand is not off.
let bad = 0, all = 0, t0 = Date.now(), min = 9;
for (const serve of [false, true]) for (let aim = -1; aim <= 1; aim += 0.5) for (let deep = 0; deep <= 1; deep += 0.25) for (let pace = 0; pace <= 1; pace += 0.25) for (let top = -1; top <= 1; top += 0.5) for (const side of [-1, 0, 1]) for (const from of serve ? [sv] : [mid, high, low]) for (const who of [0, 1]) {
  const f = who ? { x: -from.x, y: from.y, z: -from.z } : from, p = fly(shoot(f, who, { aim, deep, pace, top, side }, undefined, serve), who, serve); all++;
  if (!p.land) { if (bad++ < 5) console.log('bad', serve, aim, deep, pace, top, side, from.y, who, p.marks.map((m) => m.kind + m.x.toFixed(2) + ',' + m.z.toFixed(2)).join(' ')); } else min = Math.min(min, p.last - p.land.t); }
console.log(`${bad} of ${all} not good, shortest time to answer after the bounce ${min.toFixed(2)} s, ${((Date.now() - t0) / all).toFixed(2)} ms each`);
