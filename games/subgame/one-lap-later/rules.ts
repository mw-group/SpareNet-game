// The planet without a screen: beans that go round, bugs that gnaw, three great ones, the gate of time between two beans.
// Everything is plain data (World), so the check script can copy a world and try a shot before taking it.
// Angles are degrees clockwise from the top; a direction is 1 (clockwise) or -1.
import { PLANETS } from './planets';

export type Kind = 'fuzz' | 'shield' | 'flea' | 'drill' | 'lamp' | 'clump' | 'sucker' | 'gnaw' | 'mirror' | 'moth';
export type Dir = 1 | -1;
export type Lane = 0 | 1;

interface Spec { hp: number; walk: number; gnaw: number; half: number }
/** Hardness, steps in degrees a second, seconds for a piece of peel, half its width in degrees. */
export const SPEC: Record<Kind, Spec> = {
  fuzz: { hp: 2, walk: 11, gnaw: 15, half: 7 }, shield: { hp: 4, walk: 11, gnaw: 15, half: 8 }, flea: { hp: 2, walk: 11, gnaw: 15, half: 7 }, drill: { hp: 5, walk: 0, gnaw: 9, half: 7 },
  lamp: { hp: 3, walk: 11, gnaw: 15, half: 7 }, clump: { hp: 8, walk: 8, gnaw: 15, half: 10 }, sucker: { hp: 6, walk: 9, gnaw: 18, half: 8 },
  gnaw: { hp: 90, walk: 4, gnaw: 18, half: 14 }, mirror: { hp: 100, walk: 4, gnaw: 18, half: 14 }, moth: { hp: 160, walk: 5, gnaw: 18, half: 14 },
};
export const isBoss = (k: Kind): boolean => k === 'gnaw' || k === 'mirror' || k === 'moth';

export const HALF = 180, WALK = 45, GAP = 0.6, FALL = 1.3, BOUNCE = 25, SAFE = 1.4, HIDE = 90, CLEAR = 0.14;
/** Two beans must reach the player together (one jump) or this far apart (two jumps). */
const TOGETHER = 0.13;

export interface Bug {
  id: number; kind: Kind; a: number; hp: number; max: number;
  /** Seconds until it has landed; gnawing so far; its own clock; how fat a sucker is; hits taken since the last call for help. */
  falling: number; ate: number; clock: number; fat: number; owed: number;
  /** Which way it looks. The mirror: seconds without mirrors. The moth: its lane, and seconds with folded wings. */
  look: Dir; bare: number; lane: Lane; fold: number; hurt: number; gone: boolean;
}
export interface Bean {
  id: number; a: number; dir: Dir; lane: Lane; flown: number; limit: number;
  /** Heat the bean has at least, whatever it has flown: caught beans and those thrown back by a mirror. */
  least: number; split: boolean; dive: boolean; slow: boolean; gone: boolean; passed: boolean;
}
export type Happening =
  | { what: 'shot'; a: number; dir: Dir; lane: Lane } | { what: 'jump' } | { what: 'turn' } | { what: 'catch'; heat: number } | { what: 'dry' }
  | { what: 'hot'; a: number; lane: Lane; heat: number } | { what: 'split'; a: number }
  | { what: 'hit'; a: number; lane: Lane; damage: number; heat: number; bug: number } | { what: 'clang'; a: number; lane: Lane; bug: number } | { what: 'gulp'; a: number; bug: number } | { what: 'crack'; a: number; bug: number }
  | { what: 'dead'; a: number; kind: Kind; heat: number; bug: number } | { what: 'plop'; a: number; lane: Lane }
  | { what: 'ouch'; own: boolean; a: number } | { what: 'eaten'; piece: number; a: number } | { what: 'land'; a: number; kind: Kind; bug: number } | { what: 'fall'; a: number; kind: Kind; bug: number }
  | { what: 'wave'; n: number } | { what: 'heal'; heart: boolean; peel: boolean } | { what: 'change'; rule: number } | { what: 'won' | 'lost' };

