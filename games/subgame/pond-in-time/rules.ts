// The pond without a picture: who sits where, who hears whom, and how the calls fall into step by themselves.
export type Cell = [q: number, r: number];
/** 37 places in a honeycomb, from the middle outwards. The order is the order in which the leaves come up. */
export const CELLS: Cell[] = (() => { const l: Cell[] = []; for (let q = -3; q <= 3; q++) for (let r = -3; r <= 3; r++) if (Math.abs(q + r) <= 3) l.push([q, r]); const ang = ([q, r]: Cell): number => Math.atan2(r * 0.866, q + r / 2); return l.sort((a, b) => ring(a) - ring(b) || ang(a) - ang(b)); })();
function ring([q, r]: Cell): number { return Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r)); }
export const apart = (a: number, b: number): number => ring([CELLS[a][0] - CELLS[b][0], CELLS[a][1] - CELLS[b][1]]);
export const cellAt = (q: number, r: number): number => CELLS.findIndex((c) => c[0] === q && c[1] === r);
/** Two apart and not in one line: between them lies a gap, not a leaf. */
export const corner = (a: number, b: number): boolean => { const q = CELLS[a][0] - CELLS[b][0], r = CELLS[a][1] - CELLS[b][1]; return q !== 0 && r !== 0 && q + r !== 0; };
/** The stone bridge lies over the middle column. */
const side = (c: number): number => Math.sign(2 * CELLS[c][0] + CELLS[c][1]);
export const underBridge = (c: number): boolean => Math.abs(2 * CELLS[c][0] + CELLS[c][1]) <= 1;

export const VOICES = 12;
/** Seconds between two calls of each voice as it was hatched. */
export const BORN = [1.2, 1.22, 1.19, 1.35, 1.12, 1.21, 1.16, 1.3, 1.25, 1.09, 1.33, 1.2];
export const EVEN = 1.2;
export const PULL = [0.12, 0.18, 0.27, 0.38], REEDS = [40, 130, 300], FEED = [30, 80, 160, 280], SEATS = 10;
export const seatPrice = (n: number): number => 18 + 9 * n;

export interface Guest { parts: number; sizes: number[][]; need: number; leaves: number; tempo?: [number, number]; bridge?: boolean; heron?: boolean; rain?: boolean; frogs: number }
const g = (frogs: number, parts: number, sizes: number[][], need: number, leaves: number, more: Partial<Guest> = {}): Guest => ({ frogs, parts, sizes, need, leaves, ...more });
/** Fourteen evenings. `sizes`: how many frogs in each part, one list for each half of the pond. */
export const GUESTS: Guest[] = [g(2, 2, [[1, 1]], 17, 7), g(3, 2, [[2, 1]], 25, 7), g(3, 1, [[3]], 27, 7), g(3, 3, [[1, 1, 1]], 28, 10), g(4, 2, [[2, 2]], 38, 14), g(5, 2, [[3, 2]], 50, 19, { tempo: [0, 1.02] }), g(6, 1, [[6]], 60, 19), g(6, 2, [[3, 3]], 66, 24, { heron: true }), g(6, 3, [[2, 2, 2]], 76, 24), g(8, 2, [[2, 2], [2, 2]], 88, 37, { bridge: true }), g(7, 3, [[3, 3, 1]], 96, 37), g(9, 1, [[9]], 112, 37, { rain: true }), g(10, 2, [[5, 5]], 126, 37), g(10, 3, [[4, 3, 3]], 140, 37)];
export const STEADY = 20, PATIENCE = 100;

