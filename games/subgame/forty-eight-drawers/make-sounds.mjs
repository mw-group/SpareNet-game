// node make-sounds.mjs : computes every sound of Forty-Eight Drawers into assets/sfx.
import { mkdirSync, writeFileSync } from 'node:fs';
const RATE = 20000, dir = new URL('./assets/sfx/', import.meta.url), TAU = Math.PI * 2, { sin, exp, abs, min, max, round } = Math;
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
const wood = (f, t, k) => (sin(TAU * f * t) + 0.5 * sin(TAU * f * 2.7 * t) * exp(-t * k) + 0.25 * sin(TAU * f * 5.1 * t) * exp(-t * 2 * k)) * exp(-t * k);
// A drawer slides on wood and stops; every row of the wall has its own height.
for (let r = 0; r < 6; r++) { const n = low(0.16 + (5 - r) * 0.035), f = 330 - r * 38; save('open' + r, 0.34, (t) => n() * 2.6 * sin(Math.PI * min(1, t / 0.17)) * (t < 0.17 ? 1 : 0) + (t > 0.15 ? 0.7 * wood(f, t - 0.15, 32) : 0), 0.46); }
{ const n = low(0.14); save('shut', 0.3, (t) => n() * 2 * sin(Math.PI * min(1, t / 0.13)) * (t < 0.13 ? 1 : 0) + (t > 0.12 ? wood(150, t - 0.12, 34) : 0), 0.4); }
save('put', 0.26, (t) => wood(210, t, 30) + 0.3 * rnd() * exp(-t * 130), 0.46);
save('yes', 0.8, ((c) => (t) => 0.6 * wood(260, t, 28) + (t > 0.06 ? c(t - 0.06) : 0))(chord([8, 15], 0.09, 0.7, 0.5)), 0.5);
save('no', 0.2, (t) => wood(120, t, 30), 0.36);
save('door', 1, (t) => [0, 0.16, 0.36].reduce((s, a, i) => s + (t < a ? 0 : (sin(TAU * (1560 + i * 90) * (t - a)) + 0.4 * sin(TAU * (3900 + i * 60) * (t - a))) * exp(-(t - a) * 7) * (1 - i * 0.25)), 0), 0.24);
save('coin', 0.36, (t) => [0, 0.07].reduce((s, a, i) => s + (t < a ? 0 : (sin(TAU * (1320 + i * 440) * (t - a)) + 0.4 * sin(TAU * (3300 + i * 500) * (t - a))) * exp(-(t - a) * 18)), 0), 0.24);
save('heel', 0.12, (t) => wood(300, t, 60) + 0.2 * rnd() * exp(-t * 240), 0.3);
save('tap', 0.1, (t) => wood(420, t, 55), 0.3);
save('stamp', 0.4, (t) => wood(95, t, 18) + 0.4 * rnd() * exp(-t * 80), 0.55);
save('buy', 0.7, chord([12, 15, 20], 0.07, 0.6), 0.4);
save('won', 2, ((a, b) => (t) => a(t) + (t > 0.5 ? b(t - 0.5) : 0))(chord([-4, 3, 8], 0.07, 1.1, 0.4), chord([1, 5, 10, 12, 17], 0.08, 1.4, 0.4)), 0.56);
save('lost', 1.3, chord([5, 1, -2], 0.24, 0.9, 0.35), 0.42);
// An old street in the afternoon: a slow three-step on a muted zither, 36 seconds. The second piece is the same street in the rain.
for (const wet of [false, true]) {
  const B = 0.5, L = wet ? 24 : 36, N = L * RATE, v = new Float32Array(N), put = (at, n, vol, len = 1.6, soft = 0.35) => { const s = pluck(hz(n), len, soft), o = round(at * RATE); for (let i = 0; i < s.length; i++) v[(o + i) % N] += s[i] * vol * min(1, (s.length - i) / 2400); };
  const bars = [[-14, -2, 3], [-14, 1, 5], [-9, 0, 7], [-9, -2, 3], [-16, -4, 3], [-16, 0, 5], [-11, 1, 5], [-14, -2, 3]];
  for (let r = 0; r < (wet ? 2 : 3); r++) bars.forEach((c, i) => { const t = (r * 8 + i) * 3 * B; put(t, c[0], 0.85, 2.2, 0.22); if (!wet || i % 2) { put(t + B, c[1], 0.34, 1, 0.3); put(t + 2 * B, c[2], 0.3, 1, 0.3); } });
  const tune = [[0, 15], [2, 17], [3, 13], [6, 12], [8, 10], [9, 10], [12, 8], [14, 12], [15, 10], [18, 8], [20, 5], [21, 3], [24, 15], [26, 17], [27, 20], [30, 17], [32, 15], [33, 13], [36, 12], [39, 10], [42, 13], [45, 10], [48, 8], [50, 10], [51, 12], [54, 15], [57, 13], [60, 12], [62, 10], [63, 5], [66, 8], [69, 3]];
  tune.forEach(([at, n], i) => { if (!wet || (i % 3 !== 1 && at < 46)) put(at * B, n, wet ? 0.42 : 0.6, 2, 0.6); });
  if (wet) { const n = low(0.5), g = low(0.004); let w = 0; for (let i = 0; i < N; i++) { const e = min(1, min(i, N - i) / 6000); w = n() * 0.09 * (1 + g() * 6); v[i] += w * (0.6 + 0.4 * e); } for (let i = 0; i < 90; i++) { const o = Math.floor((rnd() + 1) / 2 * (N - 3000)), f = 900 + (rnd() + 1) * 500; for (let j = 0; j < 2400; j++) v[o + j] += 0.09 * sin(TAU * (f + j * 0.25) * j / RATE) * exp(-j / 420); } }
  write(wet ? 'rain' : 'afternoon', v, 0.44);
}
