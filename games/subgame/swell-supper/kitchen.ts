// The galley as one sees it: counters, food, cooks, barrels, on a floor that leans while the picture stays still.
// It decides nothing. One cell is one unit; row 0 of the map is the far side. Everything stands on `ship`.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import type { Level } from './levels';
import { CRATES, type Galley, type Item, type Lean, type World } from './rules';
import { CREW, H, W } from './skin';

/** What becomes of each food; the models are made by blender/galley.py. */
const STATES: Record<string, string[]> = { fish: ['raw', 'cut', 'boiled', 'fried'], tomato: ['raw', 'cut'], potato: ['raw', 'cut', 'boiled', 'fried'], leek: ['raw', 'cut'], rice: ['raw', 'boiled'], egg: ['raw', 'fried'], prawn: ['raw', 'boiled', 'fried'], noodle: ['raw', 'boiled'] };
const STATIONS: Record<string, string> = { B: 'board', O: 'pot', A: 'pan', S: 'sink', R: 'rack', D: 'back', X: 'bin' };
export const MODELS: Record<string, string> = Object.fromEntries([
  ...[...Object.values(STATIONS), 'crate', 'buoy', 'barrel', 'bollard', 'plate', 'dirty', 'cook0', 'cook1', 'cook2', 'cook3'].map((n) => [n, n + '.glb']),
  ...Object.entries(STATES).flatMap(([f, all]) => [...all.map((k) => [`${f}.${k}`, `${f}-${k}.glb`]), [f + '.burnt', 'burnt.glb']]),
]);
/** Height of the counters, and how much larger than a cell's measure the cooks are. */
export const TOP = 0.7;
const BIG = 1.3;
interface Sky extends Mood { sun: number; dark: number; sea: string; crest: string }
const SKIES: Record<Level['sky'], Sky> = {
  day: { sky: { top: '#8fd0e6', horizon: '#d8f0ef', bottom: '#3b93ab' }, tint: '#ffffff', sun: 0.42, dark: 0.68, sea: '#3a9cb4', crest: '#c4eef0' },
  gold: { sky: { top: '#a88cc0', horizon: '#ffc79a', bottom: '#5b7fae' }, tint: '#fff0dc', sun: 0.42, dark: 0.68, sea: '#4470a6', crest: '#ffc9a0' },
  night: { sky: { top: '#142a4c', horizon: '#2c5378', bottom: '#123450' }, tint: '#d9dff2', sun: 0.4, dark: 0.66, sea: '#1c4568', crest: '#6f9cc0' },
  storm: { sky: { top: '#5b7280', horizon: '#93a7ab', bottom: '#355b69' }, tint: '#e3ecee', sun: 0.36, dark: 0.7, sea: '#41707e', crest: '#c3d8d8' },
};
/** Height of the sea. */
const SEA = -1.5;
type V = [number, number, number];
const box = (size: V, at: V, color: string, more: object = {}): Part => ({ kind: 'box', size, at, color, bevel: 0.03, ...more });
const tube = (radius: number, height: number, at: V, color: string, more: object = {}): Part => ({ kind: 'cylinder', radius, height, at, color, sides: 18, smooth: true, ...more });
const ball = (radius: number, at: V, color: string, scale: V = [1, 1, 1]): Part => ({ kind: 'sphere', radius, at, color, scale, detail: 9, smooth: true });
const ring = (radius: number, thick: number, at: V, color: string, more: object = {}): Part => ({ kind: 'ring', radius, thick, at, color, sides: 24, ...more });

