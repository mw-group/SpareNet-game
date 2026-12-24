// Ringpond: rings, buds and frogs by the clock. A ring reaches a bud at a moment that is computed, never found by
// looking at the picture, so slow frames change nothing. No drawing here.
import { FROGS, LIFE, PRICES, REST, ROUND, SPEED, WINDOW, type Bud, type FrogId, type Page, type Pond } from './ponds';

export interface Frog { id: FrogId; x: number; y: number; /** Which half beat of the round, 0 to 7. */ beat: number; /** Sits on the bank and is quiet. */ off?: boolean; /** Where the parasol looks, in degrees. */ face?: number }
export interface Ring { x: number; y: number; at: number; speed: number; life: number; weight: number; from: FrogId | 'hand' | 'wheel'; face?: number; /** -1 or 1: a straight wave from the left or the right. */ side?: number; used: boolean; /** Buds it reaches, with the time. */ hits: { bud: number; at: number; done: boolean }[] }
export interface BudNow { x: number; y: number; lily: boolean; walks: boolean; /** Rings of the present meeting. */ met: Ring[]; first: number; openAt: number; count: number; nodAt: number }
export interface Bloom { bud: number; at: number; rings: Ring[]; count: number; shade: boolean }
export type News = { kind: 'knock'; ring: Ring; frog: number } | { kind: 'nod'; bud: number } | { kind: 'open'; bud: number; count: number } | { kind: 'more'; bud: number; count: number } | { kind: 'page'; page: Page } | { kind: 'wave'; ring: Ring };
interface Disc { x: number; y: number; r: number }

const kind = (id: FrogId) => FROGS[id];
export const every = (id: FrogId): number => kind(id).every ?? ROUND;

/** Seconds a ring needs to a place, or -1 when it never gets there. */
export function reaches(r: { x: number; y: number; speed: number; life: number; face?: number; side?: number }, b: { x: number; y: number }): number {
  if (r.side) return (r.side < 0 ? b.x : 100 - b.x) / r.speed;
  const d = Math.hypot(b.x - r.x, b.y - r.y), t = d / r.speed;
  if (t > r.life) return -1;
  if (r.face !== undefined) { const a = (r.face * Math.PI) / 180; if ((b.x - r.x) * Math.cos(a) + (b.y - r.y) * Math.sin(a) < 0) return -1; }
  return t;
}
/** True when the leaf lies between a source and a point. */
export function behind(leaf: Disc, ax: number, ay: number, bx: number, by: number): boolean {
  const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy || 1, k = Math.max(0, Math.min(1, ((leaf.x - ax) * dx + (leaf.y - ay) * dy) / l));
  return Math.hypot(ax + dx * k - leaf.x, ay + dy * k - leaf.y) < leaf.r && Math.hypot(ax - leaf.x, ay - leaf.y) > leaf.r && Math.hypot(bx - leaf.x, by - leaf.y) > leaf.r;
}

// ───────── The things that move by themselves, at time t ─────────
export const LEAF_TIME = 180, LEAF_R = 9, SIDE_TIME = 120, CLOUD_TIME = 120, CLOUD_R = 21, WALK_TIME = 90;
export function leafAt(t: number): Disc {
  const k = ((t / LEAF_TIME) % 1 + 1) % 1, n = Math.floor(t / LEAF_TIME);
  return { x: -14 + 128 * (n % 2 ? 1 - k : k), y: 82 + (n % 3) * -16 + 12 * Math.sin(k * 5 + n), r: LEAF_R };
}
const CLOUDS = [[30, 84], [66, 40], [70, 98], [32, 38], [50, 112]];
export function cloudAt(t: number): Disc {
  const n = Math.floor(t / CLOUD_TIME), k = Math.min(1, (t - n * CLOUD_TIME) / 12), s = k * k * (3 - 2 * k), a = CLOUDS[(n + CLOUDS.length - 1) % CLOUDS.length], b = CLOUDS[n % CLOUDS.length];
  return { x: a[0] + (b[0] - a[0]) * s, y: a[1] + (b[1] - a[1]) * s, r: CLOUD_R };
}
export const sideAt = (t: number): number => (Math.floor(t / SIDE_TIME) % 2 ? 1 : -1);
function walkAt(b: Bud, i: number, t: number): { x: number; y: number } {
  const n = Math.floor(t / WALK_TIME), k = Math.min(1, (t - n * WALK_TIME) / 6), s = k * k * (3 - 2 * k);
  const step = (m: number): [number, number] => (m > 0 ? [3 * Math.sin(m * 2.1 + i * 1.7), 3 * Math.cos(m * 1.7 + i)] : [0, 0]), p = step(n - 1), q = step(n);
  return { x: b.x + p[0] + (q[0] - p[0]) * s, y: b.y + p[1] + (q[1] - p[1]) * s };
}

