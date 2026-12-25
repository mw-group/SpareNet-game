// How a skirt moves, worked out from its cloth, its cut, its length and the chains in its hem; and twelve dances that ask for it.
// The formulas and numbers are those of prompts-100/levels-0217.md. The picture is laid over these numbers, never the other way round.

export type Rng = () => number;
export function rng(seed: number): Rng { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ───────── Skirts ─────────

/** cloth 0–5 from tulle to velvet, flare 0–4 from half a circle to two circles, length 0–12 from 45 to 105 cm, chains 0–3. */
export interface Skirt { cloth: number; flare: number; length: number; chain: number }
export const CLOTHS = ['tulle', 'silk', 'cotton', 'satin', 'wool', 'velvet'] as const;
export const GRAMS = [60, 90, 150, 220, 320, 420], FLARES = [0.5, 0.75, 1, 1.5, 2], WAIST = 0.12;
export const LENGTHS = Array.from({ length: 13 }, (_v, i) => 45 + i * 5), CHAINS = [0, 1, 2, 3];
export const same = (a: Skirt, b: Skirt): boolean => a.cloth === b.cloth && a.flare === b.flare && a.length === b.length && a.chain === b.chain;
export const code = (s: Skirt): number => ((s.cloth * 5 + s.flare) * 13 + s.length) * 4 + s.chain;
export const decode = (n: number): Skirt => ({ chain: n % 4, length: Math.floor(n / 4) % 13, flare: Math.floor(n / 52) % 5, cloth: Math.floor(n / 260) });
export const ALL: Skirt[] = Array.from({ length: 1560 }, (_v, i) => decode(i));

interface Parts { L: number; g: number; f: number; rim: number; area: number; cloth: number; chain: number }
export function parts(s: Skirt): Parts { const L = LENGTHS[s.length] / 100, g = GRAMS[s.cloth] / 1000, f = FLARES[s.flare], R = WAIST / f, area = Math.PI * f * ((R + L) ** 2 - R * R), rim = 2 * Math.PI * f * (R + L); return { L, g, f, rim, area, cloth: g * area, chain: 0.06 * s.chain * rim }; }
/** Sine of the widest angle the cloth allows. */
export const widest = (p: Parts): number => Math.min(1, (p.rim / (2 * Math.PI) - WAIST) / p.L);
/** How long the skirt needs to rise, in seconds. */
export const slow = (p: Parts): number => 0.25 + 0.5 * p.L + (0.9 * p.chain) / (p.cloth + p.chain);

export type Kind = 'spin' | 'stop' | 'leap' | 'kneel' | 'lift';
export const KINDS: Kind[] = ['spin', 'stop', 'leap', 'kneel', 'lift'];
/** a: turns or metres a second, t: seconds of a turn. lo to hi is what the choreographer wants. */
export interface Move { k: Kind; a: number; t: number; lo: number; hi: number }
const deg = 180 / Math.PI;
/** What the skirt does in a move: degrees, or centimetres on the floor and in front of the partner. */
export function value(s: Skirt, m: Move): number {
  const p = parts(s), heavy = (p.cloth + p.chain) / p.area;
  if (m.k === 'spin') { const c = (p.cloth * 0.58 * p.L + p.chain * p.L) / (p.cloth + p.chain), om = 2 * Math.PI * m.a; let x = 1.2; for (let i = 0; i < 60; i++) x = Math.atan((om * om * (WAIST + c * Math.sin(x))) / 9.8); x *= (1 / (1 + 0.0175 / p.g)) * (1 - Math.exp(-m.t / slow(p))); return Math.round(Math.min(x, Math.asin(widest(p))) * deg); }
  if (m.k === 'stop') return Math.round(Math.min(400, 360 * m.a * (0.1 + 1.15 * heavy) * (1.25 - 0.25 * p.f)));
  if (m.k === 'leap') { const u = Math.sqrt((2 * heavy * 9.8) / 1.32); return Math.round(85 * (1 - Math.exp(-0.8 * (m.a / u) ** 2)) * Math.min(1, 0.45 + 0.4 * p.f)); }
  if (m.k === 'kneel') return Math.round(200 * Math.min(p.rim / (2 * Math.PI), WAIST + Math.max(0, p.L - 0.32)));
  return Math.round(100 * p.L * (1 - 0.35 * Math.exp(-heavy / 0.12)));
}
/** So much beside the range costs all ten points. */
export const SLACK: Record<Kind, number> = { spin: 14, stop: 45, leap: 14, kneel: 28, lift: 12 };
export const off = (v: number, m: Move): number => (v < m.lo ? v - m.lo : v > m.hi ? v - m.hi : 0);
export const points = (v: number, m: Move): number => Math.max(0, Math.round(10 - (10 * Math.abs(off(v, m))) / SLACK[m.k]));
export const total = (s: Skirt, d: Move[]): number => d.reduce((n, m) => n + points(value(s, m), m), 0);
export const full = (s: Skirt, d: Move[]): boolean => d.every((m) => points(value(s, m), m) === 10);
/** True when more cloth, not more weight or time, is what the turn lacks. */
export const narrow = (s: Skirt, m: Move): boolean => { const p = parts(s); return m.k === 'spin' && value(s, m) >= Math.round(Math.asin(widest(p)) * deg) - 1 && value(s, m) < m.lo; };

// ───────── Twelve dances ─────────

const spin = (a: number, t: number, lo: number, hi: number): Move => ({ k: 'spin', a, t, lo, hi }), stop = (a: number, lo: number, hi: number): Move => ({ k: 'stop', a, t: 0, lo, hi }), leap = (a: number, lo: number, hi: number): Move => ({ k: 'leap', a, t: 0, lo, hi }), kneel = (lo: number, hi: number): Move => ({ k: 'kneel', a: 0, t: 0, lo, hi }), lift = (lo: number, hi: number): Move => ({ k: 'lift', a: 0, t: 0, lo, hi });
export interface Dance { moves: Move[]; tries: number; pass: number; cloths: number; hooks: number }
const D = (moves: Move[], tries: number, pass: number, cloths: number, hooks: number): Dance => ({ moves, tries, pass, cloths, hooks });
export const DANCES: Dance[] = [
  D([spin(1.4, 1.5, 47, 51)], 2, 7, 2, 2),
  D([spin(1.4, 1.5, 49, 65), stop(1.4, 77, 129)], 2, 13, 3, 3),
  D([spin(1.4, 1.5, 48, 58), kneel(150, 170)], 2, 12, 3, 3),
  D([spin(1.2, 3, 52, 64), stop(1.2, 203, 241), leap(2.2, 33, 45)], 3, 28, 4, 4),
  D([spin(1.2, 1.5, 35, 49), kneel(156, 184), leap(2.6, 50, 64)], 3, 20, 4, 4),
  D([spin(1.4, 3, 59, 71), spin(0.9, 1.5, 34, 46), stop(1.4, 317, 355)], 3, 22, 5, 4),
  D([leap(1.8, 21, 33), lift(63, 73), spin(1.2, 1.5, 43, 55)], 3, 25, 5, 4),
  D([spin(1.4, 1.5, 37, 53), stop(1.4, 251, 303), kneel(124, 156), leap(2.2, 29, 45)], 3, 33, 6, 4),
  D([spin(1.2, 3, 65, 73), spin(1.7, 1.5, 56, 64), lift(77, 83), kneel(112, 128)], 4, 37, 6, 4),
  D([stop(1.2, 146, 192), leap(2.6, 48, 62), lift(95, 107), spin(1.2, 3, 59, 73)], 4, 34, 6, 4),
  D([spin(1.2, 1.5, 47, 57), spin(0.7, 1.5, 25, 35), stop(1.2, 384, 416), kneel(70, 90), leap(2.2, 17, 27)], 4, 46, 6, 4),
  D([spin(1.4, 3, 62, 76), spin(1.9, 1.5, 54, 68), stop(1.4, 223, 269), kneel(66, 94), leap(2.2, 34, 48), lift(53, 65)], 5, 56, 6, 4),
];
export const HOOKS = DANCES.reduce((n, d) => n + d.hooks, 0);
export const pay = (points: number, dance: number, passed: boolean): number => Math.floor(points / 2) + (passed ? 12 + 4 * dance : 0);
export const PATTERNS = ['plain', 'stripe', 'dots', 'wheat', 'rug', 'rain', 'grid', 'vine', 'script', 'dusk', 'scale', 'gold'] as const;
export const priceOf = (k: number): number => 30 + 6 * k;
/** The move that fewest skirts can do: look after this one first. */
export function hardest(d: Dance): number { let best = 0, least = 1e9; d.moves.forEach((m, i) => { const n = ALL.filter((s) => s.cloth < d.cloths && points(value(s, m), m) === 10).length; if (n < least) { least = n; best = i; } }); return best; }
export const able = (d: Move[], cloths = 6): number => ALL.reduce((n, s) => n + (s.cloth < cloths && full(s, d) ? 1 : 0), 0);

/** A new dance out of a number: first a hidden skirt, then the ranges around what it does, so it can always be done. */
export function season(seed: number): Dance {
  const r = rng(seed), kinds: Kind[][] = [['spin', 'stop', 'leap'], ['spin', 'kneel', 'leap'], ['spin', 'spin', 'stop', 'lift'], ['leap', 'lift', 'spin', 'kneel'], ['spin', 'stop', 'kneel', 'leap']];
  for (let tries = 0; ; tries++) {
    const ks = kinds[Math.floor(r() * kinds.length)], hidden = ALL[Math.floor(r() * ALL.length)], base = r() < 0.5 ? 1.2 : 1.4; let n = 0;
    const raw: Move[] = ks.map((k) => (k === 'spin' ? { k, a: Math.round((base + (n++ ? (r() < 0.5 ? -0.5 : 0.5) : 0)) * 10) / 10, t: r() < 0.5 ? 1.5 : 3, lo: 0, hi: 0 } : k === 'stop' ? { k, a: base, t: 0, lo: 0, hi: 0 } : k === 'leap' ? { k, a: [1.8, 2.2, 2.6][Math.floor(r() * 3)], t: 0, lo: 0, hi: 0 } : { k, a: 0, t: 0, lo: 0, hi: 0 })), z = raw.map((m) => value(hidden, m)); if (z.some((v) => v <= 12) && tries < 200) continue;
    const wide = (q: number): Move[] => raw.map((m, i) => ({ ...m, lo: Math.round(z[i] - q * SLACK[m.k]), hi: Math.round(z[i] + q * SLACK[m.k]) })); let q = 0.2; for (const w of [0.2, 0.28, 0.36, 0.45, 0.55, 0.7]) { q = w; if (able(wide(w)) >= 18) break; } const moves = wide(q); if (able(moves) > 90 && tries < 60) continue; return { moves, tries: 4, pass: Math.round(moves.length * 8.5), cloths: 6, hooks: 0 };
  }
}
