// The ten routes. Each is a row of pieces of 40 metres; build() puts the things of every piece in place.
//
//   -  open fields           u  warm air on one side           U  warm air in the middle, over a row of chimneys
//   p  a pond, cold air above most of the valley, one dry side        P  a pond with warm rocks on that side
//   t  trees                 v  a village: houses, warm air over one of them
//   r  a low ridge           R  a high ridge, its pass far to one side
//   m  mills with a wide gap              b  balloons
import type { Route, Solid } from './rules';

export const ROUTES: string[] = [
  '- U - t u - v - u t -',
  '- u r - U t p u - v - -',
  '- t P - r u v - p U r - -',
  '- U R - u t P v - r u m - -',
  '- v b - P R - U m p u r t - -',
  '- p u R t P b v r - U p R u - -',
  '- r P - m U b R P p v t u r - -',
  '- R u p P b m U r p v r t u - -',
  '- P b R u p r U m P p U b R v - -',
  '- m R P p v b r u p R P t U b P p R u - -',
];
const PIECE = 40;

export function build(level: number): Route {
  const t: Route = { goal: 0, airs: [], solids: [], ridges: [], balloons: [], fish: [] };
  let seed = level * 7177 + 311, side = level % 2 ? 1 : -1;
  const next = (): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  const hard = level / (ROUTES.length - 1), pieces = ROUTES[level].split(' ');
  const warm = (x: number, z: number, len: number, hw: number, lift: number): void => { t.airs.push({ lift, x, z, len, hw }); };
  const fish = (x: number, y: number, z: number): void => { t.fish.push({ x, y, z, got: false }); };
  const solid = (kind: Solid['kind'], x: number, z: number, hw: number, hl: number, h: number): void => { t.solids.push({ kind, x, z, hw, hl, h }); };
  pieces.forEach((what, i) => {
    const z = i * PIECE + 10;
    if (next() < 0.65) side = -side;
    if (what === 'u') { const x = side * (4.5 + next() * 2.5); warm(x, z, 23 - hard * 4, 2.3, 5.4); fish(x, 12, z + 14); }
    if (what === 'U') { warm(0, z, 24 - hard * 4, 2.1, 5.8); fish(0, 13, z + 15); }
    if (what === 'p' || what === 'P') {
      const dry = side * 7.2;
      t.airs.push({ lift: -1.5 - hard * 0.7, x: -side * 2.4, z, len: 26, hw: 7 });
      if (what === 'P') warm(dry, z + 2, 21, 1.8, 5.4);
      fish(dry, what === 'P' ? 11 : 8, z + 14);
    }
    if (what === 't') { for (let k = 0; k < 5; k++) solid('tree', -7 + k * 3.5 + (next() - 0.5) * 1.6, z + 4 + ((k * 7) % 11) * 2, 1.1, 1.1, 4.5 + next() * 2.5); fish((next() - 0.5) * 8, 6 + next() * 3, z + 28); }
    if (what === 'v') {
      for (let k = 0; k < 4; k++) solid('house', (k % 2 ? 1 : -1) * (3 + next() * 4.5), z + 2 + k * 6.5, 1.9, 1.7, 5.4);
      const h = t.solids[t.solids.length - 2];
      warm(h.x, h.z - 8, 19, 2.1, 5.6); fish(h.x, 10, h.z + 3);
    }
    if (what === 'r') { const x = side * (1.5 + next() * 3); t.ridges.push({ z: z + 16, h: 7 + hard * 2, low: 2, x, hw: 1.9 }); fish(x, 4.6, z + 16); }
    if (what === 'R') { const x = side * (4.5 + next() * 2); t.ridges.push({ z: z + 18, h: 11 + hard * 3, low: 3, x, hw: 1.9 - hard * 0.4 }); fish(x, 6, z + 18); }
    if (what === 'm') { const x = side * 3; for (const d of [-1, 1]) solid('mill', x + d * 4.2, z + 14, 1.5, 1.3, 9.5); fish(x, 7.5, z + 14); }
    if (what === 'b') { for (let k = 0; k < 2 + (level > 6 ? 1 : 0); k++) t.balloons.push({ x: side * (k % 2 ? -4 : 3) + (next() - 0.5) * 2, z: z + 4 + k * 11, y: 9 + next() * 4, swing: 1.6, phase: next() * 6 }); fish(-side * 1, 10, z + 9); }
  });
  t.goal = pieces.length * PIECE - 14;
  return t;
}

/** One star for landing on the round lawn, one for the middle of it, one for enough fish. */
export const enough = (t: Route): number => Math.ceil(t.fish.length * 0.7);
export const starsFor = (ring: number, fish: number, need: number): number => (ring > 2 ? 0 : 1 + (ring === 0 ? 1 : 0) + (fish >= need ? 1 : 0));
