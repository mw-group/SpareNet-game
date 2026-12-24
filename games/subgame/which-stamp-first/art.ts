// Which Stamp Went First, every picture: real pixel art, four units to a dot. A stationery shop after closing time.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { FILES } from './files';
import { LETTERS } from './letters';
import { CELLS, high, SHAPES, SIZE, wide } from './rules';

export const NIGHT = '#191833', PLUM = '#3b2a4e', SOFT = '#54406b', LAMP = '#ffcd57', PAPER = '#f8f0dc', SHADE = '#e2d3b4', WOOD = '#b9773f', BARK = '#7c4a2c', ROSE = '#f49aa9';
export const INKS = ['#e5443b', '#2f74dc', '#17996a'];
const LIGHT = ['#f0766a', '#6a9ff0', '#4dbb8d'], DEEP = ['#a92a2f', '#1d4ea3', '#0d6b4d'];
export const U = 4;

/** A small picture made of dots, counted from the upper left corner. */
export class Dots {
  readonly w: number; readonly h: number; private c: string[];
  constructor(w: number, h: number) { this.w = w; this.h = h; this.c = new Array<string>(w * h).fill(''); }
  dot(x: number, y: number, c: string): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.c[y * this.w + x] = c; }
  at(x: number, y: number): string { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.c[y * this.w + x] : ''; }
  box(x: number, y: number, w: number, h: number, c: string): void { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c); }
  /** A box whose corners are cut in steps. */
  soft(x: number, y: number, w: number, h: number, c: string, r = 2): void { for (let j = 0; j < h; j++) { const e = Math.min(j, h - 1 - j), cut = e < r ? r - e : 0; this.box(x + cut, y + j, w - 2 * cut, 1, c); } }
  disc(x: number, y: number, rx: number, ry: number, c: string): void { for (let j = Math.floor(-ry); j <= ry; j++) for (let i = Math.floor(-rx); i <= rx; i++) if ((i * i) / (rx * rx) + (j * j) / (ry * ry) <= 1) this.dot(x + i, y + j, c); }
  line(x0: number, y0: number, x1: number, y1: number, c: string): void { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) this.dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c); }
  rows(x: number, y: number, rows: string[], ink: Record<string, string>): void { rows.forEach((r, j) => [...r].forEach((k, i) => { if (ink[k]) this.dot(x + i, y + j, ink[k]); })); }
  put(from: Dots, x: number, y: number): void { for (let j = 0; j < from.h; j++) for (let i = 0; i < from.w; i++) { const c = from.at(i, j); if (c) this.dot(x + i, y + j, c); } }
  /** A dark line round everything that is painted. */
  rim(c: string): void { const now = this.c.slice(), on = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && !!now[y * this.w + x]; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!on(x, y) && (on(x - 1, y) || on(x + 1, y) || on(x, y - 1) || on(x, y + 1))) this.dot(x, y, c); }
  pixels(u: number): { data: Uint8ClampedArray; width: number; height: number } {
    const W = this.w * u, H = this.h * u, data = new Uint8ClampedArray(W * H * 4), known = new Map<string, number[]>();
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      const c = this.c[y * this.w + x]; if (!c) continue;
      let v = known.get(c); if (!v) { v = [1, 3, 5, 7].map((k) => parseInt(c.slice(k, k + 2) || 'ff', 16)); known.set(c, v); }
      for (let j = 0; j < u; j++) for (let i = 0; i < u; i++) { const o = ((y * u + j) * W + x * u + i) * 4; data[o] = v[0]; data[o + 1] = v[1]; data[o + 2] = v[2]; data[o + 3] = v[3]; }
    }
    return { data: data, width: W, height: H };
  }
}

interface Item { w: number; h: number; u: number; draw: (d: Dots) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (d: Dots) => void, u = U): void => { ART[name] = { w: w, h: h, u: u, draw: draw }; };
/** The same speckle every time. */
const grain = (x: number, y: number): number => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); };
const GRID = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
/** True on the share `k` of all dots, spread evenly: how pixel pictures shade. */
const veil = (x: number, y: number, k: number): boolean => GRID[(y & 3) * 4 + (x & 3)] < k * 16;