function station(sign: string, x: number, z: number): Part[] {
  const wood = '#d9b27c', side = '#f3ead6', p: Part[] = [], h = TOP;
  const block = (top: string, body = side): void => { p.push(box([1, h - 0.07, 1], [x, (h - 0.07) / 2, z], body, { bevel: 0, bottom: '#c9b999' }), box([1, 0.08, 1], [x, h - 0.04, z], top, { bevel: 0 })); };
  const on = (name: string): void => { p.push({ kind: 'glb', name, at: [x, h, z] }); };
  if (sign === '#') { block('#2f6f86', '#2a6379'); p.push(box([0.8, 0.02, 0.8], [x, h + 0.005, z], '#357c95', { bevel: 0.01 })); }
  else if (sign === '=') {
    // Smooth enamel, with a streak of light.
    block('#eef4f3');
    for (const [l, d] of [[0.5, 0], [0.3, 0.1], [0.16, 0.2]]) p.push(box([l, 0.006, 0.045], [x - 0.12 + d, h + 0.003, z + 0.24 - d], '#ffffff', { bright: true, bevel: 0, turn: [0, -28, 0] }));
  } else if (sign === 'm' || sign === 'd') { block(wood); p.push(box([0.84, 0.03, 0.84], [x, h + 0.015, z], sign === 'd' ? '#4f97a0' : '#b95f42', { bevel: 0.01 }), box([0.72, 0.034, 0.72], [x, h + 0.016, z], sign === 'd' ? '#6fb5bb' : '#d57d5c', { bevel: 0.01 })); }
  else if (sign === 'H') { block('#dd5330', '#dd5330'); p.push(box([0.86, 0.03, 0.86], [x, h + 0.015, z], '#ffd9a0'), { kind: 'plate', points: [[-0.22, 0.05], [0.05, 0.05], [0.05, 0.2], [0.3, 0], [0.05, -0.2], [0.05, -0.05], [-0.22, -0.05]], depth: 0.02, at: [x, h + 0.04, z], turn: [90, x < 0 ? 180 : 0, 0], color: '#dd5330', bright: true }); }
  else if (STATIONS[sign]) { block('OA'.includes(sign) ? '#5d717b' : wood, 'OA'.includes(sign) ? '#4a5a63' : side); on(STATIONS[sign]); }
  else {
    block('#a97b48', '#b98a55'); on('crate');
    const f = CRATES[sign];
    if (f) for (const [dx, dz, t] of [[-0.2, -0.17, 10], [0.2, -0.19, -25], [0, 0.17, 4]]) p.push({ kind: 'glb', name: f + '.raw', at: [x + dx, h + (dz > 0 ? 0.06 : 0.02), z + dz], turn: [0, t, 0], scale: 0.95 });
  }
  return p;
}

