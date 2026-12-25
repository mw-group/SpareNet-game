// Sheep, two dogs, one whistle. No pictures and no words here; check-flock.mjs plays the same file.
// Lengths in steps: x to the right of the shepherd, y away from the shepherd, who stands at 0, 0. Angles in degrees.

export interface Gate { y: number; x: number }
export interface Course { id: string; sheep: number; tough: number; limit: number; gates: Gate[]; pen: Gate; slope?: [x: number, y: number]; /** The slope begins only behind this gate. */ after?: number; free?: boolean; pool?: boolean; sheet?: boolean; wind?: number; clap?: boolean; hush?: boolean }
export const COURSES: Course[] = [
  { id: 'yard', sheep: 4, tough: 0, limit: 36, gates: [], pen: { y: 8, x: 0 }, sheet: true },
  { id: 'gate', sheep: 5, tough: 0, limit: 40, gates: [{ y: 24, x: -4 }], pen: { y: 4, x: 0 } },
  { id: 'slope', sheep: 5, tough: 0, limit: 49, gates: [{ y: 22, x: 10 }], pen: { y: 4, x: -4 }, slope: [-0.2, -0.05] },
  { id: 'two', sheep: 6, tough: 0, limit: 64, gates: [{ y: 30, x: -12 }, { y: 18, x: 10 }], pen: { y: 2, x: 0 }, free: true },
  { id: 'river', sheep: 7, tough: 1, limit: 77, gates: [{ y: 34, x: 14 }, { y: 20, x: -12 }], pen: { y: 2, x: 0 }, pool: true },
  { id: 'walls', sheep: 8, tough: 3, limit: 103, gates: [{ y: 30, x: 16 }, { y: 18, x: -14 }], pen: { y: 2, x: 4 }, slope: [0, 0.06] },
  { id: 'wide', sheep: 8, tough: 1, limit: 99, gates: [{ y: 34, x: -16 }, { y: 24, x: 14 }], pen: { y: 2, x: -6 } },
  { id: 'wind', sheep: 9, tough: 2, limit: 132, gates: [{ y: 36, x: -18 }, { y: 28, x: 16 }, { y: 12, x: -8 }], pen: { y: 2, x: 6 }, slope: [0.07, 0], wind: 1 },
  { id: 'county', sheep: 10, tough: 3, limit: 134, gates: [{ y: 34, x: 18 }, { y: 26, x: -16 }, { y: 12, x: 10 }], pen: { y: 2, x: -4 }, clap: true },
  { id: 'final', sheep: 12, tough: 4, limit: 166, gates: [{ y: 36, x: -20 }, { y: 28, x: 18 }, { y: 14, x: -14 }], pen: { y: 2, x: 6 }, slope: [-0.18, -0.05], after: 2, hush: true },
];
export const RACE = 0.86, MISS = 1.5, NEAR = 3.5, FEAR = 11, FAR = 12, CLOSE = 6, DELAY = 0.3, TOP = 3.8;
export const limitOf = (c: Course, race: boolean): number => Math.round(c.limit * (race ? RACE : 1));
export const cost = (level: number): number => 8 + 7 * level;
export const MOST = 14;
export const prize = (outing: number, inTime: boolean): number => (inTime ? 6 + outing : Math.ceil((6 + outing) / 2) + 1);
export interface Kind { run: number; close: number; down: number }
/** Four dogs: speed on the ring, how near they come, how much a lying one is feared. */
export const DOGS: Kind[] = [{ run: 8, close: 6, down: 0.15 }, { run: 10.4, close: 6, down: 0.15 }, { run: 8, close: 5, down: 0.15 }, { run: 6, close: 6, down: 0.8 }];

