// node make-sounds.mjs : computes every sound of Open at Eight into assets/sfx.
import { TAU, after, bell, chord, exp, hz, low, min, pad, pluck, rnd, sin, sounds, wood } from './synth.mjs';
const { save, round } = sounds(new URL('./assets/sfx/', import.meta.url));
save('tap', 0.12, (t) => wood(900, t, 46), 0.24);
{ const n = low(0.3); save('step', 0.09, (t) => n() * exp(-t * 60), 0.2); }
{ const n = low(0.5), m = low(0.1); save('pour', 1.5, (t) => (n() * (0.7 + 0.3 * sin(TAU * 11 * t)) + m()) * sin(Math.PI * min(1, t / 1.5)) ** 0.5, 0.3); }
save('fill', 0.7, (t) => [0, 0.12, 0.22, 0.34].reduce((s, a, i) => s + (t < a ? 0 : sin(TAU * ((320 + i * 70) * (t - a) + 700 * (t - a) ** 2)) * exp(-(t - a) * 16)), 0), 0.35);
save('yes', 0.5, after([0, (t) => bell(hz(19), t, 9)], [0.09, (t) => bell(hz(24), t, 8)]), 0.34); save('no', 0.35, (t) => sin(TAU * (260 * t - 120 * t * t)) * exp(-t * 11), 0.28);
save('bloom', 1.6, after([0, (t) => bell(hz(12), t, 3.4)], [0.07, (t) => 0.7 * bell(hz(19), t, 3.8)], [0.15, (t) => 0.5 * bell(hz(24), t, 4.2)]), 0.42); { const n = low(0.12); save('shut', 0.5, (t) => n() * exp(-t * 8) + 0.1 * sin(TAU * (300 * t - 180 * t * t)) * exp(-t * 9), 0.2); }
save('tick', 0.07, (t) => wood(1500, t, 90) + 0.1 * rnd() * exp(-t * 300), 0.22); save('start', 0.9, chord([0, 7, 12, 16], 0.09, 0.9), 0.4);
{ const n = low(0.06); save('gate', 2.6, (t) => 0.8 * n() * exp(-t * 3) + [0, 7, 12, 16, 19, 24].reduce((s, k, i) => s + (t < 0.18 + i * 0.05 ? 0 : 0.4 * bell(hz(k), t - 0.18 - i * 0.05, 1.7)), 0), 0.5); }
save('won', 1.9, after([0, chord([4, 9, 12], 0.05, 1.9)], [0.35, chord([7, 11, 16, 19, 24], 0.07, 1.5)]), 0.46); save('lost', 1.3, after([0, chord([9, 5], 0.16, 1.3, 0.35)], [0.42, chord([2, -3], 0.05, 0.9, 0.35)]), 0.36);
// After work: slow chords and a few plucked notes, 48 seconds.
round('dusk', 48, (add) => {
  const C = [[-15, -3, 4, 9, 11], [-10, 2, 5, 9, 16], [-17, -5, 2, 7, 14], [-12, 0, 4, 7, 11], [-8, 4, 8, 11, 14], [-15, -3, 4, 7, 12], [-10, 2, 6, 9, 14], [-17, -5, 2, 5, 11]];
  C.forEach((c, i) => c.forEach((n, k) => add(i * 6, 7.6, (t) => (k ? 0.12 : 0.24) * pad(hz(n), 7.6)(t))));
  [[0.8, 16], [2.3, 21], [3.0, 19], [6.9, 17], [8.4, 14], [12.7, 19], [13.4, 18], [14.9, 14], [18.6, 16], [21, 23], [21.8, 19], [24.8, 20], [27.2, 16], [30.7, 21], [32.2, 19], [33, 16], [37, 18], [38.6, 21], [42.8, 19], [44.3, 17], [45, 14]].forEach(([at, n]) => { const f = pluck(hz(n), 3, 0.5); add(at, 3, (t) => 0.42 * f(t) * min(1, (3 - t) / 0.3)); });
}, 0.4);
