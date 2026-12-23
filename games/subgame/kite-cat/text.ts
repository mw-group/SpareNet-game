// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export interface Words {
  title: string; subtitle: string; start: string; rank: string; map: string; pause: string; resume: string; retry: string; home: string; next: string;
  /** Landed in the middle, on the white ring, on the grass, beside it. */
  rings: string[]; early: string; past: string; left: string; fish: string; best: string; newBest: string; total: string; higher: string; end: string; need: string;
  /** `hints` belong to the route with the same number, one after another. */
  hints: Record<number, string[]>;
}
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '风筝猫', subtitle: '借一阵暖风，慢慢飞', start: '起飞', rank: '排行榜', map: '选择航线', pause: '歇一会儿', resume: '继续', retry: '再飞一次', home: '选择航线', next: '下一条航线',
    rings: ['正中红心！', '落在白圈', '落在草坪', '落在外面'], early: '落得太早了', past: '飞过头了', left: '还差 {n} 米', fish: '小鱼 {a} / {b}', best: '最高 {n} 分', newBest: '新纪录 {n} 分', total: '星星', higher: '看广告，从更高处起飞', end: '十条航线都飞完了！', need: '落在圆草坪上才能去下一条航线',
    hints: { 1: ['按住左右拖动，或按 ← →', '风筝会慢慢下降，橙色箭头处的暖风能把你托高', '往下拖，或按 ↓，会快速下降', '落在圆草坪正中间'], 2: ['山顶挂红旗：太低，飞不过去，要走山口', '挂绿旗：可以直接飞过山顶'], 3: ['池塘上的冷风会把你往下压，走岸边'], 5: ['小心慢慢升降的热气球'] },
  },
  ja: {
    title: 'たこネコ', subtitle: 'あたたかい風で、ふわり', start: 'とびたつ', rank: 'ランキング', map: 'コースをえらぶ', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: 'コース一覧', next: '次のコース',
    rings: ['ど真ん中！', '白い輪に着地', '芝生に着地', '芝生の外に着地'], early: '手前で着地', past: '行きすぎた', left: 'あと {n} m', fish: '小魚 {a} / {b}', best: '最高 {n} 点', newBest: '新記録 {n} 点', total: '星', higher: '広告を見て、高い所からとぶ', end: '10コースをとびきった！', need: '丸い芝生に着地すると次へ進める',
    hints: { 1: ['左右にドラッグ、または ← →', 'たこは少しずつ下がる。オレンジの矢印の風で上がろう', '下にドラッグ、または ↓ で急降下', '丸い芝生の真ん中に着地しよう'], 2: ['赤い旗：低すぎる。谷間を通ろう', '緑の旗：山の上をこえられる'], 3: ['池の上は冷たい風で下がる。岸の上をとぼう'], 5: ['ゆっくり上下する気球に注意'] },
  },
  en: {
    title: 'Kite Cat', subtitle: 'Drift home on warm air', start: 'Take off', rank: 'Ranking', map: 'Choose a route', pause: 'Paused', resume: 'Resume', retry: 'Fly again', home: 'All routes', next: 'Next route',
    rings: ['Right in the middle!', 'On the white ring', 'On the lawn', 'Beside the lawn'], early: 'Down too early', past: 'Flown past it', left: '{n} m to go', fish: 'Fish {a} / {b}', best: 'Best {n}', newBest: 'New best {n}', total: 'Stars', higher: 'Watch an ad to start higher', end: 'All ten routes flown!', need: 'Land on the round lawn to go on',
    hints: { 1: ['Drag left and right, or press ← →', 'You sink slowly. Warm air with orange arrows lifts you', 'Drag down, or press ↓, to dive', 'Land in the middle of the round lawn'], 2: ['Red flags: too low, take the pass', 'Green flags: you can fly over the top'], 3: ['Cold air over ponds pulls you down. Keep to the shore'], 5: ['Mind the balloons, they drift up and down'] },
  },
};
export const fill = (s: string, v: Record<string, number>): string => s.replace(/\{(\w)\}/g, (_, k: string) => String(v[k]));
