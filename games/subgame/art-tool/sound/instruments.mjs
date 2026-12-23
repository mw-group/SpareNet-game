// Instruments made of arithmetic: plucked strings, drums, bamboo flute, bells, piano, soft strings. No samples.
//
// Every instrument is a function (f, seconds, loud, rnd, how) → Float32Array:
//   f        pitch in Hz (drums: ignored or a tuning factor)
//   seconds  how long the note is held; what rings on is added by the instrument
//   loud     0 to 1; louder notes are also brighter, as on the real thing
//   rnd      a dice function returning 0 to 1
//   how      { slide: semitones the note starts below or above its pitch }
export const RATE = 32000;
const TAU = Math.PI * 2;

export function dice(seed) { let k = seed >>> 0 || 1; return () => { k ^= k << 13; k >>>= 0; k ^= k >>> 17; k ^= k << 5; k >>>= 0; return k / 4294967296; }; }
const cents = (c) => 2 ** (c / 1200);
const len = (s) => Math.max(1, Math.round(s * RATE));

// ── filters ──
/** One pole low-pass as a function. */
export const low = (hz) => { const a = 1 - Math.exp((-TAU * hz) / RATE); let y = 0; return (x) => (y += (x - y) * a); };
/** Two-pole band-pass with a peak of one. */
export const band = (hz, q) => {
  const w = (TAU * Math.min(hz, RATE * 0.45)) / RATE, al = Math.sin(w) / (2 * q), a0 = 1 + al, b = al / a0, a1 = (-2 * Math.cos(w)) / a0, a2 = (1 - al) / a0;
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  return (x) => { const y = b * (x - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
};

/** Sine partials that die away. Each: [pitch ratio, strength, seconds to -60 dB]. `drop` bends the pitch down at the start. */
function modes(list, f, seconds, { attack = 0.0015, drop = 0, dropTime = 0.03 } = {}) {
  const n = len(seconds), out = new Float32Array(n);
  for (const [ratio, amp, t60, detune = 0] of list) {
    const hz = f * ratio + detune;
    if (hz > RATE * 0.42 || !amp) continue;
    const step = (TAU * hz) / RATE, die = 10 ** (-3 / (t60 * RATE));
    let a = amp, p = 0;
    for (let i = 0; i < n && a > 1e-5; i++, a *= die) { out[i] += Math.sin(p) * a; p += drop ? step * (1 + drop * Math.exp(-i / (dropTime * RATE))) : step; }
  }
  const k = len(attack);
  for (let i = 0; i < k && i < n; i++) out[i] *= i / k;
  return out;
}

/** The last bit of every sound goes to exact silence. */
function close(out, seconds = 0.02) { const k = Math.min(out.length, len(seconds)); for (let i = 0; i < k; i++) out[out.length - 1 - i] *= i / k; return out; }

// ── strings ──
/**
 * A plucked string after Karplus and Strong: one wave of the pluck runs round a delay line and loses its high tones first.
 * pick: where it is plucked (0 = at the bridge). tilt: how fast the overtones of the pluck fall off. damp: loss of high tones.
 */
function string(f, seconds, rnd, { t60, pick, tilt, damp, noise = 0.1, slide = 0, slideTime = 0.07, sharp = 4, release = 0.12, ring = 0 }) {
  const period = RATE / f, size = Math.ceil(period * 1.6) + 8, line = new Float32Array(size), g = 10 ** (-3 / (f * t60)), n = len(seconds + ring), out = new Float32Array(n);
  const top = Math.min(70, Math.floor((RATE * 0.42) / f)), start = Math.ceil(period) + 2, hiss = low(5000);
  for (let h = 1; h <= top; h++) {
    const a = Math.sin(h * Math.PI * pick) / h ** tilt, ph = (rnd() - 0.5) * 0.5;
    for (let i = 0; i < start; i++) line[i] += a * Math.sin((TAU * h * i) / period + ph);
  }
  for (let i = 0; i < start; i++) line[i] += hiss(rnd() * 2 - 1) * noise;
  let last = 0, w = start, off = 1;
  const quiet = 10 ** (-3 / (release * RATE)), held = len(seconds);
  for (let i = 0; i < n; i++) {
    // A string is a little sharp just after the pluck; a slide starts away from the note.
    const t = i / RATE, bend = cents(sharp * Math.exp(-t * 14) + slide * 100 * Math.max(0, 1 - t / slideTime) ** 2), d = period / bend - damp, at = w - d, j = Math.floor(at), x = at - j;
    const v = (k) => line[(((j + k) % size) + size) % size];
    const a = v(-1), b = v(0), c = v(1), e = v(2);
    const y = b + x * (0.5 * (c - a) + x * (a - 2.5 * b + 2 * c - 0.5 * e + x * (0.5 * (e - a) + 1.5 * (b - c))));
    const s = g * ((1 - damp) * y + damp * last);
    last = y; line[w % size] = s; w++;
    if (i > held) off *= quiet;
    out[i] = s * off;
  }
  const k = len(0.0012);
  for (let i = 0; i < k; i++) out[i] *= i / k;
  return out;
}
/** Adds a wooden body: resonances in Hz with sharpness and strength. */
function body(x, list, dry = 1) { const f = list.map(([hz, q, a]) => [band(hz, q), a]); return x.map((v) => v * dry + f.reduce((s, [b, a]) => s + b(v) * a, 0)); }
function level(x, peak) { let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); const k = m ? peak / m : 0; for (let i = 0; i < x.length; i++) x[i] *= k; return x; }

/** Three strings over a drum skin, struck with a large plectrum: a dry snap, bright, short. */
export function shamisen(f, seconds, loud, rnd, how = {}) {
  const s = string(f, Math.min(seconds, 1.4), rnd, { t60: 1.5 * (220 / f) ** 0.35, pick: 0.09 + rnd() * 0.02, tilt: 1.25 - loud * 0.3, damp: 0.3, noise: 0.25, slide: how.slide, release: 0.1, ring: 0.12 });
  const skin = body(s, [[330, 2.2, 0.7], [720, 2.5, 0.8], [1500, 2, 0.5]], 0.6), hit = low(2600), thump = band(420, 1.4);
  for (let i = 0; i < Math.min(skin.length, len(0.05)); i++) { const t = i / RATE, r = rnd() * 2 - 1; skin[i] += (hit(r) * 0.35 + thump(r) * 1.1) * Math.exp(-t * 150) * (0.5 + loud) * 1.2; }
  return close(level(skin, 0.2 + 0.8 * loud));
}
/** Long silk strings over a hollow board: round, slowly fading. */
export function koto(f, seconds, loud, rnd, how = {}) {
  const s = string(f, seconds, rnd, { t60: 4.2 * (220 / f) ** 0.45, pick: 0.14 + rnd() * 0.03, tilt: 1.75 - loud * 0.35, damp: 0.24, noise: 0.05, slide: how.slide, sharp: 7, release: 0.9, ring: 1.4 });
  const b = body(s, [[190, 2, 0.5], [410, 2.4, 0.45], [880, 2.4, 0.25]], 0.8), nail = low(3500);
  for (let i = 0; i < Math.min(b.length, len(0.02)); i++) b[i] += nail(rnd() * 2 - 1) * Math.exp((-i / RATE) * 320) * 0.25 * loud;
  return close(level(b, 0.2 + 0.8 * loud), 0.2);
}
/** A deep lute, for bass lines. */
export function lute(f, seconds, loud, rnd, how = {}) {
  const s = string(f, seconds, rnd, { t60: 2.6, pick: 0.17, tilt: 1.7 - loud * 0.35, damp: 0.42, noise: 0.08, slide: how.slide, release: 0.25, ring: 0.3 });
  return close(level(body(s, [[110, 1.8, 0.7], [240, 2, 0.5]], 0.8), 0.2 + 0.8 * loud), 0.05);
}

// ── drums ──
const SKIN = [[1, 1, 1], [1.59, 0.55, 0.6], [2.14, 0.38, 0.45], [2.3, 0.25, 0.4], [2.65, 0.2, 0.3], [2.92, 0.16, 0.26], [3.6, 0.08, 0.2]];
function drum(f, ring, loud, rnd, { stick = 0.3, dark = 1500, drop = 0.35 }) {
  const out = modes(SKIN.map(([r, a, t], i) => [r * (1 + (rnd() - 0.5) * 0.01), a * (i ? 0.5 + loud * 0.7 : 1), ring * t]), f, ring * 1.05, { drop: drop * loud, dropTime: 0.035, attack: 0.002 });
  const a = low(dark * (0.6 + loud)), b = band(f * 5, 1.2);
  for (let i = 0; i < Math.min(out.length, len(0.12)); i++) { const t = i / RATE, r = rnd() * 2 - 1; out[i] += a(r) * stick * 2.2 * Math.exp(-t * 90) + b(r) * stick * 2 * Math.exp(-t * 45); }
  for (let i = 0; i < out.length; i++) out[i] = Math.tanh(out[i] * (0.8 + loud * 0.5));
  return close(level(out, 0.15 + 0.85 * loud), 0.08);
}
/** The big drum, felt more than heard. */
export const odaiko = (_f, _s, loud, rnd) => drum(61, 1.9, loud, rnd, { stick: 0.22, dark: 800 });
/** The middle drum that carries a rhythm. */
export const nagado = (_f, _s, loud, rnd) => drum(104, 0.85, loud, rnd, { stick: 0.32, dark: 1500 });
/** The small tight drum. */
export const shime = (_f, _s, loud, rnd) => drum(338, 0.17, loud, rnd, { stick: 0.5, dark: 3200, drop: 0.08 });
/** A stick on the wooden rim. */
export function rim(_f, _s, loud, rnd) {
  const out = modes([[1, 1, 0.09], [1.83, 0.7, 0.06], [2.9, 0.35, 0.04]], 820 * (1 + (rnd() - 0.5) * 0.03), 0.12, { attack: 0.0006 }), a = low(3800);
  for (let i = 0; i < len(0.012); i++) out[i] += a(rnd() * 2 - 1) * 0.8 * Math.exp((-i / RATE) * 400);
  return close(level(out, 0.15 + 0.85 * loud), 0.01);
}
/** Two hardwood blocks clapped together. */
export function clappers(f, _s, loud) { return close(level(modes([[1, 1, 0.3], [2.42, 0.5, 0.16], [3.9, 0.18, 0.08]], f || 1050, 0.4, { attack: 0.0006 }), 0.15 + 0.85 * loud), 0.05); }
/** The small hand gong of festivals. */
export function kane(_f, _s, loud, rnd) { return close(level(modes([[1, 1, 0.5], [1.51, 0.6, 0.35], [2.33, 0.45, 0.22], [3.1, 0.18, 0.12]], 1480 * (1 + (rnd() - 0.5) * 0.004), 0.5, { attack: 0.0008 }), 0.15 + 0.85 * loud), 0.05); }
/** A roll that swells. `seconds` long. */
export function roll(f, seconds, loud, rnd) {
  const out = new Float32Array(len(seconds + 1.8)), one = f && f > 80 ? nagado : odaiko;
  for (let t = 0, gap = 0.13; t < seconds; t += gap, gap = Math.max(0.062, gap * 0.95)) { const v = loud * (0.18 + 0.7 * (t / seconds) ** 1.6), d = one(0, 0, v, rnd), at = len(t); for (let i = 0; i < d.length && at + i < out.length; i++) out[at + i] += d[i]; }
  return close(out, 0.1);
}

// ── bells ──
/** A singing bowl: two nearly equal tones beat slowly against each other. */
export function bowl(f, _s, loud) { return close(level(modes([[1, 1, 7], [1, 0.8, 6.4, 0.7], [2.74, 0.42, 3.6], [2.74, 0.3, 3.2, 1.1], [5.2, 0.13 * loud, 1.5], [8.2, 0.04 * loud, 0.6]], f, 5.5, { attack: 0.003 }), 0.15 + 0.85 * loud), 0.8); }
/** A glass wind chime. */
export function glass(f, _s, loud) { return close(level(modes([[1, 1, 1.3], [1.004, 0.5, 1.1], [2.63, 0.22, 0.45], [4.1, 0.05, 0.2]], f, 1.3, { attack: 0.001 }), 0.15 + 0.85 * loud), 0.2); }
/** Metal tongues on a wooden box, plucked with the thumb. */
export function kalimba(f, _s, loud, rnd) {
  const out = modes([[1, 1, 1.5 * (440 / f) ** 0.4], [2.005, 0.12, 0.6], [6.2, 0.14 * loud, 0.12], [f < 900 ? 9.4 : 3.1, 0.04, 0.06]], f, 1.4, { attack: 0.002 }), box = band(260, 1.5);
  for (let i = 0; i < len(0.03); i++) out[i] += box(rnd() * 2 - 1) * 0.6 * Math.exp((-i / RATE) * 140);
  return close(level(out, 0.15 + 0.85 * loud), 0.2);
}
/** A gong: many crowded tones that open slowly. */
export function gong(f, _s, loud, rnd) {
  const list = []; for (let i = 0; i < 26; i++) { const r = 1 + i * 0.37 + rnd() * 0.2; list.push([r, 1 / (1 + i * 0.35), 5 / (1 + i * 0.16)]); }
  const out = modes(list, f || 82, 4.5, { attack: 0.012, drop: 0.01, dropTime: 0.4 });
  return close(level(out, 0.15 + 0.85 * loud), 0.8);
}
/** A felt-hammer piano: slightly stretched overtones, two strings a note, a fast then a slow decay. */
export function piano(f, seconds, loud, rnd) {
  const list = [], long = 9 * (110 / f) ** 0.6;
  for (let h = 1; h <= 16 && f * h < 7000; h++) {
    const r = h * Math.sqrt(1 + 0.0004 * h * h), a = (Math.sin(h * Math.PI * 0.12) / h) * Math.exp(-h * (0.34 - loud * 0.2)), t = long / (1 + h * 0.35);
    list.push([r, a, t * 0.35], [r, a * 0.45, t, 0.12 * h * (0.7 + rnd() * 0.6)]);
  }
  const ring = Math.min(6, seconds + 0.35), out = modes(list, f, ring, { attack: 0.003 }), felt = low(900);
  for (let i = 0; i < len(0.02); i++) out[i] += felt(rnd() * 2 - 1) * 0.05 * Math.exp((-i / RATE) * 180);
  const from = len(seconds); for (let i = from; i < out.length; i++) out[i] *= Math.exp((-(i - from) / RATE) * 12);
  return close(level(out, 0.15 + 0.85 * loud), 0.03);
}

// ── long tones ──
/** A bamboo flute: the tone climbs into its pitch, breath goes along with it, the vibrato comes late. */
export function flute(f, seconds, loud, rnd, how = {}) {
  const n = len(seconds + 0.22), out = new Float32Array(n), air = band(f * 1.01, 5), air2 = band(Math.min(5200, f * 2.7), 0.9), wob = low(5), wob2 = low(9), rate = 4.4 + rnd() * 0.5, slide = how.slide ?? 0;
  let p = 0;
  for (let i = 0; i < n; i++) {
    const t = i / RATE, on = Math.min(1, t / 0.075), off = t > seconds ? Math.max(0, 1 - (t - seconds) / 0.22) : 1, late = Math.min(1, Math.max(0, (t - 0.4) / 0.7)), env = on * on * (3 - 2 * on) * off * off * (0.86 + 0.14 * Math.min(1, t * 2.5)), vib = Math.sin(TAU * rate * t) * late;
    const drift = wob(rnd() * 2 - 1) * 260, puff = 1 + wob2(rnd() * 2 - 1) * 2.4, r = rnd() * 2 - 1, chiff = Math.exp(-t * 26);
    p += ((TAU * f) / RATE) * cents(-55 * Math.exp(-t * 24) + slide * 100 * Math.max(0, 1 - t / 0.2) ** 2 + 20 * vib + drift - (t > seconds ? (t - seconds) * 160 : 0));
    const b = 0.55 + loud * 0.6;
    const tone = Math.sin(p) + 0.34 * b * Math.sin(2 * p + 0.4) + 0.17 * b * b * Math.sin(3 * p + 1.1) + 0.05 * b * Math.sin(4 * p) + 0.03 * b * b * Math.sin(5 * p);
    out[i] = env * (tone * puff * (1 + 0.12 * vib) + air(r) * (0.9 + 2.5 * chiff)) + (on * off) * air2(r) * (0.07 + 0.5 * chiff) * (0.5 + loud);
  }
  return close(level(out, 0.15 + 0.85 * loud), 0.01);
}
/** One wave of a sound with these overtones, read at any speed. */
function table(amps) { const size = 2048, t = new Float32Array(size + 1); amps.forEach((a, k) => { for (let i = 0; i <= size; i++) t[i] += a * Math.sin((TAU * (k + 1) * i) / size); }); return t; }
function choir(f, seconds, loud, rnd, { attack, release, amps, voices = 5, spread = 9, vibrato = 9, slide = 0 }) {
  const t = table(amps), n = len(seconds + release), out = new Float32Array(n);
  for (let v = 0; v < voices; v++) {
    const de = cents((v / (voices - 1 || 1) - 0.5) * 2 * spread), rate = 4.6 + rnd() * 1.2, ph = rnd() * TAU;
    let p = rnd();
    for (let i = 0; i < n; i++) {
      const s = i / RATE; p += ((f * de) / RATE) * (1 + 0.00058 * vibrato * Math.sin(TAU * rate * s + ph) * Math.min(1, s)) * (slide ? cents(slide * 100 * Math.max(0, 1 - s / 0.3) ** 2) : 1); p -= Math.floor(p);
      const x = p * 2048, j = x | 0; out[i] += t[j] + (t[j + 1] - t[j]) * (x - j);
    }
  }
  for (let i = 0; i < n; i++) { const s = i / RATE, a = Math.min(1, s / attack), r = s > seconds ? Math.max(0, 1 - (s - seconds) / release) : 1; out[i] *= a * a * (3 - 2 * a) * r * r; }
  return close(level(out, 0.15 + 0.85 * loud), 0.01);
}
const bowed = (f, dark) => Array.from({ length: Math.max(1, Math.min(24, Math.floor(6500 / f))) }, (_, k) => (1 / (k + 1)) * Math.exp((-(k + 1) * f) / dark));
/** Soft bowed strings that come in slowly. */
export const strings = (f, seconds, loud, rnd, how = {}) => choir(f, seconds, loud, rnd, { attack: Math.min(0.45, seconds * 0.4), release: 0.6, amps: bowed(f, 1100 + loud * 1100), slide: how.slide });
/** The same strings, struck short. */
export const stab = (f, seconds, loud, rnd, how = {}) => choir(f, Math.min(seconds, 0.22), loud, rnd, { attack: 0.018, release: 0.2, amps: bowed(f, 1700 + loud * 1600), slide: how.slide });
/** A mouth organ of reeds: still, glassy chords. */
export const reeds = (f, seconds, loud, rnd) => choir(f, seconds, loud, rnd, { attack: Math.min(0.9, seconds * 0.45), release: 0.9, voices: 3, spread: 4, vibrato: 2, amps: [1, 0.5, 0.42, 0.22, 0.16, 0.08, 0.05].slice(0, Math.max(1, Math.floor(5000 / f))) });
