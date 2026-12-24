// The road seen from the side. It knows where everything is drawn; what happens is decided in play.ts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ART, BESIDE, deep, prepare, SLAB, type Light } from './art';
import { hash } from './brush';
import type { Driver } from './lines';
import type { Land } from './roads';
import { Track } from './truck';

/** Points for a metre along the road, and for a metre of height: hills are drawn three times as steep, or nobody would see them. */
export const PX = 5, UP = 15;
const BASE = -120, EYE = -150, LANE = 33, GH = ART['ground-field-day'].h;
interface Thing { m: number; actors: Actor[] }
interface Puff { a: Actor; m: number; y: number; age: number }
export interface Shown { x: number; v: number; on: boolean }
export class View {
  /** Metres at the truck's place on the screen; before the start one may look elsewhere. */
  at = 0;
  private ctx: Ctx;
  private track: Track;
  private land: Land;
  private light: Light;
  private far: Actor[] = [];
  private mid: Actor[] = [];
  private slabs: Actor[] = [];
  private things = new Map<string, Thing>();
  private puffs: Puff[] = [];
  private cars: { body: Actor; wheels: Actor[]; ghost: boolean }[] = [];
  private flakes: Actor[] = [];
  private gusts: Actor[] = [];
  private marks: { m: number; who: Driver }[];
  private stones: { m: number; day: string }[];
  private puffWait = 0;
  private t = 0;
  constructor(ctx: Ctx, track: Track, land: Land, light: Light, truck: string, ghosts: Driver[], marks: { m: number; who: Driver }[] = [], stones: { m: number; day: string }[] = []) {
    this.ctx = ctx; this.track = track; this.land = land; this.light = light; this.marks = marks; this.stones = stones; const k = `${land}-${light}`, w = ctx.world, hill = track.road.zones;
    prepare(ctx, [`sky-${light}`, `far-${k}`, `mid-${k}`, `ground-${k}`, `tuft0-${k}`, `tuft1-${k}`, ...new Set(BESIDE[land]).values()].map((n) => (n in ART ? n : `${n}-${light}`))); prepare(ctx, [`school-${light}`, `stall-${light}`, `rail-${light}`, 'limit', 'limit-end', 'sock', 'flag', 'wheel', 'puff', 'flake', 'stone', truck, ...ghosts.map((g) => `truck-${g}`), ...marks.map((m) => `mark-${m.who}`)]); void hill;
    w.spawn({ x: 0, y: 0, image: `sky-${light}`, layer: -40 }); for (let i = 0; i < 2; i++) { this.far.push(w.spawn({ x: 0, y: 0, image: `far-${k}`, layer: -38 })); this.mid.push(w.spawn({ x: 0, y: 0, image: `mid-${k}`, layer: -36 })); }
    w.spawn({ x: 0, y: -460, shape: { kind: 'rect', width: 1400, height: 440, color: deep(land, light) }, layer: -37 });
    for (let i = 0; i < Math.ceil(1280 / SLAB) + 3; i++) this.slabs.push(w.spawn({ x: 0, y: 0, image: `ground-${k}`, layer: -20 }));
    for (const g of ghosts) this.car(`truck-${g}`, -12, true); this.car(truck, 0, false);
    for (let i = 0; i < 16; i++) { const a = w.spawn({ x: 0, y: 0, image: 'puff', layer: 1 }); a.alpha = 0; this.puffs.push({ a, m: 0, y: 0, age: 9 }); }
    if (land === 'snow') for (let i = 0; i < 46; i++) { const a = w.spawn({ x: (hash(i, 1) - 0.5) * 1300, y: (hash(i, 2) - 0.5) * 740, image: 'flake', layer: i % 3 ? -30 : 8 }); a.scaleX = a.scaleY = 0.45 + hash(i, 3) * 0.7; this.flakes.push(a); }
    for (let i = 0; i < 9; i++) { const a = w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 90 + hash(i, 4) * 120, height: 2.5, color: '#ffffff', radius: 1 }, layer: 9 }); a.alpha = 0; a.x = (hash(i, 5) - 0.5) * 1400; a.y = -60 + hash(i, 6) * 300; this.gusts.push(a); }
  }
  private car(image: string, up: number, ghost: boolean): void { const l = (ghost ? -8 : 2), w = this.ctx.world, body = w.spawn({ x: 0, y: 0, image, layer: l }), wheels = [0, 1].map(() => w.spawn({ x: 0, y: 0, image: 'wheel', layer: l + 0.5 })); if (ghost) for (const a of [body, ...wheels]) a.alpha = 0.5; void up; this.cars.push({ body, wheels, ghost }); }
  /** The height that the picture follows: a mean over the land around, so that hills are seen to rise and nothing jumps. */
  private level(m: number): number { let s = 0, c = 0; for (let q = -50; q <= 170; q += 10) { s += this.track.height(m + q); c++; } return s / c; }
  private lift = 0;
  sx(m: number): number { return EYE + (m - this.at) * PX; }
  sy(m: number): number { return BASE + (this.track.height(m) - this.lift) * UP; }
  tilt(m: number): number { return Math.atan2(this.track.slope(m) * UP, PX); }
  /** Puts something beside the road: `above` points over the asphalt. */
  private put(key: string, m: number, image: string, above: number, layer: number, size = 1, flip = false): Thing { let t = this.things.get(key); if (!t) { const p = ART[image], a = this.ctx.world.spawn({ x: 0, y: 0, image, layer }); a.scaleX = size * (flip ? -1 : 1); a.scaleY = size; t = { m, actors: [a] }; this.things.set(key, t); (a as unknown as { up: number }).up = above + (p.h * size) / 2; } return t; }
  private beside(): void {
    const { land, light, track } = this, from = this.at + (-640 - EYE - 260) / PX, to = this.at + (640 - EYE + 260) / PX, kinds = BESIDE[land], seen = new Set<string>(), on = (key: string, m: number, ...r: [string, number, number, number?, boolean?]): void => { if (m < from || m > to) return; seen.add(key); this.put(key, m, ...r); };
    for (let i = Math.floor(from / 26); i <= Math.ceil(to / 26); i++) { const m = i * 26 + hash(i, 11) * 16, k = kinds[Math.floor(hash(i, 12) * kinds.length)], z = track.road.zones.find((q) => m > q.from - 20 && m < q.to + 20), school = land === 'town' && z && z.limit === 30; if (hash(i, 13) < (land === 'city' ? 0.9 : 0.62)) on(`p${i}`, m, `${k}-${light}`, 20 + hash(i, 15) * 10, -28 + hash(i, 14), (k === 'tower' ? 1.1 : 0.86) + hash(i, 16) * 0.3); void school; }
    for (let i = Math.floor(from / 17); i <= Math.ceil(to / 17); i++) on(`g${i}`, i * 17 + hash(i, 21) * 12, `tuft${hash(i, 22) > 0.6 ? 1 : 0}-${land}-${light}`, -60 - hash(i, 23) * 130, 5, 0.9 + hash(i, 24) * 0.5, hash(i, 25) > 0.5);
    track.road.zones.forEach((z, i) => { const mid = (z.from + z.to) / 2; if (z.limit === 30) { if (land === 'town' && i % 2 === 0 && track.road.need === 385) on(`s${i}`, mid, `school-${light}`, 22, -26.5, 1.15); else for (let q = 0; q < 5; q++) on(`m${i}-${q}`, z.from + 40 + q * 62, `stall-${light}`, 22, -26.5 + q * 0.01, 0.95); } else if (z.to - z.from < 600 && land !== 'town') for (let q = 0; q < 8; q++) on(`r${i}-${q}`, z.from + 90 + q * 35.6, `rail-${light}`, 12, -19, 1); on(`l${i}`, z.from, 'limit', 14, -7, 1.15); const t = this.things.get(`l${i}`); if (t && t.actors.length === 1) { const a = this.ctx.world.spawn({ x: 0, y: 0, text: { text: String(z.limit), size: 34, font: 'text', color: '#16262e' }, layer: -6.5 }); (a as unknown as { up: number }).up = 14 + 113 * 1.15; t.actors.push(a); } if (!track.road.zones.some((o) => o.from === z.to)) on(`e${i}`, z.to, 'limit-end', 14, -7); });
    track.road.winds.forEach((q, i) => on(`w${i}`, q.from + 60, 'sock', 16, -12, 1.2, q.v > 0)); if (track.road.time) on('flag', track.len, 'flag', 10, -6); this.marks.forEach((q, i) => on(`k${i}`, q.m, `mark-${q.who}`, -28, 4, 1.15)); this.stones.forEach((q, i) => { on(`t${i}`, q.m, 'stone', -30, 4, 1.1); const t = this.things.get(`t${i}`); if (t && t.actors.length === 1) { const a = this.ctx.world.spawn({ x: 0, y: 0, text: { text: `${q.day}\n${(q.m / 1000).toFixed(1)}`, size: 21, font: 'text', color: '#28343a', align: 'center' }, layer: 4.5 }); (a as unknown as { up: number }).up = 4; t.actors.push(a); } });
    for (const [k, t] of this.things) if (!seen.has(k)) { for (const a of t.actors) a.kill(); this.things.delete(k); } else for (const a of t.actors) { a.x = this.sx(t.m); a.y = this.sy(t.m) + (a as unknown as { up: number }).up; }
  }
  /** `list`: the ghosts first, the player's truck last. */
  update(dt: number, list: Shown[], wind = 0): void {
    const { ctx } = this; this.t += dt; this.lift = this.level(this.at); const x = this.at * PX;
    this.far.forEach((a, i) => { a.x = i * 1600 + 160 - ((((x * 0.03) % 1600) + 1600) % 1600); a.y = -5 - this.lift * 0.5; }); this.mid.forEach((a, i) => { a.x = i * 1600 + 160 - ((((x * 0.12) % 1600) + 1600) % 1600); a.y = -110 - this.lift * 0.9; });
    const step = SLAB / PX, first = Math.floor((this.at + (-640 - EYE) / PX) / step) - 1; this.slabs.forEach((a, i) => { const m = (first + i + 0.5) * step, r = this.tilt(m), d = GH / 2 - LANE; a.x = this.sx(m) + Math.sin(r) * d; a.y = this.sy(m) - Math.cos(r) * d; a.angle = (r * 180) / Math.PI; });
    this.beside();
    list.forEach((s, i) => { const c = this.cars[i], up = c.ghost ? 11 : 0, k = c.ghost ? 0.9 : 1, y0 = this.sy(s.x - 9) + up, y1 = this.sy(s.x + 9) + up, r = Math.atan2(y1 - y0, 18 * PX), X = this.sx(s.x), Y = (y0 + y1) / 2, set = (a: Actor, dx: number, dy: number): void => { a.x = X + (Math.cos(r) * dx - Math.sin(r) * dy) * k; a.y = Y + (Math.sin(r) * dx + Math.cos(r) * dy) * k; }; c.body.scaleX = c.body.scaleY = k; set(c.body, 0, 64); c.body.angle = (r * 180) / Math.PI; c.wheels.forEach((w, j) => { w.scaleX = w.scaleY = k; set(w, j ? 72 : -74, 22); w.angle = -((s.x * PX) / 22) * 57.3; }); });
    // A thin smoke only while it burns: who cannot see the button still knows.
    const me = list[list.length - 1]; this.puffWait -= dt; if (me.on && this.puffWait <= 0) { this.puffWait = 0.075; const p = this.puffs.reduce((q, o) => (o.age > q.age ? o : q)); p.age = 0; p.m = me.x - 118 / PX; p.y = this.sy(p.m) - (BASE - this.lift * UP) + 26; }
    for (const p of this.puffs) { p.age += dt; const u = p.age / 1.1; p.a.alpha = u < 1 ? 0.75 * (1 - u) : 0; if (u < 1) { p.a.x = this.sx(p.m) - u * 14; p.a.y = BASE - this.lift * UP + p.y + u * 46; p.a.scaleX = p.a.scaleY = 0.35 + u * 1.1; } }
    for (const [i, a] of this.flakes.entries()) { a.y -= (34 + hash(i, 7) * 40) * dt; a.x -= (me.v * 9 + 12) * dt * (0.6 + hash(i, 8) * 0.5); if (a.y < -370) a.y += 740; if (a.x < -660) a.x += 1320; }
    for (const [i, a] of this.gusts.entries()) { const go = Math.abs(wind); a.alpha += ((go ? 0.34 : 0) - a.alpha) * Math.min(1, dt * 2); a.x -= Math.sign(wind || 1) * (300 + hash(i, 9) * 240) * dt; if (a.x < -760) a.x += 1500; if (a.x > 760) a.x -= 1500; } void ctx;
  }
}
