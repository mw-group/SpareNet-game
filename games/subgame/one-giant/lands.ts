// The twelve parts of the valley, what things cost, and a new valley for every further year.
import { begin, dice, Worth, type Elder, type Land, type Mat, type Need } from './rules';

export interface Part extends Land { rice: number; elder: Elder }
const M = (s: string): [number, Mat][] => s.split(' ').map((q) => [+q[0], ({ w: 1, c: 2, s: 3 } as Record<string, Mat>)[q[1]]]);
const part = (mats: string, mine: Need, his: Need, days: number, rice: number, off: number, habit: number, snow = 0.4): Part => ({ mats: M(mats), mine, his, days, snow: Math.round(days * snow), rice, elder: { habit, off } });
const ALL = '1w 2c 3s 4c 5w';
export const PARTS: Part[] = [
  part('2w 4w', [1, 0, 0], [2, 0, 0], 14, 28, 0.7, 1), part('2w 4w', [1, 0, 0], [1, 0, 0], 14, 22, 0.82, 2), part('1w 3c 5w', [1, 1, 0], [1, 1, 0], 18, 24, 0.6, 3), part('3s', [0, 0, 1], [0, 0, 1], 14, 22, 0.65, 4),
  part('2w 4c', [0, 2, 0], [2, 0, 0], 18, 28, 0.62, 5, 0.56), part('1w 3c 5w', [2, 1, 0], [2, 1, 0], 24, 30, 0.5, 6), part('2c 3s 4c', [0, 2, 1], [0, 2, 1], 24, 28, 0.5, 7), part('3s 4w', [1, 0, 1], [1, 0, 1], 20, 30, 0.48, 8),
  part(ALL, [1, 1, 1], [1, 1, 1], 26, 28, 0.4, 9), part('2c 4s', [0, 1, 1], [0, 1, 1], 20, 25, 0.42, 10), part(ALL, [2, 1, 1], [1, 1, 1], 28, 24, 0.35, 11), part(ALL, [2, 2, 1], [2, 2, 1], 32, 34, 0.25, 12, 0.56),
];
export const BOWLS = [20, 28, 36, 46, 58, 72, 88, 106];
export const PAGES = [24, 42, 66, 96, 132];
export const mineAt = (bought: number): number => 16 + 2 * bought;
/** How wide the guess about a day is, for the pages of the account book that are there. */
export const guess = (pages: number): number => [0.6, 0.48, 0.36, 0.26][Math.min(3, pages)];
export const prize = (i: number, again: boolean): number => Math.round((26 + 9 * i) * (again ? 0.5 : 1));
export const comfort = (i: number): number => 10 + 2 * i;
/** A valley nobody has seen: only such as give both sides about the same chance. */
export function year(seed: number, streak: number): Part {
  const r = dice(seed), int = (n: number): number => Math.floor(r() * n);
  for (;;) {
    const cells = [1, 2, 3, 4, 5].filter(() => r() < 0.72), mats = cells.map((c) => [c, (1 + int(3)) as Mat] as [number, Mat]), kinds = [...new Set(mats.map((m) => m[1]))]; if (!kinds.length) continue;
    const want = (): Need => { const n: Need = [0, 0, 0]; for (let i = 2 + int(3); i > 0; i--) { const k = kinds[int(kinds.length)]; if (n[k - 1] < (k === 3 ? 1 : 2)) n[k - 1]++; } return n; }, mine = want(), his = r() < 0.5 ? ([...mine] as Need) : want(), n = mine[0] + mine[1] + mine[2], m = his[0] + his[1] + his[2];
    if (n < 2 || m < 2) continue;
    const days = Math.min(32, 10 + 4 * Math.max(n, m)), l: Land = { mats, mine, his, days, snow: Math.round(days * 0.45) }, v = new Worth(l).of(begin(l, 1, 1)); if (v < 0.42 || v > 0.58) continue;
    return { ...l, rice: 28 + streak, elder: { habit: 1 + int(12), off: 0.3 } };
  }
}
