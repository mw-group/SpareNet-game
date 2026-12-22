// The four puppets and every move they have, as numbers. One step is 1/60 second; boxes are pixels from the feet,
// drawn for a fighter who looks to the right: [near, bottom, far, top].

export type MoveId =
  | 'light' | 'kick' | 'heavy' | 'lowLight' | 'lowKick' | 'lowHeavy' | 'airLight' | 'airKick' | 'airHeavy'
  | 'throw' | 'special' | 'special2' | 'super';

export interface ShotDef {
  /** Where it starts, from the feet of the thrower. */
  x: number; y: number; vx: number; vy?: number;
  /** Falls by this much faster every step. */
  g?: number;
  size: [number, number];
  life: number;
  hits?: number;
  /** Harmless for this many steps. */
  arm?: number;
  /** Goes off with a bang at the end of its life. */
  burst?: boolean;
  /** Several at once: how far apart, and how many steps each waits for the one before. */
  count?: number; every?: number; wait?: number;
}

export interface Move {
  /** Steps before it strikes, while it strikes, and afterwards. */
  s: number; a: number; r: number;
  /** Damage of the whole move. */
  dmg: number;
  box?: [number, number, number, number];
  /** 'low' must be blocked crouching, 'over' standing. */
  level: 'mid' | 'low' | 'over';
  hits?: number;
  /** How long the one who is hit, or who blocks, cannot act. */
  hs: number; bs: number;
  push: number;
  /** Both stand still this long. */
  stop: number;
  /** Knocks the other one into the air: speed away and up. */
  launch?: [number, number];
  /** Steps forward: from step, to step, speed. */
  go?: [number, number, number][];
  /** Leaves the floor in this step, at this speed. */
  rise?: [number, number];
  /** Nothing can hit it between these steps. */
  safe?: [number, number];
  /** Takes one blow without stopping between these steps. */
  armour?: [number, number];
  air?: boolean;
  /** Seizes the other one within `reach`; cannot be blocked. `hold` steps until the slam. */
  grab?: boolean; reach?: number; hold?: number;
  shot?: ShotDef;
}

export interface FighterDef {
  id: FighterId;
  wide: number; tall: number;
  walk: number; back: number; dash: number;
  jump: number; jumpSide: number;
  /** Damage it takes is divided by this. */
  tough: number;
  /** The distance it likes to fight at. */
  like: number;
  moves: Record<MoveId, Move>;
}

export type FighterId = 'sao' | 'tsubame' | 'iwao' | 'hibana';
type Extra = Partial<Move>;

const move = (s: number, a: number, r: number, dmg: number, box: Move['box'] | null, x: Extra): Move => ({
  s, a, r, dmg, box: box ?? undefined, level: 'mid', hs: 16, bs: 11, push: 4, stop: 6, ...x,
});
const light = (s: number, r: number, dmg: number, box: Move['box'], x: Extra = {}): Move => move(s, 3, r, dmg, box, { hs: 16, bs: 11, push: 4.5, stop: 5, ...x });
const kick = (s: number, r: number, dmg: number, box: Move['box'], x: Extra = {}): Move => move(s, 4, r, dmg, box, { hs: 20, bs: 14, push: 5.5, stop: 7, ...x });
const heavy = (s: number, r: number, dmg: number, box: Move['box'], x: Extra = {}): Move => move(s, 4, r, dmg, box, { hs: 25, bs: 18, push: 8, stop: 10, ...x });
const sweep = (s: number, r: number, dmg: number, box: Move['box'], x: Extra = {}): Move => heavy(s, r, dmg, box, { level: 'low', launch: [2.4, 5], push: 5, ...x });
const air = (s: number, a: number, dmg: number, box: Move['box'], x: Extra = {}): Move => move(s, a, 30, dmg, box, { air: true, level: 'over', hs: 21, bs: 14, push: 4, stop: 7, ...x });
const hug = (dmg: number, reach: number, hold: number, x: Extra = {}): Move => move(0, 0, 0, dmg, null, { grab: true, reach, hold, ...x });

