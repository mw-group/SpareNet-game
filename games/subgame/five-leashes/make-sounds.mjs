// node make-sounds.mjs : computes every sound of Walked by Five Dogs into assets/sfx.
import { mkdirSync, writeFileSync } from 'node:fs';
const RATE = 22050, dir = new URL('./assets/sfx/', import.meta.url), TAU = Math.PI * 2, { sin, exp, abs, min, max, round } = Math;
mkdirSync(dir, { recursive: true });
let seed = 11; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2147483648 - 1; };
function write(name, v, peak) {
  let top = 0; for (const s of v) top = max(top, abs(s));
  const n = v.length, b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(round((v[i] / top) * peak * 32000), 44 + i * 2);
  writeFileSync(new URL(name + '.wav', dir), b);
}
const save = (name, seconds, fn, peak = 0.6) => { const n = round(seconds * RATE), v = new Float32Array(n); for (let i = 0; i < n; i++) { const t = i / RATE; v[i] = fn(t) * min(1, t / 0.002) * min(1, (seconds - t) / 0.03); } write(name, v, peak); };
const low = (k) => { let a = 0, b = 0; return () => { a += (rnd() - a) * k; b += (a - b) * k; return b; }; };
const hz = (n) => 220 * 2 ** (n / 12);
/** A plucked string: a burst of noise that runs round a loop and grows softer. */
function pluck(f, seconds, soft = 0.5) { const n = round(seconds * RATE), d = RATE / f, L = Math.floor(d), b = new Float32Array(L + 1), v = new Float32Array(n); let p = 0; for (let i = 0; i <= L; i++) { p += (rnd() - p) * soft; b[i] = p; } let k = 0, last = 0; for (let i = 0; i < n; i++) { const a = b[k], c = b[(k + 1) % (L + 1)], x = a + (c - a) * (1 - (d - L)); const y = (x + last) * 0.4985; last = x; b[k] = y; v[i] = a; k = (k + 1) % (L + 1); } return v; }
const string = (f, seconds, soft) => { const v = pluck(f, seconds, soft); return (t) => v[min(v.length - 1, round(t * RATE))] ?? 0; };
// A cord that goes tight or loose: a plucked string, bent.
const twang = (t, f, bend, k) => sin(TAU * f * t * (1 + bend * t)) * exp(-t * k) + 0.4 * sin(TAU * f * 2.01 * t * (1 + bend * t)) * exp(-t * k * 1.8);
save('tap', 0.1, (t) => sin(TAU * 520 * t) * exp(-t * 55) + 0.25 * rnd() * exp(-t * 220), 0.28);
save('up', 0.16, (t) => twang(t, 440, 1.6, 24), 0.3); save('down', 0.16, (t) => twang(t, 330, -1.4, 24), 0.3);
save('cross', 0.34, (t) => twang(t, 196, 0.9, 13) + 0.2 * rnd() * exp(-t * 90), 0.45);
{ const a = string(hz(12), 0.8, 0.8), b = string(hz(19), 0.7, 0.8); save('loose', 0.8, (t) => a(t) + (t > 0.05 ? 0.8 * b(t - 0.05) : 0) + 0.5 * rnd() * exp(-t * 160), 0.5); }
// A friendly bark; the game plays it higher or lower for each dog.
{ const n = low(0.5); save('want', 0.34, (t) => { const one = (u) => (u < 0 || u > 0.15 ? 0 : (() => { const f = 330 + 300 * sin((Math.PI * u) / 0.15); return (sin(TAU * f * u) + 0.5 * sin(TAU * f * 2 * u) + 0.3 * sin(TAU * f * 3 * u) + 0.6 * n()) * sin((Math.PI * u) / 0.15) ** 0.7; })()); return one(t) + 0.8 * one(t - 0.18); }, 0.4); }
save('whistle', 0.34, (t) => (sin(TAU * 2100 * t + 5 * sin(TAU * 26 * t)) + 0.12 * rnd()) * sin((Math.PI * t) / 0.34) ** 0.5, 0.2);
{ const n = low(0.3); save('sit', 0.9, (t) => [0, 0.11, 0.2, 0.33, 0.42].reduce((s, a, i) => s + (t < a ? 0 : n() * 2.4 * exp(-(t - a) * 22) + 0.5 * sin(TAU * (120 - i * 7) * (t - a)) * exp(-(t - a) * 20)), 0) + (t > 0.45 ? 0.35 * n() * sin((Math.PI * (t - 0.45)) / 0.45) : 0), 0.5); }
const tune = (l, soft = 0.5, len = 1.3) => { const all = l.map(([, n]) => string(hz(n), len, soft)); return (t) => l.reduce((s, [a], i) => s + (t < a ? 0 : all[i](t - a)), 0); };
save('gate', 1.4, tune([[0, 7], [0.14, 12], [0.28, 16]]), 0.42); save('won', 2.2, tune([[0, 4], [0.13, 7], [0.26, 12], [0.39, 16], [0.62, 14], [0.75, 19], [0.75, 24]], 0.55, 1.5), 0.52);
save('lost', 1.9, tune([[0, 12], [0.24, 11], [0.48, 9], [0.8, 4]], 0.3, 1.2), 0.42); save('friend', 1.8, tune([[0, 12], [0.1, 16], [0.2, 19], [0.36, 24], [0.5, 28]], 0.7, 1.2), 0.5); save('no', 0.3, (t) => twang(t, 130, -0.8, 16), 0.4);
{ const n = low(0.7); save('eat', 0.5, (t) => [0, 0.13, 0.26].reduce((s, a) => s + (t < a ? 0 : n() * 1.8 * exp(-(t - a) * 34) + 0.3 * sin(TAU * 240 * (t - a)) * exp(-(t - a) * 40)), 0), 0.42); }
// Sunday morning on foot: a plucked bass on one and three, soft chords between, a small tune that is never in a hurry. 38.4 s.
{ const B = 0.6, L = 64 * B, N = round(L * RATE), v = new Float32Array(N), put = (at, s, vol) => { const o = round(at * RATE); for (let i = 0; i < s.length; i++) v[(o + i) % N] += s[i] * vol * min(1, (s.length - i) / 2500); };
  const bars = [[-9, 3, 7, 10], [-12, 0, 3, 7], [-4, 3, 8, 12], [-2, 2, 5, 10], [-9, 3, 7, 10], [-14, 2, 5, 8], [-7, 5, 8, 12], [-2, 2, 5, 8]];
  for (let k = 0; k < 16; k++) { const c = bars[k % 8]; put(k * 4 * B, pluck(hz(c[0]), 1.4, 0.16), 0.85); put((k * 4 + 2) * B, pluck(hz(c[0] + 7 - (k % 3 === 1 ? 12 : 0)), 1.2, 0.16), 0.6); for (const q of [1, 3]) c.slice(1).forEach((n, i) => put((k * 4 + q) * B + i * 0.018, pluck(hz(n), 0.5, 0.35), 0.24)); }
  for (const [b, n] of [[0, 19], [1.5, 22], [2, 19], [3, 15], [4, 12], [6, 15], [7, 17], [8, 20], [9.5, 19], [10, 17], [11, 15], [12, 14], [14, 17], [16, 19], [17.5, 22], [18, 24], [19, 22], [20, 20], [22, 17], [23, 14], [24, 17], [25, 20], [26, 24], [28, 22], [30, 20], [32, 19], [33, 15], [34, 19], [35.5, 22], [36, 24], [38, 19], [40, 20], [41, 24], [42, 27], [43.5, 24], [44, 22], [46, 17], [48, 19], [49.5, 22], [50, 27], [52, 26], [54, 20], [56, 17], [57, 20], [58, 17], [59, 14], [60, 15]]) put(b * B, pluck(hz(n), 1.3, 0.6), 0.42); write('sunday', v, 0.4); }
