// What houses.ts lays over the blocks of the street: node games/subgame/soulwork/check-houses.mjs [--list]
// Fails where a part is pressed or stretched too far, where a risen house or a shop has no door or window of its own, and where two parts lie in one place.
import { registerHooks } from 'node:module';
registerHooks({ resolve(spec, ctx, next) { return next(spec.startsWith('.') && !/\.(ts|mjs|json)$/.test(spec) ? spec + '.ts' : spec, ctx); } });
const { houses, HOUSES } = await import('./houses.ts'), all = (await import('./content/areas.ts')).default, street = (Array.isArray(all) ? all : Object.values(all)).find((a) => a.id === 'street');
let bad = 0; const wrong = (s) => { bad++; console.log('WRONG ' + s); };
/** The street as it is with these marks: what is only there at other times is left out. */
const now = (marks) => ({ ...street, walls: street.walls.filter((w) => (w.when ?? []).every((m) => (m[0] === '!' ? !marks.includes(m.slice(1)) : marks.includes(m)))) });
const whole = (g) => { for (;;) { const q = g.next(); if (q.done) return q.value; } };
const TRIS = { 'p-post': 8, 'p-tie': 6, 'p-window-lit': 60, 'p-window-head': 60, 'p-window-dark': 50, 'p-housedoor': 110, 'p-housedoor-new': 110, 'p-airsteps': 60, 'p-rope-taut': 36, 'p-rope-slack': 60, 'p-eave': 80, 'p-shopwindow': 100, 'p-under': 70 };
for (const marks of [[], ['shop-a-1', 'shop-b-1', 'shop-c-1'], ['shop-a-1', 'shop-a-2', 'shop-b-1', 'shop-b-2', 'shop-c-1', 'shop-c-2'], ['a', 'b', 'c'].flatMap((s) => [1, 2, 3].map((i) => `shop-${s}-${i}`))]) {
  const a = now(marks), parts = [], t0 = Date.now(), out = whole(houses(a, HOUSES, (name, x, y, z, turn, scale) => parts.push({ name, x, y, z, turn, scale }))), count = {}; for (const p of parts) count[p.name] = (count[p.name] ?? 0) + 1;
  console.log(`marks ${marks.length}: ${parts.length} parts, ${parts.reduce((n, p) => n + (TRIS[p.name] ?? 0), 0)} triangles near, ${Date.now() - t0} ms`, JSON.stringify(count));
  for (const p of parts) if (p.scale.some((s) => !(s > (p.name === 'p-tie' ? 0.2 : 0.5) && s < (p.name === 'p-post' ? 9.5 : p.name === 'p-rope-up' ? 7.01 : 1.6)))) wrong(`${p.name} at ${[p.x, p.y, p.z].map((v) => v.toFixed(1))}: ${p.scale.map((s) => s.toFixed(2))}`);
  const seen = new Map(); for (const p of parts) { const key = p.name + [p.x, p.y, p.z, p.turn].map((v) => v.toFixed(2)).join(); if (seen.has(key)) wrong(`twice ${key}`); seen.set(key, p.name); }
  const hang = a.walls.filter((w) => w.look === 'hangstep').length / 3, sills = a.walls.filter((w) => w.look === 'window').length;
  if (count['p-housedoor-new'] !== hang || count['p-airsteps'] !== hang) wrong(`${hang} houses have gone up, ${count['p-housedoor-new'] ?? 0} have a fresh door, ${count['p-airsteps'] ?? 0} their steps`);
  if ((count['p-shopwindow'] ?? 0) !== sills) wrong(`${sills} shops, ${count['p-shopwindow'] ?? 0} windows`);
  if (process.argv.includes('--list')) for (const p of parts) console.log(p.name, [p.x, p.y, p.z].map((v) => v.toFixed(2)).join(' '), p.turn, p.scale.map((s) => s.toFixed(2)).join(' '));
}
console.log(bad ? `${bad} wrong` : '0 faults'); process.exit(bad ? 1 : 0);
