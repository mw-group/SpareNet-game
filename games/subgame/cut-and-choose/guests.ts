// You Cut, I Choose, the fifteen guests: what they like, how they behave, which cakes they get.
import { bake, bestCuts, dice, evenCuts, guestCuts, scan, share, worth, type Cake, type Cut, type Order, type Shape, type Taste } from './rules';

export interface Guest {
  /** One taste for every person who comes along. */
  w: number[][]; plain?: number; cakes: number;
  /** The player cuts every cake. */
  always?: boolean;
  /** How quickly the guest learns what the player likes, 0 to 1; `knows`: from the first cake on. */
  quick: number; knows?: boolean;
  /** How many clues while eating; `hide` 1: takes the lesser piece now and then, 2: makes faces that are not true. */
  clues: number; hide?: number;
  /** Changes the favourite after two cakes. */
  moody?: boolean; exact?: boolean;
  shapes?: Shape[]; slant?: number; house?: boolean; count?: number; kinds: number[];
  /** What part of the way from cutting evenly to knowing everything is enough. */
  need: number;
}
const K4 = [0, 1, 2, 3], K5 = [0, 1, 2, 3, 4];
export const GUESTS: Guest[] = [
  { w: [[9, 1, 2, 0, 0]], cakes: 4, always: true, quick: 0, clues: 2, kinds: [0, 3], count: 10, need: 0.35 },
  { w: [[1, 8, 2, 3, 0]], cakes: 4, always: true, quick: 0, clues: 2, kinds: [0, 1, 3], count: 12, need: 0.33 },
  { w: [[3, 1, 8, 1, 0]], cakes: 6, quick: 0, clues: 1, kinds: K4, need: 0.36 },
  { w: [[1, 2, 0, 9, 0]], cakes: 6, quick: 0, clues: 1, kinds: K4, exact: true, need: 0.40 },
  { w: [[7, 1, 2, 2, 0], [1, 7, 2, 2, 0]], cakes: 6, quick: 0.3, clues: 1, kinds: K4, need: 0.26 },
  { w: [[4, 0, 5, 0, 0]], cakes: 6, quick: 0.3, clues: 2, kinds: K4, need: 0.36 },
  { w: [[7, 5, 1, 1, 0]], plain: 34, cakes: 6, quick: 0.35, clues: 1, kinds: K4, slant: 0.6, need: 0.18 },
  { w: [[6, 1, 6, 1, 0]], cakes: 6, quick: 0.4, clues: 2, kinds: K4, moody: true, need: 0.18 },
  { w: [[6, 5, 1, 1, 2]], cakes: 6, quick: 0.45, clues: 1, kinds: K5, need: 0.17 },
  { w: [[5, 5, 1, 1, 6]], cakes: 6, quick: 0.5, clues: 1, hide: 1, kinds: K5, need: 0.15 },
  { w: [[1, 3, 3, 2, 9]], cakes: 6, quick: 0.55, clues: 1, hide: 2, kinds: K5, need: 0.18 },
  { w: [[5, 5, 5, 1, 5]], cakes: 6, quick: 0.6, clues: 1, kinds: K5, house: true, count: 12, need: 0.18 },
  { w: [[6, 2, 2, 1, 1], [2, 6, 2, 1, 1], [1, 2, 6, 2, 1]], cakes: 8, quick: 0.6, clues: 1, kinds: K5, count: 16, need: 0.10 },
  { w: [[3, 4, 6, 3, 3]], cakes: 6, quick: 1, clues: 1, kinds: K5, shapes: ['round', 'square'], need: 0.30 },
  { w: [[6, 5, 5, 1, 4]], cakes: 9, quick: 1, knows: true, clues: 1, kinds: K5, shapes: ['round', 'square', 'ring', 'roll'], slant: 0.4, need: 0.28 },
];
/** What the player likes against guests; the sugar star counts from the ninth guest on. */
export const MINE: Taste = { w: [2, 3, 1, 8, 3], plain: 10 };
export const plainOf = (g: Guest): number => g.plain ?? 10;
/** The taste of a person at the cake with this number. */
export function taste(g: Guest, who: number, cake: number): Taste { let w = g.w[who]; if (g.moody) { const turn = Math.floor(cake / 2); w = turn === 1 ? [w[1], w[0], w[1], w[2]] : turn === 2 ? [w[0], w[2], w[1], w[1]] : w; w = [...w, 0].slice(0, 5); } return { w: w, plain: plainOf(g) }; }
export const mine = (g: Guest): Taste => ({ w: MINE.w, plain: plainOf(g) });
/** Whether the player cuts this cake. At a table of three or four everybody cuts in turn. */
export const cutter = (g: Guest, cake: number): number => g.always ? 0 : cake % (g.w.length + 1);

