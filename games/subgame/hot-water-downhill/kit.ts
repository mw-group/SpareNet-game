// The tools of the scenes: pictures, texts, buttons, movement, and the frame for keys and gamepad.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { CREAM, H, INK, picture, SKIN, W } from './art';
import { hear } from './sounds';

export { H, W };
/** English, Japanese, Chinese. */
export type T = [string, string, string];
export type Lang = 0 | 1 | 2;

// ───────── Breaking lines ─────────
// Texts are broken here and not by the engine, so that a sheet knows how high it must be.

const NARROW = /[ijl.,:;'!|()\[\] ]/, WIDE = /[mwMW@%]/;
const widthOf = (c: string): number => (c > '\u2e7f' ? 1 : c === '\u2014' || c === '\u2026' ? 1 : NARROW.test(c) ? 0.33 : WIDE.test(c) ? 0.86 : /[A-Z0-9]/.test(c) ? 0.62 : 0.53);
export const lengthOf = (text: string): number => { let w = 0; for (const c of text) w += widthOf(c); return w; };
const NOT_FIRST = '、。，．！？：；）」』”’…ー々ぁぃぅぇぉっゃゅょァィゥェォッャュョ';
const NOT_LAST = '「『（“‘';

type Cutter = { segment(text: string): Iterable<{ segment: string }> };
const cutters = new Map<string, Cutter | null>();
/** Cuts a run of Japanese or Chinese into what should stay on one line; a short ending in kana stays with its word. */
function words(run: string, most: number): string[] {
  const kana = /[\u3041-\u30fe]/.test(run), lang = kana ? 'ja' : 'zh';
  if (!cutters.has(lang)) { const make = (Intl as unknown as { Segmenter?: new (l: string, o: { granularity: 'word' }) => Cutter }).Segmenter; cutters.set(lang, make ? new make(lang, { granularity: 'word' }) : null); }
  const cutter = cutters.get(lang); if (!cutter) return [...run];
  const out: string[] = [];
  for (const { segment } of cutter.segment(run)) {
    const last = out[out.length - 1] ?? '';
    if (kana && /^[\u3041-\u3096]{1,2}$/.test(segment) && last && !/[\s\u3000-\u303f\uff01-\uff1f]$/.test(last) && last.length + segment.length <= 7) out[out.length - 1] += segment; else out.push(segment);
  }
  return out.flatMap((w) => (w.length > most ? [...w] : [w]));
}

export function wrap(text: string, size: number, width: number): string[] {
  const max = width / size, lines: string[] = [];
  for (const part of text.split('\n')) {
    let line = '', w = 0;
    // Words of Latin letters stay whole, and so do the words of Japanese and Chinese where the device knows them.
    const bits = (part.match(/[\u0021-\u2e7f]+\s*|[^\u0021-\u2e7f]+/g) ?? []).flatMap((run) => (/^[\u0021-\u2e7f]/.test(run) ? [run] : words(run, max / 2)));
    for (const bit of bits) {
      const b = lengthOf(bit.trimEnd());
      if (w + b > max && line && !NOT_FIRST.includes(bit[0])) {
        let carry = '';
        while (line && NOT_LAST.includes(line[line.length - 1])) { carry = line[line.length - 1] + carry; line = line.slice(0, -1); }
        lines.push(line.trimEnd());
        line = carry;
        w = carry.length;
      }
      line += bit;
      w += lengthOf(bit);
    }
    lines.push(line.trimEnd());
  }
  return lines;
}

// ───────── Moving ─────────

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
export const easeBoth = (k: number): number => k * k * (3 - 2 * k);

/** Something the frame can go to. */
interface Spot { face: Actor; w: number; h: number; go: () => void; deep: number; back: boolean; first: boolean; soft: boolean }

/** Actors that are shown and taken away together. */
export class Sheet {
  actors: Actor[] = [];
  gone = false;
  add<A extends Actor>(a: A): A { this.actors.push(a); return a; }
  kill(): void {
    for (const a of this.actors) if (a.alive) a.kill();
    this.actors = [];
    this.gone = true;
  }
}

export interface ButtonLook { look?: string; size?: number; icon?: string; back?: boolean; first?: boolean; quiet?: boolean; stack?: boolean }

/** Nothing to read is smaller: 24 are 13 pixels on a phone 390 high. */
const SMALL = 24;

export class Stage {
  readonly ctx: Ctx;
  readonly lang: Lang;
  readonly fx: Fx;
  readonly skin: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void; sheet: Sheet }[] = [];
  private spots: Spot[] = [];
  private at: Actor | null = null;
  private pushed = false;
  private ring: Actor;
  /** Where new things go. */
  sheet = new Sheet();
  /** Only what belongs to the topmost sheet can be pressed. */
  depth = 0;
  /** Seconds in which nothing answers, so that tapping on does not press what lies beneath. */
  calm = 0;
  /** In menus Enter presses as well as Space; on the map Enter has its own work. */
  menu = true;
  /** While the arrows do something else (choosing a thing of somebody, a neighbour), the frame rests. */
  steer = false;
  /** What the frame of keys and gamepad stands on. */
  get marked(): Actor | null { return this.at; }

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: 90, limit: 200 });
    this.skin = skin(ctx, SKIN);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' ? 1 : l === 'zh' ? 2 : 0;
    picture(ctx, 'ring'); this.ring = ctx.world.spawn({ x: 0, y: 0, image: 'ring' });
    this.ring.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => { this.tick(dt); this.walk(); } });
  }

  /** Where the frame is, and putting it back after everything was drawn anew. */
  where(): { x: number; y: number } | null { return this.at && this.at.alive ? { x: this.at.x, y: this.at.y } : null; }
  focus(p: { x: number; y: number }): void { let best = 1e9; for (const v of this.spots) if (v.face.alive && v.deep === this.depth) { const d = Math.hypot(v.face.x - p.x, v.face.y - p.y); if (d < best) { best = d; this.at = v.face; } } }

  t(text: T): string { return text[this.lang]; }

  /** Calls fn with 0 to 1 over `span` seconds; ends early when its sheet is gone. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done, sheet: this.sheet }); });
  }
  /** How fast everything moves; holding a finger down hurries the noon. */
  pace = 1;
  private tick(real: number): void {
    const dt = real * this.pace;
    this.calm = Math.max(0, this.calm - real);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (a.sheet.gone) { a.done(); continue; }
      if (a.wait > 0) a.wait -= dt;
      else { a.t = Math.min(1, a.t + dt / a.span); a.fn(a.t); }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }
  /** Lets actors come up softly. */
  fade(all: Actor[], span = 0.22, wait = 0): Promise<void> {
    const to = all.map((a) => a.alpha);
    for (const a of all) a.alpha = 0;
    return this.run(span, (k) => all.forEach((a, i) => { if (a.alive) a.alpha = to[i] * k; }), wait);
  }
  /** Opens a sheet over everything: what `fill` makes belongs to it. Returns what closes it. */
  open(fill: (close: () => void) => void, onClose?: () => void): () => void {
    const below = this.sheet, mine = new Sheet();
    this.depth++;
    this.calm = 0.25;
    let shut = false;
    const close = (): void => { if (shut) return; shut = true; mine.kill(); this.sheet = below; this.depth--; this.calm = 0.2; onClose?.(); };
    this.sheet = mine;
    fill(close);
    this.sheet = below;
    void (this.sheet = mine, this.fade(mine.actors.slice(), 0.18));
    this.sheet = below;
    return close;
  }

  // ───────── Things on the screen ─────────

  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [w, h] = picture(this.ctx, name);
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: w * scale, height: h * scale }, layer: layer }));
  }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor {
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }));
  }
  plate(style: string | undefined, x: number, y: number, w: number, h: number, layer: number): Actor {
    return this.sheet.add(this.skin.panel({ x: x, y: y, width: w, height: h, layer: layer, style: style }));
  }
  /** Reading text, broken into lines. `y` is the middle, or the top edge with `top`. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { width?: number; align?: 'left' | 'center'; top?: boolean; max?: number } = {}): { actor: Actor; height: number } {
    const width = o.width ?? 640;
    let s = Math.max(SMALL, size), lines = wrap(text, s, width);
    while (o.max && lines.length > o.max && s > 15) { s -= 1; lines = wrap(text, s, width); }
    // Centred lines are made about equally long, so that no single word is left over at the end.
    if (o.align !== 'left' && lines.length > 1) {
      for (let w = width * 0.95; w > width * 0.5; w -= width * 0.05) { const even = wrap(text, s, w); if (even.length > lines.length) break; lines = even; }
    }
    const height = lines.length * Math.round(s * 1.25);
    const actor = this.sheet.add(this.ctx.world.spawn({ x: x, y: o.top ? y - height / 2 : y, layer: layer, text: { text: lines.join('\n'), size: s, color: color, font: 'body', align: o.align ?? 'center', width: width + s } }));
    if (o.align === 'left') actor.x += (width + s) / 2;
    return { actor: actor, height: height };
  }
  /** Large letters: titles, numbers, names. They shrink until they fit; small ones are plain, because the letters of the signs are hard to read then. */
  print(x: number, y: number, text: string, size: number, color: string, layer: number, width = 640, line?: string): Actor {
    const fit = Math.min(size, Math.floor(width / (lengthOf(text) * 1.06)));
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, layer: layer, text: { text: text, size: fit, color: color, font: fit < 34 || /^\d+$/.test(text) ? 'body' : 'sign', align: 'center', ...(line ? { outline: { color: line, width: Math.max(2, fit * 0.09) } } : {}) } }));
  }

  // ───────── Pressing ─────────

  button(x: number, y: number, w: number, h: number, label: string, layer: number, tag: string, go: () => void, o: ButtonLook = {}): Actor[] {
    const style = o.look ? { ...SKIN.button, ...(SKIN.buttons?.[o.look] ?? {}) } : { ...SKIN.button };
    const face = this.sheet.add(this.skin.panel({ x: x, y: y, width: w, height: h, layer: layer, style: style })), all = [face];
    const color = (style.text?.color as string | undefined) ?? INK;
    if (o.icon && o.stack) all.push(this.pic(o.icon, x, y + h * 0.2, layer + 1, h * 0.5 / 64), this.print(x, y - h * 0.24, label, o.size ?? 25, color, layer + 1, w - 10));
    else if (o.icon) all.push(this.pic(o.icon, label ? x - w / 2 + h * 0.52 : x, y + 3, layer + 1, h * 0.62 / 64));
    if (label && !o.stack) all.push(this.print(o.icon ? x + h * 0.32 : x, y + 3, label, o.size ?? Math.min(34, h * 0.42), color, layer + 1, w - (o.icon ? h + 16 : 36)));
    this.press(all, w, h, tag, go, o);
    return all;
  }
  /** Makes actors one thing to press; the first takes the finger. With `keys` only the frame reaches it. */
  press(all: Actor[], w: number, h: number, tag: string, go: () => void, o: { back?: boolean; first?: boolean; quiet?: boolean; keys?: boolean } = {}): void {
    const face = all[0], deep = this.depth;
    // The mark only tells an automatic playtest where to press.
    if (!o.keys) this.sheet.add(this.ctx.world.spawn({ x: face.x, y: face.y, tags: ['button', tag] }));
    let used = false;
    const act = (): void => {
      if (used || this.calm > 0 || deep !== this.depth || !face.alive || !face.visible) return;
      if (o.keys) { go(); return; }
      used = true;
      if (!o.quiet) hear(this.ctx, 'tap', { volume: 0.6 });
      const y = all.map((a) => a.y), sink = (k: number): void => all.forEach((a, i) => { if (a.alive) a.y = y[i] - 5 * k; });
      void this.run(0.06, sink).then(() => this.run(0.07, (k) => sink(1 - k))).then(() => { used = false; if (face.alive) go(); });
    };
    if (!o.keys) face.onTap(act);
    this.spots.push({ face: face, w: w, h: h, go: act, deep: deep, back: !!o.back, first: !!o.first, soft: !!o.keys });
  }

  // The stick or the arrow keys carry a frame from one thing to the next; one button presses it, one goes back.
  private walk(): void {
    if (this.steer && this.depth === 0) { this.ring.visible = false; return; }
    const { input } = this.ctx, st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed, ok = input.pressed('use') || (input.pressed('try') && (this.menu || this.depth > 0 || this.at !== null));
    this.pushed = push;
    this.spots = this.spots.filter((v) => v.face.alive);
    const open = this.spots.filter((v) => v.deep === this.depth && v.face.visible);
    if (input.pressed('back')) { const b = open.find((v) => v.back); if (b) { b.go(); return; } }
    if (input.device === 'touch' || input.pointer.pressed) { this.at = null; this.ring.visible = false; return; }
    let now = open.find((v) => v.face === this.at) ?? null;
    const first = open.find((v) => v.first) ?? open[0] ?? null;
    if (!now) {
      // Without a frame the button works on the most likely thing: going on with one key.
      if (ok && first && (this.menu || this.depth > 0)) { first.go(); return; }
      if (fresh || input.pressed('use') || input.device === 'pad') now = first;
    } else if (ok) { now.go(); return; }
    else if (fresh) {
      const from = now;
      let best = 1e9;
      for (const v of open) {
        const dx = v.face.x - from.face.x, dy = v.face.y - from.face.y, along = dx * st.x + dy * st.y, side = Math.abs(dx * st.y - dy * st.x);
        if (v !== from && along > 14 && side < along * 2.2 && along + side * 2 < best) { best = along + side * 2; now = v; }
      }
      if (now !== from) hear(this.ctx, 'tap', { volume: 0.25 });
    }
    this.at = now?.face ?? null;
    this.ring.visible = !!now;
    if (!now) return;
    this.ring.x = now.face.x; this.ring.y = now.face.y; this.ring.layer = now.face.layer + 0.6; this.ring.alpha = now.soft ? 0.3 : 0.9;
    this.ring.scaleX = (now.w + 16) / 100; this.ring.scaleY = (now.h + 16) / 100;
  }
}
export { CREAM, INK };
