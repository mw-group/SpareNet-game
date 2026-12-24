// What the yard looks like: the sheet that really bends, the four who hold it, baskets, everything that rolls.
import type { Actor, Ctx } from '../../../engine/api/core';
import { type Pixels, pixels } from '../../../engine/api/pixels';
import { ready } from './art';
import { pic } from './kit';
import { type Ball, gust, height, slope, type Who, type Yard } from './rules';

/** From a place on the sheet to the screen. */
export const at = (h: number[], x: number, y: number): [number, number] => [x * 336 * (1 - 0.09 * y), -26 + y * 184 + height(h, x, y) * 100];
export const STAND: [number, number][] = [[-508, -186], [508, -186], [446, 178], [-446, 178]];
export const BASKET: [number, number][] = [[-400, -272], [400, -272], [356, 112], [-356, 112]];

// ───────── The sheet ─────────

const W = 384, H = 264, WIDE = 768, TALL = 528, MID = 10;
/** Folds that run out from a corner that is pulled up; made once. */
const FOLDS = Array.from({ length: 4 }, (_, c) => Float32Array.from({ length: 64 * 64 }, (_q, i) => { const u = ((i % 64) / 63) * 2 - 1, v = (Math.floor(i / 64) / 63) * 2 - 1, a = (c === 0 || c === 3 ? -1 : 1), b = c < 2 ? -1 : 1, x = 1 - u * a, y = 1 - v * b, r = Math.hypot(x, y); return Math.sin(Math.atan2(y, x) * 15 + r * 1.3) * Math.max(0, 1 - r / 1.9) * Math.min(1, r * 3) * 0.1; }));
export class Sheet {
  private data = new Uint8ClampedArray(W * H * 4); private cloth: Pixels; private odd = false;
  constructor(ctx: Ctx, layer = 8, private look: { hole: number; hem: number; patch: number; wet: boolean } = { hole: 0, hem: 0, patch: 0, wet: false }) { this.cloth = pixels(ctx, { x: 0, y: MID, width: WIDE, height: TALL, cols: W, rows: H, layer, smooth: true }); this.draw([0, 0, 0, 0], []); }
  /** Every second picture is enough: a hand needs a third of a second. */
  step(h: number[], balls: { x: number; y: number; age: number }[]): void { this.odd = !this.odd; if (this.odd) this.draw(h, balls); }
  private draw(h: number[], balls: { x: number; y: number; age: number }[]): void {
    const { data } = this, { hole, hem, patch, wet } = this.look, px = new Uint32Array(data.buffer); px.fill(0); const n = 190, kx = WIDE / W, ky = TALL / H, spots = balls.filter((b) => b.age > 0.1).map((b) => [b.x, b.y]); const cols = [[250, 250, 248], [178, 206, 236], [92, 142, 202]], mark = [[226, 68, 58], [242, 177, 44], [122, 79, 160]][patch % 3];
    for (let i = 0; i < W; i++) {
      const X = (i + 0.5) * kx - WIDE / 2; let last = -1;
      for (let j = n; j >= 0; j--) {
        const v = (j / n) * 2 - 1, u = X / (336 * (1 - 0.09 * v)); if (u < -1 || u > 1) continue; const z = height(h, u, v), y = -26 + v * 184 + z * 100, row = Math.min(H - 1, Math.floor((MID + TALL / 2 - y) / ky)); if (row <= last) continue;
        const r2 = u * u + v * v; if (hole && r2 < hole * hole) { last = row; continue; }
        const [gx, gy] = slope(h, u, v), a = Math.floor((u + 1) * 5.5) & 1, b = Math.floor((v + 1) * 5.5) & 1; let c = cols[a + b]; const edge = Math.max(Math.abs(u), Math.abs(v)); if (edge > 0.955) c = cols[2]; if (hem && r2 < hem * hem) c = (Math.floor(u * 26) + Math.floor(v * 26)) & 1 ? mark : [255, 240, 220]; else if (hole && r2 < (hole + 0.035) ** 2) c = [150, 176, 210];
        const f = (Math.floor(((v + 1) / 2) * 63) * 64 + Math.floor(((u + 1) / 2) * 63)) | 0, fold = FOLDS[0][f] * h[0] + FOLDS[1][f] * h[1] + FOLDS[2][f] * h[2] + FOLDS[3][f] * h[3]; let s = 0.88 + z * 0.17 - gy * 0.42 + gx * 0.3 + fold; if (wet) s = s * 0.86 + (Math.sin(u * 9 + v * 6 + z * 14) > 0.93 ? 0.16 : 0);
        for (const q of spots) { const e = (u - q[0]) ** 2 * 1.1 + (v - q[1]) ** 2 * 2.4; if (e < 0.03) s *= 0.6 + e * 13; }
        const from = last < 0 ? row : last + 1; for (let k = Math.max(from, 0); k <= row; k++) { const o = (k * W + i) * 4; data[o] = c[0] * s; data[o + 1] = c[1] * s; data[o + 2] = c[2] * s * (wet ? 1.06 : 1); data[o + 3] = last < 0 ? 255 * (row + 1 - (MID + TALL / 2 - y) / ky) : 255; } last = row;
        if (j === 0 || (v < -0.99)) { const low = (MID + TALL / 2 - y) / ky + 4.5; for (let k = row + 1; k < Math.min(H, low); k++) { const o = (k * W + i) * 4; data[o] = 62; data[o + 1] = 98; data[o + 2] = 150; data[o + 3] = 255 * Math.min(1, low - k); } }
      }
    }
    this.cloth.data.set(data); this.cloth.paint();
  }
}

