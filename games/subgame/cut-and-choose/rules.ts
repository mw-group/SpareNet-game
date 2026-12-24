// You Cut, I Choose, the rules: a cake with things on it, straight cuts, what a piece is worth to whom, how guests choose, cut, learn. No pictures here.
// Lengths are points of the screen, the middle of the cake is 0, 0 and y grows upward.

/** 0 strawberry, 1 chocolate, 2 cream rose, 3 walnut, 4 sugar star. */
export const KINDS = 5, REACH = 39, HOUSE = 66;
export interface Bit { k: number; x: number; y: number; house?: boolean }
export type Shape = 'round' | 'square' | 'ring' | 'roll';
export interface Cake { shape: Shape; bits: Bit[]; /** How much thicker the cake is on one side, 0 to 1, and in which direction. */ slant: number; to: number }
/** A straight cut: the points with x cos a + y sin a > d lie on its bright side. `of` is the piece that it divides. */
export interface Cut { a: number; d: number; of: number; /** Of the lace knife: how far the middle of the cut swings out. */ bow?: number }
/** What the parts of a whole cake are worth to somebody: each kind per thing, and how many of the 100 the plain cake is. */
export interface Taste { w: number[]; plain: number }

export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function inside(shape: Shape, x: number, y: number, pad = 0): boolean {
  if (shape === 'square') return Math.abs(x) <= 246 - pad && Math.abs(y) <= 246 - pad;
  if (shape === 'roll') return Math.abs(x) <= 296 - pad && Math.abs(y) <= 196 - pad;
  const r = Math.hypot(x, y); return r <= (shape === 'ring' ? 288 : 274) - pad && (shape === 'round' || r >= 92 + pad);
}
/** Points that stand for the plain cake, each with its weight. */
const nets = new Map<string, [number, number, number][]>();
export function net(c: Cake): [number, number, number][] {
  const key = `${c.shape}${c.slant}${c.to}`; let n = nets.get(key); if (n) return n; n = [];
  for (let x = -288; x <= 288; x += 32) for (let y = -288; y <= 288; y += 32) if (inside(c.shape, x, y)) n.push([x, y, 1 + c.slant * Math.max(-1, Math.min(1, (x * Math.cos(c.to) + y * Math.sin(c.to)) / 200))]);
  nets.set(key, n); return n;
}
/** How far a point lies on the bright side of a cut. */
export const over = (c: Cut, x: number, y: number): number => { const co = Math.cos(c.a), si = Math.sin(c.a), t = y * co - x * si; return x * co + y * si - c.d - (c.bow ? c.bow * (1 - (t / 290) ** 2) : 0); };
export const on = (c: Cut, x: number, y: number): boolean => over(c, x, y) > 0;
/** Which piece a point belongs to: the first cut makes 0 and 1, every later one splits a piece and calls its bright side by the next number. */
export function piece(cuts: Cut[], x: number, y: number): number { let p = 0; cuts.forEach((c, i) => { if (p === c.of && on(c, x, y)) p = i + 1; }); return p; }

