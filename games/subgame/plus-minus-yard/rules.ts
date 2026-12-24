// The yard without a screen: what pulls on what, who walks where, what a crash is worth, when the gate is lost.
// Everything is plain data (Yard), so the check scripts can copy a yard and try a shot before taking it.
import { YARDS, type Puzzle, type YardPlan } from './levels';

export type Kind =
  | 'barrel' | 'engine' | 'car' | 'pipe' | 'cube'
  | 'dog' | 'drum' | 'dozer' | 'rubber' | 'plusbot' | 'rat' | 'tower' | 'truck'
  | 'press' | 'crane' | 'coil' | 'furnace';
export type Sign = 1 | -1;

interface Spec { mass: number; r: number; hp: number; speed: number }
/** Weight, half width, hardness (0: scrap, never breaks) and walking speed. */
export const SPEC: Record<Kind, Spec> = {
  barrel: { mass: 1, r: 19, hp: 0, speed: 0 }, engine: { mass: 3, r: 25, hp: 0, speed: 0 }, car: { mass: 8, r: 54, hp: 0, speed: 0 },
  pipe: { mass: 8, r: 32, hp: 0, speed: 0 }, cube: { mass: 20, r: 38, hp: 0, speed: 0 },
  dog: { mass: 1, r: 26, hp: 6, speed: 60 }, drum: { mass: 3, r: 26, hp: 10, speed: 35 }, dozer: { mass: 8, r: 46, hp: 30, speed: 20 },
  rubber: { mass: 3, r: 27, hp: 8, speed: 40 }, plusbot: { mass: 3, r: 28, hp: 14, speed: 35 }, rat: { mass: 1, r: 20, hp: 4, speed: 90 },
  tower: { mass: 40, r: 32, hp: 40, speed: 0 }, truck: { mass: 20, r: 66, hp: 60, speed: 15 },
  press: { mass: 40, r: 84, hp: 150, speed: 5 }, crane: { mass: 40, r: 46, hp: 260, speed: 0 }, coil: { mass: 40, r: 34, hp: 80, speed: 0 }, furnace: { mass: 40, r: 62, hp: 180, speed: 0 },
};
export const isScrap = (k: Kind): boolean => SPEC[k].hp === 0;
export const isBoss = (k: Kind): boolean => k === 'press' || k === 'crane' || k === 'coil' || k === 'furnace';
export const fixed = (k: Kind): boolean => k === 'tower' || isBoss(k);

export const FORCE = 2600, REACH = 420, EDGE = 600, HANG = 300, GATE = 40, MARKS = 6, LOOK = 6, FLYING = 90, TOWER_REACH = 300, FLIPS = 3;
const GRAVITY = 1500, DROP = 12;

export interface Thing {
  id: number; kind: Kind; x: number; v: number;
  /** Height over the ground: cars on the hook, scrap let down by the yard crane. */
  h: number; vh: number;
  hang: boolean; release: number;
  hp: number; mark: 0 | Sign; left: number;
  /** Things marked by one and the same shot do not push each other. */
  link: number;
  /** Which way a machine walks (towards the gate) and how long it is dazed. */
  dir: Sign; daze: number;
  age: number; hitAt: number; hitBy: number;
  /** Mouth of the press, needle of the plant, time of the tower; what truck, press and crane carry; the sign of the plant. */
  clock: number; load: number; gone: boolean;
}
export type Happening =
  | { what: 'shot'; x: number; h: number; sign: Sign; on: number; ok: boolean }
  | { what: 'crash'; x: number; h: number; score: number; a: number; b: number; big: boolean }
  | { what: 'dead'; x: number; kind: Kind; id: number; chain: number }
  | { what: 'gate'; x: number; plates: number }
  | { what: 'ground'; x: number; sign: Sign; reach: number }
  | { what: 'flip'; sign: Sign } | { what: 'wave'; n: number } | { what: 'arrive'; id: number; kind: Kind }
  | { what: 'land' | 'crush' | 'steal' | 'throw'; x: number; id: number }
  | { what: 'spill' | 'eat' | 'spit' | 'open'; x: number }
  | { what: 'won' | 'lost' | 'refill' };

export interface Gear { coil: number; load: number; hold: number; plates: number; again: number; earth: number; chain: number }
export const NO_GEAR: Gear = { coil: 0, load: 0, hold: 0, plates: 0, again: 0, earth: 0, chain: 0 };
/** What changes the ground: belts and darkness of some yards, and all of them in the night shift. */
export interface Ground { belt: boolean; dark: boolean; bounce: boolean; rich: boolean; towers: boolean }

