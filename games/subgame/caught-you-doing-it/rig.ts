// How an animal stands, turns and does its tricks: pure numbers, no engine. A pose becomes a list of pictures with places
// (`cells`), which puppet.ts shows and art-tool can print. Every trick is a function of how far it goes (a) and of the moment (e, t).

import { BUILD } from './art';
import { BEAT, PEAK } from './rules';

/** A thing the trick needs; `z` below 0 stands behind the animal, 10 and more before it. */
export interface Prop { n: string; x: number; y: number; s?: number; sx?: number; sy?: number; a?: number; z?: number; al?: number }
export interface Pose { x: number; y: number; rot: number; sq: number; low: number; yaw: number; tilt: number; hx: number; hy: number; al: number; ar: number; ll: number; lr: number; ear: number; tail: number; eyes: string; open: boolean; tint: number; hand: number; up: number; props: Prop[] }
export const still = (): Pose => ({ x: 0, y: 0, rot: 0, sq: 1, low: 0, yaw: 0, tilt: 0, hx: 0, hy: 0, al: 12, ar: 12, ll: 0, lr: 0, ear: 0, tail: 0, eyes: 'open', open: false, tint: 0, hand: 0, up: 0, props: [] });
/** name, x, y, scale x, scale y, angle, alpha, depth */
export type Cell = [string, number, number, number, number, number, number, number];
const RAD = Math.PI / 180, clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v)), mix = (a: number, b: number, k: number): number => a + (b - a) * k;
export const smooth = (k: number): number => { const v = clamp(k, 0, 1); return v * v * (3 - 2 * v); };
/** Up to the peak, a rest there so that the eye can judge it, and back. */
export const swell = (t: number): number => (t < PEAK ? smooth((t - 0.08) / (PEAK - 0.2)) : 1 - smooth((t - PEAK - 0.28) / (BEAT - PEAK - 0.3)));

