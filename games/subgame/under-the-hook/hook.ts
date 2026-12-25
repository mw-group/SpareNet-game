// The rules, without pictures: a trolley on a jib, a rope that swings like a real one, a part under it and somebody standing on
// that part. Small orders go in every step, the state comes out. Lengths in metres, up is up, the floor of a storey is 0.

export interface Kind { w: number; h: number; bolts: number; turn?: number }
export const KINDS: Record<string, Kind> = {
  base: { w: 1.75, h: 1, bolts: 3 }, stone: { w: 1.2, h: 1, bolts: 3 }, block: { w: 1.2, h: 1.35, bolts: 3 }, floor: { w: 7, h: 0.4, bolts: 4 }, post: { w: 0.5, h: 2.2, bolts: 2 }, lintel: { w: 2.8, h: 0.5, bolts: 4 }, stair: { w: 1.1, h: 0.9, bolts: 3, turn: 180 },
  window: { w: 0.6, h: 1.35, bolts: 2 }, shutter: { w: 0.5, h: 1.35, bolts: 2 }, table: { w: 1.6, h: 0.9, bolts: 2 }, barrel: { w: 1, h: 1.2, bolts: 2 }, plank: { w: 3.5, h: 0.35, bolts: 4 }, pillar: { w: 0.5, h: 3, bolts: 3 }, beam: { w: 7, h: 0.5, bolts: 4 },
  landing: { w: 1.7, h: 0.3, bolts: 3 }, bed: { w: 1.9, h: 0.9, bolts: 2 }, oven: { w: 1, h: 1.5, bolts: 3 }, chest: { w: 1.2, h: 0.9, bolts: 2 }, door: { w: 0.4, h: 2, bolts: 3, turn: 90 }, lampP: { w: 0.6, h: 1.4, bolts: 2 }, ladder: { w: 0.7, h: 2.6, bolts: 3, turn: 90 },
  bracket: { w: 1.4, h: 0.9, bolts: 3, turn: 180 }, deck: { w: 2, h: 0.3, bolts: 3 }, rail: { w: 2, h: 1, bolts: 3 }, iron: { w: 0.3, h: 2.6, bolts: 3 }, glass: { w: 1.5, h: 2.4, bolts: 3 }, ring: { w: 7, h: 0.4, bolts: 4 }, lens: { w: 1.2, h: 1.8, bolts: 4 }, prism: { w: 1.2, h: 0.8, bolts: 3, turn: 90 }, crown: { w: 3.8, h: 0.8, bolts: 4 }, dome: { w: 5, h: 1.6, bolts: 4 },
};
/** A place for a part: middle and foot. `after`: how many places before it must be full. `to`: where it is pushed when it hangs outside. */
export interface Slot { kind: string; x: number; y: number; after: number[]; to?: [number, number] }
export interface Storey { id: string; wind: number; boom: number; height: number; night?: boolean; slots: Slot[] }
const s = (kind: string, x: number, y: number, after: number[] = [], to?: [number, number]): Slot => ({ kind, x, y, after, ...(to ? { to } : {}) });
const LW = 2.6, RW = 8.4, MID = 5.5;
export const STOREYS: Storey[] = [
  { id: 'base', wind: 0, boom: 10, height: 2, slots: [s('base', 2.875, 0), s('base', 4.625, 0), s('base', 6.375, 0), s('base', 8.125, 0), s('base', 2.875, 1, [0]), s('base', 4.625, 1, [1]), s('base', 6.375, 1, [2]), s('base', 8.125, 1, [3])] },
  { id: 'wall', wind: 0, boom: 10, height: 3.4, slots: [s('stone', LW, 0), s('stone', RW, 0), s('stone', LW, 1, [0]), s('stone', RW, 1, [1]), s('stone', LW, 2, [2]), s('stone', RW, 2, [3]), s('floor', MID, 3, [4, 5])] },
  { id: 'gate', wind: 0, boom: 10, height: 3.1, slots: [s('post', 4.4, 0), s('post', 6.6, 0), s('lintel', MID, 2.2, [0, 1]), s('block', LW, 0), s('block', RW, 0), s('block', LW, 1.35, [3]), s('block', RW, 1.35, [4]), s('floor', MID, 2.7, [2, 5, 6])] },
  { id: 'stair', wind: 0, boom: 10, height: 3.1, slots: [s('stair', 3.8, 0), s('stair', 4.9, 0.6, [0]), s('stair', 6, 1.2, [1]), s('stair', 7.1, 1.8, [2]), s('block', LW, 0), s('block', RW, 0), s('block', LW, 1.35, [4]), s('block', RW, 1.35, [5]), s('floor', MID, 2.7, [3, 6, 7])] },
  { id: 'window', wind: 0.1, boom: 10, height: 3.1, slots: [s('block', LW, 0), s('block', RW, 0), s('table', MID, 0), s('window', 1.4, 1.35, [0], [LW, 1.35]), s('window', 9.6, 1.35, [1], [RW, 1.35]), s('floor', MID, 2.7, [2, 3, 4]), s('shutter', 1.2, 1.35, [3], [1.75, 1.35]), s('shutter', 9.8, 1.35, [4], [9.25, 1.35])] },
  { id: 'oil', wind: 0.1, boom: 12, height: 3.1, slots: [s('barrel', 3.8, 0), s('barrel', 4.95, 0), s('barrel', 6.1, 0), s('barrel', 7.25, 0), s('block', LW, 0), s('block', RW, 0), s('block', LW, 1.35, [4]), s('block', RW, 1.35, [5]), s('plank', 3.75, 2.7, [0, 1, 6]), s('plank', 7.25, 2.7, [2, 3, 7])] },
  { id: 'windy', wind: 0.4, boom: 10, height: 3.5, slots: [s('stone', LW, 0), s('stone', RW, 0), s('stone', LW, 1, [0]), s('stone', RW, 1, [1]), s('stone', LW, 2, [2]), s('stone', RW, 2, [3]), s('pillar', 4.4, 0), s('pillar', 6.6, 0), s('beam', MID, 3, [4, 5, 6, 7])] },
  { id: 'home', wind: 0.15, boom: 10, height: 3.1, slots: [s('block', RW, 0), s('block', RW, 1.35, [0]), s('pillar', 3, -0.3), s('floor', MID, 2.7, [1, 2]), s('landing', 1.15, -0.3), s('bed', 0.9, 0, [3, 4], [4.3, 0]), s('oven', 0.9, 0, [3, 4], [7.2, 0]), s('chest', 0.9, 0, [3, 4], [5.9, 0]), s('door', 1.6, 0, [5, 6, 7], [2.5, 0])] },
  { id: 'night', wind: 0.15, boom: 10, height: 3.4, night: true, slots: [s('stone', LW, 0), s('stone', RW, 0), s('stone', LW, 1, [0]), s('stone', RW, 1, [1]), s('stone', LW, 2, [2]), s('stone', RW, 2, [3]), s('lampP', 6, 0), s('ladder', 4.2, 0), s('floor', MID, 3, [4, 5, 6, 7])] },
  { id: 'deck', wind: 0.2, boom: 10, height: 3.1, slots: [s('block', LW, 0), s('block', RW, 0), s('block', LW, 1.35, [0]), s('block', RW, 1.35, [1]), s('bracket', 1.3, 1.5, [2]), s('bracket', 9.7, 1.5, [3]), s('deck', 1, 2.4, [4]), s('deck', 10, 2.4, [5]), s('rail', 1, 2.7, [6]), s('rail', 10, 2.7, [7])] },
  { id: 'lantern', wind: 0.2, boom: 10, height: 3, slots: [s('iron', 2.4, 0), s('iron', 4.45, 0), s('iron', 6.55, 0), s('iron', 8.6, 0), s('glass', 3.43, 0, [0, 1]), s('glass', MID, 0, [1, 2]), s('glass', 7.57, 0, [2, 3]), s('ring', MID, 2.6, [4, 5, 6])] },
  { id: 'lens', wind: 0.05, boom: 11.5, height: 5, slots: [s('lens', MID, 0), s('prism', 4.2, 0), s('prism', 6.8, 0), s('prism', 4.2, 0.8, [1]), s('prism', 6.8, 0.8, [2]), s('prism', 4.2, 1.6, [3]), s('prism', 6.8, 1.6, [4]), s('crown', MID, 2.4, [0, 5, 6]), s('dome', MID, 3.2, [7])] },
];
/** The free ground beside the rock: no places, no wind, wide open. */
const YARD: Storey = { id: 'yard', wind: 0, boom: 10, height: 9, slots: [] };
export const COUNT = STOREYS.reduce((n, l) => n + l.slots.length, 0);

