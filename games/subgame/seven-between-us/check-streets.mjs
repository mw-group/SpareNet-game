// Plays the streets without a screen.  node check-streets.mjs [runs] [first] [last] [who]   |   node check-streets.mjs whole [runs]   |   node check-streets.mjs fair [runs]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), { TOWNS } = await import('./towns.ts');
/** aim error in degrees, seconds until something new is noticed, how often a danger is noticed at all, pause between shots. `hoard`: fills the pockets and never shoots. */
export const WHO = { good: { err: 4, late: 0.14, sees: 0.93, pause: 0.12 }, plain: { err: 8, late: 0.22, sees: 0.78, pause: 0.35 }, raw: { err: 13, late: 0.32, sees: 0.55, pause: 0.6 }, hoard: { err: 8, late: 0.22, sees: 0.78, pause: 0.35, hoard: true } };
const DT = 1 / 30;
export function fight(w, p, limit = 300) {
  let wait = 0, seen = new Map(), dull = 0, dead = 0, s = w.seed ^ 99; const rnd = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return (s >>> 8) / 2 ** 24; }, gs = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.73;
  while (!w.over && w.t < limit) {
    const me = w.me; let dx = 0, dy = 0; wait -= DT; w.events.length = 0;
    for (const c of w.corks) if ((c.st === 'fly' || c.st === 'crowd') && c.by !== 0) { if (!seen.has(c.id)) seen.set(c.id, rnd() < p.sees ? w.t + p.late : 1e9); if (w.t < seen.get(c.id)) continue; const d = Math.hypot(me.x - c.x, me.y - c.y), v = Math.hypot(c.vx, c.vy), side = ((me.x - c.x) * c.vy - (me.y - c.y) * c.vx) / v; if ((me.x - c.x) * c.vx + (me.y - c.y) * c.vy > 0 && Math.abs(side) < 0.7 && d / v < 0.3) { const k = Math.sign(side) || 1; dx = (c.vy / v) * k; dy = (-c.vx / v) * k; R.roll(w, dx, dy); } }
    const cap = R.pocketOf(w), t = R.target(w), free = w.corks.filter((c) => c.st === 'rest' || c.st === 'roll');
    if (t && me.held && wait <= 0 && !p.hoard && !R.guarded(w, t)) { const d = Math.hypot(t.x - me.x, t.y - me.y); if (d < 6.5 && R.shoot(w, Math.atan2(t.y - me.y, t.x - me.x) + (gs() * p.err * Math.PI) / 180)) wait = p.pause; }
    if (!dx && !dy) {
      let go = null; if (me.held < cap && free.length) { let least = 1e9; for (const c of free) { const d = Math.hypot(c.x - me.x, c.y - me.y), them = Math.min(9, ...w.men.map((m) => Math.hypot(c.x - m.x, c.y - m.y))), k = d + Math.max(0, d - them) * 0.4; if (k < least) { least = k; go = [c.x, c.y]; } } }
      const train = w.rails.length && w.train < 2.2 && w.train > -2;
      if (!go && w.men.length) { const m = t ?? w.men[0], d = Math.hypot(m.x - me.x, m.y - me.y); if (m.kind === 'parasol' && d < 6) { const a = Math.atan2(me.y - m.y, me.x - m.x) + 0.9; go = [Math.max(0.5, Math.min(15.5, m.x + Math.cos(a) * 3)), Math.max(0.5, Math.min(9.5, m.y + Math.sin(a) * 3))]; } else if (!t || d > 4.5) go = [m.x, m.y]; }
      if (go) { [dx, dy] = R.lead(w, me.x, me.y, go[0], go[1]); if (train && w.rails.includes(Math.floor(me.y + dy * 0.8))) dx = dy = 0; } if (train && w.rails.includes(Math.floor(me.y))) { dx = 0; dy = me.y < 5 ? -1 : 1; }
      if (w.noPick && go && me.held < cap && me.rest <= 0 && Math.hypot(go[0] - me.x, go[1] - me.y) < 2.6) R.roll(w, go[0] - me.x, go[1] - me.y);
      const near = w.men.find((m) => Math.hypot(m.x - me.x, m.y - me.y) < 1.2); if (near && !go) { dx = me.x - near.x; dy = me.y - near.y; }
    }
    R.step(w, DT, dx, dy); if (R.count(w) !== w.n) throw new Error(`corks ${R.count(w)} of ${w.n} in town ${w.town + 1} street ${w.street + 1}`);
    dull = w.events.some((e) => e.what === 'pop' || e.what === 'pick') ? 0 : dull + DT; dead = Math.max(dead, dull);
  }
  return { won: w.over === 'won', t: w.t, down: w.down, lost: w.lostHats, left: w.me.hats, dead, caught: w.caught };
}
export function whole(who, seed) {
  const gear = { ...R.NO_GEAR }, per = []; let money = 0, min = 0, again = 0, paid = 0;
  for (let i = 0; i < 14; i++) {
    let hats = R.hatsOf(gear), bad = 0, close = 0, lost = 0; const t0 = min;
    for (let k = 0; k < 3; k++) for (let n = 0; ; n++) {
      for (;;) { const c = R.PARTS.filter((p) => i >= p.from && gear[p.id] < p.prices.length).map((p) => [p.prices[gear[p.id]], p.id]).sort((a, b) => a[0] - b[0])[0]; if (!c || c[0] > money) break; money -= c[0]; paid += c[0]; gear[c[1]]++; if (c[1] === 'band') hats++; }
      const r = fight(R.openStreet(i, k, { ...gear }, Math.min(hats, R.hatsOf(gear)), seed * 991 + i * 37 + k * 7 + n * 131), WHO[who]); min += r.t / 60 + 0.12; money += r.down + (r.won ? R.streetPay(i) + (k === 2 ? 30 : 0) : 0); lost += r.lost;
      if (r.won) { hats = Math.min(R.hatsOf(gear), r.left + 1); if (r.left === 1) close = 1; break; } bad++; hats = R.hatsOf(gear); if (n > 40) break;
    }
    again += bad; per.push({ bad, close, min: min - t0, lost });
  }
  return { min, again, paid, per };
}
if (process.argv[1].endsWith('check-streets.mjs')) {
  const a = process.argv.slice(2), avg = (l, f) => l.reduce((x, y) => x + f(y), 0) / l.length;
  if (a[0] === 'whole') for (const who of a[2] ? [a[2]] : ['good', 'plain', 'raw']) { const N = +(a[1] ?? 10), r = Array.from({ length: N }, (_, i) => whole(who, i + 1)); console.log(who, `min ${avg(r, (x) => x.min).toFixed(0)} again ${avg(r, (x) => x.again).toFixed(1)} paid ${avg(r, (x) => x.paid).toFixed(0)}`); for (const [n, k] of [['again', 'bad'], ['close', 'close'], ['min  ', 'min'], ['lost ', 'lost']]) console.log('  ' + n, TOWNS.map((_, i) => avg(r, (x) => x.per[i][k]).toFixed(1)).join(' ')); }
  else if (a[0] === 'fair') for (const who of ['good', 'plain', 'raw']) { const r = Array.from({ length: +(a[1] ?? 10) }, (_, i) => fight(R.openFair({ band: 3, shoes: 3, roll: 3, pocket: 2, ricochet: 2 }, i + 3), WHO[who], 1500)); console.log('fair', who, 'hats', avg(r, (x) => x.down).toFixed(0), 'min', (avg(r, (x) => x.t) / 60).toFixed(1)); for (const odd of ['three', 'five', 'quick', 'catch']) { const q = Array.from({ length: 10 }, (_, i) => fight(R.openFair({ band: 2, shoes: 2, roll: 2, pocket: 1, ricochet: 1 }, i + 3, odd), WHO[who])); console.log('  ', odd, 'won', q.filter((x) => x.won).length, 't', avg(q, (x) => x.t).toFixed(0)); } }
  else { const N = +(a[0] ?? 10); for (let i = +(a[1] ?? 1) - 1; i < +(a[2] ?? 14); i++) for (const who of a[3] ? [a[3]] : ['good', 'plain', 'raw']) { const l = []; for (let k = 0; k < 3; k++) { const third = Math.min(3, Math.floor(i / 3)), r = Array.from({ length: N }, (_, s) => fight(R.openStreet(i, k, { band: third, shoes: Math.min(3, i >> 2), roll: Math.min(3, i >> 2), pocket: i > 4 ? 1 : 0, ricochet: i > 7 ? 1 : 0 }, 4 + third, s * 13 + 5), WHO[who])); l.push(`${r.filter((x) => x.won).length}/${N} ${avg(r, (x) => x.t).toFixed(0)}s lost ${avg(r, (x) => x.lost).toFixed(1)} dull ${Math.max(...r.map((x) => x.dead)).toFixed(0)}`); } console.log(i + 1, who, l.join(' | ')); } }
}
