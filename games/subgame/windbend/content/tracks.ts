// The six tracks: their middle lines and what is special about each, in the order of ORDER in tracks.ts. The land around
// them is made from the same numbers in blender/world.py, by way of make-world.mjs. The platform keeps this file; it is not
// part of the built game.

import type { Plan } from '../track';

const tracks: Plan[] = [
  // Along the cliffs past the lighthouse: wide, quick, one hairpin.
  {
    id: 'cape', half: 6, ground: 'road', laps: 3, banked: 0.6,
    points: [[0, 0, 7], [0, 170, 7], [22, 300, 10], [105, 372, 15], [205, 330, 20], [238, 215, 22], [325, 160, 18], [430, 200, 13], [530, 215, 11], [572, 165, 10], [535, 118, 9], [440, 105, 8], [370, 50, 8], [350, -40, 8], [265, -95, 10], [170, -150, 9], [50, -120, 7]],
    ramps: [{ at: 1470, run: 16, high: 1.5 }],
  },
  // Morning fog between old cedars: narrow, wet in the shade, one bend after the other.
  {
    id: 'cedar', half: 5.2, ground: 'road', laps: 3, banked: 0.4,
    points: [[0, 0, 12], [10, 150, 14], [80, 235, 20], [70, 340, 27], [150, 420, 32], [250, 380, 30], [235, 275, 25], [310, 205, 24], [400, 260, 28], [470, 190, 24], [420, 95, 18], [310, 85, 15], [250, 0, 14], [150, -20, 13], [90, -110, 11], [10, -100, 11]],
    patches: [{ from: 330, to: 460, ground: 'wet' }, { from: 900, to: 1040, ground: 'wet' }],
  },
  // Red rocks in the evening: sand, ramps and a long straight.
  {
    id: 'mesa', half: 7, ground: 'dirt', laps: 3, banked: 0.9,
    points: [[0, 0, 10], [0, 130, 10], [0, 260, 11], [-20, 420, 18], [60, 500, 26], [170, 470, 31], [190, 380, 28], [130, 300, 24], [150, 210, 18], [250, 190, 13], [330, 270, 12], [440, 300, 14], [540, 240, 18], [540, 120, 19], [440, 60, 15], [300, 60, 11], [220, -20, 10], [120, -110, 10], [20, -100, 10]],
    ramps: [{ at: 120, run: 18, high: 2.2 }, { at: 1660, run: 16, high: 1.9 }, { at: 1890, run: 18, high: 2.1 }],
  },
  // The harbour on a rainy night: right angles between containers, lamps on the wet road.
  {
    id: 'harbour', half: 6, ground: 'wet', laps: 3, banked: 0.2,
    points: [[0, 0, 4], [0, 100, 4], [0, 195, 4], [8, 224, 4], [36, 232, 4], [130, 232, 4], [215, 232, 5], [244, 240, 6], [252, 268, 7], [252, 328, 9], [260, 354, 10], [288, 362, 10], [376, 362, 8], [404, 354, 7], [412, 326, 6], [412, 232, 4], [404, 206, 4], [376, 198, 4], [334, 196, 4], [306, 188, 4], [298, 160, 4], [298, 84, 4], [290, 56, 4], [262, 48, 4], [194, 48, 4], [166, 40, 4], [158, 12, 4], [158, -56, 4], [146, -90, 4], [110, -104, 4], [44, -104, 4], [10, -92, 4], [0, -60, 4]],
    ramps: [{ at: 330, run: 14, high: 1.3 }],
  },
  // Over the pass in light snow: up in hairpins, down in long sweeps.
  {
    id: 'pass', half: 6.2, ground: 'snow', laps: 3, banked: 0.8,
    points: [[0, 0, 14], [15, 160, 16], [95, 250, 24], [190, 205, 32], [195, 95, 38], [270, 40, 44], [360, 90, 50], [355, 210, 56], [285, 300, 60], [330, 400, 58], [450, 400, 50], [520, 290, 42], [510, 150, 34], [470, 10, 27], [380, -90, 22], [230, -110, 18], [90, -120, 15], [15, -90, 14]],
    ramps: [{ at: 1500, run: 16, high: 1.6 }],
  },
  // Tea terraces under a golden sky: long banked bends that can be ridden with an open throttle.
  {
    id: 'terraces', half: 6.6, ground: 'road', laps: 3, banked: 1,
    points: [[0, 0, 16], [-10, 190, 18], [30, 330, 24], [130, 400, 31], [240, 360, 37], [250, 250, 35], [170, 190, 30], [180, 100, 26], [280, 80, 25], [350, 160, 28], [360, 290, 33], [430, 380, 36], [550, 370, 32], [610, 270, 26], [580, 150, 21], [480, 80, 18], [460, -30, 16], [370, -110, 16], [230, -110, 19], [90, -150, 18], [15, -100, 16]],
    ramps: [{ at: 1180, run: 18, high: 1.6 }, { at: 2190, run: 18, high: 1.7 }],
  },
];

export default tracks;

/** Every road can be ridden from the beginning; one is handed out at a time. */
export const open = 'all';
export const batch = 1;

/**
 * The score of a road is the points of the best place there, ten for the first, times thirty; the ranking is their sum.
 * Three rounds take about 122 seconds at the least, in a race as the computer rides it.
 */
export const limits = { score: 300, seconds: 60, rank: 'sum' };
