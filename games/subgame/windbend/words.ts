// Every word of the game in three languages.

export type Words = { en: string; ja: string; zh: string };
type W = [en: string, ja: string, zh: string];
const w = ([en, ja, zh]: W): Words => ({ en, ja, zh });
const all = <K extends string>(o: Record<K, W>): Record<K, Words> => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, w(v as W)])) as Record<K, Words>;

export const TEXT = all({
  title: ['Windbend', '風のカーブ', '追风弯道'],
  sub: ['Six roads, eight riders, one good line', '六つの道、八人のライダー、ひとすじの走り', '六条路，八位骑手，找准那条线'],
  alone: ['Race', 'ひとりで走る', '单人比赛'],
  two: ['Two players', 'ふたりで走る', '双人同屏'],
  online: ['Online with friends', '友だちとオンライン', '和朋友联网'],
  help: ['How to ride', '乗りかた', '怎么骑'],
  back: ['Back', 'もどる', '返回'],
  start: ['Start', 'スタート', '出发'],
  tour: ['Tour', 'ツアー', '巡回赛'],
  tourNote: ['All six roads, points for every place', '六つの道をつづけて走り、順位ごとに点', '连跑六条路，按名次积分'],
  single: ['One race', '一戦', '单场'],
  rivals: ['Rivals', '相手', '对手'],
  easy: ['Easy', 'やさしい', '轻松'], middle: ['Good', 'ふつう', '一般'], hard: ['Fast', 'はやい', '高手'],
  aid: ['Riding aid', '運転アシスト', '骑行辅助'],
  on: ['On', 'あり', '开'], off: ['Off', 'なし', '关'],
  aidNote: ['The bike keeps the throttle open and helps in bends.', 'アクセルは自動、カーブで少し助けてくれます。', '自动给油，转弯时帮一点忙。'],
  speed: ['Speed', '最高速', '极速'], push: ['Start', '加速', '加速'], hold: ['Bends', 'カーブ', '过弯'],
  p1: ['Left', '左の人', '左边'], p2: ['Right', '右の人', '右边'],
  lap: ['Lap', '周', '圈'], last: ['Last lap!', 'ラスト1周！', '最后一圈！'],
  go: ['Go!', 'スタート！', '出发！'],
  quick: ['Quick start!', 'ロケットスタート！', '抢到好起步！'],
  stall: ['Too early!', '早すぎた！', '给油太早了！'],
  best: ['Best', 'ベスト', '最快'], record: ['Best race', 'ベストタイム', '最快成绩'],
  fresh: ['New record!', '新記録！', '新纪录！'],
  pause: ['Pause', 'ポーズ', '暂停'], resume: ['Go on', 'つづける', '继续'], again: ['Once more', 'もう一度', '再来一次'], leave: ['Leave', 'やめる', '离开'], next: ['Next road', '次の道', '下一条路'],
  place: ['Place', '位', '名'], points: ['points', '点', '分'], finish: ['Finish', 'ゴール', '到达终点'], total: ['Final standing', '総合順位', '总成绩'],
  loading: ['The road is being laid …', 'コースを準備しています…', '正在铺路……'],
  wait: ['The others are still riding …', 'ほかの人を待っています…', '等其他人到终点……'],
  draft: ['Slipstream', 'スリップストリーム', '跟上尾流'],
  off_road: ['Back to the road!', '道にもどろう！', '回到路上！'],
  create: ['Open a room', '部屋をつくる', '开一个房间'], join: ['Enter a code', 'コードで入る', '输入房间号'],
  room: ['Room', '部屋', '房间号'], share: ['Tell your friends this code. Up to four can ride.', 'このコードを友だちに。4人まで走れます。', '把房间号告诉朋友，最多四人一起骑。'],
  ready: ['Ready', '準備OK', '准备好了'], notReady: ['Not yet', 'まだ', '还没好'], unready: ['Cancel', '取り消す', '取消准备'], notAll: ['Friends get ready …', '友だちの準備中…', '等朋友准备……'], player: ['Player', 'プレイヤー', '玩家'], menu: ['Menu', 'メニュー', '菜单'], goesOn: ['The race goes on meanwhile.', 'レースは続いています。', '比赛还在继续。'], left: ['left', '退出', '已离开'],
  waiting: ['Waiting for friends …', '友だちを待っています…', '等朋友加入……'],
  hostPicks: ['The host picks the road.', '道は部屋主がえらびます。', '由房主选路。'], you: ['You', 'あなた', '你'],
  noRoom: ['No room with this code.', 'この部屋は見つかりません。', '没有这个房间。'], full: ['The room is full.', '満員です。', '房间已经满了。'], playing: ['They are racing right now. Try again in a moment.', 'いまレース中です。少しあとでどうぞ。', '他们正在比赛，过一会儿再试。'], offline: ['No connection.', 'つながりません。', '连不上网络。'],
  down: ['Your line is down …', '通信が切れました…', '你的网络断了……'], gone: ['has left', 'が抜けました', '离开了'], connect: ['Connecting …', 'つないでいます…', '正在连接……'],
  fill: ['Computer riders fill the free places.', '空いた場所はコンピューターが走ります。', '空位由电脑骑手补上。'],
  keysOne: ['← → lean   Space slide   ↓ brake', '← → 傾ける　スペース スライド　↓ ブレーキ', '← → 压弯　空格 侧滑　↓ 刹车'],
  keysPad: ['Stick lean   A slide   X brake', 'スティック 傾ける　A スライド　X ブレーキ', '摇杆 压弯　A 侧滑　X 刹车'],
  keysTouch: ['Lean with the stick, slide and brake with the buttons', 'スティックで傾け、ボタンでスライドとブレーキ', '摇杆压弯，按钮侧滑和刹车'],
  keysLeft: ['A D lean   Space slide   S brake', 'A D 傾ける　スペース スライド　S ブレーキ', 'A D 压弯　空格 侧滑　S 刹车'],
  keysRight: ['← → lean   Enter slide   ↓ brake', '← → 傾ける　Enter スライド　↓ ブレーキ', '← → 压弯　回车 侧滑　↓ 刹车'],
});

