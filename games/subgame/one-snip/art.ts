// Every picture of the game, by name. A finished picture named in FILES is used as it is; every other one is painted here by the program.
// To put a finished picture in: save it as assets/<name>.png and add `<name>: '<name>.png'` to FILES. Nothing else changes.
// The look: layers of cut paper on a snowy night. Slate blue, snow white, lamp yellow, and one red. Everything that is warm is behind a window. (The red paper itself: paper.ts.)
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { box, Brush, dice, flow, mix, oval, path, poly, type Shape } from './brush';
import { HOLDS } from './rules';

export const FILES: Record<string, string> = {};

// ───────── The colours of this game ─────────
export const NIGHT = '#141f33', SLATE = '#2c4059', BLUE = '#456280', FOG = '#9db4c6', SNOW = '#eff5f7', RED = '#d3222e', LAMP = '#ffc65a', FACE = '#ffe4b8';
export const CREAM = SNOW;
export const INK = '#16233a';
export const W = 1280, H = 720;
/** Light in the windows: amber from the start; rose, mint, moon, lilac. */
export const LAMPS = [LAMP, '#ff9f8f', '#a6e8b4', '#a9d4ff', '#d6bcff'];
let light = 0;
const glowOf = (): string => LAMPS[light];

export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: SNOW, color2: '#dbe6ec', radius: 10, edge: 6, edgeColor: '#7d95a8', gloss: 0, highlight: 0, text: { size: 28, color: INK } },
  buttons: {
    primary: { color: RED, color2: '#c41c28', edgeColor: '#7c0f1a', text: { color: '#fff6ee' } },
    lamp: { color: LAMP, color2: '#f9b843', edgeColor: '#a9731d', text: { color: INK } },
    dark: { color: '#37506d', color2: '#2f4661', edgeColor: '#111b2c', text: { color: SNOW } },
  },
  panel: { color: SNOW, color2: '#dfe9ee', radius: 10, edge: 7, edgeColor: '#7d95a8', highlight: 0, shadow: { color: '#060b1488', dy: 10, blur: 20 } },
  panels: {
    say: { color: SNOW, color2: '#e2ebf0', radius: 8, highlight: 0, shadow: { color: '#060b1466', dy: 5, blur: 8 } },
    tool: { color: '#22344c', color2: '#1e2f45', radius: 10, highlight: 0, border: { color: '#5d7a95', width: 2 } },
    toolOn: { color: SNOW, color2: '#e2ebf0', radius: 10, highlight: 0, border: { color: LAMP, width: 6 } },
    dim: { color: '#0e1828dd', color2: '#0e1828dd', radius: 8, highlight: 0 },
    veil: { color: '#0b1424ee', color2: '#0b1424ee', radius: 0, highlight: 0 },
  },
  dialog: { title: { color: INK }, text: { color: SLATE } },
};

type Draw = (b: Brush) => void;
interface Pic { size: [number, number]; scale?: number; draw: Draw }
const PICS: Record<string, Pic> = {};
/** One layer of cut paper: a small hard shadow, then the shape. */
const cut = (b: Brush, s: Shape, tint: string, dy = 5, a = 0.42): void => { b.shade(s, '#050a14', dy * 0.5, dy, dy * 0.9, a).fill(s, tint); };

PICS.blank = { size: [4, 4], scale: 1, draw: () => undefined };

// ───────── The table ─────────

PICS.table = { size: [W, H], scale: 1, draw: (b) => {
  b.fill(box(0, 0, W, H), { at: [W / 2, H * 0.46], r: 800, stops: [[0, '#3d5876'], [0.55, '#2a405b'], [1, '#17253a']] });
  // Woodcut lines, as if the table were cut into the block.
  const r = dice(8);
  for (let i = 0; i < 30; i++) { const y = i * 25 + r() * 10, q: number[] = []; for (let x = -40; x <= W + 80; x += 120) q.push(x, y + Math.sin(x * 0.004 + i * 0.35) * 9 + (r() - 0.5) * 5); b.line(flow(q), 1.6 + r() * 2.6, i % 3 ? '#1b2b42' : '#5a7a99', 0.28, 1); }
  for (const [x, y] of [[236, 610], [1010, 90]]) for (let k = 1; k < 6; k++) b.line(oval(x, y, 11 * k, 5 * k, -4), 2, '#1b2b42', 0.4, 0.9);
  b.glow(170, 200, 420, glowOf() + '88', 0.34);
  b.grain(0.05, 1.3, 4);
} };
/** The pane of the window that is still empty. */
PICS.pane = { size: [340, 340], draw: (b) => {
  cut(b, box(2, 2, 336, 336, 4), SNOW, 6);
  b.fill(box(14, 14, 312, 312), { at: [170, 190], r: 240, stops: [[0, mix(glowOf(), '#ffffff', 0.45)], [0.7, glowOf()], [1, mix(glowOf(), '#8a4a10', 0.25)]] });
} };
PICS.night = { size: [W, H], scale: 1, draw: (b) => { sky(b, 640, 900); b.glow(400, 330, 520, glowOf() + '99', 0.6); snowbank(b, 640, 5); b.grain(0.05, 1.3, 4); } };
PICS.frame = { size: [540, 580], draw: (b) => {
  const o = box(0, 0, 540, 540, 6);
  cut(b, o, '#24374f', 9);
  b.fill(box(14, 14, 512, 512, 4), SNOW).shade(box(30, 30, 480, 480), '#7d95a8', 0, 0, 8, 0.7);
  b.fill(box(30, 30, 480, 480), { at: [270, 290], r: 350, stops: [[0, mix(glowOf(), '#ffffff', 0.5)], [0.7, glowOf()], [1, mix(glowOf(), '#8a4a10', 0.28)]] });
  cut(b, path('M-4 548 C60 524 130 540 200 528 C290 514 370 542 440 526 C480 518 520 530 546 540 L546 580 L-4 580 Z'), SNOW, 4);
} };

