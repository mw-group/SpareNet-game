// Everything that is seen on the roof, put together from circles and rectangles. A name listed in READY is
// drawn with its picture from assets/img instead; see art.md.
import { PLATES } from './skin';
import type { Actor, Color, Ctx, ShapeDef } from '../../../engine/api/core';
import { CELL, COLS, ROWS, cellX, cellY, type Game, type Gate, type ToolKind, type WaterKind } from './rules';

export const W = 960;
export const H = 540;
/** The roof sits a little above the middle, because the tool bar is taller than the line on top. */
export const UP = 16;
export const PAL = {
  ink: '#1d2740', paper: '#fffaf0', gold: '#ffce4a', dim: '#b9c6de', main: '#e8604c', mainInk: '#7a2413', side: '#3a5480', bar: '#1b2540', ok: '#7fe0a0', no: '#ff7b6b',
  pipe: '#5d6d86', pipeIn: '#39465e', pipeLip: '#8496b2', water: '#4fb4ea',
};
export const LAYER = { roof: -20, pipe: -10, floor: 0, water: 4, tool: 8, over: 14, fx: 16, rain: 18, hud: 30, menu: 50 };

export const SIZES: Record<string, [number, number]> = { umbrella: [58, 58], sponge: [54, 54], stove: [54, 54], fan: [58, 58], mist: [26, 26], drop: [32, 36], big: [46, 50], hail: [34, 34], mud: [40, 36], storm: [70, 72], wheel: [64, 64], house: [76, 84], cloud: [92, 66], cat: [50, 50], chimney: [50, 50], skylight: [50, 50], plant: [50, 50], 'cat-sit': [54, 54], 'cat-tail': [13, 37], 'cat-jump': [78, 50], 'skylight-open': [74, 54], vine: [60, 16], 'umbrella-shut': [26, 60], foot: [16, 12], sun: [96, 96] };
export const READY: string[] = Object.keys(SIZES);
/** Four roofs: red tiles, slate, moss, late evening. */
export const ROOF_PICTURES = ['roof-red', 'roof-slate', 'roof-moss', 'roof-night'];
export const IMAGES: Record<string, string> = { ...PLATES, ...Object.fromEntries([...READY, ...ROOF_PICTURES].map((n) => [n, `img/${n}.png`])) };

// ───────── parts that move together ─────────

/** [shape, x, y, angle] */
type Part = [ShapeDef, number, number, number?];
const rect = (width: number, height: number, color: Color, x = 0, y = 0, angle = 0, radius = 0): Part => [{ kind: 'rect', width, height, color, radius }, x, y, angle];
const disc = (radius: number, color: Color, x = 0, y = 0): Part => [{ kind: 'circle', radius, color }, x, y];

export class Figure {
  private parts: { a: Actor; x: number; y: number; angle: number }[];
  constructor(ctx: Ctx, name: string, parts: Part[], layer: number, public x = 0, public y = 0) {
    const s = SIZES[name];
    this.parts = IMAGES[name] && s
      ? [{ a: ctx.world.spawn({ x, y, image: name, size: { width: s[0], height: s[1] }, layer }), x: 0, y: 0, angle: 0 }]
      : parts.map(([shape, px, py, angle = 0]) => ({ a: ctx.world.spawn({ x: x + px, y: y + py, shape, layer }), x: px, y: py, angle }));
    this.set(x, y);
  }
  set(x: number, y: number, scale = 1, angle = 0, wide = 1): void {
    this.x = x; this.y = y;
    const t = (angle * Math.PI) / 180, c = Math.cos(t) * scale, s = Math.sin(t) * scale;
    for (const p of this.parts) {
      const px = p.x * wide;
      p.a.x = x + px * c - p.y * s; p.a.y = y + px * s + p.y * c;
      p.a.angle = p.angle + angle; p.a.scaleX = scale * wide; p.a.scaleY = scale;
    }
  }
  fade(alpha: number): void { for (const p of this.parts) p.a.alpha = alpha; }
  show(on: boolean): void { for (const p of this.parts) p.a.visible = on; }
  layer(n: number): void { for (const p of this.parts) p.a.layer = n; }
  kill(): void { for (const p of this.parts) p.a.kill(); this.parts = []; }
}

// ───────── tools ─────────

