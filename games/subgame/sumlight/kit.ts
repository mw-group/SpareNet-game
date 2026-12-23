// What every screen is built from: sizes, pictures, letters, figures made of parts, pages with buttons, sound.
import type { Actor, Color, Ctx, ShapeDef, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Face, type Skin, type SkinStyle } from '../../../engine/api/skin';
import { Formula } from './formula';
import { hear, SOUNDS } from './sounds';
import type { Lang } from './words';

export const W = 540, H = 960, HIDDEN = 99999;
// The dark lies on floor and walls only: what stands in the room stays bright.
export const LAYER = { floor: -40, mark: -20, dark: -6, shadow: 0, thing: 10, air: 24, spark: 30, tag: 34, wall: 36, hud: 40, shade: 60, sheet: 62, text: 66, top: 80 };
export const PAL = { cream: '#fff6df', dim: '#c9c0dc', gold: '#ffcf6b', ink: '#2a2142', soft: '#5a4a72', red: '#e2574c', green: '#4aa06a', night: '#171430' };

// Pictures and the size they are shown at; the files hold more pixels. What is not in READY yet is drawn with shapes.
export const SIZES: Record<string, [number, number]> = {
  soft: [256, 256], pit: [462, 332], brazierOff: [92, 110], ...Object.fromEntries([0, 1, 2, 3, 4].flatMap((i): [string, [number, number]][] => [['pot' + i, [48, 54]], ['crate' + i, [62, 62]], ['glow' + i, [44, 58]], ['deco' + i, [150, 110]]])),
  heroBody: [63, 77], heroBack: [63, 77], heroArm: [31, 16], heroLeg: [18, 26],
  blot: [50, 44], quill: [48, 54], smear: [64, 48], seal: [58, 62], twin: [78, 62], boss0: [150, 136], boss1: [150, 126], boss2: [156, 140], boss3: [156, 146], boss4: [166, 160],
  'w-pointer': [60, 14], 'w-ruler': [88, 18], 'w-chalk': [36, 18], 'w-square': [52, 52], 'w-fan': [84, 50], 'w-compass': [96, 30], 'w-abacus': [66, 31], 'w-nib': [92, 24], bead: [18, 18],
  'c-heart': [64, 64], 'c-boots': [64, 64], 'c-cloak': [64, 64], 'c-lens': [64, 64], 'c-oil': [64, 64],
  stone: [104, 84], plank: [138, 66], lampOff: [64, 92], lampOn: [64, 92], weight: [88, 76], chest1: [92, 80], chest2: [96, 84], chest3: [104, 90], chestOpen: [100, 96], spring: [120, 110], brazier: [92, 110], pillar: [90, 120],
  doorShut: [104, 78], doorOpen: [104, 78], heart: [42, 42], heartOff: [42, 42], spark: [24, 24], shot: [28, 28],
  floor0: [256, 256], floor1: [256, 256], floor2: [256, 256], floor3: [256, 256], floor4: [256, 256], wall: [256, 64], title: [540, 960], ending: [540, 960],
};
export const READY: string[] = 'bead blot boss0 boss1 boss2 boss3 boss4 brazier brazierOff btnMain btnSide c-boots c-cloak c-heart c-lens c-oil chest1 chest2 chest3 chestOpen crate0 crate1 crate2 crate3 crate4 deco0 deco1 deco2 deco3 deco4 doorOpen doorShut ending floor0 floor1 floor2 floor3 floor4 glow0 glow1 glow2 glow3 glow4 heart heartOff heroArm heroBack heroBody heroLeg lampOff lampOn paper pillar pit plank pot0 pot1 pot2 pot3 pot4 quill seal shot slate smear soft spark spring stone title twin w-abacus w-chalk w-compass w-fan w-nib w-pointer w-ruler w-square wall weight'.split(' ');
export const IMAGES: Record<string, string> = Object.fromEntries(READY.map((n) => [n, `img/${n}.png`]));
export const has = (name: string): boolean => name in IMAGES;
export const picture = (name: string, k = 1): { image: string; size: { width: number; height: number } } => ({ image: name, size: { width: SIZES[name][0] * k, height: SIZES[name][1] * k } });

export const FONTS: Record<string, Record<string, string>> = {
  title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' },
  text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text.ttf' },
  maths: { ja: 'fonts/maths.ttf', en: 'fonts/maths.ttf', zh: 'fonts/maths.ttf' },
};