export interface Arrival { t: number; kind: Kind; side: Sign; x?: number }
export interface Yard {
  no: number; mode: 'yard' | 'night' | 'puzzle';
  t: number; seed: number; ids: number;
  things: Thing[]; coming: Arrival[]; total: number; dead: number;
  plates: number; platesMax: number; plateLost: number;
  sign: Sign; ready: number; shots: number; flips: number; flipBack: number; earthWait: number; limit: number;
  wave: number; waves: number[]; hardest: number; chain: number; bestChain: number; lastDead: number;
  /** Night shift: hardness saved up for the next machines, and how many have been sent. */
  budget: number; sent: number;
  gear: Gear; ground: Ground; beltWait: number; beltNo: number;
  /** The first yard holds the first car on its hook until something with the other sign is under it. */
  lesson: boolean; over: '' | 'won' | 'lost';
  events: Happening[];
}

export function random(y: Yard): number { y.seed = (Math.imul(y.seed, 1664525) + 1013904223) >>> 0; return (y.seed >>> 8) / 2 ** 24; }

export function put(y: Yard, kind: Kind, x: number, h = 0, hang = false): Thing {
  const t: Thing = { id: ++y.ids, kind, x, v: 0, h, vh: 0, hang, release: 0, hp: SPEC[kind].hp, mark: 0, left: 0, link: 0, dir: x > 0 ? -1 : 1, daze: 0, age: 0, hitAt: -9, hitBy: 0, clock: 0, load: kind === 'truck' ? 5 : 0, gone: false };
  y.things.push(t);
  return t;
}

const WAVE_START = [0, 25, 55, 85], WAVE_LONG = [25, 30, 30, 40], SHARE = [0.18, 0.2, 0.26, 0.36];

/** Spreads the machines of a plan over four waves; the new kind comes alone at the start of the second. */
export function arrivals(plan: YardPlan, y: Yard): Arrival[] {
  const out: Arrival[] = [], fresh = plan.fresh, count = { ...plan.machines };
  const alone = !!fresh && !isBoss(fresh) && !!count[fresh];
  if (alone && fresh) count[fresh]!--;
  // Kinds take turns, light before heavy, so that every wave is mixed and the heavy ones come late.
  const kinds = (Object.keys(count) as Kind[]).filter((k) => !isBoss(k));
  const line = kinds.flatMap((k) => Array.from({ length: count[k] ?? 0 }, (_, i) => ({ k, at: (i + 0.5) / count[k]! + (k === fresh ? 0.3 : 0) + SPEC[k].hp / 200 }))).sort((a, b) => a.at - b.at).map((a) => a.k);
  let n = 0;
  for (let w = 0; w < 4; w++) {
    const many = w === 3 ? line.length - n : Math.round(line.length * SHARE[w]), batch = line.slice(n, n + many), late = w === 1 && alone ? 7 : 0;
    n += many;
    if (late && fresh) out.push({ t: WAVE_START[1], kind: fresh, side: plan.side });
    batch.forEach((kind, i) => {
      const side: Sign = w === 0 ? plan.side : w === 1 ? (i % 3 === 2 ? plan.side : (-plan.side as Sign)) : i % 2 ? 1 : -1;
      out.push({ t: WAVE_START[w] + late + ((WAVE_LONG[w] - 5 - late) * i) / Math.max(1, many) + random(y) * 1.2, kind, side });
    });
  }
  for (const [x, t] of plan.towers ?? []) out.push({ t, kind: 'tower', side: x > 0 ? 1 : -1, x });
  for (const k of Object.keys(count) as Kind[]) if (isBoss(k)) out.push({ t: -LOOK, kind: k, side: 1 });
  return out.sort((a, b) => a.t - b.t);
}

const blank = (gear: Gear): Yard => ({
  no: 0, mode: 'yard', t: -LOOK, seed: 7, ids: 0, things: [], coming: [], total: 0, dead: 0,
  plates: 5 + gear.plates, platesMax: 5 + gear.plates, plateLost: 0, sign: 1, ready: 0, shots: 0, flips: FLIPS, flipBack: 6, earthWait: 0, limit: 0,
  wave: -1, waves: [], hardest: 0, chain: 0, bestChain: 0, lastDead: -9, budget: 6, sent: 0, gear,
  ground: { belt: false, dark: false, bounce: false, rich: false, towers: false }, beltWait: 1, beltNo: 0, lesson: false, over: '', events: [],
});
const lay = (y: Yard, scrap: [Kind, number, (0 | 1)?][]): void => { for (const [kind, x, up] of scrap) put(y, kind, x, up ? HANG : 0, !!up); };

/** Opens yard `no` (0 to 14). */
export function openYard(no: number, gear: Gear, lesson = false, seed = 0): Yard {
  const y = blank(gear), plan = YARDS[no];
  y.no = no; y.seed = 100 + no * 37 + seed; y.lesson = lesson; y.limit = plan.shots; y.waves = [...WAVE_START];
  y.ground.belt = !!plan.belt; y.ground.dark = !!plan.dark;
  lay(y, plan.scrap);
  y.coming = arrivals(plan, y);
  y.total = y.coming.length;
  return y;
}
export function openNight(gear: Gear, seed: number): Yard {
  const y = blank(gear);
  y.mode = 'night'; y.no = -1; y.seed = seed >>> 0;
  lay(y, [['engine', -420], ['engine', -250], ['pipe', -130], ['engine', 300], ['car', 460, 1], ['car', -330, 1], ['engine', 170], ['barrel', 380]]);
  return y;
}
export function openPuzzle(p: Puzzle): Yard {
  const y = blank(NO_GEAR);
  y.mode = 'puzzle'; y.no = -1; y.t = 0; y.flips = 0;
  lay(y, p.things);
  y.total = y.things.filter((t) => !isScrap(t.kind)).length;
  return y;
}