export const G = 9.8, ACC = 0.5, FREE = 1, TOP = 3, SLING = 0.9, NEAR = 0.35, SPILL = 9, TIDE = 240, STOCK = -1, RIDE = 0.45;
/** Where parts lie on the pallet. */
export const PILES = [-1.6, -4.2, -6.8, -9.4];
export interface Gear { winch: number; wrench: number; trolley: number }
export const PRICE = [24, 40, 60, 85];
export const PAY = 6, DAY = 10;
export const period = (l: number): number => 2 * Math.PI * Math.sqrt(l / G);
/** How far one push of exactly one swing carries, the slowing down included. */
export const carry = (l: number, a = ACC): number => a * period(l) ** 2;
export interface Drive { x: number; rope: number }
export interface Rig { x: number; hold: boolean }
export interface Pile { slot: number; x: number; kind: string }
export type Event = 'hook' | 'spill' | 'bolt' | 'locked' | 'done' | 'storey' | 'bump' | 'whistle' | 'level';
export interface Work { storey: number; full: boolean[]; cups: number; piles: Pile[] }
export interface Box { x0: number; x1: number; y0: number; y1: number; pile?: boolean }

export const start = (storey: number): Work => { const w: Work = { storey, full: (STOREYS[storey]?.slots ?? []).map(() => false), cups: 0, piles: [] }; refill(w); return w; };
/** The next parts are put on the pallet: only what can be placed now or soon. */
export function refill(w: Work): void {
  const slots = STOREYS[w.storey]?.slots ?? []; for (const x of PILES) { if (w.piles.some((p) => p.x === x)) continue; const next = slots.findIndex((q, i) => !w.full[i] && !w.piles.some((p) => p.slot === i) && q.after.every((a) => w.full[a] || w.piles.some((p) => p.slot === a))); if (next < 0) return; w.piles.push({ slot: next, x, kind: slots[next].kind }); }
}
export class Crane {
  w: Work; gear: Gear; tx = -3; tv = 0; l = 6; th = 0; om = 0; load: Pile | null = null; yaw = 0; p = 0; bolt = 0; bolts = 0; lock = -1; grip = 0; tea = 1; time = 0; carried = 0; wide = 0; events: Event[] = []; run = 0; private sign = 0; extra: Box[] = []; private boxes: Box[] = []; gust = 0; free = false; still = 0; private peak = 0; private last = 0;
  constructor(w: Work, gear: Gear, free = false) { this.w = w; this.gear = gear; this.free = free; this.rebuild(); }
  get storey(): Storey { return this.free ? YARD : STOREYS[this.w.storey]; }
  get boom(): number { return this.storey.boom; }
  get hx(): number { return this.tx + this.l * Math.sin(this.th); }
  get hy(): number { return this.boom - this.l * Math.cos(this.th); }
  get kind(): Kind | null { return this.load ? KINDS[this.load.kind] : null; }
  /** Foot of the part that hangs. */
  get foot(): number { return this.hy - SLING - (this.kind?.h ?? 0); }
  get acc(): number { return this.load ? ACC : FREE + this.gear.trolley * 0.15; }
  get hoist(): number { return 1.6 + this.gear.winch * 0.3; }
  get turnTime(): number { return 1.9 - this.gear.wrench * 0.28; }
  /** Where the trolley comes to rest when the hand lets go now. */
  get stop(): number { return this.tx + (this.tv * Math.abs(this.tv)) / (2 * this.acc); }
  get swing(): number { return this.wide; }
  /** Whether a place can take a part now. */
  open(i: number): boolean { return !this.w.full[i] && this.storey.slots[i].after.every((a) => this.w.full[a]); }
  /** Places for the part on the hook, nearest first. */
  places(): number[] { const { load } = this; if (!load) return []; return this.storey.slots.map((_, i) => i).filter((i) => this.storey.slots[i].kind === load.kind && this.open(i)).sort((a, b) => Math.abs(this.storey.slots[a].x - this.hx) - Math.abs(this.storey.slots[b].x - this.hx)); }
  /** Which bolt is next, as a place along the part from its middle. */
  boltAt(i = this.bolts): number { const w = (this.kind?.w ?? 1) / 2 - 0.12; return [w, -w, w * 0.4, -w * 0.4][i % 4]; }
  rebuild(): void {
    const { w } = this; this.boxes = [...this.extra, { x0: -11, x1: -0.4, y0: -9, y1: STOCK }, { x0: 1.9, x1: 9.1, y0: -9, y1: w.storey ? -0.02 : -0.02 }]; this.storey.slots.forEach((q, i) => { if (!w.full[i]) return; const k = KINDS[q.kind], [x, y] = q.to ?? [q.x, q.y]; this.boxes.push({ x0: x - k.w / 2 + 0.07, x1: x + k.w / 2 - 0.07, y0: y, y1: y + k.h }); }); for (const p of w.piles) if (p !== this.load) { const k = KINDS[p.kind]; this.boxes.push({ x0: p.x - k.w / 2, x1: p.x + k.w / 2, y0: STOCK, y1: STOCK + k.h, pile: true }); }
  }
  /** Highest thing between two places: what a part has to clear. */
  ridge(x0: number, x1: number): number { return Math.max(-1, ...this.boxes.filter((b) => b.x1 > Math.min(x0, x1) && b.x0 < Math.max(x0, x1)).map((b) => b.y1)); }
  step(dt: number, d: Drive, r: Rig): void { this.events = []; for (let left = dt; left > 1e-6; left -= 1 / 120) this.tick(Math.min(left, 1 / 120), d, r); }
  private tick(dt: number, d: Drive, r: Rig): void {
    const { storey } = this; this.time += dt; const k = this.kind, ux = this.lock >= 0 ? 0 : Math.max(-1, Math.min(1, d.x)), want = ux * TOP * (this.load ? 1 : 1.4), a = Math.max(-this.acc, Math.min(this.acc, (want - this.tv) / dt)); this.tv += a * dt; this.tx += this.tv * dt; if (this.tx < -11 || this.tx > 12) { this.tx = Math.max(-11, Math.min(12, this.tx)); this.tv = 0; } const way = Math.abs(a) > 0.02 ? Math.sign(a) : 0; if (way && way === this.sign) this.run += dt / period(this.l); else { this.sign = way; this.run = 0; }
    if (this.lock < 0) { const v = -Math.max(-1, Math.min(1, d.rope)) * this.hoist, was = this.l; this.l = Math.max(2.2, Math.min(this.boom + 0.4, this.l + v * dt)); const lv = (this.l - was) / dt; this.gust = storey.wind * (0.55 + 0.45 * Math.sin(this.time * 0.31) + 0.25 * Math.sin(this.time * 0.13 + 2)); const wind = this.load ? this.gust : this.gust * 0.2, drag = this.load ? 0.035 : 0.5; const al = (-G * Math.sin(this.th) + (wind - a) * Math.cos(this.th) - 2 * lv * this.om * 0.55) / this.l - this.om * (drag + (this.carried > 120 ? 0.5 : 0)); this.om += al * dt; this.th += this.om * dt; if (this.load && this.foot < STOCK + 0.08 && this.hx < -0.5) { const f = Math.min(1, dt * 9); this.om *= 1 - f; this.th *= 1 - f; } }
    // Width of the swing: largest way from rest in the last half swing.
    const off = Math.abs(this.hx - this.tx - (this.load ? (this.gust / G) * this.l : 0)), sp = Math.abs(this.om) * this.l * Math.sqrt(this.l / G); this.wide = Math.hypot(off, sp); this.peak = this.wide; if (this.load && this.lock < 0) { this.carried += dt; if (Math.abs(this.carried - 120) < dt / 1.9 && this.carried >= 120) this.events.push('whistle'); const deg = (Math.abs(this.th) * 180) / Math.PI; if (this.tea > 0 && deg > SPILL && this.foot > -0.9) { this.tea = 0; this.events.push('spill'); } }
    if (this.load && k) this.touch(k); else if (!this.load) { let top = -99; for (const b of this.boxes) if (this.hx > b.x0 && this.hx < b.x1 && b.y1 > top) top = b.y1; const sunk = top - this.foot; if (sunk > 0 && sunk < 0.5) this.l = Math.max(2.2, (this.boom - top - SLING) / Math.cos(this.th)); } this.last = this.time;
    // The one on the part walks, leans, and turns it.
    const half = k ? Math.max(0.12, k.w / 2 - 0.1) : 0; this.p = k ? Math.max(-half, Math.min(half, this.p + Math.max(-1, Math.min(1, r.x)) * 1.7 * dt)) : 0;
    if (this.load && k && this.lock < 0) { if (k.turn) { const lean = this.p / half, was = this.yaw; if (was) { this.yaw += lean * 58 * dt; if (this.yaw > 180) this.yaw -= 360; if (this.yaw < -180) this.yaw += 360; if (Math.abs(this.yaw) < 60 && this.yaw * was <= 0) { this.yaw = 0; this.events.push('level'); } } } const i = this.fit(); if (i >= 0 && r.hold) { this.bolt += dt / this.turnTime; if (this.bolt >= 1) { this.bolt = 0; this.bolts = 1; this.lock = i; this.tv = 0; this.events.push('locked', 'bolt'); } } else this.bolt = Math.max(0, this.bolt - dt * 0.7); }
    else if (this.lock >= 0 && k) { const q = storey.slots[this.lock], f = Math.min(1, dt * 5); this.tv *= 1 - Math.min(1, dt * 4); this.om = 0; const tx = q.x - this.tx, ty = this.boom - (q.y + k.h + SLING), l = Math.hypot(tx, ty), th = Math.asin(Math.max(-1, Math.min(1, tx / l))); this.l += (l - this.l) * f; this.th += (th - this.th) * f; this.yaw *= 1 - f; if (r.hold && Math.abs(this.p - this.boltAt()) < 0.34) { this.bolt += dt / this.turnTime; if (this.bolt >= 1) { this.bolt = 0; this.bolts++; this.events.push('bolt'); if (this.bolts >= k.bolts) this.finish(); } } }
    else if (!this.load) { const p = this.w.piles.find((o) => Math.abs(o.x - this.hx) < 0.6 && Math.abs(this.hy - (STOCK + KINDS[o.kind].h + SLING)) < 0.45 && (this.free || this.storey.slots.some((q, i) => q.kind === o.kind && this.open(i)))); if (p && Math.abs(this.tv) < 0.5) { const f = Math.min(1, dt * 10); this.om *= 1 - f; this.th *= 1 - f; this.grip += dt / 0.45; if (this.grip >= 1) { this.grip = 0; this.load = p; this.lock = -1; this.bolts = 0; this.bolt = 0; this.p = 0; this.tea = 1; this.carried = 0; this.yaw = KINDS[p.kind].turn ?? 0; this.om = 0; this.rebuild(); this.events.push('hook'); } } else this.grip = 0; }
  }
  /** The place that fits where the part hangs now, or -1. */
  fit(): number { const k = this.kind; if (!k) return -1; if (this.yaw) return -1; const i = this.places().find((n) => { const q = this.storey.slots[n]; return Math.abs(q.x - this.hx) < NEAR && Math.abs(q.y - this.foot) < NEAR; }) ?? -1; return i >= 0 && Math.abs(this.p - this.boltAt(0)) < 0.34 ? i : i >= 0 ? -2 : -1; }
  /** A part that meets something lies against it and slides, it never bounces. */
  private touch(k: Kind): void {
    for (const b of this.boxes) { const x0 = this.hx - k.w / 2 + 0.05, x1 = this.hx + k.w / 2 - 0.05, y0 = this.foot, y1 = y0 + k.h; if (x1 <= b.x0 || x0 >= b.x1 || y0 >= b.y1 || y1 <= b.y0) continue; const up = b.y1 - y0, left = x1 - b.x0, right = b.x1 - x0, side = Math.min(left, right); if ((up < 0.1 && (left < right ? this.tx > this.hx + 0.2 : this.tx < this.hx - 0.2)) || (side > Math.min(0.3, k.w * 0.35) && up < side * 0.9 + 0.12)) { this.l = Math.max(2.2, (this.boom - (b.y1 + k.h + SLING)) / Math.cos(this.th)); this.om *= 0.995; } else { const goal = left < right ? b.x0 - k.w / 2 + 0.05 : b.x1 + k.w / 2 - 0.05, x = this.hx + Math.max(-0.02, Math.min(0.02, goal - this.hx)); this.th = Math.asin(Math.max(-0.9, Math.min(0.9, (x - this.tx) / this.l))); if (Math.abs(this.om) * this.l > 0.5) this.events.push('bump'); this.om = 0; } }
  }
  private finish(): void {
    const { w } = this, p = this.load!; w.full[this.lock] = true; if (this.tea > 0) w.cups++; w.piles = w.piles.filter((o) => o !== p); if (this.lock !== p.slot) for (const o of w.piles) if (o.slot === this.lock) o.slot = p.slot; this.load = null; this.lock = -1; this.bolts = 0; this.bolt = 0; this.th = 0; this.om = 0; this.p = 0; this.events.push('done'); const { slots } = this.storey; if (w.full.every((f) => f)) this.events.push('storey'); else refill(w); void slots; this.rebuild();
  }
  /** In the yard: whether the part lies on the ground or on something, or leans against it. */
  rests(): boolean { const k = this.kind; if (!k || this.hx < 1.2 || this.hx > 10.8 || this.wide > 0.45) return false; const x0 = this.hx - k.w / 2, x1 = this.hx + k.w / 2, y0 = this.foot; return Math.abs(y0) < 0.16 || this.boxes.some((b) => !b.pile && b.x0 > 0 && x1 > b.x0 - 0.12 && x0 < b.x1 + 0.12 && y0 < b.y1 + 0.16 && y0 + k.h > b.y0 - 0.1); }
  /** Lets the part go in the yard and tells where it stands. */
  put(): { kind: string; x: number; y: number } | null { const p = this.load, k = this.kind; if (!p || !k || !this.rests()) return null; const o = { kind: p.kind, x: Math.round(this.hx * 20) / 20, y: Math.max(0, Math.round(this.foot * 20) / 20) }; this.load = null; this.w.piles = this.w.piles.filter((q) => q !== p); this.extra.push(boxOf(o)); this.rebuild(); return o; }
  /** Takes a part back to the pallet, when the water comes. */
  drop(): void { const p = this.load; if (!p) return; this.load = null; this.lock = -1; this.bolts = this.bolt = 0; this.yaw = 0; this.rebuild(); }
}
export const boxOf = (o: { kind: string; x: number; y: number }): Box => { const k = KINDS[o.kind]; return { x0: o.x - k.w / 2 + 0.07, x1: o.x + k.w / 2 - 0.07, y0: o.y, y1: o.y + k.h }; };
/** How many cups a storey needs for a full pot. */
export const pot = (storey: number): number => Math.ceil(STOREYS[storey].slots.length * 0.75);

