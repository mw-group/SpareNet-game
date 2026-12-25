// The machines of Rust Garden: size of the hit box, health and points. Kept by the platform, see main.ts.

import type { FoeKinds } from '../main';

const foes: FoeKinds = {
  roller: { w: 56, h: 40, hp: 2, score: 50, air: false },
  walker: { w: 40, h: 68, hp: 4, score: 100, air: false },
  turret: { w: 48, h: 46, hp: 6, score: 150, air: false },
  drone: { w: 54, h: 36, hp: 2, score: 80, air: true },
  pod: { w: 48, h: 40, hp: 2, score: 50, air: true },
};

export default foes;
