// Sound made by calculation: the sound-design step answers with small recipes (tones that glide, swell and
// fade; notes of a tune), and this file turns a recipe into a WAV file. Nothing is recorded or downloaded.

export interface Tone {
  wave: 'sine' | 'square' | 'saw' | 'triangle' | 'noise';
  /** Pitch in Hz at the start and, when it glides, at the end. For noise: how fast the hiss changes. */
  from: number;
  to?: number;
  /** Seconds after the start of the sound at which this tone begins. */
  start?: number;
  seconds: number;
  /** Seconds to swell in and to fade out. */
  attack?: number;
  release?: number;
  /** 0 to 1. */
  volume?: number;
  /** A waver of the pitch: times per second, and how far as a part of the pitch (0.02 = 2%). */
  vibrato?: { rate: number; depth: number };
}
export interface Effect { tones: Tone[] }

/** A note: the beat it starts on, its length in beats and its pitch as a MIDI number (60 = middle C). */
export type Note = [beat: number, beats: number, pitch: number];
export interface Tune { bpm: number; beats: number; tracks: { wave: Tone['wave']; volume?: number; notes: Note[] }[] }

const RATE = 22050;
const num = (v: unknown, low: number, high: number, standard: number): number => {
  const n = Number(v);
  return Number.isFinite(n) ? Math.min(high, Math.max(low, n)) : standard;
};
const WAVES = new Set(['sine', 'square', 'saw', 'triangle', 'noise']);

function add(out: Float32Array, t: Tone): void {
  const wave = WAVES.has(t.wave) ? t.wave : 'sine';
  const seconds = num(t.seconds, 0.01, 8, 0.2), begin = Math.floor(num(t.start, 0, 60, 0) * RATE);
  const from = num(t.from, 20, 12000, 440), to = num(t.to ?? from, 20, 12000, from);
  const attack = num(t.attack, 0, seconds, 0.005), release = num(t.release, 0, seconds, Math.min(0.08, seconds / 2));
  const volume = num(t.volume, 0, 1, 0.5), n = Math.floor(seconds * RATE);
  const rate = num(t.vibrato?.rate, 0, 40, 0), depth = num(t.vibrato?.depth, 0, 0.5, 0);
  let phase = 0, held = 0, seed = 12345 + begin;
  for (let i = 0; i < n && begin + i < out.length; i++) {
    const at = i / RATE, part = i / n;
    // Pitch glides evenly to the ear, so by ratio rather than by Hz.
    const hz = from * Math.pow(to / from, part) * (1 + depth * Math.sin(2 * Math.PI * rate * at));
    const before = phase;
    phase += hz / RATE;
    const p = phase % 1;
    let v: number;
    if (wave === 'noise') {
      // A new random level each time the phase wraps: low "pitch" gives a rumble, high gives a hiss.
      if (Math.floor(phase) !== Math.floor(before) || i === 0) { seed = (seed * 1103515245 + 12345) & 0x7fffffff; held = seed / 0x3fffffff - 1; }
      v = held;
    } else v = wave === 'sine' ? Math.sin(2 * Math.PI * p) : wave === 'square' ? (p < 0.5 ? 0.6 : -0.6) : wave === 'saw' ? 0.7 * (2 * p - 1) : 4 * Math.abs(p - 0.5) - 1;
    const env = Math.min(1, attack > 0 ? at / attack : 1, release > 0 ? (seconds - at) / release : 1);
    out[begin + i] += v * volume * Math.max(0, env);
  }
}

function wav(samples: Float32Array): Uint8Array {
  // Loud mixes are pulled down as a whole instead of being cut off at the top.
  let peak = 0;
  for (const s of samples) peak = Math.max(peak, Math.abs(s));
  const gain = peak > 0.95 ? 0.95 / peak : 1;
  const bytes = new Uint8Array(44 + samples.length * 2), view = new DataView(bytes.buffer);
  const text = (at: number, s: string) => { for (let i = 0; i < s.length; i++) bytes[at + i] = s.charCodeAt(i); };
  text(0, 'RIFF'); view.setUint32(4, 36 + samples.length * 2, true); text(8, 'WAVEfmt ');
  view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, RATE, true); view.setUint32(28, RATE * 2, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
  text(36, 'data'); view.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) view.setInt16(44 + i * 2, Math.round(samples[i] * gain * 32767), true);
  return bytes;
}

/** A short effect of at most `maxSeconds`. Throws when the recipe holds no usable tone. */
export function effectWav(recipe: Effect, maxSeconds = 4): Uint8Array {
  const tones = (Array.isArray(recipe?.tones) ? recipe.tones : []).filter((t) => t && typeof t === 'object').slice(0, 8);
  if (tones.length === 0) throw new Error('the sound recipe has no tones');
  const length = Math.min(maxSeconds, Math.max(...tones.map((t) => num(t.start, 0, 60, 0) + num(t.seconds, 0.01, 8, 0.2))));
  const out = new Float32Array(Math.ceil(length * RATE));
  for (const t of tones) add(out, t);
  return wav(out);
}

/** A tune that can repeat without a gap: notes that would ring past the end are cut at the end. */
export function tuneWav(tune: Tune, maxSeconds = 40): Uint8Array {
  const bpm = num(tune?.bpm, 40, 220, 110), beat = 60 / bpm;
  const beats = Math.min(num(tune?.beats, 1, 256, 16), Math.floor(maxSeconds / beat));
  const out = new Float32Array(Math.ceil(beats * beat * RATE));
  let count = 0;
  for (const track of (Array.isArray(tune?.tracks) ? tune.tracks : []).slice(0, 4)) {
    for (const note of (Array.isArray(track?.notes) ? track.notes : []).slice(0, 400)) {
      if (!Array.isArray(note)) continue;
      const start = num(note[0], 0, beats, 0) * beat, seconds = Math.min(num(note[1], 0.05, 16, 1) * beat, beats * beat - start);
      if (seconds <= 0.01) continue;
      const hz = 440 * Math.pow(2, (num(note[2], 24, 108, 60) - 69) / 12);
      add(out, { wave: track.wave, from: hz, start, seconds, attack: 0.01, release: Math.min(0.12, seconds / 2), volume: num(track.volume, 0, 1, 0.4) });
      count++;
    }
  }
  if (count === 0) throw new Error('the tune has no notes');
  return wav(out);
}
