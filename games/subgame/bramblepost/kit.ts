// Bramblepost, the tools of the flat screen: letters, pictures, buttons, panels, small animations, the names of keys, and
// the frame that goes from button to button for people with a gamepad or a keyboard.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { CREAM, EDGE_COLOR, GOLD, H, INK, SIZES, STYLE, W } from './look';
import { pick, WORDS, type Lang, type Line } from './words';

export type Kind = 'red' | 'blue' | 'paper';
export const L = { mark: 12, fx: 20, hud: 30, shade: 80, panel: 90 };
export const ease = (k: number): number => 1 - (1 - k) * (1 - k);
/** The name of the key, button or place on the screen for every deed, by device: a key of words.ts or the letter itself. */
const KEYS: Record<string, [keys: string, pad: string, touch: string]> = {
  move: ['WASD', 'stickL', 'ring'], look: ['mouse', 'stickR', 'drag'], jump: ['space', 'A', 'bJump'], light: ['mouseL', 'X', 'bLight'], heavy: ['mouseR', 'Y', 'bHeavy'], dodge: ['Shift', 'B', 'bDodge'], horn: ['Q', 'RB', 'bHorn'], use: ['E', 'LB', 'bLight'], map: ['M', 'RT', 'map'],
};

interface Spot { x: number; y: number; w: number; h: number; layer: number; fn: () => void; actor: Actor }

export class Screen {
  readonly ctx: Ctx; readonly lang: Lang; readonly fx: Fx; readonly skin: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private spots: Spot[] = []; private at: Spot | null = null; private frame: Actor[] = []; private held = 0; private fresh = false;
  /** What going back does here: the innermost one counts. */
  backs: (() => void)[] = [];
  /** False while sticks and buttons belong to the courier. */
  browse = true;

  constructor(ctx: Ctx) {
    this.ctx = ctx; this.fx = fx(ctx, { layer: L.fx, limit: 200 }); this.skin = skin(ctx, STYLE);
    const l = ctx.platform.lang.slice(0, 2); this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
  }
  say(key: string, value: string | number = '', second: string | number = ''): string { return pick(WORDS[key] ?? [key, key, key], this.lang).replace('#', String(value)).replace('@', String(second)); }
  pick(line: Line): string { return pick(line, this.lang); }
  /** What to press for a deed, on the device in hand. */
  key(deed: string): string { const k = KEYS[deed][{ keys: 0, pad: 1, touch: 2 }[this.ctx.input.device]]; return WORDS[k] ? this.say(k) : k; }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait, span, fn, done }); }); }
  private tick(dt: number): void {
    this.steer(dt);
    const playing = this.anims; this.anims = [];
    for (const a of playing) { if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); } if (a.t >= 1) a.done(); else this.anims.push(a); }
  }

  // ───────── the frame ─────────
  /** Left stick, cross or arrows move the frame; jump, use, strike or Enter press the button in it; dodge or Escape go back. */
  private steer(dt: number): void {
    const { input } = this.ctx;
    this.spots = this.spots.filter((s) => s.actor.alive);
    if (!this.browse) { this.hideFrame(); this.at = null; this.fresh = true; return; }
    // The press that opened a panel must not also press something on it.
    if (this.fresh) { this.fresh = false; return; }
    const keys = input.device !== 'touch', top = this.spots.reduce((n, s) => Math.max(n, s.actor.visible ? s.layer : -1), -1), open = this.spots.filter((s) => s.layer === top && s.actor.visible);
    if (this.at && !open.includes(this.at)) { this.hideFrame(); this.at = null; }
    // The first button is marked from the beginning, so that everybody without a mouse sees where they are.
    if (keys && !this.at && open.length) this.focus(open[0]);
    const s = input.stick('move');
    if (Math.hypot(s.x, s.y) > 0.55) { this.held -= dt; if (this.held <= 0) { this.held = this.held < -0.5 ? 0.38 : 0.17; if (this.at) this.step(open, s.x, s.y); } } else this.held = -1;
    if ((input.pressed('jump') || input.pressed('use') || (input.pressed('light') && input.device !== 'keys')) && this.at) { const b = this.at; this.ctx.audio.play('tap'); this.fresh = true; b.fn(); return; }
    if (input.pressed('menu') || input.pressed('dodge')) { this.fresh = true; this.backs[this.backs.length - 1]?.(); }
  }
  private step(open: Spot[], x: number, y: number): void {
    const from = this.at!; let best: Spot | null = null, d = 1e9;
    for (const s of open) {
      if (s === from) continue;
      // Along the way counts less than aside of it.
      const l = Math.hypot(x, y), dx = s.x - from.x, dy = s.y - from.y, on = (dx * x + dy * y) / l, off = Math.abs(dx * y - dy * x) / l;
      if (on < 12 || off > on * 2.6) continue;
      const e = on + off * 2.2; if (e < d) { d = e; best = s; }
    }
    if (best) this.focus(best);
  }
  private hideFrame(): void { for (const a of this.frame) if (a.alive) a.kill(); this.frame = []; }
  private focus(s: Spot): void {
    this.hideFrame(); this.at = s; const w = s.w + 14, h = s.h + 14, t = 6;
    for (const [x, y, fw, fh] of [[0, h / 2, w, t], [0, -h / 2, w, t], [w / 2, 0, t, h], [-w / 2, 0, t, h]]) this.frame.push(this.box(s.x + x, s.y + y, fw + (fw > fh ? t : 0), fh, GOLD, s.layer + 2, 3));
  }

  // ───────── things on the flat screen ─────────
  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor { const [width, height] = SIZES[name]; return this.ctx.world.spawn({ x, y, image: name, size: { width: width * scale, height: height * scale }, layer }); }
  box(x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer }); }
  plate(x: number, y: number, width: number, height: number, layer: number): Actor { return this.skin.panel({ x, y, width, height, style: 'plate', layer }); }
  /** Quiet words; light ones carry a dark edge. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x, y, layer, text: { text, size, color, font: 'body', align: 'center', ...(color === CREAM || color === GOLD ? { outline: { color: EDGE_COLOR, width: 4 } } : {}), ...more } });
  }
  /** Quiet words that begin at x. */
  left(x: number, y: number, text: string, size: number, color: string, layer: number, width = 520): Actor { return this.text(x + width / 2, y, text, size, color, layer, { align: 'left', width }); }
  /** New words, only when they really are new. */
  set(a: Actor, text: string): void { if (a.state.said === text) return; a.state.said = text; a.setText(text); }
  /** Letters like on an old post office: titles, names, numbers. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor {
    return this.ctx.world.spawn({ x, y, layer, text: { text, size, color, font: this.font(text), align: 'center', ...(color === INK || color === '#c23a22' ? {} : { outline: { color: EDGE_COLOR, width: Math.max(4, Math.round(size / 9)) }, shadow: { color: '#00000088', dy: -Math.max(2, Math.round(size / 16)), blur: 4 } }), ...more } });
  }
  font(text: string): string { return this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign'; }
  /** Letters no larger than fit into this width. */
  fit(text: string, size: number, width: number): number { let wide = 0; for (const c of text) wide += c < '\u2000' ? 0.6 : 1.02; return Math.min(size, width / Math.max(1, wide)); }
  button(x: number, y: number, width: number, height: number, label: string, kind: Kind, tag: string, layer: number, fn: () => void): Actor {
    const base = kind === 'paper' ? STYLE.button! : { ...STYLE.button!, ...STYLE.buttons![kind] };
    const b = this.skin.button({ x, y, width, height, label, layer, tags: ['button', tag], onTap: fn, style: { ...base, text: { ...base.text, ...(kind === 'paper' ? { color: INK, outline: undefined } : {}), size: this.fit(label, height * 0.4, width - 56), font: this.font(label) } } });
    this.spots.push({ x, y, w: width, h: height, layer, fn, actor: b.actor });
    return b.actor;
  }
  /** Something else that can be pressed. */
  spot(actor: Actor, w: number, h: number, fn: () => void): void { actor.onTap(fn); this.spots.push({ x: actor.x, y: actor.y, w, h, layer: L.panel + 1, fn, actor }); }
}

