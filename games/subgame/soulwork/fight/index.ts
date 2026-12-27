// The rules of the fight, without a picture: heroStep and foeStep turn wishes and orders into blows, rolls and guards and say how
// fast a body wants to go; walk.ts carries it; land() then settles who has hit whom. Called once each per step, in this order.
//
// What a blow does to a body: its damage; its `push`, which wears the balance down until the body stands open for an execution; and,
// when its `force` is greater than the body's firmness, it breaks off what the body is doing. A foe caught late in its recovery is
// not freed from it by a small blow: being hit is never better than not being hit.

import type { Body, Field, HeroBody, Order, Wish } from '../types';
import { DEG, STEP } from '../types';
import { carries as runsIn } from '../iron';
import { angle, bearing, flat, gap, length, meet, touches, turned } from './reach';
import type { Act, Build, Common, Drop, Edge, Falling, Grade, Load, Lump, Mind, Move, Pool, Post, Rope, Shield, Shot, Sort, Toss } from './types';
import { hold, spot, tie } from './rope';

export { angle, bearing, flat, gap } from './reach';
export type { Build, Common, Drop, Falling, Lump, Move, Pool, Rope, Shield, Shot, Sort, Toss } from './types';

const LOADS: Load[] = ['light', 'even', 'heavy', 'pressed'];
/** An execution is possible from this near and this far off the nose; a stab in the back, within this angle of the back. */
const NEAR = 1.5, AHEAD = 60, BACK = 50;
/** Degrees to each side which a raised guard covers. */
const COVER = 80;
/** Metres a second faster or slower within a second. */
const START = 34, HALT = 46;

let C: Common;
/** Hand in the numbers that hold for everybody, once they are there: `common` of content/blows.ts. */
export function prepare(common: Common): void { C = common; }

const mind = (b: Body): Mind => b.fight as Mind;
const fresh = (build: Build | null, sort: Sort | null, moves: Record<string, Move>, grade: Grade): Mind => ({
  build, sort, moves, mv: null, grade, held: 0, times: 1, touched: new Set(), hooked: null, past: null, scraped: null, up: 0, off: 9, fresh: true, want: '', wantT: 0, holding: false,
  dx: 0, dz: 0, sx: 0, sz: 0, left: 0, straight: false, gx: 0, gz: 0, calm: 9, rest: 9, runT: 0, rolledT: 9, winded: false, plunge: false, bitten: false, pair: null, door: null, row: 0, toss: '', aim: null, shots: [], shot: 1, tap: -1, swing: 0, keen: 0, cracked: false, pads: [], pools: [], lumps: [], post: null, rope: null, coat: 0, poured: false, print: '', shell: null, landed: 0, took: 0, out: 0, nails: [], stuck: 0, tied: null, lift: null, drain: 0, slip: null, slid: false, daze: 0, wall: 0, into: null, deep: 0, since: 9,
});
const body = (sort: string, r: number, tall: number, hp: number, poise: number): Body => ({
  id: 0, sort, key: '', x: 0, y: 0, z: 0, face: 0, r, tall, stance: 'idle', t: 0, way: 'ground', wayT: 0, move: '', landed: '', vx: 0, vz: 0, vy: 0, from: 0,
  hp, hpMax: hp, poise, poiseMax: poise, load: 1, pace: 1, stop: 0, lift: 0, running: false, guard: false, target: null,
});

// ───────── Bodies ─────────

export function heroBody(build: Build): HeroBody {
  const b: HeroBody = { ...body('hero', 0.35, 1.8, build.hp, 40), stamina: build.stamina, staminaMax: build.stamina, drinks: build.drinks, busy: 'free' };
  b.fight = fresh(build, null, build.moves, C.grades[build.load]);
  refit(b, build);
  return b;
}
/** The hero wears or carries something else. What he is doing right now goes on as it began. */
export function refit(b: HeroBody, build: Build): void {
  const m = mind(b), grown = build.hp - b.hpMax;
  if (!build.stands) m.post = null;
  m.build = build; m.moves = build.moves; b.load = LOADS.indexOf(build.load) as Body['load']; if (b.stance === 'idle') m.grade = C.grades[build.load];
  b.hpMax = build.hp; if (b.hp > 0) b.hp = Math.min(b.hpMax, Math.max(1, b.hp + Math.max(0, grown)));
  b.staminaMax = build.stamina; b.stamina = Math.min(b.stamina, b.staminaMax);
}
export function foeBody(id: string, sort: Sort): Body {
  const b = body(id, sort.radius, sort.tall ?? 1.8, sort.hp, sort.poise);
  b.fight = fresh(null, sort, sort.moves, C.grades.even);
  return b;
}
/** Whole again: after a rest, after waking. */
export function refresh(b: Body): void {
  const m = mind(b);
  b.fight = fresh(m.build, m.sort, m.sort?.moves ?? m.moves, m.build ? C.grades[m.build.load] : m.grade);
  b.hp = b.hpMax; b.poise = b.poiseMax; b.stop = 0; b.lift = 0; b.pace = 1; b.grown = undefined; b.mired = 0; stance(b, 'idle'); b.guard = b.running = false;
  if (isHero(b)) { b.stamina = b.staminaMax; b.drinks = (m.build as Build).drinks; b.gulps = 0; b.busy = 'free'; }
}
export const isHero = (b: Body): b is HeroBody => b.sort === 'hero';

/** He stands somewhere else now, turned round: what he is doing goes on in the new direction. `way` turns a direction on the ground. */
export function turnBy(b: Body, turn: number, way: (x: number, z: number) => [number, number]): void {
  const m = mind(b); b.face += turn; b.target = null; m.rope = null; [b.vx, b.vz] = way(b.vx, b.vz); [m.dx, m.dz] = way(m.dx, m.dz); [m.sx, m.sz] = way(m.sx, m.sz); [m.gx, m.gz] = way(m.gx, m.gz);
}

// ───────── Beginning and ending ─────────

function stance(b: Body, s: Body['stance'], move = ''): void { b.stance = s; b.t = 0; b.move = move; }
/** What is in his left hand now: a window without its glass is another thing. */
function guardOf(m: Mind): Shield | null { if (m.post && m.build?.stands?.bare) return null; const S = m.build?.shield ?? null; return S?.glass && m.cracked ? S.glass.then : S; }
/** The blow after a deflect. */
function keen(m: Mind): number { const k = m.keen > 0 ? m.build?.sting ?? 1 : 1; m.keen = 0; return k; }
function act(b: Body): Act | null { return (C.acts as Record<string, Act>)[b.move] ?? null; }
function free(b: Body): void { const m = mind(b); stance(b, 'idle'); m.mv = null; m.pair = null; m.past = null; b.landed = ''; if (isHero(b)) b.busy = b.guard ? 'guard' : 'free'; }
/** Something is done to it: whatever it was about to do is over. */
function suffer(b: Body, s: Body['stance'], move: string): void {
  const m = mind(b); m.mv = null; m.pair = null; m.past = null; m.want = ''; m.gx = m.gz = 0; b.running = false; b.guard = false; stance(b, s, move);
  if (isHero(b)) b.busy = s === 'down' ? 'down' : 'hurt';
}
function push(b: Body, x: number, z: number, metres: number, straight = false): void { const m = mind(b), d = Math.hypot(x, z) || 1; if (metres > 0.02) { m.sx = x / d; m.sz = z / d; m.left = metres; m.straight = straight; } }
/** Away from b; what goes straight goes where b looks. */
function drive(b: Body, mv: Move, o: Body, metres: number): void { if (mv.straight) push(o, Math.sin(b.face / DEG), Math.cos(b.face / DEG), metres, true); else push(o, o.x - b.x, o.z - b.z, metres); }
/** Metres a second of a push that is meant to be seen. */
const DRIVES = 7;
/** Something stood in the way of whoever was driven: it does not know for a while where it is. */
function dazed(f: Field, b: Body): void { const m = mind(b), secs = m.wall; m.wall = 0; if (!secs || b.stance === 'dead' || b.stance === 'open' || m.pair) return; suffer(b, 'hurt', 'hurt-big'); m.daze = secs; f.tell({ t: 'dazed', who: b, at: { x: b.x, y: b.y + 1.2, z: b.z } }); }
/** A shove spends itself: fast at first. */
function shoved(f: Field, b: Body, dt: number): void {
  const m = mind(b); if (m.left <= 0) return;
  if (m.straight) { const to = f.ground.move(b.x, b.z, b.y, m.sx * 0.15, m.sz * 0.15, b.r); if (Math.hypot(to.x - b.x - m.sx * 0.15, to.z - b.z - m.sz * 0.15) > 0.03) { m.left = 0; dazed(f, b); return; } }
  if (m.left < 0.03) m.wall = 0;
  const step = Math.min(m.left, Math.min(Math.max(m.left * 11, 0.5), m.straight ? DRIVES : 999) * dt); m.left -= step; b.vx += m.sx * step / dt; b.vz += m.sz * step / dt;
}
/** Nobody stands in anybody. The heavier one stays. */
function apart(f: Field, b: Body, dt: number): void {
  const m = mind(b); if (m.pair || b.hidden) return;
  for (const o of b === f.hero ? f.foes : [f.hero, ...f.foes]) {
    if (o === b || o.hidden || o.stance === 'dead' || Math.abs(o.y - b.y) > 1.5) continue;
    if (mind(b === f.hero ? b : o).past?.foe === (b === f.hero ? o : b) && (b === f.hero || o === f.hero)) continue;
    const d = flat(o, b), over = b.r + o.r - d; if (over <= -0.4) continue;
    const mass = (q: Body): number => (isHero(q) ? 1 : q.r * q.r * 6 / Math.max(0.01, mind(q).sort?.mass ?? 1)), share = mass(o) / (mass(o) + mass(b)), v = over > 0.01 ? Math.min((over - 0.01) * share / dt * 0.3, 4) : 0;
    const x = d > 0.01 ? (b.x - o.x) / d : Math.sin(b.id), z = d > 0.01 ? (b.z - o.z) / d : Math.cos(b.id);
    // It goes no nearer than to the skin, so that nothing trembles where two of them touch.
    const into = b.vx * x + b.vz * z, most = Math.min(0, over / dt), less = Math.max(0, most - into) + v; b.vx += x * less; b.vz += z * less;
  }
}
/** Nor in a block of lead, but for whoever threw it. As above: only the way into it is taken off. */
function beside(f: Field, b: Body, dt: number): void {
  if (b.hidden) return; const M = mind(f.hero), P = M.post; if (!M.lumps.length && !P) return;
  for (const l of P ? [...M.lumps, { ...P, down: !P.down, by: null }] : M.lumps) {
    if (!l.down || l.by === b || Math.abs(l.y - b.y) > 1.5) continue;
    const d = Math.hypot(b.x - l.x, b.z - l.z), over = b.r + l.r - d; if (over <= -0.4) continue;
    const x = d > 0.01 ? (b.x - l.x) / d : 1, z = d > 0.01 ? (b.z - l.z) / d : 0, into = b.vx * x + b.vz * z, less = Math.max(0, Math.min(0, over / dt) - into) + (over > 0.01 ? Math.min((over - 0.01) / dt * 0.3, 4) : 0);
    b.vx += x * less; b.vz += z * less;
  }
}
function face(b: Body, to: number, speed: number, dt: number): void { const d = angle(to - b.face), s = speed * dt; b.face = angle(b.face + (Math.abs(d) <= s ? d : Math.sign(d) * s)); }
const ahead = (b: Body, v: number): void => { b.vx += Math.sin(b.face / DEG) * v; b.vz += Math.cos(b.face / DEG) * v; };