export function cells(i: number, q: Pose, beads = 7): Cell[] {
  const B = BUILD[i], out: Cell[] = [], c = Math.cos(q.yaw * 2 * Math.PI), s = Math.sin(q.yaw * 2 * Math.PI), piv = B.body[2] * q.sq, cr = Math.cos(q.rot * RAD), sr = Math.sin(q.rot * RAD), p = `a${i}-`;
  const put = (n: string, x: number, y: number, sx: number, sy: number, ang: number, z: number, al = 1): void => { const Y = y * q.sq - piv; out.push([n, q.x + x * cr - Y * sr, q.y + piv + x * sr + Y * cr, sx, sy, ang + q.rot, al, z]); };
  const [bw, bh, by] = B.body, hx0 = q.hx + s * 6, hy0 = B.head[2] - q.low + q.hy, ct = Math.cos(q.tilt * RAD), st = Math.sin(q.tilt * RAD), thin = Math.max(0.3, Math.abs(c) ** 0.7);
  const onHead = (n: string, x: number, y: number, sx: number, sy: number, ang: number, z: number, al = 1): void => put(n, hx0 + x * ct - y * st, hy0 + x * st + y * ct, sx, sy, ang + q.tilt, z, al);
  out.push(['shade', q.x, 0, clamp(1 - q.y / 500, 0.45, 1), 1, 0, clamp(1 - q.y / 420, 0.25, 1), -5]);
  if (i === 7) {
    const skin = Math.round(q.tint) % 4, v = skin ? String(skin) : ''; onHead(p + 'head' + v, 0, 0, 1, 1, 0, 6);
    for (let j = 0; j < 8; j++) {
      const u = (j - 3.5) / 3.5, side = u < 0 ? -1 : 1, work = j === (q.hand < 0 ? 0 : 7), r = work ? q.up : 0; let x = u * 62, y = 98 + (1 - Math.abs(u)) * -12 - q.low; const step = 128 / beads;
      for (let k = 0; k < beads; k++) { const w = k / (beads - 1), rest = -90 + u * 46 + side * 74 * w ** 1.5, high = side > 0 ? mix(-18, 62, w) : 180 - mix(-18, 62, w), d = mix(rest, side < 0 ? high - 360 : high, r) * RAD, z = 1.05 - 0.5 * w; put(p + 'bead' + v, x, Math.max(10 - q.low * 0, y), z, z, 0, work ? 9 + k * 0.01 : 4 + (1 - Math.abs(u)) + k * 0.01); if (work && k === Math.floor(beads * 0.62)) put(p + (q.hand < 0 ? 'cuff-x' : 'cuff'), x, Math.max(10, y), z * 1.22, z * 1.22, 0, 9.5); x += Math.cos(d) * step * (r ? 1.12 : 1); y += Math.sin(d) * step; if (!r && y < 12) y = 12; }
    }
  } else {
    put(p + (c > -0.12 ? 'body' : 'back'), 0, by - q.low, mix(0.86, 1, Math.abs(c)), 1, 0, 3);
    for (const k of [-1, 1]) {
      const a = k < 0 ? q.al : q.ar, leg = k < 0 ? q.ll : q.lr, back = -k * s < -0.5, f = c < 0 ? -k : k; put(p + 'arm', k * B.arm[1] * c, by + bh * 0.34 - q.low, f * 0.98, 1, f * a, back ? 1 : a > 100 ? 9 : 5); put(p + 'leg', k * B.leg[1] * c, Math.max(20, B.leg[0] - q.low), f, 1, f * leg, back ? 0 : leg > 50 ? 4 : 2);
      if (B.ear[0] && !(i === 0 && k * s > 0.72)) onHead(p + 'ear', k * B.ear[0] * c, B.ear[1], k * Math.max(0.5, Math.abs(c)), 1, -k * q.ear * (i === 0 ? -10 : 38) + (i === 0 ? k * (1 - q.ear) * 16 : 0), i === 0 ? 6.6 : 5.8);
    }
    const behind = c < -0.2; put(p + 'tail', behind ? 0 : bw * 0.72 * (c < 0 ? -1 : 1) - s * 20, by - bh * 0.42 - q.low, 1, 1, q.tail, behind ? 7 : 0); onHead(p + 'head', 0, 0, 1, 1, 0, 6); if (B.top) onHead(p + 'top', s * 8, B.top, 1, 1, 0, i === 6 ? 6.4 : 5.7);
  }
  if (c > -0.12) { onHead('eyes-' + q.eyes, s * B.head[0] * 0.5, B.eye, thin * (i === 7 ? 1.25 : 1), i === 7 ? 1.25 : 1, 0, 7); onHead(p + (q.open ? 'snout-o' : 'snout'), s * B.head[0] * 0.62, B.snout, i === 2 || i === 4 ? 1.1 : thin, 1, 0, 7.5); }
  for (const r of q.props) out.push(['p-' + r.n, r.x, r.y, (r.sx ?? 1) * (r.s ?? 1), (r.sy ?? 1) * (r.s ?? 1), r.a ?? 0, r.al ?? 1, r.z ?? 11]);
  return out;
}

