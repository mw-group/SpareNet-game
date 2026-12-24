// The Moon for a Clock: the sky as numbers, the eighteen letters, what the stamps buy. No pictures here.
//
// light: how far the moon has run away from the sun, in degrees. 0 new, 90 right half lit, 180 full, 270 left half lit.
// off:   where it stands on its own path, in degrees from the highest point. -90 rising, 0 highest (due south), 90 setting.

export const LIGHTS = 360;
const wrap = (v: number, n: number): number => ((v % n) + n) % n;
/** Hours, 0 to 24. The rule of the whole game. */
export const hour = (light: number, off: number): number => wrap(12 + (light + off) / 15, 24);
/** Where the moon of this shape stands at this hour, -180 to 180. */
export const place = (light: number, at: number): number => wrap((at - 12) * 15 - light + 180, 360) - 180;
/** How far two times lie apart on the face of a clock, in minutes; more than 0: `said` is too late. */
export const apart = (said: number, is: number): number => (wrap(said - is + 6, 12) - 6) * 60;
/** Lit part of the disc, 0 to 1. */
export const lit = (light: number): number => (1 - Math.cos((light * Math.PI) / 180)) / 2;

// ───────── Tonight's real moon ─────────
/** Degrees from the sun on a date, good to about one or two degrees (the largest terms of the moon's motion). */
export function lightOn(ms: number): number {
  const d = ms / 86400000 - 10957.5, r = Math.PI / 180, D = 297.8502 + 12.19074912 * d, M = 357.5291 + 0.98560028 * d, N = 134.9634 + 13.06499295 * d, F = 93.2721 + 13.22935024 * d, s = (v: number): number => Math.sin(v * r);
  return wrap(D + 6.289 * s(N) - 1.274 * s(N - 2 * D) + 0.658 * s(2 * D) - 2.1 * s(M) + 0.214 * s(2 * N) - 0.114 * s(2 * F), 360);
}

// ───────── The letters ─────────
/** clock: what time is it. south: where is south. moon: where will the moon be at that hour. */
export type Kind = 'clock' | 'south' | 'moon';
export interface Stop { kind: Kind; light: number; off: number }
export const WHO = ['sailor', 'keepers', 'baker', 'fisher', 'painter', 'teacher', 'bees', 'maker', 'old'] as const;
export type Who = (typeof WHO)[number];
export interface Letter { who: Who; slack: number; lights: number[]; kinds: Kind[]; /** The first look has the moon at its highest. */ learn?: boolean; cloud?: boolean; free?: boolean }
const FULL = [180], NEAR = [170, 190, 180], EVEN = [90], DAWN = [270], ALL = [180, 90, 270, 135, 225, 120, 240, 50, 310, 155, 205];
export const LETTERS: Letter[] = [
  { who: 'sailor', slack: 50, lights: FULL, kinds: ['clock', 'clock', 'clock'], learn: true },
  { who: 'sailor', slack: 44, lights: FULL, kinds: ['clock', 'clock', 'moon'] },
  { who: 'keepers', slack: 40, lights: NEAR, kinds: ['clock', 'moon', 'clock'] },
  { who: 'keepers', slack: 36, lights: NEAR, kinds: ['clock', 'moon', 'clock'] },
  { who: 'baker', slack: 36, lights: EVEN, kinds: ['clock', 'clock', 'moon'], learn: true },
  { who: 'baker', slack: 33, lights: [90, 180], kinds: ['clock', 'moon', 'clock'] },
  { who: 'fisher', slack: 32, lights: DAWN, kinds: ['clock', 'clock', 'moon'], learn: true },
  { who: 'fisher', slack: 30, lights: [270, 90, 180], kinds: ['clock', 'clock', 'moon'] },
  { who: 'painter', slack: 30, lights: [180, 90, 180], kinds: ['south', 'south', 'clock'], learn: true },
  { who: 'painter', slack: 28, lights: [270, 180, 90], kinds: ['south', 'moon', 'south'] },
  { who: 'teacher', slack: 27, lights: [45, 50, 40], kinds: ['clock', 'south', 'clock'] },
  { who: 'teacher', slack: 26, lights: [315, 45, 310], kinds: ['clock', 'clock', 'moon'] },
  { who: 'bees', slack: 24, lights: [135, 120, 150], kinds: ['clock', 'moon', 'clock'], learn: true },
  { who: 'bees', slack: 22, lights: [225, 240, 205], kinds: ['clock', 'south', 'moon'], learn: true },
  { who: 'maker', slack: 20, lights: ALL, kinds: ['clock', 'moon', 'clock'], cloud: true },
  { who: 'maker', slack: 19, lights: ALL, kinds: ['clock', 'south', 'moon'], cloud: true },
  { who: 'old', slack: 17, lights: ALL, kinds: ['clock', 'south', 'moon'], free: true },
  { who: 'old', slack: 16, lights: ALL, kinds: ['moon', 'south', 'clock'], free: true, cloud: true },
];
export const pay = (n: number, ok: boolean): number => { const v = 40 + 5 * (n + 1); return ok ? v : Math.floor(v / 2); };
/** Without any tool: four easy moons and more room. */
export const BARE = { slack: 34, lights: [180, 90, 270, 180] };
/** The three skies of the first and the last evening. */
export const BEFORE: Stop[] = [{ kind: 'clock', light: 180, off: -40 }, { kind: 'clock', light: 90, off: 30 }, { kind: 'clock', light: 225, off: -15 }];

export function rng(seed: number): () => number { let s = (seed * 2654435761) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Places where this moon can be seen in the dark (from half past five in the evening to half past six in the morning). */
export function places(light: number): number[] { const l: number[] = []; for (let off = -75; off <= 75; off += 5) { const h = 12 + (light + off) / 15; if (h >= 17.6 && h <= 30.4) l.push(off); } return l; }
/** The three looks at the sky on the way; another try is another night. */
export function stops(n: number, night: number, bare = false): Stop[] {
  const l = LETTERS[n], r = rng(n * 97 + night * 31 + (bare ? 5000 : 7)), out: Stop[] = []; let was = 999;
  for (let i = 0; i < 3; i++) {
    const from = bare ? BARE.lights : l.lights, light = from.length > 4 || bare ? from[Math.floor(r() * from.length)] : from[i % from.length];
    let off = 0; if (n === 0 && !night && !bare) off = [0, -10, 20][i]; else if (!(i === 0 && l.learn && !bare)) { const p = places(light).filter((v) => Math.abs(v) >= 10 && Math.abs(v - was) > 12); off = p[Math.floor(r() * p.length)]; }
    was = off; out.push({ kind: l.kinds[i], light, off });
  }
  return out;
}

// ───────── Letters to the clock maker ─────────
export const TOOLS = ['fists', 'card', 'book', 'fine'] as const;
export type Tool = (typeof TOOLS)[number];
export const PRICES: Record<Tool, number> = { fists: 80, card: 200, book: 340, fine: 480 };
export const NEWS = 60;
/** The night round after the end: how close it must be, look by look. */
export const nightSlack = (k: number): number => Math.max(15, 60 - k * 3);
export function nightStop(r: () => number): Stop { const light = ALL[Math.floor(r() * ALL.length)], p = places(light); return { kind: r() < 0.7 ? 'clock' : 'moon', light, off: p[Math.floor(r() * p.length)] }; }
