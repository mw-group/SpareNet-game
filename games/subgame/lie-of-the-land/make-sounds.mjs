// node make-sounds.mjs : computes every sound of Lie of the Land into assets/sfx.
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
/** Wood under a thumb: a struck bar with a soft tail. */
const bar = (f, len = 1) => (t) => (sin(TAU * f * t) * exp(-t * 6 / len) + 0.32 * sin(TAU * f * 3.0 * t) * exp(-t * 16) + 0.12 * sin(TAU * f * 6.1 * t) * exp(-t * 34) + 0.1 * rnd() * exp(-t * 220));
// Wet clay on a board; the higher the ground, the more solid.
for (let h = 0; h < 6; h++) { const n = low(0.2 - h * 0.015), f = 96 + h * 17; save('lay' + h, 0.34, (t) => sin(TAU * (f * t + 26 * exp(-t * 40) / 40)) * exp(-t * (17 - h)) + n() * 3.2 * exp(-t * (46 - h * 4)) + (h > 3 ? 0.2 * sin(TAU * f * 4.7 * t) * exp(-t * 60) : 0), 0.62); }
save('no', 0.34, (t) => { const f = 210 + 40 * sin(min(1, t / 0.3) * 2.6); return (sin(TAU * f * t) + 0.4 * sin(TAU * 2 * f * t) + 0.16 * sin(TAU * 3 * f * t)) * sin(Math.PI * min(1, t / 0.32)); }, 0.24);
save('take', 0.16, (t) => sin(TAU * (190 * t + 500 * t * t)) * exp(-t * 24) + 0.3 * rnd() * exp(-t * 80), 0.32);
{ const n = low(0.5); save('cut', 0.42, (t) => (n() * 3 * exp(-((t - 0.09) ** 2) * 260) + n() * 2 * exp(-((t - 0.24) ** 2) * 300)) + 0.2 * sin(TAU * 150 * t) * exp(-t * 18), 0.4); }
{ const n = low(0.24); save('throw', 0.4, (t) => n() * 2.4 * exp(-((t - 0.05) ** 2) * 500) + (t > 0.2 ? sin(TAU * 74 * (t - 0.2)) * exp(-(t - 0.2) * 22) + n() * 2 * exp(-(t - 0.2) * 40) : 0), 0.4); }
save('tap', 0.1, bar(523, 0.4), 0.3);
save('count', 0.4, bar(hz(12)), 0.4);
// The river climbs step by step: ten notes of a scale without half steps.
[0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26].forEach((n, i) => save('river' + i, 0.6, (t) => bar(hz(n))(t) + 0.12 * sin(TAU * (900 * t + 1500 * t * t)) * exp(-t * 30), 0.42));
save('lake', 1.1, (t) => [0, 7, 12].reduce((s, n, i) => s + (t < i * 0.07 ? 0 : bar(hz(n), 2)(t - i * 0.07)), 0), 0.46);
save('spring', 0.6, (t) => [0, 0.09, 0.18].reduce((s, at, i) => s + (t < at ? 0 : sin(TAU * ((700 + i * 180) * (t - at) + 1700 * (t - at) ** 2)) * exp(-(t - at) * 24)), 0), 0.32);
save('hole', 0.3, (t) => sin(TAU * (170 * t - 120 * t * t)) * exp(-t * 14) + 0.3 * rnd() * exp(-t * 90), 0.26);
save('house', 0.5, (t) => [0, 0.11].reduce((s, at, i) => s + (t < at ? 0 : bar(260 + i * 90, 0.6)(t - at)), 0), 0.46);
save('won', 2, (t) => [0, 4, 7, 12, 16].reduce((s, n, i) => s + (t < i * 0.13 ? 0 : bar(hz(n + 3), 2.4)(t - i * 0.13)), 0) + (t > 0.8 ? [3, 10, 15, 19].reduce((s, n) => s + bar(hz(n), 3)(t - 0.8), 0) : 0), 0.55);
save('dry', 1.1, (t) => [7, 4].reduce((s, n, i) => s + (t < i * 0.26 ? 0 : bar(hz(n), 1.6)(t - i * 0.26)), 0), 0.36);
{ const n = low(0.6); save('stamp', 0.3, (t) => sin(TAU * 120 * t) * exp(-t * 26) + n() * 1.6 * exp(-t * 60), 0.5); }
save('coin', 0.4, (t) => [0, 0.07].reduce((s, at, i) => s + (t < at ? 0 : (sin(TAU * (1050 + i * 350) * (t - at)) + 0.4 * sin(TAU * (2400 + i * 800) * (t - at))) * exp(-(t - at) * 14)), 0), 0.26);
/** A loop without a seam: what runs over the end is laid over the beginning. */
function loop(name, L, make, peak) { const n = L * RATE, o = round(1.5 * RATE), v = new Float32Array(n); for (let i = 0; i < n + o; i++) { const s = make(i / RATE), a = i < o ? i / o : i >= n ? 1 - (i - n) / o : 1; v[i % n] += s * a; } write(name, v, peak); }
{ const a = low(0.5), b = low(0.06); let c = 0; loop('rain', 6, (t) => { if (rnd() > 0.9986) c = 1; c *= 0.992; return a() * 1.2 + b() * 2.4 + c * sin(TAU * 1300 * t) * 0.07; }, 0.4); }
{ const a = low(0.12), b = low(0.3); let f = 700, q = 0; loop('stream', 6, (t) => { if (rnd() > 0.998) { f = 380 + 420 * abs(rnd()); q = 1; } q *= 0.9988; return a() * 1.7 + b() * 0.4 + q * sin(TAU * f * t * (1 + (1 - q) * 0.02)) * 0.12; }, 0.36); }
// An afternoon under the eaves: a slow tune on wooden bars over long low tones, 32 seconds.
{
  const beat = 1, L = 32, notes = [], bass = [[0, -12], [4, -8], [8, -15], [12, -5], [16, -12], [20, -10], [24, -15], [28, -5]];
  const tune = [[0, 12], [1.5, 16], [2, 19], [4, 14], [5.5, 16], [7, 12], [8, 9], [9.5, 12], [10, 16], [12, 14], [13, 12], [14.5, 7], [16, 12], [17.5, 19], [18, 21], [20, 19], [21, 16], [22.5, 14], [24, 16], [25.5, 12], [26, 9], [28, 14], [29, 11], [30.5, 7]];
  for (const [at, n] of tune) notes.push([at * beat, n, 0.5, 1.5]); for (const [at, n] of tune) if (at % 4 === 0) notes.push([at + 0.75, n + 7, 0.16, 1.2]);
  for (const [at, n] of bass) { notes.push([at, n, 0.62, 3]); notes.push([at + 2, n + 12, 0.24, 2]); notes.push([at + 3, n + 7 + 12, 0.18, 2]); }
  const n = L * RATE, v = new Float32Array(n);
  for (const [at, tone, vol, len] of notes) { const f = hz(tone), m = round(2.8 * RATE), s = round(at * RATE); for (let i = 0; i < m; i++) { const t = i / RATE; v[(s + i) % n] += vol * (sin(TAU * f * t) * exp(-t * 3.4 / len * 1.6) + 0.26 * sin(TAU * f * 3 * t) * exp(-t * 12) + 0.05 * sin(TAU * f * 6.1 * t) * exp(-t * 30)) * min(1, t / 0.004) * min(1, (2.8 - t) / 0.2); } }
  write('eaves', v, 0.42);
}
