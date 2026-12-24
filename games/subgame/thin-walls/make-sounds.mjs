// node games/subgame/thin-walls/make-sounds.mjs: works out the tenants' own noises, one bar each, all on the same beat
// (96 a minute) and in the same key (C, five notes), so that a well filled house plays together. Writes sfx/v-*.wav.
import { mkdirSync, writeFileSync } from 'node:fs';
const RATE = 22050, BAR = 2.5, N = Math.round(RATE * BAR), BEAT = BAR / 4, dir = new URL('./assets/sfx/', import.meta.url); mkdirSync(dir, { recursive: true });
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const hz = (n) => 440 * 2 ** ((n - 69) / 12), sin = (x) => Math.sin(2 * Math.PI * x);
/** Adds a tone; what runs over the end of the bar comes in again at its beginning. */
const add = (b, at, long, f) => { const s = Math.round(at * RATE), n = Math.round(long * RATE); for (let i = 0; i < n; i++) b[(s + i) % N] += f(i / RATE, i / n); };
const env = (k, up = 0.02, down = 0.3) => Math.min(1, k / up) * Math.min(1, (1 - k) / down);
/** Noise through a soft band around f. */
const wind = (f, q) => { let lo = 0, ba = 0; return (shift = 1) => { const w = 2 * Math.sin((Math.PI * Math.min(f * shift, RATE / 6)) / RATE); lo += w * ba; const hi = rnd() * 2 - 1 - lo - q * ba; ba += w * hi; return ba; }; };
const pluck = (b, at, n, v, long = 1.1, bright = 1) => add(b, at, long, (t) => { const f = hz(n), e = Math.exp(-t * 4.2); return v * Math.min(1, t * 300) * e * (sin(f * t) + 0.42 * bright * sin(2 * f * t) * Math.exp(-t * 6) + 0.18 * bright * sin(3 * f * t) * Math.exp(-t * 9)); });
const knock = (b, at, f, v, long = 0.12, hiss = 0.3) => { const w = wind(f * 3, 0.6); add(b, at, long, (t, k) => { const e = Math.exp(-k * 7); return v * e * (sin(f * t * (1 + 0.5 * Math.exp(-t * 60))) + hiss * w()); }); };
/** A sung or spoken sound: many overtones, loud where the mouth is open. */
const voice = (b, at, long, note, v, mouth, slide = 0, shake = 0) => { let ph = 0; add(b, at, long, (t, k) => { const f = hz(note + slide * k + shake * Math.sin(t * 36)); ph += f / RATE; let s = 0; for (let h = 1; h * f < 4200 && h < 24; h++) { let g = 0; for (const [c, w, a] of mouth) g += a * Math.exp(-(((h * f - c) / w) ** 2)); s += (g / Math.sqrt(h)) * sin(h * ph); } return v * env(k, 0.12, 0.4) * s; }); };
const AH = [[750, 220, 1], [1200, 260, 0.7], [2600, 400, 0.2]], OH = [[480, 160, 1], [850, 200, 0.6]], EH = [[560, 180, 1], [1750, 300, 0.5]], MM = [[260, 130, 1], [900, 200, 0.12]];
const V = {
  piano: (b) => [72, 76, 79, 76, 81, 79, 76, 74].forEach((n, i) => pluck(b, i * BEAT / 2, n, i % 4 ? 0.3 : 0.4)),
  cello: (b) => [[0, 43, 2], [2, 48, 1], [3, 52, 1]].forEach(([at, n, l]) => { let ph = 0, lo = 0; add(b, at * BEAT, l * BEAT + 0.12, (t, k) => { ph += hz(n + 0.12 * Math.sin(t * 32) * Math.min(1, t * 3)) / RATE; const s = 2 * (ph % 1) - 1; lo += 0.16 * (s - lo); return 0.62 * env(k, 0.14, 0.16) * lo; }); }),
  radio: (b) => { [67, 69, 72, 69, 67, 64, 67, 60].forEach((n, i) => { let lo = 0, p = 0; add(b, i * BEAT / 2, BEAT * 0.48, (t, k) => { p += hz(n) / RATE; lo += 0.3 * ((p % 1 < 0.35 ? 1 : -0.54) - lo); return 0.17 * env(k, 0.05, 0.3) * lo; }); }); for (let i = 0; i < 4; i++) knock(b, i * BEAT, 90, 0.16); const w = wind(2400, 1.2); add(b, 0, BAR, () => 0.006 * w()); },
  radio2: (b) => { [48, 55, 52, 55].forEach((n, i) => add(b, i * BEAT, BEAT * 0.9, (t, k) => 0.34 * env(k, 0.03, 0.5) * (sin(hz(n) * t) + 0.3 * sin(2 * hz(n) * t)))); [0.5, 1.5, 2.5, 3.5].forEach((x) => { const w = wind(3200, 0.8); add(b, x * BEAT, 0.07, (t, k) => 0.07 * (1 - k) * w()); }); },
  radio3: (b) => { for (const n of [64, 67, 72]) add(b, 0, BAR, (t) => 0.075 * (0.75 + 0.25 * sin(t * 1.6)) * (sin(hz(n) * t) + 0.3 * sin(3 * hz(n) * t))); [[1, 76], [2.5, 79], [3, 76]].forEach(([x, n]) => pluck(b, x * BEAT, n, 0.12, 0.8)); },
  steps: (b) => { for (let i = 0; i < 4; i++) knock(b, i * BEAT, i % 2 ? 105 : 88, 0.4, 0.14, 0.12); },
  tap: (b) => [0, 0.5, 0.75, 1.25, 1.5, 2, 2.5, 2.75, 3, 3.25, 3.5].forEach((x, i) => knock(b, x * BEAT, i % 3 ? 620 : 420, i % 3 ? 0.26 : 0.4, 0.07, 0.5)),
  run: (b) => { for (let i = 0; i < 8; i++) knock(b, i * BEAT / 2, i % 2 ? 130 : 112, 0.3, 0.09, 0.25); },
  knead: (b) => [0, 2].forEach((x) => { knock(b, x * BEAT, 62, 0.7, 0.24, 0.1); const w = wind(420, 0.7); add(b, (x + 0.7) * BEAT, 0.45, (t, k) => 0.2 * Math.sin(Math.PI * k) * w(1 + k)); }),
  bird: (b) => [[0, 91, 4], [0.4, 93, -5], [1.5, 88, 5], [2, 91, 4], [2.4, 96, -7], [3.2, 91, 2]].forEach(([x, n, up]) => { let ph = 0; add(b, x * BEAT, 0.17, (t, k) => { ph += hz(n + up * Math.sin(k * 2.6)) / RATE; return 0.2 * Math.sin(Math.PI * k) * sin(ph); }); }),
  laugh: (b) => { [[0, 72], [0.5, 72], [1, 69], [1.5, 67]].forEach(([x, n], i) => voice(b, x * BEAT, 0.2, n, 0.3 - i * 0.03, AH, -1.5)); [[2.25, 79], [2.75, 76], [3.25, 72]].forEach(([x, n]) => voice(b, x * BEAT, 0.17, n, 0.2, EH, -1)); },
  page: (b) => [0, 1.5, 3].forEach((x, i) => { const w = wind(2600, 0.5); add(b, x * BEAT, 0.32, (t, k) => 0.2 * Math.sin(Math.PI * k) ** 2 * w(0.6 + k * 0.9 + i * 0.1)); }),
  snore: (b) => { const w = wind(300, 0.25), q = wind(900, 0.5); add(b, 0, 1.15, (t, k) => Math.sin(Math.PI * k) * (0.13 * w(1 + 0.4 * k) * (0.6 + 0.4 * sin(26 * t)) + 0.12 * sin(hz(36) * t))); add(b, 1.35, 0.95, (t, k) => 0.06 * Math.sin(Math.PI * k) * q(1.4 - 0.5 * k)); },
  hammer: (b) => [0, 1, 1.5, 2, 3].forEach((x, i) => { knock(b, x * BEAT, i % 2 ? 300 : 240, 0.6, 0.12, 0.35); add(b, x * BEAT, 0.3, (t) => 0.12 * Math.exp(-t * 16) * sin(hz(79) * t)); }),
  cry: (b) => { voice(b, 0, 0.95, 74, 0.26, AH, -3, 0.25); voice(b, 2 * BEAT, 1.0, 76, 0.24, EH, -4, 0.3); },
  talk: (b) => [[0, 55, OH], [0.35, 57, EH], [0.75, 60, AH], [1.25, 57, MM], [2, 60, EH], [2.35, 62, AH], [2.7, 57, OH], [3.2, 52, AH]].forEach(([x, n, m], i) => voice(b, x * BEAT, 0.2 + (i % 3) * 0.05, n, 0.27, m, i % 2 ? -2 : 1.5)),
  cricket: (b) => [0, 0.5, 1, 2, 2.5, 3].forEach((x) => add(b, x * BEAT, 0.24, (t, k) => 0.085 * Math.sin(Math.PI * k) * (0.5 + 0.5 * sin(34 * t)) * (sin(4186 * t) + 0.4 * sin(4699 * t)))),
  hm: null,
};
delete V.hm;
const save = (name, b, top = 0.72) => {
  let m = 0; for (const v of b) m = Math.max(m, Math.abs(v)); const g = m > top ? top / m : 1, out = Buffer.alloc(44 + b.length * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + b.length * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22); out.writeUInt32LE(RATE, 24); out.writeUInt32LE(RATE * 2, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(b.length * 2, 40);
  b.forEach((v, i) => out.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * g)) * 32767), 44 + i * 2)); writeFileSync(new URL(name + '.wav', dir), out);
  let r = 0; for (const v of b) r += (v * g) ** 2; return `${name} peak ${(m * g).toFixed(2)} loudness ${Math.sqrt(r / b.length).toFixed(3)}`;
};
for (const [n, f] of Object.entries(V)) { const b = new Float64Array(N); f(b); console.log(save('v-' + n, b)); }
// Somebody sits up in bed.
{ const b = new Float64Array(Math.round(RATE * 0.42)); const old = N; void old; let ph = 0; for (let i = 0; i < b.length; i++) { const k = i / b.length; ph += hz(57 + 5 * k) / RATE; let s = 0; for (let h = 1; h < 14; h++) { const f = h * hz(57 + 5 * k); s += (Math.exp(-(((f - 300) / 150) ** 2)) + 0.3 * Math.exp(-(((f - 1000) / 220) ** 2))) / Math.sqrt(h) * sin(h * ph); } b[i] = 0.34 * env(k, 0.1, 0.4) * s; } console.log(save('hm', b)); }