const cut = (image: string, inset: [number, number, number, number], file = 3): Face => ({ image, inset: inset.map((v) => v * file) as [number, number, number, number], scale: 1 / file });
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    slate: has('slate') ? cut('slate', [22, 22, 22, 22]) : { color: '#24474c', color2: '#1b373d', radius: 14, border: { color: '#a5713f', width: 8 }, edge: 0, gloss: 0 },
    paper: has('paper') ? cut('paper', [28, 28, 28, 28]) : { color: '#fbf0d6', color2: '#f0dfba', radius: 20, border: { color: '#b98a4a', width: 4 }, edge: 0, gloss: 0 },
    main: has('btnMain') ? cut('btnMain', [28, 24, 28, 24]) : { color: '#ffd888', color2: '#f0a848', radius: 20, border: { color: '#8a5a28', width: 3 }, edge: 5, edgeColor: '#a86a28', gloss: 0.25 },
    side: has('btnSide') ? cut('btnSide', [28, 24, 28, 24]) : { color: '#3f7a80', color2: '#2c5a62', radius: 20, border: { color: '#e2b562', width: 2.5 }, edge: 5, edgeColor: '#1c3c44', gloss: 0.18 },
    card: { color: '#fffaf0', color2: '#f3e7cc', radius: 16, border: { color: '#b98a4a', width: 3 }, edge: 4, edgeColor: '#c9a468', gloss: 0 },
    good: { color: '#d8f2cf', color2: '#a8dba0', radius: 16, border: { color: '#4aa06a', width: 4 }, edge: 4, edgeColor: '#3a8a58', gloss: 0 },
    bad: { color: '#f3dcd6', color2: '#e6c2ba', radius: 16, border: { color: '#c98a80', width: 3 }, edge: 4, edgeColor: '#b87a70', gloss: 0 },
    pick: { color: '#ffffff', radius: 24, edge: 0, gloss: 0 },
    line: { color: '#b98a4a55', color2: '#b98a4a55', radius: 1, edge: 0, gloss: 0, highlight: 0 },
    pill: { color: '#1c1838d8', radius: 16, border: { color: '#e2b562', width: 2 }, edge: 0, gloss: 0 },
  },
};
export let sk: Skin;
export let sparks: Fx;
/** Every scene starts with its own set of plates and effects. */
export function dress(ctx: Ctx): void { sk = skin(ctx, STYLE); sparks = fx(ctx, { layer: LAYER.spark, limit: 420 }); }
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };

// ───────── Figures ─────────