// ───────── The gun ─────────

export const reload = (g: Gear): number => 0.7 - 0.05 * g.load;
export const holdTime = (g: Gear): number => 6 + 2 * g.hold;
export const pull = (g: Gear): number => FORCE * (1 + 0.2 * g.coil);

/** Whether the gun can point at a thing. The furnace stands behind its doors until all three coils are gone. */
export const canAim = (y: Yard, t: Thing): boolean => !t.gone && Math.abs(t.x) < 640 && !(t.kind === 'furnace' && y.things.some((o) => o.kind === 'coil' && !o.gone));
const slippery = (k: Kind): boolean => k === 'rubber' || k === 'plusbot';

function stick(y: Yard, t: Thing, link: number): boolean {
  if (slippery(t.kind)) return false;
  if (!t.mark) { const on = y.things.filter((o) => o.mark && !o.gone).sort((a, b) => a.left - b.left); if (on.length >= MARKS) { on[0].mark = 0; on[0].left = 0; } }
  t.mark = y.sign; t.left = holdTime(y.gear); t.link = link;
  if (t.hang) t.release = y.lesson ? 99 : 1.5;
  return true;
}

/** Fires at a thing, or into the ground when `id` is 0. Returns false while the gun is loading. */
export function shoot(y: Yard, id: number): boolean {
  if (y.ready > 0 || y.over || (y.mode === 'puzzle' && y.shots >= 6)) return false;
  const t = y.things.find((o) => o.id === id);
  if (id && (!t || !canAim(y, t))) return false;
  y.ready = reload(y.gear);
  y.shots++;
  let ok = false;
  if (t) {
    ok = stick(y, t, 0);
    if (ok && y.gear.chain && !fixed(t.kind)) {
      const next = y.things.filter((o) => o !== t && !o.gone && !o.hang && !o.mark && !slippery(o.kind) && !fixed(o.kind) && isScrap(o.kind) === isScrap(t.kind) && Math.abs(o.x - t.x) < 130).sort((a, b) => Math.abs(a.x - t.x) - Math.abs(b.x - t.x))[0];
      if (next) { t.link = y.shots; stick(y, next, y.shots); y.events.push({ what: 'shot', x: next.x, h: next.h, sign: y.sign, on: next.id, ok: true }); }
    }
  }
  y.events.push({ what: 'shot', x: t ? t.x : 0, h: t ? t.h : 0, sign: y.sign, on: id, ok });
  y.sign = -y.sign as Sign;
  return true;
}

/** Turns the next sign round. Three times a wave; with the part "again" one comes back every six seconds. */
export function flip(y: Yard): boolean {
  if (y.flips <= 0 || y.over || y.mode === 'puzzle') return false;
  y.flips--; y.sign = -y.sign as Sign;
  return true;
}

/** The earth wire: lets all the force of a marked thing go at once. Plus throws everything round it away, minus sweeps it together. */
export function earth(y: Yard, id: number): boolean {
  const t = y.things.find((o) => o.id === id);
  if (!y.gear.earth || y.earthWait > 0 || !t || !t.mark || t.gone || t.hang || y.over) return false;
  const reach = y.gear.earth > 1 ? 280 : 200, sign = t.mark;
  for (const o of y.things) {
    const d = o.x - t.x, far = Math.abs(d);
    if (o === t || o.gone || o.hang || fixed(o.kind) || far > reach) continue;
    o.v += (sign * (d < 0 ? -1 : 1) * 620 * (1.25 - far / reach)) / Math.sqrt(SPEC[o.kind].mass);
    o.daze = 0.8;
  }
  t.mark = 0; t.left = 0; y.earthWait = 8;
  y.events.push({ what: 'ground', x: t.x, sign, reach });
  return true;
}

// ───────── Forces ─────────