/** Where everything lies after the cuts: the piece of each bit, and the part of the plain cake in each piece. */
interface Split { of: number[]; plain: number[]; points: number[] }
export function split(c: Cake, cuts: Cut[]): Split {
  const n = cuts.length, co = cuts.map((q) => Math.cos(q.a)), si = cuts.map((q) => Math.sin(q.a)), find = (x: number, y: number): number => { let p = 0; for (let i = 0; i < n; i++) if (p === cuts[i].of && (cuts[i].bow ? on(cuts[i], x, y) : x * co[i] + y * si[i] > cuts[i].d)) p = i + 1; return p; };
  const plain = new Array<number>(n + 1).fill(0), points = new Array<number>(n + 1).fill(0); let area = 0; for (const [x, y, w] of net(c)) { const p = find(x, y); area += w; plain[p] += w; points[p]++; }
  return { of: c.bits.map((b) => find(b.x, b.y)), plain: plain.map((v) => v / area), points: points };
}
/** What each piece is worth for one taste: adds up to 100. */
export function value(c: Cake, s: Split, t: Taste): number[] { const v = new Array<number>(s.plain.length).fill(0); let all = 0; c.bits.forEach((b, i) => { const w = t.w[b.k] * (b.house ? 3 : 1); all += w; v[s.of[i]] += w; }); const top = all > 0 ? 100 - t.plain : 0; return v.map((q, i) => (all > 0 ? q / all * top : 0) + s.plain[i] * (100 - top)); }
export const worth = (c: Cake, cuts: Cut[], t: Taste): number[] => value(c, split(c, cuts), t);
/** Goes over a net of straight lines and tells for each what its bright side is worth to everybody; the dark side has the rest of 100. */
export function scan(c: Cake, tastes: Taste[], angles: number, step: number, fn: (q: Cut, bright: number[]) => void): void {
  const all = tastes.map((t) => c.bits.reduce((a, b) => a + t.w[b.k] * (b.house ? 3 : 1), 0)), pts = net(c), area = pts.reduce((a, q) => a + q[2], 0);
  for (let i = 0; i < angles; i++) {
    const a = i / angles * Math.PI, co = Math.cos(a), si = Math.sin(a), bp = c.bits.map((b) => b.x * co + b.y * si), pp = pts.map((q) => q[0] * co + q[1] * si);
    for (let d = -198; d <= 198; d += step) {
      let part = 0, n = 0; for (let k = 0; k < pp.length; k++) if (pp[k] > d) { part += pts[k][2]; n++; } if (n < THIN || pp.length - n < THIN || c.bits.some((b, k) => b.house && Math.abs(bp[k] - d) < HOUSE - 8)) continue;
      fn({ a: a, d: d, of: 0 }, tastes.map((t, j) => { let v = 0; c.bits.forEach((b, k) => { if (bp[k] > d) v += t.w[b.k] * (b.house ? 3 : 1); }); const top = all[j] > 0 ? 100 - t.plain : 0; return (all[j] > 0 ? v / all[j] * top : 0) + part / area * (100 - top); }));
    }
  }
}
export function counts(c: Cake, cuts: Cut[]): number[][] { const o = Array.from({ length: cuts.length + 1 }, () => new Array<number>(KINDS).fill(0)); for (const b of c.bits) o[piece(cuts, b.x, b.y)][b.k] += b.house ? 3 : 1; return o; }
/** The chocolate house cannot be cut. */
export const blocked = (c: Cake, q: Cut, cuts: Cut[] = []): boolean => c.bits.some((b) => b.house && piece(cuts, b.x, b.y) === q.of && Math.abs(over(q, b.x, b.y)) < HOUSE - 8);
/** A cut that leaves crumbs only does not count. */
const THIN = 6;
export const thin = (c: Cake, cuts: Cut[]): boolean => split(c, cuts).points.some((q) => q < THIN);

/** Who takes which piece: everybody in turn takes what is worth most to them; the last one gets what is left. */
export function share(values: number[][]): number[] { const left = new Set(values[0].map((_, i) => i)), out: number[] = []; for (const v of values) { let b = -1; for (const i of left) if (b < 0 || v[i] > v[b] + 1e-9) b = i; out.push(b); left.delete(b); } return out; }