interface Part { x: number; y: number; a?: number; sx?: number; sy?: number; shape: ShapeDef }
const box = (width: number, height: number, color: Color, x = 0, y = 0, radius = 4, a = 0): Part => ({ x, y, a, shape: { kind: 'rect', width, height, color, radius } });
const dot = (radius: number, color: Color, x = 0, y = 0, sx = 1, sy = 1): Part => ({ x, y, sx, sy, shape: { kind: 'circle', radius, color } });
const eyes = (gap: number, y: number, r: number, x = 0): Part[] => [dot(r, '#ffe9a0', x - gap, y), dot(r, '#ffe9a0', x + gap, y), dot(r * 0.45, '#1c1a38', x - gap + 1, y), dot(r * 0.45, '#1c1a38', x + gap + 1, y)];
const chest = (wood: Color, band: Color): Part[] => [box(84, 56, '#1c1a38', 0, -4, 10), box(78, 28, wood, 0, -16, 6), box(78, 24, wood, 0, 10, 10), box(8, 54, band, -26, -4, 2), box(8, 54, band, 26, -4, 2), dot(9, band, 0, -4)];
const lamp = (glass: Color): Part[] => [box(8, 46, '#b98a4a', 0, -14, 3), box(38, 8, '#8a6232', 0, -38, 4), dot(23, '#1c1a38', 0, 20), dot(20, glass, 0, 20)];
const SHAPES: Record<string, Part[]> = {
  heroBody: [], heroBack: [], heroArm: [], heroLeg: [],
  blot: [dot(21, '#4a2f7a'), ...eyes(8, 3, 6)], quill: [box(12, 34, '#3a3f8a', 0, 8, 6), box(8, 14, '#d8a84a', 0, -16, 3), ...eyes(6, 8, 5)],
  smear: [dot(24, '#5a2f5a', 0, 0, 1.3, 0.9), ...eyes(8, 4, 6, 10)], seal: [dot(27, '#b03a3a', 0, -4), box(24, 16, '#d8a84a', 0, 24, 6), ...eyes(9, 0, 6)], twin: [dot(23, '#4a2f7a', -16, 0), dot(20, '#5a3a8a', 18, -3), dot(7, '#ffe9a0', -14, 4), dot(7, '#ffe9a0', 16, 2), dot(3, '#1c1a38', -13, 4), dot(3, '#1c1a38', 17, 2)],
  boss0: [dot(62, '#2a2a6a'), dot(12, '#2a2a6a', -40, 54), dot(12, '#2a2a6a', 40, 54), dot(12, '#2a2a6a', 0, 66), ...eyes(24, 10, 15), box(44, 8, '#14122e', 0, -26, 4)],
  boss1: [box(130, 84, '#d87a8a', 0, 0, 18), box(60, 84, '#5a8ab8', -35, 0, 18), ...eyes(26, 8, 14), box(50, 8, '#5a2a3a', 0, -22, 4)],
  boss2: [box(130, 6, '#9aa3b8', 0, -20, 3, 25), box(130, 6, '#9aa3b8', 0, -20, 3, -25), dot(54, '#c98a3a'), box(4, 96, '#7a4f1c'), ...eyes(18, -26, 12)],
  boss3: [box(110, 34, '#4a4654', 0, 36, 12), box(110, 34, '#4a4654', 0, -40, 12), box(146, 12, '#ff9a4a', 0, 0, 6), dot(14, '#ff7a3a', 0, 66), dot(14, '#ff7a3a', 0, -68), ...eyes(20, 36, 10)],
  boss4: [box(110, 120, '#e8dcc2', 0, -14, 24), dot(48, '#d8caa8', 0, 38), dot(36, '#2a2142', 0, 36), box(120, 5, '#c2443a', 0, -30, 2, 32), box(120, 5, '#c2443a', 0, -30, 2, -32), ...eyes(14, 38, 9)],
  'w-pointer': [box(58, 5, '#a5713f'), box(8, 6, '#ffd888', 27)], 'w-ruler': [box(88, 13, '#e2b562', 0, 0, 2), box(84, 3, '#8a5a28', 0, 3, 1)], 'w-chalk': [box(18, 12, '#b98a4a', -8), box(18, 9, '#fff3b0', 9)],
  'w-square': [box(50, 6, '#e09a3a', 0, -20, 2), box(6, 46, '#e09a3a', -21, 2, 2), box(62, 6, '#e09a3a', 1, 2, 2, -45)], 'w-fan': [dot(36, '#ffcf6b', 0, 0, 1, 0.62), box(76, 8, '#b98a4a', 0, -14, 3)],
  'w-compass': [box(94, 6, '#c9d0e0', 0, 5, 3, 6), box(94, 6, '#c9d0e0', 0, -5, 3, -6), dot(9, '#e2b562', -44)], 'w-abacus': [box(64, 28, '#5a3a2a', 0, 0, 4), box(56, 20, '#2a1c1c', 0, 0, 2), dot(6, '#ffb84a', -16), dot(6, '#ffb84a', 0), dot(6, '#ffb84a', 16)], 'w-nib': [box(66, 12, '#2a3a8a', -10, 0, 6), box(26, 10, '#ffcf6b', 34, 0, 5)], bead: [dot(9, '#ffb84a')],
  'c-heart': [dot(26, '#ff7a5a'), dot(12, '#ffe9a0')], 'c-boots': [box(20, 36, '#a5713f', -12, 0, 6), box(20, 36, '#a5713f', 14, 0, 6)], 'c-cloak': [box(46, 46, '#3a3f8a', 0, 0, 10), dot(6, '#ffcf6b', 0, 18)], 'c-lens': [dot(24, '#b98a4a', 0, 6), dot(19, '#c9f0f0', 0, 6), box(8, 22, '#8a5a28', 16, -20, 3, 35)], 'c-oil': [dot(22, '#ffcf6b', 0, -6), box(12, 16, '#8a5a28', 0, 20, 3)],
  stone: [box(100, 78, '#1c1a38', 0, 0, 14), box(94, 72, '#e6dcc8', 0, 0, 11)], plank: [box(136, 64, '#1c1a38', 0, 0, 10), box(130, 58, '#c9935a', 0, 0, 8)], lampOff: lamp('#6a7090'), lampOn: lamp('#ffd878'), weight: [box(20, 18, '#4a4a5a', 0, 30, 8), dot(36, '#3a3a4a', 0, -4, 1.12, 0.92), dot(31, '#e8cf9a', 0, -4, 1.15, 0.9)],
  chest1: chest('#9a6a3a', '#8a90a0'), chest2: chest('#3a5a9a', '#d8e0f0'), chest3: chest('#a03038', '#ffcf6b'), chestOpen: [...chest('#9a6a3a', '#8a90a0'), dot(26, '#ffe9a0aa', 0, 22)],
  spring: [dot(52, '#8a90a0', 0, 0, 1, 0.8), dot(42, '#ffcf6b', 0, 4, 1, 0.75)], brazier: [box(44, 62, '#b98a4a', 0, 0, 8), box(32, 46, '#ffe08a', 0, 0, 6), box(56, 10, '#8a5a28', 0, -34, 5), box(40, 10, '#8a5a28', 0, 34, 5)], soft: [dot(128, '#ffd68433')], brazierOff: [box(44, 62, '#6a6480', 0, 0, 8), box(32, 46, '#2a2648', 0, 0, 6), box(56, 10, '#5a5470', 0, -34, 5), box(40, 10, '#5a5470', 0, 34, 5)],
  pot0: [dot(20, '#2f6a6a', 0, -4), box(20, 8, '#a5713f', 0, 17, 3)], pot1: [box(40, 11, '#a04a3a', 0, -18, 3), box(36, 11, '#3a6a9a', 2, -6, 3), box(38, 11, '#d8a84a', -2, 6, 3)], pot2: [box(32, 24, '#c2703a', 0, -12, 5), dot(13, '#e88aa0', -8, 10), dot(13, '#ffd878', 9, 12)], pot3: [box(38, 32, '#4a4654', 0, -8, 6), dot(9, '#ff8a3a', -8, 10), dot(9, '#ffb84a', 8, 11)], pot4: [dot(20, '#5a6ab8'), dot(4, '#fff0b0', -6, 6), dot(3, '#fff0b0', 7, -5)],
  ...Object.fromEntries([['#a5713f', '#c9935a'], ['#3a6a6a', '#5a9a94'], ['#7a7a66', '#a3a386'], ['#4a4654', '#6a6478'], ['#4a4a92', '#7a7ac8']].map(([a, b], i) => ['crate' + i, [box(58, 56, '#1c1a38', 0, 0, 9), box(52, 50, a, 0, 0, 7), box(40, 24, b, 0, 10, 5)]])),
  ...Object.fromEntries(['#ffb84a', '#7ad8d0', '#c8e878', '#ff8a4a', '#c0b0ff'].map((c, i) => ['glow' + i, [box(5, 24, '#5a4a3a', 0, -14, 2), dot(11, '#1c1a38', 0, 6), dot(9, c, 0, 6)]])),
  ...Object.fromEntries(['#7a3f3a', '#5a9aa0', '#6a9a5a', '#4a3a40', '#5a64b0'].map((c, i) => ['deco' + i, [dot(60, c + '66', 0, 0, 1.2, 0.8), dot(46, c + '55', 0, 0, 1.2, 0.8)]])),
  pillar: [dot(40, '#6a6a86', 0, -10, 1, 0.7), box(80, 60, '#7a7a96', 0, 12, 10), dot(40, '#9a9ab4', 0, 40, 1, 0.5)],
  doorShut: [box(100, 74, '#4a3a5a', 0, 0, 16), box(78, 62, '#7a4f2a', 0, -4, 10), box(3, 60, '#3a2414', 0, -4), dot(8, '#ffcf6b', 0, -4)], doorOpen: [box(100, 74, '#4a3a5a', 0, 0, 16), box(78, 62, '#ffd888', 0, -4, 10)],
  heart: [dot(8.5, '#ff6a5a', -6, 4), dot(8.5, '#ff6a5a', 6, 4), box(16, 16, '#ff6a5a', 0, -1, 2, 45)], heartOff: [dot(8.5, '#4a466a', -6, 4), dot(8.5, '#4a466a', 6, 4), box(16, 16, '#4a466a', 0, -1, 2, 45)], spark: [box(13, 13, '#ffe08a', 0, 0, 2, 45)], shot: [dot(12, '#e04a9a'), dot(8, '#3a1f5a')],
};