function sky(b: Brush, ground: number, moonX: number): void {
  b.fill(box(0, 0, W, H), { from: [0, 0], to: [0, ground], stops: [[0, '#101a2e'], [0.6, '#24395a'], [1, '#45648a']] });
  // The moon is a hole in the paper.
  b.glow(moonX, 110, 190, '#dcecf699', 0.5).fill(path(`M${moonX + 8} 71 C${moonX - 50} 62 ${moonX - 58} 150 ${moonX + 2} 150 C${moonX + 22} 150 ${moonX + 34} 140 ${moonX + 39} 126 C${moonX - 8} 142 ${moonX - 24} 92 ${moonX + 8} 71 Z`), SNOW);
  const r = dice(5);
  for (let i = 0; i < 70; i++) b.fill(oval(r() * W, r() * ground * 0.8, 1 + r() * 1.8), SNOW, 0.35 + r() * 0.5);
  // Hills far off.
  cut(b, path(`M0 ${ground - 90} C160 ${ground - 170} 300 ${ground - 60} 460 ${ground - 110} C640 ${ground - 170} 760 ${ground - 70} 930 ${ground - 120} C1080 ${ground - 160} 1180 ${ground - 90} 1280 ${ground - 120} L1280 720 L0 720 Z`), '#2d4668', 6);
  for (let i = 0; i < 26; i++) { const x = r() * W, y = ground - 60 - r() * 30, k = 14 + r() * 16; b.fill(poly([x - k * 0.6, y + k, x, y - k * 1.5, x + k * 0.6, y + k]), '#24395a'); }
}
function snowbank(b: Brush, y: number, seed: number): void {
  const r = dice(seed), q: number[] = [];
  for (let x = -60; x <= W + 60; x += 140) q.push(x, y + (r() - 0.5) * 22);
  const top = flow(q)[0].p, s = poly([...top, W + 60, H + 10, -60, H + 10]);
  cut(b, s, '#dbe7ee', 7);
  b.line(flow(q), 4, '#ffffff');
}

// ───────── The street: twelve houses ─────────

