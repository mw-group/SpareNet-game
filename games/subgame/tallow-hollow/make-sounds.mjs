#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/tallow-hollow/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20261031;
const noise = () => { state = (Math.imul(state, 1103515245) + 12345) >>> 0; return (state / 4294967296) * 2 - 1; };
const sine = (f, t) => Math.sin(2 * Math.PI * f * t);
const note = (n) => 440 * Math.pow(2, (n - 69) / 12);

function buffer(seconds) { return new Float32Array(Math.round(seconds * RATE)); }

/** Add fn(t) to the buffer from `at`, for `length` seconds, wrapping round when `loop` is set. */
function add(buf, at, length, fn, loop = false) {
  const from = Math.round(at * RATE), count = Math.round(length * RATE);
  for (let i = 0; i < count; i++) {
    const k = from + i;
    if (k >= buf.length && !loop) break;
    // Fade the last 5 ms so no sound ends with a click.
    buf[k % buf.length] += fn(i / RATE) * Math.min(1, (count - i) / (RATE * 0.005));
  }
}

/** A wooden bar: a short tone with one bright overtone. */
const bar = (f, vol, decay = 9) => (t) => vol * Math.min(1, t * 400) * Math.exp(-t * decay) * (sine(f, t) + 0.35 * sine(f * 3.98, t) * Math.exp(-t * 18));
/** A small bell. */
const bell = (f, vol, decay = 5) => (t) => vol * Math.min(1, t * 500) * Math.exp(-t * decay) * (sine(f, t) + 0.5 * sine(f * 2.76, t) * Math.exp(-t * 7) + 0.25 * sine(f * 5.4, t) * Math.exp(-t * 14));
/** Low-passed noise; `cut` is 0 (dull) to 1 (bright). */
const air = (vol, cut, shape) => { let y = 0; return (t) => { y += (noise() - y) * (typeof cut === 'function' ? cut(t) : cut); return vol * y * shape(t); }; };
/** A tone that slides from f0 to f1. */
const glide = (f0, f1, span, vol, shape) => { let phase = 0; return (t) => { phase += (f0 + (f1 - f0) * Math.min(1, t / span)) / RATE; return vol * Math.sin(2 * Math.PI * phase) * shape(t); }; };

/** A plucked string (Karplus-Strong). */
function pluck(buf, at, f, vol, length, loop) {
  const size = Math.round(RATE / f);
  const line = Float32Array.from({ length: size }, () => noise());
  for (let i = 1; i < size; i++) line[i] = (line[i] + line[i - 1]) / 2;
  let p = 0;
  add(buf, at, length, (t) => { const v = line[p]; const q = (p + 1) % size; line[p] = (v + line[q]) * 0.4985; p = q; return v * vol * Math.min(1, t * 600); }, loop);
}

function save(name, buf, peak = 0.8, RATE = 22050) {
  let top = 0;
  for (const v of buf) top = Math.max(top, Math.abs(v));
  const data = Buffer.alloc(44 + buf.length * 2);
  data.write('RIFF', 0); data.writeUInt32LE(36 + buf.length * 2, 4); data.write('WAVEfmt ', 8);
  data.writeUInt32LE(16, 16); data.writeUInt16LE(1, 20); data.writeUInt16LE(1, 22);
  data.writeUInt32LE(RATE, 24); data.writeUInt32LE(RATE * 2, 28); data.writeUInt16LE(2, 32); data.writeUInt16LE(16, 34);
  data.write('data', 36); data.writeUInt32LE(buf.length * 2, 40);
  buf.forEach((v, i) => data.writeInt16LE(Math.round((v / (top || 1)) * peak * 32767), 44 + i * 2));
  writeFileSync(join(out, name + '.wav'), data);
  console.log(`${name}.wav  ${(buf.length / RATE).toFixed(2)} s  ${Math.round(data.length / 1024)} KB`);
}

function make(name, seconds, peak, parts) {
  const buf = buffer(seconds);
  for (const [at, length, fn] of parts) add(buf, at, length, fn);
  save(name, buf, peak);
}

const fade = (d) => (t) => Math.exp(-t * d);