export interface Charge { q: number; mine: boolean; weak: boolean }
const NONE: Charge = { q: 0, mine: false, weak: false };
const own = (q: number): Charge => ({ q, mine: false, weak: false });
/** The sign a thing carries now: the player's own, its nature, or the one a tower lends to scrap near it. */
export function charge(y: Yard, t: Thing): Charge {
  if (t.gone) return NONE;
  if (t.mark) return { q: t.mark, mine: true, weak: false };
  if (t.kind === 'plusbot') return own(1);
  if (t.kind === 'tower') return own(-1);
  if (t.kind === 'crane') return own(t.x < 0 ? 1 : -1);
  if (t.kind === 'coil' || t.kind === 'furnace') return own(t.load);
  if (isScrap(t.kind) && t.h < 40 && y.things.some((o) => o.kind === 'tower' && !o.gone && Math.abs(o.x - t.x) < TOWER_REACH)) return { q: -1, mine: false, weak: true };
  return NONE;
}
const DARE: Charge = own(1);
/** Force of b on a, along x. Signs nobody shot do not act on each other, except that a plus walker drags the scrap round a tower. */
function between(y: Yard, a: Thing, ca: Charge, b: Thing, cb: Charge): number {
  if (!ca.q || !cb.q) return 0;
  if (!ca.mine && !cb.mine && !((ca.weak && b.kind === 'plusbot') || (cb.weak && a.kind === 'plusbot'))) return 0;
  if ((ca.weak || cb.weak) && ca.q === cb.q) return 0;
  if (a.link && a.link === b.link && a.mark && b.mark) return 0;
  const d = b.x - a.x, far = Math.abs(d);
  if (far >= REACH || far < 1) return 0;
  return -ca.q * cb.q * (d < 0 ? -1 : 1) * pull(y.gear) * (1 - far / REACH) * (ca.weak || cb.weak ? 0.8 : 1);
}
/** What would draw the thing hardest if it got `sign` now: for the line shown before the shot. */
export function partner(y: Yard, t: Thing, sign: Sign): Thing | null {
  if (t.kind === 'rubber') return null;
  const mine: Charge = t.kind === 'plusbot' ? DARE : { q: sign, mine: true, weak: false };
  let best: Thing | null = null, most = 0;
  for (const o of y.things) {
    const c = o === t ? NONE : charge(y, o);
    if (!c.q || c.q === mine.q) continue;
    const f = Math.abs(between(y, t, mine, o, c));
    if (f > most) { most = f; best = o; }
  }
  return best;
}

// ───────── Crashes ─────────

/** What a crash is worth: joint weight times speed. */
export const worth = (a: number, b: number, speed: number): number => (((a * b) / (a + b)) * speed) / 100;
export const pressOpen = (t: Thing): boolean => t.clock > 4.5;

function wound(y: Yard, t: Thing, score: number, by: Thing): void {
  if (isScrap(t.kind) || t.gone) return;
  let s = score;
  if (t.kind === 'press' && pressOpen(t) && SPEC[by.kind].mass >= 3) s *= 3;
  // Scrap in front of the blade takes half of a blow from that side.
  if (t.kind === 'dozer' && (by.x - t.x) * t.dir > 0 && y.things.some((o) => o !== by && isScrap(o.kind) && !o.gone && !o.hang && (o.x - t.x) * t.dir > 0 && Math.abs(o.x - t.x) < 58 + SPEC[o.kind].r)) s *= 0.5;
  t.hp -= s; t.daze = Math.max(t.daze, 0.5);
  if (t.kind === 'crane') for (const o of y.things) if (o.kind === 'crane') o.hp = t.hp;
  if (t.kind === 'truck' && t.load) {
    t.load = 0;
    for (let i = 0; i < 5; i++) put(y, 'engine', t.x + (i - 2) * 34, 60 + i * 8).v = (i - 2) * 60;
    y.events.push({ what: 'spill', x: t.x });
  }
  if (t.hp <= 0.05) for (const o of t.kind === 'crane' ? y.things.filter((k) => k.kind === 'crane') : [t]) o.gone = true;
  if (!t.gone) return;
  if (t.kind !== 'coil') y.dead++;
  y.chain = y.t - y.lastDead < 1.3 ? y.chain + 1 : 1;
  y.lastDead = y.t; y.bestChain = Math.max(y.bestChain, y.chain);
  y.events.push({ what: 'dead', x: t.x, kind: t.kind, id: t.id, chain: y.chain });
}

