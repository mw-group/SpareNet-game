// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export interface Words {
  title: string; subtitle: string; start: string; rank: string; map: string; pause: string; resume: string; retry: string; home: string; next: string; go: string; racing: string;
  place: string[]; crew: string[]; record: string; newBest: string; total: string; wax: string; waxed: string; end: string; again: string;
  /** `hints` belong to the stream with the same number, one after another. */
  hints: Record<number, string[]>;
  // For races between people.
  two: string; online: string; boats: string[]; you: string; cpu: string; stream: string; onlyOpen: string; upper: string; lower: string; left1: string; right1: string; seats: string; across: string; beside: string; leftHint: string; rightHint: string; dragHint: string; besideHint: string; faceHint: string;
  wins: string; other: string; menu: string; goesOn: string; leave: string; toRoom: string;
  create: string; join: string; code: string; share: string; connecting: string; back: string; waiting: string; host: string; ready: string; notReady: string; sayReady: string; allReady: string; someWait: string; hostStarts: string; broken: string; back2: string; left: string;
  troubles: Record<string, string>;
}
/** A text may hold three: for a finger | for keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '纸船竞渡', subtitle: '水快，纸怕湿', start: '下水', rank: '排行榜', map: '选择小溪', pause: '歇一会儿', resume: '继续', retry: '再赛一次', home: '选择小溪', next: '下一条小溪', go: '出发！', racing: '还在划',
    place: ['第一名', '第二名', '第三名', '第四名'], crew: ['瓢虫（你）', '蜗牛', '蜜蜂', '毛毛虫'], record: '最快', newBest: '新纪录', total: '星星', wax: '看广告，给船打蜡防水', waxed: '打过蜡的船不容易湿', end: '八条小溪都赛完了！', again: '进前三名才能去下一条小溪',
    hints: { 1: ['左右拖动，跟住浅色的快水|按 ← →，跟住浅色的快水', '离开浅色的水，船就慢下来', '纸湿了会变慢，晒晒太阳就干'], 2: ['跟在别的船后面更快', '荷叶会拖慢船', '白浪很快，但是会弄湿船'], 3: ['小瀑布要走箭头指的水道'], 4: ['小心来回游的鸭子'] },
    two: '同一台设备 2 人', online: '网上 2 到 4 人', boats: ['瓢虫', '蜗牛', '蜜蜂', '毛毛虫'], you: '你', cpu: '电脑', stream: '第 # 条小溪', onlyOpen: '这里只能选单人已经打开的小溪', upper: '上面', lower: '下面', left1: '1 号', right1: '2 号', seats: '怎么坐', across: '面对面', beside: '并排坐',
    leftHint: '在上半边左右拖动|1 号按 A D|1 号手柄：左摇杆', rightHint: '在下半边左右拖动|2 号按 ← →|2 号手柄：左摇杆', dragHint: '在自己这半边左右拖动', besideHint: '各拖自己的半边屏幕|1 号按 A D，2 号按 ← →|每人一个手柄，用左摇杆', faceHint: '设备平放在中间，各拖自己的半边',
    wins: '#赢了！', other: '换一条小溪', menu: '菜单', goesOn: '比赛还在继续', leave: '离开房间', toRoom: '回房间再赛一次',
    create: '开一个房间', join: '输入房间号', code: '房间号', share: '朋友选「网上」，输入房间号就能进来', connecting: '正在连接…', back: '返回', waiting: '等朋友进来，空的船由电脑划', host: '房主', ready: '准备好了', notReady: '再等一下', sayReady: '准备好了就按下面的按钮', allReady: '人齐了，可以下水', someWait: '还有人没准备好', hostStarts: '等房主开始', broken: '连线断了，正在重连', back2: '又连上了', left: '#走了，由电脑接着划',
    troubles: { 'no-room': '没有这个房间', full: '房间满了', playing: '他们已经出发了，等下一场', offline: '连不上，请检查网络' },
  },
  ja: {
    title: '紙ふねレース', subtitle: '流れははやい、紙はぬれる', start: 'うかべる', rank: 'ランキング', map: '小川をえらぶ', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: '小川をえらぶ', next: '次の小川', go: 'スタート！', racing: 'まだ',
    place: ['1位', '2位', '3位', '4位'], crew: ['てんとう虫（あなた）', 'かたつむり', 'みつばち', 'いも虫'], record: '最速', newBest: '新記録', total: '星', wax: '広告を見て、ふねにロウをぬる', waxed: 'ロウをぬったふねはぬれにくい', end: '8つの小川をこぎきった！', again: '3位までに入ると次の小川へ',
    hints: { 1: ['左右にドラッグ。明るい水にのろう|← → で動く。明るい水にのろう', '明るい水から出るとおそくなる', 'ぬれるとおそくなる。日なたでかわかそう'], 2: ['ほかのふねの後ろは速い', 'はすの葉にのるとおそくなる', '白い波は速いけれど、ぬれる'], 3: ['小さな滝は矢印の水路へ'], 4: ['行ったり来たりするあひるに注意'] },
    two: '1台で2人', online: 'ネットで2〜4人', boats: ['てんとう虫', 'かたつむり', 'みつばち', 'いも虫'], you: 'あなた', cpu: 'CPU', stream: '小川 #', onlyOpen: '一人でひらいた小川だけえらべます', upper: '上', lower: '下', left1: '1番', right1: '2番', seats: 'すわりかた', across: '向かい合う', beside: 'となり同士',
    leftHint: '上半分を左右にドラッグ|1番は A D|1番のパッド：左スティック', rightHint: '下半分を左右にドラッグ|2番は ← →|2番のパッド：左スティック', dragHint: '自分の側を左右にドラッグ', besideHint: 'それぞれ画面の半分をドラッグ|1番は A D、2番は ← →|パッドは1人1台、左スティック', faceHint: '真ん中に置いて、自分の側をドラッグ',
    wins: '#の勝ち！', other: '別の小川', menu: 'メニュー', goesOn: 'レースは続いています', leave: 'ルームを出る', toRoom: 'ルームにもどる',
    create: 'ルームをひらく', join: 'ルーム番号を入力', code: 'ルーム番号', share: 'ともだちは「ネットで」から番号を入力', connecting: '接続中…', back: 'もどる', waiting: 'ともだちを待っています。空きはCPU', host: 'ホスト', ready: '準備OK', notReady: 'ちょっと待って', sayReady: '準備ができたら下のボタン', allReady: 'そろいました', someWait: 'まだ準備中の人がいます', hostStarts: 'ホストの開始を待っています', broken: '通信が切れました。再接続中', back2: 'つながりました', left: '#が抜けました。CPUが続けます',
    troubles: { 'no-room': 'そのルームはありません', full: '満員です', playing: 'もう始まっています。次のレースで', offline: 'つながりません。通信を確認してください' },
  },
  en: {
    title: 'Paper Boats', subtitle: 'Fast water, thirsty paper', start: 'Set sail', rank: 'Ranking', map: 'Choose a stream', pause: 'Paused', resume: 'Resume', retry: 'Race again', home: 'All streams', next: 'Next stream', go: 'Go!', racing: 'racing',
    place: ['1st place', '2nd place', '3rd place', '4th place'], crew: ['Ladybird (you)', 'Snail', 'Bee', 'Caterpillar'], record: 'Fastest', newBest: 'New record', total: 'Stars', wax: 'Watch an ad to wax your boat', waxed: 'A waxed boat stays dry longer', end: 'All eight streams raced!', again: 'Finish in the first three to go on',
    hints: { 1: ['Drag. Ride the pale water|Press ← →. Ride the pale water', 'Outside the pale water you slow down', 'Wet paper is slow. Dry it in the sun'], 2: ['It is faster behind another boat', 'Lily pads slow you down', 'White water is fast, but wet'], 3: ['Take the lane with arrows down the fall'], 4: ['Mind the duck swimming to and fro'] },
    two: 'Two, one device', online: '2 to 4 online', boats: ['Ladybird', 'Snail', 'Bee', 'Caterpillar'], you: 'you', cpu: 'computer', stream: 'Stream #', onlyOpen: 'Only streams you have opened alone', upper: 'Upper', lower: 'Lower', left1: 'No. 1', right1: 'No. 2', seats: 'Seats', across: 'Face to face', beside: 'Side by side',
    leftHint: 'Drag in the upper half|No. 1: press A D|Pad 1: left stick', rightHint: 'Drag in the lower half|No. 2: press ← →|Pad 2: left stick', dragHint: 'Drag on your side', besideHint: 'Each drags in one half of the screen|No. 1: A D, no. 2: ← →|One gamepad each, left stick', faceHint: 'Lay it between you, each drags on one side',
    wins: '# wins!', other: 'Another stream', menu: 'Menu', goesOn: 'The race goes on', leave: 'Leave the room', toRoom: 'Back to the room',
    create: 'Open a room', join: 'Enter a room code', code: 'Room', share: 'Friends choose "online" and type in the code', connecting: 'Connecting…', back: 'Back', waiting: 'Waiting for friends, the computer fills in', host: 'Host', ready: 'Ready', notReady: 'Not yet', sayReady: 'Press the button when you are ready', allReady: 'Everybody is ready', someWait: 'Somebody is not ready yet', hostStarts: 'The host will start', broken: 'Line is down, trying again', back2: 'Connected again', left: '# has left, the computer rows on',
    troubles: { 'no-room': 'There is no such room', full: 'The room is full', playing: 'They have set sail already, wait for the next race', offline: 'No connection, please check your network' },
  },
};