export class Water {
  t = 0;
  dew = 0;
  /** All dew ever given in this pond. */
  given = 0;
  frogs: Frog[] = [];
  rings: Ring[] = [];
  buds: BudNow[] = [];
  blooms: Bloom[] = [];
  news: News[] = [];
  /** Frogs that still sleep after the player came in. */
  dozing = new Set<Frog>();
  /** Buds opened without the hand so far. */
  alone = new Set<number>();
  private gone: { at: number; used: boolean; from: string }[] = [];
  private said = new Set<Page>();
  readonly pond: Pond;
  constructor(pond: Pond) { this.pond = pond; pond.buds.forEach((b) => this.addBud(b)); }
  addBud(b: Bud): void { this.buds.push({ x: b.x, y: b.y, lily: !!b.lily, walks: !!b.walks, met: [], first: -9, openAt: -99, count: 0, nodAt: -9 }); }
  get leaf(): Disc | null { return this.pond.moving === 'leaf' ? leafAt(this.t) : null; }
  get cloud(): Disc | null { return this.pond.moving === 'cloud' ? cloudAt(this.t) : null; }
  rest(b: BudNow): number { return b.lily ? 4 : REST; }
  shaded(b: { x: number; y: number }, t = this.t): boolean { if (this.pond.moving !== 'cloud') return false; const c = cloudAt(t); return Math.hypot(b.x - c.x, b.y - c.y) < c.r; }
  get price(): number { return Math.round(PRICES[Math.min(PRICES.length - 1, this.frogs.length)] * this.pond.dear); }
  get full(): boolean { return this.frogs.length >= this.pond.most; }

  hand(x: number, y: number): Ring { return this.emit({ x, y, at: this.t, speed: SPEED, life: LIFE, weight: 1, from: 'hand' }); }
  private emit(d: Omit<Ring, 'hits' | 'used'>): Ring {
    const r: Ring = { ...d, used: false, hits: [] };
    this.buds.forEach((b, bud) => {
      const k = reaches(r, b);
      if (k < 0) return;
      if (this.pond.moving === 'leaf' && !r.side && behind(leafAt(r.at + k * 0.5), r.x, r.y, b.x, b.y)) return;
      r.hits.push({ bud, at: r.at + k, done: false });
    });
    this.rings.push(r);
    return r;
  }

  /** Goes on by dt. Everything between the two moments happens in its right order. */
  update(dt: number): void {
    const from = this.t, to = from + dt;
    if (this.pond.moving === 'walk') this.buds.forEach((b, i) => { if (b.walks) Object.assign(b, walkAt(this.pond.buds[i], i, to)); });
    this.frogs.forEach((f, i) => {
      if (f.off || this.dozing.has(f)) return;
      const k = kind(f.id), e = every(f.id);
      for (let n = 0; n < (k.knocks ?? 1); n++) {
        const shift = f.beat * 0.5 + n * 0.5;
        for (let m = Math.ceil((from - shift) / e); m * e + shift < to; m++) {
          const at = m * e + shift;
          if (at < from) continue;
          const ring = this.emit({ x: f.x, y: f.y, at, speed: k.speed ?? SPEED, life: k.life ?? LIFE, weight: k.weight ?? 1, from: f.id, ...(k.half ? { face: f.face ?? 90 } : {}) });
          this.news.push({ kind: 'knock', ring, frog: i });
        }
      }
    });
    if (this.pond.moving === 'wheel') for (let m = Math.ceil(from / 8); m * 8 < to; m++) if (m * 8 >= from) {
      const side = sideAt(m * 8);
      this.news.push({ kind: 'wave', ring: this.emit({ x: side < 0 ? 0 : 100, y: 70, at: m * 8, speed: SPEED, life: 5, weight: 1, from: 'wheel', side }) });
    }
    this.t = to;
    const now: { r: Ring; h: Ring['hits'][0] }[] = [];
    for (const r of this.rings) for (const h of r.hits) if (!h.done && h.at < to) { h.done = true; now.push({ r, h }); }
    now.sort((a, b) => a.h.at - b.h.at);
    for (const { r, h } of now) this.meet(r, h.bud, h.at);
    this.rings = this.rings.filter((r) => { if (to < r.at + r.life) return true; this.gone.push({ at: r.at, used: r.used, from: r.from }); return false; });
    if (this.gone.length > 200) this.gone.splice(0, 100);
    if (this.blooms.length && this.blooms[0].at < to - 30) this.blooms = this.blooms.filter((b) => b.at > to - 20);
    this.neat();
  }

