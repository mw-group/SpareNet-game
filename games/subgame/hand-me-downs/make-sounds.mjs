// node make-sounds.mjs : computes every sound of Hand-Me-Downs into assets/sfx.
import { TAU, after, bell, chord, exp, hz, low, min, pluck, sin, sounds, wood } from './synth.mjs';
const { save, round } = sounds(new URL('./assets/sfx/', import.meta.url));
save('tap', 0.09, (t) => wood(640, t, 60), 0.26);
// A card on a cloth: a short breath of paper, then a dull touch.
{ const n = low(0.5), m = low(0.12); save('card', 0.22, (t) => 0.8 * n() * exp(-((t - 0.03) ** 2) / 0.0004) + 1.6 * m() * exp(-t * 28) + 0.35 * wood(170, t, 40), 0.42); }
{ const n = low(0.42); save('sweep', 0.42, (t) => n() * (exp(-((t - 0.08) ** 2) / 0.003) + 0.7 * exp(-((t - 0.24) ** 2) / 0.004)), 0.34); }
// Wool lands on you: a soft heap and two notes that sink, a little sorry for itself.
{ const n = low(0.1); save('wool', 0.7, (t) => 2.4 * n() * exp(-t * 12) + 0.5 * sin(TAU * (300 - 90 * t) * t) * exp(-t * 7) * min(1, t * 40) + (t > 0.2 ? 0.45 * sin(TAU * (235 - 70 * (t - 0.2)) * (t - 0.2)) * exp(-(t - 0.2) * 7) : 0), 0.42); }
save('button', 0.5, after([0, (t) => wood(520, t, 40)], [0.07, (t) => bell(hz(16), t, 9)], [0.15, (t) => bell(hz(19), t, 8)]), 0.32);
{ const n = low(0.3); save('chest', 1, (t) => 0.7 * wood(118, t, 10) + 0.5 * n() * exp(-((t - 0.25) ** 2) / 0.02) + (t > 0.45 ? 0.5 * bell(hz(12), t - 0.45, 6) : 0) + (t > 0.58 ? 0.4 * bell(hz(16), t - 0.58, 6) : 0), 0.4); }
save('soft', 0.4, after([0, (t) => wood(hz(-3), t, 15)], [0.12, (t) => wood(hz(-7), t, 12)]), 0.36);
save('won', 1.9, after([0, chord([0, 7, 16], 0.06, 1)], [0.36, chord([5, 12, 17], 0.06, 1)], [0.76, chord([0, 7, 12, 19], 0.07, 1.1)]), 0.42); save('lost', 1.4, after([0, chord([9, 5], 0.1, 1, 0.4)], [0.44, chord([4, 0], 0.12, 0.9, 0.4)]), 0.36);
/** Three in a bar by the stove: a plucked tune, a bass note and two light touches after it. */
const waltz = (name, beat, bars, list, bass, bright, level) => round(name, beat * 3 * bars, (add) => { for (const [at, n, d] of list) { const f = pluck(hz(n), 1.6, bright); add(at * beat, 1.6, (t) => 0.5 * f(t) * min(1, (1.6 - t) / 0.4) * (d ?? 1)); } bass.forEach(([r, third, fifth], i) => { const f = pluck(hz(r - 12), 1.5, 0.2); add(i * 3 * beat, 1.5, (t) => 0.5 * f(t) * min(1, (1.5 - t) / 0.4)); for (const q of [1, 2]) for (const x of [third, fifth]) { const g = pluck(hz(x), 0.6, 0.3); add((i * 3 + q) * beat, 0.6, (t) => 0.13 * g(t) * min(1, (0.6 - t) / 0.2)); } }); }, level);
const Cc = [0, 4, 7], F = [5, 9, 12], G = [7, 11, 14], A = [-3, 4, 12], D = [2, 5, 9];
waltz('day', 0.4, 16, [[0, 16], [2, 14], [3, 12], [5, 7], [6, 9], [7, 12], [8, 14], [9, 16], [12, 17], [14, 16], [15, 14], [17, 11], [18, 12, 0.9], [21, 7, 0.7], [24, 12], [26, 14], [27, 16], [28, 19], [30, 21], [32, 19], [33, 16], [36, 14], [37, 16], [38, 14], [39, 11], [41, 7], [42, 12], [45, 12, 0.6]], [Cc, A, F, Cc, D, G, Cc, G, A, Cc, F, Cc, D, G, Cc, G], 0.42, 0.36);
