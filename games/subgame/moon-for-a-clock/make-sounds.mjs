// node make-sounds.mjs : computes every sound of The Moon for a Clock into assets/sfx.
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
const chord = (l, gap, len, soft = 0.6) => { const all = l.map((n) => string(hz(n), len, soft)); return (t) => all.reduce((s, f, i) => s + (t < i * gap ? 0 : f(t - i * gap)), 0); };
// A ship's bell answers; everything on the island is measured by it.
const bell = (f, t, k) => (sin(TAU * f * t) * exp(-t * k) + 0.5 * sin(TAU * f * 2.41 * t) * exp(-t * k * 1.7) + 0.28 * sin(TAU * f * 3.93 * t) * exp(-t * k * 3));
save('tick', 0.09, (t) => sin(TAU * 1900 * t) * exp(-t * 110) + 0.5 * sin(TAU * 760 * t) * exp(-t * 80), 0.3);
{ const n = low(0.4); save('step', 0.14, (t) => n() * 2 * exp(-t * 46) + 0.4 * sin(TAU * 110 * t) * exp(-t * 60), 0.3); }
save('tap', 0.12, (t) => sin(TAU * 620 * t) * exp(-t * 60) + 0.2 * rnd() * exp(-t * 200), 0.28);
save('yes', 1.6, (t) => bell(740, t, 3.2), 0.4);
save('spot', 2, (t) => bell(740, t, 3) + (t > 0.24 ? bell(740, t - 0.24, 2.6) : 0) + (t > 0.5 ? 0.6 * bell(1109, t - 0.5, 3) : 0), 0.46);
{ const n = low(0.05); save('no', 1.4, (t) => 0.7 * bell(311, t, 3.4) + n() * 0.9 * sin(Math.PI * min(1, t / 1.4)), 0.36); }
save('won', 2.8, ((a, b) => (t) => 0.6 * bell(740, t, 2.6) + a(t) + (t > 0.7 ? b(t - 0.7) : 0))(chord([-7, 0, 5], 0.09, 1.4, 0.4), chord([9, 12, 17, 21], 0.12, 1.9, 0.4)), 0.52);
save('lost', 2.4, (t) => [0, 0.7, 1.4].reduce((s, a, i) => s + (t < a ? 0 : bell(554, t - a, 3) * (0.8 - i * 0.28)), 0), 0.34);
{ const n = low(0.75); save('page', 0.4, (t) => n() * (sin(Math.PI * min(1, t / 0.4)) ** 2) * (0.6 + 0.4 * sin(TAU * 9 * t)), 0.3); }
save('stamp', 0.4, (t) => sin(TAU * 95 * t) * exp(-t * 20) + 0.4 * rnd() * exp(-t * 80), 0.55);
// The sea at night, far away. It closes on itself.
{ const L = 16, N = L * RATE, v = new Float32Array(N), n = low(0.09), g = low(0.3); for (let i = 0; i < N * 1.25; i++) { const t = i / RATE, e = 0.35 + 0.65 * (0.5 - 0.5 * Math.cos((TAU * t) / 8)) ** 2, x = n() * e + g() * 0.1 * e * e, j = i % N, f = i >= N ? 1 - (i - N) / (N * 0.25) : 1; v[j] = i >= N ? v[j] * (1 - f) + x * f : x; } write('sea', v, 0.24); }
// The island at night, on the way: a slow walk on plucked strings under a long breath, 32 seconds.
{ const L = 32, N = L * RATE, v = new Float32Array(N), put = (at, s, vol) => { const o = round(at * RATE); for (let i = 0; i < s.length; i++) v[(o + i) % N] += s[i] * vol * min(1, (s.length - i) / 3000); };
  [[-19, -7, 0, 9], [-14, -2, 5, 10], [-12, 0, 3, 12], [-19, -4, 0, 8], [-17, -5, 2, 7], [-14, -2, 1, 10], [-12, -4, 3, 8], [-7, -2, 5, 10]].forEach((c, i) => { const t = i * 4; put(t, pluck(hz(c[0]), 3.6, 0.2), 0.8); c.slice(1).forEach((n, k) => { put(t + 0.75 + k * 0.5, pluck(hz(n), 2.2, 0.3), 0.36); }); const f = hz(c[1]) * 2, o = round(t * RATE), len = round(5.2 * RATE); for (let k = 0; k < len; k++) { const q = k / RATE; v[(o + k) % N] += 0.05 * sin((Math.PI * q) / 5.2) ** 2 * (sin(TAU * f * q) + 0.5 * sin(TAU * f * 1.004 * q)); } });
  for (const [at, n] of [[2.6, 17], [3.4, 21], [6, 22], [7.2, 17], [10.5, 15], [11.4, 12], [14, 12], [18.6, 14], [19.4, 19], [22, 22], [23.2, 17], [26.5, 20], [27.4, 15], [30, 17]]) put(at, pluck(hz(n), 2.6, 0.55), 0.42); write('night', v, 0.42); }
