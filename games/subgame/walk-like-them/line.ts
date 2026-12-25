// The people of the line on the screen: put together from pictures, moved by a pose.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ready } from './art';
import { pic } from './kit';
import { joints, LOOK, type Step, type Who } from './people';
import type { Pose } from './rules';

export const GROUND = -186, GAP = 150;
/** Names of the pictures one person needs. */
export const partsOf = (who: Who): string[] => [...['a', 'b', 's', 'bow', 'sit', 'h0', 'h1', 'h2', 'arm'].map((s) => `${who}_${s}`), ...(LOOK[who].hat === 'umbrella' ? ['parasol'] : [])];
/** What a person is doing just now, for drawing. */
export interface Show extends Pose { foot: number; face: 0 | 1 | 2; back?: boolean; sit?: boolean; alpha?: number }
export class Person {
  who: Who; private parts: Record<'shade' | 'glow' | 'body' | 'head' | 'lamp' | 'arm', Actor>; private top?: Actor; private angle = -0.5; private now = ''; private hat = ''; private light: string; private lit: string; x = 0; y = 0; readonly k: number; private bend = 0;
  constructor(ctx: Ctx, who: Who, layer: number, mine = false, k = 1) {
    ready(ctx, partsOf(who)); this.who = who; this.k = k; this.light = mine ? 'lamp_mine' : 'lamp'; this.lit = this.light; ready(ctx, ['lamp_back']);
    const p = (n: string, l: number): Actor => { const a = pic(ctx, n, 0, 0, layer + l); a.scaleX = a.scaleY = k; return a; };
    this.parts = { shade: p('shade', -0.5), glow: p(mine ? 'glow_mine' : 'glow', -0.4), body: p(`${who}_s`, 0), head: p(`${who}_h0`, 0.1), lamp: p(this.light, 0.2), arm: p(`${who}_arm`, 0.3) }; if (LOOK[who].hat === 'umbrella') this.top = p('parasol', 0.15);
  }
  /** Middle of the face, for the threads. */
  get eye(): [number, number] { return [this.parts.head.x, this.parts.head.y - 14 * this.k]; }
  layer(l: number): void { const p = this.parts; p.shade.layer = l - 0.5; p.glow.layer = l - 0.4; p.body.layer = l; p.head.layer = l + 0.1; p.lamp.layer = l + 0.2; p.arm.layer = l + 0.3; if (this.top) this.top.layer = l + 0.15; }
  put(x: number, y: number, s: Show, dt: number): void {
    this.x = x; this.y = y; const p = this.parts, k = this.k, flip = s.act === 'turn' ? -1 : 1, f = Math.floor(s.foot * 4) % 4, step: Step = s.sit ? 'sit' : s.act === 'bow' ? 'bow' : !s.walk ? 's' : f === 0 ? 'a' : f === 2 ? 'b' : 's', j = joints(this.who, step), up = s.walk && step === 's' ? 3 : 0, alpha = s.alpha ?? 1;
    const name = `${this.who}_${step}`; if (name !== this.now) { p.body.setImage(name); this.now = name; } const h = `${this.who}_h${s.face}`; if (h !== this.hat) { p.head.setImage(h); this.hat = h; } const l = s.back ? 'lamp_back' : this.light; if (l !== this.lit) { p.lamp.setImage(l); this.lit = l; }
    const want = s.sit ? -0.9 : s.act === 'bow' ? -0.62 : s.act === 'turn' ? -1 : s.act === 'lift' ? -0.3 + s.high * 1.62 : -0.5; this.angle += (want - this.angle) * Math.min(1, dt * 14); this.bend += ((s.act === 'bow' ? 1 : 0) - this.bend) * Math.min(1, dt * 20);
    const at = (a: Actor, dx: number, dy: number): void => { a.x = x + dx * k * flip; a.y = y + (dy + up) * k; a.scaleX = k * flip; a.alpha = alpha; }, rad = Math.PI / 180, tilt = j.tilt * rad;
    at(p.body, 30, 146); at(p.head, j.neck[0] - Math.sin(tilt) * 15, j.neck[1] + Math.cos(tilt) * 15); p.head.angle = j.tilt * flip; at(p.arm, j.arm[0], j.arm[1]); p.arm.angle = (this.angle / rad) * flip;
    const lx = j.arm[0] + Math.cos(this.angle) * 92, ly = j.arm[1] + Math.sin(this.angle) * 92; at(p.lamp, lx, ly - 40); p.lamp.angle = s.walk ? Math.sin(s.foot * Math.PI * 2) * 4 : 0; at(p.glow, lx, ly - 40); p.glow.alpha = alpha * (s.back ? 0.12 : 0.85); at(p.shade, 4, 0); p.shade.y = y - 2; if (this.top) at(this.top, j.arm[0] - 4, j.arm[1] + 81);
  }
  fade(a: number): void { for (const q of [...Object.values(this.parts), this.top]) if (q) q.alpha = a; }
  kill(): void { for (const q of [...Object.values(this.parts), this.top]) q?.kill(); }
}