const small = (o: Body): boolean => { const s = coat(o); return !s?.big && s?.mass !== 0; };
/** The way past whoever stands before him, metres a second along x and z; null when nobody does, or nobody one can get past. */
function by(f: Field, h: HeroBody, mv: Move, v: number, dt: number): [number, number] | null {
  const m = mind(h);
  if (!m.past) {
    const far = (mv.steps ?? []).reduce((n, q) => n + q[2], 0); let near = far;
    for (const o of f.foes) { const d = gap(h, o); if (o.stance !== 'dead' && !o.hidden && small(o) && d < near && Math.abs(o.y - h.y) < 1 && Math.abs(angle(bearing(h, o) - h.face)) < 50) { near = d; m.past = { foe: o, x: 0, z: 0, k: 1, leg: 0, to: 0 }; } }
    if (!m.past) return null;
    // Aslant until he is beside it, then on beside it, so many metres farther than it stands; from close by the way is shorter.
    const o = m.past.foe, d = Math.max(0.01, flat(h, o)), wide = h.r + o.r + 0.05, to = bearing(h, o), off = Math.min(48, Math.asin(Math.min(1, wide / d)) * DEG), a = (to - off) / DEG, leg = wide / Math.sin(off / DEG);
    Object.assign(m.past, { x: Math.sin(a), z: Math.cos(a), k: Math.min(1, (leg + Math.max(0, d + (mv.passes as { beyond: number }).beyond - leg * Math.cos(off / DEG))) / far), leg, to: to / DEG });
  }
  const p = m.past, s = v * p.k; if (p.leg <= 0) return [Math.sin(p.to) * s, Math.cos(p.to) * s];
  p.leg -= s * dt; return [p.x * s, p.z * s];
}
/** Past it, he turns round to it. */
function round(h: HeroBody, mv: Move, dt: number): void {
  const p = mv.passes, o = mind(h).past?.foe; if (!p || !o || h.t < p.from || h.t - dt >= p.to) return;
  const d = angle(bearing(h, o) - h.face); face(h, h.face + d, Math.abs(d) / Math.max(dt, p.to - h.t + dt), dt);
}

/** Metres a second a blow goes forward at t. It does not run through whom it is aimed at. */
function stride(f: Field, b: Body, mv: Move, t: number, dt: number): void {
  let v = 0;
  const of = (from: number, to: number, metres: number): void => { if (t >= from && t < to) v += metres / (to - from); };
  if (mv.step) of(mv.from ?? 0, mv.to ?? mv.hit, mv.step);
  for (const s of mv.steps ?? []) of(...s);
  if (mv.passes && v > 0 && b === f.hero) { const w = by(f, f.hero, mv, v, dt); if (w) { b.vx += w[0]; b.vz += w[1]; return; } }
  if (v > 0) for (const o of b === f.hero ? f.foes : [f.hero]) if (o.stance !== 'dead' && gap(b, o) < 0.12 && Math.abs(angle(bearing(b, o) - b.face)) < 60) return;
  if (v) ahead(b, v);
}
function begin(f: Field, b: Body, id: string): boolean {
  const m = mind(b), mv = m.moves[id]; if (!mv) return false;
  stance(b, 'act', id); m.mv = mv; m.held = 0; m.times = 1; m.touched = new Set(); m.hooked = null; m.past = null; m.scraped = null; m.bitten = false; m.tap = -1; b.landed = ''; b.running = false;
  f.tell({ t: 'windup', who: b, move: id });
  return true;
}
/** Goes on through a blow; tells when it is let loose. */
function goOn(f: Field, b: Body, dt: number): void {
  const m = mind(b), mv = m.mv as Move, was = b.t;
  const c = mv.charge;
  if (c && m.holding && was < c.at && was + dt >= c.at && m.held < c.most) { m.held = Math.min(c.most, m.held + dt); m.times = 1 + (c.times - 1) * m.held / c.most; b.t = c.at - 1e-4; return; }
  b.t += dt; if (m.hooked && mv.pull && b.t >= (mv.drags ?? 0)) { const o = m.hooked; m.hooked = null; if (o.stance !== 'dead' && !o.hidden && flat(b, o) < 4) push(o, b.x - o.x, b.z - o.z, flat(b, o) - mv.pull); } if (m.rope && was < mv.hit && b.t >= mv.hit) severs(f, mv);
  if (was < mv.hit && b.t >= mv.hit && (mv.reach > 0 || mv.lob || mv.pours || mv.throws || mv.plants)) { f.tell({ t: 'swing', who: b, move: mv.id }); if (mv.lob) hurl(f, b, mv); if (mv.pours) pour(f, b, mv.pours); if (mv.throws) cast(f, mv, mv.throws); if (mv.plants && b === f.hero) plant(f, mv.plants); }
}

// ───────── The hero ─────────

export function heroStep(f: Field, w: Wish & Toss, dt: number): void {
  const h = f.hero, m = mind(h), B = m.build as Build;
  h.target = w.target && w.target.stance !== 'dead' ? w.target : null;
  listen(h, w);
  if (h.stance === 'dead') { h.t += dt; shoved(f, h, dt); return; }
  if (h.stop > 0) { h.stop -= dt; return; }
  // What is pressed during a blow, a roll, a sip or a throw waits until the hand is free for it; the flask and the throw have to wait for the very end.
  // Two things are not noted down that long: the same sip, roll or throw once more, and a blow pressed as the roll begins; that one made the first great foe harder (39 of 100 won became 22).
  const later = m.want === 'drink' || m.want === 'toss', kept = h.stance === 'act' && (m.mv ? h.t < (later ? m.mv.free : m.mv.next ?? m.mv.free) : h.move !== 'guard-hit' && h.move !== m.want && !((h.move === 'roll' || h.move === 'backstep') && ['roll', 'light', 'heavy'].includes(m.want)));
  if (m.want && !kept && (m.wantT -= dt) <= 0) m.want = '';
  mire(f, dt); if (m.nails.length) fetch(f); if (m.post && !m.post.down && (m.post.left -= dt) <= 0) topple(f);
  m.rest += dt; m.calm += dt; m.rolledT += dt; m.keen = Math.max(0, m.keen - dt); m.since += dt;
  shield(h, w, dt);
  if (h.stance === 'idle') walking(f, w, dt); else busy(f, w, dt);
  breath(f, B, dt);
  h.clings = !!B.pegged && (h.stance === 'hurt' || h.stance === 'down' || h.stance === 'open' || h.move === 'guard-hit' || m.left > 0);
  if (m.pools.length || m.slip) slides(f, h, dt);
  shoved(f, h, dt); apart(f, h, dt); beside(f, h, dt); tethered(f, dt);
}
/** While the hero falls: only what he wants is noted. A light blow wanted in the air is struck on landing. */
export function heroFalls(f: Field, w: Wish, dt = STEP): void {
  const h = f.hero, m = mind(h); if (m.want && (m.wantT -= dt) <= 0) m.want = ''; listen(h, w); if (h.stance === 'idle' && w.light && m.moves['fall-hit']) m.plunge = true;
  // Whoever jumps after a pillow means to land on it: he turns towards one that lies near where he would come down.
  let best: { x: number; z: number } | null = null, near = 6, left = 0;
  for (const q of m.pads) {
    const d = h.y - q.y; if (d < 0.5) continue;
    const t = (Math.sqrt(h.vy * h.vy + 2 * PULLS * d) - h.vy) / PULLS, off = Math.hypot(h.x + h.vx * t - q.x, h.z + h.vz * t - q.z);
    if (off < near) { near = off; best = q; left = t; }
  }
  if (best && left > dt) { const ax = (best.x - h.x) / left - h.vx, az = (best.z - h.z) / left - h.vz, a = Math.hypot(ax, az), k = a > 0 ? Math.min(1, 14 * dt / a) : 0; h.vx += ax * k; h.vz += az * k; }
  // Light, with something wide over his head: down slowly, and a little to where he wants. Opened too late it does not help any more.
  h.guard = !!guardOf(m)?.floats && w.guard && !m.plunge && m.build?.load === 'light' && (h.stance === 'idle' || h.stance === 'act'); if (!h.guard) return;
  m.up = 9; m.off = 0; m.fresh = false; if (h.vy > FLOAT) h.vy = Math.max(FLOAT, h.vy - 45 * dt); if (h.vy < FLOAT + 1) h.from = Math.min(h.from, h.y + 1);
  const n = Math.max(1, Math.hypot(w.x, w.z)), k = 1 - Math.exp(-2.5 * dt); h.vx += (w.x / n * 2.6 - h.vx) * k; h.vz += (w.z / n * 2.6 - h.vz) * k;
  if (h.target) face(h, bearing(h, h.target), 300, dt); else if (Math.hypot(w.x, w.z) > 0.3) face(h, Math.atan2(w.x, w.z) * DEG, 200, dt);
}
/** Metres a second one comes down with it. */
const FLOAT = 3;
/** How far a rush drives him back behind his shield, by burden. */
const HEFT = [1.35, 1, 0.55, 0.2];
/** How fast he falls: the same as in walk.ts. */
const PULLS = 19;

function listen(h: HeroBody, w: Wish & Toss): void {
  const m = mind(h);
  if (w.toss) m.toss = w.toss; m.aim = w.aim ?? null;
  const want: Mind['want'] = w.roll ? 'roll' : w.heavy ? 'heavy' : w.light ? 'light' : w.drink ? 'drink' : w.toss ? 'toss' : '';
  if (want) { m.want = want; m.wantT = C.buffer; }
  // The first press after the blow counts: hammering on it is always too early.
  if ((w.light || w.heavy) && m.tap < 0 && m.mv?.beat && h.stance === 'act' && h.t >= m.mv.miss) m.tap = h.t;
  m.holding = w.heavyHold;
  if (w.guardPress) m.fresh = m.off >= C.fresh;
}
/** The guard is up as soon as the hand is free for it; its first moments turn a blow aside. */
function shield(h: HeroBody, w: Wish, dt: number): void {
  const m = mind(h), a = m.mv, late = act(h)?.block ?? Infinity;
  const can = !!guardOf(m) && (h.stance === 'idle' || (h.move === 'guard-hit' && h.stance === 'act') || (h.stance === 'act' && !!a && (h.t >= (a.block ?? a.free) || h.t < (a.cover ?? 0))) || (!a && h.stance !== 'open' && h.t >= late));
  const up = can && w.guard;
  if (up && !h.guard) { m.up = 0; if (m.off >= C.fresh) m.fresh = true; } else if (up) m.up += dt;
  if (up) m.off = 0; else m.off += dt;
  h.guard = up; h.lying = up && !!guardOf(m)?.lies && m.up >= FLAT;
}
/** Seconds it takes him to lie down under a slab, and to stand up again. */
const FLAT = 0.3;
const rising = (h: HeroBody): boolean => { const m = mind(h); return !h.guard && m.off < FLAT && m.up >= FLAT && !!guardOf(m)?.lies; };
/** Whether what he holds up is between him and what comes from there, so many degrees off his nose. */
const covers = (h: HeroBody, S: Shield | null, off: number): boolean => !!S && h.guard && (S.lies ? !!h.lying : Math.abs(off) < COVER);
function breath(f: Field, B: Build, dt: number): void {
  const h = f.hero, m = mind(h);
  if (h.running) return;
  if (m.rest > B.breath && (h.stance === 'idle' || (h.stance === 'act' && (h.move === 'drink' || h.move === 'guard-hit')))) h.stamina = Math.min(h.staminaMax, h.stamina + B.back * (h.guard ? 0.35 : 1) * (B.still && h.stance === 'idle' && Math.hypot(h.vx, h.vz) < 0.1 ? B.still : 1) * dt);
  if (h.stamina > h.staminaMax * 0.25) m.winded = false;
  if (m.calm > C.calm) h.poise = Math.min(h.poiseMax, h.poise + h.poiseMax * C.whole * dt);
}
/** Whoever still has a little may do a big thing once; then he has nothing. */
function spend(f: Field, cost: number): boolean {
  const h = f.hero, m = mind(h);
  if (h.stamina <= 0.5) { m.want = ''; f.tell({ t: 'tired', who: h }); return false; }
  h.stamina = Math.max(0, h.stamina - cost); m.rest = h.stamina > 0 ? 0 : -0.35; return true;
}

