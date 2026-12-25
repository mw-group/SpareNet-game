// A dance as a pure function of time: where the dancer is, how she stands, and what the skirt does. Nothing is simulated step by step,
// so the time bar can stand anywhere, and the hem is always exactly where the numbers of rules.ts put it.
import { type Dance, LENGTHS, type Move, parts, type Skirt, slow, value, WAIST, widest } from './rules';

export type P3 = [number, number, number];
/** Points of the body around the waist, in metres: x to her left, y up, z to the front. */
export interface Body { eL: P3; hL: P3; eR: P3; hR: P3; kL: P3; fL: P3; kR: P3; fR: P3; lean: number }
const B = (eL: P3, hL: P3, eR: P3, hR: P3, kL: P3, fL: P3, kR: P3, fR: P3, lean = 0): Body => ({ eL, hL, eR, hR, kL, fL, kR, fR, lean });
export const BODIES = {
  stand: B([-0.27, 0.13, 0.02], [-0.21, -0.07, 0.13], [0.27, 0.13, 0.02], [0.21, -0.07, 0.13], [-0.06, -0.54, 0.03], [-0.07, -1.07, 0.02], [0.07, -0.54, 0.05], [0.1, -1.07, 0.07]),
  turn: B([-0.3, 0.54, 0.1], [-0.08, 0.78, 0.12], [0.3, 0.54, 0.1], [0.08, 0.78, 0.12], [-0.02, -0.54, 0.02], [0, -1.06, 0], [0.27, -0.4, 0.2], [0.05, -0.6, 0.1]),
  halt: B([-0.38, 0.34, 0.08], [-0.66, 0.4, 0.14], [0.38, 0.28, 0.08], [0.64, 0.2, 0.16], [-0.05, -0.54, 0.05], [-0.09, -1.07, 0.08], [0.05, -0.54, 0], [0.07, -1.07, -0.06]),
  dip: B([-0.3, 0.12, -0.08], [-0.42, -0.06, -0.2], [0.3, 0.12, -0.08], [0.42, -0.06, -0.2], [-0.13, -0.42, 0.24], [-0.08, -0.84, 0.03], [0.13, -0.42, 0.24], [0.08, -0.84, 0.03], 0.1),
  leap: B([-0.32, 0.46, -0.06], [-0.56, 0.66, -0.16], [0.3, 0.42, 0.18], [0.44, 0.52, 0.42], [-0.05, -0.36, -0.4], [-0.05, -0.36, -0.9], [0.05, -0.2, 0.44], [0.05, -0.3, 0.94]),
  kneel: B([-0.3, 0.17, 0.12], [-0.48, 0.02, 0.26], [0.3, 0.17, 0.12], [0.48, 0.02, 0.26], [-0.1, -0.36, 0.26], [-0.1, -0.38, -0.2], [0.1, -0.36, 0.26], [0.1, -0.38, -0.2], 0.12),
  fly: B([-0.3, 0.56, 0], [-0.5, 0.84, 0.02], [0.3, 0.56, 0], [0.5, 0.84, 0.02], [-0.06, -0.46, 0.06], [-0.04, -0.42, -0.4], [0.06, -0.46, 0.02], [0.05, -0.36, -0.42]),
} as const;
type Name = keyof typeof BODIES;
export const TALL = 1.1;

export interface Frame {
  move: number; body: Body; yaw: number; waist: number; up: number;
  /** Angle of the hem from hanging, turns of the hem behind or ahead of the body, and how much of it already lies on the floor, 0 to 1. */
  open: number; twist: number; lie: number; wide: number;
  /** The partner: 0 not there, 1 holds her up. */
  lift: number; high: number;
  /** 0 to 1: how near this is to the moment that counts. after: that moment is over. */
  peak: number; after: boolean; zoom: number; tilt: number;
}
const ease = (t: number): number => { const v = Math.max(0, Math.min(1, t)); return v * v * (3 - 2 * v); }, mix = (a: number, b: number, t: number): number => a + (b - a) * t;
const blend = (a: Name, b: Name, t: number): Body => { const A = BODIES[a], C = BODIES[b], q = (p: P3, r: P3): P3 => [mix(p[0], r[0], t), mix(p[1], r[1], t), mix(p[2], r[2], t)]; return { eL: q(A.eL, C.eL), hL: q(A.hL, C.hL), eR: q(A.eR, C.eR), hR: q(A.hR, C.hR), kL: q(A.kL, C.kL), fL: q(A.fL, C.fL), kR: q(A.kR, C.kR), fR: q(A.fR, C.fR), lean: mix(A.lean, C.lean, t) }; };
const TAU = Math.PI * 2, RAD = Math.PI / 180;