export interface Frog { voice: number; cell: number; at: number; period: number; calls: number; quiet: number; mute: boolean; flash: number; lead: number }
/** For so long a frog that was tapped keeps its own time and the others come to it. */
export const LEAD = 6;
const TAU = Math.PI * 2, wrap = (x: number): number => x - Math.round(x);
export class Pond {
  frogs: Frog[] = []; pull = PULL[0]; feed = 0; bridge = false; warm = 1; called: Frog[] = []; private rest = 0; time = 0;
  constructor(public rnd: () => number) {}
  add(voice: number, cell: number, period: number): Frog { const f: Frog = { voice, cell, at: this.rnd(), period, calls: 0, quiet: voice === 8 ? 1 : 0, mute: false, flash: 0, lead: 0 }; this.frogs.push(f); return f; }
  hears(a: number, b: number): 0 | 1 | 2 { const d = apart(a, b); if (d === 0 || d > 2 || (this.bridge && side(a) !== side(b))) return 0; return d as 1 | 2; }
  /** Real time in small even steps, whatever the picture does. */
  step(dt: number): void { this.called = []; this.rest += Math.min(dt, 0.25); while (this.rest >= 1 / 120) { this.rest -= 1 / 120; this.tick(1 / 120); } }
  private tick(dt: number): void {
    this.time += dt; const on = this.frogs.filter((f) => !f.mute && f.quiet <= 0), push = on.map((f) => { let s = 0, n = 0; for (const o of on) if (o !== f) { const h = this.hears(f.cell, o.cell); if (!h) continue; n++; s += Math.sin(TAU * (o.at - f.at)) * (h === 2 ? 1 : -1.3); } return n && f.lead <= 0 ? (s / n) * this.pull : 0; });
    on.forEach((f, i) => { f.at += dt * Math.max(0.05, 1 / (f.period * this.warm) + push[i]); if (f.at >= 1) { f.at -= 1; f.calls++; f.flash = 1; this.called.push(f); } }); for (const f of this.frogs) { if (f.quiet > 100) this.wake(f, on, dt); else if (f.quiet > 0) f.quiet -= dt; f.flash = Math.max(0, f.flash - dt * 2.4); f.lead = Math.max(0, f.lead - dt); }
  }
  /** Frightened frogs begin again after they have heard a neighbour for two beats, each in its own place of the round. */
  private wake(f: Frog, on: Frog[], dt: number): void { const o = on.find((q) => this.hears(q.cell, f.cell) && q.quiet <= 0); if (!o) return; f.quiet += dt; if (f.quiet > 1002.4) { f.quiet = 0; f.at = (o.at + (this.hears(o.cell, f.cell) === 1 ? 0.5 : 0)) % 1; } }
  /** A finger on a frog: it calls at once and leads for a while. All that sit cornerwise from it, and cornerwise from those, come with it. */
  nudge(f: Frog): void { const seen = [f]; for (const a of seen) for (const o of this.frogs) if (!seen.includes(o) && this.hears(a.cell, o.cell) === 2 && corner(a.cell, o.cell)) seen.push(o); f.at = 0; f.quiet = 0; f.lead = LEAD; f.calls++; f.flash = 1; this.called.push(f); for (const o of seen) if (o !== f && o.quiet < 100) o.at = (((o.at - wrap(o.at) * 0.85) % 1) + 1) % 1; }
  /** The two halves of the pond, or the whole. */
  halves(): Frog[][] { const l = this.frogs.filter((f) => !f.mute); return this.bridge ? [l.filter((f) => side(f.cell) < 0), l.filter((f) => side(f.cell) > 0)] : [l]; }
  /** All that hear each other, directly or through others. */
  groups(): Frog[][] { const left = new Set(this.frogs), out: Frog[][] = []; for (const f of this.frogs) { if (!left.delete(f)) continue; const g = [f]; for (const a of g) for (const o of left) if (this.hears(a.cell, o.cell)) { left.delete(o); g.push(o); } out.push(g); } return out; }
  /** How far each frog is from the place in the round where it should be, for a song in `parts` parts. */
  off(list: Frog[], parts: number): number[] { let x = 0, y = 0; for (const f of list) { x += Math.cos(TAU * parts * f.at); y += Math.sin(TAU * parts * f.at); } const mid = Math.atan2(y, x) / TAU; return list.map((f) => Math.abs(wrap(f.at * parts - mid)) / parts); }
  /** The sizes of the parts as they are heard now, in the order of the round. */
  heard(list: Frog[]): number[] { if (!list.length) return []; const s = list.map((f) => f.at).sort((a, b) => a - b), gaps = s.map((v, i) => ((s[(i + 1) % s.length] - v + 1) % 1 || (s.length === 1 ? 1 : 0))), cut = gaps.map((v, i) => (v > 0.15 ? i : -1)).filter((i) => i >= 0); if (!cut.length) return [s.length]; return cut.map((c, k) => (c - cut[(k + cut.length - 1) % cut.length] + s.length) % s.length || s.length); }
  loud(f: Frog): number { return 10 * (1 + 0.15 * this.feed) + (f.voice === 1 ? 2 : 0) + (this.frogs.some((o) => o !== f && o.voice === 7 && this.hears(o.cell, f.cell) === 1) ? 1 : 0); }
  judge(gst: Pick<Guest, 'parts' | 'sizes' | 'tempo'>): { volume: number; right: boolean; tempo: boolean; good: boolean[] } {
    const halves = this.halves(), good = new Map<Frog, boolean>(); let right = halves.length === gst.sizes.length; halves.forEach((l, i) => { const o = this.off(l, gst.parts); l.forEach((f, k) => good.set(f, o[k] < 0.075 && f.quiet <= 0)); const want = gst.sizes[i]; if (!want || !same(this.heard(l), want) || o.some((v) => v >= 0.075)) right = false; }); const flags = this.frogs.map((f) => good.get(f) ?? false), beat = this.frogs.reduce((s, f) => s + f.period * this.warm, 0) / Math.max(1, this.frogs.length); const volume = this.frogs.reduce((s, f, i) => s + (flags[i] ? this.loud(f) : 3), 0);
    return { volume: Math.round(volume), right, tempo: !gst.tempo || (beat >= gst.tempo[0] && beat <= gst.tempo[1]), good: flags };
  }
  get beat(): number { return this.frogs.reduce((s, f) => s + f.period * this.warm, 0) / Math.max(1, this.frogs.length); }
}
/** The same round, whichever part comes first. */
export function same(a: number[], b: number[]): boolean { return a.length === b.length && b.some((_, k) => a.every((v, i) => v === b[(i + k) % b.length])); }
export const earned = (volume: number, done: boolean): number => Math.round(volume * 0.9) + (done ? 12 : 0);
export const awayPay = (hours: number, volume: number): number => Math.floor(Math.min(8, Math.max(0, hours)) * (4 + volume / 20));

