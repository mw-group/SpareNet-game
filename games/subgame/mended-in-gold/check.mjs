// `node check.mjs [players]`: three kinds of players walk the whole road; then the best sum for every commission.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts');
const dice = (n) => () => { n = n + 0x6d2b79f5 | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const free = (w, a) => { const all = []; for (let c = 0; c < 10; c++) if (R.can(w, a, c)) all.push(c); return all.length ? all : [-1]; };
const worth = (o) => Math.min(o.back, o.war.hp + o.back) + o.war.fire * 0.8 + o.chill * 0.8 - o.hurt * 1.7 - (o.loosens ? 4 : 0) + (o.cracks && o.cell >= 0 && o.armour.cells[o.cell].gold.length < 2 ? LIKE[o.hit.k] * (o.armour.cells[o.cell].gold.length ? 0.4 : 1) : 0);
export function look(w, a, deep) { let best = -1e9, at = -1; for (const c of free(w, a)) { const o = R.blow(w, a, c); let v = worth(o) + (o.war.done === 'won' ? 60 - o.war.round : o.war.done ? -60 : 0); if (deep > 1 && !o.war.done) v += look(o.war, o.armour, deep - 1)[1]; if (v > best) { best = v; at = c; } } return [at, best]; }
/** What a seam is worth to somebody who thinks about it. */
const LIKE = { cut: 3, fire: 3, stab: 2.6, ring: 2, cold: 1.4, smash: 1 };
/** Camp: the seams one likes first, then lining, then depth; late on, what has never been of use is scraped off. */
export function camp(k, r = () => 0, wise = 1) {
  const a = k.armour, pay = (n) => k.dust >= n && ((k.dust -= n), true), count = (kind) => R.seams(a).filter((g) => g.k === kind).length, like = (c) => { const x = a.cells[c].crack; return LIKE[x.k] - count(x.k) * (x.k === 'smash' || x.k === 'cold' || x.k === 'ring' ? 0.7 : 0.1) + (a.cells[c].loose ? 0.3 : 0) - a.cells[c].gold.length * 0.2; };
  if (k.station > 6 && r() < wise) for (let c = 0; c < 10; c++) { const g = a.cells[c].gold, i = g.findIndex((v) => v.k === 'smash' && count('smash') > 2 || v.k === 'cold' && count('cold') > 2); if (i >= 0 && a.cells[c].crack && LIKE[a.cells[c].crack.k] > 2 && pay(R.COST.scrape)) g.splice(i, 1); }
  const save = k.station > 4 && a.lined.some((v) => !v) && r() < wise ? 0 : 0;
  for (const c of [...Array(10).keys()].filter((v) => a.cells[v].crack).sort((x, y) => like(y) - like(x))) { const p = R.price(a, c); if (a.cells[c].gold.length === 2 ? pay(p) && (R.mend(a, c), 0) : r() < wise && like(c) < 0.6 && R.seams(a).length > 3) continue; if (!a.cells[c].crack) continue; if (k.station > 4 && !a.lined[1] && k.dust - p < R.COST.line && a.cells[c].gold.length) continue; if (k.dust - p >= save && pay(p)) R.mend(a, c); }
  for (let c = 0; c < 10; c++) if (a.cells[c].crack && a.cells[c].gold.length && r() < wise && pay(R.COST.smooth)) R.smooth(a, c);
  for (const p of [1, 0, 2]) if (!a.lined[p] && k.station > 5 && pay(R.COST.line)) a.lined[p] = true;
}
export function walk(skill, seed) {
  const r = dice(seed), k = { armour: R.bare(), dust: 0, station: 0, fights: 0, neat: 0, rounds: 0, worst: 0, long: 0, stage: [] };
  for (k.station = 0; k.station < 12; k.station++) { let i = 0, losses = 0; const from = k.fights; while (i < R.ROAD[k.station].length) {
    let w = R.begin(R.ROAD[k.station][i], k.station, losses); k.fights++; (k.tries ??= {})[k.station * 10 + i] = (k.tries[k.station * 10 + i] ?? 0) + 1; const before = k.armour.cells.filter((c) => c.loose).length;
    while (!w.done) { const all = free(w, k.armour); let c; if (skill === 'good') [c] = look(w, k.armour, 4); else c = r() < skill ? look(w, k.armour, 1)[0] : all[Math.floor(r() * all.length)]; const o = R.blow(w, k.armour, c); w = o.war; k.armour = o.armour; k.rounds++; if (o.back > k.worst) k.worst = o.back; }
    const won = w.done === 'won', neat = won && k.armour.cells.filter((c) => c.loose).length === before; k.dust += won ? R.reward(k.station) + (neat ? 3 : 0) : 1; if (neat) k.neat++; R.tie(k.armour);
    if (won) { i++; losses = 0; if (R.ROAD[k.station][i]?.foe === 'great' && i === 3) for (let c = 0; c < 10; c++) R.mend(k.armour, c); } else { losses++; camp(k, r, skill === 'good' ? 1 : skill); if (losses > k.long) k.long = losses; if (losses > 30) return { ...k, stuck: [k.station + 1, i + 1] }; } }
    camp(k, r, skill === 'good' ? 1 : skill); k.stage.push(k.fights - from); }
  for (let c = 0; c < 10; c++) R.mend(k.armour, c); return k;
}
if (process.argv[1].endsWith('check.mjs')) {
  const n = +(process.argv[2] ?? 100), mean = (l) => l.reduce((x, y) => x + y, 0) / l.length;
  for (const [name, skill, m] of [['good', 'good', 1], ['usual', 0.7, n], ['new', 0.35, n]]) { const all = Array.from({ length: m }, (_, i) => walk(skill, i + 1)), ok = all.filter((v) => !v.stuck); console.log(name, 'through', ok.length + '/' + m, 'fights', mean(ok.map((v) => v.fights)).toFixed(1), 'neat', mean(ok.map((v) => v.neat)).toFixed(1), 'rounds', mean(ok.map((v) => v.rounds)).toFixed(0), 'seams', mean(ok.map((v) => R.seams(v.armour).length)).toFixed(1), Math.min(...ok.map((v) => R.seams(v.armour).length)), 'again', Math.max(...ok.map((v) => v.long)), 'biggest', Math.max(...all.map((v) => v.worst)), 'dust left', mean(ok.map((v) => v.dust)).toFixed(0), 'per station', all[0].stage.map((_, i) => mean(ok.map((v) => v.stage[i])).toFixed(1)).join(' '), all.filter((v) => v.stuck).slice(0, 3).map((v) => v.stuck)); }
  // The most that can be done in twelve rounds: keeps the most promising ways, round by round.
  for (const t of R.TASKS) { const [w, a] = R.taskWar(t); let all = [{ w: w, a: a, way: [] }]; let top = 0, how = ''; for (let i = 0; i < 12; i++) { const next = new Map(); for (const q of all) for (const c of free(q.w, q.a)) { const o = R.blow(q.w, q.a, c), sum = 999 - o.war.hp; if (sum > top) { top = sum; how = [...q.way, c].join(' '); } if (o.war.done && o.war.done !== 'dark') continue; const key = JSON.stringify([o.war, o.armour.cells.map((v) => [v.gold.length, v.crack && 1, v.loose])]); next.set(key, { w: o.war, a: o.armour, way: [...q.way, c], v: sum + o.war.me * 1.2 + o.war.fire - o.armour.cells.filter((v) => v.loose).length * 3 }); } all = [...next.values()].sort((x, y) => y.v - x.v).slice(0, 1500); } let easy = [w, a]; while (!easy[0].done) { const o = R.blow(easy[0], easy[1], look(easy[0], easy[1], 1)[0]); easy = [o.war, o.armour]; } console.log(t.id, 'need', t.need, 'best', top, 'greedy', 999 - easy[0].hp, '|', how); }
}
