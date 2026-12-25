// Somebody who can drive the long truck: the partner in the tail seat when one plays alone, and the program that drives all
// calls before anybody else does. Both ends follow their own line: the hinge a round one, the last wheels a deeper one.
import { gate, HW, HY, partOf, START, VW, VX, widthOf, type Call, type Node } from './city';
import { drive, FRONT, L1, L2, tailEnd, TAIL, type Input, type Truck } from './drive';

export type Pt = [number, number];
export interface Lines { head: Pt[]; tail: Pt[]; back: { head: Pt[]; tail: Pt[] } | null; stop: Pt }
const wrap = (q: number): number => Math.atan2(Math.sin(q), Math.cos(q)), dist = (a: Pt, b: Pt): number => Math.hypot(a[0] - b[0], a[1] - b[1]);
/** A bent line through straight pieces: each corner is a quarter circle of radius r, moved outwards by the offsets. */
function bend(o: Pt, d1: Pt, d2: Pt, off1: number, off2: number, r: number): Pt[] {
  // `o` is the middle of the crossing, the outer side of the first street is -d2, of the second +d1.
  const P = (a: number, b: number): Pt => [o[0] + d1[0] * a + d2[0] * b, o[1] + d1[1] * a + d2[1] * b], ca = off2 - r, cb = -off1 + r, l: Pt[] = []; for (let k = 0; k <= 12; k++) { const q = (k / 12) * (Math.PI / 2); l.push(P(ca + Math.sin(q) * r, cb - Math.cos(q) * r)); } return l;
}
const outward = (w: number, wall: number): number => Math.max(-0.5, Math.min(3.4, w / 2 - 1.25 - wall));
const dense = (l: Pt[], step = 0.8): Pt[] => { const o: Pt[] = [l[0]]; for (let k = 1; k < l.length; k++) { const n = Math.max(1, Math.round(dist(l[k - 1], l[k]) / step)); for (let i = 1; i <= n; i++) o.push([l[k - 1][0] + ((l[k][0] - l[k - 1][0]) * i) / n, l[k - 1][1] + ((l[k][1] - l[k - 1][1]) * i) / n]); } return o; };
const at = (n: Node): Pt => [VX[n[0]], HY[n[1]]];
/** The lines for a route: `stop` is where the truck halts, before it goes back into the yard if there is one. */
export function lines(call: Call, route: Node[], snow = 0): Lines {
  const pts: Node[] = [[0, -1], ...route], pos = (k: number): Pt => (k === 0 ? [START.x, START.y] : at(pts[k])), wid = (a: number, b: number): number => (a === 0 ? VW[0] : widthOf(partOf(pts[a], pts[b]))) - snow; const make = (wall: number, r: number, end: Pt): Pt[] => { const l: Pt[] = [[START.x, START.y - 14], [START.x, START.y]]; for (let k = 1; k < pts.length - 1; k++) { const a = pos(k - 1), b = pos(k), c = pos(k + 1), d1: Pt = [Math.sign(b[0] - a[0]), Math.sign(b[1] - a[1])], d2: Pt = [Math.sign(c[0] - b[0]), Math.sign(c[1] - b[1])]; if (d1[0] === d2[0] && d1[1] === d2[1]) continue; l.push(...bend(b, d1, d2, outward(wid(k - 1, k), wall), outward(wid(k, k + 1), wall), r)); } l.push(end); return l; };
  const last = pos(pts.length - 1), prev = pos(pts.length - 2), y = call.yard; let stop: Pt = last, ext: Node[] | null = null;
  if (!y) return { head: dense(make(1.45, 9, [last[0], last[1]])), tail: dense(make(0.75, 4, [last[0], last[1]])), back: null, stop };
  // On to the yard: along its street, past the gate, then the way out of the yard driven backwards.
  const g = gate(y, snow), dir = Math.sign(y.x - last[0]) || 1, S = HY[y.j], w = HW[y.j] - snow; void ext; void prev;
  const way = (wall: number, r: number): Pt[] => { const l = make(wall, r, last), d1: Pt = [Math.sign(last[0] - prev[0]), Math.sign(last[1] - prev[1])]; l.pop(); if (!d1[0]) l.push(...bend(last, d1, [dir, 0], outward(wid(pts.length - 2, pts.length - 1), wall), outward(w, wall), r)); return l; };
  const out = (wall: number, r: number, far: number): Pt[] => [[y.x - dir * outward(y.w, wall), g.y + y.side * (y.deep - 1.4)], ...bend([y.x, S], [0, -y.side], [dir, 0], outward(y.w, wall), outward(w, wall), r), [y.x + dir * far, S - y.side * outward(w, wall)]]; const oh = out(1.45, 9, 30), ot = out(0.75, 4, 30), sx = y.x + dir * 25; stop = [sx, S];
  const end = (l: Pt[], q: Pt[]): Pt[] => [...l, q[q.length - 1]]; return { head: dense(end(way(1.45, 9), oh)), tail: dense(end(way(0.75, 4), ot)), back: leave(y.x - dir * outward(y.w, 1.1), g.y + y.side * (y.deep - 1.6), y.side > 0 ? -Math.PI / 2 : Math.PI / 2, dense(oh), dense(ot)), stop };
}
/** Drives out of a yard in the head and keeps both tracks: backwards they are the way in. */
function leave(x: number, y: number, a: number, head: Pt[], tail: Pt[]): { head: Pt[]; tail: Pt[] } { const t: Truck = { x: x + Math.cos(a) * L2, y: y + Math.sin(a) * L2, a, b: a, v: 0, d: 0, e: 0 }, h = new Mark(), r = new Mark(), H: Pt[] = [[t.x, t.y]], R: Pt[] = [[x, y]]; for (let n = 0; n < 900 && h.left(head) > 2; n++) { const [u, w] = tailEnd(t); drive(t, { turn: aimHead(t, h.ahead(head, t.x, t.y, 3), 3, false), tail: aimTail(t, r.ahead(tail, u, w, 2.5), 0, false), gas: 0.4 }, { tail: 0, back: 0, bend: 0 }, [], 1 / 20); const q = tailEnd(t); if (dist(H[H.length - 1], [t.x, t.y]) > 0.6) H.push([t.x, t.y]); if (dist(R[R.length - 1], q) > 0.6) R.push(q); } return { head: H.reverse(), tail: R.reverse() }; }
/** Where one stands on a line, only ever going on. */
export class Mark { k = 0; ahead(l: Pt[], x: number, y: number, d: number): Pt { let m = 1e9, b = this.k; for (let i = this.k; i < Math.min(l.length, this.k + 30); i++) { const q = Math.hypot(l[i][0] - x, l[i][1] - y); if (q < m) { m = q; b = i; } } this.k = b; let s = 0; while (b < l.length - 1 && s < d) { s += dist(l[b], l[b + 1]); b++; } return l[b]; } /** Looks for the nearest place again, also behind. */ seek(l: Pt[], x: number, y: number): void { let m = 1e9; const a = Math.max(0, this.k - 40), z = Math.min(l.length, this.k + 8); for (let i = a; i < z; i++) { const q = Math.hypot(l[i][0] - x, l[i][1] - y); if (q < m) { m = q; this.k = i; } } } left(l: Pt[]): number { return (l.length - 1 - this.k) * 0.8; } }
const lim = (v: number, m: number): number => Math.max(-m, Math.min(m, v));
/** How the first driver turns to bring the hinge onto a point; `back` while going backwards. */
export const aimHead = (t: Truck, q: Pt, d: number, back: boolean): number => { const e = wrap(Math.atan2(q[1] - t.y, q[0] - t.x) - t.a - (back ? Math.PI : 0)); return lim(Math.atan((2 * L1 * Math.sin(e)) / d) / FRONT, 1) * (back ? -1 : 1); };
/** How the second one turns to bring the last wheels onto a point. */
export const aimTail = (t: Truck, q: Pt, level: number, back: boolean): number => { const [x, y] = tailEnd(t), e = wrap(Math.atan2(q[1] - y, q[0] - x) - t.b - (back ? Math.PI : 0)); return lim(e / TAIL[level], 1); };