const TOOL_PARTS: Record<ToolKind, Part[]> = {
  umbrella: [
    disc(27, '#a93b3f'), disc(25, '#e8604c'),
    ...[0, 45, 90, 135].map((a) => rect(50, 3, '#b8433f', 0, 0, a)),
    ...[22, 112, 202, 292].map((a) => rect(20, 11, '#ffe3d3', Math.cos((a * Math.PI) / 180) * 14, Math.sin((a * Math.PI) / 180) * 14, a, 4)),
    disc(5, '#fff3dd'),
  ],
  sponge: [
    rect(50, 42, '#c98f1f', 0, -2, 0, 12), rect(48, 38, '#ffd24f', 0, 1, 0, 11), rect(40, 5, '#ffe48c', 0, 15, 0, 2),
    disc(4, '#d99f28', -13, 6), disc(5.5, '#d99f28', 8, 3), disc(3.5, '#d99f28', -3, -9), disc(3, '#d99f28', 16, -9), disc(3, '#d99f28', -17, -8),
  ],
  stove: [
    rect(48, 48, '#2f3546', 0, -2, 0, 12), rect(46, 44, '#4c566e', 0, 1, 0, 11), disc(16, '#2a1b1a'), disc(13, '#ff7a2f'), disc(7, '#ffd34d'),
    rect(32, 3, '#2f3546', 0, 5), rect(32, 3, '#2f3546', 0, -5), disc(2.5, '#c8d2e6', -17, 17), disc(2.5, '#c8d2e6', 17, 17), disc(2.5, '#c8d2e6', -17, -15), disc(2.5, '#c8d2e6', 17, -15),
  ],
  fan: [
    disc(27, '#2d6a72'), disc(24, '#c8ecec'),
    ...[90, 210, 330].map((a) => rect(20, 13, '#3f9aa3', Math.cos((a * Math.PI) / 180) * 12, Math.sin((a * Math.PI) / 180) * 12, a + 22, 6)),
    disc(6, '#2d6a72'), disc(2.5, '#e9ffff'),
  ],
};
export const toolFigure = (ctx: Ctx, kind: ToolKind, x: number, y: number, layer = LAYER.tool): Figure => new Figure(ctx, kind, TOOL_PARTS[kind], layer, x, y);

// ───────── water ─────────

const eyes = (x: number, y: number, r: number, color: Color = PAL.ink): Part[] => [disc(r, color, -x, y), disc(r, color, x, y)];
const WATER_PARTS: Record<WaterKind, Part[]> = {
  mist: [disc(10, '#cfe9f7'), disc(5.5, '#f1fbff', -2, 3), ...eyes(3.2, -1, 1.5)],
  drop: [rect(15, 15, '#2f8fd0', 0, 8, 45, 3), disc(13.5, '#2f8fd0'), disc(11.5, '#5cc0f2', 0, 0), disc(3.4, '#e4f8ff', -5, 5), ...eyes(4, -2, 1.9)],
  big: [rect(22, 22, '#1f5fae', 0, 12, 45, 4), disc(20, '#1f5fae'), disc(17.5, '#3f8fe0'), disc(5, '#d5eeff', -7, 8), ...eyes(6, -2, 2.6), rect(8, 2.4, PAL.ink, 0, -9, 0, 1)],
  hail: [rect(24, 24, '#8fb6d8', 0, 0, 45, 5), rect(20, 20, '#e6f6ff', 0, 0, 45, 4), rect(20, 20, '#c4e2f5', 0, 0, 0, 5), rect(7, 7, '#ffffff', -4, 5, 0, 2), ...eyes(4, -1, 1.8)],
  mud: [disc(16, '#5d4025'), disc(13.5, '#8a6238'), disc(5, '#5d4025', 11, -7), disc(5, '#5d4025', -12, -6), disc(3.4, '#bd9464', -5, 5), ...eyes(4.6, 0, 2, '#23170d')],
  storm: [rect(34, 34, '#33295f', 0, 17, 45, 6), disc(29, '#33295f'), disc(26, '#5a4a9c'), disc(7, '#a99be6', -11, 12), rect(10, 5, '#ffd34d', -3, 14, 62, 1), rect(10, 5, '#ffd34d', 1, 7, 62, 1), ...eyes(9, -3, 3.6, '#fff3b0'), rect(14, 3, '#1e173c', 0, -14, 0, 1)],
};
export const waterFigure = (ctx: Ctx, kind: WaterKind, x: number, y: number, layer = LAYER.water): Figure => new Figure(ctx, kind, WATER_PARTS[kind], layer, x, y);
export const waterColor: Record<WaterKind, Color> = { mist: '#d8effa', drop: '#5cc0f2', big: '#3f8fe0', hail: '#e6f6ff', mud: '#8a6238', storm: '#7c6bd0' };

