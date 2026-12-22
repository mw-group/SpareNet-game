// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/paper-boats/make-sounds.mjs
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

save('tap', 0.07, (t) => Math.sin(TAU * 660 * t) * decay(t, 60), 0.6);
save('ready', 0.22, (t) => pluck(t, 523.3, 12), 0.7);
save('go', 0.6, (t) => pluck(t, 1046.5, 6) + 0.5 * pluck(t, 1318.5, 6), 0.75);
{ const a = soft(0.4), b = soft(0.15); save('bump', 0.4, (t) => 0.7 * a() * decay(t, 30) + 1.6 * b() * decay(t, 11) + 0.6 * Math.sin(TAU * 130 * t) * decay(t, 22), 0.85); }
{ const a = soft(0.2); save('splash', 0.7, (t) => 2 * a() * decay(t, 6) + 0.3 * Math.sin(TAU * (260 + 420 * t) * t) * decay(t, 9), 0.8); }
{ const a = soft(0.3), g = glide(420, 880, 0.35); save('glide', 0.6, (t) => a() * Math.sin((Math.PI * t) / 0.6) * 0.7 + 0.35 * g(t) * Math.sin((Math.PI * t) / 0.6), 0.65); }
{ const a = soft(0.1); save('pad', 0.22, (t) => 1.6 * a() * Math.sin((Math.PI * t) / 0.22) + 0.4 * Math.sin(TAU * 160 * t) * decay(t, 20), 0.55); }
{ const a = soft(0.25); save('knock', 0.18, (t) => a() * decay(t, 35) + 0.6 * Math.sin(TAU * 240 * t) * decay(t, 32), 0.6); }
save('dry', 0.7, (t) => [784, 987.8, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.09, f, 7), 0), 0.45);
{ const g = glide(520, 700, 0.12); save('quack', 0.3, (t) => Math.sign(Math.sin(TAU * 230 * t)) * g(t) * Math.sin((Math.PI * t) / 0.3), 0.3); }
save('up', 0.3, (t) => [880, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.07, f, 12), 0), 0.45);
save('down', 0.3, (t) => [587.3, 440].reduce((n, f, i) => n + bell(t - i * 0.07, f, 12), 0), 0.4);
save('win', 1.8, (t) => [523.3, 659.3, 784, 1046.5, 1318.5, 1568].reduce((n, f, i) => n + bell(t - i * 0.1, f, 3), 0));
save('end', 1.2, (t) => [587.3, 523.3, 440, 523.3].reduce((n, f, i) => n + pluck(t - i * 0.17, f, 4), 0), 0.7);

// The tune of the stream: a quick jig in six-eight time over a light bass, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.17, BARS = 16, LENGTH = BEAT * 6 * BARS, G = 392, S = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]; // G major
  // One list per bar: [eighth, scale step]
  const tune = [
    [[0, 4], [1, 2], [2, 0], [3, 2], [5, 4]], [[0, 5], [1, 4], [2, 5], [3, 7]], [[0, 6], [1, 5], [2, 4], [3, 1], [5, 3]], [[0, 2], [2, 1], [3, 0]],
    [[0, 4], [1, 2], [2, 0], [3, 2], [5, 4]], [[0, 5], [1, 7], [2, 8], [3, 9]], [[0, 8], [1, 7], [2, 6], [3, 4], [5, 6]], [[0, 7], [3, 7]],
    [[0, 9], [2, 8], [3, 7], [5, 5]], [[0, 4], [1, 5], [2, 4], [3, 2]], [[0, 3], [2, 4], [3, 5], [5, 7]], [[0, 6], [3, 4]],
    [[0, 9], [1, 8], [2, 7], [3, 5], [5, 7]], [[0, 4], [1, 2], [2, 4], [3, 7]], [[0, 5], [1, 3], [2, 1], [3, 6], [5, 1]], [[0, 0], [3, 0]],
  ];
  const chords = [[0, 4, 7], [5, 9, 0], [7, 11, 2], [0, 4, 7], [0, 4, 7], [5, 9, 0], [7, 11, 2], [0, 4, 7], [9, 0, 4], [0, 4, 7], [5, 9, 0], [7, 11, 2], [9, 0, 4], [0, 4, 7], [7, 11, 2], [0, 4, 7]]; // half tones from G
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  const half = (k, octave) => G * Math.pow(2, k / 12 + octave);
  tune.forEach((list, bar) => {
    const at = bar * 6 * BEAT, c = chords[bar];
    for (const [beat, step] of list) add(at + beat * BEAT, 0.9, (t) => pluck(t, G * Math.pow(2, S[step] / 12), 6), 0.4);
    add(at, 0.8, (t) => pluck(t, half(c[0], -2), 4), 0.6); add(at + 3 * BEAT, 0.8, (t) => pluck(t, half(c[2] > c[0] ? c[2] - 12 : c[2], -1), 5), 0.4);
    for (const beat of [2, 5]) for (const k of c) add(at + beat * BEAT, 0.3, (t) => pluck(t, half(k, 0), 14), 0.11);
    for (let b = 0; b < 6; b++) { const s = soft(0.8); add(at + b * BEAT, 0.06, (t) => s() * decay(t, 70), b % 3 ? 0.05 : 0.12); }
  });
  save('stream', LENGTH, (_t, i) => mix[i], 0.65, false);
}
console.log('sounds written to ' + out);
