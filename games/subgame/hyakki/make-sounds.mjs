// Every sound of the game: the pieces and the effects, worked out from the scores below. No samples, nothing downloaded.
//
//   node games/subgame/hyakki/make-sounds.mjs [name ...] [--wavs folder]      (needs lame or ffmpeg for the .mp3 files)
//
// All in D on the miyako-bushi scale (D Eb G A Bb = 1 2 3 4 5). How to read the notes: ../art-tool/sound/studio.mjs.
// The four pieces of the night share bars, key and tempo, so the game can go from one to the next at any fourth bar.
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { open } from '../art-tool/sound/studio.mjs';
import { RATE, bowl, clappers, flute, glass, gong, kalimba, kane, koto, low, lute, nagado, odaiko, piano, reeds, rim, roll, shamisen, shime, stab, strings } from '../art-tool/sound/instruments.mjs';

const args = process.argv.slice(2), w = args.indexOf('--wavs'), wavs = w >= 0 ? args.splice(w, 2)[1] : null;
const studio = open({ out: join(dirname(fileURLToPath(import.meta.url)), 'assets', 'sfx'), root: 62, scale: [0, 1, 5, 7, 8], only: args, wavs });

// ── the pieces ──
// Title: an empty temple yard at dusk. The flute sings the first half of the theme, twice as slow.
studio.piece('title', {
  bpm: 66, bars: 16, size: 0.85, dark: 0.45, loudness: -19, seed: 11,
  parts: [
    { on: koto, gain: 0.34, pan: -0.35, room: 0.5, loud: 0.55, human: 0.014, strum: 0.05, notes: `
      1,+4,+1 . 3 4 1' . 4 . | 1, . 4, 1 2 . . . | 3,+1+3 . 4 5 3' . 5 . | 3, . 1 3 4 . . .
      | 1,+4,+1 . 4 5 1' . 5 4 | 5,+3 . 4 . 3 . 2 . | 4,+2 . 3 4 2' . 4 . | 1,+4,+1 . . . 1' 5 4 3
      | 5,+2+3 . 5 1' 3' . 1' . | 5, . 3 5 1' . . . | 4,+2+4 . 5 1' 2' . 1' 5 | 4, . 2 4 5 . . .
      | 3,+1+3 . 5 1' 3' . 2' 1' | 4,+2 . 4 5 2' . 5 . | 4,+2+3 . 4 . 3 . 2 . | 1,+4,+1 . . . . . . .`.replace(/\n\s*\|/g, ' |').replace(/\n/g, ' ') },
    { on: flute, gain: 0.27, pan: 0.22, room: 0.75, loud: 0.5, human: 0.02, legato: 0.94, notes: `
      . . . . . . . . | . . . . . . . . | 4~ - - - 5 - 4 - | 3 - 2 - 1 - - - | . . 3 - 4 - 5 - | 1'~ - - - 4 - - - | - - . . 3 - 2 - | 1 - - - - - . .
      | 1'~ - - - 2' - 3' - | 2' - 1' - 5 - - - | . . 5 - 4 - 3 - | 4~ - - - - - . . | 1' - - 5 2' - 1' - | 5 - 4 - 3 - 4 - | 3 - 2 - - - 1 2 | 1 - - - - - - .`.replace(/\n/g, ' ') },
    { on: reeds, gain: 0.1, pan: 0, room: 0.6, loud: 0.5, steps: 2, strum: 0, notes: '1+4 - | - - | 1+3 - | - - | 1+4 - | 5,+3 1+4 | 4,+2 - | 1+4 - | 5,+3 - | - - | 4,+2 - | - - | 1+3 - | 4,+2 - | - - | 1+4 -' },
    { on: bowl, gain: 0.17, pan: 0.5, room: 0.6, loud: 0.5, steps: 1, octave: 0, notes: "1 | . | . | . | 4 | . | . | . | 5 | . | . | . | 3 | . | . | ." },
    { on: glass, gain: 0.05, pan: -0.7, wide: 0.5, room: 0.8, loud: 0.5, octave: 2, human: 0.04, notes: ". . . . . . . . | . . . . . 4 1' . | % | . . . . . . . . | . . . 5 . . 4 . | . . . . . . . . | . . . . . . 1' . | . . 4 . 5 . . ." },
    { hits: { O: [odaiko, 0.55], o: [odaiko, 0.32], k: [rim, 0.3] }, gain: 0.36, room: 0.5, steps: 8, notes: 'O.....o. | ........ | O....... | ......kk' },
  ],
});