  private meet(r: Ring, i: number, at: number): void {
    const b = this.buds[i];
    if (!b) return;
    const open = at - b.openAt < WINDOW && b.count > 0;
    if (!open && at - b.openAt < this.rest(b)) return;
    if (at - b.first >= WINDOW) { b.met = []; b.first = at; b.count = 0; }
    b.met.push(r);
    const n = b.met.reduce((s, q) => s + q.weight, 0), shade = this.shaded(b, at), need = shade ? 3 : 2;
    if (n < need) { b.nodAt = at; this.news.push({ kind: 'nod', bud: i }); return; }
    const before = b.count, more = (b.lily ? 2 : 1) * (n - 1 - Math.max(0, before - 1));
    for (const q of b.met) q.used = true;
    this.dew += more; this.given += more;
    b.count = n;
    if (!before) {
      b.openAt = at;
      this.blooms.push({ bud: i, at, rings: b.met, count: n, shade });
      this.news.push({ kind: 'open', bud: i, count: n });
    } else {
      for (let j = this.blooms.length - 1; j >= 0; j--) if (this.blooms[j].bud === i) { this.blooms[j].count = n; break; }
      this.news.push({ kind: 'more', bud: i, count: n });
    }
    this.look(at);
  }

  private page(p: Page): void { if (!this.said.has(p)) { this.said.add(p); this.news.push({ kind: 'page', page: p }); } }
  /** These pictures are known already and are not told again. */
  knows(l: Page[]): void { for (const p of l) this.said.add(p); }

  /** Which pictures of the album does the pond show right now? */
  private look(at: number): void {
    const hand = (b: Bloom): boolean => b.rings.some((r) => r.from === 'hand');
    const size = (l: Bloom[]): number => l.reduce((s, b) => s + (this.buds[b.bud]?.lily ? 2 : 1), 0);
    const beat = this.blooms.filter((b) => b.at > at - 1), round = this.blooms.filter((b) => b.at > at - ROUND), last = this.blooms[this.blooms.length - 1];
    const kinds = (l: Bloom[]): number => new Set(l.map((b) => b.bud)).size, all = this.buds.length;
    if (hand(last)) this.page('hand');
    else { this.alone.add(last.bud); if (this.alone.size === all && all >= 3) this.page('nohand'); }
    const n = size(beat);
    if (n >= 2) this.page('two');
    if (n >= 3) this.page('beat3');
    if (n >= 5) this.page('beat5');
    if (n >= 10) this.page('beat10');
    if (kinds(beat) === all && all >= 5) this.page('fullbeat');
    for (const b of beat) {
      const bud = this.buds[b.bud];
      if (b.count >= 3) this.page('three');
      if (b.count >= 4) this.page('four');
      if (b.count >= 5) this.page('five');
      if (b.shade) this.page('cloud');
      if (b.rings.some((r) => r.from === 'wheel')) this.page('wheel');
      if (b.rings.some((r) => r.from === 'late') && b.rings.length > 1) this.page('slowmeets');
      if (b.rings.some((r) => r.life > 5.5 && Math.hypot(r.x - bud.x, r.y - bud.y) > 80)) this.page('shore');
    }
    if (kinds(beat.filter((b) => this.buds[b.bud].lily)) >= 3) this.page('lilies');
    if (kinds(round) === all && all >= 5) this.page('round');
    const out = this.frogs.filter((f) => !f.off), quiet = !round.some(hand) && !this.rings.some((r) => r.from === 'hand');
    if (quiet && out.length <= 3 && kinds(round) >= 5) this.page('trio');
    if (quiet && out.length <= 2 && kinds(round.filter((b) => !b.rings.some((r) => r.from === 'wheel'))) >= 3) this.page('pair');
    if (quiet && out.length >= 4 && kinds(round) >= 6 && this.mirrored(out)) this.page('mirror');
  }
  private mirrored(l: Frog[]): boolean { return l.every((f) => Math.abs(f.x - 50) < 3 || l.some((g) => g !== f && Math.abs(100 - f.x - g.x) < 4 && Math.abs(f.y - g.y) < 4 && f.beat === g.beat)); }
  /** Four beats in which no ring was in vain; at least four rings, judged when they are gone. */
  private neat(): void {
    if (this.said.has('neat') || this.gone.length < 4) return;
    const oldest = Math.min(this.t, ...this.rings.map((r) => r.at)), l = this.gone.filter((r) => r.at < oldest && r.at >= oldest - ROUND - 0.01 && r.from !== 'wheel');
    if (l.length >= 4 && l.every((r) => r.used) && this.gone.some((r) => r.at < oldest - ROUND)) this.page('neat');
  }

