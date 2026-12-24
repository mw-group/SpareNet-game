// The town on the screen. Everything in it follows from the time alone, so the morning can be drawn forwards and backwards.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PICTURES, THING, TINT } from './art';
import { clamp, pic, text } from './kit';
import { hear } from './sounds';
import { at, BOAT, type Day, LAST, type Place, walk } from './walk';

/** Where people stand, seen from the middle of the town. */
export const SPOTS: Record<Place, [number, number]> = { T: [-116, 104], K: [44, 96], P: [184, 22], W: [-190, 14], B: [-106, -56], F: [76, -80] };
const LITE = ['#ffa391', '#94c0ff', '#ffd465', '#d6b2f8', '#76e0c4'], SIDE: [number, number][] = [[-32, 6], [30, 6], [-1, -17], [-60, -10], [60, -11]], TONE: Record<Place, number> = { F: 0.75, B: 0.89, W: 1, P: 1.19, K: 1.33, T: 1.5 };
/** Fourteen places for things. */
export const SLOTS: [number, number][] = [[0, 26], [-52, 138], [136, 82], [322, -8], [250, -38], [196, -84], [0, -110], [-208, -92], [-266, -52], [-318, 10], [-244, 128], [-212, 176], [164, 198], [318, 104]];
/** People are drawn larger than the houses would allow. */
const BIG = 1.24, depth = (y: number): number => 10 + (320 - y) / 100;

export class Town {
  private ctx: Ctx; private day: Day | null; private oy: number; private folk: Actor[] = []; private blobs: Actor[] = []; private why: Actor[] = []; private shades: { a: Actor; long: number }[] = []; private dusk: Actor; private boat: Actor | null = null; private things: Actor[] = []; private puffs: Actor[] = []; private fall: Actor[] = []; private marks: Actor[] = []; private near: boolean[][] = []; private last = -1; private clock = 0; private season: number; private put: number[]; glad = new Set<number>(); evening = 0;
  constructor(ctx: Ctx, o: { season: number; day: Day | null; oy: number; put: number[]; open: boolean; boat: boolean; bare?: boolean }) {
    this.ctx = ctx; this.day = o.day; this.oy = o.oy; this.season = o.season; this.put = o.put; const w = o.season === 3 ? '_w' : '', s = o.season;
    pic(ctx, `sky${s}`, 0, 0, 0); pic(ctx, `isle${s}`, 0, o.oy, 1); for (const [n, x, y] of [[`tree${s}`, -302, 106], [`tree${s}`, 46, 262], [`pine${s}`, 122, 240], [`tree${s}`, 344, 52], [`pine${s}`, -338, 66]] as [string, number, number][]) { this.stand(n, x, y, n[0] === 't' ? 0.92 : 0.86); this.shade(x, y, 34, 0.62); }
    for (const [n, x, y, wide, long] of [['T' + w, -140, 176, 84, 2.1], [(o.open ? 'S_on' : 'S') + w, -26, 236, 96, 0.95], ['K' + w, 90, 164, 104, 1], ['h1' + w, 222, 150, 70, 0.8], ['P' + w, 262, 62, 104, 1], ['W' + w, -262, 60, 56, 0.85]] as [string, number, number, number, number][]) { this.stand(n, x, y); this.shade(x, y, wide, long); }
    this.stand('B' + w, -124, -86); this.stand('F' + w, 96, -118); if (o.boat) this.boat = this.stand('boat', 246, -196, 0.86); if (o.day?.rain) this.stand('bar', -106, -88, 0.95);
    o.day?.rounds.forEach((_, i) => { this.blobs.push(pic(ctx, 'blob', 0, 0, 3)); this.folk.push(pic(ctx, `p${i}`, 0, 0, 12, { width: 74 * BIG, height: 110 * BIG })); for (const f of ['_a', '_b', '_ok', '_back', '_backa', '_backb']) pic(ctx, `p${i}${f}`, 0, 1400, 0).kill(); this.why.push(pic(ctx, `r${i}`, 0, 0, 12, { width: PICTURES[`r${i}`].w * 0.8, height: PICTURES[`r${i}`].h * 0.8 })); this.near.push(SLOTS.map(() => false)); });
    for (let i = 0; i < 3; i++) this.puffs.push(pic(ctx, 'puff', 0, 0, 11.4)); if (o.day?.rain) for (let i = 0; i < 46; i++) this.fall.push(pic(ctx, 'drop', 0, 0, 28)); else if (s === 3 && !o.bare) for (let i = 0; i < 22; i++) this.fall.push(pic(ctx, 'flake', 0, 0, 28)); this.furnish(o.put); this.dusk = ctx.world.spawn({ x: 0, y: 0, layer: 29, shape: { kind: 'rect', width: 1500, height: 1500, color: '#d8607e' } });
  }
  /** Puts a picture with its foot on a point of the town. */
  stand(name: string, x: number, y: number, k = 1): Actor { const p = PICTURES[name], f = p.foot!; return pic(this.ctx, name, x + (p.w / 2 - f[0]) * k, this.oy + y + (f[1] - p.h / 2) * k, depth(y), k === 1 ? undefined : { width: p.w * k, height: p.h * k }); }
  private shade(x: number, y: number, wide: number, long: number): void { const a = pic(this.ctx, 'shade', x, this.oy + y, 2); a.angle = -31.4; a.scaleY = wide / 64; this.shades.push({ a, long }); }
  furnish(put: number[]): void { this.put = put; for (const a of this.things) a.kill(); this.things = put.map((slot, i) => { if (slot < 0) return this.ctx.world.spawn({ x: 0, y: 1400 }); return this.stand('t_' + THING[i], SLOTS[slot][0], SLOTS[slot][1], 0.82); }); }
  spot(p: Place): [number, number] { return [SPOTS[p][0], SPOTS[p][1] + this.oy]; }
  slot(i: number): [number, number] { return [SLOTS[i][0], SLOTS[i][1] + this.oy]; }
  head(i: number): [number, number] { return [this.folk[i].x, this.folk[i].y + 84]; }