// ───────── tricks: 0 to 2 of each animal, then what it learns at the markets ─────────
export type Trick = (q: Pose, a: number, e: number, t: number) => void;
const wave = (t: number, n: number): number => Math.sin((clamp((t - 0.1) / 1.05, 0, 1)) * Math.PI * 2 * n), steps = (q: Pose, t: number, k = 1): void => { q.ll = 24 * Math.sin(t * 14) * k; q.lr = -24 * Math.sin(t * 14) * k; }, both = (q: Pose, v: number): void => { q.al = q.ar = v; };
/** How many times something happens before the peak: one more for every step of a. */
const count = (a: number, most: number): number => clamp(Math.ceil(a * most - 0.15), 1, most), done = (t: number, n: number): number => clamp(Math.floor(((t - 0.08) / 0.56) * n) + 1, 0, n);
export const TRICKS: Trick[][] = [
  [ // dog
    (q, a, e) => { q.yaw = 0.185 * (1 - a * e); q.tilt = 10 * a * e; q.ear = -0.8 * a * e; },
    (q, a, e) => { const k = a * e; q.ar = 12 + 88 * k; q.tilt = -6 * k; q.props.push({ n: 'hand', x: 168, y: 126, s: 1.2, z: 8 }); if (k > 0.86) q.eyes = 'glad'; },
    (q, a, e, t) => { q.yaw = a > 0.93 ? smooth((t - 0.05) / 0.95) : a * e; q.al = q.ar = 12 + 26 * e * a; q.y = 12 * Math.abs(wave(t, 2)) * a; },
    (q, a, e) => { const k = a * e; q.low = 52 * k; q.sq = 1 - 0.1 * k; q.ll = q.lr = 74 * k; both(q, 12 + 58 * k); q.hy = -16 * k; q.eyes = k > 0.8 ? 'shut' : 'open'; },
    (q, a, e, t) => { q.y = 118 * a * e; q.ll = q.lr = 24 * a * e; both(q, 60); const w = Math.cos(clamp(t / BEAT, 0, 1) * 2 * Math.PI); q.props.push({ n: 'skip', x: 0, y: 140 + (a < 0.55 ? 30 : 0), sy: Math.max(-1, Math.min(1, w)), z: w > 0 ? -3 : 12 }); }],
  [ // goat
    (q, a, e, t) => { q.x = -250 + 250 * a * e; q.props.push({ n: 'ring', x: 0, y: 6, s: 0.85, z: -4 }); if (e > 0.02 && e < 0.98) steps(q, t); q.y = 7 * Math.abs(Math.sin(t * 14)) * (e < 0.98 ? 1 : 0) * a; },
    (q, a, e) => { const k = a * e, up = clamp((k - 0.45) / 0.55, 0, 1); q.props.push({ n: 'barrel', x: 118, y: 54, s: 1, z: k > 0.42 ? -1 : 10 }); q.x = 34 * Math.min(1, k * 2) + 84 * up; q.y = 104 * up; q.rot = -14 * Math.min(1, k * 2.2) * (1 - up); q.ar = 12 + 74 * Math.min(1, k * 2.2) * (1 - up); q.al = 12 + 40 * up; },
    (q, a, e) => { const k = a * e; q.rot = 180 * k; both(q, 12 + 160 * Math.min(1, k * 1.6)); q.y = 34 * Math.sin(Math.min(1, k) * Math.PI) + 74 * k; q.ll = q.lr = 14 * k; q.ear = k; },
    (q, a, e) => { const k = a * e; both(q, 12 - 60 * k); q.hy = -34 * k; q.tilt = 0; q.low = 14 * k; q.eyes = k > 0.6 ? 'shut' : 'open'; q.sq = 1 - 0.08 * k; }],
  [ // hen
    (q, a, e) => { const k = a * e; q.rot = -84 * k; q.hx = 26 * k; q.hy = 26 * k; q.x = -52; q.props.push({ n: 'dot', x: 104, y: 6, s: 1.2, z: -4 }); q.tail = 14 * k; both(q, 12 + 20 * k); },
    (q, a, e, t) => { q.props.push({ n: 'rope', x: 0, y: 4, s: 0.94, z: -4 }); q.x = -220 + 440 * a * e; if (e > 0.02 && e < 0.98) steps(q, t); q.rot = (1 - a) * 9 * Math.sin(t * 9); both(q, 12 + 40 * a); },
    (q, a, e, t) => { const n = count(a, 5), d = done(t, n), b = e < 1 || t < PEAK ? Math.abs(Math.sin(((t - 0.08) / 0.56) * n * Math.PI)) * (t < 0.64 ? 1 : 0) : 0; q.props.push({ n: 'piano', x: 10, y: 46, s: 1, z: 10 }); q.y = 26; q.hx = -40 + 20 * d; q.hy = -34 * b; for (let j = 0; j < d; j++) q.props.push({ n: 'note', x: -96 + j * 50, y: 306 + 14 * (j % 2) + 8 * e, s: 0.75, al: e, z: 12 }); },
    (q, a, e) => { const k = a * e; q.props.push({ n: 'arm', x: 176, y: 118, s: 1.15, z: 2 }); q.x = 106 * k; q.y = 136 * Math.min(1, k * 1.02) + 18 * Math.sin(Math.min(1, k) * Math.PI); both(q, 12 + 90 * Math.sin(Math.min(1, k) * Math.PI)); }],
  [ // cat
    (q, a, e) => { const k = a * e; q.low = 34 * k; q.ll = q.lr = 72 * k; both(q, 12 - 20 * k); q.y = 0; q.tail = -34 * k; q.hy = 10 * k; if (k > 0.9) q.eyes = 'shut'; },
    (q, a, e) => { const k = a * e; q.ar = 12 + 112 * k; q.tilt = 7 * k; q.props.push({ n: 'hand', x: 146, y: 186, a: 28, s: 1.25, z: 8 }); if (k > 0.86) q.props.push({ n: 'voice', x: 92, y: 238, s: 0.8, a: 90, z: 12 }); },
    (q, a, e, t) => { const k = a * e, sw = Math.max(0, k - 0.55) / 0.45; q.props.push({ n: 'door', x: 150 - 26 * sw, y: 155, sx: 1 - 0.42 * sw * (0.8 + 0.2 * Math.sin(t * 8)), z: -2 }); q.x = 44 * Math.min(1, k * 2); both(q, 12 + 150 * Math.min(1, k * 1.8)); q.y = 84 * sw; q.rot = -10 * sw; q.ll = q.lr = 18 * sw; q.tail = 30 * sw; },
    (q, a, e) => { const k = a * e; both(q, 12 + 150 * k); q.props.push({ n: 'hat', x: 96 * (1 - k), y: 34 + 232 * k, a: -24 * (1 - k), s: 1.05, z: 8 }); q.low = 22 * Math.max(0, 1 - Math.abs(k - 0.2) * 4); if (k > 0.9) q.eyes = 'glad'; },
    (q, a, e, t) => { q.rot = -(a > 0.93 ? 360 * smooth((t - 0.1) / 1.1) : 180 * a * e); q.y = 168 * Math.min(1, a * 1.1) * Math.sin(clamp((t - 0.1) / 1.1, 0, 1) * Math.PI); both(q, 40); q.ll = q.lr = 30 * e; }],
  [ // parrot
    (q, a, e) => { const k = a * e; q.open = k > 0.15; q.hy = 8 * k; both(q, 12 + 22 * k); if (k > 0.1) q.props.push({ n: 'voice', x: 92, y: 224, s: 0.35 + 1.05 * k, z: 12 }); },
    (q, a, e, t) => { const n = count(a, 3); q.yaw = 0.17 * Math.min(1, 0.3 + a) * wave(Math.min(t, 1.15), n); q.tilt = -14 * a * wave(Math.min(t, 1.15), n); },
    (q, a, e, t) => { const n = count(a, 6), d = done(t, n); q.open = e > 0.1 && Math.sin(t * 22) > -0.4; q.tilt = 8 * a * Math.sin(t * 7); both(q, 12 + 70 * a * e); for (let j = 0; j < d; j++) q.props.push({ n: 'note', x: 84 + 26 * j, y: 214 + 26 * j - (j % 2) * 40, s: 0.8, al: e, z: 12 }); },
    (q, a, e, t) => { const n = count(a, 4), d = done(t, n); q.open = Math.sin(t * 20) > 0 && e > 0.05; q.tilt = -10 * a * e; for (let j = 0; j < d; j++) q.props.push({ n: 'scissors', x: 112 + (j % 2) * 76, y: 180 + Math.floor(j / 2) * 78, s: 0.85, a: 20 * j - 20, al: e, z: 12 }); }],
  [ // otter
    (q, a, e, t) => { const turn = a > 0.93 ? smooth((t - 0.08) / 0.75) : a * e; q.rot = -360 * turn; q.y = -14 * Math.sin(clamp(turn, 0, 1) * Math.PI) ** 0.5 + 0; q.x = -90 + 180 * turn; both(q, 12 + 40 * e); q.eyes = e > 0.3 ? 'shut' : 'open'; },
    (q, a, e, t) => { const n = count(a, 3), b = Math.abs(Math.sin(clamp((t - 0.1) / 1.05, 0, 1) * Math.PI * n)); q.props.push({ n: 'ball', x: a < 0.2 ? 60 * (1 - e) : 0, y: 312 + (30 + 60 * a) * b, a: t * 200, z: 12 }); q.hy = 6 * (1 - b); q.sq = 1 - 0.05 * (1 - b); both(q, 30 + 40 * a); },
    (q, a, e) => { const k = a * e, z = 0.62, h = 104 * z; for (let j = 0; j < 3; j++) q.props.push({ n: 'barrel', x: 96, y: h / 2 + j * h, s: z, z: -2 }); q.x = 96 * Math.min(1, k * 2.4); q.y = 3 * h * smooth(k); both(q, 12 + 120 * (k < 0.9 ? Math.min(1, k * 3) : 0.5)); q.tail = -20 * k; if (k > 0.9) q.eyes = 'glad'; },
    (q, a, e, t) => { const k = a * e; q.yaw = 0.5 * Math.min(1, e * 1.4); q.props.push({ n: 'brush', x: 30 + 26 * Math.sin(t * 10) * k, y: 128 + 34 * Math.cos(t * 10) * k, s: 1.05, a: -30, z: 12 }); q.ar = 12 + 60 * e; for (let j = 0; j < count(a, 7); j++) q.props.push({ n: 'foam', x: ((j * 47) % 110) - 54, y: 60 + ((j * 61) % 120), s: 0.7 + 0.5 * k, al: e, z: 13 }); }],
  [ // horse
    (q, a, e) => { const k = a * e; q.hy = -92 * k; q.hx = 10 * k; q.tilt = -12 * k; q.rot = -10 * k; q.eyes = k > 0.7 ? 'shut' : 'open'; q.ear = 0.5 * k; },
    (q, a, e, t) => { const n = count(a, 3), d = done(t, n), b = t < 0.64 ? Math.abs(Math.sin(((t - 0.08) / 0.56) * n * Math.PI)) : 0; q.lr = 52 * b * Math.min(1, 0.4 + a); q.ar = 12 + 40 * b; for (let j = 0; j < d; j++) q.props.push({ n: 'puff', x: 92 + 62 * j, y: 22, s: 0.7, al: e, z: 11 }); },
    (q, a, e) => { const k = a * e; q.low = 50 * k; q.ll = q.lr = 76 * k; both(q, 12 - 18 * k); q.sq = 1 - 0.04 * k; q.tail = 20 * k; if (k > 0.9) q.eyes = 'glad'; },
    (q, a, e, t) => { q.props.push({ n: 'plank', x: 0, y: 30, a: 1.6 * Math.sin(t * 3), z: -3 }); q.x = -230 + 460 * a * e; q.y = 40; if (e > 0.02 && e < 0.98) steps(q, t); both(q, 12 + 62 * a * e); q.rot = 4 * Math.sin(t * 6) * (1 - a * 0.6); }],
  [ // octopus
    (q, a, e) => { const k = a * e; q.up = k; q.tilt = q.hand < 0 ? 4 * k : -4 * k; q.props.push({ n: 'hand', x: 212, y: 156, s: 1.25, z: 8 }); },
    (q, a, e, t) => { const k = a * e, m = q.hand < 0 ? -1 : 1; q.up = 0.3 * Math.min(1, e * 1.4) + 0.24 * k; q.props.push({ n: 'jar', x: 168 * m, y: 68, s: 0.95, z: 8 }); q.props.push({ n: 'lid', x: 168 * m, y: 140 + (k > 0.8 ? 54 * (k - 0.8) * 5 : 0), a: 24 * Math.sin(t * 9) * k, s: 0.95, z: 8.5 }); },
    (q, a, e) => { const k = a * e, n = Math.min(3, a * 3.05); q.up = 0.5 * Math.min(1, e * 1.4); q.tint = k < 0.12 ? 0 : Math.min(3, Math.floor(((n * e) || 0) + 0.35)); },
    (q, a, e) => { const k = a * e, over = smooth(k * 1.25), sink = smooth((k - 0.7) / 0.3); q.props.push({ n: 'bucket', x: 140, y: 66, s: 1.25, z: 14 }); q.x = -170 + 310 * over; q.y = 150 * Math.sin(Math.min(1, k * 1.05) * Math.PI) ** 0.7 + 34 * sink; q.up = 0.7 * e; if (k > 0.9) q.eyes = 'glad'; }]];
