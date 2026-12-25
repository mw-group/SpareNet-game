// The levels of Clockwork Chick, from left to right as main.ts reads them (see "Levels" there). The platform keeps
// them; they are not part of the built game.

import type { Level, LevelInfo } from '../main';

const levels: Level[] = [
  {
    theme: 0, par: 45,
    segments: [
      [13, 3, '@2 h6,3.6,0 g8,0.6,4 d4 l11'],
      [7, 4, 'g1,0.6,4 d5'],
      [13, 3, 'h4,3.8,1 m8 g3,0.6,3 l1'],
      [3, 0, 'g0,1.6,3,0.8'],
      [13, 3, 'b4,0,1,1 b7,0,2,2 g7,2.6,2 m11 k7.5,4.2'],
      [8, 5, 'h5,3.4,2 g1,0.6,4 d2'],
      [4, 0, 'g0,1.6,4,1.2'],
      [12, 5, 'C3 m10 =4,2.4,4 g4,3,4 l11'],
      [4, 3, 'k1.5,0.8'],
      [10, 5, 't4,0,2 g3.4,2.2,3,0.5 m8 d1'],
      [4, 0, 'g0,1.6,4,1.2 k1.5,4'],
      [12, 4, 'm5 m8 g3,0.6,5 l10'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 0, par: 60,
    segments: [
      [11, 3, '@2 d5 g5,0.6,4 l8'],
      [10, 5, 'h3,3.6,3 b6,0,2,1 g5.5,1.8,3'],
      // The way on leads down: through the crates in the shaft and along the tunnel.
      [2, 1, 'b0,0,2,4'],
      [10, 1, 'B0,2.6,8,5.4 g1,0.6,7 l4'],
      [9, 3, 'C2 m5 g3,0.6,4'],
      [9, 5, 'h4,3.6,4 s6 g2,0.6,2'],
      [3, 0, 'g0,1.6,3,0.8'],
      [14, 5, 'B3,0,1,1 b4,0,1,2 b5,0,1,3 k5,3.8 s9 s11 g8,2.8,4 l1'],
      [2, 1, 'b0,0,2,4 k0.5,0.8'],
      [9, 1, 'B0,2.6,7,5.4 m5 g1,0.6,5'],
      [8, 3, 'b3,0,2,2 k3.5,4.4 H6,0.7'],
      [4, 0, 'g0,1.6,4,1'],
      [13, 4, 'm3 s6 m9 b11,0,1,1 l5'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 0, par: 60,
    segments: [
      [13, 3, '@2 h6,3.6,5 j10 g10,2,3,0 l4'],
      [10, 7, 'g1,0.6,4 m6 d3'],
      [6, 3, 'j1.5 g2,4.5,4,0.6'],
      [9, 7, 'm4 l7 g2,0.6,3'],
      [4, 0, 'g0,1.6,4,1'],
      [10, 5, 'C2 h5,3.6,6 j7 k7,7.4 g3.5,0.6,2'],
      [9, 9, 'm4 g2,0.6,5 d7'],
      [7, 4, 't1,0,2 j5.5 g5,2,1'],
      [10, 8, 's4 s7 H9,0.7 l2'],
      [3, 0, ''],
      [8, 5, 'b1,0,2,2 k1.5,3.4 j6'],
      [8, 9, 'm3 m5 g1,0.6,6'],
      [5, 0, 'g0,1.6,5,1.2'],
      [8, 7, 'j5 k5,8 g1,0.6,3'],
      [12, 4, 'G7 d3 l10'],
    ],
  },
  {
    theme: 1, par: 65,
    segments: [
      [10, 3, '@2 g5,0.6,4 l7'],
      [12, 4, 'v2,0,8,1 g3,0.6,5 m10'],
      [4, 0, 'g0,1.6,4,1'],
      [14, 4, 'v2,0,9,-1 t6,0,1 g4,0.6,2 g8,0.6,3 l12'],
      [12, 3, 'o11,3.2,2.4 b4,0,1,1 g6,0.6,4'],
      [6, 0, 'x2.5,0,1.6 g0,2,6,0.8'],
      [9, 4, 'C2 =5,2.4,3 k6,3.2 m6'],
      [14, 6, 'v1,0,11,-1 o13,3.4,2.2 g2,0.6,4 =5,2.4,3 k6,4.8'],
      [6, 0, 'y1.6,-1,1.6 y4.2,0.4,1.6 g0,2.6,6,0.4'],
      [13, 6, 'v1,0,10,1 t5,0,1 t9,0,1 g6,0.6,2 s11'],
      [5, 0, 'g0,1.6,5,1.2'],
      [11, 5, 'b3,0,2,2 m7 m9 H4,2.8 l1'],
      [2, 1, 'b0,0,2,4 k0.5,0.8'],
      [8, 1, 'B0,2.6,6,5.4 v0,0,6,1 g1,0.6,4'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 1, par: 60,
    segments: [
      [11, 4, '@2 h7,3.6,7 g4,0.6,3 l5'],
      [8, 0, 'p2,0.6,0 p5,1,0 g0,2,8,1'],
      [9, 5, 'm5 g2,0.6,4 d7'],
      [9, 0, 'p1.6,0.8,0.8 p4.4,1.4,0.8 p7.2,0.8,0.8 g0,2.6,9,0.6'],
      [10, 5, 'C2 s6 o9,3.4,2.8 g3,0.6,3'],
      [6, 0, 'p2.6,0.6,1.4 k2.6,3.8'],
      [8, 4, 'j5 g5,2,3,0'],
      [7, 8, 'm3 g1,0.6,5'],
      [10, 0, 'p2,0,1 x5,-1.5,1.4 p8,-0.6,1 g0,1,10,0.6 k8,3'],
      [11, 5, 'b2,0,2,2 s6 H3,2.8 m9 l5'],
      [9, 0, 'p2,1.2,0 p4.6,2.2,0 p7,1.4,0 k4.6,5.2 g0,3,9,1.2'],
      [13, 5, 'G8 d3 l11'],
    ],
  },
  {
    theme: 0, par: 45,
    segments: [
      [12, 3, '@3 l5 g7,0.6,4'],
      [12, 3, 'V1 b6,0,1,1 g3,0.6,3 g8,0.6,3'],
      [6, 4, 'g1,0.6,4'],
      [3, 0, 'g0,1.6,3,0.8'],
      [14, 4, 'm4 b8,0,1,2 k8,3.6 g10,0.6,3 l2'],
      [8, 3, 'g1,0.6,5'],
      [4, 0, 'g0,1.6,4,1'],
      [14, 4, 'C2 t6,0,1 m10 g5,2.2,3,0.6'],
      [8, 6, 'g1,0.6,5 =3,2.4,3 k4,3.2'],
      [5, 0, 'g0,1.6,5,1.2'],
      [14, 5, 'b4,0,1,1 m7 b10,0,1,2 g11,0.6,2 l1'],
      [3, 0, ''],
      [12, 4, 'j9 g2,0.6,4 g9,2.4,2'],
      [9, 8, 'g1,0.6,6 k7,2.6'],
      [4, 0, 'g0,1.6,4,1'],
      [10, 7, 'm5 E8 l7'],
      [13, 4, 'G8 d4 l11 H2,0.7'],
    ],
  },
  {
    theme: 2, par: 85,
    segments: [
      [11, 3, '@2 g5,0.6,4 l8'],
      [8, 5, 'm4 b6,0,1,1 g1,0.6,3'],
      [6, 0, 'x2.6,0.6,1.5 g0,2.4,6,0.8'],
      [10, 6, 's5 s7 g3,2.4,4,0.4 j9'],
      [9, 10, 'm3 v4,0,4,-1 g1,0.6,5'],
      [8, 0, 'p2,0.4,0.6 p5.4,0.8,0.6 k5.4,3.6 g0,2,8,1'],
      [12, 9, 'C2 o11,3.4,2.4 b5,0,1,2 g6,0.6,3'],
      [2, 3, 'b0,0,2,6'],
      [9, 3, 'B0,2.6,8,3.4 v1,0,7,-1 g1,0.6,6 k7,1.6'],
      [8, 5, 'm3 H5,0.7 j6.4 h2,3.8,6'],
      [9, 11, 's4 g1,0.6,6'],
      [6, 0, 'y1.6,-1,1.8 y4.4,0.4,1.8 g0,2.4,6,0.4'],
      [12, 10, 'C2 t5,0,2 t8.5,0,2 p7,3.2,1.5 g5,2.6,4 l10'],
      [9, 0, 'p1.6,0.8,0.8 p4.4,1.6,0.8 p7.2,1,0.8 k4.4,4.6 g0,2.4,9,1.2'],
      [10, 11, 'm3 s6 m8 g2,0.6,5'],
      [15, 9, 'G9 d3 l12'],
    ],
  },
];

export default levels;

export const index: LevelInfo[] = [
  { name: { ja: 'おもちゃの棚', en: 'Toy Shelf', zh: '玩具架' } },
  { name: { ja: '木箱の街', en: 'Crate Town', zh: '木箱街' } },
  { name: { ja: 'びっくり箱', en: 'Jack-in-the-Box', zh: '惊吓盒' } },
  { name: { ja: 'ベルトの道', en: 'Conveyor Road', zh: '传送带路' } },
  { name: { ja: '紙ひこうき便', en: 'Paper Plane Post', zh: '纸飞机航线' } },
  { name: { ja: 'おそうじの時間', en: 'Cleaning Time', zh: '大扫除' } },
  { name: { ja: 'オルゴールの塔', en: 'Music Box Tower', zh: '八音盒之塔' } },
];

/** One level at a time: the next one leaves the platform only when it is open. */
export const batch = 1;

/** More points than a level can bring in any honest play. */
const most = levels.map((level) => {
  let once = 0;
  for (const [, , text] of level.segments) {
    for (const word of text.split(' ')) {
      const [, , extra, extra2] = word.split(',').map(Number);
      if (word[0] === 'g') once += 10 * extra;             // gears
      if (word[0] === 'b') once += 20 * extra * extra2;    // crates
      if (word[0] === 'm') once += 100 * 8;                // a mouse, at the end of the longest chain
      if (word[0] === 's') once += 150 * 8;                // a beetle, the same
      if (word[0] === 'l') once += 10;                     // a lamp
      if (word[0] === 'p') once += 30;                     // a paper plane
      if (word[0] === 'k') once += 300;                    // a winding key
      if (word[0] === 'H') once += 100;                    // a heart
    }
  }
  // After an alarm clock the rest of the level is there again, hence more than once. Then the sweeper, the hearts,
  // the time, and room for the marbles, which never stop coming.
  return once * 3 + 500 + 800 + level.par * 20 + 6000;
});

/** The shortest way from an alarm clock to the music box takes about eight seconds at full speed. */
export const limits = most.map((score) => ({ score, seconds: 4, rank: 'sum' }));
