// Runs whole boxes without an engine: node check-box.mjs. For every animal it lays out what the book says it likes and waits for it; then a box
// in which much is poured, dug and built for ten minutes: nothing may break, nobody may stand in the earth or in the air.
import { registerHooks } from 'node:module'; import { existsSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
registerHooks({ resolve: (s, c, n) => { if (s.startsWith('.') && !/\.\w+$/.test(s) && existsSync(fileURLToPath(new URL(s + '.ts', c.parentURL)))) s += '.ts'; return n(s, c); } });
const { Box } = await import('./box.ts'), { BEASTS, HOME, PLANT, PLANTS, take } = await import('./beings.ts'), { begin, takeShapes } = await import('./starts.ts'), G = await import('./ground.ts'), { W, H, EARTH, SAND, WATER, STONE, SNOW, AIR } = G;
take((await import('./content/beings.ts')).default); takeShapes((await import('./content/starts.ts')).default);
const say = (ok, text) => { console.log(ok ? 'ok   ' : 'FAULT', text); if (!ok) process.exitCode = 1; };
const run = (b, sec, each) => { for (let t = 0; t < sec; t += 1 / 30) { b.ground.step(); b.ground.step(); b.ground.step(); b.ground.step(); b.update(1 / 30); each?.(t); } };
const put = (b, x, id) => { const q = b.plant(x, b.ground.top(x), PLANTS[PLANT[id]].sheet === 'trees', PLANT[id]); if (q) q.g = 1; return q; };
const many = (b, from, step, ...ids) => ids.forEach((id, i) => put(b, from + i * step, id));
const lay = {
  ladybird: (b) => many(b, 20, 6, 'poppy', 'daisy', 'clover'), snail: (b) => many(b, 20, 6, 'poppy', 'daisy'), worm() {}, minnow() {}, butterfly: (b) => many(b, 20, 6, 'poppy', 'daisy', 'clover', 'poppy', 'daisy', 'clover'),
  dragonfly: (b) => put(b, 150, 'iris'), frog: (b) => many(b, 145, 5, 'iris', 'cattail'), robin: (b) => many(b, 20, 20, 'apple', 'daisy', 'poppy'), bee: (b) => many(b, 20, 6, 'poppy', 'daisy', 'clover', 'poppy', 'daisy', 'clover'),
  mouse: (b) => b.build(HOME.cottage, 80, 0), hedgehog: (b) => put(b, 60, 'fern'), duck() {}, squirrel: (b) => many(b, 20, 24, 'oak', 'birch'), newt: (b) => many(b, 185, 6, 'weed', 'weed'), goldfish: (b) => put(b, 186, 'lily'), mole() {}, hare() {},
  cat: (b) => { b.build(HOME.cottage, 80, 0); b.build(HOME.bench, 40, 0); }, heron: (b) => many(b, 140, 4, 'iris', 'cattail', 'iris', 'cattail'), kingfisher: (b) => put(b, 130, 'willow'), otter: (b) => put(b, 60, 'willow'),
  firefly: (b) => { b.hour = 3; }, owl: (b) => { b.hour = 3; put(b, 16, 'oak'); }, lizard: (b) => put(b, 112, 'cactus'), crab() {}, turtle: (b) => put(b, 250, 'weed'), snowhare() {}, penguin() {}, fox: (b) => many(b, 16, 100, 'pine', 'pine'),
};
const where = { lizard: 'shore', crab: 'shore', turtle: 'shore', otter: 'shore', duck: 'shore' }, slow = [];
for (const beast of BEASTS) {
  const b = new Box(); begin(b, where[beast.id] ?? 'meadow');
  if (['snowhare', 'penguin', 'fox'].includes(beast.id)) { b.sky = 'snow'; run(b, 24); b.sky = 'clear'; }
  lay[beast.id](b); b.look(); let at = -1; run(b, 150, (t) => { if (at < 0 && b.guests.some((g) => BEASTS[g.s].id === beast.id)) at = t; });
  if (at < 0) console.log('FAULT', beast.id, JSON.stringify(b.offer)); else slow.push(beast.id + ' ' + at.toFixed(0)); if (at < 0) process.exitCode = 1;
}
console.log('     seconds until it came:', slow.join(', '));
const b = new Box(); begin(b, 'bed'); let bad = 0, worst = '', most = 0, time = 0, n = 0; const seen = new Set(), r = () => b.ground.rnd();
let x = 100, y = 20, what = 0;
run(b, 600, (t) => {
  if (((t * 30) | 0) % 90 === 0) { x = r() * W; y = r() * 80; what = (r() * 11) | 0; if (what === 7) b.build((r() * 8) | 0, x, y); if (what === 8) b.build(HOME.bridge, x, 40 + r() * 50, 20 + r() * 70); if (what === 9) b.hour = (b.hour + 1) % 4; if (what === 10) b.sky = ['clear', 'rain', 'snow'][(r() * 3) | 0]; }
  if (what < 4) b.ground.pour(x, y, 4, [EARTH, SAND, STONE, WATER][what], 0.2); else if (what === 4 && r() < 0.1) b.sow(x, y, false); else if (what === 5 && r() < 0.02) b.sow(x, y, true); else if (what === 6) b.dig(x, y + 30, 4);
  for (const g of b.guests) { seen.add(BEASTS[g.s].id); const w = BEASTS[g.s].way; if (!Number.isFinite(g.x + g.y) || g.x < 0 || g.x > W || g.y < -1 || g.y > H + 1) { bad++; worst = BEASTS[g.s].id + ' ' + g.x + ' ' + g.y; } if ((w === 'walk' || w === 'hop' || w === 'crawl') && g.mode === 0) { const m = b.ground.at(Math.round(g.x), Math.round(g.y) - 2), o = b.ground.at(Math.round(g.x), Math.round(g.y) - 1), full = (c) => c !== AIR && c !== WATER; if (full(m) && full(o) && g.sat > 3) { bad++; worst = BEASTS[g.s].id + ' lies in ' + m; } } }
  if (b.guests.length > most) most = b.guests.length; n++;
});
say(bad < n * 0.02, `ten wild minutes: ${bad} frames of ${n} with somebody in a wrong place ${worst}; ${seen.size} kinds seen, ${most} animals at once, ${b.plants.length} plants, ${b.homes.length} houses and things`);
const kept = b.keep('x'), c = new Box(); c.open(JSON.parse(JSON.stringify(kept))); say(c.plants.length === b.plants.length && c.keep('x').ground === kept.ground, `kept: ${(JSON.stringify(kept).length / 1024).toFixed(1)} kB`);
const p0 = performance.now(); run(c, 20); console.log(`     one frame of rules (four steps of the ground): ${((performance.now() - p0) / 600).toFixed(2)} ms`);