export interface Gear { chain: number; soles: number; laps: number; peel: number; glove: number; back: number; fork: number }
export const NO_GEAR: Gear = { chain: 0, soles: 0, laps: 0, peel: 0, glove: 0, back: 0, fork: 0 };
export interface Part { id: keyof Gear; prices: number[]; from: number }
/** `from`: planets won before the workshop offers it. */
export const PARTS: Part[] = [
  { id: 'chain', prices: [60, 140, 260], from: 0 }, { id: 'soles', prices: [50, 120, 220], from: 0 }, { id: 'laps', prices: [100, 320], from: 1 }, { id: 'peel', prices: [90, 200], from: 2 },
  { id: 'glove', prices: [160, 300], from: 3 }, { id: 'back', prices: [240], from: 5 }, { id: 'fork', prices: [300, 480], from: 6 },
];
export const prize = (no: number): number => 70 + 18 * no + (no % 4 === 3 ? 60 : 0);

export interface World {
  no: number; endless: boolean; seed: number; ids: number; t: number; over: '' | 'won' | 'lost';
  /** The player: angle, side, seconds in the air (-1 on the ground), safe seconds after a blow, being pushed. */
  a: number; dir: Dir; air: number; safe: number; push: number; held: number; hearts: number;
  /** Peel, piece by piece: true is still there. */
  peel: boolean[];
  bugs: Bug[]; beans: Bean[]; wait: number; volley: { left: number; next: number; dir: Dir; lane: Lane; heat: number }[]; hand: number[];
  spin: number; limit: number; wave: number; waves: Kind[][]; rest: number; nextFall: number; cap: number; total: number; dead: number;
  /** For the badges. */
  bitten: number; own: number; reds: number; shots: number; longest: number; laps: number;
  rule: number; gear: Gear; events: Happening[];
}

export const norm = (a: number): number => ((a % 360) + 360) % 360;
/** From a to b the short way, -180 to 180. */
export const gap = (a: number, b: number): number => { const d = norm(b - a); return d > 180 ? d - 360 : d; };
export function random(w: World): number { w.seed = (Math.imul(w.seed, 1664525) + 1013904223) >>> 0; return (w.seed >>> 8) / 2 ** 24; }
export const jumpTime = (g: Gear): number => 0.5 + g.soles * 0.04;
/** 0 on the ground to 1 at the top of the jump. */
export const height = (w: World): number => (w.air < 0 ? 0 : Math.sin((Math.PI * Math.min(w.air, jumpTime(w.gear))) / jumpTime(w.gear)));
export const heatOf = (b: Bean): number => Math.max(b.least, b.flown >= 360 ? 3 : b.flown >= HALF ? 2 : 1);
export const volleySize = (g: Gear): number => 1 + Math.min(2, g.chain);
/** Beans of the same volley count one by one against the limit; those a mirror or the fork made do not. */
export const inAir = (w: World): number => w.beans.reduce((n, b) => n + (b.gone || b.split ? 0 : 1), 0) + w.volley.reduce((n, v) => n + v.left, 0);
export const inFlea = (b: Bug): boolean => b.kind === 'flea' && b.clock % 1.6 >= 0.8;
export const hidden = (w: World, b: Bug): boolean => b.kind === 'drill' && Math.abs(gap(b.a, w.a)) < HIDE;
/** The side of the gnawer that stands open: -1 left, 0 top, 1 right; four seconds each. */
export const openSide = (b: Bug): -1 | 0 | 1 => ([-1, 0, 1, 0] as const)[Math.floor(b.clock / 4) % 4];

