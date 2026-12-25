// The tools of the scenes: time, words, buttons that finger, mouse, keys and gamepad all reach, sheets over the play.
// It draws nothing by itself: plates and fonts come from the game (`Look`).

import type { Actor, Ctx } from '../../../engine/api/core';

export interface Look {
  ink: string; soft: string; pale: string; ring: string;
  /** The picture of a plate of this size. */
  plate(kind: string, w: number, h: number): string;
  /** Font and size factor for running words and for signs, per language. */
  body(lang: string): [font: string, size: number]; sign(lang: string): [font: string, size: number];
  hear(name: 'tap' | 'move' | 'nope'): void;
}
export type Lang = 'en' | 'ja' | 'zh';

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const ease = (k: number): number => k * k * (3 - 2 * k);
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

/** How wide a letter of the round fonts is, a little generous. */
function wide(c: string): number {
  if (c >= '\u2e80') return 1;
  if ('ijl.,;:!\'|()[] '.indexOf(c) >= 0) return 0.36;
  if ('frt"-'.indexOf(c) >= 0) return 0.5;
  if ('mwMW…—−+'.indexOf(c) >= 0) return 0.96;
  return c >= 'A' && c <= 'Z' ? 0.78 : 0.65;
}
export const lengthOf = (text: string, size: number): number => { let n = 0; for (const c of text) n += wide(c); return n * size; };
/** Breaks a text into lines: words stay whole, Japanese and Chinese never begin a line with a closing mark. */
export function wrap(text: string, size: number, width: number): string {
  const out: string[] = [];
  for (const part of text.split('\n')) {
    let line = '', used = 0;
    for (const b of part.match(/[^\s\u2e80-\uffff“”‘’…]+(?:’[a-z]+)*\s*|[“‘「『（《]*[\s\S][”’」』）》。、，！？：；…ー]*\s*/g) ?? []) {
      const n = lengthOf(b.replace(/\s+$/, ''), size);
      if (line && used + n > width) {
        // Without spaces between words a line rather ends at a mark than inside a word.
        let cut = 0; for (const m of line.matchAll(/[、。，！？：；」』”…]+(?![、。，！？：；」』”…])/g)) { const at = m.index! + m[0].length; if (at < line.length && lengthOf(line.slice(0, at), size) > width * 0.42) cut = at; }
        const rest = cut ? line.slice(cut) : ''; if (cut) line = line.slice(0, cut); out.push(line.replace(/\s+$/, '')); line = rest; used = lengthOf(rest, size);
      }
      line += b; used += lengthOf(b, size);
    }
    out.push(line);
  }
  return out.join('\n');
}

export interface Spot { x: number; y: number; w: number; h: number; layer: number; go: () => void; deep: number; tag: string; alive: () => boolean; born: number; big?: (k: number) => void; k: number; focus?: () => void; /** The game itself shows that it is chosen. */ bare?: boolean }
export interface Button { all: Actor[]; spot: Spot; kill(): void }
/** What has only just appeared cannot be pressed yet. */
const FRESH = 0.3;


export class Stage {
  readonly ctx: Ctx; readonly look: Look; readonly lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: { fn: (dt: number) => void; alive: () => boolean }[] = [];
  private spots: Spot[] = [];
  /** Sheets lying over each other: only what belongs to the topmost can be pressed. */
  deep = 0;
  at: Spot | null = null;
  /** While true, buttons made now can be pressed at once: the same panel, drawn again. */
  redraw = false;
  private ring: Actor; private floor: Actor; private pushed = false; private last = { x: 1e9, y: 1e9 }; private hover = false;
  /** The stick moves the choice; a game that needs the stick itself turns this off while playing. */
  steer = true;
  onBack: (() => void) | null = null;
  /** A press that no button took. */
  onGround: ((x: number, y: number) => void) | null = null;
  /** Names of the actions that steer, choose and go back. */
  static stick = 'move'; static stick2 = 'move2'; static use = 'use'; static back = 'pause';
  /** A second key each that means the same in menus. */
  static use2 = 'use'; static back2 = 'undo';

