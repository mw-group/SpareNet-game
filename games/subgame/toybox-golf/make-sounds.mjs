#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/toybox-golf/make-sounds.mjs

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const RATE = 22050;
const out = join(dirname(fileURLToPath(import.meta.url)), 'assets');
mkdirSync(out, { recursive: true });

// A fixed noise source, so running this again gives the same files.
let state = 20260505;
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

make('tap', 0.08, 0.4, [[0, 0.08, bar(740, 1, 50)]]);
make('nope', 0.2, 0.4, [[0, 0.1, bar(208, 1, 22)], [0.08, 0.12, bar(175, 1, 20)]]);
// A light mallet on a wooden ball, and the ball on plastic bricks.
make('hit', 0.16, 0.6, [[0, 0.14, bar(520, 1, 34)], [0, 0.03, air(0.8, 0.7, fade(90))]]);
make('wall', 0.1, 0.5, [[0, 0.09, bar(330, 1, 48)], [0, 0.02, air(0.5, 0.6, fade(120))]]);
make('drum', 0.3, 0.6, [[0, 0.28, glide(240, 120, 0.12, 1.1, fade(14))], [0, 0.05, air(0.4, 0.3, fade(60))]]);
make('wet', 0.42, 0.5, [[0, 0.4, air(1.2, (t) => 0.75 - t * 1.4, (t) => Math.exp(-t * 9))], [0.05, 0.16, glide(520, 980, 0.09, 0.6, fade(18))], [0.15, 0.16, glide(660, 1200, 0.08, 0.4, fade(20))]]);
make('honey', 0.4, 0.5, [[0, 0.2, glide(240, 110, 0.18, 1, fade(9))], [0.14, 0.24, glide(170, 260, 0.16, 0.8, fade(11))]]);
make('magnet', 0.4, 0.4, [[0, 0.38, (t) => (sine(220 + 16 * Math.sin(t * 90), t) + 0.4 * sine(442, t)) * Math.min(1, t * 60) * Math.exp(-t * 7)]]);
make('dry', 0.3, 0.45, [[0, 0.14, air(1, 0.3, (t) => Math.sin(Math.min(1, t / 0.14) * Math.PI))], [0.15, 0.14, air(1, 0.4, (t) => Math.sin(Math.min(1, t / 0.14) * Math.PI))]]);
make('stick', 0.2, 0.5, [[0, 0.18, glide(200, 90, 0.1, 1.1, fade(17))]]);
make('cling', 0.35, 0.5, [[0, 0.3, bell(940, 0.8, 14)], [0, 0.05, bar(300, 0.8, 50)]]);
make('pipe', 0.45, 0.5, [[0, 0.2, glide(180, 520, 0.18, 0.9, fade(8))], [0.2, 0.24, glide(520, 240, 0.18, 0.9, fade(9))]]);
make('door', 0.5, 0.5, [[0, 0.12, bar(392, 1, 26)], [0.1, 0.36, bell(note(79), 0.7, 9)], [0.18, 0.32, bell(note(83), 0.7, 9)]]);
make('pit', 0.6, 0.5, [[0, 0.5, glide(620, 90, 0.45, 0.9, fade(4))], [0.46, 0.12, bar(130, 1, 30)]]);
make('cup', 0.5, 0.6, [[0, 0.1, bar(440, 1, 40)], [0.07, 0.1, bar(390, 0.8, 40)], [0.13, 0.1, bar(350, 0.6, 40)], [0.2, 0.3, bell(note(88), 0.6, 9)]]);
make('star', 0.6, 0.5, [[0, 0.55, bell(note(84), 0.8, 7)], [0.03, 0.5, bell(note(91), 0.5, 8)]]);
make('win', 1.3, 0.65, [[72, 0], [76, 0.1], [79, 0.2], [84, 0.32], [79, 0.44], [84, 0.56], [88, 0.56]].map(([n, at]) => [at, 0.7, bar(note(n), 0.8, 6)]));
make('lose', 1.0, 0.5, [[72, 0], [71, 0.2], [70, 0.4], [69, 0.62]].map(([n, at]) => [at, 0.4, bar(note(n), 0.9, 7)]));

// Toy music: a small xylophone march in C major, written for this game.
// Notes that ring past the end wrap to the start, so the loop has no seam.
{
  const beat = 60 / 116;
  const buf = buffer(64 * beat);
  const tune = [
    [0, 72], [1, 76], [1.5, 77], [2, 79], [3, 79], [4, 81], [4.5, 79], [5, 77], [6, 76], [7, 74],
    [8, 72], [9, 74], [9.5, 76], [10, 77], [11, 74], [12, 76], [13, 79], [14, 84],
    [16, 72], [17, 76], [17.5, 77], [18, 79], [19, 79], [20, 81], [20.5, 83], [21, 84], [22, 81], [23, 79],
    [24, 77], [25, 81], [25.5, 79], [26, 77], [27, 74], [28, 76], [29, 74], [30, 72],
    [32, 81], [33, 81], [33.5, 83], [34, 84], [35, 81], [36, 79], [37, 76], [38, 79],
    [40, 77], [41, 77], [41.5, 79], [42, 81], [43, 77], [44, 76], [45, 72], [46, 76],
    [48, 74], [49, 76], [50, 77], [51, 79], [52, 81], [53, 83], [54, 84], [55, 83],
    [56, 81], [56.5, 79], [57, 77], [58, 79], [58.5, 77], [59, 74], [60, 72], [61, 67], [62, 72],
  ];
  // Four beats to a chord: root, chord, fifth, chord.
  const C = [48, 64, 67, 43], F = [53, 65, 69, 48], G = [43, 65, 71, 50], A = [45, 64, 69, 52];
  const chords = [C, F, F, C, C, F, G, C, F, C, F, A, G, F, G, C];
  for (const [at, n] of tune) add(buf, at * beat, 0.5, bar(note(n), 0.42, 9), true);
  chords.forEach(([root, a, b, fifth], i) => {
    for (const [k, n] of [[0, root], [2, fifth]]) pluck(buf, (i * 4 + k) * beat, note(n), 0.45, 0.8, true);
    for (const k of [1, 3]) { add(buf, (i * 4 + k) * beat, 0.2, bar(note(a), 0.13, 18), true); add(buf, (i * 4 + k) * beat, 0.2, bar(note(b), 0.13, 18), true); add(buf, (i * 4 + k) * beat, 0.05, air(0.16, 0.8, fade(80)), true); }
  });
  save('toys', buf, 0.6);
}