/** What has nothing to do with the trick: a sneeze, a scratch, a yawn, a good shake. */
export const OTHER: Trick[] = [
  (q, _a, e, t) => { const back = smooth(t / 0.45) * (t < 0.5 ? 1 : 0), out = t >= 0.5 ? e : 0; q.tilt = 16 * back; q.hy = 10 * back - 26 * out; q.eyes = e > 0.2 ? 'shut' : 'open'; q.open = out > 0.1; if (out > 0.05) q.props.push({ n: 'puff', x: 130 + 40 * (t - 0.5), y: 178, s: 0.8 + 0.5 * out, al: out, z: 12 }); },
  (q, _a, e, t) => { q.tilt = 22 * e; q.low = 16 * e; q.lr = 118 * e + 14 * Math.sin(t * 26) * e; q.ar = 12 + 60 * e; q.eyes = e > 0.3 ? 'shut' : 'open'; if (q.hand) q.up = 0.95 * e; },
  (q, _a, e) => { q.open = e > 0.25; q.eyes = e > 0.25 ? 'shut' : 'open'; q.hy = 12 * e; both(q, 12 + 40 * e); q.sq = 1 + 0.05 * e; },
  (q, _a, e, t) => { q.rot = 9 * Math.sin(t * 15) * e; both(q, 12 + 50 * e); q.eyes = e > 0.3 ? 'shut' : 'open'; for (const k of [-1, 1]) if (e > 0.5) q.props.push({ n: 'drop', x: k * 140, y: 190, s: 0.8, a: -k * 40, z: 12, al: e }); }];
