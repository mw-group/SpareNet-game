#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/paper-duel/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260303;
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

/** Paper: short bursts of bright noise. */
const rustle = (vol, cut, span) => air(vol, cut, (t) => Math.sin(Math.min(1, t / span) * Math.PI) * (0.6 + 0.4 * Math.sin(t * 190)));

make('tap', 0.08, 0.4, [[0, 0.08, bar(784, 1, 50)]]);
make('pick', 0.1, 0.3, [[0, 0.1, rustle(1, 0.6, 0.1)]]);
make('nope', 0.2, 0.4, [[0, 0.1, bar(196, 1, 22)], [0.08, 0.12, bar(165, 1, 20)]]);
make('draw', 0.12, 0.3, [[0, 0.12, rustle(1, 0.45, 0.12)]]);
make('play', 0.18, 0.4, [[0, 0.18, rustle(1, 0.35, 0.18)], [0.1, 0.08, bar(330, 0.5, 40)]]);
make('fold', 0.34, 0.45, [[0, 0.12, rustle(1, 0.5, 0.12)], [0.11, 0.12, rustle(1, 0.6, 0.12)], [0.22, 0.12, bar(587, 0.8, 24)]]);
make('crease', 0.4, 0.5, [[0, 0.14, rustle(1, 0.7, 0.14)], [0.1, 0.3, bar(784, 0.9, 12)], [0.17, 0.23, bar(1175, 0.7, 14)]]);
make('tear', 0.4, 0.5, [[0, 0.4, air(1.4, (t) => 0.8 - t, (t) => Math.exp(-t * 6) * (0.4 + 0.6 * Math.abs(Math.sin(t * 160))))]]);
make('hit', 0.18, 0.55, [[0, 0.12, glide(420, 160, 0.1, 1, fade(22))], [0, 0.07, air(0.8, 0.5, fade(45))]]);
make('block', 0.22, 0.4, [[0, 0.2, bar(262, 1, 26)], [0, 0.05, air(0.5, 0.3, fade(60))]]);
make('guard', 0.3, 0.4, [[0, 0.28, bar(440, 0.8, 14)], [0.05, 0.25, bar(660, 0.6, 16)]]);
make('mend', 0.45, 0.4, [[0, 0.4, bell(note(76), 0.7, 9)], [0.09, 0.36, bell(note(83), 0.7, 9)]]);
make('stick', 0.25, 0.4, [[0, 0.22, glide(300, 140, 0.18, 1, fade(12))]]);
make('turn', 0.5, 0.35, [[0, 0.3, bar(note(71), 0.8, 12)], [0.12, 0.36, bar(note(76), 0.8, 11)]]);
make('smash', 0.28, 0.65, [[0, 0.24, glide(200, 70, 0.14, 1.1, fade(14))], [0, 0.14, air(1, 0.4, fade(28))]]);
make('hurt', 0.45, 0.75, [[0, 0.4, glide(150, 48, 0.24, 1.3, fade(9))], [0, 0.2, air(1, 0.25, fade(18))], [0.02, 0.2, bar(110, 0.6, 14)]]);
make('cut', 0.3, 0.5, [[0, 0.09, air(1.4, 0.95, fade(40))], [0.09, 0.14, air(1.4, 0.95, fade(26))], [0.09, 0.16, bell(2600, 0.3, 26)]]);
make('blow', 0.7, 0.45, [[0, 0.7, air(1.2, (t) => 0.06 + 0.3 * Math.sin(t * 4.4), (t) => Math.sin(Math.min(1, t / 0.7) * Math.PI))]]);
make('grow', 0.5, 0.55, [[0, 0.5, glide(90, 210, 0.45, 1, (t) => Math.min(1, t * 9) * Math.exp(-t * 2.4))]]);
make('soak', 0.4, 0.45, [0, 0.12, 0.2].map((at, i) => [at, 0.16, glide(900 - i * 140, 420, 0.1, 0.9, fade(18))]));
make('win', 1.3, 0.65, [[71, 0], [76, 0.12], [80, 0.24], [83, 0.38]].map(([n, at]) => [at, 0.9, bar(note(n), 0.8, 5)]));
make('lose', 1.2, 0.5, [[69, 0], [68, 0.24], [64, 0.48], [57, 0.74]].map(([n, at]) => [at, 0.6, bar(note(n), 0.9, 6)]));
make('clear', 2.2, 0.7, [[64, 0], [71, 0.14], [76, 0.28], [80, 0.42], [83, 0.6], [88, 0.6], [80, 0.9], [76, 0.9], [92, 0.9]].map(([n, at]) => [at, 1.2, bell(note(n), 0.55, 3.4)]));

// Desk music: a light, walking tune in a major key, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 100;
  const buf = buffer(48 * beat);
  const tune = [
    [0, 76], [1, 80], [1.5, 78], [2, 76], [3, 71], [4, 73], [5, 76], [6, 78], [7.5, 76],
    [8, 80], [9, 83], [9.5, 81], [10, 80], [11, 76], [12, 78], [14, 71],
    [16, 76], [17, 80], [17.5, 78], [18, 76], [19, 71], [20, 73], [21, 76], [22, 81], [23.5, 80],
    [24, 78], [25, 76], [26, 75], [27, 78], [28, 76],
    [32, 73], [33, 76], [34, 81], [35, 80], [36, 78], [37, 76], [38, 73], [40, 71], [41, 75], [42, 78], [43, 81], [44, 80], [45, 78], [46, 75],
  ];
  // Two beats to a chord: its root, then two notes plucked over it.
  const chords = [
    [40, 64, 68], [40, 64, 68], [45, 64, 69], [47, 63, 69], [40, 64, 68], [49, 64, 68], [42, 61, 69], [47, 63, 66],
    [40, 64, 68], [40, 64, 68], [45, 64, 69], [45, 61, 69], [42, 61, 69], [47, 63, 69], [40, 64, 68], [40, 59, 68],
    [45, 61, 64], [45, 64, 69], [42, 61, 69], [49, 61, 64], [47, 63, 66], [47, 63, 69], [40, 64, 68], [47, 63, 69],
  ];
  for (const [at, n] of tune) pluck(buf, at * beat, note(n), 0.5, 1.8, true);
  chords.forEach(([root, a, b], i) => {
    const at = i * 2 * beat;
    pluck(buf, at, note(root), 0.55, 1.6, true);
    pluck(buf, at + beat, note(a), 0.2, 0.9, true);
    pluck(buf, at + beat * 1.5, note(b), 0.2, 0.9, true);
    add(buf, at + beat, 0.09, air(0.22, 0.6, fade(48)), true);
  });
  save('desk', buf, 0.65);
}
