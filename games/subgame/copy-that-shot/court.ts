// How a throw looks: the lane, two people, the ball. The match (play.ts) says who throws what; whether it goes in is settled the moment
// the ball leaves the hand, from the swipe alone, and the flight only tells it.

import type { Actor } from '../../../engine/api/core';
import { HELD, pic, ready, STANCE } from './art';
import { clamp, Stage, Z } from './kit';
import { hear } from './sounds';

export const AT: [number, number][] = [[6, -16], [-150, -62], [158, -70], [0, -168], [-232, -196], [238, -206], [-196, -306], [120, -316]];
export const HOOP: [number, number] = [0, 285], THUMB = -470;
/** How far the thumb has to go for each circle, and what the way of throwing makes of it. */
const FAR = [180, 198, 204, 226, 252, 264, 290, 312], MORE = [1, 1.04, 1, 1, 1.15, 1.3], DEG = 6.5, PART = 0.13;
export const grown = (y: number): number => 0.5 + ((-y) / 300) * 0.3;
export interface Swipe { /** how far to the side the ball would go, and how much too far or too short, both as a share of what an easy shot forgives */ side: number; power: number }
export const off = (w: Swipe): number => Math.hypot(w.side, w.power);

export class Court {
  readonly person: [Actor, Actor]; private pose: [string, string] = ['', '']; private shades: [Actor, Actor]; ball: Actor; private net: Actor; private cloths: { a: Actor; x: number; y: number; w: number; t: number }[] = []; private dots: Actor[] = []; circles: Actor[] = []; private queue: string[] = []; square: Actor;
  private falls = 0;
  private scale: [number, number] = [0.5, 0.5];
  /** What a person is asked to throw now; an automatic playtest reads it. */
  asked: { i: number; spot: number; style: number; sway: number } | null = null;
  constructor(readonly s: Stage, readonly who: [number, number], public balls: [number, number], extra = 0) {
    const { ctx } = s; pic(ctx, 'wide', 0, 0, Z.back); pic(ctx, 'court', 0, 0, Z.back + 1); pic(ctx, 'board', 0, 261, Z.back + 3); pic(ctx, 'rim-b', 0, 285, Z.back + 4); this.net = pic(ctx, 'rim', 0, 255, Z.thing + 24); pic(ctx, 'rope', 0, 462 + extra * 26, Z.thing + 26);
    for (const [n, x, y] of [['sheet0', -312, 372], ['sheet1', 300, 384], ['sheet2', 178, 420]] as const) this.cloths.push({ a: pic(ctx, n, x, y + extra * 26, Z.thing + 25), x: x, y: y + extra * 26, w: 0, t: Math.abs(x) });
    s.each(() => { for (const c of this.cloths) { c.w *= 0.97; c.a.angle = 1.6 * Math.sin(ctx.time.now * 1.3 + c.t) + c.w * Math.sin(ctx.time.now * 9); } });
    pic(ctx, 'pool', AT[6][0], AT[6][1], Z.back + 5, 0.9); pic(ctx, 'lamp', -330, AT[6][1] + 262, Z.far, 0.86); pic(ctx, 'lid', AT[7][0], AT[7][1], Z.back + 5, 0.98); AT.forEach(([x, y]) => this.circles.push(pic(ctx, 'spot', x, y, Z.back + 6, 0.72 + grown(y) * 0.42)));
    this.shades = [pic(ctx, 'shade', 0, -900, Z.far + 1), pic(ctx, 'shade', 0, -900, Z.far + 1)]; this.person = [pic(ctx, `p${who[0]}-watch`, 0, -1500, Z.thing), pic(ctx, `p${who[1]}-watch`, 0, -1500, Z.thing)]; this.ball = pic(ctx, 'ball' + balls[0], 0, -1500, Z.thing + 20); for (let i = 0; i < 6; i++) { const d = pic(ctx, 'dot', 0, 0, Z.thing + 40); d.visible = false; this.dots.push(d); }
    ctx.world.spawn({ x: 0, y: -3000, tags: ['probe'] }).state.court = this;
    this.square = s.box(0, 323, 74, 58, '#f3b52f', Z.back + 3.5, 4); this.square.alpha = 0;
    // The other poses are painted one by one while nobody waits for them.
    for (const p of ['shoot', 'glad', 'oh', 'sag0', 'leg', 'leg-s', 'left', 'left-s', 'sit', 'sit-s', 'hold']) for (const w of who) this.queue.push(`p${w}-${p === 'sag0' ? 'sag' + (w % 4) : p}`); for (const b of new Set(balls)) this.queue.unshift('ball' + b); let k = 0; s.each(() => { if (++k % 9 === 0) { const n = this.queue.shift(); if (n) ready(ctx, n); } });
  }
  look(i: 0 | 1, pose: string): void { const n = `p${this.who[i]}-${pose === 'sag' ? 'sag' + (this.who[i] % 4) : pose}`; if (this.pose[i] === n) return; this.pose[i] = n; this.person[i].setImage(ready(this.s.ctx, n)); }
  /** Puts somebody's feet on a place. */
  stand(i: 0 | 1, x: number, y: number, pose: string): void { const k = grown(y), a = this.person[i]; this.scale[i] = k; this.look(i, pose); a.x = x; a.y = y + 166 * k; a.scaleX = a.scaleY = k; a.layer = Z.thing - y / 40; this.shades[i].x = x; this.shades[i].y = y; this.shades[i].scaleX = this.shades[i].scaleY = k * 1.2; }
  /** The other one watches from the side where nobody is in the way. */
  aside(i: 0 | 1, spot: number, pose = 'watch'): void { const x = AT[spot][0]; this.stand(i, x > 90 ? -276 : 282, -96, pose); }
  hands(spot: number, style: number, thrown: boolean, sway = 0): [number, number] { const [x, y] = AT[spot], k = grown(y), h = HELD[STANCE[style] === 'hold' && thrown ? 'shoot' : thrown ? STANCE[style] + '-s' : STANCE[style]]; return [x + sway + h[0] * k, y + (166 + h[1]) * k]; }
  ready(i: 0 | 1, spot: number, style: number, sway = 0): void { this.falls++; const [x, y] = AT[spot]; this.stand(i, x + sway, y, STANCE[style]); this.person[i].angle = -sway * 0.35; const [bx, by] = this.hands(spot, style, false, sway); this.ball.setImage(ready(this.s.ctx, 'ball' + this.balls[i])); this.ball.x = bx; this.ball.y = by; this.ball.scaleX = this.ball.scaleY = 0.55 + grown(y) * 0.35; this.ball.layer = this.person[i].layer + 0.3; this.ball.alpha = 1; }
  /** Puts the ball away. */
  rest(): void { this.falls++; this.ball.alpha = 0; }
  // ───────── from the swipe to the flight ─────────
  private bend(style: number): number { return style === 3 ? 62 : 0; }
  private goal(spot: number, style: number): [number, number] { return style === 1 ? [HOOP[0] + 20 * Math.sign(AT[spot][0]), HOOP[1] + 40] : HOOP; }
  need(spot: number, style: number, rope = 0): number { return FAR[spot] * MORE[style] * (1 + 0.05 * rope); }
  /** The right swipe for this shot: angle from straight up in degrees, right positive, and length. */
  right(spot: number, style: number, sway = 0, rope = 0): [number, number] { const [x, y] = this.hands(spot, style, true, sway), g = this.goal(spot, style); return [(Math.atan2(g[0] - x - this.bend(style), g[1] - y) * 180) / Math.PI, this.need(spot, style, rope)]; }
  read(spot: number, style: number, angle: number, length: number, sway = 0, rope = 0): Swipe { const [a, n] = this.right(spot, style, sway, rope); return { side: (angle - a) / DEG, power: (length / n - 1) / PART }; }
  private path(spot: number, style: number, w: Swipe, sway: number): { x: (t: number) => number; y: (t: number) => number; k: (t: number) => number; end: [number, number] } {
    const [x0, y0] = this.hands(spot, style, true, sway), g = this.goal(spot, style), a = ((this.right(spot, style, sway)[0] + w.side * DEG) * Math.PI) / 180, B = this.bend(style), v = Math.tan(a) * (g[1] - y0), ex = x0 + v + B, ey = g[1] + clamp(w.power, -4, 4) * 26, up = (style === 4 ? 250 : style === 1 ? 110 : 140) + w.power * 12, k0 = this.ball.scaleX;
    return { x: (t) => x0 + v * t + B * t * t, y: (t) => y0 + (ey - y0) * t + 4 * up * t * (1 - t), k: (t) => k0 + (0.52 - k0) * t, end: [ex, ey] };
  }
  /** The first third of the way, nothing more. */
  preview(spot: number, style: number, w: Swipe | null, sway = 0): void { const p = w && this.path(spot, style, w, sway); this.dots.forEach((d, i) => { d.visible = !!p; if (p) { const t = 0.055 * (i + 1); d.x = p.x(t); d.y = p.y(t); d.scaleX = d.scaleY = 1.15 - i * 0.1; } }); }
  /** Throws. `free` is how much this shot forgives. */
  async fly(i: 0 | 1, spot: number, style: number, w: Swipe, free: number, sway = 0): Promise<boolean> {
    const { s, ball } = this, e = off(w), hit = e < free, p = this.path(spot, style, w, sway), feet = STANCE[style], close = e < free * 1.3; this.preview(spot, style, null); this.look(i, feet === 'hold' ? 'shoot' : feet + '-s'); hear(s.ctx, 'throw', { volume: 0.5 }); ball.layer = Z.thing + 30; const caught = style === 4 && !hit && w.power < -0.35 && Math.abs(w.power) > Math.abs(w.side), go = (ex: number, ey: number, span: number, until = 1): Promise<void> => s.run(span * until, (q) => { const t = q * until, fix = t * t; ball.x = p.x(t) + (ex - p.end[0]) * fix; ball.y = p.y(t) + (ey - p.end[1]) * fix; ball.scaleX = ball.scaleY = p.k(t); ball.angle -= 7; });
    const span = 0.72 + (spot / 7) * 0.16 + (style === 4 ? 0.16 : 0), fall = async (x: number, y: number, vx: number, ground = 8): Promise<void> => { ball.layer = Z.back + 7; const mine = ++this.falls; let vy = 60, px = x, py = y, n = 0, alive = true; s.each((dt) => { if (!alive || mine !== this.falls) { alive = false; return; } vy -= 1500 * dt; px += vx * dt; py += vy * dt; if (py < ground + 18 && vy < 0) { py = ground + 18; vy *= -0.56; n++; hear(s.ctx, 'bounce', { volume: 0.36 / n }); if (n > 3) { alive = false; void s.run(0.3, (k) => { if (mine === this.falls) ball.alpha = 0.6 * (1 - k); }); } } ball.x = px; ball.y = py; ball.angle -= vx * dt; ball.alpha = n > 2 ? 0.6 : 1; }, () => alive && ball.alive); await s.wait(0.42); };
    const through = async (): Promise<void> => { ball.layer = Z.thing + 23; hear(s.ctx, 'swish', { volume: 0.75 }); void s.run(0.35, (k) => { this.net.scaleY = 1 + 0.22 * Math.sin(k * Math.PI); this.net.scaleX = 1 - 0.08 * Math.sin(k * Math.PI); }); await s.run(0.26, (k) => { ball.x = HOOP[0]; ball.y = HOOP[1] + 6 - 100 * k; }); void fall(HOOP[0], HOOP[1] - 94, 30); await s.wait(0.2); };
    if (hit && style === 1) { await go(this.goal(spot, 1)[0], HOOP[1] + 46, span); hear(s.ctx, 'board', { volume: 0.6 }); const x = ball.x, y = ball.y; await s.run(0.2, (k) => { ball.x = x + (HOOP[0] - x) * k; ball.y = y + (HOOP[1] + 8 - y) * k + 14 * Math.sin(k * Math.PI); }); await through(); return true; }
    if (hit) { const near = e > free * 0.66; if (!near) { await go(HOOP[0], HOOP[1] + 6, span); await through(); return true; } const q = Math.sign(w.side || 1) * 30; await go(HOOP[0] + q, HOOP[1] + 16, span); hear(s.ctx, 'rim', { volume: 0.55 }); await s.run(0.3, (k) => { ball.x = HOOP[0] + q * (1 - k); ball.y = HOOP[1] + 16 - 10 * k + 44 * Math.sin(k * Math.PI); }); await through(); return true; }
    if (caught) { const c = this.cloths[AT[spot][0] < 0 ? 0 : 1]; await go(p.end[0], p.end[1], span, 0.52); const x = ball.x, y = ball.y; hear(s.ctx, 'sheet', { volume: 0.6 }); await s.run(0.25, (k) => { ball.x = x + (c.x - x) * k; ball.y = y + (c.y - y) * k; }); c.w = 13; void fall(c.x, c.y, 20); await s.wait(0.3); return false; }
    if (close) { const q = Math.sign(w.side || 1); await go(HOOP[0] + q * 40, HOOP[1] + 14, span); hear(s.ctx, 'spin', { volume: 0.55 }); await s.run(0.75, (k) => { const a = k * 2 * Math.PI * 1.75 + (q > 0 ? 0 : Math.PI); ball.x = HOOP[0] + Math.cos(a) * 42; ball.y = HOOP[1] + 14 + Math.sin(a) * 12; ball.layer = Math.sin(a) > 0 ? Z.back + 5 : Z.thing + 27; }); void fall(ball.x, ball.y, q * 130); await s.wait(0.3); return false; }
    if (Math.abs(w.side) > Math.abs(w.power)) { const q = Math.sign(w.side), x = clamp(p.end[0], -250, 250); await go(Math.abs(x) < 62 ? q * 62 : x, HOOP[1] + 4, span); if (Math.abs(ball.x) < 74) { hear(s.ctx, 'rim', { volume: 0.5 }); } void fall(ball.x, ball.y, q * 120); await s.wait(0.34); return false; }
    if (w.power > 0) { await go(clamp(p.end[0], -80, 80), HOOP[1] + 92, span); hear(s.ctx, 'board', { volume: 0.6 }); void fall(ball.x, ball.y, clamp(ball.x, -1, 1) * 90 + 40, -40); await s.wait(0.34); return false; }
    await go(clamp(p.end[0], -60, 60), HOOP[1] - 6 + Math.max(-90, w.power * 24), span); if (w.power > -2) hear(s.ctx, 'rim', { volume: 0.5 }); void fall(ball.x, ball.y, 46, -30); await s.wait(0.34); return false;
  }
}
