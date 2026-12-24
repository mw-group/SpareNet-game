// node --experimental-transform-types check.mjs [walks] : is the sky right, and can everybody deliver the letters?
import { registerHooks } from 'node:module';
registerHooks({ resolve: (n, c, next) => next(/^\.\/\w+$/.test(n) ? n + '.ts' : n, c) });
const S = await import('./sky.ts'), walks = Number(process.argv[2] ?? 300); let wrong = 0;
const same = (what, a, b, slack = 0.001) => { if (Math.abs(a - b) > slack) { wrong++; console.log('WRONG', what, a, b); } };
// Worked out by hand: light, off, hour.
for (const [l, o, h] of [[180, 0, 0], [180, -10, 23 + 1 / 3], [180, 10, 2 / 3], [180, -90, 18], [180, 90, 6], [180, 45, 3], [180, -30, 22], [90, 0, 18], [90, 15, 19], [90, 90, 0], [90, 45, 21], [90, 60, 22], [270, 0, 6], [270, -90, 0], [270, -45, 3], [270, -15, 5], [270, -60, 2], [45, 60, 19], [45, 90, 21], [315, -60, 5], [315, -90, 3], [135, 0, 21], [225, 0, 3], [0, 0, 12]]) { same(`hour ${l} ${o}`, S.hour(l, o), h); same(`place ${l} ${o}`, S.place(l, h), o); }
same('half', S.lit(90), 0.5); same('full', S.lit(180), 1);
// Real moons (published times, UT): new, first quarter, full, last quarter.
for (const [d, l] of [['2024-01-11T11:57Z', 0], ['2024-01-18T03:53Z', 90], ['2024-01-25T17:54Z', 180], ['2024-02-02T23:18Z', 270], ['2025-03-14T06:55Z', 180], ['2025-03-29T10:58Z', 0], ['2025-09-07T18:09Z', 180], ['2026-01-03T10:03Z', 180], ['2026-08-12T17:37Z', 0], ['2026-08-28T04:18Z', 180]]) { const v = S.lightOn(Date.parse(d)); same('moon of ' + d, Math.min(Math.abs(v - l), 360 - Math.abs(v - l)), 0, 1.6); }
for (let n = 0; n < 18; n++) for (let k = 0; k < 40; k++) for (const s of S.stops(n, k)) { const h = S.hour(s.light, s.off); if (!(h > 17.5 || h < 6.5)) { wrong++; console.log('WRONG by day', n, k, s); } }

const gauss = (r) => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(6.2832 * r());
const EASY = [90, 180, 270];
/** Error of one answer in minutes. The eye is off in how far the moon stands and in how much of it is lit. */
function miss(p, s, own, r) { const far = p.off * (own.includes('fists') ? 0.6 : 1) * (s.off === 0 ? 0.25 : 1), l = p.light * (own.includes('fine') ? 0.36 : own.includes('card') ? 0.5 : 1) * (EASY.includes(s.light) ? 0.45 : 1); return 4 * (gauss(r) * far + gauss(r) * l); }
function letter(p, n, night, own, r, bare) {
  const slack = bare ? S.BARE.slack : S.LETTERS[n].slack; let hit = 0, close = 0, book = own.includes('book');
  for (const s of S.stops(n, night, bare)) { let e = miss(p, s, own, r); if (Math.abs(e) > slack && book) { book = false; e -= Math.sign(e) * slack * 1.4; } if (Math.abs(e) <= slack) hit++; if (Math.abs(e) <= 10) close++; }
  return { ok: hit >= 2, gold: close === 3 };
}
const P = { weak: { off: 16, light: 20, m: 3.7 }, usual: { off: 9, light: 11, m: 3.2 }, good: { off: 5, light: 6, m: 2.8 } };
for (const [name, p] of Object.entries(P)) {
  const tries = Array(18).fill(0), had = {}; let all = 0, min = 0, gold = 0, bare = 0, bn = 0;
  for (let w = 0; w < walks; w++) {
    const r = S.rng(w * 7 + 3), own = []; let coins = 0;
    for (let n = 0; n < 18; n++) for (let k = 0; k < 60; k++) { tries[n]++; all++; min += p.m; const e = letter(p, n, k, own, r); coins += S.pay(n, e.ok); if (e.gold) gold++; const t = S.TOOLS[own.length]; if (t && coins >= S.PRICES[t]) { coins -= S.PRICES[t]; own.push(t); (had[t] ??= []).push(n + 1); } if (e.ok) break; }
    for (let k = 0; k < 20; k++) { bn++; if (letter(p, k % 18, k, [], r, true).ok) bare++; }
  }
  console.log(name, 'walks', (all / walks).toFixed(1), 'hours', (min / walks / 60).toFixed(1), 'gold', (gold / walks).toFixed(1), 'empty-handed', (bare / bn * 100).toFixed(0) + '%', 'tools at', Object.entries(had).map(([t, l]) => t + ' ' + (l.reduce((a, b) => a + b, 0) / l.length).toFixed(0)).join(', '));
  console.log('  tries', tries.map((t) => (t / walks).toFixed(1)).join(' '));
}
console.log(wrong ? wrong + ' WRONG' : 'the sky is right');
