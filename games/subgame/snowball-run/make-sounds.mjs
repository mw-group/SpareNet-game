// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/snowball-run/make-sounds.mjs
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

save('tap', 0.07, (t) => Math.sin(TAU * 700 * t) * decay(t, 60), 0.6);
[1046.5, 1174.7, 1318.5, 1568, 1760, 2093].forEach((f, i) => save('bell' + (i + 1), 0.4, (t) => bell(t, f, 11) + 0.4 * bell(t - 0.03, f * 1.5, 14), 0.5));
save('gold', 0.8, (t) => [1318.5, 1760, 2637].reduce((n, f, i) => n + bell(t - i * 0.06, f, 6), 0), 0.6);
{ const a = soft(0.5), b = soft(0.12); save('wood', 0.35, (t) => a() * decay(t, 28) + 1.6 * b() * decay(t, 14) + 0.7 * Math.sin(TAU * 140 * t) * decay(t, 24) + 0.5 * a() * (t > 0.07 ? decay(t - 0.07, 40) : 0), 0.85); }
{ const a = soft(0.9); save('ice', 0.6, (t) => a() * decay(t, 30) + [2100, 2930, 3710, 2480].reduce((n, f, i) => n + 0.6 * bell(t - i * 0.045, f, 18), 0), 0.75); }
{ const a = soft(0.15), g = glide(190, 70, 0.25); save('dent', 0.3, (t) => 1.8 * a() * decay(t, 15) + g(t) * decay(t, 16), 0.85); }
{ const a = soft(0.3), b = soft(0.05); save('burst', 0.7, (t) => a() * decay(t, 9) + 2.4 * b() * decay(t, 6), 0.85); }
save('star', 0.7, (t) => [784, 1046.5, 1568].reduce((n, f, i) => n + bell(t - i * 0.07, f, 6), 0), 0.6);
{ const a = soft(0.2); save('arrive', 0.9, (t) => a() * Math.sin((Math.PI * t) / 0.9) + 0.4 * bell(t, 659.3, 5) + 0.4 * bell(t - 0.12, 987.8, 5), 0.6); }
save('win', 1.7, (t) => [523.3, 659.3, 784, 1046.5, 1318.5, 1568].reduce((n, f, i) => n + bell(t - i * 0.1, f, 3), 0));
save('odd', 0.9, (t) => [523.3, 466.2, 392].reduce((n, f, i) => n + pluck(t - i * 0.18, f, 6), 0), 0.7);
save('lose', 1.3, (t) => [440, 392, 349.2, 293.7].reduce((n, f, i) => n + pluck(t - i * 0.19, f, 3.6), 0));

// The tune of the slope: a sleigh in four-four time with bells on every beat, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.4, BARS = 16, LENGTH = BEAT * 4 * BARS, F = 349.2, S = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]; // F major
  const f = (step) => F * Math.pow(2, S[step] / 12);
  // One list per bar: [beat, scale step]
  const tune = [
    [[0, 4], [1, 7], [1.5, 6], [2, 7], [3, 4]], [[0, 5], [1, 4], [2, 2]], [[0, 3], [1, 5], [1.5, 4], [2, 5], [3, 3]], [[0, 4], [2, 1]],
    [[0, 4], [1, 7], [1.5, 6], [2, 7], [3, 9]], [[0, 8], [1, 7], [2, 5]], [[0, 3], [1, 4], [2, 5], [3, 6]], [[0, 7]],
    [[0, 9], [1, 8], [1.5, 7], [2, 8]], [[0, 7], [1, 5], [2, 4]], [[0, 5], [1, 4], [1.5, 3], [2, 5]], [[0, 4], [2, 2]],
    [[0, 3], [1, 5], [2, 7], [3, 5]], [[0, 4], [1, 2], [2, 4], [3, 7]], [[0, 5], [1, 3], [2, 1], [3, 6]], [[0, 7], [2, 0]],
  ];
  const chords = [[0, 4, 7], [9, 0, 4], [5, 9, 0], [7, 11, 2], [0, 4, 7], [5, 9, 0], [7, 11, 2], [0, 4, 7], [9, 0, 4], [0, 4, 7], [5, 9, 0], [0, 4, 7], [5, 9, 0], [0, 4, 7], [7, 11, 2], [0, 4, 7]]; // half tones from F
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  const half = (k, octave) => F * Math.pow(2, k / 12 + octave);
  tune.forEach((list, bar) => {
    const at = bar * 4 * BEAT, c = chords[bar];
    for (const [beat, step] of list) add(at + beat * BEAT, 1.3, (t) => pluck(t, f(step), 4), 0.42);
    add(at, 1, (t) => pluck(t, half(c[0], -2), 3), 0.6); add(at + 2 * BEAT, 1, (t) => pluck(t, half(c[2] > c[0] ? c[2] - 12 : c[2], -1), 3), 0.45);
    for (const beat of [1, 3]) for (const k of c) add(at + beat * BEAT, 0.5, (t) => pluck(t, half(k, 0), 10), 0.12);
    for (let b = 0; b < 8; b++) { const s = soft(0.9); add(at + b * BEAT / 2, 0.09, (t) => (s() * 0.5 + Math.sin(TAU * 5200 * t) * 0.5) * decay(t, 45), b % 2 ? 0.05 : 0.1); }
  });
  save('slope', LENGTH, (_t, i) => mix[i], 0.7, false);
}
console.log('sounds written to ' + out);