// The theme of the night, sixteen bars of eighths.
const THEME = `
  4 - - 5 4 - 3 - | 2 - 1 - - - . . | 3 - - 4 5 - 1' - | 4~ - - - - - . . | 1' - - 2' 1' - 5 - | 4 - 5 4 3 - 2 - | 3 - 4 - 2 - - 3 | 1 - - - - - . .
  | 1' - 2' - 3' - 2' 1' | 5 - - 1' 4 - - - | 5 - 4 3 2 - 3 - | 4~ - - - . . 4 5 | 1' - - 5 2' - - 1' | 5 - 4 - 3 - 4 5 | 4 - 3 - 2 - 1 2 | 1 - - - - - . .`.replace(/\n/g, ' ');
// The same, broken up the way a shamisen player would: repeated notes, quick turns, strong plucks on the beat.
const PLAYED = `
  4! . 4 5 4 4 3 . | 2! . 1 . 1, 1 1 . | 3! . 3 4 5 5 1' . | 4!~ . 4 4_5 4 3 4 . | 1'! . 1' 2' 1' 1' 5 . | 4! 4 5 4 3 . 2 . | 3! . 4 . 2 2_3 2 3 | 1! . 1 1 4, . 1 .
  | 1'! . 2' . 3' 3' 2' 1' | 5! . 5 1' 4 4 4 . | 5! 5 4 3 2 . 3 . | 4!~ . 4 4 3 4 4 5 | 1'! . 1' 5 2' 2' 2' 1' | 5! 5 4 . 3 3 4 5 | 4! . 3 . 2 2 1 2 | 1! . 1 1_1 1 . 4, .`.replace(/\n/g, ' ');
const GROUND = "1, . . . . . 1, . | . . 1, . 4, . . . | 3, . . . . . 3, . | . . 1 . 4, . . . | 5, . . . . . 5, . | 4, . . . 2 . . . | 3, . . . 4, . . . | 1, . . . 4, . 1, . | 5, . . . . . 5, . | 3, . . . 4, . . . | 5, . . . 2 . . . | 4, . . . . . 4, . | 1, . . . 2, . . . | 5, . . . 3, . . . | 4, . . . 2, . . . | 1, . . . 4, . 1, .";
const WALK = "1, . 1, 1 1, . 4, 1 | 1, . 1, 4, 1, . 5, 4, | 3, . 3, 3 3, . 1 3 | 4, . 4, 2 4, . 3, 4, | 5, . 5, 3 5, . 5, 3 | 4, . 4, 2 4, . 2, . | 3, . 3, 1 4, . 4, 2 | 1, . 1, 4, 1 . 4, 2, | 5, . 5, 3 5, . 5, 3 | 3, . 3, 1 4, . 4, 2 | 5, . 5, 3 2, . 2, 4, | 4, . 4, 2 4, . 5, 4, | 1, . 1, 4, 2, . 2, 4, | 5, . 5, 3 3, . 3, 1 | 4, . 4, 2 2, . 2, 4, | 1, . 1, 4, 1 . 4, 1,";
const PADS = "1+4 | - | 1+3 | 4,+2 | 5,+3 | 4,+2 | 3,+4, | 1+4 | 5,+3 | 1+4 | 5,+2 | 4,+2 | 1+4 | 5,+3 | 4,+2 | 1+4";
const RIPPLE = "1 4 1' 4 | 1 4 5 4 | 3 5 1' 5 | 2 4 5 4 | 3 5 1' 3' | 2 4 2' 4 | 3 4 2' 4 | 1 4 1' 2' | 3 5 3' 1' | 1 4 1' 4 | 2 3 5 3 | 2 4 5 1' | 1 4 1' 5 | 3 5 1' 5 | 2 4 2' 1' | 1 4 1' .";
/** Every step of RIPPLE as two quick notes, the second an octave up. */
const SPARKLE = RIPPLE.split('|').map((b) => b.trim().split(' ').flatMap((n) => (n === '.' ? ['.', '.'] : [n, n + "?"])).join(' ')).join(' | ');
const D = { O: [odaiko, 0.95], o: [odaiko, 0.6], N: [nagado, 0.85], n: [nagado, 0.5], t: [nagado, 0.3], k: [rim, 0.45], K: [rim, 0.75], S: [shime, 0.8], s: [shime, 0.45], '-': [shime, 0.22], c: [kane, 0.4], C: [kane, 0.6] };

