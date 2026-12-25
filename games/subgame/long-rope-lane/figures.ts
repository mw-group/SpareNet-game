// What moves in the lane: the children, put together from flat parts, and the rope, whose angle comes from the beat and nothing else.

import type { Actor } from '../../../engine/api/core';
import { LOOKS, pic, ready, type Face } from './art';
import { clamp, Z, type Stage } from './kit';
import type { Match } from './rules';

export interface Worn { top: string; shoe: string; cap: string }
export const BARE: Worn = { top: '', shoe: '', cap: '' };
/** Angles in degrees, hanging down is 0, outward is positive. `sink`: knees bent, in units. `turn`: 1 to us, 0 edge on, -1 turned round. */
export interface Pose { y: number; sink: number; lean: number; armL: number; armR: number; legL: number; legR: number; turn: number; nod: number; face: Face }
export const STAND: Pose = { y: 0, sink: 0, lean: 0, armL: 14, armR: 14, legL: 3, legR: 3, turn: 1, nod: 0, face: 'calm' };
const RAD = Math.PI / 180;

export class Doll {
  readonly parts: Record<'armL' | 'legL' | 'legR' | 'body' | 'head' | 'armR', Actor>; readonly shade: Actor; readonly long: Actor; readonly k: number; private face: Face = 'calm'; x: number; floor: number; private now: Pose = { ...STAND };
  constructor(readonly s: Stage, readonly who: string, x: number, floor: number, layer: number, k = 1, private worn: Worn = BARE) {
    const c = s.ctx, me = who === 'me', w = me ? worn : BARE; this.k = k * (LOOKS[who].size ?? 1); this.x = x; this.floor = floor; const p = (n: string, l: number): Actor => pic(c, n, x, floor, l, this.k);
    this.long = pic(c, 'long', x, floor, Z.shade, this.k); this.shade = pic(c, 'shade', x, floor, Z.shade + 1, this.k * 0.8);
    this.parts = { armL: p(`arm-${who}${w.top}`, layer), legL: p(`leg-${who}${w.shoe}`, layer + 1), legR: p(`leg-${who}${w.shoe}`, layer + 1), body: p(`body-${who}${w.top}`, layer + 2), head: p(`head-${who}-calm${w.cap}`, layer + 4), armR: p(`arm-${who}${w.top}`, layer + 5) }; this.set(STAND, 1);
  }
  layer(l: number): void { const p = this.parts; p.armL.layer = l; p.legL.layer = p.legR.layer = l + 1; p.body.layer = l + 2; p.head.layer = l + 4; p.armR.layer = l + 5; }
  get headY(): number { return this.parts.head.y; }
  /** Where the right hand is, for the rope. */
  hand: { x: number; y: number } = { x: 0, y: 0 };
  /** Moves toward a pose; `ease` 1 is at once. */
  set(p: Partial<Pose>, ease = 0.4): void {
    const to = { ...STAND, ...p }, n = this.now; for (const q of ['sink', 'lean', 'armL', 'armR', 'legL', 'legR', 'nod'] as const) n[q] += (to[q] - n[q]) * ease; n.y = to.y; n.turn = to.turn;
    if (to.face !== this.face) { this.face = to.face; this.parts.head.setImage(ready(this.s.ctx, `head-${this.who}-${to.face}${this.who === 'me' ? this.worn.cap : ''}`)); }
    const k = this.k, t = n.turn, tx = Math.sign(t || 1) * Math.max(0.12, Math.abs(t)), legs = 54 * Math.cos(((n.legL + n.legR) / 2) * RAD * 0.9) - n.sink, hx = this.x, hy = this.floor + (n.y + Math.max(8, legs)) * k, co = Math.cos(n.lean * RAD), si = Math.sin(n.lean * RAD);
    const at = (u: number, v: number): [number, number] => [hx + tx * k * (u * co - v * si), hy + k * (u * si + v * co)], put = (a: Actor, x: number, y: number, ang: number, sx = 1): void => { a.x = x; a.y = y; a.angle = ang * Math.sign(tx); a.scaleX = tx * sx; };
    const limb = (a: Actor, u: number, v: number, out: number, long: number, sx: number, squash = 1): [number, number] => { const [x, y] = at(u, v), r = (out + n.lean) * RAD; put(a, x + tx * k * long * squash * Math.sin(r), y - k * long * squash * Math.cos(r), out + n.lean, sx); a.scaleY = squash; return [x + tx * k * long * 1.9 * Math.sin(r), y - k * long * 1.9 * Math.cos(r)]; };
    const sq = clamp((54 - n.sink * 0.75) / 54, 0.45, 1); limb(this.parts.legL, -11, 0, -n.legL, 26, -1, sq); limb(this.parts.legR, 11, 0, n.legR, 26, 1, sq);
    const [bx, by] = at(0, 24); put(this.parts.body, bx, by, n.lean); const [nx, ny] = at(0, 92 - n.sink * 0.12); put(this.parts.head, nx, ny, n.lean * 0.7 + n.nod); limb(this.parts.armL, -19, 48, -n.armL, 27, 1); const [ax, ay] = limb(this.parts.armR, 19, 48, n.armR, 27, 1); this.hand = { x: ax, y: ay };
    const lift = clamp(n.y / 90, 0, 0.6); this.shade.x = this.x; this.shade.y = this.floor - 2; this.shade.scaleX = 1 - lift; this.long.x = this.x + (86 + n.y * 0.4) * k; this.long.y = this.floor - (24 + n.y * 0.1) * k;
  }
  hide(on: boolean): void { for (const a of [...Object.values(this.parts), this.shade, this.long]) a.visible = !on; }
  kill(): void { for (const a of [...Object.values(this.parts), this.shade, this.long]) a.kill(); }
}

