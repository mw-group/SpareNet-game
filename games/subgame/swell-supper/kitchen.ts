// The galley as one sees it: counters, food, cooks, barrels, on a floor that leans while the picture stays still.
// It decides nothing. One cell is one unit; row 0 of the map is the far side. Everything stands on `ship`.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import type { Level } from './levels';
import { CRATES, type Galley, type Item, type Lean, type World } from './rules';
import { CREW, H, W } from './skin';

export const MODELS: Record<string, string> = {};
/** Height of the counters. */
export const TOP = 0.7;
const SKIES: Record<Level['sky'], Mood & { sun: number; dark: number }> = {
  day: { sky: { top: '#8fd0e6', horizon: '#d8f0ef', bottom: '#3b93ab' }, tint: '#ffffff', sun: 0.42, dark: 0.68 },
  gold: { sky: { top: '#e8a878', horizon: '#ffd9a4', bottom: '#4a7f94' }, tint: '#ffedd2', sun: 0.42, dark: 0.68 },
  night: { sky: { top: '#142a4c', horizon: '#2c5378', bottom: '#123450' }, tint: '#d3dcf6', sun: 0.4, dark: 0.66 },
  storm: { sky: { top: '#5b7280', horizon: '#93a7ab', bottom: '#355b69' }, tint: '#e3ecee', sun: 0.36, dark: 0.7 },
};
type V = [number, number, number];
const box = (size: V, at: V, color: string, more: object = {}): Part => ({ kind: 'box', size, at, color, bevel: 0.03, ...more });
const tube = (radius: number, height: number, at: V, color: string, more: object = {}): Part => ({ kind: 'cylinder', radius, height, at, color, sides: 18, smooth: true, ...more });
const ball = (radius: number, at: V, color: string, scale: V = [1, 1, 1]): Part => ({ kind: 'sphere', radius, at, color, scale, detail: 9, smooth: true });
const ring = (radius: number, thick: number, at: V, color: string, more: object = {}): Part => ({ kind: 'ring', radius, thick, at, color, sides: 24, ...more });

