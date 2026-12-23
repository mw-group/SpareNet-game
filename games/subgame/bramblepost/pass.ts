// Bramblepost, what is special about the high pass: a cable with cabins that three levers move, and that runs by itself once the
// bell line is free; a sledge for the long slope. No drawing; the pictures are in look4.ts. Where the cable hangs stands in rope.ts.

import type { Wish } from './hero';
import { CABIN, FOUR, LINE_Z, MAST, ropeAt, ROPE, SLOPE, STRETCHES } from './rope';
import { solidsOf, SPOTS, type Rules, type Solid, type Spot } from './things';
import type { World } from './world';

const DEG = 180 / Math.PI;
/** Metres a second of the running cable; seconds of one pull; where whoever rides along has to get off. */
const RUN = 4, PULL = 2.4, LAST = 176;
const FROM = ROPE[0][0], LONG = ROPE[ROPE.length - 1][0] - FROM, BEND0 = Math.PI * ROPE[0][2], BEND1 = Math.PI * ROPE[ROPE.length - 1][2], LOOP = 2 * LONG + BEND0 + BEND1;
/** Where one is after `s` metres of the loop: out on the south side, round the far wheel, back, round the wheel in the station. */
function along(s: number): [x: number, off: number, back: boolean, turn: number] {
  if (s < LONG) return [FROM + s, -ropeAt(FROM + s).off, false, 90];
  if ((s -= LONG) < BEND1) { const a = (s / BEND1) * Math.PI, q = BEND1 / Math.PI; return [FROM + LONG + Math.sin(a) * q, -Math.cos(a) * q, true, 90 - a * DEG]; }
  if ((s -= BEND1) < LONG) return [FROM + LONG - s, ropeAt(FROM + LONG - s).off, true, -90];
  const a = ((s - LONG) / BEND0) * Math.PI, q = BEND0 / Math.PI; return [FROM - Math.sin(a) * q, Math.cos(a) * q, true, -90 - a * DEG];
}
export interface Cabin { x: number; y: number; z: number; /** Degrees it leans and which way it looks, for the eye. */ swing: number; turn: number; stretch: number; at: number; /** Metres round the loop, once the cable runs. */ s: number; solids: Solid[] }
export interface Sledge { x: number; y: number; z: number; yaw: number; pitch: number; v: number; vy: number; t: number; aboard: boolean; slow: number; away: number }
export interface Pass {
  cabins: Cabin[]; /** How far every stretch is off now, and which of its places it is on its way to. */ off: number[]; to: number[]; pulled: number[];
  /** Metres the running cable has gone. */ way: number; runs: boolean; sledge: Sledge;
}
export const pass = (w: World): Pass => w.own as Pass;
const TOP = { x: -54.6, z: -84.4, yaw: Math.atan2(SLOPE.points[1][0] - SLOPE.points[0][0], SLOPE.points[1][1] - SLOPE.points[0][1]) * DEG };

/** The bell line is free and the post is out of cabin four: from then on the cabins go round all day. */
export const running = (w: World): boolean => w.did('heart-mast') && w.did('chest-four');
export const sledgeThere = (w: World): boolean => w.did('heart-slope');
const good = (k: number): string => 'stretch-' + (k + 1);

/** Sets a cabin on the rope, which runs `off` metres beside the middle. */
function hang(w: World, c: Cabin, x: number, off = -ropeAt(x).off): void {
  const z = LINE_Z + off, y = ropeAt(x).y;
  if (c.solids.length) w.place.solids.shift(c.solids, x - c.x, y - c.y, z - c.z); else { c.solids = solidsOf('m4-cabin', x, y, z, 90); for (const s of c.solids) s.b *= CABIN.long; w.place.solids.add(c.solids); }
  c.x = x; c.y = y; c.z = z;
}
/** Whether somebody stands on the roof of this cabin. */
const rides = (w: World, c: Cabin): boolean => { const h = w.hero; return h.grounded && Math.abs(h.x - c.x) < 1.25 * CABIN.long + 0.12 && Math.abs(h.z - c.z) < 1.07 && Math.abs(h.y - c.y - CABIN.roof) < 0.45; };

