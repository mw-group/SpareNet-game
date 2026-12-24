// node games/subgame/pull-the-rug/make-sounds.mjs: works out the waltz from the gramophone (four parts of the same length,
// so that instruments can leave with the guests) and the noises of rugs, knocks and hiccups. Writes assets/sfx/*.wav.
import { mkdirSync, writeFileSync } from 'node:fs';
const dir = new URL('./assets/sfx/', import.meta.url); mkdirSync(dir, { recursive: true });
let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const hz = (n) => 440 * 2 ** ((n - 69) / 12), sin = (x) => Math.sin(2 * Math.PI * x);
const save = (name, b, rate, top = 0.8) => {
  // Single spikes are rounded off, so that the rest can be loud enough.
  const by = Float64Array.from(b, Math.abs).sort(), m = by[Math.floor(b.length * 0.985)] || 1; for (let i = 0; i < b.length; i++) b[i] = Math.tanh((b[i] / m) * 0.85); const g = top, out = Buffer.alloc(44 + b.length * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + b.length * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22); out.writeUInt32LE(rate, 24); out.writeUInt32LE(rate * 2, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(b.length * 2, 40);
  b.forEach((v, i) => out.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * g)) * 32767), 44 + i * 2)); writeFileSync(new URL(name + '.wav', dir), out);
  let r = 0; for (const v of b) r += (v * g) ** 2; console.log(name, `${(b.length / rate).toFixed(2)} s, loudness ${Math.sqrt(r / b.length).toFixed(3)}, ${Math.round(out.length / 1024)} KB`);
};
const band = (rate, q) => { let lo = 0, ba = 0; return (x, f) => { const w = 2 * Math.sin((Math.PI * Math.min(f, rate / 6)) / rate); lo += w * ba; const hi = x - lo - q * ba; ba += w * hi; return ba; }; };

// ───────── The waltz: sixteen bars, D minor, a little crooked, played for people who should be in bed ─────────
const WR = 12000, BEAT = 60 / 172, BARS = 16, N = Math.round(BARS * 3 * BEAT * WR);
const CH = { Dm: [50, 62, 65, 69], Gm: [43, 62, 67, 70], A7: [45, 61, 64, 67], F: [41, 60, 65, 69], C7: [48, 58, 64, 67], D7: [50, 60, 66, 69] };
const BARLIST = ['Dm', 'Dm', 'Gm', 'Dm', 'A7', 'A7', 'Dm', 'Dm', 'F', 'C7', 'F', 'D7', 'Gm', 'Dm', 'A7', 'Dm'];
const TUNE = [[[0, 74, 1], [1, 77, 1], [2, 81, 1]], [[0, 86, 2], [2, 81, 1]], [[0, 82, 1], [1, 79, 1], [2, 74, 1]], [[0, 77, 2.6]], [[0, 76, 1], [1, 73, 1], [2, 69, 1]], [[0, 79, 2], [2, 76, 1]], [[0, 77, 1.5], [1.5, 76, 0.5], [2, 74, 1]], [[0, 69, 2], [2, 70, 0.5], [2.5, 71, 0.5]],
  [[0, 72, 1], [1, 77, 1], [2, 81, 1]], [[0, 82, 2], [2, 79, 1]], [[0, 81, 1], [1, 84, 1], [2, 81, 1]], [[0, 78, 2], [2, 74, 1]], [[0, 79, 1], [1, 82, 1], [2, 86, 1]], [[0, 86, 1], [1, 81, 1], [2, 77, 1]], [[0, 79, 1], [1, 76, 1], [2, 73, 1]], [[0, 74, 1.8]]];
