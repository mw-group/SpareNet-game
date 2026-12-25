// node make-sounds.mjs : computes every sound of Mind the Ladder into assets/sfx.
import { TAU, after, bell, chord, exp, hz, low, min, pluck, rnd, sin, sounds, wood } from './synth.mjs';
const { save, round } = sounds(new URL('./assets/sfx/', import.meta.url));
const slide = (f0, f1, d, k = 1) => (t) => (t > d ? 0 : sin(TAU * (f0 * t + ((f1 - f0) * t * t) / (2 * d))) * sin((Math.PI * t) / d) * k);
save('tap', 0.1, (t) => wood(720, t, 55), 0.3);
{ const n = low(0.25); save('step', 0.1, (t) => wood(190, t, 60) + 0.6 * n() * exp(-t * 70), 0.4); }
{ const n = low(0.5); save('slide', 0.14, (t) => n() * sin((Math.PI * t) / 0.14) + 0.2 * wood(420, t, 50), 0.35); }
save('creak', 0.32, (t) => { const f = 150 + 60 * sin(t * 9); return (((t * f) % 1) - 0.5) * sin((Math.PI * t) / 0.32) * (0.6 + 0.4 * sin(TAU * 31 * t)); }, 0.24);
{ const n = low(0.35); save('pass', 0.3, (t) => n() * sin((Math.PI * t) / 0.3) ** 2 + 0.3 * wood(520, t, 30), 0.34); } save('over', 0.24, slide(300, 520, 0.24), 0.26);
{ const n = low(0.2); save('bump', 0.6, (t) => 1.2 * wood(120, t, 16) + n() * 2 * exp(-t * 22) + 0.5 * wood(360, t - 0.0, 20) + (t > 0.12 ? 0.4 * slide(520, 300, 0.4)(t - 0.12) * (1 + 0.4 * sin(TAU * 9 * t)) : 0), 0.55); }
save('nice', 0.4, after([0, slide(420, 640, 0.14)], [0.15, slide(640, 840, 0.2)]), 0.3); save('off', 0.7, after([0, (t) => wood(hz(0), t, 16)], [0.16, (t) => wood(hz(5), t, 16)], [0.32, (t) => wood(hz(9), t, 12)]), 0.36);
save('swap', 0.6, after([0, slide(200, 620, 0.34)], [0.34, (t) => wood(300, t, 24)], [0.42, (t) => wood(420, t, 24)]), 0.36);
{ const g = Array.from({ length: 9 }, (_, i) => [i * 0.075 + rnd() * 0.012, 180 + (i % 3) * 70]); save('drop', 1.1, (t) => g.reduce((s, [a, f]) => s + (t < a ? 0 : wood(f, t - a, 26) * (1 - a)), 0), 0.5); }
save('up', 0.9, after([0, (t) => wood(140, t, 16)], [0.14, (t) => wood(200, t, 18)], [0.3, (t) => bell(hz(17), t, 6)]), 0.44); save('help', 0.5, after([0, (t) => bell(hz(12), t, 10)], [0.1, (t) => bell(hz(16), t, 9)]), 0.28); save('soft', 0.3, after([0, (t) => wood(hz(-3), t, 18)], [0.1, (t) => wood(hz(-5), t, 16)]), 0.34);
save('won', 1.9, after([0, chord([0, 4, 7], 0.05, 0.9)], [0.28, chord([5, 9, 12], 0.05, 0.9)], [0.56, chord([7, 11, 14], 0.05, 0.9)], [0.9, chord([12, 16, 19, 24], 0.04, 1)]), 0.44); save('lost', 1.4, after([0, slide(330, 300, 0.26)], [0.3, slide(300, 270, 0.26)], [0.6, (t) => slide(270, 200, 0.7)(t) * (1 + 0.3 * sin(TAU * 6 * t))]), 0.34);
/** An oom-pah: a low step, a short chord, and a cheeky tune on top. */
const oom = (name, beat, bars, base, tune, level) => round(name, beat * 4 * bars, (add) => {
  base.forEach(([r, ...c], b) => { for (const q of [0, 2]) { const f = pluck(hz(r - 24 + (q ? 7 : 0)), 0.5, 0.22); add((b * 4 + q) * beat, 0.5, (t) => 0.8 * f(t) * exp(-t * 4)); } for (const q of [1, 3]) for (const n of c) { const f = pluck(hz(n), 0.22, 0.5); add((b * 4 + q) * beat, 0.22, (t) => 0.2 * f(t) * exp(-t * 14)); } });
  for (const [at, n, d] of tune) { const len = d * beat + 0.06, f = hz(n); add(at * beat, len, (t) => 0.23 * (sin(TAU * f * t + 0.12 * sin(TAU * 5.5 * t)) + 0.4 * sin(TAU * f * 3 * t) + 0.18 * sin(TAU * f * 5 * t)) * min(1, t / 0.012) * min(1, (len - t) / 0.05) * exp(-t * 2.2)); }
  for (let b = 0; b < bars * 4; b++) { const n = low(0.8); add((b + 0.5) * beat, 0.05, (t) => 0.09 * n() * exp(-t * 90)); } }, level);
/** The second half: the same tune moved up for a while, then home. */
const more = (t, up) => [...t, ...t.map(([a, n, d]) => [a + 32, a < 16 ? n + up : a < 28 ? n + (n % 12 === 11 ? 1 : 0) : n, d])];
const I = [0, 4, 7], IV = [5, 9, 12], V = [7, 11, 14], VI = [9, 12, 16], II = [2, 5, 9];
oom('day', 0.27, 16, [I, I, IV, V, I, VI, II, V, IV, IV, [10, 14, 17], I, I, VI, II, V], more([[0, 16, 0.5], [0.5, 15, 0.5], [1, 16, 1], [2.5, 12, 0.5], [3, 7, 1], [4, 12, 0.5], [4.5, 14, 0.5], [5, 16, 1.5], [8, 17, 0.5], [8.5, 16, 0.5], [9, 17, 1], [10.5, 21, 0.5], [11, 17, 1], [12, 19, 0.5], [12.5, 17, 0.5], [13, 14, 1.5], [16, 16, 0.5], [16.5, 15, 0.5], [17, 16, 1], [18.5, 19, 0.5], [19, 16, 1], [20, 21, 0.5], [20.5, 19, 0.5], [21, 16, 1.5], [24, 14, 0.5], [24.5, 13, 0.5], [25, 14, 1], [26.5, 17, 0.5], [27, 14, 1], [28, 11, 0.5], [28.5, 12, 0.5], [29, 14, 0.8], [30, 19, 0.6]], 5), 0.34);
oom('night', 0.25, 16, [VI, VI, II, II, V, V, I, V, II, II, [7, 10, 14], [7, 10, 14], V, V, I, V], more([[0, 21, 1], [1.5, 20, 0.5], [2, 21, 0.5], [2.5, 16, 1], [4, 12, 0.5], [4.5, 16, 0.5], [5, 21, 1.5], [8, 17, 1], [9.5, 16, 0.5], [10, 17, 0.5], [10.5, 14, 1], [12, 9, 0.5], [12.5, 14, 0.5], [13, 17, 1.5], [16, 19, 0.5], [16.5, 18, 0.5], [17, 19, 0.5], [17.5, 23, 1], [19, 19, 0.5], [20, 17, 0.5], [20.5, 14, 0.5], [21, 11, 1.5], [24, 12, 0.5], [24.5, 16, 0.5], [25, 19, 0.5], [25.5, 24, 1.2], [28, 23, 0.5], [28.5, 21, 0.5], [29, 20, 1], [30.5, 19, 0.5]], 5), 0.34);
