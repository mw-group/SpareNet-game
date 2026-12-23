// All words of the game, in three languages. A # stands for a number or a name.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
export const fill = (text: string, n: string | number): string => text.replace('#', String(n));

export const TEXT = {
  zh: {
    title: '点灯太鼓', subtitle: '一声鼓，一盏灯', solo: '一个人打', duo: '两个人一起打', timing: '校准声音', rank: '排行榜',
    levels: ['慢慢来', '跟上了', '鼓手'], start: '开始', first: '左边的人', second: '右边的人', best: '最好 #', never: '还没打过', speed: '灯笼速度', speeds: ['慢', '中', '快'],
    left: '左手', right: '右手', tap: '点这里', key: '按 #', tapHere: '灯笼滑进圈里，就点那一边', gold: '金色的灯笼：两只手一起', roll: '连着敲！',
    perfect: '正好', good: '不错', miss: '漏了', next: '下一盏！', hint: '细圈合到草圈上，就敲', failed: '曲子没有传到', failedWhy: '看一下网络，再试一次', retry: '再试一次', early: '早了', late: '晚了', combo: '连击', loading: '乐手正在就位…',
    pause: '歇一会儿', resume: '继续', restart: '从头再来', songs: '回到选歌', again: '再来一次', light: '点亮了 #%', most: '最长连击', record: '新纪录！', win: '这边更亮！', tie: '一样亮',
    ends: ['灯亮起来了', '巷子里真热闹', '整条巷子都亮了', '满天灯火'],
    timingHelp: '听着声音，跟着每一声“嗒”点这里', timingKeys: '听着声音，跟着每一声“嗒”按 F 或 J', timingWhy: '蓝牙耳机的声音会慢一点，在这里调好', more: '再点 # 下', found: '调好了', uneven: '忽快忽慢，再来一轮', now: '# 毫秒', reset: '归零', done: '好了',
  },
  ja: {
    title: 'ともし太鼓', subtitle: 'ひと打ち、ひとつ灯る', solo: 'ひとりで打つ', duo: 'ふたりで打つ', timing: '音のタイミング', rank: 'ランキング',
    levels: ['のんびり', 'いい調子', '太鼓打ち'], start: 'はじめる', first: '左の人', second: '右の人', best: 'ベスト #', never: 'まだ打っていません', speed: 'ちょうちんの速さ', speeds: ['ゆっくり', 'ふつう', '速い'],
    left: '左手', right: '右手', tap: 'ここをタップ', key: '# キー', tapHere: '輪に入ったら、その側をタップ', gold: '金のちょうちんは両手で', roll: 'つづけて打て！',
    perfect: 'ぴたり', good: 'よし', miss: 'のがした', next: '次の灯り！', hint: '細い輪が重なったら打つ', failed: '曲が届きませんでした', failedWhy: '通信を確かめて、もう一度どうぞ', retry: 'もう一度', early: '早い', late: '遅い', combo: 'れんだ', loading: '囃子方が支度中…',
    pause: 'ひと休み', resume: 'つづける', restart: 'はじめから', songs: '曲えらびへ', again: 'もう一度', light: '#% 灯った', most: '最長れんだ', record: '新記録！', win: 'こちらが明るい！', tie: '同じ明るさ',
    ends: ['灯りがともりはじめた', '通りがにぎわってきた', '通りじゅうに灯りがついた', '空いっぱいの灯り'],
    timingHelp: '音をよく聞いて、「コツ」に合わせてここをタップ', timingKeys: '音をよく聞いて、「コツ」に合わせて F か J', timingWhy: 'Bluetoothのイヤホンは音が少し遅れます。ここで合わせられます', more: 'あと # 回', found: '合いました', uneven: 'ばらつきました。もう一度', now: '# ミリ秒', reset: '0にもどす', done: 'できた',
  },
  en: {
    title: 'Lantern Drums', subtitle: 'One beat, one light', solo: 'Play alone', duo: 'Two together', timing: 'Sound timing', rank: 'Ranking',
    levels: ['Easy-going', 'In the groove', 'Drummer'], start: 'Start', first: 'Left player', second: 'Right player', best: 'Best #', never: 'Not played yet', speed: 'Lantern speed', speeds: ['Slow', 'Medium', 'Fast'],
    left: 'Left', right: 'Right', tap: 'Tap here', key: 'Press #', tapHere: 'Lantern in the ring? Tap that side', gold: 'Golden lanterns: both hands', roll: 'Keep drumming!',
    perfect: 'Perfect', good: 'Good', miss: 'Missed', next: 'Next one!', hint: 'Strike when the thin circle meets the ring', failed: 'The song did not arrive', failedWhy: 'Check the connection and try again', retry: 'Try again', early: 'Early', late: 'Late', combo: 'in a row', loading: 'The band is getting ready…',
    pause: 'Taking a breath', resume: 'Go on', restart: 'From the start', songs: 'Choose a song', again: 'Once more', light: '#% alight', most: 'Longest run', record: 'New best!', win: 'Brighter!', tie: 'Equally bright',
    ends: ['The first lights are on', 'The lane is filling up', 'The whole lane is glowing', 'A sky full of lanterns'],
    timingHelp: 'Listen, and tap here with every tick', timingKeys: 'Listen, and press F or J with every tick', timingWhy: 'Bluetooth sound arrives a little late. Set it right here', more: '# more', found: 'All set', uneven: 'Too uneven, once more', now: '# ms', reset: 'Back to 0', done: 'Done',
  },
};
export type Words = typeof TEXT.en;
