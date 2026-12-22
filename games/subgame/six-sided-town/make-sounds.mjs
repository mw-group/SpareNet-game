// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/six-sided-town/make-sounds.mjs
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

save('tap', 0.07, (t) => Math.sin(TAU * 620 * t) * decay(t, 60), 0.6);
{ const a = soft(0.35); save('step1', 0.1, (t) => a() * decay(t, 60) + 0.5 * Math.sin(TAU * 210 * t) * decay(t, 50), 0.5); }
{ const a = soft(0.28); save('step2', 0.1, (t) => a() * decay(t, 60) + 0.5 * Math.sin(TAU * 180 * t) * decay(t, 50), 0.5); }
{ const g = glide(330, 660, 0.3); save('over', 0.42, (t) => g(t) * Math.sin((Math.PI * t) / 0.42) * 0.6 + 0.4 * bell(t - 0.22, 880, 12), 0.5); }
{ const a = soft(0.12); save('push', 0.24, (t) => 2 * a() * Math.sin((Math.PI * t) / 0.24) + 0.4 * Math.sin(TAU * 120 * t) * decay(t, 18), 0.6); }
{ const a = soft(0.5); save('slide', 0.6, (t) => a() * Math.sin((Math.PI * t) / 0.6) * 0.5 + 0.25 * Math.sin(TAU * (1400 - 700 * t) * t) * decay(t, 5), 0.5); }
{ const a = soft(0.1); save('bump', 0.16, (t) => a() * decay(t, 30) + Math.sin(TAU * 110 * t) * decay(t, 28), 0.7); }
{ const a = soft(0.18); save('splash', 0.7, (t) => 2 * a() * decay(t, 7) + 0.4 * Math.sin(TAU * (300 + 500 * t) * t) * decay(t, 9), 0.75); }
save('open', 0.45, (t) => [523.3, 784].reduce((n, f, i) => n + bell(t - i * 0.09, f, 9), 0), 0.55);
save('shut', 0.4, (t) => [587.3, 392].reduce((n, f, i) => n + bell(t - i * 0.09, f, 10), 0), 0.5);
save('home', 0.9, (t) => [659.3, 830.6, 987.8, 1318.5].reduce((n, f, i) => n + bell(t - i * 0.07, f, 6), 0), 0.65);
{ const g = glide(620, 330, 0.16); save('undo', 0.18, (t) => g(t) * decay(t, 14), 0.5); }
save('win', 1.8, (t) => [440, 554.4, 659.3, 880, 1108.7, 1318.5].reduce((n, f, i) => n + bell(t - i * 0.11, f, 3), 0));

// The tune of the town: a slow music box in three-four time, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.5, BARS = 16, LENGTH = BEAT * 3 * BARS, A = 440, S = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]; // A major
  // One list per bar: [beat, scale step]
  const tune = [
    [[0, 2], [1, 4], [2, 7]], [[0, 6], [2, 4]], [[0, 5], [1, 3], [2, 5]], [[0, 4]], [[0, 2], [1, 4], [2, 5]], [[0, 4], [1, 2], [2, 1]], [[0, 3], [1, 2], [2, 1]], [[0, 0], [2, 1]],
    [[0, 2], [1, 4], [2, 7]], [[0, 9], [2, 8]], [[0, 7], [1, 5], [2, 7]], [[0, 4], [2, 5]], [[0, 3], [1, 5], [2, 7]], [[0, 6], [1, 4], [2, 1]], [[0, 2], [1, 1], [2, 6]], [[0, 7]],
  ];
  const chords = [[0, 4, 7], [4, 7, 11], [5, 9, 0], [0, 4, 7], [9, 0, 4], [0, 4, 7], [2, 5, 9], [7, 11, 2], [0, 4, 7], [9, 0, 4], [5, 9, 0], [0, 4, 7], [2, 5, 9], [4, 8, 11], [7, 11, 2], [0, 4, 7]]; // half tones from A
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  const half = (k, octave) => A * Math.pow(2, k / 12 + octave);
  tune.forEach((list, bar) => {
    const at = bar * 3 * BEAT, c = chords[bar];
    for (const [beat, step] of list) add(at + beat * BEAT, 2, (t) => bell(t, A * Math.pow(2, S[step] / 12), 3.2), 0.3);
    add(at, 1.6, (t) => pluck(t, half(c[0], -2), 2.2), 0.5);
    for (const beat of [1, 2]) for (const k of c) add(at + beat * BEAT, 0.8, (t) => pluck(t, half(k, -1), 6), 0.13);
  });
  save('town', LENGTH, (_t, i) => mix[i], 0.65, false);
}
console.log('sounds written to ' + out);
