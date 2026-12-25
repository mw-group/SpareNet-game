// Paper Duel, the five levels: who waits on the road and how strong they are. The platform keeps them (docs/内容迁移说明.md);
// they are not in the game's files. check-runs.mjs plays all of them.
import type { EnemyDef, LevelDef } from '../rules';

const foes: EnemyDef[] = [
  { id: 'drizzle', tier: 1, hp: 32, plans: [{ kind: 'hit', aim: 3, n: 4 }, { kind: 'hit', aim: 1, n: 9 }, { kind: 'soak', n: 1 }] },
  { id: 'candle', tier: 1, hp: 30, plans: [{ kind: 'hit', aim: 1, n: 9 }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 2, n: 6 }] },
  { id: 'ink', tier: 1, hp: 34, plans: [{ kind: 'hit', aim: 2, n: 5 }, { kind: 'shield', n: 7 }, { kind: 'hit', aim: 2, n: 7 }] },
  { id: 'scissors', tier: 2, hp: 60, plans: [{ kind: 'cut', aim: 1, n: 5 }, { kind: 'hit', aim: 2, n: 8 }, { kind: 'hit', aim: 1, n: 14 }] },
  { id: 'wind', tier: 2, hp: 56, plans: [{ kind: 'hit', aim: 3, n: 6 }, { kind: 'blow', aim: 1, n: 0 }, { kind: 'hit', aim: 2, n: 9 }] },
  { id: 'bookworm', tier: 2, hp: 60, plans: [{ kind: 'hit', aim: 1, n: 12, eats: true }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 2, n: 8, eats: true }] },
  { id: 'cat', tier: 3, hp: 80, plans: [{ kind: 'hit', aim: 2, n: 8 }, { kind: 'hit', aim: 1, n: 17 }, { kind: 'shield', n: 10 }] },
  { id: 'kettle', tier: 3, hp: 76, plans: [{ kind: 'hit', aim: 3, n: 6, soak: 1 }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 1, n: 14 }] },
  { id: 'shredder', tier: 4, hp: 125, plans: [{ kind: 'hit', aim: 2, n: 9 }, { kind: 'cut', aim: 2, n: 4 }, { kind: 'hit', aim: 3, n: 7 }, { kind: 'shield', n: 14 }, { kind: 'grow', n: 3 }, { kind: 'rest', n: 0 }] },
];

const road: LevelDef['road'] = [
  { stop: 'fight', tier: 1 }, { stop: 'fight', tier: 1 }, { stop: 'desk', tier: 1 },
  { stop: 'fight', tier: 2 }, { stop: 'fight', tier: 2 }, { stop: 'desk', tier: 2 },
  { stop: 'fight', tier: 3 }, { stop: 'fight', tier: 3 }, { stop: 'desk', tier: 3 },
  { stop: 'fight', tier: 4 },
];
const start = ['crane', 'crane', 'crane', 'frog', 'frog', 'plane', 'plane', 'hat', 'hat', 'crease'];

const levels: LevelDef[] = [1, 2, 3, 4, 5].map((n) => ({
  foes: foes.map((e) => ({ ...e, hp: Math.round(e.hp * (1 + 0.05 * (n - 1))) })),
  // From level 3 the later enemies hit harder, from level 4 all of them.
  power: n >= 4 ? [1, 1, 1, 1] : n === 3 ? [0, 0, 1, 1] : [0, 0, 0, 0],
  gain: 1 + 0.25 * (n - 1),
  road, start,
}));
export default levels;

/** The most a run can count: the toughest enemies, each beaten in one turn, without a scratch. A run can be left before its last battle. */
export const limits = levels.map((l) => {
  const fights = road.filter((r) => r.stop === 'fight').map((r) => Math.max(...l.foes.filter((e) => e.tier === r.tier).map((e) => e.hp)));
  const score = fights.reduce((sum, hp) => sum + Math.round((hp * 2 + 40 * 3 + 11 * 10) * l.gain), 40 * 10);
  return { score, seconds: 2, rank: score };
});
export const batch = 1;