const WALL = ['#8c3a3f', '#38536f', '#4c6d86', '#2f5a62', '#5b7590', '#33435a', '#7b3b45', '#44607f', '#584a6e', '#2f4f6d', '#3f6b78', '#93434a'];
/** Where the three windows of a house are, from its middle, up counted positive. */
export const WINDOWS: [number, number][] = [[-70, 62], [70, 62], [-70, -86]];
const SIGN: Draw[] = [
  (b) => { b.fill(path('M12 44 C12 22 26 14 40 14 C54 14 68 22 68 44 Z'), LAMP); for (const x of [28, 40, 52]) b.line(poly([x - 4, 36, x + 4, 24], false), 4, '#a9731d'); },
  (b) => { b.fill(path('M12 34 L68 34 C66 52 54 58 40 58 C26 58 14 52 12 34 Z'), LAMP).line(poly([30, 10, 40, 32], false), 4, LAMP).line(poly([44, 8, 50, 32], false), 4, LAMP); },
  (b) => { b.fill(oval(28, 50, 10, 8), LAMP).fill(oval(56, 44, 10, 8), LAMP).line(poly([36, 50, 36, 16, 64, 10, 64, 44], false), 4.5, LAMP); },
  (b) => { b.line(poly([18, 58, 62, 10], false), 5, LAMP).fill(oval(24, 22, 9), LAMP).line(flow([60, 14, 40, 30, 54, 44, 34, 58]), 3, SNOW); },
  (b) => { b.fill(box(32, 10, 16, 48, 3), LAMP).fill(box(16, 26, 48, 16, 3), LAMP); },
  (b) => { b.line(oval(40, 22, 11), 6, LAMP).line(poly([40, 33, 40, 60, 52, 60, 40, 60, 40, 50, 50, 50], false), 6, LAMP); },
  (b) => { b.fill(path('M12 32 L68 32 L58 58 L22 58 Z'), LAMP); for (const x of [24, 36, 48]) b.line(flow([x, 28, x + 5, 20, x, 12]), 3.4, SNOW); },
  (b) => { for (const x of [26, 54]) b.fill(oval(x, 20, 9), LAMP).fill(path(`M${x - 13} 56 C${x - 13} 34 ${x + 13} 34 ${x + 13} 56 Z`), LAMP); },
  (b) => { b.fill(oval(40, 34, 21, 18), LAMP).fill(box(30, 11, 20, 6, 2), LAMP).fill(box(30, 51, 20, 6, 2), LAMP); for (const x of [32, 40, 48]) b.line(poly([x, 19, x, 49], false), 2, '#a9731d'); },
  (b) => { b.fill(path('M8 16 C20 12 32 14 38 20 L38 56 C32 50 20 48 8 52 Z'), LAMP).fill(path('M72 16 C60 12 48 14 42 20 L42 56 C48 50 60 48 72 52 Z'), LAMP); },
  (b) => { b.fill(path('M10 42 L70 42 L58 58 L22 58 Z'), LAMP).fill(path('M40 8 L40 38 L16 38 Z'), LAMP).fill(path('M45 14 L45 38 L64 38 Z'), LAMP); },
  (b) => { b.fill(path('M40 60 C10 40 10 14 26 14 C36 14 40 24 40 24 C40 24 44 14 54 14 C70 14 70 40 40 60 Z'), LAMP); },
];
function house(b: Brush, i: number): void {
  const w = 296, top = 116, c = WALL[i], dark = mix(c, '#0c1424', 0.45), k = i % 4;
  cut(b, box(18, top, w - 36, 384, 0), c, 8);
  // Cut lines of boards or bricks.
  const r = dice(i + 40);
  if (k % 2) for (let y = top + 14; y < 490; y += 17) b.line(poly([18, y, w - 18, y], false), 2, dark, 0.42); else for (let j = 0; j < 34; j++) { const x = 26 + r() * 230, y = top + 12 + r() * 350; b.line(poly([x, y, x + 18, y], false), 3, dark, 0.45); }
  // Roofs, each with its load of snow.
  const roof: Shape[] = [path('M0 124 L148 14 L296 124 Z'), path('M2 122 L44 34 L252 34 L294 122 Z'), path('M4 122 L4 72 L44 72 L44 44 L96 44 L96 18 L200 18 L200 44 L252 44 L252 72 L292 72 L292 122 Z'), path('M0 122 C40 112 84 60 148 10 C212 60 256 112 296 122 Z')];
  const snow: string[] = ['M-2 126 L148 8 L298 126 C284 134 274 122 262 118 C250 122 246 108 232 104 C214 104 206 84 190 80 C172 78 164 58 148 52 C132 58 122 78 106 80 C90 84 84 104 66 104 C50 108 46 122 34 118 C22 122 12 134 -2 126 Z', 'M36 44 C36 26 50 24 60 26 L238 26 C254 24 260 34 258 46 C246 58 236 44 222 50 C206 60 196 44 180 50 C160 60 146 46 130 50 C112 60 98 46 82 50 C66 60 50 52 36 44 Z', 'M90 26 C90 12 104 10 116 12 L184 12 C200 10 206 16 206 26 C194 36 184 26 170 30 C152 38 136 26 120 32 C106 36 96 34 90 26 Z M-2 80 C-2 64 10 64 22 66 L44 66 L44 80 C30 90 14 90 -2 80 Z M252 66 L280 66 C296 64 298 72 298 80 C284 92 266 88 252 80 Z M40 52 C40 38 52 38 62 38 L96 38 L96 52 C76 62 56 60 40 52 Z M200 38 L240 38 C254 38 256 44 256 52 C240 62 220 60 200 52 Z', 'M-2 126 C40 112 84 56 148 4 C212 56 256 112 298 126 C276 130 262 112 244 110 C226 100 214 82 198 80 C180 72 166 54 148 50 C130 54 116 72 98 80 C82 82 70 100 52 110 C34 112 20 130 -2 126 Z'];
  if (i % 3 !== 1) { cut(b, box(214, 6, 34, 78, 2), dark, 5); b.fill(path('M210 12 C214 0 246 0 252 10 L252 16 L210 16 Z'), SNOW); }
  cut(b, roof[k], dark, 6);
  cut(b, path(snow[k]), SNOW, 4, 0.3);
  // Sills with snow under every window.
  for (const [x, y] of WINDOWS) { const u = 148 + x, v = 266 - y; b.fill(box(u - 62, v - 62, 124, 124, 3), dark).fill(path(`M${u - 68} ${v + 66} C${u - 40} ${v + 52} ${u + 10} ${v + 58} ${u + 34} ${v + 54} C${u + 52} ${v + 52} ${u + 66} ${v + 58} ${u + 68} ${v + 66} L${u + 68} ${v + 74} L${u - 68} ${v + 74} Z`), SNOW); }
  // The door and the sign over it.
  cut(b, path('M172 500 L172 352 C172 330 264 330 264 352 L264 500 Z'), i === 0 || i === 6 || i === 11 ? '#23334a' : '#8f2a33', 4);
  b.line(path('M184 500 L184 418 L252 418 L252 500'), 3, '#0c1424', 0.4).fill(oval(248, 446, 4.5), LAMP);
  b.at(178, 346, () => SIGN[i](b), 0, 1);
}
WALL.forEach((_c, i) => { PICS['house' + i] = { size: [296, 500], scale: 1.4, draw: (b) => { house(b, i); b.grain(0.05, 1.4, i + 3); } }; });
PICS.street = { size: [W, H], scale: 1, draw: (b) => { sky(b, 640, 1010); snowbank(b, 606, 6); b.grain(0.04, 1.3, 4); } };
/** The snow in front of the houses. */
PICS.bank = { size: [W, 150], scale: 1, draw: (b) => { const q: number[] = [], r = dice(77); for (let x = -60; x <= W + 60; x += 130) q.push(x, 20 + r() * 16); b.shade(poly([...flow(q)[0].p, W + 60, 170, -60, 170]), '#0b1424', 0, -4, 8, 0.4).fill(poly([...flow(q)[0].p, W + 60, 170, -60, 170]), { from: [0, 0], to: [0, 150], stops: [[0, '#f6fafb'], [1, '#b9ccd9']] }); } };
/** A small window: dark and waiting, lit. `lit` is only the light; the pattern lies over it. */
PICS.paneDark = { size: [112, 112], draw: (b) => { b.fill(box(0, 0, 112, 112, 2), SNOW).fill(box(7, 7, 98, 98), { from: [0, 0], to: [90, 112], stops: [[0, '#1a2a42'], [1, '#2e4766']] }).line(poly([20, 40, 44, 14], false), 4, '#5d7a95', 0.7).line(poly([22, 58, 60, 16], false), 4, '#5d7a95', 0.5); } };
PICS.paneShut = { size: [112, 112], draw: (b) => { b.fill(box(0, 0, 112, 112, 2), '#8ea4b5'); for (const x of [6, 58]) { b.fill(box(x, 6, 48, 100), '#4d667e'); for (let y = 14; y < 100; y += 14) b.line(poly([x + 6, y, x + 42, y], false), 5, '#354c64'); } } };
PICS.paneLit = { size: [112, 112], draw: (b) => { b.fill(box(0, 0, 112, 112, 2), SNOW).fill(box(7, 7, 98, 98), { at: [56, 62], r: 74, stops: [[0, mix(glowOf(), '#ffffff', 0.5)], [1, glowOf()]] }); } };
PICS.halo = { size: [230, 230], scale: 0.6, draw: (b) => { b.glow(115, 115, 115, glowOf(), 0.62); } };
PICS.ring = { size: [132, 132], draw: (b) => { b.line(box(6, 6, 120, 120, 6), 8, LAMP).line(box(6, 6, 120, 120, 6), 2, '#ffffff'); } };

