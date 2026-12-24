// Checks the rivers and walks them with three kinds of people. node --experimental-transform-types check.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (n, c, next) => next(/^\.\/\w+$/.test(n) ? n + '.ts' : n, c) });
const { RIVERS, Walk, START, choices, land, ways, paved, daily, DAILY, PRICE, LILY } = await import('./river.ts');
let bad = 0; const wrong = (s) => { bad++; console.log('WRONG', s); };
const TABLE = '96/99/100 96/100/100 90/98/100 79/97/100 72/96/100 66/85/100 67/95/100 60/85/96 52/86/100 54/87/100 47/66/94 43/77/100 42/71/84 39/66/100 18/61/88 18/64/97 30/58/96 27/51/69 22/47/99 24/41/74 18/50/66 14/46/81 9/40/99 8/39/97'.split(' ');
if (RIVERS.length !== 24) wrong('there are ' + RIVERS.length + ' rivers');
RIVERS.forEach((r, i) => { if (/[^#o=.]/.test(r.cells)) wrong('river ' + (i + 1) + ' has a strange cell'); if (ways(r)(START) === Infinity) wrong('no way through river ' + (i + 1)); });
// The rules by hand.
{ const r = { cells: '##=#.o..##', most: 4 }; const eq = (a, b, s) => { if (JSON.stringify(a) !== JSON.stringify(b)) wrong(s + ': ' + JSON.stringify(a)); };
  eq(choices(r, { at: 0, len: 2 }), [1, 2, 3], 'first step'); eq(choices(r, { at: 2, len: 2 }), [2], 'moss'); eq(choices(r, { at: 1, len: 1 }), [1, 2], 'shortest'); eq(choices(r, { at: 1, len: 4 }), [3, 4], 'longest');
  eq(land(r, 4, 2), 'wet', 'water'); eq(land(r, 5, 3), 'stand', 'lily, three'); eq(land(r, 5, 4), 'sink', 'lily, four'); eq(land(r, 10, 1), 'across', 'bank'); }
// Three kinds of people: how far they look, how often the thumb is wrong.
const PEOPLE = { weak: [2, 0.05], usual: [3, 0.022], good: [5, 0.008] };
// How many steps ahead somebody can still see a way (at most `deep`); of the steps that look equally good he takes any.
const reach = (r, s, deep) => { if (!deep) return 0; let n = 0; for (const k of choices(r, s)) { const w = land(r, s.at + k, k); if (w === 'across') return deep; if (w === 'stand') n = Math.max(n, 1 + reach(r, { at: s.at + k, len: k }, deep - 1)); if (n === deep) return n; } return n; };
const memo = new Map(); const pick = (r, s, deep) => { const key = r.cells + s.at + ',' + s.len + ',' + deep; let m = memo.get(key); if (!m) { let b = -1; m = []; for (const k of choices(r, s)) { const w = land(r, s.at + k, k), v = w === 'across' ? deep : w === 'stand' ? 1 + reach(r, { at: s.at + k, len: k }, deep - 1) : 0; if (v > b) { b = v; m = []; } if (v === b) m.push(k); } memo.set(key, m); } return m[Math.floor(Math.random() * m.length)]; };
function walk(r, [deep, slip]) { const w = new Walk(r); for (;;) { const o = w.options(); let k = pick(r, w.now, deep); if (Math.random() < slip) k = o[Math.floor(Math.random() * o.length)]; const l = w.step(k); if (l === 'across') return { ok: true, w }; if (l !== 'stand') { if (w.lost) return { ok: false, w }; w.again(); } } }
const N = 500, rows = RIVERS.map((r, i) => Object.values(PEOPLE).map((p) => { let n = 0; for (let k = 0; k < N; k++) if (walk(r, p).ok) n++; return Math.round((n / N) * 100); }));
rows.forEach((v, i) => console.log(String(i + 1).padStart(2), String(RIVERS[i].cells.length).padStart(4), 'shortest', String(ways(RIVERS[i])(START)).padStart(3), 'seconds', Math.round(ways(RIVERS[i])(START) * 0.62), ' now', v.join('/').padEnd(12), 'paper', TABLE[i]));
// The whole way: a stone wherever he fell, or never.
for (const [name, p] of Object.entries(PEOPLE)) for (const stones of [false, true]) { let stuck = 0, walks = 0, sec = 0, laid = 0, most = 0; const G = 60; for (let g = 0; g < G; g++) { let pebbles = 0; for (const r0 of RIVERS) { let own = [], n = 0; for (;;) { const { ok, w } = walk(paved(r0, own), p); walks++; n++; pebbles++; sec += w.steps * 0.62 + 6 + w.falls * 2.5; if (ok) break; if (stones) for (const s of w.spots) if (pebbles >= PRICE && w.helps(s)) { pebbles -= PRICE; own.push(s.at); laid++; } if (n > 200) { stuck++; break; } } most = Math.max(most, n); } } console.log(name.padEnd(6), stones ? 'with stones' : 'without    ', 'walks', (walks / G).toFixed(0), 'minutes', (sec / G / 60).toFixed(0), 'laid', (laid / G).toFixed(0), 'worst river', most, stuck ? 'STUCK ' + stuck : ''); }
// Dry feet: no fall, no own stone. How many walks for all twenty-four, coming back with the river known better (one step deeper, half the slips)?
for (const [name, [d, s]] of Object.entries(PEOPLE)) { const t = RIVERS.map((r) => { let n = 0; for (let k = 0; k < 400; k++) { const x = walk(r, [d + 1, s / 2]); if (x.ok && !x.w.falls) n++; } return n / 400; }); console.log(name.padEnd(6), 'dry feet: walks for one sign, by river', t.map((v) => (v ? Math.round(1 / v) : '-')).join(' ')); }
// The daily river.
{ let len = 0, st = 0; const D = 150, days = []; for (let i = 0; i < D; i++) { const r = daily(20270101 + i); if (ways(r)(START) === Infinity) wrong('no way on day ' + i); len += r.cells.length; st += [...r.cells].filter((c) => c !== '.').length; days.push(r); } console.log('daily: width', Math.round(len / D), 'full', Math.round((st / len) * 100) + '%');
  for (const [name, p] of Object.entries(PEOPLE)) { let one = 0, all = 0; for (const r of days) { let own = []; for (let k = 0; k < DAILY.walks; k++) { const { ok, w } = walk(paved(r, own), p); if (ok) { if (!k) one++; all++; break; } for (const s of w.spots) if (own.length < DAILY.stones && w.helps(s)) own.push(s.at); } } console.log('  ', name, 'first walk', Math.round((one / D) * 100) + '%', 'in four walks', Math.round((all / D) * 100) + '%'); } }
console.log(bad ? bad + ' WRONG' : 'the rivers are right');