const HUE: Record<string, [string, string]> = { fish: ['#8fb2cc', '#f3a6a0'], tomato: ['#e2412f', '#f0604a'], potato: ['#c9a052', '#f0d98a'], leek: ['#7dbb4a', '#a6d767'], rice: ['#e9dcc0', '#ffffff'], egg: ['#fff3dc', '#ffc93c'], prawn: ['#f0946a', '#ff9d7a'], noodle: ['#f1cf6a', '#f7dc86'] };
function food(c: string): Part[] {
  const [f, s] = c.split('.'), [raw, cut] = HUE[f] ?? ['#888888', '#888888'];
  if (s === 'burnt') return [ball(0.2, [0, 0.09, 0], '#2b2422', [1.1, 0.5, 0.9]), ball(0.1, [0.12, 0.1, 0.05], '#3a302c')];
  if (s === 'raw') switch (f) {
    case 'fish': return [ball(0.2, [0, 0.12, 0], raw, [1.5, 0.6, 0.72]), { kind: 'plate', points: [[0, 0], [0.16, 0.12], [0.16, -0.12]], depth: 0.06, at: [0.24, 0.12, 0], turn: [90, 0, 0], color: '#6f97b5' }, ball(0.03, [-0.2, 0.19, -0.06], '#17324a')];
    case 'tomato': return [ball(0.19, [0, 0.17, 0], raw, [1, 0.88, 1]), ...[0, 72, 144, 216, 288].map((a): Part => box([0.05, 0.02, 0.14], [Math.sin(a / 57.3) * 0.07, 0.34, Math.cos(a / 57.3) * 0.07], '#4d9a3a', { turn: [0, a, 0] }))];
    case 'potato': return [ball(0.19, [0, 0.14, 0], raw, [1.25, 0.75, 0.9])];
    case 'leek': return [tube(0.065, 0.3, [-0.12, 0.08, 0], '#f7f7e6', { turn: [0, 0, 90] }), tube(0.075, 0.34, [0.18, 0.09, 0], raw, { top: 0.1, turn: [0, 0, 90] })];
    case 'rice': return [tube(0.17, 0.2, [0, 0.1, 0], '#d9b98a', { top: 0.2 }), ball(0.18, [0, 0.2, 0], '#ffffff', [1, 0.5, 1])];
    case 'egg': return [ball(0.14, [0, 0.13, 0], raw, [1.2, 0.95, 0.95])];
    case 'prawn': return [ring(0.12, 0.09, [0, 0.07, 0], raw, { arc: 250 }), ball(0.07, [0.13, 0.07, 0.03], '#f6b08f')];
    default: return [tube(0.1, 0.42, [0, 0.1, 0], raw, { turn: [0, 0, 90] }), tube(0.105, 0.06, [0, 0.1, 0], '#d0432a', { turn: [0, 0, 90] })];
  }
  if (s === 'cut') return f === 'leek' ? [-0.12, 0, 0.12, -0.06, 0.07].map((x, i) => ring(0.05, 0.035, [x, 0.03 + i * 0.012, i % 2 ? 0.08 : -0.06], i % 2 ? '#d9efb0' : cut)) : [-0.13, 0, 0.13].map((x, i) => (f === 'tomato' ? tube(0.12, 0.05, [x, 0.05 + i * 0.03, 0], cut, { turn: [0, 0, -14] }) : box([0.13, 0.05, 0.24], [x, 0.05 + i * 0.02, 0], f === 'fish' ? cut : '#f0d98a', { turn: [0, 12, -12] })));
  if (f === 'egg') return [tube(0.21, 0.03, [0, 0.03, 0], '#fffdf4'), ball(0.085, [0, 0.05, 0], '#ffb92e', [1, 0.6, 1])];
  if (f === 'rice') return [ball(0.19, [0, 0.07, 0], '#ffffff', [1.1, 0.65, 1.1])];
  if (f === 'noodle') return [ring(0.12, 0.08, [0, 0.05, 0], '#f7dc86'), ring(0.07, 0.07, [0.02, 0.1, 0], '#f1cf6a')];
  if (f === 'prawn') return [-0.09, 0.09].map((x) => ring(0.075, 0.07, [x, 0.06, 0], s === 'fried' ? '#e79a3c' : '#ff8f6e', { arc: 260 }));
  const color = s === 'fried' ? (f === 'fish' ? '#d98a34' : '#f0b440') : f === 'fish' ? '#fbf4e6' : '#fbe9a4';
  return f === 'potato' && s === 'fried' ? [-0.14, -0.07, 0, 0.07, 0.14].map((x, i) => box([0.05, 0.05, 0.28], [x, 0.04 + (i % 2) * 0.05, 0], color, { turn: [0, i * 23 - 40, 0] })) : [[-0.1, 0], [0.09, 0.06], [0, -0.1]].map(([x, z], i) => box([0.16, 0.11, 0.15], [x, 0.07 + i * 0.02, z], color, { bevel: 0.04, turn: [0, i * 30, 0] }));
}

