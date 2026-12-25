// Small tools for sounds that are computed: noise, bells, plucked strings, soft pads, and a WAV writer.
import { mkdirSync, writeFileSync } from 'node:fs';
export const RATE = 24000, TAU = Math.PI * 2, { sin, exp, abs, min, max, round } = Math;
let seed = 11; export const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2147483648 - 1; };
export function sounds(dir) {
  mkdirSync(dir, { recursive: true });
  const write = (name, v, peak) => { let top = 0; for (const s of v) top = max(top, abs(s)); const n = v.length, b = Buffer.alloc(44 + n * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40); for (let i = 0; i < n; i++) b.writeInt16LE(round((v[i] / (top || 1)) * peak * 32000), 44 + i * 2); writeFileSync(new URL(name + '.wav', dir), b); };
  /** One sound: `fn(t)` for `seconds`, faded at both ends. */
  const save = (name, seconds, fn, peak = 0.5) => { const n = round(seconds * RATE), v = new Float32Array(n); for (let i = 0; i < n; i++) { const t = i / RATE; v[i] = fn(t) * min(1, t / 0.002) * min(1, (seconds - t) / 0.03); } write(name, v, peak); };
  /** A round of `seconds` that closes without a seam: what is added runs over the end into the beginning. */
  const round_ = (name, seconds, fill, peak = 0.42) => { const N = round(seconds * RATE), v = new Float32Array(N); fill((at, len, fn) => { const o = round(at * RATE), n = round(len * RATE); for (let i = 0; i < n; i++) v[(((o + i) % N) + N) % N] += fn(i / RATE); }); write(name, v, peak); };
  return { save, round: round_ };
}
export const low = (k) => { let a = 0, b = 0; return () => { a += (rnd() - a) * k; b += (a - b) * k; return b; }; };
export const hz = (n) => 220 * 2 ** (n / 12);
export function pluck(f, seconds, soft = 0.5) { const n = round(seconds * RATE), d = RATE / f, L = Math.floor(d), b = new Float32Array(L + 1), v = new Float32Array(n); let p = 0; for (let i = 0; i <= L; i++) { p += (rnd() - p) * soft; b[i] = p; } let k = 0, last = 0; for (let i = 0; i < n; i++) { const a = b[k], c = b[(k + 1) % (L + 1)], x = a + (c - a) * (1 - (d - L)); const y = (x + last) * 0.4985; last = x; b[k] = y; v[i] = a; k = (k + 1) % (L + 1); } return (t) => v[min(n - 1, round(t * RATE))] ?? 0; }
export const bell = (f, t, k) => (sin(TAU * f * t) + 0.35 * sin(TAU * f * 2.76 * t) * exp(-t * k)) * exp(-t * k);
export const wood = (f, t, k = 40) => (sin(TAU * f * t) + 0.4 * sin(TAU * f * 3.9 * t) * exp(-t * k * 2)) * exp(-t * k);
export const chord = (l, gap, len, soft = 0.6) => { const all = l.map((n) => pluck(hz(n), len, soft)); return (t) => all.reduce((s, f, i) => s + (t < i * gap ? 0 : f(t - i * gap)), 0); };
export const pad = (f, len, bright = 0.2) => (t) => sin(Math.PI * min(1, t / len)) ** 1.5 * (sin(TAU * f * t) + 0.5 * sin(TAU * f * 1.003 * t + 1) + bright * sin(TAU * f * 2 * t));
/** Things one after the other: [when, fn] pairs. */
export const after = (...l) => (t) => l.reduce((s, [a, f]) => s + (t < a ? 0 : f(t - a)), 0);
