// node make-sounds.mjs : computes every sound of Ice to Share into assets/sfx.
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
const chord = (l, gap, len, soft = 0.6) => { const all = l.map((n) => string(hz(n), len, soft)); return (t) => all.reduce((s, f, i) => s + (t < i * gap ? 0 : f(t - i * gap)), 0); };
const bell = (f, t, k) => (sin(TAU * f * t) + 0.35 * sin(TAU * f * 2.76 * t) * exp(-t * k)) * exp(-t * k);
{ const n = low(0.6); save('crack', 0.5, (t) => (n() * 2.4 + rnd() * 0.5) * exp(-t * 42) + 0.8 * sin(TAU * (900 * t - 1300 * t * t)) * exp(-t * 30) + (t > 0.09 ? 0.6 * rnd() * exp(-(t - 0.09) * 90) : 0) + 0.16 * bell(1900, t, 9), 0.5); }
save('snap', 0.14, (t) => rnd() * exp(-t * 160) + 0.5 * sin(TAU * 1300 * t) * exp(-t * 70), 0.3);
[0, 2, 4, 7, 9, 12].forEach((n, i) => { const w = low(0.3); save('hop' + i, 0.2, (t) => sin(TAU * hz(n) * (t + 0.5 * t * t)) * exp(-t * 24) + w() * 1.6 * exp(-t * 60), 0.42); });
save('just', 1.4, chord([8, 12, 15, 20, 24], 0.07, 1.1, 0.9), 0.52);
save('land', 0.7, chord([8, 12], 0.09, 0.6), 0.4);
{ const n = low(0.7); save('crumble', 0.8, (t) => [0, 0.06, 0.13, 0.17, 0.26, 0.38].reduce((s, a, i) => s + (t < a ? 0 : (n() * 1.4 + 0.3 * sin(TAU * (1500 + i * 210) * (t - a))) * exp(-(t - a) * 48)), 0), 0.38); }
save('drip', 0.5, (t) => [0, 0.17].reduce((s, a, i) => s + (t < a ? 0 : sin(TAU * ((700 + i * 160) * (t - a) + 1700 * (t - a) ** 2)) * exp(-(t - a) * 22)), 0), 0.28);
{ const n = low(0.07); save('float', 1.1, (t) => n() * sin(Math.PI * min(1, t / 1.1)) ** 2, 0.26); }
save('freeze', 1.3, (t) => [20, 24, 27, 32, 36].reduce((s, n, i) => s + (t < i * 0.06 ? 0 : bell(hz(n), t - i * 0.06, 5)), 0), 0.34);
save('choir', 1.6, (t) => [8, 12, 15].reduce((s, n) => { const f = hz(n) * (1 + 0.006 * sin(TAU * 5 * t)); return s + sin(TAU * f * t) + 0.4 * sin(TAU * f * 2 * t) + 0.22 * sin(TAU * f * 3 * t); }, 0) * sin(Math.PI * min(1, t / 1.6)) ** 0.7, 0.4);
save('whale', 2.4, (t) => { const f = 150 + 60 * sin(TAU * 0.35 * t); return (sin(TAU * f * t) + 0.3 * sin(TAU * 2 * f * t)) * sin(Math.PI * min(1, t / 2.4)) ** 1.4; }, 0.42);
save('shore', 2.4, ((a, b) => (t) => a(t) + (t > 0.6 ? b(t - 0.6) : 0))(chord([-4, 3, 8, 12], 0.06, 1.2), chord([1, 8, 13, 17, 20, 25], 0.07, 1.7)), 0.58);
save('tap', 0.12, (t) => bell(1250, t, 40) + 0.2 * rnd() * exp(-t * 200), 0.24);
save('buy', 0.5, (t) => [0, 0.09].reduce((s, a, i) => s + (t < a ? 0 : bell(hz(20 + i * 7), t - a, 12)), 0), 0.3);
// The night: long soft pads, a few glassy notes far apart, 40 seconds.
{
  const L = 40, N = L * RATE, v = new Float32Array(N), add = (at, len, fn) => { const o = round(at * RATE), n = round(len * RATE); for (let i = 0; i < n; i++) v[(o + i) % N] += fn(i / RATE); };
  const C = [[-16, -4, 3, 8, 14], [-14, -2, 5, 10, 13], [-19, -7, 0, 5, 12], [-21, -4, 3, 7, 12], [-16, -4, 5, 8, 12], [-14, -2, 1, 8, 13], [-19, 0, 5, 8, 15], [-21, -2, 3, 7, 10]];
  C.forEach((c, i) => c.forEach((n, k) => { const f = hz(n); add(i * 5, 6.4, (t) => { const e = sin(Math.PI * t / 6.4) ** 1.5 * (k ? 0.16 : 0.3); return e * (sin(TAU * f * t) + 0.5 * sin(TAU * f * 1.003 * t + 1) + 0.18 * sin(TAU * f * 2 * t)); }); }));
  for (const [at, n] of [[0.6, 20], [1.9, 24], [3.1, 27], [5.7, 25], [7.4, 22], [10.4, 24], [11.6, 20], [13.2, 17], [15.8, 19], [17.2, 22], [18.4, 27], [20.6, 29], [21.8, 27], [23.6, 24], [25.8, 25], [27.8, 20], [30.5, 17], [31.7, 20], [33.2, 24], [35.7, 22], [37.6, 19]]) add(at, 2.6, (t) => 0.3 * bell(hz(n), t, 2.4) * min(1, t / 0.006) * min(1, (2.6 - t) / 0.2));
  write('night', v, 0.44);
}