// ── Ink: every colour has its own weave, so that it is known without its colour ──
export function ink(d: Dots, x: number, y: number, n: number, c: number): void {
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const u = x + i, v = y + j, on = c === 0 ? (u + v) % 6 === 0 : c === 1 ? u % 4 === 1 && v % 4 === 1 : v % 4 === 1;
    d.dot(u, v, on ? LIGHT[c] : INKS[c]);
  }
}
for (const c of [0, 1, 2]) { add('cell-' + c, 18, 18, (d) => ink(d, 0, 0, 18, c)); add('drop-' + c, 3, 3, (d) => { d.box(0, 0, 3, 3, INKS[c]); d.dot(0, 0, LIGHT[c]); }); }
SHAPES.forEach((_s, n) => {
  const w = wide(n), h = high(n), on = (x: number, y: number): boolean => CELLS[n].some(([a, b]) => a === x && b === y);
  for (const c of [0, 1, 2]) add(`face-${n}-${c}`, w * 6 + 2, h * 6 + 4, (d) => {
    for (const [x, y] of CELLS[n]) d.box(x * 6 + 1, y * 6 + 3, 6, 6, DEEP[c]);
    for (const [x, y] of CELLS[n]) ink(d, x * 6 + 1, y * 6 + 1, 6, c);
    d.rim(NIGHT);
  });
  // The rim of a shape at the size of the paper: the ghost, and the stamp that lies on top.
  add('edge-' + n, w * 18 + 6, h * 18 + 6, (d) => {
    for (const [x, y] of CELLS[n]) {
      const X = x * 18 + 3, Y = y * 18 + 3, up = !on(x, y - 1), dn = !on(x, y + 1), lf = !on(x - 1, y), rt = !on(x + 1, y);
      for (const [o, c] of [[-2, NIGHT], [-1, LAMP], [0, LAMP]] as [number, string][]) {
        if (up) d.box(X + (lf ? o : -3), Y + o, 18 - (lf ? o : -3) - (rt ? o : -3), 1, c); if (dn) d.box(X + (lf ? o : -3), Y + 17 - o, 18 - (lf ? o : -3) - (rt ? o : -3), 1, c);
        if (lf) d.box(X + o, Y + (up ? o : -3), 1, 18 - (up ? o : -3) - (dn ? o : -3), c); if (rt) d.box(X + 17 - o, Y + (up ? o : -3), 1, 18 - (up ? o : -3) - (dn ? o : -3), c);
      }
    }
    for (const [x, y] of CELLS[n]) for (let j = 0; j < 18; j++) for (let i = 0; i < 18; i++) { const X = x * 18 + 3 + i, Y = y * 18 + 3 + j, near = (a: number, b: number): boolean => on(Math.floor((X - 3 + a) / 18), Math.floor((Y - 3 + b) / 18)); let inside = true; for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [-1, 1], [1, -1]]) if (!near(a, b)) inside = false; if (inside) d.dot(X, Y, ''); }
  });
});

