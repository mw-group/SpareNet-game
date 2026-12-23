// The six players. `run` and `force` differ only a little: whom one likes should not decide a match.
import type { Words } from './words';
export interface Player { name: Words; run: number; force: number }
export const CAST: Player[] = [
  { name: { en: 'Moa', ja: 'モア', zh: '茉娅' }, run: 1.02, force: 1.0 },
  { name: { en: 'Tamsin', ja: 'タムシン', zh: '塔姆' }, run: 1.06, force: 0.95 },
  { name: { en: 'Bruno', ja: 'ブルーノ', zh: '布鲁诺' }, run: 0.95, force: 1.08 },
  { name: { en: 'Sora', ja: 'ソラ', zh: '小空' }, run: 1.05, force: 0.96 },
  { name: { en: 'Ines', ja: 'イネス', zh: '伊内丝' }, run: 1.0, force: 1.03 },
  { name: { en: 'Okke', ja: 'オッケ', zh: '奥克' }, run: 0.97, force: 1.05 },
];
