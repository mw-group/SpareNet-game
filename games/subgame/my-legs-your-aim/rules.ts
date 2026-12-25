// The rules of the house: two people, two pairs of legs, two guns wired the wrong way round. No drawing here; the same
// steps run in the game, in the computer's partner and in check.mjs. What a player does in one step is a small piece of data.
import type { Line } from './words';

export const ROOM_W = 14, ROOM_H = 9, STEP = 1 / 60, RANGE = 8, CORK = 14, WIND = 1.2, TOGETHER = 0.6, SAFE = 1.4, HELP = 3, NEAR = 1.2, REST = 6;
/** People and guests are taller than wide: they keep this far from the wall at the top of the picture. */
const HEAD = 1.05;
export type Kind = 'w' | 'f' | 's' | 'p' | 'v' | 'k';
/** Slipper, marble, lid, sock (always two), vase, wardrobe. */
export const KINDS: Record<Kind, { hp: number; speed: number; size: number }> = { w: { hp: 2, speed: 1.2, size: 0.45 }, f: { hp: 1, speed: 2.2, size: 0.36 }, s: { hp: 3, speed: 1, size: 0.52 }, p: { hp: 2, speed: 0.9, size: 0.46 }, v: { hp: 3, speed: 0.8, size: 0.46 }, k: { hp: 30, speed: 0.7, size: 1 } };
const WEIGHT: Record<Kind, number> = { w: 1, f: 1, s: 3, p: 3, v: 2.5, k: 20 };
export interface Room { name: Line; waves: [Kind, number][][]; gap: [number, number]; gain: number }
const waves = (t: string): [Kind, number][][] => t.split('/').map((w) => w.trim().split(' ').map((v) => [v[0] as Kind, +v.slice(1)]));
const room = (en: string, ja: string, zh: string, t: string, slow: number, quick: number, gain: number): Room => ({ name: [en, ja, zh], waves: waves(t), gap: [slow, quick], gain: gain });
export const ROOMS: Room[] = [
  room('Foot of the stairs', '階段の下', '楼梯口', 'w9 / w12 / w14', 1.49, 0.89, 4), room('The corridor', 'ろうか', '走廊', 'w6 f5 / w9 f7 / w11 f9', 1.49, 0.89, 4), room('Drying room', '干し場', '晾衣房', 'w9 f6 / w12 f9 / w14 f11', 1.49, 0.89, 4), room('Hall of lids', 'ふたの間', '锅盖厅', 's5 w9 / s7 w12 / s9 w15', 1.17, 0.7, 5), room('Kitchen', '台所', '厨房', 's6 f9 / s8 f12 / s10 f15', 1.26, 0.76, 5),
  room('Sock room', 'くつ下の部屋', '袜子间', 'p2 w3 s1 / p3 w4 s2 / p4 w5 s2', 2.24, 1.34, 5), room('A corner of the roof', '屋上のすみ', '天台一角', 'p3 s3 / p4 s3 / p6 s4', 2.11, 1.26, 6), room('Storeroom', '物置', '储藏室', 'v4 p3 s2 / v5 p4 s2 / v6 p5 s3', 1.91, 1.14, 6), room('Boiler room', 'ボイラー室', '锅炉房', 'v5 s7 / v7 s9 / v8 s11', 1.2, 0.72, 6), room('The big wardrobe', '大きな洋服だんす', '大衣柜', 'w12 s5 / w15 s7 / k1 w17 s8', 1.12, 0.67, 7),
  room('The long table', '長いテーブル', '长桌', 'f25 s5 / f34 s7 / f42 s9', 1.15, 0.69, 7), room('In the clock tower', '時計塔のなか', '钟楼里', 'p4 v1 s1 / p6 v2 s2 / p7 v3 s3', 2.24, 1.34, 7), room('Under the awning', '雨よけの下', '雨棚底下', 's8 f11 / s10 f14 / s13 f18', 1.15, 0.69, 8), room('The theatre', '劇場', '剧场', 'v4 p4 s3 / v5 p5 s4 / v6 p6 s5', 1.91, 1.14, 8), room('Glass room', 'ガラスの部屋', '玻璃房', 's3 p3 w4 / s4 p4 w6 / s6 p5 w8', 2.24, 1.34, 8),
  room('Cellar', '地下室', '地窖', 'f12 p3 s3 / f16 p4 s4 / f20 p5 s5', 1.91, 1.14, 9), room('Warehouse', '倉庫', '仓库', 's9 v6 w9 / s12 v8 w12 / s14 v10 w14', 1.29, 0.77, 9), room('Winding stairs', 'らせん階段', '旋转楼梯', 'p4 s3 f5 / p5 s4 f6 / p6 s6 f8', 2.39, 1.43, 9), room('Top floor', '最上階', '顶楼', 'v3 s3 p3 / v4 s5 p4 / v6 s6 p5', 2.24, 1.34, 10), room('Two big wardrobes', '洋服だんす、ふたつ', '两个大衣柜', 's4 p3 v2 / s6 p4 v3 / k2 s5 p4 w6', 1.91, 1.14, 10),
];
export const weight = (n: number): number => ROOMS[n].waves[2].reduce((t, [k, c]) => t + WEIGHT[k] * c, 0);