/** A whole driver, for the check: follows its lines with late and shaky hands, backs up when it touches. */
export class Pilot {
  private h = new Mark(); private r = new Mark(); private back = false; private rest = 0; private again = 0; private nh = 0; private nt = 0; private t = 0; hits = 0;
  l: Lines; private noise: number; private level: number; private rnd: () => number; private tail: boolean; lazy = false; private past: Input[] = [];
  constructor(l: Lines, noise: number, level: number, rnd: () => number, tail = true) { this.l = l; this.noise = noise; this.level = level; this.rnd = rnd; this.tail = tail; }
  /** What both hands do now. `bump`: the truck has just touched something. */
  act(t: Truck, bump: string, dt: number): Input {
    this.t -= dt; if (this.t <= 0) { this.t = 0.6; this.nh = (this.rnd() - 0.5) * 2 * this.noise; this.nt = (this.rnd() - 0.5) * 2 * this.noise; }
    // Touched: the last moments once more, backwards, and then with more care.
    if (bump && this.again <= 0) { this.hits++; this.again = 1.6 + Math.min(3, this.hits * 0.5); this.noise *= 0.7; }
    if (this.again > 0) { this.again -= dt; if (this.again <= 0) { const l = this.back ? this.l.back! : this.l, [x, y] = tailEnd(t); this.h.seek(l.head, t.x, t.y); this.r.seek(l.tail, x, y); } const p = this.past.pop(); if (bump) this.past = []; if (this.hits % 3 === 0) { const l = this.back ? this.l.back! : this.l; return { turn: aimHead(t, l.head[Math.max(0, this.h.k - 7)], 5, !this.back), tail: aimTail(t, l.tail[Math.max(0, this.r.k - 7)], this.level, !this.back), gas: this.back ? 0.6 : -0.9 }; } return p ? { turn: p.turn, tail: p.tail, gas: this.back ? 0.7 : -1 } : { turn: 0, tail: 0, gas: this.back ? 0.5 : -0.6 }; }
    const i = this.go(t, dt); if (i.gas) this.past.push(i); if (this.past.length > 200) this.past.shift(); return i;
  }
  private go(t: Truck, dt: number): Input {
    if (this.rest > 0) { this.rest -= dt; return { turn: 0, tail: 0, gas: 0 }; }
    const l = this.back ? this.l.back! : this.l, [x, y] = tailEnd(t), alone = this.back && this.lazy, h = this.h.ahead(l.head, t.x, t.y, 3), q = this.r.ahead(l.tail, x, y, 2.5); if (!this.back && this.h.left(l.head) < 4) { if (this.l.back) { this.back = true; this.h = new Mark(); this.r = new Mark(); this.h.k = Math.max(0, 1); let m = 1e9; const s = this.l.back.tail; s.forEach((p, i) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < m && i < 40) { m = d; this.r.k = i; } }); this.rest = 0.8; } return { turn: 0, tail: 0, gas: 0 }; }
    if (this.back && this.r.left(l.tail) < 1.2) return { turn: 0, tail: 0, gas: 0 }; let near = 1; if (!this.back) { const far = l.head[Math.min(l.head.length - 1, this.h.k + 22)], now = Math.atan2(h[1] - t.y, h[0] - t.x), then = Math.atan2(far[1] - h[1], far[0] - h[0]); if (Math.abs(wrap(then - now)) > 0.25) near = 0.45; if (this.h.left(l.head) < 16) near = 0.4; }
    return { turn: lim(aimHead(t, h, 3, this.back) + (alone ? 0 : this.nh), 1), tail: this.tail ? lim(aimTail(t, q, this.level, this.back) + this.nt, 1) : 0, gas: this.back ? -1 : near };
  }
}
void L2;