// ───────── The four ─────────

export type Figure = Who | 'kid';
export class Holder {
  readonly body: Actor; private arms: Actor[]; private glad = 0; private name: string; private pose = ''; private base: [number, number]; private hop = 0;
  constructor(ctx: Ctx, readonly i: number, who: Figure) {
    this.name = `${who === 'good' || who === 'plain' || who === 'raw' ? 'kid' : who}_${i}`; ready(ctx, [this.name, this.name + '_glad']); this.base = STAND[i]; const near = i < 2; pic(ctx, 'spot', this.base[0], this.base[1] - 106, near ? 13 : 2.5, { width: 170, height: 54 }); this.body = pic(ctx, this.name, this.base[0], this.base[1], near ? 14 : 3); this.arms = [0, 1].map(() => pic(ctx, 'arm_' + i, 0, 0, near ? 14.4 : 9));
  }
  cheer(): void { this.glad = 1.1; this.hop = 0.3; }
  step(h: number[], dt: number, still = 1): void {
    this.glad -= dt; this.hop -= dt; const lift = h[this.i], side = this.i === 0 || this.i === 3 ? 1 : -1, y = this.base[1] + lift * 14 + (this.hop > 0 ? Math.sin((this.hop / 0.3) * Math.PI) * 12 : 0), pose = this.glad > 0 ? this.name + '_glad' : this.name; if (pose !== this.pose) { this.pose = pose; this.body.setImage(pose); }
    this.body.y = y; this.body.angle = -side * lift * 5 * still; const [cx, cy] = at(h, side === 1 ? -1 : 1, this.i < 2 ? -1 : 1);
    this.arms.forEach((a, k) => { const sx = this.base[0] + side * (k ? 40 : 14), sy = y + (k ? 2 : -10), tx = cx + side * (k ? 6 : -8), ty = cy + (k ? 4 : -8), d = Math.hypot(tx - sx, ty - sy); a.x = (sx + tx) / 2; a.y = (sy + ty) / 2; a.angle = (Math.atan2(ty - sy, tx - sx) * 180) / Math.PI; a.scaleX = d / 96; });
  }
}

// ───────── The yard with everything in it ─────────