// ── Paper ──
const sheet = (d: Dots, x: number, y: number, w: number, h: number, c = PAPER): void => {
  d.box(x + 2, y + 3, w, h, '#0f0e22aa'); d.box(x, y, w, h, c);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (grain(x + i, (y + j) * 3) > 0.985) { d.dot(x + i, y + j, SHADE); d.dot(x + i + 1, y + j, SHADE); }
  d.box(x, y + h - 1, w, 1, SHADE); d.box(x + w - 1, y, 1, h, SHADE);
};
add('paper', 156, 158, (d) => { sheet(d, 1, 1, 152, 152); for (let j = 0; j <= SIZE; j++) for (let i = 0; i <= SIZE; i++) { d.dot(5 + i * 18, 5 + j * 18, '#bfae8c'); if (i < SIZE) d.dot(5 + i * 18 + 9, 5 + j * 18, SHADE); if (j < SIZE) d.dot(5 + i * 18, 5 + j * 18 + 9, SHADE); } });
/** A finished picture on its own paper, `n` dots to a square. */
export const print = (d: Dots, pic: number[], n: number, x: number, y: number): void => { for (let c = 0; c < 64; c++) if (pic[c] >= 0) ink(d, x + (c % 8) * n, y + (c >> 3) * n, n, pic[c]); };
add('tape', 30, 9, (d) => { d.box(0, 1, 30, 7, '#ffcd57cc'); for (let i = 0; i < 30; i += 3) { d.dot(i, 1, ''); d.dot(i, 7, ''); } d.box(1, 2, 28, 1, '#ffe9a8cc'); });
add('date', 40, 40, (d) => {
  for (let a = 0; a < 200; a++) { const q = a * Math.PI / 100; for (const r of [18, 17, 14]) d.dot(20 + r * Math.cos(q), 20 + r * Math.sin(q), '#a92a2f'); }
  d.box(3, 15, 34, 11, PAPER); d.box(2, 14, 36, 1, '#a92a2f'); d.box(2, 26, 36, 1, '#a92a2f');
  d.rows(6, 17, ['##...##...####.', '##..###..##..##', '..####......##.', '..####.....##..', '.#####....##...', '##..##...##....', '##..##..######.'].map((r) => r.padEnd(15, '.')), {});
  d.rows(8, 17, ['.....#......#...........', '....##.....##.....#...#.', '...##......##.....##.##.', '##.#......##.......###..', '.##......##.......##.##.', '..#......##.......#...#.', '........................'], { '#': '#a92a2f' });
  for (const [x, y] of [[20, 8], [20, 32]]) { d.box(x - 2, y - 1, 5, 2, '#a92a2f'); d.box(x - 1, y - 2, 3, 4, '#a92a2f'); }
  for (let j = 0; j < 40; j++) for (let i = 0; i < 40; i++) if (grain(i, j) > 0.9 && d.at(i, j) === '#a92a2f') d.dot(i, j, '');
  for (let j = 15; j < 26; j++) for (let i = 3; i < 37; i++) if (d.at(i, j) === PAPER) d.dot(i, j, '#f8f0dccc');
});
add('lace', 50, 50, (d) => { for (let i = 0; i < 50; i++) { const k = i % 5, h = [1, 2, 3, 2, 1][k]; for (let j = 0; j < h + 2; j++) for (const [x, y] of [[i, 3 - j + 1], [i, 45 + j], [3 - j + 1, i], [45 + j, i]]) d.dot(x, y, ROSE); if (k === 2) for (const [x, y] of [[i, 2], [i, 47], [2, i], [47, i]]) d.dot(x, y, PAPER); } });

// ── The tray ──
add('tile', 34, 36, (d) => { d.soft(0, 2, 34, 34, '#c9b48c'); d.soft(0, 0, 34, 34, PAPER); d.box(3, 1, 28, 1, '#ffffff'); });
add('tile-on', 34, 36, (d) => { d.soft(0, 2, 34, 34, '#c98a25'); d.soft(0, 0, 34, 34, LAMP); d.soft(2, 2, 30, 30, '#fff6d8'); });
add('slot', 34, 36, (d) => { d.soft(0, 0, 34, 34, '#2b1f3c'); d.box(3, 0, 28, 1, NIGHT); });
const eye = (d: Dots, x: number, y: number, mood: number): void => { if (mood === 1) { d.rows(x - 1, y, ['.#.', '#.#'], { '#': NIGHT }); return; } if (mood === 2) { d.box(x - 1, y + 1, 3, 1, NIGHT); return; } d.box(x, y, 2, 3, NIGHT); d.dot(x, y, '#ffffff'); };
/** The wooden stamp that comes down on the paper. */
for (const c of [0, 1, 2]) add('knob-' + c, 30, 40, (d) => {
  d.disc(15, 9, 9, 8, WOOD); d.disc(12, 6, 3, 2, '#d99a5c'); d.box(11, 16, 9, 7, BARK); d.box(12, 16, 3, 7, WOOD); d.soft(3, 22, 25, 11, WOOD); d.box(5, 23, 20, 1, '#d99a5c'); d.box(3, 32, 25, 3, INKS[c]); d.box(3, 34, 25, 1, DEEP[c]);
  eye(d, 11, 8, 0); eye(d, 18, 8, 0); d.box(14, 13, 3, 1, NIGHT); d.dot(9, 12, ROSE); d.dot(21, 12, ROSE); d.rim(NIGHT);
});

