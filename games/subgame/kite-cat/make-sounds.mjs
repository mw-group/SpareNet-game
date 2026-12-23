// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/kite-cat/make-sounds.mjs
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
{ const a = soft(0.12), g = glide(300, 560, 0.8); save('warm', 1.1, (t) => (1.2 * a() + 0.35 * g(t)) * Math.sin((Math.PI * t) / 1.1) ** 2, 0.6); }
{ const a = soft(0.08), g = glide(420, 240, 0.8); save('cold', 1.1, (t) => (1.4 * a() + 0.25 * g(t)) * Math.sin((Math.PI * t) / 1.1) ** 2, 0.5); }
save('fish', 0.4, (t) => [987.8, 1318.5].reduce((n, f, i) => n + bell(t - i * 0.07, f, 10), 0), 0.5);
{ const a = soft(0.2); save('bump', 0.35, (t) => 1.2 * a() * decay(t, 14) + 0.6 * Math.sin(TAU * 150 * t) * decay(t, 20), 0.7); }
save('win', 1.8, (t) => [523.3, 659.3, 784, 987.8, 1046.5].reduce((n, f, i) => n + bell(t - i * 0.12, f, 3), 0), 0.8);
save('end', 1.1, (t) => [523.3, 466.2, 392].reduce((n, f, i) => n + pluck(t - i * 0.2, f, 4), 0), 0.6);

// The tune of the valley: a slow waltz with long bells over a soft broken chord, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.42, BARS = 16, LENGTH = BEAT * 3 * BARS, D = 293.66, S = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]; // D major
  // One list per bar: [beat, scale step]
  const tune = [
    [[0, 4], [2, 5]], [[0, 7]], [[0, 6], [1, 5], [2, 4]], [[0, 2]], [[0, 5], [2, 4]], [[0, 3], [2, 2]], [[0, 1], [1, 2], [2, 3]], [[0, 4]],
    [[0, 4], [2, 5]], [[0, 7], [2, 8]], [[0, 9], [1, 8], [2, 7]], [[0, 5]], [[0, 3], [1, 4], [2, 5]], [[0, 4], [2, 2]], [[0, 1], [2, 1]], [[0, 0]],
  ];
  const chords = [[0, 4, 7], [0, 4, 7], [9, 12, 16], [9, 12, 16], [5, 9, 12], [5, 9, 12], [7, 11, 14], [7, 11, 14], [0, 4, 7], [0, 4, 7], [9, 12, 16], [9, 12, 16], [5, 9, 12], [0, 4, 7], [7, 11, 14], [0, 4, 7]]; // half tones from D
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  const half = (k, octave) => D * Math.pow(2, k / 12 + octave);
  tune.forEach((list, bar) => {
    const at = bar * 3 * BEAT, c = chords[bar];
    for (const [beat, step] of list) add(at + beat * BEAT, 2.2, (t) => bell(t, 2 * D * Math.pow(2, S[step] / 12), 2.2), 0.3);
    add(at, 1.6, (t) => pluck(t, half(c[0], -1), 2.5), 0.5);
    for (let k = 0; k < 6; k++) add(at + (k * BEAT) / 2, 0.8, (t) => pluck(t, half(c[[0, 1, 2, 1, 2, 1][k]], 0), 6), 0.14);
  });
  save('valley', LENGTH, (_t, i) => mix[i], 0.6, false);
}
console.log('sounds written to ' + out);