function blank(gear: Gear, seed: number): World {
  const pieces = 5 + gear.peel;
  return {
    no: 0, endless: false, seed: seed >>> 0, ids: 0, t: 0, over: '', a: 0, dir: 1, air: -1, safe: 0, push: 0, held: 0, hearts: 4, peel: Array.from({ length: pieces }, () => true),
    bugs: [], beans: [], wait: 0, volley: [], hand: [], spin: 120, limit: gear.chain >= 3 ? 6 : 5, wave: -1, waves: [], rest: 2.4, nextFall: 0, cap: 3, total: 0, dead: 0,
    bitten: 0, own: 0, reds: 0, shots: 0, longest: 0, laps: 0, rule: -1, gear, events: [],
  };
}
const SHARE = [0.15, 0.17, 0.18, 0.22, 0.28];
export function openPlanet(no: number, gear: Gear, seed = 0): World {
  const w = blank(gear, 300 + no * 41 + seed * 977), plan = PLANETS[no];
  w.no = no; w.spin = plan.spin ?? 120; if (plan.limit) w.limit = plan.limit + (gear.chain >= 3 ? 1 : 0);
  const count = { ...plan.bugs }, boss = plan.boss, fresh = plan.fresh && count[plan.fresh] ? plan.fresh : null;
  // Kinds take turns, so that every wave is mixed; the new one waits for the third wave and comes alone.
  const line = (Object.keys(count) as Kind[]).flatMap((k) => Array.from({ length: count[k] ?? 0 }, (_, i) => ({ k, at: (i + 0.5) / count[k]! }))).sort((a, b) => a.at - b.at).map((x) => x.k);
  const old = fresh ? line.filter((k) => k !== fresh) : line, news = fresh ? line.filter((k) => k === fresh) : [];
  const waves: Kind[][] = [[], [], [], [], []], early = Math.min(old.length, Math.round(line.length * (SHARE[0] + SHARE[1])));
  old.slice(0, early).forEach((k, i) => waves[i < early / 2 ? 0 : 1].push(k));
  if (news.length) waves[2].push(news.shift()!);
  const rest = [...news.map((k, i) => ({ k, at: (i + 0.4) / news.length })), ...old.slice(early).map((k, i, l) => ({ k, at: (i + 0.5) / l.length }))].sort((a, b) => a.at - b.at).map((x) => x.k), room = [line.length * SHARE[2] - waves[2].length, line.length * SHARE[3]];
  const second = Math.max(0, Math.round(room[0])), third = second + Math.round(room[1]);
  rest.forEach((k, i) => waves[i < second ? 2 : i < third ? 3 : 4].push(k));
  if (boss) { waves[3].push(...waves[4]); waves[4] = [boss]; }
  w.waves = waves; w.total = line.length + (boss ? 1 : 0);
  return w;
}
/** The planet without an end: one more bug at a time every 40 seconds, another rule every three minutes. */
export function openEndless(gear: Gear, seed: number): World { const w = blank(gear, seed); w.no = -1; w.endless = true; w.cap = 2; return w; }

function put(w: World, kind: Kind, a: number, falling = FALL): Bug {
  const b: Bug = { id: ++w.ids, kind, a: norm(a), hp: SPEC[kind].hp, max: SPEC[kind].hp, falling, ate: 0, clock: 0, fat: 0, owed: 0, look: 1, bare: 0, lane: 1, fold: 0, hurt: 0, gone: false };
  w.bugs.push(b); if (falling > 0) w.events.push({ what: 'fall', a: b.a, kind, bug: b.id });
  return b;
}
/** Somewhere away from the player and from the other bugs. The first two of all land in front and behind. */
function place(w: World): number {
  if (w.no === 0 && w.wave === 0 && w.ids < 2) return w.a + (w.ids ? -w.dir * 95 : w.dir * 60);
  let best = w.a + 180, most = -1;
  for (let i = 0; i < 7; i++) { const a = random(w) * 360, far = Math.min(Math.abs(gap(a, w.a)) - 45, ...w.bugs.map((b) => Math.abs(gap(a, b.a)) * 1.4)); if (far > most) { most = far; best = a; } }
  return best;
}

// ───────── What the player does ─────────

export function turn(w: World, dir: Dir): void { if (w.dir !== dir) { w.dir = dir; w.events.push({ what: 'turn' }); } }
export function jump(w: World): boolean { if (w.air >= 0 || w.over) return false; w.air = 0; w.events.push({ what: 'jump' }); return true; }
/** A bean that comes from behind or in front and can be caught now. */
export const catchable = (w: World): Bean | undefined => (w.hand.length >= w.gear.glove ? undefined : w.beans.find((b) => !b.gone && b.lane === 0 && b.flown > 60 && Math.abs(gap(b.a, w.a)) < 15 && gap(b.a, w.a) * b.dir > -3));
/** Fires, or catches the bean that is just arriving. `both`: the button is being held, which with the backhand sends one each way. */
export function fire(w: World, both = false): boolean {
  if (w.over) return false;
  const c = catchable(w); if (c) { c.gone = true; w.hand.push(heatOf(c)); w.events.push({ what: 'catch', heat: heatOf(c) }); w.wait = Math.max(w.wait, 0.12); return true; }
  if (w.wait > 0) return false;
  const lane: Lane = height(w) > 0.35 ? 1 : 0, heat = w.hand.shift() ?? 0, room = w.limit - inAir(w);
  if (room <= 0) { w.events.push({ what: 'dry' }); w.wait = 0.25; return false; }
  const n = heat ? 1 : Math.min(volleySize(w.gear), room);
  w.volley.push({ left: n, next: 0, dir: w.dir, lane, heat });
  if (both && w.gear.back && room > n) w.volley.push({ left: 1, next: 0, dir: -w.dir as Dir, lane, heat: 0 });
  w.wait = n > 1 ? 0.75 : GAP; w.shots++;
  return true;
}
function release(w: World, dir: Dir, lane: Lane, heat: number): void {
  w.beans.push({ id: ++w.ids, a: norm(w.a + dir * 9), dir, lane, flown: 9, limit: (2 + w.gear.laps) * 360, least: heat, split: false, dive: false, slow: false, gone: false, passed: false });
  w.events.push({ what: 'shot', a: w.a, dir, lane });
}

