// Plays the twenty rooms with two hands of different skill. `node check.mjs [from to runs cols]`; no drawing.
import { begin, GOOD, helpFor, kitOf, MENDS, NEW, open, PEG, Peg, ROOMS, STEP, step, USUAL, weight } from './rules.ts';
export const rand = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export function play(n, a, b, seed, { goes = 1, without } = {}) {
  const h = helpFor(goes), have = MENDS.filter((m) => m.after <= n && m.id !== without).map((m) => m.id), w = open(kitOf(have, n, h.hearts), seed), r = rand(seed * 7 + 1), P = [new Peg(0, a, r), new Peg(1, b, r)]; let time = 0;
  for (let k = 0; k < 3; k++) { begin(w, ROOMS[n], k, h.fewer); while (!w.over && w.t < 200) step(w, [P[0].think(w, STEP), P[1].think(w, STEP)], () => {}); time += w.t; if (w.over !== 'won') return { won: false, time, k, stuck: !w.over }; }
  return { won: true, clean: !w.sat, time, both: w.both };
}
const rate = (n, a, b, runs, o) => { let v = 0, c = 0, t = 0, s = 0; for (let i = 0; i < runs; i++) { const r = play(n, a, b, 100 + i * 37 + n * 1009, o); v += r.won; c += !!r.clean; t += r.time; s += !!r.stuck; } return [Math.round(v / runs * 100), Math.round(c / runs * 100), Math.round(t / runs), s]; };
const goes = (n, a, b, runs) => { let sum = 0, most = 0; for (let i = 0; i < runs; i++) { let k = 1; while (k < 30 && !play(n, a, b, 9000 + i * 101 + k * 13 + n, { goes: k }).won) k++; sum += k; most = Math.max(most, k); } return (sum / runs).toFixed(1) + '/' + most; };
if (process.argv[1].endsWith('check.mjs')) {
  const [from = 1, to = 20, runs = 10, what = 'g'] = process.argv.slice(2);
  for (let n = +from - 1; n < +to; n++) {
    const R = +runs, g = rate(n, GOOD, GOOD, R), u = rate(n, USUAL, USUAL, R), v = rate(n, NEW, NEW, R); let t = `${n + 1} w${weight(n)} | ${g[0]} ${u[0]} ${v[0]} | time ${g[2]} ${u[2]} | clean ${g[1]} ${u[1]} | stuck ${g[3]}${u[3]}${v[3]}`;
    if (what.includes('g')) t += ` | goes new ${goes(n, NEW, NEW, R)} | new+peg ${rate(n, NEW, PEG, R)[0]} goes ${goes(n, NEW, PEG, R)} | usual+peg ${rate(n, USUAL, PEG, R)[0]}`;
    if (what.includes('d')) t += ` | plain ${rate(n, { ...GOOD, plain: true }, { ...GOOD, plain: true }, R)[0]} | stand ${rate(n, { ...GOOD, stand: true }, GOOD, R)[0]}`;
    if (what.includes('m')) t += ' | without ' + MENDS.filter((m) => m.after <= n).map((m) => m.id + ' ' + rate(n, USUAL, USUAL, R, { without: m.id })[0] + '/' + rate(n, NEW, NEW, R, { without: m.id })[0]).join(' ');
    console.log(t);
  }
}
