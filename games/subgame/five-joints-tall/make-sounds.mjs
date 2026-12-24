// node games/subgame/five-joints-tall/make-sounds.mjs: works out the sounds of bamboo and of the animals, and the quick
// drum that comes in when somebody has got short. Writes assets/sfx/*.wav.
import { mkdirSync, writeFileSync } from 'node:fs';
const dir = new URL('./assets/sfx/', import.meta.url); mkdirSync(dir, { recursive: true });
let seed = 23; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, sin = (x) => Math.sin(2 * Math.PI * x), R = 22050;
const save = (name, b, top) => {
  const by = Float64Array.from(b, Math.abs).sort(), m = by[Math.floor(b.length * 0.985)] || 1; for (let i = 0; i < b.length; i++) b[i] = Math.tanh((b[i] / m) * 0.85); const out = Buffer.alloc(44 + b.length * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + b.length * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22); out.writeUInt32LE(R, 24); out.writeUInt32LE(R * 2, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(b.length * 2, 40);
  b.forEach((v, i) => out.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * top)) * 32767), 44 + i * 2)); writeFileSync(new URL(name + '.wav', dir), out); console.log(name, (b.length / R).toFixed(2) + ' s', Math.round(out.length / 1024) + ' KB');
};
const band = (q) => { let lo = 0, ba = 0; return (x, f) => { const w = 2 * Math.sin((Math.PI * Math.min(f, R / 6)) / R); lo += w * ba; const hi = x - lo - q * ba; ba += w * hi; return ba; }; };
const make = (name, long, fn, top = 0.7) => { const b = new Float64Array(Math.round(long * R)); fn((at, l, f) => { const s = Math.round(at * R), n = Math.min(Math.round(l * R), b.length - s); for (let i = 0; i < n; i++) b[s + i] += f(i / R, i / n); }); save(name, b, top); };
/** A hollow tube that is knocked. */
const tube = (add, at, f, v = 1, d = 26) => { const w = band(0.4); add(at, 0.3, (t) => v * (Math.exp(-t * d) * (sin(f * t) + 0.45 * sin(2.74 * f * t) * Math.exp(-t * 30)) + 0.6 * Math.exp(-t * 160) * w(rnd() * 2 - 1, f * 3))); };
// A joint breaks like sugar cane: two dry cracks, then the hollow end rings.
[[1, 520], [2, 610]].forEach(([i, f]) => make('snap' + i, 0.42, (add) => { const w = band(0.25); add(0, 0.05, (t) => 2.4 * Math.exp(-t * 110) * w(rnd() * 2 - 1, 3400)); add(0.028, 0.06, (t) => 1.9 * Math.exp(-t * 90) * w(rnd() * 2 - 1, 2100)); tube(add, 0.03, f, 1.1, 20); tube(add, 0.15, f * 0.74, 0.4, 24); }, 0.85));
[[1, 700], [2, 820], [3, 640]].forEach(([i, f]) => make('tok' + i, 0.2, (add) => tube(add, 0, f, 1, 34), 0.5));
make('join', 0.36, (add) => { tube(add, 0, 560); tube(add, 0.1, 840, 1.1); }, 0.6); make('part', 0.36, (add) => { tube(add, 0, 840, 0.8); tube(add, 0.1, 520, 1); }, 0.6);
make('chop', 0.4, (add) => { const w = band(0.3); add(0, 0.06, (t) => 1.8 * Math.exp(-t * 80) * w(rnd() * 2 - 1, 2600)); tube(add, 0.01, 470, 1.2, 16); add(0.08, 0.3, (t, k) => 0.35 * (1 - k) ** 2 * w(rnd() * 2 - 1, 4200)); }, 0.7);
// Warnings of the animals
[[1, 150], [2, 128]].forEach(([i, f]) => make('croak' + i, 0.42, (add) => { for (const at of [0, 0.2]) { let ph = 0; add(at, 0.18, (t, k) => { ph += (f * (1 + 0.5 * k)) / R; const p = Math.max(0, sin(28 * t)) ** 0.6; let s = 0; for (let h = 1; h < 12; h++) s += Math.exp(-(((h * f - 720) / 420) ** 2)) * sin(h * ph); return Math.sin(Math.PI * k) * p * s; }); } }, 0.6));
make('cry', 0.62, (add) => { let ph = 0; const w = band(0.5); add(0, 0.6, (t, k) => { const f = 620 - 230 * k + 40 * sin(31 * t); ph += f / R; return Math.min(1, t * 40) * (1 - k) * (0.8 * Math.sign(sin(ph)) * 0.4 + 0.6 * sin(2 * ph) + 0.5 * w(rnd() * 2 - 1, 1700)); }); }, 0.45);
make('whine', 0.5, (add) => { let ph = 0; add(0, 0.5, (t, k) => { ph += (560 + 420 * k * k + 14 * sin(23 * t)) / R; let s = 0; for (let h = 1; h < 7; h++) s += sin(h * ph) / h; return Math.min(1, t * 14) * Math.min(1, (1 - k) * 12) * s * (0.7 + 0.3 * sin(47 * t)); }); }, 0.34);
make('grunt', 0.8, (add) => { let ph = 0; const w = band(0.7); add(0, 0.8, (t, k) => { ph += (74 - 22 * k + 4 * sin(17 * t)) / R; let s = 0; for (let h = 1; h < 16; h++) s += Math.exp(-(((h * 74 - 340) / 260) ** 2)) * sin(h * ph); return Math.sin(Math.PI * Math.sqrt(k)) * (s + 0.5 * w(rnd() * 2 - 1, 420)); }); }, 0.7);
make('shell', 0.4, (add) => { tube(add, 0, 260, 1, 18); tube(add, 0.12, 230, 0.8, 18); tube(add, 0.22, 210, 0.6, 18); }, 0.55);
// Eight beats of a small drum, 132 to the minute, closing without a seam.
{ const beat = 60 / 132, N = Math.round(beat * 8 * R), b = new Float64Array(N), hit = (at, f, v, d) => { const s = Math.round(at * beat * R), w = band(0.8); for (let i = 0; i < 0.34 * R; i++) { const t = i / R; b[(s + i) % N] += v * (Math.exp(-t * d) * sin(f * t * (1 + 0.5 * Math.exp(-t * 60))) + 0.35 * Math.exp(-t * 90) * w(rnd() * 2 - 1, 1400)); } };
  for (let i = 0; i < 16; i++) { hit(i / 2, i % 4 === 0 ? 92 : 148, i % 4 === 0 ? 1 : i % 2 ? 0.34 : 0.6, i % 4 === 0 ? 13 : 24); if (i % 8 === 6 || i === 15) hit(i / 2 + 0.25, 190, 0.45, 30); } save('drum', b, 0.55); }
