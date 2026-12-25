// The hall on the screen: the ice as a print of two inks, the people, the machine, lamps and puddle. It only looks at the rink.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { CH, CW, DIRS, PAL, prepare } from './art';
import { brushOf, F, GH, GW, H, inside, tankOf, W, type Person, type Rink, type Zone } from './rink';

export const CY = -46;
export const sx = (x: number): number => (x - W / 2) * CW, sy = (y: number): number => CY - (y - H / 2) * CH;
const COLS = 400, ROWS = 171, S = 0.8;
const rgb = (c: string): [number, number, number] => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
interface Body { p: Person; a: Actor; dress: string; face: Actor | null; faceT: number; mood: number; step: number; image: string; wait: number }

export class View {
  private ctx: Ctx; private r: Rink; private ice: Pixels; private bodies: Body[] = []; private car: Actor; private edge: Actor[] = []; private shade: Actor; private th = new Float32Array(COLS * ROWS); private streak = new Uint8Array(COLS * ROWS); private code = new Uint8Array(COLS * ROWS); private ink = rgb('#2f62b0'); private zone: Zone | null = null; private spark = 0; private sparks: Actor[] = []; private at = 0; private t = 0; private shape: ((x: number, y: number) => boolean) | null; private guests = 0; leaving = -1; old = false; private halt = 0; private glow: Actor;
  /** How somebody on the ice hears it now: 0 all rough, 1 all smooth. */
  glide = 0;
  constructor(ctx: Ctx, r: Rink, shape: ((x: number, y: number) => boolean) | null = null) {
    this.ctx = ctx; this.r = r; this.shape = shape; prepare(ctx, ['hall', 'garage', 'smile', 'flat', 'sad', 'star', ...Array.from({ length: DIRS }, (_, i) => `car-${i}`)]); ctx.world.spawn({ x: 0, y: 0, image: 'hall', layer: -20 }); this.ice = pixels(ctx, { x: 0, y: CY, width: W * CW, height: H * CH, cols: COLS, rows: ROWS, layer: -10, smooth: true });
    this.glow = ctx.world.spawn({ x: -588, y: CY - 2, shape: { kind: 'circle', radius: 78, color: PAL.sun }, layer: -6 }); this.glow.alpha = 0; ctx.world.spawn({ x: -588, y: CY + 6, image: 'garage', size: { width: 112, height: 122 }, layer: -5 }); if (r.ev.cake) { prepare(ctx, ['cake']); ctx.world.spawn({ x: 0, y: CY + 38, image: 'cake', size: { width: 196, height: 184 }, layer: 10 + H / 2 + 1.2 }); }
    for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) { const k = j * COLS + i, u = (i + j) * 0.72, v = (i - j) * 0.72; this.th[k] = 0.5 + 0.25 * (Math.cos(u) + Math.cos(v)); let s = 0; for (let l = 0; l < 5; l++) { const c = 32 + l * 84 + (j - ROWS / 2) * -0.06, w = 7 + 5 * Math.sin(j * 0.045 + l * 2.1), d = Math.abs(i - c); if (d < w) s = 2; else if (d < w + 9 && d > w + 5) s = 1; } this.streak[k] = s; }
    for (let i = 0; i < 2; i++) { const a = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 58, height: 3, color: PAL.sun, radius: 1.5 }, layer: 9 }); a.alpha = 0.8; this.edge.push(a); }
    this.car = ctx.world.spawn({ x: 0, y: 0, image: 'car-0', layer: 16 }); this.shade = ctx.world.spawn({ x: 0, y: CY, shape: { kind: 'rect', width: (W * CW) / 2, height: H * CH, color: '#0c1c2e' }, layer: 30 }); this.shade.alpha = 0; if (shape) this.lines(); this.paint(); this.update(0);
  }
  /** Chalks the line of the zone, or the dots of the shape, onto the ice. */
  private lines(): void {
    const { code, zone, shape } = this; code.fill(0); const has = shape ? (x: number, y: number): boolean => shape(x - W / 2, y - H / 2) : zone ? (x: number, y: number): boolean => inside(zone, x, y) : null; if (!has) return; if (!shape) this.ink = rgb(zone!.call === 'blue' ? '#2458b4' : '#e2492f'); else this.ink = rgb('#e2492f'); const m = new Uint8Array(COLS * ROWS); for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) m[j * COLS + i] = has(((i + 0.5) / COLS) * W, ((j + 0.5) / ROWS) * H) ? 1 : 0;
    for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) { const k = j * COLS + i, me = m[k]; let near = 9; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) { const X = i + a, Y = j + b, o = X < 0 || Y < 0 || X >= COLS || Y >= ROWS ? 0 : m[Y * COLS + X]; if (o !== me) near = Math.min(near, Math.hypot(a, b)); } if (shape && ((i + j) >> 3) & 1 && near < 9) near = 9; code[k] = near <= 1.6 ? 2 : near <= 2.6 ? 3 : me ? 1 : 0; }
  }
  private paint(): void {
    const { r, th, streak, code, ink } = this, d = this.ice.data, ice = r.ice, R = 30, wet0 = (r.pool / W) * COLS, wet1 = ((r.pool + 2) / W) * COLS; let k = 0;
    for (let j = 0; j < ROWS; j++) {
      const gy = Math.max(0, Math.min(GH - 1.001, ((j + 0.5) / ROWS) * GH - 0.5)), j0 = Math.floor(gy), fy = gy - j0; for (let i = 0; i < COLS; i++, k++) {
        const o = k * 4, cx = i < R ? R - i : i >= COLS - R ? i - (COLS - R - 1) : 0, cy = j < R ? R - j : j >= ROWS - R ? j - (ROWS - R - 1) : 0; if (cx && cy && cx * cx + cy * cy > R * R) { d[o] = 251; d[o + 1] = 247; d[o + 2] = 234; d[o + 3] = 0; continue; }
        const gx = Math.max(0, Math.min(GW - 1.001, ((i + 0.5) / COLS) * GW - 0.5)), i0 = Math.floor(gx), fx = gx - i0, q = j0 * GW + i0, v = (ice[q] * (1 - fx) + ice[q + 1] * fx) * (1 - fy) + (ice[q + GW] * (1 - fx) + ice[q + GW + 1] * fx) * fy;
        let a = ((v * 1.3 - 0.16) - th[k]) * 4 + 0.5; a = a < 0 ? 0 : a > 1 ? 1 : a; const st = streak[k], s = st === 2 ? 0.62 : st === 1 ? 0.4 : 0; let g = (0.2 - th[k] + (1 - v) * 0.12) * 4; g = g < 0 ? 0 : g > 1 ? 1 : g;
        let cr = 247 - g * 50, cg = 242 - g * 32, cb = 228 - g * 22; cr += (24 + s * 200 - cr) * a; cg += (112 + s * 120 - cg) * a; cb += (128 + s * 84 - cb) * a;
        if (i >= wet0 && i < wet1) { const w = Math.sin(j * 0.32 + Math.sin(i * 0.3) * 1.6 + this.t * 0.8) > 0.82 ? 60 : 0; cr = 120 + w; cg = 196 + w * 0.7; cb = 214 + w * 0.5; }
        const c = code[k]; if (c === 2) { cr = ink[0]; cg = ink[1]; cb = ink[2]; } else if (c === 3) { cr = 251; cg = 247; cb = 234; } else if (c === 1) { cr += (ink[0] - cr) * 0.13; cg += (ink[1] - cg) * 0.13; cb += (ink[2] - cb) * 0.13; }
        d[o] = cr; d[o + 1] = cg; d[o + 2] = cb; d[o + 3] = 255;
      }
    } this.ice.paint();
  }
  private body(p: Person): Body { const dress = p.kind === 'guest' ? (this.old && this.guests === 1 ? 'old' : `g${this.guests % 6}`) : p.kind; if (p.kind === 'guest') this.guests++; prepare(this.ctx, ['front', 'side', 'back'].flatMap((v) => [0, 1].map((s) => `${dress}-${v}-${s}`)).concat(`${dress}-sit`)); const b: Body = { p, dress, a: this.ctx.world.spawn({ x: 0, y: 0, image: `${dress}-front-0`, size: { width: 116 * S, height: 124 * S }, layer: 10 }), face: null, faceT: 0, mood: 1, step: Math.random(), image: '', wait: 0 }; this.bodies.push(b); return b; }
  /** Where words over somebody's head go. */
  over(p: Person | null): [number, number] { return p ? [sx(p.x), sy(p.y) + 84] : [this.car.x, this.car.y + 84]; }
  burst(x: number, y: number, n = 10, wide = 90): void { for (let i = 0; i < n; i++) { const a = this.ctx.world.spawn({ x, y, image: 'star', size: { width: 26, height: 26 }, layer: 8 }), g = (i / n) * 6.283; void a.tween({ x: x + Math.cos(g) * wide, y: y + Math.sin(g) * wide * 0.8, alpha: 0 }, 1.3, 'out').then(() => a.kill()); } }
  update(dt: number): void {
    const { r } = this; this.t += dt; const z = r.free ? null : r.zone(); if (!this.shape && z !== this.zone) { this.zone = z; this.lines(); } this.at -= dt; if (this.at <= 0) { this.at = 0.03; this.paint(); }
    const dark = r.dark >= 0 && !r.free ? 0.6 : 0; this.shade.alpha += (dark - this.shade.alpha) * Math.min(1, dt * 2.5); if (r.dark >= 0) this.shade.x = (r.dark === 0 ? -1 : 1) * W * CW * 0.25;
    const thirst = !r.free && r.water < tankOf(r.gear) * 0.2 ? 0.75 : 0; this.glow.alpha += (thirst - this.glow.alpha) * Math.min(1, dt * 2);
    // The machine.
    const c = Math.cos(r.angle), s = Math.sin(r.angle), n = ((Math.round((r.angle / 6.28318) * DIRS) % DIRS) + DIRS) % DIRS, X = sx(r.x), Y = sy(r.y); this.halt = r.halt > 0 ? Math.min(1, this.halt + dt * 6) : Math.max(0, this.halt - dt * 4); this.car.setImage(`car-${n}`); this.car.x = X - c * CW * 0.3 * this.halt; this.car.y = Y + 28 + s * CH * 0.3 * this.halt; this.car.layer = 10 + r.y; const b = brushOf(r.gear) / 2, dx = c * CW, dy = -s * CH; this.edge.forEach((a, i) => { const q = i ? b : -b; a.x = X + dx * 1.7 - s * q * CW; a.y = Y + dy * 1.7 - c * q * CH; a.angle = Math.atan2(dy, dx); a.visible = Math.abs(a.x) < 480 && Math.abs(a.y - CY) < 200; });
    if (r.speed > 1 && dt > 0) { this.spark -= dt; if (this.spark <= 0 && (r.free || r.water > 0)) { this.spark = 0.16; const a = this.ctx.world.spawn({ x: X - dx * 1.2 + (Math.random() - 0.5) * 60, y: Y - dy * 1.2 + (Math.random() - 0.5) * 40, image: 'star', size: { width: 20, height: 20 }, layer: 9 }); this.sparks.push(a); void a.tween({ alpha: 0, y: a.y + 16 }, 0.9, 'out').then(() => a.kill()); } }
    // The people.
    for (const p of r.people) if (!this.bodies.some((q) => q.p === p)) this.body(p); let sum = 0, m = 0; this.bodies.forEach((q, i) => {
      const { p, a } = q; if (this.leaving >= 0) { if (!p.gone) { p.gone = true; q.wait = 0.4 + i * 0.22; p.spin = 0; p.down = 0; } q.wait -= dt; if (q.wait < 0 && a.visible) { const ex = W - 0.8 - p.x, ey = -0.2 - p.y, l = Math.hypot(ex, ey); if (l < 0.4) { a.visible = false; if (q.face) { q.face.kill(); q.face = null; } } else { p.vx = (ex / l) * 4.2; p.vy = (ey / l) * 4.2; p.x += p.vx * dt; p.y += p.vy * dt; } } else p.vx = p.vy = 0; }
      const v = Math.hypot(p.vx, p.vy); q.step += dt * (0.5 + v * 0.42); let view = 'front', flip = 1, st = Math.floor(q.step) % 2; if (p.spin > 0) { const k = Math.floor(this.t * 4.5 + i) % 4; view = ['front', 'side', 'back', 'side'][k]; flip = k === 3 ? -1 : 1; st = 1; } else if (Math.abs(p.vx) * 1.1 > Math.abs(p.vy)) { view = 'side'; flip = p.vx < 0 ? -1 : 1; } else if (p.vy < -0.2) view = 'back'; const name = p.down > 0 ? `${q.dress}-sit` : `${q.dress}-${view}-${v < 0.3 ? 0 : st}`; if (name !== q.image) { q.image = name; a.setImage(name); } const w = Math.abs(a.scaleX); a.scaleX = w * flip; a.x = sx(p.x) + 3 * flip; a.y = sy(p.y) + 41; a.layer = 10 + p.y;
      if (!r.free) { sum += r.smooth(p.x, p.y); m++; } if (p.mood !== q.mood && r.t - p.inAt > 3) { q.mood = p.mood; q.face?.kill(); q.face = this.ctx.world.spawn({ x: 0, y: 0, image: ['sad', 'flat', 'smile'][p.mood], size: { width: 40, height: 40 }, layer: 32 }); q.faceT = 1.8; } if (q.face) { q.faceT -= dt; q.face.x = a.x; q.face.y = a.y + 62 + Math.min(1, (1.8 - q.faceT) * 5) * 6; q.face.alpha = Math.min(1, q.faceT * 3); if (q.faceT <= 0) { q.face.kill(); q.face = null; } }
    }); this.glide = m ? sum / m : 0;
  }
}