// ───────── the roof ─────────

const ROOFS: { back: Color; edge: Color }[] = [
  { back: '#5f3a3a', edge: '#8a443b' }, // red tiles
  { back: '#33485f', edge: '#48637b' }, // slate
  { back: '#36523f', edge: '#51724e' }, // moss
  { back: '#33305a', edge: '#4b4675' }, // late evening
];
export const themeOf = (level: number): number => Math.min(3, Math.floor(level / 3));

export function roof(ctx: Ctx, theme: number): void {
  const p = ROOFS[theme], put = (x: number, y: number, width: number, height: number, color: Color, radius = 0): void => { ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color, radius }, layer: LAYER.roof }); };
  put(0, 0, W, H, p.back);
  put(0, UP, COLS * CELL + 16, ROWS * CELL + 12, p.edge, 10);
  ctx.world.spawn({ x: 0, y: UP, image: ROOF_PICTURES[theme], size: { width: COLS * CELL, height: ROWS * CELL }, layer: LAYER.roof });
  // Fine lines between the places where a tool can stand.
  const fine = (x: number, y: number, width: number, height: number): void => { ctx.world.spawn({ x, y, shape: { kind: 'rect', width, height, color: p.edge }, layer: LAYER.roof }).alpha = 0.35; };
  for (let r = 1; r < ROWS; r++) fine(0, cellY(r) + UP + CELL / 2, COLS * CELL, 2);
  for (let c = 1; c < COLS; c++) fine(cellX(c) - CELL / 2, UP, 2, ROWS * CELL);
}

/** Gutters, clouds, wheels and the house. Returns what moves. */
export function plumbing(ctx: Ctx, g: Game): { wheels: Map<string, Figure>; clouds: Figure[]; house: Figure } {
  const put = (x: number, y: number, width: number, height: number, color: Color, layer: number, radius = 0): void => { ctx.world.spawn({ x, y: y + UP, shape: { kind: 'rect', width, height, color, radius }, layer }); };
  const ends: { x: number; y: number }[] = [];
  for (const r of Object.values(g.roads)) {
    const pts = r.points.map((p) => ({ ...p }));
    if (r.to === 'town') pts.push({ ...g.town });
    if (g.level.sources.some((s) => g.roads[s] === r)) {
      // The gutter begins under its cloud, off the roof.
      const d = { x: Math.sign(pts[0].x - pts[1].x), y: Math.sign(pts[0].y - pts[1].y) };
      pts[0].x += d.x * 34; pts[0].y += d.y * 34;
      ends.push(pts[0]);
    }
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], x = (a.x + b.x) / 2, y = (a.y + b.y) / 2, w = Math.abs(a.x - b.x), h = Math.abs(a.y - b.y);
      put(x, y, w + 46, h + 46, PAL.pipe, LAYER.pipe, 12);
      put(x, y + 1.5, w + 42, h + 42, PAL.pipeLip, LAYER.pipe + 1, 11);
      put(x, y, w + 34, h + 34, PAL.pipeIn, LAYER.pipe + 2, 9);
      // Brackets on the long straight pieces.
      for (let k = 1; k < Math.floor((w + h) / CELL); k += 2) put(a.x + Math.sign(b.x - a.x) * k * CELL, a.y + Math.sign(b.y - a.y) * k * CELL, w ? 5 : 50, w ? 50 : 5, PAL.pipe, LAYER.pipe + 1, 2);
    }
  }
  const wheels = new Map(g.wheels.map((w) => [w.key, new Figure(ctx, 'wheel', [
    disc(27, '#6d4526'), disc(22, '#a9713f'), disc(17, PAL.pipeIn), ...[0, 45, 90, 135].map((a) => rect(54, 6, '#c98d52', 0, 0, a, 2)), disc(8, '#6d4526'), disc(3.5, PAL.gold),
  ], LAYER.floor, w.x, w.y + UP)]));
  const clouds = ends.map((p) => new Figure(ctx, 'cloud', [
    disc(20, '#8d9bb8', -20, -4), disc(20, '#8d9bb8', 20, -4), disc(26, '#8d9bb8', 0, 3), disc(17, '#b7c3da', -19, 0), disc(17, '#b7c3da', 19, 0), disc(23, '#c9d3e6', 0, 7), ...eyes(8, 2, 2.6),
  ], LAYER.over, p.x + (p.x < 0 ? -8 : 0), p.y + UP + 2));
  const house = new Figure(ctx, 'house', [
    rect(62, 50, '#d9b382', 0, -12, 0, 5), rect(56, 44, '#f6dcae', 0, -11, 0, 4), rect(48, 48, '#8f3f3a', 0, 18, 45, 5), rect(42, 42, '#c9574b', 0, 18, 45, 4), rect(74, 8, '#8f3f3a', 0, 13, 0, 3), rect(56, 26, '#f6dcae', 0, -4),
    rect(16, 18, '#ffd34d', -13, -9, 0, 2), rect(16, 18, '#ffd34d', 13, -9, 0, 2), rect(2, 18, '#8a6238', -13, -9), rect(2, 18, '#8a6238', 13, -9), disc(6, '#ffe9a8', 0, 26),
  ], LAYER.over, Math.min(440, g.town.x), Math.min(180, g.town.y + UP));
  return { wheels, clouds, house };
}

