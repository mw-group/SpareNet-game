// Letters, panels, and pages that finger, mouse, keys and gamepad can all use. The colours are in look.ts.
import type { Actor, Color, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Skin } from '../../../engine/api/skin';
import { INK, LABEL, SHADE, SIZE, STYLE } from './look';

export let sk: Skin;
export const dress = (ctx: Ctx): void => { sk = skin(ctx, STYLE); };
export type Lang = 0 | 1 | 2;
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 1 : ctx.platform.lang.startsWith('zh') ? 2 : 0);
export const say = (l: Line, lang: Lang, ...v: (string | number)[]): string => l[lang].replace(/\{(\d)\}/g, (_, i: string) => String(v[Number(i)] ?? ''));

export type More = Partial<TextDef> & { /** Shrinks to this width. */ room?: number; /** Breaks lines at this width. */ wrap?: number };
/** Breaks Chinese and Japanese into even lines, after a mark where there is one, never before one. */
export function broken(text: string, per: number): string {
  if (/^[\x00-\u02ff\u2010-\u2026]*$/.test(text) || text.includes('\n')) return text; const c = [...text], wide = c.map((q) => (q < '\u0300' ? 0.58 : 1)), sum = wide.reduce((a, b) => a + b, 0); if (sum <= per) return text;
  const ideal = sum / Math.ceil(sum / per), cost: number[] = [0], from: number[] = [0], no = '。，、：；！？」』”’）…ーゃゅょっぁぃぅぇぉャュョッァィゥェォ!?,.%';
  for (let i = 1; i <= c.length; i++) {
    cost[i] = 1e9; from[i] = 0; let w = 0; const end = i === c.length, bad = !end && (no.includes(c[i]) || '「『“（'.includes(c[i - 1]) || (/[\w.]/.test(c[i]) && /[\w.]/.test(c[i - 1]))), gap = end || '。！？'.includes(c[i - 1]) || '」』”'.includes(c[i - 1]) ? 0 : '，、：；'.includes(c[i - 1]) || c[i - 1] === ' ' ? 2 : 16; if (bad) continue;
    for (let j = i - 1; j >= 0; j--) { w += wide[j]; if (w - ('。，、！？」”'.includes(c[i - 1]) ? 0.5 : 0) > per) break; const v = cost[j] + gap + 5 + ((w - ideal) / per) ** 2 * 22; if (v < cost[i]) { cost[i] = v; from[i] = j; } }
  }
  if (cost[c.length] >= 1e9) return text; const out: string[] = []; for (let i = c.length; i > 0; i = from[i]) out.unshift(c.slice(from[i], i).join('').trim()); return out.join('\n');
}
export function write(ctx: Ctx, x: number, y: number, text: string, size: number, color: Color, layer: number, more: More = {}): Actor {
  const { room, wrap, ...look } = more, t = wrap ? broken(text, Math.floor(wrap / size)) : text;
  const a = ctx.world.spawn({ x, y, layer, text: { text: t, size, color, font: 'text', align: 'center', ...(wrap ? { width: wrap } : {}), ...look } });
  if (room && a.width > room) a.scaleX = a.scaleY = room / a.width;
  if (!wrap && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2; if (!wrap && look.align === 'right') a.x = x - (a.width * a.scaleX) / 2;
  return a;
}
interface Spot { x: number; y: number; w: number; h: number; fn: () => void }

export class Page {
  private all: { kill(): void }[] = []; private spots: Spot[] = []; private mark: Actor | null = null; private at = 0; private held = true; private age = 0; private dead = false;
  back: (() => void) | null = null;
  constructor(readonly ctx: Ctx, readonly base = 200) {}
  keep<A extends { kill(): void }>(a: A): A { this.all.push(a); return a; }
  shade(alpha = 0.6): void { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, layer: this.base - 2, shape: { kind: 'rect', width: SIZE[0] * 2, height: SIZE[1] * 2, color: SHADE } })); a.alpha = 0; void a.tween({ alpha }, 0.18); a.onTap(() => undefined); }
  panel(x: number, y: number, width: number, height: number, style = 'card', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: this.base + lift })); }
  text(x: number, y: number, text: string, size: number, color: Color = INK, more: More = {}): Actor { return this.keep(write(this.ctx, x, y, text, size, color, this.base + 4, more)); }
  image(x: number, y: number, image: string, scale = 1, lift = 3): Actor { const a = this.keep(this.ctx.world.spawn({ x, y, image, layer: this.base + lift })); a.scaleX = a.scaleY = scale; return a; }
  button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style = 'side', size = 28): Actor {
    const a = this.panel(x, y, w, h, style, 1); if (label) this.text(x, y + 2, label, size, LABEL[style] ?? INK, { room: w - 24 }); this.spot(x, y, w, h, fn, a); return a;
  }
  spot(x: number, y: number, w: number, h: number, fn: () => void, on: Actor): void {
    const s = { x, y, w, h, fn }; this.spots.push(s); on.onTap(() => { if (this.age > 0.2 && !this.dead) { this.at = this.spots.indexOf(s); this.press(s); } });
  }
  private press(s: Spot): void { this.ctx.audio.play('tap', { volume: 0.6 }); s.fn(); }
  /** For a page that is there from the start: takes presses at once. */
  awake(): this { this.age = 1; return this; }
  first(i: number): this { this.at = Math.max(0, i); return this; }
  get place(): number { return this.at; }
  get size(): number { return this.spots.length; }
  get shown(): boolean { return this.mark !== null; }
  unpoint(): void { this.mark?.kill(); this.mark = null; }
  update(dt: number): void {
    if (this.dead) return; this.age += dt; const { input } = this.ctx, m = input.stick('move'), l = input.stick('look'), v = Math.hypot(m.x, m.y) > Math.hypot(l.x, l.y) ? m : l;
    if (Math.hypot(v.x, v.y) < 0.4) this.held = false;
    else if (!this.held && this.spots.length) {
      this.held = true;
      if (this.mark) {
        const c = this.spots[Math.min(this.at, this.spots.length - 1)], x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y); let best = -1, least = 1e9;
        this.spots.forEach((k, i) => { const dx = k.x - c.x, dy = k.y - c.y, along = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x); if (along > 8 && along + off * 2 < least) { best = i; least = along + off * 2; } });
        if (best >= 0) this.at = best;
      }
      this.point();
    }
    if (input.device === 'touch' && this.mark) this.unpoint(); if (this.age < 0.2) return;
    if (this.back && (input.pressed('pause') || input.pressed('back'))) { this.ctx.audio.play('tap', { volume: 0.6 }); this.back(); return; }
    if ((input.pressed('ok') || (this.easy && input.pressed('hard'))) && this.spots.length) this.press(this.spots[Math.min(this.at, this.spots.length - 1)]);
  }
  /** The drum button (A on a pad, Space) presses too; not where it is a drum. */
  easy = true;
  point(): this { const s = this.spots[Math.min(this.at, this.spots.length - 1)]; this.mark?.kill(); this.mark = s && this.ctx.input.device !== 'touch' ? sk.panel({ x: s.x, y: s.y - 1, width: s.w + 14, height: s.h + 14, style: 'pick', layer: this.base + 0.5 }) : null; return this; }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}
/** Loads the save, with what is new in this version filled in. */
export const load = <T extends object>(ctx: Ctx, fresh: T): T => JSON.parse(JSON.stringify({ ...fresh, ...ctx.save.get<Partial<T>>('all', {}) })) as T;
export const store = (ctx: Ctx, k: object): void => ctx.save.set('all', k);
