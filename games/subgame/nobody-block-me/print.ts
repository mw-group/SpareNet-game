// Paper people on the stage and in every photograph: both are put together by the same few lines, so the photograph is exactly what you saw.
import type { Actor, Ctx } from '../../../engine/api/core';
import { FOOT, K, type Mood, MOODS, nameOf, PICTURES, ready } from './art';
import { boxOf, EDGE, pic } from './kit';
import { LOW, type Print, ME, TALL, TOWN, type Who } from './rules';

export const tallOf = (who: Who | number, extra = 0): number => (typeof who === 'number' ? ME + extra : TALL[who]);
/** One paper figure: standing and crouching picture, face, glasses. y is the height of the feet, z the size (1 = K pixels a centimetre). */
export class Doll {
  parts: Actor[] = []; private body: Actor; private low: Actor; private face: Actor; private specs: Actor | null; private who: Who | number; private z: number; private mood = 'smile'; private walk = 0; private name: string;
  constructor(ctx: Ctx, who: Who | number, z: number) {
    this.who = who; this.z = z; this.name = 'p_' + nameOf(who); const of = (p: string): Actor => { const q = PICTURES[`${this.name}_${p}`]; return pic(ctx, `${this.name}_${p}`, 0, 0, 0, { width: q.w * z, height: q.h * z }); }; ready(ctx, [this.name + '_w0', this.name + '_w1', ...MOODS.map((m) => 'f_' + m)]);
    this.body = of('st'); this.low = of('lo'); this.face = pic(ctx, 'f_smile', 0, 0, 0, { width: 60 * z, height: 60 * z }); this.specs = who === 'music' || who === 'books' ? pic(ctx, 'glasses', 0, 0, 0, { width: 60 * z, height: 60 * z }) : null; this.parts = [this.body, this.low, this.face, ...(this.specs ? [this.specs] : [])];
  }
  /** Puts the figure somewhere. extra: centimetres of a stool under the feet. */
  put(x: number, y: number, layer: number, low: boolean, mood: Mood, walking = false, dt = 0, alpha = 1): void {
    const z = this.z, h = tallOf(this.who) * K * z * (low ? LOW : 1), lean = walking ? Math.sin(this.walk * 14) * 2.4 : 0, hop = walking && !low ? Math.abs(Math.sin(this.walk * 14)) * 5 * z : 0; if (walking) this.walk += dt; else this.walk = 0;
    const a = low ? this.low : this.body, q = PICTURES[`${this.name}_${low ? 'lo' : 'st'}`]; this.body.visible = !low; this.low.visible = low; this.body.setImage(walking && !low ? `${this.name}_w${Math.floor(this.walk * 7) % 2}` : `${this.name}_st`); a.x = x; a.y = y + hop + (q.h / 2 - FOOT) * z; a.layer = layer; a.angle = lean; a.alpha = alpha;
    if (mood !== this.mood) { this.mood = mood; this.face.setImage('f_' + mood); } const fy = y + hop + h - 32 * z, sx = -Math.sin((lean * Math.PI) / 180) * h * 0.5; for (const f of [this.face, this.specs]) if (f) { f.x = x + sx; f.y = fy; f.layer = layer + (f === this.face ? 0.01 : 0.02); f.angle = lean; f.alpha = alpha; }
  }
  show(on: boolean): void { this.parts.forEach((a) => { a.visible = on; }); }
  kill(): void { this.parts.forEach((a) => a.kill()); }
}
export const RISE = (row: number, step: number): number => row * (step || 6);
/** Layer of somebody: further back is lower, and in the same row whoever stands in front is higher. */
export const depth = (row: number, rows: number, front: number): number => 10 + (rows - 1 - row) * 20 + front * 9;
/** Steps and flat rows between two people, seen from the front. x0: middle of the frame, y0: the ground. */
export function stairs(ctx: Ctx, rows: number, step: number, width: number, x0: number, y0: number, z: number, base = 0): Actor[] { const out: Actor[] = []; if (step) for (let r = 1; r < rows; r++) { const h = r * step * K * z + 12 * z; out.push(pic(ctx, 'slab', x0, y0 + h / 2 - 6 * z, base + depth(r, rows, 0) - 1, { width: (width * K + 120) * z, height: h })); } return out; }

