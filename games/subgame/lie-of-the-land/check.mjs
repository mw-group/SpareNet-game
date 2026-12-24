// node check.mjs [games] : proves the rain on small lands worked out by hand, then lets three kinds of players lay land
// after land: what they reach on every order, how long the whole way takes, and how often each stamp turns up.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const L = await import('./land.ts'), { near, may, fits, tally, rng, shuffled, DECK, ORDERS, begin, seats, stamps, pay, PRICES, STAMPS, HOUSES } = L;
let bad = 0; const is = (what, a, b) => { if (JSON.stringify(a) !== JSON.stringify(b)) { bad++; console.log('WRONG', what, a, 'should be', b); } };
const land = (t) => t.trim().split(/\s+/).map((c) => (c === '.' ? -1 : c === '#' ? -2 : +c));

// ───────── By hand ─────────
{
  const slope = tally(land('5 4 3 2 1 0  5 4 3 2 1 0  5 4 3 2 1 0  5 4 3 2 1 0  5 4 3 2 1 0  5 4 3 2 1 0')); is('six straight streams', [slope.river.length, slope.total], [4, 12]);
  const bowl = tally(land('3 3 3 3 3 3  3 2 2 2 2 3  3 2 1 1 2 3  3 2 1 1 2 3  3 2 2 2 2 3  3 3 3 3 3 3')); is('a bowl holds everything', [bowl.lakes.map((l) => l.length), bowl.flow.water.filter((_, i) => bowl.flow.lake[i] >= 0).reduce((a, b) => a + b)], [[4], 36]);
  const one = tally(land('5 4 4 . . .  4 . . . . .  . . . . . .  . . . . . .  . . . . . .  . . . . . .')); is('one spring, thirty two holes', [one.springs, one.holes], [[0], 32]);
  const flat = tally(land('2 2 2 2 2 2  2 2 2 2 2 2  2 2 2 2 2 2  2 2 2 2 2 2  2 2 2 2 2 2  2 2 2 2 2 2')); is('a flat land drains over the edge', [flat.lakes.length, flat.river.length], [0, 1]);
  const wall = tally(land('3 3 3 3 3 3  2 2 2 2 2 2  # # # # # 1  1 1 1 1 1 1  1 1 1 1 1 1  1 1 1 1 1 0')); is('water goes round the wall', wall.flow.to[8], 9);
}

// ───────── Three players ─────────
const KIND = { weak: { see: 0.45, count: 0, care: 0.4 }, average: { see: 0.7, count: 0.5, care: 0.8 }, good: { see: 1, count: 0.5, care: 1 } };
const TIGHT = [2, 1.15, 0.6, 0.22, 0.08, 0.02, 0];
function lay(o, kind, own, r, next = 2) {
  const b = begin(o), k = KIND[kind], deck = shuffled(o.deck ?? DECK, r), shown = own.has('tray') ? 4 : 3, up = deck.splice(0, shown); let cuts = own.has('shovel') ? 2 : 0;
  const value = (h, i) => {
    b[i] = h; let v = k.count ? tally(b, o).total * k.count + 36 : 0;
    for (const j of near[i]) if (j >= 0 && b[j] === -1) { const [f, t] = fits(b, j); v -= TIGHT[Math.max(0, t - f + 1)] * 2.4 * k.care; if (kind === 'good' && t >= f) for (const q of deck.slice(0, next)) if (q >= f && q <= t) v += 0.15; }
    let room = 0; for (const j of near[i]) if (j >= 0 && b[j] >= 0) room += 0.3; b[i] = -1; return v + room;
  };
  while (up.length) {
    let best = null, top = -1e9;
    for (const h of new Set(up)) for (let i = 0; i < 36; i++) if (may(b, i, h) && r() < k.see) { const v = value(h, i) + r() * 0.3; if (v > top) { top = v; best = [h, i, h]; } }
    if (!best && cuts) for (const h of new Set(up)) for (const d of [-1, 1]) for (let i = 0; i < 36; i++) if (h + d >= 0 && h + d < 6 && may(b, i, h + d)) { const v = value(h + d, i); if (v > top) { top = v; best = [h, i, h + d]; } }
    if (best) { b[best[1]] = best[2]; up.splice(up.indexOf(best[0]), 1); if (best[2] !== best[0]) cuts--; } else up.splice(Math.floor(r() * up.length), 1);
    if (deck.length) up.push(deck.shift());
  }
  const t = tally(b, o), homes = seats(b, t.flow, HOUSES.filter((h) => own.has(h)));
  // Nobody finds every best seat: the weak player gets two thirds of it, the average one most.
  const part = { weak: 0.65, average: 0.88, good: 0.97 }[kind];
  return { b, t, homes, total: t.total + Math.round(homes.total * part) };
}
const games = +(process.argv[2] ?? 150), mid = (l) => l.sort((a, b) => a - b)[l.length >> 1], ALL = Object.keys(PRICES);
const owned = (n) => { let coins = 0; const s = new Set(), list = [...ALL]; for (let i = 0; i < n; i++) { coins += pay(i) * 1.25; while (list.length && coins >= PRICES[list[0]]) { coins -= PRICES[list[0]]; s.add(list.shift()); } } return s; };
if (process.argv.includes('--orders')) for (const kind of Object.keys(KIND)) console.log(kind.padEnd(8), ORDERS.map((o, n) => { const r = rng(n * 77 + 5), own = owned(n), l = Array.from({ length: games }, () => lay(o, kind, own, r)); const ok = l.filter((g) => g.total >= o.goal).length / games; return `${n + 1}:${mid(l.map((g) => g.total))}/${o.goal} ${(ok * 100).toFixed(0)}%`; }).join('  '));
if (process.argv.includes('--way')) for (const kind of Object.keys(KIND)) {
  const time = { weak: 180, average: 170, good: 180 }[kind], runs = [], last = []; let marks = [];
  for (let q = 0; q < games / 5; q++) {
    const r = rng(q * 991 + 3), own = new Set(), list = [...ALL]; let coins = 0, lands = 0; const m = [];
    for (let n = 0; n < 20; n++) { for (let tries = 1; ; tries++) { lands++; const o = ORDERS[n], g = lay(o, kind, own, r), ok = g.total >= L.asked(n, tries - 1); coins += ok ? pay(n) : Math.floor(pay(n) / 2); while (list.length && coins >= PRICES[list[0]]) { coins -= PRICES[list[0]]; own.add(list.shift()); } if (ok || tries > 40) { if (n === 19) last.push(tries); break; } } m.push(lands); }
    runs.push(lands); marks.push(m);
  }
  const avg = (l) => l.reduce((a, b) => a + b, 0) / l.length;
  console.log(kind.padEnd(8), 'lands', avg(runs).toFixed(1), 'hours', ((avg(runs) * time) / 3600).toFixed(2), 'last order', avg(last).toFixed(1), 'tries; lands after order 5, 10, 15:', [4, 9, 14].map((n) => avg(marks.map((m) => m[n])).toFixed(1)).join(' '));
}
if (process.argv.includes('--stamps')) { const c = {}; const own = new Set(ALL); for (let q = 0; q < games * 4; q++) { const g = lay(ORDERS[q % 20], 'good', own, rng(q + 9)); for (const s of stamps(g.b, g.t, g.homes.at)) c[s] = (c[s] ?? 0) + 1; } console.log(STAMPS.map((s) => `${s} ${(((c[s] ?? 0) / games / 4) * 100).toFixed(1)}%`).join('  ')); }
console.log(bad ? bad + ' WRONG' : 'rain ok'); process.exit(bad ? 1 : 0);
