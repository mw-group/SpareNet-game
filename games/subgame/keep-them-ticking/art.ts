// Every picture of the game. Each name has one function that paints it. A file of the same name in assets/ (listed by
// pictures.mjs) takes its place, and no other code has to change.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { both, Brush, circle, fbm, grow, hex, join, lit, melt, mix, noise, oval, poly, rect, rim, step, stick, turn, without, type RGB, type Shape } from './brush';
import { FILES } from './pictures';
import { IDS, type Id } from './rules';

interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }
const LINE = '#3a241c', BRASS = hex('#e0a945'), CREAMY = hex('#fbf0d6'), CORAL = hex('#e8705a'), WALL = hex('#1f4a40'), WOODY = hex('#8a5233');
/** A shape with the shop's brown line round it, soft light from the upper left. */
function ink(b: Brush, s: Shape, c: string | RGB | ((x: number, y: number) => RGB), deep = 16, line = 4.5, light = 0.42): void { b.fill(grow(s, line), LINE); b.body(s, c, deep, { light: light }); }
const shine = (b: Brush, x: number, y: number, rx: number, ry: number, a = 0.55): void => { b.fill(turn(oval(x, y, rx, ry), -28, x, y), '#ffffff', { soft: 3, alpha: a }); };
/** The white dial with its marks. */
function dial(b: Brush, x: number, y: number, r: number, marks = 12, face: RGB = CREAMY): void {
  ink(b, circle(x, y, r), face, 10, 4, 0.16);
  for (let i = 0; i < marks; i++) { const a = (i / marks) * 6.283, big = i % 3 === 0; b.fill(circle(x + Math.sin(a) * (r - 8), y + Math.cos(a) * (r - 8), i ? (big ? 3 : 1.8) : 4), i ? '#b08d62' : '#d8503c'); }
}
/** Where each clock has its dial: x, y, radius. */
export const DIAL: Record<Id, [number, number, number]> = { watch: [0, -8, 48], tea: [0, -14, 40], ball: [0, 20, 38], kitchen: [0, -6, 46], doctor: [0, -4, 44], twin: [0, -4, 42], ship: [0, 0, 44], rain: [0, -20, 40], mantel: [0, 2, 42], station: [0, -14, 52], night: [0, -10, 46], floor: [0, 48, 38], lazy: [0, -16, 42], grand: [0, 40, 38], tower: [0, 26, 40] };
const legs = (b: Brush, x: number, y: number, c: RGB = BRASS): void => { for (const s of [-1, 1]) ink(b, oval(s * x, y, 11, 8), c, 6, 4); };
const CLOCK: Record<Id, (b: Brush) => void> = {
  watch: (b) => { ink(b, rim(circle(0, 72, 14), 7), BRASS, 4, 4); ink(b, rect(0, 53, 18, 16, 4), BRASS, 6); ink(b, circle(0, -8, 62), BRASS, 18); dial(b, 0, -8, 48); shine(b, -42, 28, 8, 4); },
  tea: (b) => { ink(b, rim(oval(56, -12, 22, 26), 11), CORAL, 5); ink(b, stick(-48, -26, -70, 14, 10, 7), CORAL, 6); ink(b, melt(16, oval(0, -14, 60, 52), rect(0, -58, 62, 14, 7)), CORAL, 22); ink(b, oval(0, 38, 32, 9), lit(CORAL, 0.18), 6); ink(b, circle(0, 53, 8), BRASS, 5); dial(b, 0, -14, 40); shine(b, -40, 20, 9, 4); },
  ball: (b) => { for (let i = -3; i <= 3; i++) ink(b, oval(i * 19, -58 + Math.abs(i) * 5, 15, 13), hex('#f7c3cf'), 8, 4); ink(b, poly([-34, 30, 34, 30, 64, -48, -64, -48]), hex('#ee9db2'), 16); ink(b, circle(0, 20, 48), hex('#f3b3c3'), 16); dial(b, 0, 20, 38); ink(b, join(turn(oval(-13, 74, 14, 8), -20, -13, 74), turn(oval(13, 74, 14, 8), 20, 13, 74)), CORAL, 5, 3.5); b.fill(circle(0, 73, 5), '#b8453a'); },
  kitchen: (b) => { ink(b, stick(-34, 58, -44, 66, 14), BRASS, 9); ink(b, stick(34, 58, 44, 66, 14), BRASS, 9); ink(b, rect(0, 70, 8, 18, 3), BRASS, 4, 3.5); legs(b, 36, -70); ink(b, rect(0, -6, 122, 116, 34), hex('#f2d06a'), 20); dial(b, 0, -6, 46); shine(b, -46, 34, 9, 4); },
  doctor: (b) => { legs(b, 34, -68, hex('#7fc4b2')); ink(b, rect(0, -4, 112, 118, 22), hex('#f4f6f2'), 18); b.fill(both(rim(circle(0, 46, 40), 7), (_x, y) => y - 46), '#7fc4b2'); dial(b, 0, -4, 44); ink(b, rect(0, 66, 44, 20, 8), hex('#7fc4b2'), 6); ink(b, circle(44, -52, 11), hex('#c9d2d2'), 6, 3.5); },
  twin: (b) => { legs(b, 30, -66); ink(b, circle(20, -4, 56), hex('#f0a04c'), 18); ink(b, circle(-20, -4, 56), hex('#5f9fd0'), 18); dial(b, 0, -4, 42); ink(b, rect(0, 60, 26, 14, 6), BRASS, 6); },
  ship: (b) => { for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283; ink(b, stick(Math.sin(a) * 50, Math.cos(a) * 50, Math.sin(a) * 72, Math.cos(a) * 72, 6, 7), WOODY, 5, 3.5); } ink(b, circle(0, 0, 58), WOODY, 14); ink(b, rim(circle(0, 0, 50), 8), hex('#2f5d88'), 4, 2); dial(b, 0, 0, 44); },
  rain: (b) => { ink(b, oval(0, -72, 56, 10), hex('#c9e2ea'), 6); ink(b, melt(30, circle(0, -18, 50), stick(0, 10, 0, 72, 26, 2)), hex('#79b9de'), 26); dial(b, 0, -20, 40, 5, hex('#eef9fc')); shine(b, -26, 26, 9, 4, 0.8); },
  mantel: (b) => { ink(b, rect(0, -62, 142, 20, 7), WOODY, 9); ink(b, melt(14, rect(0, -28, 116, 56, 8), circle(0, 10, 55)), (x, y) => lit(hex('#a8663d'), (fbm(x / 40, y / 5, 3) - 0.5) * 0.3), 20); dial(b, 0, 2, 42); ink(b, oval(0, 72, 15, 8), BRASS, 5); },
  station: (b) => { ink(b, rect(0, 66, 14, 30, 3), hex('#4a5560'), 5); ink(b, rect(0, 80, 74, 10, 5), hex('#4a5560'), 5); ink(b, circle(0, -14, 64), hex('#4a5560'), 14); dial(b, 0, -14, 52, 12, hex('#ffffff')); shine(b, -44, 26, 8, 4); },
  night: (b) => { for (const s of [-1, 1]) ink(b, poly([s * 24, 40, s * 56, 74, s * 58, 20]), hex('#4a4a86'), 10); ink(b, circle(0, -10, 60), hex('#55559a'), 20); legs(b, 28, -72, hex('#e8b64c')); dial(b, 0, -10, 46, 7, hex('#f6efd2')); for (const [x, y] of [[-51, -32], [51, -36], [46, 26]]) b.fill(circle(x, y, 2.6), '#ffe9a0'); },
  floor: (b) => { ink(b, rect(0, -80, 86, 16, 5), WOODY, 8); ink(b, rect(0, -24, 68, 108, 8), (x, y) => lit(WOODY, (fbm(x / 5, y / 50, 3) - 0.5) * 0.3), 14); ink(b, rect(0, -26, 38, 76, 10), hex('#3c2a26'), 8, 3); ink(b, circle(0, -42, 12), BRASS, 7, 3); b.fill(stick(0, 8, 0, -30, 2), '#e0a945'); ink(b, circle(0, 48, 48), lit(WOODY, 0.12), 14); dial(b, 0, 48, 38); },
  lazy: (b) => { ink(b, melt(18, oval(0, -46, 70, 34), circle(0, -14, 54)), hex('#b79bd6'), 24); dial(b, 0, -16, 42, 9); ink(b, melt(10, poly([-46, 30, 42, 34, 26, 68]), stick(20, 56, 60, 46, 13, 6)), hex('#6f7fc6'), 12); ink(b, circle(64, 38, 10), CREAMY, 6, 3.5); ink(b, stick(-46, 32, 44, 36, 8), CREAMY, 6, 3.5); },
  grand: (b) => { ink(b, rect(0, -80, 104, 16, 5), hex('#5b3326'), 8); ink(b, rect(0, -26, 82, 104, 8), (x, y) => lit(hex('#6d3d2c'), (fbm(x / 5, y / 50, 3) - 0.5) * 0.3), 14); ink(b, rect(0, -30, 48, 72, 6), hex('#2f1f1c'), 8, 3); for (const x of [-12, 12]) ink(b, rect(x, -34, 12, 34, 5), BRASS, 5, 2.5); ink(b, melt(8, rect(0, 40, 104, 74, 10), poly([-52, 74, 0, 96, 52, 74])), hex('#6d3d2c'), 14); dial(b, 0, 40, 38); },
  tower: (b) => { ink(b, rect(0, -46, 98, 88, 5), (x, y) => lit(hex('#8f94a4'), ((Math.floor(y / 16) % 2 ? Math.abs((x + 200) % 34) : Math.abs((x + 217) % 34)) < 2.5 || Math.abs(y % 16) < 2 ? -0.28 : 0) + (noise(x / 9, y / 9) - 0.5) * 0.12), 12); ink(b, join(circle(0, -58, 14), rect(0, -73, 28, 30)), hex('#4b3a38'), 6, 3); ink(b, rect(0, 26, 112, 84, 8), hex('#a5aabb'), 12); ink(b, poly([-64, 68, 64, 68, 0, 98]), hex('#c4553f'), 14); dial(b, 0, 26, 40); },
};
const face = (eyes: (b: Brush, x: number) => void, mouth: (b: Brush) => void, cheeks = 0.35): Pic => ({ size: [84, 54], draw: (b) => { for (const s of [-1, 1]) { b.fill(oval(s * 25, -6, 8, 5), '#ee8a74', { alpha: cheeks, soft: 4 }); eyes(b, s * 15); } mouth(b); } });
const dotEye = (b: Brush, x: number): void => { b.fill(oval(x, 5, 5, 6.5), LINE); b.fill(circle(x - 1.6, 7.6, 1.8), '#ffffff'); };
/** Half a ring: a smile (`up` false) or a frown. */
const arc = (x: number, y: number, r: number, smile: boolean, w = 3.6): Shape => both(rim(circle(x, y, r), w), (_x, q) => (smile ? q - y + r * 0.2 : y - q + r * 0.2));
const SKIN = hex('#f6cfae'), HAIR = hex('#4a2b20');
function girl(b: Brush, mood: 'talk' | 'glad' | 'oh'): void {
  ink(b, melt(20, oval(0, -148, 92, 74), rect(0, -190, 170, 90, 30)), hex('#d9604c'), 26); ink(b, melt(14, rect(0, -160, 92, 110, 24), rect(0, -190, 120, 60, 10)), hex('#f3e4c0'), 16, 4); for (const s of [-1, 1]) ink(b, stick(s * 34, -88, s * 44, -118, 9), hex('#f3e4c0'), 6, 4);
  ink(b, rect(0, -78, 38, 40, 12), lit(SKIN, -0.12), 8, 4); ink(b, circle(66, 92, 34), HAIR, 16); ink(b, circle(-62, 96, 30), HAIR, 16);
  ink(b, melt(20, circle(0, 22, 92), oval(0, 40, 98, 80)), HAIR, 26); ink(b, melt(24, oval(0, -4, 74, 70), oval(0, -30, 58, 46)), SKIN, 26, 4, 0.3);
  b.fill(both(oval(0, 22, 90, 78), (x, y) => 30 - y + Math.abs(x) * -0.25 + 5 * Math.sin(x / 9)), HAIR, { soft: 1.5 }); b.fill(both(rim(circle(-6, 30, 62), 7), (_x, y) => 66 - y), '#7a4a35', { alpha: 0.7, soft: 4 });
  for (const s of [-1, 1]) { b.fill(oval(s * 44, -28, 14, 9), '#ee8a74', { alpha: 0.5, soft: 7 }); if (mood === 'glad') b.fill(arc(s * 28, -12, 12, false, 5), LINE); else { b.fill(oval(s * 28, -8, mood === 'oh' ? 9 : 8, mood === 'oh' ? 13 : 11), LINE); b.fill(circle(s * 28 - 3, -3, 3.4), '#ffffff'); } b.fill(turn(stick(s * 20, 15, s * 38, 15, 2.6), mood === 'oh' ? s * 14 : s * -6, s * 28, 15), HAIR); }
  if (mood === 'oh') ink(b, oval(0, -42, 8, 10), hex('#8c3428'), 4, 3); else if (mood === 'glad') { b.fill(both(circle(0, -34, 19), (_x, y) => y + 34), '#8c3428'); b.fill(both(oval(0, -50, 10, 6), circle(0, -34, 17)), '#e8806e'); } else b.fill(arc(0, -32, 14, true, 4.5), '#8c3428');
  ink(b, turn(rect(74, 126, 12, 40, 4), -30, 74, 126), BRASS, 5, 3);
}
const wood = (c: RGB, seed: number, sx = 90, sy = 5) => (x: number, y: number): RGB => lit(c, (fbm(x / sx, y / sy, seed) - 0.5) * 0.42);
/** Night turns to dawn behind the window: two skies laid over each other. */
function sky(dawn: boolean): Pic {
  return { size: [760, 330], sharp: 1, draw: (b) => {
    b.wash((_x, y) => (dawn ? mix(hex('#ffd9a8'), hex('#8fc3e2'), step(-150, 130, y)) : mix(hex('#34487c'), hex('#141d43'), step(-150, 150, y))));
    if (!dawn) for (let i = 0; i < 70; i++) { const x = (noise(i * 3.7, 1) - 0.5) * 900, y = (noise(i * 5.3, 2) - 0.3) * 420; b.fill(circle(x, y, 0.9 + noise(i, 3) * 1.6), '#fff4c8', { soft: 2, alpha: 0.9, box: [x - 5, y - 5, x + 5, y + 5] }); }
    if (!dawn) { b.fill(circle(-250, 78, 60), '#fff0b8', { soft: 60, alpha: 0.2 }); b.fill(without(circle(-250, 78, 34), circle(-234, 88, 32)), '#fff0b8', { soft: 2 }); } else b.fill(circle(250, -120, 120), '#fff3cf', { soft: 130, alpha: 0.9 });
    const far = dawn ? hex('#9a8fa8') : hex('#22305c'), near = dawn ? hex('#6c6284') : hex('#17213f');
    for (const [c, n, base, k] of [[far, 14, -80, 70], [near, 11, -118, 74]] as [RGB, number, number, number][]) for (let i = 0; i < n; i++) { const w = 860 / n, x = -430 + (i + 0.5) * w, h = base + noise(i * 2.1, n) * k; b.fill(join(rect(x, h - 150, w - 5, 300), poly([x - w / 2 - 2, h - 2, x + w / 2 + 2, h - 2, x, h + 26])), c); for (let q = 0; q < 3; q++) if (!dawn && noise(i * 9 + q, n) > 0.5) b.fill(rect(x - 12 + q * 12, h - 22 - q * 14, 7, 9, 1), '#f5c668', { alpha: 0.9 }); }
    // The tower that stopped.
    const t = dawn ? hex('#57506e') : hex('#101832'); b.fill(join(rect(196, -60, 62, 300), rect(196, 62, 76, 72, 3), poly([150, 96, 242, 96, 196, 152])), t); b.fill(circle(196, 62, 26), dawn ? '#f7e8c4' : '#59628a'); b.fill(join(stick(196, 62, 196, 80, 2), stick(196, 62, 184, 56, 2)), t);
  } };
}
/** The panes of the shop window, in the coordinates of the room. */
const PANES = join(rect(-186, 440, 340, 250, 6), rect(186, 440, 340, 250, 6));
export const PICS: Record<string, Pic> = {
  room: { size: [900, 1600], sharp: 0.75, draw: (b) => {
    b.wash((x, y) => { const stripe = Math.abs(((x + 900) % 60) - 30) < 14 ? 0.05 : 0; return lit(WALL, stripe + (fbm(x / 7, y / 7, 3, 2) - 0.5) * 0.08 - step(200, -700, y) * 0.18); });
    b.shade(rect(0, 432, 764, 292, 14), 26, 0.5);
    ink(b, rect(0, 440, 756, 286, 12), wood(WOODY, 3), 14, 5);
    ink(b, rect(0, 288, 800, 34, 8), wood(lit(WOODY, 0.12), 5), 12, 5); b.shade(rect(0, 262, 780, 12), 26, 0.4);
    // The beam with the ropes, the floor.
    ink(b, rect(0, 232, 1000, 30, 0), wood(hex('#6b3e28'), 7), 10, 5);
    ink(b, rect(0, -742, 1000, 180), (x, y) => lit(hex('#9b6340'), (fbm(x / 110, y / 6, 2) - 0.5) * 0.4 + (Math.abs((x + 900) % 180) < 3 ? -0.35 : 0)), 8, 5);
    ink(b, rect(0, -648, 1000, 16), hex('#6b3e28'), 5, 4);
    b.fill((x, y) => 0.86 - Math.hypot(x / 560, (y - 120) / 900), '#071a16', { soft: 0.9, alpha: 0.6 });
    b.fill((x, y) => Math.hypot(x / 420, (y - 60) / 460) - 0.6, '#ffd98a', { soft: 0.9, alpha: 0.1 });
    // The panes are holes; the sky lies behind them.
    for (let j = 0; j < b.ph; j++) for (let i = 0; i < b.pw; i++) { const x = (i + 0.5) / b.sharp - b.w / 2, y = b.h / 2 - (j + 0.5) / b.sharp; if (y > 300 && y < 620 && PANES(x, y) < 0) b.px[(j * b.pw + i) * 4 + 3] = 0; }
  } },
  'sky-night': sky(false), 'sky-dawn': sky(true),
  rope: { size: [22, 200], draw: (b) => { b.fill(rect(0, 0, 17, 204), LINE); b.fill(rect(0, 0, 10, 204), (x, y) => lit(hex('#d9b277'), Math.sin((y + x * 1.6) / 3.18) * 0.22 - x * 0.03)); } },
  grip: { size: [120, 130], draw: (b) => { for (let i = -3; i <= 3; i++) ink(b, stick(i * 9, -30, i * 12, -52, 5, 4), hex('#f2d06a'), 4, 3); ink(b, melt(10, circle(0, 26, 24), oval(0, -6, 34, 28)), (_x, y) => lit(CORAL, Math.abs(y - 12) < 4 ? 0.3 : 0), 18); ink(b, rect(0, -28, 64, 13, 6), BRASS, 6, 4); shine(b, -14, 18, 8, 4); } },
  coin: { size: [40, 40], draw: (b) => { ink(b, circle(0, 0, 15), hex('#d6853f'), 7, 3); b.fill(rim(circle(0, 0, 10), 2), '#8f4a22'); b.fill(rect(0, 0, 6, 6, 1), '#8f4a22'); shine(b, -6, 7, 4, 2); } },
  bell: { size: [80, 80], draw: (b) => { ink(b, circle(0, -26, 7), BRASS, 4, 3); ink(b, melt(8, both(circle(0, 2, 27), (_x, y) => -y - 16), rect(0, -17, 60, 9, 4)), BRASS, 14); ink(b, circle(0, 31, 5), BRASS, 3, 3); } },
  chalk: { size: [130, 78], draw: (b) => { ink(b, rect(0, 0, 118, 66, 6), wood(WOODY, 3, 40, 4), 8, 4); b.fill(rect(0, 0, 100, 48, 3), (x, y) => lit(hex('#2c4a42'), (fbm(x / 16, y / 6, 2) - 0.5) * 0.25)); } },
  shelf: { size: [170, 46], draw: (b) => { ink(b, rect(0, 6, 158, 16, 5), wood(WOODY, 4, 50, 4), 7, 4); for (const s of [-1, 1]) ink(b, poly([s * 52, -2, s * 62, -2, s * 60, -18]), BRASS, 4, 3); } },
  zzz: { size: [60, 50], draw: (b) => { for (const [x, y, k] of [[-14, -10, 7], [8, 8, 11]]) b.fill(join(stick(x - k, y + k, x + k, y + k, 2.4), stick(x + k, y + k, x - k, y - k, 2.4), stick(x - k, y - k, x + k, y - k, 2.4)), '#e9dcff'); } },
  tear: { size: [16, 24], draw: (b) => { b.fill(melt(5, circle(0, -4, 6), stick(0, 0, 0, 9, 3, 0.4)), '#8fd3f2'); b.fill(circle(-2, -3, 1.8), '#ffffff'); } },
  pulse: { size: [200, 200], sharp: 1, draw: (b) => { b.fill(circle(0, 0, 60), '#ffe2a0', { soft: 78, alpha: 0.8 }); } },
  finger: { size: [70, 90], draw: (b) => { ink(b, melt(8, stick(-8, 38, -8, -6, 9), rect(6, -18, 42, 34, 14), stick(8, 6, 8, -8, 8), stick(22, 2, 22, -8, 7)), '#fff4d9', 10, 4); ink(b, rect(6, -38, 40, 13, 5), CORAL, 5, 4); } },
  // Only the tip runs along the rim, so that the face stays free.
  hand: { size: [22, 80], draw: (b) => { b.fill(stick(0, 19, 0, 30, 7.5, 5), LINE); b.fill(stick(0, 19.5, 0, 29.5, 4.4, 2.6), '#e0523f'); } },
  medal1: { size: [70, 90], draw: (b) => medal(b, hex('#c9743a')) }, medal2: { size: [70, 90], draw: (b) => medal(b, hex('#c3ccd4')) }, medal3: { size: [70, 90], draw: (b) => medal(b, hex('#f2c33f')) }, medal0: { size: [70, 90], draw: (b) => { b.fill(circle(0, -10, 24), '#0f2b25', { alpha: 0.4 }); b.fill(rim(circle(0, -10, 24), 2.5), '#5d8577', { alpha: 0.8 }); } },
  'house-lit': { size: [104, 120], draw: (b) => house(b, 2) }, 'house-dark': { size: [104, 120], draw: (b) => house(b, 0) }, 'house-now': { size: [104, 120], draw: (b) => house(b, 1) },
  street: { size: [900, 1600], sharp: 0.6, draw: (b) => {
    b.wash((x, y) => lit(mix(hex('#3b5088'), hex('#121a3c'), step(-300, 800, y)), (fbm(x / 160, y / 60, 4) - 0.5) * 0.14));
    for (let i = 0; i < 90; i++) { const x = (noise(i * 3.1, 1) - 0.5) * 940, y = 200 + noise(i * 4.7, 2) * 600; b.fill(circle(x, y, 1 + noise(i, 3) * 1.7), '#fff4c8', { soft: 2.5, alpha: 0.85, box: [x - 6, y - 6, x + 6, y + 6] }); }
    // The tower stands over the five streets.
    b.fill(join(rect(0, 430, 150, 640), rect(0, 560, 190, 170, 6), poly([-122, 640, 122, 640, 0, 780])), '#1a2450'); b.body(join(rect(0, 430, 140, 640), rect(0, 560, 180, 160, 6)), (_x, y) => lit(hex('#2b376c'), Math.abs(((y + 800) % 30) - 15) < 1.5 ? -0.2 : 0), 24, { light: 0.4 }); b.body(poly([-112, 644, 112, 644, 0, 766]), '#6d3548', 20); b.fill(circle(0, 560, 58), '#141b3e'); b.fill(circle(0, 560, 50), '#8d97bd'); b.fill(join(stick(0, 560, 0, 596, 4), stick(0, 560, -24, 548, 4)), '#141b3e');
    for (let r = 0; r < 5; r++) { const y = 330 - r * 178; b.fill((x, q) => q - y - 46 - 16 * Math.sin(x / 120 + r * 2), (x, q) => lit(mix(hex('#26345f'), hex('#3a2f4e'), r / 4), (fbm(x / 30, q / 8, r) - 0.5) * 0.2 - 0.1), { soft: 3 }); b.fill((x, q) => Math.abs(q - y + 62 - 8 * Math.sin(x / 150 + r)) - 11, (x, q) => lit(hex('#6a6d92'), (noise(x / 11, q / 7, r) - 0.5) * 0.5), { soft: 3 }); }
    b.fill((x, y) => 0.95 - Math.hypot(x / 560, y / 900), '#070b1e', { soft: 0.8, alpha: 0.6 });
  } },
  'face-calm': face(dotEye, (b) => b.fill(arc(0, -4, 7, true, 3), LINE)),
  'face-soon': face((b, x) => { b.fill(circle(x, 5, 7.5), LINE); b.fill(circle(x - 2.4, 8, 2.8), '#ffffff'); }, (b) => b.fill(oval(0, -12, 5, 6), '#8c3428'), 0.8),
  'face-glad': face((b, x) => b.fill(arc(x, 2, 7, false, 3.8), LINE), (b) => b.fill(both(circle(0, -7, 9), (_x, y) => y + 7), '#8c3428'), 0.8),
  'face-sad': face((b, x) => { dotEye(b, x); b.fill(turn(stick(x - 6, 16, x + 6, 16, 1.8), x > 0 ? -18 : 18, x, 16), LINE); }, (b) => b.fill(arc(0, -16, 7, false, 3), LINE), 0.2),
  'face-sleep': face((b, x) => b.fill(arc(x, 7, 6, true, 3), LINE), (b) => b.fill(oval(0, -12, 3.4, 3), LINE), 0.2),
  yu: { size: [230, 400], draw: (b) => girl(b, 'talk') }, 'yu-glad': { size: [230, 400], draw: (b) => girl(b, 'glad') }, 'yu-oh': { size: [230, 400], draw: (b) => girl(b, 'oh') },
};
function medal(b: Brush, c: RGB): void { ink(b, join(poly([-16, 38, -2, 38, 4, 4, -10, 4]), poly([16, 38, 2, 38, -4, 4, 10, 4])), CORAL, 5, 3); ink(b, circle(0, -10, 22), c, 10, 4); b.fill(rim(circle(0, -10, 15), 2.4), LINE, { alpha: 0.4 }); b.fill(join(stick(0, -10, 0, 1, 2.2), stick(0, -10, 7, -14, 2.2)), LINE, { alpha: 0.7 }); shine(b, -9, 0, 5, 2.5); }
function house(b: Brush, light: number): void {
  const wall = light ? hex('#e9d2a6') : hex('#5a6288'), glass = light ? hex('#ffd45e') : hex('#28315a');
  ink(b, rect(0, -18, 78, 72, 3), wall, 12, 4); ink(b, poly([-50, 16, 50, 16, 0, 54]), light ? CORAL : hex('#4a4470'), 12, 4); ink(b, rect(0, -14, 44, 42, 8), glass, 10, 4, 0.25); if (light === 1) b.fill(circle(0, -14, 40), '#ffe9a0', { soft: 34, alpha: 0.28 });
}
for (const id of IDS) PICS['c-' + id] = { size: [170, 210], draw: (b) => CLOCK[id](b) };

export const IMAGES = FILES;
const made: Record<string, boolean> = {};
/** Makes a picture ready to be used by its name. */
export function ready(ctx: Ctx, name: string): string {
  if (FILES[name] || made[name]) return name;
  const p = PICS[name], b = new Brush(p.size[0], p.size[1], p.sharp ?? 2);
  p.draw(b); paint(ctx).write(name, b.done(), { width: p.size[0], height: p.size[1] }); made[name] = true;
  return name;
}
export function forget(ctx: Ctx, name: string): void { if (made[name]) { paint(ctx).drop(name); made[name] = false; } }
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = PICS[name].size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
