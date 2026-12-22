#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/dew-dye/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260404;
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
make('nope', 0.2, 0.4, [[0, 0.1, bar(220, 1, 22)], [0.08, 0.12, bar(185, 1, 20)]]);
make('shoot', 0.2, 0.45, [[0, 0.18, glide(260, 720, 0.12, 1, fade(16))], [0, 0.08, air(0.5, 0.4, fade(30))]]);
make('bounce', 0.1, 0.4, [[0, 0.1, glide(520, 380, 0.06, 1, fade(40))]]);
make('stick', 0.12, 0.4, [[0, 0.1, glide(380, 240, 0.07, 1, fade(32))]]);
// Two drops running into each other.
make('dye', 0.4, 0.45, [[0, 0.2, glide(500, 900, 0.12, 0.8, fade(14))], [0.07, 0.3, glide(700, 1250, 0.14, 0.7, fade(11))]]);
make('pop', 0.16, 0.5, [[0, 0.14, glide(620, 1180, 0.05, 1, fade(28))], [0, 0.03, air(0.5, 0.8, fade(90))]]);
make('fall', 0.7, 0.45, [0, 0.07, 0.15, 0.24, 0.34].map((at, i) => [at, 0.3, glide(1100 - i * 150, 420 - i * 40, 0.26, 0.6, fade(11))]));
make('wake', 0.42, 0.45, [[0, 0.3, bell(note(83), 0.7, 10)], [0.08, 0.34, bell(note(88), 0.7, 9)]]);
make('swap', 0.18, 0.4, [[0, 0.1, glide(420, 640, 0.07, 0.8, fade(26))], [0.07, 0.1, glide(640, 480, 0.07, 0.8, fade(26))]]);
make('star', 0.6, 0.5, [[0, 0.55, bell(note(86), 0.8, 7)], [0.03, 0.5, bell(note(93), 0.5, 8)]]);
make('win', 1.5, 0.65, [[74, 0], [78, 0.11], [81, 0.22], [86, 0.36], [78, 0.36], [90, 0.6]].map(([n, at]) => [at, 0.9, bell(note(n), 0.7, 4.5)]));
make('lose', 1.1, 0.5, [[74, 0], [71, 0.22], [67, 0.44], [62, 0.68]].map(([n, at]) => [at, 0.5, bar(note(n), 0.9, 6)]));

// Morning music: a slow waltz in D major, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 108;
  const buf = buffer(72 * beat);
  // Each line is a bar of three beats: [beat inside the bar, note].
  const tune = [
    [[0, 78], [2, 81]], [[0, 86], [2, 85]], [[0, 83], [1, 81], [2, 78]], [[0, 81]],
    [[0, 79], [2, 83]], [[0, 81], [2, 78]], [[0, 76], [1, 78], [2, 79]], [[0, 81]],
    [[0, 78], [2, 81]], [[0, 86], [2, 88]], [[0, 90], [1, 88], [2, 86]], [[0, 83]],
    [[0, 79], [1, 83], [2, 86]], [[0, 85], [2, 81]], [[0, 76], [1, 79], [2, 78]], [[0, 74]],
    [[0, 83], [2, 86]], [[0, 85], [2, 81]], [[0, 83], [1, 79], [2, 78]], [[0, 78]],
    [[0, 79], [2, 78]], [[0, 76], [1, 78], [2, 79]], [[0, 81], [2, 85]], [[0, 81]],
  ];
  const D = [50, 66, 69], G = [43, 67, 71], A = [45, 64, 69], B = [47, 66, 71], E = [52, 67, 71], F = [54, 69, 73];
  const chords = [D, B, G, D, G, D, E, A, D, B, F, G, G, A, A, D, G, A, E, B, G, E, A, A];
  tune.forEach((bar3, i) => bar3.forEach(([at, n]) => pluck(buf, (i * 3 + at) * beat, note(n), 0.45, 1.9, true)));
  chords.forEach(([root, a, b], i) => {
    const at = i * 3 * beat;
    pluck(buf, at, note(root), 0.5, 1.7, true);
    for (const k of [1, 2]) { pluck(buf, at + k * beat, note(a), 0.17, 0.8, true); pluck(buf, at + k * beat + 0.012, note(b), 0.17, 0.8, true); }
  });
  save('morning', buf, 0.65);
}
