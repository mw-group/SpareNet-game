// The instruments, the chart, the marker of the next place and the words of the radio.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import { clamp, type Hands, type V3 } from './flight';
import { COLORS, ENAMEL, has } from './look';
import type { Trip } from './missions';
import type { Look, View } from './view';
import type { Words } from './words';
import { hear } from './sounds';

export type Lang = keyof Words;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');

export function write(ctx: Ctx, x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor {
  const { layer = 120, ...def } = more;
  // Text that starts or ends at x gets a box of its own beside it.
  if (def.align && def.align !== 'center' && !def.width) { def.width = 600; x += def.align === 'left' ? 300 : -300; }
  return ctx.world.spawn({ x, y, layer, text: { text, size, color: COLORS.ink, font: 'sign', ...def } });
}
export const rect = (ctx: Ctx, x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor =>
  ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color, radius } });

/** The chart covers 13600 by 9800 metres round x 0, z 250. */
export const onChart = (x: number, z: number, width: number): [number, number] => [(x / 13600) * width, ((z - 250) / 13600) * width];

/** The small row stands a little to the left, clear of the touch buttons. */
const SMALL = 0.68, ASIDE = -14;

/** Five round dials in a row: speed, horizon, height, climb, heading; beside them throttle and flaps. */
export class Dials {
  private all: Actor[] = [];
  private speed!: Actor; private high!: Actor; private climb!: Actor; private card!: Actor; private ball!: Actor;
  private kmh!: Actor; private metres!: Actor; private gas!: Actor; private flaps: Actor[] = [];
  private size = 1; private y = 0; private made: Look | null = null;
  private seen = { kmh: '', m: '', pitch: 99 };

  constructor(private ctx: Ctx, private trip: Trip) {}

  private build(look: Look): void {
    this.all.forEach((a) => a.kill()); this.all = []; this.flaps = [];
    this.made = look; this.seen = { kmh: '', m: '', pitch: 99 };
    const { ctx } = this, big = look === 'cockpit', k = (this.size = big ? 1 : SMALL), d = 112 * k, gap = 118 * k, y = (this.y = big ? -197 : -222);
    const keep = <T extends Actor>(a: T): T => { this.all.push(a); return a; };
    if (big) keep(skin(ctx, ENAMEL).panel({ x: 0, y: y - 6, width: 700, height: 152, style: 'dash', layer: 60 }));
    const pic = (image: string, x: number, layer: number, size = d): Actor => keep(ctx.world.spawn({ x, y, image, size: { width: size, height: size }, layer }));
    const x0 = big ? 0 : ASIDE, x = (i: number): number => x0 + (i - 2) * gap;
    pic('dial_speed', x(0), 62); this.kmh = keep(write(ctx, x(0), y - 18 * k, '0', 14 * k, { font: 'num', color: COLORS.cream, layer: 63 })); this.speed = pic('needle', x(0), 64);
    this.ball = keep(ctx.world.spawn({ x: x(1), y, sheet: { name: 'horizon', anim: 'p24' }, size: { width: 92 * k, height: 92 * k }, layer: 61 })); pic('dial_horizon', x(1), 62);
    pic('dial_height', x(2), 62); this.metres = keep(write(ctx, x(2), y - 18 * k, '0', 14 * k, { font: 'num', color: COLORS.cream, layer: 63 })); this.high = pic('needle', x(2), 64);
    pic('dial_climb', x(3), 62); this.climb = pic('needle', x(3), 64);
    pic('dial_back', x(4), 62); this.card = pic('dial_card', x(4), 63); pic('dial_plane', x(4), 64);
    // Throttle: a red knob in a slot. Flaps: two lamps.
    const gx = x0 - 2.5 * gap - 16 * k;
    keep(rect(ctx, gx, y, 15 * k, d * 0.92, '#14161bdd', 61, 7 * k));
    this.gas = keep(rect(ctx, gx, y, 26 * k, 15 * k, COLORS.red, 63, 6 * k));
    const fx = x0 + 2.5 * gap + 16 * k;
    keep(rect(ctx, fx, y, 20 * k, d * 0.62, '#14161bdd', 61, 8 * k));
    for (const i of [0, 1]) this.flaps.push(keep(rect(ctx, fx, y + (0.5 - i) * 30 * k, 12 * k, 20 * k, COLORS.gold, 62, 4 * k)));
  }