function crash(y: Yard, a: Thing, b: Thing, speed: number): void {
  const ma = SPEC[a.kind].mass, mb = SPEC[b.kind].mass, s = worth(ma, mb, speed), va = a.v, vb = b.v;
  y.hardest = Math.max(y.hardest, s);
  wound(y, a, s, b); wound(y, b, s, a);
  y.events.push({ what: 'crash', x: (a.x * mb + b.x * ma) / (ma + mb), h: Math.max(a.h, b.h), score: s, a: a.id, b: b.id, big: s >= 10 });
  // A blow that breaks one side lets the other fly on; otherwise both nearly stop.
  const vm = (ma * va + mb * vb) / (ma + mb), side = a.x < b.x ? -1 : 1;
  if (a.gone !== b.gone) { const live = a.gone ? b : a; live.v = (live === a ? va : vb) * 0.25 + vm * 0.75; }
  else { a.v = vm + side * 40; b.v = vm - side * 40; }
  for (const t of [a, b]) {
    t.mark = 0; t.left = 0; t.hitAt = y.t;
    if (fixed(t.kind)) t.v = 0;
    if (t.kind === 'barrel') { t.gone = true; y.events.push({ what: 'crush', x: t.x, id: t.id }); }
  }
  a.hitBy = b.id; b.hitBy = a.id;
  const gap = SPEC[a.kind].r + SPEC[b.kind].r + 4, d = Math.abs(a.x - b.x);
  if (!a.gone && !b.gone && d < gap) { const wa = fixed(a.kind) ? 0 : fixed(b.kind) ? 1 : mb / (ma + mb); a.x += side * (gap - d) * wa; b.x -= side * (gap - d) * (1 - wa); }
  // The crane swings whatever reaches a hook across the yard, through its own friends.
  const hook = a.kind === 'crane' ? a : b.kind === 'crane' ? b : null, load = hook === a ? b : a;
  if (hook && !load.gone && !fixed(load.kind)) { const to = hook.x > 0 ? -1 : 1; load.v = (to * 1200) / Math.sqrt(SPEC[load.kind].mass); load.x = hook.x + to * gap; y.events.push({ what: 'throw', x: hook.x, id: load.id }); }
}

function crashes(y: Yard): void {
  const list = y.things;
  for (let i = 0; i < list.length; i++) {
    const a = list[i];
    for (let j = i + 1; j < list.length && !a.gone && !a.hang; j++) {
      const b = list[j];
      if (b.gone || b.hang) continue;
      const d = b.x - a.x, reach = SPEC[a.kind].r + SPEC[b.kind].r;
      if (Math.abs(d) > reach || Math.abs(a.h - b.h) > 60) continue;
      const ca = charge(y, a), cb = charge(y, b), drawn = ca.q * cb.q === -1 && (ca.mine || cb.mine || ca.weak || cb.weak);
      // Loose scrap lets everything pass; only a pair that pulls at each other, or a machine, is ever hit.
      if (isScrap(a.kind) && isScrap(b.kind) && !(drawn && ca.mine && cb.mine)) continue;
      if (a.hitBy === b.id && y.t - a.hitAt < 0.35) continue;
      const closing = (a.v - b.v) * (d < 0 ? -1 : 1);
      if (closing < FLYING) { if (drawn && Math.abs(d) < reach * 0.8) { a.mark = 0; b.mark = 0; } continue; }
      if ((a.kind === 'furnace' && !canAim(y, a)) || (b.kind === 'furnace' && !canAim(y, b))) continue;
      crash(y, a, b, closing);
    }
  }
}

// ───────── Machines ─────────

function finish(y: Yard, how: 'won' | 'lost'): void { if (!y.over) { y.over = how; y.events.push({ what: how }); } }
function plateOff(y: Yard, x: number): void { y.plates--; y.plateLost++; y.events.push({ what: 'gate', x, plates: y.plates }); if (y.plates <= 0) finish(y, 'lost'); }

function walk(y: Yard, t: Thing, dt: number, force: number): void {
  const s = SPEC[t.kind], home: Sign = t.x > 0 ? -1 : 1;
  if (y.mode === 'puzzle' || y.t < 0) return;
  t.dir = home;
  if (t.kind === 'rat') {
    // It wants a sign to wear: takes it off the nearest thing and runs home with it.
    if (t.mark) { t.dir = -home as Sign; if (Math.abs(t.x) > EDGE - 12) t.mark = 0; }
    else {
      let near: Thing | null = null;
      for (const o of y.things) if (o.mark && !o.gone && !o.hang && o.h < 30 && !fixed(o.kind) && (!near || Math.abs(o.x - t.x) < Math.abs(near.x - t.x))) near = o;
      if (near) {
        t.dir = near.x > t.x ? 1 : -1;
        if (Math.abs(near.x - t.x) < SPEC[near.kind].r + 20 && Math.abs(near.v) < 260) { t.mark = near.mark; t.left = Math.max(2.5, near.left); t.link = 0; near.mark = 0; near.left = 0; near.v *= 0.4; y.events.push({ what: 'steal', x: t.x, id: t.id }); }
      }
    }
  }
  if (t.daze > 0 || Math.abs(t.v) > 40 || Math.abs(force) / s.mass > 160) return;
  t.x += t.dir * s.speed * dt;
  if (t.kind === 'dozer') for (const o of y.things) if (isScrap(o.kind) && !o.gone && !o.hang && !o.mark && o.h < 5 && Math.abs(o.v) < 40 && SPEC[o.kind].mass < 20) { const front = t.x + t.dir * (s.r + SPEC[o.kind].r - 6); if ((o.x - t.x) * t.dir > 0 && (front - o.x) * t.dir > 0) o.x = front; }
  const door = GATE + s.r * 0.6;
  if (Math.abs(t.x) < door && !(t.kind === 'rat' && t.dir !== home)) {
    t.x = -home * door; t.v = -home * (s.mass >= 20 ? 120 : s.mass >= 8 ? 220 : 400); t.daze = 0.6;
    plateOff(y, t.x);
  }
}

