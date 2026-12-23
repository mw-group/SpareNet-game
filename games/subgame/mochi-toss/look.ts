// How everything looks. Every thing is made of shapes; naming its picture in READY switches that one thing to
// its file in assets/. art.md lists size and content of each file. Boards and roads have many lengths, so
// their pictures are cut in nine parts (BOARDS); posts are always drawn here.
import type { Actor, Ctx, ShapeDef, TextDef } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';
import { skin, type Face, type SkinStyle } from '../../../engine/api/skin';
import { BALL_R, GRASS, MOCHI_R, type Thing } from './rules';

export const W = 960;
export const H = 540;

export const PAL = {
  ink: '#3a2b3f', text: '#fff8ec', dim: '#d8c4b8', panel: '#4a3348', panelLit: '#7a5468', accent: '#e4572e', gold: '#ffd166', white: '#ffffff',
  mochi: '#fffaf0', mochiShade: '#eadccb', blush: '#f7b7a8',
  wood: '#b9793f', woodDark: '#8d5628', woodLight: '#dca566', board: '#f0bd72', boardDark: '#c98a45', boardLight: '#ffdb9c',
  post: '#7d5136', postDark: '#5f3b28', box: '#d9734e', boxDark: '#a94d33', boxLight: '#f19a72',
  stone: '#8b8fa3', stoneDark: '#6a6d82', stoneLight: '#b4b8c9', iron: '#51495e', ironLight: '#8a8099',
  lantern: '#ef4b3f', lanternDark: '#b9302d', lanternLight: '#ffb35c', rope: '#6b4a35',
  lacquer: '#2f2437', lacquerRed: '#c93a3a', rice: '#fffdf6', nori: '#2c3a35',
  rabbit: '#fff6ec', rabbitShade: '#ecd9cd', scarf: '#3e8fb0', bamboo: '#8fae4f', bambooDark: '#678235',
};

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const rect = (width: number, height: number, color: string, radius = 0): ShapeDef => ({ kind: 'rect', width, height, color, radius });
export const circle = (radius: number, color: string): ShapeDef => ({ kind: 'circle', radius, color });