  constructor(ctx: Ctx, look: Look) {
    this.ctx = ctx; this.look = look;
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: look.ring, radius: 14 } });
    this.ring.visible = false; this.floor = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: '#ef7f2e', radius: 10 } }); this.floor.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => this.tick(dt) });
  }

  each(fn: (dt: number) => void, alive: () => boolean = () => true): void { this.tickers.push({ fn: fn, alive: alive }); }
  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> { return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: Math.max(0.001, span), fn: fn, done: done }); }); }
  wait(seconds: number): Promise<void> { return this.run(seconds, () => undefined); }
  private tick(dt: number): void {
    this.tickers = this.tickers.filter((t) => t.alive());
    for (const t of this.tickers) t.fn(dt);
    const playing = this.anims; this.anims = [];
    for (const a of playing) { if (a.wait > 0) a.wait -= dt; else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); } if (a.t >= 1) a.done(); else this.anims.push(a); }
    this.press(dt);
  }

  // ───────── pressing ─────────

  spot(s: { x: number; y: number; w: number; h: number; layer: number; go: () => void; tag?: string; alive: () => boolean; big?: (k: number) => void; focus?: () => void; bare?: boolean }): Spot {
    const made: Spot = { ...s, tag: s.tag ?? '', deep: this.deep, born: this.redraw ? -9 : this.ctx.time.now, k: 0 };
    this.spots.push(made);
    // So that an automatic player can find it.
    if (made.tag) { const mark = this.ctx.world.spawn({ x: s.x, y: s.y, tags: ['button', made.tag] }); this.each(() => { if (made.alive()) { mark.x = made.x; mark.y = made.y; } else mark.kill(); }, () => mark.alive); }
    return made;
  }
  /** The button that is meant when nothing is chosen. */
  first = '';
  lead(tag: string): void { this.first = tag; this.at = this.open().find((v) => v.tag === tag) ?? null; }
  /** Keeps the choice on the same button after buttons have been made anew. */
  focusOn(tag: string): void { this.at = this.open().find((v) => v.tag === tag) ?? this.at; }
  private open(): Spot[] { return this.spots.filter((v) => v.deep === this.deep && v.alive()); }
  /** Whether a point lies on a button that can be pressed now. */
  over(x: number, y: number): boolean { return !!this.under(x, y); }
  private under(x: number, y: number): Spot | undefined { return this.open().filter((v) => Math.abs(x - v.x) <= v.w / 2 && Math.abs(y - v.y) <= v.h / 2).sort((a, b) => b.layer - a.layer)[0]; }
  private press(dt: number): void {
    const { input } = this.ctx, one = input.stick(Stage.stick), two = input.stick(Stage.stick2), st = { x: clamp(one.x + two.x, -1, 1), y: clamp(one.y + two.y, -1, 1) }, push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed, p = input.pointer;
    this.pushed = push;
    this.spots = this.spots.filter((v) => v.alive());
    if (this.at && !(this.at.alive() && this.at.deep === this.deep)) this.at = null;
    const young = (v: Spot): boolean => this.ctx.time.now - v.born < FRESH;
    if (p.pressed) { this.at = null; const hit = this.under(p.x, p.y); if (hit) { if (!young(hit)) hit.go(); } else this.onGround?.(p.x, p.y); }
    else if ((input.pressed(Stage.use) || input.pressed(Stage.use2)) && (this.steer || this.deep)) { const v = this.at ?? this.open().find((o) => o.tag === this.first) ?? this.open()[0]; if (v && !young(v)) v.go(); }
    else if (input.pressed(Stage.back) || (this.steer || this.deep) && input.pressed(Stage.back2)) this.onBack?.();
    else if (fresh && (this.steer || this.deep)) { this.hover = false; this.shift(st.x, st.y); }
    // The mouse only has to lie on a button to light it.
    if (input.device === 'keys' && (p.x !== this.last.x || p.y !== this.last.y)) { if (this.last.x < 1e8) this.hover = true; this.last = { x: p.x, y: p.y }; }
    const over = this.hover && input.device === 'keys' ? this.under(p.x, p.y) : undefined, v = input.device === 'touch' || (!this.steer && !this.deep) ? null : this.at;
    for (const s of this.spots) { const to = s === over || s === v ? 1 : 0; if (s.k !== to) { s.k = clamp(s.k + (to ? dt : -dt) * 9, 0, 1); s.big?.(s.k); } }
    const low = !!v && v.layer < 0; this.ring.visible = !!v && !over && !low && !v.bare && v.w < 2000; this.floor.visible = low && !over && !v.bare;
    if (v) { this.ring.x = v.x; this.ring.y = v.y; this.ring.layer = v.layer - 1; this.ring.scaleX = (v.w + 12) / 100; this.ring.scaleY = (v.h + 12) / 100; if (low) { this.floor.x = v.x; this.floor.y = v.y; this.floor.layer = v.layer - 1; this.floor.scaleX = v.w / 100; this.floor.scaleY = v.h / 100; } }
  }
  private shift(dx: number, dy: number): void {
    const open = this.open();
    if (!open.length) return;
    let best = this.at ? null : open.find((o) => o.tag === this.first) ?? open[0], far = 1e9;
    if (this.at) for (const v of open) { const x = v.x - this.at.x, y = v.y - this.at.y, along = x * dx + y * dy, side = Math.abs(x * dy - y * dx); if (v !== this.at && along > 12 && along + side * 2.2 < far) { far = along + side * 2.2; best = v; } }
    if (best) { this.at = best; this.look.hear('move'); best.focus?.(); }
  }

  // ───────── things to look at ─────────

  pic(name: string, x: number, y: number, layer: number, size?: { width: number; height: number }): Actor { return this.ctx.world.spawn({ x: x, y: y, image: name, layer: layer, ...(size ? { size: size } : {}) }); }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }); }
  dot(x: number, y: number, r: number, color: string, layer: number): Actor { return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: r, color: color }, layer: layer }); }
  private words(kind: 'body' | 'sign', x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number }): Actor {
    const [font, f] = this.look[kind](this.lang), s = size * f, long = Math.max(...text.split('\n').map((t) => lengthOf(t, s))) + s, off = o.align === 'left' ? long / 2 : o.align === 'right' ? -long / 2 : 0;
    // Words are placed by their middle: words that start or end at x get a box as long as they are.
    return this.ctx.world.spawn({ x: x + off, y: y, layer: layer, text: { text: text, size: s, color: color, font: font, align: o.align ?? 'center', ...(off ? { width: long } : {}), ...(o.line ? { outline: { color: o.line, width: o.width ?? Math.max(2, Math.round(size / 12)) } } : {}) } });
  }
  text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return this.words('body', x, y, text, size, color, layer, o); }
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, o: { align?: 'left' | 'center' | 'right'; line?: string; width?: number } = {}): Actor { return this.words('sign', x, y, text, size, color, layer, o); }
  wrapped(text: string, size: number, width: number): string {
    const z = size * this.look.body(this.lang)[1]; let best = wrap(text, z, width); const rows = best.split('\n').length;
    // No single word is left alone on the last line.
    for (let k = 0.92; k > 0.6 && lengthOf(best.slice(best.lastIndexOf('\n') + 1), z) < width * 0.4 && best.includes('\n'); k -= 0.08) { const t = wrap(text, z, width * k); if (t.split('\n').length > rows) break; best = t; } return best;
  }
  plate(kind: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.pic(this.look.plate(kind, w, h), x, y, layer); }

  button(o: { x: number; y: number; w: number; h: number; label?: string; icon?: string; iconSize?: number; note?: string; layer: number; tag: string; go: () => void; kind?: string; color?: string; off?: boolean; size?: number; focus?: () => void }): Button {
    const all: Actor[] = [this.plate(o.kind ?? 'button', o.x, o.y, o.w, o.h, o.layer)], face = all[0], ink = o.color ?? this.look.ink, room = o.w - 30 - (o.icon && o.label ? o.h * 0.7 : 0), shift = o.icon && o.label ? o.h * 0.34 : 0;
    if (o.icon) { const s = o.iconSize ?? o.h * 0.62; all.push(this.pic(o.icon, o.label ? o.x - o.w / 2 + 14 + s / 2 : o.x, o.y, o.layer + 1, { width: s, height: s })); }
    if (o.label) {
      // A long label stands in two rows before it gets too small to read on a phone.
      const f = this.look.body(this.lang)[1], fit = (t: string): number => Math.min(o.size ?? 27, room / Math.max(1, lengthOf(t, f))); let label = o.label, size = fit(label);
      if (size < 25 && !o.note) label.split(' ').forEach((_, i, w) => { if (!i) return; const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '), two = Math.min(fit(a), fit(b), o.h * 0.38); if (two > size) { size = two; label = a + '\n' + b; } });
      all.push(this.text(o.x + shift, o.y + (o.note ? o.h * 0.15 : 1), label, size, ink, o.layer + 1));
    }
    if (o.note) all.push(this.text(o.x + shift, o.y - o.h * 0.25, o.note, Math.min(24, room / Math.max(1, lengthOf(o.note, 1))), ink, o.layer + 1));
    if (o.off) for (const a of all) a.alpha = 0.5;
    let home: number[][] | null = null;
    let busy = false;
    const grow = (k: number): void => { const from = home ??= all.map((a) => [a.x - o.x, a.y - o.y]); all.forEach((a, i) => { if (a.alive) { a.scaleX = a.scaleY = k; a.x = spot.x + from[i][0] * k; a.y = spot.y + from[i][1] * k; } }); };
    const go = (): void => {
      if (busy) return;
      if (o.off) { this.look.hear('nope'); return; }
      busy = true; this.look.hear('tap');
      void this.run(0.09, (k) => grow(1 - 0.05 * Math.sin(k * Math.PI))).then(() => { busy = false; if (face.alive) o.go(); });
    };
    const spot = this.spot({ x: o.x, y: o.y, w: o.w, h: Math.max(o.h, 56), layer: o.layer, go: go, tag: o.tag, alive: () => face.alive && face.visible, big: (k) => { if (!busy) grow(1 + 0.04 * k); }, focus: o.focus });
    return { all: all, spot: spot, kill: () => { for (const a of all) if (a.alive) a.kill(); } };
  }
}

/** Things that go together, so that a sheet can be cleared in one go. */
export class Heap {
  private all: { kill(): void }[] = [];
  get busy(): boolean { return this.all.length > 0; }
  add<T extends { kill(): void }>(a: T): T { this.all.push(a); return a; }
  clear(): void { for (const a of this.all) a.kill(); this.all = []; }
}