export interface Sheep { x: number; y: number; vx: number; vy: number; tough: boolean; stop: number; look: number; in: number }
export interface Dog { kind: Kind; side: -1 | 1; x: number; y: number; /** Angle on the ring from the far side of the flock, 0 to 180. */ a: number; r: number; down: boolean; /** What it has heard, and since when it waits. */ want: { arc: number; walk: boolean; down: boolean }; ears: number; vx: number; vy: number }
export type Sound = 'together' | 'apart' | 'downL' | 'downR' | 'upL' | 'upR' | 'walk' | 'stand';
export type Note = { kind: 'gate' | 'pen' | 'clap' | 'split' | 'calm' | 'late' | 'bleat' | 'no'; no?: number };
const rad = Math.PI / 180;
/** The lever: 0 pulled down, the dogs stand between you and the flock; 1 pushed up, both are right behind it. */
export const ring = (arc: number): number => 150 - 132 * arc;

export class Trial {
  t = 0; sheep: Sheep[] = []; dogs: Dog[]; arc = 0.5; walk = false; whistles = 0; done = 0; over: 0 | 1 | -1 = 0; notes: Note[] = []; hush = 0; readonly pull: number; readonly limit: number; passed: number[] = []; path: [number, number][] = []; started = false;
  walks = 0; downs = [0, 0]; wet = false; far = 0; still = 0; stillMost = 0; order: number[] = []; calm = 0; calmMost = 0; first = -1; last = -1;
  private queue: { at: number; dog: number; to: Partial<Dog['want']> }[] = []; private lastAt = -9; private lastArc = 0.5; private dir = 0; private moved = false; private split = false; private noAt = -9;
  constructor(readonly course: Course, race: boolean, level: number, pair: [number, number], private rnd: () => number) {
    this.pull = 0.16 + 0.012 * level; this.limit = limitOf(course, race); for (let i = 0; i < course.sheep; i++) { const a = i * 2.4, r = 0.95 * Math.sqrt(i + 0.3); this.sheep.push({ x: Math.cos(a) * r + (rnd() - 0.5) * 0.5, y: 38 + Math.sin(a) * r + (rnd() - 0.5) * 0.5, vx: 0, vy: 0, tough: i < course.tough, stop: 0, look: 0, in: 0 }); }
    this.dogs = ([-1, 1] as const).map((side, i) => ({ kind: DOGS[pair[i]], side, x: side * 2.5, y: 1, a: 85, r: 40, down: false, want: { arc: 0.5, walk: false, down: false }, ears: 0, vx: 0, vy: 0 }));
  }
  get centre(): [number, number] { let x = 0, y = 0; for (const s of this.sheep) { x += s.x; y += s.y; } return [x / this.sheep.length, y / this.sheep.length]; }
  /** Out at the flock already, both of them. */
  get ready(): boolean { return this.dogs.every((d) => d.r < 16); }
  private tell(sound: Sound, to: Partial<Dog['want']>, only = -1): Sound {
    this.whistles++; const { wind } = this.course, [cx] = this.centre; this.dogs.forEach((d, i) => { if (only >= 0 && only !== i) return; const late = wind ? (d.side === wind ? 0.2 : 0.4) : DELAY; this.queue.push({ at: this.t + late, dog: i, to }); });
    const often = this.t - this.lastAt < 1; this.lastAt = this.t; if (this.moved) for (const s of this.sheep) { s.stop = Math.max(s.stop, often ? 0.42 : 0.2); s.look = often ? 0.9 : 0.5; } this.calm = 0; return sound;
  }
  /** The lever goes to a new place. Gives the sound of the whistle, or null when nobody would whistle for so little. */
  lever(to: number): Sound | null {
    to = Math.max(0, Math.min(1, to)); if (this.over || this.hush > 0) return null; this.arc = to; const by = to - this.lastArc; if (Math.abs(by) < 0.015) return null; const dir = Math.sign(by), fresh = dir !== this.dir || this.t - this.lastAt > 0.6; this.dir = dir; this.lastArc = to;
    if (fresh) return this.tell(dir > 0 ? 'together' : 'apart', { arc: to }); for (const q of this.queue) if (q.to.arc !== undefined) q.to.arc = to; for (const d of this.dogs) if (!this.queue.some((q) => q.to.arc !== undefined)) d.want.arc = to; this.lastAt = this.t; return null;
  }
  walkUp(on: boolean): Sound | null { if (this.over || this.hush > 0 || on === this.walk) return null; this.walk = on; if (on) { this.walks++; return this.tell('walk', { walk: true }); } for (const [i] of this.dogs.entries()) this.queue.push({ at: this.t + 0.15, dog: i, to: { walk: false } }); return 'stand'; }
  lie(i: number, down = !this.lying(i)): Sound | null { if (this.over || this.hush > 0 || down === this.lying(i)) return null; if (down) this.downs[i]++; return this.tell(i ? (down ? 'downR' : 'upR') : down ? 'downL' : 'upL', { down }, i); }
  /** What the last whistle asked for, even if the dog has not moved yet. */
  lying(i: number): boolean { for (let k = this.queue.length - 1; k >= 0; k--) { const q = this.queue[k]; if (q.dog === i && q.to.down !== undefined) return q.to.down; } return this.dogs[i].want.down; }

