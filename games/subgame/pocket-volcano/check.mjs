// node --experimental-transform-types check.mjs [runs] : three kinds of players fill both islands; then the twenty lines are tried.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
const R = await import('./rules.ts'), { START, DEEPER, GUESTS, WANTS, CELLS } = R, runs = +(process.argv[2] ?? 15), only = process.env.WHO?.split(',');
let S = 1; const rnd = () => ((S = (S * 1664525 + 1013904223) >>> 0) / 4294967296), sizes = [2, 4, 6, 8, 10, 12, 16, 20, 24, 25, 28, 31, 34, 37, 40], med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1];
const sea = (s, t) => { for (let k = Math.floor(s.t / 30); k < Math.floor(t / 30); k++) for (const q of [0, 1]) { const i = R.bite(s.l[q], q, s.at); if (i >= 0) s.l[q][i]--; } s.t = t; };
const seat = (s) => { const r = R.settle(s.l, s.who, s.next, s.at); s.at = r.homes; s.came = r.came; return s; };
const copy = (s) => ({ ...s, l: R.copy(s.l), at: [...s.at], who: s.who });
const let_ = (s, q, p) => { const n = copy(s); n.l[q] = R.erupt(n.l[q], p).land; sea(n, s.t + p); n.m = 'e'; return n; };
const carry = (s, q, i, to) => { if (!R.canCarry(s.l[q], i, to)) return null; const n = copy(s); n.l[q][i]--; n.l[q][to]++; sea(n, s.t + 10); n.m = 'c'; return n; };
const some = (s) => { let c = 0; for (const g of [...s.who, s.next]) { const n = R.homes(s.l, g).length; c += Math.min(n, 1) + Math.min(n, 3) * 0.1; } return c; };
function person(p, seed, base, order) {
  S = (seed * 2654435761) >>> 0; for (let i = 0; i < 5; i++) rnd(); let s = { l: [[...base], [...base]], who: [], next: -1, at: Array(GUESTS).fill(-1), t: 0 }, n = 0; const when = [];
  for (const g of order) { s.next = g; seat(s); let tries = 0;
    while (!s.came) {
      if (++tries > 400) return when; let beam = [s], top = null, tv = -1e9;
      for (let d = 0; d < p.d; d++) { const nx = []; for (const b of beam) for (let q = 0; q < p.n; q++) { const sd = rnd() < 0.5 ? 0 : 1; let m; if (rnd() < 0.4) { const i = Math.floor(rnd() * 13), to = i && rnd() < 0.5 ? i - 1 : i + 1; m = carry(b, sd, i, to); if (!m) continue; m.how = [1, sd, i, to]; } else { const z = sizes[Math.floor(rnd() * sizes.length)]; m = let_(b, sd, z); m.how = [0, sd, z]; } m.first = b.first ?? m.how; if (d === 0) m.first = m.how; const ok = p.fast ? some(m) >= 0 && R.homes(m.l, g).length > 0 : 1; if (ok) seat(m); else m.came = false; m.v = (m.came ? 100 : 0) + some(m) * 10 - (m.t - s.t) * 0.04 + rnd() * 2; nx.push(m); } nx.sort((a, b) => b.v - a.v); beam = nx.slice(0, p.w); if (beam[0].v > tv) { tv = beam[0].v; top = beam[0]; } }
      const f = top.first, t = s; s = f[0] ? carry(t, f[1], f[2], f[3]) : let_(t, f[1], f[2]); s.first = undefined; seat(s); n++;
    }
    s.who = [...s.who, g]; when.push([s.t, n, Math.max(...s.l[0], ...s.l[1]), s.who.filter((x) => s.at[x] < 0).length]);
  }
  when.end = s; return when;
}
const all = [...Array(GUESTS).keys()];
for (const [name, p] of [['good', { n: 24, w: 8, d: 3 }], ['usual', { n: 14, w: 3, d: 2 }], ['new', { n: 14, w: 2, d: 1 }]]) for (const [isle, base] of [['first', START], ['second', DEEPER]]) {
  if (only && !only.includes(name)) continue; const r = []; for (let i = 1; i <= runs; i++) r.push(person({ ...p, fast: true }, i, base, all)); const f = r.filter((q) => q.length === GUESTS), k = (j) => med(f.map((q) => q[13][j]));
  console.log(name, isle, 'filled', f.length, '/', runs, f.length ? `minutes ${k(0)} moves ${k(1)} peak ${k(2)} max ${Math.max(...f.map((q) => q[13][2]))} on the boat ${k(3)}` : '', '| each', all.map((g) => { const x = r.filter((q) => q.length > g); return x.length ? med(x.map((q) => q[g][0])) : '-'; }).join(' '));
}
const { LINES } = await import('./lines.ts'); let bad = 0; for (const l of LINES) { let h = [...START]; for (const p of l.way) h = R.erupt(h, p).land; if (h.join() !== l.goal.join()) { bad++; console.log('LINE WRONG', l); } } console.log('lines', LINES.length, bad ? bad + ' WRONG' : 'all can be made');
