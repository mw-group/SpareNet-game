// Every word of the game in three languages.

export type Words = { en: string; ja: string; zh: string };
type W = [en: string, ja: string, zh: string];
const w = ([en, ja, zh]: W): Words => ({ en, ja, zh });
const all = <K extends string>(o: Record<K, W>): Record<K, Words> => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, w(v as W)])) as Record<K, Words>;

export const TEXT = all({
  title: ['Ebb Court', '引き潮コート', '退潮排球'],
  sub: ['Two against two, until the tide comes back', '潮がもどるまで、二対二', '二对二，打到涨潮为止'],
  one: ['Play', 'ひとりで遊ぶ', '单人比赛'],
  two: ['Two players', 'ふたりで遊ぶ', '双人同屏'],
  online: ['Online with friends', '友だちとオンライン', '和朋友联网'],
  help: ['How to play', '遊びかた', '怎么玩'],
  back: ['Back', 'もどる', '返回'],
  start: ['Start', 'はじめる', '开始'],
  mode: ['Match', '試合', '赛制'],
  against: ['Against each other', '対戦', '对打'], together: ['Same team', '同じチーム', '同一队'],
  rivals: ['Rivals', '相手', '对手'], easy: ['Easy', 'やさしい', '轻松'], middle: ['Good', 'ふつう', '一般'], hard: ['Strong', 'つよい', '高手'],
  goal: ['Points to win', '何点で勝ち', '先得几分'],
  aid: ['Helping hand', 'アシスト', '辅助'], on: ['On', 'あり', '开'], off: ['Off', 'なし', '关'],
  aidNote: ['Runs to the ball and keeps it in play if you do nothing.', '何もしなくても、ボールへ走ってつないでくれます。', '你不动时会自己跑去接球，不让球落地。'],
  p1: ['Left', '左の人', '左边'], p2: ['Right', '右の人', '右边'], you: ['You', 'あなた', '你'], mate: ['Partner', '相棒', '搭档'],
  hold: ['Hold {hit}, let go to serve', '{hit}を長押しして放すとサーブ', '按住{hit}再松开，发球'],
  perfect: ['Perfect!', 'ぴったり！', '正好！'], early: ['Early', '早い', '早了'], late: ['Late', '遅い', '晚了'], block: ['Block!', 'ブロック！', '拦住了！'], dive: ['What a save!', 'ナイスレシーブ！', '救起来了！'],
  in: ['Point', '得点', '得分'], out: ['Out', 'アウト', '出界'], net: ['Net', 'ネット', '下网'], four: ['Too many touches', '四回さわった', '超过三次触球'], ace: ['Ace!', 'エース！', '发球直接得分！'], rally: ['touches', '回つないだ', '次触球'],
  match: ['Match point', 'マッチポイント', '赛点'],
  win: ['You win!', '勝ち！', '赢了！'], lose: ['They win this one', '今回は相手の勝ち', '这次对方赢了'], leftWins: ['Left wins!', '左の勝ち！', '左边赢了！'], rightWins: ['Right wins!', '右の勝ち！', '右边赢了！'],
  longest: ['Longest rally', '最長ラリー', '最长一球'], spikes: ['Spikes that scored', 'スパイク得点', '扣球得分'], saves: ['Dives', '飛びこみ', '鱼跃救球'], blocks: ['Blocks', 'ブロック', '拦网'],
  pause: ['Pause', 'ポーズ', '暂停'], resume: ['Go on', 'つづける', '继续'], again: ['Once more', 'もう一度', '再来一次'], leave: ['Leave', 'やめる', '离开'],
  create: ['Open a room', '部屋をつくる', '开一个房间'], join: ['Enter a code', 'コードで入る', '输入房间号'], room: ['Room', '部屋', '房间号'], share: ['Tell your friends this code. Two to four can play.', 'このコードを友だちに。2〜4人で遊べます。', '把房间号告诉朋友，两到四人一起打。'],
  ready: ['Ready', '準備OK', '准备好了'], notReady: ['Not yet', 'まだ', '还没好'], unready: ['Cancel', '取り消す', '取消准备'], notAll: ['Friends get ready …', '友だちの準備中…', '等朋友准备……'], player: ['Player', 'プレイヤー', '玩家'], menu: ['Menu', 'メニュー', '菜单'], goesOn: ['The match goes on meanwhile.', '試合は続いています。', '比赛还在继续。'], left: ['left', '退出', '已离开'],
  waiting: ['Waiting for friends …', '友だちを待っています…', '等朋友加入……'], swap: ['Change sides', 'チームをかわる', '换到另一队'], computer: ['Computer', 'CPU', '电脑'], hostPicks: ['The host picks the place.', '場所は部屋主がえらびます。', '由房主选场地。'],
  noRoom: ['No room with this code.', 'この部屋は見つかりません。', '没有这个房间。'], full: ['The room is full.', '満員です。', '房间已经满了。'], playing: ['They are playing right now. Try again in a moment.', 'いま試合中です。少しあとでどうぞ。', '他们正在比赛，过一会儿再试。'], offline: ['No connection.', 'つながりません。', '连不上网络。'],
  down: ['Your line is down …', '通信が切れました…', '你的网络断了……'], gone: ['has left', 'が抜けました', '离开了'], connect: ['Connecting …', 'つないでいます…', '正在连接……'], fill: ['The computer plays the free places.', '空いた場所はコンピューターが入ります。', '空位由电脑补上。'],
  keysOne: ['Arrows move   SPACE hit   SHIFT soft', '矢印 動く　スペース 打つ　Shift やわらかく', '方向键 移动　空格 击球　Shift 轻打'],
  keysPad: ['Stick move   A hit   X soft', 'スティック 動く　A 打つ　X やわらかく', '摇杆 移动　A 击球　X 轻打'],
  keysLeft: ['WASD move   SPACE hit   E soft', 'WASD 動く　スペース 打つ　E やわらかく', 'WASD 移动　空格 击球　E 轻打'],
  keysRight: ['Arrows move   ENTER hit   / soft', '矢印 動く　Enter 打つ　/ やわらかく', '方向键 移动　回车 击球　/ 轻打'],
});
export const BUTTONS = all({ hit: ['Hit', '打つ', '击球'], soft: ['Soft', 'やわらか', '轻打'] });
export const PLACES = all({ bank: ['White Sandbar', '白い砂州', '白沙洲'], wreck: ['Wreck Cove', '難破船の入り江', '沉船湾'], lamps: ['Lantern Pier', '灯りの桟橋', '灯笼栈桥'] });