/** In which order the people of a table choose: from the one beside the cutter on, the cutter last. 0 is the player. */
export const order = (people: number, cut: number): number[] => Array.from({ length: people }, (_, i) => (cut + 1 + i) % people);
/** Who gets which piece, by seat. `likes` for every seat, 0 is the player. */
export function serve(c: Cake, cuts: Cut[], likes: Taste[], cut: number): number[] { const o = order(likes.length, cut), got = share(o.map((s) => worth(c, cuts, likes[s]))), out: number[] = []; o.forEach((s, i) => { out[s] = got[i]; }); return out; }
/** The others at the table as a guest who cuts sees them, in the order in which they choose. */
export const seen = (all: Taste[], believed: Taste, cut: number): Taste[] => order(all.length + 1, cut).slice(0, -1).map((s) => s ? all[s - 1] : believed);
export interface Table { cakes: Cake[]; /** Points that cutting evenly brings, and knowing everything, for every cake. */ low: number[]; high: number[]; goal: number }
export const even = (g: Guest): Taste => ({ w: [1, 1, 1, 1, g.kinds.includes(4) ? 1 : 0], plain: plainOf(g) });
/** Bakes the cakes of a visit, always the same for a guest and a visit, and works out what is enough. */
export function lay(n: number, visit: number, g = GUESTS[n], shape?: Shape): Table {
  const cakes: Cake[] = [], low: number[] = [], high: number[] = [], people = g.w.length + 1, times = people === 2 ? 1 : people === 3 ? 1.5 : 2, me = mine(g);
  for (let i = 0; i < g.cakes; i++) {
    const order: Order = { shape: shape ?? g.shapes?.[i % g.shapes.length], kinds: g.kinds, count: g.count ?? 14, slant: g.slant && (n !== 14 || i % 3 === 2) ? g.slant : 0, house: g.house }, all = g.w.map((_, w) => taste(g, w, i));
    for (let k = 0; k < 40; k++) {
      const c = bake(order, 1 + n * 977 + visit * 7919 + i * 101 + k * 13), who = cutter(g, i); let lo: number, hi: number;
      if (g.exact) { lo = 0; hi = 1; if (who === 0 && close(c, all[0]) > 1.6) continue; }
      else if (who === 0) { const q = evenCuts(c, me, people); lo = worth(c, q, me)[serve(c, q, [me, ...all], 0)[0]] * times; hi = bestCuts(c, me, all, dice(5 + i), 900).keep * times; if (hi - lo < (people === 2 ? 9 : 5) && k < 39) continue; }
      else { const cut = guestCuts(c, all[who - 1], seen(all, g.knows ? me : even(g), who)); lo = hi = worth(c, cut, me)[serve(c, cut, [me, ...all], who)[0]] * times; }
      cakes.push(c); low.push(lo); high.push(hi); break;
    }
  }
  const a = low.reduce((q, v) => q + v, 0) / low.length, b = high.reduce((q, v) => q + v, 0) / high.length; return { cakes: cakes, low: low, high: high, goal: g.exact ? g.need * 100 : Math.round((a + (b - a) * g.need) * 10) / 10 };
}
function close(c: Cake, t: Taste): number { let m = 99; scan(c, [t], 24, 18, (_, [v]) => { m = Math.min(m, Math.abs(v - 50) * 2); }); return m; }
/** The carpenter: how even a cut is in his eyes, 0 to 100. */
export const accuracy = (c: Cake, cuts: Cut[], t: Taste): number => { const v = worth(c, cuts, t); return Math.max(0, 1 - Math.abs(v[0] - v[1]) / 12) * 100; };

/** What was seen of somebody at one cake: things in the piece that was taken, in the others on average, the kind eaten first, the kind left at the rim (-1: none seen). */
export interface Note { took: number[]; left: number[]; first: number; /** Eaten next, seen with the long fork. */ second?: number; rim: number; page: number }
/** What the notebook makes of it: among many possible tastes those that fit count more. */
export function guess(notes: Note[], plain: number, seed = 3): Taste {
  const r = dice(seed), sum = [0, 0, 0, 0, 0]; let all = 0;
  for (let i = 0; i < 260; i++) { const w = sum.map(() => Math.floor(r() * 10)), v = (n: number[]): number => n.reduce((a, b, k) => a + b * w[k], 0); let e = 0; for (const q of notes) { if (v(q.took) < v(q.left)) e++; if (q.first >= 0) q.took.forEach((n, k) => { if (n && w[k] > w[q.first]) e += 1.2; }); if (q.second !== undefined) q.took.forEach((n, k) => { if (n && k !== q.first && w[k] > w[q.second!]) e += 1.2; }); if (q.rim >= 0 && w[q.rim] > 0) e += 1.5; } const p = Math.exp(-1.6 * e); all += p; w.forEach((q, k) => { sum[k] += q * p; }); }
  return { w: sum.map((v) => v / all), plain: plain };
}
/** Two guests who know each other come together, once grandmother has been here. */
export const pair = (a: number, b: number): Guest => ({ w: [GUESTS[a].w[0], GUESTS[b].w[0]], cakes: 6, quick: 0.6, clues: 1, kinds: K5, need: 0.42 });
