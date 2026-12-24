// node make-sounds.mjs : computes every sound of One Longer, One Shorter into assets/sfx.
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
// Seven steps on a wooden bar instrument: the longer the step, the lower and the longer. Any row of them is a tune.
const bar = (f, t, k) => (sin(TAU * f * t) * exp(-t * k) + 0.32 * sin(TAU * f * 3.93 * t) * exp(-t * k * 3.4) + 0.12 * sin(TAU * f * 9.2 * t) * exp(-t * k * 8));
[24, 19, 15, 12, 7, 3, 0].forEach((n, i) => save('step' + (i + 1), 0.34 + i * 0.09, (t) => bar(hz(n), t, 15 - i * 1.5) + (0.12 + i * 0.05) * rnd() * exp(-t * 150) + (i > 3 ? 0.3 * sin(TAU * 74 * t) * exp(-t * 26) : 0), 0.5 + i * 0.03));
{ const n = low(0.5); save('hop', 0.18, (t) => n() * sin(Math.PI * min(1, t / 0.18)) ** 2, 0.2); }
save('lily', 0.34, (t) => sin(TAU * (190 - 160 * t) * t) * exp(-t * 14) + 0.3 * sin(TAU * 520 * t) * exp(-t * 40), 0.44);
{ const n = low(0.7); save('moss', 0.3, (t) => n() * (1 + sin(TAU * (14 + 60 * t) * t)) * exp(-t * 11), 0.3); }
const blip = (t, a, f, d = 0.09) => (t < a || t > a + d ? 0 : sin(TAU * (f + 2600 * (t - a)) * (t - a)) * sin((Math.PI * (t - a)) / d));
{ const n = low(0.24), g = low(0.06); save('splash', 1.1, (t) => n() * 2.2 * min(1, t * 40) * exp(-t * 7) + g() * 3 * exp(-t * 9) + 0.7 * (blip(t, 0.24, 420) + blip(t, 0.36, 560) + blip(t, 0.5, 480) + blip(t, 0.68, 700, 0.07)), 0.62); }
save('more', 0.12, (t) => sin(TAU * (620 + 1800 * t) * t) * exp(-t * 26), 0.22); save('less', 0.12, (t) => sin(TAU * (620 - 1500 * t) * t) * exp(-t * 26), 0.22);
save('put', 0.5, (t) => bar(130, t, 16) + 0.5 * rnd() * exp(-t * 70) + (t > 0.13 ? 0.5 * bar(196, t - 0.13, 22) : 0), 0.6);
save('tap', 0.1, (t) => bar(660, t, 46), 0.26); save('stamp', 0.36, (t) => sin(TAU * 88 * t) * exp(-t * 18) + 0.4 * rnd() * exp(-t * 80), 0.55);
const tune = (l, k) => (t) => l.reduce((s, [a, n]) => s + (t < a ? 0 : bar(hz(n), t - a, k)), 0);
// Cicadas come close for a moment on a sandbank.
const cicada = (t) => sin(TAU * 4100 * t) * (0.5 + 0.5 * sin(TAU * 31 * t)) ** 2 + 0.6 * sin(TAU * 4630 * t) * (0.5 + 0.5 * sin(TAU * 27 * t)) ** 2;
save('bank', 1.8, (t) => 0.16 * cicada(t) * sin((Math.PI * t) / 1.8) ** 2 + tune([[0, 12], [0.1, 19]], 7)(t), 0.4);
save('won', 1.2, tune([[0, 12], [0.12, 15], [0.24, 19], [0.36, 24]], 6), 0.5); save('done', 1.8, tune([[0, 0], [0.16, 7], [0.32, 12], [0.48, 15], [0.8, 19], [0.8, 24]], 4.5), 0.5); save('lost', 1.6, tune([[0, 15], [0.24, 12], [0.48, 7], [0.8, 3]], 5), 0.44);
// Nothing but water over stones and, far away, the cicadas. It closes on itself.
{ const L = 24, N = L * RATE, v = new Float32Array(N), n = low(0.16), g = low(0.55), more = N * 0.2; let w = 0; const swell = (t) => (0.5 - 0.5 * Math.cos((TAU * t) / 12)) ** 2; for (let i = 0; i < N + more; i++) { const t = i / RATE; if (i % 700 === 0) w = 0.5 + 0.5 * abs(rnd()); const x = n() * 0.8 + g() * 0.18 * w + 0.022 * cicada(t % L) * swell(t % L), j = i % N, f = i >= N ? 1 - (i - N) / more : 1; v[j] = i >= N ? v[j] * (1 - f) + x * f : x; }
  for (let k = 0; k < 150; k++) { const o = Math.floor(((rnd() + 1) / 2) * (N - 3000)), f = 380 + (rnd() + 1) * 420, d = 0.05 + (rnd() + 1) * 0.03; for (let j = 0; j < d * RATE; j++) v[o + j] += 0.05 * blip(j / RATE, 0, f, d); } write('river', v, 0.3); }