/** The great machines and the tower. */
function habits(y: Yard, t: Thing, dt: number): void {
  if (t.kind === 'tower') { t.clock += dt; if (t.clock > 30 && y.mode !== 'puzzle') { t.gone = true; y.dead++; } return; }
  if (y.t < 0 || y.mode === 'puzzle') return;
  if (t.kind === 'press') {
    const was = t.clock; t.clock += dt; t.daze = 0;
    if (was <= 4.5 && pressOpen(t)) y.events.push({ what: 'open', x: t.x });
    if (t.clock > 7) t.clock = 0;
    if (Math.abs(t.x) > 250) t.x += t.dir * SPEC.press.speed * dt;
    else if (Math.floor(y.t / 14) !== Math.floor((y.t - dt) / 14)) plateOff(y, 60);
    if (!pressOpen(t) && !t.load) for (const o of y.things) if (isScrap(o.kind) && !o.gone && !o.hang && !o.mark && o.kind !== 'cube' && o.h < 5 && Math.abs(o.v) < 40 && Math.abs(o.x - t.x) < 130) { o.gone = true; t.load = 1; t.age = 0; y.events.push({ what: 'eat', x: o.x }); break; }
    if (t.load && t.age > 10) { t.load = 0; put(y, 'cube', t.x + t.dir * 130, 40).v = t.dir * 260; y.events.push({ what: 'spit', x: t.x + t.dir * 130 }); }
  } else if (t.kind === 'crane') {
    // Every ten seconds a hook picks scrap and, four seconds later, flings it at the gate. A sign on the scrap spoils it.
    t.clock += dt;
    const o = t.load ? y.things.find((k) => k.id === t.load && !k.gone && !k.mark) : undefined;
    if (o) { if (t.clock > 14) { t.load = 0; t.clock = 0; const s = t.x > 0 ? 1 : -1; o.x = s * 90; o.v = s * 160; y.events.push({ what: 'throw', x: t.x, id: o.id }); plateOff(y, o.x); } return; }
    if (t.load) { t.load = 0; t.clock = 0; }
    if (t.clock > 10) {
      const pick = y.things.filter((k) => isScrap(k.kind) && !k.gone && !k.hang && !k.mark && Math.abs(k.x - t.x) < 320 && SPEC[k.kind].mass < 20).sort((a, b) => Math.abs(a.x - t.x) - Math.abs(b.x - t.x))[0];
      if (pick) { t.load = pick.id; t.clock = 10; y.events.push({ what: 'open', x: t.x }); } else t.clock = 8;
    }
  }
}

const flipEvery = (y: Yard): number => 8 + 2 * y.things.filter((t) => t.kind === 'coil' && t.gone).length;
function plant(y: Yard, dt: number): void {
  const parts = y.things.filter((t) => t.kind === 'coil' || t.kind === 'furnace');
  if (!parts.length || y.t < 0) return;
  parts[0].clock += dt;
  if (parts[0].clock < flipEvery(y)) return;
  parts[0].clock = 0;
  const q = -parts[0].load as Sign;
  for (const p of parts) p.load = q;
  y.events.push({ what: 'flip', sign: q });
}
/** 0 to 1: how far the needle of the plant has gone, and the sign it has now. */
export function needle(y: Yard): { at: number; sign: Sign } | null {
  const lead = y.things.find((t) => t.kind === 'coil');
  return lead ? { at: Math.min(1, lead.clock / flipEvery(y)), sign: lead.load as Sign } : null;
}

const FALL: Kind[] = ['engine', 'barrel', 'engine', 'pipe'], BELT: Kind[] = ['barrel', 'engine', 'barrel', 'car'];
export const usable = (y: Yard): number => y.things.filter((t) => isScrap(t.kind) && !t.gone).length;
const letDown = (y: Yard, kind: Kind, x: number): void => { put(y, kind, x, HANG + 60); };
function refill(y: Yard, half: boolean): void {
  const before = y.ids;
  if (half) YARDS[y.no].scrap.forEach(([kind, x], i) => { if (i % 2 === 0) letDown(y, kind, x + (random(y) - 0.5) * 60); });
  for (let n = usable(y), i = 0; n < 4; n++, i++) letDown(y, FALL[(i + y.no + 4) % 4], (i % 2 ? 1 : -1) * (180 + random(y) * 260));
  if (y.ids > before) y.events.push({ what: 'refill' });
}