  step(dt: number): void {
    if (this.over) return; const { course } = this; this.t += dt; this.hush = Math.max(0, this.hush - dt); let [cx, cy] = this.centre; const far = Math.hypot(cx, cy), ux = far > 3 ? cx / far : 0, uy = far > 3 ? cy / far : 1;
    this.queue = this.queue.filter((q) => { if (q.at > this.t) { this.dogs[q.dog].ears = 1; return true; } Object.assign(this.dogs[q.dog].want, q.to); return false; });
    for (const d of this.dogs) {
      d.ears = Math.max(0, d.ears - dt * 4); if (d.want.down) { d.down = true; d.vx = d.vy = 0; continue; }
      const px = d.x - cx, py = d.y - cy; d.r = Math.hypot(px, py) || 0.01; const cos = (px * ux + py * uy) / d.r, sin = (px * uy - py * ux) / d.r; let a = Math.atan2(sin * d.side, cos) / rad; if (a < -90) a += 360; d.a = a; d.down = false;
      const R = d.want.walk ? d.kind.close : FAR, goal = ring(d.want.arc), turn = ((d.kind.run / Math.max(4, d.r)) / rad) * dt, na = a + Math.max(-turn, Math.min(turn, goal - a)), out = d.r > 15, nr = d.r + Math.max(-(out ? 13 : 3) * dt, Math.min(5 * dt, R - d.r)), g = na * rad * d.side, nx = cx + (ux * Math.cos(g) + uy * Math.sin(g)) * nr, ny = cy + (uy * Math.cos(g) - ux * Math.sin(g)) * nr; d.vx = (nx - d.x) / dt; d.vy = (ny - d.y) / dt; d.x = nx; d.y = ny; if (course.pool && this.moved && wetAt(nx, ny)) this.wet = true;
    }
    const slope = course.slope && this.done >= (course.after ?? 0) ? course.slope : [0, 0]; let near = 0;
    for (const s of this.sheep) {
      s.stop = Math.max(0, s.stop - dt); s.look = Math.max(0, s.look - dt); let ax = 0, ay = 0, fear = 0;
      for (const d of this.dogs) { const dx = s.x - d.x, dy = s.y - d.y, r = Math.hypot(dx, dy) || 0.01; if (r < FEAR) { const k = TOP * 1.45 * (1 - r / FEAR) * (d.down ? d.kind.down : 1); ax += (dx / r) * k; ay += (dy / r) * k; fear += k; } }
      if (course.sheet) for (const [hx, hy] of SHEETS) { const dx = s.x - hx, dy = s.y - hy, r = Math.hypot(dx, dy) || 0.01; if (r < 4) { ax += (dx / r) * (4 - r) * 0.7; ay += (dy / r) * (4 - r) * 0.7; } }
      const hx = cx - s.x, hy = cy - s.y, h = Math.hypot(hx, hy), keen = h > 1.6 + this.sheep.length * 0.06 || fear > 0.2 ? 1 : 0; ax += hx * this.pull * keen * 1.6; ay += hy * this.pull * keen * 1.6; for (const o of this.sheep) if (o !== s) { const dx = s.x - o.x, dy = s.y - o.y, r = Math.hypot(dx, dy) || 0.01; if (r < 1.4) { const k = (1.4 - r) * 2.4; ax += (dx / r) * k; ay += (dy / r) * k; } }
      if (this.moved) { ax += slope[0]; ay += slope[1]; } let v = Math.hypot(ax, ay); const most = TOP * (s.tough ? 0.6 : 1) * (course.pool && wetAt(s.x, s.y) ? 0.5 : 1); if (s.tough) { ax *= 0.6; ay *= 0.6; v *= 0.6; } if (v > most) { ax *= most / v; ay *= most / v; } if (s.stop > 0) ax = ay = 0;
      const e = Math.min(1, dt * 5); s.vx += (ax - s.vx) * e; s.vy += (ay - s.vy) * e; if (Math.hypot(s.vx, s.vy) < 0.08) { s.x += 0; } else { s.x += s.vx * dt; s.y += s.vy * dt; } near = Math.max(near, h); this.walls(s);
    }
    [cx, cy] = this.centre; const speed = Math.hypot(this.mean('vx'), this.mean('vy')); if (!this.moved && speed > 0.5 && this.ready) this.moved = true; if (this.moved) { this.far = Math.max(this.far, near); if (speed < 0.25) { this.still += dt; this.stillMost = Math.max(this.stillMost, this.still); } else this.still = 0; }
    this.calm += dt; this.calmMost = Math.max(this.calmMost, this.calm); if (near > 6.5 && !this.split) { this.split = true; this.notes.push({ kind: 'split' }); } if (near < 4.5 && this.split) { this.split = false; this.notes.push({ kind: 'calm' }); }
    if (this.t - this.noAt > 9 && this.moved) { const s = this.sheep.findIndex((q) => q.tough && Math.hypot(q.x - cx, q.y - cy) > 3.4); if (s >= 0) { this.noAt = this.t; this.notes.push({ kind: 'no', no: s }); } }
    if (!this.path.length || Math.hypot(cx - this.path[this.path.length - 1][0], cy - this.path[this.path.length - 1][1]) > 1) this.path.push([cx, cy]);
    course.gates.forEach((g, i) => { if (this.passed.includes(i) || (!course.free && i !== this.done)) return; if (Math.hypot(cx - g.x, cy - g.y) < NEAR) { this.passed.push(i); this.order.push(i); this.done++; this.notes.push({ kind: 'gate', no: i }); if ((course.clap || (course.hush && i === 2)) && !this.over) { this.notes.push({ kind: 'clap' }); for (const s of this.sheep) { s.stop = Math.max(s.stop, 1); s.look = 1.2; } if (course.hush) this.hush = 1; } } });
    if (this.done === course.gates.length) { this.sheep.forEach((s, i) => { if (!s.in && Math.hypot(s.x - course.pen.x, s.y - course.pen.y) < 3) { s.in = this.t; if (this.first < 0) this.first = i; this.last = i; } }); if (Math.hypot(cx - course.pen.x, cy - course.pen.y) < 2.4) { this.over = 1; const rest = this.sheep.map((s, i) => ({ i, d: Math.hypot(s.x - course.pen.x, s.y - course.pen.y) })).filter((q) => !this.sheep[q.i].in).sort((a, b) => a.d - b.d); if (rest.length) { if (this.first < 0) this.first = rest[0].i; this.last = rest[rest.length - 1].i; } this.notes.push({ kind: 'pen' }); return; } }
    if (this.t > this.limit * MISS) { this.over = -1; this.notes.push({ kind: 'late' }); }
  }
  private mean(k: 'vx' | 'vy'): number { return this.sheep.reduce((a, s) => a + s[k], 0) / this.sheep.length; }
  get speed(): [number, number] { return [this.mean('vx'), this.mean('vy')]; }
  /** Posts are round, and a sheep slides off them. Nobody leaves the hillside. */
  private walls(s: Sheep): void { for (const g of [...this.course.gates.flatMap((q) => [[q.x - 3.5, q.y], [q.x + 3.5, q.y]]), ...[-3, 3].flatMap((k) => [0, 1.5, 3].map((j) => [this.course.pen.x + k, this.course.pen.y - 2 + j]))]) { const dx = s.x - g[0], dy = s.y - g[1], r = Math.hypot(dx, dy) || 0.01; if (r < 0.8) { s.x = g[0] + (dx / r) * 0.8; s.y = g[1] + (dy / r) * 0.8; } } s.x = Math.max(-25, Math.min(25, s.x)); s.y = Math.max(-1.5, Math.min(43, s.y)); }
  get inTime(): boolean { return this.over > 0 && this.t <= this.limit; }
  /** What the judge of this field would like to see. */
  wish(): boolean {
    if (this.over <= 0) return false; const c = this.course; switch (c.id) { case 'yard': return this.walks <= 3; case 'gate': return this.downs[1] === 0; case 'slope': return this.whistles <= 12; case 'two': return this.order[0] === 1; case 'river': return !this.wet; case 'walls': return !this.sheep[this.last].tough; case 'wide': return this.stillMost < 1.2; case 'wind': return this.far < 5; case 'county': return this.whistles <= 24; case 'final': return this.sheep[this.last].tough; default: return this.whistles <= 12; }
  }
}
export const POOL = { x: 1, y: 27, w: 6.5, h: 2.4 }, SHEETS: [number, number][] = [[-9, 22], [9, 17]];
const wetAt = (x: number, y: number): boolean => ((x - POOL.x) / POOL.w) ** 2 + ((y - POOL.y) / POOL.h) ** 2 < 1;
/** Every week another meadow, the same one for everybody. */
export function weekly(week: number): Course { let s = (week * 2654435761) >>> 0; const r = (): number => { s = (Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9) >>> 0; return s / 4294967296; }; const l = r() < 0.5 ? -1 : 1, n = 2 + (r() < 0.6 ? 1 : 0), gates: Gate[] = []; for (let i = 0; i < n; i++) gates.push({ y: Math.round(35 - (i * 22) / (n - 1) - r() * 2), x: Math.round((i % 2 ? -l : l) * (8 + r() * 10)) }); const sheep = 7 + Math.floor(r() * 5); return { id: 'week', sheep, tough: Math.floor(r() * 4), limit: 60 + n * 14, gates, pen: { y: 2, x: Math.round(r() * 12 - 6) }, slope: [Math.round((r() - 0.5) * 20) / 100, 0] }; }