function walking(f: Field, w: Wish, dt: number): void {
  const h = f.hero, m = mind(h), grade = gradeOf(h);
  h.t += dt; h.move = ''; h.busy = h.guard ? 'guard' : 'free'; m.grade = grade;
  // Under the slab he neither walks nor turns; he has to let it go first, and to get up.
  if (h.guard && guardOf(m)?.lies || rising(h)) { m.gx = m.gz = 0; h.running = false; m.runT = 0; return; }
  if (m.want && answer(f, w)) return;
  const n = Math.min(1, Math.hypot(w.x, w.z)), S = C.speed;
  const run = w.run && n > 0.3 && !h.guard && grade.run > 0 && !m.winded && h.stamina > 0;
  h.running = run; m.runT = run ? m.runT + dt : 0;
  if (run) { h.stamina = Math.max(0, h.stamina - C.cost.run * dt); m.rest = 0; if (h.stamina === 0) { m.winded = true; f.tell({ t: 'tired', who: h }); } }
  const top = (run ? S.run : h.guard ? S.guard : n < 0.5 ? S.walk : S.jog) * (grade.run || 0.6), v = n > 0.08 ? (run ? top : n < 0.5 ? top * n * 2 : top * n) : 0;
  const tx = n > 0.08 ? w.x / Math.hypot(w.x, w.z) * v : 0, tz = n > 0.08 ? w.z / Math.hypot(w.x, w.z) * v : 0;
  const dx = tx - m.gx, dz = tz - m.gz, d = Math.hypot(dx, dz), a = (v > 0 ? START : HALT) * (grade.run || 0.6) * dt, k = d <= a ? 1 : a / d;
  m.gx += dx * k; m.gz += dz * k; h.vx += m.gx; h.vz += m.gz;
  const o = h.target;
  if (o && !run) face(h, bearing(h, o), 720, dt); else if (v > 0) face(h, Math.atan2(w.x, w.z) * DEG, run ? 540 : 900, dt);
}
/** Begins what was wanted. True when something began. */
function answer(f: Field, w: Wish): boolean {
  const h = f.hero, m = mind(h), want = m.want;
  if (want === 'roll') { m.want = ''; return roll(f, w); }
  if (want === 'drink') { m.want = ''; if ((m.build as Build).drinks <= 0) return false; if (h.drinks <= 0 && !swallows(f)) { f.tell({ t: 'empty', who: h }); return false; } stance(h, 'act', 'drink'); m.mv = null; m.bitten = false; h.busy = 'drink'; h.running = false; return true; }
  if (want === 'toss') { m.want = ''; stance(h, 'act', 'toss'); m.mv = null; m.bitten = false; h.busy = 'free'; h.running = false; m.gx = m.gz = 0; return true; }
  if (want !== 'light' && want !== 'heavy') return false;
  m.want = '';
  // His weapon stands over there: from near by he pulls it out, and the blow follows.
  if (m.post) { const at = { x: m.post.x, y: m.post.y, z: m.post.z }; if (flat(h, at) > 1.7 || Math.abs(h.y - at.y) > 1.2) { f.tell({ t: 'empty', who: h }); return false; } m.post = null; f.tell({ t: 'pulled', at }); }
  const o = victim(f, h);
  if (o) { finish(f, o.foe, o.how); return true; }
  let id: string = want;
  if (want === 'light') id = m.rolledT < 0.28 && m.moves['roll-hit'] ? 'roll-hit' : m.runT > 0.22 && m.moves['run-hit'] ? 'run-hit' : h.guard && m.moves.poke ? 'poke' : 'light1';
  return strike(f, w, id);
}
function strike(f: Field, w: Wish, id: string): boolean {
  const h = f.hero, m = mind(h), mv = m.moves[id]; if (!mv && !Object.keys(m.moves).length) f.tell({ t: 'no-weapon', who: h }); if (!mv || !spend(f, mv.cost ?? 0)) return false;
  // A blow goes where he wants it: at whom he keeps in view, where the stick points, or at whoever stands about there.
  const n = Math.hypot(w.x, w.z);
  // Without any weight there is nothing to throw.
  if (mv.throws && f.weight < (m.build?.thrown?.price ?? 1)) { f.tell({ t: 'empty', who: h }); return false; }
  begin(f, h, id); if (m.rope) m.rope.ready = tight(m.rope); h.busy = 'swing'; m.swing = 0; m.runT = 0; m.rolledT = 9; m.gx = m.gz = 0;
  m.dx = n > 0.3 ? w.x / n : Math.sin(h.face / DEG); m.dz = n > 0.3 ? w.z / n : Math.cos(h.face / DEG);
  return true;
}
/** Where the blow turns to while it still can. */
function aim(f: Field, h: HeroBody): number {
  const m = mind(h), to = Math.atan2(m.dx, m.dz) * DEG; if (h.target) return bearing(h, h.target);
  let best = 40, at = to;
  for (const o of f.foes) { if (o.stance === 'dead' || gap(h, o) > (m.mv as Move).reach + 0.9 || Math.abs(o.y - h.y) > 1.5) continue; const q = bearing(h, o), off = Math.abs(angle(q - to)); if (off < best) { best = off; at = q; } }
  return at;
}
function roll(f: Field, w: Wish): boolean {
  const h = f.hero, m = mind(h), n = Math.hypot(w.x, w.z), back = n < 0.25;
  // Pressed down already and in lead over the ankles nobody rolls.
  if (h.mired === 2 && h.load === 3 && !m.build?.strapped) return false;
  if (!spend(f, back ? C.cost.backstep : C.cost.roll)) return false;
  away(f, w, back); return true;
}
/** What he can swallow of the weight he carries when the flask is empty; 0: he has not the tongue for it, or not enough on him. Every time twice as much, until he rests or wakes. */
function swallows(f: Field): number { const n = (mind(f.hero).build?.tongue ?? 0) * 2 ** (f.hero.gulps ?? 0); return f.weight >= n ? n : 0; }
/** What he laid down no longer holds him: one step back, if what he wears lets him. */
export function yields(f: Field): void { const h = f.hero; if (mind(h).build?.yields && h.stance === 'idle' && h.way === 'ground') away(f, { x: 0, z: 0 }, true); }
function away(f: Field, w: { x: number; z: number }, back: boolean): void {
  const h = f.hero, m = mind(h), n = Math.hypot(w.x, w.z), g = gradeOf(h); m.grade = g; crack(f, h); m.mv = null; m.gx = m.gz = 0; m.touched = new Set();
  if (back) { m.dx = -Math.sin(h.face / DEG); m.dz = -Math.cos(h.face / DEG); } else { m.dx = w.x / n; m.dz = w.z / n; if (g.safe > 0) h.face = Math.atan2(m.dx, m.dz) * DEG; }
  stance(h, 'act', back ? 'backstep' : 'roll'); h.busy = 'roll'; h.running = false; m.runT = 0; f.tell({ t: 'roll', who: h });
}
/** Nothing touches him now. */
function safe(h: HeroBody): boolean {
  const m = mind(h);
  if (h.stance === 'down' || h.move === 'kill' || h.move === 'backstab' || m.lift) return true;
  if (h.stance !== 'act') return false;
  return h.move === 'roll' ? h.t < m.grade.safe + (m.build?.ghost ?? 0) : h.move === 'backstep' ? h.t < C.backstep.safe : false;
}
function busy(f: Field, w: Wish, dt: number): void {
  const h = f.hero, m = mind(h), mv = m.mv, was = h.t;
  h.running = false;
  if (h.stance === 'act' && mv && (h.move === 'kill' || h.move === 'backstab')) { pair(f, h, mv, dt); return; }
  if (h.stance === 'act' && mv) {
    if (h.t < mv.lock) { const n = Math.hypot(w.x, w.z); if (n > 0.3) { m.dx = w.x / n; m.dz = w.z / n; } face(h, aim(f, h), mv.turn, dt); }
    goOn(f, h, dt); if (m.held && h.t < mv.hit && h.t <= (mv.charge?.at ?? 0)) return;
    stride(f, h, mv, was, dt); round(h, mv, dt);
    const t = h.t, want = m.want;
    if (want === 'roll' && t >= (mv.roll ?? mv.free)) { m.want = ''; m.past = null; roll(f, w); return; }
    if ((want === 'light' || want === 'heavy') && t >= (mv.next ?? mv.free)) {
      // Whom he has just gone past he does not get from behind for nothing.
      const o = m.past ? null : victim(f, h); m.want = '';
      if (o) { finish(f, o.foe, o.how); return; }
      // With the beat the row goes on; without it begins anew, and whoever pulled at it too early gets little.
      const c = want === 'light' ? mv.beat : undefined, due = mv.next ?? mv.free, on = !!c && m.tap >= 0 && Math.abs(m.tap - due) <= c.wide, rash = !!c && !on && m.tap < due, row = on ? m.swing % 3 + 1 : 0;
      if (!strike(f, w, (c && !on ? null : mv.then?.[want]) ?? (want === 'light' ? 'light1' : 'heavy')) || !c) return;
      m.swing = row; m.times = rash ? m.build?.early ?? c.rash : 1; if (on) f.tell({ t: 'beat', who: h, row });
      return;
    }
    if (h.guard && t >= (mv.block ?? mv.free)) { free(h); return; }
    if (t >= mv.free) free(h);
    return;
  }
  h.t += dt;
  if (h.stance === 'act' && (h.move === 'roll' || h.move === 'backstep')) {
    const back = h.move === 'backstep', T = back ? C.acts.backstep.time : m.grade.time, D = back ? C.backstep.metres * Math.min(1, m.grade.metres / 3.6) : m.grade.metres, k = Math.min(1, was / T);
    const v = D / T * (1.55 - 1.1 * k); h.vx += m.dx * v; h.vz += m.dz * v;
    if (h.t >= T || (back && m.want && m.want !== 'drink' && h.t >= (C.acts.backstep.next ?? T))) { m.rolledT = 0; free(h); m.gx = m.dx * 1.5; m.gz = m.dz * 1.5; if (back) m.gx = m.gz = 0; }
    return;
  }
  const a = act(h), T = a?.time ?? 0.5;
  if (h.move === 'drink') {
    const n = Math.min(1, Math.hypot(w.x, w.z)); if (n > 0.1) { h.vx += w.x / Math.max(1, n) * C.speed.drink; h.vz += w.z / Math.max(1, n) * C.speed.drink; face(h, h.target ? bearing(h, h.target) : Math.atan2(w.x, w.z) * DEG, 300, dt); }
    if (!m.bitten && h.t >= C.gulp) { m.bitten = true; const n = h.drinks > 0 ? 0 : swallows(f); if (h.drinks > 0 || n) { if (n) { f.weight -= n; h.gulps = (h.gulps ?? 0) + 1; } else h.drinks--; h.hp = Math.min(h.hpMax, h.hp + (m.build as Build).heal); f.tell({ t: 'drank', who: h }); } else f.tell({ t: 'empty', who: h }); }
  }
  if (h.move === 'toss' && !m.bitten) {
    const to = h.target ?? m.aim; if (to) face(h, bearing(h, to), 720, dt);
    if (h.t >= C.toss.at) { m.bitten = true; loose(f); }
  }
  if (h.stance === 'down') { if (h.t >= T) { if (h.move === 'down') stance(h, 'down', 'rise'); else free(h); } return; }
  if (h.move === 'caught' && m.pair) return;
  if (h.move === 'caught') { if (m.drain) { h.stamina = Math.max(0, h.stamina - m.drain * dt); m.rest = 0; } if (h.t >= (m.held || T)) suffer(h, 'down', 'down'); return; }
  if (m.want === 'roll' && a?.roll !== undefined && h.t >= a.roll) { m.want = ''; if (roll(f, w)) return; }
  if ((m.want === 'light' || m.want === 'heavy') && a?.next !== undefined && h.t >= a.next) { stance(h, 'idle'); if (answer(f, w)) return; }
  if (h.t >= T || (h.guard && a?.block !== undefined && h.t >= a.block)) free(h);
}

// ───────── Throwing ─────────

