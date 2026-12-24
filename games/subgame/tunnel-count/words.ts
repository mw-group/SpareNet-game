// All words, each language written by itself: English, Japanese, Chinese.
import type { Ctx } from '../../../engine/api/core';

export type Line = [string, string, string];
export type Lang = 0 | 1 | 2;
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l.startsWith('ja') ? 1 : l.startsWith('zh') ? 2 : 0; };
export const say = (l: Line, lang: Lang, ...a: (string | number)[]): string => a.reduce((s: string, v, i) => s.split(`{${i}}`).join(String(v)), l[lang]);

export const T = {
  title: ['Count Me Through', 'トンネルの拍', '隧道里别乱拍'],
  under: ["The music stops at the tunnel. You don't.", '音が消えても、手は止めないで。', '音乐进不来，拍子得你自己带着。'],
  start: ['All aboard', '発車', '开车'], how: ['How to ride', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], again: ['Once more', 'もう一度', '再走一趟'], next: ['Next stop', '次の駅へ', '下一站'],
  map: ['Line map', '路線図', '线路图'], room: ['Duty room', '乗務員室', '值班室'], paused: ['Stopped', '停車中', '临时停车'], resume: ['Go on', '発車する', '继续开'], quit: ['Leave the train', '列車をおりる', '下车'],
  how1: ['Tap once on every beat of the song. Everybody on the train sleeps better for it.', '曲にあわせて、一拍に一回たたきます。お客さんは、それでよく眠れます。', '跟着曲子，一拍敲一下。敲得稳，乘客就睡得安稳。'],
  how2: ['In a tunnel the song is gone. Keep tapping at the same speed until it comes back.', 'トンネルに入ると、曲が聞こえなくなります。同じ速さのまま、たたき続けて。', '进了隧道，音乐就没了。照原来的速度接着敲，敲到它回来。'],
  how3: ['Not sure any more? Hold to listen: you hear one true beat, for one drop of oil.', '自信がなくなったら、長押し。ほんとうの拍がひとつ聞こえます。油を一滴つかいます。', '心里没底了就按住：能听见真正的一拍，用一滴油。'],
  how4: ['Outside, two lines show how far you were off. Closer than 45 ms counts as exact.', '出口で、二本の光が、どれだけずれたかを見せます。45ミリ秒までは、ぴったり。', '出洞时，两条光线会画出你差了多少。45 毫秒以内就算正好。'],
  keysT: ['Tap anywhere. Hold to listen.', 'どこでもタップ。長押しで耳をすます。', '点哪里都行，按住是听。'], keysK: ['Space or click. Hold it to listen. Esc stops the train.', 'スペースかクリック。長押しで耳をすます。Escで停車。', '空格或鼠标左键敲，按住是听，Esc 停车。'], keysP: ['A taps. Hold A to listen. Start stops the train.', 'Aでたたく。A長押しで耳をすます。Startで停車。', 'A 敲，按住 A 听，Start 停车。'],
  tapNow: ['Tap along with the song', '曲にあわせてたたいて', '跟着曲子，一拍敲一下'], keep: ['Keep tapping', 'そのまま続けて', '别停，接着敲'], hold: ['Hold to listen. One drop of oil', '長押しで耳をすます。油を一滴', '按住就能听见，用一滴油'], every2: ['Two lamps: tap every other beat', 'ランプふたつ。一拍おきにたたく', '挂两盏灯：隔一拍敲一下'], may2: ['Two lamps: every beat or every other, as you like', 'ランプふたつ。一拍おきでもいい', '挂两盏灯：每拍敲，或者隔一拍敲，随你'],
  pace: ['The train changes speed. Take the new one along', '速さが変わる。新しい速さをおぼえて', '车速变了，记住新的'], feint: ['Wait for the last two beats', '最後の二拍がほんとうの速さ', '最后两拍才作数'],
  exact: ['Exactly', 'ぴったり', '正好'], early: ['{0} ms early', '{0}ミリ秒 早い', '快了 {0} 毫秒'], late: ['{0} ms late', '{0}ミリ秒 おそい', '慢了 {0} 毫秒'], short: ['Some beats short', '拍が足りない', '少敲了拍子'], over: ['A beat too many', '一拍多い', '多敲了一拍'], few: ['You stopped tapping', '手が止まっていた', '手停下来了'], extra: ['+{0} stray taps', '余分に{0}回', '多敲 {0} 下'],
  woke: ["They're awake. Back to the last stop", '起こしちゃった。前の駅から', '吵醒了，从上一站再来'], asleep: ['Still asleep. Well done', 'ぐっすりです。おみごと', '都还睡着，干得好'], arrive: ['Everybody got there', 'なんとか到着', '总算到站了'],
  sleep: ['Sleep', 'ねむり', '睡意'], oil: ['Oil', '油', '灯油'], song: ['Song', '曲', '曲子'], you: ['You', 'あなた', '你'],
  tunnels: ['Tunnels, in beats', 'トンネル（拍）', '三个洞（拍）'], bpm: ['{0} beats a minute', '一分に{0}拍', '一分钟 {0} 拍'], best: ['Best', 'これまで', '最好'], gate: ['{0} stars open this line', '星{0}こで開通', '{0} 颗星开这条线'],
  take: ['Taking along', '持っていくもの', '带着走的'], one: ['One thing fits in the pocket.', 'ポケットに入るのは、ひとつ。', '口袋里放得下一件。'], two: ['Two things fit in the pocket now.', 'ポケットに、ふたつ入るようになった。', '现在口袋里放得下两件。'], worn: ['With you', '所持中', '带着'], wear: ['Take it', '持つ', '带上'], buy: ['{0} tickets', '切符{0}枚', '{0} 张票'], bottle: ['A bigger oil bottle: {0} drops', '大きな油びん：{0}滴', '大一号的油瓶：{0} 滴'], bottleMax: ['The biggest bottle: 8 drops', 'いちばん大きな油びん：8滴', '最大的油瓶：8 滴'],
  tabs1: ['Pocket', '持ちもの', '口袋'], tabs2: ['Room', '部屋', '布置'], tabs3: ['Shelf', '棚', '架子'], tabs4: ['My beat', 'わたしの拍', '我的拍子'],
  decorL: ['For the room. Changes nothing but the evening.', '部屋のもの。夜が、すこし楽しくなるだけ。', '摆着好看，别的不变，值夜舒服些。'], shelfL: ['Somebody leaves you a thing when a stretch gets three stars.', '星みっつの区間で、だれかがひとつ置いていきます。', '哪一段拿到三颗星，就有一位乘客留下一样东西。'], curveL: ['How steady each ride was: the lower, the steadier. Only you against you.', '一回ごとのゆれ。低いほど、落ちついています。くらべるのは、前の自分だけ。', '每趟手有多稳：越低越稳。只跟以前的自己比。'], curve0: ['Ride a few stretches first.', 'まずは、すこし乗ってから。', '先走几段再来看。'], beats: ['{0} beats so far', 'これまで{0}拍', '一共敲了 {0} 拍'], ran: ['Tunnel {0}: from beat {1} on you ran ahead.', '{0}番目のトンネル、{1}拍目から急いでいます。', '第 {0} 个洞：从第 {1} 拍开始越敲越快。'], fell: ['Tunnel {0}: from beat {1} on you fell behind.', '{0}番目のトンネル、{1}拍目からおくれています。', '第 {0} 个洞：从第 {1} 拍开始越敲越慢。'],
  last: ['The last train', '終夜列車', '末班车'], lastL: ['Tunnels of 20 beats, then 24, then 28 and on. Eight drops. An exact exit gives one back.', 'トンネルは20拍、24拍、28拍……。油は八滴。ぴったり出れば、一滴もどります。', '隧道 20 拍、24 拍、28 拍，一条比一条长。八滴油，正好出洞还你一滴。'], lastBest: ['Farthest: {0} beats', 'いちばん遠く：{0}拍', '走得最远：{0} 拍'], lastOver: ['{0} beats through the night', '夜を{0}拍', '这一夜走了 {0} 拍'], lastNew: ['Farther than ever', 'いままでで、いちばん遠く', '比哪次都远'], week: ['This week: {0}, with {1}', '今週：{0}、{1}', '这一周：{0}，{1}'], tunnelNo: ['Tunnel {0}', '{0}番目', '第 {0} 洞'],
  shut: ['Eyes shut', '目をとじて', '闭眼车票'], shutL: ['The whole stretch dark, only the song. For a stamp.', '区間まるごと、まっくら。音だけ。印がもらえます。', '整段全黑，只靠耳朵，能盖个章。'], shutHint: ['Eyes shut. Only listen', '目をとじて、音だけで', '闭上眼，只听'],
  calib: ['Set the sound', '音あわせ', '声音校准'], calibL: ['Tap along 16 times. This helps with wireless headphones.', '16回、あわせてたたいて。無線イヤホンでも遊べます。', '跟着敲 16 下，无线耳机也能玩。'], calibD: ['Done: {0} ms', '完了：{0}ミリ秒', '好了：{0} 毫秒'], calibX: ['Too uneven. Once more', 'ばらつきました。もう一度', '敲得太散，再来一次'],
  newline: ['A new line is open', '新しい線が開通', '新线开通了'], newpocket: ['Two things fit in the pocket now', 'ポケットに、ふたつ入る', '口袋里能放两件了'], left: ['{0} left you this', '{0}が置いていった', '{0}留给你的'], none: ['nothing', 'なし', '没有'], stars: ['Stars', '星', '星星'],
  end: ['The last stop', '終点', '终点站'], end1: ['Eighty-four beats in the dark, and nobody woke up.', '暗やみで八十四拍。だれも起きなかった。', '黑暗里八十四拍，没有一个人醒。'], end2: ['Himeno hands you the lamp. "The last train is yours. It has no timetable."', '姫野がランプをよこす。「終夜列車は、おまえのだ。時刻表はない。」', '姬野把灯递给你：“末班车归你了，它没有时刻表。”'],
} satisfies Record<string, Line>;

