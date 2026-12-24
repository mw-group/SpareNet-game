// Every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { Kind, Want } from './rules';
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...v: (string | number)[]): string => v.reduce<string>((s, x, i) => s.split(`{${i}}`).join(String(x)), l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2]);

export const T = {
  title: ['The Seventh Jar', '七つめのパン種', '第七罐面种'],
  under: ['Six jars alive. One that everybody calls dead.', '生きている瓶が六つ。もうだめだと言われた瓶が、ひとつ。', '六罐活的，一罐大家都说没救了。'],
  start: ['Open the shop', '店をあける', '开门'], goOn: ['Good morning', 'おはよう', '早上好'], how: ['How to play', 'あそびかた', '怎么玩'], book: ['Bread book', 'パン図鑑', '面包图鉴'],
  back: ['Back', 'もどる', '返回'], paused: ['The dough waits', '生地も休憩', '面也歇一会儿'], resume: ['Go on', 'つづける', '继续'], quit: ['To the title', 'タイトルへ', '回标题'],
  how1: ['Feed a jar one spoon and its dough begins to rise. A round top is still climbing, a flat top is ready, a hollow top is past it.', '瓶にひとさじやると、生地がふくらみはじめます。丸い頭はまだ途中、平らになったら食べごろ、へこんだら行きすぎ。', '喂罐子一勺，面就开始涨。面顶鼓着是还在涨，平了是正好，凹下去是过了。'],
  how2: ['Tap the jar when its top is flat: it goes into the oven. There is one oven, and it holds one loaf.', '平らになったら瓶をタップして窯へ。窯はひとつ、入るのは一個だけです。', '面顶平的时候点罐子，送进炉。炉子只有一座，一次一只。'],
  how3: ['A jar remembers its last eight spoons. White makes big loaves, rye is quick and sour, whole grain smells good, water keeps the top flat for longer.', '瓶はさいごの八さじをおぼえています。白い粉は大きく、ライ麦は早くて酸っぱく、全粒粉は香りよく、水は平らな時間を長くします。', '罐子只记得最近八勺。白面让面包大，黑麦涨得快又带酸，全麦香，凉水让平顶停得更久。'],
  how4: ['By the oven dough is quicker, on the window sill slower. Drag a jar there to keep two of them from peaking together.', '窯のそばは早く、窓辺はゆっくり。瓶を引いて動かせば、頂上が重なるのを防げます。', '炉边涨得快，窗台涨得慢。把罐子拖过去，就能错开两个涨顶。'],
  keysT: ['Hold the clock at the lower right to let time run three times as fast.', '右下の時計を押しているあいだ、時間が三倍で進みます。', '按住右下角的钟，时间走三倍快。'],
  keysK: ['Arrows choose a jar and move it, Space bakes, 1 to 4 feed, hold F for speed, Enter opens the shop.', '矢印で瓶をえらんで動かす、スペースで窯へ、1から4で粉、Fを押すと早送り、Enterで開店。', '左右键选罐、上下键换位置，空格进炉，1 到 4 喂粉，按住 F 快进，回车开门。'],
  keysP: ['Left stick chooses and moves, A bakes, X opens the flour, hold RT for speed, Y opens the shop.', '左スティックでえらんで動かす、Aで窯へ、Xで粉、RTを押すと早送り、Yで開店。', '左摇杆选罐和换位置，A 进炉，X 拿粉，按住 RT 快进，Y 开门。'],
  day: ['Day {0}', '{0}日目', '第 {0} 天'], best: ['Best {0} loaves', 'いちばん良い{0}個', '最好的 {0} 只'],
  tFeed: ['Drag a scoop onto the jar', 'さじを瓶へ', '把粉勺拖到罐上'], tFeedK: ['Drag a scoop onto the jar, or press 1', 'さじを瓶へ。1のキーでも', '把粉勺拖到罐上，也可以按 1'], tFast: ['Hold the clock: time runs faster', '時計を押すと、時間が早く進む', '按住右下的钟，时间走得快'], tFastK: ['Hold the clock, or F: time runs faster', '時計かFを押すと、時間が早く進む', '按住右下的钟或 F，时间走得快'], tFastP: ['Hold RT: time runs faster', 'RTを押すと、時間が早く進む', '按住 RT，时间走得快'], tFeedP: ['Press X and choose a flour', 'Xで粉をえらぶ', '按 X 挑一样粉'],
  tWait: ['Round top: still climbing', '丸いうちは、まだ途中', '面顶鼓着，还在涨'], tFlat: ['Flat top? Now!', '平らになったら、今', '面顶平了，就现在'], tOne: ['One oven. Don\'t let them peak together.', '窯はひとつ。頂上をずらして', '炉子只有一座，别让它们一起到顶'],
  tPrep: ['One spoon each, then open the door', 'ひとさじずつやって、開店', '每罐先喂一勺，再开门'], tPlace: ['Drag jars: oven side quick, window slow', '瓶を動かして。窯のそばは早く、窓辺はゆっくり', '拖动罐子：炉边快，窗台慢'],
  tLast: ['Last oven! The bell has rung', 'さいごの窯。鐘が鳴った', '最后一炉，钟已经响了'], tEnd: ['Too late for the oven today', '今日の窯はもうおしまい', '今天来不及进炉了'], tRise: ['Still rising. Leave it in peace', 'ふくらんでいる途中。そっとしておこう', '正涨着呢，别去动它'], tWhite: ['No white flour left today', '白い粉は今日もうない', '今天的白面用完了'],
  tLine: ['Next in line', 'つぎに入る', '排在下一个'], tFull: ['No room there', 'そこはいっぱい', '那儿放满了'], tEmpty: ['Feed it first', 'まず粉をやって', '先喂它一勺'], tSpoon: ['One spoon a bell for this one', 'この瓶は、鐘ひとつにひとさじ', '这一罐，钟响一次喂一勺'],
  tCrack: ['The crust cracks. Something is warm in there', '殻にひび。中があたたかい', '干壳裂开一道缝，里面是温的'], tDust: ['Only dust. Read the letter again', '粉が舞うだけ。手紙をもう一度', '只扬起一点灰。再看看信'], tWoke: ['It is breathing!', '息をしている！', '它喘气了！'],
  info: ['{0}: flat after {1} min, for {2} min. Would bake: {3}', '{0}：{1}分で平ら、{2}分つづく。焼くと「{3}」', '{0}：{1} 分到顶，平 {2} 分。现在会烤成{3}'],
  just: ['Perfect', 'ぴったり', '正好'], early: ['{0} min early', '{0}分はやい', '早了 {0} 分'], late: ['{0} min late', '{0}分おそい', '晚了 {0} 分'], dry: ['Dry as a brick', 'かちかち', '成面包干了'],
  small: ['small and tight', '小さくて、つまっている', '又小又密'], flatb: ['flat', 'ぺちゃんこ', '扁了'], newBread: ['New in the book: {0}', '図鑑に「{0}」', '图鉴新添：{0}'], out: ['{0} out by 8:00', '8時までに{0}個', '8 点前出炉 {0} 只'],
  close: ['The shelf', '今日の棚', '今天的架子'], total: ['{0} of {1}', '{1}点のうち{0}点', '{0} 分，要 {1} 分'], done: ['The order is on its way', '注文、送りだした', '大订单送走了'], gift: ['Thanks: {0}', 'お礼 {0}', '谢礼 {0}'], sold: ['Sold {0}, flour {1}', '売上{0}、粉代{1}', '卖了 {0}，粉钱 {1}'],
  short: ['{0} short. The cat ate one, we will say.', 'あと{0}点。一個は猫が食べたことにしよう。', '还差 {0} 分。就说有一只让猫叼走了'], miss: ['Enough points, but no loaf they asked for', '点は足りた。でも頼まれた味がない', '分够了，可点名要的那种没有'], none7: ['The seventh jar has to be on the table', '七つめの瓶のパンがまだない', '还缺第七罐的那一只'],
  note: ['Note from next door: “{0} missed by {1} minutes yesterday.”', '隣からの書きおき「きのうの{0}、{1}分ずれてたよ」', '邻居的纸条：“昨天{0}差了 {1} 分钟。”'],
  evening: ['After closing', '店じまいのあと', '关门以后'], tomorrow: ['Tomorrow', 'また明日', '明天再来'], next: ['Next', 'つぎへ', '接着'], buy: ['Buy', '買う', '买'], order: ['Tomorrow\'s order', '明日の注文', '明天的大订单'], after: ['And after that they want: ', 'その次に頼まれそうなもの：', '再下一张会点名要：'],
  jarFor: ['A new jar: {0}', '新しい瓶「{0}」', '新罐子：{0}'], b1: ['Red bricks: a loaf in 24 min, two jars by the oven', '赤れんが：24分で焼ける。窯のそばに瓶ふたつ', '红砖：一炉 24 分，炉边能放两罐'], b2: ['River stone: a loaf in 20 min', '川の石：20分で焼ける', '河石：一炉 20 分'], allBought: ['Nothing left to buy. The kitchen is whole.', 'もう買うものはない。台所はそろった。', '都置办齐了。'],
  split: ['Copy a jar', '種を分ける', '分罐'], splitHow: ['Choose the jar to take from, then the jar to fill. Its eight spoons are copied. Once a night.', '分ける瓶、入れる瓶の順にえらぶ。八さじがそのまま写ります。一晩に一度。', '先点要抄的罐，再点要装的罐，八勺整份抄过去。一晚一次。'], splitDone: ['Done for tonight', '今夜はここまで', '今晚分过了'], from: ['from', 'もと', '从这罐'],
  letters: ['Letters', '手紙', '信'], letterNew: ['A letter from grandmother', '祖母からの手紙', '外婆的信'], ruleBook: ['{0} of 16', '16のうち{0}', '16 种里的 {0} 种'], bestOf: ['best {0}', '最高 {0}', '最好 {0}'], hidden: ['?', '？', '？'],
  scent: ['The jars rested in the cool cupboard. Scent +{0}%', '瓶は涼しい棚で休んでいた。香り +{0}%', '罐子在凉柜里歇着，香气 +{0}%'], record: ['Best morning {0}', '最高の朝 {0}', '最好的一个早晨 {0}'], card: ['Card {0} of 20', '葉書 {0}／20', '第 {0} 张卡片，共 20 张'], cardDone: ['That is the one! A stamp for the wall', 'これだ！　壁に切手を一枚', '就是它！墙上贴一张邮票'], cards: ['Pen friend\'s cards', '文通の葉書', '笔友的卡片'], cardAll: ['All twenty stamps are on the wall.', '切手が二十枚、壁にそろった。', '二十张邮票都贴上墙了。'], skip: ['Another card', '別の葉書', '换一张'],
  free: ['Seven-jar morning', '七つの瓶の朝', '七罐早晨'], freeHow: ['No order. Your ten best loaves count.', '注文なし。よくできた十個の合計。', '没有订单，只算最好的十只。'], rank: ['Ranking', 'ランキング', '排行榜'],
  end: ['It was never dead. It was only waiting to be fed.', '死んでなんかいなかった。待っていただけ。', '它没死，只是一直在等人喂。'], thanks: ['The shop opens again tomorrow.', '明日も、店はあく。', '明天照常开门。'],
} satisfies Record<string, Line>;

