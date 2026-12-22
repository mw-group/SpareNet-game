// Magpie Bridge, the look: every picture with its size on screen, and where the river lies.
// How each picture was asked for: ../art-tool/manifests/magpie-bridge.json (halo.png: make-halo.mjs).
// What the game should feel like: style.md.

import { CLOUD, COLS, MOON, ROWS } from './rules';

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  star0: [74, 74], star1: [74, 74], star2: [74, 74], star3: [74, 74], moonstone: [74, 74], cloud: [78, 74], halo: [104, 104],
  weaver: [90, 110], herder: [90, 110], magpie: [84, 60], magpie2: [84, 60],
  'bg-sky': [760, 1400], 'bg-title': [760, 1400], river: [652, 964], bank: [54, 970], island: [300, 200], bar: [760, 96],
  pad: [124, 108], 'icon-left': [62, 62], 'icon-right': [62, 62], 'icon-turn': [66, 66], 'icon-drop': [62, 66], moon: [88, 88], newmoon: [88, 88],
  star: [54, 54], nostar: [54, 54], medal: [124, 124], panel: [360, 360], banner: [460, 104], chip: [300, 92],
  'btn-rose': [270, 92], 'btn-blue': [270, 92], 'btn-plum': [270, 92], 'btn-gold': [270, 92], 'btn-teal': [270, 92], 'btn-menu': [76, 76],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 44, 46, 44], panel: [54, 54, 54, 54], banner: [84, 46, 84, 46], chip: [34, 34, 34, 34], pad: [36, 36, 36, 40],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];

export const CELL = 78;
export const LEFT = (-COLS * CELL) / 2;
export const TOP = 400;
export const FLOOR = TOP - ROWS * CELL;
export const cellX = (col: number): number => LEFT + (col + 0.5) * CELL;
export const cellY = (row: number): number => FLOOR + (row + 0.5) * CELL;

const HUES = ['#ff6f91', '#ffc83d', '#36d1b7', '#9d7bff'];
export const look = (name: string): Part[] => [['i', name]];
export const stoneLook = (kind: number): Part[] => look(kind === MOON ? 'moonstone' : kind === CLOUD ? 'cloud' : 'star' + kind);
export const hueOf = (kind: number): string => (kind === MOON ? '#fff3b8' : kind === CLOUD ? '#b9c0e4' : HUES[kind]);
