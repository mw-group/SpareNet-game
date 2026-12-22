// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/hyakki/make-sounds.mjs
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

{ const s = soft(0.5), g = glide(900, 420, 0.09); save('shot', 0.09, (t) => s() * decay(t, 45) + 0.25 * g(t) * decay(t, 40), 0.6); }
{ const s = soft(0.35); save('hit', 0.08, (t) => s() * decay(t, 55) + 0.6 * Math.sin(TAU * 210 * t) * decay(t, 50), 0.7); }
{ const s = soft(0.6), g = glide(520, 130, 0.22); save('kill', 0.22, (t) => g(t) * decay(t, 13) + 0.4 * s() * decay(t, 25), 0.7); }
[1046.5, 1174.7, 1396.9].forEach((f, i) => save('soul' + (i + 1), 0.16, (t) => bell(t, f, 22), 0.6));
save('level', 0.95, (t) => [523.3, 554.4, 784, 1046.5].reduce((n, f, i) => n + bell(t - i * 0.085, f, 5), 0));
save('pick', 0.3, (t) => pluck(t, 587.3, 11) + 0.8 * pluck(t - 0.07, 880, 11));
save('tap', 0.07, (t) => Math.sin(TAU * 700 * t) * decay(t, 60), 0.6);
{ const s = soft(0.25), g = glide(240, 70, 0.28); save('hurt', 0.28, (t) => g(t) * decay(t, 11) + 0.9 * s() * decay(t, 20), 0.85); }
save('heal', 0.6, (t) => [659.3, 784, 1046.5].reduce((n, f, i) => n + bell(t - i * 0.07, f, 8), 0), 0.6);
{ const a = soft(0.8), b = soft(0.06); save('thunder', 0.7, (t) => a() * decay(t, 26) + 2.6 * b() * decay(t, 5)); }
{ const s = soft(0.04), g = glide(98, 46, 1.3); save('boss', 1.3, (t) => (g(t) + 0.5 * Math.sin(TAU * 49 * t + 3 * Math.sin(TAU * 5 * t))) * Math.min(1, t * 9) * decay(t, 1.8) + 1.4 * s() * decay(t, 3), 0.9); }
save('dawn', 1.9, (t) => [392, 440, 587.3, 659.3, 880, 1174.7].reduce((n, f, i) => n + bell(t - i * 0.12, f, 2.6), 0));
save('over', 1.5, (t) => [440, 349.2, 329.6, 246.9, 220].reduce((n, f, i) => n + pluck(t - i * 0.17, f, 3.2), 0));

// Night theme: a plucked melody on the miyako-bushi scale over a low drum, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.5, BARS = 8, LENGTH = BEAT * 4 * BARS;
  const D = 293.66, S = [0, 1, 5, 7, 8, 12, 13, 17]; // D, Eb, G, A, Bb, D, Eb, G
  const f = (step, octave = 0) => D * Math.pow(2, S[step] / 12 + octave);
  // [bar, beat, scale step]
  const tune = [
    [0, 0, 5], [0, 1.5, 4], [0, 2, 3], [1, 0, 2], [1, 1.5, 3], [1, 2, 4], [1, 3, 3], [2, 0, 2], [2, 1.5, 1], [2, 2, 0], [3, 1, 1], [3, 2, 2], [3, 3, 3],
    [4, 0, 5], [4, 1, 6], [4, 1.5, 5], [4, 2, 4], [5, 0, 3], [5, 1.5, 4], [5, 2, 5], [5, 3, 7], [6, 0, 6], [6, 1.5, 5], [6, 2, 4], [6, 3, 3], [7, 0, 2], [7, 1.5, 1], [7, 2, 0],
  ];
  const bass = [0, 0, 2, 3, 0, 4, 3, 0];
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  for (const [bar, beat, step] of tune) add((bar * 4 + beat) * BEAT, 1.8, (t) => pluck(t, f(step), 3), 0.5);
  for (let bar = 0; bar < BARS; bar++) {
    const at = bar * 4 * BEAT;
    add(at, 1.6, (t) => pluck(t, f(bass[bar], -2), 2.4), 0.6);
    add(at + 2.5 * BEAT, 1.2, (t) => pluck(t, f(bass[bar], -1), 3.5), 0.3);
    for (const [beat, gain] of [[0, 0.8], [1.5, 0.35], [2, 0.55], [3.5, 0.3]]) {
      const g = glide(95, 48, 0.3);
      add(at + beat * BEAT, 0.3, (t) => g(t) * decay(t, 11), gain);
    }
    for (let q = 0; q < 8; q++) { const s = soft(0.9); add(at + q * 0.5 * BEAT, 0.05, (t) => s() * decay(t, 90), q % 2 ? 0.07 : 0.03); }
  }
  save('night', LENGTH, (_t, i) => mix[i], 0.75, false);
}
console.log('sounds written to ' + out);
