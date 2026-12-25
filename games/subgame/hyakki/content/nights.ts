// Hyakki, a night in numbers: the yokai, how thick they come, and what happens when. First alone, then for two.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files.
import type { Kind, KindDef, Moment, Night, Stage } from '../kit';

const BOSS_AT = 240;
const kinds: Record<Kind, KindDef> = {
  lantern: { hp: 16, speed: 66, r: 20, hurt: 8, soul: 1, cap: 30, color: '#f07a3c' },
  wisp: { hp: 9, speed: 108, r: 14, hurt: 6, soul: 1, cap: 26, color: '#58c6f0' },
  umbrella: { hp: 24, speed: 210, r: 21, hurt: 10, soul: 2, cap: 16, color: '#9a5bd0' },
  wall: { hp: 95, speed: 40, r: 35, hurt: 15, soul: 5, cap: 8, color: '#8b93a8' },
  crow: { hp: 14, speed: 250, r: 14, hurt: 9, soul: 1, cap: 14, color: '#8d9ee6' },
  ink: { hp: 26, speed: 62, r: 19, hurt: 8, soul: 3, cap: 8, color: '#4fb0b3' },
  boss: { hp: 3600, speed: 62, r: 82, hurt: 20, soul: 0, cap: 1, color: '#8a5ad8' },
};
const stages: Stage[] = [
  { from: 0, every: 0.95, cap: 14, mix: { lantern: 1 } },
  { from: 25, every: 0.7, cap: 22, mix: { lantern: 3, wisp: 2 } },
  { from: 60, every: 0.55, cap: 28, mix: { lantern: 3, wisp: 2, umbrella: 2 } },
  { from: 105, every: 0.46, cap: 33, mix: { lantern: 3, wisp: 2, umbrella: 2, crow: 2, ink: 1 } },
  { from: 150, every: 0.4, cap: 38, mix: { lantern: 3, wisp: 3, umbrella: 2, crow: 2, ink: 1, wall: 1 } },
  { from: 200, every: 0.33, cap: 44, mix: { lantern: 3, wisp: 3, umbrella: 3, crow: 2, ink: 2, wall: 2 } },
  { from: BOSS_AT, every: 0.9, cap: 18, mix: { lantern: 2, wisp: 3 } },
];
const moments: Moment[] = [
  { at: 50, what: 'ring', kind: 'lantern', count: 12 },
  { at: 85, what: 'elite', kind: 'umbrella', count: 1 },
  { at: 120, what: 'flock', kind: 'crow', count: 8 },
  { at: 145, what: 'elite', kind: 'lantern', count: 1 },
  { at: 175, what: 'ring', kind: 'wisp', count: 18 },
  { at: 210, what: 'elite', kind: 'wall', count: 1 },
  { at: BOSS_AT, what: 'boss', kind: 'boss', count: 1 },
];

const nights: Night[] = [
  { kinds, stages, moments, many: { every: 1, cap: 1, hp: 1, elite: 1, boss: 1, need: 1 } },
  { kinds, stages, moments, many: { every: 0.6, cap: 1.6, hp: 1.3, elite: 1.5, boss: 1.9, need: 1.75 } },
];
export default nights;

/**
 * Ten points for every yokai and every second, 3000 for the Lord of the Night: about 610 yokai can come alone and 1000 for two.
 * Nobody falls in the first seconds alone; for two a page may be opened again in the last ones.
 */
export const limits = [{ score: 16000, seconds: 8, rank: 16000 }, { score: 24000, seconds: 2, rank: 24000 }];
/** Nobody has to earn the night for two: both are open from the start. */
export const ahead = 2;
export const batch = 1;
