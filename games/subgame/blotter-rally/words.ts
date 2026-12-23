// Every word of the game in three languages.

import type { Thing } from './rules';

export type Words = { en: string; ja: string; zh: string };
type W = [en: string, ja: string, zh: string];
const w = ([en, ja, zh]: W): Words => ({ en, ja, zh });
const all = <K extends string>(o: Record<K, W>): Record<K, Words> => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, w(v as W)])) as Record<K, Words>;

export const TEXT = all({
  driving: ['Driving', '走りかた', '开车'], things: ['Things', 'アイテム', '道具'],
  title: ['Blotter Rally', 'つくえラリー', '书桌拉力赛'],
  sub: ['Tiny karts on a very big desk', '大きな机の、小さなレース', '超大的书桌，超小的赛车'],
  alone: ['Race', 'ひとりであそぶ', '单人比赛'],
  two: ['Two players', 'ふたりであそぶ', '双人同屏'],
  online: ['Online with friends', '友だちとオンライン', '和朋友联网'],
  help: ['How to play', 'あそびかた', '怎么玩'],
  back: ['Back', 'もどる', '返回'],
  start: ['Start', 'スタート', '开始'],
  tour: ['Cup', 'カップ', '杯赛'],
  tourNote: ['All six desks, points for every place', '六つの机をつづけて走り、順位で点が入る', '连跑六张书桌，按名次积分'],
  single: ['One race', '1レース', '单场'],
  rivals: ['Rivals', '相手', '对手'],
  easy: ['Easy', 'やさしい', '轻松'], middle: ['Normal', 'ふつう', '一般'], hard: ['Cheeky', 'てごわい', '难缠'],
  aid: ['Steering help', 'ハンドル補助', '转向辅助'],
  on: ['On', 'あり', '开'], off: ['Off', 'なし', '关'],
  aidNote: ['The kart drives by itself. The help turns with the road a little.', 'アクセルは自動。補助ありなら、カーブで少し曲がってくれます。', '自动前进。开着辅助时，会顺着弯道帮你转一点。'],
  speed: ['Speed', '最高速', '极速'], push: ['Start', '加速', '加速'], hold: ['Weight', '重さ', '重量'],
  p1: ['Left', '左の人', '左边'], p2: ['Right', '右の人', '右边'],
  lap: ['Lap', '周', '圈'], last: ['Last lap!', 'ラスト1周！', '最后一圈！'],
  go: ['Go!', 'スタート！', '冲！'],
  nowPress: ['Now hold *!', 'いま*を押す！', '现在按住*！'],
  quick: ['Quick start!', 'ロケットスタート！', '抢到好起步！'],
  stall: ['Too early!', '早すぎた！', '踩太早了！'],
  best: ['Best', 'ベスト', '最快'], fresh: ['New record!', '新記録！', '新纪录！'],
  pause: ['Pause', 'ポーズ', '暂停'], resume: ['Go on', 'つづける', '继续'], again: ['Once more', 'もう一度', '再来一次'], leave: ['Leave', 'やめる', '离开'], next: ['Next desk', '次の机', '下一张书桌'],
  points: ['points', '点', '分'], finish: ['Finish', 'ゴール', '到达终点'], total: ['Final standing', '総合順位', '总成绩'],
  loading: ['Tidying the desk …', '机をかたづけています…', '正在收拾书桌……'],
  draft: ['Slipstream', 'スリップストリーム', '跟上尾流'],
  hit: ['You got', '命中！', '打中了'], chased: ['A paper plane is after you!', '紙ひこうきが来る！', '纸飞机追来了！'], hooked: ['A paper clip has hooked you!', 'クリップにつかまった！', '被回形针钩住了！'],
  off_road: ['Back to the paper!', '紙の上にもどろう！', '回到纸路上！'],
  create: ['Open a room', '部屋をつくる', '开一个房间'], join: ['Enter a code', 'コードで入る', '输入房间号'],
  room: ['Room', '部屋', '房间号'], share: ['Tell your friends this code. Up to four can race.', 'このコードを友だちに。4人まで走れます。', '把房间号告诉朋友，最多四人一起跑。'],
  ready: ['Ready', '準備OK', '准备好了'], notReady: ['Not yet', 'まだ', '还没好'], unready: ['Cancel', '取り消す', '取消准备'], notAll: ['Friends get ready …', '友だちの準備中…', '等朋友准备……'], player: ['Player', 'プレイヤー', '玩家'], menu: ['Menu', 'メニュー', '菜单'], goesOn: ['The race goes on meanwhile.', 'レースは続いています。', '比赛还在继续。'], left: ['left', '退出', '已离开'],
  waiting: ['Waiting for friends …', '友だちを待っています…', '等朋友加入……'],
  hostPicks: ['The host picks the desk.', 'コースは部屋主がえらびます。', '由房主选赛道。'], you: ['You', 'あなた', '你'],
  noRoom: ['No room with this code.', 'この部屋は見つかりません。', '没有这个房间。'], full: ['The room is full.', '満員です。', '房间已经满了。'], playing: ['They are racing right now. Try again in a moment.', 'いまレース中です。少しあとでどうぞ。', '他们正在比赛，过一会儿再试。'], offline: ['No connection.', 'つながりません。', '连不上网络。'],
  down: ['Your line is down …', '通信が切れました…', '你的网络断了……'], gone: ['has left', 'が抜けました', '离开了'], connect: ['Connecting …', 'つないでいます…', '正在连接……'],
  fill: ['Computer drivers fill the free places.', '空いた場所はコンピューターが走ります。', '空位由电脑车手补上。'],
  keysOne: ['← → steer   Space drift   E use', '← → 曲がる　スペース ドリフト　E つかう', '← → 转向　空格 漂移　E 用道具'],
  keysPad: ['Stick steer   A drift   X use', 'スティック 曲がる　A ドリフト　X つかう', '摇杆 转向　A 漂移　X 用道具'],
  keysTouch: ['Steer with the stick, drift and use with the buttons', 'スティックで曲がり、ボタンでドリフトとアイテム', '摇杆转向，按钮漂移和用道具'],
  keysLeft: ['A D steer   Space drift   E use', 'A D 曲がる　スペース ドリフト　E つかう', 'A D 转向　空格 漂移　E 用道具'],
  keysRight: ['← → steer   Shift drift   Ctrl use', '← → 曲がる　Shift ドリフト　Ctrl つかう', '← → 转向　Shift 漂移　Ctrl 用道具'],
});