function pull(w: World, s: Spot): void {
  const o = pass(w), k = STRETCHES.findIndex((q) => q.lever === s.id), q = STRETCHES[k]; if (o.pulled[k] > 0) return;
  o.to[k] = (o.to[k] + 1) % q.off.length; o.pulled[k] = PULL; const right = q.off[o.to[k]] === 0;
  if (right) w.mark(good(k)); else w.deeds.done = w.deeds.done.filter((d) => d !== good(k));
  w.say({ t: 'own', name: 'lever', spot: s, n: right ? 1 : 0 });
}
/** The chest that stood on the roof of cabin four is no longer in the way. */
function clear(w: World): void { const q = SPOTS.find((s) => s.id === 'chest-four')!; for (const s of w.place.solids.near(q.x, q.z)) if (s.x === q.x && s.z === q.z) s.gone = true; }
function cable(w: World, dt: number): void {
  const o = pass(w), h = w.hero, runs = running(w);
  if (runs) {
    // Cabin four goes first. The others fall back until all are equally far from one another; that takes some minutes.
    const n = o.cabins.length, slot = (i: number): number => (((o.way - (i * LOOP) / n) % LOOP) + LOOP) % LOOP;
    if (!o.runs) { o.runs = true; o.cabins.sort((a, b) => b.x - a.x); o.way = o.cabins[0].x - FROM; for (const c of o.cabins) c.s = c.x - FROM; clear(w); w.say({ t: 'own', name: 'cable' }); }
    o.way = (o.way + RUN * dt) % LOOP;
    o.cabins.forEach((c, i) => {
      if (!dt) c.s = slot(i); const late = ((slot(i) - c.s + LOOP * 1.5 - 30) % LOOP) - LOOP / 2 + 30, more = i ? Math.max(0.3, Math.min(1.6, 1 + late / 15)) : 1; c.s = (c.s + RUN * dt * more) % LOOP;
      const [x, off, back, turn] = along(c.s); c.turn = turn;
      // Whoever stands on the roof goes along, as far as the ledge before the gate in the rock; there the cabin goes on alone.
      const on = rides(w, c), ax = c.x, ay = c.y, az = c.z; hang(w, c, x, off);
      if (on && Math.abs(x - ax) < 1) { if (x < LAST || back) h.x += x - ax; h.z += c.z - az; h.y += c.y - ay; }
      c.swing = Math.sin(w.deeds.time * 1.3 + i * 2) * 2.5;
    });
    return;
  }
  STRETCHES.forEach((q, k) => {
    if (o.pulled[k] <= 0) return;
    o.pulled[k] = Math.max(0, o.pulled[k] - dt); const from = q.off[(o.to[k] + q.off.length - 1) % q.off.length], t = 1 - o.pulled[k] / PULL, e = t * t * (3 - 2 * t); o.off[k] = from + (q.off[o.to[k]] - from) * e;
    for (const c of o.cabins) if (c.stretch === k) { hang(w, c, c.at + o.off[k]); c.swing = Math.sin(t * 9 + c.at) * 7 * (1 - t); }
    if (!o.pulled[k]) w.say({ t: 'own', name: 'halt', n: k });
  });
}

