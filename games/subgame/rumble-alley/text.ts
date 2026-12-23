// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export const TEXT = {
  zh: {
    title: '轰隆球馆', subtitle: '一推，十个瓶子全倒', solo: '一个人打', versus: '和电脑比', local: '同机 2 到 4 人', online: '网上 2 到 4 人', rank: '排行榜',
    names: ['獾', '野兔', '熊', '蟾蜍'], levels: ['好说话', '有两下', '高手'], alleys: ['港口老船屋', '极光冰洞', '沙漠夜灯', '早晨花房'], you: '你', cpu: '电脑', player: 'n 号',
    who: '谁来打', change: '点头像换人', where: '去哪里', strength: '电脑有多强', people: '几个人', go: '开球', back: '返回',
    turn: '轮到n', yours: '轮到你', pass: '把设备交给n', strike: '全倒！', double: '连着两次！', turkey: '火鸡！', many: '连着 n 次！', spare: '补中！', gutter: '洗沟', split: '分瓶', none: '一个没倒', down: '倒了 n 个', perfect: '完美一局！', clean: '全部收干净！',
    hints: ['左右拖动，选好站的位置', '向上一划，把球送出去', '划得弯，球就拐弯'], padHint: '左摇杆站位，右摇杆定方向，按住 A 蓄力', keyHint: '← → 站位，A D 方向，按住空格蓄力',
    pause: '歇一会儿', resume: '继续', again: '再来一局', home: '回到大厅', wins: 'n 赢了！', draw: '打平了！', done: '打完了', points: '总分', best: '最高分', newBest: '新纪录', strikes: '全倒', spares: '补中', most: '还能到 n', thinking: 'n 在瞄准',
    create: '开一条球道', join: '输入房间号', code: '房间号', share: '朋友选「网上」，输入房间号就能进来', connecting: '正在连接…', waiting: '等朋友进来', host: '房主', ready: '准备好了', notReady: '再等一下', allReady: '人齐了，可以开球', someWait: '还有人没准备好', hostStarts: '等房主开球',
    broken: '连线断了，正在重连', again2: '又连上了', lost: '连线断了，这局结束', left: 'n 走了，由电脑接着打',
    troubles: { 'no-room': '没有这个房间', full: '房间满了', playing: '他们已经开打了，等下一局', offline: '连不上，请检查网络' } as Record<string, string>,
  },
  ja: {
    title: 'ごろごろレーン', subtitle: 'ひと押しで、十本ぜんぶ', solo: 'ひとりで', versus: 'コンピューターと', local: '1台で2〜4人', online: 'ネットで2〜4人', rank: 'ランキング',
    names: ['アナグマ', 'ウサギ', 'クマ', 'カエル'], levels: ['やさしい', 'なかなか', '名人'], alleys: ['みなとの船小屋', 'オーロラの氷穴', '砂漠の夜あかり', '朝の温室'], you: 'あなた', cpu: 'CPU', player: 'n番',
    who: 'だれが投げる', change: '顔をタップで交代', where: 'どこで投げる', strength: '相手の強さ', people: '人数', go: 'はじめる', back: 'もどる',
    turn: 'nの番', yours: 'あなたの番', pass: 'nにわたしてね', strike: 'ストライク！', double: 'ダブル！', turkey: 'ターキー！', many: 'n連続！', spare: 'スペア！', gutter: 'ガター', split: 'スプリット', none: 'ミス', down: 'n本', perfect: 'パーフェクト！', clean: 'ノーミス！',
    hints: ['左右にドラッグして立つ場所をきめる', '上にはらうと投げる', '曲げてはらうと球も曲がる'], padHint: '左スティックで位置、右で向き、A長押しで力', keyHint: '← → 位置、A D 向き、スペース長押しで力',
    pause: 'ひと休み', resume: 'つづける', again: 'もう1ゲーム', home: 'ロビーへ', wins: 'nの勝ち！', draw: '引き分け！', done: 'ゲーム終了', points: 'スコア', best: 'ベスト', newBest: '新記録', strikes: 'ストライク', spares: 'スペア', most: '最高でn点', thinking: 'nがねらっている',
    create: 'レーンをひらく', join: 'ルーム番号を入力', code: 'ルーム番号', share: 'ともだちは「ネットで」から番号を入力', connecting: '接続中…', waiting: 'ともだちを待っています', host: 'ホスト', ready: '準備OK', notReady: 'ちょっと待って', allReady: 'そろいました', someWait: 'まだ準備中の人がいます', hostStarts: 'ホストの開始を待っています',
    broken: '通信が切れました。再接続中', again2: 'つながりました', lost: '通信が切れました', left: 'nが抜けました。CPUが続けます',
    troubles: { 'no-room': 'そのルームはありません', full: '満員です', playing: 'もう始まっています。次のゲームで', offline: 'つながりません。通信を確認してください' } as Record<string, string>,
  },
  en: {
    title: 'Rumble Alley', subtitle: 'One push, ten pins', solo: 'On my own', versus: 'Against the club', local: '2 to 4, one device', online: '2 to 4 online', rank: 'Ranking',
    names: ['Badger', 'Hare', 'Bear', 'Toad'], levels: ['Easy-going', 'Handy', 'Master'], alleys: ['Harbour boathouse', 'Aurora ice cave', 'Desert night lights', 'Morning glasshouse'], you: 'You', cpu: 'CPU', player: 'No. n',
    who: 'Who bowls', change: 'Tap a face to change', where: 'Where', strength: 'How good are they', people: 'Players', go: 'Bowl', back: 'Back',
    turn: 'n to bowl', yours: 'Your turn', pass: 'Hand over to n', strike: 'Strike!', double: 'Double!', turkey: 'Turkey!', many: 'n in a row!', spare: 'Spare!', gutter: 'Gutter ball', split: 'Split', none: 'Missed', down: 'n down', perfect: 'Perfect game!', clean: 'Clean game!',
    hints: ['Drag sideways to choose where to stand', 'Swipe up to roll the ball', 'Swipe in a bend and the ball curves'], padHint: 'Left stick: stand, right: aim, hold A: power', keyHint: '← → stand, A D aim, hold Space for power',
    pause: 'Paused', resume: 'Resume', again: 'Another game', home: 'Lobby', wins: 'n wins!', draw: 'A draw!', done: 'Game over', points: 'Score', best: 'Best', newBest: 'New best', strikes: 'Strikes', spares: 'Spares', most: 'Up to n', thinking: 'n is aiming',
    create: 'Open a lane', join: 'Enter a room code', code: 'Room', share: 'Friends choose "online" and type in the code', connecting: 'Connecting…', waiting: 'Waiting for friends', host: 'Host', ready: 'Ready', notReady: 'Not yet', allReady: 'Everybody is ready', someWait: 'Somebody is not ready yet', hostStarts: 'The host will start',
    broken: 'Line is down, trying again', again2: 'Connected again', lost: 'The line is lost', left: 'n has left, the club plays on',
    troubles: { 'no-room': 'There is no such room', full: 'The room is full', playing: 'They are bowling already, wait for the next game', offline: 'No connection, please check your network' } as Record<string, string>,
  },
};
export type Words = typeof TEXT.en;
