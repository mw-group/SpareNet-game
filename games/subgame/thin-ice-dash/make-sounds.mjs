// node make-sounds.mjs : computes every sound of Thin Ice into assets/sfx.
import { TAU, after, bell, chord, exp, hz, low, min, pad, pluck, rnd, sin, sounds, wood } from './synth.mjs';
const { save, round } = sounds(new URL('./assets/sfx/', import.meta.url));
const slide = (f0, f1, d, k = 1) => (t) => (t > d ? 0 : sin(TAU * (f0 * t + ((f1 - f0) * t * t) / (2 * d))) * sin((Math.PI * t) / d) * k);
/** A little crackle: many tiny ticks close together. */
const crackle = (n, len, f) => { const g = Array.from({ length: n }, () => [((rnd() + 1) / 2) ** 1.6 * len, f * (0.7 + (rnd() + 1) * 0.5)]); return (t) => g.reduce((s, [a, q]) => s + (t < a ? 0 : sin(TAU * q * (t - a)) * exp(-(t - a) * 260)), 0); };
save('tap', 0.1, (t) => wood(620, t, 50), 0.3);
{ const n = low(0.2); save('step3', 0.16, (t) => wood(120, t, 34) + 0.8 * n() * exp(-t * 50), 0.44); }
{ const n = low(0.35), c = crackle(5, 0.05, 1500); save('step2', 0.18, (t) => wood(210, t, 36) + 0.5 * n() * exp(-t * 50) + 0.25 * c(t), 0.42); }
{ const c = crackle(16, 0.12, 2300); save('step1', 0.26, (t) => 0.7 * wood(360, t, 34) + 0.45 * c(t) + 0.16 * slide(900, 1500, 0.2)(t), 0.4); }
{ const n = low(0.5); save('turn', 0.09, (t) => n() * sin((Math.PI * t) / 0.09), 0.24); } save('leap', 0.4, after([0, (t) => wood(150, t, 24)], [0.02, slide(240, 620, 0.34, 0.7)]), 0.4);
{ const n = low(0.25), c = crackle(34, 0.3, 1900); save('land', 0.6, (t) => 1.2 * wood(95, t, 18) + n() * exp(-t * 24) + 0.4 * c(t), 0.5); }
{ const n = low(0.4), m = low(0.12); save('splash', 0.9, (t) => 1.3 * m() * exp(-t * 7) + n() * exp(-t * 4) * min(1, t / 0.03) + (t < 0.16 ? slide(420, 90, 0.16)(t) : 0) + (t > 0.4 ? 0.3 * slide(300, 700, 0.1)(t - 0.4) : 0) + (t > 0.55 ? 0.2 * slide(400, 900, 0.09)(t - 0.55) : 0), 0.5); }
{ const n = low(0.45); save('climb', 0.4, (t) => n() * sin((Math.PI * t) / 0.4) * 0.8 + 0.4 * slide(200, 420, 0.4)(t), 0.3); } save('dry', 0.9, after([0, (t) => wood(140, t, 14)], [0.12, (t) => bell(hz(12), t, 6)], [0.26, (t) => bell(hz(19), t, 5)]), 0.44);
save('count', 0.2, (t) => wood(hz(3), t, 22), 0.4); save('go', 0.5, after([0, (t) => wood(hz(10), t, 12)], [0.0, (t) => 0.4 * bell(hz(22), t, 8)]), 0.44); save('coin', 0.5, after([0, (t) => bell(hz(16), t, 10)], [0.09, (t) => bell(hz(23), t, 8)]), 0.32); save('soft', 0.3, after([0, (t) => wood(hz(-3), t, 18)], [0.1, (t) => wood(hz(-5), t, 16)]), 0.34);
save('owl', 0.8, after([0, slide(330, 300, 0.24)], [0.32, slide(330, 280, 0.42)]), 0.4);
save('won', 1.8, after([0, chord([0, 7, 12], 0.06, 0.9)], [0.3, chord([5, 9, 17], 0.05, 0.9)], [0.6, chord([7, 11, 19], 0.05, 0.9)], [0.95, chord([12, 16, 19, 24], 0.05, 0.9)]), 0.44); save('lost', 1.4, after([0, chord([9, 12], 0.05, 0.8)], [0.34, chord([5, 9], 0.05, 0.8)], [0.7, chord([4, 8, 11], 0.09, 0.8)]), 0.36);
/** A lullaby on small bells over long soft chords; a faint echo as over a wide lake. */
const song = (name, beat, per, chords, tune, level, o = {}) => round(name, beat * per * chords.length, (add) => {
  chords.forEach((c, b) => { const at = b * per * beat, len = per * beat * 1.5; for (const n of c) add(at, len, pad(hz(n - 12), len, 0.12)); if (o.bass) for (let q = 0; q < per; q += o.bass) { const f = pluck(hz(c[0] - 24 + (q ? 7 : 0)), 0.5, 0.25); add(at + q * beat, 0.5, (t) => 1.5 * f(t) * exp(-t * 5)); } if (o.tick) for (let q = 0; q < per; q += o.tick) { const n = low(0.8); add(at + q * beat, 0.05, (t) => 0.3 * n() * exp(-t * 100)); } });
  for (const [at, n, v = 1] of tune) for (const [d, k] of [[0, 1], [0.33, 0.32], [0.66, 0.12]]) add(at * beat + d, 1.2, (t) => 0.8 * k * v * bell(hz(n), t, 3.4)); }, level);
const I = [0, 7, 16], IV = [5, 12, 21], V = [7, 14, 23], VI = [-3, 9, 16], II = [2, 9, 17], III = [4, 11, 19];
song('bank', 0.42, 6, [I, VI, IV, V, I, III, IV, V], [[0, 16], [2, 19], [3, 24], [5, 23], [6, 21], [9, 16], [12, 17], [14, 21], [15, 24], [17, 21], [18, 19], [21, 14], [24, 16], [26, 19], [27, 28], [29, 26], [30, 23], [33, 19], [36, 21], [38, 24], [39, 21], [41, 17], [42, 19], [45, 23]], 0.32);
song('hush', 0.44, 4, [VI, VI, IV, IV, VI, VI, III, III], [[0, 21, 0.7], [3, 16, 0.6], [7, 24, 0.5], [10, 21, 0.6], [14, 17, 0.5], [16, 21, 0.7], [19, 28, 0.5], [22, 24, 0.6], [25, 23, 0.6], [29, 16, 0.5]], 0.28, { tick: 1 });
song('last', 0.24, 8, [VI, IV, I, V, VI, IV, V, V], [[0, 21], [2, 24], [3, 28], [5, 24], [6, 21], [8, 21], [10, 24], [11, 29], [13, 24], [16, 19], [18, 24], [19, 28], [21, 31], [24, 26], [26, 23], [27, 19], [29, 23], [32, 21], [34, 24], [35, 28], [37, 33], [40, 29], [42, 28], [43, 24], [45, 21], [48, 23], [50, 26], [51, 31], [53, 26], [56, 35], [58, 31], [59, 28], [61, 23]], 0.36, { bass: 2, tick: 1 });