/** The pages of "How to play": a heading and a sentence. */
export const HOW: [Words, Words][] = ([
  [['Three touches', '三回まで', '三次触球'], ['Receive, set, hit it over. The two of you take turns; the ring on the sand shows where the ball comes down and whose it is.', '受けて、上げて、打つ。二人が交互にさわります。砂の輪が、ボールの落ちる場所と、だれの番かを教えます。', '接球、传球、扣过去，两个人轮流碰球。沙上的圈告诉你球落在哪里、轮到谁。']],
  [['The right moment', 'タイミング', '时机'], ['Stand in the ring and press HIT when the closing ring meets the ball. The better the moment, the better the ball flies.', '輪の中に立ち、せばまる輪がボールに重なった瞬間に打ちます。ぴったりなほど、いいボールになります。', '站进圈里，等收拢的圆圈碰到球时按击球。越准，球就飞得越好。']],
  [['Aim', 'ねらう', '瞄准'], ['Hold a direction while you hit: forward goes deep, back goes short, up and down go to the sides. SOFT drops the ball just behind the net.', '打つときに方向を入れます。前は深く、後ろは手前、上下は左右へ。「やわらか」はネットぎわに落とします。', '击球时按住方向：向前打深，向后打浅，上下打两边。轻打会把球吊到网后。']],
  [['Serve and block', 'サーブとブロック', '发球和拦网'], ['Hold HIT to fill the bar and let go to serve; full is too far. Close to the net, HIT makes you jump and block their spike.', '長押しでパワーをため、放してサーブ。いっぱいだと遠すぎます。ネットぎわで打つを押すと、跳んでブロックします。', '按住击球蓄力，松开发球，蓄满会出界。站在网前按击球会跳起来拦网。']],
] as [W, W][]).map(([a, b]) => [w(a), w(b)]);
