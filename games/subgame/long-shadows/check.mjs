// `node check.mjs [players]`: plays the sixteen fields again and again, as somebody who thinks, as most people do, and as a beginner.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts');
const dice = (n) => () => { n = n + 0x6d2b79f5 | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** What is bought, in this order, as soon as the money is there and the person has come along. */
export const BUY = [['yan', 'hat'], ['yan', 'coat'], ['chun', 'hat'], ['geng', 'coat'], ['yan', 'pad'], ['geng', 'pad'], ['mo', 'hat'], ['chun', 'pad'], ['mo', 'clogs'], ['yan', 'cape'], ['mo', 'pad'], ['chun', 'coat'], ['geng', 'hat'], ['yan', 'clogs'], ['geng', 'cape'], ['chun', 'cape'], ['mo', 'coat'], ['geng', 'clogs'], ['chun', 'clogs']];
export function shop(gear, coins, n) { for (const [w, i] of BUY) { if (!R.joined(n).includes(w) || gear[w]?.includes(i)) continue; if (coins < R.PRICE[i]) break; coins -= R.PRICE[i]; (gear[w] ??= []).push(i); } return coins; }
/** How good a page looks before the bell. m: what sort of plan is followed. */
function value(g, m) {
  const c = R.count(g), t = Math.min(R.ROUNDS - 1, g.round + m.ahead); let v = 0;
  g.foes.forEach((o, i) => { if (o.hp > 0) v += Math.min(o.hp, c.foes[i]) * 3 + (c.foes[i] >= o.hp ? 5 + o.hurt * 1.5 : 0); });
  g.heroes.forEach((o, i) => { if (o.hp > 0) { v -= Math.min(o.hp, c.heroes[i]) * m.care + (c.heroes[i] >= o.hp ? 12 : 0); const near = Math.min(...g.foes.filter((f) => f.hp > 0).map((f) => { const [dx, dy, n] = R.light(g, f.at, t), [fx, fy] = R.xy(f.at), [x, y] = R.xy(o.at), k = Math.min(2, n), wx = fx - dx * k, wy = fy - dy * k; return Math.abs(wx - x) + Math.abs(wy - y); })); v -= near * m.go; } });
  return v;
}
const PLANS = [{ ahead: 1, care: 2.2, go: 0.5 }, { ahead: 3, care: 2.6, go: 0.7 }, { ahead: 0, care: 1.4, go: 0.6 }, { ahead: 2, care: 4, go: 0.2 }, { ahead: 5, care: 3, go: 0.9 }, { ahead: 1, care: 5, go: 0 }, { ahead: 8, care: 2.5, go: 1 }, { ahead: 2, care: 1, go: 1.2 }];
export function choose(g, m, r = () => 1, slip = 0) {
  const n = R.copy(g), from = g.heroes.map((h) => h.at), can = g.heroes.map((h) => h.hp > 0 ? [...R.reach(g, h, [], g.foes).keys()] : []), lamps = R.lampReach(g, g.lamp);
  for (let pass = 0; pass < 2; pass++) { if (lamps.length) { let b = -1e9, k = n.lamp; for (const c of lamps) { n.lamp = c; const v = value(n, m); if (v > b) { b = v; k = c; } } n.lamp = k; } n.heroes.forEach((h, i) => { if (h.hp <= 0) return; let b = -1e9, k = h.at; for (const c of can[i]) { if (n.heroes.some((o) => o !== h && o.hp > 0 && o.at === c)) continue; h.at = c; const v = value(n, m) + (c === from[i] ? 0.01 : 0); if (v > b) { b = v; k = c; } } h.at = k; }); }
  if (slip) n.heroes.forEach((h, i) => { if (h.hp > 0 && r() < slip) { const all = can[i].filter((c) => !n.heroes.some((o) => o !== h && o.hp > 0 && o.at === c)); h.at = all[Math.floor(r() * all.length)]; } }); return n;
}
const rate = (g) => (g.done === 'won' ? 1000 - g.round * 8 : 0) - g.foes.reduce((s, f) => s + f.hp, 0) * 12 + g.heroes.reduce((s, h) => s + (h.hp > 0 ? 25 + h.hp * 2 : 0), 0);
export function think(g) { let best = -1e9, at = null; for (const m of PLANS) { const a = choose(g, m); for (const q of [PLANS[0], PLANS[1], PLANS[3]]) { let s = R.ring(a); while (!s.done) s = R.ring(choose(s, q)); const v = rate(s); if (v > best) { best = v; at = a; } } } return at; }
export function play(n, gear, skill, r, winter = false) { let g = R.start(n, gear, winter); while (!g.done) g = R.ring(skill === 'good' ? think(g) : choose(g, PLANS[0], r, skill)); return g; }
export function walk(skill, seed) { const r = dice(seed), gear = {}, tries = [], first = [], power = []; let coins = 0; for (let n = 0; n < 16; n++) { coins = shop(gear, coins, n); power.push(Math.round(R.worth(gear, n))); let k = 0, g; do { g = play(n, gear, skill, r); k++; if (g.done !== 'won') { coins += R.LOST; coins = shop(gear, coins, n); } } while (g.done !== 'won' && k < 60); first.push(k === 1); tries.push(k); coins += R.FIELDS[n].pay; } return { tries, first, coins, power, gear }; }
if (process.argv[1].endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 40), mean = (l) => l.reduce((x, y) => x + y, 0) / l.length;
  for (const [name, skill, m] of [['good', 'good', Math.min(N, 1)], ['usual', 0.25, N], ['new', 0.6, N]]) { const all = Array.from({ length: m }, (_, i) => walk(skill, i + 1)); console.log(name.padEnd(6), 'fields', mean(all.map((v) => v.tries.reduce((x, y) => x + y))).toFixed(1), 'most', Math.max(...all.flatMap((v) => v.tries)), 'first', all[0].first.map((_, i) => Math.round(100 * mean(all.map((v) => +v.first[i])))).join(' ')); if (name === 'usual') console.log('power', all[0].power.join(' '), 'coins left', mean(all.map((v) => v.coins)).toFixed(0)); }
}
