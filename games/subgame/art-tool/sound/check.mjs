// Nobody here can listen, so the instruments are measured: is the pitch right, how fast do they start and die away?
//
//   node games/subgame/art-tool/sound/check.mjs
import * as I from './instruments.mjs';
const { RATE } = I, tuned = { shamisen: [147, 294, 440, 880], koto: [110, 294, 587, 1175], lute: [73, 110, 220], flute: [294, 587, 1175], strings: [73, 220, 587], stab: [294, 587], reeds: [294, 440], piano: [73, 220, 587], kalimba: [587, 1175], bowl: [294, 587], glass: [1175, 2349] };
/** The strength of one pitch in a stretch of sound. */
const tone = (x, a, b, f) => { let c = 0, s = 0; for (let i = a; i < b; i++) { const w = 0.5 - 0.5 * Math.cos((2 * Math.PI * (i - a)) / (b - a)), p = (2 * Math.PI * f * i) / RATE; c += x[i] * w * Math.cos(p); s += x[i] * w * Math.sin(p); } return Math.hypot(c, s); };
let bad = 0;
const row = (name, f, x) => {
  const env = []; for (let i = 0; i + 160 <= x.length; i += 160) { let m = 0; for (let k = 0; k < 160; k++) m = Math.max(m, Math.abs(x[i + k])); env.push(m); }
  const top = Math.max(...env), at = env.indexOf(top), fall = env.findIndex((v, i) => i > at && v < top * 0.1);
  let mean = 0, all = 0, centre = 0; for (const v of x) mean += v; mean /= x.length;
  const a = Math.round(0.03 * RATE), b = Math.min(x.length, Math.round(0.33 * RATE)); for (let q = 60; q < 14000; q *= 1.06) { const p = tone(x, a, b, q) ** 2 * q; all += p; centre += p * q; }
  let off = ''; if (f) { let best = 0, c0 = 0; const A = Math.round(0.2 * RATE), B = Math.min(x.length, Math.round(0.75 * RATE)); for (let c = -60; c <= 60; c += 2) { const v = tone(x, A, B, f * 2 ** (c / 1200)); if (v > best) { best = v; c0 = c; } } off = c0; if (Math.abs(c0) > 12) bad++; }
  if (Math.abs(mean) > 0.01 || x.some((v) => !Number.isFinite(v)) || Math.abs(x.at(-1)) > 0.002) { bad++; off += ' BAD'; }
  console.log(name.padEnd(9), String(f || '').padStart(5), 'cents', String(off).padStart(4), ' peak at', (at * 5 + 'ms').padStart(6), ' -20 dB after', fall < 0 ? ' held' : ((fall - at) * 5 + 'ms').padStart(6), ' middle of the sound', Math.round(centre / all) + ' Hz');
};
for (const [n, list] of Object.entries(tuned)) for (const f of list) row(n, f, I[n](f, 0.9, 0.7, I.dice(5)));
for (const n of ['odaiko', 'nagado', 'shime', 'rim', 'clappers', 'kane', 'gong', 'roll']) row(n, 0, I[n](0, 0.8, 0.8, I.dice(5)));
console.log(bad ? bad + ' to look at' : 'all in tune, all end in silence'); process.exit(bad ? 1 : 0);
