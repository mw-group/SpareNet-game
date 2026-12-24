// Made-up players wade through all twelve waters: `node check.mjs [n] [who,who] [way,way]`.
// good, usual and weak differ in how fast and how surely they step aside; the ways are how they choose their height.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, next) { return next(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c); } });
const { WATERS, Wade, BEASTS, NO_GEAR, GEAR, blow, kickOf, STEP, STONE, TALLEST, stepOf } = await import('./rules.ts');
const N = +(process.argv[2] ?? 200), only = process.argv[3]?.split(','), ways = process.argv[4]?.split(',') ?? ['pick', 'tall', 'low', 'three'];
const mul = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const WHO = { good: { see: 0.95, react: 0.27, slow: 0.05, greed: 0.08 }, usual: { see: 0.82, react: 0.36, slow: 0.1, greed: 0.25 }, weak: { see: 0.62, react: 0.46, slow: 0.16, greed: 0.45 } };
// The height with the fewest expected blows taken, a little against changing.
const pick = (w, i, who) => { const p = w.water.parts[i]; if (!p) return w.h; let best = w.h, v = 1e9; const top = Math.min(p.max, TALLEST, w.h + w.pack + (w.pile[i] ?? 0)); for (let h = 1; h <= top; h++) { let c = Math.abs(h - w.h) * 0.12 + (h < p.min ? 1.6 : 0); for (const id of p.beasts) { const b = BEASTS[id], k = kickOf(h, w.gear), T = Math.ceil(b.hp / blow(id, h, w.gear)) * (k.long + 0.15), hits = T / (b.every / b.keen[h] + b.tell + b.go + b.rest); c += hits * (1 - who.see * 0.8) * 2.2 * (id === "heron" && h >= 4 ? 2 : 1) + T * 0.03; } c += (7 - h) * 0.04; if (c < v) { v = c; best = h; } } return best; };
export function play(n, whoName, way, gear, seed, fails = 0) {
  const who = WHO[whoName], r = mul(seed), w = new Wade(WATERS[n], gear, r, fails), dt = 1 / 30; let plan = null, planned = -1, dodge = null, changes = 0;
  while (w.mood !== 'home' && w.mood !== 'lost') {
    const wish = { x: 1 }; w.news.length = 0;
    if (w.stone >= 0 && w.stone < w.water.parts.length) {
      const i = w.stone, p = w.water.parts[i]; if (planned !== i) { planned = i; plan = way === 'pick' ? pick(w, i, who) : way === 'tall' ? 7 : way === 'low' ? Math.max(1, 2) : 3; if (way !== 'pick') plan = Math.max(way === 'low' || way === 'three' ? Math.min(p.min, w.total) : 1, plan); plan = Math.min(plan, p.max); }
      if (w.h > plan) { wish.take = true; wish.x = 0; if (w.mood === 'walk') changes++; } else if (w.h < plan && w.canAdd()) { wish.add = true; wish.x = 0; if (w.mood === 'walk') changes++; }
    } else {
      const f = w.nearest(), threat = w.busy().find((q) => q.mood === 'tell' || q.mood === 'go');
      if (threat && dodge?.f !== threat) { dodge = { f: threat, at: w.time + who.react + (r() - 0.3) * who.slow * 2, will: r() < who.see }; } if (!threat) dodge = null;
      const k = w.canes.find((c) => c.there && c.part === w.part && Math.abs(c.x - w.x) < 1.6), left = threat ? (threat.mood === 'tell' ? BEASTS[threat.id].tell - threat.t + BEASTS[threat.id].go : BEASTS[threat.id].go - threat.t) : 9;
      const due = threat && (threat.id === 'turtle' ? threat.mood === 'go' && Math.abs(threat.x - w.x) < 2.2 : w.time > dodge.at && left < 0.55 + 0.1 * (who === WHO.weak ? 1 : 0));
      if (threat && dodge.will && due && w.time > dodge.at && !dodge.done) { if (w.mood === 'walk' || (w.mood === 'kick' && w.t > kickOf(w.h, w.gear).free)) { wish.step = true; dodge.done = true; wish.x = 0; } }
      else if (threat && dodge.will && !dodge.done && w.time > dodge.at && r() > who.greed * 0.12) { const k = kickOf(w.h, w.gear); wish.x = 0; if (f && left > k.long + 0.5 && Math.abs(f.x - w.x) < k.reach) wish.kick = true; }
      else if (f) { const d = f.x - w.x, reach = kickOf(w.h, w.gear).reach; if (Math.abs(d) < reach - 0.15) { wish.x = 0; wish.kick = true; } else wish.x = Math.sign(d); }
      else if (k && w.pack < w.most) { wish.kick = true; wish.x = 0; }
      if (w.flying >= 0 && w.flying < 1.25 && w.h >= 3) { if (w.flying > 0.95 + 0.1 * r() && r() < who.see) { wish.step = true; wish.x = 0; } }
    }
    w.step(dt, wish);
    if (globalThis.SEEN) for (const q of w.news) { if (q.what === 'tell' || q.what === 'snap') { const k = `${q.id} ${q.what === 'snap' ? w.h + 1 : w.h}`; (SEEN[k] ??= [0, 0])[q.what === 'tell' ? 0 : 1]++; } }
  }
  return { won: w.mood === 'home', left: w.total, time: w.time, sun: w.sun, changes, dark: w.mood === 'lost' && w.sun <= 0, part: w.part, broken: w.broken };
}
// What people can have bought by then
export const KIT = [NO_GEAR, NO_GEAR, NO_GEAR, { soles: 1 }, { soles: 1 }, { soles: 1, light: 1 }, { soles: 1, light: 1, rings: 1 }, { soles: 1, light: 1, rings: 1, basket: 1 }, { soles: 1, light: 1, rings: 1, basket: 1 }, { soles: 1, light: 2, rings: 1, basket: 1 }, { soles: 2, light: 2, rings: 1, basket: 1 }, { soles: 2, light: 2, rings: 2, basket: 1 }].map((g) => ({ ...NO_GEAR, ...g }));
if (process.argv[1].endsWith('check.mjs')) {
  const pct = (v) => String(Math.round(v * 100)).padStart(4);
  for (const name of only ?? ['usual', 'good', 'weak']) for (const way of name === 'usual' ? ways : [ways[0]]) for (const fails of name === 'weak' ? [0, 2] : [0]) {
    const row = WATERS.map((_, n) => { const died = []; let won = 0, left = 0, time = 0, sun = 0, ch = 0, dark = 0, flag = 0; for (let i = 0; i < N; i++) { const q = play(n, name, way, KIT[n], 1000 * n + i + 1, fails); if (q.won) { won++; left += q.left; sun += q.sun; if (q.left >= WATERS[n].flag) flag++; } time += q.time; ch += q.changes; if (q.dark) dark++; else if (!q.won) died[q.part] = (died[q.part] ?? 0) + 1; } return { won: won / N, left: left / Math.max(1, won), time: time / N, sun: sun / Math.max(1, won), ch: ch / N, dark: dark / N, flag: flag / N, died }; });
    console.log(`${name.padEnd(6)}${way.padEnd(6)}${fails ? '+' + fails : '  '} won ${row.map((q) => pct(q.won)).join('')}`);
    if (way === 'pick') { console.log('        joints left ', row.map((q) => q.left.toFixed(0).padStart(4)).join('')); console.log('        flag        ', row.map((q) => pct(q.flag)).join('')); console.log('        seconds     ', row.map((q) => q.time.toFixed(0).padStart(4)).join('')); console.log('        sun left    ', row.map((q) => q.sun.toFixed(0).padStart(4)).join('')); console.log('        too dark    ', row.map((q) => pct(q.dark)).join('')); if (process.env.WHERE) row.forEach((q, i) => console.log('        fell in', i + 1, Array.from(q.died, (v) => v ?? 0).join(' '))); console.log('        changes     ', row.map((q) => q.ch.toFixed(0).padStart(4)).join('')); }
  }
}