  update(look: Look, h: Hands, glass: number): void {
    if (this.made !== look) this.build(look);
    const p = this.trip.plane, v = p.air * 3.6, k = this.size;
    // The needles are a little lazy, as real ones are; `glass` is that share.
    const ease = (a: Actor, to: number): void => { const d = ((to - a.angle + 540) % 360) - 180; a.angle += d * glass; };
    ease(this.speed, 150 - (clamp(v, 0, 360) / 360) * 300);
    ease(this.high, -(p.p[1] / 1000) * 360);
    ease(this.climb, 90 - clamp(p.climb, -10, 10) * 15);
    ease(this.card, p.heading);
    ease(this.ball, p.bank);
    const pitch = Math.round(clamp(p.pitch, -24, 24)) + 24;
    if (pitch !== this.seen.pitch) { this.seen.pitch = pitch; this.ball.play(`p${pitch}`); }
    const kmh = String(Math.round(v)), m = String(Math.max(0, Math.round(p.p[1])));
    if (kmh !== this.seen.kmh) this.kmh.setText((this.seen.kmh = kmh));
    if (m !== this.seen.m) this.metres.setText((this.seen.m = m));
    this.gas.y = this.y + (h.throttle - 0.5) * 84 * k;
    this.flaps.forEach((a, i) => { a.alpha = h.flaps > i ? 1 : 0.25; });
  }
  hide(): void { this.all.forEach((a) => a.kill()); this.all = []; this.made = null; }
}

/** The chart in the corner. */
export class Chart {
  private me: Actor; private goal: Actor;
  private readonly w = 172;
  constructor(ctx: Ctx, private trip: Trip, private x = 380, private y = 196) {
    const h = (this.w * 9800) / 13600;
    skin(ctx, ENAMEL).panel({ x, y, width: this.w + 14, height: h + 14, style: 'card', layer: 60 });
    if (has('paper')) ctx.world.spawn({ x, y, image: 'paper', size: { width: this.w + 6, height: h + 6 }, layer: 61 });
    ctx.world.spawn({ x, y, image: 'chart', size: { width: this.w, height: h }, layer: 62 });
    this.goal = ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 6, color: '#ff9d1e' }, layer: 63 });
    this.me = ctx.world.spawn({ x, y, text: { text: '➤', size: 17, color: '#c8301e', outline: { color: '#fffaf0', width: 3 } }, layer: 64 });
  }
  update(): void {
    const p = this.trip.plane, g = this.trip.goal, h = (this.w * 9800) / 13600;
    const put = (a: Actor, v: V3): void => { const [x, y] = onChart(v[0], v[2], this.w); a.x = this.x + clamp(x, -this.w / 2, this.w / 2); a.y = this.y + clamp(y, -h / 2, h / 2); };
    put(this.me, p.p); this.me.angle = 90 - p.heading;
    this.goal.visible = Boolean(g);
    if (g) put(this.goal, g);
  }
}

