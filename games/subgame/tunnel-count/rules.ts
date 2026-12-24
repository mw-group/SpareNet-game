// The whole railway in numbers: lines, stretches, tunnels, what a miss costs, what tickets buy.
// Nothing here draws, sounds or knows about frames; check-line.mjs plays it with invented passengers.

/** What disturbs on a line or in a stretch. */
export type Noise = 'wheels' | 'mill' | 'rain' | 'frogs' | 'clocks' | 'wind' | 'echo';
export interface Tunnel {
  /** Beats in the dark. */
  n: number;
  /** Two lamps at the mouth: tap every other beat. `may` leaves it to the player. */
  lamps?: 'must' | 'may';
  /** The speed of the last four beats before the mouth, and of everything after. */
  bpm?: number;
  /** A speed heard for only two beats, before the real one. */
  feint?: number;
}
export interface Stretch { line: number; tunnels: Tunnel[]; /** Beats of light between two tunnels. */ light: number; noise: Noise[]; /** No lamp in the third tunnel. */ dark?: boolean; /** The song goes out on the way into the station. */ hush?: boolean }

export const BPM = [96, 104, 112, 118, 124, 132];
export const GATE = [0, 10, 21, 33, 46, 60];
export const LEAD_IN = 16, OUT = 8, LINES = 6, STOPS = 5;
/** Beats in a bar of the line's song. */
export const BAR = [4, 4, 4, 3, 4, 4];

const N: number[][] = [
  [6, 8, 8], [8, 8, 10], [8, 10, 12], [10, 12, 12], [10, 12, 16],
  [10, 12, 12], [12, 12, 16], [12, 16, 16], [14, 16, 16], [16, 16, 20],
  [16, 20, 20], [20, 20, 24], [20, 24, 24], [22, 24, 26], [24, 26, 28],
  [24, 28, 28], [28, 28, 32], [28, 32, 32], [30, 32, 36], [32, 36, 38],
  [34, 38, 38], [38, 38, 44], [38, 44, 44], [40, 44, 46], [44, 46, 50],
  [46, 48, 52], [48, 56, 56], [52, 56, 64], [56, 64, 70], [64, 70, 84],
];
const MORE: Record<number, Partial<Stretch>> = {
  10: { noise: ['wheels'] }, 11: { noise: ['wheels', 'mill'] }, 12: { noise: ['wheels', 'rain'] }, 13: { noise: ['wheels', 'rain', 'frogs'] }, 14: { noise: ['wheels', 'rain'] },
  16: { noise: ['clocks'] }, 17: { light: 4 }, 18: { light: 4 }, 19: { light: 4, noise: ['clocks'] },
  20: { noise: ['wind'] }, 21: { noise: ['wind'] }, 22: { noise: ['wind'] }, 23: { noise: ['wind'] }, 24: { noise: ['wind'] },
  25: { noise: ['echo'] }, 26: { noise: ['echo'] }, 27: { noise: ['echo'], dark: true }, 28: { noise: ['echo'], hush: true }, 29: { noise: ['echo'] },
};
const LAMPS: Record<string, 'must' | 'may'> = { '6.1': 'must', '7.2': 'must', '8.1': 'must', '8.2': 'must', '9.2': 'must', '22.1': 'may', '24.2': 'may', '26.2': 'may', '28.1': 'may' };
const SPEED: Record<string, [number, number?]> = {
  '20.0': [116], '20.2': [124], '21.0': [130], '21.2': [124], '22.0': [116], '22.1': [130], '23.0': [116, 130], '23.2': [130, 116], '24.0': [116], '24.1': [130], '24.2': [124],
};
export const STRETCHES: Stretch[] = N.map((n, i) => ({
  line: Math.floor(i / 5), light: 8, noise: [], ...MORE[i],
  tunnels: n.map((beats, t) => ({ n: beats, ...(LAMPS[`${i}.${t}`] ? { lamps: LAMPS[`${i}.${t}`] } : {}), ...(SPEED[`${i}.${t}`] ? { bpm: SPEED[`${i}.${t}`][0], ...(SPEED[`${i}.${t}`][1] ? { feint: SPEED[`${i}.${t}`][1] } : {}) } : {}) })),
}));

// ───────── The way of one stretch, in beats ─────────

export interface Mouth extends Tunnel { /** The last beat before the dark: beats start+1 … start+n are silent, start+n+1 has the song again. */ start: number }
/** From this beat on the train runs at this speed. */
export interface Pace { beat: number; bpm: number }
export interface Way { mouths: Mouth[]; paces: Pace[]; end: number }
export function wayOf(s: Stretch): Way {
  const paces: Pace[] = [{ beat: 0, bpm: BPM[s.line] }], mouths: Mouth[] = []; let b = LEAD_IN - 1;
  s.tunnels.forEach((t, i) => {
    if (i) b += s.light;
    if (t.feint) paces.push({ beat: b - 3, bpm: t.feint }, { beat: b - 1, bpm: t.bpm! }); else if (t.bpm && t.bpm !== paces[paces.length - 1].bpm) paces.push({ beat: b - 3, bpm: t.bpm });
    mouths.push({ ...t, start: b }); b += t.n;
  });
  return { mouths, paces, end: b + OUT };
}
/** Seconds from beat 0 to beat `b`, and back. */
export function secondsAt(p: Pace[], b: number): number { let s = 0; for (let i = 0; i < p.length; i++) { const to = p[i + 1]?.beat ?? Infinity; if (b <= to || i === p.length - 1) return s + ((b - p[i].beat) * 60) / p[i].bpm; s += ((to - p[i].beat) * 60) / p[i].bpm; } return s; }
export function beatAt(p: Pace[], sec: number): number { let s = 0; for (let i = 0; i < p.length; i++) { const next = i + 1 < p.length ? s + ((p[i + 1].beat - p[i].beat) * 60) / p[i].bpm : Infinity; if (sec <= next) return p[i].beat + ((sec - s) * p[i].bpm) / 60; s = next; } return 0; }
export const paceAt = (p: Pace[], b: number): number => { let v = p[0].bpm; for (const q of p) if (q.beat <= b + 1e-6) v = q.bpm; return v; };

