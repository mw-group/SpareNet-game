// The Red Pencil, the tools of the scenes: pictures, texts, buttons, movement, and the frame for keys and gamepad.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Skin } from '../../../engine/api/skin';
import { EDGES, FINE, HAVE, SIZES } from './look';
import { hear } from './sounds';
import type { T } from './types';
import { WORDS } from './words';

export const W = 720;
export const H = 1360;
export const INK = '#2a2622';
export const RED = '#c8372d';
export const CREAM = '#fbf1dc';
export const GREY = '#6f655a';
export const AMBER = '#ffcf7a';
export const L = { back: -20, room: 0, thing: 10, shade: 20, person: 30, desk: 40, paper: 50, text: 60, top: 80, sheet: 100, sheetText: 110 };

export type Lang = 0 | 1 | 2;

// ───────── Breaking lines ─────────
// Texts are broken here and not by the engine, so that a sheet knows how high it must be.

const NARROW = /[ijl.,:;'!|()\[\]]/, WIDE = /[mwMW@%]/;
const widthOf = (c: string): number => (c > '\u2e7f' ? 1 : c === '\u2014' || c === '\u2026' ? 1 : NARROW.test(c) ? 0.33 : WIDE.test(c) ? 0.86 : /[A-Z0-9]/.test(c) ? 0.62 : 0.53);
const NOT_FIRST = '、。，．！？：；）」』”’…ー々ぁぃぅぇぉっゃゅょァィゥェォッャュョ';
const NOT_LAST = '「『（“‘';

export function wrap(text: string, size: number, width: number): string[] {
  const max = width / size, lines: string[] = [];
  for (const part of text.split('\n')) {
    let line = '', w = 0;
    // Words of Latin letters stay whole, every other character may end a line.
    const bits = part.match(/[\u0021-\u2e7f]+\s*|[^\u0021-\u2e7f]/g) ?? [];
    for (const bit of bits) {
      let b = 0;
      for (const c of bit.trimEnd()) b += widthOf(c);
      if (w + b > max && line && !NOT_FIRST.includes(bit[0])) {
        let carry = '';
        while (line && NOT_LAST.includes(line[line.length - 1])) { carry = line[line.length - 1] + carry; line = line.slice(0, -1); }
        lines.push(line.trimEnd());
        line = carry;
        w = carry.length;
      }
      line += bit;
      for (const c of bit) w += widthOf(c);
    }
    lines.push(line.trimEnd());
  }
  return lines;
}

// ───────── Moving ─────────

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);

/** Something the frame can go to. */
interface Spot { face: Actor; w: number; h: number; go: () => void; deep: number; back: boolean; first: boolean }

/** Actors that are shown and taken away together. */
export class Sheet {
  actors: Actor[] = [];
  add<A extends Actor>(a: A): A { this.actors.push(a); return a; }
  kill(): void {
    for (const a of this.actors) if (a.alive) a.kill();
    this.actors = [];
  }
}

