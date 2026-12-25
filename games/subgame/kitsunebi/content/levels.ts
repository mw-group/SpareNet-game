// The levels of Foxfire Festival, from left to right as main.ts reads them (see "Levels" there). The platform
// keeps them; they are not part of the built game.

import type { Level, LevelInfo } from '../main';

const levels: Level[] = [
  {
    drain: 0.017,
    par: 75,
    segments: [
      [15, 3, '@3 t1 h7,3.4,0 l5,5,8 *9,0.7 *10,0.7 *11,0.7 s13'],
      [5, 4, 'h2,3.4,1 *1,1.2 *2,1.6 *3,1.2'],
      [4, 5, '*1,0.8 *2,0.8 t3'],
      [9, 3, 's3 l1,5,7 *4,0.7 *5,0.7 *6,0.7'],
      [2, 0, '*0,1.8 *1,1.8'],
      [10, 3, 'h5,3.4,2 *3,0.7 *5,0.7 *7,0.7 t8'],
      [3, 0, '*0,1.7 *1,2.2 *2,1.7'],
      [14, 3, 'h5,3.4,3 U8 b1 l3,5,9 *10,0.7 *11,0.7'],
      [15, 3, '=2,2,4 *3,2.7 *4,2.7 =7,4,4 M8.5,4.8 *7,4.7 *10,4.7 b0 U11'],
      [11, 3, 'C5 h5,3.4,6 t8'],
      [10, 3, 'h5,3.4,4 *4,0.7 *7,0.7'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [9, 3, 'b2 ^5 ^6 *5,2 *6,2 l1,5,6'],
      [8, 3, 'U4 *3,0.7 *6,0.7'],
      [7, 3, 'D4 h3,3.4,5 *4,2.4 *4,3.4 *4,4.4'],
      [8, 7, 'M1,3.2 *3,0.7 *4,0.7 *5,0.7 t6'],
      [4, 5, '*1,0.7 *2,0.7'],
      [3, 0, '*1,1.8'],
      [10, 3, 'U4 U7 b1 *5,2.2'],
      [4, 0, '=1,1,2 *1,1.8 *2,1.8'],
      [6, 3, '=1,3,3 M2,3.8 *4,0.7'],
      [14, 3, 'l1,5,9 s2 s5 *3,0.7 *4,0.7 *5,0.7 G9'],
    ],
  },
  {
    drain: 0.019,
    par: 85,
    segments: [
      [12, 3, '@3 s2 s6 l1,5,10 *7,0.7 *8,0.7 *9,0.7'],
      [6, 0, '=1,1,2 =4,2,2 *1,1.8 *2,1.8 *4,2.8 *5,2.8'],
      [9, 4, 'U5 s2 *3,0.7 *7,0.7'],
      [8, 0, 'x4,0.4,2 *2,2 *4,2 *6,2'],
      [10, 3, 'b1 W5,1.6 *4,0.7 *5,0.7 *6,0.7 t8'],
      [16, 3, '=1,2,4 =6,4,4 =11,2,4 *2,2.7 *3,2.7 *7,4.7 *8,4.7 *12,2.7 *13,2.7 M8,6 ^6 ^7 ^8 ^9 b0 t15'],
      [7, 3, 'C3 t5'],
      [7, 0, 'x3,0.2,2 W3,3.2 *1,1.8 *5,1.8'],
      [8, 3, 'D4 s1 *4,2.4 *4,3.6 *4,4.8'],
      [9, 8, 'U5 *2,0.7 *3,0.7 *7,0.7 l1,4,7'],
      [6, 0, 'M3,1.7 *1,1.6 *5,1.2 =2,-3,3'],
      [10, 4, 'U3 U7 b8 *5,2.2'],
      [5, 0, 'y2,1,2 *2,3'],
      [8, 7, 'W4,1.7 *2,0.7 *5,0.7 t7'],
      [7, 3, 'C2 *4,0.7 *5,0.7'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [12, 3, '^3 ^4 U8 *3,2 *4,2 =6,3,3 M7,3.8 t10'],
      [9, 0, '=1,1,2 x5,1,1.5 *1,1.8 *2,1.8 *5,2.4'],
      [16, 3, 'l1,5,12 s2 s5 s8 *3,0.7 *4,0.7 *5,0.7 *6,0.7 G12'],
    ],
  },
  {
    drain: 0.021,
    par: 95,
    segments: [
      [10, 3, '@3 b1 b5 *6,0.7 *7,0.7'],
      [3, 4, '*1,0.7'],
      [3, 5, '*1,0.7'],
      [7, 6, 'U4 b2 *5,2.2'],
      [4, 0, '*0,1.8 *1,2.2 *2,2.2 *3,1.8'],
      [9, 6, '^4 W6,2 *4,2 b8'],
      [4, 0, 'y1.5,1,2 *1.5,3.4'],
      [7, 9, 'C3 t5 *5,0.7'],
      [7, 0, 'x3,0,2 W3,2.8 *1,1.8 *3,1.8 *5,1.8'],
      [8, 8, 'U3 U6 b1 =2,3,3 M3,3.8 *5,2.2'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [7, 8, 'D4 ^5 *4,2.4 *4,3.6 *4,4.8'],
      [8, 13, 'U4 b2 *2,0.7 *6,0.7 t7'],
      [9, 0, '=1,-1,2 =4,-3,2 =7,-1,1 W5,0.5 *1,-0.2 *4,-2.2 *5,-2.2 M5,-1'],
      [8, 11, 'C3 *5,0.7 *6,0.7 b7'],
      [3, 12, '^1 *1,2'],
      [4, 13, 'U2 *2,2.2'],
      [10, 0, 'x2,0,1.5 x7,1,1.5 W5,3 *2,1.8 *5,2.2 *7,2.6'],
      [6, 14, '^3 *3,2 b1'],
      [6, 0, '=2,1,2 *2,1.8 *3,1.8 M3,4'],
      [16, 14, 'l1,5,12 s2 s5 *3,0.7 *4,0.7 *5,0.7 *6,0.7 G11'],
    ],
  },
];

export default levels;

export const index: LevelInfo[] = [
  { name: { ja: '参道', en: 'Lantern Road', zh: '参道' } },
  { name: { ja: '屋台通り', en: 'Stall Street', zh: '摊贩街' } },
  { name: { ja: '石段', en: 'Stone Stairs', zh: '石阶' } },
];

/** One level at a time: the next one leaves the platform only when it is open. */
export const batch = 1;

/** The most points a level can bring. */
const most = levels.map((level) => {
  let once = 0;
  for (const [, , text] of level.segments) {
    for (const word of text.split(' ')) {
      if (word[0] === '*') once += 50;                                                     // a firefly at the highest combo
      if (word[0] === 'U' || word[0] === 'W') once += 50;                                  // a ghost
      if (word[0] === 'l') once += 5 * (Math.round(Number(word.split(',')[2]) / 1.5) + 1); // hanging lanterns
    }
  }
  // After a lantern continue the rest of the level is there again, hence more than once. Masks, flame and time count once.
  return once * 3 + 3 * 200 + 500 + level.par * 10;
});

/** Going on from the last lantern takes about ten seconds to the goal at full speed, and that is a play of its own. */
export const limits = most.map((score) => ({ score, seconds: 5, rank: 'sum' }));
