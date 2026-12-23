// The slips of the guests, clock, points and the sign of the next lean; bars over fire and board; thumbs on glass.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Kitchen } from './kitchen';
import { Panel } from './panel';
import { DISHES, KEEP, type Galley, type Lean, type Order, type World } from './rules';
import { CREW, H, PAL, W } from './skin';
import type { Words } from './text';

const WAYS: Record<string, string[]> = { cut: ['b-cut'], boiled: ['b-pot'], fried: ['b-pan'] };
/** The steps to a thing on a plate: knife, pot, pan. */
const steps = (c: string): string[] => { const [f, s] = c.split('.'); return [...(s !== 'cut' && (f === 'fish' || f === 'potato') ? ['b-cut'] : []), ...WAYS[s]]; };

const SLIP = 112, TALL = 122;
/** One guest's slip: the dish, and what is on it with the steps it takes. */
class Slip {
  readonly p: Panel;
  private bar: Actor;
  private red = false;
  /** A light behind each food on the slip. */
  private lights: [string, Actor][] = [];
  x: number;
  constructor(ctx: Ctx, readonly id: number, dish: number, x: number) {
    const p = (this.p = new Panel(ctx, 40, 0)), y = H / 2 - TALL / 2 - 4, has = DISHES[dish].has, gap = Math.min(33, 104 / has.length);
    this.x = x;
    p.board(x, y, SLIP, TALL, 'ticket');
    p.picture(x, y + 21, 'dish' + dish, 70, 2);
    has.forEach((c, i) => {
      const cx = x + (i - (has.length - 1) / 2) * gap, way = steps(c);
      const light = p.dot(cx, y - 22, 17, PAL.gold, 1); light.visible = false; this.lights.push([c.split('.')[0], light]);
      p.picture(cx, y - 22, 'f-' + c.split('.')[0], 31, 3);
      way.forEach((b, k) => p.picture(cx + (k - (way.length - 1) / 2) * 14, y - 43, b, way.length > 1 ? 18 : 21, 4));
    });
    this.bar = p.plate(x, y + TALL / 2 - 7, SLIP - 16, 7, PAL.good, 3, 3);
  }
  light(food: string): void { for (const [f, a] of this.lights) a.visible = f === food; }
  show(x: number, o: Order, dt: number): void {
    const dx = (x - this.x) * Math.min(1, dt * 10); this.x += dx;
    for (const a of this.p.all) a.x += dx;
    const k = Math.max(0, o.left / o.full);
    if (k < 0.3 && !this.red) { this.red = true; const { x: bx, y } = this.bar; this.p.all.splice(this.p.all.indexOf(this.bar), 1); this.bar.kill(); this.bar = this.p.plate(bx, y, SLIP - 16, 7, PAL.red, 3, 3); }
    this.bar.scaleX = k; this.bar.x = this.x - ((SLIP - 16) * (1 - k)) / 2;
  }
}

export class Hud {
  private slips: Slip[] = [];
  readonly top: Panel;
  private clock: Actor; private points: Actor; private way: Actor; private wayBack: Actor[];
  private was = '';
  private bars: { back: Actor; fill: Actor; sign: Actor; red: Actor }[] = [];
  constructor(private ctx: Ctx, private g: Galley, private k: Kitchen, private w: Words, pause: () => void) {
    const p = (this.top = new Panel(ctx, 42, 0)), y = H / 2 - 32;
    p.board(W / 2 - 158, y, 172, 50, 'strip');
    this.clock = p.text(W / 2 - 200, y, '0:00', 28, PAL.paper, 'center', undefined, { font: 'number' });
    p.picture(W / 2 - 146, y, 'ic-star', 24);
    this.points = p.text(W / 2 - 108, y, '0', 28, PAL.paper, 'center', undefined, { font: 'number' });
    p.button(W / 2 - 34, y, 56, 54, 'side', pause);
    for (const d of [-6, 6]) p.plate(W / 2 - 34 + d, y, 6, 20, '#fff3dc', 3, 5);
    this.wayBack = [p.board(W / 2 - 128, y - 52, 232, 38, 'strip')];
    this.way = p.text(W / 2 - 128, y - 52, ' ', 19, PAL.paper);
  }
  update(w: World, lean: Lean, dt: number): void {
    // Slips.
    const list = w.orders;
    for (const s of [...this.slips]) if (!list.some((o) => o.id === s.id)) { s.p.close(); this.slips.splice(this.slips.indexOf(s), 1); }
    list.forEach((o, i) => {
      const x = -W / 2 + 8 + SLIP / 2 + i * (SLIP + 5);
      let s = this.slips.find((q) => q.id === o.id);
      if (!s) this.slips.push((s = new Slip(this.ctx, o.id, o.dish, x + 60)));
      s.show(x, o, dt);
    });
    const sec = Math.ceil(w.left), t = `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`, n = lean.wait > 0 && lean.wait < 7 ? Math.ceil(lean.wait) : 0;
    const d = lean.next.x > 0 ? 0 : lean.next.x < 0 ? 1 : lean.next.z > 0 ? 2 : 3, key = [t, w.score, n, d].join();
    if (key === this.was) return;
    this.was = key;
    this.clock.setText(t); this.points.setText(String(w.score));
    const on = n > 0; this.way.visible = on; for (const a of this.wayBack) a.visible = on;
    if (on) this.way.setText(`${['→', '←', '↑', '↓'][d]}  ${this.w.soon.replace('n', String(n))}${this.w.dirs[d]}${this.w.leans}`);
  }
  /** Shows on the first slip which food is meant; '' for none. */
  light(food: string): void { this.slips[0]?.light(food); }
  /** Where the slip of a guest who has just gone still hangs. */
  lost(w: World): number { return this.slips.find((s) => !w.orders.some((o) => o.id === s.id))?.x ?? -W / 2 + 90; }
  /** Bars over everything that takes its time. */
  work(w: World): void {
    let n = 0;
    for (const key in w.spots) {
      const i = +key, s = w.spots[i], c = this.g.sign(i); if (!'BOAS'.includes(c)) continue;
      const t = this.g.time(c), fire = c === 'O' || c === 'A', cooking = s.p > 0 && s.p < t, late = fire && this.g.level.burns ? (s.p - t) / KEEP : 0;
      if (!cooking && !(fire && s.p >= t && !s.i.c.endsWith('burnt'))) continue;
      const b = (this.bars[n++] ??= this.bar()), p = this.k.screen(i, 0.62);
      b.back.x = p.x; b.back.y = p.y; b.back.visible = b.fill.visible = cooking; b.sign.visible = !cooking && late < 0.6; b.red.visible = !cooking && late >= 0.6;
      if (cooking) { b.fill.scaleX = s.p / t; b.fill.x = p.x - 21 * (1 - s.p / t); b.fill.y = p.y; } else { b.sign.x = b.red.x = p.x; b.sign.y = b.red.y = p.y; }
    }
    for (; n < this.bars.length; n++) { const b = this.bars[n]; b.back.visible = b.fill.visible = b.sign.visible = b.red.visible = false; }
  }
  private bar(): Hud['bars'][number] {
    const at = (width: number, height: number, color: string, layer: number, radius: number): Actor => this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width, height, color, radius }, layer });
    const mark = (text: string, color: string): Actor => this.ctx.world.spawn({ x: 0, y: 0, text: { text, size: 27, color, bold: true, outline: { color: PAL.ink, width: 4 } }, layer: 32 });
    return { back: at(48, 11, PAL.ink, 30, 5), fill: at(42, 6, PAL.gold, 31, 3), sign: mark('✓', '#8ff0a0'), red: mark('!', '#ff8a5c') };
  }
  /** Names or numbers over the cooks. */
  tags: (Actor | null)[] = [null, null, null, null];
  name(i: number, look: number, text: string): void { this.tags[i]?.kill(); this.tags[i] = this.ctx.world.spawn({ x: 0, y: 0, text: { text, size: 17, color: CREW[look], font: 'text', outline: { color: PAL.ink, width: 4 } }, layer: 29 }); }
}