/** Metres a second it falls faster in every second: a light arc, so that one sees where it goes. */
const PULL = 13;
/** What is in the air now: for the picture, and for whatever may be cut by it on its way from `was`. */
export function flying(h: HeroBody): readonly Shot[] { return mind(h).shots; }
/** It leaves the hand: at the chest of whom he keeps in view, at the spot aimed for, or some way ahead onto the ground. */
function loose(f: Field): void {
  const h = f.hero, m = mind(h), a = h.face / DEG, o = h.target;
  const x = h.x + Math.sin(a) * 0.45 + Math.cos(a) * 0.25, z = h.z + Math.cos(a) * 0.45 - Math.sin(a) * 0.25, y = h.y + 1.55;
  const to = o ? { x: o.x, y: o.y + o.lift + Math.min(2, o.tall * 0.6), z: o.z } : m.aim ?? { x: h.x + Math.sin(a) * C.toss.far, y: h.y, z: h.z + Math.cos(a) * C.toss.far };
  const dx = to.x - x, dz = to.z - z, d = Math.hypot(dx, dz) || 1, q = C.toss.things?.[m.toss] ?? C.toss, k = Math.min(1, q.far * (q === C.toss ? 1.4 : 1) / d), T = Math.max(0.18, d * k / q.speed);
  m.shots.push({ id: m.shot++, what: m.toss, x, y, z, was: { x, y, z }, vx: dx * k / T, vz: dz * k / T, vy: Math.max(-14, Math.min(12, (to.y - y) / T)) + PULL * T / 2, t: 0 });
  f.tell({ t: 'thrown', who: h, what: m.toss });
}
/** A foe lets something fly: at the chest of the hero, where he stands now. */
function hurl(f: Field, b: Body, mv: Move): void {
  const h = f.hero, m = mind(h), a = b.face / DEG, l = mv.lob as NonNullable<Move['lob']>, x = b.x + Math.sin(a) * (b.r + 0.1), z = b.z + Math.cos(a) * (b.r + 0.1), y = b.y + b.lift + b.tall * 0.8;
  const d = Math.hypot(h.x - x, h.z - z) || 1, T = Math.max(0.12, d / l.speed);
  m.shots.push({ id: m.shot++, what: l.what, x, y, z, was: { x, y, z }, vx: Math.sin(a) * d / T, vz: Math.cos(a) * d / T, vy: Math.max(-14, Math.min(12, (h.y + 1.1 - y) / T)) + PULL * T / 2, t: 0, by: b, mv });
}
/** The numbers of what he throws, and has thrown even when it is no longer in his hand. */
const NAILS = { price: 1, most: 5, slow: 0.04, boss: 0.02 };
const nailsOf = (f: Field): NonNullable<Build['thrown']> => mind(f.hero).build?.thrown ?? NAILS;
/** A weapon leaves the hand: at whom he keeps in view or whoever stands ahead, else straight on. */
function cast(f: Field, mv: Move, q: NonNullable<Move['throws']>): void {
  const h = f.hero, m = mind(h), a = h.face / DEG, x = h.x + Math.sin(a) * 0.5 + Math.cos(a) * 0.25, z = h.z + Math.cos(a) * 0.5 - Math.sin(a) * 0.25, y = h.y + 1.5; let o = h.target, near = q.far;
  if (!o) for (const b of f.foes) { const d = flat(b, h); if (b.stance !== 'dead' && d < near && Math.abs(angle(bearing(h, b) - h.face)) < 14 && Math.abs(b.y - h.y) < 3) { near = d; o = b; } }
  const to = o ? { x: o.x, y: o.y + o.lift + Math.min(2, o.tall * 0.6), z: o.z } : { x: h.x + Math.sin(a) * q.far, y: h.y + 0.6, z: h.z + Math.cos(a) * q.far }, dx = to.x - x, dz = to.z - z, d = Math.hypot(dx, dz) || 1, k = Math.min(1, q.far * 1.3 / d), T = Math.max(0.05, d * k / q.speed);
  f.weight -= nailsOf(f).price; m.out++; f.tell({ t: 'cast', who: h });
  m.shots.push({ id: m.shot++, what: 'casting-spike', x, y, z, was: { x, y, z }, vx: dx * k / T, vz: dz * k / T, vy: Math.max(-14, Math.min(12, (to.y - y) / T)) + PULL * T / 2, t: 0, nail: mv });
}
/** It meets a foe: it holds, or springs off lead, off a shell, and off whoever is full of them. */
function nailed(f: Field, o: Body, s: Shot, at: Drop['at']): void {
  const h = f.hero, q = mind(o), S = coat(o) as Sort, mv = s.nail as Move, off = Math.abs(angle(bearing(o, { x: o.x - s.vx, z: o.z - s.vz }) - o.face)), bare = o.stance === 'act' && q.mv?.bare && o.t >= q.mv.bare[0] && o.t <= q.mv.bare[1];
  const shut = S.plate && !bare && (off > 180 - S.plate.back || (o.stance !== 'open' && off <= (S.plate.front ?? -1)));
  if (shut || q.stuck >= nailsOf(f).most) { lies(f, at, 1); return; }
  q.stuck++; f.tell({ t: 'stuck', who: o, count: q.stuck, at }); const soft = o.stance === 'act' && !!q.mv && o.t >= (q.mv.soft ?? 0) && q.mv.taken !== undefined;
  if (harm(f, o, h, mv.damage * (soft ? (q.mv as Move).taken as number : S.taken ?? 1), false, at)) { q.stuck--; spill(f, o, 1); return; }
  q.calm = 0; o.poise -= mv.push; shake(f, h, mv, o, off > 90);
}
/** They lie there until he comes by. */
function lies(f: Field, at: Drop['at'], count: number): void { const y = f.ground.floorAt(at.x, at.z, at.y + 0.1); mind(f.hero).nails.push({ x: at.x, y: y ?? f.hero.y, z: at.z, count }); if (count === 1) f.tell({ t: 'glanced', at }); }
/** Whoever is struck down lets go of all that were in it. */
function spill(f: Field, o: Body, more = 0): void { const q = mind(o), n = q.stuck + more; q.stuck = 0; if (n) mind(f.hero).nails.push({ x: o.x, y: o.y, z: o.z, count: n }); }
/** He walks over them and has them again; what fell where nobody can go comes back at the next rest (refund). */
function fetch(f: Field): void {
  const h = f.hero, m = mind(h); if (h.stance === 'dead' || h.way !== 'ground') return; const got = m.nails.filter((q) => flat(q, h) < 1.1 && Math.abs(q.y - h.y) < 1.2); if (!got.length) return;
  m.nails = m.nails.filter((q) => !got.includes(q)); const n = Math.min(m.out, got.reduce((a, q) => a + q.count, 0)); m.out -= n; f.weight += n * nailsOf(f).price; f.tell({ t: 'fetched', count: n });
}
/** Before a rest makes everything new: the weight of what is still out there. */
export function refund(h: HeroBody): number { const m = mind(h), n = m.out * (m.build?.thrown ?? NAILS).price; m.out = 0; m.nails = []; m.shots = m.shots.filter((s) => !s.nail); return n; }
/** The weight of what is still out there. */
export function owed(h: HeroBody): number { return mind(h).out * (mind(h).build?.thrown ?? NAILS).price; }
/** What he has thrown and where it lies, for the picture; `stuckIn`: how many hold in a foe. */
export function nails(h: HeroBody): readonly { x: number; y: number; z: number; count: number }[] { return mind(h).nails; }
export function stuckIn(b: Body): number { return mind(b).stuck; }
/** Whether his ladle still has something in it. */
export function ladleful(h: HeroBody): boolean { return !mind(h).poured; }
/** Whether his shield has the print of a blow. */
export function printed(h: HeroBody): boolean { return !!mind(h).print; }
/** Whether a thing makes no sound where it falls, and lies there. */
export function soft(what: string): boolean { return !!C.toss.things?.[what]?.lies; }
/** What lies about and will break a fall. */
export function pads(h: HeroBody): readonly { x: number; y: number; z: number }[] { return mind(h).pads; }
/** Moves everything that was thrown on by one step, and gives back what came down in it. Called once a step, after land(). */
export function fly(f: Field, dt: number): Drop[] {
  const m = mind(f.hero), down: Drop[] = []; if (!m.shots.length) return down;
  m.shots = m.shots.filter((s) => {
    const a = { x: s.x, y: s.y, z: s.z }, q = C.toss.things?.[s.what]; s.was = a; s.t += dt;
    // What is soft goes ever more straight down.
    if (q?.lies) { const k = Math.exp(-1.6 * dt); s.vx *= k; s.vz *= k; }
    s.x += s.vx * dt; s.z += s.vz * dt; s.y += s.vy * dt - PULL * dt * dt / 2; s.vy -= PULL * dt;
    const drop = (at: Drop['at'], who: Body | null): boolean => { if (s.nail) { if (who) nailed(f, who, s, at); else lies(f, at, 1); return false; } down.push({ what: s.what, at, who }); return false; };
    const wall = f.ground.ray(a, s), below = q?.lies && s.vy < 0 ? f.ground.floorAt(s.x, s.z, a.y) : null;
    // Soft things lie where they come down, whether the ray or the height says so first.
    if (below !== null && s.y <= below + 0.05) { m.pads.push({ x: s.x, y: below, z: s.z }); if (m.pads.length > 6) m.pads.shift(); return drop({ x: s.x, y: below, z: s.z }, null); }
    if (s.by && behindPost(f, a, s)) { struck(f); return drop({ x: s.x, y: s.y, z: s.z }, null); }
    if (wall < 1) return drop({ x: a.x + (s.x - a.x) * wall, y: a.y + (s.y - a.y) * wall, z: a.z + (s.z - a.z) * wall }, null);
    for (const o of s.by ? [f.hero] : f.foes) {
      if (o.hidden || o.stance === 'dead' || s.y < o.y + o.lift - 0.1 || s.y > o.y + o.lift + o.tall + 0.1) continue;
      // The nearest point of its way in this step.
      const l = (s.x - a.x) ** 2 + (s.z - a.z) ** 2, n = l > 0 ? Math.max(0, Math.min(1, ((o.x - a.x) * (s.x - a.x) + (o.z - a.z) * (s.z - a.z)) / l)) : 0;
      if (Math.hypot(a.x + (s.x - a.x) * n - o.x, a.z + (s.z - a.z) * n - o.z) > o.r + (s.mv?.lob?.r ?? 0.12)) continue;
      const at = { x: s.x, y: s.y, z: s.z };
      if (s.by && s.mv) { if (safe(f.hero)) continue; if (s.mv.ropes) { noose(f, s.by, s.mv.ropes, at); return false; } flung(f, s.by, s.mv, at); return drop(at, o); }
      const hurt = s.nail ? 0 : (q ?? C.toss).damage; if (hurt > 0) harm(f, o, f.hero, hurt * (coat(o)?.taken ?? 1), false, at); return drop(at, o);
    }
    const floor = s.vy < 0 ? f.ground.floorAt(s.x, s.z, a.y) : null;
    if (floor !== null && s.y <= floor) return drop({ x: s.x, y: floor, z: s.z }, null);
    return s.t < 6;
  });
  return down;
}

// ───────── Executions ─────────

/** Whether o lies open right now. */
export function isOpen(o: Body): boolean { const m = mind(o); return o.stance === 'open' || (o.stance === 'act' && !!m.mv?.open && o.t >= (m.mv.soft ?? 0)); }
/** Whether a wall stands between the two, at the height of the breast. */
const hides = (f: Field, a: Body, b: Body): boolean => f.ground.ray({ x: a.x, y: a.y + 1.1, z: a.z }, { x: b.x, y: b.y + 1.1, z: b.z }, 0, false, true) < 1;
/** Whom a light blow would finish now, or stab in the back. The picture may show it. */
export function victim(f: Field, h: HeroBody): { foe: Body; how: 'kill' | 'backstab' } | null {
  const m = mind(h); let best: { foe: Body; how: 'kill' | 'backstab' } | null = null, near = NEAR;
  for (const o of f.foes) {
    const d = gap(h, o), s = coat(o) as Sort; if (o.hidden || o.stance === 'dead' || o.stance === 'down' || mind(o).pair || d > near || Math.abs(o.y - h.y) > 0.8) continue;
    if (Math.abs(angle(bearing(h, o) - h.face)) > AHEAD || hides(f, h, o)) continue;
    if (isOpen(o) && m.moves.kill) { best = { foe: o, how: 'kill' }; near = d; continue; }
    const behind = Math.abs(angle(bearing(o, h) - o.face)) > 180 - BACK;
    if (behind && d < 0.8 && !s.wary && !s.plate?.back && m.moves.backstab && o.lift < 0.6 && (o.stance === 'idle' || o.stance === 'act')) { best = { foe: o, how: 'backstab' }; near = d; }
  }
  return best;
}
function finish(f: Field, o: Body, how: 'kill' | 'backstab'): void {
  const h = f.hero, m = mind(h), s = mind(o).sort as Sort;
  begin(f, h, how); h.busy = 'swing'; m.pair = o; m.left = 0; m.want = '';
  suffer(o, 'hurt', how === 'kill' ? 'killed' : 'stabbed'); mind(o).pair = h; mind(o).left = 0; o.stop = 0; h.stop = 0;
  if (!s.big) o.face = how === 'kill' ? angle(bearing(h, o) + 180) : bearing(h, o);
}
/** The two of them belong together until it is done. */
function pair(f: Field, h: HeroBody, mv: Move, dt: number): void {
  const m = mind(h), o = m.pair;
  h.t += dt;
  if (o) {
    const want = o.r + h.r + 0.45, d = flat(h, o), to = bearing(h, o); face(h, to, 900, dt);
    if (h.t < mv.hit) { const v = Math.max(-5, Math.min(5, (d - want) / Math.max(dt, 0.18))); h.vx += Math.sin(to / DEG) * v; h.vz += Math.cos(to / DEG) * v; }
    if (!m.bitten && h.t >= mv.hit) {
      m.bitten = true; const back = h.move === 'backstab', at = meet(h, o), dead = harm(f, o, h, mv.damage * keen(m), true, at);
      f.tell({ t: back ? 'backstab' : 'riposte', who: o, by: h, at }); h.stop = o.stop = mv.stop; o.poise = o.poiseMax;
      if (dead) m.pair = null; else if (!mind(o).sort?.big) push(o, o.x - h.x, o.z - h.z, 0.9 * (mind(o).sort?.mass ?? 1));
    }
  }
  if (h.t >= mv.free) free(h);
}