// ───────── the sledge ─────────
function home(o: Pass, w: World): void { Object.assign(o.sledge, { x: TOP.x, z: TOP.z, y: w.ground.at(TOP.x, TOP.z), yaw: TOP.yaw, pitch: 0, v: 0, vy: 0, t: 0, aboard: false, slow: 0, away: 0 }); }
/** One step on the sledge instead of a step on foot. False: nobody sits on it. */
function ride(w: World, dt: number, wish: Wish): boolean {
  const s = pass(w).sledge, h = w.hero, g = w.ground; if (!s.aboard) return false;
  const off = (name: string): boolean => { s.aboard = false; s.away = 0; h.vx = Math.sin(s.yaw / DEG) * s.v * 0.5; h.vz = Math.cos(s.yaw / DEG) * s.v * 0.5; w.say({ t: 'own', name, x: s.x, y: s.y, z: s.z }); return false; };
  if (h.state === 'down' || h.state === 'hurt') return off('off');
  if (wish.jump && s.t > 0.4) return off('off');
  s.t += dt;
  const a = s.yaw / DEG, sx = Math.sin(a), sz = Math.cos(a), k = g.slope(s.x, s.z, 1.2), rise = k.x * sx + k.z * sz, low = g.at(s.x, s.z), air = s.y > low + 0.08;
  // It pulls to the left. The stick turns it where it points; back is the brake.
  const len = Math.min(1, Math.hypot(wish.x, wish.z)), way = Math.atan2(wish.x, wish.z) * DEG, d = ((((way - s.yaw + 180) % 360) + 360) % 360) - 180, back = len > 0.3 && Math.abs(d) > 125;
  if (!air) {
    if (len > 0.15 && !back) s.yaw += Math.max(-85 * dt, Math.min(85 * dt, d)) * len; s.yaw -= 9 * dt * Math.min(1, s.v / 7);
    // Snow beside the slope is deep, and the sledge follows the fall of the land a little by itself.
    s.v += (-rise * 11 - 0.5 - s.v * s.v * 0.011 - (back ? 7 : 0)) * dt; s.yaw += Math.max(-1, Math.min(1, -(k.x * sz - k.z * sx) * 3)) * 26 * dt;
    if (s.t < 0.9) s.v = Math.max(s.v, 3.4);
  }
  s.v = Math.max(0, Math.min(17, s.v));
  const p = { x: s.x + sx * s.v * dt, z: s.z + sz * s.v * dt }, hit = w.place.push(p, s.y, 0.6, 1.2, 0.35), next = g.at(p.x, p.z);
  if ((hit && hit.nx * sx + hit.nz * sz < -0.5) || (next - s.y) > Math.max(0.12, s.v * dt * 1.4)) { const hard = s.v > 6; if (hard) { h.safe = Math.max(h.safe, 0.6); return off('tumble'); } s.v *= 0.5; s.yaw += d > 0 ? 40 * dt : -40 * dt; } else { s.x = p.x; s.z = p.z; }
  const m = 192; s.x = Math.max(-m, Math.min(m, s.x)); s.z = Math.max(-m, Math.min(m, s.z));
  // It follows the ground until that falls away faster than the sledge would fall; then it flies a little.
  const y = g.at(s.x, s.z); s.vy -= 20 * dt; const fly = s.y + s.vy * dt;
  if (fly > y + 0.01) s.y = fly; else { const on = Math.max(-9, Math.min(5, (y - low) / dt)); if (air && s.vy - on < -3.5) w.say({ t: 'own', name: 'bump', x: s.x, y, z: s.z }); s.y = y; s.vy = on; }
  s.pitch += ((air ? 4 : -Math.atan(rise) * DEG) - s.pitch) * Math.min(1, dt * 9);
  s.slow = s.v < 0.7 && s.t > 1.2 ? s.slow + dt : 0; if (s.slow > 0.5) return off('off');
  h.t += dt; h.safe = Math.max(h.safe, 0.1); h.x = s.x; h.z = s.z; h.y = s.y + 0.34; h.yaw = s.yaw; h.vx = h.vy = h.vz = 0; h.grounded = true; h.breath = Math.min(h.lungs, h.breath + 30 * dt);
  return true;
}

