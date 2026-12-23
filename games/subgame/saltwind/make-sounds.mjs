#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/saltwind/make-sounds.mjs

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
const swell = (span) => (t) => Math.sin(Math.PI * Math.min(1, t / span)) ** 2;
const thud = (f, vol, decay = 9) => glide(f * 1.8, f, 0.05, vol, (t) => Math.min(1, t * 900) * Math.exp(-t * decay));

make('tap', 0.09, 0.4, [[0, 0.08, bar(880, 1, 50)]]);
make('ring', 0.9, 0.55, [[0, 0.9, bell(784, 0.8, 4)], [0.08, 0.8, bell(1175, 0.6, 4)]]);
make('step', 1.1, 0.5, [[0, 0.8, bell(587, 0.7, 4)], [0.12, 0.8, bell(784, 0.6, 4)], [0.24, 0.8, bell(988, 0.5, 4)]]);
make('radio', 0.26, 0.28, [[0, 0.05, air(1, 0.7, fade(30))], [0.05, 0.18, (t) => 0.5 * sine(1250, t) * swell(0.18)(t)]]);
make('chirp', 0.4, 0.55, [[0, 0.16, air(1, 0.55, (t) => Math.min(1, t * 90) * Math.exp(-t * 20))], [0, 0.12, glide(1500, 900, 0.1, 0.35, fade(26))], [0, 0.3, thud(74, 0.7, 14)]]);
make('thump', 0.5, 0.85, [[0, 0.45, thud(58, 1.3, 9)], [0, 0.2, air(1, 0.3, fade(18))], [0.05, 0.14, bar(240, 0.4, 24)]]);
make('crash', 0.9, 0.8, [[0, 0.6, thud(50, 1.4, 6)], [0, 0.5, air(1.2, 0.28, fade(8))], [0.06, 0.3, bar(320, 0.4, 14)], [0.2, 0.3, bar(260, 0.3, 14)]]);
make('splash', 1.3, 0.75, [[0, 1.2, air(1.3, (t) => 0.5 * Math.exp(-t * 2.4) + 0.05, (t) => Math.min(1, t * 40) * Math.exp(-t * 3.2))], [0, 0.3, thud(66, 0.8, 9)]]);
make('stall', 0.34, 0.35, [[0, 0.32, (t) => (sine(520, t) + 0.4 * sine(1040, t)) * swell(0.32)(t)]]);
make('flaps', 0.6, 0.3, [[0, 0.58, (t) => (sine(150 + t * 40, t) + 0.5 * sine(302 + t * 80, t) + 0.25 * noise()) * swell(0.58)(t)]]);
make('drop', 0.5, 0.45, [[0, 0.08, bar(300, 0.8, 40)], [0.02, 0.46, air(0.8, 0.22, swell(0.46))]]);
make('chute', 0.4, 0.4, [[0, 0.38, air(1, 0.3, (t) => Math.min(1, t * 50) * Math.exp(-t * 10))], [0, 0.2, thud(110, 0.5, 16)]]);
make('balloon', 0.8, 0.5, [[0, 0.06, air(1, 0.8, fade(60))], [0.04, 0.7, bell(1047, 0.6, 4)], [0.12, 0.6, bell(1568, 0.4, 5)]]);
make('star', 0.8, 0.5, [[0, 0.8, bell(1175, 0.7, 5)], [0.05, 0.6, bell(1760, 0.3, 6)]]);
make('win', 1.8, 0.6, [[0, 67], [0.14, 71], [0.28, 74], [0.44, 79]].flatMap(([t, n]) => [[t, 1.1, bar(note(n), 0.7, 4)], [t, 1.2, bell(note(n), 0.3, 3)]]));
make('oh', 0.9, 0.45, [[0, 0.5, bar(note(67), 0.8, 5)], [0.18, 0.6, bar(note(62), 0.8, 5)]]);
make('stop', 1.2, 0.5, [0, 0.14, 0.31, 0.52, 0.8].map((t, i) => [t, 0.2, thud(80 - i * 7, 1 - i * 0.14, 16)]));

// Grains: half a second each, swelling in and out, laid over each other by the game while the engine runs.
// The pitch follows the throttle through the playing speed.
{
  const span = 0.64, buf = buffer(span), hiss = air(0.5, 0.08, () => 1);
  add(buf, 0, span, (t) => swell(span)(t) * (0.9 * sine(78.1, t) + 0.6 * sine(156.2, t + 0.001) + 0.34 * sine(234.4, t) + 0.2 * sine(312.5, t) + 0.12 * sine(468.8, t)) * (0.82 + 0.18 * sine(26.04, t)) + hiss(t) * swell(span)(t));
  save('engine', buf, 0.6);
}
{ const span = 1.2, buf = buffer(span); add(buf, 0, span, air(1, 0.16, swell(span))); save('wind', buf, 0.5); }
{ const span = 1.2, buf = buffer(span); add(buf, 0, span, air(1, 0.62, swell(span))); save('rain', buf, 0.35); }

