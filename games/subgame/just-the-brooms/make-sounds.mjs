// node make-sounds.mjs : computes every sound of Just the Brooms into assets/sfx.
import { TAU, after, bell, chord, exp, hz, low, min, pad, pluck, rnd, sin, sounds, wood } from './synth.mjs';
const { save, round } = sounds(new URL('./assets/sfx/', import.meta.url));
const hump = (t, d) => (t > d ? 0 : sin((Math.PI * t) / d));
save('tap', 0.1, (t) => wood(420, t, 46), 0.3);
{ const n = low(0.2); save('letgo', 0.6, (t) => n() * hump(t, 0.6) + 0.5 * wood(150, t, 16), 0.36); }
/** A stone on pebbled ice: a low rumble that overlaps itself. */
{ const n = low(0.07), m = low(0.35); save('glide', 0.7, (t) => hump(t, 0.7) ** 1.2 * (3.2 * n() + 0.35 * m() * (0.6 + 0.4 * sin(TAU * 31 * t)) + 0.3 * sin(TAU * 74 * t)), 0.4); }
{ let a = 0; const n = low(0.75); save('brush', 0.15, (t) => { const x = n(); const y = x - a; a = x; return (y * 1.4 + x * 0.35) * hump(t, 0.15); }, 0.3); }
save('line', 0.22, after([0, (t) => wood(hz(7), t, 26)], [0.03, (t) => 0.4 * wood(hz(19), t, 40)]), 0.3);
save('clack', 0.32, (t) => wood(910, t, 40) + 0.7 * wood(330, t, 26) + 0.3 * bell(1720, t, 34), 0.5);
save('good', 0.7, after([0, (t) => bell(hz(12), t, 7)], [0.12, (t) => bell(hz(19), t, 6)]), 0.34);
{ const n = low(0.3); save('puff', 0.6, (t) => n() * (hump(t, 0.25) + (t > 0.3 ? hump(t - 0.3, 0.28) : 0)), 0.26); }
/** People in a cold hall: many soft claps, and a murmur that sinks. */
{ const at = Array.from({ length: 90 }, () => ((rnd() + 1) / 2) ** 1.3 * 1.5), n = low(0.5), m = low(0.12); save('cheer', 2, (t) => { let c = 0; for (const a of at) if (t > a && t < a + 0.05) c += exp(-(t - a) * 90); return n() * c * 0.8 + 1.1 * m() * hump(t, 1.9) * (0.7 + 0.3 * sin(TAU * 4.4 * t)); }, 0.42); }
{ const m = low(0.1); save('ohh', 1.3, (t) => hump(t, 1.2) * (1.4 * m() + 0.35 * sin(TAU * (200 * t - 34 * t * t)) + 0.25 * sin(TAU * (252 * t - 42 * t * t))), 0.32); }
save('soft', 0.3, after([0, (t) => wood(hz(-3), t, 18)], [0.1, (t) => wood(hz(-5), t, 16)]), 0.32);
save('won', 2, after([0, chord([0, 7, 12, 16], 0.05, 1)], [0.36, chord([5, 12, 17, 21], 0.05, 1)], [0.72, chord([7, 14, 19, 23], 0.05, 1)], [1.1, chord([12, 19, 24, 28], 0.06, 0.9)]), 0.44);
save('lost', 1.5, after([0, chord([9, 16], 0.05, 0.9)], [0.4, chord([7, 14], 0.05, 0.9)], [0.8, chord([5, 9, 12], 0.09, 0.7)]), 0.36);
/** A round dance on plucked strings with soft stamps, as at a village hall in winter. */
const song = (name, beat, per, chords, tune, level, o = {}) => round(name, beat * per * chords.length, (add) => {
  chords.forEach((c, b) => { const at = b * per * beat, len = per * beat * 1.4; for (const n of c) add(at, len, pad(hz(n - 12), len, 0.1)); for (let q = 0; q < per; q++) { const root = q === 0, f = pluck(hz(root ? c[0] - 24 : c[1 + (q % 2)] - 12), 0.4, 0.4); add(at + q * beat, 0.4, (t) => (root ? 1.5 : 0.55) * f(t) * exp(-t * 6)); if (root || (o.stamp && q % o.stamp === 0)) add(at + q * beat, 0.12, (t) => (root ? 0.7 : 0.35) * wood(92, t, 30)); } });
  for (const [at, n, v = 1] of tune) { const f = pluck(hz(n), 0.9, 0.2), g = pluck(hz(n + 12), 0.6, 0.2); add(at * beat, 0.9, (t) => v * (1.3 * f(t) + 0.35 * g(t)) * exp(-t * 2)); }
}, level);
const Am = [-3, 9, 12], G = [-5, 7, 14], F = [-7, 9, 12], E = [-8, 8, 14], CC = [0, 7, 16], Dm = [2, 9, 17];
song('hall', 0.3, 6, [Am, Am, G, G, F, CC, E, Am], [[0, 21], [2, 24], [3, 23], [5, 21], [6, 28], [8, 26], [9, 24], [12, 19], [14, 23], [15, 26], [17, 23], [18, 19], [21, 23], [24, 21], [26, 24], [27, 29], [29, 24], [30, 28], [32, 24], [33, 19], [36, 20], [38, 23], [39, 28], [41, 23], [42, 21], [45, 21]], 0.34);
song('final', 0.22, 8, [Am, F, CC, G, Am, Dm, E, E], [[0, 21], [2, 21], [3, 24], [4, 28], [6, 26], [8, 24], [10, 21], [11, 24], [12, 29], [16, 28], [18, 24], [19, 28], [20, 31], [22, 28], [24, 26], [27, 23], [28, 19], [32, 21], [34, 24], [35, 28], [36, 33], [38, 31], [40, 29], [42, 26], [43, 29], [44, 33], [48, 32], [50, 28], [52, 23], [56, 20], [58, 23], [60, 28], [62, 32]], 0.36, { stamp: 2 });
/** No tune while stones run: a cold hall, far voices, now and then the lid of a tea can. */
round('crowd', 16, (add) => { for (let i = 0; i < 16; i++) { const n = low(0.05), m = low(0.16), r = 3 + (rnd() + 1) * 0.8; add(i, 3, (t) => hump(t, 3) * (1.6 * n() + 0.5 * m() * (0.6 + 0.4 * sin(TAU * r * t)))); } for (const [a, f] of [[4.2, 1400], [4.42, 1250], [11.3, 1480]]) add(a, 0.4, (t) => 0.05 * bell(f, t, 12)); }, 0.16);