/** How each trick looks; k runs from 0 to 1. */
export function trickPose(id: string, k: number): Partial<Pose> {
  const up = Math.sin(Math.min(1, k) * Math.PI);
  switch (id) {
    case 'clap': return { armL: 150 + 22 * Math.cos(k * 12), armR: 150 + 22 * Math.cos(k * 12), face: 'glad' };
    case 'half': return { turn: Math.cos(k * Math.PI * 2), armL: 60, armR: 60, y: 8 * up, face: 'glad' };
    case 'squat': return { sink: 30 * up, armL: 80, armR: 80, legL: 24 * up, legR: 24 * up, face: 'up' };
    case 'touch': return { lean: -58 * up, armL: 10, armR: 70 * up, sink: 14 * up, face: 'up' };
    case 'cross': return { legL: -26 * up, legR: -26 * up, armL: 70, armR: 70, y: 6 * up, face: 'glad' };
    case 'pal': return { armL: 160, armR: 20, face: 'glad' };
    case 'hat': case 'catch': return { armL: 20, armR: 172, y: 5 * up, face: 'up' };
    case 'bow': return { lean: k < 0.85 ? -46 * Math.min(1, k * 4) : -46 * (1 - (k - 0.85) / 0.15), armL: 70, armR: -30, nod: -10, face: 'glad' };
    default: return { armL: 90, armR: 90, face: 'glad' };
  }
}

