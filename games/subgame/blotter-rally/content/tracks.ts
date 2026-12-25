// The six tracks: their middle lines and what is special about each, in the order of ORDER in tracks.ts. The land around
// them is made from the same numbers in blender/land.py, by way of make-world.mjs. The platform keeps this file; it is not
// part of the built game.
// Everything stands on one huge writing desk. Heights: 0 is the desk.

import type { Patch, Plan } from '../track';

/** Strokes of the marker that push: where along the road, and how far right of the middle. */
const dash = (from: number, d = 0): Patch => ({ from, to: from + 9, ground: 'dash', left: d - 1.7, right: d + 1.7 });
const spot = (ground: 'ink' | 'glue', at: number, d: number, long: number, wide: number): Patch => ({ from: at - long / 2, to: at + long / 2, ground, left: d - wide / 2, right: d + wide / 2 });

const tracks: Plan[] = [
  // The green cutting mat in the morning sun: wide, friendly, one ruler to jump from.
  {
    id: 'mat', half: 7.4, ground: 'road', laps: 3, soft: 4, banked: 0,
    points: [[0, 0, 0], [0, 55, 0], [10, 98, 0], [44, 116, 0], [76, 96, 0], [86, 58, 0], [112, 30, 0], [148, 42, 0], [152, 82, 0], [146, 122, 0], [172, 148, 0], [208, 132, 0], [214, 88, 0], [208, 36, 0], [186, -8, 0], [142, -26, 0], [98, -18, 0], [58, -40, 0], [20, -46, 0], [2, -28, 0]],
    ramps: [{ at: 415, run: 12, high: 1.7 }, { at: 523, run: 12, high: 1.5 }], patches: [dash(30, -3), dash(235, 2.5), dash(560, 0)], parcels: [70, 290, 500],
  },
  // Up and down over stacks of books; the bookmarks hang into the road.
  {
    id: 'books', half: 6.8, ground: 'road', laps: 3, soft: 2.4, banked: 0.5,
    points: [[0, 0, 0], [2, 48, 0], [6, 92, 4], [34, 122, 8], [74, 124, 11], [104, 98, 12], [98, 60, 12], [120, 30, 10], [160, 34, 7], [178, 70, 7], [166, 112, 10], [190, 146, 13], [230, 136, 13], [242, 94, 9], [230, 50, 4], [214, 8, 0], [176, -28, 0], [128, -34, 0], [84, -16, 0], [48, -42, 0], [14, -44, 0], [-2, -24, 0]],
    ramps: [{ at: 516, run: 12, high: 1.5 }], patches: [dash(52), dash(610, -2.5)], parcels: [90, 330, 560],
  },
  // Somebody has knocked over the inkwell: dark puddles on white paper, and a ruler as the bridge over the lake.
  {
    id: 'ink', half: 7, ground: 'road', laps: 3, soft: 3.4, banked: 0,
    points: [[0, 0, 0], [0, 60, 0], [22, 98, 0], [62, 96, 0], [84, 62, 0], [120, 50, 2.6], [160, 62, 4], [196, 82, 2.6], [228, 72, 0], [236, 34, 0], [206, 6, 0], [166, 6, 0], [138, -20, 0], [142, -62, 0], [112, -88, 0], [74, -72, 0], [48, -46, 0], [22, -58, 0], [2, -34, 0]],
    patches: [spot('ink', 62, 3.4, 15, 6), spot('ink', 108, -3.2, 16, 6.4), spot('ink', 330, 2.8, 14, 6), spot('ink', 402, -2.6, 17, 7), spot('ink', 470, 3, 13, 6), spot('ink', 540, -3.4, 14, 5.6), dash(210), dash(590, 2)], parcels: [38, 190, 365, 520],
  },
  // Between the pans of the paint box: a figure of eight, the brush lies over the crossing. Spilt glue holds the wheels.
  {
    id: 'paint', half: 6.8, ground: 'wood', laps: 3, soft: 3, banked: 0.3,
    points: [[0, 0, 0], [0, 50, 0], [18, 86, 0], [56, 92, 0], [84, 64, 0], [104, 22, 0], [126, -20, 0], [162, -40, 0], [200, -22, 0], [206, 20, 0], [180, 50, 1.5], [142, 48, 5.6], [98, 38, 6.4], [56, 24, 4.6], [50, -14, 1], [70, -50, 0], [48, -80, 0], [10, -76, 0], [-4, -40, 0]],
    ramps: [{ at: 184, run: 11, high: 1.5 }], patches: [spot('glue', 92, 3.6, 13, 5), spot('glue', 262, -3.6, 13, 5), spot('glue', 480, 3.4, 12, 5), dash(150, 0), dash(330, 2), dash(560, -2)], parcels: [60, 215, 345, 520],
  },
  // An old atlas, letters and stamps: long sweeps past the globe, over folds of the map.
  {
    id: 'atlas', half: 7.6, ground: 'road', laps: 3, soft: 4, banked: 0.6,
    points: [[0, 0, 0], [-4, 70, 0], [10, 130, 2.2], [52, 160, 0], [104, 150, 2.2], [136, 112, 0], [176, 92, 2.4], [222, 112, 0], [262, 96, 0], [270, 48, 0], [240, 10, 2.2], [192, 8, 0], [156, -22, 0], [110, -30, 2.2], [74, -4, 0], [44, -36, 0], [14, -40, 0]],
    ramps: [{ at: 90, run: 13, high: 1.9 }, { at: 545, run: 13, high: 1.9 }], patches: [dash(74), dash(300, -3), dash(530, 0)], parcels: [130, 350, 480, 640],
  },
  // Midnight under the desk lamp: narrow tape that glows, corner after corner, and dark all around.
  {
    id: 'lamp', half: 6.2, ground: 'road', laps: 3, soft: 2.6, banked: 0,
    points: [[0, 0, 0], [0, 46, 0], [14, 76, 0], [46, 78, 0], [62, 48, 0], [90, 32, 0], [116, 48, 0], [116, 86, 0], [140, 112, 0], [174, 94, 0], [176, 54, 1.4], [164, 12, 5.6], [152, -30, 5.6], [128, -64, 2.6], [92, -72, 0], [72, -42, 0], [94, -14, 0], [128, -6, 0], [168, -12, 0], [208, -4, 0], [232, -40, 0], [210, -88, 0], [154, -112, 0], [92, -114, 0], [30, -104, 0], [-2, -58, 0]],
    ramps: [{ at: 890, run: 13, high: 1.8 }], patches: [dash(34), dash(300, 0), dash(640, 0), spot('ink', 520, -2.6, 12, 5)], parcels: [90, 260, 450, 620],
  },
];

export default tracks;

/** Every road can be ridden from the beginning; one is handed out at a time. */
export const open = 'all';
export const batch = 1;

/**
 * The score of a road is the points of the best place there, ten for the first, times thirty; the ranking is their sum.
 * Three rounds take about 73 seconds at the least, in a race as the computer rides it.
 */
export const limits = { score: 300, seconds: 35, rank: 'sum' };
