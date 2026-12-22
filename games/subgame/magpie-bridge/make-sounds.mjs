#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/magpie-bridge/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260707;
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
make('move', 0.05, 0.25, [[0, 0.05, bar(660, 1, 70)]]);
make('turn', 0.12, 0.35, [[0, 0.12, glide(520, 780, 0.08, 0.8, fade(26))]]);
make('nope', 0.2, 0.4, [[0, 0.1, bar(196, 1, 22)], [0.08, 0.12, bar(165, 1, 20)]]);
make('land', 0.14, 0.4, [[0, 0.14, bar(262, 1, 28)], [0, 0.05, air(0.4, 0.2, fade(70))]]);
make('drop', 0.25, 0.6, [[0, 0.2, glide(180, 70, 0.12, 1, fade(16))], [0, 0.1, air(0.8, 0.25, fade(40))]]);
// Each link of a chain climbs a step.
[0, 3, 5, 10].forEach((up, i) => make('bridge' + (i + 1), 0.9, 0.6, [62, 67, 69, 74, 79].map((n, k) => [k * 0.075, 0.6, bell(note(n + up), 0.6, 6)])));
// Wings: quick puffs of air, with a few chirps on top.
make('birds', 1.0, 0.45, [
  ...Array.from({ length: 14 }, (_, i) => [i * 0.06, 0.09, air(1.2 - i * 0.06, 0.35, (t) => Math.sin(Math.min(1, t / 0.08) * Math.PI))]),
  ...[0.05, 0.22, 0.3, 0.52].map((at, i) => [at, 0.09, glide(2300 + i * 150, 3100, 0.07, 0.3, (t) => Math.sin(Math.min(1, t / 0.09) * Math.PI))]),
]);
make('cloud', 0.5, 0.4, [[0, 0.5, air(1.2, (t) => 0.25 * Math.exp(-t * 5) + 0.03, (t) => Math.sin(Math.min(1, t / 0.5) * Math.PI))]]);
make('moon', 1.1, 0.55, [74, 81, 86, 93].map((n, i) => [i * 0.1, 0.8, bell(note(n), 0.6, 4)]));
make('faster', 0.5, 0.45, [0, 1, 2].map((i) => [i * 0.09, 0.3, bar(note(69 + i * 5), 0.8, 12)]));
make('win', 2.0, 0.7, [[62, 0], [67, 0.14], [69, 0.28], [74, 0.42], [79, 0.62], [74, 0.62], [86, 0.9], [81, 0.9], [74, 0.9]].map(([n, at]) => [at, 1.1, bell(note(n), 0.6, 3.6)]));
make('lose', 1.2, 0.5, [[67, 0], [63, 0.22], [62, 0.44], [55, 0.7]].map(([n, at]) => [at, 0.6, bar(note(n), 0.9, 6)]));
[81, 86, 93].forEach((n, i) => make('star' + (i + 1), 0.6, 0.55, [[0, 0.6, bell(note(n), 1, 6)], [0.04, 0.5, bell(note(n + 7), 0.4, 8)]]));

// River music: a slow plucked tune in a five-note scale over long low notes, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 72;
  const buf = buffer(32 * beat);
  const tune = [
    [0, 74], [0.5, 75], [1, 79], [3, 81], [4, 79], [5, 75], [5.5, 74], [6, 70],
    [8, 69], [9, 70], [10, 74], [12, 67], [13, 69], [13.5, 70], [14, 69],
    [16, 82], [17, 81], [17.5, 79], [18, 81], [20, 79], [20.5, 75], [21, 74], [22, 75], [23, 79],
    [24, 74], [25, 70], [26, 69], [27, 70], [28, 67], [29, 62], [30, 67],
  ];
  const low = [43, 43, 39, 38, 43, 39, 38, 43];
  for (const [at, n] of tune) pluck(buf, at * beat, note(n), 0.45, 3, true);
  low.forEach((n, i) => {
    pluck(buf, i * 4 * beat, note(n), 0.45, 3.4, true);
    pluck(buf, (i * 4 + 1.5) * beat, note(n + 12), 0.22, 2.4, true);
    pluck(buf, (i * 4 + 3) * beat, note(n + 7), 0.22, 2.4, true);
    add(buf, i * 4 * beat, 4 * beat, (t) => 0.06 * Math.sin((Math.PI * t) / (4 * beat)) * (sine(note(n + 12), t) + 0.7 * sine(note(n + 19), t)), true);
  });
  // The water: noise that swells and falls twice in the loop.
  const span = 32 * beat;
  add(buf, 0, span, air(0.25, 0.05, (t) => 0.5 - 0.5 * Math.cos((4 * Math.PI * t) / span)), true);
  save('river', buf, 0.65);
}