  /** The ways of the chosen people as dots; with `steps` the minutes are written on the ground. */
  ways(who: number[], late: number[], steps: boolean): void {
    for (const a of this.marks) a.kill(); this.marks = []; const d = this.day; if (!d) return; const notes: Partial<Record<Place, number>> = {};
    who.forEach((i, q) => { const r = d.rounds[i], off = q ? 7 : 0; r.forEach((p, k) => { const n = r[(k + 1) % r.length]; if (r.indexOf(p) === k) { const ring = pic(this.ctx, 'spot', SPOTS[p][0], this.oy + SPOTS[p][1] - 2, 3.5, { width: 120 + q * 22, height: 62 + q * 12 }); ring.alpha = 0.9; this.marks.push(ring); } if (n === p) return; const [x, y] = SPOTS[p], [X, Y] = SPOTS[n], len = Math.hypot(X - x, Y - y), m = Math.floor((len - 90) / 22); for (let j = 0; j <= m; j++) { const f = (45 + j * 22) / len; const a = this.ctx.world.spawn({ x: x + (X - x) * f + off, y: this.oy + y + (Y - y) * f - off, layer: 3.4, shape: { kind: 'circle', radius: 5.5, color: TINT[i] } }); a.scaleY = 0.62; this.marks.push(a); } });
      if (steps) for (const p of new Set(r)) { const l: number[] = []; for (let m = 0; m <= LAST; m++) if (at(r, late[i], m) === p) l.push(m); const row = notes[p] ?? 0; notes[p] = row + 1; if (!l.length) continue; const words = l.join('·'), x = clamp(SPOTS[p][0], -270, 270), y = this.oy + SPOTS[p][1] - 37 - row * 30, w = Math.max(44, words.length * 12.5 + 28), b = pic(this.ctx, 'plate', x, y, 26, { width: w, height: 31 }); this.marks.push(b, text(this.ctx, x, y + 1, words, 24, 26.2, { font: 'num', color: LITE[i] })); } });
  }
  /** Draws the moment t. sound: notes when somebody arrives. */
  show(t: number, late: number[], dt: number, sound = false): void {
    this.clock += dt; const d = this.day, k = clamp(t / LAST, 0, 1), up = this.oy; for (const s of this.shades) s.a.scaleX = s.long * (1.5 - k * 0.95); this.dusk.alpha = Math.max(this.evening * 0.42, 0.2 * clamp(1 - t / 6, 0, 1));
    this.puffs.forEach((p, i) => { const q = (this.clock * 0.16 + i / 3) % 1; p.x = 52 + q * 34; p.y = up + 284 + q * 66; p.scaleX = p.scaleY = 0.45 + q * 0.7; p.alpha = Math.min(1, q * 5) * (1 - q) * 0.9; });
    this.fall.forEach((f, i) => { const rain = !!d?.rain, q = (this.clock * (rain ? 0.9 : 0.09) + i * 0.6180339) % 1; f.x = -360 + ((i * 137.5) % 720) + (rain ? -q * 30 : Math.sin(this.clock * 0.7 + i) * 16); f.y = up + 420 - q * 700; f.alpha = Math.min(1, q * 6, (1 - q) * 6) * 0.75; });
    if (this.boat) { const near = BOAT.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a)), g = t - near, q = Math.max(0, Math.abs(g) - 0.3); this.boat.x = 246 + 4 + q * 95; this.boat.y = up - 196 + (128 - 85) * 0.86 + q * 30 + Math.sin(this.clock * 1.6) * 2; this.boat.alpha = clamp(1.5 - q * 1.25, 0, 1); }
    if (!d) return; const m = Math.floor(t + 0.2);
    this.folk.forEach((a, i) => { const w = walk(d.rounds[i], late[i], t), [x0, y0] = SPOTS[w.a], [x1, y1] = SPOTS[w.b], x = x0 + (x1 - x0) * w.k + SIDE[i][0], y = y0 + (y1 - y0) * w.k + SIDE[i][1], go = w.k > 0.02 && w.k < 0.98, back = go && y1 - y0 > 40 && y1 - y0 > Math.abs(x1 - x0) * 0.35, far = Math.hypot(x1 - x0, y1 - y0), foot = Math.floor((w.k * far) / 15) % 4; a.x = x; a.y = up + y + 47 * BIG + (go && foot % 2 ? 2.5 : 0); a.layer = depth(y) + 0.02; a.scaleX = go && x1 < x0 ? -1 : 1;
      a.setImage(this.glad.has(i) && !go ? `p${i}_ok` : `p${i}${back ? '_back' : ''}${go ? (back ? ['a', '', 'b', ''] : ['_a', '', '_b', ''])[foot] : ''}`); const b = this.blobs[i]; b.x = x; b.y = up + y; const c = this.why[i]; c.visible = late[i] > 0 && t < late[i]; if (c.visible) { c.x = x + (i === 3 || i === 0 ? -46 : 46); c.y = up + y + 8; c.layer = depth(y) + 0.04; }
      if (sound) this.put.forEach((slot, q) => { if (slot < 0) return; const close = Math.hypot(SLOTS[slot][0] - x, SLOTS[slot][1] - y) < 62; if (close && !this.near[i][slot]) { const th = this.things[q]; void th.tween({ angle: 5 }, 0.16, 'out').then(() => th.tween({ angle: 0 }, 0.3, 'back')); } this.near[i][slot] = close; }); });
    if (sound && m !== this.last && m >= 0 && m <= LAST) d.rounds.forEach((r, i) => { const p = at(r, late[i], m); if (m > 0 && p === at(r, late[i], m - 1)) return; hear(this.ctx, 'note', 0.22, TONE[p]); }); this.last = m;
  }
  tone(p: Place): number { return TONE[p]; }
}
