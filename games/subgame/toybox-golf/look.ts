// Toybox Golf, the look: every picture with its size on screen. The files are three times larger.
// How each one was asked for: ../art-tool/manifests/toybox-golf.json.

import type { Coat } from './rules';

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-room': [760, 1400], 'bg-title': [760, 1400], floor: [640, 920], lawn: [580, 350], bar: [760, 150],
  'ball-dry': [34, 34], 'ball-wet': [42, 42], 'ball-honey': [42, 42], 'ball-magnet': [36, 36],
  cup: [58, 58], flag: [66, 116], magnet: [58, 62], pipe: [72, 72], mouth: [64, 64], button: [70, 70], pressed: [70, 70], drum: [104, 104],
  towel: [150, 100], train: [190, 58], arrow: [34, 34],
  'brick-red': [120, 120], 'brick-blue': [120, 120], 'brick-yellow': [120, 120], 'brick-green': [120, 120],
  'stud-red': [28, 28], 'stud-blue': [28, 28], 'stud-yellow': [28, 28], 'stud-green': [28, 28],
  water: [160, 110], honey: [160, 110], tape: [160, 90], poles: [36, 50], pit: [180, 120], belt: [180, 130], door: [180, 34],
  star: [54, 54], nostar: [54, 54], panel: [360, 360], banner: [460, 104], tile: [240, 138], chip: [300, 60],
  'btn-red': [270, 92], 'btn-green': [270, 92], 'btn-blue': [270, 92], 'btn-plum': [270, 92], 'btn-yellow': [270, 92], 'btn-menu': [76, 76],
  pals: [92, 92], 'peg-red': [44, 60], 'peg-blue': [44, 60], 'peg-green': [44, 60], 'peg-yellow': [44, 60], 'one-device': [132, 112], online: [132, 112],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [44, 42, 44, 42], tile: [34, 34, 34, 38], panel: [50, 50, 50, 50], banner: [80, 46, 80, 46], chip: [30, 28, 30, 28],
  brick: [15, 15, 15, 18], water: [34, 34, 34, 34], honey: [34, 34, 34, 34], tape: [18, 18, 18, 18], pit: [28, 28, 28, 28], belt: [14, 22, 14, 22], door: [22, 14, 22, 14],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

export const COATS: Record<Coat, string> = { dry: '#ffffff', wet: '#49b6f2', honey: '#f0a020', magnet: '#e8433f' };
const BRICKS = ['red', 'blue', 'yellow', 'green'];

/**
 * One part of a group: a picture [name, x, y, width, height], a picture whose edges keep their thickness
 * [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle].
 */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?]
  | ['s', string, number, number, number, number];

export const look = (name: string): Part[] => [['i', name]];

/** Things of any size. */
export function brick(w: number, h: number, color: number): Part[] {
  const name = BRICKS[color % BRICKS.length];
  const out: Part[] = [['r', 5, -9, w, h, '#1c274638', 12], ['s', 'brick-' + name, 0, 0, w, h]];
  const nx = Math.max(1, Math.round(w / 46)), ny = Math.max(1, Math.round(h / 46));
  const size = Math.min(28, (w / nx) * 0.66, (h / ny) * 0.66);
  for (let i = 0; i < nx; i++) for (let k = 0; k < ny; k++) out.push(['i', 'stud-' + name, ((i + 0.5) / nx - 0.5) * (w - 6), ((k + 0.5) / ny - 0.5) * (h - 6) + 2, size, size]);
  return out;
}
const sheet = (name: string) => (w: number, h: number): Part[] => [['s', name, 0, 0, w, h]];
export const puddle = sheet('water');
export const honey = sheet('honey');
export const pit = sheet('pit');
export const belt = sheet('belt');
/** The magnetic strip: small red and blue poles side by side on dark rubber. */
export function tape(w: number, h: number): Part[] {
  const out: Part[] = [['s', 'tape', 0, 0, w, h]];
  const n = Math.max(2, Math.round((w - 20) / 44));
  for (let i = 0; i < n; i++) out.push(['i', 'poles', ((i + 0.5) / n - 0.5) * (w - 20), 0, 36, h - 28]);
  return out;
}
export const towel = (w: number, h: number): Part[] => [['i', 'towel', 0, 0, w + 6, h + 10]];
export const drum = (r: number): Part[] => [['c', 5, -9, r, '#1c274638'], ['i', 'drum', 0, 0, r * 2, r * 2]];
export const door = (w: number, h: number): Part[] => [['r', 4, -8, w, h, '#1c274638', 10], ['s', 'door', 0, 0, w, h + 4]];
export const train = (w: number, h: number): Part[] => [['r', 5, -9, w, h, '#1c274638', 14], ['i', 'train', 0, 0, w + 4, h + 4]];