// ───────── Counting in the dark ─────────

export type Fault = 'short' | 'over' | 'few' | null;
export interface Verdict { /** Milliseconds, minus is early. */ ms: number; fault: Fault; extra: number; cost: number; half: boolean }
/** One tunnel: the nth tap belongs to the nth beat, never to the nearest. */
export class Dark {
  extra = 0; count = 0; step: number; idx: number | null = null; err = 0;
  /** Deviation in ms at every tap, by beat. */
  trail: [number, number][] = [];
  private last = -9; private prev = 0; private heard = 0; private taps = 0;
  constructor(readonly n: number, readonly beatMs: number, readonly lamps?: 'must' | 'may') { this.step = lamps === 'must' ? 2 : 1; }
  /** `x`: 1 is the first silent beat. */
  tap(x: number): 'ok' | 'extra' {
    const gap = x - this.last;
    if (gap < (this.step === 2 ? 1.4 : 0.5)) { this.extra++; return 'extra'; }
    if (this.idx === null) this.idx = Math.max(this.count ? this.heard + 1 : 1, Math.round(x));
    else { if (this.lamps === 'may' && this.taps === 1 && gap > 1.5) this.step = 2; this.idx += this.step; }
    this.prev = this.err; this.err = (x - this.idx) * this.beatMs; this.last = x; this.count++; this.taps++; this.trail.push([this.idx, Math.round(this.err)]); return 'ok';
  }
  /** The true sound of beat `k` was let in: it counts as tapped, and counting begins anew from it. */
  hear(k: number): void { this.idx = null; this.heard = k; this.count++; this.err = 0; this.last = k - (this.step === 2 ? 1 : 0.4); }
  /** Called a moment after the song is back. */
  end(): Verdict {
    const back = this.n + 1, want = Math.floor(this.n / this.step), i = this.idx; let ms = this.err, fault: Fault = null;
    if (this.count < want * 0.7) fault = 'few';
    else if (i === null) ms = 0;
    else if (i > back) fault = 'over';
    else if (i < back - this.step && this.err < this.beatMs * 0.3) fault = 'short';
    else if (i === back && this.err > 60 && Math.abs(this.prev) > Math.abs(this.err)) ms = this.prev;
    ms = Math.round(ms); const cost = priceOf(fault ? 999 : ms);
    return { ms, fault, extra: this.extra, cost: cost + this.extra * 5, half: this.step === 2 };
  }
}
export function priceOf(ms: number): number { const e = Math.abs(ms); return e <= 45 ? 0 : e <= 85 ? 8 : e <= 130 ? 20 : e <= 200 ? 40 : 60; }
export const starsOf = (sleep: number): number => (sleep >= 90 ? 3 : sleep >= 65 ? 2 : sleep > 0 ? 1 : 0);
/** The beat from which somebody ran ahead (or fell behind) for good, by more than `far` ms. */
export function ranFrom(trail: [number, number][], far = 60): { beat: number; early: boolean } | null { if (!trail.length) return null; const e = trail[trail.length - 1][1]; if (Math.abs(e) <= far) return null; let k = trail.length - 1; while (k > 0 && Math.sign(trail[k - 1][1]) === Math.sign(e) && Math.abs(trail[k - 1][1]) > far / 2) k--; return { beat: trail[k][0], early: e < 0 }; }

// ───────── Tickets ─────────

export const START_OIL = 2, OIL = [60, 90, 130, 180, 240, 300], MOST_OIL = 8;
export const ITEMS = ['watch', 'cane', 'cat', 'tea', 'scope', 'shoes'] as const;
export type Item = (typeof ITEMS)[number];
export const ITEM_PRICE: Record<Item, number> = { watch: 80, cane: 110, cat: 140, tea: 170, scope: 200, shoes: 240 };
/** From this many stretches passed on two things can be taken along. */
export const TWO_FROM = 18;
export const DECOR = [40, 40, 50, 50, 60, 60, 80, 80, 100, 100, 120, 120];
export const WOKEN = 4, PER_DROP = 3, HALF_BONUS = 6;
export const fare = (stars: number, before: number, drops: number, halves: number): number => 8 + stars * 10 + Math.max(0, stars - before) * 15 + drops * PER_DROP + halves * HALF_BONUS;

// ───────── The last train ─────────

export const lastTunnel = (i: number): number => 20 + 4 * i;
export const WEEK_NOISE: Noise[][] = [['wheels'], ['rain'], ['echo'], ['clocks'], ['wind'], ['frogs'], ['mill']];