// ── Those who live in the shop: the old date stamp, "Read", the blotter, the lace ruler ──
const WHO: ((d: Dots, m: number) => void)[] = [
  (d, m) => {
    d.disc(18, 5, 5, 4, BARK); d.box(16, 8, 5, 4, BARK); d.dot(16, 3, WOOD); d.soft(6, 11, 25, 22, WOOD); d.box(8, 12, 21, 1, '#d99a5c'); d.box(6, 31, 25, 1, BARK);
    d.box(8, 25, 21, 6, '#c9ced9'); for (let i = 0; i < 4; i++) { d.box(9 + i * 5, 26, 4, 4, NIGHT); d.dot(10 + i * 5, 27, PAPER); d.dot(11 + i * 5, 28, PAPER); }
    for (const x of [9, 20]) { d.soft(x, 13, 9, 8, NIGHT); d.soft(x + 1, 14, 7, 6, '#fffdf2'); } d.box(18, 16, 2, 1, NIGHT); eye(d, 13, 16, m); eye(d, 23, 16, m);
    d.rows(11, 21, ['...###.###...', '.###########.', '##..#...#..##'], { '#': PAPER }); d.box(9, 34, 7, 2, BARK); d.box(21, 34, 7, 2, BARK); d.box(11, 32, 3, 2, BARK); d.box(23, 32, 3, 2, BARK);
  },
  (d, m) => {
    d.disc(18, 7, 6, 5, INKS[0]); d.disc(16, 5, 2, 1, LIGHT[0]); d.box(14, 11, 9, 4, DEEP[0]); d.soft(7, 14, 23, 18, INKS[0], 4); d.box(11, 15, 15, 1, LIGHT[0]); d.box(8, 30, 21, 2, DEEP[0]);
    for (const x of [12, 21]) { d.disc(x + 1, 21, 3, 3, '#fffdf2'); eye(d, x + 1, 20, m); } d.line(9, 15, 15, 18, NIGHT); d.line(9, 16, 15, 19, NIGHT); d.line(28, 15, 22, 18, NIGHT); d.line(28, 16, 22, 19, NIGHT);
    d.soft(14, 25, 10, 4, NIGHT, 1); d.box(16, 27, 6, 1, ROSE); d.line(6, 22, 3, 17, DEEP[0]); d.line(30, 22, 33, 17, DEEP[0]); d.box(10, 33, 6, 3, NIGHT); d.box(21, 33, 6, 3, NIGHT);
  },
  (d, m) => {
    d.disc(18, 6, 4, 3, BARK); d.box(17, 9, 3, 4, BARK); d.soft(3, 12, 31, 5, INKS[2]); d.box(5, 13, 27, 1, LIGHT[2]);
    for (let y = 0; y < 17; y++) { const w = Math.round(15 * Math.sqrt(1 - (y / 17.5) ** 2)); d.box(18 - w, 17 + y, 2 * w + 1, 1, y > 14 ? SHADE : PAPER); }
    eye(d, 12, 20, m === 1 ? 1 : 2); eye(d, 22, 20, m === 1 ? 1 : 2); d.box(16, 25, 5, 1, NIGHT); d.dot(9, 24, ROSE); d.dot(10, 24, ROSE); d.dot(26, 24, ROSE); d.dot(27, 24, ROSE);
    d.rows(12, 28, ['..##....', '.####.#.', '..##..#.'], { '#': '#9db8ea' });
  },
  (d, m) => {
    d.soft(10, 1, 17, 33, LAMP); d.box(24, 3, 1, 29, '#d9982f'); for (let y = 3; y < 32; y += 3) d.box(11, y, y % 2 ? 3 : 5, 1, BARK);
    for (let y = 2; y < 33; y++) if (y % 4 < 3) { d.box(27, y, y % 4 === 1 ? 3 : 2, 1, '#fffdf2'); } for (let y = 3; y < 32; y += 4) d.dot(28, y, ROSE);
    eye(d, 16, 13, m); eye(d, 22, 13, m); d.dot(14, 14, NIGHT); d.dot(25, 14, NIGHT); d.dot(14, 12, NIGHT); d.dot(25, 12, NIGHT); d.box(18, 19, 3, 2, INKS[0]); d.dot(15, 18, ROSE); d.dot(23, 18, ROSE);
    d.rows(11, 2, ['###...###', '#########', '###.#.###', '##.....##'], { '#': INKS[0] }); d.box(13, 34, 4, 2, BARK); d.box(21, 34, 4, 2, BARK);
  },
];
WHO.forEach((f, i) => ['', '-glad'].forEach((n, m) => add(`who-${i}${n}`, 37, 38, (d) => { const e = new Dots(37, 38); f(e, m); e.rim(NIGHT); d.put(e, 0, 0); })));