function station(sign: string, x: number, z: number): Part[] {
  const wood = '#d9b27c', steel = '#dfe8ea', side = '#f3ead6', p: Part[] = [], h = TOP;
  const block = (top: string, body = side): void => { p.push(box([1, h - 0.07, 1], [x, (h - 0.07) / 2, z], body, { bevel: 0, bottom: '#c9b999' }), box([1, 0.08, 1], [x, h - 0.04, z], top, { bevel: 0 })); };
  if (sign === '#') { block('#2f6f86', '#2a6379'); return p; }
  if (sign === '=') {
    block(steel);
    p.push(box([0.7, 0.006, 0.05], [x, h + 0.003, z + 0.2], '#ffffff', { bright: true, bevel: 0 }), box([0.5, 0.006, 0.05], [x + 0.08, h + 0.003, z - 0.22], '#ffffff', { bright: true, bevel: 0 }));
    return p;
  }
  if (sign === 'm' || sign === 'd') { block(wood); p.push(box([0.84, 0.03, 0.84], [x, h + 0.015, z], sign === 'd' ? '#5aa0a8' : '#c4694a', { bevel: 0.01 }), box([0.72, 0.034, 0.72], [x, h + 0.016, z], sign === 'd' ? '#6fb5bb' : '#d57d5c', { bevel: 0.01 })); return p; }
  if (sign === 'B') { block(wood); p.push(box([0.74, 0.06, 0.6], [x, h + 0.03, z], '#f3dcae'), box([0.26, 0.012, 0.07], [x + 0.2, h + 0.07, z - 0.22], '#c9d6da', { turn: [0, 20, 0] }), box([0.14, 0.03, 0.05], [x + 0.36, h + 0.075, z - 0.17], '#6b4226', { turn: [0, 20, 0] })); return p; }
  if (sign === 'O' || sign === 'A') {
    block('#4a5a63', '#5d717b'); p.push(ring(0.26, 0.05, [x, h + 0.01, z], '#ff8a3c', { bright: true }));
    if (sign === 'O') p.push(tube(0.33, 0.24, [x, h + 0.14, z], '#1d7f8f', { top: 0.35 }), tube(0.29, 0.01, [x, h + 0.25, z], '#bfe6ea'), box([0.12, 0.05, 0.12], [x - 0.41, h + 0.2, z], '#e6b24d'), box([0.12, 0.05, 0.12], [x + 0.41, h + 0.2, z], '#e6b24d'));
    else p.push(tube(0.34, 0.07, [x, h + 0.06, z], '#2b3238', { top: 0.38 }), tube(0.32, 0.01, [x, h + 0.09, z], '#4a5258'), box([0.08, 0.05, 0.3], [x + 0.2, h + 0.09, z - 0.44], '#8a5a34', { turn: [0, 28, 0] }));
    return p;
  }
  if (sign === 'S') { block(steel); p.push(box([0.76, 0.02, 0.7], [x, h + 0.005, z], '#8fd0e6', { bevel: 0.01, bright: true }), box([0.06, 0.3, 0.06], [x, h + 0.15, z + 0.4], '#e6b24d'), box([0.06, 0.05, 0.2], [x, h + 0.3, z + 0.32], '#e6b24d')); return p; }
  if (sign === 'H') { block('#dd5330', '#dd5330'); p.push(box([0.86, 0.03, 0.86], [x, h + 0.015, z], '#ffd9a0'), { kind: 'plate', points: [[-0.22, 0.05], [0.05, 0.05], [0.05, 0.2], [0.3, 0], [0.05, -0.2], [0.05, -0.05], [-0.22, -0.05]], depth: 0.02, at: [x, h + 0.04, z], turn: [90, x < 0 ? 180 : 0, 0], color: '#dd5330', bright: true }); return p; }
  if (sign === 'X') { block(wood); p.push(tube(0.36, 0.06, [x, h + 0.02, z], '#5d717b'), tube(0.3, 0.02, [x, h + 0.05, z], '#26343c')); return p; }
  if (sign === 'R' || sign === 'D') { block(wood); p.push(box([0.8, 0.05, 0.8], [x, h + 0.025, z], sign === 'R' ? '#1d6680' : '#8a6a4a')); return p; }
  // A crate with its food on show.
  const f = CRATES[sign];
  block('#a97b48', '#b98a55');
  for (const d of [-1, 1]) p.push(box([1, 0.12, 0.08], [x, h + 0.05, z + d * 0.46], '#c99a62'), box([0.08, 0.12, 1], [x + d * 0.46, h + 0.05, z], '#c99a62'));
  if (f) for (const [dx, dz] of [[-0.2, -0.16], [0.2, -0.2], [0, 0.18]]) p.push(...food(f + '.raw').map((q): Part => ({ ...q, at: [(q.at?.[0] ?? 0) + x + dx, (q.at?.[1] ?? 0) + h - 0.02, (q.at?.[2] ?? 0) + z + dz] }) as Part));
  return p;
}

/** One cook. */
export class Cook {
  readonly root: Thing;
  private body: Thing;
  private turn = 0;
  private step = 0;
  private work = 0;
  x = 0; z = 0;
  constructor(stage: Stage3D, ship: Thing, readonly look: number) {
    this.root = stage.add(null, { parent: ship });
    stage.add('disc' + look, { parent: this.root, y: 0.02 });
    this.body = stage.add('cook' + look, { parent: this.root });
  }
  /** Stand at x, z of the stage, look along dx, dz; `moving` steps, `busy` chops or scrubs. */
  update(x: number, z: number, dx: number, dz: number, moving: boolean, busy: boolean, dt: number): void {
    this.x = x; this.z = z; this.root.x = x; this.root.z = z;
    const want = (Math.atan2(dx, dz) * 180) / Math.PI; let d = ((want - this.turn + 540) % 360) - 180; if (d < -180) d += 360;
    this.turn += d * Math.min(1, dt * 14);
    this.body.ry = this.turn;
    this.step = moving ? this.step + dt * 11 : 0; this.work = busy ? this.work + dt * 10 : 0;
    const s = Math.sin(this.step);
    this.body.y = moving ? s * s * 0.05 : 0; this.body.rx = busy ? 6 + Math.sin(this.work) ** 2 * 5 : 0;
  }
  remove(): void { this.root.remove(); }
}

