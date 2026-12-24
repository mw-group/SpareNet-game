// The wall, the vine and the kudzu, without any drawing. Same cuts, same wall: there is no luck in here.
// Columns from the left, rows from the ground, both from 0. Directions 0 to 7 go clockwise from straight up.

export const DX = [0, 1, 1, 1, 0, -1, -1, -1];
export const DY = [1, 1, 0, -1, -1, -1, 0, 1];
export const MOST = 12;

export interface Wall { w: number; h: number; power: number; turns: number; best: number; pots: number[]; windows: number[]; stones: number[]; kudzu: '' | 'L' | 'R'; way: string }

const COL = 'ABCDEFGHIJK', ROW = '0123456789AB';
const cells = (t: string, w: number): number[] => (t === '-' ? [] : t.match(/../g)!.map((c) => COL.indexOf(c[0]) + w * ROW.indexOf(c[1])));
const names = (c: number[], w: number): string => c.map((i) => COL[i % w] + ROW[Math.floor(i / w)]).join('') || '-';
/** "width height power turns best pots windows stones kudzu way" */
export function readWall(t: string): Wall {
  const [w, h, power, turns, best, pots, windows, stones, k, way] = t.split(' '), n = +w;
  return { w: n, h: +h, power: +power, turns: +turns, best: +best, pots: cells(pots, n), windows: cells(windows, n), stones: cells(stones, n), kudzu: k === '-' ? '' : k as 'L' | 'R', way: way || '' };
}
export const writeWall = (l: Wall): string => [l.w, l.h, l.power, l.turns, l.best, names(l.pots, l.w), names(l.windows, l.w), names(l.stones, l.w), l.kudzu || '-', l.way].join(' ');

/** Living end of a shoot. `last` is the count at which it grew last, `seg` the line it belongs to. */
export interface Tip { x: number; y: number; d: number; last: number }
export type Act = null | { cut: number } | { tie: number; way: -1 | 1 } | { feed: true } | { bud: number; d: number };
/** What happened, in order, for the picture. */
export type Step =
  | { kind: 'grow'; tip: number; from: number; to: number; pot: boolean; window: boolean }
  | { kind: 'kudzu'; from: number; to: number; pot: boolean };

export const EMPTY = 0, STONE = 1, VINE = 2, KUDZU = 3;