/** The gate: a round plate whose arrow shows where the water goes, and a board that shuts the other way. */
export class GateView {
  private plate: Figure;
  private arrow: Figure;
  private board: Actor;
  private angle: number;
  constructor(ctx: Ctx, private game: Game, readonly gate: Gate) {
    const x = gate.x, y = gate.y + UP;
    this.plate = new Figure(ctx, 'gate', [disc(29, '#7a5a1e'), disc(27, '#ffce4a'), disc(20, '#5b4316')], LAYER.over, x, y);
    this.arrow = new Figure(ctx, 'arrow', [rect(24, 7, PAL.paper, -3, 0, 0, 3), rect(16, 7, PAL.paper, 8, 5, -45, 3), rect(16, 7, PAL.paper, 8, -5, 45, 3)], LAYER.over + 1, x, y);
    this.board = ctx.world.spawn({ x, y, shape: { kind: 'rect', width: 9, height: 40, color: '#c9574b', radius: 4 }, layer: LAYER.over - 1 });
    this.angle = this.way(gate.open);
    this.update(0, 0);
  }
  private way(k: 'a' | 'b'): number { const [p, q] = this.game.roads[this.gate.def[k]].cells; return (Math.atan2(p[1] - q[1], q[0] - p[0]) * 180) / Math.PI; }
  update(dt: number, time: number): void {
    const want = this.way(this.gate.open), shut = (this.way(this.gate.open === 'a' ? 'b' : 'a') * Math.PI) / 180, d = ((want - this.angle + 540) % 360) - 180;
    this.angle += d * Math.min(1, dt * 14);
    const beat = 1 + 0.04 * Math.sin(time * 4);
    this.plate.set(this.gate.x, this.gate.y + UP, beat);
    this.arrow.set(this.gate.x, this.gate.y + UP, 1, this.angle);
    this.board.x = this.gate.x + Math.cos(shut) * 38; this.board.y = this.gate.y + UP + Math.sin(shut) * 38; this.board.angle = (shut * 180) / Math.PI;
  }
}

/** How each kind of water gets along: on feet, floating, hopping or creeping. */
const GAIT: Record<WaterKind, 'feet' | 'float' | 'hop' | 'creep'> = { mist: 'float', drop: 'feet', big: 'feet', hail: 'hop', mud: 'creep', storm: 'feet' };
const GLIDE = 0.4; // seconds it takes to roll back when it is blown or knocked back

