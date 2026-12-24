// node make-sounds.mjs : computes every sound of Last One Dry into assets/sfx.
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
// Old machines: square waves, a bit of noise, nothing smooth.
const sq = (f, t, d = 0.5) => (((f * t) % 1) + 1) % 1 < d ? 1 : -1, step = (v, n) => Math.round(v * n) / n;
/** Noise that changes only `f` times a second. */
const grit = (f) => { let c = 0, last = -1; return (t) => { const k = Math.floor(t * f); if (k !== last) { last = k; c = rnd(); } return c; }; };
save('tap', 0.06, (t) => sq(880, t, 0.25) * exp(-t * 50), 0.16); save('tick', 0.07, (t) => sq(1320, t, 0.12) * exp(-t * 60), 0.16);
save('hop', 0.24, (t) => sq(220 + 900 * t, t, 0.5) * exp(-t * 9), 0.22);
{ const g = grit(1400); save('stomp', 0.26, (t) => step(sin(TAU * (150 - 340 * t) * t), 6) * exp(-t * 13) + 0.6 * g(t) * exp(-t * 34), 0.5); }
{ const g = grit(5200); save('ride', 0.3, (t) => g(t) * (((t * 14) % 1) < 0.45 ? 1 : 0.1) * exp(-t * 6) + 0.25 * sq(300, t, 0.3) * (((t * 14) % 1) < 0.3 ? 1 : 0), 0.24); }
save('dig', 0.36, (t) => sq(520 - 780 * t + 24 * sin(TAU * 30 * t), t, 0.4) * exp(-t * 5), 0.24);
save('wobble', 0.34, (t) => sq(330 + 90 * sin(TAU * 7 * t), t, 0.3) * exp(-t * 5), 0.16); save('save', 0.42, (t) => sq(hz([3, 7, 10, 15][min(3, Math.floor(t / 0.08))]), t, 0.3) * exp(-max(0, t - 0.24) * 12), 0.24);
{ const g = grit(9000), h = grit(1800); save('splash', 0.95, (t) => (t < 0.2 ? g(t) : h(t)) * exp(-t * 4.4) + 0.5 * step(sin(TAU * (240 - 300 * t) * t), 5) * exp(-t * 12), 0.55); }
save('plop', 0.2, (t) => sin(TAU * (300 + 1500 * t) * t) * exp(-t * 16), 0.34);
const line = (l, d = 0.4) => (t) => l.reduce((s, [a, n, k]) => s + (t < a || t > a + k ? 0 : sq(hz(n), t, d) * exp(-(t - a) * 3.2)), 0);
save('won', 1.5, line([[0, 7, 0.12], [0.13, 12, 0.12], [0.26, 16, 0.12], [0.39, 19, 0.24], [0.65, 16, 0.12], [0.78, 24, 0.6]]), 0.26); save('lost', 1.4, line([[0, 12, 0.2], [0.22, 11, 0.2], [0.44, 10, 0.2], [0.66, 9, 0.6]], 0.25), 0.22);
// Between the matches a mouth organ: two reeds a little apart. 25.6 s, closes on itself.
{ const B = 0.4, L = 64 * B, N = round(L * RATE), v = new Float32Array(N), reed = (at, n, len, vol) => { const o = round(at * RATE), c = round(len * RATE), f = hz(n); for (let i = 0; i < c; i++) { const t = i / RATE, e = min(1, t / 0.03) * min(1, (len - t) / 0.06), b = 1 + 0.004 * sin(TAU * 5.2 * t) * min(1, t * 2); v[(o + i) % N] += vol * e * (0.6 * sq(f * b, t, 0.36) + 0.5 * sq(f * 1.006 * b, t, 0.3) + 0.4 * sin(TAU * f * t)); } };
  const tune = [[0, 7, 1.5], [1.5, 9, 0.5], [2, 12, 2], [4, 16, 1.5], [5.5, 14, 0.5], [6, 12, 2], [8, 14, 1.5], [9.5, 12, 0.5], [10, 9, 2], [12, 7, 3.4], [16, 7, 1.5], [17.5, 9, 0.5], [18, 12, 2], [20, 16, 1], [21, 19, 1], [22, 16, 2], [24, 14, 1], [25, 16, 1], [26, 14, 1], [27, 9, 1], [28, 12, 3.4], [32, 21, 1.5], [33.5, 19, 0.5], [34, 16, 2], [36, 19, 1.5], [37.5, 16, 0.5], [38, 14, 2], [40, 12, 1], [41, 14, 1], [42, 16, 1], [43, 12, 1], [44, 14, 3.4], [48, 7, 1.5], [49.5, 9, 0.5], [50, 12, 2], [52, 16, 1], [53, 19, 1], [54, 16, 2], [56, 14, 1], [57, 12, 1], [58, 9, 1], [59, 7, 1], [60, 12, 3.4]];
  for (const [b, n, l] of tune) reed(b * B, n, l * B * 0.94, 0.3); for (let k = 0; k < 32; k++) { const c = [0, 0, 5, 0, 0, 0, 7, 0, 5, 0, 7, 7, 0, 0, 7, 0][Math.floor(k / 2)]; reed(k * 2 * B, c - 12, 0.3, 0.24); reed((k * 2 + 1) * B, c, 0.14, 0.12); reed((k * 2 + 1) * B, c + 4 + (c === 5 ? 0 : 0), 0.14, 0.12); } write('mouth', v, 0.26); }
// Under the match only the river. 12 s.
{ const L = 12, N = L * RATE, v = new Float32Array(N), n = low(0.2), g = grit(3000), more = N * 0.2; for (let i = 0; i < N + more; i++) { const t = i / RATE, x = n() * (0.7 + 0.3 * sin((TAU * t) / 3)) + 0.05 * g(t) * max(0, sin(TAU * t * 1.25)) ** 6, j = i % N, f = i >= N ? 1 - (i - N) / more : 1; v[j] = i >= N ? v[j] * (1 - f) + x * f : x; } write('river', v, 0.2); }