export class Garden {
  readonly cell: Uint8Array;
  tips: Tip[]; count = 0; turn = 0;
  kudzu: { x: number; y: number; d: number } | null = null;
  got = 0; hurt = 0; lost = false;
  readonly wall: Wall;
  constructor(wall: Wall, from?: Garden) {
    this.wall = wall;
    if (from) {
      this.cell = from.cell.slice(); this.tips = from.tips.map((t) => ({ ...t })); this.count = from.count; this.turn = from.turn;
      this.kudzu = from.kudzu && { ...from.kudzu }; this.got = from.got; this.hurt = from.hurt; this.lost = from.lost;
      return;
    }
    this.cell = new Uint8Array(wall.w * wall.h);
    for (const c of wall.stones) this.cell[c] = STONE;
    const x = wall.w >> 1;
    this.tips = [{ x, y: 0, d: 0, last: 0 }]; this.cell[x] = VINE;
    if (wall.kudzu) { this.kudzu = wall.kudzu === 'L' ? { x: 0, y: 0, d: 1 } : { x: wall.w - 1, y: 0, d: 7 }; this.cell[this.kudzu.x] = KUDZU; }
  }
  copy(): Garden { return new Garden(this.wall, this); }
  free(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.wall.w && y < this.wall.h && this.cell[x + y * this.wall.w] === EMPTY; }
  lives(t: Tip): boolean { return this.free(t.x + DX[t.d], t.y + DY[t.d]); }
  get left(): number { return this.wall.turns - this.turn; }
  get won(): boolean { return this.got === this.wall.pots.length && !this.hurt; }
  hasPot(c: number): boolean { return this.cell[c] === VINE; }
  /** The tip that grows next, or -1. */
  next(): number {
    let best = -1;
    this.tips.forEach((t, i) => { if (this.lives(t) && (best < 0 || t.last < this.tips[best].last)) best = i; });
    return best;
  }
  can(a: Act): boolean {
    if (!a || 'feed' in a) return true;
    if ('tie' in a) return !!this.tips[a.tie];
    if (this.tips.length >= MOST) return false;
    if ('cut' in a) return !!this.tips[a.cut];
    const w = this.wall.w, x = a.bud % w, y = Math.floor(a.bud / w);
    return this.cell[a.bud] === VINE && this.free(x + DX[a.d], y + DY[a.d]);
  }
  /** One whole turn: the cut (or tool, or nothing), the vine grows, the kudzu grows. */
  play(a: Act, log?: Step[]): void {
    const { wall, tips, cell } = this, w = wall.w;
    let power = wall.power;
    if (a) {
      if ('cut' in a) { const t = tips[a.cut]; tips.splice(a.cut, 1, { ...t, d: (t.d + 7) % 8 }, { ...t, d: (t.d + 1) % 8 }); }
      else if ('tie' in a) tips[a.tie].d = (tips[a.tie].d + a.way + 8) % 8;
      else if ('feed' in a) power += 3;
      else tips.push({ x: a.bud % w, y: Math.floor(a.bud / w), d: a.d, last: this.count });
    }
    for (let n = 0; n < power; n++) {
      const i = this.next();
      if (i < 0) break;
      const t = tips[i], from = t.x + t.y * w;
      t.x += DX[t.d]; t.y += DY[t.d]; t.last = ++this.count;
      const to = t.x + t.y * w;
      cell[to] = VINE;
      const pot = wall.pots.includes(to), window = wall.windows.includes(to);
      if (pot) this.got++;
      if (window) this.hurt++;
      log?.push({ kind: 'grow', tip: i, from, to, pot, window });
    }
    const k = this.kudzu;
    if (k) for (let n = 0; n < 2; n++) {
      let best: { m: number; turn: number; x: number; y: number; d: number } | null = null;
      for (const e of [0, -1, 1]) {
        const d = (k.d + e + 8) % 8, x = k.x + DX[d], y = k.y + DY[d];
        if (!this.free(x, y)) continue;
        let m = 99;
        for (const q of wall.pots) if (cell[q] === EMPTY) m = Math.min(m, Math.max(Math.abs(x - q % w), Math.abs(y - Math.floor(q / w))));
        if (m === 99) m = 0;
        const c = { m, turn: Math.abs(e), x, y, d };
        if (!best || c.m < best.m || (c.m === best.m && (c.turn < best.turn || (c.turn === best.turn && (c.x < best.x || (c.x === best.x && c.y < best.y)))))) best = c;
      }
      if (!best) break;
      const from = k.x + k.y * w, to = best.x + best.y * w, pot = wall.pots.includes(to);
      k.x = best.x; k.y = best.y; k.d = best.d; cell[to] = KUDZU;
      if (pot) this.lost = true;
      log?.push({ kind: 'kudzu', from, to, pot });
    }
    this.turn++;
  }
  get over(): boolean { return this.lost || this.hurt > 0 || this.won || this.turn >= this.wall.turns; }
}

