// The twenty-four films. Positions are (column 0 to 16, row 0 to 12) on the board as it lies on the screen; `way` is one
// placing that rings every bell after a fresh dip. check.mjs proves all of them.
import type { Spot } from './film';
export interface Sheet { name: { zh: string; ja: string; en: string }; nailed: Spot[]; bells: Spot[]; way: Spot[] }
export const SHEETS: Sheet[] = [
  { name: { zh: '三只碗', ja: '三つの椀', en: 'Three bowls' }, nailed: [[16, 12], [14, 5]], bells: [[12.8, 7.5]], way: [[8, 8]] },
  { name: { zh: '三口井', ja: '三つの井戸', en: 'Three wells' }, nailed: [[13, 12], [3, 10]], bells: [[10.1, 8.6]], way: [[11, 6]] },
  { name: { zh: '一座桥', ja: '橋ひとつ', en: 'One bridge' }, nailed: [[2, 2], [14, 7]], bells: [[7.3, 8.2]], way: [[6, 12]] },
  { name: { zh: '山坳', ja: '峠', en: 'Mountain pass' }, nailed: [[0, 0], [15, 7], [4, 10]], bells: [[6, 6.8]], way: [[5, 5]] },
  { name: { zh: '渡口', ja: '渡し場', en: 'Ferry landing' }, nailed: [[13, 6], [7, 7], [3, 10]], bells: [[3.6, 7.8]], way: [[1, 5]] },
  { name: { zh: '半开的伞', ja: 'ひらきかけの傘', en: 'Half-open umbrella' }, nailed: [[9, 11], [15, 9], [1, 12]], bells: [[9.8, 9.3]], way: [[9, 8]] },
  { name: { zh: '两朵云', ja: '雲ふたつ', en: 'Two clouds' }, nailed: [[16, 0], [11, 12], [14, 11]], bells: [[12.4, 10.6], [11, 4.9]], way: [[4, 3]] },
  { name: { zh: '猫耳朵', ja: '猫の耳', en: "Cat's ears" }, nailed: [[0, 0], [14, 8], [2, 6]], bells: [[2.8, 4.5], [11.7, 4.3]], way: [[14, 0]] },
  { name: { zh: '鸟巢', ja: '鳥の巣', en: "Bird's nest" }, nailed: [[11, 4], [4, 10], [7, 11], [15, 1]], bells: [[5.5, 9.6], [6.5, 5.3]], way: [[1, 0]] },
  { name: { zh: '风筝架', ja: '凧の骨', en: 'Kite frame' }, nailed: [[10, 12], [1, 7], [7, 0], [11, 5]], bells: [[7.2, 3], [12.6, 7.9]], way: [[15, 8]] },
  { name: { zh: '折扇', ja: '扇子', en: 'Folding fan' }, nailed: [[9, 9], [3, 0]], bells: [[4.3, 7.3]], way: [[0, 11], [16, 4]] },
  { name: { zh: '一对灯笼', ja: 'ちょうちん二つ', en: 'Pair of lanterns' }, nailed: [[10, 9], [15, 9]], bells: [[12, 7.6], [11.8, 4.8]], way: [[8, 3], [13, 4]] },
  { name: { zh: '帐篷', ja: 'テント', en: 'Tent' }, nailed: [[11, 3], [2, 4]], bells: [[9.9, 5.7], [4.1, 6.6]], way: [[2, 12], [11, 7]] },
  { name: { zh: '石桥', ja: '石橋', en: 'Stone bridge' }, nailed: [[15, 1], [3, 3]], bells: [[9.6, 10], [9.1, 5.5]], way: [[7, 12], [12, 11]] },
  { name: { zh: '小船', ja: '小舟', en: 'Little boat' }, nailed: [[3, 3], [1, 12], [14, 9]], bells: [[4.6, 5.9], [12.4, 6.1]], way: [[9, 6], [15, 2]] },
  { name: { zh: '树杈', ja: '枝わかれ', en: 'Forked branch' }, nailed: [[8, 3], [12, 10], [3, 0]], bells: [[11, 4.1], [5, 3.1]], way: [[4, 5], [16, 0]] },
  { name: { zh: '双塔', ja: '双子の塔', en: 'Twin towers' }, nailed: [[15, 8], [2, 4], [13, 1]], bells: [[12.5, 7], [11.8, 2]], way: [[7, 0], [10, 9]] },
  { name: { zh: '屋檐', ja: '軒下', en: 'Under the eaves' }, nailed: [[14, 0], [14, 8], [8, 3]], bells: [[7, 7.1], [9.4, 9.4]], way: [[4, 8], [9, 11]] },
  { name: { zh: '三盏灯', ja: '三つの灯り', en: 'Three lamps' }, nailed: [[5, 7], [13, 12], [13, 7]], bells: [[8.8, 5.4], [11.6, 7.6], [11.2, 10.7]], way: [[9, 4], [8, 12]] },
  { name: { zh: '鹿角', ja: '鹿の角', en: 'Antlers' }, nailed: [[10, 1], [1, 3], [16, 8]], bells: [[2.1, 4.5], [11.7, 8.4], [8.6, 4]], way: [[0, 9], [10, 12]] },
  { name: { zh: '河口', ja: '河口', en: 'River mouth' }, nailed: [[10, 12], [3, 0], [6, 0], [14, 10]], bells: [[4.4, 0.9], [4.4, 3.2], [11.2, 10]], way: [[1, 5], [9, 6]] },
  { name: { zh: '雪花', ja: '雪の結晶', en: 'Snowflake' }, nailed: [[10, 9], [5, 6], [1, 9], [14, 6]], bells: [[9.5, 7.6], [11.2, 5.5], [3.1, 9.4]], way: [[10, 2], [4, 12]] },
  { name: { zh: '蜘蛛的早晨', ja: 'クモの朝', en: "A spider's morning" }, nailed: [[6, 9], [6, 3], [12, 12]], bells: [[10.3, 9], [3.5, 7], [4, 3.8]], way: [[12, 6], [3, 3], [1, 8]] },
  { name: { zh: '三条街', ja: '三本の通り', en: 'Three streets' }, nailed: [[4, 9], [7, 1], [7, 11]], bells: [[6.3, 9.3], [14.3, 4], [9.6, 4.5]], way: [[16, 0], [9, 6], [15, 5]] },
];