const NIGHT = { bpm: 112, bars: 16, size: 0.5, dark: 0.42, loudness: -18 };
const drums = (notes, gain = 0.5, pan = 0, room = 0.3, more = {}) => ({ hits: D, steps: 16, notes, gain, pan, room, ...more });

// First minute: footsteps on a dark road.
studio.piece('night1', { ...NIGHT, seed: 21, parts: [
  { on: koto, gain: 0.36, pan: -0.3, room: 0.45, loud: 0.6, strum: 0.04, steps: 4, notes: RIPPLE },
  { on: flute, gain: 0.2, pan: 0.25, room: 0.6, loud: 0.5, legato: 0.95, notes: THEME.split('|').map((b, i) => (i % 8 < 4 ? b : ' . . . . . . . . ')).join('|') },
  { on: lute, gain: 0.45, pan: 0.05, room: 0.2, loud: 0.6, octave: 0, notes: GROUND },
  { on: reeds, gain: 0.09, room: 0.5, steps: 1, strum: 0, notes: PADS },
  drums('o......o........ | ........k...k... | o......o........ | ........k.k.k...', 0.46),
  { on: glass, gain: 0.03, pan: 0.7, room: 0.7, loud: 0.5, octave: 2, notes: ". . . . . . . . | . . . . . . . . | . . . . . . 4 . | . 1' . . . . . ." },
] });
// Second: the procession comes nearer, the shamisen takes up the theme.
studio.piece('night2', { ...NIGHT, seed: 22, parts: [
  { on: shamisen, gain: 0.4, pan: 0.2, room: 0.28, loud: 0.62, notes: PLAYED },
  { on: koto, gain: 0.27, pan: -0.4, room: 0.4, loud: 0.55, steps: 4, notes: RIPPLE },
  { on: lute, gain: 0.48, room: 0.18, loud: 0.65, notes: GROUND },
  { on: reeds, gain: 0.08, room: 0.5, steps: 1, strum: 0, notes: PADS },
  drums('O.....o...o..... | O.....o.....o.o. | O.....o...o..... | O...o...o.o.....', 0.46),
  drums('....k.......k... | ....k.....k.k.k.', 0.3, -0.3),
  drums('..-...-...-...-. ', 0.22, 0.45),
] });
// Third: drums and strings, the koto runs.
studio.piece('night3', { ...NIGHT, seed: 23, parts: [
  { on: shamisen, gain: 0.42, pan: 0.2, room: 0.26, loud: 0.72, notes: PLAYED },
  { on: koto, gain: 0.25, pan: -0.42, room: 0.35, loud: 0.6, notes: SPARKLE },
  { on: flute, gain: 0.18, pan: 0.1, room: 0.5, loud: 0.65, legato: 0.95, octave: 1, from: 8, notes: THEME.split('|').slice(8).join('|') },
  { on: strings, gain: 0.16, pan: -0.1, room: 0.45, loud: 0.5, steps: 1, strum: 0, notes: PADS },
  { on: lute, gain: 0.46, room: 0.15, loud: 0.7, notes: WALK },
  drums('O..o..o.O...o... | O..o..o.O.o.o.o.', 0.46),
  drums('....N.......N..n | ....N..n....N.nn', 0.36, -0.25),
  drums('s.-.s.-.s.-.s.-- | s.-.s.-.s.-s-.s-', 0.24, 0.4),
] });
// Fourth: the whole parade.
studio.piece('night4', { ...NIGHT, seed: 24, parts: [
  { on: shamisen, gain: 0.42, pan: 0.24, room: 0.24, loud: 0.82, notes: PLAYED },
  { on: shamisen, gain: 0.22, pan: -0.5, room: 0.3, loud: 0.6, steps: 16, octave: -1, notes: RIPPLE.split('|').map((b) => b.trim().split(' ').flatMap((n) => (n === '.' ? ['.', '.', '.', '.'] : [n, '.', n + '?', n + '?'])).join(' ')).join(' | ') },
  { on: flute, gain: 0.2, pan: 0.05, room: 0.5, loud: 0.75, legato: 0.95, octave: 1, notes: THEME },
  { on: koto, gain: 0.2, pan: -0.42, room: 0.35, loud: 0.65, notes: SPARKLE },
  { on: strings, gain: 0.18, room: 0.4, loud: 0.65, steps: 1, strum: 0, notes: PADS },
  { on: lute, gain: 0.46, room: 0.12, loud: 0.78, notes: WALK },
  drums('O..o..O.O..o.oo. | O..o..O.O.o.oooo', 0.46),
  drums('..n.N..nn.n.N.nn | ..n.N..nn.nnNnNn', 0.36, -0.25),
  drums('S-s-S-s-S-s-S-ss', 0.25, 0.4),
  drums('c.......c.....c. | c...c...c..c..c.', 0.13, 0.65),
] });
// The lord of the parade: faster, lower, the half steps rub against each other.
studio.piece('battle', { bpm: 138, bars: 16, size: 0.55, dark: 0.45, loudness: -17.5, seed: 31, parts: [
  { on: shamisen, gain: 0.42, pan: 0.2, room: 0.22, loud: 0.85, octave: -1, steps: 8, notes: `
    1! 1 2 1 5 1 4 1 | 1! 1 2 1 3 2 1 2 | 1! 1 2 1 5 1 4 1 | 4 5 4 3 2 3 2 1 | 3! 3 4 3 1' 3 5 3 | 3! 3 4 3 5 4 3 4 | 2! 2 3 2 5 2 4 2 | 2 3 4 5 4 3 2 4
    | 1! 1 2 1 5 1 4 1 | 1! 1 2 1 3 2 1 2 | 5! 5 1' 5 2' 5 1' 5 | 5! 5 1' 5 3' 2' 1' 5 | 4! 4 5 4 2' 4 1' 4 | 4 5 1' 2' 1' 5 4 3 | 2! 2 3 2 4b 2 3 2 | 2 3 4b 3 2 1 2 1`.replace(/\n/g, ' ') },
  { on: flute, gain: 0.23, pan: -0.15, room: 0.6, loud: 0.85, octave: 1, legato: 0.96, human: 0.012, notes: `
    . . . . . . . . | . . . . . . . . | 1'~ - - - - - 5 - | 4 - - - 2~ - - - | 3~ - - - 4 - 5 - | 1' - - - 5 - 4 - | 5~ - - - 4 - 2 - | 4 - - - - - . .
    | 1'~ - - - 2' - 1' - | 5 - 4 - 5 - - - | 3'~ - - - 2' - 1' - | 5 - - - - - . . | 2'~ - - - 1' - 5 - | 4 - 5 - 1' - 2' - | 4b~ - - - 3 - 2 - | 2^ - - - 1 - - -`.replace(/\n/g, ' ') },
  { on: stab, gain: 0.2, pan: -0.1, room: 0.35, loud: 0.8, octave: 0, strum: 0, notes: "1+4 . . 1+4 . . 2+5 . | . . . . . . . . | 1+4 . . 1+4 . . 2+5 . | 4,+2 . 4,+2 . . . . . | 1+3 . . 1+3 . . 3+5 . | . . . . . . . . | 2+5 . . 2+5 . . 2+4 . | 4,+2 . 4,+2 . 4,+2 . . ." },
  { on: strings, gain: 0.17, room: 0.4, loud: 0.6, octave: -1, steps: 1, strum: 0, notes: '1+4 | - | 1+4 | 4,+2 | 1+3 | - | 2+5 | 2+4 | 1+4 | - | 3+5 | - | 2+4 | - | 2+4b | 2+4b' },
  { on: lute, gain: 0.5, room: 0.1, loud: 0.85, octave: -1, notes: '1 . 1 . 1 . 1 1 | 1 . 1 . 2 . 2 1 | % | 4 . 4 . 2 . 2 1 | 3 . 3 . 3 . 3 3 | 3 . 3 . 4 . 4 3 | 2 . 2 . 2 . 2 2 | 4 . 4 . 4 . 4 5 | 1 . 1 . 1 . 1 1 | 1 . 1 . 2 . 2 1 | 5 . 5 . 5 . 5 5 | 5 . 5 . 5 . 4 3 | 4 . 4 . 4 . 4 4 | 4 . 4 . 4 . 3 4 | 2 . 2 . 2 . 2 2 | 2 . 2 . 4 . 4 2' },
  drums('O..O..O.O...O.o. | O..O..O.O.o.OoOo', 0.5),
  drums('n.nnN.n.n.nnN.nn | n.nnN.n.NnnnNNNN', 0.36, -0.28),
  drums('S-ssS-ssS-ssS-ss', 0.23, 0.42),
  drums('................ | ................ | ................ | ............K.K.', 0.35, 0.1),
  { hits: { G: [gong, 0.7, 78] }, steps: 1, gain: 0.26, room: 0.4, notes: 'G | . | . | . | . | . | . | .' },
] });