/** One cook. */
export class Cook {
  readonly root: Thing;
  private body: Thing;
  private turn = 0;
  x = 0; z = 0;
  constructor(stage: Stage3D, ship: Thing, readonly look: number) {
    this.root = stage.add(null, { parent: ship });
    stage.add('disc' + look, { parent: this.root, y: 0.02 });
    this.body = stage.add('cook' + look, { parent: this.root, scale: BIG });
  }
  /** Stand at x, z of the stage and look along dx, dz. `work` is what the hands do: nothing, carry, chop or scrub. */
  update(x: number, z: number, dx: number, dz: number, moving: boolean, work: '' | 'carry' | 'chop' | 'scrub' | 'glad', dt: number): void {
    this.x = x; this.z = z; this.root.x = x; this.root.z = z;
    const want = (Math.atan2(dx, dz) * 180) / Math.PI; let d = ((want - this.turn + 540) % 360) - 180; if (d < -180) d += 360;
    this.turn += d * Math.min(1, dt * 14);
    this.body.ry = this.turn;
    this.body.play(moving ? (work === 'carry' ? 'haul' : 'walk') : work === 'carry' ? 'hold' : work || 'idle', { fade: 0.12 });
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
  private waves: Thing[] = [];
  private lamps: Thing[] = [];
  private puffs: Thing[] = [];
  private arrows: Thing[];
  private time = 0;

  constructor(ctx: Ctx, readonly g: Galley) {
    const look = SKIES[g.level.sky], s = (this.stage = stage3d(ctx, { sky: look.sky, tint: look.tint, light: { dir: [0.35, -1, 0.45], sun: look.sun, ambient: look.dark } }));
    this.models(s, look);
    this.ship = s.add(null);
    s.add('room', { parent: this.ship }); s.add('deck', { parent: this.ship });
    // The sea stays level: against it, and against the lamps, one sees the ship lean.
    s.add('water', { y: SEA }); s.add('foam', { y: SEA + 0.06 });
    for (let i = 0; i < 6; i++) this.waves.push(s.add('waves' + (i % 2), { x: (i % 2) * 7 - 3, y: SEA + 0.07, z: i * 6 - 12 }));
    for (const d of [-1, 1]) this.lamps.push(s.add('lamp', { parent: this.ship, x: d * (g.w / 2 - 0.1), y: 2.24, z: g.h / 2 + 0.42 }));
    for (let i = 0; i < 4; i++) this.puffs.push(s.add('puff', {}));
    this.arrows = CREW.map((_, i) => s.add('arrow' + i, { parent: this.ship, visible: false }));
    this.marks = CREW.map((_, i) => s.add('mark' + i, { parent: this.ship, visible: false }));
    g.cells.forEach((c, i) => { if (c === 'R' || c === 'D') { const p = this.at(i); this.stacks.push({ thing: s.add('stack0', { parent: this.ship, x: p.x, y: TOP + 0.05, z: p.z }), cell: i }); } });
    this.view();
  }
  /** The whole galley from the front and above, as near as it goes: the slips keep the upper edge of the screen. */
  private view(): void {
    const up = 0.96, sin = Math.sin(up), cos = Math.cos(up), a = this.g.w / 2 + 0.2, b = this.g.h / 2, px = H / 2 / Math.tan((15 * Math.PI) / 180);
    // Height and half width on the screen of a point x aside, y up, z away, seen from k away over the spot t.
    const see = (y: number, z: number, k: number, t: number): [number, number] => { const v = z - t, f = k + v * cos - y * sin; return [((v * sin + y * cos) * px) / f, (a * px) / f]; };
    let k = 8, t = 0;
    for (; k < 40; k += 0.1) {
      t = -b; while (see(0.3, -b - 0.3, k, t)[0] > 4 - H / 2) t += 0.02;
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

  private models(s: Stage3D, sky: Sky): void {
    const { g } = this, parts: Part[] = [], w = g.w, h = g.h;
    g.cells.forEach((c, i) => {
      const { x, z } = this.at(i), cx = i % w, cz = Math.floor(i / w);
      if (g.floor(i)) { parts.push(box([1, 0.1, 1], [x, -0.05, z], (cx + cz) % 2 ? '#d9c39a' : '#cdb488', { bevel: 0 })); return; }
      parts.push(...station(c, x, z));
    });
    s.model('room', parts);
    // The ship round the galley: planks, hull, rail, funnel, lamp posts.
    const a = w / 2, b = h / 2, deck: Part[] = [], back = b + 1.9, side = a + 1.25, long = back + b + 0.7, mid = (back - b - 0.7) / 2;
    for (let z = -b - 0.7, i = 0; z < back - 0.01; z += 0.42, i++) deck.push(box([side * 2, 0.1, 0.4], [0, -0.13, z + 0.21], ['#c8935c', '#bd8850', '#d09c66'][i % 3], { bevel: 0 }));
    deck.push(box([side * 2 - 0.05, 0.2, long - 0.05], [0, -0.26, mid], '#7d5330', { bevel: 0 }), box([side * 2 + 0.2, 0.75, long + 0.2], [0, -0.62, mid], '#fff6e4', { bevel: 0.05 }), box([side * 2 + 0.26, 0.2, long + 0.26], [0, -0.72, mid], '#dd5330', { bevel: 0.03 }), box([side * 2 + 0.1, 1.2, long + 0.1], [0, -1.5, mid], '#1d6680', { bevel: 0.05 }));
    const rail = (x0: number, z0: number, x1: number, z1: number): void => {
      const n = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / 1.1)), wide = Math.abs(x1 - x0), far = Math.abs(z1 - z0);
      for (let i = 0; i <= n; i++) deck.push(box([0.07, 0.72, 0.07], [x0 + ((x1 - x0) * i) / n, 0.28, z0 + ((z1 - z0) * i) / n], '#fff6e4', { bevel: 0 }));
      for (const y of [0.3, 0.64]) deck.push(box([Math.max(0.06, wide), y > 0.5 ? 0.08 : 0.05, Math.max(0.06, far)], [(x0 + x1) / 2, y, (z0 + z1) / 2], y > 0.5 ? '#c07a43' : '#fff6e4', { bevel: 0 }));
    };
    const e = side - 0.12, f = back - 0.12;
    rail(-e, f, e, f); rail(-e, -b - 0.5, -e, f); rail(e, -b - 0.5, e, f);
    for (const x of [-a * 0.55, a * 0.62]) deck.push({ kind: 'glb', name: 'buoy', at: [x, 0.4, f - 0.12] });
    const fx = this.funnel;
    deck.push(tube(0.62, 0.2, [fx, 0.02, b + 1.15], '#fff6e4', { top: 0.56 }), tube(0.5, 1.5, [fx, 0.8, b + 1.15], '#dd5330', { top: 0.46 }), tube(0.475, 0.22, [fx, 1.18, b + 1.15], '#fff6e4', { top: 0.47 }), tube(0.47, 0.34, [fx, 1.7, b + 1.15], '#22303c', { top: 0.47 }), tube(0.36, 0.02, [fx, 1.875, b + 1.15], '#0f171e'));
    for (const d of [-1, 1]) deck.push(tube(0.05, 2.5, [d * (a + 0.32), 1.2, b + 0.42], '#c69a4a'), box([0.5, 0.05, 0.05], [d * (a + 0.1), 2.42, b + 0.42], '#c69a4a', { bevel: 0 }));
    for (const d of [-1, 1]) deck.push({ kind: 'glb', name: 'bollard', at: [d * (a + 0.72), -0.08, -b * 0.35] });
    s.model('deck', deck);
    s.model('lamp', [tube(0.015, 0.16, [0, 0.1, 0], '#5b4630'), tube(0.17, 0.12, [0, -0.02, 0], '#c69a4a', { top: 0.06 }), ball(0.12, [0, -0.13, 0], '#fff1b0'), tube(0.13, 0.03, [0, -0.24, 0], '#c69a4a')]);
    s.model('water', [box([90, 0.1, 70], [0, 0, 10], sky.sea, { bevel: 0 })]);
    // Crests are flat slivers, a few in one model, so that the sea costs little.
    const crest = (x: number, z: number, l: number, d: number): Part => ({ kind: 'plate', points: [[-l, 0], [-l * 0.4, d], [l * 0.3, d * 0.9], [l, 0], [l * 0.3, d * 0.35], [-l * 0.4, d * 0.45]], depth: 0.02, at: [x, 0, z], turn: [90, 0, 0], color: sky.crest, bright: true });
    for (const n of [0, 1]) s.model('waves' + n, Array.from({ length: 14 }, (_, i) => crest(((i * 5.3 + n * 2.1) % 38) - 19, (i * 2.9 + n) % 6, 0.7 + ((i * 7) % 5) * 0.2, 0.15 + (i % 3) * 0.05)));
    s.model('foam', [box([side * 2 + 0.9, 0.02, long + 0.8], [0, 0, mid], sky.crest, { bevel: 0.35 })]);
    s.model('puff', [ball(0.3, [0, 0, 0], '#fdf5ec')], 'clear');
    CREW.forEach((c, i) => {
      s.model('disc' + i, [ring(0.36, 0.07, [0, 0, 0], c, { bright: true })]);
      const t = 0.05, q = 0.52; s.model('mark' + i, [-1, 1].flatMap((d) => [box([q * 2 + t, 0.05, t], [0, 0, d * q], c, { bright: true, bevel: 0 }), box([t, 0.05, q * 2 + t], [d * q, 0, 0], c, { bright: true, bevel: 0 })]));
      // A dark rim, or it is lost over the planks.
      s.model('arrow' + i, [{ kind: 'plate', points: [[0, -0.2], [0.48, 0.41], [0.2, 0.41], [0.2, 0.8], [-0.2, 0.8], [-0.2, 0.41], [-0.48, 0.41]], depth: 0.05, at: [0, 0, 0], color: '#17324a', bright: true }, { kind: 'plate', points: [[0, 0], [0.3, 0.34], [0.12, 0.34], [0.12, 0.72], [-0.12, 0.72], [-0.12, 0.34], [-0.3, 0.34]], depth: 0.12, color: c, bright: true }]);
    });
    const plate = (y: number, name = 'plate'): Part => ({ kind: 'glb', name, at: [0, y, 0] });
    for (let n = 0; n <= 6; n++) for (const [name, one] of [['stack', 'plate'], ['dirt', 'dirty']]) s.model(name + n, n ? Array.from({ length: n }, (_, i) => plate(i * 0.055, i === n - 1 ? one : 'plate')) : [box([0.01, 0.01, 0.01], [0, -0.3, 0], '#1d6680')]);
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
    this.waves.forEach((t) => { t.z -= dt * 0.45; t.x += dt * 0.12; if (t.z < -14) { t.z += 36; t.x -= 9.6; } });
    // The lamps hang straight and swing a little further than the ship.
    for (const l of this.lamps) { const k = Math.min(1, dt * 2.2); l.rz += (lean.x * 15 - l.rz) * k; l.rx += (-lean.z * 15 - l.rx) * k; }
    this.puffs.forEach((p, i) => { const t = (this.time * 0.16 + i / 4) % 1; p.x = this.funnel + t * 1.6; p.y = 2.1 + t * 1.5; p.z = this.g.h / 2 + 1.15 + t; p.scale((0.5 + t * 1.3) * Math.min(1, t * 6) * Math.min(1, (1 - t) * 3) + 0.001); });
    for (const k in w.spots) {
      const i = +k, c = this.g.sign(i), p = this.at(i), q = this.item(w.spots[i].i);
      this.move(q, p.x, TOP + (c === 'O' ? 0.17 : c === 'A' ? 0.1 : c === 'S' ? -0.02 : c === 'B' ? 0.06 : 0.02), p.z, dt, c === '=' ? 8 : 16);
    }
    // Seen from behind, a cook holds things higher, or the body would hide them.
    w.hands.forEach((h, i) => { const c = this.cooks[i]; if (!h || !c) return; const a = this.turns[i], back = Math.max(0, Math.cos(a)); this.move(this.item(h), c.x + Math.sin(a) * 0.5, 0.66 + back * 0.75, c.z + Math.cos(a) * 0.5, dt, 26); });
    for (const [id, q] of this.items) if (q.seen !== this.frame) { q.root.remove(); this.items.delete(id); }
    w.barrels.forEach((b, i) => {
      const p = this.at(b), q = (this.barrels[i] ??= { thing: this.stage.add('barrel', { parent: this.ship }), x: p.x, z: p.z, turn: 0 }), k = 1 - Math.exp(-dt * 5), dx = (p.x - q.x) * k;
      q.x += dx; q.z += (p.z - q.z) * k; q.turn += dx * 60; q.thing.x = q.x; q.thing.z = q.z; q.thing.ry = q.turn;
    });
    this.marks.forEach((m, i) => { const c = front[i] ?? -1; m.visible = c >= 0; if (c >= 0) { const p = this.at(c); m.x = p.x; m.z = p.z; m.y = TOP + 0.02; } });
    for (const t of this.stacks) t.thing.model(this.g.sign(t.cell) === 'R' ? 'stack' + Math.min(6, w.rack) : 'dirt' + Math.min(6, w.dirt));
  }
  /** The funnel stands where neither slips nor clock hide it. */
  private get funnel(): number { return this.g.w * 0.13; }
  /** An arrow of the cook's colour over a cell, moving gently; -1 for none. */
  point(look: number, cell: number): void {
    const t = this.arrows[look]; t.visible = cell >= 0; if (cell < 0) return;
    const p = this.at(cell); t.x = p.x; t.z = p.z; t.y = TOP + 0.5 + Math.sin(this.time * 3) * 0.07;
  }
  /** Which way each cook looks, in radians; set by the game. */
  turns = [0, 0, 0, 0];
}