const NIGHT: { kind: Kind; from: number; cost: number }[] = [
  { kind: 'dog', from: 0, cost: 6 }, { kind: 'drum', from: 15, cost: 10 }, { kind: 'rubber', from: 60, cost: 11 }, { kind: 'plusbot', from: 90, cost: 13 },
  { kind: 'rat', from: 130, cost: 8 }, { kind: 'dozer', from: 110, cost: 30 }, { kind: 'truck', from: 240, cost: 60 }, { kind: 'tower', from: 200, cost: 30 },
];
/** The night shift: machines come for a sum of hardness that grows with the minutes. */
function night(y: Yard, dt: number): void {
  if (y.t < 0) return;
  const w = Math.floor(y.t / 30), alive = y.things.filter((t) => !isScrap(t.kind) && !t.gone);
  if (w !== y.wave) {
    y.wave = w; y.flips = FLIPS; refill(y, false);
    if (y.ground.rich) for (let i = 0; i < 3; i++) letDown(y, FALL[(i + w) % 4], (random(y) - 0.5) * 900);
    if (usable(y) < 12) letDown(y, w % 3 ? 'engine' : 'car', (random(y) - 0.5) * 900);
    if (y.ground.towers && w % 3 === 1) put(y, 'tower', (random(y) < 0.5 ? -1 : 1) * 320), y.total++;
    y.events.push({ what: 'wave', n: w });
  }
  y.budget += dt * (1.1 + y.t / 75 + Math.max(0, y.t - 300) / 60);
  const open = NIGHT.filter((k) => y.t >= k.from && !((k.kind === 'tower' || k.kind === 'truck') && alive.some((t) => t.kind === k.kind)));
  const next = open[(y.sent * 7 + Math.floor(y.sent / 3)) % open.length];
  if (y.budget >= next.cost && alive.length < 16) { y.budget -= next.cost; y.sent++; y.total++; arrive(y, { t: y.t, kind: next.kind, side: random(y) < 0.5 ? -1 : 1 }); }
}

function arrive(y: Yard, a: Arrival): void {
  if (a.kind === 'coil') { for (const x of [-500, 210, 500]) put(y, 'coil', x).load = 1; put(y, 'furnace', 355).load = 1; return; }
  if (a.kind === 'crane') { put(y, 'crane', -330).clock = 3; put(y, 'crane', 330).clock = 8; return; }
  const t = put(y, a.kind, a.x ?? (a.kind === 'tower' ? a.side * (250 + random(y) * 200) : a.kind === 'press' ? 420 : a.side * (EDGE + 60)));
  y.events.push({ what: 'arrive', id: t.id, kind: a.kind });
}

// ───────── One step ─────────

/** Moves the yard on by dt seconds. */
export function step(y: Yard, dt: number): void { for (let left = dt; left > 1e-6; left -= 1 / 120) one(y, Math.min(left, 1 / 120)); }

const foes = (y: Yard): boolean => y.things.some((t) => !isScrap(t.kind) && !t.gone);
function schedule(y: Yard, dt: number): void {
  while (y.coming.length && y.coming[0].t <= y.t) arrive(y, y.coming.shift()!);
  const wave = y.waves.filter((t) => t <= y.t).length - 1;
  if (wave > y.wave) { y.wave = wave; y.flips = FLIPS; if (!y.ground.belt) refill(y, wave === 2); y.events.push({ what: 'wave', n: wave }); }
  // Nobody waits in an empty yard: what is still to come comes at once.
  if (y.coming.length && y.t > 0 && !foes(y)) { const jump = y.coming[0].t - y.t - 1.2; if (jump > 0) { for (const a of y.coming) a.t -= jump; y.waves = y.waves.map((t) => (t > y.t ? Math.max(y.t + 0.01, t - jump) : t)); } }
  // The great ones keep calling small helpers, and the yard crane keeps the player in scrap.
  if (!y.coming.length && y.t > 0 && Math.floor(y.t / 9) !== Math.floor((y.t - dt) / 9) && y.things.some((t) => isBoss(t.kind) && !t.gone)) { put(y, 'dog', (random(y) < 0.5 ? -1 : 1) * (EDGE + 60)); y.total++; refill(y, false); }
}

function one(y: Yard, dt: number): void {
  if (y.over === 'lost') { for (const t of y.things) if (!t.gone && !isScrap(t.kind) && !fixed(t.kind) && Math.abs(t.x) > 12) t.x += t.dir * 90 * dt; return; }
  y.t += dt;
  y.ready = Math.max(0, y.ready - dt); y.earthWait = Math.max(0, y.earthWait - dt);
  if (y.gear.again && y.flips < FLIPS && (y.flipBack -= dt) <= 0) { y.flips++; y.flipBack = 6; }
  if (y.mode === 'yard') schedule(y, dt); else if (y.mode === 'night') night(y, dt);
  if (y.ground.belt && y.t > 0 && (y.beltWait -= dt) <= 0 && usable(y) < 16) { y.beltWait = 6; put(y, BELT[y.beltNo++ % 4], -EDGE - 30); }
  plant(y, dt);
  const list = y.things, n = list.length, charges = list.map((t) => charge(y, t));
  for (let i = 0; i < n && !y.over; i++) if (!list[i].gone) move(y, i, charges, dt);
  if (y.over) return;
  crashes(y);
  if (y.things.some((t) => t.gone)) y.things = y.things.filter((t) => !t.gone || t.kind === 'coil');
  if (y.mode === 'yard' && y.t > 0 && !y.coming.length && !foes(y)) finish(y, 'won');
  if (y.mode === 'puzzle') { if (!foes(y)) finish(y, 'won'); else if (y.shots >= 6 && settled(y)) finish(y, 'lost'); }
}