export type Mend = 'nails' | 'spring' | 'thick' | 'cork';
export const MENDS: { id: Mend; after: number; cost: number }[] = [{ id: 'nails', after: 3, cost: 12 }, { id: 'spring', after: 6, cost: 14 }, { id: 'thick', after: 9, cost: 18 }, { id: 'cork', after: 15, cost: 28 }];
/** After room 12 the hatter gives the big spring box for nothing. */
export const BIG_BOX = 12, HATS: { id: string; cost: number }[] = [{ id: 'top', cost: 8 }, { id: 'steam', cost: 9 }, { id: 'nest', cost: 11 }, { id: 'lamp', cost: 12 }, { id: 'wool', cost: 14 }], HATS_AFTER = 11;
export interface Kit { speed: number; every: number; hearts: number; power: number; store: number }
export const kitOf = (have: readonly string[], won: number, more = 0): Kit => ({ speed: have.includes('nails') ? 3.9 : 3.4, every: have.includes('spring') ? 0.46 : 0.55, hearts: (have.includes('thick') ? 5 : 4) + more, power: have.includes('cork') ? 1.5 : 1, store: won >= BIG_BOX ? 7 : 4 });
/** From the third go on: more hearts, fewer guests. */
export const helpFor = (goes: number): { hearts: number; fewer: number } => goes < 3 ? { hearts: 0, fewer: 1 } : goes === 3 ? { hearts: 1, fewer: 0.85 } : goes === 4 ? { hearts: 2, fewer: 0.72 } : { hearts: 3, fewer: 0.6 };

// ───────── one wave ─────────

