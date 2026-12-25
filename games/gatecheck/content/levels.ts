// Check content: thirteen levels, five travel together, one opens after the other.
import type { Level } from '../main';

const levels: Level[] = Array.from({ length: 13 }, (_, i) => ({ secret: 'KEPT-ON-THE-PLATFORM-' + i, size: 3 + i }));
export default levels;
export const index = levels.map((_, i) => ({ name: 'Level ' + (i + 1) }));
export const limits = { score: 100, seconds: 1, rank: 1300 };