export class Stage {
  readonly ctx: Ctx;
  readonly lang: Lang;
  readonly fx: Fx;
  private sk: Skin;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void; sheet: Sheet }[] = [];
  private spots: Spot[] = [];
  private at: Actor | null = null;
  private pushed = false;
  private ring: Actor;
  /** Where new things go. */
  sheet = new Sheet();
  /** Only what belongs to the topmost layer of sheets can be pressed. */
  depth = 0;
  /** Seconds in which nothing answers: after a talk, so that tapping on does not open what lies beneath. */
  calm = 0;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.fx = fx(ctx, { layer: L.shade - 1, limit: 160 });
    this.sk = skin(ctx, SKIN);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' ? 1 : l === 'zh' ? 2 : 0;
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: '#ffcf7a', radius: 16 } });
    this.ring.visible = false;
    ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => { this.tick(dt); this.walk(); } });
  }

  t(text: T): string { return text[this.lang]; }
  say(key: string, ...values: (string | number)[]): string {
    return values.reduce<string>((s, v) => s.replace('#', String(v)), WORDS[key][this.lang]);
  }

  /** Calls fn with 0 to 1 over `span` seconds; ends early when its sheet is gone. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done, sheet: this.sheet }); });
  }
  private tick(dt: number): void {
    this.calm = Math.max(0, this.calm - dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (!a.sheet.actors.length) { a.done(); continue; }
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

  // ───────── Things on the screen ─────────

  /** A picture at its listed size times `scale`. While a picture is not drawn yet, a plain plate stands in. */
  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [w, h] = SIZES[name] ?? [100, 100];
    if (HAVE.has(name)) return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: w * scale, height: h * scale }, layer: layer }));
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w * scale, height: h * scale, color: name.startsWith('bg') || name === 'desk' ? '#24304a' : '#8a7a62', radius: 10 }, layer: layer }));
  }
  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor {
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer }));
  }
  /** A sheet of paper, a slip or a button plate in any size. */
  plate(name: string, x: number, y: number, w: number, h: number, layer: number): Actor {
    const fine = FINE[name] ?? 1 / 3;
    if (HAVE.has(name)) return this.sheet.add(this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: { image: name, inset: EDGES[name].map((v) => v / fine) as [number, number, number, number], scale: fine } }));
    return this.sheet.add(this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: PLAIN[name] }));
  }

  /** Handwriting, broken into lines. `y` is the middle, or the top edge with `top`. Returns the actor and its height. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, o: { width?: number; align?: 'left' | 'center'; top?: boolean; max?: number } = {}): { actor: Actor; height: number; lines: number } {
    const width = o.width ?? 660;
    let s = size, lines = wrap(text, s, width);
    while (o.max && lines.length > o.max && s > 16) { s -= 1; lines = wrap(text, s, width); }
    // Centred lines are made about equally long, so that no single word is left over at the end.
    if (o.align !== 'left' && lines.length > 1) {
      for (let w = width * 0.95; w > width * 0.5; w -= width * 0.05) {
        const even = wrap(text, s, w);
        if (even.length > lines.length) break;
        lines = even;
      }
    }
    const height = lines.length * Math.round(s * 1.2);
    const light = color === CREAM || color === AMBER;
    const actor = this.sheet.add(this.ctx.world.spawn({ x: x, y: o.top ? y - height / 2 : y, layer: layer, text: {
      text: lines.join('\n'), size: s, color: color, font: 'body', align: o.align ?? 'center', width: width + s,
      ...(light ? { outline: { color: '#141a2a', width: 2 } } : {}),
    } }));
    if (o.align === 'left') actor.x += s / 2;
    return { actor: actor, height: height, lines: lines.length };
  }
  /** Printed letters: titles, names, buttons. */
  print(x: number, y: number, text: string, size: number, color: string, layer: number, width = 640): Actor {
    let w = 0;
    for (const c of text) w += widthOf(c) * 1.08;
    const light = color === CREAM || color === AMBER;
    return this.sheet.add(this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: Math.min(size, Math.floor(width / w)), color: color, font: 'print', align: 'center',
      ...(light ? { shadow: { color: '#0d1220cc', dy: -2, blur: 3 } } : {}),
    } }));
  }

  /** The line of the red pencil. */
  line(x: number, y: number, w: number, layer: number, thick = 5): Actor {
    const a = this.box(x, y, w, thick, RED, layer, thick / 2);
    a.angle = 0.8;
    return a;
  }

  // ───────── Pressing ─────────

  button(x: number, y: number, w: number, h: number, label: string, layer: number, tag: string, go: () => void, o: { look?: 'night' | 'red' | 'lit' | 'slip'; size?: number; back?: boolean; first?: boolean } = {}): Actor[] {
    const look = o.look ?? 'night';
    const face = this.plate(look === 'slip' ? 'slip' : 'btn-' + look, x, y, w, h, layer);
    const text = this.print(x, y + (look === 'slip' ? 0 : 2), label, o.size ?? Math.min(32, h * 0.4), look === 'slip' || look === 'lit' ? INK : CREAM, layer + 1, w - 44);
    this.press([face, text], w, h, tag, go, o);
    return [face, text];
  }

  /** Makes actors one thing to press; the first takes the finger. */
  press(all: Actor[], w: number, h: number, tag: string, go: () => void, o: { back?: boolean; first?: boolean; quiet?: boolean; keys?: boolean } = {}): void {
    const face = all[0], deep = this.depth;
    // The mark only tells an automatic playtest where to press.
    this.sheet.add(this.ctx.world.spawn({ x: face.x, y: face.y, tags: ['button', tag] }));
    let used = false;
    const act = (): void => {
      if (used || this.calm > 0 || deep !== this.depth || !face.alive) return;
      used = true;
      if (!o.quiet) hear(this.ctx, 'tap', { volume: 0.7 });
      const scale = all.map((a) => a.scaleX), give = (k: number): void => all.forEach((a, i) => { if (a.alive) a.scaleX = a.scaleY = scale[i] * (1 - 0.05 * k); });
      void this.run(0.06, give).then(() => this.run(0.07, (k) => give(1 - k))).then(() => { used = false; if (face.alive) go(); });
    };
    if (!o.keys) face.onTap(act);
    this.spots.push({ face: face, w: w, h: h, go: act, deep: deep, back: !!o.back, first: !!o.first });
  }

  // The stick or the arrow keys carry a frame from one thing to the next; one button presses it, one goes back.
  private walk(): void {
    const { input } = this.ctx, st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed;
    this.pushed = push;
    this.spots = this.spots.filter((v) => v.face.alive);
    const open = this.spots.filter((v) => v.deep === this.depth);
    if (input.pressed('back')) { const b = open.find((v) => v.back); if (b) { b.go(); return; } }
    if (input.device === 'touch' || input.pointer.pressed) { this.at = null; this.ring.visible = false; return; }
    let now = open.find((v) => v.face === this.at) ?? null;
    const first = open.find((v) => v.first) ?? open[0] ?? null;
    if (!now) {
      // Without a frame the button works on the most likely thing: reading on with one key.
      if (input.pressed('use') && first) { first.go(); return; }
      if (fresh || input.device === 'pad') now = first;
    } else if (input.pressed('use')) { now.go(); return; }
    else if (fresh) {
      const from = now;
      let best = 1e9;
      for (const v of open) {
        const dx = v.face.x - from.face.x, dy = v.face.y - from.face.y, along = dx * st.x + dy * st.y, side = Math.abs(dx * st.y - dy * st.x);
        if (v !== from && along > 16 && along + side * 2 < best) { best = along + side * 2; now = v; }
      }
      if (now !== from) hear(this.ctx, 'tap', { volume: 0.25 });
    }
    this.at = now?.face ?? null;
    this.ring.visible = !!now;
    if (!now) return;
    this.ring.x = now.face.x; this.ring.y = now.face.y; this.ring.layer = now.face.layer - 0.5;
    this.ring.scaleX = (now.w + 14) / 100; this.ring.scaleY = (now.h + 14) / 100;
  }

  /** Quiet snow over a part of the picture. */
  snow(y: number, width = W): void {
    this.fx.emitter({ look: 'soft', life: [7, 10], speed: [50, 80], angle: 268, spread: 14, area: width / 2, size: [9, 7], color: '#ffffff', alpha: [0, 0.75, 0.75, 0] }, { x: 0, y: y, rate: 7, layer: L.thing - 1 });
  }
}

