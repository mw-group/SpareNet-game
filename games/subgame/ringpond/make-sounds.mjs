// node make-sounds.mjs : computes every sound of Ringpond into assets/sfx. The notes of the frogs are the play itself.
import { mkdirSync, writeFileSync } from 'node:fs';
const RATE = 24000, dir = new URL('./assets/sfx/', import.meta.url);
mkdirSync(dir, { recursive: true });
let seed = 5; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2147483648 - 1; };
function save(name, seconds, fn, peak = 0.8) {
  const n = Math.round(seconds * RATE), v = new Float32Array(n);
  let top = 0;
  for (let i = 0; i < n; i++) { const t = i / RATE; v[i] = fn(t, i) * Math.min(1, t / 0.002) * Math.min(1, (seconds - t) / 0.03); top = Math.max(top, Math.abs(v[i])); }
  const b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.round((v[i] / top) * peak * 32000), 44 + i * 2);
  writeFileSync(new URL(name + '.wav', dir), b);
}
const TAU = Math.PI * 2, hz = (tone) => 196 * 2 ** (tone / 12), sin = Math.sin, exp = Math.exp;
/** A drop: the pitch rises a little while it dies away, over a soft wooden body. */
const plink = (f, soft, body) => (t) => {
  const up = 1 + 0.05 * (1 - exp(-t * 60));
  return sin(TAU * f * t * up) * exp(-t * (3.2 + f / 260)) + soft * sin(TAU * f * 2.0 * t) * exp(-t * 9) + body * sin(TAU * f * 3.93 * t) * exp(-t * 26) + 0.12 * rnd() * exp(-t * 160);
};
const FROGS = { bean: [12, 0.25, 0.2], ripple: [16, 0.35, 0.1], hush: [19, 0.05, 0.03], plump: [7, 0.5, 0.25], dew: [24, 0.1, 0.05], moss: [9, 0.3, 0.45], twice: [21, 0.3, 0.3], late: [4, 0.55, 0.1], bell: [28, 0.3, 0.4], hill: [14, 0.15, 0.1], parasol: [26, 0.2, 0.15], monk: [2, 0.4, 0.6], drum: [-8, 0.7, 0.3], moon: [-5, 0.45, 0.1] };
for (const [id, [tone, soft, body]] of Object.entries(FROGS)) save('frog-' + id, tone < 5 ? 1.3 : 0.9, plink(hz(tone), soft, body), tone > 20 ? 0.42 : tone < 0 ? 0.85 : 0.62);
// The finger: almost only water.
for (let i = 1; i <= 3; i++) { const f = 520 + i * 70; save('drop' + i, 0.28, (t) => sin(TAU * (f * t + 900 * t * t)) * exp(-t * 26) + 0.1 * rnd() * exp(-t * 90), 0.4); }
save('nod', 0.16, (t) => sin(TAU * 330 * t) * exp(-t * 34), 0.16);
// Flowers: warm, slow to rise. Two rings, three, and four or more.
const flower = (tones, rise) => (t) => tones.reduce((s, tone, i) => s + (sin(TAU * hz(tone) * t) + 0.35 * sin(TAU * hz(tone) * 2.003 * t) + 0.2 * sin(TAU * hz(tone) * 0.998 * t)) * (1 - exp(-t * rise)) * exp(-Math.max(0, t - i * 0.05) * (2.2 + i * 0.4)), 0);
save('open2', 1.3, flower([12, 19], 40), 0.5);
save('open3', 1.6, flower([12, 16, 19, 24], 34), 0.6);
save('open4', 2.0, flower([0, 12, 16, 19, 24, 28], 28), 0.7);
save('dew', 0.22, (t) => sin(TAU * (1300 * t + 1500 * t * t)) * exp(-t * 26), 0.22);
save('sign', 1.8, (t) => [[0, 12], [0.16, 16], [0.32, 19], [0.48, 24]].reduce((s, [at, tone]) => s + (t < at ? 0 : plink(hz(tone), 0.3, 0.15)(t - at)), 0), 0.6);
save('page', 0.32, (t) => rnd() * exp(-((t - 0.1) ** 2) * 240) * (0.6 + 0.4 * sin(t * 90)) + 0.4 * rnd() * exp(-((t - 0.22) ** 2) * 900), 0.22);
save('tap', 0.09, (t) => sin(TAU * 740 * t) * exp(-t * 60) + 0.3 * sin(TAU * 1480 * t) * exp(-t * 90), 0.3);
save('take', 0.18, (t) => sin(TAU * (300 * t + 700 * t * t)) * exp(-t * 20) + 0.2 * rnd() * exp(-t * 60), 0.3);
save('place', 0.3, (t) => sin(TAU * (420 * t - 420 * t * t)) * exp(-t * 16) + 0.35 * rnd() * exp(-t * 40), 0.36);
{ let low = 0; save('wave', 1.4, (t) => { low += (rnd() - low) * (0.05 + 0.1 * sin(Math.PI * t / 1.4)); return low * sin(Math.PI * t / 1.4) ** 2 + 0.05 * sin(TAU * 110 * t) * exp(-t * 6); }, 0.4); }
save('steps', 2.2, (t) => [0, 4, 7, 12, 16, 19, 24].reduce((s, tone, i) => s + (t < i * 0.17 ? 0 : plink(hz(tone + 5), 0.3, 0.1)(t - i * 0.17)), 0), 0.6);
// Wind and insects, 12 seconds that close without a seam.
{
  const L = 12, n = L * RATE, x = new Float32Array(n), a = new Float32Array(n); let q = 0;
  for (let i = 0; i < n; i++) x[i] = rnd();
  for (let turn = 0; turn < 2; turn++) for (let i = 0; i < n; i++) { q += (x[i] - q) * 0.035; a[i] = q; }
  const v = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const t = i / RATE, wind = a[i] * (0.75 + 0.45 * sin(TAU * t / L * 2) + 0.25 * sin(TAU * t / L * 5 + 1));
    const chirp = (at, f, gap, amp) => { const u = ((t - at) % gap + gap) % gap, p = u * 22; return p < 6 ? amp * sin(TAU * f * t) * Math.max(0, sin(Math.PI * (p % 1))) * sin(Math.PI * p / 6) : 0; };
    v[i] = wind * 1.5 + chirp(0.4, 3900, 3, 0.03) + chirp(1.7, 4400, 4, 0.022) + chirp(2.6, 3500, 6, 0.018);
  }
  let top = 0; for (const s of v) top = Math.max(top, Math.abs(s));
  const b = Buffer.alloc(44 + n * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.round((v[i] / top) * 0.45 * 32000), 44 + i * 2);
  writeFileSync(new URL('air.wav', dir), b);
}
