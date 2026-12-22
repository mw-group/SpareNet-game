#!/usr/bin/env node
// Synthesise every sound of the game into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/karakuri-clash/make-sounds.mjs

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


/** A low drum: a tone that falls quickly, with the slap of the skin. */
const drum = (f, vol, decay = 9) => { const tone = glide(f * 1.7, f, 0.05, vol, (t) => Math.min(1, t * 900) * Math.exp(-t * decay)), slap = air(vol * 0.5, 0.35, fade(60)); return (t) => tone(t) + slap(t); };
/** Two dry pieces of wood struck together. */
const clack = (f, vol, decay = 42) => (t) => vol * Math.exp(-t * decay) * (sine(f, t) + 0.7 * sine(f * 1.63, t) + 0.4 * sine(f * 2.41, t));
const puff = (vol, from, to, span) => air(vol, (t) => from + (to - from) * Math.min(1, t / span), (t) => Math.sin(Math.PI * Math.min(1, t / span)));

make('tap', 0.09, 0.45, [[0, 0.08, clack(980, 1, 60)]]);
make('clap', 0.5, 0.7, [[0, 0.16, clack(1150, 1, 30)], [0.2, 0.28, clack(1190, 1, 22)]]);
// Blows: wood on wood, heavier and lower with more power.
make('light', 0.16, 0.7, [[0, 0.12, clack(620, 0.9, 40)], [0, 0.05, air(1, 0.6, fade(70))], [0, 0.14, drum(170, 0.5, 26)]]);
make('heavy', 0.26, 0.85, [[0, 0.14, clack(430, 0.8, 30)], [0, 0.07, air(1.2, 0.5, fade(45))], [0, 0.24, drum(118, 1, 16)]]);
make('big', 0.42, 0.95, [[0, 0.18, clack(330, 0.8, 24)], [0, 0.16, air(1.3, 0.4, fade(24))], [0, 0.4, drum(82, 1.4, 9)], [0.03, 0.12, clack(520, 0.35, 34)]]);
make('guard', 0.16, 0.6, [[0, 0.14, clack(860, 1, 34)], [0.01, 0.1, clack(1320, 0.5, 48)]]);
make('swing', 0.16, 0.4, [[0, 0.16, puff(1, 0.12, 0.5, 0.15)]]);
make('whoosh', 0.3, 0.5, [[0, 0.3, puff(1, 0.05, 0.34, 0.28)]]);
make('jump', 0.18, 0.4, [[0, 0.18, glide(190, 420, 0.15, 0.6, (t) => Math.sin(Math.PI * Math.min(1, t / 0.18)))], [0, 0.12, puff(0.5, 0.1, 0.3, 0.12)]]);
make('land', 0.16, 0.5, [[0, 0.16, drum(96, 1, 26)], [0, 0.05, clack(300, 0.3, 60)]]);
make('dash', 0.22, 0.45, [[0, 0.22, puff(1, 0.3, 0.08, 0.2)], [0.02, 0.05, clack(260, 0.3, 60)], [0.09, 0.05, clack(280, 0.3, 60)]]);
make('grab', 0.24, 0.6, [[0, 0.1, clack(380, 0.8, 40)], ...[0, 1, 2, 3].map((i) => [0.05 + i * 0.04, 0.04, clack(900 + i * 90, 0.5, 90)])]);
make('slam', 0.6, 0.95, [[0, 0.58, drum(62, 1.6, 7)], [0, 0.3, air(1.2, 0.25, fade(12))], [0.02, 0.2, clack(240, 0.7, 20)], [0.1, 0.12, clack(350, 0.3, 30)]]);
make('shot', 0.4, 0.55, [[0, 0.38, puff(1, 0.15, 0.6, 0.36)], [0, 0.3, glide(300, 900, 0.25, 0.4, (t) => Math.exp(-t * 6))]]);
make('burst', 0.75, 0.75, [[0, 0.4, drum(90, 1, 10)], [0, 0.25, air(1, 0.4, fade(14))], ...Array.from({ length: 22 }, (_, i) => [0.08 + i * 0.026 + Math.abs(noise()) * 0.02, 0.05, air(0.7, 0.9, fade(90))])]);
make('super', 1.1, 0.85, [[0, 0.6, drum(70, 1.2, 6)], [0, 1.1, bell(587, 0.5, 3)], [0.09, 1, bell(880, 0.4, 3)], [0.18, 0.9, bell(1175, 0.35, 3)], [0, 0.5, puff(0.7, 0.05, 0.5, 0.45)]]);
make('ko', 1.3, 0.95, [[0, 1.2, drum(52, 1.7, 4)], [0, 0.4, air(1.2, 0.3, fade(9))], [0, 0.3, clack(300, 0.9, 16)], [0.34, 0.9, drum(58, 0.9, 5)]]);
make('gong', 1.6, 0.7, [[0, 1.6, (t) => Math.exp(-t * 2.6) * Math.min(1, t * 200) * (sine(196, t) + 0.7 * sine(271, t) + 0.5 * sine(389, t) + 0.35 * sine(527, t) + 0.25 * sine(811, t))], [0, 0.3, drum(80, 0.8, 9)]]);
make('win', 1.5, 0.7, [[0, 74], [0.13, 77], [0.26, 81], [0.42, 86]].flatMap(([t, n]) => [[t, 0.9, bar(note(n), 0.8, 5)], [t, 1, bell(note(n), 0.25, 4)]]).concat([[0, 0.3, drum(90, 0.8)], [0.42, 0.7, drum(70, 1.1, 6)]]));
make('lose', 1.1, 0.55, [[0, 74], [0.2, 70], [0.42, 65]].map(([t, n]) => [t, 0.7, bar(note(n), 1, 5)]).concat([[0.62, 0.45, drum(60, 0.9, 8)]]));

