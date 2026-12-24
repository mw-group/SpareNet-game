// node make-sounds.mjs : computes every sound of Clothesline Yard into assets/sfx.
import { mkdirSync, writeFileSync } from 'node:fs';
const RATE = 24000, dir = new URL('./assets/sfx/', import.meta.url), TAU = Math.PI * 2, { sin, exp, abs, min, max, round } = Math;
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
// The pulley: one click a peg, a little higher the further the line has gone.
for (let k = 1; k <= 5; k++) save('click' + k, 0.12, (t) => sin(TAU * (620 + k * 70) * t) * exp(-t * 60) + 0.5 * sin(TAU * (1650 + k * 130) * t) * exp(-t * 110) + 0.3 * rnd() * exp(-t * 300), 0.3);
// Two socks patted together, then counted up a scale.
{ const n = low(0.35); save('clap', 0.16, (t) => n() * 3 * exp(-t * 46) + 0.5 * sin(TAU * 170 * t) * exp(-t * 40), 0.42); }
[0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19].forEach((n, i) => { const s = string(hz(n + 8), 0.7, 0.7), u = string(hz(n + 20), 0.7, 0.9); save('pair' + i, 0.7, (t) => s(t) + 0.4 * u(t), 0.5); });
{ const n = low(0.12); save('air', 0.45, (t) => n() * sin(Math.PI * min(1, t / 0.45)) ** 2, 0.22); }
{ const n = low(0.09); save('gust', 1.1, (t) => n() * (sin(Math.PI * min(1, t / 1.1)) ** 2 + 0.3 * sin(Math.PI * min(1, t / 0.5))), 0.4); }
save('drip', 0.3, (t) => sin(TAU * (760 * t + 1900 * t * t)) * exp(-t * 22), 0.32);
save('clip', 0.18, (t) => [0, 0.05].reduce((s, a) => s + (t < a ? 0 : sin(TAU * 420 * (t - a)) * exp(-(t - a) * 70) + 0.4 * rnd() * exp(-(t - a) * 260)), 0), 0.4);
{ const n = low(0.4); save('flip', 0.26, (t) => n() * 2 * sin(Math.PI * min(1, t / 0.24)) + 0.4 * sin(TAU * (300 * t + 700 * t * t)) * exp(-t * 14), 0.34); }
save('tap', 0.09, (t) => sin(TAU * 330 * t) * exp(-t * 60) + 0.3 * rnd() * exp(-t * 200), 0.3);
const chord = (l, gap, len) => { const all = l.map((n) => string(hz(n), len, 0.6)); return (t) => all.reduce((s, f, i) => s + (t < i * gap ? 0 : f(t - i * gap)), 0); };
save('won', 2.2, ((a, b) => (t) => a(t) + (t > 0.62 ? b(t - 0.62) : 0))(chord([-4, 3, 8, 12], 0.05, 1), chord([1, 5, 8, 13, 17, 20], 0.06, 1.5)), 0.6);
save('lost', 1.2, chord([3, 0, -4], 0.2, 0.8), 0.4);
save('coin', 0.4, (t) => [0, 0.08].reduce((s, a, i) => s + (t < a ? 0 : (sin(TAU * (880 + i * 330) * (t - a)) + 0.3 * sin(TAU * (2200 + i * 700) * (t - a))) * exp(-(t - a) * 16)), 0), 0.26);
save('gift', 1.2, chord([8, 12, 15, 20], 0.09, 0.9), 0.46);
save('flower', 1, chord([13, 17, 20, 25], 0.05, 0.8), 0.46);
// A morning with nothing to do: a small guitar in F, off the beat, 32 seconds.
{
  const B = 0.5, L = 32, N = L * RATE, v = new Float32Array(N), put = (at, n, vol, len = 1.4, soft = 0.5) => { const s = pluck(hz(n), len, soft), o = round(at * RATE); for (let i = 0; i < s.length; i++) v[(o + i) % N] += s[i] * vol * min(1, (s.length - i) / 2400); };
  const F = [-4, 0, 3, 8], D = [-7, 0, 5, 8], G = [-2, 1, 5, 10], Cc = [-9, 0, 7, 10], A = [0, 3, 7, 12];
  [F, D, G, Cc, F, A, G, Cc, D, D, G, G, F, D, Cc, F].forEach((c, bar) => { const t = bar * 4 * B; put(t, c[0] - 12, 0.9, 1.9, 0.3); put(t + 2 * B, c[1] - 12 + (bar % 2 ? 0 : 5), 0.55, 1.4, 0.3); for (const [o, e] of [[1.12, 0.3], [2.62, 0.2], [3.12, 0.3]]) c.slice(1).forEach((n, i) => put(t + o * B + i * 0.016, n, e, 0.7, 0.45)); });
  const tune = [[0, 15], [1.6, 17], [2, 20], [3.6, 17], [4, 15], [6, 12], [8, 13], [9.6, 15], [10, 17], [12, 15], [13.6, 13], [14, 10], [16, 20], [17.6, 22], [18, 24], [20, 19], [22, 15], [24, 17], [25.6, 15], [26, 13], [28, 12], [29.6, 13], [30, 15], [34, 17], [35.6, 17], [36, 20], [38, 17], [40, 22], [41.6, 20], [42, 17], [44, 13], [48, 15], [49.6, 17], [50, 20], [52, 17], [54, 12], [56, 10], [57.6, 13], [58, 12], [60, 8]];
  for (const [at, n] of tune) put(at * B, n, 0.62, 1.7, 0.75);
  write('morning', v, 0.46);
}
