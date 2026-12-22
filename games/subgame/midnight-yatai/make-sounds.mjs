#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/midnight-yatai/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20261223;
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

function save(name, buf, peak = 0.8) {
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

make('tap', 0.08, 0.4, [[0, 0.08, bar(880, 1, 50)]]);
make('swap', 0.16, 0.4, [[0, 0.16, air(1, (t) => 0.15 + t * 2, (t) => Math.sin(Math.min(1, t / 0.15) * Math.PI))], [0.02, 0.1, bar(520, 0.25, 30)]]);
make('nope', 0.22, 0.45, [[0, 0.1, bar(196, 1, 22)], [0.09, 0.13, bar(165, 1, 20)]]);
make('land', 0.09, 0.35, [[0, 0.09, bar(230, 1, 45)], [0, 0.04, air(0.5, 0.2, fade(80))]]);
make('collect', 0.12, 0.4, [[0, 0.12, bell(1568, 1, 30)]]);
make('goal', 0.5, 0.55, [[0, 0.4, bell(1047, 1, 9)], [0.08, 0.42, bell(1568, 1, 9)]]);
// One pentatonic step higher for each beat of a cascade.
[69, 72, 74, 76, 79, 81].forEach((n, i) => make('match' + (i + 1), 0.4, 0.6, [[0, 0.4, bar(note(n), 1)], [0.05, 0.35, bar(note(n + 7), 0.6)], [0, 0.05, air(0.5, 0.5, fade(60))]]));
make('special', 0.45, 0.5, [0, 1, 2, 3].map((i) => [i * 0.05, 0.3, bell(note(76 + [0, 3, 5, 10][i]), 0.7, 11)]));
make('skewer', 0.4, 0.6, [[0, 0.4, air(1.6, (t) => 0.7 * Math.exp(-t * 6) + 0.05, fade(8))], [0, 0.3, glide(1400, 300, 0.25, 0.35, fade(11))]]);
make('ember', 0.6, 0.85, [[0, 0.6, glide(150, 42, 0.25, 1.4, fade(7))], [0, 0.5, air(1.6, (t) => 0.5 * Math.exp(-t * 9) + 0.03, fade(8))]]);
make('pot', 0.9, 0.75, [[0, 0.9, glide(110, 330, 0.5, 0.5, (t) => Math.min(1, t * 8) * Math.exp(-t * 3))], ...[0, 1, 2, 3, 4, 5].map((i) => [i * 0.06, 0.5, bell(note(69 + [0, 3, 5, 7, 10, 12][i]), 0.45, 7)])]);
make('ice', 0.35, 0.5, [[0, 0.06, air(1, 0.9, fade(50))], ...[2100, 2790, 3300].map((f, i) => [i * 0.03, 0.25, bell(f, 0.35, 18)])]);
make('crate', 0.3, 0.7, [[0, 0.12, bar(150, 1.2, 22)], [0, 0.2, air(1.4, 0.35, fade(26))], [0.06, 0.15, bar(210, 0.6, 30)]]);
make('serve', 1.0, 0.6, [72, 76, 79, 84].map((n, i) => [i * 0.09, 0.7, bell(note(n), 0.8, 6)]));
make('shuffle', 0.6, 0.45, [0, 1, 2, 3, 4, 5, 6].map((i) => [i * 0.07, 0.12, bar(note(64 + ((i * 5) % 12)), 0.7, 24)]));
make('win', 1.7, 0.7, [[69, 0], [72, 0.13], [76, 0.26], [81, 0.42], [76, 0.42], [84, 0.7], [79, 0.7], [72, 0.7]].map(([n, at]) => [at, 1, bell(note(n), 0.6, 4)]));
make('lose', 1.1, 0.55, [[69, 0], [67, 0.2], [64, 0.4], [57, 0.62]].map(([n, at]) => [at, 0.6, bar(note(n), 0.9, 6)]));
[79, 81, 86].forEach((n, i) => make('star' + (i + 1), 0.6, 0.6, [[0, 0.6, bell(note(n), 1, 6)], [0.04, 0.5, bell(note(n + 7), 0.4, 8)]]));

// Night music: a slow plucked tune over soft low notes, 32 beats, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 84;
  const buf = buffer(32 * beat);
  const tune = [
    [0, 69], [1, 72], [1.5, 74], [2, 76], [3.5, 74], [4, 72], [5, 69], [6, 67], [7, 69],
    [8, 64], [9, 67], [10, 69], [11, 72], [12, 74], [13.5, 72], [14, 69],
    [16, 76], [17, 79], [17.5, 76], [18, 74], [19.5, 72], [20, 74], [21, 76], [22, 69], [23, 72],
    [24, 67], [25, 69], [26, 64], [27, 62], [28, 64], [29.5, 67], [30, 57],
  ];
  const low = [45, 45, 41, 43, 45, 45, 41, 40];
  for (const [at, n] of tune) pluck(buf, at * beat, note(n), 0.5, 2.6, true);
  low.forEach((n, i) => {
    pluck(buf, i * 4 * beat, note(n), 0.5, 3.4, true);
    pluck(buf, (i * 4 + 2) * beat, note(n + 7), 0.3, 2.4, true);
    add(buf, i * 4 * beat, 4 * beat, (t) => 0.05 * Math.sin((Math.PI * t) / (4 * beat)) * (sine(note(n + 12), t) + sine(note(n + 19), t)), true);
  });
  for (let i = 0; i < 32; i++) if (i % 2) add(buf, i * beat, 0.1, air(0.12, 0.6, fade(45)), true);
  for (let i = 0; i < 8; i++) add(buf, i * 4 * beat, 0.3, glide(95, 60, 0.1, 0.22, fade(14)), true);
  save('night', buf, 0.7);
}
