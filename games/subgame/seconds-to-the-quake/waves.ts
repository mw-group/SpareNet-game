// Count to the Second Wave, the rules without pictures: how fast the waves run, what a paper shows, who can be warned in time.
import { NEED, QUAKES, type Quake } from './quakes';

/** Kilometres a second in the crust; from the gap in seconds to kilometres one says "times eight". */
export const FIRST = 6.8, SECOND = 3.7, EIGHT = 8, WIDE = 300, HIGH = 200;
export const NIGHTS = QUAKES.length;
export type Pt = [number, number];
/** Levels of the four things that can be bought: pen, compass, telephone, ear. */
export interface Tools { pen: number; compass: number; phone: number; ear: number }
export const PRICES: Record<keyof Tools, [number, number]> = { pen: [30, 80], compass: [25, 70], phone: [45, 110], ear: [50, 100] };
/** The compass is of no use before there are three circles. */
export const FROM: Record<keyof Tools, number> = { pen: 1, compass: 9, phone: 3, ear: 5 };
export const PAY = 16, MORE = 4, CAP = 8, POOR = 6;

/** Small seeded dice: the same night always looks the same. */
export function dice(seed: number): () => number { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const slant = (x: number, y: number, d: number, p: readonly number[]): number => Math.hypot(p[0] - x, p[1] - y, d);
/** Seconds between the two shakes at a distance. */
export const gapAt = (km: number): number => km / SECOND - km / FIRST;
/** Radius on the map for a measured gap when the source is thought to lie d deep. */
export const circle = (gap: number, d = 0): number => Math.sqrt(Math.max(0, (gap * EIGHT) ** 2 - d * d));

/** Wind on the paper, and how far the stations disagree, by night (0 = the first). */
export const wind = (k: number): number => k < 9 ? 0.015 : k < 13 ? 0.08 : k < 16 ? 0.13 : k < 21 ? 0.1 : 0.15;
export const quarrel = (k: number): number => k < 13 ? 0 : k < 16 ? 0.45 : k < 21 ? 0.2 : 0.4;
export interface Paper { first: number; second: number; long: number; wind: number; seed: number; bad: boolean }
/** What the pen of every station drew: the starts of both shakes in seconds from the left edge. */
export function papers(q: Quake, k: number, t: number, pen: number): Paper[] {
  const r = dice(k * 91 + t * 7 + 3), calm = 0.75 ** pen, gaps = q.st.map((s) => gapAt(slant(q.x, q.y, q.d, s))), liar = q.st.length > 3 ? Math.floor(r() * 4) : -1, sign = r() < 0.5 ? -1 : 1;
  const off = q.st.map((_, i) => i === liar ? sign * Math.max(1.6, gaps[i] * 0.4) * (gaps[i] < 3 ? Math.abs(sign) * sign : 1) : (r() * 2 - 1) * quarrel(k) * calm);
  const real = gaps.map((g, i) => Math.max(0.7, i === liar && g + off[i] < 1 ? g + Math.abs(off[i]) : g + off[i])), long = Math.max(6, Math.ceil(Math.max(...real) + 3.4));
  return real.map((g, i) => { const a = 1 + r() * 0.9; return { first: a, second: a + g, long: long, wind: wind(k) * calm, seed: k * 100 + t * 10 + i, bad: i === liar }; });
}
/** Height of the pen at a moment, -1..1: wind, a small quick shake, a big slow one. */
export function trace(p: Paper): (t: number) => number {
  const r = dice(p.seed + 5), f = [2.3 + r(), 5.1 + r() * 2, 9.7 + r() * 3], h = [r() * 6, r() * 6, r() * 6];
  return (t) => { let y = p.wind * (Math.sin(t * f[0] * 2 + h[0]) * 0.5 + Math.sin(t * f[1] * 2 + h[1]) * 0.35 + Math.sin(t * f[2] * 2 + h[2]) * 0.3); const a = t - p.first, b = t - p.second; if (a > 0) y += 0.24 * Math.min(1, a * 14) * Math.exp(-a * 0.16) * Math.sin(a * 21 + Math.sin(a * 6)) * (b > 0 ? Math.exp(-b * 2) : 1); if (b > 0) y += 0.92 * Math.min(1, 0.35 + b * 4) * Math.exp(-b * 0.42) * Math.sin(b * 12.5 + Math.sin(b * 3) * 0.8); return Math.max(-1, Math.min(1, y)); };
}

/** The crack in the ground of the first eight nights: it runs through the source and crosses the circle only there. */
export function fault(q: Quake, k: number): [number, number, number, number] | null {
  if (k > 7) return null; const s = q.st[0], R = Math.hypot(q.x - s[0], q.y - s[1]), out = Math.atan2(q.y - s[1], q.x - s[0]), other = q.st.length > 1 ? crossings(q.st[0], R, q.st[1], Math.hypot(q.x - q.st[1][0], q.y - q.st[1][1])).find((p) => Math.hypot(p[0] - q.x, p[1] - q.y) > 8) : undefined;
  let best: [number, number, number, number] | null = null, top = -Infinity; const r = dice(k * 17 + q.x);
  for (let i = -8; i <= 8; i++) { const a = out + i * 0.105, c = Math.cos(a), n = Math.sin(a), inside = Math.min(R * 0.7, 46), w = [q.x - c * inside, q.y - n * inside]; let far = 0; while (far < 150 && q.x + c * far > 6 && q.x + c * far < WIDE - 6 && q.y + n * far > 6 && q.y + n * far < HIGH - 6) far += 2; const clear = other ? Math.min(40, Math.abs((other[0] - q.x) * n - (other[1] - q.y) * c)) : 0, v = Math.min(far, 90) + clear * 2 + Math.abs(i) * 2 + r() * 12; if (v > top) { top = v; best = [w[0], w[1], q.x + c * far, q.y + n * far]; } }
  return best;
}
/** The points two circles share. */
export function crossings(a: readonly number[], A: number, b: readonly number[], B: number): Pt[] { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy); if (d < 1 || d > A + B || d < Math.abs(A - B)) return []; const m = (A * A - B * B + d * d) / (2 * d), h = Math.sqrt(Math.max(0, A * A - m * m)), x = a[0] + dx * m / d, y = a[1] + dy * m / d; return [[x - dy * h / d, y + dx * h / d], [x + dy * h / d, y - dx * h / d]]; }
/** Points worth a pin: where all lines there are come closest. The good compass pulls the pin to them. */
export function fit(st: readonly number[][], rad: readonly number[], crack: readonly number[] | null, x: number, y: number, room: number): Pt { let best: Pt = [x, y], low = Infinity; const err = (u: number, v: number): number => { let e = 0; st.forEach((s, i) => { if (rad[i] > 0) e += (Math.hypot(u - s[0], v - s[1]) - rad[i]) ** 2; }); if (crack) { const c = crack[2] - crack[0], n = crack[3] - crack[1], l = c * c + n * n, t = Math.max(0, Math.min(1, ((u - crack[0]) * c + (v - crack[1]) * n) / l)); e += (u - crack[0] - c * t) ** 2 + (v - crack[1] - n * t) ** 2; } return e; }; for (let step = room / 6, r = 0; r < 4; r++, step /= 4) { const [cx, cy] = best; for (let i = -6; i <= 6; i++) for (let j = -6; j <= 6; j++) { const u = cx + i * step, v = cy + j * step; if (Math.hypot(u - x, v - y) > room || u < 0 || v < 0 || u > WIDE || v > HIGH) continue; const e = err(u, v); if (e < low) { low = e; best = [u, v]; } } } return best; }

