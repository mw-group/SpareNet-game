// The picture of 180 × 320 cells the whole game is drawn into, and its light: a warm lamp in the room, cold water below,
// which only sees as much light as the hole lets through.
import type { Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { MID, SH, SW, TOP, UNDER, grid, mix, type Sprite } from './art';

export interface Look { x0?: number; x1?: number; y0?: number; y1?: number; /** 0 to 1: how much of it is there, as a dot pattern. */ part?: number; tint?: number; by?: number; shine?: boolean }
export interface Spark { x: number; y: number; r: number; power: number }
const STEPS = 14, WARM: number[] = [], COLD: number[] = [];
for (let i = 0; i <= STEPS; i++) { const t = i / 10; WARM.push(Math.round(256 * (0.09 + 1.0 * t)), Math.round(256 * (0.1 + 0.88 * t)), Math.round(256 * (0.17 + 0.68 * t))); COLD.push(Math.round(256 * (0.1 + 0.8 * t)), Math.round(256 * (0.14 + 0.92 * t)), Math.round(256 * (0.2 + 0.95 * t))); }

export class Screen {
  private p: Pixels; private out: Uint32Array; private lamp = new Float32Array(SW * SH); readonly a = new Uint32Array(SW * SH); private wait = 0;
  constructor(ctx: Ctx) {
    this.p = pixels(ctx, { x: 0, y: 0, width: 720, height: 1280, cols: SW, rows: SH, layer: 0, smooth: false }); this.out = new Uint32Array(this.p.data.buffer, this.p.data.byteOffset, SW * SH);
    for (let y = 0; y < UNDER; y++) for (let x = 0; x < SW; x++) { const d = Math.hypot(x - MID, (y - 36) * 0.92); this.lamp[y * SW + x] = Math.max(0, 1.12 - d / 118); }
  }
  /** Whether it is time to draw again: thirty pictures a second are enough for cells this large. */
  due(dt: number): boolean { this.wait -= dt; if (this.wait > 0) return false; this.wait = Math.max(-0.02, this.wait) + 1 / 30; return true; }
  back(s: Sprite): void { this.a.set(s.c); }
  put(s: Sprite, x: number, y: number, k: Look = {}): void {
    x = Math.round(x); y = Math.round(y); const x0 = Math.max(0, x, Math.ceil(k.x0 ?? 0)), x1 = Math.min(SW, x + s.w, Math.floor(k.x1 ?? SW)), y0 = Math.max(0, y, Math.ceil(k.y0 ?? 0)), y1 = Math.min(SH, y + s.h, Math.floor(k.y1 ?? SH)), { a } = this, part = k.part ?? 1, by = k.by ?? 0, tint = k.tint ?? 0;
    for (let j = y0; j < y1; j++) for (let i = x0, q = (j - y) * s.w + x0 - x, o = j * SW + x0; i < x1; i++, q++, o++) { const v = s.c[q]; if (!v || (part < 1 && grid(i, j) > part)) continue; a[o] = by ? mix(v & 0xffffff, tint, by) | (k.shine ? 0x3000000 : v & 0x3000000) : k.shine ? v | 0x2000000 : v; }
  }
  rect(x: number, y: number, w: number, h: number, col: number, shine = false, part = 1): void { x = Math.round(x); y = Math.round(y); const v = col | (shine ? 0x3000000 : 0x1000000); for (let j = Math.max(0, y); j < Math.min(SH, y + h); j++) for (let i = Math.max(0, x); i < Math.min(SW, x + w); i++) if (part >= 1 || grid(i, j) < part) this.a[j * SW + i] = v; }
  dot(x: number, y: number, col: number, shine = false): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < SW && y < SH) this.a[y * SW + x] = col | (shine ? 0x3000000 : 0x1000000); }
  line(x0: number, y0: number, x1: number, y1: number, col: number, shine = false): void { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))) || 1; for (let i = 0; i <= n; i++) this.dot(x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n, col, shine); }
  /** A plate with a hard edge: buttons, boards, bubbles. */
  plate(x: number, y: number, w: number, h: number, face: number, edge: number, low: number): void { this.rect(x + 1, y, w - 2, h, edge, true); this.rect(x, y + 1, w, h - 2, edge, true); this.rect(x + 1, y + 1, w - 2, h - 2, face, true); this.rect(x + 1, y + h - 4, w - 2, 3, low, true); }
  dim(part: number): void { for (let i = 0; i < this.a.length; i++) { const v = this.a[i]; this.a[i] = mix(v & 0xffffff, 0x04060d, part) | (v & 0x3000000); } }
  /** Lights everything and shows it. `lamp`: 0 to 1; `half`: half the hole in cells; `room`: what the room has without a lamp. */
  show(lamp: number, half: number, room = 0.2, sparks: Spark[] = [], lit = false): void {
    const { a, out } = this; for (let y = 0, i = 0; y < SH; y++) {
      const wet = y >= UNDER, deep = y - UNDER, T = wet || y > TOP + 6 ? COLD : WARM, spread = half + deep * 0.3, fade = Math.max(0, 1 - deep / 150);
      for (let x = 0; x < SW; x++, i++) {
        const v = a[i]; if (v & 0x2000000 || lit) { out[i] = 0xff000000 | ((v & 255) << 16) | (v & 0xff00) | ((v >> 16) & 255); continue; } let L: number;
        if (wet) { const d = Math.abs(x - MID), c = d < spread ? 1 : Math.max(0, 1 - (d - spread) / 16); L = 0.2 * fade + 0.07 + c * fade * (0.16 + 0.78 * lamp * Math.min(1, 0.35 + half / 34)); } else L = room + lamp * this.lamp[i];
        for (const s of sparks) { const d = Math.hypot(x - s.x, y - s.y) / s.r; if (d < 1) L += s.power * (1 - d) * (1 - d * 0.4); }
        let k = Math.floor(L * 10 + grid(x, y)); if (k < 0) k = 0; else if (k > STEPS) k = STEPS; k *= 3; let r = (((v >> 16) & 255) * T[k]) >> 8, g = (((v >> 8) & 255) * T[k + 1]) >> 8, b = ((v & 255) * T[k + 2]) >> 8; if (r > 255) r = 255; if (g > 255) g = 255; if (b > 255) b = 255; out[i] = 0xff000000 | (b << 16) | (g << 8) | r;
      }
    } this.p.paint();
  }
}
