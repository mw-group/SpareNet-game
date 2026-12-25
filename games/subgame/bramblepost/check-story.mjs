// Plays the lands one after another, from the first step to the end, with stand-ins for people of three skills:
// node check-story.mjs [beginner|usual|good] [seed] [land]. With a land only that one is played, by a courier as one comes there.
// They walk with the stick only, find their way over the ground, fight with the same buttons as everybody and rest at letterboxes.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(/^\.\/[a-z0-9-]+$/.test(s) ? s + '.ts' : s, c) });
const { World, fresh, still, PRICE } = await import('./world.ts');
const { Ground, roadAt } = await import('./land.ts');
const things = await import('./things.ts'), { inside, topOf } = things;
const { enter, hold, LANDS } = await import('./regions.ts'), { existsSync } = await import('node:fs');
const { WORDS } = await import('./words.ts'); (await import('./content/lands.ts')).default.forEach((l, i) => hold(i + 1, l));
/** The ways through the lands beyond the first: tour2.mjs is the example. */
const TOURS = {}; for (const id of Object.keys(LANDS)) if (existsSync(new URL(`./tour${id}.mjs`, import.meta.url))) TOURS[id] = await import(`./tour${id}.mjs`);
const grounds = {}; let ground; const DEG = 180 / Math.PI;
/** Seconds until they answer a warning, share of warnings they answer, seconds between blows, whether they use bark tricks. */
const SKILL = { beginner: { react: 0.42, sees: 0.35, pause: 0.5, clever: 0.2 }, usual: { react: 0.3, sees: 0.7, pause: 0.22, clever: 0.7 }, good: { react: 0.2, sees: 0.93, pause: 0.05, clever: 1 } };

// ───────── finding the way ─────────
const CELL = 1, N = 380, cost = new Float32Array(N * N), at = (i) => (i - N / 2) * CELL, cellOf = (v) => Math.max(0, Math.min(N - 1, Math.round(v / CELL + N / 2)));
const map = (w) => { for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const x = at(i), z = at(j), y = ground.at(x, z), s = ground.slope(x, z), l = Math.hypot(s.x, s.z); let c = l > 1.12 ? 0 : 1 + l * 1.5;
  if (y < w.place.sea - 0.7) c = 7; else if (roadAt(x, z) < 1.5 && c) c *= 0.55;
  if (c) for (const q of w.place.solids.near(x, z)) { if (q.gone) continue; const [u, v] = inside(q, x, z), m = 0.4; if ((q.round ? Math.hypot(u, v) < q.a + m : Math.abs(u) < q.a + m && Math.abs(v) < q.b + m) && topOf(q, v) > y + 0.5 && q.y0 < y + 1.5) { c = 0; break; } }
  cost[j * N + i] = c;
} };
function path(x0, z0, x1, z1) {
  const from = cellOf(z0) * N + cellOf(x0), to = cellOf(z1) * N + cellOf(x1), g = new Float64Array(N * N).fill(1e9), prev = new Int32Array(N * N).fill(-1), heap = [[0, from]];
  g[from] = 0; const tx = to % N, tz = Math.floor(to / N);
  const push = (e) => { let i = heap.push(e) - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { let k = 2 * i + 1; if (k >= heap.length) break; if (k + 1 < heap.length && heap[k + 1][0] < heap[k][0]) k++; if (heap[i][0] <= heap[k][0]) break; [heap[k], heap[i]] = [heap[i], heap[k]]; i = k; } } return top; };
  while (heap.length) {
    const [, c] = pop(); if (c === to) break; const ci = c % N, cj = Math.floor(c / N);
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const i = ci + di, j = cj + dj; if (i < 0 || j < 0 || i >= N || j >= N) continue; const n = j * N + i, near = Math.hypot(i - tx, j - tz) < 3;
      if (!cost[n] && !near && Math.hypot(i - from % N, j - Math.floor(from / N)) > 3) continue;
      const e = g[c] + Math.hypot(di, dj) * (cost[n] || 4); if (e < g[n]) { g[n] = e; prev[n] = c; push([e + Math.hypot(i - tx, j - tz) * 0.55, n]); }
    }
  }
  if (from === to) return []; const out = []; for (let c = to; c !== -1 && c !== from; c = prev[c]) out.unshift([at(c % N), at(Math.floor(c / N))]);
  return prev[to] === -1 ? null : out;
}

