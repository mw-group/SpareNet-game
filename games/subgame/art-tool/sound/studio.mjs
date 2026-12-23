// Score, room and mixing desk. Turns short lines of notes into a finished piece or a sound effect, measures it, writes it.
//
//   const studio = open({ out: folder, root: 62, scale: [0, 1, 5, 7, 8] });       // D, miyako-bushi
//   studio.piece('night', { bpm: 112, bars: 4, parts: [{ on: koto, notes: '1 . 3 . | 4 - 5 - | % | 1 - - .', steps: 4, gain: 0.5, pan: -0.3, room: 0.4 }] });
//   studio.effect('tap', { seconds: 0.2, play: (put) => put(rim, 0, 0, { loud: 0.6 }) });
//
// Notes: 1 to 5 (as many as the scale has) are steps of the scale, ' up and , down an octave, # and b a half tone.
//   .  rest      -  hold on      %  the bar before once more      1+3+5  together (spread like a strum)      1_2_3  within one step
//   !  loud      ?  soft         ~  slides up into the note       ^  slides down into it
// Drums: one letter a step, spaces do not count: hits: { O: [odaiko, 1], o: [odaiko, 0.5] }, notes: 'O... o... | %'.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';
import { RATE, dice } from './instruments.mjs';

const db = (x) => 20 * Math.log10(Math.max(1e-9, x));