// ── the effects ──
// What sounds many times a second is short, soft and dull; what matters rings.
/** Air moved by something quick: noise whose pitch runs from `a` to `b` Hz. */
const swish = (a, b, seconds, q = 1.4) => function air(_f, _s, loud, rnd) {
  const n = Math.round(seconds * RATE), out = new Float32Array(n), cut = low(6500); let lowS = 0, bandS = 0;
  for (let i = 0; i < n; i++) {
    const t = i / n, f = a * (b / a) ** t, k = 2 * Math.sin((Math.PI * Math.min(f, RATE / 7)) / RATE), high = rnd() * 2 - 1 - lowS - bandS / q;
    bandS += k * high; lowS += k * bandS; out[i] = cut(bandS) * Math.sin(Math.PI * t ** 0.55) * loud;
  }
  return out;
};
studio.effect('shot', { seconds: 0.14, loudness: -22, room: 0.05, play: (put) => { put(swish(1100, 3000, 0.12), null, 0, { gain: 0.5 }); put(rim, null, 0.004, { loud: 0.3, gain: 0.12 }); } });
studio.effect('hit', { seconds: 0.16, loudness: -20, room: 0.06, play: (put) => { put(shime, null, 0, { loud: 0.5, gain: 0.4 }); put(swish(900, 400, 0.07), null, 0, { gain: 0.5 }); } });
studio.effect('kill', { seconds: 0.42, loudness: -18, room: 0.14, play: (put) => { put(nagado, null, 0, { loud: 0.55, gain: 0.45 }); put(swish(1700, 330, 0.34, 2.2), null, 0.01, { gain: 0.55 }); put(kalimba, 3, 0.02, { octave: 1, loud: 0.4, gain: 0.16 }); } });
[0, 5, 7].forEach((step, i) => studio.effect('soul' + (i + 1), { seconds: 0.5, loudness: -20, room: 0.16, seed: 40 + i, play: (put) => { put(kalimba, step, 0, { octave: 1, loud: 0.6 }); put(glass, step, 0, { octave: 2, loud: 0.4, gain: 0.14 }); } }));
studio.effect('tap', { seconds: 0.22, loudness: -20, room: 0.12, play: (put) => { put(clappers, 0, 0, { octave: 1, loud: 0.5, gain: 0.35 }); put(rim, null, 0, { loud: 0.35, gain: 0.25 }); } });
studio.effect('pick', { seconds: 0.75, loudness: -17, room: 0.2, play: (put) => { put(shamisen, 7, 0, { loud: 0.6, long: 0.09 }); put(shamisen, 12, 0.085, { loud: 0.75, long: 0.5 }); put(clappers, 12, 0, { octave: 1, loud: 0.5, gain: 0.16 }); } });
// Up the whole koto, a bell on top.
studio.effect('level', { seconds: 2.2, loudness: -15.5, room: 0.3, size: 0.6, small: true, play: (put) => {
  [-5, 0, 1, 5, 7, 8, 12, 13, 17, 19].forEach((s, i) => put(koto, s, i * 0.048 - i * i * 0.0012, { loud: 0.45 + i * 0.045, long: 1.1, gain: 0.34 }));
  put(bowl, 12, 0.4, { octave: 0, loud: 0.6, gain: 0.3 }); put(glass, 19, 0.4, { octave: 1, loud: 0.6, gain: 0.14 }); put(koto, 24, 0.4, { loud: 0.8, long: 1.4, gain: 0.42 });
} });
studio.effect('heal', { seconds: 1.5, loudness: -17, room: 0.32, size: 0.6, small: true, play: (put) => { [0, 7, 12, 17].forEach((s, i) => put(kalimba, s, i * 0.085, { octave: 1, loud: 0.55, gain: 0.4 })); put(bowl, 12, 0.02, { loud: 0.4, gain: 0.24 }); } });
studio.effect('hurt', { seconds: 0.6, loudness: -15, room: 0.12, play: (put) => { put(nagado, null, 0, { loud: 0.95, gain: 0.7 }); put(shamisen, 0, 0.004, { octave: -1, loud: 0.95, gain: 0.45, slide: 1 }); put(shamisen, 1, 0.012, { octave: -1, loud: 0.8, gain: 0.3 }); put(swish(700, 240, 0.18), null, 0, { gain: 0.7 }); } });
studio.effect('thunder', { seconds: 1.5, loudness: -16, room: 0.25, size: 0.8, small: true, play: (put) => {
  put(swish(2600, 260, 0.16, 0.8), null, 0, { gain: 0.9 }); put(swish(420, 90, 0.9, 0.7), null, 0.03, { gain: 1.5 }); put(odaiko, null, 0.02, { loud: 0.9, gain: 0.6 }); put(odaiko, null, 0.17, { loud: 0.5, gain: 0.4 }); put(odaiko, null, 0.36, { loud: 0.35, gain: 0.3 });
} });
// He comes: three strokes, a gong, a flute bending down.
studio.effect('boss', { seconds: 4.2, loudness: -14.5, room: 0.35, size: 0.9, small: true, play: (put) => {
  put(roll, null, 0, { long: 0.9, loud: 0.8, gain: 0.5 }); put(odaiko, null, 0.95, { loud: 1, gain: 0.85 }); put(gong, null, 0.95, { loud: 0.9, gain: 0.55 });
  put(flute, 1, 1.0, { octave: 0, long: 1.5, loud: 0.95, gain: 0.3, slide: 4 }); put(flute, 0, 1.0, { octave: -1, long: 1.5, loud: 0.8, gain: 0.26, slide: 3 }); put(strings, 0, 0.9, { octave: -2, long: 2, loud: 0.8, gain: 0.35 }); put(strings, 1, 0.95, { octave: -1, long: 1.8, loud: 0.6, gain: 0.16 });
} });
// His charge: heard at once, gone soon.
studio.effect('charge', { seconds: 1.3, loudness: -16, room: 0.25, size: 0.7, small: true, play: (put) => { put(odaiko, null, 0, { loud: 0.95, gain: 0.7 }); put(gong, null, 0, { loud: 0.6, gain: 0.3 }); put(stab, 0, 0.01, { octave: -1, loud: 0.8, gain: 0.3 }); put(stab, 1, 0.01, { octave: -1, loud: 0.8, gain: 0.24 }); put(swish(260, 900, 0.7, 2), null, 0.05, { gain: 0.5 }); } });
// Covers the step from one piece of the night to the next; the stroke falls on the new first beat, 1.07 s in.
studio.effect('swell', { seconds: 2.6, loudness: -17, room: 0.25, size: 0.7, small: true, play: (put) => { put(roll, null, 0, { long: 1.0, loud: 0.7, gain: 0.4 }); put(odaiko, null, 60 / 56, { loud: 0.95, gain: 0.7 }); put(kane, null, 60 / 56, { loud: 0.4, gain: 0.1 }); } });
// Dawn: the theme turned to the light, on G, so that the scale sounds friendly.
studio.effect('dawn', { seconds: 6.5, loudness: -15, room: 0.4, size: 0.8, small: true, play: (put) => {
  [-7, 0, 5, 7, 10, 12, 17, 19, 22, 24].forEach((s, i) => put(koto, s, i * 0.06, { loud: 0.5 + i * 0.04, long: 2, gain: 0.3 }));
  [[12, 0.75, 0.5], [14, 1.25, 0.25], [17, 1.5, 0.9], [19, 2.4, 0.3], [21, 2.7, 0.3], [24, 3.0, 2.0]].forEach(([s, at, long]) => put(flute, s, at, { long, loud: 0.7, gain: 0.3 }));
  [5, 9, 12, 17].forEach((s) => put(strings, s, 0.7, { long: 2.0, octave: -1, loud: 0.6, gain: 0.16 })); [5, 12, 17, 21].forEach((s) => put(strings, s, 3.0, { long: 2.2, octave: -1, loud: 0.7, gain: 0.18 }));
  [[5, 0.7], [0, 1.9], [5, 3.0]].forEach(([s, at]) => put(piano, s, at, { octave: -1, long: 1.8, loud: 0.6, gain: 0.35 }));
  put(odaiko, null, 0.7, { loud: 0.7, gain: 0.5 }); put(odaiko, null, 3.0, { loud: 0.9, gain: 0.6 }); put(bowl, 17, 3.0, { loud: 0.6, gain: 0.25 }); put(glass, 24, 3.05, { octave: 1, loud: 0.6, gain: 0.08 });
} });
// The things in the yard: a flame takes, the gate rings, the well swallows, he runs into stone.
studio.effect('kindle', { seconds: 1.1, loudness: -18, room: 0.2, size: 0.6, small: true, play: (put) => { put(swish(300, 1500, 0.32, 0.9), null, 0, { gain: 0.8 }); put(swish(700, 260, 0.6, 0.8), null, 0.16, { gain: 0.45 }); [0, 7, 12].forEach((s, i) => put(koto, s, 0.08 + i * 0.05, { loud: 0.5, long: 0.7, gain: 0.26 })); } });
studio.effect('gate', { seconds: 1.9, loudness: -17, room: 0.32, size: 0.7, small: true, play: (put) => { put(clappers, 12, 0, { loud: 0.7, gain: 0.3 }); put(bowl, 12, 0.02, { loud: 0.7, gain: 0.4 }); [5, 12, 17].forEach((s, i) => put(koto, s, 0.03 + i * 0.045, { loud: 0.6, long: 1, gain: 0.3 })); put(glass, 24, 0.14, { loud: 0.5, gain: 0.12 }); put(swish(500, 2200, 0.4, 1), null, 0, { gain: 0.5 }); } });
studio.effect('splash', { seconds: 0.8, loudness: -19, room: 0.25, size: 0.5, small: true, play: (put) => { put(swish(1500, 280, 0.26, 1), null, 0, { gain: 0.7 }); put(kalimba, 12, 0.05, { loud: 0.5, gain: 0.3 }); put(kalimba, 0, 0.14, { loud: 0.6, gain: 0.35 }); } });
studio.effect('crash', { seconds: 1.4, loudness: -15.5, room: 0.22, size: 0.7, small: true, play: (put) => { put(odaiko, null, 0, { loud: 1, gain: 0.8 }); put(clappers, 0, 0, { loud: 0.9, gain: 0.35 }); put(swish(1300, 180, 0.5, 0.7), null, 0, { gain: 0.9 }); put(nagado, null, 0.13, { loud: 0.5, gain: 0.3 }); } });
// The lantern goes out.
studio.effect('over', { seconds: 4.6, loudness: -16, room: 0.4, size: 0.8, small: true, play: (put) => {
  [[12, 0], [8, 0.3], [7, 0.62], [5, 0.98], [1, 1.4], [0, 1.95]].forEach(([s, at], i) => put(shamisen, s, at, { loud: 0.7 - i * 0.05, long: 0.9, gain: 0.45, slide: i === 5 ? 1 : 0 }));
  put(flute, 1, 1.4, { long: 0.5, loud: 0.5, gain: 0.2 }); put(flute, 0, 1.93, { long: 1.7, loud: 0.45, gain: 0.22 }); put(odaiko, null, 0, { loud: 0.7, gain: 0.45 }); put(odaiko, null, 1.95, { loud: 0.85, gain: 0.55 }); put(bowl, 0, 1.97, { loud: 0.5, gain: 0.25 });
} });
