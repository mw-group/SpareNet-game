// Toy Train Yard, the look: everything drawn from shapes around its centre.
// A name listed in IMAGES is drawn from its file instead. Trains and waggons point to the right.

/** Pictures by name. A name that is missing here is drawn from shapes. */
export const IMAGES: Record<string, string> = {};

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

/** Width of a cell on the screen. */
export const CELL = 98;
const INK = '#2c3350';
/** Five colours: face and side. Every colour also has its own mark. */
export const COLORS: [face: string, side: string][] = [['#e5484d', '#a92c36'], ['#2f7de0', '#1d559e'], ['#f2b01e', '#b67d08'], ['#2fa561', '#1b7341'], ['#8b5fd0', '#5f3b9c']];

const ART: Record<string, Part[]> = {
  waggon: [['r', 0, -3, 42, 34, '#7b8597', 6], ['r', 0, 0, 42, 32, '#aab4c4', 6], ['r', 0, 0, 32, 22, '#6b7488', 4], ['c', -8, 2, 7, '#e8c48c'], ['c', 7, -2, 8, '#e8c48c'], ['c', 1, 5, 5, '#f4dab0']],
  tunnel: [['r', 0, -4, 96, 96, '#4b8f58', 30], ['r', 0, 0, 96, 96, '#6bb878', 30], ['c', -22, 20, 13, '#8ad096'], ['c', 24, -20, 9, '#8ad096'], ['c', 28, 26, 6, '#8ad096']],
  heart: [['c', -8, 5, 10, '#ff5d6c'], ['c', 8, 5, 10, '#ff5d6c'], ['r', 0, -1, 22, 22, '#ff5d6c', 3, 45], ['c', -9, 7, 3, '#ffc2c8']],
  noheart: [['c', -8, 5, 10, '#1d4f73'], ['c', 8, 5, 10, '#1d4f73'], ['r', 0, -1, 22, 22, '#1d4f73', 3, 45]],
  star: [['r', 0, 0, 34, 34, '#ffc83d', 6], ['r', 0, 0, 34, 34, '#ffc83d', 6, 45]],
  nostar: [['r', 0, 0, 34, 34, '#d3dce6', 6], ['r', 0, 0, 34, 34, '#d3dce6', 6, 45]],
  tree: [['c', 3, -5, 24, '#3f7d4b'], ['c', 0, 0, 23, '#5aa968'], ['c', -6, 7, 12, '#7cc989']],
};

/** Size on screen of every picture, whatever the size of its file. */
export const SIZES: Record<string, { width: number; height: number }> = {
  waggon: { width: 46, height: 40 }, tunnel: { width: 98, height: 104 }, heart: { width: 40, height: 36 }, noheart: { width: 40, height: 36 },
  star: { width: 50, height: 50 }, nostar: { width: 50, height: 50 }, tree: { width: 54, height: 56 },
  ...Object.fromEntries([0, 1, 2, 3, 4].flatMap((n) => [['engine' + n, { width: 52, height: 44 }], ['car' + n, { width: 46, height: 40 }], ['station' + n, { width: 98, height: 104 }]])),
};

/** The mark of a colour, white, about 24 wide at scale 1: dot, ring, plus, two dots, bar. */
export function mark(n: number, x: number, y: number, k = 1, color = '#ffffff', hole = COLORS[n][0]): Part[] {
  const c = (dx: number, dy: number, r: number, col = color): Part => ['c', x + dx * k, y + dy * k, r * k, col];
  const b = (w: number, h: number): Part => ['r', x, y, w * k, h * k, color, 2 * k];
  return [[c(0, 0, 8)], [c(0, 0, 11), c(0, 0, 6, hole)], [b(23, 7), b(7, 23)], [c(-7, 0, 5.5), c(7, 0, 5.5)], [b(24, 8)]][n];
}

