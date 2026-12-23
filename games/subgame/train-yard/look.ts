// Toy Train Yard, the look: every picture with its size on screen. The files are three times larger.
// Trains and waggons point to the right. How each picture was asked for: ../art-tool/manifests/train-yard.json.
// The two curves are bent from the straight pictures by make-curves.mjs, so rails always meet exactly.

/** Width of a cell on the screen. */
export const CELL = 98;

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-yard': [760, 1400], 'bg-title': [760, 1400], bar: [760, 150], tray: [760, 344],
  wood: [98, 46], gold: [98, 46], 'wood-curve': [98, 98], 'gold-curve': [98, 98],
  waggon: [46, 40], tunnel: [100, 104], tree: [58, 60], turntable: [112, 112], locked: [112, 112], arrow: [34, 34],
  'signal-red': [50, 50], 'signal-green': [50, 50], gate: [64, 14], clock: [92, 92],
  heart: [40, 36], noheart: [40, 36], star: [54, 54], nostar: [54, 54],
  panel: [360, 360], banner: [460, 104], tile: [150, 140],
  'btn-red': [270, 92], 'btn-green': [270, 92], 'btn-blue': [270, 92], 'btn-plum': [270, 92], 'btn-gold': [270, 92], 'btn-menu': [76, 76],
  ...Object.fromEntries([0, 1, 2, 3, 4].flatMap((n) => [['engine' + n, [54, 44]], ['car' + n, [46, 40]], ['station' + n, [98, 104]], ['disc' + n, [62, 62]], ['mark' + n, [26, 26]]])),
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], panel: [54, 54, 54, 54], banner: [84, 46, 84, 46],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height, angle], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?, number?];

export const look = (name: string): Part[] => [['i', name]];

/** The white mark of a colour: dot, ring, plus, two dots, bar. */
export const mark = (n: number, x: number, y: number, k = 1): Part => ['i', 'mark' + n, x, y, 26 * k, 26 * k];
export const engine = (n: number, k = 0.8): Part[] => [['i', 'engine' + n], mark(n, 1, 0, k)];
export const station = (n: number): Part[] => [['i', 'station' + n], mark(n, 0, 2, 1.7)];

// Sides 0 to 3 are up, right, down, left; the screen has y up.
const DX = [0, 1, 0, -1], DY = [1, 0, -1, 0];

/** The curve around the corner between two sides: its middle, where it begins and how far it turns. */
function bend(from: number, to: number): { cx: number; cy: number; a0: number; turn: number } {
  const a0 = Math.atan2(-DY[to], -DX[to]);
  let turn = Math.atan2(-DY[from], -DX[from]) - a0;
  if (turn > Math.PI) turn -= 2 * Math.PI;
  if (turn < -Math.PI) turn += 2 * Math.PI;
  return { cx: ((DX[from] + DX[to]) * CELL) / 2, cy: ((DY[from] + DY[to]) * CELL) / 2, a0: a0, turn: turn };
}

/** Lines along the rail at some distances from its middle, made of boxes. */
function lines(from: number, to: number, lanes: number[], wide: number, color: string): Part[] {
  if ((from + 2) % 4 === to) return lanes.map((o): Part => (DX[to] ? ['r', 0, o, CELL + 1, wide, color] : ['r', -o, 0, wide, CELL + 1, color]));
  const { cx, cy, a0, turn } = bend(from, to), out: Part[] = [], n = 8;
  for (const o of lanes) for (let i = 0; i < n; i++) {
    const a = a0 + (turn * (i + 0.5)) / n, r = CELL / 2 + o;
    out.push(['r', cx + Math.cos(a) * r, cy + Math.sin(a) * r, wide, 2 * (r + wide / 2) * Math.tan(Math.PI / 4 / n) + 1, color, 0, (a * 180) / Math.PI]);
  }
  return out;
}
/** The soft shadow under a rail and its dark edge. */
export const edge = (from: number, to: number): Part[] => lines(from, to, [0], 53, '#6e4520');
/** The face of a rail: wood, or gold for the way a switch points to. */
export function face(from: number, to: number, kind: 'wood' | 'gold' = 'wood'): Part[] {
  if ((from + 2) % 4 === to) return [['i', kind, 0, 0, CELL + 1, 46, DX[to] ? 0 : 90]];
  // The picture of the curve has its corner at the lower left.
  const right = DX[from] + DX[to] > 0, up = DY[from] + DY[to] > 0;
  return [['i', kind + '-curve', 0, 0, CELL, CELL, right ? (up ? 180 : 90) : up ? -90 : 0]];
}
/** Two grooves for the wheels, each with a light lower lip. */
export const grooves = (from: number, to: number, color = '#8a5a2ccc'): Part[] => lines(from, to, [-13, 13], 5, color);

/** Place and angle at `f` (0 to 1) of the way through a cell, from its centre. */
export function along(from: number, to: number, f: number): { x: number; y: number; angle: number } {
  if ((from + 2) % 4 === to) return { x: DX[to] * (f - 0.5) * CELL, y: DY[to] * (f - 0.5) * CELL, angle: (Math.atan2(DY[to], DX[to]) * 180) / Math.PI };
  const { cx, cy, a0, turn } = bend(from, to), a = a0 + turn * f, h = CELL / 2;
  return { x: cx + Math.cos(a) * h, y: cy + Math.sin(a) * h, angle: (a * 180) / Math.PI + (turn > 0 ? 90 : -90) };
}