/** What a player does in a step: where the legs go, where the OTHER one's gun points (or how it turns), whether it shoots. */
export interface Act { x: number; y: number; aim: number | null; turn: number; fire: boolean }
export const STILL: Act = { x: 0, y: 0, aim: null, turn: 0, fire: false };
export interface Body { x: number; y: number; vx: number; vy: number; gun: number; load: number; way: number; hearts: number; safe: number; wait: number; down: boolean; up: number; walked: number }
export interface Guest { id: number; kind: Kind; x: number; y: number; vx: number; vy: number; hp: number; max: number; stun: number; face: number; who: 0 | 1; mate: number; lit: number; side: number; throwIn: number; age: number }
export interface Cork { id: number; from: 0 | 1; x: number; y: number; dx: number; dy: number; left: number }
export interface Paper { id: number; x: number; y: number; dx: number; dy: number; left: number }
export type Did = { t: 'shot' | 'wind' | 'dry'; who: 0 | 1 } | { t: 'hurt' | 'sit' | 'rise'; who: 0 | 1 } | { t: 'hit' | 'tink' | 'gone' | 'come' | 'lit' | 'both' | 'throw'; id: number; kind: Kind; x: number; y: number };
export interface World { t: number; kit: Kit; folk: [Body, Body]; guests: Guest[]; corks: Cork[]; papers: Paper[]; due: { at: number; kind: Kind }[]; next: number; seed: number; over: '' | 'won' | 'lost'; sat: boolean; both: number; /** After the end, for fun: everybody turns the gun on their own hat. */ own: boolean }
const TAU = Math.PI * 2;
export const turned = (a: number): number => ((a % TAU) + TAU * 1.5) % TAU - Math.PI;
const chance = (w: World): number => { w.seed = (w.seed + 0x6d2b79f5) | 0; let t = Math.imul(w.seed ^ (w.seed >>> 15), 1 | w.seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const within = (v: number, a: number, b: number): number => Math.min(b, Math.max(a, v));

export function open(kit: Kit, seed: number): World {
  const body = (x: number): Body => ({ x: x, y: ROOM_H / 2, vx: 0, vy: 0, gun: x < ROOM_W / 2 ? 0 : Math.PI, load: kit.store, way: 0, hearts: kit.hearts, safe: 0, wait: 0, down: false, up: 0, walked: 0 });
  return { t: 0, kit: kit, folk: [body(ROOM_W / 2 - 2), body(ROOM_W / 2 + 2)], guests: [], corks: [], papers: [], due: [], next: 1, seed: seed, over: '', sat: false, both: 0, own: false };
}
/** The next wave: everybody stands again, hearts are full. */
export function begin(w: World, r: Room, n: number, fewer = 1): void {
  w.t = 0; w.over = ''; w.guests = []; w.papers = []; w.corks = []; w.due = [];
  for (const b of w.folk) { b.down = false; b.hearts = w.kit.hearts; b.up = 0; b.safe = 0; b.load = w.kit.store; }
  r.waves[n].forEach(([k, c], i) => { const many = k === 'k' ? c : Math.max(1, Math.round(c * fewer)), gap = k === 'k' ? 14 : k === 'f' ? r.gap[1] : r.gap[0]; for (let j = 0; j < many; j++) w.due.push({ at: 0.6 + i * 2.5 + j * gap, kind: k }); });
  w.due.sort((a, b) => a.at - b.at);
}
/** A door in the wall, at least three steps from everybody. */
function door(w: World): [number, number] {
  let x = 0, y = 0;
  for (let i = 0; i < 24; i++) { const u = chance(w) * (ROOM_W + ROOM_H) * 2; if (u < ROOM_W) { x = u; y = 0.2; } else if (u < ROOM_W * 2) { x = u - ROOM_W; y = ROOM_H - 0.2; } else if (u < ROOM_W * 2 + ROOM_H) { x = 0.2; y = u - ROOM_W * 2; } else { x = ROOM_W - 0.2; y = u - ROOM_W * 2 - ROOM_H; } if (w.folk.every((b) => Math.hypot(b.x - x, b.y - y) > 3)) break; }
  return [within(x, 0.6, ROOM_W - 0.6), within(y, 0.6, ROOM_H - 0.85)];
}
/** The one a guest goes for: whoever is nearer and still on their feet. */
const nearest = (w: World, g: Guest): 0 | 1 => { const [a, b] = w.folk; if (a.down) return 1; if (b.down) return 0; return Math.hypot(a.x - g.x, a.y - g.y) <= Math.hypot(b.x - g.x, b.y - g.y) ? 0 : 1; };
/** Whether a cork flying this way finds the patch on the lid's back. */
export const fromBehind = (g: Guest, dx: number, dy: number): boolean => Math.abs(turned(Math.atan2(dy, dx) - g.face)) < 1.05;

export function step(w: World, acts: readonly [Act, Act], tell: (d: Did) => void): void {
  if (w.over) return; const { kit, folk } = w, dt = STEP; w.t += dt;
  // Legs, and the guns on the hats: each is turned by the other one, also by somebody who sits on the floor.
  for (const i of [0, 1] as const) {
    const b = folk[i], a = acts[i], far = Math.hypot(a.x, a.y), k = far > 1 ? 1 / far : 1; b.safe = Math.max(0, b.safe - dt); b.wait = Math.max(0, b.wait - dt);
    if (b.down) { b.vx = b.vy = 0; } else { b.vx = far > 0.15 ? a.x * k * kit.speed : 0; b.vy = far > 0.15 ? a.y * k * kit.speed : 0; const x = within(b.x + b.vx * dt, 0.5, ROOM_W - 0.5), y = within(b.y + b.vy * dt, 0.5, ROOM_H - HEAD), went = Math.hypot(x - b.x, y - b.y); b.x = x; b.y = y; b.walked += went; if (b.load < kit.store) { b.way += went; if (b.way >= WIND) { b.way = 0; b.load++; tell({ t: 'wind', who: i }); } } }
    const who = (w.own ? i : 1 - i) as 0 | 1, c = folk[who]; if (a.aim !== null) { const d = turned(a.aim - c.gun), most = 9 * dt; c.gun = turned(c.gun + within(d, -most, most)); } else c.gun = turned(c.gun + a.turn * dt);
    if (a.fire && !c.down && c.wait <= 0) { if (c.load > 0) { c.load--; c.wait = kit.every; w.corks.push({ id: w.next++, from: who, x: c.x + Math.cos(c.gun) * 0.5, y: c.y + Math.sin(c.gun) * 0.5, dx: Math.cos(c.gun), dy: Math.sin(c.gun), left: RANGE }); tell({ t: 'shot', who: who }); } else { c.wait = 0.4; tell({ t: 'dry', who: who }); } }
  }
  // Helping up.
  for (const i of [0, 1] as const) { const b = folk[i], c = folk[1 - i]; if (!b.down) continue; b.up = !c.down && Math.hypot(b.x - c.x, b.y - c.y) < NEAR ? b.up + dt : Math.max(0, b.up - dt); if (b.up >= HELP) { b.down = false; b.hearts = Math.min(2, kit.hearts); b.safe = SAFE; b.up = 0; tell({ t: 'rise', who: i }); } }
  // Whoever is due comes in.
  while (w.due.length && w.due[0].at <= w.t) { const k = w.due.shift()!.kind, [x, y] = door(w), made = (kind: Kind, px: number, py: number, who: 0 | 1, side: number): Guest => { const g: Guest = { id: w.next++, kind: kind, x: px, y: py, vx: 0, vy: 0, hp: KINDS[kind].hp, max: KINDS[kind].hp, stun: 0, face: 0, who: who, mate: 0, lit: 0, side: side, throwIn: 1.6, age: 0 }; const t = folk[who]; g.face = Math.atan2(t.y - py, t.x - px); w.guests.push(g); tell({ t: 'come', id: g.id, kind: kind, x: px, y: py }); return g; };
    if (k === 'p') { const [x2, y2] = door(w), a = made('p', x, y, 0, 1), b = made('p', x2, y2, 1, -1); a.mate = b.id; b.mate = a.id; } else made(k, x, y, chance(w) < 0.5 ? 0 : 1, chance(w) < 0.5 ? 1 : -1); }
  // The guests walk.
  for (const g of w.guests) {
    g.age += dt; g.lit = Math.max(0, g.lit - dt); if (g.stun > 0) { g.stun -= dt; g.vx = g.vy = 0; continue; }
    const who = g.kind === 's' ? (folk[g.who].down ? (1 - g.who) as 0 | 1 : g.who) : nearest(w, g), b = folk[who]; let tx = b.x, ty = b.y; const d = Math.hypot(tx - g.x, ty - g.y) || 0.01;
    if (g.kind === 'p') { const m = w.guests.find((v) => v.id === g.mate); if (m && d > 1.6) { const nx = -(b.y - (g.y + m.y) / 2), ny = b.x - (g.x + m.x) / 2, l = Math.hypot(nx, ny) || 1, s = ((g.x - m.x) * nx + (g.y - m.y) * ny) >= 0 ? 1 : -1; tx += nx / l * s; ty += ny / l * s; } }
    if (g.kind === 's') { const to = turned(Math.atan2(b.y - g.y, b.x - g.x) - g.face), most = 1.7 * dt; g.face = turned(g.face + within(to, -most, most)); }
    if (g.kind === 'v') { g.throwIn -= dt; if (g.throwIn <= 0 && g.age > 1) { g.throwIn = 2.6; w.papers.push({ id: w.next++, x: g.x, y: g.y, dx: (b.x - g.x) / d, dy: (b.y - g.y) / d, left: 10 }); tell({ t: 'throw', id: g.id, kind: 'v', x: g.x, y: g.y }); } if (d < 4.6) { tx = g.x - (b.x - g.x); ty = g.y - (b.y - g.y); } else if (d < 6) { tx = g.x - (b.y - g.y) * g.side; ty = g.y + (b.x - g.x) * g.side; } }
    let dx = tx - g.x, dy = ty - g.y; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
    for (const o of w.guests) if (o !== g) { const x = g.x - o.x, y = g.y - o.y, far = Math.hypot(x, y) || 0.01, need = (KINDS[g.kind].size + KINDS[o.kind].size) * 1.05; if (far < need) { dx += x / far * (1 - far / need) * 2.4; dy += y / far * (1 - far / need) * 2.4; } }
    const v = KINDS[g.kind].speed, q = Math.max(1, Math.hypot(dx, dy)); g.vx = dx / q * v; g.vy = dy / q * v; g.x = within(g.x + g.vx * dt, 0.4, ROOM_W - 0.4); g.y = within(g.y + g.vy * dt, 0.4, ROOM_H - 0.75); if (g.kind === 'v' && (g.x < 0.5 || g.x > ROOM_W - 0.5 || g.y < 0.5 || g.y > ROOM_H - 0.85) && g.age > 2) g.side = Math.floor(g.age / 3) % 2 ? 1 : -1;
  }
  // Corks.
  for (const c of w.corks) {
    c.x += c.dx * CORK * dt; c.y += c.dy * CORK * dt; c.left -= CORK * dt; let near: Guest | null = null, far = 9; for (const g of w.guests) { const d = Math.hypot(g.x - c.x, g.y - c.y); if (d < KINDS[g.kind].size + 0.14 && d < far) { near = g; far = d; } } if (!near) continue; const g = near; c.left = 0;
    if (g.kind === 's' && !fromBehind(g, c.dx, c.dy) || g.kind === 'p' && g.who !== c.from) { tell({ t: 'tink', id: g.id, kind: g.kind, x: c.x, y: c.y }); continue; }
    if (g.kind === 'p') { g.lit = TOGETHER; g.stun = 0.25; const m = w.guests.find((v) => v.id === g.mate); if (m && m.lit > 0) { g.hp -= kit.power; m.hp -= kit.power; g.lit = m.lit = 0; w.both++; tell({ t: 'both', id: g.id, kind: 'p', x: (g.x + m.x) / 2, y: (g.y + m.y) / 2 }); } else tell({ t: 'lit', id: g.id, kind: 'p', x: g.x, y: g.y }); continue; }
    g.hp -= kit.power; if (g.kind !== 'k') g.stun = 0.25; tell({ t: 'hit', id: g.id, kind: g.kind, x: g.x, y: g.y });
  }
  w.corks = w.corks.filter((c) => c.left > 0 && c.x > 0 && c.y > 0 && c.x < ROOM_W && c.y < ROOM_H);
  for (const g of w.guests) if (g.hp <= 0) tell({ t: 'gone', id: g.id, kind: g.kind, x: g.x, y: g.y }); w.guests = w.guests.filter((g) => g.hp > 0);
  // Bumping into people.
  const ouch = (i: 0 | 1): void => { const b = folk[i]; if (b.down || b.safe > 0) return; b.hearts--; b.safe = SAFE; tell({ t: 'hurt', who: i }); if (b.hearts <= 0) { b.down = true; b.up = 0; b.hearts = 0; w.sat = true; tell({ t: 'sit', who: i }); } };
  for (const p of w.papers) { p.x += p.dx * 3 * dt; p.y += p.dy * 3 * dt; p.left -= 3 * dt; for (const i of [0, 1] as const) if (!folk[i].down && Math.hypot(folk[i].x - p.x, folk[i].y - p.y) < 0.55) { p.left = 0; ouch(i); } } w.papers = w.papers.filter((p) => p.left > 0 && p.x > 0 && p.y > 0 && p.x < ROOM_W && p.y < ROOM_H);
  for (const g of w.guests) if (g.age > 0.5) for (const i of [0, 1] as const) if (Math.hypot(folk[i].x - g.x, folk[i].y - g.y) < KINDS[g.kind].size + 0.36) ouch(i);
  if (folk[0].down && folk[1].down) w.over = 'lost'; else if (!w.due.length && !w.guests.length) w.over = 'won';
}

// ───────── the partner made of wood ─────────

// The partner made of wood: walks by itself and aims the other one's gun. It sees only what lies in the room.
// check.mjs plays both people with it, with a better or a worse hand.

/** How good a hand is: seconds between two thoughts, degrees off, how often the mind wanders, and how it plays. */
export interface Hand { slow: number; off: number; lapse: number; ahead: number; plain?: boolean; stand?: boolean }
export const GOOD: Hand = { slow: 0.12, off: 3, lapse: 0, ahead: 1 }, USUAL: Hand = { slow: 0.25, off: 9, lapse: 0.2, ahead: 0.7 }, NEW: Hand = { slow: 0.45, off: 17, lapse: 0.33, ahead: 0.3 }, PEG: Hand = { slow: 0.22, off: 6, lapse: 0.1, ahead: 0.8 };

export class Peg {
  private me: 0 | 1; private hand: Hand; private roll: () => number; readonly act: Act = { x: 0, y: 0, aim: null, turn: 0, fire: false }; private wait = 0; private legs = 0; private aimAt = 0; private slip = 0; private spin = 1;
  /** The guest the gun is after: for the words above the head and for tests. */
  target = 0;
  constructor(me: 0 | 1, hand: Hand, roll: () => number) { this.me = me; this.hand = hand; this.roll = roll; this.spin = me ? 1 : -1; }
  think(w: World, dt: number): Act {
    this.wait -= dt; this.legs -= dt;
    if (this.legs <= 0) { this.legs = this.hand.slow * (0.7 + 0.6 * this.roll()); this.walk(w); }
    if (this.wait <= 0) { this.wait = this.hand.slow * (0.8 + 0.6 * this.roll()); const away = this.roll() < this.hand.lapse; this.slip = (this.roll() + this.roll() - 1) * this.hand.off * Math.PI / 90 * (away ? 2 : 1); if (!away) this.pick(w); else if (this.hand.lapse > 0.3) this.wait += 0.3; }
    this.hold(w); return this.act;
  }

  // ───────── the other one's gun ─────────

  /** Whether the gun on the other hat can do anything to this guest now. */
  private on(w: World): 0 | 1 { return (w.own ? this.me : 1 - this.me) as 0 | 1; }
  private open(w: World, g: Guest): boolean { const c = w.folk[this.on(w)]; if (this.hand.plain) return true; if (g.kind === 's') return fromBehind(g, g.x - c.x, g.y - c.y); return g.kind !== 'p' || g.who === this.on(w); }
  private pick(w: World): void {
    const { folk, guests } = w, c = folk[this.on(w)], b = folk[this.me]; let best: Guest | null = null, top = -1e9;
    for (const g of guests) {
      const d = Math.hypot(g.x - c.x, g.y - c.y); if (d > RANGE - 0.3 || !this.open(w, g)) continue;
      const close = Math.min(d, b.down ? 9 : Math.hypot(g.x - b.x, g.y - b.y)); let v = -close; if (!this.hand.plain) { if (g.kind === 'f') v += 1; if (g.kind === 's') v += 1.6; if (g.kind === 'v') v += 1.5; if (g.kind === 'k') v -= 1; if (g.kind === 'p') { const m = guests.find((o) => o.id === g.mate); v += m && m.lit > 0.1 ? 8 : 0.8; } if (g.id === this.target) v += 0.8; if (this.blocked(w, c.x, c.y, g, d)) v -= 3; } if (v > top) { top = v; best = g; }
    }
    this.target = best?.id ?? 0;
  }
  private blocked(w: World, x: number, y: number, g: Guest, d: number): boolean { const ux = (g.x - x) / d, uy = (g.y - y) / d; return w.guests.some((o) => { if (o === g) return false; const a = (o.x - x) * ux + (o.y - y) * uy; return a > 0.2 && a < d - 0.5 && Math.abs((o.x - x) * uy - (o.y - y) * ux) < KINDS[o.kind].size && !this.open(w, o); }); }
  private hold(w: World): void {
    const a = this.act, c = w.folk[this.on(w)], g = w.guests.find((v) => v.id === this.target); a.fire = false; a.aim = null; if (!g) return; const t = Math.hypot(g.x - c.x, g.y - c.y) / CORK * this.hand.ahead, x = g.x + (g.stun > 0 ? 0 : g.vx * t) - c.x, y = g.y + (g.stun > 0 ? 0 : g.vy * t) - c.y, d = Math.hypot(x, y); this.aimAt = Math.atan2(y, x) + this.slip; a.aim = this.aimAt;
    a.fire = c.load > 0 && Math.abs(turned(this.aimAt - c.gun)) < Math.max(0.06, KINDS[g.kind].size / Math.max(1, d) * 0.7) && this.open(w, g);
    // A pair of socks: with a sure hand the shot waits until the other gun is wound as well.
    if (g.kind === 'p' && this.hand.off < 12 && !this.hand.plain) { const m = w.guests.find((o) => o.id === g.mate); if (m && m.lit <= 0 && g.lit > 0.25) a.fire = false; }
  }

  // ───────── the own legs ─────────

  private walk(w: World): void {
    const a = this.act, b = w.folk[this.me], c = w.folk[1 - this.me]; a.x = a.y = 0; if (b.down || this.hand.stand) return;
    let gx = ROOM_W / 2 + (this.me ? 2 : -2), gy = ROOM_H / 2, pull = 0.25;
    if (c.down) { gx = c.x; gy = c.y; pull = 2.2; }
    else if (!this.hand.plain) {
      // Lids: the one it stares at leads it so that its back shows to the other; the other one goes round.
      let near = 1e9; for (const g of w.guests) if (g.kind === 's') { const d = Math.hypot(g.x - b.x, g.y - b.y); if (d > near) continue; near = d; if (g.who === this.me) { const l = Math.hypot(g.x - c.x, g.y - c.y) || 1; gx = g.x + (g.x - c.x) / l * 2.6; gy = g.y + (g.y - c.y) / l * 2.6; } else { gx = g.x - Math.cos(g.face) * 3; gy = g.y - Math.sin(g.face) * 3; } pull = 0.7; }
      if (near > 1e8) { let far = 1e9; for (const g of w.guests) if (g.kind === 'v' || g.kind === 'k' || g.kind === 'p') { const d = Math.hypot(g.x - b.x, g.y - b.y); if (d < far && d > (g.kind === 'v' ? 5 : 6)) { far = d; gx = g.x; gy = g.y; pull = 0.35; } } }
    }
    let best = -1e9; const sway = (this.roll() - 0.5) * this.hand.off * 0.03;
    for (let i = 0; i <= 16; i++) {
      const t = i / 16 * Math.PI * 2 + sway, ux = i === 16 ? 0 : Math.cos(t), uy = i === 16 ? 0 : Math.sin(t); let v = 0; const v0 = w.kit.speed;
      for (const s of [0.22, 0.55]) {
        const x = b.x + ux * v0 * s, y = b.y + uy * v0 * s, inx = Math.min(ROOM_W - 0.5, Math.max(0.5, x)), iny = Math.min(ROOM_H - HEAD, Math.max(0.5, y));
        for (const g of w.guests) { const d = Math.hypot(g.x + g.vx * s - inx, g.y + g.vy * s - iny) - KINDS[g.kind].size - 0.36, r = g.kind === 'f' ? 1.5 : 1.1; if (d < r) v -= (r - d) * (r - d) * 5 + (d < 0.12 ? 8 : 0); }
        for (const p of w.papers) { const d = Math.hypot(p.x + p.dx * 3 * s - inx, p.y + p.dy * 3 * s - iny); if (d < 0.95) v -= (0.95 - d) * 9; }
        v -= (Math.abs(x - inx) + Math.abs(y - iny)) * 2; const e = Math.min(inx, ROOM_W - inx, iny, ROOM_H - HEAD + 0.5 - iny); if (e < 1.6) v -= (1.6 - e) * 0.9; if (!c.down) { const d = Math.hypot(c.x - inx, c.y - iny); if (d < 1.6) v -= (1.6 - d) * 0.8; if (d > 7.4) v -= (d - 7.4) * 0.6; }
      }
      const x = b.x + ux * v0 * 0.4, y = b.y + uy * v0 * 0.4, d = Math.hypot(gx - x, gy - y); v -= (c.down ? Math.max(0, d - NEAR * 0.7) : d) * pull; if (i < 16 && !c.down) v += b.load < w.kit.store ? 0.8 : 0.1; if (i < 16) v += 0.25 * (ux * a.x + uy * a.y) + 0.06 * this.spin * (ux * (b.y - ROOM_H / 2) - uy * (b.x - ROOM_W / 2)); if (v > best) { best = v; a.x = ux; a.y = uy; }
    }
  }
}