/** Its own sign of losing interest, one kind for each animal; k 0 to 1. */
export function weary(i: number, q: Pose, k: number, now: number): void {
  if (k <= 0) return; q.ear += k; if (k > 0.55) q.eyes = q.eyes === 'open' ? 'bored' : q.eyes;
  if (i === 0) q.yaw -= 0.19 * k; else if (i === 1) q.yaw += 0.17 * k; else if (i === 2) { q.lr += 30 * k * Math.max(0, Math.sin(now * 9)); q.hy -= 14 * k; } else if (i === 3) { q.ar += 96 * k; q.tilt -= 12 * k; q.hy -= 8 * k * Math.sin(now * 5); } else if (i === 4) q.yaw += 0.2 * k * Math.sin(now * 1.4); else if (i === 5) { q.low += 22 * k; q.ll += 40 * k; q.lr += 40 * k; } else if (i === 6) { q.hy -= 26 * k; } else { q.low += 24 * k; }
}

// ───────── tricks nobody has a name for: five things in the yard, four ways to grow ─────────
/** near: from sniffing at it to being on or in it; turn: round and round; high: up; odd: whatever makes it silly. */
export type Way = [number, number, number, number];
export function own(prop: number, i: number, q: Pose, v: Way, e: number, t: number): void {
  const [near, turn, high, odd] = v.map((n) => clamp(n, 0, 1) * e), w = Math.sin(t * 7);
  if (prop === 0) { const inside = odd > high && near > 0.25; q.x = 118 * near; if (inside) { q.y = 26 * near; q.low = 0; q.props.push({ n: 'barrel', x: 118, y: 74, s: 1.5, a: 10 * turn * w, z: 14 }); q.eyes = odd > 0.6 ? 'shut' : 'open'; } else { const up = smooth(high * near * 1.3); q.y = 104 * up; q.props.push({ n: 'barrel', x: 118 + 40 * turn * w, y: 54, a: -120 * turn * w * up, z: up > 0.2 || near < 0.3 ? -1 : 10 }); q.x += 40 * turn * w * up; q.yaw = 0.5 * smooth(turn * 1.2); if (up > 0.3) steps(q, t, turn); both(q, 12 + 60 * up); if (near < 0.35) { q.rot = -16 * e; } } }
  else if (prop === 1) { const wear = odd > 0.5; q.x = 200 * near; q.y = 70 * high; q.props.push({ n: 'hoop', x: wear ? q.x : 130, y: wear ? 190 + q.y - 60 * odd : 130, s: wear ? 0.85 : 1, sx: Math.max(0.16, Math.abs(Math.cos(turn * t * 5))), a: wear ? 18 * w : 0, z: wear ? 5.5 : 12 }); q.yaw = turn > 0.3 && !wear ? 0.4 * turn * w : 0; both(q, 12 + 80 * high); if (odd > 0.8) q.eyes = 'shut'; }
  else if (prop === 2) { q.props.push({ n: 'ladder', x: 100, y: 160, z: -2 }); q.x = 100 * near; q.y = 190 * smooth(high) * near; q.yaw = 0.5 * smooth(turn); both(q, 12 + 130 * near * (1 - odd * 0.6)); if (odd > 0.5) { q.open = Math.sin(t * 12) > -0.2; q.props.push({ n: 'voice', x: q.x + 100, y: q.y + 220, s: 0.9 * odd, z: 12 }); } q.rot = 8 * w * near * high; }
  else if (prop === 3) { const g = 26 * high * w, on = near > 0.35; q.props.push({ n: 'seat', x: 80 + 3 * g, y: 220, a: g, z: -2 }); q.x = on ? 80 + 6 * g : 70 * near; if (on) { q.y = 62; q.rot = g + 360 * (turn > 0.7 ? smooth((t - 0.2) / 0.9) : 0); q.low = 20; q.ll = q.lr = 40; both(q, 70); } else q.ar = 12 + 90 * near; if (odd > 0.5) q.eyes = 'shut'; if (turn > 0.3 && turn <= 0.7) q.yaw = 0.4 * w * turn; }
  else { const into = near > 0.4; q.props.push({ n: 'trough', x: into ? 40 : 150, y: 58, s: 1.2, z: into ? 14 : -1 }); q.x = 40 * near; q.y = into ? 20 : 0; q.yaw = turn > 0.3 ? 0.5 * Math.sin(t * 5) * turn : 0; for (let j = 0; j < Math.round(high * 7); j++) q.props.push({ n: 'drop', x: 40 + Math.sin(j * 2.4 + t * 3) * 150, y: 150 + ((j * 53) % 150) * high, s: 1, z: 15 }); for (let j = 0; j < Math.round(odd * 7); j++) q.props.push({ n: 'foam', x: 40 + (((j * 71) % 200) - 100), y: 140 + 18 * Math.sin(t * 5 + j), s: 0.7 + (j % 3) * 0.3, z: 15 }); if (odd > 0.6) { q.low = 40; q.eyes = 'shut'; } both(q, 12 + 80 * high); }
  void i;
}