/** One water on its way. It walks as far as it really gets, so a sponge makes it take slow steps. */
export class Walker {
  private body: Figure;
  private feet: Actor[] = [];
  private stride: number;
  private born = 0;
  private hurt = 0;
  private roll = 0;
  private from = { x: 0, y: 0 };
  private push = { x: 0, y: 0 };
  private was: { x: number; y: number };
  private lean = 0;
  constructor(ctx: Ctx, private kind: WaterKind, x: number, y: number, layer = LAYER.water) {
    if (GAIT[kind] === 'feet') this.feet = [0, 1].map(() => ctx.world.spawn({ x, y, image: 'foot', size: { width: SIZES.foot[0], height: SIZES.foot[1] }, layer }));
    this.body = waterFigure(ctx, kind, x, y, layer);
    this.stride = ctx.random.next() * 6;
    this.was = { x, y };
  }
  /** Something struck it, from this side. */
  hit(fromX: number, fromY: number): void { const dx = this.was.x - fromX, dy = this.was.y - fromY, d = Math.hypot(dx, dy) || 1; this.hurt = 0.2; this.push = { x: dx / d, y: dy / d }; }
  update(dt: number, x: number, y: number, small: number): void {
    const [w, h] = SIZES[this.kind], gait = GAIT[this.kind], dx = x - this.was.x, dy = y - this.was.y, far = Math.hypot(dx, dy), size = w / SIZES.drop[0];
    if (far > 400) this.body.set(x, y); // begins again at the other side
    else if (far > 32) { this.roll = GLIDE; this.from = { x: this.body.x, y: this.body.y }; } // blown back: it rolls there
    else { this.stride += (far / (15 * Math.sqrt(size))) * Math.PI; this.lean += ((far > 0.01 ? dx / far : 0) - this.lean) * Math.min(1, dt * 6); }
    this.was = { x, y };
    this.born = Math.min(1, this.born + dt / 0.35); this.hurt = Math.max(0, this.hurt - dt); this.roll = Math.max(0, this.roll - dt);
    const step = Math.sin(this.stride), up = step * step, knock = Math.sin((this.hurt / 0.2) * Math.PI), k = 1 - this.roll / GLIDE, back = k * k * (3 - 2 * k);
    let px = x, py = y, turn = 0, wide = 1 + knock * 0.12, tall = 1 - knock * 0.12;
    if (gait === 'feet') { py += 2.6 * size * up; turn = -5 * this.lean + 4 * Math.sin(this.stride); }
    else if (gait === 'float') { py += 3 * Math.sin(this.stride * 0.6); wide += 0.08 * Math.sin(this.stride * 0.9); tall -= 0.08 * Math.sin(this.stride * 0.9); }
    else if (gait === 'hop') { py += 7 * up; turn = 14 * Math.sin(this.stride); const land = (1 - up) ** 4; wide += 0.1 * land; tall -= 0.12 * land; }
    else { const s = Math.sin(this.stride * 1.1); wide += 0.17 * s; tall -= 0.15 * s; py -= h * 0.06 * s; }
    if (this.roll > 0) { px = this.from.x + (x - this.from.x) * back; py = this.from.y + (y - this.from.y) * back + 10 * Math.sin(back * Math.PI); turn = 360 * back * (this.from.x > x ? 1 : -1); }
    px += this.push.x * knock * 4; py += this.push.y * knock * 4;
    const scale = small * (0.25 + 0.75 * this.born);
    this.body.set(px, py, scale * tall, turn, wide / tall);
    this.feet.forEach((f, i) => {
      const s = Math.sin(this.stride + i * Math.PI), lift = Math.max(0, Math.cos(this.stride + i * Math.PI)), side = i ? 1 : -1, along = Math.abs(this.lean);
      f.visible = this.roll === 0;
      f.x = px + (side * w * 0.2 * (1 - 0.5 * along) + s * w * 0.2 * this.lean) * scale;
      f.y = y - h * 0.46 * scale + (lift * 5 * size * 0.8 + (1 - along) * s * 2) * scale;
      f.scaleX = (this.lean < -0.2 || (along <= 0.2 && i === 0) ? -1 : 1) * scale * Math.min(1.8, size); f.scaleY = scale * Math.min(1.8, size);
      f.angle = lift * 14 * (this.lean < 0 ? -1 : 1);
    });
  }
  kill(): void { this.body.kill(); for (const f of this.feet) f.kill(); }
}

/** Thin rain in front of everything on the roof. It gets heavier while a shower comes down. */
export class Rain {
  private drops: { a: Actor; v: number }[] = [];
  constructor(ctx: Ctx, n = 34) {
    for (let i = 0; i < n; i++) {
      const v = ctx.random.range(520, 820), a = ctx.world.spawn({ x: ctx.random.range(-W / 2, W / 2), y: ctx.random.range(-H / 2, H / 2), shape: { kind: 'rect', width: 2, height: 22, color: '#dff1ff', radius: 1 }, layer: LAYER.rain });
      a.angle = -10; a.alpha = 0.16;
      this.drops.push({ a, v });
    }
  }
  update(dt: number, heavy: number): void {
    this.drops.forEach(({ a, v }, i) => {
      a.visible = i < this.drops.length * (0.3 + 0.7 * heavy);
      a.y -= v * dt; a.x -= v * 0.17 * dt;
      if (a.y < -H / 2 - 20) { a.y += H + 40; a.x += H * 0.17; if (a.x > W / 2) a.x -= W; }
    });
  }
}
