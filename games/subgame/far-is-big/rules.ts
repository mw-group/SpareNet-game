// A room, one bullet, and the things that walk in. No drawing here: play.ts shows it, check.mjs plays it by itself.
// Lengths are steps: the room is 16 wide and 10 deep, x to the right, y up, the lower left corner is 0, 0.

export const W = 16, D = 10, TICK = 1 / 60;
export type Kind = 'rice' | 'bean' | 'dash' | 'spud' | 'glass' | 'oil' | 'twin' | 'gourd';
export type Tool = 'big' | 'shoes' | 'bounce' | 'fast';
export type Box = [x0: number, y0: number, x1: number, y1: number];
export interface Sort { weight: number; speed: number; r: number }
export const SORTS: Record<Kind, Sort> = {
  rice: { weight: 2, speed: 1.5, r: 0.35 }, bean: { weight: 4, speed: 1.2, r: 0.42 }, dash: { weight: 3, speed: 2.35, r: 0.35 }, spud: { weight: 8, speed: 0.8, r: 0.6 },
  glass: { weight: 4, speed: 1.1, r: 0.45 }, oil: { weight: 4, speed: 1.1, r: 0.45 }, twin: { weight: 5, speed: 1.1, r: 0.5 }, gourd: { weight: 22, speed: 0.55, r: 0.95 },
};
const block = (x: number, y: number, w: number, h: number): Box => [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
export const WALLS: Record<string, Box[]> = {
  none: [], post: [block(8, 5, 1.6, 1.6)], two: [block(5, 5, 1, 1), block(11, 5, 1, 1)], four: [block(4.5, 3, 1, 1), block(11.5, 3, 1, 1), block(4.5, 7, 1, 1), block(11.5, 7, 1, 1)],
  gap: [[7.7, -1, 8.3, 3.2], [7.7, 6.8, 8.3, 11]], bars: [block(4, 5, 3.5, 0.6), block(12, 5, 3.5, 0.6)],
};
/** What comes: kind, how many, when the first, how long between two. */
export type Wave = [kind: Kind, count: number, first: number, gap: number];
export interface Room { walls: string; waves: Wave[]; /** Shots for the stamp. */ line: number; pay: number }

export const MORE = 2, ME = 0.3, HEARTS = 3, SAFE = 1.5, AGAIN = 0.15, RING = 0.5, LONGEST = 4;
export interface Shot { x: number; y: number; dx: number; dy: number; flown: number; bounced: number; age: number; hits: number }
export interface Foe { id: number; kind: Kind; x: number; y: number; weight: number; r: number; speed: number; slow: number; push: number; px: number; py: number; fresh: number; hx: number; hy: number }
export interface Ring { kind: Kind; x: number; y: number; left: number }
/** What happened in the last tick, for the eyes and ears. */
export type News =
  | { is: 'shot' } | { is: 'wall'; x: number; y: number; n: number } | { is: 'pop'; foe: Foe; n: number; row: number; dx: number; dy: number } | { is: 'slide'; foe: Foe; n: number; why: 'light' | 'glass' | 'oil' }
  | { is: 'gone'; x: number; y: number; n: number; called: boolean } | { is: 'hurt' } | { is: 'came'; foe: Foe } | { is: 'won' } | { is: 'lost' };

export const size = (flown: number): number => 0.1 + 0.025 * flown;
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = s + 0x6d2b79f5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const cap = (v: number, lo: number, hi: number): number => v < lo ? lo : v > hi ? hi : v;

/** Whether the straight way between two points keeps `r` away from the boxes. */
export function clear(boxes: Box[], ax: number, ay: number, bx: number, by: number, r: number): boolean {
  for (const b of boxes) {
    let lo = 0, hi = 1; const side = (p: number, d: number, a: number, z: number): void => { if (Math.abs(d) < 1e-9) { if (p <= a || p >= z) hi = -1; return; } const u = (a - p) / d, v = (z - p) / d; lo = Math.max(lo, Math.min(u, v)); hi = Math.min(hi, Math.max(u, v)); };
    side(ax, bx - ax, b[0] - r, b[2] + r); side(ay, by - ay, b[1] - r, b[3] + r); if (lo < hi - 1e-9) return false;
  }
  return true;
}
/** Moves a round thing out of the walls. */
export function settle(boxes: Box[], p: { x: number; y: number }, r: number): void {
  p.x = cap(p.x, r, W - r); p.y = cap(p.y, r, D - r);
  for (const b of boxes) { const qx = cap(p.x, b[0], b[2]), qy = cap(p.y, b[1], b[3]), dx = p.x - qx, dy = p.y - qy, far = Math.hypot(dx, dy); if (far >= r) continue; if (far > 1e-6) { p.x = qx + dx / far * r; p.y = qy + dy / far * r; continue; } const l = p.x - (b[0] - r), k = b[2] + r - p.x, u = p.y - (b[1] - r), o = b[3] + r - p.y, m = Math.min(l, k, u, o); if (m <= 0) continue; if (m === l) p.x = b[0] - r; else if (m === k) p.x = b[2] + r; else if (m === u) p.y = b[1] - r; else p.y = b[3] + r; }
}
/** Lets the bullet fly a little. True when it touched a wall and may go on, false when that was one wall too many, null when nothing was in the way. */
export function fly(boxes: Box[], s: Shot, far: number, bounces: number): boolean | null {
  s.x += s.dx * far; s.y += s.dy * far; s.flown += far; const r = size(s.flown); let hit = false;
  if (s.x < r && s.dx < 0 || s.x > W - r && s.dx > 0) { hit = true; s.x = cap(s.x, r, W - r); s.dx = -s.dx; }
  if (s.y < r && s.dy < 0 || s.y > D - r && s.dy > 0) { hit = true; s.y = cap(s.y, r, D - r); s.dy = -s.dy; }
  for (const b of boxes) {
    const l = s.x - (b[0] - r), k = b[2] + r - s.x, u = s.y - (b[1] - r), o = b[3] + r - s.y; if (Math.min(l, k, u, o) <= 0) continue;
    const sx = s.dx > 0 ? l : k, sy = s.dy > 0 ? u : o; if (sx < sy && s.dx) { hit = true; s.x = s.dx > 0 ? b[0] - r : b[2] + r; s.dx = -s.dx; } else if (s.dy) { hit = true; s.y = s.dy > 0 ? b[1] - r : b[3] + r; s.dy = -s.dy; }
  }
  if (!hit) return null; s.bounced++; return s.bounced <= bounces;
}

/** Corners one can walk by, and how far it is from each to where one wants to go. */
class Ways {
  private at = new Map<number, { p: [number, number][]; near: number[][] }>(); private boxes: Box[];
  constructor(boxes: Box[]) { this.boxes = boxes; }
  private of(r: number): { p: [number, number][]; near: number[][] } {
    let v = this.at.get(r); if (v) return v; const e = r + 0.06, p: [number, number][] = [];
    for (const b of this.boxes) for (const x of [b[0] - e, b[2] + e]) for (const y of [b[1] - e, b[3] + e]) if (x > r && x < W - r && y > r && y < D - r) p.push([x, y]);
    v = { p: p, near: p.map((a) => p.map((b) => a === b ? 0 : clear(this.boxes, a[0], a[1], b[0], b[1], r) ? Math.hypot(a[0] - b[0], a[1] - b[1]) : Infinity)) }; this.at.set(r, v); return v;
  }
  /** The point to walk to next. */
  next(x: number, y: number, tx: number, ty: number, r: number): [number, number] {
    // What is thicker than the way slides along the wall: enough that the middle gets through.
    if (!this.boxes.length || clear(this.boxes, x, y, tx, ty, Math.min(r, ME) - 0.02)) return [tx, ty];
    const { p, near } = this.of(r), far = p.map((c) => clear(this.boxes, c[0], c[1], tx, ty, Math.min(r, ME)) ? Math.hypot(c[0] - tx, c[1] - ty) : Infinity);
    for (let k = 0; k < 4; k++) for (let i = 0; i < p.length; i++) for (let j = 0; j < p.length; j++) if (near[i][j] + far[j] < far[i]) far[i] = near[i][j] + far[j];
    let best: [number, number] = [tx, ty], least = Infinity; for (let i = 0; i < p.length; i++) { const d = Math.hypot(p[i][0] - x, p[i][1] - y); if (d > 0.08 && d + far[i] < least && clear(this.boxes, x, y, p[i][0], p[i][1], r - 0.02)) { least = d + far[i]; best = p[i]; } }
    return best;
  }
}

export class Play {
  readonly room: Room; readonly boxes: Box[]; readonly tools: Tool[]; readonly heavy: boolean; readonly hearts0: number; readonly speed: number; readonly walk: number; readonly bounces: number;
  t = 0; me = { x: 8, y: 5 }; hearts: number; safe = 0; shot: Shot | null = null; foes: Foe[] = []; rings: Ring[] = []; wait = 0; shots = 0; biggest = 0; most = 0; popped = 0; readonly total: number; over: '' | 'won' | 'lost' = '';
  news: News[] = []; private due: { kind: Kind; at: number }[] = []; private rnd: () => number; private ids = 0; private ways: Ways;
  constructor(room: Room, tools: Tool[], extra: number, seed: number, heavy = false) {
    this.room = room; this.boxes = WALLS[room.walls]; this.tools = tools; this.heavy = heavy; this.hearts0 = this.hearts = HEARTS + (tools.includes('shoes') ? 1 : 0) + extra; this.speed = tools.includes('fast') ? 10.8 : 9; this.walk = tools.includes('shoes') ? 4.6 : 3.6; this.bounces = tools.includes('bounce') ? 2 : 1;
    this.rnd = dice(seed); this.ways = new Ways(this.boxes); for (const [kind, n, first, gap] of room.waves) for (let i = 0; i < n; i++) this.due.push({ kind: kind, at: first + i * gap }); this.due.sort((a, b) => a.at - b.at); this.total = this.due.reduce((n, d) => n + (d.kind === 'twin' ? 3 : 1), 0);
    if (room.walls === 'post' || room.walls === 'gap') this.me = { x: 5, y: 5 };
  }
  get left(): number { return this.total - this.popped; }
  /** The number written on the bullet. */
  static count(s: Shot): number { return Math.floor(s.flown + 1e-6); }
  begin(angle: number): Shot { return { x: this.me.x, y: this.me.y, dx: Math.cos(angle), dy: Math.sin(angle), flown: this.tools.includes('big') ? 2 : 0, bounced: 0, age: 0, hits: 0 }; }
  get ready(): boolean { return !this.shot && this.wait <= 0 && !this.over; }
  fire(angle: number): boolean { if (!this.ready) return false; this.shot = this.begin(angle); this.shots++; this.news.push({ is: 'shot' }); return true; }
  call(): boolean { if (!this.shot || this.over) return false; this.end(true); return true; }
  private end(called: boolean): void { const s = this.shot!; this.news.push({ is: 'gone', x: s.x, y: s.y, n: Play.count(s), called: called }); this.shot = null; this.wait = AGAIN; }
  weightOf(kind: Kind): number { return SORTS[kind].weight + (this.heavy ? MORE : 0); }
  private add(kind: Kind, x: number, y: number): Foe { const s = SORTS[kind], f: Foe = { id: ++this.ids, kind: kind, x: x, y: y, weight: this.weightOf(kind), r: s.r, speed: s.speed, slow: 0, push: 0, px: 0, py: 0, fresh: 0, hx: 0, hy: 0 }; this.foes.push(f); this.news.push({ is: 'came', foe: f }); return f; }
  private place(r: number): [number, number] {
    let best: [number, number] = [r, r], far = -1;
    for (let i = 0; i < 12; i++) { const k = this.rnd() * 2 * (W + D), e = r + 0.05, p: [number, number] = k < W ? [cap(k, e, W - e), e] : k < 2 * W ? [cap(k - W, e, W - e), D - e] : k < 2 * W + D ? [e, cap(k - 2 * W, e, D - e)] : [W - e, cap(k - 2 * W - D, e, D - e)], q = { x: p[0], y: p[1] }; settle(this.boxes, q, r); if (Math.hypot(q.x - p[0], q.y - p[1]) > 0.01) continue; const d = Math.hypot(p[0] - this.me.x, p[1] - this.me.y); if (d >= 4) return p; if (d > far) { far = d; best = p; } }
    return best;
  }
  /** One sixtieth of a second. `mx`, `my`: where one walks, at most 1 long. */
  tick(mx: number, my: number): void {
    if (this.over) return; const dt = TICK, { me, boxes } = this; this.t += dt; this.safe = Math.max(0, this.safe - dt); this.wait = Math.max(0, this.wait - dt);
    const m = Math.hypot(mx, my), k = m > 1 ? 1 / m : 1; me.x += mx * k * this.walk * dt; me.y += my * k * this.walk * dt; settle(boxes, me, ME);
    while (this.due.length && this.due[0].at <= this.t) { const d = this.due.shift()!, [x, y] = this.place(SORTS[d.kind].r); this.rings.push({ kind: d.kind, x: x, y: y, left: RING }); }
    for (const r of this.rings) if ((r.left -= dt) <= 0) this.add(r.kind, r.x, r.y); this.rings = this.rings.filter((r) => r.left > 0);
    for (const f of this.foes) {
      f.fresh = Math.max(0, f.fresh - dt); f.slow = Math.max(0, f.slow - dt); f.hx = f.hy = 0;
      if (f.push > 0) { const d = Math.min(f.push, 9 * dt); f.push -= d; f.x += f.px * d; f.y += f.py * d; }
      else { const [tx, ty] = this.ways.next(f.x, f.y, me.x, me.y, f.r), d = Math.hypot(tx - f.x, ty - f.y) || 1, v = f.speed * (f.slow > 0 ? 0.3 : 1); f.hx = (tx - f.x) / d * v; f.hy = (ty - f.y) / d * v; f.x += f.hx * dt; f.y += f.hy * dt; }
    }
    // They push each other a little sideways too, so that two never stand in a door for good.
    for (let i = 0; i < this.foes.length; i++) for (let j = i + 1; j < this.foes.length; j++) { const a = this.foes[i], b = this.foes[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01, over = a.r + b.r - d; if (over <= 0) continue; const s = over / 2 / d, px = (dx - dy * 0.3) * s, py = (dy + dx * 0.3) * s; a.x -= px; a.y -= py; b.x += px; b.y += py; }
    for (const f of this.foes) settle(boxes, f, f.r);
    if (this.shot) this.move(dt);
    if (this.safe <= 0) for (const f of this.foes) { const d = Math.hypot(f.x - me.x, f.y - me.y) || 0.01; if (d >= f.r + ME) continue; this.hearts--; this.safe = SAFE; f.push = 1.2; f.px = (f.x - me.x) / d; f.py = (f.y - me.y) / d; this.news.push({ is: 'hurt' }); if (this.hearts <= 0) { this.over = 'lost'; this.news.push({ is: 'lost' }); return; } break; }
    if (!this.due.length && !this.rings.length && !this.foes.length) { this.over = 'won'; this.news.push({ is: 'won' }); }
  }
  private move(dt: number): void {
    const s = this.shot!; s.age += dt;
    for (let i = 0; i < 2; i++) {
      const w = fly(this.boxes, s, this.speed * dt / 2, this.bounces); this.biggest = Math.max(this.biggest, Play.count(s)); if (w === false) { this.end(false); return; } if (w) this.news.push({ is: 'wall', x: s.x, y: s.y, n: s.bounced });
      const r = size(s.flown), f = this.foes.find((v) => v.fresh <= 0 && Math.hypot(v.x - s.x, v.y - s.y) < v.r + r); if (!f) continue;
      const n = Play.count(s), why = f.kind === 'glass' && !s.bounced ? 'glass' : f.kind === 'oil' && s.bounced ? 'oil' : n < f.weight ? 'light' : '';
      if (why) { f.push = Math.min(2, n * 0.3); f.px = s.dx; f.py = s.dy; f.slow = 0.4; this.news.push({ is: 'slide', foe: f, n: n, why: why }); this.end(false); return; }
      s.flown -= f.weight; s.hits++; this.most = Math.max(this.most, s.hits); this.popped++; this.foes.splice(this.foes.indexOf(f), 1); this.news.push({ is: 'pop', foe: f, n: n, row: s.hits, dx: s.dx, dy: s.dy });
      if (f.kind === 'twin') for (const q of [-1, 1]) { const c = this.add('rice', f.x - s.dy * q * 0.4, f.y + s.dx * q * 0.4); c.fresh = 0.3; c.push = 1.1; c.px = -s.dy * q; c.py = s.dx * q; }
    }
    if (s.age > LONGEST) this.end(false);
  }
}