/** Stand-ins until the pictures are drawn. */
const PLAIN: Record<string, object> = {
  paper: { color: '#f6ecd6', color2: '#eadcbe', radius: 8, shadow: { color: '#00000060', dy: 6, blur: 14 } },
  slip: { color: '#fbf4e4', color2: '#f1e5cc', radius: 6, border: { color: '#8a94a8', width: 2 }, shadow: { color: '#00000040', dy: 3, blur: 6 } },
  'btn-night': { color: '#33466e', color2: '#22304f', radius: 16, edge: 6, edgeColor: '#131c30', border: { color: '#a9813f', width: 2 } },
  'btn-red': { color: '#d04a3c', color2: '#a93027', radius: 16, edge: 6, edgeColor: '#6a1712', border: { color: '#d9ab62', width: 2 } },
  'btn-lit': { color: '#ffd689', color2: '#eeae4d', radius: 16, edge: 6, edgeColor: '#9a6420', border: { color: '#fff0c4', width: 2 } },
};

const SKIN = {
  font: 'print',
  button: { color: '#33466e', color2: '#22304f', radius: 16, edge: 6, edgeColor: '#131c30', border: { color: '#a9813f', width: 2 }, text: { color: CREAM, size: 26 } },
  buttons: { primary: { color: '#d04a3c', color2: '#a93027', edgeColor: '#6a1712' } },
  panel: { color: '#f6ecd6', color2: '#eadcbe', radius: 10, shadow: { color: '#00000070', dy: 8, blur: 16 } },
  dialog: { title: { color: INK }, text: { color: GREY } },
};
