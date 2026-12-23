// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export const TEXT = {
  zh: {
    title: '滚雪球', subtitle: '大有大的好，小有小的路', start: '出发', rank: '排行榜', map: '选择雪坡', slope: '第 n 坡', pause: '歇一会儿', resume: '继续', retry: '再来一次', home: '选择雪坡', next: '下一坡',
    want: ['雪人想要小身体', '雪人想要中等身体', '雪人想要大身体'], fits: '身体正合适！', tooSmall: '身体太小了', tooBig: '身体太大了', burst: '雪球碎了', points: '得分', best: '最高分', newBest: '新纪录', total: '总分', bells: '铃铛', broken: '撞碎',
    revive: '看广告继续', giveUp: '结束', reviveTitle: '再滚一次？', end: '十二条雪坡都滚完了！',
    hints: ['按住左右拖动|按 ← → 左右滚', '滚过松软的雪会变大', '上面的条是雪球大小，金框是目标', '绿旗能撞碎，红旗撞不动'], hints2: ['滚过暖石会变小', '小雪球才能钻进石门拿铃铛'], hints3: ['一边是雪，一边是暖石：看前面再选'],
  },
  ja: {
    title: 'ころころ雪だま', subtitle: '大きくなる？ 小さくなる？', start: 'すべる', rank: 'ランキング', map: '坂をえらぶ', slope: '坂 n', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: '坂をえらぶ', next: '次の坂',
    want: ['小さな体がほしいな', 'ふつうの体がほしいな', '大きな体がほしいな'], fits: '体がぴったり！', tooSmall: '体が小さすぎた', tooBig: '体が大きすぎた', burst: '雪だまがくだけた', points: 'スコア', best: 'ベスト', newBest: '新記録', total: '合計', bells: '鈴', broken: 'こわした',
    revive: '広告を見てつづける', giveUp: 'おわる', reviveTitle: 'まだころがる？', end: '12の坂をすべりきった！',
    hints: ['左右にドラッグ|← → で左右に', 'ふかふかの雪で大きくなる', '上の目もりは大きさ、金のわくが目標', '緑の旗はこわせる、赤はむり'], hints2: ['あたたかい石で小さくなる', '小さければ石の門をぬけられる'], hints3: ['雪か、あたたかい石か。先を見てえらぼう'],
  },
  en: {
    title: 'Snowball Run', subtitle: 'Grow big or stay small?', start: 'Roll', rank: 'Ranking', map: 'Choose a slope', slope: 'Slope n', pause: 'Paused', resume: 'Resume', retry: 'Try again', home: 'All slopes', next: 'Next slope',
    want: ['The snowman wants a small body', 'The snowman wants a medium body', 'The snowman wants a big body'], fits: 'A perfect fit!', tooSmall: 'The body is too small', tooBig: 'The body is too big', burst: 'The snowball broke', points: 'Score', best: 'Best', newBest: 'New best', total: 'Total', bells: 'Bells', broken: 'Smashed',
    revive: 'Watch an ad to go on', giveUp: 'Finish', reviveTitle: 'Keep rolling?', end: 'All twelve slopes done!',
    hints: ['Drag left and right|Press ← →', 'Fluffy snow makes the ball grow', 'The bar is its size, gold is the goal', 'Smash green flags, not red ones'], hints2: ['Warm stones make it small again', 'Only a small ball fits the stone gate'], hints3: ['Snow or warm stones? Look ahead, then choose'],
  },
};
export type Words = typeof TEXT.en;
