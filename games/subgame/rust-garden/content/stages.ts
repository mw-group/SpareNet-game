// The stages of Rust Garden, from left to right as main.ts reads them (see "Stages" there). The platform keeps
// them; they are not part of the built game.

import type { Stage, StageInfo } from '../main';

const stages: Stage[] = [
  {
    par: 130,
    boss: { name: { ja: '刈込機 ガリガリ', en: 'Hedge Crusher', zh: '绿篱粉碎机' }, hp: 100 },
    segments: [
      [16, 3, '@3 p1 h7,4,0 q9 r12 r14'],
      [8, 4, 'd6,3 p6 h4,4,1'],
      [13, 3, 'c5,4,1 h5,5.6,2 p1 r8 q7'],
      [2, 0, ''],
      [15, 3, '=3,2.2,4 t9 p13 w12'],
      [5, 0, '=1,1,3 d3,4.5'],
      [12, 4, 'w6 t9 q2 p4 h2,4,3'],
      [10, 3, 'C3 p6 q8'],
      [18, 3, 'W2,0,0,6 =5,2.2,4 =10,4.2,4 t12,4.2 p1 p15'],
      [6, 0, 'x2.5,0.8,1.4'],
      [13, 5, 'w5 t9 c6,3.8,2 w11 p2'],
      [11, 3, 'r3 r5 r7 q9 d8,4.4'],
      [4, 0, '=1,1,2'],
      [18, 3, 'W3,0,1,3 =4,2.2,3 =9,2.2,3 =13,4.2,3 c12,6,3 q2'],
      [8, 3, 'C3 c5,4,0 p6'],
      [22, 3, 'B1 =4,2.3,4 =12,2.3,4'],
    ],
  },
  {
    par: 160,
    boss: { name: { ja: '総管理機 ミズマキ', en: 'The Overwaterer', zh: '浇水总机' }, hp: 115 },
    segments: [
      [14, 3, '@3 v1 c8,4,1 r11 v12'],
      [10, 3, 'j3,0,0 j6,0,0.8 h4,4.4,5 t9'],
      [6, 0, '=0.5,1,2 =3.5,2.4,2 d3,5'],
      [12, 5, 'w5 w9 v3 d7,4.2'],
      [9, 7, '=-5,-0.6,3 t6 v2 c4,3.6,2'],
      [8, 0, 'x2,0,1.5 x6,-1.6,1.5 d4,3.4'],
      [12, 5, 'C2 v4 j7,0,0 j9,0,0.6 r11'],
      [18, 3, 'W2,0,2,3 =3,2.2,4 =8,4.2,4 =13,2.2,3 t9,4.2 v1 v16 h4,4.6,4'],
      [6, 0, 'y1.5,1,1.6 y4.5,2.6,1.6'],
      [12, 7, 'w5 t10 v2 c6,3.6,3'],
      [7, 4, 'j2,0,0 j5,0,0.9 r4'],
      [16, 3, 'W2,0,1,4 =4,2.2,4 =10,2.2,4 d8,4.4 v7'],
      [5, 0, 'x2,0.8,1.2 d2,4.8'],
      [10, 5, 't4 t8 w6 q2 =3,2.2,4'],
      [9, 3, 'C3 c6,4,0 c8,4.4,1 v1'],
      [22, 3, 'B1 =3,2.3,4 =13,2.3,4'],
    ],
  },
];

export default stages;

export const index: StageInfo[] = [
  { name: { ja: '朝の温室', en: 'Morning Glasshouse', zh: '清晨温室' } },
  { name: { ja: 'ボイラー棟', en: 'Boiler House', zh: '锅炉房' } },
];

/** One stage at a time: the next one leaves the platform only when it is open. */
export const batch = 1;

/** More points than a stage can bring in any honest play. */
const most = stages.map((stage) => {
  let once = 0;
  for (const [, , text] of stage.segments) {
    for (const word of text.split(' ')) {
      if ('rwtdcq'.includes(word[0])) once += 200;                    // a machine, a pod with its seed, a pot
      if (word[0] === 'W') once += 100 * Number(word.split(',')[3]);  // a wave
    }
  }
  // After a flag the rest of the stage is there again, hence more than once. Then the machine at the end, the hearts,
  // the time, and room for the small machines the last one calls in for as long as the fight goes on.
  return once * 3 + 3000 + 1500 + stage.par * 20 + 10000;
});

/** Going on from the last flag means crossing the arena and beating the machine: well over ten seconds. */
export const limits = most.map((score) => ({ score, seconds: 6, rank: 'sum' }));