export const rules: Rules = {
  letters: ['halvar', 'signe', 'tove'],
  favours: { halvar: 'heart-mast', signe: 'heart-spring', tove: 'heart-slope' },
  needs: { 'gate-pass': 'chest-four' },
  songs: [['station', 30, 'ruin'], ['hamlet', 40, 'village']],
  goal(w) {
    if (!w.did('met-halvar')) return { key: 'goal4-halvar', spot: 'halvar' };
    if (!w.did('chest-four')) { const k = STRETCHES.findIndex((_, i) => !w.did(good(i))); return k >= 0 ? { key: 'goal4-cabins', spot: STRETCHES[k].lever } : { key: 'goal4-four', spot: 'chest-four' }; }
    if (w.deeds.bag.length) return { key: 'goal4-letters', spot: w.deeds.bag[0] };
    if (!w.did('gate-pass')) return { key: 'goal4-gate', spot: 'gate-pass' };
    return null;
  },
  says(w, id) {
    if (id === 'postman') return w.did('met-postman') ? 'postman-after' : 'postman-letter';
    if (id === 'halvar' && !w.did('met-halvar')) return 'halvar-1';
    if (w.deeds.bag.includes(id)) return null;
    if (id === 'halvar' && !w.did('letter-halvar')) return 'halvar-2';
    if (id === 'signe' && w.did('thanks-signe') && w.did('thanks-tobit')) return 'signe-after-tobit';
    return null;
  },
  begin(w) {
    w.place.sea = 5;
    const o: Pass = { cabins: [], off: [], to: [], pulled: [0, 0, 0], way: 0, runs: running(w), sledge: { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, v: 0, vy: 0, t: 0, aboard: false, slow: 0, away: 0 } }; w.own = o;
    STRETCHES.forEach((q, k) => { o.to[k] = w.did(good(k)) ? q.off.length - 1 : 0; o.off[k] = q.off[o.to[k]]; for (const at of q.at) o.cabins.push({ x: 0, y: 0, z: 0, swing: 0, turn: 90, stretch: k, at, s: 0, solids: [] }); });
    o.cabins.push({ x: 0, y: 0, z: 0, swing: 0, turn: 90, stretch: -1, at: FOUR, s: 0, solids: [] });
    for (const c of o.cabins) hang(w, c, c.at + (o.off[c.stretch] ?? 0));
    for (const s of SPOTS) if (s.kind === 'lever') w.place.solids.add(solidsOf('m4-lever-base', s.x, w.yOf(s), s.z, s.ry ?? 0));
    w.place.solids.add(solidsOf('m4-mast', MAST.x - 0.35, MAST.y, MAST.z, MAST.ry));
    home(o, w); if (running(w)) { clear(w); cable(w, 0); }
  },
  hides: (w, s) => s.id === 'chest-four' && running(w),
  moved: (w) => { pass(w).sledge.aboard = false; },
  move: (w, dt, wish) => ride(w, dt, wish),
  step(w, dt) {
    cable(w, dt); const s = pass(w).sledge, h = w.hero;
    // Left alone it is brought up again as soon as nobody looks.
    if (!s.aboard && (s.x !== TOP.x || s.z !== TOP.z) && ((s.away += dt) > 14 || Math.hypot(s.x - h.x, s.z - h.z) > 45)) home(pass(w), w);
  },
  quiet: (w) => pass(w).sledge.aboard,
  reach(w, s) { const o = pass(w); return s.kind === 'lever' ? !running(w) && o.pulled[STRETCHES.findIndex((q) => q.lever === s.id)] <= 0 : s.kind === 'sledge' && sledgeThere(w) && !o.sledge.aboard && o.sledge.x === TOP.x; },
  hand: (_w, s) => (s.kind === 'lever' || s.kind === 'sledge' ? s.kind : null),
  use(w, s) {
    if (s.kind === 'lever') pull(w, s);
    else if (s.kind === 'sledge') { const q = pass(w).sledge; q.aboard = true; q.t = q.slow = 0; w.say({ t: 'own', name: 'aboard', x: q.x, y: q.y, z: q.z }); }
    else return false;
    return true;
  },
};