// ───── the old hand: drives or bolts when one person plays ─────
export const dice = (a: number) => (): number => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export interface Hands { /** Share of a swing by which a push is held too long or too short. */ push: number; /** Metres the eye is wrong. */ eye: number; /** Seconds before something is noticed. */ slow: number }
export const RIVET: Hands = { push: 0.05, eye: 0.12, slow: 0.35 };
export type Call = '' | 'left' | 'right' | 'down' | 'stop';
export class Driver {
  private stage: 'look' | 'lift' | 'push' | 'coast' | 'rest' | 'down' | 'nudge' | 'up' = 'look'; private t = 0; private hold = 0; private far = 0; private dir = 1; private aim = 0; private go = 6; private was: Pile | null | undefined = undefined; private speed = 0; private h: Hands; private rnd: () => number; private wait = 0;
  constructor(h: Hands, rnd: () => number = Math.random) { this.h = h; this.rnd = rnd; }
  private get miss(): number { return this.rnd() * 2 - 1; }
  /** The last call of the one below, and how far down it already brought the part. */
  private order: Call = ''; private since = 0; private low = 0.9;
  call(o: Call): void { this.order = o; this.since = 0; }
  /** Where the hook should go. With `led` the one below says where to go for the last metre: the driver only comes near. */
  drive(c: Crane, dt: number, led = false): Drive {
    const { h } = this; this.t += dt; if (this.was !== c.load) { this.was = c.load; this.stage = 'look'; this.t = 0; this.wait = h.slow; this.order = ''; this.low = 0.9; } if (c.lock >= 0) return { x: 0, rope: 0 }; this.wait -= dt; if (this.wait > 0) return { x: 0, rope: c.load ? 1 : 0 };
    if (!c.load) { const l = c.w.piles.filter((p) => c.free || c.storey.slots.some((q, i) => q.kind === p.kind && c.open(i))).sort((a, b) => b.x - a.x)[0]; if (!l) return { x: 0, rope: 0 }; const top = STOCK + KINDS[l.kind].h + SLING, dx = l.x - c.hx, stop = l.x - c.stop, low = c.boom - top, clear = c.boom - (c.ridge(c.hx, l.x) + SLING + 0.5), rope = Math.abs(dx) > 2.2 ? Math.min(clear, low - 1) : low; return { x: Math.abs(dx) < 0.25 && Math.abs(c.tv) < 0.3 ? 0 : (stop > 0.12 && dx > 0) || (stop < -0.12 && dx < 0) ? Math.sign(dx) * Math.min(1, Math.abs(dx) * 0.8 + 0.12) : 0, rope: c.l > rope + 0.1 ? 1 : c.l < rope - 0.1 ? -1 : 0 }; }
    const k = c.kind!, i = c.places()[0]; if (i === undefined) return { x: 0, rope: 0 }; const q = c.storey.slots[i], wind = (c.gust / G) * c.l, goal = q.x - wind, dx = goal - c.tx, edge = k.w / 2 + 0.25, clear = c.boom - (Math.max(c.ridge(Math.min(c.tx, q.x, c.hx) - edge, Math.max(c.tx, q.x, c.hx) + edge), q.y) + 0.35 + k.h + SLING), foot = c.boom - (q.y + k.h + SLING);
    if (this.stage === 'look') { this.aim = this.miss * h.eye; this.stage = 'lift'; }
    if (this.stage === 'lift') { const d = Math.abs(dx); this.go = Math.max(2.6, Math.min(clear, d / carry(1))); if (c.l > this.go + 0.08) return { x: 0, rope: 1 }; if (c.l < this.go - 0.3) return { x: 0, rope: -1 }; if (Math.abs(dx) < 0.9) { this.stage = 'down'; return { x: 0, rope: 0 }; } const T = period(c.l), one = carry(c.l); this.dir = Math.sign(dx); this.far = Math.max(0, d + this.aim * this.dir - one); this.hold = T * (1 + this.miss * h.push); this.speed = Math.min(1, (ACC * this.hold) / TOP); this.stage = 'push'; this.t = 0; }
    if (this.stage === 'push') { if (this.t < this.hold) return { x: this.dir, rope: 0 }; this.stage = 'coast'; this.t = 0; }
    if (this.stage === 'coast') { if (this.t < this.far / Math.max(0.3, Math.abs(c.tv))) return { x: this.dir * this.speed, rope: 0 }; this.stage = 'rest'; this.t = 0; }
    if (this.stage === 'rest') { if (Math.abs(c.tv) > 0.02) return { x: 0, rope: 0 }; this.stage = 'down'; this.t = 0; }
    if (this.stage === 'nudge') { if (this.t < this.hold) return { x: this.dir, rope: 0 }; if (Math.abs(c.tv) > 0.02 || this.t < this.hold * 2 + 0.5 + h.slow) return { x: 0, rope: 0 }; this.stage = 'down'; this.t = 0; }
    if (this.stage === 'up') { if (c.l > clear + 0.05) return { x: 0, rope: 1 }; if (c.wide > 0.5 && this.t < 9) return { x: 0, rope: 0 }; this.stage = 'down'; this.t = 0; } if (c.l > clear + 0.1 && Math.abs(c.hx - c.tx - wind) > 0.6 && c.wide > 0.6 && Math.abs(c.om) < 0.02 && this.t > 1) { this.stage = 'up'; this.t = 0; }
    const err = dx, near = Math.abs(err) < (led ? 0.9 : 0.24); if (!near && Math.abs(err) > 3) { this.stage = 'lift'; return { x: 0, rope: 0 }; } if (!near && this.t > h.slow) { this.dir = Math.sign(err); this.hold = Math.sqrt(Math.abs(err) / ACC) * (1 + this.miss * h.push * 1.5); this.stage = 'nudge'; this.t = 0; return { x: this.dir, rope: 0 }; } if (led && this.order) { this.since += dt; const late = this.since > h.slow; if (this.order === 'left' || this.order === 'right') { if (this.since > h.slow + 1.3) this.order = 'stop'; return { x: late ? (this.order === 'left' ? -0.09 : this.order === 'right' ? 0.09 : 0) : 0, rope: late && this.since < h.slow + 0.8 ? 0.15 : 0 }; } if (this.order === 'down' && late) this.low = Math.max(-0.05, c.foot - q.y - 0.35); if (this.order === 'stop') { this.low = Math.max(-0.05, c.foot - q.y); return { x: 0, rope: 0 }; } } const hold = led ? this.low : c.wide > 0.8 ? 0.8 : 0; const want = foot - hold; return { x: 0, rope: near || led ? (c.l < want - 0.04 ? -Math.min(1, (want - c.l) * 1.6 + 0.12) : c.l > foot + 0.05 ? 0.3 : 0) : 0 };
  }
}
/** The old hand on the part: turns it, waits until it hangs still, and bolts. */
export class Rigger {
  private wait = 0; private h: Hands; constructor(h: Hands) { this.h = h; }
  rig(c: Crane, dt: number): Rig {
    const k = c.kind; if (!k) return { x: 0, hold: false }; const walk = (to: number): number => (Math.abs(to - c.p) < 0.08 ? 0 : Math.sign(to - c.p) * Math.min(1, Math.abs(to - c.p) * 4)); if (c.lock >= 0) return { x: walk(c.boltAt()), hold: Math.abs(c.p - c.boltAt()) < 0.3 };
    if (c.yaw) return { x: walk(-Math.sign(c.yaw) * (k.w / 2 - 0.1)), hold: false }; const f = c.fit(); if (f === -1) { this.wait = 0; return { x: k.turn && c.places().every((i) => Math.abs(c.storey.slots[i].x - c.hx) > 1.5) ? walk(0) : walk(c.boltAt(0)), hold: false }; } this.wait += dt; return { x: walk(c.boltAt(0)), hold: this.wait > this.h.slow };
  }
}
