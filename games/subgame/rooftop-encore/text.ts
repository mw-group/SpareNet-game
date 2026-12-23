// All words of the game, in three languages. A # stands for a number or a name.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
export const fill = (text: string, n: string | number): string => text.replace('#', String(n));

export const TEXT = {
  zh: {
    title: '天台返场', subtitle: '踩准第四拍，整座城市陪你跳', solo: '开始跳', timing: '校准声音', rank: '排行榜', start: '上场', levels: ['热身', '跳开了', '全场焦点'], levelHelp: ['每排 2 到 4 个箭头，按错不用重来', '每排 3 到 6 个箭头，按错从头按', '每排 5 到 8 个箭头，按错从头按'],
    best: '最好 #', never: '还没跳过', hit: '踩！', loading: '音响正在预热…',
    howKeys: '按顺序按方向键，两束光碰到一起时按空格', howTouch: '左边按顺序点箭头，两束光碰到一起时点右边', howPad: '按顺序按十字键，两束光碰到一起时按 A',
    perfect: '完美', good: '漂亮', fair: '还行', miss: '踩空了', next: '下一排！', early: '早了一点', late: '晚了一点', unfinished: '箭头还没按完', wrong: '箭头不对，接着按这个', again1: '箭头不对，从头按', listen: '跟着音乐数：一、二、三、踩',
    pause: '歇口气', resume: '接着跳', restart: '从头跳', menu: '回到选择', failed: '曲子没有传到', failedWhy: '看一下网络，再试一次', retry: '再试一次',
    again: '再跳一次', change: '换个难度', record: '新纪录！', most: '最长连续完美', shine: '亮度 #%', short: '再亮 #%，就有第一颗星', further: '再亮 #%，就多一颗星', harder: '跳得漂亮！下次试试“#”', top: '满场都是你的光',
    ends: ['风有点大，再来一次', '灯为你亮了', '隔壁楼顶都在看你', '整座城市都是你的舞台'],
    timingHelp: '听着声音，跟着每一声“嗒”点这里', timingKeys: '听着声音，跟着每一声“嗒”按空格', timingWhy: '蓝牙耳机的声音会慢一点，在这里调好', more: '再点 # 下', moreKeys: '再按 # 下', found: '调好了', uneven: '忽快忽慢，再来一轮', now: '# 毫秒', reset: '归零', done: '好了',
  },
  ja: {
    title: '屋上アンコール', subtitle: '4拍目を踏めば、街じゅうが踊りだす', solo: '踊る', timing: '音のタイミング', rank: 'ランキング', start: 'ステージへ', levels: ['ウォームアップ', 'のってきた', '主役'], levelHelp: ['1列に矢印2〜4個。まちがえてもそのまま続けられます', '1列に矢印3〜6個。まちがえると列のはじめから', '1列に矢印5〜8個。まちがえると列のはじめから'],
    best: 'ベスト #', never: 'はじめて', hit: '踏む', loading: 'スピーカーを温めています…',
    howKeys: '矢印キーを順番に。光が重なったらスペース', howTouch: '左で矢印を順番に。光が重なったら右をタップ', howPad: '十字キーを順番に。光が重なったら A',
    perfect: 'パーフェクト', good: 'いいね', fair: 'まあまあ', miss: 'のがした', next: '次の列！', early: '少し早い', late: '少し遅い', unfinished: '矢印が残っていた', wrong: '矢印ちがい。つづけてこの矢印', again1: '矢印ちがい。列のはじめから', listen: '音に合わせて、1・2・3・踏む！',
    pause: 'ひと息', resume: 'つづける', restart: 'はじめから', menu: 'えらびなおす', failed: '曲が届きませんでした', failedWhy: '通信を確かめて、もう一度どうぞ', retry: 'もう一度',
    again: 'もう一度踊る', change: '難しさを変える', record: '新記録！', most: '連続パーフェクト', shine: '輝き #%', short: 'あと #% で最初の星', further: 'あと #% で星がもう1つ', harder: 'お見事！次は「#」に挑戦', top: '屋上じゅうがあなたの光',
    ends: ['風が強かった。もう一度', '明かりがついた', '向かいの屋上も見ている', '街ぜんぶがあなたのステージ'],
    timingHelp: '音をよく聞いて、「コツ」に合わせてここをタップ', timingKeys: '音をよく聞いて、「コツ」に合わせてスペース', timingWhy: 'Bluetoothのイヤホンは音が少し遅れます。ここで合わせられます', more: 'あと # 回', moreKeys: 'あと # 回', found: '合いました', uneven: 'ばらつきました。もう一度', now: '# ミリ秒', reset: '0にもどす', done: 'できた',
  },
  en: {
    title: 'Rooftop Encore', subtitle: 'Land the fourth beat and the city dances with you', solo: 'Dance', timing: 'Sound timing', rank: 'Ranking', start: 'On stage', levels: ['Warm-up', 'In the flow', 'Spotlight'], levelHelp: ['2 to 4 arrows a row, a wrong one costs nothing', '3 to 6 arrows a row, a wrong one restarts it', '5 to 8 arrows a row, a wrong one restarts it'],
    best: 'Best #', never: 'Not danced yet', hit: 'Hit', loading: 'Warming up the speakers…',
    howKeys: 'Press the arrows in order, then Space when the lights meet', howTouch: 'Tap the arrows on the left, then the right when the lights meet', howPad: 'Press the d-pad in order, then A when the lights meet',
    perfect: 'Perfect', good: 'Great', fair: 'Okay', miss: 'Missed', next: 'Next row!', early: 'A little early', late: 'A little late', unfinished: 'Arrows were left', wrong: 'Wrong arrow, go on with this one', again1: 'Wrong arrow, from the start', listen: 'Count along: one, two, three, hit',
    pause: 'Catch your breath', resume: 'Go on', restart: 'From the start', menu: 'Choose again', failed: 'The song did not arrive', failedWhy: 'Check the connection and try again', retry: 'Try again',
    again: 'Once more', change: 'Change level', record: 'New best!', most: 'Perfects in a row', shine: '#% shine', short: '#% more shine for the first star', further: '#% more shine for another star', harder: 'Beautiful! Try “#” next', top: 'The whole roof is yours',
    ends: ['A windy night, try once more', 'The lights are on', 'The other roofs are watching', 'The whole city is your stage'],
    timingHelp: 'Listen, and tap here with every tick', timingKeys: 'Listen, and press Space with every tick', timingWhy: 'Bluetooth sound arrives a little late. Set it right here', more: '# more', moreKeys: 'Press # more times', found: 'All set', uneven: 'Too uneven, once more', now: '# ms', reset: 'Back to 0', done: 'Done',
  },
};
export type Words = typeof TEXT.en;