interface Shown { root: Thing; kids: Thing[]; key: string; x: number; y: number; z: number; seen: number }

export class Kitchen {
  readonly stage: Stage3D;
  readonly ship: Thing;
  readonly cooks: (Cook | null)[] = [null, null, null, null];
  private items = new Map<number, Shown>();
  private barrels: { thing: Thing; x: number; z: number; turn: number }[] = [];
  private marks: Thing[];
  private stacks: { thing: Thing; cell: number }[] = [];
  private frame = 0;
  private sea: Thing[] = [];
  private time = 0;

  constructor(ctx: Ctx, readonly g: Galley) {
    const look = SKIES[g.level.sky], s = (this.stage = stage3d(ctx, { sky: look.sky, tint: look.tint, light: { dir: [0.35, -1, 0.45], sun: look.sun, ambient: look.dark } }));
    this.models(s);
    this.ship = s.add(null);
    s.add('room', { parent: this.ship });
    for (let i = 0; i < 26; i++) this.sea.push(s.add('wave', { x: ((i * 7.3) % 34) - 17, y: -2.6, z: ((i * 4.7) % 26) - 9 }));
    s.add('water', { y: -2.7 });
    this.marks = CREW.map((_, i) => s.add('mark' + i, { parent: this.ship, visible: false }));
    g.cells.forEach((c, i) => { if (c === 'R' || c === 'D') { const p = this.at(i); this.stacks.push({ thing: s.add('stack0', { parent: this.ship, x: p.x, y: TOP + 0.05, z: p.z }), cell: i }); } });
    this.view();
  }
  /** The whole galley from the front and above, as near as it goes: the slips keep the upper edge of the screen. */
  private view(): void {
    const up = 1.02, sin = Math.sin(up), cos = Math.cos(up), a = this.g.w / 2 + 0.25, b = this.g.h / 2, px = H / 2 / Math.tan((15 * Math.PI) / 180);
    // Height and half width on the screen of a point x aside, y up, z away, seen from k away over the spot t.
    const see = (y: number, z: number, k: number, t: number): [number, number] => { const v = z - t, f = k + v * cos - y * sin; return [((v * sin + y * cos) * px) / f, (a * px) / f]; };
    let k = 8, t = 0;
    for (; k < 40; k += 0.1) {
      t = -b; while (see(0.3, -b - 0.3, k, t)[0] > 10 - H / 2) t += 0.02;
      if (see(TOP + 0.25, b, k, t)[0] < H / 2 - 134 && see(TOP, -b, k, t)[1] < W / 2 - 4) break;
    }
    this.stage.view.fov = 30;
    this.stage.view.look({ x: 0, y: k * sin, z: t - k * cos }, { x: 0, y: 0, z: t });
  }
  at(i: number): { x: number; z: number } { const c = this.g.at(i); return this.place(c.x, c.z); }
  place(x: number, z: number): { x: number; z: number } { return { x: x - (this.g.w - 1) / 2, z: (this.g.h - 1) / 2 - z }; }
  /** Where a point over a cell is on the screen. */
  screen(i: number, up = 0.5): { x: number; y: number } { const p = this.at(i); return this.stage.toScreen(p.x, TOP + up + this.tilt(p.x, p.z), p.z) ?? { x: 0, y: 0 }; }
  over(x: number, z: number, up = 1.5): { x: number; y: number } { const p = this.place(x, z); return this.stage.toScreen(p.x, up + this.tilt(p.x, p.z), p.z) ?? { x: 0, y: 0 }; }
  private tilt(x: number, z: number): number { return x * Math.tan((this.ship.rz * Math.PI) / 180) - z * Math.tan((this.ship.rx * Math.PI) / 180); }