// ───────── The people behind the windows: dark paper, faces in the light ─────────

const DARK = '#1b2b44';
type Mood = 0 | 1;
function face(b: Brush, x: number, y: number, r: number, glad: Mood, o: { glasses?: boolean; brow?: string; tilt?: number } = {}): void {
  b.at(x, y, () => {
    cut(b, oval(0, 0, r * 0.92, r), FACE, 4, 0.3);
    b.fill(oval(-r * 0.52, r * 0.3, r * 0.2, r * 0.15), RED, 0.32).fill(oval(r * 0.52, r * 0.3, r * 0.2, r * 0.15), RED, 0.32);
    for (const s of [-1, 1]) {
      if (glad) b.line(flow([s * r * 0.36 - r * 0.15, r * 0.04, s * r * 0.36, -r * 0.1, s * r * 0.36 + r * 0.15, r * 0.04]), r * 0.09, DARK); else b.fill(oval(s * r * 0.34, 0, r * 0.085, r * 0.12), DARK);
      if (o.brow) b.line(flow([s * r * 0.2, -r * 0.27, s * r * 0.38, -r * 0.35, s * r * 0.56, -r * 0.25]), r * 0.1, o.brow);
      if (o.glasses) b.line(oval(s * r * 0.35, r * 0.01, r * 0.27), r * 0.06, RED);
    }
    if (o.glasses) b.line(poly([-r * 0.08, 0, r * 0.08, 0], false), r * 0.06, RED);
    b.line(flow([-r * 0.06, r * 0.2, r * 0.05, r * 0.27, r * 0.08, r * 0.17]), r * 0.05, '#c98a5b');
    if (glad) b.fill(path(`M${-r * 0.26} ${r * 0.42} C${-r * 0.1} ${r * 0.5} ${r * 0.1} ${r * 0.5} ${r * 0.26} ${r * 0.42} C${r * 0.2} ${r * 0.74} ${-r * 0.2} ${r * 0.74} ${-r * 0.26} ${r * 0.42} Z`), DARK); else b.line(flow([-r * 0.17, r * 0.46, 0, r * 0.52, r * 0.17, r * 0.46]), r * 0.07, DARK);
  }, o.tilt ?? 0);
}
const body = (b: Brush, c: string, x = 100, w = 78): void => cut(b, path(`M${x - w} 206 C${x - w} 150 ${x - w * 0.55} 138 ${x} 138 C${x + w * 0.55} 138 ${x + w} 150 ${x + w} 206 Z`), c, 4);
const PEOPLE: ((b: Brush, g: Mood) => void)[] = [
  // The baker.
  (b, g) => { body(b, SNOW); b.fill(oval(88, 172, 4), DARK).fill(oval(88, 190, 4), DARK); face(b, 100, 98, 40, g); b.fill(path('M100 116 C84 108 70 114 62 126 C78 130 92 128 100 120 C108 128 122 130 138 126 C130 114 116 108 100 116 Z'), DARK); cut(b, path('M62 72 L62 50 C38 44 44 12 72 18 C80 0 122 0 130 18 C158 12 162 44 138 50 L138 72 C114 64 86 64 62 72 Z'), SNOW, 4); b.line(path('M62 66 C86 58 114 58 138 66'), 4, FOG); },
  // Grandfather Zhao.
  (b, g) => { body(b, '#8f2a33'); b.line(poly([100, 142, 100, 206], false), 4, LAMP); face(b, 100, 86, 42, g, { brow: SNOW }); cut(b, path('M62 98 C64 150 84 178 100 182 C118 178 136 150 138 98 C130 112 118 108 100 108 C82 108 70 112 62 98 Z'), SNOW, 3, 0.25); if (g) b.fill(path('M88 122 C96 126 104 126 112 122 C108 136 92 136 88 122 Z'), DARK); else b.line(flow([90, 124, 100, 127, 110, 124]), 3, DARK); cut(b, path('M58 74 C54 24 146 24 142 74 C124 56 76 56 58 74 Z'), DARK, 3); b.fill(oval(100, 34, 7), RED); },
  // The child upstairs with the piano.
  (b, g) => { body(b, LAMP); cut(b, path('M48 98 C36 30 164 30 152 98 L150 120 L50 120 Z'), DARK, 4); face(b, 100, 94, 41, g); b.fill(path('M58 84 C62 44 138 44 142 84 C128 66 112 62 98 72 C86 62 70 68 58 84 Z'), DARK); for (const x of [40, 160]) { for (let i = 0; i < 4; i++) b.fill(oval(x + (x < 100 ? -1 : 1) * i, 116 + i * 17, 11, 10), DARK); b.fill(oval(x, 184, 9, 11), RED); } },
  // The tailor.
  (b, g) => { body(b, '#2f5a62'); cut(b, oval(100, 34, 23), DARK, 3); b.line(poly([74, 24, 132, 44], false), 4, SNOW).fill(oval(134, 45, 5), RED); cut(b, path('M54 94 C48 34 152 34 146 94 Z'), DARK, 3); face(b, 100, 94, 40, g, { glasses: true }); b.fill(path('M60 84 C64 50 92 50 100 60 C108 50 136 50 140 84 C124 72 112 68 100 60 C88 68 76 72 60 84 Z'), DARK); b.line(flow([66, 146, 78, 176, 72, 206]), 11, LAMP).line(flow([134, 146, 122, 176, 128, 206]), 11, LAMP); for (let i = 0; i < 4; i++) b.line(poly([70, 158 + i * 13, 77, 158 + i * 13], false), 2.4, DARK).line(poly([123, 158 + i * 13, 130, 158 + i * 13], false), 2.4, DARK); },
  // The doctor.
  (b, g) => { body(b, SNOW); b.fill(poly([86, 140, 100, 168, 114, 140]), BLUE); face(b, 100, 92, 42, g, { brow: DARK }); cut(b, path('M56 88 C48 30 88 28 104 38 C136 26 154 48 144 90 C140 70 130 62 112 64 C92 68 68 62 56 88 Z'), DARK, 3); b.line(flow([72, 144, 74, 172, 96, 182, 116, 172, 128, 144]), 5, DARK).fill(oval(96, 188, 9), RED); },
  // The empty house: a chair, and later the people who came.
  (b, g) => {
    if (!g) { b.line(poly([70, 206, 70, 92, 124, 92, 124, 206], false), 11, DARK).line(poly([60, 150, 134, 150], false), 13, DARK).line(poly([70, 112, 124, 112], false), 7, DARK); b.fill(path('M124 150 L152 150 L152 206 L143 206 L143 160 L124 160 Z'), DARK); return; }
    body(b, '#8f2a33', 78, 62); cut(b, path('M34 96 C28 36 128 36 122 96 L120 128 L36 128 Z'), DARK, 3); face(b, 78, 92, 36, 1); b.fill(path('M42 84 C46 46 110 46 114 84 C98 62 60 62 42 84 Z'), DARK);
    body(b, BLUE, 150, 38); face(b, 150, 140, 25, 1); cut(b, path('M124 134 C122 106 178 106 176 134 C160 122 140 122 124 134 Z'), RED, 2); b.fill(oval(150, 108, 7), SNOW);
  },
  // The noodle cook.
  (b, g) => { body(b, BLUE); face(b, 100, 94, 43, g, { brow: DARK }); cut(b, path('M54 82 C54 34 146 34 146 82 Z'), DARK, 2); cut(b, box(52, 66, 96, 19, 5), RED, 3); b.fill(path('M148 70 L172 60 L168 78 Z M148 78 L170 88 L156 92 Z'), RED); b.line(flow([82, 128, 100, 133, 118, 128]), 3, DARK, 0.4); },
  // The two old sisters.
  (b, g) => { for (const [x, c, t] of [[60, '#584a6e', -7], [142, '#8f2a33', 8]] as [number, string, number][]) { body(b, c, x, 50); cut(b, oval(x + t, 48, 17), FOG, 2); cut(b, path(`M${x - 40} 104 C${x - 44} 44 ${x + 44} 44 ${x + 40} 104 Z`), FOG, 2); face(b, x, 104, 33, g, { tilt: t, glasses: x < 100 }); b.fill(path(`M${x - 32} 94 C${x - 28} 66 ${x + 28} 66 ${x + 32} 94 C${x + 14} 78 ${x - 14} 78 ${x - 32} 94 Z`), FOG); } },
  // The lamp maker.
  (b, g) => { body(b, '#33435a'); face(b, 90, 92, 41, g); cut(b, path('M50 100 C52 152 74 164 90 164 C108 164 128 152 130 100 C122 116 108 112 90 112 C72 112 58 116 50 100 Z'), DARK, 2); if (g) b.fill(path('M78 126 C86 130 94 130 102 126 C98 140 82 140 78 126 Z'), FACE); else b.line(flow([80, 128, 90, 131, 100, 128]), 3.4, FACE); cut(b, path('M46 78 C42 32 138 32 134 78 C116 66 64 66 46 78 Z'), RED, 3); b.glow(162, 142, 44, LAMP, 0.9); cut(b, box(147, 122, 30, 40, 8), LAMP, 2); b.fill(box(150, 116, 24, 7, 2), DARK).fill(box(150, 160, 24, 7, 2), DARK); },
  // The librarian.
  (b, g) => { cut(b, path('M44 92 C34 28 166 28 156 92 L166 166 L34 166 Z'), DARK, 4); body(b, '#2f5a62'); face(b, 100, 92, 40, g, { glasses: true }); b.fill(path('M58 86 C58 44 142 44 142 86 C138 66 122 58 84 60 C74 64 64 70 58 86 Z'), DARK); cut(b, path('M56 206 L56 168 C76 162 92 164 100 172 C108 164 124 162 144 168 L144 206 Z'), RED, 3); b.line(poly([100, 172, 100, 206], false), 3, '#7c0f1a'); },
  // The ferryman.
  (b, g) => { body(b, DARK); face(b, 100, 96, 42, g); b.fill(path('M100 116 C80 106 60 118 56 132 C74 138 92 132 100 122 C108 132 126 138 144 132 C140 118 120 106 100 116 Z'), FOG); cut(b, path('M52 80 L48 50 C60 28 140 28 152 50 L148 80 C120 68 80 68 52 80 Z'), SLATE, 3); b.fill(path('M52 80 C80 66 120 66 148 80 L154 90 C120 76 80 76 46 90 Z'), DARK).fill(oval(100, 54, 9), LAMP); cut(b, path('M56 146 C80 160 120 160 144 146 L146 164 C120 178 80 178 54 164 Z'), RED, 3); },
  // You.
  (b, g) => { cut(b, path('M40 116 C28 26 172 26 160 116 C160 150 130 158 100 158 C70 158 40 150 40 116 Z'), RED, 4); body(b, RED); face(b, 100, 98, 40, g); b.fill(path('M64 82 C72 54 118 54 136 82 C118 72 104 70 92 76 C80 72 72 76 64 82 Z'), DARK); cut(b, path('M54 142 C80 158 120 158 146 142 L150 164 C120 180 80 180 50 164 Z'), SNOW, 3); b.fill(oval(100, 30, 13), SNOW); },
];
export const PERSONS = PEOPLE.length;
for (let i = 0; i < PERSONS; i++) for (const g of [0, 1] as Mood[]) PICS[(g ? 'glad' : 'who') + i] = { size: [200, 200], scale: 1.8, draw: (b) => {
  b.fill(box(0, 0, 200, 200, 4), SNOW).inside(box(8, 8, 184, 184), () => { b.fill(box(0, 0, 200, 200), { at: [100, 110], r: 140, stops: [[0, mix(glowOf(), '#ffffff', 0.35)], [1, glowOf()]] }); PEOPLE[i](b, g); });
} };