export const BUTTONS = all({ slide: ['Drift', 'ドリフト', '漂移'], use: ['Use', 'つかう', '道具'] });

export const TRACKS = all({
  mat: ['Cutting Mat', 'カッターマットの朝', '切割垫的早晨'], books: ['Book Mountain', '本のやまみち', '书山小路'], ink: ['Spilt Ink', 'こぼれたインク', '墨水湖'],
  paint: ['Paint Box', '絵の具ばこ', '颜料盒'], atlas: ['Old Atlas', '古い地図帳', '旧地图册'], lamp: ['Midnight Lamp', '真夜中のスタンド', '午夜台灯'],
});
export const KART_NAMES = all({
  light: ['quick to start, easily pushed', '出だしは速いが、押されやすい', '起步快，容易被撞开'], even: ['good at everything', 'なんでもこなす', '样样都行'],
  heavy: ['fast and heavy, slow to start', '速くて重い、出だしはゆっくり', '又快又重，起步慢'], nimble: ['drifts charge fastest', 'ドリフトの力がたまりやすい', '漂移蓄力最快'],
});
export const THING_NAMES: Record<Thing, Words> = all({
  eraser: ['Eraser', 'けしゴム', '橡皮'], plane: ['Paper plane', '紙ひこうき', '纸飞机'], note: ['Sticky note', 'ふせん', '便利贴'], ink: ['Drop of ink', 'インクのしずく', '墨水滴'],
  band: ['Rubber band', '輪ゴム', '橡皮筋'], clip: ['Paper clip', 'クリップ', '回形针'], bubble: ['Bubble wrap', '気泡シート', '气泡膜'], key: ['Wind-up key', 'ぜんまい', '发条钥匙'],
});
export const THING_HOW: Record<Thing, Words> = all({
  eraser: ['Skids ahead and spins whoever it meets. Hold ↓ to throw it back.', '前へすべり、当たるとスピン。↓ で後ろへ。', '往前滑，撞到谁谁打转。按住 ↓ 往后扔。'], plane: ['Flies to the kart ahead of you.', 'すぐ前の車へ飛んでいく。', '飞向你前面的那辆车。'],
  note: ['Lies on the road and sticks to a face.', '道に置く。ふむと顔にはりつく。', '贴在路上，谁踩到就糊在脸上。'], ink: ['Makes a slippery puddle behind you.', '後ろにインクだまり。ふむとすべる。', '在身后留下一滩滑滑的墨水。'],
  band: ['One big push.', 'ぐんと一気に加速。', '猛地弹出去。'], clip: ['Hooks the kart ahead and pulls you up to it.', '前の車につかまって追いつく。', '钩住前车，把你拉过去。'],
  bubble: ['Saves you from one hit.', '一回だけ守ってくれる。', '替你挡一次。'], key: ['Fast and unstoppable for five seconds.', '5秒間、速くて止まらない。', '五秒飞快，谁也拦不住。'],
});

