// The numbers of the mine: twelve ways down, fourteen rooms, who pulls the rope and how, what the oil is worth. Nothing here draws or plays a sound.

export type RoomId = 'hall' | 'gap' | 'slope' | 'canteen' | 'pillars' | 'bridge' | 'rails' | 'carts' | 'gate' | 'pool' | 'shaft' | 'fallen' | 'chapel' | 'empty';
export type KeeperId = 'he' | 'qing' | 'sao';
export type Tool = 'oil' | 'rope' | 'nail' | 'boots' | 'sack' | 'bell';
export type Kit = Record<Tool, number>;
export type What = 'come' | 'wait' | 'give' | 'grab' | 'mute';
export type Boon = 'wick' | 'sole' | 'knot' | 'mutecord' | 'ear' | 'light' | 'double' | 'chalk' | 'mate' | 'quick' | 'wayback' | 'dare';

export const rng = (seed: number): (() => number) => { let a = Math.floor(seed * 7919 + 13) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const mix = <T>(list: T[], r: () => number): T[] => { const a = list.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ───────── The twelve dives ─────────

/** goal: metres of rope at the last room. fake: false signals for each room. dead: share of doors that have fallen in. */
export interface Dive { layer: number; goal: number; rooms: number; fake: number; dead: number }
export const DIVES: Dive[] = [
  { layer: 1, goal: 35, rooms: 7, fake: 0, dead: 0.02 }, { layer: 1, goal: 45, rooms: 8, fake: 0.13, dead: 0.03 }, { layer: 2, goal: 55, rooms: 9, fake: 0.18, dead: 0.04 }, { layer: 2, goal: 65, rooms: 10, fake: 0.23, dead: 0.05 },
  { layer: 3, goal: 75, rooms: 11, fake: 0.26, dead: 0.06 }, { layer: 3, goal: 85, rooms: 12, fake: 0.26, dead: 0.06 }, { layer: 4, goal: 95, rooms: 13, fake: 0.31, dead: 0.07 }, { layer: 4, goal: 105, rooms: 14, fake: 0.34, dead: 0.08 },
  { layer: 5, goal: 115, rooms: 15, fake: 0.36, dead: 0.09 }, { layer: 5, goal: 130, rooms: 17, fake: 0.39, dead: 0.09 }, { layer: 6, goal: 145, rooms: 19, fake: 0.42, dead: 0.1 }, { layer: 6, goal: 160, rooms: 21, fake: 0.44, dead: 0.11 }];
/** Number of the well without a bottom. */
export const DEEP = 12;
/** The last three rooms of dives 11 and 12: the rope is too short. */
export const LOOSE = 3;
export const loose = (n: number, i: number): boolean => (n === 10 || n === 11) && i >= DIVES[n].rooms - LOOSE;
export const rooms = (n: number): number => (n < 12 ? DIVES[n].rooms : 999);
export const layerOf = (n: number, i: number): number => (n < 12 ? DIVES[n].layer : Math.min(6, 1 + Math.floor(i / 5)));
/** Metres of rope between the well and somebody in room i. */
export function metres(n: number, i: number): number { if (n >= 12) return Math.min(170, 12 + i * 6.5); const d = DIVES[n], last = d.rooms - 1 - (n >= 10 ? LOOSE : 0); return Math.round(8 + ((d.goal - 8) * Math.min(i, last)) / last); }

// ───────── Rooms ─────────

export interface Kind { exits: [number, number]; salt: number; layer: number; tight?: boolean }
export const KINDS: Record<RoomId, Kind> = {
  hall: { exits: [2, 3], salt: 2, layer: 1 }, gap: { exits: [1, 1], salt: 0, layer: 1, tight: true }, slope: { exits: [2, 2], salt: 1, layer: 1 }, canteen: { exits: [2, 2], salt: 2, layer: 1 },
  pillars: { exits: [2, 3], salt: 2, layer: 2 }, bridge: { exits: [1, 1], salt: 1, layer: 2, tight: true }, rails: { exits: [2, 2], salt: 1, layer: 3 }, carts: { exits: [2, 2], salt: 3, layer: 3 }, gate: { exits: [1, 1], salt: 0, layer: 3, tight: true },
  pool: { exits: [2, 2], salt: 2, layer: 4 }, shaft: { exits: [2, 2], salt: 1, layer: 4 }, fallen: { exits: [2, 2], salt: 1, layer: 5 }, chapel: { exits: [1, 1], salt: 0, layer: 5 }, empty: { exits: [1, 3], salt: 0, layer: 6 } };
export const ROOM_IDS = Object.keys(KINDS) as RoomId[];
export interface Door { side: 0 | 1 | 2; to: RoomId; dead: boolean }
/** x to the right, y to the back. Floor: x -560 to 560, y -235 to 110. r is the reach of its foot. */
export interface Post { x: number; y: number; r: number; pic: string }
export interface Spot { x: number; y: number }
export const FLOOR = { left: -575, right: 575, front: -232, back: 112 };
/** Where the three doors are: right, at the back, in front. */
export const DOORS: Spot[] = [{ x: 575, y: -60 }, { x: 330, y: 112 }, { x: 290, y: -232 }];

/** The doors of room i. Every door says which room lies behind it. The last room has none. */
export function doors(n: number, seed: number, i: number, kind: RoomId, before: RoomId | null): Door[] {
  const total = rooms(n); if (i >= total - 1) return []; const r = rng(seed * 31 + i * 101 + 7), lay = layerOf(n, i + 1), want = KINDS[kind], tight = !!want.tight && !!before && !!KINDS[before].tight, one = i === total - 2 || (n < 12 && i === total - 3);
  let list = mix(ROOM_IDS.filter((k) => KINDS[k].layer <= lay && k !== kind && (!tight || !KINDS[k].tight) && k !== 'chapel' && (k !== 'empty' || lay === 6)), r); const fresh = list.filter((k) => KINDS[k].layer === lay); if (fresh.length && r() < 0.55) list = [fresh[0], ...list.filter((k) => k !== fresh[0])];
  if (lay >= 5 && i + 1 === Math.floor(total / 2) && n < 12) list = ['chapel']; else if (n >= 12 && i % 9 === 7 && lay >= 4) list = ['chapel']; if (i === total - 3) list = list.filter((k) => k !== 'hall'); if (i === total - 2) list = ['hall']; if (loose(n, i)) list = i === total - 2 ? ['hall'] : mix(['empty', 'pool', 'pillars'] as RoomId[], r).filter((k) => k !== kind).concat('fallen');
  const count = loose(n, i) ? 3 : one || list.length === 1 ? 1 : want.exits[0] + Math.floor(r() * (want.exits[1] - want.exits[0] + 1)), sides = count === 1 ? [0] : count === 2 ? [0, 1 + Math.floor(r() * 2)] : [0, 1, 2], dead = n < 12 ? DIVES[n].dead : 0.08;
  const out = sides.map((side, k): Door => ({ side: side as 0 | 1 | 2, to: list[k % list.length], dead: false })); if (count > 1) { if (loose(n, i)) { const good = Math.floor(r() * 3); out.forEach((d, k) => { d.dead = k !== good; }); } else if (r() < dead * count * 1.6) out[Math.floor(r() * count)].dead = true; } return out;
}
/** Things that stand in the way; the rope lays itself around them. */
export function posts(seed: number, i: number, kind: RoomId): Post[] {
  const r = rng(seed * 17 + i * 53 + 3), j = (k: number): number => (r() - 0.5) * k, p = (x: number, y: number, rad: number, pic: string): Post => ({ x: x + j(36), y: y + j(26), r: rad, pic }), col = (): string => 'col' + Math.floor(r() * 3);
  switch (kind) {
    case 'pillars': return [[-300, 60], [-310, -150], [-150, -50], [0, 70], [10, -160], [150, -45], [300, 40], [270, -165], [430, -140]].map(([x, y]) => p(x, y, 34, col()));
    case 'canteen': return [p(-190, 10, 60, 'table'), p(120, -110, 60, 'table')];
    case 'carts': return [p(-290, 40, 44, 'cart1'), p(-170, -140, 44, 'cart0'), p(20, 20, 44, 'cart1'), p(130, -170, 44, 'cart0'), p(250, 0, 44, 'cart1')];
    case 'fallen': return [p(-240, -20, 52, 'heap0'), p(-40, 70, 52, 'heap1'), p(20, -150, 52, 'heap0'), p(210, -40, 52, 'heap1')];
    case 'rails': return [p(-60, 90, 30, 'beam0'), p(240, 88, 30, 'beam0')]; case 'gap': return [p(20, -60, 26, 'col1')]; case 'shaft': return [p(-20, -60, 74, 'hole')]; case 'slope': return [p(0, 86, 30, col())]; case 'hall': return r() < 0.5 ? [] : [p(0, -40, 34, col())];
    default: return [];
  }
}
/** Where bags of salt lie. */
export function salts(seed: number, i: number, kind: RoomId, block: Post[]): Spot[] { const r = rng(seed * 23 + i * 67 + 5), out: Spot[] = [], most = KINDS[kind].salt; for (let k = 0; k < 60 && out.length < most; k++) { const s = { x: -360 + r() * 760, y: kind === 'bridge' ? -60 : -200 + r() * 280 }; if (block.every((b) => Math.hypot(b.x - s.x, b.y - s.y) > b.r + 56) && out.every((o) => Math.hypot(o.x - s.x, o.y - s.y) > 170)) out.push(s); } return out; }

// ───────── The people at the well ─────────

/** len: seconds of one pull. gap: seconds between two. hard: how strong. rest: longer wait after the first pull. */
export interface Hand { len: number; gap: number; hard: number; rest?: number }
export const KEEPERS: Record<KeeperId, Hand> = { he: { len: 0.8, gap: 0.6, hard: 1 }, qing: { len: 0.3, gap: 0.3, hard: 0.5 }, sao: { len: 0.5, gap: 0.45, hard: 0.72, rest: 1.2 } };
export const LONG = 1.7;
/** One pull on the rope: when it starts, how long, how hard. */
export interface Pull { at: number; len: number; hard: number }
export function pulls(who: Hand, count: number | 'long'): Pull[] { if (count === 'long') return [{ at: 0, len: LONG, hard: who.hard }]; const out: Pull[] = []; let t = 0; for (let k = 0; k < count; k++) { out.push({ at: t, len: who.len, hard: who.hard }); t += who.len + (k === 0 && who.rest ? who.rest : who.gap); } return out; }
export const lasts = (p: Pull[]): number => (p.length ? p[p.length - 1].at + p[p.length - 1].len : 0);
/** Who stands at the well in room i. From the fifth dive on they change over half way. */
const DUTY: KeeperId[] = ['sao', 'he', 'qing', 'sao', 'he', 'qing', 'sao', 'he', 'qing', 'sao', 'he', 'he'];
export function keeperAt(n: number, i: number): KeeperId { const a = DUTY[n % 12]; if (n < 4 || i < Math.ceil(rooms(n) / 2)) return a; const ids: KeeperId[] = ['he', 'qing', 'sao']; return n === 11 ? 'he' : ids[(ids.indexOf(a) + 1) % 3]; }

/** Metres a pull runs along the rope in one second. */
export const SPEED = 30;
/** Seconds until the well answers. Nobody up there is faster. */
export const answerTime = (m: number, speed = SPEED): number => (2 * m) / speed + 1;
export const falseTime = (d: number, speed = SPEED): number => (2 * d) / speed;
/** One red knot every ten metres. A mark on the watch is the time a pull needs for one knot, there and back. */
export const KNOT = 10, MARK = (2 * KNOT) / SPEED, TURN = 12.6;

// ───────── What happens on the rope ─────────

/** real: from the well. sly: it waits as long as the well would, but its hand is wrong. d: metres to the one who holds the rope. */
export interface Call { what: What; real: boolean; sly: boolean; d: number; hand: Hand }
export function calls(n: number, seed: number): (Call | null)[] {
  const total = n < 12 ? rooms(n) - (n >= 10 ? LOOSE : 0) : 60, out: (Call | null)[] = Array.from({ length: total }, () => null); if (n === 0) return out;
  const r = rng(seed * 41 + n * 11 + 1), rate = n < 12 ? DIVES[n].fake : 0.32, fake = Math.max(1, Math.round((n < 12 ? DIVES[n].rooms : 60) * rate)), real = Math.max(1, Math.round(fake * 0.7)), free = mix(Array.from({ length: total - 2 }, (_v, i) => i + 1), r), late = free.slice().sort((a, b) => b - a);
  const pool: What[] = n < 2 ? ['grab'] : n < 4 ? ['grab', 'come'] : n < 10 ? ['grab', 'come', 'give', 'wait'] : ['grab', 'come', 'give', 'wait', 'mute'], good: What[] = n < 3 ? ['come'] : n < 4 ? ['come', 'wait'] : ['come', 'wait', 'give']; let turn = Math.floor(r() * 9);
  for (let k = 0; k < fake && free.length; k++) { const i = k === 0 && n > 1 ? late.find((x) => free.includes(x))! : free[0]; free.splice(free.indexOf(i), 1); out[i] = trick(n, i, pool[turn++ % pool.length], r); }
  for (let k = 0; k < real && free.length; k++) { const i = free.shift()!; out[i] = { what: good[turn++ % good.length], real: true, sly: false, d: metres(n, i), hand: KEEPERS[keeperAt(n, i)] }; } return out;
}
function trick(n: number, i: number, what: What, r: () => number): Call {
  const m = metres(n, i), sly = n >= 8 && r() < (n >= 10 ? 0.7 : 0.55), room = m - 7.5 - (n < 3 ? 6 : 0), d = Math.max(3, Math.min(room, m * (0.2 + r() * 0.42))), own = KEEPERS[keeperAt(n, i)], other = (['he', 'qing', 'sao'] as KeeperId[]).map((k) => KEEPERS[k]).filter((h) => Math.abs(h.len - own.len) > 0.25);
  // It pulls evenly. When it has learned to wait, it still pulls with the wrong hand.
  const h = sly ? other[Math.floor(r() * other.length)] : r() < 0.6 ? own : { len: 0.45, gap: 0.42, hard: 0.6 }; return { what, real: false, sly, d: Math.round(d), hand: { len: h.len, gap: 0.42, hard: h.hard } };
}
/** On the way back somebody holds the rope once (from the ninth dive on twice). */
export function backCalls(n: number, seed: number): Map<number, Call> { const m = new Map<number, Call>(); if (!n || n >= 12) return m; const r = rng(seed * 47 + n), total = rooms(n) - (n >= 10 ? LOOSE : 0); for (let k = 0; k < (n >= 8 ? 2 : 1); k++) { const i = 1 + Math.floor(r() * (total - 3)); m.set(i, r() < 0.4 ? { what: 'wait', real: true, sly: false, d: metres(n, i), hand: KEEPERS[keeperAt(n, i)] } : trick(n, i, 'wait', r)); } return m; }

// ───────── What it costs ─────────

/** Seconds of oil. gust: the well said come back and you did not. astray: you went back for nobody. stone: told to wait and went on. drag: left the room while it held the rope. idle: waited for nobody. rude: a long pull at the one who holds you. */
export const COST = { gust: 20, astray: 24, stone: 15, drag: 9, idle: 6, rude: 5, dead: 7 };
/** How long after "come back" the wind arrives; how long "wait" lasts; how long one must stand at the entrance to be led astray. */
export const WARN = 15, HOLD = 6, LED = 2.6;
/** tries: how often this dive went dark before. The well fills in a little more each time. */
export const oilMax = (kit: Kit, b: Boon[], tries = 0): number => Math.round((185 * (1 + 0.2 * kit.oil) + Math.min(80, 16 * tries)) * (b.includes('wick') ? 1.15 : 1) * (b.includes('double') ? 0.9 : 1));
export const nails = (kit: Kit): number => [0, 2, 4, 6][kit.nail], bells = (kit: Kit): number => [0, 2, 4][kit.bell];
export const WALK = 178;
/** Steps in a second. turns: corners of the rope in this and the last room. */
export function pace(n: number, kit: Kit, b: Boon[], bags: number, turns: number): number { return WALK * (1 + 0.07 * kit.boots) * (b.includes('sole') ? 1.1 : 1) * (n >= 5 && !b.includes('light') ? Math.max(0.5, 1 - 0.04 * bags) : 1) * Math.max(0.58, 1 - (0.09 - 0.014 * kit.rope) * turns); }
/** The way back is quick: the rope is wound in. */
export const winding = (kit: Kit, b: Boon[]): number => WALK * 2.5 * (1 + 0.055 * kit.rope) * (1 + 0.03 * kit.boots) * (b.includes('wayback') ? 1.25 : 1);
export const TOOLS: Record<Tool, { cost: number[]; from: number }> = { oil: { cost: [40, 90, 170, 280, 420], from: 1 }, rope: { cost: [50, 110, 200, 320], from: 1 }, nail: { cost: [60, 140, 260], from: 2 }, boots: { cost: [80, 180, 320], from: 3 }, sack: { cost: [90, 210], from: 4 }, bell: { cost: [120, 260], from: 5 } };
export const bare = (): Kit => ({ oil: 0, rope: 0, nail: 0, boots: 0, sack: 0, bell: 0 });
/** part: how far down, 0 to 1. full: bags carried against the bags a usual walk finds. */
export function pay(n: number, part: number, full: number, kit: Kit, won: boolean, b: Boon[]): number { const base = n < 12 ? 30 + 16 * n : 60 + 380 * part, bag = Math.min(1.35, 0.5 + 0.5 * full) * (b.includes('double') ? 1.3 : 1); return Math.round(won ? base * bag + 30 + 8 * n : base * Math.min(1, part) * bag * (n < 12 ? 0.55 + 0.12 * kit.sack : 0.8 + 0.05 * kit.sack)); }
export const USUAL = 0.8;
export const BOONS: Boon[] = ['wick', 'sole', 'knot', 'mutecord', 'ear', 'light', 'double', 'chalk', 'mate', 'quick', 'wayback', 'dare'];
/** A shelf with three figures of salt stands in every third room. */
export const shelf = (n: number, i: number): boolean => i > 0 && i % 3 === 2 && i < rooms(n) - 2 && !loose(n, i);
export function offer(seed: number, i: number, have: Boon[]): Boon[] { return mix(BOONS.filter((b) => !have.includes(b)), rng(seed * 59 + i * 13)).slice(0, 3); }

// ───────── The well without a bottom: a landing every five rooms, with a keeper who has a rule ─────────

export type Odd = 'knock' | 'twins' | 'left' | 'new' | 'sleepy' | 'counter' | 'singer' | 'you';
export const ODDS: Odd[] = ['knock', 'twins', 'left', 'new', 'sleepy', 'counter', 'singer', 'you'];
export function oddAt(seed: number, i: number): Odd | null { if (i < 5) return null; const lap = Math.floor(i / 5) - 1; return mix(ODDS, rng(seed * 71 + Math.floor(lap / 8) * 5))[lap % 8]; }
const SONG = [0.7, 0.25, 0.25, 0.7];
/** How the odd keeper answers `mine` pulls. nth: how many times you have asked it. null: no answer at all. */
export function oddAnswer(who: Odd, mine: Pull[], nth: number, m: number): { wait: number; pulls: Pull[] } | null {
  const n = mine.length, even = (k: number, len = 0.5, gap = 0.45): Pull[] => Array.from({ length: Math.max(0, k) }, (_v, i) => ({ at: i * (len + gap), len, hard: 0.75 })), t = answerTime(m);
  switch (who) { case 'knock': return { wait: t, pulls: even(n, 0.12, 0.5) }; case 'twins': return { wait: nth % 2 ? t * 1.35 : 1 + (t - 1) * 0.62, pulls: even(n) }; case 'left': return { wait: t, pulls: even(n === 2 ? 3 : n === 3 ? 2 : n) }; case 'new': return { wait: t, pulls: even(n + 1, 0.4) }; case 'sleepy': return nth % 2 ? { wait: t, pulls: even(n, 0.75) } : null; case 'counter': return { wait: t, pulls: even(n * 2, 0.4) }; case 'singer': { let at = 0; return { wait: t, pulls: SONG.map((len) => { const p = { at, len, hard: 0.7 }; at += len + 0.3; return p; }) }; } case 'you': return { wait: t, pulls: mine.map((p) => ({ ...p })) }; }
}
/** How the false one answers in the place of that keeper: always a little wrong. */
export function oddFalse(who: Odd, mine: Pull[], nth: number, m: number, d: number): { wait: number; pulls: Pull[] } { const even = (k: number, len = 0.5): Pull[] => Array.from({ length: k }, (_v, i) => ({ at: i * (len + 0.45), len, hard: 0.75 })), n = mine.length, t = answerTime(m); switch (who) { case 'knock': return { wait: t, pulls: even(n, 0.6) }; case 'twins': return { wait: falseTime(d), pulls: even(n) }; case 'left': return { wait: t, pulls: even(n === 1 ? 2 : n) }; case 'new': return { wait: t, pulls: even(n, 0.4) }; case 'sleepy': return { wait: nth % 2 ? falseTime(d) : t, pulls: even(n, 0.75) }; case 'counter': return { wait: t, pulls: even(n * 2 + 1, 0.4) }; case 'singer': return { wait: t, pulls: even(4, 0.4) }; case 'you': return { wait: t, pulls: even(n) }; } }
/** Oil at a landing. */
export const landing = (i: number): number => Math.max(14, 66 - Math.floor(i / 5) * 5);