export const FIGHTERS: Record<string, FighterDef> = {
  // Tall bamboo with a long pole: strikes from far away, clumsy when someone is close.
  sao: {
    id: 'sao', wide: 54, tall: 200, walk: 2.9, back: 2.4, dash: 7, jump: 13.2, jumpSide: 4.3, tough: 1, like: 190,
    moves: {
      light: light(6, 11, 34, [20, 92, 122, 126]),
      kick: kick(9, 15, 56, [10, 40, 118, 84]),
      heavy: heavy(15, 24, 92, [20, 88, 212, 118]),
      lowLight: light(6, 11, 30, [15, 38, 112, 62], { level: 'mid' }),
      lowKick: kick(9, 16, 48, [10, 0, 122, 24], { level: 'low' }),
      lowHeavy: sweep(15, 27, 80, [10, 0, 188, 26]),
      airLight: air(6, 8, 40, [0, 10, 96, 70]),
      airKick: air(8, 8, 56, [-16, -14, 76, 56]),
      airHeavy: air(11, 7, 78, [10, -26, 142, 60], { stop: 9 }),
      throw: hug(108, 26, 26),
      // A thrust right across the stage.
      special: move(18, 6, 28, 112, [30, 74, 292, 112], { hs: 24, bs: 17, push: 10, stop: 11, go: [[14, 20, 4]] }),
      // The pole turns like a wheel while he walks on.
      special2: move(13, 24, 20, 120, [-30, 20, 128, 196], { hits: 4, hs: 20, bs: 13, push: 3, stop: 4, go: [[8, 36, 3.6]], launch: [4.4, 7] }),
      super: move(12, 48, 28, 330, [24, 40, 262, 150], { hits: 8, hs: 26, bs: 16, push: 1.6, stop: 4, go: [[8, 58, 1.8]], safe: [0, 14] }),
    },
  },
  // A small paper swallow: the fastest of all, with short arms and many small blows.
  tsubame: {
    id: 'tsubame', wide: 46, tall: 164, walk: 4.3, back: 3.7, dash: 9, jump: 14, jumpSide: 5.6, tough: 1, like: 78,
    moves: {
      light: light(4, 6, 33, [14, 82, 88, 116]),
      kick: kick(6, 10, 58, [10, 56, 106, 104], { go: [[2, 6, 2.6]] }),
      heavy: heavy(9, 16, 92, [10, 66, 124, 130], { go: [[3, 10, 4.4]] }),
      lowLight: light(4, 6, 30, [12, 28, 78, 54]),
      lowKick: kick(6, 10, 50, [8, 0, 98, 24], { level: 'low' }),
      lowHeavy: sweep(9, 19, 78, [8, 0, 116, 28], { go: [[4, 10, 3]] }),
      airLight: air(4, 10, 32, [0, 0, 68, 62]),
      airKick: air(6, 10, 46, [-14, -16, 66, 50]),
      airHeavy: air(8, 8, 76, [0, -20, 96, 62], { stop: 9 }),
      throw: hug(94, 24, 24),
      // Up in a whirl of paper: nothing touches her on the way up.
      special: move(4, 15, 24, 124, [-26, 40, 62, 186], { hits: 3, hs: 22, bs: 13, push: 2, stop: 5, rise: [5, 11.5], go: [[3, 14, 2.4]], safe: [0, 8], launch: [3, 8] }),
      // Along the floor and past him.
      special2: move(9, 9, 16, 104, [0, 0, 88, 62], { level: 'low', hs: 22, bs: 15, push: 5, stop: 9, go: [[7, 18, 11.5]], launch: [2.6, 6.2] }),
      super: move(8, 54, 24, 340, [0, 20, 118, 150], { hits: 10, hs: 26, bs: 15, push: 1.4, stop: 3, go: [[4, 60, 3.6]], safe: [0, 12] }),
    },
  },
  // A block of zelkova wood: slow, hard to knock down, and nobody wants to be in his hands.
  iwao: {
    id: 'iwao', wide: 82, tall: 206, walk: 2.45, back: 1.9, dash: 6.4, jump: 12.4, jumpSide: 3.5, tough: 1.03, like: 88,
    moves: {
      light: light(6, 9, 42, [24, 96, 112, 142]),
      kick: kick(9, 15, 68, [10, 40, 122, 96]),
      heavy: heavy(15, 23, 112, [10, 70, 140, 186], { armour: [6, 18], stop: 12 }),
      lowLight: light(6, 10, 38, [20, 34, 108, 72]),
      lowKick: kick(9, 16, 58, [10, 0, 116, 30], { level: 'low' }),
      lowHeavy: sweep(14, 26, 92, [10, 0, 134, 40]),
      airLight: air(6, 10, 46, [-10, 0, 84, 80]),
      airKick: air(9, 10, 66, [-24, -18, 74, 60]),
      airHeavy: air(12, 9, 92, [-40, -24, 92, 70], { stop: 11 }),
      throw: hug(140, 34, 30),
      // Reaches out and turns him round like a gear.
      special: move(7, 5, 34, 158, null, { grab: true, reach: 52, hold: 40, stop: 12 }),
      // Rolls on like a cart and takes a blow on the way.
      special2: move(16, 14, 25, 118, [10, 40, 92, 176], { hs: 26, bs: 18, push: 11, stop: 12, go: [[10, 29, 8.4]], armour: [4, 28], launch: [6, 6.6] }),
      super: move(8, 7, 36, 370, null, { grab: true, reach: 96, hold: 62, stop: 16, safe: [0, 13], go: [[2, 12, 7]] }),
    },
  },
  // The firework maker: keeps everyone away with sparks, weak when they get through.
  hibana: {
    id: 'hibana', wide: 50, tall: 172, walk: 3.2, back: 2.9, dash: 7.4, jump: 13.4, jumpSide: 4.6, tough: 0.97, like: 300,
    moves: {
      light: light(5, 9, 30, [14, 84, 90, 118]),
      kick: kick(8, 13, 50, [10, 44, 104, 92]),
      heavy: heavy(12, 21, 82, [10, 62, 124, 132]),
      lowLight: light(5, 9, 27, [12, 30, 86, 58]),
      lowKick: kick(8, 13, 44, [8, 0, 98, 24], { level: 'low' }),
      lowHeavy: sweep(11, 24, 68, [8, 0, 116, 30]),
      airLight: air(5, 9, 35, [0, 4, 78, 66]),
      airKick: air(7, 9, 48, [-14, -14, 68, 52]),
      airHeavy: air(10, 8, 66, [0, -22, 100, 62], { stop: 9 }),
      throw: hug(98, 24, 24),
      // A ball of sparks along the stage.
      special: move(15, 1, 25, 62, null, { hs: 20, bs: 14, push: 7, stop: 7, shot: { x: 62, y: 92, vx: 6, size: [44, 40], life: 170 } }),
      // A fire flower that goes up from the floor in front of her.
      special2: move(12, 1, 28, 88, null, { hs: 24, bs: 15, push: 5, stop: 9, launch: [4.4, 8], shot: { x: 84, y: 60, vx: 1.2, vy: 5.2, g: 0.16, size: [72, 88], life: 26 } }),
      super: move(14, 1, 40, 300, null, { hs: 26, bs: 16, push: 5, stop: 6, safe: [0, 16], launch: [3, 7.4], shot: { x: 70, y: 88, vx: 7.4, size: [66, 96], life: 150, count: 3, wait: 9, hits: 1 } }),
    },
  },
};

export const ORDER: FighterId[] = ['sao', 'tsubame', 'iwao', 'hibana'];
