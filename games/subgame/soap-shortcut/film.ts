// The soap film: lines between pegs that always grow shorter. Nothing here knows that three films meet at equal angles;
// it comes out by itself, because no other meeting is shorter.
/** A peg, or a join where films meet. `air` is the size of a small bubble blown on a join; `sx`, `sy` is where a join is seen while it still slides. */
export interface Dot { x: number; y: number; peg: boolean; own?: boolean; air?: number; sx?: number; sy?: number }
export interface Strip { a: Dot; b: Dot }
export const COLS = 17, ROWS = 13;
/** How near a join must come to a bell, and how far apart pegs must stand. */
export const NEAR = 0.7, APART = 2;
export const far = (a: { x: number; y: number }, b: { x: number; y: number }): number => Math.hypot(a.x - b.x, a.y - b.y);

export class Film {
  pegs: Dot[] = [];
  strips: Strip[] = [];
  get joints(): Dot[] { const s = new Set<Dot>(); for (const e of this.strips) for (const d of [e.a, e.b]) if (!d.peg) s.add(d); return [...s]; }
  get length(): number { let l = 0; for (const e of this.strips) l += far(e.a, e.b); return l; }
  copy(): Film {
    const f = new Film(), m = new Map<Dot, Dot>(), c = (d: Dot): Dot => { let n = m.get(d); if (!n) m.set(d, (n = { ...d })); return n; };
    f.pegs = this.pegs.map(c); f.strips = this.strips.map((e) => ({ a: c(e.a), b: c(e.b) }));
    return f;
  }
  /** Where three films really meet: a join lying on a peg does not count, and neither does one lying on another. */
  joins(): Dot[] {
    const out: Dot[] = [];
    for (const j of this.joints) if (this.pegs.every((p) => far(p, j) >= 0.35) && out.every((q) => far(q, j) > 0.35)) out.push(j);
    return out;
  }
  /** Lets every join slide towards its three neighbours, `n` small steps; tells how far the last one moved. */
  relax(n: number, until = 0): number {
    const ways = new Map<Dot, Dot[]>();
    for (const e of this.strips) for (const [a, b] of [[e.a, e.b], [e.b, e.a]]) if (!a.peg) { const w = ways.get(a); if (w) w.push(b); else ways.set(a, [b]); }
    let most = 0;
    for (let i = 0; i < n; i++) {
      most = 0;
      for (const [s, to] of ways) {
        let w = 0, x = 0, y = 0;
        for (const b of to) { const d = 1 / Math.max(1e-6, far(s, b)); w += d; x += b.x * d; y += b.y * d; }
        x /= w; y /= w; most = Math.max(most, Math.hypot(x - s.x, y - s.y)); s.x = x; s.y = y;
      }
      if (most < until) break;
    }
    return most;
  }
  /** Until nothing moves any more. */
  rest(): this { this.relax(1500, 1e-5); return this; }
  /** Two joins that came together try to meet the other way round; it is kept only when the film gets shorter by it. */
  turn(): boolean {
    let did = false;
    for (let round = 0; round < 12; round++) {
      let best: Film | null = null, least = this.length - 0.01;
      const { strips } = this;
      strips.forEach((e, i) => {
        if (e.a.peg || e.b.peg || far(e.a, e.b) > 0.1) return;
        const x = strips.findIndex((s, k) => k !== i && (s.a === e.a || s.b === e.a));
        strips.forEach((s, y) => {
          if (y === i || (s.a !== e.b && s.b !== e.b)) return;
          const f = this.copy(), { a, b } = f.strips[i], sx = f.strips[x], sy = f.strips[y];
          if (sx.a === a) sx.a = b; else sx.b = b;
          if (sy.a === b) sy.a = a; else sy.b = a;
          // Lying exactly on each other they would never part.
          a.x += 0.02; b.x -= 0.02; a.y += 0.013; b.y -= 0.013;
          f.relax(300, 1e-5);
          if (f.length < least) { least = f.length; best = f; }
        });
      });
      if (!best) return did;
      const next: Film = best, back = new Map(next.pegs.map((p, k) => [p, this.pegs[k]]));
      this.strips = next.strips.map((s) => ({ a: back.get(s.a) ?? s.a, b: back.get(s.b) ?? s.b }));
      did = true;
    }
    return did;
  }
  /** Joins a peg to the film where the film grows least. */
  add(p: Dot, steps = 60): void {
    if (!this.pegs.includes(p)) this.pegs.push(p);
    const { strips } = this;
    if (!strips.length) { const q = this.pegs.filter((o) => o !== p).sort((a, b) => far(a, p) - far(b, p))[0]; if (q) strips.push({ a: q, b: p }); return; }
    let best = -1, least = 1e9;
    for (let i = 0; i < strips.length; i++) {
      const f = this.copy(), q = f.pegs[this.pegs.indexOf(p)];
      f.split(i, q); f.relax(steps, 1e-5);
      if (f.length < least - 1e-9) { least = f.length; best = i; }
    }
    this.split(best, p);
  }
  private split(i: number, p: Dot): void {
    const { a, b } = this.strips[i], d: Dot = { x: (a.x + b.x + p.x) / 3, y: (a.y + b.y + p.y) / 3, sx: ((a.sx ?? a.x) + (b.sx ?? b.x)) / 2, sy: ((a.sy ?? a.y) + (b.sy ?? b.y)) / 2, peg: false };
    this.strips.splice(i, 1, { a, b: d }, { a: d, b }, { a: p, b: d });
  }
  /** Takes a strip away, and joins that are left with two films vanish into a straight one. */
  pop(e: Strip): void { this.strips.splice(this.strips.indexOf(e), 1); this.tidy(); }
  private tidy(): void {
    for (let again = true; again;) {
      again = false;
      for (const j of this.joints) {
        const at = this.strips.filter((e) => e.a === j || e.b === j);
        if (at.length === 3) continue;
        const ends = at.map((e) => (e.a === j ? e.b : e.a));
        this.strips = this.strips.filter((e) => !at.includes(e));
        if (ends.length === 2) this.strips.push({ a: ends[0], b: ends[1] });
        again = true; break;
      }
    }
  }
  remove(p: Dot): void { this.strips = this.strips.filter((e) => e.a !== p && e.b !== p); this.pegs = this.pegs.filter((q) => q !== p); this.tidy(); }
  /** Dips everything anew. The film grows from the first column on, nailed pegs before own ones, so it always comes out the same. */
  dip(): this {
    const order = this.pegs.map((p, i) => ({ p, i })).sort((a, b) => a.p.x - b.p.x || Number(!!a.p.own) - Number(!!b.p.own) || a.i - b.i).map((q) => q.p), all = this.pegs;
    this.strips = [];
    if (order.length < 2) return this;
    this.pegs = [];
    for (const p of order) this.add(p);
    this.pegs = all;
    this.rest();
    while (this.turn()) this.rest();
    return this.rest();
  }
}
export type Spot = readonly [number, number];
/** What rings: for every bell whether a join stands by it. */
export function rings(f: Film, bells: readonly Spot[]): boolean[] { const j = f.joins(); return bells.map(([x, y]) => j.some((q) => Math.hypot(q.x - x, q.y - y) <= NEAR)); }
export function filmOf(nailed: readonly Spot[], own: readonly Spot[]): Film {
  const f = new Film();
  f.pegs = [...nailed.map(([x, y]) => ({ x, y, peg: true })), ...own.map(([x, y]) => ({ x, y, peg: true, own: true }))];
  return f.dip();
}
