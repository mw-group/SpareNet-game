// Synthesises every sound of the game into assets/sfx. No samples, no dependencies.
//
//   node games/subgame/here-comes-the-rain/make-sounds.mjs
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

save('tap', 0.07, (t) => Math.sin(TAU * 760 * t) * decay(t, 60), 0.6);
save('no', 0.18, (t) => Math.sign(Math.sin(TAU * 150 * t)) * 0.4 * decay(t, 18) + Math.sin(TAU * 120 * t) * decay(t, 14), 0.5);
{ const s = soft(0.3); save('build', 0.2, (t) => s() * decay(t, 40) + pluck(t, 392, 16) + 0.7 * pluck(t - 0.05, 587.3, 16), 0.7); }
save('upgrade', 0.5, (t) => [523.3, 659.3, 880].reduce((n, f, i) => n + bell(t - i * 0.07, f, 9), 0), 0.65);
save('sell', 0.3, (t) => bell(t, 1174.7, 16) + 0.8 * bell(t - 0.06, 880, 16), 0.55);
save('coin', 0.22, (t) => bell(t, 1318.5, 20) + 0.8 * bell(t - 0.05, 1760, 18), 0.5);
{ const s = soft(0.6), g = glide(700, 1100, 0.07); save('hit', 0.07, (t) => g(t) * decay(t, 50) + 0.3 * s() * decay(t, 70), 0.5); }
{ const s = soft(0.45); save('heat', 0.42, (t) => s() * Math.min(1, t * 40) * decay(t, 9), 0.55); }
{ const s = soft(0.12); save('blow', 0.5, (t) => s() * Math.sin((Math.PI * t) / 0.5) ** 2 * (1 + 0.3 * Math.sin(TAU * 23 * t)), 0.65); }
{ const g = glide(420, 1250, 0.11); save('dry', 0.11, (t) => g(t) * decay(t, 22), 0.55); }
{ const s = soft(0.4), g = glide(380, 90, 0.4); save('wet', 0.45, (t) => s() * decay(t, 9) + 0.8 * g(t) * decay(t, 9), 0.8); }
{ const s = soft(0.5); save('gate', 0.25, (t) => s() * decay(t, 60) + 0.8 * Math.sin(TAU * 175 * t) * decay(t, 22) + 0.6 * pluck(t - 0.09, 262, 18), 0.75); }
{ const s = soft(0.5), a = soft(0.03); save('shower', 1.2, (t) => (0.5 * s() + 2 * a()) * Math.min(1, t * 5) * decay(t, 2.6) + 0.5 * bell(t, 784, 5) + 0.5 * bell(t - 0.16, 659.3, 5), 0.7); }
{ const a = soft(0.8), b = soft(0.06); save('thunder', 0.9, (t) => a() * decay(t, 20) + 2.6 * b() * decay(t, 4), 0.85); }
save('win', 1.7, (t) => [523.3, 659.3, 784, 1046.5, 1318.5].reduce((n, f, i) => n + bell(t - i * 0.11, f, 3), 0));
save('lose', 1.4, (t) => [392, 349.2, 311.1, 261.6].reduce((n, f, i) => n + pluck(t - i * 0.2, f, 3.4), 0));

// The tune of the roof: plucked strings in three-four time over soft drips, looping without a gap.
// Everything that rings past the end is folded back to the beginning.
{
  const BEAT = 0.42, BARS = 16, LENGTH = BEAT * 3 * BARS, G = 392, S = [0, 2, 4, 7, 9, 12, 14, 16]; // G major pentatonic
  const f = (step, octave = 0) => G * Math.pow(2, S[step] / 12 + octave);
  // One list per bar: [beat, scale step]
  const tune = [
    [[0, 2], [1, 3], [2, 4]], [[0, 3], [2, 2]], [[0, 1], [1, 2], [1.5, 3], [2, 1]], [[0, 0]],
    [[0, 2], [1, 3], [2, 5]], [[0, 4], [2, 3]], [[0, 2], [1, 1], [2, 2]], [[0, 1]],
    [[0, 5], [1, 6], [2, 5]], [[0, 4], [1.5, 3], [2, 4]], [[0, 5], [1, 4], [2, 3]], [[0, 2]],
    [[0, 4], [1, 3], [2, 2]], [[0, 3], [1, 2], [2, 1]], [[0, 2], [1, 1], [1.5, 0], [2, 1]], [[0, 0]],
  ];
  const bass = [0, -5, -3, 0, 0, -3, -5, -5, -3, 0, -5, 0, -3, 0, -5, 0]; // half tones from G
  const n = Math.round(LENGTH * RATE), mix = new Float64Array(n);
  const add = (at, seconds, fn, gain) => {
    const from = Math.round(at * RATE), count = Math.round(seconds * RATE);
    for (let i = 0; i < count; i++) mix[(from + i) % n] += fn(i / RATE) * gain;
  };
  tune.forEach((list, bar) => {
    const at = bar * 3 * BEAT, root = (G / 4) * Math.pow(2, bass[bar] / 12);
    for (const [beat, step] of list) add(at + beat * BEAT, 1.5, (t) => pluck(t, f(step), 3.6), 0.42);
    add(at, 1.4, (t) => pluck(t, root, 2.6), 0.6);
    for (const beat of [1, 2]) for (const k of [2, 3]) add(at + beat * BEAT, 0.6, (t) => pluck(t, root * k, 8), 0.16);
    // Drips.
    for (const [beat, pitch] of [[0.5, 1500], [2.5, 1900]]) { const g = glide(pitch * 0.7, pitch, 0.06); add(at + (beat + (bar % 3) * 0.12) * BEAT, 0.08, (t) => g(t) * decay(t, 45), 0.09); }
  });
  save('roof', LENGTH, (_t, i) => mix[i], 0.7, false);
}
console.log('sounds written to ' + out);
