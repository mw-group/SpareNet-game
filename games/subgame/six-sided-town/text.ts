// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

/** `hints` belong to the level with the same number. */
export interface Words {
  title: string; subtitle: string; start: string; rank: string; map: string; pause: string; resume: string; retry: string; home: string; next: string;
  steps: string; best: string; fewest: string; newBest: string; total: string; done: string; perfect: string; end: string; look: string; hint: string; hintOn: string;
  hints: Record<number, string>;
}
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '六面小镇', subtitle: '走过边缘，上下就变了', start: '开始送信', rank: '排行榜', map: '选择小镇', pause: '歇一会儿', resume: '继续', retry: '重新开始', home: '选择小镇', next: '下一个小镇',
    steps: '步数', best: '最好', fewest: '最少', newBest: '新纪录', total: '星星', done: '全部送到了！', perfect: '步数最少，完美！', end: '二十四个小镇都送完了！', look: '拖动可以转着看，再按一次眼睛回来', hint: '看广告，看前半段走法', hintOn: '看好前半段，后面交给你',
    hints: { 1: '滑动屏幕走路，把包裹推到门垫上', 2: '走过边缘，小镇会跟着你转过来', 3: '按眼睛可以环视，按箭头可以退回', 4: '气球就是门垫的位置', 5: '两个包裹，哪个放哪里都行', 6: '颜色和图形要对上', 7: '木箱推进水里就是桥，包裹不能下水', 10: '包裹在冰上会一直滑', 13: '踩住或压住按钮，栅栏才会打开' },
  },
  ja: {
    title: '六面タウン', subtitle: 'ふちをこえると、上と下がかわる', start: '配達する', rank: 'ランキング', map: '町をえらぶ', pause: 'ひと休み', resume: 'つづける', retry: 'はじめから', home: '町をえらぶ', next: '次の町',
    steps: '歩数', best: 'ベスト', fewest: '最少', newBest: '新記録', total: '星', done: '全部とどけた！', perfect: '最少の歩数、おみごと！', end: '24の町の配達、完了！', look: 'ドラッグで見まわせる。目をもう一度でもどる', hint: '広告を見て、前半の手順を見る', hintOn: '前半はここまで。つづきはどうぞ',
    hints: { 1: 'スワイプで歩いて、荷物をマットへ押そう', 2: 'ふちをこえると、町がくるりと回る', 3: '目のボタンで見まわし、矢印でひとつもどる', 4: '風船の下にマットがある', 5: '荷物は2つ。どちらのマットでもOK', 6: '色と形を合わせよう', 7: '木箱は水に入れると橋になる。荷物は入れない', 10: '荷物は氷の上をすべりつづける', 13: 'ボタンをふんでいる間だけ、さくが開く' },
  },
  en: {
    title: 'Six-Sided Town', subtitle: 'Over the edge, down is a new way', start: 'Deliver', rank: 'Ranking', map: 'Choose a town', pause: 'Paused', resume: 'Resume', retry: 'Start over', home: 'All towns', next: 'Next town',
    steps: 'Steps', best: 'Best', fewest: 'Fewest', newBest: 'New best', total: 'Stars', done: 'All delivered!', perfect: 'Fewest steps. Perfect!', end: 'All 24 towns delivered!', look: 'Drag to look round. Tap the eye to return', hint: 'Watch an ad to see the first half', hintOn: 'That was the first half. Your turn',
    hints: { 1: 'Swipe to walk. Push the parcel onto its mat', 2: 'Walk over the edge and the town turns', 3: 'The eye looks round, the arrow goes back', 4: 'Every mat has a balloon over it', 5: 'Two parcels: either one fits either mat', 6: 'Match the colour and the shape', 7: 'A crate in water is a bridge. Parcels stay dry', 10: 'Parcels keep sliding on ice', 13: 'The fence is open while the button is down' },
  },
};