export const LINES: Line[] = [['Coast Line', '海岸線', '海岸线'], ['Tea Hill Line', '茶山線', '茶山线'], ['Rain Valley Line', '雨谷線', '雨谷线'], ['Old Town Line', '旧市街線', '旧城线'], ['Snow Ridge Line', '雪嶺線', '雪岭线'], ['Star Bridge Line', '星橋線', '星桥线']];
export const NOISES: Record<string, Line> = { wheels: ['wheels at their own speed', '車輪は別の速さ', '车轮有自己的快慢'], rain: ['rain', '雨', '下雨'], echo: ['your echo', '自分のこだま', '自己的回声'], clocks: ['clocks', '時計', '满车的钟'], wind: ['wind', '風', '刮风'], frogs: ['frogs', '蛙', '蛙叫'], mill: ['a water mill', '水車', '水车'] };

/** Name of the stop, and what to look out for. */
export const STOPS_: [Line, Line][] = [
  [['Salt Store', '塩倉', '盐仓'], ['The lights go out. Go on tapping.', '明かりが消えても、たたき続ける。', '灯灭以后照样敲。']],
  [['Bent Bay', '曲がり浦', '弯浦'], ['Look how far apart the two lines are.', '出口の二本の光を見る。', '出洞看两条光线差多少。']],
  [['Under the Light', '灯台下', '灯塔下'], ['Hold to hear one true beat.', '長押しで、一拍だけ聞く。', '按住能听一拍。']],
  [['Net Yard', '網干し場', '晒网场'], ['Two drops, three tunnels.', '油は二滴、トンネルは三つ。', '两滴油，三个洞，给谁？']],
  [['Last Wave', '波のはて', '末浪'], ['Keep a drop for the third one.', '三つ目に、一滴のこす。', '给第三洞留一滴。']],
  [['Early Bud', '早芽', '早芽'], ['A bigger bottle is waiting in the duty room.', '乗務員室に、大きな油びん。', '值班室里有大一号的油瓶。']],
  [['Seven Bends', '七曲がり', '七曲坡'], ['Second tunnel: tap every other beat.', '二つ目は、一拍おきに。', '第二洞隔一拍敲。']],
  [['Tea Roasters', '茶炒り小屋', '炒茶屋'], ['Third tunnel: count the beat between.', '三つ目。あいだの拍は心のなかで。', '第三洞隔一拍，中间那拍在心里数。']],
  [['Mist Halt', '霧止め', '雾停'], ['Two tunnels with every other beat.', '一拍おきが、ふたつ。', '两洞都隔一拍。']],
  [['Mountain Gate', '山門', '山门'], ['Long. Listen once in the middle.', '長い。まんなかで一度聞く。', '长洞，中间听一次。']],
  [['Umbrella Slope', '傘坂', '伞坡'], ['The wheels are slower than you. Let them.', '車輪はおそい。つられない。', '车轮比你慢，不要跟。']],
  [['Water Mill', '水車', '水车'], ['The mill turns as it likes.', '水車は、好きに回っている。', '水车爱怎么转怎么转。']],
  [['Moss Bridge', '苔の橋', '青苔桥'], ['Rain drowns the first four beats.', '雨が、はじめの四拍をかくす。', '雨盖住头四拍。']],
  [['Frog Fields', '蛙田', '蛙田'], ['Frogs cannot count.', '蛙は、数えられない。', '青蛙不会数数。']],
  [['Deep Eaves', '深軒', '深檐'], ['Rain and wheels together.', '雨と車輪、両方。', '雨和车轮都在。']],
  [['Brick Kiln', '煉瓦窯', '砖窑'], ['Three beats to a bar, the first one heavy.', '三拍子。はじめが重い。', '三拍一组，头一拍重。']],
  [['Clock Street', '時計通り', '钟表街'], ['Every clock here is wrong.', 'ここの時計は、みんなずれている。', '满街的钟没一个准。']],
  [['Book Market', '古本市', '旧书市'], ['Only four beats of light between.', 'あいだの光は、四拍だけ。', '两洞之间只见光四拍。']],
  [['Stone Arch', '石のアーチ', '石拱'], ['Find back into the song within four beats.', '四拍で、曲にもどる。', '四拍里把拍子找回来。']],
  [['Below the Wall', '城壁の下', '城墙下'], ['Three tunnels, almost one.', '三つが、ほとんどひとつ。', '三个洞几乎连着。']],
  [['Charcoal Hut', '炭焼き小屋', '炭小屋'], ['The train slows down before the tunnel.', 'トンネルの前で、おそくなる。', '进洞前车慢下来。']],
  [['Wind Gap', '風の口', '风口'], ['The train speeds up before the tunnel.', 'トンネルの前で、はやくなる。', '进洞前车快起来。']],
  [['Deer Path', '鹿の道', '鹿径'], ['One slow, one fast.', 'ひとつはおそく、ひとつははやく。', '一洞慢，一洞快。']],
  [['Icicles', 'つらら', '冰柱'], ['Fast, then slow. The last two beats are true.', 'はやく、それからおそく。最後の二拍がほんとう。', '先快后慢，听最后两拍。']],
  [['Watershed', '分水嶺', '分水'], ['Three tunnels, three speeds.', '三つのトンネル、三つの速さ。', '三洞三种速度。']],
  [['Observatory', '天文台', '天文台'], ['Your own taps come back half a beat late.', '自分の音が、半拍おくれて返る。', '自己的回声晚半拍。']],
  [['High Bridge', '高架', '高架'], ['Listen to the first knock only.', 'はじめの音だけを聞く。', '只听第一声。']],
  [['Above the Clouds', '雲の上', '云上'], ['No lamp in the third tunnel.', '三つ目は、ランプもない。', '第三洞没有灯。']],
  [['Still Station', '静かの駅', '静站'], ['No music before the platform.', 'ホームの前に、曲はない。', '到站前没有音乐。']],
  [['Star Bridge', '星橋', '星桥'], ['Eighty-four beats. All you have learned.', '八十四拍。おぼえたことを、ぜんぶ。', '八十四拍，前面的都用上。']],
];