/** A thing on the screen: one picture, or shapes until the picture exists. */
export class Fig {
  private parts: { a: Actor; p: Part }[];
  constructor(ctx: Ctx, name: string, private at: number, k = 1) {
    const zero: Part = { x: 0, y: 0, shape: { kind: 'circle', radius: 1, color: '#fff' } };
    this.parts = has(name) ? [{ p: zero, a: ctx.world.spawn({ x: HIDDEN, y: 0, ...picture(name, k), layer: at }) }]
      : SHAPES[name].map((p, i) => ({ p: { ...p, x: p.x * k, y: p.y * k, sx: (p.sx ?? 1) * k, sy: (p.sy ?? 1) * k }, a: ctx.world.spawn({ x: HIDDEN, y: 0, shape: p.shape, layer: at + i * 0.0005 }) }));
  }
  put(x: number, y: number, flip = 1, sx = 1, sy = 1, angle = 0): this {
    const r = (angle * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r);
    for (const { a, p } of this.parts) {
      const ox = p.x * flip * sx, oy = p.y * sy;
      a.x = x + ox * c - oy * s; a.y = y + ox * s + oy * c; a.angle = angle + (p.a ?? 0) * flip; a.scaleX = (p.sx ?? 1) * sx * flip; a.scaleY = (p.sy ?? 1) * sy;
    }
    return this;
  }
  order(at: number): void { if (Math.abs(at - this.at) < 0.004) return; this.at = at; this.parts.forEach(({ a }, i) => { a.layer = at + i * 0.0005; }); }
  alpha(v: number): this { for (const { a } of this.parts) a.alpha = v; return this; }
  show(on: boolean): void { for (const { a } of this.parts) a.visible = on; }
  kill(): void { for (const { a } of this.parts) a.kill(); }
}
/** What stands lower on the screen stands in front. */
export const depth = (y: number): number => LAYER.thing - y * 0.01;