/** A voice without words: a saw through two moving formants. */
const moan = (f0, f1, span, vol, breath) => {
  let phase = 0, a1 = 0, a2 = 0, b1 = 0, b2 = 0, dull = 0;
  return (t) => {
    const k = Math.min(1, t / span), f = f0 + (f1 - f0) * k + 3 * Math.sin(t * 27) + 2 * Math.sin(t * 11.3);
    phase = (phase + f / RATE) % 1;
    dull += (noise() - dull) * 0.5;
    const x = (phase * 2 - 1) * 0.6 + dull * breath, w1 = 2 * Math.PI * (430 + 260 * Math.sin(Math.PI * k)) / RATE, w2 = 2 * Math.PI * (980 - 240 * k) / RATE;
    const y1 = x * 0.05 + 1.93 * Math.cos(w1) * a1 - 0.931 * a2; a2 = a1; a1 = y1;
    const y2 = x * 0.035 + 1.92 * Math.cos(w2) * b1 - 0.922 * b2; b2 = b1; b1 = y2;
    return vol * (y1 + y2 * 0.6) * Math.min(1, t * 9) * Math.min(1, (span - t) * 5);
  };
};
/** Bubbles in thick wax. */
const bubbles = (count, span, low, high, vol) => Array.from({ length: count }, () => { const f = low + (high - low) * (noise() + 1) / 2, at = span * (noise() + 1) / 2; return [at, 0.1, glide(f, f * 1.9, 0.08, vol * (0.6 + 0.4 * noise()), fade(34))]; });

