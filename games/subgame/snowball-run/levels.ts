// The twelve slopes. Each is a row of short pieces; build() puts the things of every piece in place.
//
//   x   powder on one side, warm stones on the other: the place to choose a size
//   s   powder only        w   warm stones only
//   F   a wooden fence beside a narrow gate      I   an ice wall beside a narrow gate
//       followed by what waits in the gate: 1 to 9 bells, or g for three golden ones and some bells
//   c   crates to break    b   bells in tight bends    r   rocks to steer around    -   nothing
import type { Block, Slope } from './rules';

const HALF = 6;

/** `best` is what a good run brings; it comes from `node check-levels.mjs --tune`. */
interface Plan { row: string; speed: number; body: [number, number]; best: number }

const BIG: [number, number] = [1.55, 2];
const MIDDLE: [number, number] = [1.05, 1.4];
const SMALL: [number, number] = [0.5, 0.85];

export const PLANS: Plan[] = [
  { row: '- b s c F2 s r F1 c b', speed: 13, body: BIG, best: 350 },
  { row: '- s F2 c w b Fg r s F1 w b', speed: 13.5, body: SMALL, best: 490 },
  { row: '- x F2 c x Fg b x I2 r c x Fg b s F2', speed: 14, body: BIG, best: 500 },
  { row: '- s I2 r x Fg b s c F2 x I2 b w', speed: 14.5, body: SMALL, best: 470 },
  { row: '- x Fg r x I2 c x b Fg r x F2 c b x', speed: 15, body: MIDDLE, best: 540 },
  { row: '- s c F2 x I2 w b Fg r x c I1 x Fg F9 x', speed: 15, body: BIG, best: 700 },
  { row: '- x Fg r x I2 c x Fg b x c I2 r x Fg b s', speed: 15.5, body: BIG, best: 790 },
  { row: '- s F2 c I2 x b Fg r x I1 c x Fg c s I2 w', speed: 15.5, body: SMALL, best: 630 },
  { row: '- s I2 c x b Fg r x F2 I2 r x Fg b x I2 c x', speed: 16, body: MIDDLE, best: 660 },
  { row: '- x Fg b x I2 r c x Fg r x F2 I2 x b Fg F9 x I2 x', speed: 16.5, body: SMALL, best: 1000 },
  { row: '- s F2 I2 r x b Fg x c I2 r x Fg F9 b x I2 c r x Fg s', speed: 17, body: BIG, best: 1010 },
  { row: '- x I2 c x b Fg r x I2 F2 x Fg b r x c I2 x F9 Fg r x I2 x', speed: 17.5, body: MIDDLE, best: 930 },
];

const HOLE = 1.25; // half the gap of a narrow gate
const PATCH = 25;

export function build(level: number): Slope {
  const plan = PLANS[level], s: Slope = { half: HALF, length: 0, speed: plan.speed, start: 0.75, body: plan.body, blocks: [], patches: [], bells: [] };
  let seed = level * 7919 + 13;
  const next = (): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  let z = 12, side = next() < 0.5 ? -1 : 1;
  const gap = plan.speed * 0.75; // time to look and move between two pieces
  const block = (kind: Block['kind'], x: number, at: number, hw: number, hl: number): void => { s.blocks.push({ kind, x, z: at, hw, hl }); };
  const lane = HALF / 2;

  for (const piece of plan.row.split(' ')) {
    if (next() < 0.55) side = -side;
    const what = piece[0];
    if (what === '-') z += 6;
    else if (what === 'x' || what === 's' || what === 'w') {
      if (what !== 'w') s.patches.push({ warm: false, x: side * lane, z0: z, z1: z + PATCH, hw: lane - 0.35 });
      if (what !== 's') s.patches.push({ warm: true, x: -side * lane, z0: z, z1: z + PATCH, hw: lane - 0.35 });
      z += PATCH;
    } else if (what === 'F' || what === 'I') {
      // The gate lies towards one side; the fence fills the wide rest.
      const door = side * (HALF - 1.1 - HOLE), post = 0.55, deep = 7;
      const inner = door - side * (HOLE + post * 2), wide = (inner * side + HALF) / 2;
      block(what === 'F' ? 'fence' : 'ice', inner - side * wide, z + 0.5, wide, 0.4);
      block('wall', door - side * (HOLE + post), z + deep / 2, post, deep / 2);
      block('wall', side * (HALF - 0.55), z + deep / 2, 0.55, deep / 2);
      const gold = piece[1] === 'g', n = gold ? 6 : Number(piece[1]);
      for (let i = 0; i < n; i++) s.bells.push({ x: door, z: z + 1 + (i * (n > 6 ? 11 : 8)) / Math.max(1, n - 1), gold: gold && i % 2 === 1 });
      z += deep + 3;
    } else if (what === 'c') {
      for (let i = 0; i < 4; i++) block('crate', (i % 2 ? 1 : -1) * side * (1.6 + next() * 2.2), z + 2 + i * 6.5, 0.65, 0.65);
      z += 24;
    } else if (what === 'b') {
      for (let i = 0; i < 9; i++) s.bells.push({ x: Math.sin((i * Math.PI) / 2) * 4.6 * side, z: z + i * 3.6, gold: false });
      z += 30;
    } else if (what === 'r') {
      for (let i = 0; i < 3; i++) {
        const x = (next() - 0.5) * 5;
        block('rock', x, z + i * 11, 0.9, 0.7);
        // The biggest ball still fits between the two.
        if (level > 3) block('rock', x > 0 ? x - 5.2 : x + 5.2, z + i * 11, 0.6, 0.6);
      }
      z += 25;
    }
    z += gap;
  }
  s.length = z + 6;
  return s;
}

/** One star for arriving; two and three for points. */
export function starsFor(level: number, points: number): number {
  const best = PLANS[level].best;
  return points >= best * 0.88 ? 3 : points >= best * 0.6 ? 2 : 1;
}
/** Points for the second and the third star. */
export const marks = (level: number): [number, number] => [Math.ceil(PLANS[level].best * 0.6), Math.ceil(PLANS[level].best * 0.88)];
