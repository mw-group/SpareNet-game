// The numbers of the karts and of the riders of the computer. The platform keeps this file; it is not part of the
// built game. What the numbers mean is said where they are used: rules.ts and rival.ts.

import type { Numbers } from '../tracks';

const numbers: Numbers = {
  karts: {
    light: { id: 'light', top: 26.75, push: 18.5, turn: 1.05, flair: 1, weight: 0.75 },
    even: { id: 'even', top: 27.2, push: 17, turn: 1, flair: 1, weight: 1 },
    heavy: { id: 'heavy', top: 27.8, push: 14.5, turn: 0.95, flair: 0.95, weight: 1.45 },
    nimble: { id: 'nimble', top: 26.9, push: 17, turn: 1.02, flair: 1.3, weight: 0.9 },
  },
  skill: [
    { pace: 0.85, cap: 0.885, gas: 1, stray: 1.7, slide: 0, think: 3.5, wait: 0.4 },
    { pace: 0.95, cap: 0.925, gas: 1, stray: 0.9, slide: 0.55, think: 2, wait: 0.2 },
    { pace: 1, cap: 0.94, gas: 1, stray: 0.35, slide: 1, think: 0.9, wait: 0.06 },
  ],
  chance: {
    note: [4, 2, 0, 0], ink: [4, 2, 0, 0], bubble: [3, 2, 1, 0], eraser: [3, 4, 2, 0], band: [1, 3, 4, 3], plane: [0, 3, 3, 2], clip: [0, 2, 4, 3], key: [0, 0, 1, 4],
  },
};

export default numbers;