  private models(s: Stage3D): void {
    const { g } = this, parts: Part[] = [], w = g.w, h = g.h;
    g.cells.forEach((c, i) => {
      const { x, z } = this.at(i), cx = i % w, cz = Math.floor(i / w);
      if (g.floor(i)) { parts.push(box([1, 0.1, 1], [x, -0.05, z], (cx + cz) % 2 ? '#d9c39a' : '#cdb488', { bevel: 0 })); return; }
      parts.push(...station(c, x, z));
    });
    // The hull round the galley, and a rail.
    const a = w / 2, b = h / 2;
    parts.push(box([w + 1.6, 0.5, h + 1.6], [0, -0.36, 0], '#c98f57', { bevel: 0.1, bottom: '#a06c3c' }), box([w + 1.7, 1, h + 1.7], [0, -1.1, 0], '#f3ead6', { bevel: 0.1 }), box([w + 1.74, 0.25, h + 1.74], [0, -0.9, 0], '#dd5330', { bevel: 0.05 }));
    for (const d of [-1, 1]) parts.push(box([0.12, 0.34, h + 1.4], [d * (a + 0.68), 0.05, 0], '#ffffff'), box([w + 1.4, 0.34, 0.12], [0, 0.05, d * (b + 0.68)], '#ffffff'));
    s.model('room', parts);
    s.model('water', [box([90, 0.1, 60], [0, 0, 8], '#3b93ab', { bevel: 0 })]);
    s.model('wave', [box([1.6, 0.02, 0.07], [0, 0, 0], '#9fdbe2', { bevel: 0 })], 'clear');
    CREW.forEach((c, i) => {
      s.model('disc' + i, [ring(0.36, 0.07, [0, 0, 0], c, { bright: true })]);
      const t = 0.05, q = 0.52; s.model('mark' + i, [-1, 1].flatMap((d) => [box([q * 2 + t, 0.05, t], [0, 0, d * q], c, { bright: true, bevel: 0 }), box([t, 0.05, q * 2 + t], [d * q, 0, 0], c, { bright: true, bevel: 0 })]));
      s.model('cook' + i, [
        tube(0.27, 0.5, [0, 0.36, 0], c, { top: 0.22 }), box([0.36, 0.34, 0.06], [0, 0.38, 0.24], '#fffaf0'), ball(0.27, [0, 0.82, 0], ['#8a5a3c', '#2c3440', '#cfd8dd', '#7fae5a'][i]), ball(0.17, [0, 0.77, 0.15], '#fff3dc', [1, 0.8, 0.7]),
        ball(0.035, [-0.1, 0.88, 0.24], '#17222c'), ball(0.035, [0.1, 0.88, 0.24], '#17222c'), ball(0.04, [0, 0.81, 0.29], '#17222c', [1.2, 0.8, 0.8]),
        tube(0.2, 0.1, [0, 1.08, -0.02], '#ffffff', { top: 0.22 }), tube(0.205, 0.04, [0, 1.04, -0.02], c),
        ball(0.09, [-0.27, 0.5, 0.14], '#fff3dc'), ball(0.09, [0.27, 0.5, 0.14], '#fff3dc'), ball(0.1, [-0.12, 0.08, 0.05], '#5b3a28', [1, 0.7, 1.4]), ball(0.1, [0.12, 0.08, 0.05], '#5b3a28', [1, 0.7, 1.4]),
      ]);
    });
    for (const f of Object.keys(HUE)) for (const k of ['raw', 'cut', 'boiled', 'fried', 'burnt']) s.model(`${f}.${k}`, food(`${f}.${k}`));
    const plate = (y: number, c = '#ffffff', rim = '#1d6680'): Part[] => [tube(0.22, 0.03, [0, y + 0.015, 0], c, { top: 0.33 }), ring(0.31, 0.03, [0, y + 0.035, 0], rim)];
    s.model('plate', plate(0));
    s.model('dirty', [...plate(0, '#e9e0cc', '#8a7a5c'), ball(0.08, [0.06, 0.03, 0.04], '#b0793c', [1, 0.2, 0.7]), ball(0.06, [-0.1, 0.03, -0.05], '#7a9a4a', [1, 0.2, 1])]);
    for (let n = 0; n <= 6; n++) { s.model('stack' + n, n ? Array.from({ length: n }, (_, i) => plate(i * 0.055)).flat() : [box([0.01, 0.01, 0.01], [0, -0.3, 0], '#1d6680')]); s.model('dirt' + n, n ? Array.from({ length: n }, (_, i) => plate(i * 0.055, '#e2d4b4', '#8a7a5c')).flat() : [box([0.01, 0.01, 0.01], [0, -0.3, 0], '#1d6680')]); }
    s.model('barrel', [tube(0.36, 0.42, [0, 0.62, 0], '#a86f3c', { top: 0.3 }), tube(0.3, 0.42, [0, 0.2, 0], '#a86f3c', { top: 0.36 }), ring(0.345, 0.05, [0, 0.28, 0], '#5d717b'), ring(0.345, 0.05, [0, 0.56, 0], '#5d717b'), tube(0.27, 0.02, [0, 0.83, 0], '#d9a566')]);
  }

