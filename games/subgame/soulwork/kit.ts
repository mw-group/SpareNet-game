// The flat screen: letters, bars, and sheets with rows one goes through with the finger, the mouse, the keys or a gamepad.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { pick, WORDS, type Lang, type Line } from './words';

export const W = 1280, H = 720;
/** Ink on old paper; the one warm colour is that of the lamps, red is the colour of a seal. */
export const INK = '#24211e', FAINT = '#6b655c', AMBER = '#95500f', PAPER = '#e9e4d9', RED = '#9c3226', GREEN = '#66715c';
export const L = { hud: 30, big: 60, shade: 80, sheet: 90 };
/** Keys, buttons of a gamepad and places on the glass, by what they do. */
const KEYS: Record<string, [keys: string, pad: string, touch: string]> = {
  move: ['wasd', 'stickL', 'ring'], look: ['mouse', 'stickR', 'drag'], light: ['mouseL', 'RB', 't-light'], heavy: ['shiftL', 'RT', 't-heavy'], guard: ['mouseR', 'LB', 't-guard'], roll: ['space', 'B', 't-roll'],
  lock: ['mouseM', 'LT', 't-lock'], drink: ['R', 'X', 't-drink'], use: ['E', 'A', 't-use'], toss: ['Q', 'LB + Y', 't-toss'], lay: ['G', 'Y', 'II'], menu: ['esc', 'Start', 'II'],
};
export interface Row { label: string; note?: string; dead?: boolean; mark?: string; fn?: () => void }

export class Screen {
  readonly ctx: Ctx; readonly lang: Lang; private body: string; private head: string;
  private sheets: Sheet[] = []; private anims: { t: number; wait: number; span: number; fn: (k: number) => void }[] = [];
  constructor(ctx: Ctx) { this.ctx = ctx; const l = ctx.platform.lang.slice(0, 2); this.lang = l === 'ja' || l === 'zh' ? l : 'en'; this.body = l === 'ja' ? 'body-ja' : 'body'; this.head = l === 'zh' ? 'title-zh' : 'title'; }
  say(key: string, a: string | number = '', b: string | number = ''): string { return pick(WORDS[key] ?? [key, key, key], this.lang).replace('#', String(a)).replace('@', String(b)); }
  pick(l: Line | readonly string[]): string { return pick(l as Line, this.lang); }
  key(what: string): string { const k = KEYS[what][{ keys: 0, pad: 1, touch: 2 }[this.ctx.input.device]]; return WORDS[k] ? this.say(k) : k; }
  box(x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor { return this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer }); }
  text(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor { return this.ctx.world.spawn({ x, y, layer, text: { text, size, color, font: this.body, align: 'center', outline: { color: '#f1ede4d8', width: 4 }, ...more } }); }
  /** Words whose left edge is at x. */
  left(x: number, y: number, text: string, size: number, color: string, layer: number, width = 560): Actor { return this.text(x + width / 2, y, text, size, color, layer, { align: 'left', width }); }
  title(x: number, y: number, text: string, size: number, color: string, layer: number, more: Partial<TextDef> = {}): Actor { return this.text(x, y, text, size, color, layer, { font: this.head, ...more }); }
  set(a: Actor, text: string): void { if (a.state.said === text) return; a.state.said = text; a.setText(text); }
  run(span: number, fn: (k: number) => void, wait = 0): void { this.anims.push({ t: 0, wait, span, fn }); }

  get open(): boolean { return this.sheets.length > 0; }
  sheet(s: Sheet): void { this.sheets[this.sheets.length - 1]?.show(false); this.sheets.push(s); }
  shut(s: Sheet): void { s.kill(); this.sheets = this.sheets.filter((q) => q !== s); this.sheets[this.sheets.length - 1]?.show(true); }
  shutAll(): void { for (const s of this.sheets) s.kill(); this.sheets = []; }
  update(dt: number): void {
    const all = this.anims; this.anims = []; for (const a of all) { if (a.wait > 0) { a.wait -= dt; this.anims.push(a); continue; } a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); if (a.t < 1) this.anims.push(a); }
    this.sheets[this.sheets.length - 1]?.steer(dt);
  }
}

