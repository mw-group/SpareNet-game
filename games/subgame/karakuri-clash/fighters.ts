// What a puppet and a move is made of. One step is 1/60 second; boxes are pixels from the feet,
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
/** What the four can do. Kept on the platform (content/fighters.ts); empty until `learn` has filled it, before the first scene that needs it. */
export const FIGHTERS = {} as Record<string, FighterDef>;
export function learn(t: Record<FighterId, FighterDef>): void { Object.assign(FIGHTERS, t); }

export const ORDER: FighterId[] = ['sao', 'tsubame', 'iwao', 'hibana'];