function play(skill, seed, deeds = fresh()) {
  enter(deeds.land); ground = grounds[deeds.land] ??= new Ground();
  const begun = deeds.time, K = SKILL[skill], w = new World(deeds, ground), h = w.hero; let s = seed * 7919 + 13; const rnd = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  const log = { deaths: 0, hits: 0, kills: 0, fights: 0 }; let lit = null, wait = 0, saw = null, answer = false, holding = 0, wasFight = false; map(w);
  const step = (wish) => { w.step({ ...still(), ...wish }); const n = w.take(); for (const e of n) { if (e.t === 'wound') log.hits++; if (e.t === 'killed') log.kills++; } if (h.state === 'down') { log.deaths++; for (let i = 0; i < 100; i++) w.step(still()); w.take(); w.again(); return 'fell'; } return n; };
  /** One step of a fight, or null if nobody is about. */
  const fight = () => {
    const near = w.foes.filter((f) => f.awake && f.state !== 'home' && Math.hypot(f.x - h.x, f.z - h.z) < 11 && Math.abs(f.y - h.y) < 3).sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z));
    if (!near.length) { wasFight = false; return null; } if (!wasFight) { log.fights++; wasFight = true; }
    const f = near[0], d = Math.hypot(f.x - h.x, f.z - h.z), to = { x: (f.x - h.x) / d, z: (f.z - h.z) / d }; wait -= 1 / 60;
    const danger = near.find((q) => q.state === 'wind' && Math.hypot(q.x - h.x, q.z - h.z) < (q.act === 'leap' ? 6 : 4));
    if (danger && saw !== danger) { saw = danger; answer = rnd() < K.sees; }
    if (!danger) saw = null; else if (answer && danger.t > Math.max(K.react, danger.warn - 0.12 - rnd() * 0.05) && h.state !== 'dodge') { answer = false; const a = Math.atan2(danger.x - h.x, danger.z - h.z) + (danger.act === 'leap' ? 1.7 : 3.1); holding = 0; return { x: Math.sin(a), z: Math.cos(a), dodge: true }; }
    if (holding > 0) { holding -= 1 / 60; return { ...to, heavyHold: holding > 0 }; }
    // A light in the air: struck back or walked out of its way.
    const s = w.sparks.find((q) => !q.mine && Math.hypot(q.x - h.x, q.z - h.z) < 3.2); if (s && s !== lit) { lit = s; if (rnd() < K.sees) return { light: true, x: (s.x - h.x) * 0.1, z: (s.z - h.z) * 0.1 }; }
    if (d > 2.4) return to;
    if (wait > 0) return {};
    wait = K.pause + (h.state === 'swing' ? 0 : 0.05);
    if (f.bark > 0 && rnd() < K.clever) { if (w.deeds.horn && !h.hornWait) return { ...to, horn: true }; holding = 0.15; return { heavy: true, heavyHold: true }; }
    if (near.length > 1 && rnd() < K.clever * 0.25) { holding = 0.75; return { heavy: true, heavyHold: true }; }
    return { light: true };
  };
  const go = (x, z, near = 1.6, limit = 400) => {
    let way = path(h.x, h.z, x, z), k = 0, stuck = 0, lx = h.x, lz = h.z; if (!way) return `no way to ${x},${z} from ${h.x.toFixed(0)},${h.z.toFixed(0)}`;
    for (let i = 0; i < limit * 60; i++) {
      if (Math.hypot(h.x - x, h.z - z) < near) return '';
      const f = fight(); let wish = f;
      if (!wish) { while (k < way.length - 1 && Math.hypot(way[k][0] - h.x, way[k][1] - h.z) < 1.8) k++; const [a, b] = way[k] ?? [x, z], q = k >= way.length - 1 ? [x, z] : [a, b], l = Math.hypot(q[0] - h.x, q[1] - h.z) || 1; wish = { x: (q[0] - h.x) / l, z: (q[1] - h.z) / l, sprint: h.breath > 45 && h.seals > 1 }; }
      if (i % 90 === 0) { if (!f && Math.hypot(h.x - lx, h.z - lz) < 1) { if (++stuck > 14) return `stuck at ${h.x.toFixed(1)},${h.z.toFixed(1)} on the way to ${x},${z} (${h.state})`; way = path(h.x, h.z, x, z) ?? way; k = 0; for (let q = 0; q < 24; q++) step({ x: rnd() - 0.5, z: rnd() - 0.5, jump: q === 0, hold: true }); } lx = h.x; lz = h.z; }
      if (step(wish) === 'fell') { way = path(h.x, h.z, x, z) ?? way; k = 0; lx = 1e9; }
    }
    return `too long on the way to ${x},${z}: at ${h.x.toFixed(0)},${h.z.toFixed(0)}`;
  };
  const calm = () => { for (let i = 0; i < 60 * 60; i++) { const f = fight(); if (!f) return; step(f); } };
  const spot = (id) => things.SPOTS.find((q) => q.id === id);
  /** Goes to something and uses it. */
  const use = (id) => {
    const q = spot(id), a = (q.ry ?? 0) / DEG, front = q.kind === 'person' || q.kind === 'letterbox' || q.kind === 'chest' ? 1.4 : 0;
    for (let t = 0; t < 4; t++) { const e = go(q.x + Math.sin(a) * front, q.z + Math.cos(a) * front, 0.9); if (e) return e; calm(); for (let i = 0; i < 40; i++) step({}); if (w.near?.id === id) { w.use(); w.take(); if (q.kind === 'person') { w.says(id); w.talked(id); if (w.rules.smith?.(w, id)) while (w.sharpen()); } return ''; } }
    return `cannot use ${id}: near is ${w.near?.id}`;
  };
  const heart = (id) => { const q = spot(id); for (let t = 0; t < 12 && !w.did(id); t++) { const e = go(q.x, q.z - 2.4, 1.6); if (e) return e; calm(); for (let i = 0; i < 600 && !w.did(id); i++) { const f = fight(); if (f) { step(f); continue; } const l = Math.hypot(q.x - h.x, q.z - h.z); if (l > 9) break; step(l > 2.2 ? { x: (q.x - h.x) / l, z: (q.z - h.z) / l } : i % 24 === 0 ? { light: true, x: (q.x - h.x) / l * 0.2, z: (q.z - h.z) / l * 0.2 } : {}); } } return w.did(id) ? '' : `heart ${id} still beats`; };
  const box = (id) => { const e = use(id); return e; };
  const tower = () => {
    const e = go(22, 38.5, 1.2); if (e) return e; calm(); for (let i = 0; i < 60 * 90 && h.y < 66; i++) step({ z: 1 }); if (h.y < 66) return `tower: only ${h.y.toFixed(0)} m high`;
    for (let i = 0; i < 600 && !w.near; i++) { const l = Math.hypot(22 - h.x, 48 - h.z) || 1; step(l > 1 ? { x: (22 - h.x) / l, z: (48 - h.z) / l } : {}); } if (w.near?.id !== 'horn') return 'cannot reach the horn'; w.use(); w.take();
    // Down with the kite.
    for (let i = 0; i < 60 * 60 && h.state !== 'swim' && !(i > 200 && h.state === 'walk' && h.y < 60); i++) step({ x: 0.6, z: 0.8, jump: h.state === 'walk' && i % 60 === 59 || (h.state === 'air' && h.t > 0.3 && i % 20 === 0), hold: true }); return '';
  };
  // From the middle of the court towards each bell, with the horn.
  const bells = () => { for (let t = 0; t < 6 && !w.did('door-hall'); t++) { for (const id of ['bell-1', 'bell-2', 'bell-3']) { const b = spot(id); const e = go(132 + (b.x - 132) * 0.35, 86 + (b.z - 86) * 0.35, 1.4); if (e) return e; calm(); while (h.hornWait) { const f = fight(); step(f ?? {}); } const l = Math.hypot(b.x - h.x, b.z - h.z); step({ x: (b.x - h.x) / l, z: (b.z - h.z) / l }); for (let i = 0; i < 8; i++) step({ x: (b.x - h.x) / l, z: (b.z - h.z) / l }); step({ x: (b.x - h.x) / l, z: (b.z - h.z) / l, horn: true }); for (let i = 0; i < 60; i++) step({}); } } map(w); return w.did('door-hall') ? '' : 'the bells do not open the hall'; };
  const gate = () => { for (let t = 0; t < 5 && !w.did('gate-north'); t++) { const e = go(62, 170, 1.5); if (e) return e; calm(); for (let i = 0; i < 9; i++) step({ z: 1 }); step({ z: 1, horn: true }); for (let i = 0; i < 200; i++) step(fight() ?? {}); } return w.did('gate-north') ? '' : 'the gate stays shut'; };
  const list = TOURS[w.deeds.land]?.tour({ w, h, log, step, fight, go, calm, spot, use, heart, box, map, path, rnd, K }) ?? [['odila', () => use('odila')], ['village', () => box('box-village')], ['tobit', () => use('tobit')], ['heart-hill', () => heart('heart-hill')], ['chest-hill', () => use('chest-hill')], ['tower box', () => box('box-top')], ['horn', tower], ['ansgar', () => use('ansgar')], ['tobit 2', () => use('tobit')], ['hanne', () => use('hanne')], ['sorting box', () => box('box-sorting')], ['bells', bells], ['chest-hall', () => use('chest-hall')], ['light box', () => box('box-light')], ['maren', () => use('maren')], ['heart-shore', () => heart('heart-shore')], ['chest-shore', () => use('chest-shore')], ['maren 2', () => use('maren')], ['shepherd box', () => box('box-shepherd')], ['runa', () => use('runa')], ['heart-wood', () => heart('heart-wood')], ['chest-wood', () => use('chest-wood')], ['runa 2', () => use('runa')], ['gate box', () => box('box-gate')], ['gate', gate]];
  const times = []; for (const [name, f] of list) { const before = w.deeds.time, e = f(); if (e) return { skill, seed, land: w.deeds.land, fault: `${name}: ${e}`, ...log, done: times.join(' ') }; map(w); times.push(`${name} ${Math.round(w.deeds.time - before)}`); }
  return { skill, seed, land: w.deeds.land, minutes: +((w.deeds.time - begun) / 60).toFixed(1), left: w.keep(), ...log, stamps: w.deeds.stamps, blade: w.deeds.blade, seals: h.most, parts: times.join(' | ') };
}
const [, , only, seed, land] = process.argv, out = []; let bad = 0;
// Whatever has been done in whatever order: everybody has words for it.
{
  const missing = new Set();
  for (const land of Object.keys(LANDS).map(Number)) {
    const TALK = enter(land).talk, w = new World({ ...fresh(), land }, (grounds[land] ??= new Ground())), who = things.SPOTS.filter((q) => q.kind === 'person').map((q) => q.id), flags = ['odila', 'chest-hall', 'gate-north', 'door-hall', 'fifth', ...(TOURS[land]?.MARKS ?? []), ...things.SPOTS.filter((q) => q.kind === 'heart').map((q) => q.id), ...who.flatMap((q) => ['met-' + q, 'letter-' + q, 'thanks-' + q])];
    for (let n = 0; n < 6000; n++) { w.deeds.done = flags.filter((_, i) => Math.imul(n * 31 + i * 17 + 7, 2654435761) >>> 31); w.deeds.bag = w.rules.letters.filter((q, i) => !w.did('letter-' + q) && (n >> (i % 5)) & 1); w.deeds.horn = n % 3 > 0; for (const q of who) if (!TALK[w.says(q)]) missing.add(w.says(q)); if (!WORDS[w.goal.key]) missing.add(w.goal.key); }
    for (const q of things.SPOTS) { if (q.kind === 'read' && !TALK[q.id]) missing.add(q.id); if (q.kind === 'read' && q.what && !WORDS[q.what]) missing.add(q.what); if ((q.kind === 'letterbox' || q.kind === 'person') && !WORDS[q.id]) missing.add(q.id); }
    for (const q of [`end${land > 1 ? land : ''}`, `endText${land > 1 ? land : ''}`]) if (!WORDS[q]) missing.add(q);
  }
  if (missing.size) { bad++; console.log('FAIL no words for', [...missing].join(' ')); }
}
for (const k of only ? [only] : Object.keys(SKILL)) for (const q of seed ? [Number(seed)] : [1, 2]) {
  let d = TOURS[land] ? { ...fresh(), ...TOURS[land].COMES } : fresh();
  for (;;) { const { left, ...r } = play(k, q, d); out.push(r); if (r.fault) bad++; console.log(JSON.stringify(r)); if (r.fault || land || !TOURS[r.land + 1]) break; const { x, y, z, yaw } = TOURS[r.land + 1].COMES; d = { ...left, land: r.land + 1, x, y, z, yaw }; }
}
// Neither a walk without danger nor a wall for beginners.
const of = (k, f, n) => { const l = out.filter((r) => r.skill === k && r.land === n && !r.fault); return l.length ? l.reduce((a, r) => a + r[f], 0) / l.length : NaN; };
if (!only) for (const n of land ? [Number(land)] : [1, ...Object.keys(TOURS).map(Number)]) { console.log(`land ${n}: deaths: beginner ${of('beginner', 'deaths', n)}, usual ${of('usual', 'deaths', n)}, good ${of('good', 'deaths', n)}; prices ${PRICE}`); if (of('beginner', 'deaths', n) > 12 || of('good', 'deaths', n) > 1.5 || of('beginner', 'hits', n) < 5) { bad++; console.log('FAIL the fights are too hard or too soft'); } }
process.exit(bad ? 1 : 0);