/** The best that a cutter can keep who knows what everybody likes. `others` in the order in which they choose; the cutter comes last. */
export function bestCuts(c: Cake, me: Taste, others: Taste[], rnd = dice(5), tries = 1200): { cuts: Cut[]; keep: number } {
  let best: { cuts: Cut[]; keep: number } = { cuts: [{ a: 0, d: 0, of: 0 }], keep: -1 };
  if (others.length === 1) { scan(c, [me, others[0]], 36, 18, (q, [m, o]) => { const keep = o > 50 ? 100 - m : m; if (keep > best.keep && Math.abs(o - 50) > 0.5) best = { cuts: [q], keep: keep }; }); return best; }
  const look = (cuts: Cut[]): void => { const s = split(c, cuts); if (s.points.some((q) => q < THIN) || cuts.some((q) => blocked(c, q, cuts.slice(0, cuts.indexOf(q))))) return; const v = value(c, s, me), got = share([...others.map((o) => value(c, s, o)), v]), keep = v[got[got.length - 1]]; if (keep > best.keep) best = { cuts: cuts, keep: keep }; };
  const some = (of: number): Cut => ({ a: rnd() * Math.PI * 2, d: (rnd() - 0.5) * 360, of: of });
  for (let i = 0; i < tries; i++) { const cuts = [some(0), some(0)]; if (others.length > 2) cuts.push(some(1)); look(cuts); }
  // A little around the best one
  for (let i = 0; i < tries / 4; i++) look(best.cuts.map((q) => ({ a: q.a + (rnd() - 0.5) * 0.3, d: q.d + (rnd() - 0.5) * 40, of: q.of })));
  return best;
}
/** Cuts so that all pieces are worth the same to oneself. */
export function evenCuts(c: Cake, me: Taste, people: number, rnd = dice(9)): Cut[] {
  let best: Cut[] = [{ a: 0, d: 0, of: 0 }], low = 1e9;
  if (people === 2) { scan(c, [me], 12, 18, (q, [m]) => { const s = Math.abs(m - 50); if (s < low) { low = s; best = [q]; } }); return best; }
  for (let i = 0; i < 900; i++) { const cuts: Cut[] = [{ a: rnd() * 6.28, d: (rnd() - 0.5) * 200, of: 0 }, { a: rnd() * 6.28, d: (rnd() - 0.5) * 300, of: 0 }]; if (people > 3) cuts.push({ a: rnd() * 6.28, d: (rnd() - 0.5) * 300, of: 1 }); const p = split(c, cuts), v = value(c, p, me), s = Math.max(...v) - Math.min(...v); if (s < low && !p.points.some((q) => q < THIN)) { low = s; best = cuts; } }
  return best;
}
/** How a guest cuts: likes to keep much, and guesses what the others will take from what they are believed to like. */
export function guestCuts(c: Cake, own: Taste, believed: Taste[], sure = 9): Cut[] {
  if (believed.length > 1) return bestCuts(c, own, believed, dice(31), 500).cuts;
  let best: Cut = { a: 0, d: 0, of: 0 }, top = -1; scan(c, [own, believed[0]], 24, 22, (q, [m, o]) => { const p = 1 / (1 + Math.exp((o - 50) * 2 / sure)), keep = p * m + (1 - p) * (100 - m); if (keep > top + 1e-9) { top = keep; best = q; } });
  return [best];
}
/** What a guest believes about somebody after seeing which piece was taken. `quick` 0 to 1. */
export function learn(t: Taste, c: Cake, cuts: Cut[], took: number, left: number[], quick: number): Taste {
  if (quick <= 0 || !left.length) return t; const n = counts(c, cuts), w = t.w.map((v, k) => { const d = n[took][k] - Math.max(...left.map((l) => n[l][k])); return Math.max(0.3, v * Math.exp(quick * 0.35 * Math.max(-3, Math.min(3, d)))); });
  return { w: w, plain: t.plain };
}
/** In which order a piece is eaten: what is liked best comes first, what is worth nothing stays at the rim. */
export function eating(c: Cake, cuts: Cut[], p: number, t: Taste): { eat: number[]; leave: number[] } { const all = c.bits.map((_, i) => i).filter((i) => piece(cuts, c.bits[i].x, c.bits[i].y) === p).sort((a, b) => t.w[c.bits[b].k] - t.w[c.bits[a].k] || a - b); return { eat: all.filter((i) => t.w[c.bits[i].k] > 0), leave: all.filter((i) => t.w[c.bits[i].k] <= 0) }; }

export interface Order { shape?: Shape; kinds: number[]; count: number; slant?: number; house?: boolean }
export function bake(o: Order, seed: number): Cake {
  const r = dice(seed), shape = o.shape ?? 'round', bits: Bit[] = [], n = o.count, take: number[] = [];
  if (o.house) bits.push({ k: 1, x: (r() - 0.5) * 220, y: (r() - 0.5) * 220, house: true });
  // Every kind at least twice, the rest by chance
  for (const k of o.kinds) take.push(k, k); while (take.length < n) take.push(o.kinds[Math.floor(r() * o.kinds.length)]);
  for (const k of take.slice(0, n)) for (let i = 0; i < 400; i++) { const x = (r() - 0.5) * 580, y = (r() - 0.5) * 580, near = i > 250 ? 66 : 76; if (inside(shape, x, y, 42) && bits.every((b) => Math.hypot(b.x - x, b.y - y) > (b.house ? near + 34 : near))) { bits.push({ k: k, x: x, y: y }); break; } }
  return { shape: shape, bits: bits, slant: o.slant ?? 0, to: r() * Math.PI * 2 };
}