/** The bell rings half a second after the nearest station feels the first shake, sooner with a better ear. Seconds from the start of the quake. */
export const bell = (st: readonly number[][], x: number, y: number, d: number, ear: number): number => Math.max(0.3, Math.min(...st.map((s) => slant(x, y, d, s))) / FIRST + 0.5 - 1.2 * ear);
/** Seconds after the bell at which the second shake reaches a place. */
export const dead = (st: readonly number[][], x: number, y: number, d: number, ear: number, p: readonly number[]): number => slant(x, y, d, p) / SECOND - bell(st, x, y, d, ear);
export const callOf = (s: number, phone: number): number => s * 0.9 ** phone;
/** The order that warns most (Moore's rule), as indices. */
export function plan(calls: readonly number[], dl: readonly number[]): number[] { const o = calls.map((_, i) => i).sort((a, b) => dl[a] - dl[b]), in_: number[] = []; let t = 0; for (const i of o) { in_.push(i); t += calls[i]; if (t > dl[i]) { let w = 0; in_.forEach((j, n) => { if (calls[j] > calls[in_[w]]) w = n; }); t -= calls[in_[w]]; in_.splice(w, 1); } } return in_; }
/** What a habit gets: from the nearest on, leaving out what is hopeless at that moment. */
export function nearest(calls: readonly number[], dl: readonly number[]): number { let t = 0, n = 0; for (const i of calls.map((_, j) => j).sort((a, b) => dl[a] - dl[b])) if (t + calls[i] <= dl[i]) { t += calls[i]; n++; } return n; }

/** Which kiln town stands at which place. The jar of the last night and the nearest one of night four are fixed. */
export function who(q: Quake, k: number, t: number): number[] { const r = dice(k * 31 + t * 5 + 11), all = Array.from({ length: 12 }, (_, i) => i); for (let i = 11; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; } const out = all.slice(0, q.to.length), want: number[] = []; if (k === 3) want.push(0); if (k === 23 || k % 3 === 2) want.push(11); if (k === 15 || k === 16 || k % 4 === 1) want.push(6); const far = q.to.map((p, i) => [slant(q.x, q.y, 0, p), i]).sort((a, b) => a[0] - b[0]).map((v) => v[1]); for (const w of want) { const at = w === 0 ? far[0] : w === 11 ? far[far.length - 1] : far[1], had = out.indexOf(w); if (had >= 0) out[had] = out[at]; out[at] = w; } return out; }
export const pay = (got: number, need: number): number => got < need ? POOR : PAY + Math.min(CAP, (got - need) * MORE);
export { NEED, QUAKES, type Quake };

// ── After the last night: thunder instead ──
/** One watcher sees the direction of every flash and counts until the rumble. A unit is 50 metres; sound does 6.8 units a second. */
export interface Storm { st: Pt; from: Pt; way: Pt; to: number[][]; need: number }
export const SOUND = 6.8, RAIN = 27, FLASH = 3.2, STRIKES = 3;
/** Where the cloud is, in game seconds after the last flash (flashes at -2, -1 and 0 times FLASH). */
export const cloud = (s: Storm, t: number): Pt => [s.from[0] + s.way[0] * t, s.from[1] + s.way[1] * t];
/** When the rain reaches a place, Infinity if it passes by. */
export function wet(from: Pt, way: Pt, p: readonly number[]): number { const dx = from[0] - p[0], dy = from[1] - p[1], a = way[0] ** 2 + way[1] ** 2, b = dx * way[0] + dy * way[1], c = dx * dx + dy * dy - RAIN * RAIN; if (c <= 0) return 0; const h = b * b - a * c; if (h < 0 || a < 0.01) return Infinity; const t = (-b - Math.sqrt(h)) / a; return t < 0 ? Infinity : t; }
