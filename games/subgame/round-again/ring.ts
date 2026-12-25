// The village as it is seen: a turning board, everything on it stands upright and passes by; near things are larger.
import type { Actor } from '../../../engine/api/core';
import { ART, spot } from './art';
import { look, type Stage } from './kit';
import { CELLS, needs, type Thing } from './rules';

/** Where Nico runs, as seen on the board: the front left. Everything else turns past. */
export const HERE = 230;
const STEP = 360 / CELLS;
interface Part { pic: string; r: number; da?: number; up?: number; k?: number; to?: number }
/** How far the feet are below a picture's middle. Pictures not named here lie flat or hang. */
const FOOT: Record<string, number> = { crate: 50, tea: 60, flower: 34, school: 70, kennel: 50, 'mill-jump': 90, 'mill-slide': 90, bakery: 70, 'bakery-shut': 70, clock: 90, barn: 60, 'home-0': 50, 'home-1': 50, 'home-per': 50, tree: 76, bush: 20, daisy: 18, 'p-wall': 26, 'p-dog': 26, 'p-goose': 42, 'p-pole': 70, 'dog-0': 33, 'dog-1': 33 };
const PARTS: Record<Thing, (jump: boolean, open: boolean) => Part[]> = {
  wall: () => [0.92, 1.01, 1.1].map((r) => ({ pic: 'p-wall', r })),
  line: () => [{ pic: 'p-pole', r: 0.86 }, { pic: 'p-pole', r: 1.15 }, { pic: 'rope', r: 0.86, to: 1.15, up: 134 }, { pic: 'p-cloth-0', r: 0.93, up: 104 }, { pic: 'p-cloth-1', r: 1.01, up: 104 }, { pic: 'p-cloth-0', r: 1.09, up: 104 }],
  crate: () => [{ pic: 'crate', r: 0.77 }], tea: () => [{ pic: 'tea', r: 0.75, k: 0.9 }], puddle: () => [{ pic: 'p-puddle', r: 1 }], flower: () => [{ pic: 'flower', r: 0.78, k: 0.95 }],
  school: () => [{ pic: 'school', r: 0.72, k: 0.95 }], dog: () => [{ pic: 'kennel', r: 0.78, k: 0.9 }, { pic: 'p-dog', r: 1 }],
  mill: (jump) => [{ pic: jump ? 'mill-jump' : 'mill-slide', r: 0.72, k: 0.95 }, { pic: jump ? 'sail-jump' : 'sail-slide', r: 0.76, to: 1.14, up: jump ? 17 : 92 }],
  bakery: (_, open) => [{ pic: open ? 'bakery' : 'bakery-shut', r: 0.72, k: 0.95 }], spring: () => [{ pic: 'spring', r: 1 }],
  geese: () => [{ pic: 'p-goose', r: 0.93, da: 0.14 }, { pic: 'p-goose', r: 1.0, da: -0.16 }, { pic: 'p-goose', r: 1.08, da: 0.1 }], clock: () => [{ pic: 'clock', r: 0.75, k: 0.9 }], barn: () => [{ pic: 'barn', r: 0.7, k: 0.9 }],
};
/** The village in the middle; it turns with the road. */
const MIDDLE: [string, number, number, number][] = [['home-0', 40, 0.44, 0.9], ['home-1', 160, 0.4, 0.9], ['home-per', 285, 0.42, 0.95], ['tree', 220, 0.46, 0.9], ['tree', 345, 0.5, 0.75], ['bush', 100, 0.5, 0.9], ['bush', 190, 0.12, 1], ['bush', 320, 0.2, 0.9]];
interface Bit { a: Actor; p: Part; cell: number; k: number }