/** Who leaves it, what it is, and a line with it. */
export const GIFTS: [Line, Line, Line][] = [
  [['The salt seller', '塩売り', '卖盐人'], ['a shell whistle', '貝の笛', '贝壳哨'], ['It only has one note. It is the right one.', '音はひとつ。それで足りる。', '只有一个音，够用了。']],
  [['The twins', 'ふたご', '双胞胎'], ['half a boat ticket', '船の切符の半分', '半张船票'], ['The other half is with my brother. Or me.', 'もう半分は、兄さんが。たぶん。', '另一半在我弟那儿，也许在我这儿。']],
  [['The lighthouse keeper', '灯台守', '守灯人'], ['an old wick', '古い灯心', '旧灯芯'], ['It burned forty winters and never hurried.', '四十の冬を、急がずに燃えた。', '烧了四十个冬天，从没着急过。']],
  [['The net mender', '網つくろい', '织网婆婆'], ['a cork float', '浮き', '浮子'], ['Whatever sinks, count on this.', 'なにが沈んでも、これは浮く。', '什么都沉了，它还浮着。']],
  [['The diver', '海女', '潜水员'], ['sea glass', 'シーグラス', '海玻璃'], ['Down there one counts, too.', '海の底でも、数えるの。', '在水底下，也得数着。']],
  [['The tea picker', '茶つみの子', '采茶女孩'], ['tea seeds', '茶の実', '茶籽'], ['Plant them and wait. You can wait.', 'まいて、待って。待てる人だから。', '种下去等着，你会等。']],
  [['The porter', '荷かつぎ', '挑夫'], ['a sandal strap', 'わらじのひも', '草鞋带'], ['Seven bends, one pace.', '七曲がり、歩幅はひとつ。', '七道弯，一个步子。']],
  [['The tea roaster', '茶炒りの親方', '炒茶师傅'], ['a bamboo brush', '竹のはけ', '竹刷'], ['Too quick and it burns. You did not.', '急ぐと、こげる。あんたは急がなかった。', '一急就焦，你没急。']],
  [['The mist painter', '霧をかく人', '画雾的人'], ['a grey pencil', '灰色のえんぴつ', '灰色铅笔'], ['I drew the tunnel. It is all grey.', 'トンネルをかいた。ぜんぶ灰色。', '我画了那条隧道，全是灰的。']],
  [['The gatekeeper', '山門の番人', '守山门的'], ['a brass button', '真ちゅうのボタン', '铜扣'], ['Slept from gate to gate. First time.', '門から門まで寝た。はじめてだ。', '从这道门睡到那道门，头一回。']],
  [['The umbrella mender', '傘なおし', '修伞匠'], ['a rib', '傘の骨', '伞骨'], ['Ribs stand at equal distance. So do yours.', '骨は、おなじ間かくで立つ。', '伞骨一根一根，间隔一样。']],
  [['The miller', '粉ひき', '磨坊主'], ['a grain bag', '麦の袋', '麦粒袋'], ['My wheel never kept time. Sorry about that.', 'うちの水車は拍子はずれでね。', '我家水车从来不在拍子上，对不住。']],
  [['The pupil', '橋をわたる生徒', '过桥学生'], ['a wet schoolbook', 'ぬれた教科書', '湿课本'], ['Page nine is still dry. Read that.', '九ページはぬれてないよ。', '第九页还是干的，看那页吧。']],
  [['The frog listener', '蛙を聞く人', '听蛙人'], ['copied notes', '手書きの譜', '手抄谱'], ['For two hundred frogs. Nobody plays it right.', '蛙二百ぴきのための曲。', '写给两百只青蛙的，没人奏得对。']],
  [['The lodger', '下宿の人', '寄宿客'], ['an eaves bell', '軒の鈴', '屋檐铃'], ['It rang all night. Here I heard nothing.', '毎晩鳴ってた。ここでは、しずか。', '它吵了我一夜又一夜，车上倒没听见。']],
  [['The brickmaker', '煉瓦焼き', '烧窑人'], ['a small brick', '小さな煉瓦', '小砖'], ['The first good one of the year.', '今年はじめての、いい出来。', '今年头一块像样的。']],
  [['The watchmaker', '時計屋', '修表匠'], ['a hairspring', 'ひげぜんまい', '游丝'], ['You do not need it. That is why.', 'あんたには、いらない。だからやる。', '你用不着，所以给你。']],
  [['The bookseller', '古本屋', '书商'], ['a bookplate', '蔵書票', '藏书票'], ['Write your name. Take your time.', '名前をどうぞ。ゆっくりね。', '写上名字，慢慢写。']],
  [['The mason', '石工', '石匠'], ['a chalk line', '墨糸', '粉线'], ['Straight is only slow, done well.', 'まっすぐは、ゆっくりの別名だ。', '直，就是慢慢来。']],
  [['The night watchman', '夜まわり', '敲更人'], ['a wooden clapper', '拍子木', '木梆'], ['I can sleep now. Somebody else is counting.', 'やっと眠れる。かわりがいるから。', '总算能睡了，有人替我数着。']],
  [['The charcoal burner', '炭焼き', '烧炭人'], ['fire tongs', '火ばし', '火钳'], ['Leave it alone and it glows longer.', 'さわらないほうが、長くもつ。', '别去拨它，烧得更久。']],
  [['The wind reader', '風をはかる人', '测风员'], ['a strip of cloth', '布きれ', '布条'], ['It hangs still when things go well.', 'うまくいくと、たれている。', '顺当的时候，它是垂着的。']],
  [['The hunter', '猟師', '猎户'], ['an antler button', '鹿角のボタン', '鹿角扣'], ['Found, not taken.', 'ひろったものだ。', '捡的，不是打的。']],
  [['The ice cutter', '氷切り', '冰匠'], ['a chisel', 'のみ', '凿子'], ['One stroke, one breath.', 'ひと打ちに、ひと息。', '一下，一口气。']],
  [['The pass postman', '峠の郵便屋', '分水岭邮差'], ['a postmark', '消印', '邮戳'], ['It still says yesterday.', 'まだ、きのうの日付だ。', '上面还是昨天。']],
  [['The stargazer', '星を見る人', '观星人'], ['a corner of a chart', '星図のすみ', '星图角'], ['This bit is empty. So far.', 'ここは、まだなにもない。', '这一角还空着，暂时。']],
  [['The bridge worker', '橋の職人', '桥工'], ['a rivet', '鋲', '铆钉'], ['One left over. The bridge holds.', '一本あまった。橋は平気だ。', '多出来一颗，桥没事。']],
  [['The tea stall above the clouds', '雲の上の茶店', '云上茶摊'], ['a cup mat', 'コースター', '杯垫'], ['The ring on it is from your cup.', '輪のあとは、あなたの茶わん。', '那个圈是你的杯子印的。']],
  [['The master of Still Station', '静かの駅の駅長', '静站站长'], ['a pendulum', '古い振り子', '旧钟摆'], ['It stopped. I did not miss it.', '止まったが、こまらなかった。', '停了，也没觉得少了什么。']],
  [['The last passenger', '最後の乗客', '最后一位乘客'], ['a blank ticket', '白い切符', '空白车票'], ['It says only: {0} beats.', '「{0}拍」とだけ書いてある。', '上面只写着：{0} 拍。']],
];