// ───────── the rope ─────────
interface Beat { at: number; duck: boolean; slow: boolean; back: boolean; low: boolean }
const PARTS = 22, STEP = 10;
export class Rope {
  private bits: { a: Actor; b: Actor }[] = []; private shade: Actor;
  /** Angle at the last frame: 0 under the feet, ±180 over the heads. */
  angle = 0; front = true;
  constructor(private s: Stage, private color = '#fff3b8') { this.shade = pic(s.ctx, 'shade', 0, 0, Z.shade + 2); for (let i = 0; i < PARTS; i++) this.bits.push({ b: s.box(0, 0, STEP, 11, '#2b3a45', Z.front, 5), a: s.box(0, 0, STEP, 6.5, color, Z.front + 1, 3) }); }
  show(on: boolean): void { for (const q of this.bits) q.a.visible = q.b.visible = on; this.shade.visible = on; }
  alpha(v: number): void { for (const q of this.bits) { q.a.alpha = v; q.b.alpha = v; } }
  /** `next`: turns of the rope in order, `beat`: now. Without a next one it hangs still. */
  draw(from: { x: number; y: number }, to: { x: number; y: number }, floor: number, beat: number, list: Beat[], rest = false): void {
    let i = -1; while (i + 1 < list.length && list[i + 1].at <= beat) i++;
    const a = list[i], z = list[i + 1]; let th = 180, amp = 1, lift = 0, back = false, high = 1;
    if (rest || !z) { th = 0; high = 0.2; lift = 4; if (a && beat - a.at < 0.5) { th = (beat - a.at) * 360; high = 1; } }
    else {
      const t0 = a ? a.at : z.at - 2, gap = z.at - t0, u = beat - t0, dwell = !z.slow && gap > 2.2;
      if (dwell) th = u < 1 ? u * 180 : u > gap - 1 ? 360 - (gap - u) * 180 : 180 + 9 * Math.sin((u - 1) * 5); else th = (u / gap) * 360;
      back = z.back; if (z.low && a?.low) high = 0.12; else if (z.low || a?.low) high = 1;
      const near = (q: Beat | undefined): number => (q?.duck ? clamp(1 - Math.abs(beat - q.at) / 0.55, 0, 1) : 0); lift = 178 * Math.max(near(a), near(z)); amp = 1;
    }
    this.angle = th; const c = Math.cos(th * RAD), si = Math.sin(th * RAD) * (back ? -1 : 1), front = si < 0; this.front = front; const axis = floor + 98, dip = (c > 0 ? -c * (100 - lift) : -c * 200 * high) * amp, l = front ? Z.front : Z.back; let px = from.x, py = from.y;
    for (let k = 0; k < PARTS; k++) { const u = (k + 1) / PARTS, w = Math.sin(Math.PI * u) ** 0.62, base = from.y + (to.y - from.y) * u, x = from.x + (to.x - from.x) * u, y = base + (axis - base) * w + w * dip - w * (front ? 1 : -1) * Math.abs(si) * 20 + (high < 0.2 && !rest ? 7 * Math.sin(u * 18 + beat * 9) * w : 0), q = this.bits[k], d = Math.hypot(x - px, y - py), an = Math.atan2(y - py, x - px) / RAD; for (const m of [q.a, q.b]) { m.x = (x + px) / 2; m.y = (y + py) / 2; m.angle = an; m.scaleX = (d + 3) / STEP; } q.b.layer = l; q.a.layer = l + 1; px = x; py = y; }
    this.shade.x = (from.x + to.x) / 2; this.shade.y = floor - (front ? 1 : -1) * Math.abs(si) * 18 - 2; this.shade.scaleX = (to.x - from.x) / 130; this.shade.scaleY = 0.4 + 0.25 * Math.max(0, c); this.shade.alpha = 0.25 + 0.75 * Math.max(0, c);
  }
}
/** The turns of the rope around this beat, as the picture needs them. `odd`: for the double rope only every second one. */
export function turnsOf(m: Match, beat: number, rope: 0 | 1): Beat[] {
  const from = Math.max(0, Math.floor(beat / 4) - 2), out: Beat[] = [];
  for (let i = from; i < Math.min(m.bars.length, from + 6); i++) { const b = m.bars[i], pair = b.card === 'double', id = b.card === 'finale' ? b.pair![b.part!] : b.card; b.pass.forEach((p, k) => { if (pair ? (k & 1) !== rope : rope === 1) return; out.push({ at: p.at, duck: p.kind === 'D', slow: id === 'slow', back: id === 'behind' || id === 'reverse', low: id === 'low' }); }); }
  return out;
}