// ───────── Tools ─────────

PICS.scissors = { size: [120, 120], draw: (b) => scissors(b, 15) };
PICS.scissorsShut = { size: [120, 120], draw: (b) => scissors(b, 3) };
/** They point to the upper left. */
function scissors(b: Brush, open: number): void {
  b.at(62, 62, () => {
    for (const s of [-1, 1]) b.at(0, 0, () => {
      const blade = path('M-6 8 L-7 -44 L-1 -58 L7 6 Z');
      b.shade(blade, '#050a14', 3, 6, 4, 0.5).fill(blade, s < 0 ? '#c4d3dd' : SNOW).line(poly([-1, -54, 3, 0], false), 2, '#8ba0b1');
      b.shade(oval(-s * 15, 38, 14, 18), '#050a14', 3, 6, 4, 0.4).line(oval(-s * 15, 38, 12, 16, s * 10), 9, RED).line(poly([0, 4, -s * 9, 24], false), 9, RED);
    }, s * open);
    b.fill(oval(0, 3, 6), DARK).fill(oval(0, 3, 2.6), LAMP);
  }, -45);
}
const chip = (b: Brush, s: Shape, c: string): void => { b.shade(s, '#050a14', 2, 4, 3, 0.4).fill(s, c); };
for (let i = 0; i < 6; i++) PICS['kind' + i] = { size: [96, 84], draw: (b) => { const h = HOLDS[i][0], w = Math.max(...h.map((q) => q[0])) + 1, k = i === 0 ? 34 : 28, t = Math.max(...h.map((q) => q[1])) + 1; for (const [x, y] of h) b.fill(box(48 - w * k / 2 + x * k, 42 - t * k / 2 + y * k, k, k), RED); for (const [x, y] of h) b.line(box(48 - w * k / 2 + x * k, 42 - t * k / 2 + y * k, k, k), 2, '#ffffff', 0.55); } };
PICS.grip = { size: [76, 76], draw: (b) => { chip(b, oval(38, 36, 31), LAMP); b.line(oval(38, 36, 31), 5, '#ffffff'); } };
PICS.gripOpen = { size: [76, 76], draw: (b) => { chip(b, oval(38, 36, 31), SNOW); b.line(oval(38, 36, 31), 5, FOG); } };
PICS.arrowIn = { size: [40, 40], draw: (b) => { b.line(flow([4, 26, 12, 12, 28, 12]), 6, INK).fill(poly([24, 2, 39, 13, 24, 24]), INK); } };
PICS.arrowOut = { size: [40, 40], draw: (b) => { b.line(flow([36, 26, 28, 12, 12, 12]), 6, INK).fill(poly([16, 2, 1, 13, 16, 24]), INK); } };
PICS.dotFull = { size: [44, 44], draw: (b) => { b.glow(22, 22, 21, '#fff2c0', 1); b.fill(oval(22, 22, 11), LAMP).fill(oval(22, 22, 6), '#ffffff'); } };
PICS.dotHalf = { size: [44, 44], draw: (b) => { b.line(oval(22, 22, 9), 3.4, SNOW, 0.75); } };
PICS.pick = { size: [92, 92], draw: (b) => { b.line(oval(46, 46, 40), 6, SNOW); } };
PICS.finger = { size: [96, 110], draw: (b) => { const f = path('M34 104 C18 84 6 66 10 58 C16 52 26 60 32 68 L32 16 C32 4 50 4 50 16 L50 46 C54 40 66 42 66 50 C70 44 80 46 80 54 C86 50 92 56 90 64 C92 84 86 96 80 104 Z'); b.shade(f, '#050a14', 3, 6, 5, 0.5).fill(f, SNOW).line(f, 4, INK); } };
const icon = (name: string, draw: Draw): void => { PICS[name] = { size: [64, 64], draw: draw }; };
icon('menu', (b) => { for (const y of [18, 32, 46]) b.line(poly([14, y, 50, y], false), 7, INK); });
icon('back', (b) => { b.line(poly([38, 12, 18, 32, 38, 52], false), 8, INK); });
icon('forth', (b) => { b.line(poly([26, 12, 46, 32, 26, 52], false), 8, INK); });
icon('undo', (b) => { b.line(path('M16 24 L38 24 C56 24 56 52 36 52 L24 52'), 7, INK).fill(poly([22, 8, 22, 40, 4, 24]), INK); });
icon('turn', (b) => { b.line(path('M50 34 C50 58 14 58 14 34 C14 16 30 12 40 16'), 7, INK).fill(poly([36, 2, 56, 18, 34, 30]), INK); });
icon('flip', (b) => { b.fill(poly([26, 12, 26, 52, 6, 52]), INK).line(poly([38, 14, 38, 50, 57, 50], true), 5, INK); for (let y = 6; y < 60; y += 13) b.line(poly([32, y, 32, y + 5], false), 3.4, RED); });
icon('light', (b) => { b.line(box(12, 10, 40, 44, 2), 6, INK).line(poly([32, 12, 32, 52], false), 5, INK).line(poly([14, 32, 50, 32], false), 5, INK).fill(oval(32, 32, 9), LAMP); });
icon('draft', (b) => { b.fill(box(8, 6, 34, 42, 3), FOG).line(box(8, 6, 34, 42, 3), 4, INK).fill(box(22, 16, 34, 42, 3), SNOW).line(box(22, 16, 34, 42, 3), 4, INK); });
icon('lens', (b) => { b.line(oval(27, 27, 17), 7, INK).line(poly([40, 40, 56, 56], false), 9, INK); });
icon('photo', (b) => { b.fill(box(6, 18, 52, 36, 5), INK).fill(box(22, 10, 20, 12, 3), INK).fill(oval(32, 36, 12), SNOW).fill(oval(32, 36, 6), INK); });
icon('bin', (b) => { b.fill(path('M14 20 L50 20 L46 58 L18 58 Z'), INK).line(poly([10, 14, 54, 14], false), 6, INK).line(poly([26, 8, 38, 8], false), 6, INK); });
icon('curve', (b) => { b.line(flow([8, 50, 20, 20, 32, 36, 44, 46, 56, 12]), 6, RED); });
icon('cells', (b) => { for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) b.fill(box(8 + i * 17, 8 + j * 17, 14, 14), (i + j) % 2 ? FOG : INK); });
/** Coloured scraps: what one gets for a window. */
const SCRAP = path('M14 12 L50 8 L56 44 L36 38 L30 54 L10 46 Z');
icon('scrap', (b) => { chip(b, SCRAP, RED); b.fill(path('M14 12 L50 8 L36 38 Z'), '#f06a62'); });
icon('noscrap', (b) => { b.line(SCRAP, 3, FOG, 0.6); });
PICS.pip = { size: [36, 36], draw: (b) => b.at(18, 18, () => b.at(-60, -60, () => scissors(b, 14)), 45, 0.3) };
PICS.pipOff = { size: [36, 36], draw: (b) => { b.line(poly([10, 18, 26, 18], false), 4, '#5d7a95'); } };
const PENCILS = ['#2f8fe0', '#16a06a', '#8f46a8'];
PENCILS.forEach((c, i) => {
  icon('pencil' + i, (b) => { b.at(32, 32, () => { b.fill(box(-7, -28, 14, 40, 2), c).fill(poly([-7, 12, 7, 12, 0, 27]), FACE).fill(poly([-3, 21, 3, 21, 0, 28]), c); }, 40); });
  PICS['tint' + i] = { size: [48, 48], scale: 1.4, draw: (b) => { b.inside(box(3, 3, 42, 42, 6), () => { b.fill(box(0, 0, 48, 48), c, 0.42); for (let k = -48; k < 48; k += 9) b.line(poly([k, 48, k + 48, 0], false), 4, c, 0.8, 0.8); }); } };
});
icon('rubber', (b) => { b.at(32, 34, () => { b.fill(box(-22, -12, 44, 24, 5), SNOW).line(box(-22, -12, 44, 24, 5), 4, INK).fill(box(-22, -12, 18, 24, 5), RED); }, -25); });
for (let i = 1; i < 5; i++) PICS['lamp' + i] = { size: [120, 120], draw: (b) => { b.glow(60, 66, 58, LAMPS[i], 0.9); b.line(poly([60, 0, 60, 24], false), 4, FOG); chip(b, path('M44 24 L76 24 L92 60 C92 92 28 92 28 60 Z'), LAMPS[i]); b.fill(path('M44 24 L76 24 L82 38 L38 38 Z'), SLATE).fill(oval(52, 64, 9, 14), '#ffffff', 0.6); } };