// ───────── Pages ─────────

/** Kana written with spaces breaks at the spaces only, so that no word of a young reader is cut in two. */
export function fold(text: string, size: number, room: number): string {
  if (!/[ぁ-ん、。] [ぁ-んァ-ヶ「]/.test(text)) return text;
  const wide = (s: string): number => [...s].reduce((w, c) => w + (c.charCodeAt(0) < 0x100 ? 0.55 : 1), 0) * size, lines = [''];
  for (const word of text.split(/(?<=[、。](?!」))| (?=.)/)) { const last = lines[lines.length - 1], next = last ? last + (/[、。]$/.test(last) ? '' : ' ') + word : word; if (last && wide(next) > room - size * 0.5) lines.push(word); else lines[lines.length - 1] = next; }
  return lines.join('\n');
}

interface Key { x: number; y: number; w: number; h: number; fn: () => void; box: Actor }
/** Words, formulas and buttons laid over the game. Works with finger, mouse, keys and gamepad. */
export class Page {
  private all: { kill(): void }[] = [];
  private keys: Key[] = [];
  private mark: Actor | null = null;
  private at = -1; private held = true; private age = 0; private dead = false;
  constructor(readonly ctx: Ctx, readonly lang: Lang, readonly up = 0) {}
  keep<T extends { kill(): void }>(a: T): T { this.all.push(a); return a; }
  shade(alpha: string, color = '#0e0b22'): Actor { const a = this.keep(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 1.6, height: H * 1.4, color: color + alpha }, layer: LAYER.shade + this.up })); a.alpha = 0; void a.tween({ alpha: 1 }, 0.18); return a; }
  panel(x: number, y: number, width: number, height: number, style = 'paper', lift = 0): Actor { return this.keep(sk.panel({ x, y, width, height, style, layer: LAYER.sheet + this.up + lift * 0.1 })); }
  image(x: number, y: number, name: string, k = 1): Fig { return this.keep(new Fig(this.ctx, name, LAYER.sheet + this.up + 1, k).put(x, y)); }
  /** Words; wider ones break into lines at `room`, or shrink when `one` is set. */
  text(x: number, y: number, text: string, size: number, color: Color = PAL.ink, room = 440, more: Partial<TextDef> & { one?: boolean } = {}): Actor {
    const { one, ...look } = more, a = this.keep(this.ctx.world.spawn({ x, y, text: { text: one ? text : fold(text, size, room), size, color, font: 'text', align: 'center', ...(one ? {} : { width: room }), ...look }, layer: LAYER.text + this.up }));
    if (one && a.width > room) a.scaleX = a.scaleY = room / a.width;
    if (one && look.align === 'left') a.x = x + (a.width * a.scaleX) / 2;
    if (one && look.align === 'right') a.x = x - (a.width * a.scaleX) / 2;
    return a;
  }
  /** Words without a fixed width, broken only where they are too long. */
  flow(x: number, y: number, text: string, size: number, color: Color = PAL.ink, room = 440, more: Partial<TextDef> = {}): Actor {
    const a = this.text(x, y, text, size, color, 9999, { ...more, one: true });
    // A little too wide shrinks; that looks better than one word alone in a second line.
    if (a.width <= room * 1.2) { a.scaleX = a.scaleY = Math.min(1, room / a.width); return a; }
    a.kill();
    return this.text(x, y, text, size, color, room, more);
  }
  formula(text: string, x: number, y: number, size: number, w: number, h?: number, color: Color = PAL.ink): Formula { return this.keep(new Formula(this.ctx, text, x, y, size, { w, h }, { color, layer: LAYER.text + this.up, lang: this.lang })); }
  button(x: number, y: number, w: number, h: number, label: string | { f: string }, fn: () => void, style = 'side', size = 26): Actor {
    const a = this.panel(x, y, w, h, style, 10), light = style === 'side' || style === 'pill';
    if (typeof label !== 'string') this.formula(label.f, x, y + 1, size, w - 26, h - 16, light ? PAL.cream : PAL.ink);
    else if (label) this.text(x, y + 2, label, size, light ? PAL.cream : PAL.ink, w - 28, { one: true, bold: true });
    this.key(x, y, w, h, fn, a);
    return a;
  }
  /** Makes a place on the page react. */
  key(x: number, y: number, w: number, h: number, fn: () => void, boxOf: Actor): void {
    const k: Key = { x, y, w, h, fn, box: boxOf };
    this.keys.push(k);
    boxOf.onTap(() => { if (this.age > 0.25 && !this.dead) { this.at = this.keys.indexOf(k); this.press(k); } });
  }
  private press(k: Key): void { sfx(this.ctx, 'tap'); k.fn(); }
  first(i: number): void { this.at = i; }
  update(dt: number): void {
    if (this.dead) return;
    this.age += dt;
    const { input } = this.ctx, v = input.stick('move'), push = Math.hypot(v.x, v.y);
    if (push < 0.4) this.held = false;
    else if (!this.held && this.keys.length) {
      this.held = true;
      if (!this.mark) { if (this.at < 0) this.at = 0; }
      else {
        // The nearest button in that direction.
        const c = this.keys[this.at], x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y);
        let best = -1, least = 1e9;
        this.keys.forEach((k, i) => { const dx = k.x - c.x, dy = k.y - c.y, along = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x); if (along > 8 && along + off * 2 < least) { best = i; least = along + off * 2; } });
        if (best >= 0) this.at = best;
      }
      this.point(); sfx(this.ctx, 'move');
    }
    if (input.pressed('use') && this.age > 0.25 && this.keys.length) { if (this.at < 0) { this.at = 0; this.point(); } else { const k = this.keys[Math.min(this.at, this.keys.length - 1)]; this.press(k); } }
  }
  private point(): void {
    const k = this.keys[this.at];
    this.mark?.kill();
    this.mark = sk.panel({ x: k.x, y: k.y, width: k.w + 12, height: k.h + 12, style: 'pick', layer: LAYER.sheet + this.up + 0.95 });
  }
  get closed(): boolean { return this.dead; }
  kill(): void { if (this.dead) return; this.dead = true; this.mark?.kill(); for (const a of this.all) a.kill(); this.all = []; }
}

// ───────── Sound ─────────

const played: Record<string, number> = {};
const LOUD: Record<string, number> = { move: 0.35, tap: 0.6, step: 0.25, swing: 0.45, hit: 0.6, clink: 0.6, light: 0.8, right: 0.85, wrong: 0.6, clear: 0.8, ouch: 0.8 };
let clock = 0;
export function tick(dt: number): void { clock += dt; }
/** Plays a sound, but never the same one twice at once. */
export function sfx(ctx: Ctx, name: string, volume = 1): void {
  if (clock - (played[name] ?? -9) < 0.05 && clock > (played[name] ?? 0)) return;
  played[name] = clock;
  if (name in SOUNDS || name + '1' in SOUNDS) hear(ctx, name, { volume: volume * (LOUD[name] ?? 0.7) });
}
export const ease = (t: number): number => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
