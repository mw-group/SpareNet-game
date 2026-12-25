// Star Catcher, the endless night: one picture after the other, and more falls each time.
// After the last one the rules go on by themselves (later() in rules.ts).
// The platform keeps this (docs/内容迁移说明.md); it is not in the game's files.

import type { Night } from '../rules';

const rounds: Night[] = [
  {
    place: 0, goal: 18, every: [1.75, 1.313], speed: [310, 365.8], mix: { rock: 4, big: 1 }, wind: 0, showers: [], chain: 7, comets: true, gifts: true,
    name: ['The Basket', 'かご座', '篮子座'],
    lines: [[[-0.95, 0], [0.95, 0], [0.55, -0.75], [-0.55, -0.75], [-0.95, 0]], [[-0.6, 0], [-0.46, 0.52], [0, 0.78], [0.46, 0.52], [0.6, 0]]],
  },
  {
    place: 1, goal: 20, every: [1.661, 1.246], speed: [331.111, 390.711], mix: { rock: 5, big: 1 }, wind: 0, showers: [0.6], chain: 8, comets: true, gifts: true,
    name: ['The Kite', 'たこ座', '风筝座'],
    lines: [[[0, 0.9], [0.55, 0.25], [0, -0.4], [-0.55, 0.25], [0, 0.9]], [[0, 0.9], [0, -0.4], [0.22, -0.6], [-0.1, -0.78], [0.12, -1]], [[-0.55, 0.25], [0.55, 0.25]]],
  },
  {
    place: 2, goal: 22, every: [1.572, 1.179], speed: [352.222, 415.622], mix: { rock: 4, big: 1 }, wind: -55, showers: [0.6], chain: 9, comets: true, gifts: true,
    name: ['The Cat', 'ねこ座', '小猫座'],
    lines: [[[-0.6, -0.5], [-0.75, 0.1], [-0.7, 0.85], [-0.3, 0.5], [0.3, 0.5], [0.7, 0.85], [0.75, 0.1], [0.6, -0.5], [0, -0.75], [-0.6, -0.5]], [[-0.16, -0.14], [0, -0.26], [0.16, -0.14]]],
  },
  {
    place: 3, goal: 24, every: [1.483, 1.113], speed: [373.333, 440.533], mix: { rock: 4, big: 1.4 }, wind: 0, showers: [0.6], chain: 10, comets: true, gifts: true,
    name: ['The Boat', 'こぶね座', '小船座'],
    lines: [[[-0.9, -0.3], [0.9, -0.3], [0.55, -0.75], [-0.55, -0.75], [-0.9, -0.3]], [[0, -0.3], [0, 0.9], [0.65, -0.08], [0, -0.08]], [[0, 0.7], [-0.5, -0.08], [0, -0.08]]],
  },
  {
    place: 0, goal: 26, every: [1.394, 1.046], speed: [394.444, 465.444], mix: { rock: 3, ice: 1.2 }, wind: 0, showers: [0.6], chain: 10, comets: true, gifts: true,
    name: ['The Fish', 'さかな座', '小鱼座'],
    lines: [[[-0.9, 0], [-0.3, 0.5], [0.35, 0.18], [0.9, 0.55], [0.9, -0.55], [0.35, -0.18], [-0.3, -0.5], [-0.9, 0]], [[-0.5, 0.14], [-0.46, 0.14]]],
  },
  {
    place: 1, goal: 28, every: [1.306, 0.979], speed: [415.556, 490.356], mix: { rock: 3, ice: 1.2, big: 1 }, wind: 55, showers: [0.6], chain: 11, comets: true, gifts: true,
    name: ['The Lighthouse', 'とうだい座', '灯塔座'],
    lines: [[[-0.4, -0.9], [-0.22, 0.35], [0.22, 0.35], [0.4, -0.9], [-0.4, -0.9]], [[-0.22, 0.35], [-0.22, 0.68], [0, 0.95], [0.22, 0.68], [0.22, 0.35]], [[0.4, 0.58], [0.95, 0.78]], [[0.4, 0.44], [0.95, 0.24]]],
  },
  {
    place: 2, goal: 30, every: [1.217, 0.913], speed: [436.667, 515.267], mix: { rock: 3, ice: 2, big: 1 }, wind: 0, showers: [0.6], chain: 12, comets: true, gifts: true,
    name: ['The Fir Tree', 'もみの木座', '枞树座'],
    lines: [[[0, 0.95], [0.42, 0.36], [0.2, 0.36], [0.62, -0.14], [0.32, -0.14], [0.8, -0.65], [-0.8, -0.65], [-0.32, -0.14], [-0.62, -0.14], [-0.2, 0.36], [-0.42, 0.36], [0, 0.95]], [[-0.12, -0.65], [-0.12, -0.95], [0.12, -0.95], [0.12, -0.65]]],
  },
  {
    place: 3, goal: 32, every: [1.128, 0.846], speed: [457.778, 540.178], mix: { rock: 3, fire: 1.8 }, wind: 0, showers: [0.6], chain: 12, comets: true, gifts: true,
    name: ['The Rabbit', 'うさぎ座', '兔子座'],
    lines: [[[-0.45, -0.6], [-0.6, -0.15], [-0.35, 0.2], [-0.5, 0.9], [-0.2, 0.85], [-0.06, 0.25], [0.06, 0.25], [0.2, 0.85], [0.5, 0.9], [0.35, 0.2], [0.6, -0.15], [0.45, -0.6], [0, -0.8], [-0.45, -0.6]], [[-0.12, -0.3], [0, -0.4], [0.12, -0.3]]],
  },
  {
    place: 0, goal: 32, every: [1.039, 0.779], speed: [478.889, 565.089], mix: { rock: 3, fire: 1.5, ice: 1, big: 1 }, wind: -55, showers: [0.6], chain: 13, comets: true, gifts: true,
    name: ['The Mitten', 'てぶくろ座', '手套座'],
    lines: [[[-0.38, -0.88], [-0.5, 0.2], [-0.4, 0.72], [-0.05, 0.9], [0.28, 0.7], [0.34, 0.1], [0.66, 0.36], [0.85, 0.12], [0.42, -0.45], [0.38, -0.88], [-0.38, -0.88]], [[-0.42, -0.55], [0.4, -0.55]]],
  },
  {
    place: 1, goal: 32, every: [0.95, 0.712], speed: [500, 590], mix: { rock: 3, fire: 1.5, ice: 1.3, big: 1.2 }, wind: 0, showers: [0.6], chain: 15, comets: true, gifts: true,
    name: ['The Key', 'かぎ座', '钥匙座'],
    lines: [[[-0.1, 0.1], [-0.28, 0.5], [-0.65, 0.5], [-0.88, 0.1], [-0.65, -0.3], [-0.28, -0.3], [-0.1, 0.1], [0.92, 0.1], [0.92, -0.35]], [[0.6, 0.1], [0.6, -0.28]]],
  },
  {
    place: 2, goal: 32, every: [0.95, 0.712], speed: [508, 599.44], mix: { rock: 3, fire: 1.5, ice: 1.3, big: 1.2 }, wind: 0, showers: [0.6], chain: 15, comets: true, gifts: true,
    name: ['The Whale', 'くじら座', '鲸鱼座'],
    lines: [[[0.7, 0.1], [0.4, -0.38], [-0.3, -0.58], [-0.8, -0.38], [-0.95, 0], [-0.72, 0.36], [-0.2, 0.45], [0.35, 0.16], [0.7, 0.1], [0.82, 0.45], [1, 0.6]], [[0.82, 0.45], [0.6, 0.66]], [[-0.4, 0.5], [-0.44, 0.78], [-0.66, 0.92]], [[-0.44, 0.78], [-0.24, 0.94]]],
  },
  {
    place: 3, goal: 32, every: [0.95, 0.712], speed: [516, 608.88], mix: { rock: 3, fire: 1.5, ice: 1.3, big: 1.2 }, wind: 55, showers: [0.6], chain: 15, comets: true, gifts: true,
    name: ['The Great Bear', 'おおぐま座', '大熊座'],
    lines: [[[-0.97, 0.12], [-0.72, 0.4], [-0.58, 0.6], [-0.42, 0.42], [0.1, 0.56], [0.7, 0.42], [0.88, 0], [0.82, -0.8], [0.54, -0.8], [0.48, -0.28], [-0.1, -0.3], [-0.14, -0.8], [-0.42, -0.8], [-0.46, -0.14], [-0.76, -0.1], [-0.97, 0.12]]],
  },
];
export default rounds;

export const batch = 2;
// The most points up to the end of a round: every star in a long chain, and many stones dashed through. The last entry
// stands for everything after it as well. Three hits in a row take longer than four seconds.
let sum = 0;
export const limits = rounds.map((n, i) => { sum += n.goal * 50 + 1100; const most = i === rounds.length - 1 ? sum + 80000 : sum; return { score: most, rank: most, seconds: 4 }; });