// ── Small things ──
const icon = (name: string, rows: string[], more: Record<string, string> = {}, u = U): void => add(name, rows[0].length, rows.length, (d) => d.rows(0, 0, rows, { '#': PAPER, n: NIGHT, l: LAMP, r: INKS[0], b: INKS[1], g: INKS[2], s: SHADE, p: ROSE, ...more }), u);
icon('i-pause', ['###..###', '###..###', '###..###', '###..###', '###..###', '###..###', '###..###', '###..###']);
icon('i-back', ['....##..', '...##...', '..##....', '.#######', '.#######', '..##....', '...##...', '....##..']);
icon('i-next', ['..##....', '...##...', '....##..', '#######.', '#######.', '....##..', '...##...', '..##....']);
icon('i-turn', ['...##.....', '..##......', '.#######..', '########..', '.##....##.', '..##...##.', '...#...##.', '......##..', '..#####...'], {});
icon('blot', ['nnnnnnnnnnnnn', 'n##########bn', 'n#########bbn', 'n###b####bbbn', 'n##bbb#####bn', 'n###b#######n', 'n######b####n', 'nssssssssbbsn', 'nnnnnnnnnnnnn']);
icon('bad', ['nn.....nn', 'nrn...nrn', '.nrn.nrn.', '..nrnrn..', '...nrn...', '..nrnrn..', '.nrn.nrn.', 'nrn...nrn', 'nn.....nn'], { r: '#ff7d6b' });
icon('hand', ['....nn........', '...n##n.......', '...n##n.......', '...n##n.......', '...n##nnn.....', '...n##n##nnn..', '.nnn##n##n##n.', 'n##n#######n#n', 'n###########n.', '.n##########n.', '..n#########n.', '...n#######n..', '...nnnnnnnn...']);
icon('star', ['...l...', '..lll..', 'lllllll', '.lllll.', '.ll.ll.', '.l...l.']);
icon('mark', ['ll..............ll', 'l................l', ...Array.from({ length: 14 }, () => '..................'), 'l................l', 'll..............ll']);
icon('spot', ['llllllllllllllllll', ...Array.from({ length: 16 }, () => 'l................l'), 'llllllllllllllllll']);
icon('nib', ['nnnnnnnnn', 'nlllllnn.', '.nlllnn..', '..nlnn...', '...nn....', '....n....']);
add('puff', 6, 6, (d) => d.disc(2.5, 2.5, 2.6, 2.6, SHADE));