// ───────── Somebody who whistles, for the check and for the test ─────────

export class Hand {
  private next = 0; private plan: { arc: number; down: [boolean, boolean]; walk: boolean } = { arc: 0.5, down: [false, false], walk: false }; private bias = 0;
  /** `every` seconds between two looks, `off` degrees of error. */
  constructor(private t: Trial, private every: number, private off: number, private rnd: () => number) {}
  step(): void {
    const { t } = this; if (t.over || t.t < this.next || !t.ready) return; this.next = t.t + this.every * (0.7 + this.rnd() * 0.6); this.bias = (this.rnd() + this.rnd() - 1) * this.off;
    const c = t.course, [x, y] = t.centre, g = t.done < c.gates.length ? c.gates.find((_, i) => !t.passed.includes(i))! : c.pen, dx = g.x - x, dy = g.y - y, far = Math.hypot(x, y), hx = far > 3 ? -x / far : 0, hy = far > 3 ? -y / far : -1, turn = hx * dy - hy * dx, b = (Math.atan2(turn, hx * dx + hy * dy) / rad) + this.bias, way = Math.abs(b);
    // Positive: the way lies to the left when looking out from the shepherd, so the right dog pushes.
    const p = this.plan; if (way < 16) { p.down = [false, false]; p.arc = 1; } else { const pusher = b > 0 ? 0 : 1; p.down = pusher ? [true, false] : [false, true]; p.arc = Math.max(0, Math.min(1, (150 - way) / 132)); }
    for (const i of [0, 1]) if (t.lying(i) !== p.down[i]) t.lie(i, p.down[i]); if (Math.abs(p.arc - t.arc) > 0.07) t.lever(p.arc); const at = t.dogs.filter((_, i) => !p.down[i]).every((d) => Math.abs(d.a - ring(p.arc)) < 22); const split = t.sheep.some((s) => Math.hypot(s.x - x, s.y - y) > 6); t.walkUp(at && !split);
  }
}