function move(y: Yard, i: number, charges: Charge[], dt: number): void {
  const list = y.things, t = list[i], s = SPEC[t.kind], scrap = isScrap(t.kind);
  t.age += dt; t.daze = Math.max(0, t.daze - dt);
  if (t.mark && (t.left -= dt) <= 0) t.mark = 0;
  let f = 0;
  if (charges[i].q) for (let j = 0; j < charges.length; j++) if (j !== i && !list[j].gone) f += between(y, t, charges[i], list[j], charges[j]);
  if (t.hang) {
    // Hung cars wait on the hook until something with the other sign is under them, or a moment and a half.
    if (t.mark) { t.release -= dt; if (t.release <= 0 || list.some((o) => !o.gone && !o.hang && !isScrap(o.kind) && Math.abs(o.x - t.x) < 26 && charge(y, o).q === -t.mark)) { t.hang = false; t.vh = 0; } }
    return;
  }
  if (t.h > 0) { t.vh -= GRAVITY * dt; t.h += t.vh * dt; if (t.h <= 0) land(y, t); }
  if (!fixed(t.kind)) {
    const down = t.h <= 0, held = Math.abs(f) > 1;
    if (down && f) t.v = Math.max(-1500, Math.min(1500, t.v + (f / s.mass) * dt));
    t.x += t.v * dt;
    if (!held) { const slow = (t.kind === 'pipe' ? 130 : scrap ? 620 : 520) * dt; t.v = Math.abs(t.v) <= slow ? 0 : t.v - Math.sign(t.v) * slow; }
    const belt = y.ground.belt && scrap;
    if (belt && down && !t.mark && y.t > 0) { t.x += 40 * dt; if (t.x > EDGE + 40) t.gone = true; }
    if (!scrap) walk(y, t, dt, f);
    const edge = scrap ? EDGE - 10 : EDGE;
    if (Math.abs(t.x) > edge && Math.sign(t.v) === Math.sign(t.x) && !belt) {
      const v = Math.abs(t.v); t.x = Math.sign(t.x) * edge; t.v = 0;
      if (y.ground.bounce && v > 200) { t.v = -Math.sign(t.x) * v * 0.8; if (!scrap) { const score = worth(s.mass, 40, v) * 0.6; wound(y, t, score, t); y.events.push({ what: 'crash', x: t.x, h: 0, score, a: t.id, b: t.id, big: false }); } }
    }
  }
  habits(y, t, dt);
}
/** Nothing moves and no sign is left. */
export const settled = (y: Yard): boolean => y.ready <= 0 && !y.things.some((t) => !t.gone && (Math.abs(t.v) > 8 || t.mark || (!t.hang && t.h > 0)));

function land(y: Yard, t: Thing): void {
  t.h = 0; t.vh = 0;
  y.events.push({ what: 'land', x: t.x, id: t.id });
  if (SPEC[t.kind].mass < 8) return;
  let hit = false;
  for (const o of y.things) {
    if (o === t || o.gone || o.hang || isScrap(o.kind) || !canAim(y, o) || Math.abs(o.x - t.x) > SPEC[t.kind].r + SPEC[o.kind].r * 0.6) continue;
    hit = true; o.mark = 0; o.v = 0;
    wound(y, o, DROP, t); y.events.push({ what: 'crash', x: o.x, h: 20, score: DROP, a: t.id, b: o.id, big: true });
  }
  if (hit) { y.hardest = Math.max(y.hardest, DROP); t.mark = 0; t.left = 0; }
}

// ───────── Money and stars ─────────

export const prize = (no: number): number => 60 + 14 * no + ([4, 9, 14].includes(no) ? 80 : 0);
export const progress = (y: Yard): number => Math.min(1, y.dead / Math.max(1, y.total));
export const starsNeed = (no: number): { hardest: number; shots: number } => YARDS[no];
export const starsOf = (y: Yard): [boolean, boolean, boolean] => (y.over === 'won' ? [y.plateLost === 0, y.hardest + 0.05 >= YARDS[y.no].hardest, y.shots <= y.limit] : [false, false, false]);
export interface Part { id: keyof Gear; prices: number[]; from: number }
export const PARTS: Part[] = [
  { id: 'coil', prices: [70, 150, 280], from: 0 }, { id: 'load', prices: [60, 140, 250], from: 0 }, { id: 'hold', prices: [90, 180], from: 1 },
  { id: 'plates', prices: [80, 160, 260], from: 2 }, { id: 'again', prices: [200], from: 4 }, { id: 'earth', prices: [260, 380], from: 5 }, { id: 'chain', prices: [420], from: 8 },
];