// ───────── Bean meets bug ─────────

function hurt(w: World, b: Bug, bean: Bean, damage: number): void {
  b.hp -= damage; b.hurt = 0.25; b.owed += damage; bean.gone = true; const heat = heatOf(bean);
  w.events.push({ what: 'hit', a: b.a, lane: bean.lane, damage, heat, bug: b.id });
  if (b.hp > 0) { if (b.kind === 'gnaw' && b.owed >= 15) { b.owed -= 15; for (let i = 0; i < 3; i++) put(w, 'fuzz', b.a + 90 + i * 90 + random(w) * 30); } return; }
  b.gone = true; w.dead++; if (heat === 3) w.reds++;
  w.events.push({ what: 'dead', a: b.a, kind: b.kind, heat, bug: b.id });
  if (b.kind === 'clump') for (const s of [-1, 1]) put(w, 'fuzz', b.a + s * 30, 0.45);
  if (isBoss(b.kind)) for (const o of w.bugs) if (!o.gone && o !== b) { o.gone = true; w.events.push({ what: 'dead', a: o.a, kind: o.kind, heat: 1, bug: o.id }); }
}
/** Turns a bean round and lifts it onto the high way; it comes down after half a lap. */
function bounce(w: World, b: Bug, bean: Bean): void { bean.dir = -bean.dir as Dir; bean.lane = 1; bean.flown = 0; bean.least = 1; bean.limit = 180; w.events.push({ what: 'clang', a: b.a, lane: 1, bug: b.id }); }
/** True when the bean is done with this bug (gone or thrown back). */
function meet(w: World, b: Bug, bean: Bean): boolean {
  const heat = heatOf(bean), k = b.kind;
  if (b.falling > 0 || hidden(w, b)) return false;
  if (k === 'lamp') { if (bean.lane === 1) { hurt(w, b, bean, heat); return true; } return false; }
  if (k === 'moth') { if (b.fold > 0 || bean.lane !== b.lane) return false; hurt(w, b, bean, heat); return true; }
  if (bean.lane === 1) {
    if (inFlea(b)) { hurt(w, b, bean, heat); return true; }
    if (k === 'gnaw' && openSide(b) === 0) { hurt(w, b, bean, heat); return true; }
    if (k === 'mirror' && b.bare > 0) { hurt(w, b, bean, heat); return true; }
    // Over the shield the bean tips down onto whoever hides behind it, or onto the back of the shield bug itself.
    if (k === 'shield' && b.look !== bean.dir) { const back = w.bugs.find((o) => o !== b && !o.gone && o.falling <= 0 && gap(b.a, o.a) * bean.dir > 0 && gap(b.a, o.a) * bean.dir < 20 && !hidden(w, o)) ?? b; hurt(w, back, bean, Math.max(2, heat)); return true; }
    if (bean.dive && k !== 'gnaw' && k !== 'mirror' && !(k === 'sucker' && heat < 2)) { hurt(w, b, bean, heat); return true; }
    return false;
  }
  if (inFlea(b)) return false;
  if (k === 'shield' && b.look !== bean.dir) { bounce(w, b, bean); return true; }
  if (k === 'sucker' && heat < 2) { bean.gone = true; b.fat = Math.min(4, b.fat + 1); w.events.push({ what: 'gulp', a: b.a, bug: b.id }); return true; }
  if (k === 'gnaw') { if (openSide(b) === -bean.dir) hurt(w, b, bean, heat); else bounce(w, b, bean); return true; }
  if (k === 'mirror' && b.bare <= 0) {
    if (heat === 3) { b.bare = 6; bean.gone = true; w.events.push({ what: 'crack', a: b.a, bug: b.id }); return true; }
    bean.dir = -bean.dir as Dir; bean.least = heat + 1; bean.flown = 1; w.events.push({ what: 'clang', a: b.a, lane: 0, bug: b.id }); return true;
  }
  hurt(w, b, bean, heat); return true;
}

// ───────── Time goes on ─────────

