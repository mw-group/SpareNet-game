// Three shepherds run all twenty outings with the rules of the game.
// node --experimental-transform-types --no-warnings check-flock.mjs
import { COURSES, Hand, MOST, Trial, cost, limitOf, prize, weekly } from './rules.ts';
let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const KINDS = { good: [0.35, 6], usual: [0.6, 24], new: [0.9, 36] }, RUNS = Number(process.argv[2] ?? 12);
export function run(course, race, level, [every, off]) { const t = new Trial(course, race, level, [0, 0], rnd), h = new Hand(t, every, off, rnd); while (!t.over) { h.step(); t.step(1 / 20); } return t; }
let bad = 0;
for (const [name, k] of Object.entries(KINDS)) {
  if (process.argv[3] && process.argv[3] !== name) continue;
  const tries = [], mins = [], per = Array.from({ length: 20 }, () => []), wh = Array.from({ length: 20 }, () => []), wish = Array(10).fill(0); let stuck = 0, lv = 0;
  for (let r = 0; r < RUNS; r++) { let level = 0, tickets = 0, n = 0, sec = 0; for (let o = 0; o < 20; o++) { for (let q = 0; ; q++) { const t = run(COURSES[o >> 1], o % 2 === 1, level, k); n++; sec += t.t + 20; per[o].push(t.t / t.limit); wh[o].push(t.whistles); if (o % 2 && t.wish()) wish[o >> 1]++; tickets += prize(o, t.inTime); while (level < MOST && tickets >= cost(level)) { tickets -= cost(level); level++; } if (t.inTime) break; if (q > 11) { stuck++; break; } } } tries.push(n); mins.push(sec / 60); lv += level / RUNS; }
  const av = (a) => a.reduce((x, y) => x + y, 0) / a.length; console.log(`${name.padEnd(6)} outings ${av(tries).toFixed(1)} most ${Math.max(...tries)}, minutes ${av(mins).toFixed(0)}, level ${lv.toFixed(1)}, stuck ${stuck}`); console.log('   time/limit', per.map((a) => av(a).toFixed(2)).join(' ')); console.log('   whistles  ', wh.map((a) => av(a).toFixed(0)).join(' ')); console.log('   wishes by chance', wish.join(' ')); bad += stuck;
}
for (let w = 2900; w < 2912; w++) { const c = weekly(w), a = [run(c, false, 10, KINDS.good), run(c, false, 10, KINDS.usual)]; if (a.some((t) => t.over < 0)) console.log('week', w, a.map((t) => (t.t / t.limit).toFixed(2)).join(' '), JSON.stringify(c.gates)); }
console.log(bad ? 'NOT OK' : 'ok', COURSES.map((c) => limitOf(c, true)).join(' '));
