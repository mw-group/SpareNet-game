// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: scratchboard. Everything is black-blue first, and the light is scratched out of it line by line.
// Colours: night, two blues, pale scratch, lamp amber, powder green, a warm red for bumps.

import { all, blob, box, both, circle, clamp, fbm, glow, grow, hash, join, line, minus, mix, move, noise, oval, poly, rough, Sheet, smooth, type Form, type Ink, type P, type PutOptions } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Sheet) => void }

export const C = { night: '#0a1428', deep: '#122544', blue: '#24466f', scratch: '#b9d3dd', amber: '#ffb648', cream: '#fff0cf', green: '#a8f58c', leaf: '#3f8f5a', red: '#ff7d5c', wood: '#8c5a34' };

export const STYLE = {
  ink: C.cream, dim: '#050b18c8', ring: '#ffb648', digits: false, least: 24, broad: 1,
  buttons: {
    main: { ink: C.night, font: 'sign', lift: 3 },
    quiet: { ink: C.cream, font: 'sign', lift: 3 },
    round: { ink: C.cream, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── The needle ─────────
/** Lines scratched at an angle; `t` says how much light there is at a place, 0 to 1. */
const cut = (dark: string, light: string, angle: number, p: number, t: (x: number, y: number, d: number) => number, wob = 1): Ink => {
  const c = Math.cos(angle / 57.3), s = Math.sin(angle / 57.3);
  return (x, y, d) => { const u = (x * c + y * s) / p + (noise(x / 16, y / 16, 3) - 0.5) * 1.3 * wob, f = Math.abs(u - Math.floor(u) - 0.5) * 2, v = clamp(t(x, y, d)) * (0.7 + noise(x / 5, y / 5, 8) * 0.6); return mix(dark, light, smooth((v - f) * 3.2 + 0.45)); };
};
const lit = (s: Sheet, f: Form, dark: string, light: string, angle: number, t: (x: number, y: number, d: number) => number, o?: PutOptions & { p?: number }): Sheet => s.put(f, cut(dark, light, angle, o?.p ?? 4.4, t), o);
/** A thin scratched edge. */
const edge = (s: Sheet, f: Form, c = C.scratch, w = 1.8, a = 0.9): Sheet => s.put({ d: (x, y) => Math.abs(f.d(x, y) + 1) - w / 2 * (0.4 + noise(x / 9, y / 9, 4) * 1.1), x0: f.x0 - 3, y0: f.y0 - 3, x1: f.x1 + 3, y1: f.y1 + 3 }, c, { alpha: a });
const shadow = (s: Sheet, x: number, y: number, rx: number, ry: number): Sheet => s.put(oval(x, y, rx, ry), '#040914', { soft: 8, alpha: 0.6 });
const upleft = (f: Form, w = 1): ((x: number, y: number) => number) => { const cx = (f.x0 + f.x1) / 2, cy = (f.y0 + f.y1) / 2, r = Math.max(f.x1 - f.x0, f.y1 - f.y0) / 2; return (x, y) => w * (0.42 + ((y - cy) - (x - cx) * 0.6) / r * 0.42); };

// ───────── The cave ─────────
export const LANE = 190, STEP = 330;
/** Two places of floor; upper and lower edge fit together. */
const floor = (s: Sheet): void => {
  const H = 660, tau = Math.PI * 2, per = (x: number, y: number, z: number, q: number): number => noise(x / z + 31 + Math.cos(y / H * tau) * H / z / tau * 0.9, Math.sin(y / H * tau) * H / z / tau * 0.9 + 17, q);
  s.put(all(720, H), (x, y) => { const wall = smooth((Math.abs(x) - 262 - per(x, y, 60, 2) * 46) / 26), k = per(x, y, 30, 5), u = x / 6.2 + y * 74 / H + (k - 0.5) * 2.2, f = Math.abs(u - Math.floor(u) - 0.5) * 2, light = (0.05 + per(x, y, 70, 9) * 0.2) * (1 - wall) + wall * (0.1 + per(x, y, 34, 6) * 0.42); return mix(mix('#142947', '#0b172d', wall), mix('#3a6188', '#4f7ea6', wall), smooth((light - f) * 3 + 0.35)); });
  for (let i = 0; i < 26; i++) { const x = (hash(i, 1) - 0.5) * 520, y = (hash(i, 2) - 0.5) * (H - 70), r = 7 + hash(i, 3) * 15, f = rough(oval(x, y, r * 1.4, r), 2, 8, i); s.put(move(f, 3, -4), '#081022', { alpha: 0.7 }); lit(s, f, '#1b3455', '#7fa7bd', 28, upleft(f, 0.8), { p: 3.6 }); }
  for (const sd of [-1, 1]) for (let i = 0; i < 5; i++) { const y = -H / 2 + 66 + i * 132 + (hash(i, sd + 4) - 0.5) * 50, w = 60 + hash(i, sd + 6) * 34, x = sd * (352 - w * 0.2), f = rough(blob([[x - sd * w, y], [x - sd * w * 0.5, y + 50], [x + sd * 40, y + 56], [x + sd * 40, y - 56], [x - sd * w * 0.6, y - 48]]), 4, 14, i); s.put(move(f, -sd * 6, -8), '#060c1a', { alpha: 0.6, soft: 4 }); lit(s, f, '#0f1f3a', '#6e9ab6', sd > 0 ? 60 : 120, upleft(f, 0.85), { p: 5 }); edge(s, f, '#86acc0', 1.5, 0.5); }
};
const wood = (s: Sheet, f: Form, ang: number): void => { s.put(move(f, 5, -9), '#050a16', { alpha: 0.7, soft: 4 }); lit(s, f, '#3a2418', '#e2ab6c', ang, (x, y) => 0.3 + noise(x / 30, y / 6) * 0.5 + (y - (f.y0 + f.y1) / 2) / (f.y1 - f.y0) * 0.5, { p: 4 }); edge(s, f, '#f3cf97', 1.6, 0.8); };
const stone = (s: Sheet, f: Form, ang = 30, light = '#c4dbe4'): void => { s.put(move(f, 6, -9), '#050a16', { alpha: 0.7, soft: 4 }); lit(s, f, '#1a3252', light, ang, upleft(f, 1.05)); edge(s, f, light, 1.8, 0.8); };
const pit = (s: Sheet): void => { const o = rough(oval(0, 0, 84, 52), 5, 18, 2), i = rough(oval(2, -6, 70, 38), 4, 16, 3); lit(s, o, '#1d3657', '#c4dbe4', 80, (_, y) => 0.55 + y / 90); s.put(i, (_, y) => mix('#02050c', '#0d1c36', (y + 44) / 90)); lit(s, both(i, { ...move(i, 0, -14), d: (x, y) => -move(i, 0, -13).d(x, y) }), '#0b1830', '#5d88a5', 90, () => 0.55); edge(s, o, C.scratch, 2, 0.8); };
const beam = (s: Sheet): void => { shadow(s, 4, -30, 86, 16); const p1 = box(-64, -4, 24, 78, 4, 12), p2 = box(66, -8, 24, 70, 4, -9); wood(s, p1, 90); wood(s, p2, 90); wood(s, box(0, 14, 176, 38, 7, -5), 8); for (const x of [-54, 0, 52]) s.put(circle(x, 14 - x * 0.09, 3), '#f3cf97'); s.put(line([[-88, 34], [-50, 27], [-20, 33]], [3, 1]), '#3a2418'); };
const pillar = (s: Sheet): void => { shadow(s, 6, -42, 76, 20); stone(s, rough(blob([[-62, -46], [-50, -8], [-30, 30], [-22, 62], [-12, 26], [2, 44], [12, 78], [26, 40], [38, 8], [52, 22], [60, -12], [70, -46], [0, -58]]), 3, 10, 4), 78); };
const chasm = (s: Sheet): void => { const f = rough(box(0, 0, 640, 128), 9, 22, 6); s.put(f, (x, y) => mix('#02040a', '#0e1f3c', smooth((y + 50) / 130 + (fbm(x / 40, y / 40) - 0.5) * 0.5))); lit(s, both(f, box(0, 44, 700, 50)), '#0c1a33', '#7ea6bc', 88, (_, y) => (y - 14) / 60, { p: 6 }); edge(s, f, C.scratch, 2, 0.6); };
const bridge = (s: Sheet, broken = false): void => {
  for (const x of [-54, 54]) { if (broken) { s.put(line([[x, 92], [x * 0.96, 50], [x * 0.8, 20]], [6, 3]), '#c99a62'); s.put(line([[x, -92], [x * 0.95, -62]], [6, 4]), '#c99a62'); } else s.put(line([[x, 94], [x * 1.05, 0], [x, -94]], 6), '#c99a62'); }
  for (let i = 0; i < 9; i++) { const y = 80 - i * 20; if (broken && i > 1 && i < 8) continue; wood(s, box((hash(i, 3) - 0.5) * 6, y, 112, 14, 3, (hash(i, 5) - 0.5) * (broken ? 26 : 5)), 4); }
  if (broken) for (const [x, y] of [[-38, 40], [22, 46], [40, -52], [-14, -50]]) s.put(line([[x - 9, y], [x + 9, y + 3]], [3, 1]), C.scratch);
};
const crack = (s: Sheet, long: boolean): void => {
  const f = rough(blob([[-86, 30], [-80, 62], [0, 70], [82, 60], [88, 26], [60, 2], [30, 12], [6, -10], [-24, 8], [-58, -2]]), 3, 12, long ? 3 : 8);
  s.put(move(f, 0, -22), '#050a16', { alpha: 0.55, soft: 8 }); stone(s, f, 40, '#9fc0cf');
  const c: P[] = long ? [[-70, 50], [-40, 34], [-22, 46], [4, 26], [28, 42], [52, 22], [74, 36]] : [[-14, 58], [-2, 44], [12, 50]];
  s.put(line(c, long ? [3, 9, 7, 10, 3] : [2, 7, 2], 1), '#040810'); s.put(line(c.map(([x, y]) => [x, y + 6] as P), 2, 1), C.amber, { alpha: 0.95 });
  if (long) for (const x of [-34, 10, 44]) s.put(line([[x, -14], [x + 2, -34]], [2, 5]), '#9fc0cf', { alpha: 0.7 });
};
const rubble = (s: Sheet): void => { shadow(s, 0, -36, 90, 20); for (let i = 0; i < 9; i++) { const r = 19 + hash(i, 4) * 17; stone(s, rough(blob([[-r, -r * 0.5], [-r * 0.7, r * 0.7], [r * 0.4, r * 0.9], [r, 0], [r * 0.4, -r * 0.8]].map(([a, b]) => [a + (i % 5 - 2) * 34, b + (i > 4 ? 16 : -22) + hash(i, 6) * 14] as P)), 2, 7, i), 20 + i * 23); } };
const crystal = (s: Sheet, x: number, y: number, h: number, w: number, a: number): void => { s.push(x, y, 1, a); const f = poly([[-w / 2, 0], [-w / 2, h * 0.68], [0, h], [w / 2, h * 0.62], [w / 2, 0], [0, -w * 0.3]], 1); lit(s, f, '#a34f12', '#ffe2a0', 82, (q, r) => 0.55 - q / w * 0.9 + r / h * 0.25, { p: 3.4 }); s.put(poly([[0, h], [w / 2, h * 0.62], [w / 2, 0], [w * 0.12, -w * 0.2], [w * 0.12, h * 0.55]]), '#7a350c', { alpha: 0.35 }); edge(s, f, C.cream, 1.6, 0.95); s.pop(); };

// ───────── Somebody small with a lamp ─────────
const HAIR = '#1a2140', COAT = '#c8452f';
const hat = (s: Sheet, y: number): void => { const f = blob([[-33, y], [-28, y + 22], [0, y + 33], [28, y + 22], [33, y], [0, y - 7]]); lit(s, f, '#8a5a1c', '#ffd277', 84, (a, b) => 0.7 - a / 90 + (b - y) / 90, { p: 3.4 }); s.put(both(f, box(0, y + 1, 80, 8)), '#5d3a12'); edge(s, f, C.cream, 1.6, 0.8); };
const back = (s: Sheet): void => {
  const coat = blob([[-26, 12], [-31, -20], [-27, -38], [27, -38], [31, -20], [26, 12], [0, 18]]); lit(s, coat, '#6d1f1a', '#ef8a63', 86, (x) => 0.5 - x / 80, { p: 3.6 }); edge(s, coat, '#ffc6a0', 1.4, 0.7);
  s.put(blob([[-25, 12], [-29, 30], [-20, 46], [20, 46], [29, 30], [25, 12], [0, 6]]), HAIR); s.put(line([[-14, 12], [-20, -4], [-16, -14]], [13, 6]), HAIR); s.put(line([[14, 12], [20, -4], [16, -14]], [13, 6]), HAIR); s.put(box(-19, 2, 11, 4, 2, 20), C.red); s.put(box(19, 2, 11, 4, 2, -20), C.red);
  hat(s, 40);
};
const front = (s: Sheet, mood = 0): void => {
  const coat = blob([[-26, 12], [-31, -20], [-27, -38], [27, -38], [31, -20], [26, 12], [0, 18]]); lit(s, coat, '#6d1f1a', '#ef8a63', 86, (x) => 0.5 - x / 80, { p: 3.6 }); edge(s, coat, '#ffc6a0', 1.4, 0.7);
  for (const y of [-6, -20]) s.put(circle(0, y, 2.6), C.amber); s.put(line([[-24, 10], [22, -30]], 5), '#4a2a18');
  s.put(blob([[-27, 14], [-31, 32], [-18, 50], [18, 50], [31, 32], [27, 14], [0, 10]]), HAIR);
  const f = blob([[-22, 20], [-23, 34], [0, 44], [23, 34], [22, 20], [0, 8]]); s.put(f, (x, y) => mix('#f7cfa4', '#d9996c', (x + 26) / 90 + (30 - y) / 90)); s.put(both(f, box(0, 43, 50, 12)), HAIR);
  if (mood === 1) { s.put(line([[-13, 29], [-7, 26], [-13, 23]], 2.4, 1), HAIR); s.put(line([[13, 29], [7, 26], [13, 23]], 2.4, 1), HAIR); s.put(oval(0, 16, 4, 3), '#7c2d20'); } else if (mood === 2) { for (const x of [-10, 10]) s.put(line([[x - 4, 25], [x, 29], [x + 4, 25]], 2.4), HAIR); s.put(both(oval(0, 19, 7, 6), box(0, 15, 20, 8)), '#7c2d20'); } else { for (const x of [-10, 10]) { s.put(oval(x, 27, 3, 4.2), HAIR); s.put(circle(x + 1, 28.6, 1.1), C.cream); } s.put(line([[-4, 16.5], [0, 15.2], [4, 16.5]], 2), '#7c2d20'); }
  s.put(circle(-16, 20, 3.4), '#f08e6a', { alpha: 0.6 }); s.put(circle(16, 20, 3.4), '#f08e6a', { alpha: 0.6 }); hat(s, 42);
};
const bagArt = (fill: number): Art => ({ w: 52, h: 58, k: 2.2, draw: (s) => { const f = fill ? blob([[-17, 14], [-22 - fill, -10], [-14, -25], [14, -25], [22 + fill, -10], [17, 14], [0, 19]]) : blob([[-14, 10], [-15, -8], [-9, -20], [10, -19], [14, -6], [13, 10], [0, 13]]); lit(s, f, '#4a3520', '#d6b27c', 70, (x, y) => 0.45 - x / 60 + y / 80, { p: 3.4 }); edge(s, f, C.cream, 1.4, 0.7); s.put(oval(0, fill ? 16 : 11, fill ? 15 : 11, 4.6), fill ? C.green : '#2c2115'); if (fill) s.put(oval(0, 18, 9 + fill * 2, 3 + fill * 2), C.green); s.put(box(0, fill ? 8 : 4, 34, 3.4), '#2c2115', { alpha: 0.8 }); for (let i = 0; i < fill * 3; i++) s.put(circle((hash(i, 2) - 0.5) * 28, -4 - hash(i, 7) * 16, 1.3), C.green); } });

// ───────── The village ─────────
const burrow = (on: boolean): Art => ({ w: 206, h: 176, k: 1.6, draw: (s) => {
  const f = rough(blob([[-92, -70], [-96, 10], [-60, 68], [0, 80], [62, 66], [96, 8], [92, -70]]), 4, 16, 5);
  lit(s, f, '#10213d', on ? '#c99b5c' : '#5d86a2', 60, (x, y) => (on ? 0.62 : 0.42) - Math.hypot(x, y + 10) / 260 + (y - x * 0.5) / 420, { p: 5 }); edge(s, f, on ? '#e8bf82' : '#7fa7bd', 1.8, 0.7);
  const w = join(circle(0, 6, 46), box(0, -24, 92, 60)); s.put(grow(w, 7), on ? '#6b4322' : '#23415f'); edge(s, grow(w, 7), on ? '#f1c98d' : '#7fa7bd', 1.6, 0.8); s.put(w, on ? glow(0, 0, 70, '#ffe6a6', '#e8892c') : (_, y) => mix('#101f38', '#060c18', (y + 60) / 110));
  s.put(box(0, -58, 118, 12, 3), on ? '#8c5a34' : '#2b4a68');
} });
const lamp = (on: boolean): Art => ({ w: 70, h: 92, k: 2, draw: (s) => { if (on) s.put(circle(0, -8, 33), glow(0, -8, 33, '#ffd98acc', '#ffb64800')); s.put(line([[0, 44], [0, 26]], 3), C.scratch); s.put(join(box(0, 20, 26, 7, 2), box(0, -32, 30, 7, 2)), on ? '#8c5a34' : '#34506c'); const g = box(0, -6, 26, 44, 7); s.put(g, on ? glow(0, -8, 26, '#fff6d8', '#ff9e2c') : '#14253f'); edge(s, g, on ? C.cream : '#7fa7bd', 2, 0.9); s.put(line([[-6, 6], [-6, -14]], 2.4), '#ffffff', { alpha: on ? 0.8 : 0.2 }); } });
/** Fifteen people who wake up: skin, hair, shape of hair, cloth, a beard, a hat. */
const FOLK: [string, string, number, string, number, number][] = [['#e9b78c', '#d9dde2', 0, '#4f7a56', 1, 0], ['#f3c9a0', '#6b3a22', 1, '#d58a2e', 0, 0], ['#c98d62', '#1a1f33', 2, '#5b7fb0', 0, 0], ['#f1c199', '#c4662c', 3, '#7a4f86', 0, 0], ['#8c5a3c', '#1a1f33', 1, '#c2553a', 0, 0], ['#f0c39a', '#e8e3d2', 2, '#48788f', 0, 0], ['#d9a274', '#3a2418', 0, '#8a9a3e', 1, 1], ['#f4cda6', '#e3b04b', 3, '#b04a56', 0, 0], ['#a87048', '#d9dde2', 1, '#5a5f9c', 0, 0], ['#efbd90', '#1a1f33', 3, '#d9762f', 0, 0], ['#7c4e34', '#1a1f33', 0, '#3f8f8a', 0, 1], ['#f3c9a0', '#8a3f2a', 2, '#6d8f4a', 0, 0], ['#dba578', '#d9dde2', 1, '#a1503f', 0, 1], ['#f1c199', '#1a1f33', 1, '#7d6bb0', 0, 0], ['#c08458', '#e8e3d2', 0, '#d0a23a', 1, 0]];
const folk = (i: number): Art => ({ w: 92, h: 92, k: 2.2, draw: (s) => { const [skin, hair, cut2, cloth, beard, cap] = FOLK[i]; lit(s, blob([[-34, -46], [-30, -24], [-12, -14], [12, -14], [30, -24], [34, -46]]), cloth, C.cream, 84, () => 0.2, { p: 5 }); if (cut2 === 1) s.put(circle(0, 30, 12), hair); if (cut2 === 2) s.put(blob([[-26, -16], [-29, 14], [-14, 32], [14, 32], [29, 14], [26, -16]]), hair); s.put(oval(0, 4, 21, 23), skin); s.put(blob([[-23, 6], [-21, 26], [0, 32], [21, 26], [23, 6], [14, 16], [0, 19], [-14, 16]]), hair); if (cut2 === 3) for (const x of [-22, 22]) s.put(circle(x, 8, 9), hair); if (beard) s.put(blob([[-19, 0], [-12, -22], [0, -27], [12, -22], [19, 0], [8, -5], [-8, -5]]), hair); if (cap) s.put(blob([[-25, 17], [-18, 34], [0, 38], [18, 34], [25, 17], [0, 21]]), cloth); for (const x of [-8, 8]) s.put(oval(x, 5, 2.4, 3.4), HAIR); s.put(line([[-6, -7], [0, -10], [6, -7]], 2.2), '#7c2d20'); s.put(circle(-14, -2, 3), '#f08e6a', { alpha: 0.5 }); s.put(circle(14, -2, 3), '#f08e6a', { alpha: 0.5 }); } });

const ico = (f: (s: Sheet) => void): Art => ({ w: 64, h: 64, k: 2, draw: f });
export function plate(kind: string, w: number, h: number): Art {
  return { w: w + 8, h: h + 8, k: w > 480 ? 1.3 : 2, draw: (s) => {
    const r = kind === 'round' ? h / 2 : Math.min(kind === 'sheet' ? 30 : 18, h / 2), f = rough(box(0, 0, w, h, r), 1.6, 18, 3);
    if (kind === 'main') { lit(s, f, '#d97f1f', '#ffd684', 86, (_, y) => 0.62 + y / h * 0.7, { p: 5 }); edge(s, f, C.cream, 2.6); s.put(both(f, box(0, -h / 2 + 4, w, 8)), '#8f4a10', { alpha: 0.7 }); }
    else if (kind === 'tag') { s.put(f, '#071021', { alpha: 0.88 }); edge(s, f, '#6e9ab6', 1.6, 0.7); }
    else if (kind === 'sheet' || kind === 'card') { lit(s, f, kind === 'card' ? '#152c4d' : '#0c1a33', '#3a638a', 32, (x, y) => 0.05 + Math.max(0, (Math.abs(x) / w + Math.abs(y) / h) - 0.62) * 0.9, { p: 6 }); edge(s, f, C.scratch, 2.6, 0.9); if (kind === 'sheet') edge(s, box(0, 0, w - 24, h - 24, r - 10), '#5d88a5', 1.6, 0.7); }
    else { lit(s, f, '#17304f', '#5b86a6', 86, (_, y) => 0.16 + y / h * 0.6, { p: 5 }); edge(s, f, C.scratch, 2.2); }
  } };
}

export const ART: Record<string, Art> = {
  floor: { w: 720, h: 660, k: 1.25, draw: floor },
  dash: { w: 8, h: 34, k: 2, draw: (s) => { s.put(line([[0, 13], [0, -13]], 4), '#86b0c8'); } },
  shade: { w: 1000, h: 1700, k: 0.32, draw: (s) => { s.put(all(1000, 1700), (x, y) => { const a = smooth((Math.hypot(x * 1.15, y - 130) - 300) / 460); return [5, 10, 22, a * 0.86]; }); } },
  ring: { w: 340, h: 340, k: 0.8, draw: (s) => { s.put(circle(0, 0, 168), glow(0, 0, 160, '#7fc7d855', '#7fc7d800')); } },
  warm: { w: 460, h: 460, k: 0.6, draw: (s) => { s.put(circle(0, 0, 228), glow(0, 0, 222, '#ffc56a66', '#ffb64800')); } },
  pit: { w: 184, h: 124, k: 1.7, draw: pit }, beam: { w: 196, h: 124, k: 1.7, draw: beam }, pillar: { w: 160, h: 164, k: 1.7, draw: pillar },
  chasm: { w: 680, h: 158, k: 1.3, draw: chasm }, bridge: { w: 140, h: 200, k: 1.7, draw: (s) => bridge(s) }, 'bridge-broken': { w: 140, h: 200, k: 1.7, draw: (s) => bridge(s, true) },
  plank: { w: 110, h: 180, k: 1.7, draw: (s) => { for (const x of [-26, 26]) wood(s, box(x, 0, 46, 166, 4, x * 0.05), 88); for (const y of [54, -54]) wood(s, box(0, y, 100, 13, 3), 4); } },
  arrow: { w: 130, h: 130, k: 2, draw: (s) => { wood(s, box(-8, -26, 13, 70, 3), 90); const f = poly([[-52, 40], [-52, 6], [14, 6], [14, -10], [56, 23], [14, 56], [14, 40]], 3); lit(s, f, '#d97f1f', '#ffe3a4', 4, () => 0.75, { p: 5 }); edge(s, f, C.cream, 3); } },
  cloth: { w: 150, h: 120, k: 2, draw: (s) => { wood(s, box(-60, -4, 11, 108, 3), 90); const f = blob([[-56, 44], [-20, 52], [16, 38], [62, 46], [54, 18], [20, 8], [-18, 22], [-56, 10]]); lit(s, f, '#9c2f22', '#ffab7a', 70, (x, y) => 0.5 + Math.sin(x / 13 + y / 20) * 0.3, { p: 4 }); edge(s, f, C.cream, 2); } },
  gust: { w: 260, h: 60, k: 1.4, draw: (s) => { for (const [y, l] of [[18, 90], [0, 120], [-18, 74]]) s.put(line([[-l, y], [-l * 0.2, y + 7], [l * 0.4, y - 5], [l, y + 2]], [1, 5, 4, 1]), C.scratch, { alpha: 0.75 }); } },
  'crack-long': { w: 190, h: 150, k: 1.7, draw: (s) => crack(s, true) }, 'crack-short': { w: 190, h: 150, k: 1.7, draw: (s) => crack(s, false) }, rubble: { w: 204, h: 130, k: 1.7, draw: rubble },
  glint: { w: 130, h: 40, k: 2, draw: (s) => { for (const [x, l] of [[-40, 17], [4, 24], [44, 13]]) s.put(line([[x - l, 0], [x, 4], [x + l, 1]], [1, 4, 1]), '#cfe6ee'); } },
  ore: { w: 78, h: 78, k: 2.2, draw: (s) => { shadow(s, 2, -26, 30, 9); crystal(s, -14, -24, 38, 18, 18); crystal(s, 14, -24, 32, 16, -22); crystal(s, 0, -28, 54, 21, 0); } },
  'ore-big': { w: 260, h: 250, k: 1.6, draw: (s) => { s.put(circle(0, -10, 122), glow(0, -10, 120, '#ffc56a77', '#ffb64800')); shadow(s, 4, -84, 96, 22); crystal(s, -58, -80, 96, 42, 26); crystal(s, 60, -80, 88, 38, -28); crystal(s, -26, -86, 142, 48, 9); crystal(s, 30, -86, 124, 44, -9); crystal(s, 2, -92, 186, 54, 0); } },
  heart: { w: 300, h: 320, k: 1.5, draw: (s) => { s.put(circle(0, 0, 146), glow(0, 0, 146, '#ffe6a6cc', '#ffb64800')); const f = blob([[0, -110], [-56, -44], [-62, 34], [-24, 92], [0, 112], [24, 92], [62, 34], [56, -44]]); lit(s, f, '#e07a18', '#fff6d8', 80, (x, y) => 0.95 - Math.hypot(x, y) / 170, { p: 6 }); edge(s, f, C.cream, 3); s.put(line([[-14, -80], [4, -20], [-8, 40], [10, 88]], [2, 6, 2]), '#ffffff', { alpha: 0.9 }); } },
  mouth: { w: 720, h: 420, k: 1, draw: (s) => { s.put(all(720, 420), (x, y) => { const r = Math.hypot(x / 1.25, (y + 210) * 0.95), rays = 0.82 + 0.3 * noise(Math.atan2(y + 230, x) * 9, 3, 6), a = smooth((330 * rays - r) / 300); return [255, 236 - r * 0.12, 190 - r * 0.2, a * 0.95]; }); } },
  eye: { w: 120, h: 100, k: 1.8, draw: (s) => { stone(s, rough(oval(0, 0, 58, 46), 3), 70); s.put(oval(0, 0, 40, 26), '#02050c'); s.put(oval(0, 0, 15, 22), C.scratch); s.put(circle(0, 0, 8), '#02050c'); } },
  back: { w: 88, h: 128, k: 2.4, draw: (s) => { back(s); } }, front: { w: 88, h: 128, k: 2.4, draw: (s) => front(s) }, 'front-oops': { w: 88, h: 128, k: 2.4, draw: (s) => front(s, 1) }, 'front-glad': { w: 88, h: 128, k: 2.4, draw: (s) => front(s, 2) },
  boot: { w: 32, h: 40, k: 2.4, draw: (s) => { const f = blob([[-10, 17], [-12, -9], [-7, -17], [8, -17], [13, -9], [10, 17]]); lit(s, f, '#2c2115', '#c99a62', 80, (x) => 0.4 - x / 30, { p: 3.4 }); edge(s, f, C.cream, 1.2, 0.5); } },
  sleeve: { w: 24, h: 40, k: 2.4, draw: (s) => { const f = line([[0, 14], [0, -8]], [13, 11]); lit(s, f, '#6d1f1a', '#ef8a63', 86, (x) => 0.45 - x / 24, { p: 3.4 }); s.put(circle(0, -13, 5.6), '#f0bd90'); } },
  lantern: { w: 40, h: 54, k: 2.4, draw: (s) => { s.push(0, -2, 0.62); lamp(true).draw(s); s.pop(); } }, 'lantern-off': { w: 40, h: 54, k: 2.4, draw: (s) => { s.push(0, -2, 0.62); lamp(false).draw(s); s.pop(); } },
  'bag-0': bagArt(0), 'bag-1': bagArt(1), 'bag-2': bagArt(2), 'bag-3': bagArt(3),
  basket: { w: 70, h: 60, k: 2, draw: (s) => { crystal(s, -12, -4, 26, 14, 14); crystal(s, 12, -4, 22, 13, -16); crystal(s, 0, -4, 32, 15, 0); const f = blob([[-29, 4], [-23, -24], [23, -24], [29, 4]]); lit(s, f, '#4a2a18', '#d9a567', 45, (x, y) => 0.45 + Math.sin(x / 4) * Math.sin(y / 4) * 0.4, { p: 4 }); edge(s, f, C.cream, 1.6); } },
  'burrow-off': burrow(false), 'burrow-on': burrow(true), 'lamp-off': lamp(false), 'lamp-on': lamp(true),
  aunt: { w: 150, h: 170, k: 1.9, draw: (s) => { for (const sd of [-1, 1]) { const f = blob([[sd * 14, 20], [sd * 60, 48], [sd * 70, 6], [sd * 50, -26], [sd * 16, -20]]); lit(s, f, '#3d3a5e', '#c9c3e8', 60, (x, y) => 0.4 + Math.sin(Math.hypot(x - sd * 50, y - 12) / 6) * 0.35); edge(s, f, C.cream, 1.6, 0.7); } const c = blob([[-30, 8], [-40, -70], [40, -70], [30, 8]]); lit(s, c, '#3f5c3a', '#b6d68c', 84, (x) => 0.45 - x / 90); s.put(oval(0, 34, 25, 27), '#e9b78c'); s.put(blob([[-28, 34], [-24, 60], [0, 68], [24, 60], [28, 34], [14, 50], [-14, 50]]), '#d9dde2'); s.put(circle(0, 72, 11), '#d9dde2'); for (const x of [-10, 10]) { s.put(line([[x - 5, 34], [x, 31], [x + 5, 34]], 2.4), HAIR); s.put(minus(circle(x, 34, 9), circle(x, 34, 7)), C.amber); } s.put(line([[-6, 19], [0, 16], [6, 19]], 2.4), '#7c2d20'); s.put(line([[-8, 62], [-20, 80]], 2), C.scratch); s.put(line([[8, 62], [20, 80]], 2), C.scratch); s.put(circle(0, -30, 15), C.green); s.put(circle(0, -30, 21), glow(0, -30, 21, '#a8f58c99', '#a8f58c00')); } },
  bar: { w: 150, h: 170, k: 1.9, draw: (s) => { const c = blob([[-38, 6], [-46, -70], [46, -70], [38, 6]]); lit(s, c, '#24344f', '#8fb0c6', 86, (x) => 0.45 - x / 90); s.put(oval(0, 30, 27, 27), '#c98d62'); s.put(blob([[-27, 28], [-22, -8], [0, -22], [22, -8], [27, 28], [12, 18], [-12, 18]]), '#e8e3d2'); s.put(blob([[-36, 42], [-26, 66], [0, 74], [26, 66], [36, 42], [0, 36]]), '#8c5a34'); s.put(circle(0, 60, 8), C.amber); for (const x of [-10, 10]) { s.put(oval(x, 32, 2.6, 3.6), HAIR); s.put(line([[x - 7, 41], [x + 6, 40]], 4), '#e8e3d2'); } s.put(oval(0, 24, 5, 4), '#b8744c'); } },
  hand: { w: 90, h: 110, k: 2, draw: (s) => { const f = join(line([[0, 40], [0, 0]], 18), box(3, -14, 44, 36, 14), line([[-14, -8], [-26, 8]], 14)); s.put(grow(f, 3), '#071021'); lit(s, f, '#d9996c', C.cream, 80, () => 0.6, { p: 4 }); s.put(box(3, -42, 40, 18, 5), COAT); } },

  'm-clean': ico((s) => { s.put(circle(0, 0, 29), '#071021'); edge(s, circle(0, 0, 29), C.amber, 3); s.push(0, -12, 0.62); crystal(s, 0, 0, 44, 22, 0); s.pop(); s.put(line([[-20, -18], [-6, -22], [20, -18]], 3), C.amber); }),
  'm-save': ico((s) => { s.put(circle(0, 0, 29), '#071021'); edge(s, circle(0, 0, 29), C.green, 3); for (const [x, y] of [[-10, -6], [10, -6], [0, 9]]) s.put(circle(x, y, 7.4), C.green); }),
  'm-none': ico((s) => { edge(s, circle(0, 0, 27), '#5d88a5', 2.4, 0.8); }),
  'i-menu': ico((s) => { for (const y of [14, 0, -14]) s.put(line([[-19, y], [19, y]], 6), C.cream); }), 'i-back': ico((s) => { s.put(line([[8, 20], [-12, 0], [8, -20]], 7, 1), C.cream); }),
  'i-whistle': ico((s) => { const f = join(circle(-8, -4, 17), box(12, 6, 36, 14, 3)); lit(s, f, '#8f4a10', '#ffd684', 80, () => 0.6); edge(s, f, C.cream, 2); s.put(circle(-8, -4, 6), C.night); s.put(line([[-20, 20], [-26, 28]], 3), C.cream); s.put(line([[-8, 21], [-8, 30]], 3), C.cream); }),
  'i-ore': ico((s) => { s.push(0, 0, 0.8); ART['ore'].draw(s); s.pop(); }), 'i-powder': ico((s) => { s.push(0, 0, 0.95); ART['bag-3'].draw(s); s.pop(); }),
  'i-bag': ico((s) => { ART['i-powder'].draw(s); }), 'i-bag2': ico((s) => { s.push(-8, 0, 0.9); ART['bag-2'].draw(s); s.pop(); s.push(12, -4, 0.9); ART['bag-3'].draw(s); s.pop(); }), 'i-bag3': ico((s) => { s.push(0, 0, 1.1); ART['bag-3'].draw(s); s.pop(); s.put(line([[-14, 0], [0, -6], [14, 0]], 3), C.red); }),
  'i-lid': ico((s) => { const f = blob([[-28, -8], [-18, 10], [0, 17], [18, 10], [28, -8], [0, -14]]); lit(s, f, '#4a2a18', '#d9a567', 45, (x, y) => 0.45 + Math.sin(x / 4) * Math.sin(y / 4) * 0.4); edge(s, f, C.cream, 1.8); s.put(circle(0, 19, 5), '#d9a567'); }),
  'i-tin': ico((s) => { const f = blob([[-28, -8], [-18, 10], [0, 17], [18, 10], [28, -8], [0, -14]]); lit(s, f, '#34506c', '#e4f0f4', 80, (x) => 0.5 - x / 50); edge(s, f, C.cream, 1.8); s.put(circle(0, 19, 5), C.scratch); }),
  'i-hat': ico((s) => { hat(s, -10); s.put(circle(0, 6, 6), C.cream); }), 'i-whistle2': ico((s) => { s.push(-6, 10, 0.72); ART['i-whistle'].draw(s); s.pop(); s.push(8, -14, 0.72); ART['i-whistle'].draw(s); s.pop(); }),
  'i-stall': ico((s) => { s.put(box(0, 0, 62, 54, 8), '#0a1428'); for (let i = 0; i < 4; i++) s.put(join(box(-19.5 + i * 13, 14, 13, 18), circle(-19.5 + i * 13, 5, 6.6)), i % 2 ? C.cream : C.red); s.put(box(0, -14, 46, 20, 2), '#d9a567'); }),
  'i-well': ico((s) => { s.put(both(oval(0, -10, 25, 20), box(0, -16, 60, 26)), '#7ea6bc'); s.put(oval(0, -2, 25, 8), C.scratch); s.put(oval(0, -2, 18, 5), C.night); s.put(join(line([[-20, 0], [-20, 24]], 4), line([[20, 0], [20, 24]], 4), line([[-26, 22], [0, 31], [26, 22]], 5, 1)), '#d9a567'); }),
  shard: { w: 60, h: 70, k: 2, draw: (s) => { crystal(s, 0, -26, 54, 26, 8); } },
};
for (let i = 0; i < 15; i++) ART['folk-' + i] = folk(i);
/** One pinch of powder: a soft dot with bright crumbs. Three colours, the last two from the well. */
[C.green, '#ffe9a0', '#dcb8ff'].forEach((c, n) => { ART['grain-' + n] = { w: 74, h: 60, k: 1.4, draw: (s) => { s.put(oval(0, 0, 36, 29), glow(0, 0, 34, c + '66', c + '00')); for (let i = 0; i < 9; i++) { const a = hash(i, n + 3) * 6.3, r = hash(i, n + 9) * 20; s.put(circle(Math.cos(a) * r, Math.sin(a) * r * 0.75, 1.6 + hash(i, 12) * 3), i % 3 ? c : '#f6ffe8'); } } }; ART['i-tint-' + n] = ico((s) => { s.put(circle(0, 0, 27), c); s.put(circle(-8, 9, 7), '#ffffff', { alpha: 0.6 }); }); });