const horn = (f, vol, length) => (t) => { const v = 1 + 0.004 * Math.sin(t * 30) * Math.min(1, t * 2); return vol * Math.min(1, t * 9) * Math.min(1, (length - t) * 7) * (sine(f * v, t) + 0.35 * sine(2 * f * v, t) + 0.12 * sine(3 * f * v, t)); };
const pad = (f, vol, length) => (t) => vol * Math.min(1, t * 1.6) * Math.min(1, (length - t) * 1.6) * (sine(f, t) + 0.6 * sine(f * 1.003, t) + 0.25 * sine(2 * f, t));
const CHORDS = [[48, 64, 67, 71], [45, 64, 67, 72], [41, 65, 69, 72], [43, 62, 67, 71], [48, 64, 67, 74], [40, 64, 67, 71], [41, 65, 69, 76], [43, 65, 67, 71]];

/** The club house: an easy swing of strings with a warm horn. */
{
  const beat = 60 / 104, buf = buffer(beat * 4 * 16);
  const tune = [[76, 1.5], [74, 0.5], [72, 1], [67, 1], [69, 2], [72, 2], [77, 1.5], [76, 0.5], [74, 1], [69, 1], [71, 3], [74, 1], [79, 1.5], [77, 0.5], [76, 1], [72, 1], [71, 2], [67, 2], [69, 1], [72, 1], [77, 1], [76, 1], [74, 3], [71, 1]];
  for (let b = 0; b < 16; b++) {
    const at = b * 4 * beat, c = CHORDS[b % 8];
    pluck(buf, at, note(c[0]), 0.9, 1.6, true); pluck(buf, at + 2 * beat, note(c[0] + 7), 0.7, 1.2, true);
    [1, 3].forEach((x) => c.slice(1).forEach((n, i) => pluck(buf, at + (x + i * 0.02) * beat, note(n), 0.3, 0.7, true)));
    pluck(buf, at + 2.66 * beat, note(c[2]), 0.22, 0.5, true);
  }
  let at = 0;
  for (const [n, len] of [...tune, ...tune.slice(0, 12), [76, 2], [74, 2], [72, 1], [69, 1], [67, 1], [71, 1], [72, 7], [67, 1]]) { if (at + len * beat <= buf.length / RATE) add(buf, at, len * beat * 0.95, horn(note(n - 12), 0.24, len * beat * 0.95)); at += len * beat; }
  save('club', buf, 0.55);
}

/** In the air: wide and slow, so that it never tires. */
{
  const beat = 60 / 76, buf = buffer(beat * 4 * 16);
  for (let b = 0; b < 16; b++) {
    const at = b * 4 * beat, c = CHORDS[(b * 3) % 8];
    c.forEach((n, i) => add(buf, at, beat * 4.5, pad(note(n), i ? 0.12 : 0.2, beat * 4.5), true));
    [0, 1, 2, 3, 2, 1].forEach((d, i) => pluck(buf, at + i * beat * 0.66, note(c[1 + (d % 3)] + (d === 3 ? 12 : 0)), 0.2, 1.4, true));
    if (b % 4 === 2) add(buf, at, 2.4, bell(note(c[3] + 12), 0.09, 2), true);
  }
  save('sky', buf, 0.45);
}

// A deep blow, a long rolling rumble, and pieces that come down afterwards.
make('boom', 3.2, 0.95, [
  [0, 1.2, thud(38, 1.9, 3.2)], [0, 0.25, air(1.5, 0.6, fade(16))], [0, 3.1, air(3.4, (t) => 0.02 + 0.2 * Math.exp(-t * 3.4), (t) => Math.min(1, t * 120) * (Math.exp(-t * 1.5) + 0.25 * Math.exp(-((t - 0.55) ** 2) * 18)))],
  [0.75, 0.35, bar(410, 0.16, 12)], [1.05, 0.3, bar(300, 0.14, 12)], [1.2, 0.3, thud(70, 0.25, 12)], [1.5, 0.3, bar(520, 0.09, 14)], [1.9, 0.3, bar(350, 0.08, 14)],
]);