// ───────── The foes ─────────

export function foeStep(f: Field, b: Body, o: Order, dt: number): void {
  const m = mind(b), s = m.sort as Sort;
  if (o.pace !== undefined) b.pace = o.pace;
  if (o.shell) { m.shell = o.shell; b.hidden = !!o.shell.hidden; }
  if (o.grown !== undefined && o.grown !== (b.grown ?? 1)) { b.grown = o.grown; m.moves = grow(s.moves, o.grown); }
  if (o.breaks !== undefined) clear(f, (l) => o.breaks === -1 || l.id === o.breaks);
  if (o.lump && b.stance !== 'dead') throwDown(f, b, o.lump);
  if (o.again && b.stance === 'dead' && b.way === 'ground') { b.hp = b.hpMax; b.poise = b.poiseMax; stance(b, 'down', 'rise'); return; }
  if (o.ends && b.stance !== 'dead') { b.hp = 0; suffer(b, 'dead', ''); spill(f, b); f.tell({ t: 'died', who: b, by: null }); return; }
  if (o.lift !== undefined) b.lift += Math.max(-3 * dt, Math.min(3 * dt, o.lift - b.lift));
  const heal = (o as Order & { heal?: number }).heal; if (heal && b.stance !== 'dead') b.hp = Math.min(b.hpMax, b.hp + heal);
  if (o.halts && b.stance === 'act') free(b);
  if (b.stop > 0) { b.stop -= dt; return; }
  const step = b.stance === 'act' ? dt * b.pace : dt, wild = b.stance === 'act' && !m.pair ? m.mv?.heedless : undefined; m.calm += dt; b.target = f.hero; b.loose = (!!wild && b.t >= wild[0] && b.t <= wild[1]) || (m.straight && m.left > 0);
  if (m.calm > (s.calm ?? C.calm) && b.stance !== 'open') { b.poise = Math.min(b.poiseMax, b.poise + b.poiseMax * C.whole * dt); m.row = 0; }
  const mv = m.mv, was = b.t;
  if (b.stance === 'idle') {
    b.t += dt; if (o.begin && begin(f, b, o.begin)) return;
    face(b, o.face, o.turn, dt); b.vx += o.vx; b.vz += o.vz;
  } else if (b.stance === 'act' && mv && m.pair) { b.t += dt; carries(f, b, mv, dt);
  } else if (b.stance === 'act' && mv) {
    if (b.t < mv.lock) face(b, o.aim ?? bearing(b, f.hero), mv.turn * b.pace, dt);
    goOn(f, b, step); stride(f, b, mv, was, step); if (b.pace !== 1) { b.vx *= b.pace; b.vz *= b.pace; }
    if (o.begin && b.t >= mv.hit) { begin(f, b, o.begin); return; }
    if (b.t >= mv.free) free(b);
  } else {
    b.t += dt;
    const T = b.stance === 'open' ? s.open ?? C.open : b.stance === 'dead' ? Infinity : Math.max(act(b)?.time ?? 0.5, b.stance === 'hurt' ? m.daze : 0);
    if (b.t >= T) {
      m.daze = 0;
      if (b.stance === 'open') { b.poise = b.poiseMax; free(b); }
      else if ((b.move === 'killed' || b.move === 'stabbed') && !s.big) stance(b, 'down', 'down'), m.pair = null;
      else if (b.move === 'down') stance(b, 'down', 'rise'); else free(b);
    }
  }
  const deep = b.stance !== 'dead' && !b.hidden && b.lift < 0.3 && swims(f, b); if (deep !== (b.mired === 2)) { b.mired = deep ? 2 : 0; if (deep) f.tell({ t: 'mired', who: b }); }
  const slow = (deep ? WADES : 1) * (1 - m.stuck * (s.big ? nailsOf(f).boss : nailsOf(f).slow)); if (slow < 1) { b.vx *= slow; b.vz *= slow; }
  shoved(f, b, dt); rams(f, b); if (b.stance !== 'dead') { apart(f, b, dt); beside(f, b, dt); }
  if (m.tied) held(f, b, dt);
  // The one that listens has grown into its wall: nobody who comes near squeezes it out.
  if (s.rings) b.vx = b.vz = 0;
}
/** Whether what he guards with can turn a blow aside. */
export const turnsAside = (h: Body): boolean => !!mind(h).build?.shield?.parry;
/** What he holds up swallows every sound of his; how far he hears through walls when he stands still. */
export const muffled = (h: Body): boolean => !!(h as HeroBody).guard && !!mind(h).build?.shield?.hush, ears = (h: Body): number => mind(h).build?.ears ?? 0;
/** One that is tied gets as far as the rope lets it, and still goes round. */
function held(f: Field, b: Body, dt: number): void {
  const m = mind(b), q = m.tied!; if ((q.left -= dt) <= 0 || b.stance === 'dead' || Math.abs(b.y - q.y) > 1.6) { m.tied = null; f.tell({ t: 'unbound', who: b, at: { x: b.x, y: b.y + 1, z: b.z } }); return; }
  b.vx *= 1 - q.slow; b.vz *= 1 - q.slow; if (!q.long) return;
  const dx = b.x - q.x, dz = b.z - q.z, d = Math.hypot(dx, dz) || 1e-6, x = dx / d, z = dz / d, out = b.vx * x + b.vz * z, less = out - Math.max((q.long - d) / dt, -4); if (less > 0) { b.vx -= x * less; b.vz -= z * less; }
}
/** Ties it to the nearest ring, without one to where it stands. A large one only drags the rope along. */
function binds(f: Field, o: Body, B: NonNullable<Build['binds']>): void {
  const m = mind(o), big = !!m.sort?.big || m.sort?.mass === 0; let at: { x: number; y: number; z: number } = o, near = B.long;
  if (!big) for (const r of f.rings ?? []) { const d = flat(r, o); if (d < near && Math.abs(r.y - o.y) < 1.6) { near = d; at = r; } }
  m.tied = { x: at.x, y: at.y, z: at.z, long: big ? 0 : B.long, left: B.stays, slow: big ? B.boss : 0 }; f.tell({ t: 'bound', who: o, at: { x: o.x, y: o.y + 1, z: o.z } });
}
/** What he has tied, for the picture: from where to whom. */
export function ties(f: Field): { who: Body; at: { x: number; y: number; z: number } | null }[] { return f.foes.flatMap((o) => { const q = mind(o).tied; return q ? [{ who: o, at: q.long ? { x: q.x, y: q.y, z: q.z } : null }] : []; }); }
/** The same blows by somebody so many times as large. */
function grow(moves: Record<string, Move>, k: number): Record<string, Move> {
  if (k === 1) return moves;
  const n = (v: number | undefined): number | undefined => (v === undefined ? undefined : v * k);
  const edge = <T extends Edge>(e: T): T => ({ ...e, reach: e.reach * k, inner: n(e.inner), wide: n(e.wide), at: e.at && [e.at[0] * k, e.at[1] * k] });
  return Object.fromEntries(Object.entries(moves).map(([id, q]) => [id, { ...edge(q), damage: q.damage * k, step: n(q.step), steps: q.steps?.map(([a, b, d]) => [a, b, d * k] as const), more: q.more?.map(edge) }]));
}

// ───────── A post that stands by itself ─────────

export function post(h: HeroBody): Readonly<Post> | null { return mind(h).post; }
/** At `hit` he lets go of it, where there is ground for it and nothing in the way; otherwise it stays in his hands. */
function plant(f: Field, q: NonNullable<Move['plants']>): void {
  const h = f.hero, m = mind(h), S = m.build?.stands ?? { stays: 20, blows: 3 }, x = h.x + Math.sin(h.face / DEG) * q.ahead, z = h.z + Math.cos(h.face / DEG) * q.ahead, y = f.ground.floorAt(x, z, h.y + 0.3);
  if (y === null || Math.abs(y - h.y) > 0.4 || f.ground.blocked(x, z, y + 0.1, q.r, 1.6) || f.ground.ray({ x: h.x, y: h.y + 1.1, z: h.z }, { x, y: h.y + 1.1, z }) < 1) return;
  m.post = { x, y, z, r: q.r, left: S.stays, blows: S.blows, down: false }; f.tell({ t: 'planted', at: { x, y, z } });
}
function topple(f: Field): void { const p = mind(f.hero).post; if (!p || p.down) return; p.down = true; f.tell({ t: 'toppled', at: { x: p.x, y: p.y, z: p.z } }); }
/** A foe has struck it or run into it. */
function struck(f: Field): void { const p = mind(f.hero).post; if (!p || p.down) return; f.tell({ t: 'post-hit', at: { x: p.x, y: p.y + 1.1, z: p.z } }); if (--p.blows <= 0) topple(f); }
/** Whether it stands between the two. */
function behindPost(f: Field, a: { x: number; y: number; z: number }, b: { x: number; z: number }): boolean {
  const p = mind(f.hero).post; if (!p || p.down || Math.abs(p.y - a.y) > 2.2) return false;
  const dx = b.x - a.x, dz = b.z - a.z, l = dx * dx + dz * dz, k = l > 0 ? ((p.x - a.x) * dx + (p.z - a.z) * dz) / l : 0; return k > 0 && k < 1 && Math.hypot(a.x + dx * k - p.x, a.z + dz * k - p.z) < p.r;
}
/** Whoever rushes into it stops there; one that is not large staggers. */
function rams(f: Field, b: Body): void {
  const p = mind(f.hero).post, m = mind(b), mv = m.mv; if (!p || p.down || !mv || b.stance !== 'act' || m.pair || m.touched.has('ram') || Math.abs(p.y - b.y) > 1) return;
  const v = Math.hypot(b.vx, b.vz); if (v < 3 || Math.hypot(p.x - b.x, p.z - b.z) > b.r + p.r + 0.15 || Math.abs(angle(Math.atan2(p.x - b.x, p.z - b.z) * DEG - Math.atan2(b.vx, b.vz) * DEG)) > 50) return;
  // One blow, whether its edge or its body met the post first.
  m.touched.add('ram'); b.vx = b.vz = 0; if (!m.touched.has('post')) struck(f); m.touched.add('post'); if (!m.sort?.big) { suffer(b, 'hurt', 'hurt-big'); b.loose = false; }
}

/** The hand-scale takes its share while the other one still stands. */
function skim(f: Field, n: number, o: Body, at: { x: number; y: number; z: number }): void {
  // Not a large one: what it has is given once, and would be there again after every fight he loses.
  const s = mind(o).sort, got = s?.boss ? 0 : Math.min(n, (s?.weight ?? 0) - (o.eased ?? 0)); if (got <= 0) return;
  // Told as well when it was the last blow: then it leaves the less.
  o.eased = (o.eased ?? 0) + got; f.weight += got; f.tell({ t: 'skimmed', who: o, count: got, at });
}

