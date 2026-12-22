#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/tide-cards/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260611;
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

make('tap', 0.08, 0.4, [[0, 0.08, bar(660, 1, 50)]]);
make('nope', 0.2, 0.4, [[0, 0.1, bar(196, 1, 22)], [0.08, 0.12, bar(165, 1, 20)]]);
// A card: a short brush and a snap.
make('take', 0.2, 0.55, [[0, 0.06, air(0.9, 0.75, (t) => Math.sin(Math.min(1, t / 0.06) * Math.PI))], [0.05, 0.14, bar(587, 0.9, 26)]]);
make('turn', 0.18, 0.5, [[0, 0.12, air(1, 0.6, (t) => Math.sin(Math.min(1, t / 0.12) * Math.PI))], [0.1, 0.05, bar(262, 0.7, 60)]]);
// The sea comes with a rising rush and goes with a falling one.
make('up', 0.7, 0.4, [[0, 0.68, air(1.2, (t) => 0.2 + t * 0.7, (t) => Math.sin(Math.min(1, t / 0.68) * Math.PI))]]);
make('down', 0.7, 0.36, [[0, 0.68, air(1.2, (t) => 0.7 - t * 0.75, (t) => Math.sin(Math.min(1, t / 0.68) * Math.PI))]]);
make('splash', 0.45, 0.5, [[0, 0.42, air(1.2, (t) => 0.8 - t * 1.4, (t) => Math.exp(-t * 9))], [0.04, 0.16, glide(480, 900, 0.09, 0.6, fade(18))], [0.14, 0.18, glide(620, 1150, 0.09, 0.4, fade(18))]]);
make('bucket', 0.6, 0.5, [[0, 0.2, bar(note(76), 0.9, 14)], [0.1, 0.2, bar(note(81), 0.9, 14)], [0.2, 0.4, bell(note(88), 0.6, 8)]]);
make('undo', 0.25, 0.4, [[0, 0.22, glide(620, 330, 0.2, 0.9, fade(12))]]);
make('star', 0.6, 0.5, [[0, 0.55, bell(note(84), 0.8, 7)], [0.03, 0.5, bell(note(91), 0.5, 8)]]);
make('win', 1.4, 0.6, [[69, 0], [72, 0.11], [76, 0.22], [81, 0.34], [79, 0.5], [81, 0.64], [84, 0.64]].map(([n, at]) => [at, 0.75, bar(note(n), 0.8, 5.5)]));
make('lose', 1.0, 0.5, [[69, 0], [67, 0.2], [64, 0.4], [60, 0.62]].map(([n, at]) => [at, 0.4, bar(note(n), 0.9, 7)]));

// Beach music: slow plucked chords and a wooden tune in F major, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 92;
  const buf = buffer(64 * beat);
  const tune = [
    [0, 72], [1.5, 74], [2, 77], [3.5, 74], [4, 72], [6, 69],
    [8, 70], [9.5, 72], [10, 74], [11.5, 72], [12, 69], [14, 67],
    [16, 72], [17.5, 74], [18, 77], [19.5, 79], [20, 81], [22, 77],
    [24, 79], [25.5, 77], [26, 74], [27.5, 72], [28, 77], [30, 72],
    [32, 81], [33.5, 79], [34, 77], [35.5, 74], [36, 77], [38, 72],
    [40, 74], [41.5, 77], [42, 79], [43.5, 77], [44, 76], [46, 72],
    [48, 81], [49.5, 82], [50, 81], [51.5, 77], [52, 79], [53.5, 77], [54, 74],
    [56, 72], [57.5, 74], [58, 77], [59.5, 76], [60, 77],
  ];
  // Four beats to a chord: bass, then three plucked notes in a lilt.
  const F = [41, 65, 69, 72], Bb = [46, 65, 70, 74], C = [48, 64, 67, 70], D = [50, 65, 69, 74], G = [43, 65, 67, 70];
  const chords = [F, F, Bb, F, F, D, G, C, D, F, Bb, C, F, G, C, F];
  for (const [at, n] of tune) add(buf, at * beat, 0.9, bar(note(n), 0.4, 5), true);
  chords.forEach(([root, ...up], i) => {
    for (const k of [0, 2]) pluck(buf, (i * 4 + k) * beat, note(k ? root + 7 : root), 0.5, 1.2, true);
    [[0.5, 0], [1, 1], [1.5, 2], [2.5, 0], [3, 2], [3.5, 1]].forEach(([k, n]) => pluck(buf, (i * 4 + k) * beat, note(up[n]), 0.2, 0.6, true));
    for (const k of [1, 3]) add(buf, (i * 4 + k) * beat, 0.06, air(0.12, 0.85, fade(70)), true);
  });
  save('beach', buf, 0.6);
}