function blow(w: World, own: boolean, from: number): void {
  if (w.safe > 0) return;
  w.hearts--; w.safe = SAFE; w.push = own ? 0 : BOUNCE * (gap(from, w.a) >= 0 ? 1 : -1); if (own) w.own++;
  w.events.push({ what: 'ouch', own, a: w.a });
  if (w.hearts <= 0) finish(w, 'lost');
}
function finish(w: World, how: 'won' | 'lost'): void { if (w.over) return; w.over = how; w.events.push({ what: how }); }

/** Seconds until a low bean is at the player's feet, if everything stays as it is. */
export const arrives = (w: World, b: Bean): number => norm((w.a - b.a) * b.dir) / w.spin;

/** `walk`: -1, 0 or 1. */
export function step(w: World, dt: number, walk: Dir | 0 = 0): void {
  if (w.over) return;
  w.t += dt; w.wait = Math.max(0, w.wait - dt); w.safe = Math.max(0, w.safe - dt); w.laps = (w.t * w.spin) / 360;
  if (w.air >= 0 && (w.air += dt) >= jumpTime(w.gear)) w.air = -1;
  if (w.push) { const d = Math.sign(w.push) * Math.min(Math.abs(w.push), 110 * dt); w.a = norm(w.a + d); w.push -= d; } else if (walk) w.a = norm(w.a + walk * WALK * dt);
  for (const v of w.volley) { v.next -= dt; if (v.next <= 0 && v.left > 0) { release(w, v.dir, v.lane, v.heat); v.left--; v.next = 0.1; } }
  w.volley = w.volley.filter((v) => v.left > 0);

  // Never two beans that one jump cannot clear and two jumps cannot either: the later one holds back.
  const need = jumpTime(w.gear) + 0.1, due = w.beans.filter((b) => !b.gone && b.lane === 0).map((b) => ({ b, t: arrives(w, b) })).filter((x) => x.t < 1.8).sort((p, q) => p.t - q.t);
  for (const b of w.beans) b.slow = false;
  let from = due[0]?.t ?? 0, last = from;
  for (const x of due.slice(1)) { if (x.t - from > TOGETHER + 0.1 || x.t - last > TOGETHER) { if (x.t - last < need) x.b.slow = true; from = x.t; } last = Math.max(last, x.t); }

  for (const b of w.beans.slice()) {
    if (b.gone) continue;
    const go = w.spin * dt * (b.slow ? 0.6 : 1), was = heatOf(b), a0 = b.a;
    b.a = norm(b.a + b.dir * go); b.flown += go; w.longest = Math.max(w.longest, b.flown);
    const now = heatOf(b); if (now > was) w.events.push({ what: 'hot', a: b.a, lane: b.lane, heat: now });
    if (w.gear.fork && !b.split && b.lane === 0 && b.flown >= 180 && b.flown - go < 180) { w.beans.push({ ...b, id: ++w.ids, lane: 1, split: true, dive: w.gear.fork > 1, limit: 720 }); w.events.push({ what: 'split', a: b.a }); }
    if (b.flown >= b.limit) { b.gone = true; w.events.push({ what: 'plop', a: b.a, lane: b.lane }); continue; }
    for (const g of w.bugs) {
      if (g.gone) continue;
      const edge = SPEC[g.kind].half * 0.6, d0 = gap(a0, g.a) * b.dir - edge, d1 = d0 - go;
      if (d0 >= 0 && d1 < 0 && meet(w, g, b)) break;
    }
    if (b.gone || b.lane) continue;
    // At the feet of the player.
    const p0 = gap(a0, w.a) * b.dir, p1 = p0 - go; if (b.flown > 40 && p0 >= -2 && p1 < 0 && Math.abs(p0) < 40 && height(w) < CLEAR * 2) { if (w.safe <= 0) { b.gone = true; blow(w, true, b.a); if (w.over) return; } }
  }
  w.beans = w.beans.filter((b) => !b.gone);

  for (const b of w.bugs) {
    if (b.gone) continue;
    if (b.falling > 0) { b.falling -= dt; if (b.falling <= 0) w.events.push({ what: 'land', a: b.a, kind: b.kind, bug: b.id }); continue; }
    const s = SPEC[b.kind], d = gap(b.a, w.a); b.clock += dt; b.hurt = Math.max(0, b.hurt - dt); if (Math.abs(d) < 176) b.look = d >= 0 ? 1 : -1;
    if (s.walk && Math.abs(d) > 3) b.a = norm(b.a + Math.sign(d) * s.walk * dt);
    if (b.kind === 'mirror') b.bare = Math.max(0, b.bare - dt);
    if (b.kind === 'moth') { if (b.fold > 0) { b.fold -= dt; if (b.fold <= 0) b.lane = (1 - b.lane) as Lane; } else if (b.clock >= 5) { b.clock = 0; b.fold = 0.8; } }
    // A lamp and a high moth pass over the head; everything else bites.
    const low = b.kind !== 'lamp' && !(b.kind === 'moth' && b.lane === 1) && !hidden(w, b), high = inFlea(b);
    if (low && Math.abs(gap(b.a, w.a)) < s.half * 0.75 + 3 && (high ? height(w) > 0.5 : height(w) < (isBoss(b.kind) ? 0.95 : 0.55))) { blow(w, false, b.a); if (w.over) return; }
    if ((b.ate += dt) >= s.gnaw) { b.ate = 0; bite(w, b.a); if (w.over) return; }
  }
  w.bugs = w.bugs.filter((b) => !b.gone);
  bring(w, dt);
}
function bite(w: World, a: number): void {
  const n = w.peel.length; let best = -1, least = 999;
  for (let i = 0; i < n; i++) if (w.peel[i]) { const d = Math.abs(gap(((i + 0.5) * 360) / n, a)); if (d < least) { least = d; best = i; } }
  if (best >= 0) { w.peel[best] = false; w.bitten++; w.events.push({ what: 'eaten', piece: best, a }); }
  if (!w.peel.some(Boolean)) finish(w, 'lost');
}
const CAPS = [2, 3, 4, 5, 6], ENDLESS: [Kind, number][] = [['fuzz', 0], ['flea', 30], ['shield', 60], ['lamp', 100], ['drill', 140], ['clump', 180], ['sucker', 230]];
/** Rules of the planet without an end: turns the other way, shrinks, the two ways change places. */
export const RULES = 3;
function bring(w: World, dt: number): void {
  if (w.endless) {
    const rule = Math.floor(w.t / 180) % (RULES + 1) - 1; w.cap = Math.min(7, 2 + Math.floor(w.t / 40));
    if (rule !== w.rule) { w.rule = rule; w.spin = rule === 1 ? 150 : 120; if (rule === 0) for (const b of w.beans) b.dir = -b.dir as Dir; if (rule === 2) for (const b of w.beans) b.lane = (1 - b.lane) as Lane; if (w.t > 1) { if (w.hearts < 4) w.hearts++; w.events.push({ what: 'change', rule }); } }
    if ((w.nextFall -= dt) <= 0 && w.bugs.length < w.cap) { const l = ENDLESS.filter(([, t]) => w.t >= t); put(w, l[Math.floor(random(w) * l.length)][0], place(w)); w.nextFall = Math.max(1, 3 - w.t / 200); }
    return;
  }
  const coming = w.waves[w.wave];
  if (!coming?.length && !w.bugs.length) {
    if (w.wave >= 4) { finish(w, 'won'); return; }
    if (w.rest === 0 && w.wave >= 0) {
      const heart = w.hearts < 4, hole = w.peel.indexOf(false); if (heart) w.hearts++; if (hole >= 0) w.peel[hole] = true;
      w.events.push({ what: 'heal', heart, peel: hole >= 0 }); w.rest = 1.6; return;
    }
    if ((w.rest -= dt) > 0) return;
    w.rest = 0; w.wave++; w.nextFall = 0.2; w.cap = CAPS[w.wave] + (w.no > 5 ? 1 : 0); w.events.push({ what: 'wave', n: w.wave }); return;
  }
  if (!coming?.length) { return; }
  // In the third wave the new one stays alone for four seconds.
  const lone = w.wave === 2 && PLANETS[w.no].fresh === w.bugs[0]?.kind && w.bugs.length === 1 && w.bugs[0].clock < 4 && w.bugs[0].id > 0;
  if ((w.nextFall -= dt) <= 0 && w.bugs.length < w.cap && !lone) { put(w, coming.shift()!, place(w)); w.nextFall = 1.5 - w.no * 0.06; }
}
export const badgesOf = (w: World): [boolean, boolean, boolean] => { const won = w.over === 'won'; return [won && !w.bitten, won && !w.own, won && w.reds >= 3]; };
export const progress = (w: World): number => (w.total ? Math.min(1, w.dead / w.total) : 0);