export const ITEM_W: Record<string, [Line, Line]> = {
  watch: [['Glowing watch', '光る懐中時計', '荧光怀表'], ['Its hand swings through the first 4 beats of a tunnel.', 'トンネルのはじめの4拍、針がゆれて見える。', '每个洞头 4 拍，还看得见表针摆。']],
  cane: [['Brass-tipped cane', '真ちゅうの杖', '铜头手杖'], ['Its knock is higher when you rush, lower when you drag.', '急ぐと高く、おくれると低く鳴る。', '比上一下赶了，声音偏高；拖了，偏低。']],
  cat: [['Coal the cat', '猫のたどん', '猫煤球'], ['Its tail swings once every 8 beats. No sound.', '8拍ごとに、しっぽを一度ふる。音はしない。', '每 8 拍轻轻摆一下尾巴，不出声。']],
  tea: [['A full cup of tea', 'なみなみの紅茶', '满杯红茶'], ['It leans when a tap is off by more than 70 ms.', '70ミリ秒より大きくずれると、かたむく。', '哪一下差过 70 毫秒，茶面就歪向一边。']],
  scope: [['Stethoscope', '聴診器', '听诊器'], ['One drop lets you hear three beats.', '一滴で、三拍聞こえる。', '一滴油能听三拍。']],
  shoes: [['Soft shoes', 'やわらかい靴', '软底鞋'], ['The first mistake of a stretch costs half.', '区間で最初のずれは、半分ですむ。', '每段头一回出错，只扣一半。']],
};
export const DECOR_W: Line[] = [['Blue lampshade', '青いランプかさ', '蓝灯罩'], ['Green lampshade', '緑のランプかさ', '绿灯罩'], ['Checked curtain', 'チェックのカーテン', '格子窗帘'], ['Bamboo blind', '竹のすだれ', '竹帘'], ['A cushion for Coal', 'たどんの座ぶとん', '煤球的垫子'], ['A second cup', 'ふたつめの茶わん', '第二只茶杯'], ['Line map on cloth', '路線図の布', '线路图挂毯'], ['Old whistle', '古い汽笛', '旧汽笛'], ['Photo of passengers', '乗客の写真', '乘客合影'], ['Small stove', '小さなストーブ', '小火炉'], ['Roof window', '天窓', '天窗'], ['Model of the bridge', '星橋の模型', '星桥模型']];