export const KIND: Record<Kind, Line> = { w: ['White', '白い粉', '白面'], r: ['Rye', 'ライ麦', '黑麦'], g: ['Grain', '全粒粉', '全麦'], c: ['Water', '冷たい水', '凉水'] };
export const DOES: Record<Kind, Line> = { w: ['big', '大きく', '大'], r: ['quick, sour', '早い・酸味', '快、酸'], g: ['fragrant', '香り', '香'], c: ['patient', 'ゆっくり', '耐等'] };
export const WANT: Record<Want | 'early', Line> = { sour: ['sour', '酸っぱい', '酸的'], scent: ['fragrant', '香りのいい', '香的'], soft: ['soft', 'やわらかい', '软的'], big: ['big', '大きい', '大的'], early: ['by 8:00', '8時まで', '8 点前'] };
export const WANTHOW: Record<Want, Line> = { sour: ['3 rye', 'ライ麦3', '黑麦 3 勺'], scent: ['3 grain', '全粒粉3', '全麦 3 勺'], soft: ['2 water', '水2', '凉水 2 勺'], big: ['4 white', '白い粉4', '白面 4 勺'] };
export const JAR: Line[] = [['Honest', 'まじめ', '老实'], ['Hasty', 'せっかち', '急急'], ['Slowpoke', 'のんびり', '慢吞'], ['Trotter', 'こばしり', '小跑'], ['Lazy Cat', 'なまけ猫', '懒猫'], ['Ferry', '船いそぎ', '赶船'], ['Grandmother\'s', '祖母の瓶', '外婆的罐']];
export const WEATHER: Record<string, Line> = { sun: ['Clear', '晴れ', '晴'], rain: ['Rain: all slower', '雨：ぜんぶゆっくり', '雨：都慢一成'], snow: ['Snow: slow, but the oven side is hot', '雪：ゆっくり。窯のそばは熱い', '雪：都慢，炉边更热'], south: ['South wind: all quicker', '南風：ぜんぶ早い', '南风：都快一成'] };
export const CHAPTER: Line[] = [['Opening day', '開店の日', '开门'], ['The carpenter\'s family', '大工の一家', '木匠一家'], ['School breakfast', '学校の朝ごはん', '学校早饭'], ['The ferry', '渡し船', '渡船'], ['The wedding', '結婚式', '婚礼'], ['Season of rain', '雨の季節', '雨季'], ['The mill rests', '粉ひき小屋の休み', '磨坊歇工'], ['Autumn market', '秋の市', '秋集'], ['Those who mend the tower', '鐘楼を直す人たち', '修钟楼的人'], ['First snow', '初雪', '初雪'], ['The long table', '長い食卓', '长桌宴'], ['The seventh jar', '七つめの瓶', '第七罐'], ['Seven-jar morning', '七つの瓶の朝', '七罐早晨']];
export const BREAD: Line[] = [['House round', 'うちの丸パン', '家常圆包'], ['Cloud bun', '雲のパン', '云朵包'], ['Rye brick', '黒れんが', '黑麦砖'], ['Ferry sour', '渡し場の酸っぱいパン', '渡口酸包'], ['Field path loaf', 'あぜ道パン', '田埂包'], ['Wheat ear', '麦の穂', '穗子包'], ['Morning flats', '朝の薄焼き', '清晨薄饼'], ['Well-water stick', '井戸水の棒パン', '井水长棍'], ['Half and half', 'はんぶんこ', '半半'], ['Three brothers', '三兄弟', '三兄弟'], ['Four seasons', '四季', '四季'], ['Wedding knot', '婚礼の結び', '婚礼结'], ['Tower mender', '塔直しの人', '修塔人'], ['Snowy night', '雪の夜', '雪夜'], ['Boat ticket roll', '船の切符', '船票卷'], ['Grandmother\'s table', '祖母の食卓', '外婆的桌子'], ['Plain loaf', 'ふつうのパン', '平常面包'], ['Rusk', 'かちかちパン', '面包干']];
/** Grandmother, one letter for each chapter. The eleventh says how to wake the seventh jar. */
export const LETTERS: Line[] = [
  ['You found the key, then. The first jar is honest. Watch its top, not the clock.', '鍵を見つけたね。ひとつめの瓶は正直者だよ。時計じゃなく、生地の頭を見なさい。', '钥匙找到了吧。第一罐最老实。别看钟，看它的顶。'],
  ['Two jars are two children. If both cry at once, you fed them at once.', '瓶がふたつは、子どもがふたり。いっしょに泣いたら、いっしょに食べさせたせいだよ。', '两罐就像两个孩子。一起哭，是因为你一起喂的。'],
  ['Rye is in a hurry and bad-tempered. Bread needs a little of that.', 'ライ麦はせっかちで気むずかしい。パンには、それも少し要るの。', '黑麦性子急，脾气酸。面包里也得有一点这个。'],
  ['Put the hurried one by the window and the slow one by the fire. People too.', 'せっかちは窓辺に、のんびり屋は火のそばに。人も同じだよ。', '急性子放窗台，慢性子放炉边。人也一样。'],
  ['A bride remembers the smell, not the size. Whole grain, three spoons.', '花嫁が覚えているのは大きさじゃなく香り。全粒粉を三さじ。', '新娘记得的是香味，不是大小。全麦，三勺。'],
  ['Rain slows everything. Don\'t stir it because you are nervous.', '雨の日はなんでもゆっくり。不安だからって、混ぜないの。', '下雨天样样都慢。别因为心慌就去搅它。'],
  ['When the mill stopped I baked with what there was. Nobody complained. Well, Grim did.', '粉ひきが休んだ年は、あるもので焼いた。誰も文句は言わなかったよ。グリムのほかはね。', '磨坊歇工那年，有什么烤什么。没人抱怨。好吧，格林抱怨了。'],
  ['A jar forgets everything but its last eight meals. I wish I could.', '瓶が覚えているのは八さじだけ。うらやましいねえ。', '罐子只记得最近八勺。这点比人强。'],
  ['Tower people eat before eight and say thank you after nine.', '塔の人たちは八時前に食べて、お礼は九時すぎに言う。', '修塔的人八点前吃，九点以后才想起来道谢。'],
  ['Snow: everything sleeps, and the oven side is almost too warm. Use that.', '雪の日はみんな眠る。窯のそばだけは熱いくらい。そこを使いなさい。', '下雪天都犯困，只有炉边热得过头。就用那儿。'],
  ['The seventh is not dead. Eight spoons: half for the wheat field. Two for the ferry, he likes it sour. The rest, as much water as white.', '七つめは死んじゃいない。八さじだよ。半分は麦畑へ。ふたさじは渡し場へ、あの人は酸っぱいのが好き。のこりは、水と白を同じだけ。', '第七罐没死。八勺：一半给麦地。两勺给渡船，他爱吃酸的。剩下的，水和白面一样多。'],
  ['Is it breathing? Then set the long table. I will take the chair by the door.', '息をしてるかい。それなら長い食卓を出しなさい。わたしは戸口の席でいいよ。', '它喘气了吗？那就摆长桌。我坐靠门那把椅子。'],
];
/** What people say when they look in: who, and for which loaf (any, good, early, late, sour, scent, soft). */
export const TALK: [who: string, when: string, line: Line][] = [
  ['ollo', 'sour', ['Sour, please. It keeps till the far shore.', '酸っぱいのを頼む。向こう岸までもつから。', '要酸的，能撑到对岸。']], ['ollo', 'late', ['This one is flat. I\'ll call it a plate.', 'ぺちゃんこだな。皿にするよ。', '这只扁了。行，当盘子。']], ['ollo', 'any', ['She used to throw me the first loaf from that window.', '昔はあの窓から、焼きたてを投げてくれた。', '她从前就在那扇窗口把头一只扔给我。']],
  ['bean', 'any', ['Is it asleep?', '寝てるの？', '它睡着了吗？']], ['bean', 'good', ['It burped!', 'げっぷした！', '它打嗝了！']], ['bean', 'any', ['Can I name the lazy one?', 'なまけものの名前、つけていい？', '那罐懒的，我能给它起名吗？']],
  ['bero', 'good', ['Square on the mark. I measure for a living.', 'ぴったりだ。測るのが商売でね。', '分毫不差。我是靠尺子吃饭的。']], ['bero', 'early', ['Dense. Good for a door stop.', 'つまってるな。戸の押さえにいい。', '够实的，拿来顶门正好。']], ['bero', 'any', ['Four mouths at home. Five, with the dog.', 'うちは四人。犬を入れて五人だ。', '家里四张嘴，算上狗五张。']],
  ['sara', 'any', ['Twenty children, and one of them hates crusts.', '子どもが二十人。ひとりは耳がきらい。', '二十个孩子，有一个不吃面包皮。']], ['sara', 'good', ['I will tell them this is geometry.', 'これは図形の授業、と言っておきます。', '我就跟他们说这是几何课。']], ['sara', 'late', ['We can discuss volcanoes with this one.', 'これは火山の授業に使えます。', '这只可以拿去讲火山口。']],
  ['mia', 'scent', ['That smell. Please, that one.', 'この香り。これがいい。', '就是这个香味，就要这只。']], ['mia', 'any', ['He says he likes any bread. He is lying.', 'あの人、パンなら何でも好きって。うそです。', '他说什么面包都爱吃。他撒谎。']],
  ['grim', 'any', ['My flour did half of that.', '半分はうちの粉の手柄だ。', '有一半是我那粉的功劳。']], ['grim', 'early', ['In a hurry, were we?', '急いだな。', '急了吧？']], ['grim', 'good', ['Hm. Not bad. Don\'t tell anyone I said so.', 'ふむ。悪くない。言ったことは内緒だ。', '嗯，不赖。别说是我说的。']],
  ['tata', 'soft', ['Soft! My teeth thank you.', 'やわらかい。歯がよろこんでる。', '软的！我的牙谢谢你。']], ['tata', 'any', ['From up there your chimney is the first awake.', '上から見ると、いちばん早起きはここの煙突。', '从塔上看，醒得最早的就是你家烟囱。']], ['tata', 'good', ['I set the clock by your oven, not the other way round.', '鐘のほうを、ここの窯に合わせてるんだ。', '我是照你家的炉子校钟，不是反过来。']],
];
/** The pen friend's cards: how many spoons of w, r, g, c, and the riddle that says so. */
export const CARDS: [Record<Kind, number>, Line][] = [
  [{ w: 5, r: 0, g: 3, c: 0 }, ['Five clouds over three fields. Nothing else in sight.', '雲が五つ、畑が三つ。ほかには何もない。', '五朵云，三块田，别的什么也没有。']],
  [{ w: 2, r: 6, g: 0, c: 0 }, ['Six dark nights and two mornings.', '暗い夜が六つ、朝がふたつ。', '六个黑夜，两个早晨。']],
  [{ w: 0, r: 0, g: 4, c: 4 }, ['Half harvest, half rain.', '半分は収穫、半分は雨。', '一半是收成，一半是雨。']],
  [{ w: 1, r: 1, g: 1, c: 5 }, ['Three strangers in a boat, and a great deal of river.', '見知らぬ三人が舟の上。あとは川ばかり。', '三个不相识的人坐一条船，剩下全是河。']],
  [{ w: 4, r: 2, g: 2, c: 0 }, ['The dark brother and the golden one take two each. Their pale sister eats as much as both.', '黒い弟と金色の弟は二さじずつ。白い姉さんは、ふたりぶん食べる。', '黑弟弟和金弟弟各吃两勺，白姐姐一人顶他们俩。']],
  [{ w: 7, r: 1, g: 0, c: 0 }, ['A white wall with one dark window.', '白い壁に、黒い窓がひとつ。', '一面白墙，一扇黑窗。']],
  [{ w: 0, r: 5, g: 2, c: 1 }, ['The ferryman paid five, the farmer two. The river gave one.', '船頭が五、農夫が二。川からひとつ。', '船工出五勺，农夫出两勺，河给一勺。']],
  [{ w: 3, r: 0, g: 0, c: 5 }, ['Snow three days, thaw for five.', '雪が三日、雪どけが五日。', '下雪三天，化雪五天。']],
  [{ w: 1, r: 0, g: 7, c: 0 }, ['A whole field, and one goose.', '畑いちめんと、がちょうが一羽。', '一整片麦田，站着一只白鹅。']],
  [{ w: 2, r: 4, g: 0, c: 2 }, ['Four dark, and on each side a pair of light things: one dry, one wet.', '黒が四つ。両どなりに明るいものが二つずつ、乾いたのと濡れたのと。', '四勺黑的，两边各有一对浅的，一对干，一对湿。']],
  [{ w: 0, r: 3, g: 3, c: 2 }, ['The dark and the gold fought even. Two buckets of water ended it.', '黒と金が引き分け。水をふたつかけて、おしまい。', '黑的和金的打成平手，两桶水把它们浇开。']],
  [{ w: 6, r: 0, g: 0, c: 2 }, ['Milk teeth, six. Tears, two.', '乳歯が六本、涙がふたつぶ。', '六颗乳牙，两滴眼泪。']],
  [{ w: 1, r: 2, g: 3, c: 2 }, ['One goose, two crows, three sheaves. It rained on both crows.', 'がちょう一羽、からす二羽、麦束みっつ。雨はからすの数だけ。', '一只鹅，两只乌鸦，三捆麦子。雨点和乌鸦一样多。']],
  [{ w: 0, r: 1, g: 6, c: 1 }, ['Six ears of wheat, one crow, one puddle.', '麦の穂が六本、からす一羽、水たまりひとつ。', '六根麦穗，一只乌鸦，一个水洼。']],
  [{ w: 4, r: 1, g: 0, c: 3 }, ['Four geese on three ponds, and the fox has come alone.', '池が三つにがちょうが四羽。きつねは黒くて、ひとりで来た。', '三个池塘四只白鹅，黑狐狸独自来了。']],
  [{ w: 0, r: 7, g: 1, c: 0 }, ['Seven coats at a funeral, one brass button.', '黒い外套が七着、金ボタンがひとつ。', '七件黑大衣，一颗铜扣子。']],
  [{ w: 3, r: 1, g: 4, c: 0 }, ['Half is field. Of the rest, all white but one.', '半分は畑。のこりは白、ひとつだけちがう。', '一半是田，剩下的都白，只有一勺不白，也不湿。']],
  [{ w: 1, r: 3, g: 1, c: 3 }, ['Three nights, three rains, and between them one white day and one gold.', '夜が三つ、雨が三度。あいだに白い日と金の日がひとつずつ。', '三个夜晚三场雨，中间一个白天、一个金天。']],
  [{ w: 0, r: 0, g: 1, c: 7 }, ['The sea, and a lamp.', '海と、灯がひとつ。', '一片海，一盏灯。']],
  [{ w: 2, r: 2, g: 2, c: 2 }, ['I have run out of riddles. Give everyone the same.', 'なぞは品切れ。みんなに同じだけあげて。', '谜语用完了。每样给一样多吧。']],
];
export const ENDING: Line[] = [
  ['The bell rings eleven. Nobody goes home.', '十一時の鐘。だれも帰らない。', '钟敲了十一下，没有人回家。'], ['Bero has brought planks, and the table grows out of the door.', 'ベロが板を持ってきて、食卓は戸口の外までのびた。', '贝罗扛来木板，桌子一直接到门外。'],
  ['Old Ollo breaks the first loaf. “Sour,” he says. Then nothing for a while.', 'オッロじいさんが最初の一個を割る。「酸っぱい」。それきり、しばらく黙っていた。', '老奥掰开头一只。“酸的。”他说，然后好一会儿没出声。'], ['The chair by the door stays free. There is a slice on its plate.', '戸口の席はあけてある。皿には、ひときれ。', '靠门那把椅子空着，盘子里放了一片。'],
];
