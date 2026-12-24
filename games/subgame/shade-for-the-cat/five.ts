// Written by five-make.mjs. Five things in this order, a whole day of shade; `way` is one that works.
import type { Kind, Name } from './yard';
export interface Five { cats: { name: Name; x: number }[]; things: Kind[]; way: number[] }
export const FIVE: Five[] = [
  { cats: [{ name: 'sesame', x: 0.2 }], things: ['stool', 'stool', 'plank', 'plank', 'tub'], way: [-2.4, 1.8, -2.1, -0.9, 0.6] },
  { cats: [{ name: 'sesame', x: 1.3 }], things: ['mat', 'crate', 'crate', 'plank', 'mat'], way: [-0.9, 3, 3.1, 0, -1.1] },
  { cats: [{ name: 'tofu', x: -0.4 }], things: ['mat', 'stool', 'crate', 'plank', 'crate'], way: [2.1, 1.3, -2.3, -1.7, -0.8] },
  { cats: [{ name: 'persimmon', x: 0.1 }], things: ['plank', 'mat', 'plank', 'plank', 'broom'], way: [2.6, -1.8, 1.5, 2.4, 2.1] },
  { cats: [{ name: 'tofu', x: -1.3 }], things: ['plank', 'tub', 'stool', 'stool', 'mat'], way: [1.1, -3.4, -3, -0.3, -0.7] },
  { cats: [{ name: 'sesame', x: -0.6 }], things: ['broom', 'plank', 'mat', 'broom', 'mat'], way: [1.9, -3, -1.5, 0.5, -0.8] },
  { cats: [{ name: 'sesame', x: -1.4 }, { name: 'sesame', x: 1.9 }], things: ['crate', 'plank', 'plank', 'broom', 'broom'], way: [0.1, -0.5, 1, -3.1, 3.4] },
  { cats: [{ name: 'sesame', x: -1.4 }, { name: 'tofu', x: 1.6 }], things: ['crate', 'stool', 'plank', 'tub', 'broom'], way: [3.1, 0.1, -0.3, 1.2, -2.8] },
  { cats: [{ name: 'tofu', x: -1.9 }, { name: 'tofu', x: 1.5 }], things: ['broom', 'stool', 'plank', 'mat', 'broom'], way: [3.2, -0.2, 0.2, -1.1, -3.2] },
  { cats: [{ name: 'sesame', x: -0.8 }, { name: 'persimmon', x: 0.8 }], things: ['plank', 'stool', 'plank', 'plank', 'plank'], way: [-3.3, 2.2, -2.6, -1.3, -0.5] },
  { cats: [{ name: 'sesame', x: -1.8 }, { name: 'persimmon', x: 1.6 }], things: ['tub', 'mat', 'plank', 'stool', 'plank'], way: [-0.1, -3.7, 0.4, 3.1, -3] },
  { cats: [{ name: 'tofu', x: -1.6 }, { name: 'sesame', x: 1.3 }], things: ['stool', 'plank', 'mat', 'broom', 'crate'], way: [-0.2, 0.1, -1, -3.1, 2.9] },
  { cats: [{ name: 'tofu', x: -1.8 }, { name: 'sesame', x: 1.7 }], things: ['plank', 'plank', 'tub', 'mat', 'plank'], way: [4.3, 3, -0.1, -3.7, -0.6] },
  { cats: [{ name: 'sesame', x: -1.3 }, { name: 'tofu', x: 1.5 }], things: ['stool', 'broom', 'crate', 'plank', 'plank'], way: [0.1, 2.5, -3.2, 0.5, -0.8] },
  { cats: [{ name: 'tofu', x: -1.3 }, { name: 'tofu', x: 1.5 }], things: ['stool', 'plank', 'tub', 'tub', 'broom'], way: [0.1, -0.3, -3.1, 0.6, 2.5] },
  { cats: [{ name: 'persimmon', x: -1.7 }, { name: 'tofu', x: 2 }], things: ['tub', 'plank', 'broom', 'plank', 'broom'], way: [0.3, -0.4, 3.3, 0.6, -3.6] },
  { cats: [{ name: 'tofu', x: -1.5 }, { name: 'sesame', x: 1.5 }], things: ['crate', 'plank', 'plank', 'crate', 'stool'], way: [0, -0.4, 1, -3, 3] },
  { cats: [{ name: 'tofu', x: -1.6 }, { name: 'sesame', x: 2.2 }], things: ['stool', 'plank', 'plank', 'plank', 'broom'], way: [3.7, -4.1, 3.2, -2.8, 1] },
  { cats: [{ name: 'sesame', x: -1.7 }, { name: 'tofu', x: 1.8 }], things: ['stool', 'tub', 'broom', 'plank', 'tub'], way: [-3.1, 0, 2.8, 0.3, -1.2] },
  { cats: [{ name: 'sesame', x: -1.4 }, { name: 'persimmon', x: 1.5 }], things: ['stool', 'plank', 'stool', 'plank', 'stool'], way: [0.1, 0.6, 3.2, -0.7, -3.1] },
];
