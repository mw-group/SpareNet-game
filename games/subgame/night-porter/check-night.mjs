// Proves the night: node check-night.mjs [nights]
// 1. Every spot can be reached and touched, also where things stand when they are wrong; every lost thing too.
// 2. A porter who sees everything and knows the rules reaches the good end at every level; how far he walks.
// 3. How the nights of one end who overlooks things and forgets rules.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { openHouse, openHour } = await import('./story.ts');
openHouse((await import('./content/house.ts')).default); (await import('./content/hours.ts')).default.forEach((h, i) => openHour(i, h));
const { fresh, World, RADIUS, LAST } = await import('./rules.ts');
const { SPOTS, LAIR } = await import('./spots.ts');
const { SOLID, STOREY, WAYS, EYE } = await import('./plan.ts');
const nights = +(process.argv[2] ?? 30), G = 0.2, W = Math.ceil((STOREY * 3) / G), H = Math.ceil(13 / G);
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
let bad = 0;
/** Which places can be stood on, all doors open. */
function ground(world) {
  const free = new Uint8Array(W * H).fill(1);
  for (const b of [...SOLID, ...world.solids()]) for (let j = Math.max(0, Math.floor((b.z0 - RADIUS) / G)); j <= Math.min(H - 1, (b.z1 + RADIUS) / G); j++) for (let i = Math.max(0, Math.floor((b.x0 - RADIUS) / G)); i <= Math.min(W - 1, (b.x1 + RADIUS) / G); i++) {
    const x = (i + 0.5) * G, z = (j + 0.5) * G, dx = x - Math.max(b.x0, Math.min(b.x1, x)), dz = z - Math.max(b.z0, Math.min(b.z1, z));
    if (dx * dx + dz * dz < RADIUS * RADIUS) free[j * W + i] = 0;
  }
  return free;
}
function flood(free, x, z) {
  const far = new Float32Array(W * H).fill(-1), q = [Math.floor(z / G) * W + Math.floor(x / G)];
  far[q[0]] = 0;
  for (let h = 0; h < q.length; h++) for (const d of [1, -1, W, -W]) { const c = q[h] + d; if (free[c] && far[c] < 0) { far[c] = far[q[h]] + G; q.push(c); } }
  return far;
}
const LIFT = [13, 11.1];
/** The steps to where the thing can be touched; the porter then stands there and looks at it. */
function goto(world, { x, y, z }, test) {
  const s = world.s, free = ground(world), storey = Math.floor(x / STOREY);
  let way = 0, best = 1e9, at = null;
  if (storey !== world.storey) {
    const d = flood(free, s.x, s.z)[Math.floor(LIFT[1] / G) * W + Math.floor((LIFT[0] + world.storey * STOREY) / G)];
    if (d < 0) return -1;
    way += d + 12; s.x = LIFT[0] + storey * STOREY; s.z = LIFT[1];
  }
  const far = flood(free, s.x, s.z), keep = [s.x, s.z, s.yaw, s.pitch];
  for (let j = Math.max(0, Math.floor((z - 2.3) / G)); j < Math.min(H, (z + 2.3) / G); j++) for (let i = Math.max(0, Math.floor((x - 2.3) / G)); i < (x + 2.3) / G; i++) {
    const f = far[j * W + i], px = (i + 0.5) * G, pz = (j + 0.5) * G, d = Math.hypot(px - x, pz - z);
    if (f < 0 || f >= best || d > 2 || d < 0.3) continue;
    s.x = px; s.z = pz; s.yaw = (Math.atan2(x - px, z - pz) * 180) / Math.PI; s.pitch = (Math.atan2(y - EYE, d) * 180) / Math.PI;
    if (test()) { best = f; at = [s.x, s.z, s.yaw, s.pitch]; }
  }
  [s.x, s.z, s.yaw, s.pitch] = at ?? keep;
  return at ? way + best : -1;
}
const openAll = (w) => { for (const o of WAYS) w.open[o.id] = 1; };
const empty = () => { const w = new World(fresh(1, rnd(7)), rnd(5)); w.s.wrong = {}; w.s.lying = []; openAll(w); return w; };
// 1
for (const sp of SPOTS) for (const how of sp.sort === 'plain' || sp.sort === 'switch' ? [''] : sp.wrong) {
  const w = empty();
  if (how) w.s.wrong[sp.id] = how;
  if (sp.kind === 'exit') { w.s.hour = 1; w.s.wrong.bolt = 'open'; }
  if (sp.kind === 'table') w.s.carried = [0];
  if (goto(w, w.place(sp), () => w.aim()?.spot === sp) < 0) { bad++; console.log('CANNOT TOUCH', sp.id, how); }
}
LAIR.forEach((q, i) => { const w = empty(); w.s.lying = [{ what: 0, at: i }]; if (goto(w, q, () => !!w.aim()?.lost) < 0) { bad++; console.log('CANNOT TAKE from', i, q.room); } });
// 2 and 3
function night(level, seed, eyes, mind) {
  const r = rnd(seed), w = new World(fresh(level, r), r), s = w.s, byHour = [];
  const walk = (q, test) => { const d = goto(w, q, test); if (d < 0) { bad++; console.log('STUCK level', level, 'seed', seed, 'hour', s.hour, q.x.toFixed(1), q.z.toFixed(1), JSON.stringify(s.wrong)); return false; } byHour[s.hour] = (byHour[s.hour] ?? 0) + d; return true; };
  while (!s.over && s.hour < LAST) {
    openAll(w);
    for (const sp of [...w.left].sort((a, b) => w.place(a).x - w.place(b).x)) {
      if ((s.hour && r() > eyes) || s.over || !walk(w.place(sp), () => w.aim()?.spot === sp)) continue;
      if (sp.sort === 'ask') w.answer(sp, r() < mind); else w.use();
      openAll(w);
    }
    for (const l of [...s.lying]) if (r() < eyes && walk(LAIR[l.at], () => !!w.aim()?.lost)) w.use();
    for (const c of [...s.carried]) { const sp = SPOTS.find((q) => q.id === 'table' + (c + 1)); if (walk(sp, () => w.aim()?.spot === sp)) w.lay(c, sp.room); }
    if (!s.over) { walk(SPOTS.find((q) => q.kind === 'bell'), () => w.aim()?.spot?.kind === 'bell'); w.pass(); if (!s.over) w.bring(); }
    w.events.length = 0;
  }
  while (!s.over) w.sign(r() < (mind + 1) / 2 ? s.order[s.stood] : (s.order[s.stood] + 1) % 7);
  return { over: s.over, byHour };
}
for (const level of [0, 1, 2]) for (const [name, eyes, mind] of [['perfect', 1, 1], ['careful', 0.85, 0.85], ['careless', 0.6, 0.6]]) {
  const ends = {}, hours = [0, 0, 0, 0, 0, 0, 0];
  for (let i = 0; i < nights; i++) { const one = night(level, 101 + i * 77, eyes, mind); ends[one.over] = (ends[one.over] ?? 0) + 1; one.byHour.forEach((d, h) => { hours[h] += d / nights; }); }
  if (name === 'perfect' && ends.dawn !== nights) bad++;
  const all = hours.reduce((a, b) => a + b, 0);
  console.log(`level ${level} ${name}:`, JSON.stringify(ends), `straight ways ${Math.round(all)} m, ${(all / 2.1 / 60).toFixed(1)} min;`, name === 'perfect' ? 'by hour ' + hours.map(Math.round).join(' ') : '');
}
console.log(bad ? bad + ' faults' : 'all right');
process.exit(bad ? 1 : 0);