/** A sheet of paper with a heading, rows and a place for words beside or below them. One row is marked, always the same way. */
export class Sheet {
  private s: Screen; private parts: Actor[] = []; private lines: { text: Actor; note: Actor | null; zone: Actor; mark: Actor | null }[] = []; private bar: Actor; private at = 0; private top = 0; private held = 0; private born = true; private rows: Row[] = []; private back: () => void; private fits: number; private x: number; private y: number; private w: number; private chosen: ((i: number) => void) | null = null; private alive = true; private shown = true;
  constructor(s: Screen, heading: string, rows: Row[], back: () => void, opt: { x?: number; w?: number; y?: number; fits?: number; shade?: number; on?: (i: number) => void } = {}) {
    this.s = s; this.back = back; this.x = opt.x ?? 0; this.w = opt.w ?? 520; this.fits = opt.fits ?? 9; this.y = opt.y ?? Math.min(210, Math.min(rows.length, this.fits) * 26 + 40); this.chosen = opt.on ?? null;
    this.parts.push(s.box(0, 0, W * 2, H * 2, PAPER, L.shade)); this.parts[0].alpha = opt.shade ?? 0.8;
    if (heading) this.parts.push(s.title(this.x, this.y + 72, heading, 38, INK, L.sheet), s.box(this.x, this.y + 40, this.w, 1.5, '#24211e60', L.sheet));
    this.bar = s.box(this.x, 0, this.w, 46, '#24211e24', L.sheet); this.parts.push(this.bar);
    s.sheet(this); this.fill(rows);
  }
  add(...a: Actor[]): Actor[] { this.parts.push(...a); return a; }
  /** Other rows in the same sheet; the mark stays where it was. */
  fill(rows: Row[]): void { this.rows = rows; if (this.at >= rows.length) this.at = Math.max(0, rows.length - 1); this.draw(); }
  private draw(): void {
    for (const l of this.lines) { l.text.kill(); l.note?.kill(); l.zone.kill(); l.mark?.kill(); } this.lines = [];
    this.top = Math.max(0, Math.min(this.top, this.rows.length - this.fits)); if (this.at < this.top) this.top = this.at; if (this.at >= this.top + this.fits) this.top = this.at - this.fits + 1;
    const s = this.s;
    this.rows.slice(this.top, this.top + this.fits).forEach((r, i) => {
      const y = this.y - i * 52, n = this.top + i, color = r.dead ? '#9a948a' : INK;
      const zone = s.box(this.x, y, this.w, 50, '#00000001', L.sheet + 3); zone.onTap(() => { if (!this.shown) return; if (this.at !== n) { this.at = n; this.place(); } this.press(); });
      this.lines.push({ zone, text: s.left(this.x - this.w / 2 + 22, y, r.label, 25, color, L.sheet + 2, this.w * 0.62), note: r.note ? s.text(this.x + this.w / 2 - 22 - this.w * 0.2, y, r.note, 21, r.dead ? '#9a948a' : AMBER, L.sheet + 2, { align: 'right', width: this.w * 0.4 }) : null, mark: null });
    });
    this.place();
  }
  private place(): void { if (this.at < this.top || this.at >= this.top + this.fits) { this.draw(); return; } this.bar.y = this.y - (this.at - this.top) * 52; this.bar.visible = this.shown && this.rows.length > 0; this.chosen?.(this.at); }
  private press(): void { const r = this.rows[this.at]; if (r && !r.dead) r.fn?.(); }
  show(on: boolean): void { this.shown = on; for (const a of this.parts) a.visible = on; for (const l of this.lines) { l.text.visible = on; l.zone.visible = on; if (l.note) l.note.visible = on; } this.born = true; if (on) this.place(); }
  steer(dt: number): void {
    if (!this.alive) return; const { input } = this.s.ctx; if (this.born) { this.born = false; return; }
    const y = input.stick('move').y;
    if (Math.abs(y) > 0.5 && this.rows.length) { this.held -= dt; if (this.held <= 0) { this.held = this.held < -0.5 ? 0.36 : 0.13; this.at = (this.at + (y > 0 ? -1 : 1) + this.rows.length) % this.rows.length; this.place(); } } else this.held = -1;
    if (input.pressed('use')) this.press(); else if (input.pressed('menu') || (input.device === 'pad' && input.pressed('roll'))) this.back();
  }
  kill(): void { this.alive = false; for (const a of this.parts) a.kill(); for (const l of this.lines) { l.text.kill(); l.note?.kill(); l.zone.kill(); } }
  close(): void { this.s.shut(this); }
}