export const HIMENO: Line = ['Himeno, conductor', '車掌 姫野', '车长 姬野'];
export const TALK: Line[] = [
  ["I don't hear the train any more. That means it's running well.", '列車の音が聞こえなくなったら、うまく走ってる証拠だ。', '听不见车响的时候，车就开得正好。'],
  ['You rushed. Everyone rushes in the dark.', '急いだな。暗いと、みんな急ぐ。', '赶了吧。一黑，谁都赶。'],
  ['Eighty-four beats. I once lost count at sixty.', '八十四拍。わしは六十で数をなくしたよ。', '八十四拍。我当年数到六十就丢了。'],
  ['Oil left in the bottle is worth three tickets a drop. Oil left in the head, more.', '余った油は、一滴で切符三枚。', '剩一滴油，换三张票。舍得用也不丢人。'],
  ["Don't count out loud. Breathe.", '声に出して数えるな。息をしろ。', '别念出声，喘气就行。'],
  ['I was not asleep. I was checking the dark.', '寝てない。暗さを見ていた。', '我没睡，我在检查够不够黑。'],
  ['A long tunnel is several short ones with no light between.', '長いトンネルは、短いのがいくつか、つながっただけだ。', '长隧道，不过是几条短的没点灯。'],
  ['Listen before you are lost, not after.', '迷ってからでは、おそい。迷う前に聞け。', '别等丢了才听，丢之前听。'],
];