// ───────── Cover and title ─────────

/** A round paper cut, made from one eighth: the shape every child knows. */
export function rosette(b: Brush, x: number, y: number, r: number, c: string, hole: string): void {
  const rim: number[] = [];
  for (let i = 0; i < 96; i++) { const a = i / 96 * Math.PI * 2, q = r * (i % 6 < 3 ? 1 : 0.93); rim.push(x + Math.cos(a) * q, y + Math.sin(a) * q); }
  b.shade(poly(rim), '#3a1206', 5, 9, 9, 0.5).fill(poly(rim), c);
  for (let i = 0; i < 8; i++) b.at(x, y, () => {
    const k = r / 200;
    b.fill(path(`M0 ${-178 * k} C${26 * k} ${-160 * k} ${22 * k} ${-132 * k} 0 ${-116 * k} C${-22 * k} ${-132 * k} ${-26 * k} ${-160 * k} 0 ${-178 * k} Z`), hole);
    for (const s of [-1, 1]) b.fill(path(`M${s * 40 * k} ${-168 * k} L${s * 64 * k} ${-156 * k} L${s * 38 * k} ${-128 * k} Z`), hole).fill(path(`M${s * 12 * k} ${-100 * k} C${s * 34 * k} ${-96 * k} ${s * 36 * k} ${-76 * k} ${s * 28 * k} ${-62 * k} C${s * 16 * k} ${-70 * k} ${s * 8 * k} ${-82 * k} ${s * 12 * k} ${-100 * k} Z`), hole);
    b.fill(poly([0, -56 * k, 9 * k, -38 * k, 0, -20 * k, -9 * k, -38 * k]), hole);
  }, i * 45);
}
function scene(b: Brush, w: number, h: number, x: number, y: number, s: number): void {
  const o = 250 * s, g = mix(LAMP, '#ffffff', 0.4);
  b.glow(x, y, o * 2, LAMP + '99', 0.6);
  cut(b, box(x - o - 26 * s, y - o - 26 * s, 2 * o + 52 * s, 2 * o + 52 * s, 6), '#21334c', 10);
  b.fill(box(x - o - 12 * s, y - o - 12 * s, 2 * o + 24 * s, 2 * o + 24 * s, 4), SNOW).fill(box(x - o, y - o, 2 * o, 2 * o), { at: [x, y], r: o * 1.4, stops: [[0, g], [0.75, LAMP], [1, '#e79a34']] });
  rosette(b, x, y, o * 0.88, RED, g);
  cut(b, path(`M${x - o - 50 * s} ${y + o + 34 * s} C${x - o * 0.5} ${y + o - 6 * s} ${x - 40 * s} ${y + o + 24 * s} ${x + 60 * s} ${y + o + 2 * s} C${x + o * 0.6} ${y + o - 8 * s} ${x + o} ${y + o + 10 * s} ${x + o + 52 * s} ${y + o + 34 * s} L${x + o + 52 * s} ${y + o + 60 * s} L${x - o - 50 * s} ${y + o + 60 * s} Z`), SNOW, 5);
  b.at(x + o * 0.86, y + o * 0.66, () => b.at(-60, -60, () => scissors(b, 17)), 0, 2.1 * s);
  const r = dice(3);
  for (let i = 0; i < 60; i++) b.fill(oval(r() * w, r() * h, 2 + r() * 3.4), SNOW, 0.5 + r() * 0.5);
}
PICS.title = { size: [W, H], scale: 1.2, draw: (b) => {
  sky(b, 640, -400);
  scene(b, W, H, 372, 352, 1.02);
  b.grain(0.04, 1.3, 4);
} };
PICS.cover = { size: [630, 500], draw: (b) => {
  b.fill(box(0, 0, 630, 500), { from: [0, 0], to: [0, 500], stops: [[0, '#101a2e'], [1, '#45648a']] });
  scene(b, 630, 500, 315, 244, 0.82); b.grain(0.04, 1.3, 4);
} };
PICS.flake = { size: [14, 14], draw: (b) => { b.fill(oval(7, 7, 6), SNOW); } };

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export const drawn = (name: string): Brush => { const p = PICS[name], b = new Brush(p.size[0], p.size[1], p.scale ?? 2); p.draw(b); return b; };

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).pixels(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of a large picture back. */
export function forget(ctx: Ctx, name: string): void { if (ready.delete(name)) paint(ctx).drop(name); }
/** Which lamp hangs behind the windows; what it shines on is painted anew. */
export function lampOn(ctx: Ctx, i: number): void {
  if (i === light) return;
  light = i;
  for (const n of [...ready]) if (/^(who|glad|pane|halo|frame|night|table)/.test(n)) forget(ctx, n);
}