/** Reads a line of notes into { at, long, notes: [{ step, slide }], loud } counted in steps. */
export function read(text, steps, scale) {
  const bars = text.split('|').map((b) => b.trim().split(/\s+/).filter(Boolean)), list = [];
  bars.forEach((b, i) => { if (b.length === 1 && b[0] === '%') bars[i] = bars[i - 1]; });
  bars.forEach((bar, n) => {
    if (bar.length !== steps) throw new Error(`bar ${n + 1} has ${bar.length} steps, not ${steps}: ${bar.join(' ')}`);
    bar.forEach((token, k) => token.split('_').forEach((part, i, all) => {
      const at = n * steps + k + i / all.length, long = 1 / all.length;
      if (part === '.') return;
      if (part === '-') { const last = list.at(-1); if (last) last.long = at + long - last.at; return; }
      const notes = part.split('+').map((s) => {
        const m = /^(\d)([',]*)([#b]?)([!?~^]*)$/.exec(s); if (!m || +m[1] < 1 || +m[1] > scale.length) throw new Error(`bar ${n + 1}: cannot read "${s}"`);
        const oct = [...m[2]].reduce((o, c) => o + (c === "'" ? 1 : -1), 0);
        return { step: scale[+m[1] - 1] + 12 * oct + (m[3] === '#' ? 1 : m[3] === 'b' ? -1 : 0), slide: m[4].includes('~') ? -2 : m[4].includes('^') ? 1.5 : 0 };
      });
      list.push({ at, long, notes, loud: part.includes('!') ? 1.28 : part.includes('?') ? 0.62 : 1 });
    }));
  });
  return { list, bars: bars.length };
}
function readDrums(text, steps, hits) {
  const bars = text.split('|').map((b) => b.replace(/\s/g, '')), list = [];
  bars.forEach((b, i) => { if (b === '%') bars[i] = bars[i - 1]; });
  bars.forEach((b, n) => { if (b.length !== steps) throw new Error(`drum bar ${n + 1} has ${b.length} steps, not ${steps}: ${b}`); [...b].forEach((c, k) => { if (c === '.') return; const h = hits[c]; if (!h) throw new Error('no drum ' + c); list.push({ at: n * steps + k, on: h[0], loud: h[1], f: h[2] ?? 0 }); }); });
  return { list, bars: bars.length };
}

// ── the desk ──
function biquad(b0, b1, b2, a0, a1, a2) { let x1 = 0, x2 = 0, y1 = 0, y2 = 0; return (x) => { const y = (b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; }; }
export function shelf(hz, gain, high = true) {
  const A = 10 ** (gain / 40), w = (2 * Math.PI * hz) / RATE, c = Math.cos(w), al = (Math.sin(w) / 2) * Math.SQRT2, q = 2 * Math.sqrt(A) * al, s = high ? 1 : -1;
  return biquad(A * (A + 1 + s * (A - 1) * c + q), -2 * s * A * (A - 1 + s * (A + 1) * c), A * (A + 1 + s * (A - 1) * c - q), A + 1 - s * (A - 1) * c + q, 2 * s * (A - 1 - s * (A + 1) * c), A + 1 - s * (A - 1) * c - q);
}
export function highpass(hz, q = 0.707) { const w = (2 * Math.PI * hz) / RATE, c = Math.cos(w), al = Math.sin(w) / (2 * q); return biquad((1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al); }

/** A wooden room: eight echoes that feed themselves and four that blur, for each ear a little different. */
function room(input, size, dark, around) {
  const n = input.length, ears = [new Float32Array(n), new Float32Array(n)], scaleBy = (RATE / 44100) * (0.8 + size * 0.5), feed = 0.7 + size * 0.24;
  ears.forEach((out, e) => {
    const combs = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617].map((d) => ({ b: new Float32Array(Math.round((d + e * 23) * scaleBy)), i: 0, l: 0 })), blur = [556, 441, 341, 225].map((d) => ({ b: new Float32Array(Math.round((d + e * 23) * scaleBy)), i: 0 })), wait = Math.round(0.016 * RATE);
    for (let pass = around ? 0 : 1; pass < 2; pass++) for (let i = 0; i < n; i++) {
      const x = i >= wait ? input[i - wait] : around ? input[i - wait + n] : 0; let y = 0;
      for (const c of combs) { const v = c.b[c.i]; c.l = v * (1 - dark) + c.l * dark; c.b[c.i] = x + c.l * feed; if (++c.i === c.b.length) c.i = 0; y += v; }
      for (const a of blur) { const v = a.b[a.i]; a.b[a.i] = y + v * 0.5; y = v - y; if (++a.i === a.b.length) a.i = 0; }
      if (pass) out[i] = y * 0.06;
    }
  });
  return ears;
}
/** Gentle compression: both ears together, twice round for a loop so that the start knows the end. */
function press(ears, ratio, around) {
  const n = ears[0].length; let sum = 0; for (let i = 0; i < n; i++) sum += (ears[0][i] ** 2 + ears[1][i] ** 2) / 2;
  const line = db(Math.sqrt(sum / n)) + 3, up = 1 - Math.exp(-1 / (0.012 * RATE)), down = 1 - Math.exp(-1 / (0.2 * RATE)); let e = 0;
  for (let pass = around ? 0 : 1; pass < 2; pass++) for (let i = 0; i < n; i++) {
    const p = (ears[0][i] ** 2 + ears[1][i] ** 2) / 2; e += (p - e) * (p > e ? up : down);
    if (!pass) continue;
    const over = 10 * Math.log10(e + 1e-12) - line; if (over > 0) { const g = 10 ** ((-over * (1 - 1 / ratio)) / 20); ears[0][i] *= g; ears[1][i] *= g; }
  }
}
/** Keeps every peak below `top`; turns down a moment ahead of it, so nothing is cut off. */
function limit(ears, top) {
  const n = ears[0].length, look = Math.round(0.004 * RATE), need = new Float32Array(n).fill(1);
  for (let i = 0; i < n; i++) { const p = Math.max(Math.abs(ears[0][i]), Math.abs(ears[1][i])); if (p > top) { const g = top / p; for (let k = -look; k <= look; k++) { const j = (i + k + n) % n; if (need[j] > g) need[j] = g; } } }
  let s = 0; const w = 2 * look + 1; for (let k = -look; k <= look; k++) s += need[(k + n) % n];
  for (let i = 0; i < n; i++) { const g = s / w; s += need[(i + look + 1) % n] - need[(i - look + n) % n]; ears[0][i] *= g; ears[1][i] *= g; }
}

/** Loudness as the ear weighs it (ITU BS.1770, LUFS), the loudest 0.4 s, peak, and the share of tones above 8 kHz in dB. */
export function measure(ears) {
  const n = ears[0].length, block = Math.round(0.1 * RATE), power = []; let peak = 0, all = 0, high = 0;
  const w = ears.map((x) => { const a = shelf(1681, 4), b = highpass(38, 0.5), h1 = highpass(8000), h2 = highpass(8000), y = new Float32Array(n); for (let i = 0; i < n; i++) { peak = Math.max(peak, Math.abs(x[i])); all += x[i] ** 2; high += h2(h1(x[i])) ** 2; y[i] = b(a(x[i])); } return y; });
  for (let i = 0; i < n; i += block) { let s = 0; for (let k = i; k < Math.min(n, i + block); k++) for (const y of w) s += y[k] ** 2; power.push(s / block / (ears.length === 1 ? 0.5 : 1)); }
  const four = power.map((_, i) => (power[i] + (power[i + 1] ?? 0) + (power[i + 2] ?? 0) + (power[i + 3] ?? 0)) / 4), lufs = (p) => -0.691 + 10 * Math.log10(p + 1e-12), mean = (a) => a.reduce((s, v) => s + v, 0) / (a.length || 1);
  const loudEnough = four.filter((p) => lufs(p) > -70), gate = lufs(mean(loudEnough)) - 10;
  return { peak: db(peak), rms: db(Math.sqrt(all / n / ears.length)), lufs: lufs(mean(loudEnough.filter((p) => lufs(p) > gate))), loudest: lufs(Math.max(...four)), above8k: 10 * Math.log10((high + 1e-12) / (all + 1e-12)) };
}

function wav(file, ears) {
  const n = ears[0].length, c = ears.length, buf = Buffer.alloc(44 + n * 2 * c), r = dice(99);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 2 * c, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(c, 22);
  buf.writeUInt32LE(RATE, 24); buf.writeUInt32LE(RATE * 2 * c, 28); buf.writeUInt16LE(2 * c, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 2 * c, 40);
  for (let i = 0; i < n; i++) for (let e = 0; e < c; e++) buf.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(ears[e][i] * 32766 + r() - 0.5))), 44 + (i * c + e) * 2);
  writeFileSync(file, buf);
}