// ── Grounds ──
const planks = (d: Dots, top: number, base: string, dark: string, bright: string, lampY: number, reach: number): void => {
  for (let y = top; y < d.h; y++) for (let x = 0; x < d.w; x++) {
    const p = Math.floor((y - top) / 28), seam = (y - top) % 28 === 0, g = grain(Math.floor((x + p * 37) / 14), y), far = Math.hypot((x - 90) / 1.1, y - lampY) / reach;
    d.dot(x, y, seam ? dark : veil(x, y, Math.max(0, 1 - far) * 0.95) ? bright : g > 0.9 ? dark : base);
  }
  for (let p = 0; p * 28 + top < d.h; p++) for (let y = 0; y < 28; y++) d.dot((p * 71 + 40) % d.w, top + p * 28 + y, dark);
};
add('bg-play', 184, 354, (d) => planks(d, 0, PLUM, '#30213f', SOFT, 150, 190));
add('bg-book', 184, 354, (d) => { planks(d, 0, '#2b2144', '#211936', PLUM, 120, 170); });
const shop = (d: Dots, dawn: boolean): void => {
  const wall = dawn ? '#8a5a78' : '#262548', deep = dawn ? '#744a68' : '#1f1e3c';
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) d.dot(x, y, x % 24 < 12 ? wall : deep);
  // The window with the street outside.
  const wx = 50, wy = 126, ww = 84, wh = 60; d.box(wx - 5, wy - 5, ww + 10, wh + 10, BARK); d.box(wx - 5, wy - 5, ww + 10, 1, WOOD);
  for (let y = 0; y < wh; y++) for (let x = 0; x < ww; x++) d.dot(wx + x, wy + y, dawn ? (veil(x, y, y / wh) ? LAMP : '#f7936b') : veil(x, y, y / wh * 0.7) ? '#33479a' : '#222a66');
  if (!dawn) { d.disc(wx + 64, wy + 15, 8, 8, '#fff2c4'); d.disc(wx + 60, wy + 13, 7, 7, '#222a66'); for (const [x, y] of [[8, 9], [20, 22], [33, 7], [44, 18], [74, 34], [14, 34]]) d.dot(wx + x, wy + y, '#fff2c4'); } else d.disc(wx + 42, wy + 44, 14, 14, '#fff2c4');
  for (const [x, w, h] of [[0, 18, 22], [18, 14, 14], [32, 22, 27], [54, 13, 17], [67, 17, 24]]) { d.box(wx + x, wy + wh - h, w, h, dawn ? '#6a3b5a' : '#151738'); d.box(wx + x + 4, wy + wh - h + 5, 3, 3, h % 2 ? LAMP : dawn ? '#8a5a78' : '#222a66'); }
  d.box(wx + 41, wy, 2, wh, BARK); d.box(wx, wy + 29, ww, 2, BARK);
  // Shelves on both sides.
  for (const [sx, sw] of [[0, 40], [144, 40]]) for (const [k, y] of [[0, 142], [1, 182], [2, 222]]) {
    d.box(sx, y, sw, 4, WOOD); d.box(sx, y + 3, sw, 1, BARK); d.box(sx, y + 4, sw, 2, deep);
    let x = sx + 2, n = k * 5 + (sx ? 3 : 0);
    while (x < sx + sw - 6) {
      const c = [INKS[0], LAMP, INKS[1], PAPER, INKS[2], ROSE][n % 6], w = [4, 9, 5, 7, 4, 10][n % 6], h = [20, 11, 17, 9, 23, 13][n % 6], b = Math.min(w, sx + sw - x - 1);
      d.box(x, y - h, b, h, c); d.box(x + b - 1, y - h, 1, h, '#00000044'); if (n % 6 === 1) { d.box(x, y - h - 2, b, 2, BARK); d.box(x + 2, y - 7, b - 4, 3, PAPER); } if (n % 6 === 5) for (let i = 0; i < 3; i++) d.box(x + 1 + i * 3, y - h - 6 + i, 2, 6 - i, [LAMP, INKS[0], INKS[1]][i]); else d.box(x + 1, y - h + 3, Math.max(1, b - 2), 1, '#ffffff66');
      x += b + 1; n++;
    }
  }
  // The counter.
  const cy = 268; for (let x = 0; x < d.w; x++) { d.box(x, cy, 1, 5, WOOD); d.dot(x, cy, '#d99a5c'); } d.box(0, cy + 5, d.w, 2, '#4a2c22');
  for (let y = cy + 7; y < d.h; y++) for (let x = 0; x < d.w; x++) d.dot(x, y, x % 46 < 2 ? '#4a2c22' : grain(Math.floor(x / 3), y >> 3) > 0.88 ? '#6b3f28' : BARK);
};
add('bg-title', 184, 354, (d) => shop(d, false)); add('bg-dawn', 184, 354, (d) => shop(d, true));

