// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';
import type { Count } from './run';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export const TEXT = {
  ja: {
    title: 'しおあかり', subtitle: '満ち潮より先に、灯台へ', start: 'はしる', rank: 'ランキング', best: 'ベスト', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: 'タイトルへ',
    lose: '潮に追いつかれた', score: 'スコア', newBest: '新記録', meters: 'きょり', light: 'あかり', lamp: '灯台', goals: 'めあて', done: '達成', factor: 'スコア倍率',
    hints: ['上にスワイプでジャンプ|↑ でジャンプ', '下にスワイプでくぐる|↓ でくぐる', '左右にスワイプでよける|← → でよける'], why: 'ぶつかると潮が近づく。うまく走れば引く', near: '潮がすぐ後ろ！もうぶつからないで', lit: '灯台がともった！', shell: '貝がらがあかりを集める', bubble: '泡が一度だけ守ってくれる', kite: '凧で空へ',
    revive: '広告を見てつづける', giveUp: 'おわる', reviveTitle: 'まだ走れる？',
  },
  zh: {
    title: '潮光', subtitle: '赶在涨潮之前，跑向灯塔', start: '出发', rank: '排行榜', best: '最高分', pause: '歇一会儿', resume: '继续', retry: '再来一次', home: '回到标题',
    lose: '被潮水追上了', score: '得分', newBest: '新纪录', meters: '距离', light: '光', lamp: '灯塔', goals: '目标', done: '完成', factor: '得分倍率',
    hints: ['上滑跳跃|↑ 跳跃', '下滑钻过去|↓ 钻过去', '左右滑换道|← → 换道'], why: '撞一次，潮水就近一步。跑稳了它会退', near: '潮水就在身后！别再撞上东西', lit: '灯塔亮了！', shell: '贝壳会吸来光', bubble: '泡泡替你挡一次', kite: '乘风筝飞起来',
    revive: '看广告继续', giveUp: '结束', reviveTitle: '还能继续跑？',
  },
  en: {
    title: 'TIDELIGHT', subtitle: 'Outrun the sea, light the way', start: 'Run', rank: 'Ranking', best: 'Best', pause: 'Paused', resume: 'Resume', retry: 'Run again', home: 'Title',
    lose: 'The tide caught you', score: 'Score', newBest: 'New best', meters: 'Distance', light: 'Lights', lamp: 'Lighthouses', goals: 'Goals', done: 'Done', factor: 'Score multiplier',
    hints: ['Swipe up to jump|Press ↑ to jump', 'Swipe down to duck|Press ↓ to duck', 'Swipe to change lanes|Press ← → to change lanes'], why: 'Hits let the tide catch up. Run clean!', near: 'The tide is close! No more hits', lit: 'The lighthouse is lit!', shell: 'The shell draws in lights', bubble: 'The bubble takes one hit', kite: 'Up with the kite',
    revive: 'Watch an ad to go on', giveUp: 'Finish', reviveTitle: 'Keep running?',
  },
};
export type Words = typeof TEXT.en;

/** Goals, all to be reached within one run. `n` in the sentence is the number asked for. */
export const GOALS: Record<Count, { base: number; more: number; text: Record<Lang, string> }> = {
  light: { base: 60, more: 60, text: { ja: 'あかりを n こ集める', zh: '收集 n 个光', en: 'Collect n lights' } },
  meters: { base: 600, more: 500, text: { ja: 'n m 走る', zh: '跑 n 米', en: 'Run n m' } },
  jump: { base: 12, more: 10, text: { ja: 'n 回ジャンプする', zh: '跳 n 次', en: 'Jump n times' } },
  slide: { base: 8, more: 7, text: { ja: 'n 回くぐる', zh: '下滑 n 次', en: 'Duck n times' } },
  lamp: { base: 1, more: 1, text: { ja: '灯台を n つともす', zh: '点亮 n 座灯塔', en: 'Light n lighthouses' } },
  gift: { base: 2, more: 1, text: { ja: '道具を n こ取る', zh: '拿到 n 个道具', en: 'Take n gifts' } },
  boat: { base: 3, more: 3, text: { ja: '舟の上を n そう走る', zh: '跑过 n 条船', en: 'Run over n boats' } },
  dark: { base: 120, more: 40, text: { ja: 'あかりを取らずに n m 走る', zh: '不拿光跑 n 米', en: 'Run n m without a light' } },
};