// ───────── Blocks of lead ─────────

export function large(b: Body): boolean { return !!mind(b).sort?.big; }
const LUMPS = 3;
export function lumps(h: HeroBody): readonly Lump[] { return mind(h).lumps; }
function clear(f: Field, which: (l: Lump) => boolean): void { const m = mind(f.hero); if (m.lumps.length) m.lumps = m.lumps.filter((l) => !which(l)); }
function throwDown(f: Field, b: Body, q: NonNullable<Order['lump']>): void {
  const m = mind(f.hero), y = f.ground.floorAt(q.x, q.z, b.y + 0.5); if (y === null) return;
  if (m.lumps.length >= LUMPS) m.lumps.shift();
  m.lumps.push({ id: m.shot++, x: q.x, y, z: q.z, r: q.r, secs: q.secs, left: q.secs, down: false, damage: q.damage, push: q.push, by: b });
}
/** They come down; they are gone with whoever threw them, and with the floor they lay on. */
function drops(f: Field, dt: number): void {
  if (!mind(f.hero).lumps.length) return;
  clear(f, (l) => { const y = f.ground.floorAt(l.x, l.z, l.y + 0.3); return l.by.stance === 'dead' || !f.foes.includes(l.by) || y === null || y < l.y - 0.5; });
  for (const l of [...mind(f.hero).lumps]) {
    if (l.down || (l.left -= dt) > 0) continue;
    l.left = 0; l.down = true; const at = { x: l.x, y: l.y, z: l.z }; f.tell({ t: 'crashed', at, r: l.r }); crush(f, at, { r: l.r, damage: l.damage, push: l.push, rolled: true, not: l.by });
  }
}

// ───────── A rope round him ─────────

export function rope(h: HeroBody): Rope | null { return mind(h).rope; }
/** Taut now, or but a moment ago: a step forward into the blow does not spoil it. */
const tight = (r: Rope): boolean => r.taut || r.since < 0.12;
/** Whoever hangs in one already is not caught by a second. */
function noose(f: Field, b: Body, q: NonNullable<Move['ropes']>, at: { x: number; y: number; z: number }): void {
  const m = mind(f.hero); if (m.rope) return;
  m.rope = tie(f.hero, b, q, f.rings ?? []); f.tell({ t: 'roped', who: f.hero, at });
}
/** A blow is let loose while he hangs in it: a heavy one goes through what is taut, off what is slack it slides. */
function severs(f: Field, mv: Move): void {
  const h = f.hero, m = mind(h), r = m.rope as Rope, heavy = mv.id.startsWith('heavy'); if (!mv.cuts && !heavy) return;
  const at = spot(h, r); if (!mv.cuts && !tight(r) && !r.ready) { f.tell({ t: 'rope-slid', who: h, at }); return; }
  freed(h); f.tell({ t: 'rope-cut', who: h, at });
}
/** What drew him lets go: he stands on his own feet at once. */
function freed(h: HeroBody): void { const m = mind(h), r = m.rope; m.rope = null; if (r && r.drawn !== null && h.stance === 'hurt' && h.move === 'caught' && !m.pair) { stance(h, 'idle'); m.gx = m.gz = 0; } }
/** It lets him go no farther than it is long, whatever drives him. */
function tethered(f: Field, dt: number): void {
  const h = f.hero, m = mind(h), r = m.rope; if (!r) return;
  const was = r.drawn, now = hold(h, r, dt);
  if (now === 'loose') { const at = spot(h, r); freed(h); f.tell({ t: 'rope-loose', who: h, at }); return; }
  if (now === 'taut') f.tell({ t: 'taut', who: h, at: spot(h, r) });
  // A heavy blow that has begun goes on while it draws him, and may still cut it. Anything else breaks off.
  if (was === null && r.drawn !== null && !(h.stance === 'act' && m.mv && h.t < m.mv.hit && (m.mv.cuts || m.mv.id.startsWith('heavy')))) { suffer(h, 'hurt', 'caught'); m.held = 9; m.left = 0; }
}

// ───────── Cold lead ─────────

/** What a foe keeps of its pace in it; strips that lie about at once, of theirs and of his; seconds it stays on the legs; how high above it one still stands in it. */
const WADES = 0.65, POOLS = 3, COAT = 6, ANKLES = 0.6;
export function pools(h: HeroBody): readonly Pool[] { return mind(h).pools; }
/** It runs out before whoever pours, as far as there is ground on the same height and no wall. */
function pour(f: Field, b: Body, q: NonNullable<Move['pours']>): void {
  const m = mind(f.hero), a = b.face / DEG, own = b === f.hero; if (own) { if (m.poured) return; m.poured = true; if (m.build?.pool) q = { ...q, wide: m.build.pool.wide, secs: m.build.pool.stays }; }
  const x0 = b.x + Math.sin(a) * b.r, z0 = b.z + Math.cos(a) * b.r; let long = 0;
  while (long < q.long) { const x = x0 + Math.sin(a) * (long + 0.25), z = z0 + Math.cos(a) * (long + 0.25), y = f.ground.floorAt(x, z, b.y + 0.3); if (y === null || Math.abs(y - b.y) > ANKLES || f.ground.blocked(x, z, b.y + 0.3, 0.05, 0.5)) break; long = Math.min(q.long, long + 0.25); }
  if (long < 0.5) return; const mine = m.pools.filter((p) => p.own === own && p.what === q.what); if (mine.length >= (own ? 1 : POOLS)) m.pools.splice(m.pools.indexOf(mine[0]), 1);
  m.pools.push({ id: m.shot++, x: x0, y: b.y, z: z0, face: b.face, long, wide: q.wide, secs: q.secs, left: q.secs, own, by: b.id, ...(q.what ? { what: q.what } : {}) });
  f.tell({ t: 'poured', who: b, at: { x: x0 + Math.sin(a) * long / 2, y: b.y, z: z0 + Math.cos(a) * long / 2 } });
}
/** A floor is gone: what lay on it lies on the next one now, and what was poured there is gone. */
export function sunk(f: Field): void {
  const m = mind(f.hero), down = <T extends { x: number; y: number; z: number }>(l: T[]): T[] => l.map((q) => ({ ...q, y: Math.min(q.y, f.ground.floorAt(q.x, q.z, q.y + 0.3) ?? q.y) }));
  m.nails = down(m.nails); m.pads = down(m.pads); if (m.post) [m.post] = down([m.post]);
  m.pools = m.pools.filter((p) => { const a = p.face / DEG, y = f.ground.floorAt(p.x + Math.sin(a) * p.long / 2, p.z + Math.cos(a) * p.long / 2, p.y + 0.3); return y !== null && y > p.y - 0.5; });
}
/** Whether it stands in some: in a strip, or in a channel of the land, a floor that looks like `lead`. */
function swims(f: Field, b: Body): boolean {
  if (b.way !== 'ground') return false; if (f.ground.under?.(b.x, b.z, b.y + 0.1)?.floor.look === 'lead') return true;
  return mind(f.hero).pools.some((p) => !p.what && inPool(p, b));
}
/** Whether it stands on that strip. */
function inPool(p: Pool, b: Body): boolean {
  const a = p.face / DEG, dx = b.x - p.x, dz = b.z - p.z, u = dx * Math.sin(a) + dz * Math.cos(a); return Math.abs(b.y - p.y) < ANKLES && u > 0 && u < p.long && Math.abs(dx * Math.cos(a) - dz * Math.sin(a)) < p.wide / 2;
}
/** Wet ink under one who runs or rolls: a metre on, and nothing he does turns it. Each strip once, until he has left it. */
const SLIDES = { metres: 1.1, speed: 5.2 };
function slides(f: Field, h: HeroBody, dt: number): void {
  const m = mind(h), on = m.pools.some((p) => p.what === 'ink' && inPool(p, h)); if (!on) m.slid = false;
  const v = Math.hypot(h.vx, h.vz); if (on && !m.slid && !m.slip && v > 3 && (h.running || h.move === 'roll')) { m.slid = true; m.slip = { x: h.vx / v, z: h.vz / v, left: SLIDES.metres }; f.tell({ t: 'slid', who: h }); }
  const q = m.slip; if (!q) return; if (h.stance === 'dead' || h.stance === 'down' || h.move === 'caught') { m.slip = null; return; }
  // A roll keeps its own way and slides on after it.
  if (h.move === 'roll') return; h.vx = q.x * SLIDES.speed; h.vz = q.z * SLIDES.speed; if ((q.left -= SLIDES.speed * dt) <= 0) m.slip = null;
}
/** Its own ink is dry at once. */
export function dries(f: Field, b: Body): void { const m = mind(f.hero); m.pools = m.pools.filter((p) => p.what !== 'ink' || p.by !== b.id); }
/** The blows of the weapon in his hand. It lies there with nothing left but its last point of life, and waits for him to come. */
export const blowsOf = (h: HeroBody): Readonly<Record<string, Move>> => mind(h).moves, lain = (b: Body): boolean => !!b.hidden && b.stance !== 'dead' && !!mind(b).sort?.last;
/** The strips dry; what has set on his legs cracks after a while. */
function mire(f: Field, dt: number): void {
  const h = f.hero, m = mind(h); if (m.pools.length) { for (const p of m.pools) p.left -= dt; m.pools = m.pools.filter((p) => p.left > 0); }
  if (m.poured && [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([x, z]) => f.ground.under?.(h.x + x, h.z + z, h.y + 0.1)?.floor.look === 'lead')) { m.poured = false; f.tell({ t: 'filled', who: h }); }
  if (!m.build?.oiled && swims(f, h)) { if (h.mired !== 2) f.tell({ t: 'mired', who: h }); h.mired = 2; m.coat = COAT; return; }
  if (m.coat <= 0) { h.mired = 0; return; } h.mired = 1; if ((m.coat -= dt) <= 0) crack(f, h);
}
/** It comes off his legs: by itself, by a roll, or because something cuts it off. Not while he still stands in it. */
function crack(f: Field, h: HeroBody): void { const m = mind(h); if (h.mired !== 1) return; m.coat = 0; h.mired = 0; f.tell({ t: 'cracked', who: h }); }
/** How he moves now: one grade heavier in cold lead. What has only set on his legs never presses him down altogether. */
function gradeOf(h: HeroBody): Grade { const more = h.mired === 2 ? 1 : h.mired === 1 && h.load < 2 ? 1 : 0; const g = Math.min(3, h.load + more); return g === 3 && mind(h).build?.strapped ? { ...C.grades.pressed, ...STRAP(C.grades.heavy) } : C.grades[LOADS[g]]; }
/** Pressed down, but with a strap across the shoulders: a short roll. */
const STRAP = (g: Grade): Partial<Grade> => ({ metres: g.metres * 0.7, time: g.time, safe: 0.15 });

// ───────── Blows ─────────