/** The height of a photograph for the width of its paper. */
export const PAPER = 640, RIM = 30;
export const sizeOf = (p: Print): { w: number; h: number } => ({ w: p.w * K * zoom(p.r, p.st) + RIM * 2, h: PAPER + RIM * 2 + 14 });
/** Pastes a photograph on the screen. x, y: middle. k: size, 1 = as on the stage. Returns its parts and where every face is. */
export function paste(ctx: Ctx, p: Print, x: number, y: number, k: number, layer: number, moods?: Mood[]): { parts: Actor[]; faces: { x: number; y: number; on: boolean }[] } {
  const z = k * zoom(p.r, p.st), X = K * z, w = p.w * X, h = PAPER * k, name = `c_${p.p}`, y0 = y - h / 2 + 46 * k, parts: Actor[] = [];
  parts.push(pic(ctx, name, x, y, layer, { width: w, height: h })); const back = stairs(ctx, p.r, p.st, p.w, x, y0, z, 0); for (const s of back) { s.layer = layer + s.layer / 200; s.scaleX = Math.min(1, w / ((p.w * K + 120) * z)); parts.push(s); }
  const faces = p.m.map(([who, px, row, bits, front], i) => {
    const id = who < 10 ? who : TOWN[who - 10], low = !!(bits & 1), up = !!(bits & 2), move = !!(bits & 4), cx = x - w / 2 + px * X, on = px > 2 && px < p.w - 2, fy = y0 + (RISE(row, p.st) + (up ? 25 : 0)) * K * z; if (!on) return { x: cx, y: fy, on };
    const l = layer + depth(row, p.r, front / 99) / 200, mood = moods?.[i] ?? moodOf(p, i); if (up) parts.push(pic(ctx, 'stool', cx, fy - 30 * z, l - 0.004, { width: 100 * z, height: 76 * z })); const d = new Doll(ctx, id, z); d.put(cx, fy, l, low, mood); if (move && who < 10) { const e = new Doll(ctx, id, z); e.put(cx + 16 * z, fy, l + 0.0005, low, mood, false, 0, 0.45); parts.push(...e.parts); } parts.push(...d.parts);
    return { x: cx, y: fy + (tallOf(id) * (low ? LOW : 1) - 12) * K * z, on };
  });
  // The paper around it goes over everybody who stands half outside.
  const r = RIM * k; for (const [bx, by, bw, bh] of [[x - w / 2 - r / 2, y, r, h + r * 2], [x + w / 2 + r / 2, y, r, h + r * 2], [x, y + h / 2 + r / 2, w + r * 2, r], [x, y - h / 2 - r / 2 - 7 * k, w + r * 2, r + 14 * k]]) parts.push(boxOf(ctx, bx, by, bw, bh, layer + 0.9, EDGE)); parts.unshift(boxOf(ctx, x + 6, y - 8, w + r * 2 + 4, h + r * 2 + 8, layer - 0.1, '#1f120c55')); return { parts, faces };
}
/** Three steps need a little more air above. */
export const zoom = (rows: number, step: number): number => Math.min(1, 590 / ((190 + (rows - 1) * (step || 6) + 10) * K));
/** What face somebody makes on a photograph: always the same one for the same photograph. */
export function moodOf(p: Print, i: number): Mood { const [who, x, , bits] = p.m[i], n = (who * 7 + x * 3 + (p.n ?? 0) * 5) % 11; if (who < 10) return bits & 4 ? 'oh' : p.f >= 8 ? 'open' : p.f <= 2 ? 'grump' : 'smile'; return n < 4 ? 'smile' : n < 6 ? 'open' : n < 8 ? 'shut' : n === 8 ? 'wink' : n === 9 ? 'oh' : 'peek'; }
