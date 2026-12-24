// node check.mjs: made-up ringers of three sorts and one who only hammers on the rope.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Tower, BELLS } = await import('./bells.ts'); const { DAYS, visitor, crowd } = await import('./days.ts');
const gauss = () => { let s = 0; for (let i = 0; i < 6; i++) s += Math.random(); return (s - 3) * 1.41; };
/** One call. `slow`: whether the slow bell is fed first. */
export function call(t, set, p, limit, count) {
  const start = t.time; let next = null, cool = 0;
  if (p.hammer) { let k = 0; while (t.time < limit) { if ((k += 0.01) >= p.hammer) { k = 0; t.pull(); count.n++; } t.step(0.01); if (t.together(set, start)) return true; } return false; }
  // Listens to all wanted bells at once: whoever is lower counts for more. A pull comes when the sum is just past its best.
  let was = -9; const goal = p.fast ? set.map((i, k) => 1.12 + (set.length - k) * 0.03) : set.map((i, k) => 1.12 + k * 0.05);
  while (t.time < limit) {
    if (next !== null && t.time >= next) { t.pull(); count.n++; next = null; cool = t.time + 0.18; was = -9; }
    if (next === null && t.time > cool) {
      let s = 0, all = 0; set.forEach((i, k) => { const g = Math.max(0.12, goal[k] - t.bells[i].high) * (p.fast ? 1 : 0.6 + 0.4 * k); s += g * t.bells[i].way; all += g; });
      for (const i of t.doves) if (t.bells[i].high > 0.4 && t.bells[i].way > 0.2) s -= all;
      s /= all; if (s < was && was > p.sure) { next = t.time + Math.max(0, gauss() * p.miss); was = -9; } else was = s;
    }
    t.step(0.01); if (t.together(set, start)) return true;
  }
  return false;
}
function day(d, p) {
  const t = new Tower(), count = { n: 0 }; t.bells[2].v = 0.35; if (d.wait) t.step(d.wait);
  for (let i = 0; i < d.calls.length; i++) {
    t.doves.clear(); const dove = d.doves?.[i]; if (dove != null) { if (t.bells[dove].high > 0.5) { t.held = true; while (t.bells[dove].high > 0.2) t.step(0.02); t.held = false; } t.doves.add(dove); }
    if (!call(t, d.calls[i], p, d.seconds, count)) return { t: Infinity, n: count.n }; if (d.snow) { t.held = true; t.step(0.8); t.held = false; } t.step(0.6);
  }
  return { t: t.time, n: count.n };
}
const RINGERS = { good: { miss: 0.02, sure: 0.45 }, plain: { miss: 0.07, sure: 0.35 }, new: { miss: 0.13, sure: 0.25 }, fastFirst: { miss: 0.07, sure: 0.35, fast: true }, hammer25: { hammer: 0.25 }, hammer4: { hammer: 0.4 } };
const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1], runs = 60; let bad = 0;
DAYS.forEach((d, i) => {
  const line = Object.entries(RINGERS).map(([n, p]) => { const r = Array.from({ length: runs }, () => day(d, p)), won = r.filter((q) => q.t < d.seconds); if (n === 'plain' && won.length < runs * 0.4) bad++; return `${n} ${Math.round((won.length / runs) * 100)}%${won.length ? ' ' + Math.round(med(won.map((q) => q.t))) + 's ' + med(won.map((q) => q.n)) : ''}`; });
  console.log(`${i + 1}`.padStart(2), `${d.seconds}s ${d.pulls}`.padEnd(9), line.join(' | '));
});
// The long day: always the board that will leave first.
for (const [name, p] of Object.entries(RINGERS)) { const got = [], sec = []; for (let r = 0; r < 40; r++) { const t = new Tower(); let n = 0, lost = 0, came = 0, q = []; const count = { n: 0 }, fill = () => { while (q.length < crowd(came)) { const v = visitor(came++, Math.random); q.push({ set: v.set, end: t.time + v.wait }); } }; fill(); while (lost < 3 && t.time < 1500) { q.sort((a, b) => a.end - b.end); const v = q[0], ok = call(t, v.set, p, v.end, count); q.shift(); if (ok) n++; else lost++; q = q.filter((u) => { if (u.end < t.time) { lost++; return false; } return true; }); fill(); } got.push(n); sec.push(t.time); } console.log('long day', name, med(got), 'most', Math.max(...got), Math.round(med(sec)) + 's'); }
// All five at once: can it be done at all?
for (const [name, p] of Object.entries(RINGERS).slice(0, 3)) { const r = Array.from({ length: 20 }, () => { const t = new Tower(); return call(t, [0, 1, 2, 3, 4], p, 300, { n: 0 }) ? t.time : Infinity; }); console.log('all five', name, r.filter((q) => q < 300).length + '/20', Math.round(med(r))); }
if (bad) { console.log('too hard:', bad); process.exit(1); }