const part = (name, fn) => {
  const b = new Float64Array(N), add = (at, long, f) => { const s = Math.round(at * BEAT * WR), n = Math.round(long * BEAT * WR); for (let i = 0; i < n; i++) b[(s + i) % N] += f(i / WR, i / n); }; fn(add);
  // Through the horn of a gramophone: no deep, no high.
  let lo = 0, hi = 0; for (let k = 0; k < 2; k++) for (let i = 0; i < N; i++) { lo += 0.62 * (b[i] - lo); hi += 0.05 * (lo - hi); if (k) b[i] = lo - hi * 0.7; }
  save(name, b, WR, 0.62);
};
part('waltz-band', (add) => BARLIST.forEach((c, i) => { const [r, ...h] = CH[c]; add(i * 3, 0.9, (t, k) => 0.9 * Math.min(1, t * 90) * (1 - k) ** 1.4 * (sin(hz(r) * t) + 0.5 * sin(2 * hz(r) * t) + 0.25 * sin(3 * hz(r) * t))); for (const q of [1, 2.03]) for (const n of h) add(i * 3 + q, 0.55, (t, k) => 0.2 * Math.min(1, t * 200) * (1 - k) ** 1.8 * (sin(hz(n) * t) + 0.4 * sin(2 * hz(n) * t))); }));
part('waltz-reed', (add) => TUNE.forEach((bar, i) => bar.forEach(([at, n, l]) => add(i * 3 + at + (at ? 0.04 : 0), l * 0.94, (t, k) => { const f = hz(n - 12) * (1 + 0.0025 * sin(5.4 * t) * Math.min(1, t * 4)), e = Math.min(1, t * 45) * Math.min(1, (1 - k) * 7); return 0.34 * e * (sin(f * t) + 0.55 * sin(3 * f * t) + 0.24 * sin(5 * f * t) + 0.1 * sin(7 * f * t)); }))));
part('waltz-bells', (add) => BARLIST.forEach((c, i) => { const h = CH[c].slice(1), q = i % 4 === 3 ? [0, 1, 2, 1] : [2, 1, 0]; q.forEach((x, j) => add(i * 3 + (q.length === 4 ? j * 0.75 : j) + (q.length === 4 ? 0 : 0.5), 1.6, (t) => { const f = hz(h[x] + 24); return 0.3 * Math.exp(-t * 7) * Math.min(1, t * 600) * (sin(f * t) + 0.3 * sin(2.76 * f * t) * Math.exp(-t * 14)); })); }));
part('waltz-fiddle', (add) => TUNE.forEach((bar, i) => bar.forEach(([at, n, l], j) => { let ph = 0, lo = 0; add(i * 3 + at - 0.02, l * 1.02, (t, k) => { const from = j ? 0 : -0.7; ph += hz(n + from * Math.exp(-t * 24) + 0.16 * sin(5.8 * t) * Math.min(1, t * 3.4)) / WR; lo += 0.5 * (2 * (ph % 1) - 1 - lo); return 0.42 * Math.min(1, t * 16) * Math.min(1, (1 - k) * 6) * lo; }); })));

