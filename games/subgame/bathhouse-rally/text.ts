// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export const TEXT = {
  zh: {
    title: '汤屋乒乓', subtitle: '泡完澡，来一局', solo: '和馆里的人打', local: '同机两个人', online: '网上两个人', rank: '排行榜', longest: '最长 n 拍',
    names: ['小虎', '阿菊婆婆', '烧炉大叔', '小枫'], manner: ['快，喜欢打直线', '爱削球，会放短球', '力气大，准头差', '旋转多，会拐弯'], levels: ['随便打打', '认真了', '馆主'], halls: ['晚上的休息厅', '雪中露天汤', '锅炉房', '傍晚的晾衣台'], you: '你', first: '甲', second: '乙',
    who: '你是谁', foe: '和谁打', both: '谁对谁', strength: '对手多强', games: '打几局', one: '一局', three: '三局两胜', seats: '怎么坐', across: '面对面', beside: '并排', go: '开打', back: '返回',
    serveYou: '你发球：向上一划|你发球：按空格|你发球：按 A 键', serveFoe: 'n 发球', perfect: '正好！', early: '早了', late: '晚了', out: '出界', net: '下网', missed: '没接到', rally: 'n 拍', gamePoint: '局点', matchPoint: '赛点', gameTo: 'n 拿下这局', edge: '擦边！',
    hints: ['球落台弹起、白圈收拢时，向上一划', '往哪边划，球就往哪边去', '划得快是重球，向下划是削球'], padHint: '摇杆选落点，A 键击球；按着上是重球，按着下是削球', keyHint: '方向键选落点，空格击球；按着上是重球，按着下是削球', twoHint: '甲：A D W S + 空格　　乙：方向键 + 回车', faceHint: '各划自己这一半',
    pause: '歇一会儿', resume: '继续', again: '再打一场', home: '回到大厅', wins: 'n 赢了！', winner: '赢', rallyBest: '最长来回', newBest: '新纪录', perfects: '正好',
    create: '开一张球台', join: '输入房间号', code: '房间号', share: '把房间号告诉朋友，一起来打', connecting: '正在连接…', waiting: '等朋友进来', host: '房主', ready: '准备好了', notReady: '再等一下', allReady: '人齐了，可以开打', someWait: '朋友还没准备好', hostStarts: '等房主开始', change: '点头像换人',
    broken: '连线断了，正在重连', again2: '又连上了', lost: '连线断了，这场结束', left: 'n 走了，由馆里的人接着打', far: '等对方回来',
    troubles: { 'no-room': '没有这个房间', full: '房间满了', playing: '他们已经开打了', offline: '连不上，请检查网络' } as Record<string, string>,
  },
  ja: {
    title: 'ゆあがり卓球', subtitle: 'ひと風呂あびて、もう一本', solo: '宿のみんなと', local: '1台でふたり', online: 'ネットでふたり', rank: 'ランキング', longest: '最長 n回',
    names: ['トラ', 'キクばあ', '釜じい', 'カエデ'], manner: ['速くてまっすぐ', 'カットと短い球', '力持ち、ちょっと雑', '回転と曲がる球'], levels: ['のんびり', '本気', '宿の主'], halls: ['夜の休憩所', '雪の露天風呂', 'ボイラー室', '夕ぐれの物干し台'], you: 'あなた', first: '1P', second: '2P',
    who: 'あなたは', foe: '相手は', both: 'だれとだれ', strength: '相手の強さ', games: 'ゲーム数', one: '1ゲーム', three: '2ゲーム先取', seats: 'すわりかた', across: '向かい合わせ', beside: 'ならんで', go: 'はじめる', back: 'もどる',
    serveYou: 'サーブ：上にはらう|サーブ：スペース|サーブ：Aボタン', serveFoe: 'nのサーブ', perfect: 'ぴったり！', early: '早い', late: '遅い', out: 'アウト', net: 'ネット', missed: '空ぶり', rally: 'n回', gamePoint: 'ゲームポイント', matchPoint: 'マッチポイント', gameTo: 'nがこのゲームをとった', edge: 'エッジ！',
    hints: ['はずんだ球に白い輪がちぢんだら、上にはらう', 'はらった方へ球がとぶ', '速くはらうと強打、下にはらうとカット'], padHint: 'スティックでねらい、Aで打つ。上は強打、下はカット', keyHint: '矢印でねらい、スペースで打つ。上は強打、下はカット', twoHint: '1P：A D W S + スペース　2P：矢印 + Enter', faceHint: '自分の側の画面をはらう',
    pause: 'ひと休み', resume: 'つづける', again: 'もう1試合', home: 'ロビーへ', wins: 'nの勝ち！', winner: '勝ち', rallyBest: '最長ラリー', newBest: '新記録', perfects: 'ぴったり',
    create: '台をひらく', join: 'ルーム番号を入力', code: 'ルーム番号', share: 'ルーム番号をともだちに伝えてね', connecting: '接続中…', waiting: 'ともだちを待っています', host: 'ホスト', ready: '準備OK', notReady: 'ちょっと待って', allReady: 'そろいました', someWait: '相手はまだ準備中です', hostStarts: 'ホストの開始を待っています', change: '顔をタップで交代',
    broken: '通信が切れました。再接続中', again2: 'つながりました', lost: '通信が切れました', left: 'nが抜けました。宿の人が続けます', far: '相手を待っています',
    troubles: { 'no-room': 'そのルームはありません', full: '満員です', playing: 'もう始まっています', offline: 'つながりません。通信を確認してください' } as Record<string, string>,
  },
  en: {
    title: 'Bathhouse Rally', subtitle: 'A hot bath, then a quick game', solo: 'Play the house', local: 'Two, one device', online: 'Two online', rank: 'Ranking', longest: 'best n',
    names: ['Tora', 'Granny Kiku', 'Stoker', 'Kaede'], manner: ['Quick and straight', 'Chops and drops', 'Strong, not so exact', 'Lots of spin'], levels: ['For fun', 'Serious', 'Landlord'], halls: ['Evening lounge', 'Snowy open-air bath', 'Boiler room', 'Drying roof at sunset'], you: 'You', first: 'P1', second: 'P2',
    who: 'You are', foe: 'Against', both: 'Who plays', strength: 'How strong', games: 'Games', one: 'One', three: 'Best of 3', seats: 'Seats', across: 'Face to face', beside: 'Side by side', go: 'Play', back: 'Back',
    serveYou: 'Your serve: swipe up|Your serve: Space|Your serve: A', serveFoe: 'n serves', perfect: 'Perfect!', early: 'Early', late: 'Late', out: 'Out', net: 'Net', missed: 'Missed', rally: 'n strokes', gamePoint: 'Game point', matchPoint: 'Match point', gameTo: 'n takes the game', edge: 'Edge!',
    hints: ['After the bounce, when the ring closes, swipe up', 'The ball goes where you swipe', 'Quick swipe: hard. Swipe down: chop'], padHint: 'Stick aims, A hits. Up: hard, down: chop', keyHint: 'Arrows aim, Space hits. Up: hard, down: chop', twoHint: 'P1: A D W S + Space    P2: arrows + Enter', faceHint: 'Swipe on your own half',
    pause: 'Paused', resume: 'Resume', again: 'Another match', home: 'Lobby', wins: 'n wins!', winner: 'won', rallyBest: 'Longest rally', newBest: 'New best', perfects: 'Perfect',
    create: 'Open a table', join: 'Enter a room code', code: 'Room', share: 'Tell a friend the room code', connecting: 'Connecting…', waiting: 'Waiting for a friend', host: 'Host', ready: 'Ready', notReady: 'Not yet', allReady: 'Everybody is ready', someWait: 'Your friend is not ready yet', hostStarts: 'The host will start', change: 'Tap your face to change',
    broken: 'Line is down, trying again', again2: 'Connected again', lost: 'The line is lost', left: 'n has left, the house plays on', far: 'Waiting for the other side',
    troubles: { 'no-room': 'There is no such room', full: 'The room is full', playing: 'They are playing already', offline: 'No connection, please check your network' } as Record<string, string>,
  },
};
export type Words = typeof TEXT.en;
