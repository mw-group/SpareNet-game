// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
/** name | what is new | what old Song wants */
export interface Night { name: string; fresh: string; line: string }
export interface Words {
  title: string; line: string; start: string; go: string; wall: string; garage: string; board: string; all: string; empty: string; help: string; close: string; pause: string; resume: string; again: string; stop: string; open: string; next: string; skip: string; nights: Night[];
  hintDrive: string; hintFollow: string; hintBell: string; hintLow: string; hintFill: string; blue: string; red: string; blueRound: string; redRound: string; lap: string; puddle: string; pair: string; closing: string;
  win: string[]; lose: string[]; need(n: number): string; joy: string; songLine: string; bumped(n: number): string; pairs(n: number): string; skates: string[]; coins(n: number): string; pinned: string; afterLose: string[];
  tools: string[]; now: string[]; full: string; short(n: number): string; have(n: number): string; total(n: number): string; drive: string;
  boardLine: string; kinds: string[]; notes: string[][]; more(n: number): string; locked: string;
  allLine: string; allOver: string; allTime(t: string, n: number): string; best(t: string): string; record: string; crowd(n: number): string; cold: string;
  emptyLine: string; emptyGo: string; emptyDone: string[]; extra(n: number): string; emptyBest(n: number): string;
  bo: string[]; song: string[]; songRound: string; songWin: string[]; kid: string[]; sneeze: string; helpLines: string[]; rises: string;
}
const N = (s: string): Night[] => s.trim().split('\n').map((l) => { const [name, fresh, line] = l.split('|').map((q) => q.trim()); return { name, fresh, line: line ?? '' }; });
const B = (s: string): string[][] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()));
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '磨到哪儿，跟到哪儿', line: '亮的冰在前面，人就在后面。那就带他们走。', start: '开门', go: '接着开门', wall: '节目墙', garage: '大白的车房', board: '留言板', all: '不关门的一夜', empty: '空场', help: '怎么玩', close: '知道了', pause: '歇一下', resume: '接着开', again: '这场重来', stop: '回节目墙', open: '开门', next: '下一场', skip: '去看成绩',
    nights: N(`早场|大白开过的地方会变滑，人就往滑的地方去。
      放学后|热水会用完。到左边车房停一停，两秒半加满。
      学步的人|孩子只敢贴着墙走。沿墙磨，他们就跟着走。|左边的蓝线里，请六成的人进来
      一长串|五个人手拉手，跟着领头的走。别从中间穿过去。|右边的红线里，请空出来
      花样课|转圈的人八秒就把一小块磨花。在旁边铺一块新的，她会换过去。|上面的红线里，请空出来
      冰球半场|右半场归冰球队，冰坏得快一倍。|左边的蓝线里，请六成的人进来
      约会夜|有两个人想要一条滑滑的、旁边没人的路。|右边留给他们俩，别人请空出来
      关掉一半灯|暗的半边没什么人去，再滑也没用。灯会换边。|蓝线跟着灯走，先左后右
      太阳照进来|窗下有一条会化成水，慢慢往右移。那里磨不亮。|左边的红线里，请空出来
      生日会|蛋糕放在正中间，大白绕着开。|围着蛋糕的蓝圈里，请六成的人进来
      比赛前|看台坐满了。最后半分钟，中间要清场。|先请到右边看台前，再把中间的圆空出来
      跨年夜|大家都来了。|先左，后右；倒数的时候，中间留一个圆`),
    hintDrive: '按住冰面，往那边开|按住方向键，往那边开|推左摇杆，往那边开', hintFollow: '亮的地方，人会自己跟过来', hintBell: '有人挡路？点铃铛，双击冰面也行|有人挡路？按空格响铃|有人挡路？按 A 响铃', hintLow: '水快没了，回左边车房', hintFill: '停在这里，等水加满', blue: '蓝线里，要请人进来', red: '红线里，要空出来', blueRound: '蓝圈里，要请人进来', redRound: '中间的圆，要空出来', lap: '关门了。最后一圈，随便开', puddle: '水洼移过来了', pair: '他们滑到了一条安静的路　+3', closing: '最后十秒',
    win: ['他们还不想走', '门口还有人回头看冰', '有人说明天还来', '鞋都换好了，还站着聊天'], lose: ['今天冰有点粗', '今天的亮路断了几次', '差一点点'], need: (n) => `要 ${n} 分`, joy: '大家滑得开心', songLine: '老宋的线', bumped: (n) => (n ? `碰到人 ${n} 次` : '没碰到人'), pairs: (n) => `给那一对铺路 +${n}`, skates: ['分数够', '没碰人', '冰过半亮着'], coins: (n) => `门票 ${n} 枚`, pinned: '有新留言', afterLose: ['先去最白的地方，那里没人，也好开。', '想让人离开，就把别处磨亮。', '水还剩一点就回去，别等它干。'],
    tools: ['马达', '刷子', '水箱', '铃铛'], now: ['每秒 {a} 格', '宽 {a} 格', '装 {a} 份水', '碰人机会 {a}%'], full: '到顶了', short: (n) => `还差 ${n} 枚`, have: (n) => `${n} 枚`, total: (n) => `现在有 ${n} 枚`, drive: '开出去',
    boardLine: '每种客人高兴五次，就会贴一张。', kinds: ['普通客人', '学步的孩子', '一长串', '转圈的人', '冰球手', '那一对', '老宋'], more: (n) => `再 ${n} 次`, locked: '过了十二场就开',
    notes: B(`买了张月票。别告诉我膝盖。|今天摔了零次，想找个人说一声。|冰上那道亮的，是您画的吧？我跟了一晚上。
      我放手了三秒！|墙，今天你可以休息。|我长大要开大白。
      我们五个人，十只脚，一次也没散。|排第三的说，前面的背影最好看。|领头的换我了！谁也没发现。
      谢谢您每次都在旁边留一块圆的。|今天转了十四圈，停下来的时候天花板还在转。|第一次有人先磨冰，再问我转不转。
      半场够了，真的。|守门员想跟大白合影。|我们输了，可冰赢了。
      那条没人的路，是您留的吗？|他终于松开手，又牵上了。|明年今天，还来这里。
      圆的。|水费的事，算了。|我那双鞋，还在柜子最下面。`),
    allLine: '每十五秒多来一位。全场的冰粗到三成半以下，撑六秒就关门。大家都开没改过的大白。', allOver: '天快亮了', allTime: (t, n) => `开了 ${t}，来了 ${n} 位`, best: (t) => `最久 ${t}`, record: '这是最久的一夜', crowd: (n) => `${n} 位`, cold: '冰太粗了，快磨',
    emptyLine: '没有人，只有冰。照着虚线把图案磨出来，多磨的越少越好。', emptyGo: '把虚线里面都磨亮', emptyDone: ['一笔也没多', '画得很干净', '画好了'], extra: (n) => `多磨了 ${n}%`, emptyBest: (n) => `最少 ${n}%`,
    bo: ['让一让，大白来了，大白刹不住。', '好，都跟着我。别问去哪。', '刚磨好的！……好吧，它就是给你们踩的。', '那边白了一大块，我去。'], song: ['我不滑，我看。', '线画好了，看你的。', '嗯，进来了几个。', '那边，再空一点。'], songRound: '中间，要一个圆。圆的。', songWin: ['水费我看过了，还行。', '明天早点来。', '嗯。'], kid: ['墙，不要走。', '我放手了！一秒！', '大白大白，慢一点。'], sneeze: '阿嚏！',
    helpLines: ['大白开过的冰变亮、变滑，人就往又近又滑的地方去。', '人滑过的地方会变粗。粗了大家不开心，也滑不快。', '老宋的蓝线里要请人进来，红线里要空出来。只有冰能带他们走。', '热水用完就磨不亮。到左边车房停一停，会加满。', '碰到人要停一会儿，还扣一分。按铃，前面的人会让开。'], rises: '铃铛每五秒能响一次',
  },
  ja: {
    title: 'つるつるにもどせ', line: 'みがいた氷に、みんなが集まってくる。だったら、道をつくってあげよう。', start: '開場', go: 'つづきを開ける', wall: '番組ポスター', garage: '大白の車庫', board: 'ひとことボード', all: '閉めない夜', empty: 'だれもいない氷', help: 'あそびかた', close: 'わかった', pause: 'ひとやすみ', resume: 'つづける', again: 'この回をもう一度', stop: 'ポスターへもどる', open: '開場', next: 'つぎの回', skip: '結果を見る',
    nights: N(`朝の部|大白が通ると氷がつるつるになる。人はつるつるの方へ行く。
      放課後|お湯はなくなる。左の車庫に二秒半とまれば満タン。
      はじめての氷|小さい子はかべぎわだけ。かべにそってみがくと、ついてくる。|左の青い線の中へ、六割の人をよぼう
      長い列|手をつないだ五人は、先頭についていく。まん中を横切らないで。|右の赤い線の中は、空けておこう
      フィギュア教室|回る人は八秒で小さな所をザラザラに。となりをみがけば移ってくれる。|上の赤い線の中は、空けておこう
      半分はホッケー|右半分はホッケー部。氷のいたみは二倍はやい。|左の青い線の中へ、六割の人をよぼう
      デートの夜|ふたりは、まわりに人のいない、つるつるの道がほしい。|右はふたりのために、ほかの人は空けておこう
      あかり半分|暗い側には人が行かない。あかりは途中で入れかわる。|青い線はあかりと同じ。先に左、あとで右
      日ざし|窓の下がとけて水たまりに。少しずつ右へ動く。そこはみがけない。|左の赤い線の中は、空けておこう
      誕生日会|ケーキはまん中。大白はまわりを走る。|ケーキのまわりの青い輪へ、六割の人をよぼう
      試合の前|客席は満員。最後の三十秒、まん中を空ける。|先に右の客席前へ、そのあとまん中の丸を空ける
      年こしの夜|みんなが来た。|先に左、つぎに右。カウントダウンはまん中を丸く空ける`),
    hintDrive: '氷を押すと、そっちへ走る|矢印キーを押したほうへ走る|左スティックのほうへ走る', hintFollow: 'つるつるの道に、人がついてくる', hintBell: '人がいたらベルをタップ。氷を二回タップでも|人がいたらスペースでベル|人がいたら A でベル', hintLow: 'お湯が少ない。左の車庫へ', hintFill: 'とまって、満タンを待とう', blue: '青い線の中へ、人をよぼう', red: '赤い線の中は、空けておこう', blueRound: '青い輪の中へ、人をよぼう', redRound: 'まん中の丸を、空けておこう', lap: '閉場。さいごの一周は自由に', puddle: '水たまりが動いた', pair: 'ふたりが静かな道をすべった　+3', closing: 'あと十秒',
    win: ['まだ帰りたくないって', '出口で、氷をふり返る人がいた', '明日も来るって', 'くつをはきかえても、まだ話してる'], lose: ['今日はちょっとザラザラ', '道がとちゅうで切れた', 'あと少しだった'], need: (n) => `${n}点で合格`, joy: 'みんなの気分', songLine: '宋さんの線', bumped: (n) => (n ? `ぶつかった ${n}回` : 'だれにもぶつからず'), pairs: (n) => `ふたりの道 +${n}`, skates: ['点が足りた', '無接触', '半分つるつる'], coins: (n) => `チケット ${n}枚`, pinned: '新しいひとこと', afterLose: ['いちばん白い所から。人がいないから走りやすい。', 'どいてほしい時は、ほかの所をみがこう。', 'お湯は空になる前にもどろう。'],
    tools: ['モーター', 'ブラシ', 'タンク', 'ベル'], now: ['毎秒 {a}マス', 'はば {a}マス', 'お湯 {a}', 'ぶつかりやすさ {a}%'], full: 'これで最高', short: (n) => `あと${n}枚`, have: (n) => `${n}枚`, total: (n) => `手もと ${n}枚`, drive: '走りに行く',
    boardLine: '五回よろこんでもらうと、一枚はられる。', kinds: ['お客さん', '小さい子', '長い列', '回る人', 'ホッケー部', 'ふたり', '宋さん'], more: (n) => `あと${n}回`, locked: '十二回を終えると開く',
    notes: B(`回数券を買いました。ひざにはないしょ。|今日は一度もころばなかった。だれかに言いたくて。|あの光る道、あなたですね。ずっとついて行きました。
      三秒、手をはなした！|かべさん、今日はおやすみ。|大きくなったら大白にのる。
      五人で足は十本。一度もはなれなかった。|三番目がいちばん景色がいいよ。|先頭をこっそり交代。だれも気づかない。
      いつも横に丸をありがとう。|十四回転。止まっても天井は回ってた。|先に氷をみがいてくれた人、はじめて。
      半分で足ります。ほんとに。|キーパーが大白と写真をとりたいって。|負けたけど、氷は勝ってた。
      あの静かな道、残してくれたの？|手をはなして、またつないだ。|来年の今日も、ここで。
      まるい。|水道代の話は、もういい。|わしのくつは、棚のいちばん下にある。`),
    allLine: '十五秒ごとにひとり増える。氷ぜんたいが三割五分より荒れて六秒たつと閉場。全員、買いたての大白で走る。', allOver: 'もうすぐ朝', allTime: (t, n) => `${t} 開けて、${n}人が来た`, best: (t) => `最長 ${t}`, record: 'いちばん長い夜になった', crowd: (n) => `${n}人`, cold: '荒れすぎ。急いでみがこう',
    emptyLine: 'だれもいない。点線の形だけをみがこう。はみ出しは少ないほどいい。', emptyGo: '点線の中をぜんぶつるつるに', emptyDone: ['むだがない', 'きれいに描けた', '描けた'], extra: (n) => `はみ出し ${n}%`, emptyBest: (n) => `最少 ${n}%`,
    bo: ['通りまーす。この子、急に止まれません。', 'みんな、ついてきて。行き先は聞かないで。', '今みがいたのに！……まあ、滑るための氷か。', 'あっち、まっ白だ。行ってきます。'], song: ['わしは滑らん。見とる。', '線は引いた。あとは頼む。', 'うん、入ってきたな。', 'そこ、もう少し空けてくれ。'], songRound: '真ん中に丸を。まんまるをな。', songWin: ['水道代は見た。まあ、いい。', '明日は早めにな。', 'うん。'], kid: ['かべさん、いかないで。', '手、はなした！ 一秒！', 'おっきいの、ゆっくりね。'], sneeze: 'くしゅん！',
    helpLines: ['大白が通った氷は光ってつるつる。人は、近くてつるつるの所へ行く。', '人がすべると氷は荒れる。荒れると楽しくないし、おそくなる。', '宋さんの青い線には人をよび、赤い線の中は空ける。動かせるのは氷だけ。', 'お湯がないとみがけない。左の車庫にとまれば満タンになる。', 'ぶつかると少し止まって一点引かれる。ベルで前の人がよける。'], rises: 'ベルは五秒に一度',
  },
  en: {
    title: 'Smooth Again', line: "Skaters follow the shiny ice. You're the one who makes it shine.", start: 'Doors open', go: 'Next opening', wall: 'Poster wall', garage: 'The garage', board: 'Notice board', all: 'All-night rink', empty: 'Empty rink', help: 'How to play', close: 'Got it', pause: 'A short break', resume: 'Carry on', again: 'Start this one over', stop: 'Poster wall', open: 'Doors open', next: 'Next opening', skip: 'See how it went',
    nights: N(`Early birds|Where the big machine goes, ice turns smooth. Where ice is smooth, people go.
      After school|Hot water runs out. Stop at the garage on the left and it fills up again.
      First steps|Little ones hug the wall. Polish along it and they come with you.|Bring six in ten inside the blue line, left
      The long chain|Five people holding hands follow whoever is first. Don't cut through.|Keep the red area on the right empty
      Figure class|A spinner ruins one small spot in eight seconds. Polish next to her and she moves over.|Keep the red area at the top empty
      Half for hockey|The right half is theirs, and it wears twice as fast.|Bring six in ten inside the blue line, left
      Date night|Two people would love a smooth path with nobody around.|The right side is for those two. Keep others out
      Half the lamps|Hardly anyone skates in the dark. The lamps will swap sides.|The blue line follows the lamps: left, then right
      Sun comes in|A strip under the windows melts and creeps right. It won't polish.|Keep the red area on the left empty
      Birthday|The cake is in the middle. Drive around it, please.|Bring six in ten into the blue ring by the cake
      Before the match|Full stands. In the last half minute the centre must be clear.|First to the stands on the right, then clear the centre
      New Year's Eve|Everyone came.|Left, then right. For the countdown, a clear circle`),
    hintDrive: 'Hold the ice to drive that way|Hold an arrow key to drive that way|Push the left stick to drive that way', hintFollow: 'People follow the shine by themselves', hintBell: 'Someone in the way? Tap the bell, or double-tap the ice|Someone in the way? Space rings the bell|Someone in the way? A rings the bell', hintLow: 'Low on water. Back to the garage', hintFill: 'Stay here until the tank is full', blue: 'Bring people inside the blue line', red: 'Keep the red area empty', blueRound: 'Bring people into the blue ring', redRound: 'Keep the centre circle empty', lap: 'Closed. One last lap, anywhere you like', puddle: 'The puddle has moved', pair: 'They found their quiet path  +3', closing: 'Ten seconds left',
    win: ["They don't want to go home", 'Someone looked back at the ice', 'See you tomorrow, they said', 'Shoes on, and still talking'], lose: ['A bit rough today', 'The shiny path kept breaking off', 'So close'], need: (n) => `${n} needed`, joy: 'How glad they were', songLine: "Mr Song's lines", bumped: (n) => (n ? `Bumped into someone: ${n}` : 'Nobody bumped'), pairs: (n) => `A path for two +${n}`, skates: ['Enough points', 'No bumps', 'Half shining'], coins: (n) => `${n} tickets`, pinned: 'A new note', afterLose: ['Start with the whitest patch. Nobody is there, so it is easy driving.', 'Want people gone? Make somewhere else shine.', 'Go back for water before the tank is dry.'],
    tools: ['Motor', 'Brush', 'Tank', 'Bell'], now: ['{a} squares a second', '{a} squares wide', 'Holds {a}', 'Bump risk {a}%'], full: 'As good as it gets', short: (n) => `${n} more needed`, have: (n) => `${n}`, total: (n) => `${n} in hand`, drive: 'Drive out',
    boardLine: 'Make the same kind of guest glad five times and a note goes up.', kinds: ['Guests', 'Little ones', 'The chain', 'Spinners', 'Hockey', 'The two', 'Mr Song'], more: (n) => `${n} more`, locked: 'Opens after the twelfth evening',
    notes: B(`Bought a season ticket. Don't tell my knees.|Fell zero times today. Had to tell someone.|That shiny path was you, wasn't it? I followed it.
      Let go for three seconds!|Wall, you can rest today.|When I grow up I will drive the big one.
      Five of us, ten feet, never came apart.|Third in line has the best view.|We swapped leaders. Nobody noticed.
      Thank you for always leaving me a circle.|Fourteen turns. The ceiling did fifteen.|Someone polished first, then asked me to spin.
      Half is plenty. Honest.|Our goalie wants a photo with your machine.|We lost. The ice won.
      That empty path. Did you leave it for us?|He let go at last, then took my hand again.|Same day next year, right here.
      Round.|Never mind the water bill.|My own skates are on the bottom shelf.`),
    allLine: 'One more guest every fifteen seconds. When the whole rink stays rough for six seconds, it closes. Everybody drives the machine as it came from the factory.', allOver: 'Nearly morning', allTime: (t, n) => `Open for ${t}, ${n} guests`, best: (t) => `Longest ${t}`, record: 'The longest night so far', crowd: (n) => `${n} guests`, cold: 'Too rough! Polish quickly',
    emptyLine: 'Nobody here, only ice. Polish the dotted shape and as little else as you can.', emptyGo: 'Make everything inside the dots shine', emptyDone: ['Not a stroke wasted', 'Clean work', 'There it is'], extra: (n) => `${n}% too much`, emptyBest: (n) => `Best ${n}%`,
    bo: ["Coming through. She doesn't do sudden stops.", "Everyone follow me. Don't ask where.", "I just did that bit! Well. That's what it's for.", 'All white over there. On my way.'], song: ["I don't skate. I watch.", 'Lines are drawn. Over to you.', 'Mm. A few are in.', 'A little emptier there, please.'], songRound: 'A circle in the middle. A round one.', songWin: ["I've seen the water bill. It'll do.", 'Come early tomorrow.', 'Mm.'], kid: ['Wall, stay there.', 'I let go! One whole second!', 'Slow down, big white one.'], sneeze: 'Achoo!',
    helpLines: ['Ice the machine has passed is shiny and smooth. People go where it is smooth and near.', 'Skating wears it rough. Rough ice is slow and no fun.', "Bring people inside Mr Song's blue lines and keep the red ones empty. Only ice can move them.", 'Without hot water nothing shines. Stop at the garage on the left to fill up.', 'Bump someone and you stop for a moment and lose a point. The bell makes people step aside.'], rises: 'The bell rings once in five seconds',
  },
};