// Music: plucked strings, a flute, wood and drums, all in a five-note scale on D.
const SCALE = [50, 53, 55, 57, 60];
const pitch = (n) => SCALE[((n % 5) + 5) % 5] + 12 * Math.floor(n / 5);
const flute = (f, vol, length) => (t) => { const v = 1 + 0.006 * Math.sin(t * 33) * Math.min(1, t * 3); return vol * Math.min(1, t * 18) * Math.min(1, (length - t) * 14) * (sine(f * v, t) + 0.22 * sine(f * 2 * v, t) + 0.05 * noise()); };

/** The title: unhurried, strings and a flute above. */
{
  const beat = 60 / 92, bars = 16, buf = buffer(beat * 4 * bars);
  const base = [0, 0, 3, 3, 1, 1, 2, 0], tune = [[10, 2], [12, 1], [11, 1], [10, 3], [8, 1], [7, 2], [8, 1], [10, 1], [9, 4], [12, 2], [13, 1], [12, 1], [11, 3], [10, 1], [8, 1], [7, 1], [6, 2], [5, 4]];
  for (let b = 0; b < bars; b++) {
    const at = b * 4 * beat, r = base[(b >> 1) % 8];
    pluck(buf, at, note(pitch(r) - 12), 1, 2.2, true);
    [0, 2, 4, 5, 4, 2].forEach((d, i) => pluck(buf, at + (i + 1) * beat * 0.5 + 0.01, note(pitch(r + d)), 0.42, 1.1, true));
    add(buf, at, 0.5, drum(66, 0.5, 9), true); add(buf, at + 2.5 * beat, 0.3, drum(90, 0.3, 14), true);
    add(buf, at + 2 * beat, 0.12, clack(760, 0.16, 40), true); add(buf, at + 3.5 * beat, 0.12, clack(900, 0.11, 46), true);
  }
  let at = 8 * beat;
  for (const [n, len] of tune.concat(tune.slice(0, 9))) { if (at + len * beat < buf.length / RATE) add(buf, at, len * beat * 0.96, flute(note(pitch(n)), 0.3, len * beat * 0.96)); at += len * beat; }
  save('song', buf, 0.6);
}

/** The fight: quick, driven by drums, with an answer in the strings. */
{
  const beat = 60 / 148, bars = 24, buf = buffer(beat * 4 * bars);
  const base = [0, 0, 2, 3, 0, 0, 1, 4], riff = [0, 5, 3, 5, 2, 5, 3, 4];
  const call = [[10, 1.5], [12, 0.5], [13, 1], [12, 1], [10, 1], [8, 1], [10, 2]], reply = [[13, 1.5], [15, 0.5], [13, 1], [12, 1], [10, 0.5], [12, 0.5], [8, 1], [5, 2]];
  for (let b = 0; b < bars; b++) {
    const at = b * 4 * beat, r = base[b % 8], part = b >> 3;
    [0, 1.5, 2, 3].forEach((x) => add(buf, at + x * beat, 0.4, drum(x === 0 ? 60 : 72, x === 0 ? 1 : 0.7, 10), true));
    [1, 3].forEach((x) => add(buf, at + x * beat, 0.14, air(0.42, 0.55, fade(26)), true));
    if (b % 4 === 3) [2.5, 2.75, 3, 3.25, 3.5, 3.75].forEach((x, i) => add(buf, at + x * beat, 0.2, drum(120 + i * 12, 0.5, 18), true));
    for (let i = 0; i < 8; i++) {
      pluck(buf, at + i * beat * 0.5, note(pitch(r + riff[i]) - (i % 2 ? 0 : 12)), i % 2 ? 0.3 : 0.62, 0.5, true);
      add(buf, at + i * beat * 0.5, 0.07, clack(i % 2 ? 1250 : 930, 0.1, 70), true);
    }
    if (part !== 0 && b % 2 === 0) { let t = at; for (const [n, len] of (b % 4 ? reply : call)) { add(buf, t, len * beat * 0.94, part === 1 ? flute(note(pitch(n)), 0.26, len * beat * 0.94) : bar(note(pitch(n)), 0.3, 4), true); t += len * beat; } }
  }
  save('battle', buf, 0.62);
}
