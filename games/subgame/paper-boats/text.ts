// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export interface Words {
  title: string; subtitle: string; start: string; rank: string; map: string; pause: string; resume: string; retry: string; home: string; next: string; go: string; racing: string;
  place: string[]; crew: string[]; record: string; newBest: string; total: string; wax: string; waxed: string; end: string; again: string;
  /** `hints` belong to the stream with the same number, one after another. */
  hints: Record<number, string[]>;
}
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '纸船竞渡', subtitle: '水快，纸怕湿', start: '下水', rank: '排行榜', map: '选择小溪', pause: '歇一会儿', resume: '继续', retry: '再赛一次', home: '选择小溪', next: '下一条小溪', go: '出发！', racing: '还在划',
    place: ['第一名', '第二名', '第三名', '第四名'], crew: ['瓢虫（你）', '蜗牛', '蜜蜂', '毛毛虫'], record: '最快', newBest: '新纪录', total: '星星', wax: '看广告，给船打蜡防水', waxed: '打过蜡的船不容易湿', end: '八条小溪都赛完了！', again: '进前三名才能去下一条小溪',
    hints: { 1: ['左右拖动，跟住浅色的快水|按 ← →，跟住浅色的快水', '离开浅色的水，船就慢下来', '纸湿了会变慢，晒晒太阳就干'], 2: ['跟在别的船后面更快', '荷叶会拖慢船', '白浪很快，但是会弄湿船'], 3: ['小瀑布要走箭头指的水道'], 4: ['小心来回游的鸭子'] },
  },
  ja: {
    title: '紙ふねレース', subtitle: '流れははやい、紙はぬれる', start: 'うかべる', rank: 'ランキング', map: '小川をえらぶ', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: '小川をえらぶ', next: '次の小川', go: 'スタート！', racing: 'まだ',
    place: ['1位', '2位', '3位', '4位'], crew: ['てんとう虫（あなた）', 'かたつむり', 'みつばち', 'いも虫'], record: '最速', newBest: '新記録', total: '星', wax: '広告を見て、ふねにロウをぬる', waxed: 'ロウをぬったふねはぬれにくい', end: '8つの小川をこぎきった！', again: '3位までに入ると次の小川へ',
    hints: { 1: ['左右にドラッグ。明るい水にのろう|← → で動く。明るい水にのろう', '明るい水から出るとおそくなる', 'ぬれるとおそくなる。日なたでかわかそう'], 2: ['ほかのふねの後ろは速い', 'はすの葉にのるとおそくなる', '白い波は速いけれど、ぬれる'], 3: ['小さな滝は矢印の水路へ'], 4: ['行ったり来たりするあひるに注意'] },
  },
  en: {
    title: 'Paper Boats', subtitle: 'Fast water, thirsty paper', start: 'Set sail', rank: 'Ranking', map: 'Choose a stream', pause: 'Paused', resume: 'Resume', retry: 'Race again', home: 'All streams', next: 'Next stream', go: 'Go!', racing: 'racing',
    place: ['1st place', '2nd place', '3rd place', '4th place'], crew: ['Ladybird (you)', 'Snail', 'Bee', 'Caterpillar'], record: 'Fastest', newBest: 'New record', total: 'Stars', wax: 'Watch an ad to wax your boat', waxed: 'A waxed boat stays dry longer', end: 'All eight streams raced!', again: 'Finish in the first three to go on',
    hints: { 1: ['Drag. Ride the pale water|Press ← →. Ride the pale water', 'Outside the pale water you slow down', 'Wet paper is slow. Dry it in the sun'], 2: ['It is faster behind another boat', 'Lily pads slow you down', 'White water is fast, but wet'], 3: ['Take the lane with arrows down the fall'], 4: ['Mind the duck swimming to and fro'] },
  },
};