export const BUTTONS = all({ slide: ['Slide', 'スライド', '侧滑'], brake: ['Brake', 'ブレーキ', '刹车'] });

export const TRACKS = all({
  cape: ['Lighthouse Cape', '灯台みさき', '灯塔海角'], cedar: ['Cedar Mist', '杉の朝もや', '雾中杉林'], mesa: ['Red Mesa', '赤岩の夕日', '红岩荒野'],
  harbour: ['Rain Harbour', '雨の港', '雨夜港口'], pass: ['Snow Pass', '雪の峠', '雪山垭口'], terraces: ['Tea Terraces', '茶畑の丘', '茶山梯田'],
});
export const BIKES_NAMES = all({
  swift: ['Swift: light, leans in a moment', 'アマツバメ：軽く、すぐに傾く', '雨燕：轻巧，一压就倒'], heron: ['Heron: calm and good at everything', 'アオサギ：おだやかで、なんでもこなす', '苍鹭：沉稳，样样都行'],
  boar: ['Boar: heavy, unbeaten on the straight', 'イノシシ：重いが、直線では一番', '野猪：沉，直路最快'], marten: ['Marten: slides build up fastest', 'テン：スライドの力がすぐたまる', '貂：侧滑蓄力最快'],
});

/** The sentence with the names of what the player has in the hands instead of the keys. */
export function held(text: string, lang: keyof Words, device: 'keys' | 'touch' | 'pad'): string {
  if (device === 'keys') return text;
  const slide = device === 'pad' ? 'A' : { ja: '「スライド」', en: 'Slide', zh: '“侧滑”' }[lang], stick = { ja: 'スティック', en: 'The stick', zh: '摇杆' }[lang];
  return text.replace('← → lean the bike', `${stick} leans the bike`).replace('← →', stick).replace('↑ or SPACE', slide).replace('↑ かスペース', slide).replace('↑ 或空格', slide).replace(/SPACE|スペース|空格/g, slide);
}
/** The pages of "How to ride": a heading, and a sentence. */
export const HOW: [Words, Words][] = ([
  [['Lean', '傾ける', '压弯'], ['← → lean the bike. On the outside of the road before a bend, on the inside in its middle: that is the good line.', '← → で傾けます。曲がる前は外側、まんなかで内側。これがいい走りです。', '← → 压车转弯。进弯前靠外，弯中靠内，这就是好路线。']],
  [['Slide', 'スライド', '侧滑'], ['Hold SPACE while leaning and the rear wheel slides out. The light at the wheel turns orange: let go, and the bike shoots forward.', '傾けながらスペースを押すと後ろがすべります。車輪の光がオレンジになったら放すと、ぐんと加速。', '压弯时按住空格，后轮会侧滑。轮边的光变成橙色时松开，车会猛地往前冲。']],
  [['Slipstream', 'スリップストリーム', '尾流'], ['Close behind another bike the air is calm and you get faster. Then swing out and pass.', 'ほかのバイクのすぐ後ろは風が弱く、速くなります。そこから横に出て追いぬきます。', '紧跟在别人车后风小，会越来越快，再闪出来超过去。']],
  [['Jump', 'ジャンプ', '飞跃'], ['Press SPACE in the air for a trick. Land after it is finished and you get a push; too late, and you wobble.', '空中でスペースを押すと技。終わってから着地すると加速、間に合わないとふらつきます。', '在空中按空格做特技。做完再落地会得到冲刺，没做完就落地会晃。']],
  [['Quick start', 'スタート', '起步'], ['Press ↑ or SPACE just before the green light, not earlier.', '青になる直前に ↑ かスペース。早すぎてはいけません。', '绿灯亮前的一瞬按 ↑ 或空格，别太早。']],
] as [W, W][]).map(([a, b]) => [w(a), w(b)]);