// ───────── Noises ─────────
const R = 22050, make = (name, long, fn, top) => { const b = new Float64Array(Math.round(long * R)); fn(b, (at, l, f) => { const s = Math.round(at * R), n = Math.min(Math.round(l * R), b.length - s); for (let i = 0; i < n; i++) b[s + i] += f(i / R, i / n); }); save(name, b, R, top); };
// A length of cloth jerked straight: a rush that climbs, a crack, the air after it.
for (const [i, up] of [[1, 1], [2, 1.16]]) make('pull' + i, 0.5, (_, add) => { const a = band(R, 0.55), c = band(R, 0.3), d = band(R, 0.8); add(0, 0.13, (t, k) => 0.9 * k * k * a(rnd() * 2 - 1, (500 + 3000 * k * k) * up)); add(0.125, 0.07, (t) => 2.6 * Math.exp(-t * 70) * c(rnd() * 2 - 1, 2300 * up)); add(0.125, 0.12, (t) => 1.1 * Math.exp(-t * 30) * sin(150 * up * t * (1 + Math.exp(-t * 50)))); add(0.15, 0.34, (t, k) => 0.5 * (1 - k) ** 2 * d(rnd() * 2 - 1, 1500 - 1000 * k)); });
make('pull-low', 0.9, (_, add) => { const a = band(R, 0.7); add(0.1, 0.8, (t, k) => (1 - k) ** 1.6 * Math.min(1, t * 120) * (sin(52 * t * (1 + 0.6 * Math.exp(-t * 18))) + 0.4 * sin(104 * t) + 0.35 * a(rnd() * 2 - 1, 260 - 150 * k))); }, 0.9);
make('roll', 0.75, (_, add) => { const a = band(R, 0.7); add(0, 0.75, (t, k) => Math.sin(Math.PI * Math.min(1, k * 1.05)) ** 0.7 * (0.55 + 0.45 * sin(11 * t * (1 + 0.4 * k))) * a(rnd() * 2 - 1, 500 + 260 * sin(11 * t))); add(0.66, 0.08, (t) => 0.8 * Math.exp(-t * 60) * sin(120 * t)); }, 0.5);
// People are bowling pins in this house.
[[1, 640], [2, 760], [3, 540]].forEach(([i, f]) => make('pin' + i, 0.3, (_, add) => { const a = band(R, 0.4); add(0, 0.3, (t) => Math.exp(-t * 34) * (sin(f * t) + 0.7 * sin(f * 2.31 * t) * Math.exp(-t * 30) + 0.4 * sin(f * 3.9 * t) * Math.exp(-t * 60)) + 0.9 * Math.exp(-t * 120) * a(rnd() * 2 - 1, 2600)); add(0.05 + i * 0.012, 0.2, (t) => 0.4 * Math.exp(-t * 46) * sin(f * 1.27 * t)); }));
make('post', 0.55, (_, add) => { const a = band(R, 0.5); add(0, 0.55, (t) => 1.1 * Math.exp(-t * 16) * sin(96 * t * (1 + 0.8 * Math.exp(-t * 60))) + 0.5 * Math.exp(-t * 26) * sin(410 * t) + 0.3 * Math.exp(-t * 14) * sin(1130 * t) + 0.8 * Math.exp(-t * 90) * a(rnd() * 2 - 1, 1500)); }, 0.9);
make('wall', 0.4, (_, add) => { const a = band(R, 0.8); add(0, 0.4, (t) => Math.exp(-t * 20) * sin(84 * t * (1 + Math.exp(-t * 70))) + 0.7 * Math.exp(-t * 55) * a(rnd() * 2 - 1, 700)); }, 0.8);
make('soft', 0.3, (_, add) => { const a = band(R, 1); add(0, 0.3, (t, k) => Math.sin(Math.PI * Math.sqrt(k)) * a(rnd() * 2 - 1, 420 - 200 * k)); }, 0.45);
const AH = [[620, 200, 1], [1150, 260, 0.6]], OH = [[430, 150, 1], [800, 200, 0.5]], EE = [[330, 120, 1], [2100, 350, 0.45]];
const voice = (add, at, long, from, to, v, mouth) => { let ph = 0; add(at, long, (t, k) => { const f = hz(from + (to - from) * k); ph += f / R; let s = 0; for (let h = 1; h * f < 4400 && h < 26; h++) { let g = 0; for (const [c, w, a] of mouth) g += a * Math.exp(-(((h * f - c) / w) ** 2)); s += (g / Math.sqrt(h)) * sin(h * ph); } return v * Math.min(1, k * 9) * Math.min(1, (1 - k) * 3) * s; }); };
// Hic. A squeak that jumps up and is shut off.
[[1, 64, 76, EE], [2, 55, 68, AH], [3, 70, 81, EE], [4, 47, 59, OH]].forEach(([i, a, b, m]) => make('hic' + i, 0.24, (_, add) => { voice(add, 0, 0.12, a, b, 1, m); const w = band(R, 0.6); add(0.115, 0.05, (t) => 0.5 * Math.exp(-t * 90) * w(rnd() * 2 - 1, 1200)); voice(add, 0.16, 0.06, a - 5, a - 8, 0.25, OH); }, 0.5));
[[1, 67, 74, OH], [2, 57, 65, OH], [3, 72, 78, AH]].forEach(([i, a, b, m]) => make('oh' + i, 0.4, (_, add) => { voice(add, 0, 0.14, a, b, 0.9, m); voice(add, 0.13, 0.26, b, a - 3, 1, m); }, 0.42));
make('smash', 0.9, (_, add) => { const a = band(R, 0.35); add(0, 0.1, (t) => 1.2 * Math.exp(-t * 60) * a(rnd() * 2 - 1, 3400)); for (let i = 0; i < 16; i++) { const f = 2100 + rnd() * 4300, at = i < 6 ? rnd() * 0.02 : 0.04 + rnd() * 0.4, v = 0.45 * (1 - at); add(at, 0.35, (t) => v * Math.exp(-t * (18 + f / 260)) * sin(f * t)); } }, 0.6);
make('strike', 2.2, (_, add) => { for (const [f, v, d] of [[196, 0.7, 1.6], [392, 1, 1.9], [471, 0.6, 2.4], [588, 0.5, 3], [784, 0.45, 3.6], [1175, 0.25, 6]]) add(0, 2.2, (t, k) => v * Math.exp(-t * d) * Math.min(1, t * 400) * Math.min(1, (1 - k) * 8) * sin(f * t)); }, 0.7);
make('great', 1.9, (_, add) => { const a = band(R, 0.6), c = band(R, 0.8); add(0, 0.55, (t, k) => 0.9 * k * k * a(rnd() * 2 - 1, 260 + 2600 * k * k)); add(0.54, 1.3, (t, k) => 1.6 * (1 - k) ** 2 * Math.min(1, t * 200) * (sin(46 * t * (1 + 0.8 * Math.exp(-t * 14))) + 0.6 * c(rnd() * 2 - 1, 700 - 500 * k))); }, 0.9);