// ── The name, stamped on a slip of paper ──
for (const [lang, lines] of Object.entries(LETTERS)) {
  const w = Math.max(...lines.map((l) => l[0].length)) + 14, hs = lines.map((l) => l.length), step = lang === 'en' ? 8 : lang === 'ja' ? 16 : 18, big = lang === 'en' ? 2 : 1;
  add('name-' + lang, w, hs.reduce((a, h) => a + h * big + 6, 0) + 10, (d) => {
    sheet(d, 1, 1, w - 4, d.h - 5); let y = 7, n = 0;
    lines.forEach((l) => { const x0 = Math.floor((w - 3 - l[0].length) / 2); l.forEach((r, j) => [...r].forEach((k, i) => { if (k !== '#') return; const c = (Math.floor(i / step) + n) % 3; for (let q = 0; q < big; q++) { const X = x0 + i, Y = y + j * big + q; for (const e of lang === 'ja' ? [0, 1] : [0]) d.dot(X + e, Y, grain(X, Y) > 0.965 ? LIGHT[c] : INKS[c]); } })); y += l.length * big + 6; n++; });
  }, lang === 'zh' ? 6 : 6);
}

const made = new Set<string>();
const KINDS: Record<string, [string, string, string]> = { red: [INKS[0], DEEP[0], LIGHT[0]], blue: [INKS[1], DEEP[1], LIGHT[1]], green: [INKS[2], DEEP[2], LIGHT[2]], lamp: ['#e79a1f', '#a9660f', LAMP], dark: ['#443a72', '#221c42', '#665a9c'], off: ['#3a3256', '#272040', '#4a4168'] };
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, u: number, draw: (d: Dots) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const d = new Dots(w, h); draw(d);
    this.tool.write(name, d.pixels(u), { width: w * u, height: h * u }); made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.u, a.draw); }
  sheet(w: number, h: number, color = PAPER): string { const a = Math.round(w / U), b = Math.round(h / U); return this.make(`sheet-${a}-${b}-${color.slice(1)}`, a + 4, b + 4, U, (d) => { d.soft(3, 4, a, b, '#0f0e2288', 3); d.soft(1, 1, a, b, NIGHT, 3); d.soft(2, 2, a - 2, b - 2, color, 3); }); }
  button(w: number, h: number, kind: string): string {
    const a = Math.round(w / U), b = Math.round(h / U), [face, low, top] = KINDS[kind];
    return this.make(`button-${kind}-${a}-${b}`, a, b + 1, U, (d) => { d.soft(0, 0, a, b + 1, NIGHT, 3); d.soft(1, 1, a - 2, b - 1, low, 2); d.soft(1, 1, a - 2, b - 4, face, 2); d.box(4, 2, a - 8, 1, top); d.box(2, 4, 1, b - 10, top); });
  }
  /** A picture of 8 by 8 squares on its paper: `n` dots to a square. */
  card(id: string, pic: number[], n: number, u = U): string { const s = n * 8 + 6; return this.make(`card-${id}-${n}`, s + 3, s + 4, u, (d) => { sheet(d, 0, 0, s, s); print(d, pic, n, 3, 3); }); }
}