/** A sheet of letter paper over a darkened land. Everything put on it goes when it closes. */
export class Panel {
  parts: Actor[] = []; readonly s: Screen; private layer: number;
  constructor(s: Screen, w: number, h: number, title: string, back: () => void = () => undefined, y = 0) {
    this.s = s; this.layer = L.panel + s.backs.length * 20; s.backs.push(back);
    const shade = s.box(0, 0, W * 2, H * 1.5, '#141018', this.layer - 10); shade.alpha = 0;
    void s.run(0.2, (k) => { if (shade.alive) shade.alpha = 0.5 * k; });
    this.parts.push(shade, s.skin.panel({ x: 0, y, width: w, height: h, layer: this.layer }));
    if (title) this.sign(0, y + h / 2 - 78, title, s.fit(title, 46, w - 150), INK);
  }
  add(a: Actor): Actor { this.parts.push(a); return a; }
  sign(x: number, y: number, text: string, size: number, color: string, more: Partial<TextDef> = {}): Actor { return this.add(this.s.sign(x, y, text, size, color, this.layer + 1, more)); }
  text(x: number, y: number, text: string, size: number, color: string, width?: number): Actor { return this.add(this.s.text(x, y, text, size, color, this.layer + 1, width ? { width } : {})); }
  left(x: number, y: number, text: string, size: number, color: string, width?: number): Actor { return this.add(this.s.left(x, y, text, size, color, this.layer + 1, width)); }
  button(x: number, y: number, w: number, h: number, label: string, kind: Kind, tag: string, fn: () => void): Actor { return this.add(this.s.button(x, y, w, h, label, kind, tag, this.layer + 1, fn)); }
  pic(name: string, x: number, y: number, scale = 1, up = 1): Actor { return this.add(this.s.pic(name, x, y, this.layer + up, scale)); }
  close(): void { if (!this.parts.length) return; for (const a of this.parts) if (a.alive) a.kill(); this.parts = []; this.s.backs.pop(); }
}