make('tap', 0.08, 0.35, [[0, 0.08, bar(420, 1, 50)]]);
make('click', 0.12, 0.45, [[0, 0.03, air(1, 0.9, fade(160))], [0.05, 0.05, bar(1450, 0.8, 90)]]);
// Guns: a crack, a body that drops, and the street answering.
make('shot-pistol', 0.6, 0.75, [[0, 0.09, air(1.3, 0.95, fade(50))], [0, 0.16, glide(320, 90, 0.08, 1, fade(24))], [0.01, 0.58, air(0.7, 0.16, fade(8))], [0.12, 0.4, air(0.3, 0.09, fade(7))]]);
make('shot-coach', 0.95, 0.85, [[0, 0.12, air(1.5, 0.8, fade(34))], [0, 0.3, glide(210, 46, 0.14, 1.5, fade(12))], [0.01, 0.9, air(1.2, 0.1, fade(5.5))], [0.16, 0.7, air(0.5, 0.06, fade(5))]]);
make('arc', 0.24, 0.35, [[0, 0.24, (t) => 0.3 * (sine(118, t) + sine(236.5, t) + 0.6 * sine(1180, t) * (0.5 + 0.5 * sine(23, t))) * Math.sin(Math.PI * t / 0.24)], [0, 0.24, air(0.4, 0.85, (t) => Math.sin(Math.PI * t / 0.24))]]);
make('reload-pistol', 1.1, 0.5, [[0, 0.05, bar(900, 1, 70)], [0.03, 0.06, air(0.8, 0.7, fade(60))], [0.42, 0.05, bar(1250, 0.6, 80)], [0.58, 0.05, bar(1320, 0.6, 80)], [0.9, 0.05, bar(700, 1, 60)], [0.92, 0.08, air(0.9, 0.8, fade(60))]]);
make('reload-coach', 1.6, 0.5, [[0, 0.08, bar(420, 1, 45)], [0.03, 0.08, air(0.8, 0.5, fade(40))], [0.5, 0.08, bar(300, 0.8, 50)], [0.8, 0.08, bar(320, 0.8, 50)], [1.38, 0.1, bar(380, 1.2, 40)], [1.4, 0.12, air(1, 0.6, fade(44))]]);
make('swing', 0.3, 0.4, [[0, 0.3, air(1, (t) => 0.1 + 0.35 * Math.sin(Math.PI * t / 0.3), (t) => Math.sin(Math.PI * t / 0.3))]]);
make('hit', 0.2, 0.6, [[0, 0.08, air(1, 0.35, fade(44))], [0, 0.14, glide(210, 95, 0.08, 1, fade(26))], [0.03, 0.12, air(0.5, 0.7, fade(40))]]);
make('clink', 0.24, 0.45, [[0, 0.2, bar(1180, 0.8, 26)], [0, 0.05, air(0.8, 0.8, fade(80))]]);
make('crack', 0.7, 0.75, [[0, 0.1, air(1.3, 0.8, fade(36))], [0, 0.3, glide(260, 70, 0.14, 1, fade(13))], ...[0.1, 0.17, 0.26, 0.38, 0.52].map((at, i) => [at, 0.12, bar(500 + 130 * ((i * 3) % 5), 0.5 - i * 0.07, 34)])]);
make('melt', 1.1, 0.5, [[0, 1, air(0.7, (t) => 0.3 - 0.24 * t, (t) => Math.sin(Math.PI * Math.min(1, t / 1)) )], ...bubbles(12, 0.9, 90, 260, 0.7)]);
make('burst', 1.2, 0.9, [[0, 0.16, air(1.5, 0.7, fade(24))], [0, 0.5, glide(170, 34, 0.24, 1.7, fade(7.5))], [0.02, 1.15, air(1.4, 0.08, fade(4))], ...bubbles(8, 0.8, 200, 500, 0.3)]);
make('splash', 0.7, 0.55, [[0, 0.3, air(1, 0.4, fade(13))], [0, 0.24, glide(240, 80, 0.12, 0.8, fade(16))], ...bubbles(9, 0.5, 140, 420, 0.5)]);
make('moan', 1.5, 0.6, [[0, 1.5, moan(118, 88, 1.5, 1, 0.5)]]);
make('moan-high', 0.9, 0.55, [[0, 0.9, moan(230, 168, 0.9, 1, 0.8)]]);
make('roar', 2, 0.8, [[0, 2, moan(78, 48, 2, 1, 0.9)], [0.02, 1.9, moan(117, 73, 1.9, 0.7, 0.6)]]);
make('bubble', 1.1, 0.5, bubbles(20, 1, 80, 300, 0.8));
make('hurt', 0.4, 0.6, [[0, 0.3, glide(150, 60, 0.16, 1, fade(12))], [0, 0.12, air(0.8, 0.3, fade(30))]]);
make('find', 0.9, 0.5, [[0, 0.8, bell(note(74), 0.6, 5)], [0.1, 0.75, bell(note(81), 0.6, 5)]]);
make('take', 0.24, 0.4, [[0, 0.06, bar(620, 0.9, 60)], [0.05, 0.16, bar(830, 0.8, 30)]]);
make('heal', 0.8, 0.45, [[0, 0.5, bell(note(69), 0.5, 7)], [0.08, 0.5, bell(note(73), 0.5, 7)], [0.16, 0.6, bell(note(76), 0.5, 6)]]);
make('door', 1.1, 0.5, [[0, 0.06, bar(240, 1, 40)], [0.1, 0.75, (() => { let p = 0; return (t) => { p = (p + (62 + 30 * Math.sin(t * 5)) / RATE) % 1; return (p < 0.12 ? 0.8 : -0.1) * Math.sin(Math.PI * t / 0.75); }; })()], [0.9, 0.18, bar(130, 1, 18)]]);
make('gate', 1.4, 0.55, [[0, 0.3, bar(330, 0.8, 9)], [0.1, 1.1, air(0.9, (t) => 0.25 + 0.15 * Math.sin(t * 60), (t) => Math.sin(Math.PI * t / 1.1))], [1.15, 0.24, bar(150, 1.2, 14)]]);
make('locked', 0.34, 0.45, [[0, 0.08, bar(300, 1, 44)], [0.12, 0.1, bar(270, 1, 40)]]);
make('steam', 2, 0.55, [[0, 0.3, bar(210, 0.8, 12)], [0.25, 1.75, air(1, (t) => 0.9 - 0.3 * t, (t) => Math.min(1, t * 5) * Math.exp(-t * 1.7))]]);
make('kindle', 1.5, 0.55, [[0, 0.4, air(0.8, (t) => 0.15 + t, (t) => Math.sin(Math.PI * t / 0.4))], [0.2, 1.3, bell(note(62), 0.6, 2.6)], [0.28, 1.2, bell(note(69), 0.45, 2.8)], [0.36, 1.1, bell(note(74), 0.4, 3)]]);
make('paper', 0.3, 0.4, [[0, 0.1, air(1, 0.8, fade(30))], [0.09, 0.2, air(0.8, 0.6, fade(20))]]);
make('goal', 1, 0.4, [[0, 0.9, bell(note(69), 0.5, 4)], [0.14, 0.85, bell(note(76), 0.5, 4)]]);
make('radio', 0.26, 0.4, [[0, 0.05, glide(900, 900, 0.05, 0.6, () => 1)], [0.05, 0.2, air(0.6, 0.9, fade(16))]]);
make('step', 0.16, 0.45, [[0, 0.07, air(1, 0.22, fade(44))], [0.03, 0.1, air(0.5, 0.5, fade(50))], [0, 0.08, glide(110, 60, 0.05, 0.7, fade(36))]]);
make('win', 4, 0.6, [[62, 0], [69, 0.3], [74, 0.6], [78, 0.9], [81, 1.3], [86, 1.7]].map(([n, at]) => [at, 2.2, bell(note(n), 0.6, 1.7)]));
make('lose', 2.4, 0.5, [[62, 0], [58, 0.4], [55, 0.8], [50, 1.3]].map(([n, at]) => [at, 1, bell(note(n), 0.7, 3)]));