export interface Snap { h: number[]; balls: { id: number; name: string; x: number; y: number; a: number }[] }
export class YardView {
  readonly sheet: Sheet; readonly holders: Holder[]; private things = new Map<number, { a: Actor; spin: number; px: number }>(); private wind: Actor[] = []; private rain: Actor[] = []; private clock = 0;
  readonly baskets: Actor[][];
  constructor(private ctx: Ctx, who: Figure[], mood: number, look: { hole: number; hem: number; patch: number; wet: boolean }, big = 0, windy = false) {
    pic(ctx, 'yard' + mood, 0, 0, 0); pic(ctx, 'shade', 0, -40, 1); this.baskets = BASKET.map(([x, y], i) => { const z = 1 + big * 0.1, size = { width: 164 * z, height: 130 * z }; return [pic(ctx, 'basket_back_' + i, x, y, i < 2 ? 15 : 4, size), pic(ctx, 'basket_' + i, x, y, i < 2 ? 16 : 5, size)]; }); this.sheet = new Sheet(ctx, 8, look); this.holders = who.map((w, i) => new Holder(ctx, i, w)); if (windy) for (let i = 0; i < 6; i++) this.wind.push(pic(ctx, i % 2 ? 'leaf' : 'gustl', -640 + i * 230, -240 + ((i * 173) % 470), 18));
  }
  private thing(id: number, name: string): { a: Actor; spin: number; px: number } { let t = this.things.get(id); if (!t) { t = { a: pic(this.ctx, name, 0, 700, 10), spin: 0, px: 0 }; this.things.set(id, t); } return t; }
  take(id: number): Actor | null { const t = this.things.get(id); if (!t) return null; this.things.delete(id); return t.a; }
  private lay(t: { a: Actor }, h: number[], x: number, y: number, drop: number): void { const [X, Y] = at(h, x, y); t.a.x = X; t.a.y = Y + 26 + drop; t.a.layer = 11 - y * 0.5; t.a.scaleX = t.a.scaleY = 1 - y * 0.07; }
  step(y: Yard, dt: number): void {
    this.clock += dt; this.sheet.step(y.h, y.balls); for (const p of this.holders) p.step(y.h, dt);
    for (const b of y.balls) { const t = this.thing(b.id, `${b.thing}_${b.color}`); t.spin -= b.vx * dt * (b.thing === 'yarn' ? 260 : b.thing === 'sock' || b.thing === 'pillow' ? 110 : 0); this.lay(t, y.h, b.x, b.y, b.age < 0.35 ? (0.35 - b.age) * 1300 : 0); t.a.angle = b.thing === 'pot' ? b.tilt * 60 : b.thing === 'cat' ? -b.vx * 10 : b.thing === 'soap' ? -b.vx * 8 : t.spin; t.a.scaleY *= b.sits ? 0.94 : 1; }
    const g = gust(y); this.wind.forEach((a, i) => { a.x += g * (330 + i * 40) * dt; if (a.x > 700) a.x -= 1400; if (a.x < -700) a.x += 1400; a.alpha = Math.min(0.9, Math.abs(g) * 1.2); if (i % 2) { a.angle -= g * 200 * dt; a.y += Math.sin(this.clock * 3 + i) * 20 * dt; } else a.scaleX = g < 0 ? -1 : 1; });
    this.weather(y.t > y.time - 10 && y.mode !== 'line' ? Math.min(1, (y.t - y.time + 10) / 9) : 0, dt);
  }
  /** Drops at the edge of the yard at first, then everywhere. */
  private weather(k: number, dt: number): void { if (!k) return; const n = Math.floor(k * 40); while (this.rain.length < n) this.rain.push(pic(this.ctx, 'drop', (Math.random() < 0.5 ? -1 : 1) * (640 - Math.random() * 500 * k), Math.random() * 720 - 360, 19)); for (const a of this.rain) { a.y -= 700 * dt; if (a.y < -370) { a.y += 740; a.x = (Math.random() < 0.5 ? -1 : 1) * (640 - Math.random() * 640 * k); } } }
  snap(y: Yard): Snap { return { h: [...y.h], balls: y.balls.filter((b: Ball) => b.age > 0.35).map((b) => ({ id: b.id, name: `${b.thing}_${b.color}`, x: b.x, y: b.y, a: this.things.get(b.id)?.a.angle ?? 0 })) }; }
  /** Shows a moment that is over once more. */
  again(s: Snap, dt: number): void { this.sheet.step(s.h, s.balls.map((b) => ({ ...b, age: 1 }))); for (const p of this.holders) p.step(s.h, dt); for (const [id, t] of this.things) if (!s.balls.some((b) => b.id === id)) { t.a.kill(); this.things.delete(id); } for (const b of s.balls) { const t = this.thing(b.id, b.name); this.lay(t, s.h, b.x, b.y, 0); t.a.angle = b.a; } }
  clear(): void { for (const t of this.things.values()) t.a.kill(); this.things.clear(); for (const a of this.rain) a.kill(); this.rain = []; }
}