/** The sentence with the names of what the player has in the hands instead of the keys. */
export function held(text: string, lang: keyof Words, device: 'keys' | 'touch' | 'pad'): string {
  if (device === 'keys') return text;
  const slide = device === 'pad' ? 'A' : { ja: '「ドリフト」', en: 'Drift', zh: '“漂移”' }[lang], use = device === 'pad' ? 'X' : { ja: '「つかう」', en: 'Use', zh: '“道具”' }[lang], stick = { ja: 'スティック', en: 'the stick', zh: '摇杆' }[lang];
  return text.replace(lang === 'en' ? '← →' : /← → ?/, stick).replace(/SPACE|スペース|空格/g, slide).replace(/\bE\b/g, use).replace('↑', stick).replace('↓', { ja: 'スティック下', en: 'the stick down', zh: '摇杆向下' }[lang]);
}
/** The pages of "How to play": a heading, and a sentence. */
export const HOW: [Words, Words][] = ([
  [['Drive', '走る', '开车'], ['The kart goes by itself. Steer with ← → and stay on the paper: beside it and on glue you are slow, ink is slippery, orange strokes push.', '車はひとりでに進みます。← → で曲がり、紙の上を走ろう。紙の外とのりの上は遅く、インクはすべり、オレンジの線で加速。', '车会自己往前开。用 ← → 转向，别离开纸路：开到纸外或压到胶水会变慢，墨水打滑，橙色笔画会加速。']],
  [['Drift', 'ドリフト', '漂移'], ['Hold SPACE while turning. The sparks go blue, orange, red: let go, and the longer you drifted, the stronger the push.', '曲がりながらスペースを押しつづけると、火花が青、オレンジ、赤に。放すと、長いほど強く加速。', '转弯时按住空格漂移，火花会变蓝、变橙、变红。松开就冲刺，漂得越久冲得越猛。']],
  [['Parcels', '小包', '包裹'], ['Drive through a parcel and press E to use what was inside. Whoever is far behind finds better things.', '小包を通るとアイテムが出ます。E でつかおう。後ろにいるほど、いいものが出ます。', '开过包裹就能拿到道具，按 E 使用。落在后面越多，拿到的越好。']],
  [['Stars', '星', '星星'], ['Five star stickers give a push. The yellow rulers inside sharp bends are short cuts.', '星のシールを五つ集めると加速。急カーブの内側にある黄色い定規は近道です。', '集满五颗星星贴纸就冲一下。急弯内侧的黄色尺子是近道。']],
  [['Quick start', 'スタート', '起步'], ['Press SPACE just as the last light comes on, not earlier.', '最後のランプがつくころにスペース。早すぎてはいけません。', '最后一盏灯亮起时按空格，别太早。']],
] as [W, W][]).map(([a, b]) => [w(a), w(b)]);