// Music: slow and sparse, a long low tone under single bells, plucked strings and wind. Written for this game.
// Notes that ring past the end wrap to the start, so a loop has no seam. Half the rate is enough for such dark sounds.
function song(name, beat, beats, peak, parts) {
  const buf = buffer(beat * beats);
  parts(buf, beat, beat * beats);
  const half = new Float32Array(buf.length >> 1);
  for (let i = 0; i < half.length; i++) half[i] = (buf[i * 2] + buf[i * 2 + 1]) / 2;
  save('music-' + name, half, peak, RATE / 2);
}
/** A soft choir of three slightly different sines, swelling and going. */
const pad = (n, vol, length) => { const f = note(n); return (t) => vol * Math.sin(Math.PI * t / length) * (sine(f, t) + sine(f * 1.003, t) + 0.4 * sine(f * 2.002, t) + 0.15 * sine(f * 3, t)); };
const wind = (buf, span, vol) => { for (let i = 0; i < 4; i++) add(buf, (i * span) / 4, span / 2, air(vol, 0.02 + 0.012 * (i % 3), (t) => Math.sin((Math.PI * t) / (span / 2))), true); };
const chords = (buf, beat, list, each, vol) => list.forEach((c, i) => c.forEach((n) => add(buf, i * each * beat, each * 1.5 * beat, pad(n, vol, each * 1.5 * beat), true)));
const bells = (buf, beat, tune, vol, decay = 1.8) => { for (const [at, n] of tune) add(buf, at * beat, 3, bell(note(n), vol, decay), true); };

song('title', 0.8, 48, 0.5, (b, k, span) => {
  wind(b, span, 0.9);
  chords(b, k, [[38, 57, 62, 65], [38, 58, 62, 67], [36, 55, 60, 64], [45, 57, 61, 64], [38, 57, 62, 65], [43, 58, 62, 67], [45, 57, 60, 64], [38, 57, 62, 66]], 6, 0.1);
  bells(b, k, [[0, 74], [2, 77], [3, 76], [5, 74], [6, 79], [9, 77], [12, 76], [14, 72], [18, 73], [20, 76], [24, 81], [26, 77], [27, 76], [29, 74], [30, 74], [32, 70], [36, 72], [38, 76], [39, 74], [42, 74]], 0.3);
});
song('town', 0.9, 44, 0.45, (b, k, span) => {
  wind(b, span, 1.6);
  chords(b, k, [[38, 45, 62], [38, 46, 61], [36, 43, 60], [33, 45, 57]], 11, 0.12);
  bells(b, k, [[3, 69], [4, 65], [10, 62], [16, 70], [17, 65], [25, 67], [26, 64], [33, 69], [35, 61]], 0.22, 1.5);
  for (const at of [7, 21, 30, 41]) pluck(b, at * k, note(50), 0.3, 2, true);
});
song('works', 0.75, 52, 0.45, (b, k, span) => {
  wind(b, span, 1);
  chords(b, k, [[33, 40, 52], [34, 41, 53], [33, 40, 52], [31, 38, 50]], 13, 0.13);
  // A far machine that still turns.
  for (let i = 0; i < 26; i++) { add(b, i * 2 * k, 0.5, glide(70, 44, 0.2, i % 2 ? 0.22 : 0.32, fade(9)), true); if (i % 4 === 3) add(b, (i * 2 + 1) * k, 0.6, bar(196, 0.09, 7), true); }
  bells(b, k, [[5, 64], [6, 65], [19, 60], [32, 64], [33, 67], [45, 59]], 0.15, 1.6);
});
song('tower', 1, 40, 0.45, (b, k, span) => {
  wind(b, span, 0.9);
  chords(b, k, [[36, 43, 55, 63], [32, 44, 56, 63], [41, 48, 56, 60], [31, 43, 55, 59]], 10, 0.1);
  for (const at of [0, 20]) add(b, at, 8, bell(note(36), 0.55, 0.55), true);
  bells(b, k, [[4, 75], [5, 74], [7, 72], [14, 72], [15, 68], [24, 77], [25, 75], [27, 72], [34, 71], [36, 67]], 0.17, 1.5);
});
song('boss', 0.42, 96, 0.55, (b, k, span) => {
  wind(b, span, 0.5);
  const roots = [38, 38, 34, 36, 38, 38, 41, 33];
  roots.forEach((r, i) => {
    for (const n of [r, r + 7, r + 24]) add(b, i * 12 * k, 13 * k, pad(n, 0.1, 13 * k), true);
    for (let j = 0; j < 12; j++) { if (j % 3 !== 1) pluck(b, (i * 12 + j) * k, note(r + (j % 6 === 5 ? 12 : 0)), j % 3 ? 0.3 : 0.5, 0.7, true); if (j % 6 === 0) add(b, (i * 12 + j) * k, 0.5, glide(120, 42, 0.12, 0.8, fade(9)), true); if (j % 6 === 3) add(b, (i * 12 + j) * k, 0.2, air(0.4, 0.3, fade(22)), true); }
  });
  bells(b, k, [[0, 74], [3, 77], [6, 76], [12, 74], [24, 70], [27, 74], [30, 73], [36, 72], [48, 74], [51, 77], [54, 81], [60, 79], [72, 77], [75, 76], [78, 72], [84, 73], [90, 69]], 0.24, 2.4);
});