/** One way to sit for each evening, as [q, r]. */
export const SEATING: Cell[][] = [
  [[0, 0], [1, 0]], [[-1, 0], [0, 0], [1, 0]], [[1, 0], [-1, 1], [0, -1]], [[0, 0], [1, 0], [0, 1]], [[-1, 0], [0, 0], [1, 0], [2, 0]], [[-2, 0], [-1, 0], [0, 0], [1, 0], [2, 0]], [[0, 0], [2, 0], [0, 2], [-2, 2], [-2, 0], [0, -2]], [[0, 0]], [[-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [-1, 2]],
  [[1, -3], [1, -2], [1, -1], [1, 0], [-1, 3], [-1, 2], [-1, 1], [-1, 0]].map((c, i): Cell => (i < 4 ? [[3, -3], [3, -2], [3, -1], [3, 0]] as Cell[] : [[-3, 0], [-3, 1], [-3, 2], [-3, 3]] as Cell[])[i % 4]), [[0, 0], [1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]], [[0, 0], [2, 0], [0, 2], [-2, 2], [-2, 0], [0, -2], [2, -2], [3, -3 + 2], [-3, 1]].map((c): Cell => [c[0], c[1]]), [[0, 0]], [[-1, -1], [0, -1], [1, -1], [2, -1], [-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [-1, 2]],
];
/** Ten along the outer edge: every third neighbour is already too far to hear. */
SEATING[12] = Array.from({ length: 10 }, (_, i) => CELLS[19 + i]);
SEATING[7] = Array.from({ length: 6 }, (_, i) => CELLS[7 + i]);
/** Nine that all keep one leaf between them. */
SEATING[11] = [[-3, 0], [-1, 0], [1, 0], [3, 0], [-3, 2], [-1, 2], [1, 2], [-1, -2], [1, -2]];

/** Scores to guess from ripples: parts and sizes, one list for each separate group. */
const one = (parts: number, ...sizes: number[]): { parts: number[]; sizes: number[][] } => ({ parts: [parts], sizes: [sizes] });
const two = (a: [number, number[]], b: [number, number[]]): { parts: number[]; sizes: number[][] } => ({ parts: [a[0], b[0]], sizes: [a[1], b[1]] });
export const SCORES: { parts: number[]; sizes: number[][] }[] = [one(2, 1, 1), one(2, 2, 1), one(2, 2, 2), one(2, 3, 2), one(1, 3), one(1, 4), one(1, 6), one(1, 9), one(3, 1, 1, 1), one(3, 2, 2, 2), one(3, 3, 2, 1), one(3, 3, 3, 1), one(2, 3, 3), one(2, 4, 3), one(2, 4, 4), one(2, 5, 5), two([2, [2, 1]], [1, [2]]), two([3, [1, 1, 1]], [2, [2, 1]]), two([3, [1, 1, 1]], [3, [1, 1, 1]]), two([3, [1, 1, 1]], [1, [2]])];
/** Two songs are alike when every group of one has its twin in the other; a round may also run the other way. */
export function alike(a: number[][], b: number[][]): boolean { if (a.length !== b.length) return false; const left = [...a]; return b.every((w) => { const i = left.findIndex((v) => same(v, w) || same([...v].reverse(), w)); if (i < 0) return false; left.splice(i, 1); return true; }); }