/** How far a wall still is from done: small is good. */
function far(g: Garden): number {
  const { wall } = g, w = wall.w;
  let s = g.hurt * 25;
  for (const q of wall.pots) {
    if (g.cell[q] === VINE) continue;
    if (g.cell[q] === KUDZU) { s += 200; continue; }
    const qx = q % w, qy = Math.floor(q / w);
    let b = 30;
    for (const t of g.tips) {
      const dx = qx - t.x, dy = qy - t.y, m = Math.max(Math.abs(dx), Math.abs(dy));
      b = Math.min(b, m + (DX[t.d] * m === dx && DY[t.d] * m === dy ? 0 : 1.5));
    }
    s += b;
  }
  return s;
}
/** Looks for the fewest turns. `width` ways are kept in mind at a time. Yields now and then, so that the picture goes on moving. */
export function* solving(wall: Wall, most = 24, width = 80): Generator<void, string | null> {
  const long = { ...wall, turns: 99 };
  let beam: { g: Garden; way: string }[] = [{ g: new Garden(long), way: '' }], n = 0;
  for (let t = 0; t < most; t++) {
    const next: { g: Garden; way: string; s: number; n: number }[] = [];
    for (const { g, way } of beam) {
      for (let i = -1; i < g.tips.length; i++) {
        if (i >= 0 && g.tips.length >= MOST) break;
        const h = g.copy();
        h.play(i < 0 ? null : { cut: i });
        const v = way + (i < 0 ? '.' : ROW[i]);
        if (h.won) return v;
        if (!h.lost) next.push({ g: h, way: v, s: far(h), n: n++ });
      }
      if (n % 60 === 0) yield;
    }
    next.sort((a, b) => a.s - b.s || a.n - b.n);
    const seen = new Set<string>();
    beam = [];
    for (const z of next) {
      const k = z.g.tips.map((q) => q.x * 1000 + q.y * 10 + q.d).sort().join() + '|' + z.g.got;
      if (seen.has(k)) continue;
      seen.add(k); beam.push(z);
      if (beam.length >= width) break;
    }
    if (!beam.length) return null;
    yield;
  }
  return null;
}
export const wayAct = (c: string): Act => (c === '.' ? null : { cut: ROW.indexOf(c) });

// ───────── Walls of one's own as a short code ─────────
const SIGNS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export function toCode(l: Wall): string {
  const bits: number[] = [], put = (v: number, n: number): void => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
  put(l.w === 7 ? 0 : l.w === 9 ? 1 : 2, 2); put(l.power, 2); put(l.kudzu === '' ? 0 : l.kudzu === 'L' ? 1 : 2, 2); put(l.best, 5);
  for (const k of [l.pots, l.windows, l.stones]) { put(k.length, 3); for (const c of k) put(c, 7); }
  while (bits.length % 5) bits.push(0);
  let t = '', sum = 0;
  for (let i = 0; i < bits.length; i += 5) { const v = bits.slice(i, i + 5).reduce((a, b) => a * 2 + b, 0); sum = (sum * 7 + v + 1) % 32; t += SIGNS[v]; }
  return t + SIGNS[sum];
}
export const SHAPES: [number, number, number][] = [[7, 8, 1], [9, 9, 2], [11, 11, 3]];
export function fromCode(code: string): Wall | null {
  const t = code.toUpperCase().replace(/[^A-Z0-9]/g, ''), v = [...t].map((c) => SIGNS.indexOf(c));
  if (v.length < 6 || v.includes(-1)) return null;
  const end = v.pop()!;
  if (v.reduce((a, b) => (a * 7 + b + 1) % 32, 0) !== end) return null;
  const bits = v.flatMap((n) => [16, 8, 4, 2, 1].map((b) => (n & b ? 1 : 0)));
  let i = 0;
  const get = (n: number): number => { let r = 0; while (n--) r = r * 2 + (bits[i++] ?? 0); return r; };
  const s = SHAPES[get(2)], power = get(2), k = ['', 'L', 'R'][get(2)] as '' | 'L' | 'R', best = get(5);
  if (!s || power < 1 || k === undefined || best < 1) return null;
  const lists = [0, 1, 2].map(() => Array.from({ length: get(3) }, () => get(7)));
  if (lists.flat().some((c) => c >= s[0] * s[1]) || !lists[0].length) return null;
  return { w: s[0], h: s[1], power, turns: best + 3, best, pots: lists[0], windows: lists[1], stones: lists[2], kudzu: k, way: '' };
}
