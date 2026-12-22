// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/tidelight/make-sounds.mjs
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets', 'sfx');
mkdirSync(out, { recursive: true });

let seed = 7;
const noise = () => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return (seed / 4294967296) * 2 - 1; };
const TAU = Math.PI * 2;

/** `fn(t, i)` returns the sample at time t. The peak is normalised, the last 5 ms fade out. */
function save(name, seconds, fn, peak = 0.8, fade = true) {
  const n = Math.floor(seconds * RATE), data = new Float64Array(n);
  let top = 0;
  for (let i = 0; i < n; i++) { data[i] = fn(i / RATE, i); top = Math.max(top, Math.abs(data[i])); }
  const buf = Buffer.alloc(44 + n * 2);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 2, 4); buf.write('WAVEfmt ', 8);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(RATE, 24); buf.writeUInt32LE(RATE * 2, 28); buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * 2, 40);
  const tail = RATE * 0.005;
  for (let i = 0; i < n; i++) buf.writeInt16LE(Math.round((data[i] / (top || 1)) * peak * (fade ? Math.min(1, (n - i) / tail) : 1) * 32767), 44 + i * 2);
  writeFileSync(join(out, name + '.wav'), buf);
}

/** Tone whose pitch glides from f0 to f1. Phase is the integral of the pitch. */
const glide = (f0, f1, dur) => (t) => Math.sin(TAU * (f0 * t + ((f1 - f0) * t * t) / (2 * dur)));
const decay = (t, k) => Math.exp(-t * k);
/** Noise through a one-pole low-pass filter. */
const soft = (amount) => { let y = 0; return () => (y += (noise() - y) * amount); };
/** A plucked string: soft attack, harmonics that die faster the higher they are. */
const pluck = (t, f, k = 4) => (t < 0 ? 0 : Math.min(1, t * 400) * (Math.sin(TAU * f * t) * decay(t, k) + 0.5 * Math.sin(TAU * f * 2 * t) * decay(t, k * 1.8) + 0.25 * Math.sin(TAU * f * 3 * t) * decay(t, k * 3)));
const bell = (t, f, k = 5) => (t < 0 ? 0 : (Math.sin(TAU * f * t) + 0.5 * Math.sin(TAU * f * 2.76 * t) * decay(t, 4) + 0.25 * Math.sin(TAU * f * 5.4 * t) * decay(t, 9)) * decay(t, k));

[784, 880, 1046.5, 1174.7, 1318.5, 1568].forEach((f, i) => save('light' + (i + 1), 0.2, (t) => bell(t, f, 18) + 0.4 * bell(t - 0.03, f * 1.5, 22), 0.55));
{ const s = soft(0.5); save('step', 0.08, (t) => s() * Math.sin((Math.PI * t) / 0.08) * decay(t, 18), 0.45); }
{ const s = soft(0.4), g = glide(300, 720, 0.2); save('jump', 0.2, (t) => g(t) * decay(t, 11) + 0.25 * s() * decay(t, 14), 0.55); }
{ const s = soft(0.3); save('slide', 0.34, (t) => s() * Math.min(1, t * 40) * decay(t, 7), 0.55); }
{ const s = soft(0.35), g = glide(190, 62, 0.26); save('hit', 0.3, (t) => g(t) * decay(t, 12) + 0.8 * s() * decay(t, 24), 0.85); }
{ const s = soft(0.45), b = soft(0.08); save('splash', 0.7, (t) => s() * Math.min(1, t * 60) * decay(t, 8) + 1.6 * b() * decay(t, 5), 0.8); }
{ const g = glide(500, 1500, 0.09); save('pop', 0.16, (t) => g(t) * decay(t, 24), 0.7); }
save('gift', 0.65, (t) => [587.3, 784, 987.8, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.06, f, 7), 0), 0.7);
save('ready', 0.8, (t) => [784, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.13, f, 5), 0), 0.65);
{ const s = soft(0.05); save('lamp', 2.2, (t) => [392, 493.9, 587.3, 784, 987.8, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.09, f, 2.2), 0) + 0.7 * s() * Math.min(1, t * 6) * decay(t, 2.4)); }
save('goal', 0.7, (t) => [659.3, 784, 1046.5].reduce((n, f, i) => n + pluck(t - i * 0.08, f, 6), 0), 0.7);
{ const a = soft(0.35), b = soft(0.05); save('wave', 2, (t) => (a() * 0.8 + 3 * b()) * Math.min(1, t * 1.6) * decay(Math.max(0, t - 0.7), 2.4), 0.9); }
save('tap', 0.07, (t) => Math.sin(TAU * 700 * t) * decay(t, 60), 0.6);

// Running theme in G, 132 beats a minute: marimba-like plucks over a light drum, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 60 / 132, BARS = 12, LENGTH = BEAT * 4 * BARS;
  const note = (n) => 196 * Math.pow(2, n / 12); // half steps above G3
  const chords = [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14], [0, 4, 7], [4, 7, 11], [5, 9, 12], [2, 7, 11], [9, 12, 16], [4, 7, 11], [5, 9, 12], [7, 11, 14]];
  // [bar, beat, half steps]
  const tune = [
    [0, 0, 16], [0, 1, 19], [0, 1.5, 21], [0, 2.5, 19], [1, 0, 16], [1, 1.5, 14], [1, 2, 12], [2, 0, 9], [2, 0.5, 12], [2, 1.5, 14], [2, 2.5, 16], [3, 0, 14], [3, 2, 11], [3, 3, 14],
    [4, 0, 16], [4, 1, 19], [4, 1.5, 21], [4, 2.5, 24], [5, 0, 23], [5, 1.5, 19], [5, 2.5, 16], [6, 0, 21], [6, 1, 19], [6, 1.5, 16], [6, 2.5, 14], [7, 0, 14], [7, 1.5, 16], [7, 2, 14],
    [8, 0, 21], [8, 0.5, 21], [8, 1.5, 19], [8, 2.5, 21], [9, 0, 19], [9, 1.5, 16], [9, 3, 14], [10, 0, 12], [10, 0.5, 14], [10, 1.5, 16], [10, 2.5, 19], [11, 0, 14], [11, 1, 16], [11, 2, 19], [11, 3, 14],
  ];
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  for (const [bar, beat, h] of tune) add((bar * 4 + beat) * BEAT, 1.1, (t) => pluck(t, note(h), 6) + 0.18 * bell(t, note(h + 12), 9), 0.42);
  chords.forEach((c, bar) => {
    const at = bar * 4 * BEAT;
    [0, 1.5, 3].forEach((b) => add(at + b * BEAT, 0.8, (t) => pluck(t, note(c[0] - 24), 5), 0.55));
    for (let q = 0; q < 8; q++) add(at + (q / 2) * BEAT, 0.5, (t) => pluck(t, note(c[[0, 1, 2, 1, 0, 2, 1, 2][q]]), 9), q % 2 ? 0.13 : 0.18);
    for (const b of [0, 2]) { const g = glide(120, 48, 0.2); add(at + b * BEAT, 0.22, (t) => g(t) * decay(t, 14), 0.75); }
    for (const b of [1, 3]) { const s = soft(0.75); add(at + b * BEAT, 0.12, (t) => s() * decay(t, 34), 0.24); }
    for (let q = 0; q < 8; q++) { const s = soft(0.95); add(at + (q / 2) * BEAT, 0.04, (t) => s() * decay(t, 110), q % 2 ? 0.1 : 0.05); }
  });
  save('run', LENGTH, (_t, i) => mix[i], 0.75, false);
}
console.log('sounds written to ' + out);
