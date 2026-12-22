#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/train-yard/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260818;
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

make('tap', 0.08, 0.4, [[0, 0.08, bar(700, 1, 50)]]);
make('nope', 0.2, 0.4, [[0, 0.1, bar(208, 1, 22)], [0.08, 0.12, bar(175, 1, 20)]]);
// Wood on wood.
make('switch', 0.16, 0.55, [[0, 0.06, bar(420, 1, 60)], [0.05, 0.1, bar(630, 0.9, 38)]]);
make('red', 0.3, 0.45, [[0, 0.14, bell(note(76), 0.8, 18)], [0.1, 0.2, bell(note(69), 0.8, 14)]]);
make('green', 0.3, 0.45, [[0, 0.14, bell(note(69), 0.8, 18)], [0.1, 0.2, bell(note(76), 0.8, 14)]]);
// A toy whistle with two notes.
make('train', 0.5, 0.4, [[0, 0.16, (t) => (sine(784, t) + 0.6 * sine(988, t)) * Math.min(1, t * 60) * Math.exp(-t * 8)], [0.18, 0.3, (t) => (sine(784, t) + 0.6 * sine(988, t)) * Math.min(1, t * 60) * Math.exp(-t * 7)], [0, 0.4, air(0.12, 0.8, fade(9))]]);
make('waggon', 0.24, 0.55, [[0, 0.08, bar(300, 1, 46)], [0.05, 0.16, bar(494, 0.9, 22)]]);
make('home', 0.55, 0.5, [[0, 0.3, bell(note(79), 0.7, 10)], [0.1, 0.42, bell(note(86), 0.7, 8)]]);
make('wrong', 0.5, 0.5, [[0, 0.22, bar(247, 1, 12)], [0.18, 0.3, bar(185, 1, 10)]]);
make('crash', 0.7, 0.65, [[0, 0.4, air(1.3, (t) => 0.7 - t, fade(9))], [0, 0.2, bar(140, 1, 16)], [0.09, 0.12, bar(410, 0.8, 36)], [0.2, 0.12, bar(330, 0.7, 36)], [0.33, 0.12, bar(270, 0.6, 36)], [0.48, 0.12, bar(220, 0.4, 36)]]);
make('clock', 0.18, 0.4, [[0, 0.05, bar(900, 1, 80)], [0.08, 0.07, bar(720, 1, 70)]]);
make('star', 0.6, 0.5, [[0, 0.55, bell(note(84), 0.8, 7)], [0.03, 0.5, bell(note(91), 0.5, 8)]]);
make('win', 1.4, 0.6, [[67, 0], [71, 0.11], [74, 0.22], [79, 0.34], [74, 0.48], [79, 0.6], [83, 0.6]].map(([n, at]) => [at, 0.75, bar(note(n), 0.8, 5.5)]));
make('lose', 1.0, 0.5, [[74, 0], [71, 0.2], [67, 0.4], [62, 0.62]].map(([n, at]) => [at, 0.4, bar(note(n), 0.9, 7)]));

// Train music: a trotting beat in G major with a wooden tune, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 108;
  const buf = buffer(64 * beat);
  const tune = [
    [0, 74], [0.5, 74], [1, 71], [1.5, 74], [2, 79], [3, 74], [4, 76], [4.5, 76], [5, 72], [5.5, 76], [6, 74],
    [8, 74], [8.5, 74], [9, 71], [9.5, 74], [10, 79], [11, 81], [12, 83], [12.5, 81], [13, 79], [13.5, 78], [14, 79],
    [16, 72], [16.5, 72], [17, 76], [17.5, 79], [18, 76], [19, 72], [20, 74], [20.5, 71], [21, 74], [21.5, 79], [22, 74],
    [24, 69], [24.5, 71], [25, 72], [25.5, 74], [26, 76], [27, 72], [28, 71], [28.5, 69], [29, 71], [30, 67],
    [32, 83], [33, 79], [33.5, 81], [34, 83], [35, 79], [36, 81], [37, 78], [37.5, 79], [38, 81], [39, 78],
    [40, 79], [41, 76], [41.5, 78], [42, 79], [43, 76], [44, 74], [45, 71], [46, 74],
    [48, 72], [48.5, 74], [49, 76], [50, 79], [51, 76], [52, 74], [52.5, 76], [53, 78], [54, 81], [55, 78],
    [56, 79], [56.5, 78], [57, 76], [57.5, 74], [58, 72], [58.5, 71], [59, 69], [60, 67], [61, 71], [62, 67],
  ];
  // Four beats to a chord: bass on one and three, chords between, and a brush like wheels on a joint.
  const G = [43, 62, 67, 71], C = [48, 64, 67, 72], D = [50, 62, 66, 69], E = [40, 64, 67, 71], A = [45, 64, 69, 72];
  const chords = [G, C, G, G, C, G, A, G, E, D, C, G, C, D, C, G];
  for (const [at, n] of tune) add(buf, at * beat, 0.5, bar(note(n), 0.4, 9), true);
  chords.forEach(([root, ...up], i) => {
    for (const k of [0, 2]) pluck(buf, (i * 4 + k) * beat, note(k ? root + 7 : root), 0.45, 0.7, true);
    for (const k of [1, 3]) for (const n of up) add(buf, (i * 4 + k) * beat, 0.16, bar(note(n), 0.11, 20), true);
    for (let k = 0; k < 4; k++) { add(buf, (i * 4 + k) * beat, 0.05, air(0.16, 0.7, fade(80)), true); add(buf, (i * 4 + k + 0.25) * beat, 0.04, air(0.1, 0.8, fade(90)), true); }
  });
  save('yard', buf, 0.6);
}