  private item(it: Item): Shown {
    let q = this.items.get(it.id);
    const key = it.c + (it.has?.join() ?? '');
    if (!q) { q = { root: this.stage.add(null, { parent: this.ship }), kids: [], key: '', x: 1e9, y: 0, z: 0, seen: 0 }; this.items.set(it.id, q); }
    if (q.key !== key) {
      for (const k of q.kids) k.remove();
      q.key = key; q.kids = [this.stage.add(it.c === 'plate' ? 'plate' : it.c, { parent: q.root })];
      const n = it.has?.length ?? 0;
      it.has?.forEach((c, i) => { const a = (i / n) * Math.PI * 2 + 0.5, r = n > 1 ? 0.13 : 0; q!.kids.push(this.stage.add(c, { parent: q!.root, x: Math.sin(a) * r, y: 0.03, z: Math.cos(a) * r, scale: n > 2 ? 0.66 : 0.8 })); });
    }
    return q;
  }
  private move(q: Shown, x: number, y: number, z: number, dt: number, rate: number): void {
    if (q.x > 1e8) { q.x = x; q.y = y; q.z = z; } else { const k = 1 - Math.exp(-dt * rate); q.x += (x - q.x) * k; q.y += (y - q.y) * k; q.z += (z - q.z) * k; }
    q.root.x = q.x; q.root.y = q.y; q.root.z = q.z; q.seen = this.frame;
  }

  /** Everything as `w` says; `front` is the cell in front of each cook who has something to do there, else -1. */
  update(w: World, lean: Lean, front: number[], dt: number): void {
    this.frame++; this.time += dt;
    this.ship.rz = -lean.x * 4.4; this.ship.rx = lean.z * 4;
    this.sea.forEach((t, i) => { t.x += dt * (0.5 + (i % 3) * 0.12); if (t.x > 18) t.x -= 36; });
    for (const k in w.spots) {
      const i = +k, c = this.g.sign(i), p = this.at(i), q = this.item(w.spots[i].i);
      this.move(q, p.x, TOP + (c === 'O' ? 0.17 : c === 'A' ? 0.1 : c === 'S' ? -0.02 : c === 'B' ? 0.06 : 0.02), p.z, dt, c === '=' ? 8 : 16);
    }
    w.hands.forEach((h, i) => { const c = this.cooks[i]; if (!h || !c) return; const a = this.turns[i]; this.move(this.item(h), c.x + Math.sin(a) * 0.42, 0.58, c.z + Math.cos(a) * 0.42, dt, 26); });
    for (const [id, q] of this.items) if (q.seen !== this.frame) { q.root.remove(); this.items.delete(id); }
    w.barrels.forEach((b, i) => {
      const p = this.at(b), q = (this.barrels[i] ??= { thing: this.stage.add('barrel', { parent: this.ship }), x: p.x, z: p.z, turn: 0 }), k = 1 - Math.exp(-dt * 5), dx = (p.x - q.x) * k;
      q.x += dx; q.z += (p.z - q.z) * k; q.turn += dx * 60; q.thing.x = q.x; q.thing.z = q.z; q.thing.ry = q.turn;
    });
    this.marks.forEach((m, i) => { const c = front[i] ?? -1; m.visible = c >= 0; if (c >= 0) { const p = this.at(c); m.x = p.x; m.z = p.z; m.y = TOP + 0.02; } });
    for (const t of this.stacks) t.thing.model(this.g.sign(t.cell) === 'R' ? 'stack' + Math.min(6, w.rack) : 'dirt' + Math.min(6, w.dirt));
  }
  /** Which way each cook looks, in radians; set by the game. */
  turns = [0, 0, 0, 0];
}