export class Ring {
  readonly s: Stage; cells: (Thing | null)[]; pos: number; lap: number;
  private bits: Bit[] = []; private seams: Actor[] = []; private mid: { a: Actor; deg: number; r: number; k: number; foot: number }[] = []; private rim: { a: Actor; deg: number; foot: number }[] = []; private made = '';
  /** 1 while the village in the middle is there; 0 when it has made room for something else. */
  middle = 1;
  constructor(s: Stage, cells: (Thing | null)[], pos = 0, lap = 0) {
    this.s = s; this.cells = cells; this.pos = pos; this.lap = lap; s.pic('disc', 0, 0, -20);
    for (let i = 0; i < CELLS; i++) this.seams.push(s.pic('seam', 0, 0, -10));
    for (const [n, deg, r, k] of MIDDLE) this.mid.push({ a: s.pic(n, 0, 0, 1), deg, r, k, foot: FOOT[n] });
    for (let i = 0; i < 20; i++) { const n = i % 5 === 2 ? 'bush' : 'daisy'; this.rim.push({ a: s.pic(n, 0, 0, 1, { scale: 1 }), deg: i * 18 + ((i * 7) % 5) * 2, foot: FOOT[n] }); }
    this.turn();
  }
  /** Where a place on the road is seen. */
  at(cell: number, r = 1, up = 0): { x: number; y: number; s: number } { return spot(HERE + (cell + 0.5 - this.pos) * STEP, r, up); }
  static layer(y: number): number { return 10 + (360 - y) / 36; }
  /** Makes the actors anew when something was placed or the lap's sails and doors changed. */
  private build(): void {
    const key = this.cells.join() + this.lap; if (key === this.made) return; this.made = key;
    for (const b of this.bits) b.a.kill(); this.bits = [];
    this.cells.forEach((k, cell) => { if (k) for (const p of PARTS[k](needs('mill', this.lap) === 'jump', this.lap % 2 === 1)) this.bits.push({ a: this.s.pic(p.pic, 0, 0, 1), p, cell, k: p.k ?? 1 }); });
  }
  /** The actors of one place, for a nudge. */
  of(cell: number): Actor[] { return this.bits.filter((b) => b.cell === cell).map((b) => b.a); }
  /** Everything on the road fully there again. */
  solid(): void { for (const b of this.bits) b.a.alpha = 1; }
  turn(): void {
    this.build();
    this.seams.forEach((a, i) => { const u = this.at(i - 0.5, 0.875), v = this.at(i - 0.5, 1.125); a.x = (u.x + v.x) / 2; a.y = (u.y + v.y) / 2; a.angle = (Math.atan2(v.y - u.y, v.x - u.x) * 180) / Math.PI; a.scaleX = Math.hypot(v.x - u.x, v.y - u.y) / 100; });
    for (const { a, p, cell, k } of this.bits) {
      const c = cell + (p.da ?? 0), art = ART[p.pic];
      if (p.to !== undefined) { const u = this.at(c, p.r, p.up), v = this.at(c, p.to, p.up), g = this.at(c, 1.02); a.x = (u.x + v.x) / 2; a.y = (u.y + v.y) / 2; a.angle = (Math.atan2(v.y - u.y, v.x - u.x) * 180) / Math.PI; a.scaleX = Math.hypot(v.x - u.x, v.y - u.y) / art.w; a.scaleY = g.s; a.layer = Ring.layer(g.y) + 0.1; continue; }
      const q = this.at(c, p.r), f = FOOT[p.pic], z = q.s * k; a.x = q.x; a.y = q.y + (p.up ?? f ?? 0) * z; a.scaleX = a.scaleY = z; a.layer = f === undefined && !p.up ? 5 + Ring.layer(q.y) / 100 : Ring.layer(q.y);
    }
    const base = HERE - this.pos * STEP;
    for (const { a, deg, r, k, foot } of this.mid) { const q = spot(base + deg, r), z = q.s * k * this.middle; a.x = q.x; a.y = q.y + foot * z; a.scaleX = a.scaleY = Math.max(0.001, z); a.visible = this.middle > 0.02; a.layer = Ring.layer(q.y); }
    for (const { a, deg, foot } of this.rim) { const q = spot(base + deg, 1.17); a.x = q.x; a.y = q.y + foot * q.s * 0.8; a.scaleX = a.scaleY = q.s * 0.8; a.layer = Ring.layer(q.y); }
  }
  static ready(): string[] { return ['nico-0', 'nico-1', 'nico-2', 'nico-3', 'nico-jump', 'nico-slide', 'nico-trip', 'dog-0', 'dog-1', 'bead']; }
}

/** Nico and her scarf of beads. */
export class Nico {
  readonly s: Stage; private a: Actor; private pose = ''; private step = 0; private beads: { a: Actor; x: number; y: number }[] = []; private shade: Actor;
  constructor(s: Stage) { this.s = s; for (const n of Ring.ready()) look(s.ctx, n); const q = spot(HERE, 1); this.shade = s.pic('shade', q.x, q.y, 6); this.a = s.pic('nico-stand', q.x, q.y, Ring.layer(q.y)); }
  get x(): number { return this.a.x; } get y(): number { return this.a.y; }
  /** `up` in units above the road, `run` how many cells she has moved since the last call. */
  show(pose: 'run' | 'jump' | 'slide' | 'trip' | 'stand' | 'cheer', up: number, run: number, beads: number, dt: number, r = 1): void {
    const q = spot(HERE, r), z = q.s * 0.86; this.step += run * 5.2; const n = pose === 'run' ? 'nico-' + (Math.floor(this.step) % 4) : 'nico-' + pose;
    if (n !== this.pose) { this.pose = n; this.a.setImage(look(this.s.ctx, n)); } const bob = pose === 'run' ? Math.abs(Math.sin(this.step * Math.PI * 0.5)) * 5 : 0; this.a.x = q.x; this.a.y = q.y + (up + bob + 64 * 0.86 - 4) * q.s; this.a.scaleX = this.a.scaleY = z; this.a.layer = Ring.layer(q.y) + 0.02; this.shade.x = q.x; this.shade.y = q.y; this.shade.scaleX = this.shade.scaleY = q.s * Math.max(0.4, 1 - up / 160); this.shade.alpha = Math.max(0.3, 1 - up / 120);
    const want = Math.min(16, beads <= 0 ? 0 : 1 + Math.floor(beads * 0.6)), low = pose === 'slide', nx = q.x + (low ? 18 : -8) * z, ny = this.a.y + (low ? -38 : 8) * z;
    while (this.beads.length < want) { const l = this.beads[this.beads.length - 1]; const a = this.s.pic(this.beads.length % 4 === 3 ? 'bead-red' : 'bead', l?.x ?? nx, l?.y ?? ny, Ring.layer(q.y) + 0.01); this.beads.push({ a, x: a.x, y: a.y }); }
    while (this.beads.length > want) { const b = this.beads.pop()!; this.s.fx.burst({ look: 'dot', speed: [60, 200], size: [16, 0], gravity: 260, count: 3, color: '#f7c948' }, b.x, b.y); b.a.kill(); }
    let px = nx, py = ny; const wind = run / Math.max(dt, 0.001); this.beads.forEach((b, i) => { b.x -= (60 + wind * 60) * dt * 1.6; b.y += Math.sin(this.s.now * 7 - i * 0.7) * 26 * dt - 60 * dt; let dx = b.x - px, dy = b.y - py; const l = Math.hypot(dx, dy) || 1, gap = 13.5 * z; if (l > gap) { dx = (dx / l) * gap; dy = (dy / l) * gap; } b.x = px + dx; b.y = py + dy; b.a.x = b.x; b.a.y = b.y; b.a.scaleX = b.a.scaleY = z; px = b.x; py = b.y; });
  }
}