/** What a player wants this frame: a direction, and whether the button went down. */
export interface Wish { x: number; y: number; act: boolean }

/** Fingers of one player inside their part of the glass: drag to walk, tap to take and put. */
export class Thumb {
  private id = -1; private ox = 0; private oy = 0; private far = 0; private t = 0;
  private base: Actor; private knob: Actor; private button: Actor[] = [];
  /** `word` stands on the button that a player who is alone on the glass sees at the right. */
  constructor(ctx: Ctx, private zone: { x0: number; y0: number; x1: number; y1: number }, private split: boolean, color: string, word: string) {
    this.base = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 52, color: color + '88' }, layer: 38 });
    this.knob = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 24, color: color + 'cc' }, layer: 39 });
    this.base.visible = this.knob.visible = false;
    if (split) this.button = [ctx.world.spawn({ x: W / 2 - 96, y: -H / 2 + 108, shape: { kind: 'circle', radius: 50, color: color + 'b0' }, layer: 38 }), ctx.world.spawn({ x: W / 2 - 96, y: -H / 2 + 108, text: { text: word, size: 20, color: PAL.paper, font: 'text', outline: { color: PAL.ink, width: 4 } }, layer: 39 })];
    this.idle(ctx);
  }
  /** Where the fingers belong, while none is down. */
  private idle(ctx: Ctx): void {
    const on = this.split && ctx.input.device === 'touch';
    for (const a of this.button) a.visible = on;
    this.base.visible = this.knob.visible = on;
    this.base.x = this.knob.x = -W / 2 + 96; this.base.y = this.knob.y = -H / 2 + 108;
  }
  read(ctx: Ctx, dt: number): Wish {
    const out: Wish = { x: 0, y: 0, act: false }, z = this.zone; let mine = false;
    for (const f of ctx.input.pointers) {
      if (f.pressed && f.x >= z.x0 && f.x < z.x1 && f.y >= z.y0 && f.y < z.y1) {
        // Alone on the glass the right side is the button; otherwise a second finger or a tap is.
        if (this.id >= 0 || (this.split && f.x > W * 0.14)) { out.act = true; continue; }
        this.id = f.id; this.ox = f.x; this.oy = f.y; this.far = 0; this.t = 0;
      }
      if (f.id !== this.id) continue;
      mine = f.down; this.t += dt;
      const dx = f.x - this.ox, dy = f.y - this.oy, d = Math.hypot(dx, dy); this.far = Math.max(this.far, d);
      if (!f.down) { if (this.far < 14 && this.t < 0.3) out.act = true; break; }
      if (d > 52) { this.ox += dx * (1 - 52 / d); this.oy += dy * (1 - 52 / d); }
      if (d > 9) { const k = Math.min(1, d / 34) / d; out.x = dx * k; out.y = dy * k; }
      this.base.x = this.ox; this.base.y = this.oy; this.knob.x = f.x; this.knob.y = f.y;
    }
    if (!mine) this.id = -1;
    if (mine && this.far > 9) this.base.visible = this.knob.visible = true; else this.idle(ctx);
    return out;
  }
}