/** Who has hit whom in this step. After everybody has moved. */
export function land(f: Field, dt: number): void {
  hoisted(f.hero, dt, f); drops(f, dt);
  if (f.hero.stance !== 'dead') edges(f, f.hero, f.foes, dt);
  for (const b of f.foes) if (b.stance === 'act') edges(f, b, m0(b)?.wild ? [f.hero, ...f.foes.filter((o) => o !== b)] : [f.hero], dt * b.pace);
}
const m0 = (b: Body): Move | null => mind(b).mv;
function edges(f: Field, b: Body, others: Body[], dt: number): void {
  const m = mind(b), mv = m.mv; if (!mv || b.stance !== 'act' || b.stop > 0 || m.pair || !(mv.reach > 0) || (mv.pours && !mv.damage)) return;
  edge(f, b, mv, mv, 0, 1, others, dt);
  if (m.mv === mv) for (let i = 0; i < (mv.more?.length ?? 0) && m.mv === mv; i++) { const e = (mv.more as NonNullable<Move['more']>)[i]; edge(f, b, mv, e, i + 1, e.share ?? 1, others, dt); }
}
function edge(f: Field, b: Body, mv: Move, e: Edge & { hit: number; miss: number }, n: number, share: number, others: Body[], dt: number): void {
  const m = mind(b), t1 = b.t, t0 = t1 - dt; if (t1 < e.hit || t0 > e.miss) return;
  const long = Math.max(0.001, e.miss - e.hit), k0 = Math.max(0, (t0 - e.hit) / long), k1 = Math.min(1, (t1 - e.hit) / long);
  // In a narrow place a wide blow ends in the wall.
  if (b === f.hero && e.shape === 'sweep' && !mv.through && !m.touched.has('wall')) {
    const at = stopped(f, b, b.face + turned(e, k1), e.reach * 0.5);
    if (at) { m.touched.add('wall'); f.tell({ t: 'clang', who: b, at }); suffer(b, 'hurt', 'clang'); return; }
  }
  const P = mind(f.hero).post; if (P && !P.down && !isHero(b) && !m.touched.has('post') && touches(b, e, { ...P, tall: 2, hidden: false } as unknown as Body, k0, k1)) { m.touched.add('post'); struck(f); }
  if (b === f.hero) for (const c of f.cords ?? []) if (!c.cut && !m.touched.has('cord/' + c.id) && touches(b, e, { ...c, r: 0.05, tall: 3, lift: 0, hidden: false } as unknown as Body, k0, k1) && f.ground.ray({ x: b.x, y: b.y + 1.1, z: b.z }, { x: b.x + (c.x - b.x) * 0.8, y: b.y + 1.1, z: b.z + (c.z - b.z) * 0.8 }) === 1) {
    // What becomes of a chain the world decides.
    const at = { x: c.x, y: c.y + 1.1, z: c.z }; m.touched.add('cord/' + c.id); if (c.iron) f.tell({ t: 'chain-hit', id: c.id, force: mv.force ?? 1, at }); else { c.cut = true; f.tell({ t: 'cord-cut', id: c.id, at }); }
  }
  for (const o of others) {
    if (mv.iron && !(f.plate && runsIn((q) => f.plate!(q), b, o))) continue;
    if (o.hidden || o.stance === 'dead' || o.stance === 'down' || m.touched.has(`${o.id}/${n}`) || !touches(b, e, o, k0, k1)) continue;
    const om = mind(o).mv, up = o.stance === 'act' ? om?.aloft : undefined; if (up && o.t >= up[0] && o.t < up[1]) continue;
    if (hides(f, b, o) || (isHero(o) && !mv.grab && e.shape !== 'burst' && !m.sort?.big && behindPost(f, b, o))) continue;
    meets(f, b, mv, o, share, n); if (m.mv !== mv) return;
  }
  if (b !== f.hero || n || m.touched.has('wall')) return;
  // The point runs into a wall, or the wide blow scrapes along one, and nobody was in the way: that is seen and heard, and does him nothing.
  const wide = e.shape === 'sweep', at = m.scraped ?? stopped(f, b, b.face + (wide ? turned(e, k1) : 0), e.shape === 'thrust' ? length(e, k1) : e.reach);
  if (at && wide && t1 < e.miss) { m.scraped = at; return; }
  if (at && ![...m.touched].some((q) => q.includes('/'))) { m.touched.add('wall'); f.tell({ t: 'scraped', who: b, at }); }
}
/** Where a blow breast-high that way ends in a wall. It rises and sinks with the ground, so that no step stops it that the foot takes. */
function stopped(f: Field, b: Body, way: number, long: number): { x: number; y: number; z: number } | null {
  const x = Math.sin(way / DEG), z = Math.cos(way / DEG); let y = b.y;
  for (let d = 0.3; d < long + 0.29; d += 0.3) { const q = Math.min(d, long), g = f.ground.floorAt(b.x + x * q, b.z + z * q, y + 0.1); if (g === null || Math.abs(g - y) > 0.45) break; y = g; }
  const k = f.ground.ray({ x: b.x, y: b.y + 1.1, z: b.z }, { x: b.x + x * long, y: y + 1.1, z: b.z + z * long }); return k < 1 ? { x: b.x + x * long * k, y: b.y + 1.1 + (y - b.y) * k, z: b.z + z * long * k } : null;
}
/** Blow after blow into the same one goes deeper. */
function deeper(m: Mind, o: Body): number { const D = m.build?.deeper; if (!D) return 1; m.deep = m.into === o && m.since <= D.within ? Math.min(D.most, m.deep + 1) : 0; m.into = o; m.since = 0; return 1 + D.each * m.deep; }
/** The blow has reached o: what comes of it? */
function meets(f: Field, b: Body, mv: Move, o: Body, share: number, n: number): void {
  const m = mind(b), q = mind(o), at = meet(b, o), key = `${o.id}/${n}`;
  if (isHero(o)) {
    if (safe(o)) { if (!m.touched.has(`${key}d`)) { m.touched.add(`${key}d`); if (!b.landed) b.landed = 'dodged'; f.tell({ t: 'dodged', who: o, by: b, at }); } return; }
    const B = q.build as Build, S = guardOf(q), c = q.mv?.catches;
    if (c && !mv.grab && mv.parry && o.stance === 'act' && o.t >= c.from && o.t <= c.to && Math.abs(angle(bearing(o, b) - o.face)) < COVER) { m.touched.add(key); turnedAside(f, b, mv, o, c.turns, at); return; }
    if (mv.grab && !B.slick) { m.touched.add(key); grabbed(f, b, mv, o, at); return; }
    if (!mv.grab && S && !(S.soft && (mv.shape === 'thrust' || mv.trims)) && covers(o, S, angle(bearing(o, b) - o.face))) {
      if (S.parry && mv.parry && q.fresh && q.up >= S.parry[0] - 1e-6 && q.up <= S.parry[1]) { m.touched.add(key); turnedAside(f, b, mv, o, S.turns, at); return; }
      if (mv.trims) crack(f, o);
      if (!mv.pierce) { m.touched.add(key); guarded(f, b, mv, o, share, at); return; }
    }
  }
  m.touched.add(key); if (isHero(o)) { if (mv.trims) crack(f, o); if (mv.takes) takes(f, b, mv, at); }
  if (mv.grab && !isHero(o)) { if (!harm(f, o, b, mv.damage * (coat(o)?.taken ?? 1), true, at) && !q.sort?.big) suffer(o, 'down', 'down'); b.landed = 'hit'; return; }
  const s = coat(o), d = flat(b, o), behind = Math.abs(angle(bearing(o, b) - o.face)) > 90;
  const soft = o.stance === 'act' && !!q.mv && o.t >= (q.mv.soft ?? 0) && q.mv.taken !== undefined;
  let hurt = mv.damage * share * m.times * (soft ? (q.mv as Move).taken as number : s?.taken ?? 1), wear = mv.push * share * m.times;
  if (mv.tip !== undefined && d < mv.tip) { hurt *= 0.5; wear *= 0.5; }
  if (mv.point && d >= mv.point.from) hurt *= mv.point.times;
  if (mv.counter && o.stance === 'act' && q.mv && o.t < q.mv.hit) hurt *= mv.counter;
  if (o.stance === 'open') hurt *= 1.15;
  if (isHero(b)) hurt *= keen(m) * deeper(m, o);
  const off = Math.abs(angle(bearing(o, b) - o.face)), bare = o.stance === 'act' && q.mv?.bare && o.t >= q.mv.bare[0] && o.t <= q.mv.bare[1];
  if (s?.plate && !bare && (off > 180 - s.plate.back || (o.stance !== 'open' && !mv.round && off <= (s.plate.front ?? -1)))) {
    harm(f, o, b, hurt * Math.max(s.plate.taken, mv.splits ?? 0), false, at);
    if (!mv.through && (mv.hard ?? 0) <= 2) { f.tell({ t: 'bounced', who: b, at }); b.landed = 'guarded'; push(b, b.x - o.x, b.z - o.z, 0.5); suffer(b, 'hurt', 'bounce'); b.stop = 0.06; return; }
    if (!mv.splits) wear *= 0.5;
  } else if (mv.damage) harm(f, o, b, hurt * (1 - (q.build?.absorb ?? s?.absorb ?? 0)), mv.force === 3, at);
  if (isHero(b) && m.build?.skims) skim(f, m.build.skims, o, at);
  b.landed = 'hit'; const hold = mv.stop * (m.times > 1.2 ? 1.4 : 1); b.stop = Math.max(b.stop, hold); o.stop = Math.max(o.stop, hold);
  if (o.stance === 'dead') { push(o, o.x - b.x, o.z - b.z, mv.shove * 0.9 * (s?.mass ?? 1)); return; }
  q.calm = 0; o.poise -= wear;
  if (isHero(b) && mv.id === 'heavy' && m.build?.binds) binds(f, o, m.build.binds);
  shake(f, b, mv, o, behind);
}
/** What the blow does to the stand of o. */
function shake(f: Field, b: Body, mv: Move, o: Body, behind: boolean): void {
  const q = mind(o), s = q.sort, his = isHero(b) && mv.id === 'heavy' ? mind(b).build : null, sends = s && s.mass !== 0 && !s.big ? his?.sends : undefined, away = sends ? sends.far * Math.min(1, s?.mass ?? 1) : mv.shove * (1 + (o.eased ? o.eased / Math.max(1, s?.weight ?? 1) : 0)) * (s?.mass ?? (mv.straight && mv.heft ? HEFT[o.load] : o.load === 0 ? 1.15 : o.load >= 2 ? 0.75 : 1)), at = meet(b, o);
  const to = (): void => { if (mv.pull && mv.drags) { if (!q.build?.slick && s?.mass !== 0) mind(b).hooked = o; } else if (mv.pull && !q.build?.slick) push(o, b.x - o.x, b.z - o.z, flat(b, o) - mv.pull); else drive(b, mv, o, away); if (sends) q.wall = sends.wall; };
  if (o.stance === 'open') { to(); return; }
  if (s && o.poise <= 0) { o.poise = 0; to(); suffer(o, 'open', 'open'); f.tell({ t: 'opened-up', who: o, at }); return; }
  const arm = q.mv?.armour, inArm = o.stance === 'act' && arm && o.t >= arm[0] && o.t < arm[1] ? arm[2] : 0;
  const firm = (s ? s.firm + (q.row >= 3 ? 1 : 0) : q.grade.firm + (q.build?.firm ?? 0)) + inArm + (mv.pull ? -9 : 0);
  if (mv.force <= firm) { if (s && s.mass !== 0) push(o, o.x - b.x, o.z - b.z, away * 0.35); return; }
  const big = mv.force === 3 || (!s && o.poise <= 0), name = big ? 'hurt-big' : 'hurt';
  // Late in its recovery it would only be freed by being hurt.
  if (s && o.stance === 'act' && q.mv && o.t > q.mv.miss && (q.mv.free - o.t) / o.pace > C.acts[name].time) { to(); return; }
  if (isHero(o) && o.move === 'drink' && !q.bitten) { if (mv.force === 1 && q.build?.sip) { to(); return; } f.tell({ t: 'spilled', who: o, at }); }
  if (!s && o.poise <= 0) o.poise = o.poiseMax;
  if (s) q.row++;
  to(); suffer(o, 'hurt', name); if (!behind && !(s && (s.mass ?? 1) === 0)) o.face = angle(o.face + Math.max(-35, Math.min(35, angle(bearing(o, b) - o.face))));
  f.tell({ t: 'staggered', who: o, by: b, at });
}
/** Its sort with the shell it has now. */
function coat(b: Body): Sort | null { const m = mind(b), s = m.sort, q = m.shell; return !s || !q ? s : { ...s, taken: q.taken ?? s.taken, plate: q.plate === null ? undefined : q.plate ?? s.plate }; }
/** It has struck him past his guard, or holds him: some of his weight goes over to it. */
function takes(f: Field, b: Body, mv: Move, at: { x: number; y: number; z: number }): void {
  const m = mind(b), q = mv.takes; if (!q || ++m.landed % (q.every ?? 1) || m.took >= (q.most ?? Infinity)) return; const n = Math.min(q.weight, f.weight); if (n <= 0) return;
  m.took++; b.holds = (b.holds ?? 0) + n; f.weight -= n; f.tell({ t: 'robbed', who: b, count: n, at });
}
/** What it had taken, given back. */
export function repay(b: Body): number { const n = b.holds ?? 0; b.holds = 0; mind(b).landed = mind(b).took = 0; return n; }
/** Takes the damage off. True when it was the end. */
function harm(f: Field, o: Body, by: Body | null, damage: number, heavy: boolean, at: { x: number; y: number; z: number }): boolean {
  const n = Math.max(1, Math.round(damage)); o.hp = Math.max(!isHero(o) && mind(o).sort?.last ? 1 : 0, o.hp - n);
  f.tell({ t: 'hit', who: o, by, damage: n, heavy, at });
  if (o.hp > 0) return false;
  suffer(o, 'dead', ''); if (!isHero(o)) spill(f, o); f.tell({ t: 'died', who: o, by }); return true;
}
function guarded(f: Field, b: Body, mv: Move, h: HeroBody, share: number, at: { x: number; y: number; z: number }): void {
  const m = mind(h), B = m.build as Build, G = guardOf(m) as Shield, key = `${b.sort}/${mv.id}`, known = !!G.print && m.print === key, S = known ? { ...G, ...G.print } : G;
  if (G.print) m.print = key; if (known) f.tell({ t: 'printed', who: h, at });
  b.landed = 'guarded'; m.rest = 0; const cost = mv.guard * share * (1 - S.steady);
  // Raised a moment too early for a turn and just too late for rest: that costs a little more.
  h.stamina -= cost * (S.parry && mv.parry && m.up < S.parry[1] + 0.12 && m.up > S.parry[1] ? 1.25 : 1);
  const through = mv.damage * share * (1 - S.keeps) * (1 - B.absorb);
  if (through >= 1 && harm(f, h, b, through, false, at)) return;
  if (S.glass && !mv.lob) {
    m.cracked = true; f.tell({ t: 'shattered', who: h, at }); const s = coat(b);
    if (harm(f, b, h, S.glass.damage * (s?.taken ?? 1), false, at)) return;
    b.poise -= S.glass.push; mind(b).calm = 0; if (s && b.poise <= 0 && b.stance !== 'open') { b.poise = 0; suffer(b, 'open', 'open'); f.tell({ t: 'opened-up', who: b, at }); }
  }
  f.tell({ t: 'guarded', who: h, by: b, at }); b.stop = Math.max(b.stop, 0.05); h.stop = 0.05;
  if (h.stamina <= 0) { h.stamina = 0; m.rest = -0.35; suffer(h, 'hurt', 'guard-broken'); f.tell({ t: 'guard-broken', who: h }); push(h, h.x - b.x, h.z - b.z, 1.1); return; }
  if (!S.lies) drive(b, mv, h, mv.shove * (S.hard >= 2 ? 0.35 : 0.6) * (mv.heft ? HEFT[h.load] : 1));
  if (h.stance === 'idle' || h.move === 'guard-hit') { stance(h, 'act', 'guard-hit'); h.busy = 'guard'; m.mv = null; }
}
function turnedAside(f: Field, b: Body, mv: Move, h: HeroBody, turns: number, at: { x: number; y: number; z: number }): void {
  const m = mind(b), s = m.sort as Sort; b.landed = 'parried'; f.tell({ t: 'parried', who: h, by: b, at });
  b.poise -= turns; m.calm = 0; b.stop = h.stop = (mind(h).build?.moves.kill?.stop ?? 0.12) * 0.8; mind(h).up = 0; mind(h).off = 9; mind(h).keen = 3;
  const drag = mv.pull ? flat(b, h) - 1.5 : 0;
  if (b.poise <= 0 || mv.pull) { b.poise = 0; suffer(b, 'open', 'open'); f.tell({ t: 'opened-up', who: b, at }); }
  else suffer(b, 'hurt', s.big ? 'bounce' : 'hurt-big');
  // Who throws a hook and has it turned aside is dragged along by it.
  if (drag > 0) push(b, h.x - b.x, h.z - b.z, drag); else push(b, b.x - h.x, b.z - h.z, (b.stance === 'open' ? 0.3 : 0.7) * Math.min(1, s.mass ?? 1));
}
function grabbed(f: Field, b: Body, mv: Move, h: HeroBody, at: { x: number; y: number; z: number }): void {
  b.landed = 'hit'; f.tell({ t: 'caught', who: h, by: b, at }); if (mv.takes) takes(f, b, mv, at);
  if (mv.damage && harm(f, h, b, mv.damage * (1 - (mind(h).build as Build).absorb), true, at)) return;
  suffer(h, 'hurt', 'caught');
  const to = mv.carry || (mv.hoists && h.load <= 1) ? (f.place(b) as { carry?: [number, number, number] } | null)?.carry : null;
  if (to && mv.hoists) { mind(h).lift = { from: [h.x, h.y, h.z], to, t: 0 }; mind(h).pair = b; mind(b).pair = h; h.way = 'still'; h.wayT = 0; h.vx = h.vz = 0; return; }
  if (to) { mind(b).door = { x: to[0], z: to[2] }; mind(h).pair = b; mind(b).pair = h; mind(b).held = 0; return; }
  mind(h).drain = mv.drains ?? 0; mind(h).held = (mv.hold ?? 0) * (mind(h).build?.wrings ?? 1); push(h, b.x + Math.sin(b.face / DEG) * (b.r + 0.6) - h.x, b.z + Math.cos(b.face / DEG) * (b.r + 0.6) - h.z, 0.8);
}