/** `only`: names to make, all when empty. `wavs`: a folder that also gets the pieces before compression, for checking. */
export function open({ out, root = 62, scale, only = [], wavs = null, kbps = 80 }) {
  mkdirSync(out, { recursive: true }); if (wavs) mkdirSync(wavs, { recursive: true });
  const report = [], pitch = (step, octave = 0) => 440 * 2 ** ((root + step + 12 * octave - 69) / 12);
  const wanted = (name) => !only.length || only.includes(name);

  function finish(name, ears, { around, loudness, top = -1.5, mono, small, ratio = 2 }) {
    for (const x of ears) { const h = highpass(32), s = shelf(5500, -3.5), s2 = shelf(9000, -5); if (around) for (let i = x.length - RATE; i < x.length; i++) s2(s(h(x[i]))); for (let i = 0; i < x.length; i++) x[i] = s2(s(h(x[i]))); }
    press(ears, ratio, around);
    if (mono) { const a = ears[0].map((v, i) => (v + ears[1][i]) / 2); ears = [a, a.slice()]; }
    const m = measure(ears), k = 10 ** ((loudness - (around ? m.lufs : m.loudest)) / 20); for (const x of ears) for (let i = 0; i < x.length; i++) x[i] *= k;
    limit(ears, 10 ** (top / 20));
    const end = measure(ears), data = mono ? [ears[0]] : ears, plain = join(small ? (wavs ?? out) : out, name + '.wav');
    wav(plain, data);
    let file = plain;
    if (small) {
      file = join(out, name + '.mp3');
      const args = ['--quiet', '-m', mono ? 'm' : 'j', '--abr', String(mono ? Math.round(kbps * 0.6) : kbps), '-q', '0', plain, file];
      let r = spawnSync('lame', args); if (r.error) r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', plain, '-c:a', 'libmp3lame', '-b:a', (mono ? kbps * 0.6 : kbps) + 'k', file]);
      if (r.status !== 0) throw new Error('mp3: ' + (r.error ?? r.stderr));
      if (!wavs) rmSync(plain);
    }
    const kb = readFileSync(file).length / 1024;
    report.push({ name, seconds: ears[0].length / RATE, kb, ...end });
    console.log(`${name.padEnd(9)} ${(ears[0].length / RATE).toFixed(2).padStart(6)} s ${kb.toFixed(0).padStart(5)} KB  peak ${end.peak.toFixed(1)}  rms ${end.rms.toFixed(1)}  lufs ${end.lufs.toFixed(1)}  loudest ${end.loudest.toFixed(1)}  >8k ${end.above8k.toFixed(0)} dB`);
  }
  /** Three takes of a note are kept, so repeated notes differ but nothing is worked out a hundred times. */
  const shelfOf = new Map(), nextTake = new Map();
  function note(on, f, seconds, loud, slide, rnd) {
    const key = [on.name, f.toFixed(1), seconds.toFixed(2), loud.toFixed(1), slide].join(); const k = ((nextTake.get(key) ?? -1) + 1) % 3; nextTake.set(key, k);
    const full = key + '#' + k; if (!shelfOf.has(full)) shelfOf.set(full, on(f, seconds, +loud.toFixed(1), rnd, slide ? { slide } : {})); return shelfOf.get(full);
  }

  /** Notes a half tone apart that sound together for longer than a quarter note, as a list to look through. */
  function rubs(name, parts, bars, beats) {
    const all = [];
    for (const p of parts) if (p.on) { const steps = p.steps ?? 8, q = read(p.notes, steps, p.scale ?? scale); for (let from = p.from ?? 0; from < (p.to ?? bars); from += q.bars) for (const e of q.list) for (const n of e.notes) all.push({ who: p.on.name, at: (from + e.at / steps) * beats, long: (e.long / steps) * beats, step: n.step + 12 * (p.octave ?? 0) }); }
    const found = new Map();
    for (const a of all) for (const b of all) { const both = Math.min(a.at + a.long, b.at + b.long) - Math.max(a.at, b.at), d = b.step - a.step; if (both > 0.99 && d > 0 && (d % 12 === 1 || d % 12 === 11)) { const k = `${Math.floor(Math.max(a.at, b.at) / beats) + 1}.${(Math.max(a.at, b.at) % beats) + 1}`; found.set(k, `${k} ${a.who} ${a.step}/${b.who} ${b.step} (${both})`); } }
    console.log(name, found.size, [...found.values()].join(' | '));
  }

  return {
    report, pitch,
    /** A piece that loops: what rings past the end sounds at the beginning. */
    piece(name, { bpm, bars, beats = 4, parts, size = 0.55, dark = 0.4, loudness = -18, seed = 5, loop = true, tail = 0, mono = false, ratio }) {
      if (!wanted(name)) return;
      if (process.env.RUBS) { rubs(name, parts, bars, beats); return; }
      const rnd = dice(seed * 7919), beat = 60 / bpm, n = Math.round((bars * beats * beat + tail) * RATE), ears = [new Float32Array(n), new Float32Array(n)], send = new Float32Array(n);
      for (const p of parts) {
        const steps = p.steps ?? 8, step = (beats * beat) / steps, score = p.hits ? readDrums(p.notes, steps, p.hits) : read(p.notes, steps, p.scale ?? scale);
        if (bars % score.bars) throw new Error(`${name}: a part of ${score.bars} bars does not fit into ${bars}`);
        for (let from = p.from ?? 0; from < (p.to ?? bars); from += score.bars) for (const e of score.list) (e.notes ?? [null]).forEach((q, k) => {
          const pos = e.at / steps; if (from + pos >= (p.to ?? bars)) return;
          const strong = Number.isInteger((e.at / steps) * beats) ? 1 : 0.88, loud = Math.min(1, (p.loud ?? 0.7) * e.loud * strong * (0.93 + rnd() * 0.14)), late = (rnd() - 0.5) * 2 * (p.human ?? 0.006) + k * (p.strum ?? 0.022);
          const swing = p.swing && Math.round(e.at) % 2 === 1 ? p.swing * step : 0;
          const x = p.hits ? note(e.on, e.f, 0, loud, 0, rnd) : note(p.on, pitch(q.step, p.octave ?? 0), Math.max(0.05, e.long * step * (p.legato ?? 1)), loud, q.slide, rnd);
          const at = Math.round((from * beats * beat + e.at * step + swing + late) * RATE), g = p.gain ?? 0.5, pan = (((p.pan ?? 0) + (p.wide ? (rnd() - 0.5) * p.wide : 0)) * 0.5 + 0.5) * (Math.PI / 2), l = Math.cos(pan) * 1.414 * g, r = Math.sin(pan) * 1.414 * g, s = g * (p.room ?? 0.3);
          for (let i = 0; i < x.length; i++) { let j = at + i; if (loop) j = ((j % n) + n) % n; else if (j < 0 || j >= n) continue; ears[0][j] += x[i] * l; ears[1][j] += x[i] * r; send[j] += x[i] * s; }
        });
      }
      const wet = room(send, size, dark, loop); for (let e = 0; e < 2; e++) for (let i = 0; i < n; i++) ears[e][i] += wet[e][i];
      if (!loop) for (let e = 0; e < 2; e++) for (let i = 0; i < Math.min(n, 0.4 * RATE); i++) ears[e][n - 1 - i] *= i / (0.4 * RATE);
      finish(name, ears, { around: loop, loudness, mono, small: true, ratio });
    },
    /** One sound. `play(put, rnd)`: put(instrument, step or null, start in seconds, { octave, long, loud, gain, slide, pan }). */
    effect(name, { seconds, play, room: wetness = 0.12, size = 0.3, loudness = -16, seed = 3, small = false, top }) {
      if (!wanted(name)) return;
      const rnd = dice(seed * 104729), n = Math.round(seconds * RATE), ears = [new Float32Array(n), new Float32Array(n)], send = new Float32Array(n);
      const put = (on, step, start, { octave = 0, long = 0.3, loud = 0.8, gain = 0.6, slide = 0 } = {}) => {
        const x = on(step === null ? 0 : pitch(step, octave), long, loud, rnd, slide ? { slide } : {}), at = Math.round(start * RATE);
        for (let i = 0; i < x.length && at + i < n; i++) { ears[0][at + i] += x[i] * gain; ears[1][at + i] += x[i] * gain; send[at + i] += x[i] * gain * wetness; }
      };
      play(put, rnd);
      const wet = room(send, size, 0.45, false); for (let e = 0; e < 2; e++) for (let i = 0; i < n; i++) ears[e][i] += wet[e][i];
      const k = Math.min(n, Math.round(0.25 * n)); for (let e = 0; e < 2; e++) for (let i = 0; i < k; i++) ears[e][n - 1 - i] *= (i / k) ** 1.5;
      finish(name, ears, { around: false, loudness, mono: true, small, top, ratio: 1.5 });
    },
  };
}