/** Points to the next ring, field or circle: a small frame over it, or an arrow at the edge of the picture. */
export class Marker {
  private box: Actor[]; private arrow: Actor; private far: Actor; private text = '';
  constructor(ctx: Ctx) {
    this.box = [-1, 1].map((s) => write(ctx, 0, 0, s < 0 ? '[' : ']', 30, { font: 'num', color: '#ffe08a', outline: { color: COLORS.ink, width: 3 }, layer: 55 }));
    this.arrow = write(ctx, 0, 0, '➤', 34, { color: '#ffb52e', outline: { color: COLORS.ink, width: 4 }, layer: 55 });
    this.far = write(ctx, 0, 0, '', 17, { font: 'num', color: COLORS.cream, outline: { color: COLORS.ink, width: 3 }, layer: 55 });
  }
  update(view: View, goal: V3 | null, low: number): void {
    const p = view.trip.plane.p, d = goal ? Math.hypot(goal[0] - p[0], goal[1] - p[1], goal[2] - p[2]) : 0;
    const on = Boolean(goal) && d > 60;
    let s = on ? view.spot([goal![0], goal![1] + 8, goal![2]]) : null;
    if (s && (Math.abs(s.x) > 440 || s.y > 235 || s.y < low)) s = null;
    this.box.forEach((a, i) => { a.visible = Boolean(s); if (s) { a.x = s.x + (i ? 24 : -24); a.y = s.y; } });
    this.arrow.visible = on && !s; this.far.visible = on;
    if (!on) return;
    if (!s) {
      // Which way to turn, seen from above.
      const h = view.trip.plane.heading, to = (Math.atan2(goal![0] - p[0], goal![2] - p[2]) * 180) / Math.PI, turn = ((to - h + 540) % 360) - 180;
      const x = clamp(turn / 60, -1, 1) * 400, up = Math.abs(turn) < 30;
      this.arrow.x = x; this.arrow.y = 20; this.arrow.angle = up ? (goal![1] > p[1] ? 90 : -90) : turn > 0 ? 0 : 180;
      this.far.x = x; this.far.y = -14;
    } else { this.far.x = s.x; this.far.y = s.y - 28; }
    const t = d > 950 ? (d / 1000).toFixed(1) + ' km' : Math.round(d / 10) * 10 + ' m';
    if (t !== this.text) this.far.setText((this.text = t));
  }
}

/** What the club says, on a dark strip under the upper edge. */
/** A sentence, or one that names the keys, buttons or sticks in the player's hands. */
type Said = string | ((device: Ctx['input']['device']) => string);
export class Radio {
  private parts: Actor[] = []; private left = 0; private queue: [Said, number][] = []; private now: Said = ''; private device = '';
  constructor(private ctx: Ctx, private lang: Lang) {}
  say(text: Said, seconds = 7, now = false): void { if (now) { this.queue = []; this.left = 0; } this.queue.push([text, seconds]); }
  /** Say no more. */
  hush(): void { this.queue = []; this.left = 0; this.parts.forEach((p) => p.kill()); this.parts = []; }
  update(dt: number): void {
    this.left -= dt;
    const a = clamp(this.left * 2.5, 0, 1);
    for (const p of this.parts) p.alpha = Math.min(p.alpha + dt * 4, a);
    const { device } = this.ctx.input;
    if (this.left > 0 && device !== this.device) { this.device = device; if (typeof this.now !== 'string') this.show(this.now(device)); return; }
    if (this.left > 0 || !this.queue.length) return;
    const [said, seconds] = this.queue.shift()!;
    this.left = seconds; this.now = said; this.device = device;
    this.show(typeof said === 'string' ? said : said(device));
    hear(this.ctx, 'radio', { volume: 0.35 });
  }
  private show(text: string): void {
    this.parts.forEach((p) => p.kill());
    const wide = text.length * (this.lang === 'en' ? 9.4 : 19.5) + 44, width = Math.min(584, wide), lines = wide > 584 ? 2 : 1;
    const y = 232 - lines * 12;
    this.parts = [skin(this.ctx, ENAMEL).panel({ x: -26, y, width, height: 18 + lines * 26, style: 'glass', layer: 70 }), write(this.ctx, -26, y, text, this.lang === 'en' ? 18 : 19, { font: 'text', color: COLORS.cream, width: width - 26, layer: 71 })];
    for (const p of this.parts) p.alpha = 0;
  }
}

/** One short word in the middle that rises and goes. */
export function shout(ctx: Ctx, text: string, y = 92, color = '#ffe08a', size = 32): void {
  const a = write(ctx, 0, y, text, size, { color, outline: { color: COLORS.ink, width: 5 }, layer: 80 });
  a.scaleX = a.scaleY = 0.7;
  void a.tween({ scaleX: 1, scaleY: 1 }, 0.18, 'out').then(() => ctx.time.wait(1.3)).then(() => (a.alive ? a.tween({ alpha: 0, y: y + 22 }, 0.4) : undefined)).then(() => { if (a.alive) a.kill(); });
}
