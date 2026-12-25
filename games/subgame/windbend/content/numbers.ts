// The numbers of the motorbikes and of the riders of the computer. The platform keeps this file; it is not part of the
// built game. What the numbers mean is said where they are used: rules.ts and rival.ts.

import type { Numbers } from '../tracks';

const numbers: Numbers = {
  bikes: {
    swift: { id: 'swift', top: 58.5, push: 17.5, hold: 1.05, tilt: 215, weight: 0.8, flair: 1 },
    heron: { id: 'heron', top: 60, push: 16, hold: 1, tilt: 185, weight: 1, flair: 1 },
    boar: { id: 'boar', top: 62.5, push: 14, hold: 0.95, tilt: 150, weight: 1.35, flair: 0.9 },
    marten: { id: 'marten', top: 59, push: 15.5, hold: 0.97, tilt: 195, weight: 0.95, flair: 1.35 },
  },
  skill: [
    { pace: 0.8, gas: 0.86, stray: 1.5, slide: 0, wait: 0.35 },
    { pace: 0.9, gas: 0.95, stray: 0.8, slide: 0.45, wait: 0.18 },
    { pace: 0.985, gas: 1, stray: 0.3, slide: 1, wait: 0.06 },
  ],
};

export default numbers;
