// Written by dance/bake.py from dance/moves.py: run it again instead of changing this file.
export interface Move { /** 0 waiting, 1 simple, 2 rich, 3 great. */ level: number; feel: string; beats: number }
export const MOVES: Record<string, Move> = {
  wait: { level: 0, feel: 'cool', beats: 8 },
  sidestep: { level: 1, feel: 'cool', beats: 8 },
  sway: { level: 1, feel: 'small', beats: 8 },
  bounceback: { level: 1, feel: 'tight', beats: 8 },
  clap: { level: 1, feel: 'wide', beats: 8 },
  wave: { level: 2, feel: 'cool', beats: 8 },
  crosspoint: { level: 2, feel: 'wide', beats: 8 },
  roll: { level: 2, feel: 'small', beats: 8 },
  lock: { level: 2, feel: 'tight', beats: 8 },
  runner: { level: 2, feel: 'cool', beats: 4 },
  spin: { level: 3, feel: 'wide', beats: 8 },
  drop: { level: 3, feel: 'cool', beats: 8 },
  kickopen: { level: 3, feel: 'wide', beats: 8 },
  sweep: { level: 3, feel: 'wide', beats: 8 },
  slip: { level: 0, feel: 'cool', beats: 4 },
  pose: { level: 0, feel: 'wide', beats: 8 },
};