  /** How many rings would meet on each bud if everything stayed as it is, the hand left out. */
  promise(): number[] {
    return settle(this.pond, this.buds, this.frogs.filter((f) => !f.off), this.leaf, this.pond.moving === 'cloud' ? (b) => this.shaded(b) : undefined).best;
  }
}

/** What a standing arrangement gives in eight seconds once it runs evenly: dew, and the openings with their times. */
export function settle(pond: Pond, buds: { x: number; y: number; lily?: boolean }[], frogs: Frog[], leaf: Disc | null, shaded?: (b: { x: number; y: number }) => boolean): { dew: number; best: number[]; open: { bud: number; at: number; n: number }[]; waste: number } {
  let dew = 0; const best: number[] = [], open: { bud: number; at: number; n: number }[] = [], used = new Set<string>();
  const list: { x: number; y: number; at: number; speed: number; life: number; weight: number; face?: number; k: string }[] = [];
  frogs.forEach((f, i) => { const k = kind(f.id), e = every(f.id); for (let n = 0; n < (k.knocks ?? 1); n++) for (let m = 0; m < 8 / e; m++) list.push({ x: f.x, y: f.y, at: f.beat * 0.5 + n * 0.5 + m * e, speed: k.speed ?? SPEED, life: k.life ?? LIFE, weight: k.weight ?? 1, face: k.half ? f.face ?? 90 : undefined, k: `${i}.${n}.${m}` }); });
  buds.forEach((b, bud) => {
    const a: { at: number; w: number; k: string }[] = [];
    for (const r of list) { const k = reaches(r, b); if (k < 0 || (leaf && behind(leaf, r.x, r.y, b.x, b.y))) continue; a.push({ at: (r.at + k) % 8, w: r.weight, k: r.k }); }
    a.sort((p, q) => p.at - q.at);
    const need = shaded?.(b) ? 3 : 2, rest = b.lily ? 4 : REST, m = a.length;
    let openAt = -99, top = 0;
    for (let turn = 0; turn < 2; turn++) for (let i = 0; i < m; i++) {
      const at = a[i].at + turn * 8;
      if (at - openAt < rest) continue;
      let n = 0, j = i, when = -1; const who: string[] = [];
      while (j < i + m) { const q = a[j % m], t = q.at + (turn + (j >= m ? 1 : 0)) * 8; if (t - at >= WINDOW) break; n += q.w; who.push(q.k); if (n >= need && when < 0) when = t; j++; }
      if (n > top) top = n;
      if (when < 0) continue;
      openAt = when;
      if (turn) { dew += (b.lily ? 2 : 1) * (n - 1); open.push({ bud, at: when % 8, n }); for (const w of who) used.add(w); }
      i = j - 1;
    }
    best.push(top >= need ? top : 0);
  });
  return { dew, best, open, waste: list.length - used.size };
}