/** He hangs in it: first up, then across, through whatever is there. Nothing reaches him, and he arrives even if nobody pulls any more. */
const HOIST = 2.6, RISES = 0.62;
function hoisted(h: HeroBody, dt: number, f: Field): void {
  const m = mind(h), q = m.lift; if (!q) return; q.t += dt; const ease = (k: number): number => { const v = Math.max(0, Math.min(1, k)); return v * v * (3 - 2 * v); }, up = ease(q.t / HOIST / RISES), over = ease((q.t / HOIST - RISES) / (1 - RISES));
  h.stance = 'hurt'; h.move = 'caught'; h.t = Math.min(q.t, 0.5); h.stop = 0; h.x = q.from[0] + (q.to[0] - q.from[0]) * over; h.y = q.from[1] + (q.to[1] - q.from[1]) * up; h.z = q.from[2] + (q.to[2] - q.from[2]) * over; if (q.t < HOIST) return;
  h.y = f.ground.floorAt(h.x, h.z, q.to[1] + 0.5) ?? q.to[1]; h.way = 'ground'; h.wayT = 0; h.from = h.y; m.lift = null; m.left = 0; free(h);
}
/** It walks with him in its hands to the place the land gives for it, and sets him down there. */
function carries(f: Field, b: Body, mv: Move, dt: number): void {
  const m = mind(b), h = f.hero; if (mv.hoists) { if (mind(h).pair !== b) { m.pair = null; b.t = Math.max(b.t, mv.miss); } return; }
  const to = m.door as { x: number; z: number }, arm = b.r + 0.55; m.held += dt;
  const there = flat(b, to) < arm + 0.4 || m.held > 6;
  if (h.stance !== 'hurt' || h.move !== 'caught') { m.pair = null; b.t = Math.max(b.t, mv.miss); return; }
  if (m.held > 0.4 && !there) { face(b, bearing(b, to), 160, dt); ahead(b, 3.4); }
  const x = b.x + Math.sin(b.face / DEG) * arm - h.x, z = b.z + Math.cos(b.face / DEG) * arm - h.z, v = Math.min(8, Math.hypot(x, z) / 0.08), d = Math.hypot(x, z) || 1;
  h.vx = x / d * v; h.vz = z / d * v;
  if (there && m.held > 0.8) { m.pair = null; mind(h).pair = null; suffer(h, 'down', 'down'); b.t = mv.miss; }
}

// ───────── Things that fly at him and come down on him ─────────

/** What a foe threw has reached him. It is only kept off or not: nobody is thrown back by it from afar. */
function flung(f: Field, b: Body, mv: Move, at: { x: number; y: number; z: number }): void {
  const h = f.hero, m = mind(h), B = m.build as Build, S = guardOf(m), from = angle(bearing(h, { x: at.x - (h.x - at.x), z: at.z - (h.z - at.z) }) - h.face);
  if (S && covers(h, S, from)) { m.rest = 0; h.stamina = Math.max(0, h.stamina - mv.guard * (1 - S.steady)); f.tell({ t: 'guarded', who: h, by: b, at }); if (h.stamina <= 0) { m.rest = -0.35; suffer(h, 'hurt', 'guard-broken'); f.tell({ t: 'guard-broken', who: h }); } return; }
  if (harm(f, h, b, mv.damage * (B.pads ?? 1) * (1 - B.absorb), false, at)) return;
  h.poise -= mv.push; m.calm = 0; shake(f, b, mv, h, false);
}
/** Something from above comes down at `at`: on the hero, and on whatever foe has let itself be drawn there. */
export function crush(f: Field, at: { x: number; y: number; z: number }, q: Falling): void {
  for (const b of [f.hero, ...f.foes]) {
    if (b === q.not || b.hidden || b.stance === 'dead' || (q.rolled && isHero(b) && safe(b)) || Math.abs(b.y - at.y) > 1.5 || flat(b, at) > q.r + b.r) continue;
    const m = mind(b), hit = { x: b.x, y: b.y + b.tall * 0.9, z: b.z };
    if (isHero(b)) {
      if (m.pair) continue; const S = guardOf(m), B = m.build as Build;
      if (b.guard && ((q.small && S?.over) || (S?.lies && b.lying))) { m.rest = 0; b.stamina = Math.max(0, b.stamina - q.push * (1 - S.steady)); f.tell({ t: 'guarded', who: b, by: b, at: hit }); continue; }
      if (harm(f, b, null, q.damage * (B.pads ?? 1) * (1 - B.absorb), true, hit)) continue;
      push(b, b.x - at.x, b.z - at.z, 0.6); if (q.small) suffer(b, 'hurt', 'hurt-big'); else suffer(b, 'down', 'down'); continue;
    }
    if (harm(f, b, null, q.damage * (1 - (m.sort?.absorb ?? 0)), true, hit)) continue;
    b.poise -= q.push; m.calm = 0; if (m.pair) continue;
    if (b.poise <= 0) { b.poise = 0; suffer(b, 'open', 'open'); f.tell({ t: 'opened-up', who: b, at: hit }); } else if (!m.sort?.big) suffer(b, 'hurt', 'hurt-big');
  }
}

// ───────── Falling ─────────

/** Metres one lands without harm, and from where on nobody gets up. A heavy one falls harder. */
export const SOFT = [5, 4.5, 3.6, 2.8], DEADLY = [19, 17, 14, 11];
/** A body has landed after so many metres. */
export function fallen(f: Field, b: Body, deep: number): void {
  const m = mind(b); if (b.stance === 'dead' || (m.sort?.big && deep <= 60)) return;
  const plunge = m.plunge; m.plunge = false; m.gx = m.gz = 0;
  const lo = SOFT[b.load], hi = DEADLY[b.load], k = (deep - lo) / (hi - lo), at = { x: b.x, y: b.y, z: b.z };
  // Whom he lands on breaks his fall.
  const soft = plunge && isHero(b) && f.foes.some((o) => o.stance !== 'dead' && Math.abs(o.y - b.y) < 1 && gap(b, o) < 1.2);
  const pad = isHero(b) && deep <= 60 ? m.pads.findIndex((q) => Math.abs(q.y - b.y) < 0.8 && Math.hypot(q.x - b.x, q.z - b.z) < 1.3) : -1;
  if (pad >= 0 && k > 0) { const [q] = m.pads.splice(pad, 1); f.tell({ t: 'burst', at: q }); if (plunge && begin(f, b, 'fall-hit')) (b as HeroBody).busy = 'swing'; return; }
  if (deep > 60 || k >= 1) { harm(f, b, null, 9999, true, at); return; }
  if (k > 0 && harm(f, b, null, b.hpMax * Math.pow(k, 1.25) * (soft ? 0.4 : 1) * (m.build?.falls ?? 1), true, at)) return;
  if (plunge && isHero(b) && deep > 1.2 && begin(f, b, 'fall-hit')) { b.busy = 'swing'; return; }
  if (deep > lo * 0.7) suffer(b, k > 0.35 ? 'down' : 'hurt', k > 0.35 ? 'down' : 'hard-landing');
}
