// One Thing Apart: works out the short notes of the little band, one note for every instrument and pet; tune.ts plays them higher and lower.
//   node notes.mjs     writes assets/sfx/n-*.wav, mono, 22050 Hz
import { writeFileSync } from 'node:fs';
const RATE = 22050, TAU = Math.PI * 2;
let seed = 7; const noise = () => (seed = (seed * 16807) % 2147483647) / 1073741823.5 - 1;
function save(name, seconds, f, peak = 0.8) {
  const n = seconds * RATE | 0, v = Float64Array.from({ length: n }, (_, i) => f(i / RATE)), top = v.reduce((a, b) => Math.max(a, Math.abs(b)), 0), b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  v.forEach((x, i) => b.writeInt16LE(Math.round(x / top * peak * Math.min(1, (n - i) / 300) * 32767), 44 + i * 2));
  writeFileSync(new URL('assets/sfx/n-' + name + '.wav', import.meta.url), b);
}
const C5 = 523.25, C4 = C5 / 2, C3 = C5 / 4, sin = (f, t) => Math.sin(TAU * f * t), rise = (t, a) => Math.min(1, t / a);
// Wooden bars: the note, its fourth partial that dies at once, a knock.
save('drum', 0.55, (t) => sin(C5, t) * Math.exp(-t * 9) + 0.35 * sin(C5 * 3.98, t) * Math.exp(-t * 26) + 0.12 * sin(C5 * 9.2, t) * Math.exp(-t * 60) + 0.1 * noise() * Math.exp(-t * 180));
// A small flute: nearly a pure tone with some breath and a late gentle wavering.
let air = 0; save('flute', 0.62, (t) => { const w = 1 + 0.006 * sin(5.4, t) * rise(t, 0.35), e = rise(t, 0.035) * Math.exp(-Math.max(0, t - 0.34) * 9); air = air * 0.72 + noise() * 0.28; return e * (sin(C5 * w, t) + 0.28 * sin(C5 * 2 * w, t) + 0.09 * sin(C5 * 3 * w, t) + 0.16 * air * (1 + 2 * Math.exp(-t * 50))); });
// An accordion: two reeds a little apart, softened.
let low = 0; save('squeeze', 0.62, (t) => { let v = 0; for (const f of [C5 * 0.9955, C5 * 1.0045, C5 / 2]) for (let k = 1; k < 9; k++) v += sin(f * k, t) / k ** 1.25 * (f < 400 ? 0.45 : 1); low += (v - low) * 0.5; return low * rise(t, 0.03) * Math.exp(-Math.max(0, t - 0.36) * 11); }, 0.62);
// What walks below: a plucked bass, a small snare.
save('bass', 0.5, (t) => (sin(C3, t) + 0.5 * sin(C3 * 2, t) * Math.exp(-t * 9) + 0.2 * sin(C3 * 3, t) * Math.exp(-t * 16)) * Math.exp(-t * 6) * rise(t, 0.004), 0.75);
let hp = 0; save('snare', 0.14, (t) => { const x = noise(); const y = x - hp; hp = x; return y * Math.exp(-t * 34) + 0.5 * sin(190, t) * Math.exp(-t * 40); }, 0.4);
// The pets: a dog on the tuba, a bird on the piccolo, a cat on the slide.
save('dog', 0.5, (t) => { const f = C3 * (1 + 0.05 * Math.exp(-t * 30)); let v = 0; for (let k = 1; k < 7; k++) v += sin(f * k, t) / k ** 1.1; return v * rise(t, 0.02) * Math.exp(-t * 6.5); }, 0.8);
save('bird', 0.32, (t) => { const u = t % 0.13, f = C5 * 4 * (1 + 0.16 * u / 0.13) * (t < 0.13 ? 1 : 1.12); return t < 0.27 ? sin(f, u) * rise(u, 0.008) * Math.exp(-u * 20) : 0; }, 0.42);
let ph = 0; save('cat', 0.55, (t) => { const f = C4 * (1.5 - 0.5 * rise(Math.max(0, t - 0.08), 0.3)); ph += f / RATE; let v = 0; for (let k = 1; k < 9; k++) v += Math.sin(TAU * ph * k) / k ** 1.05 * (1 + 0.5 * Math.sin(k * 1.3)); return v * rise(t, 0.05) * Math.exp(-Math.max(0, t - 0.32) * 10); }, 0.6);