export function look(name: string): Part[] {
  if (IMAGES[name]) return [['i', name]];
  const n = Number(name.slice(-1)), kind = name.slice(0, -1);
  if (kind === 'engine') {
    const [face, side] = COLORS[n];
    return [['r', 0, -3, 48, 36, side, 9], ['r', 0, 0, 48, 34, face, 9], ['r', -13, 0, 17, 40, side, 6], ['r', -13, 1, 13, 34, INK, 4], ['c', 17, 0, 7, INK], ['c', 17, 1, 4, '#8a93ab'], ['r', 25, 0, 5, 24, '#ffe9a8', 2]];
  }
  if (kind === 'car') {
    const [face, side] = COLORS[n];
    return [['r', 0, -3, 42, 34, side, 6], ['r', 0, 0, 42, 32, face, 6], ['r', 0, 0, 32, 22, side, 4], ['c', -8, 2, 7, '#e8c48c'], ['c', 7, -2, 8, '#e8c48c'], ['c', 1, 5, 5, '#f4dab0']];
  }
  if (kind === 'station') {
    const [face, side] = COLORS[n];
    return [['r', 0, -6, 92, 92, side, 16], ['r', 0, 0, 92, 90, face, 16], ['r', 0, 0, 74, 72, '#ffffff', 12], ['r', 0, 0, 64, 62, face, 9], ...mark(n, 0, 0, 1.75)];
  }
  return ART[name] ?? [];
}

/** Wooden rails through a cell. `kind`: 0 the dark edge, 1 the wood, 2 the two grooves, in `color`. */
export function rail(from: number, to: number, kind: 0 | 1 | 2, color: string): Part[] {
  const wide = [54, 46, 5][kind], lanes = kind === 2 ? [-13, 13] : [0], h = CELL / 2;
  // Sides 0 to 3 are up, right, down, left; the screen has y up.
  const dx = [0, 1, 0, -1], dy = [1, 0, -1, 0];
  if ((from + 2) % 4 === to) return lanes.map((o): Part => (dx[to] ? ['r', 0, o, CELL + 1, wide, color] : ['r', o, 0, wide, CELL + 1, color]));
  // A quarter circle around the corner between the two sides, made of short boxes.
  const cx = (dx[from] + dx[to]) * h, cy = (dy[from] + dy[to]) * h, out: Part[] = [];
  const a0 = Math.atan2(-dy[to], -dx[to]), a1 = Math.atan2(-dy[from], -dx[from]);
  let turn = a1 - a0;
  if (turn > Math.PI) turn -= 2 * Math.PI;
  if (turn < -Math.PI) turn += 2 * Math.PI;
  const n = 7;
  for (const o of lanes) for (let i = 0; i < n; i++) {
    const a = a0 + (turn * (i + 0.5)) / n, r = h + o;
    out.push(['r', cx + Math.cos(a) * r, cy + Math.sin(a) * r, wide, 2 * (r + wide / 2) * Math.tan(Math.PI / 4 / n) + 1.5, color, 0, (a * 180) / Math.PI]);
  }
  return out;
}

/** Place and angle at `f` (0 to 1) of the way through a cell, from its centre. */
export function along(from: number, to: number, f: number): { x: number; y: number; angle: number } {
  const dx = [0, 1, 0, -1], dy = [1, 0, -1, 0], h = CELL / 2;
  if ((from + 2) % 4 === to) return { x: dx[to] * (f - 0.5) * CELL, y: dy[to] * (f - 0.5) * CELL, angle: (Math.atan2(dy[to], dx[to]) * 180) / Math.PI };
  const cx = (dx[from] + dx[to]) * h, cy = (dy[from] + dy[to]) * h;
  const a0 = Math.atan2(-dy[to], -dx[to]);
  let turn = Math.atan2(-dy[from], -dx[from]) - a0;
  if (turn > Math.PI) turn -= 2 * Math.PI;
  if (turn < -Math.PI) turn += 2 * Math.PI;
  const a = a0 + turn * f;
  return { x: cx + Math.cos(a) * h, y: cy + Math.sin(a) * h, angle: (a * 180) / Math.PI + (turn > 0 ? 90 : -90) };
}