/** Stretches the turns a little, so that she looks at us in the moment that counts. */
const whole = (now: number, all: number): number => (now * Math.max(1, Math.round(all))) / all;
/** How long a move takes, and when the skirt is judged. The end of the run-on depends on the cloth only a little, so all skirts share one time bar. */
export const span = (m: Move): number => (m.k === 'spin' ? 0.4 + m.t + 1.5 : m.k === 'stop' ? 3.5 : m.k === 'leap' ? 2.5 : m.k === 'kneel' ? 3 : 3.2);
export const judged = (m: Move): number => (m.k === 'spin' ? 0.4 + m.t + 0.15 : m.k === 'stop' ? 2.45 : m.k === 'leap' ? 1.42 : m.k === 'kneel' ? 1.5 : 1.5);
export const starts = (d: Pick<Dance, 'moves'>): number[] => { let t = 0; return d.moves.map((m) => { const s = t; t += span(m); return s; }); };
export const lasts = (d: Pick<Dance, 'moves'>): number => d.moves.reduce((n, m) => n + span(m), 0);
/** How a skirt hangs when nothing moves. */
export const rest = (s: Skirt): number => { const p = parts(s); return Math.min(Math.asin(widest(p)) * 0.3, 0.17); };

/** s: the skirt; wish: draw what the choreographer dreams of instead, the middle of every range. */
export function frame(moves: Move[], s: Skirt, time: number, wish = false): Frame {
  let i = 0, t = Math.max(0, time); while (i < moves.length - 1 && t >= span(moves[i])) t -= span(moves[i++]); const m = moves[i], p = parts(s), idle = rest(s), v = wish ? (m.lo + m.hi) / 2 : value(s, m), j = judged(m), T = Math.min(t, span(m));
  const f: Frame = { move: i, body: BODIES.stand, yaw: 0.35, waist: TALL, up: 0, open: idle, twist: 0, lie: 0, wide: 0, lift: 0, high: 0, peak: Math.max(0, 1 - Math.abs(T - j) / 0.35), after: T >= j - 0.01, zoom: 1, tilt: 0.2 }, late = slow(p);
  if (m.k === 'spin') {
    const e = 0.4 + m.t, goal = v * RAD, k = (q: number): number => 1 - Math.exp(-q / late), up = T < 0.4 ? 0 : T < e ? k(T - 0.4) / k(m.t) : T < e + 0.45 ? 1 : 1 - ease((T - e - 0.45) / 0.85);
    f.open = mix(idle, Math.max(goal, 0.02), up); const on = ease(T / 0.4) * (1 - ease((T - e - 0.4) / 0.9)); f.body = T < 0.4 ? blend('stand', 'turn', ease(T / 0.4)) : blend('turn', 'stand', 1 - on); f.waist = TALL + 0.03 * on;
    const r = Math.max(0, T - 0.4), run = (q: number): number => m.a * (Math.min(q, m.t) + (1 - Math.exp(-Math.max(0, q - m.t) * 2.6)) / 2.6); f.yaw = 0.35 + TAU * whole(run(r), run(j - 0.4)); f.twist = -0.5 * Math.exp(-r / 0.4) * Math.min(1, r * 6); if (T < 0.4) f.yaw = 0.35 - 0.5 * Math.sin(ease(T / 0.4) * Math.PI);
  } else if (m.k === 'stop') {
    const e = 1.35, goal = (v * RAD), w0 = Math.min(0.9, (value(s, { k: 'spin', a: m.a, t: 1, lo: 0, hi: 0 }) * RAD) || 0), r = Math.max(0, Math.min(T, e) - 0.25); f.open = mix(idle, wish ? 0.7 : w0, 1 - Math.exp(-r / late)); f.yaw = 0.35 + TAU * whole(m.a * r, m.a * (e - 0.25));
    f.body = T < 0.25 ? blend('stand', 'turn', ease(T / 0.25)) : T < e ? BODIES.turn : blend('turn', 'halt', ease((T - e) / 0.14));
    if (T > e) { const q = Math.min(1, (T - e) / (j - e)), round = 1 - (1 - q) ** 2.2, back = ease((T - j - 0.3) / 0.7); f.twist = goal * round * (1 - back); f.open = mix(f.open, 0.05 + 0.05 * back, ease(q * 1.1)); }
    f.waist = TALL + (T < e ? 0.02 : 0);
  } else if (m.k === 'leap') {
    const goal = v * RAD, high = (m.a * m.a) / 19.6 * 1.25, a = 0.5, b = 0.98, c = 1.46; f.yaw = 1.02;
    if (T < a) { f.body = blend('stand', 'dip', ease(T / a)); f.waist = TALL - 0.23 * ease(T / a); }
    else if (T < c) { const q = (T - a) / (c - a), fly = ease((T - a) / 0.2) * (1 - ease((T - 1.3) / 0.16)); f.up = high * 4 * q * (1 - q); f.body = blend(T < b ? 'dip' : 'stand', 'leap', fly); f.waist = TALL - (T < b ? 0.23 * (1 - fly) : 0); f.open = T < b ? mix(idle, 0.03, ease((T - a) / 0.3)) : mix(0.03, goal, ease((T - b) / 0.4)); }
    else { const q = (T - c) / 0.9, dip = Math.sin(Math.min(1, q * 1.3) * Math.PI); f.body = blend('stand', 'dip', dip * 0.8); f.waist = TALL - 0.18 * dip; f.open = mix(goal, idle, ease(q)); f.yaw = mix(1.02, 0.35, ease(q)); }
    f.yaw = T < a ? mix(0.35, 1.02, ease(T / a)) : f.yaw;
  } else if (m.k === 'kneel') {
    const q = ease(T / 0.95) * (1 - ease((T - 2.45) / 0.55)); f.body = blend('stand', 'kneel', q); f.waist = mix(TALL, 0.42, q); f.lie = ease((T - 0.35) / 0.95) * (1 - ease((T - 2.4) / 0.55)); f.wide = v / 200; f.tilt = mix(0.2, 0.42, q);
  } else {
    const q = ease(T / 1) * (1 - ease((T - 2.3) / 0.85)), goal = Math.acos(Math.max(0, Math.min(1, v / LENGTHS[s.length]))); f.lift = ease(T / 0.35) * (1 - ease((T - 2.9) / 0.3)); f.high = 1.89 + m.hi / 100; f.up = (f.high - TALL) * q; f.body = blend('stand', 'fly', q); f.open = wish ? idle : mix(idle, goal, ease((T - 0.5) / 0.7) * (1 - ease((T - 2.3) / 0.6))); f.zoom = mix(1, 0.6, ease(T / 0.7) * (1 - ease((T - 2.6) / 0.6))); f.yaw = mix(0.35, 0.12, q);
  }
  return f;
}
/** Radius and height below the waist of a point on the skirt: u from the waist (0) to the hem (1). */
export function along(s: Skirt, f: Frame, u: number, length = LENGTHS[s.length] / 100): [number, number] {
  const L = length, S = Math.sin(f.open), C = Math.cos(f.open), belly = 0.1 * Math.min(1, f.open * 1.6) * u * (1 - u) * 2, r = WAIST + L * (u * S + belly * C), d = L * (u * C - belly * S); if (f.lie <= 0) return [r, d];
  const h = f.waist, q = 1 - u, R = mix(WAIST + L * S, f.wide, f.lie), D = Math.min(mix(L * C, h, f.lie), h), c = mix(WAIST + L * 0.5 * S, Math.min(0.24, f.wide), f.lie), e = mix(L * 0.5 * C, h * 0.98, f.lie); return [q * q * WAIST + 2 * q * u * c + u * u * R, 2 * q * u * e + u * u * D];
}