export function put(ctx: Ctx, x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor {
  const a = ctx.world.spawn({ x, y, shape, layer });
  if (angle) a.angle = angle;
  return a;
}
/** Every text has a dark rim and a small shadow, so it reads well on sky, wood and paper alike. */
export function inked(size: number): Pick<TextDef, 'outline' | 'shadow' | 'font'> {
  return { font: 'sign', outline: { color: '#4a2320', width: Math.max(2, Math.round(size * 0.11)) }, shadow: { color: '#2a0f1080', dy: -Math.max(1, Math.round(size * 0.07)) } };
}
export function label(ctx: Ctx, x: number, y: number, text: string, size: number, color: string, layer = 60, more: Partial<TextDef> = {}): Actor {
  return ctx.world.spawn({ x, y, text: { text, size, color, align: 'center', ...inked(size), ...more }, layer });
}

// ───────── Buttons and panels ─────────

/** Sweets on a tray: glossy red bean, matcha and caramel buttons, wooden plates with a cream rim. */
const CREAM = { color: '#fff3dc', width: 3 };
const FACES: Record<string, Face> = {
  panel: { color: '#b8704a', color2: '#8a4a35', radius: 26, border: { color: '#fff3dc', width: 5 }, edge: 8, edgeColor: '#552a22', gloss: 0.1, shadow: { color: '#2a0f1080', dy: 8, blur: 16 } },
  main: { color: '#ff8a5c', color2: '#dd4630', radius: 18, edge: 7, edgeColor: '#8c2620', gloss: 0.4, border: CREAM, shadow: { color: '#2a0f1070', dy: 5, blur: 8 } },
  side: { color: '#c98a5a', color2: '#9c5c3e', radius: 18, edge: 7, edgeColor: '#5e3226', gloss: 0.3, border: CREAM, shadow: { color: '#2a0f1070', dy: 5, blur: 8 } },
  go: { color: '#9cc65a', color2: '#5f9440', radius: 18, edge: 7, edgeColor: '#355c28', gloss: 0.4, border: CREAM, shadow: { color: '#2a0f1070', dy: 5, blur: 8 } },
  hint: { color: '#ffd166', color2: '#e29a32', radius: 18, edge: 7, edgeColor: '#8f5a18', gloss: 0.4, border: CREAM, shadow: { color: '#2a0f1070', dy: 5, blur: 8 } },
  plate: { edge: 0, color: '#8a4f3a', color2: '#643327', radius: 19, gloss: 0.2, border: { color: '#fff3dc', width: 2 }, shadow: { color: '#2a0f1060', dy: 3, blur: 6 } },
  round: { edge: 0, color: '#ff8a5c', color2: '#dd4630', radius: 21, gloss: 0.4, border: { color: '#fff3dc', width: 2 }, shadow: { color: '#2a0f1060', dy: 3, blur: 6 } },
  inset: { edge: 0, color: '#5a2d24', color2: '#74402f', radius: 12, gloss: 0, highlight: 0, border: { color: '#4a2320', width: 2 }, shadow: { color: '#00000000' } },
  choice: { edge: 0, color: '#ffe06640', color2: '#ffe06640', radius: 24, border: { color: '#ffe066', width: 4 }, shadow: { color: '#ffe066b0', dy: 0, blur: 12 } },
};
/** A picture face without anything of the drawn ones. */
const PLAIN: Face = { edge: 0, gloss: 0, highlight: 0, border: { color: '#00000000', width: 0 }, shadow: { color: '#00000000' } };
const SWEETS: SkinStyle = {
  font: 'sign',
  panels: FACES, panel: FACES.panel,
  button: { ...FACES.side, text: { size: 25, color: '#fffaf0', ...inked(25) } },
  buttons: { primary: { ...FACES.main } },
  controls: {
    button: { text: { size: 18, ...inked(18) } },
    buttons: {
      toss: { label: { ja: 'なげる', en: 'Throw', zh: '投掷' } },
      arc: { label: { ja: '高さ', en: 'Arc', zh: '高低' } },
      undo: { label: { ja: 'もどす', en: 'Undo', zh: '撤回' } },
      go: { label: { ja: 'ころがす', en: 'Roll', zh: '滚动' } },
    },
  },
  dialog: { title: { size: 38, color: '#ffe08a', ...inked(38) }, text: { size: 20, color: '#fff0dc', ...inked(20) } },
};
/** One piece of the set at a place. */
export function sweet(ctx: Ctx, style: string, x: number, y: number, width: number, height: number, layer: number): Actor {
  return skin(ctx, SWEETS).panel({ x, y, width, height, style, layer });
}

// ───────── Pictures ─────────

const READY = [
  'ball', 'mochi', 'mochi_side', 'mochi_air', 'stone', 'lantern', 'box', 'lunchbox', 'rabbit', 'arm', 'tower',
  'sky1', 'sky2', 'sky3', 'hills1', 'hills2', 'hills3', 'moon', 'grass', 'plank', 'road',
];

/** Display size of every picture. The files may be larger, for sharp screens. */
export const SIZE: Record<string, [number, number]> = {
  ball: [36, 36], mochi: [48, 26], mochi_side: [40, 34], mochi_air: [32, 32], stone: [48, 48], lantern: [52, 62], box: [40, 40], lunchbox: [96, 66],
  rabbit: [60, 84], arm: [78, 22], tower: [96, 200], plank: [144, 20], road: [144, 22],
  sky1: [1000, 580], sky2: [1000, 580], sky3: [1000, 580], hills1: [1000, 320], hills2: [1000, 340], hills3: [1000, 420], moon: [150, 150], grass: [1000, 60],
};
export const IMAGES: Record<string, string> = Object.fromEntries(Object.keys(SIZE).filter((n) => READY.includes(n)).map((n) => [n, n + '.png']));

/** Pictures that stretch: how far their corners reach in, in picture pixels, and the height the picture was drawn for. */
const BOARDS: Record<string, { inset: [number, number, number, number]; height: number }> = {
  plank: { inset: [48, 24, 48, 24], height: 60 }, road: { inset: [48, 27, 48, 27], height: 66 },
};

/** One shape of a look: offset from the middle of the thing, shape, own angle, name for motion. */
type Part = [number, number, ShapeDef, number?, string?];

/** Something drawn as a set of shapes that turn together or, once its picture exists, as that picture. */
export class Look {
  readonly drawn: boolean;
  private parts: { a: Actor; ox: number; oy: number; rot: number; role: string }[] = [];
  constructor(private ctx: Ctx, name: string, private layer: number, parts: Part[], size?: [number, number], oy = 0, ox = 0) {
    this.drawn = Boolean(IMAGES[name]);
    if (this.drawn) {
      const [width, height] = size ?? SIZE[name];
      const board = BOARDS[name];
      const a = board
        ? skin(ctx, SWEETS).panel({ x: 0, y: 0, width, height, layer, style: { ...PLAIN, image: name, inset: board.inset, scale: height / board.height } })
        : ctx.world.spawn({ x: 0, y: 0, layer, image: name, size: { width, height } });
      this.parts.push({ a, ox, oy, rot: 0, role: 'picture' });
    } else for (const p of parts) this.add(p);
  }
  add([ox, oy, shape, rot = 0, role = '']: Part): void {
    this.parts.push({ a: put(this.ctx, 0, 0, this.layer + this.parts.length * 0.001, shape), ox, oy, rot, role });
  }
  place(x: number, y: number, angle = 0, sx = 1, sy = 1): void {
    const c = Math.cos((angle * Math.PI) / 180), s = Math.sin((angle * Math.PI) / 180);
    for (const p of this.parts) {
      const ox = p.ox * sx, oy = p.oy * sy;
      p.a.x = x + ox * c - oy * s;
      p.a.y = y + ox * s + oy * c;
      p.a.angle = angle + p.rot;
      p.a.scaleX = sx;
      p.a.scaleY = sy;
    }
  }
  /** Show or hide the shapes with one name, for blinking eyes and the like. */
  show(role: string, on: boolean): void { for (const p of this.parts) if (p.role === role) p.a.visible = on; }
  set visible(v: boolean) { for (const p of this.parts) p.a.visible = v; }
  set alpha(v: number) { for (const p of this.parts) p.a.alpha = v; }
  kill(): void { for (const p of this.parts) p.a.kill(); }
}

// ───────── Things ─────────

function boardParts(w: number, h: number, base: string, dark: string, light: string): Part[] {
  const parts: Part[] = [[0, 0, rect(w, h, dark, 4)], [0, 1.5, rect(w - 3, h - 5, base, 3)], [0, h / 2 - 2.5, rect(w - 8, 3, light, 1.5)]];
  for (let i = 1; i < Math.floor(w / 46); i++) parts.push([(i - w / 92) * 46, -0.5, rect(2, h - 7, dark, 1)]);
  return parts;
}

const RICE: Part[] = [
  [0, 0, circle(BALL_R + 1, PAL.mochiShade)], [0, 1, circle(BALL_R, PAL.rice)], [0, -9, rect(18, 12, PAL.nori, 3)],
  [-5, 3, circle(1.9, PAL.ink), 0, 'eye'], [5, 3, circle(1.9, PAL.ink), 0, 'eye'], [-9, -1, circle(2.4, PAL.blush)], [9, -1, circle(2.4, PAL.blush)],
];

export function riceBall(ctx: Ctx, layer: number): Look { return new Look(ctx, 'ball', layer, RICE); }

/** The look of a thing of the rules, placed on it every frame. */
export function lookOf(ctx: Ctx, th: Thing): Look {
  const { w, h, r } = th;
  switch (th.look) {
    case 'road': return new Look(ctx, 'road', 10, boardParts(w, h, PAL.wood, PAL.woodDark, PAL.woodLight), [w, h]);
    case 'post': return new Look(ctx, 'post', 8, [
      [0, 0, rect(w, h, PAL.postDark, 3)], [-1.5, 0, rect(w - 6, h, PAL.post, 2)], [0, h / 2 - 5, rect(w + 6, 10, PAL.postDark, 3)],
      ...Array.from({ length: Math.floor(h / 70) }, (_, i): Part => [0, h / 2 - 50 - i * 70, rect(w, 4, PAL.postDark)]),
    ]);
    case 'plank': return new Look(ctx, 'plank', 12, boardParts(w, h, PAL.board, PAL.boardDark, PAL.boardLight), [w, h]);
    case 'peg': return new Look(ctx, 'peg', 13, [[0, 0, circle(r, PAL.iron)], [-r * 0.25, r * 0.25, circle(r * 0.4, PAL.ironLight)]]);
    case 'box': {
      const k = Math.min(w, h);
      return new Look(ctx, 'box', 11, [
        [0, 0, rect(w, h, PAL.boxDark, 4)], [0, 0, rect(w - 6, h - 6, PAL.box, 2)], [0, 0, rect(k * 0.42, k * 0.42, PAL.boxLight, k * 0.21)], [0, 0, rect(k * 0.2, k * 0.2, PAL.boxDark, k * 0.1)],
        [0, h / 2 - 3, rect(w, 5, PAL.boxLight, 2)],
      ], [w, h]);
    }
    case 'stone': return new Look(ctx, 'stone', 12, [
      [0, 0, circle(r, PAL.stoneDark)], [-1, 1.5, circle(r - 2.5, PAL.stone)], [-r * 0.35, r * 0.4, circle(r * 0.28, PAL.stoneLight)],
      [-r * 0.25, 0, rect(r * 0.32, 2.5, PAL.ink, 1), -14], [r * 0.3, 0, rect(r * 0.32, 2.5, PAL.ink, 1), 14], [0, -r * 0.4, rect(r * 0.4, 2.5, PAL.ink, 1)],
    ], [r * 2.2, r * 2.2]);
    case 'lantern': return new Look(ctx, 'lantern', 14, [
      [0, 0, circle(r * 2.1, PAL.lanternLight + '1c')], [0, 0, rect(r * 2, r * 1.8, PAL.lantern, r * 0.85)], [0, 0, rect(r * 1.1, r * 1.8, PAL.lanternLight, r * 0.5)],
      ...[-0.5, 0, 0.5].map((k): Part => [0, k * r, rect(r * (k ? 1.8 : 2), 2, PAL.lanternDark)]),
      [0, r * 0.92, rect(r * 0.9, 6, PAL.lacquer, 2)], [0, -r * 0.92, rect(r * 0.9, 6, PAL.lacquer, 2)],
    ], [r * 2.3, r * 2.6]);
    case 'mochi': {
      const look = th.flat
        ? new Look(ctx, 'mochi', 20, [
          [0, 5, rect(46, 13, PAL.mochiShade, 6)], [0, 7, rect(44, 12, PAL.mochi, 6)], [0, 9, rect(28, 12, PAL.mochi, 6)], [-16, 0, rect(9, 14, PAL.mochi, 4)], [15, 1, rect(8, 11, PAL.mochi, 4)],
          [-5, 10, circle(1.6, PAL.ink)], [5, 10, circle(1.6, PAL.ink)], [-10, 7, circle(2, PAL.blush)], [10, 7, circle(2, PAL.blush)],
        ], undefined, 4)
        : new Look(ctx, 'mochi_side', 20, [
          [0, -1, circle(MOCHI_R + 1, PAL.mochiShade)], [0, 0, circle(MOCHI_R, PAL.mochi)], [0, -11, rect(34, 11, PAL.mochi, 5)],
          [-4, 4, circle(1.6, PAL.ink)], [4, 4, circle(1.6, PAL.ink)], [-9, 1, circle(2, PAL.blush)], [9, 1, circle(2, PAL.blush)],
        ], undefined, 0);
      return look;
    }
    default: return new Look(ctx, '', 5, []);
  }
}

/** The lunch box is one thing to look at but three to bump into, so it is drawn apart. */
export function lunchBox(ctx: Ctx, x: number, y: number): { lid(open: number): void } {
  put(ctx, x, (y - 2 + GRASS) / 2, 7, rect(56, y - 2 - GRASS, PAL.post, 4));
  put(ctx, x + 18, (y - 2 + GRASS) / 2, 7.1, rect(20, y - 2 - GRASS, PAL.postDark, 4));
  if (IMAGES.lunchbox) {
    const a = ctx.world.spawn({ x, y: y + 22, layer: 15, image: 'lunchbox', size: { width: 96, height: 66 } });
    return { lid: (k) => { a.scaleY = 1 + Math.sin(k * Math.PI) * 0.12; } };
  }
  put(ctx, x, y + 14, 9, rect(76, 30, PAL.lacquer, 3));
  put(ctx, x + 38, y + 26, 15, rect(8, 54, PAL.lacquerRed, 3));
  put(ctx, x - 38, y + 13, 15, rect(8, 28, PAL.lacquerRed, 3));
  put(ctx, x, y + 3, 15, rect(84, 10, PAL.lacquerRed, 4));
  put(ctx, x - 22, y + 14, 9.1, circle(8, '#f2c14e'));
  put(ctx, x + 24, y + 15, 9.1, circle(9, '#7fae5a'));
  put(ctx, x + 38, y + 68, 14, rect(3, 34, PAL.ink));
  const cloth = put(ctx, x + 50, y + 77, 14, rect(24, 15, PAL.accent, 3));
  const dot = put(ctx, x + 50, y + 77, 14.1, circle(4, PAL.white));
  return { lid: (k) => { const s = 1 + Math.sin(k * Math.PI) * 0.4; cloth.scaleY = s; dot.scaleX = dot.scaleY = s; } };
}

// ───────── The rabbit and its catapult ─────────

export const PIVOT = { x: -444, y: -16 };
const ARM = 46;

export class Thrower {
  private body: Look;
  private arm: Look;
  private cup: Look;
  private swing = 1;
  private t = 0;
  cheer = false;
  /** Pulls the arm back and leans the rabbit with the height of the aim, -1 to 1. */
  aim = 0;
  /** Hangs its head for a moment when the rice ball is lost. */
  sad = false;
  private lean = 0;
  private droop = 0;
  constructor(ctx: Ctx, private x = -442, private foot = -40) {
    if (IMAGES.tower) ctx.world.spawn({ x: x + 2, y: foot - 100, layer: 6, image: 'tower', size: { width: 96, height: 200 } });
    else {
      for (const s of [-1, 1]) put(ctx, x + s * 26, (foot + GRASS) / 2, 6, rect(12, foot - GRASS, PAL.postDark, 2));
      for (const [y, a] of [[foot - 60, 32], [foot - 60, -32], [foot - 140, 32], [foot - 140, -32]]) put(ctx, x, y, 5.9, rect(74, 7, PAL.post, 2), a);
      put(ctx, x, foot - 6, 6.2, rect(84, 13, PAL.woodDark, 3));
      put(ctx, x, foot - 3, 6.3, rect(82, 6, PAL.woodLight, 2));
    }
    this.arm = new Look(ctx, 'arm', 7, [
      [ARM / 2 - 6, 0, rect(ARM + 12, 8, PAL.bambooDark, 4)], [ARM / 2 - 6, 1, rect(ARM + 10, 5, PAL.bamboo, 2)], [6, 0, rect(3, 9, PAL.bambooDark, 1)], [24, 0, rect(3, 9, PAL.bambooDark, 1)],
      [ARM, 4, rect(26, 8, PAL.woodDark, 4)],
    ], undefined, 4, ARM / 2);
    this.cup = new Look(ctx, '', 7.2, [[0, 0, circle(6, PAL.iron)], [0, -14, rect(8, 22, PAL.woodDark, 2)]]);
    this.body = new Look(ctx, 'rabbit', 7.5, [
      [-7, 66, rect(9, 32, PAL.rabbitShade, 4), 10], [5, 67, rect(9, 32, PAL.rabbit, 4), -6], [5, 66, rect(4, 22, PAL.blush, 2), -6],
      [-13, 14, circle(6, PAL.white)], [0, 15, rect(28, 30, PAL.rabbit, 13)], [-6, 3, rect(13, 7, PAL.rabbitShade, 3)], [8, 3, rect(13, 7, PAL.rabbitShade, 3)],
      [1, 40, rect(34, 28, PAL.rabbit, 13)], [1, 27, rect(28, 7, PAL.scarf, 3)], [-12, 21, rect(7, 14, PAL.scarf, 3), 12],
      [6, 42, circle(2.6, PAL.ink)], [15, 42, circle(2.2, PAL.ink)], [11, 37, circle(1.8, PAL.accent)], [1, 37, circle(3, PAL.blush)],
    ], undefined, 42);
    this.step(0);
  }
  throwNow(): void { this.swing = 0; }
  /** Where the mochi waits in the cup. */
  get rest(): { x: number; y: number } { const a = (this.angle * Math.PI) / 180; return { x: PIVOT.x + Math.cos(a) * ARM - Math.sin(a) * 14, y: PIVOT.y + Math.sin(a) * ARM + Math.cos(a) * 14 }; }
  private get angle(): number {
    const k = this.swing;
    const rest = 12 - this.lean * 9 + Math.sin(this.t * 1.7) * 1.2;
    return k < 0.12 ? rest + (k / 0.12) * (108 - rest) : k < 0.45 ? 108 : 108 - Math.min(1, (k - 0.45) / 0.4) * (108 - rest);
  }
  step(dt: number): void {
    this.t += dt;
    this.swing += dt;
    this.lean += (this.aim - this.lean) * (1 - Math.exp(-6 * dt));
    this.droop += ((this.sad ? 1 : 0) - this.droop) * (1 - Math.exp(-5 * dt));
    this.arm.place(PIVOT.x, PIVOT.y, this.angle);
    this.cup.place(PIVOT.x, PIVOT.y);
    // It ducks as the arm flies up, jumps after the mochi, and hops on the spot now and then while it waits.
    const k = this.swing, leap = k < 0.5 ? Math.sin((k / 0.5) * Math.PI) * 13 : 0, turn = this.t % 5.2, idle = !this.cheer && turn < 0.4 ? Math.sin((turn / 0.4) * Math.PI) * 5 : 0;
    const hop = this.cheer ? Math.abs(Math.sin(this.t * 6)) * 14 : Math.max(leap, idle) * (1 - this.droop), breathe = Math.sin(this.t * 2.6) * 0.022, kick = k < 0.12 ? -0.14 * Math.sin((k / 0.12) * Math.PI) : hop * 0.004;
    const tilt = this.cheer ? Math.sin(this.t * 6) * 7 : -10 * Math.max(0, 1 - k / 0.5) + this.lean * 5 + Math.sin(this.t * 1.3) * 1.6 - this.droop * 12;
    this.body.place(this.x - 16, this.foot + hop, tilt, 0.82 * (1 - breathe - kick * 0.6), 0.82 * (1 + breathe + kick - this.droop * 0.1));
  }
}

// ───────── Backdrop ─────────

interface Theme { sky: string[]; moon: string; halo: string; hills: string[]; grass: string; grassDark: string; reed: string; song: string }
export const THEMES: Theme[] = [
  { sky: ['#f6a25e', '#f7b06a', '#f9bf7b', '#fbce90', '#fddcaa'], moon: '#fff3d0', halo: '#fff3d033', hills: ['#dd8456', '#b9644e', '#8c4c4d'], grass: '#7c8f45', grassDark: '#5c7038', reed: '#ffe0a3', song: 'dusk' },
  { sky: ['#5b4a86', '#6f5492', '#87609b', '#a26fa1', '#c084a4'], moon: '#fff6dc', halo: '#fff6dc2c', hills: ['#6d5088', '#54427a', '#3f3566'], grass: '#4f7a5c', grassDark: '#3a5f4c', reed: '#e6cfe0', song: 'moon' },
  { sky: ['#5f9fb5', '#79b0ba', '#97c1bd', '#b8d1be', '#d9dfbd'], moon: '#fffdf0', halo: '#fffdf03a', hills: ['#7fae9f', '#5b9088', '#417471'], grass: '#7fa04f', grassDark: '#5d8040', reed: '#fff0c4', song: 'dusk' },
];
export const themeOf = (level: number): number => Math.min(2, Math.floor(level / 5));

/** Sky, moon, hills and grass; the result moves the reeds and clouds. */
export function backdrop(ctx: Ctx, index: number): (dt: number) => void {
  const th = THEMES[index], r = ctx.random, n = index + 1;
  if (IMAGES['sky' + n]) ctx.world.spawn({ x: 0, y: 0, layer: -100, image: 'sky' + n, size: { width: 1000, height: 580 } });
  else th.sky.forEach((c, i) => { const top = 290 - i * 92, h = top + 290; put(ctx, 0, top - h / 2, -100 + i, rect(1000, h, c)); });
  put(ctx, 250, 120, -90, circle(118, th.halo));
  put(ctx, 250, 120, -89, circle(92, th.halo));
  if (IMAGES.moon) ctx.world.spawn({ x: 250, y: 120, layer: -88, image: 'moon', size: { width: SIZE.moon[0], height: SIZE.moon[1] } });
  else put(ctx, 250, 120, -88, circle(70, th.moon));
  const clouds = IMAGES['sky' + n] ? [] : [0, 1, 2, 3].map((i) => {
    const y = 210 - i * 46, k = r.range(0.7, 1.2), parts = [[0, 0, 120, 16], [-34, 8, 60, 16], [26, 9, 74, 18]].map(([ox, oy, w, h]) => ({ ox: ox * k, a: put(ctx, 0, y + oy * k, -84, rect(w * k, h * k, '#ffffff38', 8 * k)) }));
    return { x: -420 + i * 270, v: r.range(4, 9), parts };
  });
  if (IMAGES['hills' + n]) {
    const [width, height] = SIZE['hills' + n];
    ctx.world.spawn({ x: 0, y: -256 + height / 2, layer: -70, image: 'hills' + n, size: { width, height } });
  }
  else {
    for (const [x, y, k] of [[-360, -260, 260], [60, -300, 300], [420, -250, 250]]) put(ctx, x, y, -70, circle(k, th.hills[0]));
    for (const [x, y, k] of [[-180, -330, 230], [250, -360, 270], [-470, -330, 220]]) put(ctx, x, y, -69, circle(k, th.hills[1]));
    for (const [x, y, k] of [[-330, -420, 240], [80, -450, 270], [470, -410, 240]]) put(ctx, x, y, -68, circle(k, th.hills[2]));
  }
  const reeds: { a: Actor; b: Actor; x: number; h: number; p: number }[] = [];
  // The drawn hills have their own grasses.
  for (let i = 0; i < 16 && !IMAGES['hills' + n]; i++) {
    const x = -470 + i * 63 + r.range(-20, 20), h = r.range(34, 66);
    reeds.push({ a: put(ctx, x, GRASS + h / 2 - 4, 3, rect(2.5, h, th.grassDark, 1)), b: put(ctx, x, GRASS + h, 3.1, rect(7, 24, th.reed, 3)), x, h, p: r.range(0, 6) });
  }
  if (IMAGES.grass) ctx.world.spawn({ x: 0, y: GRASS - 26, layer: 4, image: 'grass', size: { width: 1000, height: 60 } });
  else {
    put(ctx, 0, GRASS - 30, 4, rect(1000, 60, th.grassDark));
    put(ctx, 0, GRASS - 5, 4.1, rect(1000, 12, th.grass, 4));
  }
  let t = 0;
  return (dt) => {
    t += dt;
    for (const c of clouds) { c.x += c.v * dt; if (c.x > 600) c.x = -600; for (const p of c.parts) p.a.x = c.x + p.ox; }
    for (const k of reeds) {
      const lean = Math.sin(t * 1.3 + k.p + k.x * 0.01) * 7, s = Math.sin((lean * Math.PI) / 180);
      k.a.angle = -lean; k.a.x = k.x + (s * k.h) / 2;
      k.b.angle = -lean * 1.6; k.b.x = k.x + s * k.h * 1.1;
    }
  };
}

// ───────── Effects ─────────

export const EFFECT = {
  /** A mochi landing: a soft puff of rice flour. */
  flour: [
    { look: 'smoke', count: [6, 8], life: [0.35, 0.65], speed: [40, 150], drag: 3.5, area: 8, size: [16, 46], color: '#fffaf0', alpha: [0.75, 0.45, 0], spin: [10, 50] },
    { look: 'dot', count: [5, 7], life: [0.3, 0.5], speed: [80, 220], gravity: 600, size: [7, 2], color: '#ffffff' },
  ],
  /** Flour that a flying mochi loses. */
  wake: [{ look: 'soft', count: 1, life: [0.25, 0.45], speed: [5, 25], area: 5, size: [17, 3], color: '#fffaf0', alpha: [0.6, 0] }],
  /** The rice ball knocking against something. */
  knock: [
    { look: 'smoke', count: [3, 5], life: [0.3, 0.5], speed: [30, 110], drag: 3.5, area: 8, size: [12, 32], color: '#fffaf0', alpha: [0.6, 0.3, 0], spin: [10, 50] },
    { look: 'dot', count: [2, 4], life: [0.3, 0.5], speed: [60, 160], angle: 90, spread: 160, gravity: 600, size: [6, 2], color: '#ffffff' },
  ],
  /** Grains of rice behind the rolling ball. */
  grain: [{ look: 'dot', count: 1, life: [0.35, 0.6], speed: [20, 70], angle: 90, spread: 120, gravity: 420, area: 8, size: [5, 2], color: '#ffffff', alpha: [0.95, 0] }],
  /** The rice ball in the grass. */
  tumble: [
    { look: 'leaf', count: [12, 15], life: [0.7, 1.2], speed: [80, 230], angle: 90, spread: 150, drag: 1.6, gravity: 260, area: 14, size: [16, 11], color: ['#9cc65a', '#6f9440', '#ffe0a3'], pickColor: true, alpha: [1, 1, 0], spin: [80, 260] },
    { look: 'smoke', count: [5, 7], life: [0.5, 0.9], speed: [30, 120], angle: 90, spread: 170, drag: 3, area: 10, size: [20, 54], color: '#efe3c0', alpha: [0.5, 0.25, 0], spin: [10, 40] },
  ],
  /** Seeds of the autumn grass on the wind, and fireflies on the moon levels. */
  seed: [{ look: 'leaf', count: 1, life: [6, 9], speed: [22, 46], angle: 200, spread: 40, gravity: 2, size: [11, 9], color: ['#ffe0a3', '#fff0c4', '#f3b27a'], alpha: [0, 0.8, 0.8, 0], spin: [20, 80] }],
  glow: [{ look: 'soft', count: 1, life: [3, 5], speed: [8, 26], angle: 90, spread: 200, size: [13, 9], color: ['#fff3a8', '#d8ff9a'], alpha: [0, 0.8, 0.3, 0.8, 0], glow: true }],
  /** The lunch box waiting for its rice ball. */
  wish: [{ look: 'star', count: 1, life: [0.7, 1.1], speed: [10, 30], angle: 90, spread: 60, area: 34, size: [15, 0], color: ['#ffffff', '#ffd166'], spin: [20, 90] }],
  /** A mochi that holds two things together. */
  glue: [
    { look: 'soft', count: 1, life: 0.3, size: [40, 100], color: '#ffe08a', alpha: [0.6, 0] },
    { look: 'smoke', count: [7, 9], life: [0.4, 0.7], speed: [50, 170], drag: 3.5, area: 8, size: [18, 50], color: '#fffaf0', alpha: [0.75, 0.45, 0], spin: [10, 50] },
    { look: 'star', count: [6, 8], life: [0.4, 0.7], speed: [80, 200], drag: 2.5, size: [22, 0], color: ['#ffffff', '#ffd166'], spin: [40, 160] },
  ],
} satisfies Record<string, ParticleDef[]>;
