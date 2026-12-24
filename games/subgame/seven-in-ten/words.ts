// Every word of the game, in English, Japanese and Chinese, each written for itself.
export type T = [string, string, string];
export const say = (t: T, lang: number, ...v: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

/** One to nine in ten, as people say it. */
export const TENTHS: T[] = [
  ['', '', ''], ['one', '一割', '一成'], ['two', '二割', '两成'], ['three', '三割', '三成'], ['four', '四割', '四成'], ['five', '五割', '五成'], ['six', '六割', '六成'], ['seven', '七割', '七成'], ['eight', '八割', '八成'], ['nine', '九割', '九成'],
];

export const W: Record<string, T> = {
  title: ['Seven Times\nin Ten', '七割、\n雨', '七成\n会下雨'],
  intro: ["Will it rain? Don't say yes, don't say no. Say how sure you are, and let the sky answer.", '明日は雨？ 「降る」でも「降らない」でもなく、何割かで答える、空見の仕事。', '明天下雨吗？别说会，也别说不会，说你有几成把握，剩下的让天来答。'],
  start: ['Go to the porch', '縁側に出る', '走到檐下'],
  goOn: ['This evening', '今日の夕方へ', '看今晚的天'],
  book: ['Ledger', '帳面', '账本'],
  shop: ['Bean shop', '豆の店', '豆子铺'],
  away: ['Other villages', 'よその村', '别的村子'],
  back: ['Back', 'もどる', '返回'],
  hang: ['Hang the board', '札をかける', '挂上木牌'],
  dish: ['Beans', '豆で考える', '拨豆子'],
  sleep: ['Good night', 'おやすみ', '睡吧'],
  next: ['Next evening', 'つぎの夕方', '下一个傍晚'],
  toBook: ['Open the ledger', '帳面をひらく', '翻账'],
  nextWeek: ['Next seven days', 'つぎの七日へ', '下一个七天'],
  pause: ['The sky can wait', '空は待ってくれる', '天不着急'],
  resume: ['Go on', 'つづける', '接着看天'],
  toTitle: ['Go home', '家に帰る', '回家'],
  day: ['Week {0}, evening {1}', '第{0}週　{1}日目', '第 {0} 周　第 {1} 晚'],
  dayAway: ['{0}, evening {1}', '{0}　{1}日目', '{0}　第 {1} 晚'],
  base: ['{0}: rain on {1} days in 10', '{0}は、十日に{1}日が雨', '{0}：十天里有 {1} 天下雨'],
  before: ['Before rain', '雨の前', '下雨前'],
  beforeDry: ['Before dry', '晴れの前', '不下前'],
  seen: ['seen', '見えた', '看见了'],
  unseen: ['not seen', '見えない', '没看见'],
  fresh: ['New', '新しい', '新的'],
  rainIn: ['Rain in ten', '十のうち雨', '十次里下雨'],
  ask: ['And tomorrow?', '明日は、どう？', '明天呢？'],
  first1: ['Six rainy eves in ten, the swallows fly low. Two in ten when it stays dry.', '雨の前の晩は十回に六回、ツバメが低い。晴れの前は二回だけ。', '下雨前一晚，十次有六次燕子低飞；不下雨时，只有两次。'],
  first2: ['They fly low. So rain is more likely than usual. Drag the board.', '低く飛んでる。いつもより雨に近い。札を動かして。', '今晚飞得低，比平时更像要下。拖动木牌。'],
  first3: ['Not sure? Count with the beans. As often as you like.', '迷ったら豆で数えよう。何回でもいい。', '拿不准就拨豆子算算，几次都行。'],
  // The bean dish.
  dishHead: ['A hundred evenings', '百日ぶんの豆', '一百颗豆，一百个晚上'],
  dishBase: ['Blue: it rains the next day. Yellow: it stays dry. Tap an omen to take away the beans that do not fit.', '青は次の日が雨、黄は晴れ。しるしにふれると、合わない豆がなくなる。', '蓝的第二天下雨，黄的不下。点一样兆头，对不上的豆子就拿走。'],
  dishLeft: ['{0} blue, {1} yellow. How many in ten are blue?', '青{0}、黄{1}。十のうち、青はいくつ？', '蓝 {0} 颗，黄 {1} 颗。十颗里有几颗蓝的？'],
  dishMore: ['Too few to count: every bean becomes four.', '少なくなったので、ひと粒を四粒に。', '剩得太少，一颗换成四颗，比例不变。'],
  dishAgain: ['Start over', 'はじめから', '重新倒'],
  dishShut: ['Put away', 'しまう', '收起来'],
  dishBefore: ['Before that', 'その前', '刚才'],
  // The two boards.
  mine: ['You', 'あなた', '你'],
  old: ['Old man', '空見の爺さん', '老看天人'],
  same: ['The same notch.', '同じ目だ。', '挂在同一格。'],
  off1: ['One notch apart.', 'ひと目ちがい。', '差一格。'],
  off: ['{0} notches apart.', '{0}目ちがい。', '差 {0} 格。'],
  rained: ['It rained.', '降った。', '下了。'],
  dry: ['It stayed dry.', '降らなかった。', '没下。'],
  roomDry: ['Dry. {0} in ten leaves room for this.', '晴れた。{0}には、こういう日も入ってる。', '没下。{0}里头，本来就留着这样的日子。'],
  roomRain: ['Rain. {0} in ten leaves room for this.', '降った。{0}には、こういう日も入ってる。', '下了。{0}里头，本来就留着这样的日子。'],
  likely: ['Just what {0} in ten sounds like.', '{0}と言えば、だいたいこうなる。', '说{0}的日子，多半就是这样。'],
  gauge: ['{0} mm in the gauge', '雨量 {0} ミリ', '雨量筒里 {0} 毫米'],
  gauge0: ['The gauge is empty', '雨量計は空っぽ', '雨量筒是空的'],
  // Seven days are over.
  weekDone: ['Seven days are over', '七日が過ぎた', '七天过去了'],
  weekLine: ['Same notch as the old man: {0} of 7', '爺さんと同じ目：七日のうち{0}日', '和老看天人同一格：7 天里 {0} 天'],
  weekHead: ['Without beans: {0} of 7', '豆なしで考えた日：{0}日', '没用豆子自己想的：{0} 天'],
  got: ['Beans this week', '今週の豆', '这七天的豆子'],
  rainDays: ['It rained on {0} of 7 days', '雨は七日のうち{0}日', '七天里下了 {0} 天'],
  bookHead: ['What you said, what came', '言った割合、降った割合', '你说几成，真下几成'],
  bookHelp: ['A column grows when you said that number ten times. The notch is where it should end.', '同じ数を十回言うと柱が立つ。白い印は、届くはずの高さ。', '同一个数说满十次，才立起一根柱子。白线是它该到的高度。'],
  tooFew: ['Under ten times: nobody can tell yet.', '十回より少ないうちは、まだ何も言えない。', '不到十次的，还看不出。'],
  vGood: ['You said {0}. It rained {1}.', '{0}と言って、{1}降った。', '你说{0}，真下了{1}。'],
  vSure: ['You were surer than the sky was.', '空より、あなたのほうが自信満々だった。', '你比天还有把握。'],
  vShy: ['The sky was clearer than you dared to say.', '空は、あなたが言うよりはっきりしていた。', '天比你敢说的更明白。'],
  vStraight: ['All in all your numbers hold.', 'ならしてみると、あなたの数はちゃんと合っている。', '合起来看，你的数站得住。'],
  mm: ['Rain so far: {0} mm', 'これまでの雨：{0}ミリ', '一共下了 {0} 毫米'],
  clothDry: ['The cloth is dry: {0}.', '布がかわいた。{0}になる。', '布晾干了，做成{0}。'],
  clothWet: ['No three dry days. {0} dries indoors, and everybody walks underneath.', '晴れが三日そろわず。{0}は家の中で干して、みんな下をくぐる。', '没凑够三个晴天。{0}在屋里慢慢干，大家从底下钻来钻去。'],
  // The shop.
  shopText: ['Beans buy nice things. None of them makes you guess better.', '豆で買えるのは、楽しいものだけ。当たりやすくはならない。', '豆子换的都是好玩的，不会让你估得更准。'],
  poor: ['Not enough beans yet.', '豆がまだ足りない。', '豆子还不够。'],
  owned: ['Yours', '持っている', '有了'],
  onRoof: ['On the roof', '屋根にある', '正铺着'],
  roofs: ['Ten roofs. Rain sounds different on each.', '屋根十種。雨の音が、みんなちがう。', '十种屋顶，雨落在每一种上声音都不同。'],
  bowl2: ['Second bowl', '二つ目の鉢', '第二只碗'],
  bowl2Text: ['Shows the beans before the last step, beside those now.', 'ひとつ前の豆が、横にのこる。', '拨豆子时，旁边留着上一步的样子。'],
  window: ['Window to the mountain', '山の見える窓', '望山的窗'],
  windowText: ['Look out every morning.', '毎朝、外をながめる。', '每天早上看一眼外头。'],
  gaugeName: ['Rain gauge', '雨量計', '雨量筒'],
  gaugeText: ['How much fell, night by night.', 'ひと晩ごとの雨の量。', '每夜下了多少，都量得出。'],
  notes: ['Notebook of your own', '自分の手帳', '自己的兆头本'],
  notesText: ['For villages whose omens nobody has written down.', 'だれも書きとめていない村へ行ける。', '去没人记过兆头的村子。'],
  notesLater: ['After the first year.', '一年たったら。', '过完第一年再说。'],
  // Other villages.
  awayHead: ['A village without a book', '本のない村', '没有本子的村子'],
  awayText: ['Nobody here has kept count. Watch three things each evening, for twenty evenings, and note what came.', 'ここではだれも数えていない。毎晩三つだけ見て、二十日のあいだ書きとめよう。', '这里没人记过。每晚只看得过来三样，看满二十晚，记下第二天下没下。'],
  awayPick: ['Evening {0} of 20: choose three to watch.', '二十日のうち{0}日目。見るものを三つ選ぶ。', '二十晚里的第 {0} 晚：挑三样来看。'],
  awayWatch: ['Watch', '見る', '就看这三样'],
  awayRain: ['Next day: rain. Noted.', 'つぎの日は雨。書いた。', '第二天下了，记上。'],
  awayDry: ['Next day: dry. Noted.', 'つぎの日は晴れ。書いた。', '第二天没下，记上。'],
  awayReady: ['Twenty evenings are little. It is all you have. Now say how sure you are.', '二十日は少ない。でも、これで全部。さあ、何割か言おう。', '二十晚不多，可就这些了。现在轮到你说几成。'],
  awayGo: ['Hang up the board', '札をかけに行く', '去挂木牌'],
  awayAsk: ['One of the five means nothing. Which one?', '五つのうち、ひとつは何の意味もない。どれ？', '五样里有一样什么也不说明，是哪样？'],
  awayRight: ['That one. Before rain and before dry days it comes equally often. Five beans.', 'それだ。雨の前も晴れの前も、同じだけ出る。豆五つ。', '就是它，下不下雨它都一样勤。得五颗豆子。'],
  awayWrong: ['It was this one: equally often before rain and before dry days. Twenty evenings can fool anybody.', 'ほんとうはこれ。雨の前も晴れの前も同じだけ。二十日では、だれでもだまされる。', '其实是这一样，下不下都一样勤。只看二十晚，谁都会看走眼。'],
  awayTrue: ['Your notes above, the truth below.', '上があなたの手帳、下がほんとうの数。', '上面是你记的，下面是真的。'],
  awayBase: ['{0} of 20 days were rainy', '二十日のうち雨は{0}日', '二十天里下了 {0} 天'],
  awayNext: ['Next village', 'つぎの村へ', '去下一个村子'],
  yearEnd: ['One year. The white cloth is a curtain for your door.', '一年たった。白い布は、あなたの家ののれんだった。', '一年了。那匹白布，是给你家做的门帘。'],
  yearText: ['The sky goes on. All twelve omens from now on, four an evening. Or take a notebook to a village without a book.', '空はつづく。これからは十二のしるしから毎晩四つ。手帳を買えば、本のない村へも行ける。', '天还接着变。从今往后十二样兆头每晚来四样；买了自己的本子，还能去没人记过的村子。'],
};

export const SEASONS: T[] = [['Spring', '春', '春天'], ['Summer', '夏', '夏天'], ['Rainy season', '梅雨', '梅雨'], ['Autumn', '秋', '秋天'], ['Winter', '冬', '冬天']];

export const OMEN: T[] = [
  ['Swallows low', 'ツバメが低い', '燕子低飞'], ['Red evening', '夕焼けが赤い', '晚霞很红'], ['Damp well rope', '井戸の縄が湿る', '井绳发潮'], ['Cap on mountain', '山に笠雲', '山戴云帽'],
  ['Ants move house', 'アリの引っこし', '蚂蚁搬家'], ['Loud frogs', 'カエルが鳴く', '青蛙叫得响'], ['Many stars', '星が多い', '星星很多'], ['Cat washes', 'ネコが顔を洗う', '猫洗脸'],
  ['Salt cakes', '塩が固まる', '盐罐结块'], ['Sea wind', '海からの風', '风从海上来'], ['Spider mends', 'クモが巣を直す', '蜘蛛补网'], ['Ring round moon', '月に輪', '月亮有圈'],
];

export const ROOF: T[] = [['Slate', '瓦', '青瓦'], ['Tin', 'トタン', '铁皮'], ['Thatch', '茅葺き', '茅草'], ['Shingles', '板葺き', '木瓦'], ['Bamboo', '竹', '竹子'], ['Glass', 'ガラス', '玻璃'], ['Copper', '銅', '铜皮'], ['Ship planks', '船板', '旧船板'], ['Awning', '日よけ布', '条纹布篷'], ['Oiled paper', '油紙', '油纸'], ['Mossy stone', '苔の石', '青苔石板']];

/** The cloth of each week. */
export const CLOTH: T[] = [['a hand towel', '手ぬぐい', '一块手巾'], ['a pillow case', 'まくらカバー', '一只枕套'], ['an apron', '前かけ', '一条围裙'], ['a summer shirt', '夏のシャツ', '一件夏衫'], ['a table cloth', 'テーブルかけ', '一块桌布'], ['a door curtain', 'のれん', '一幅门帘'], ['a quilt cover', 'ふとんの布', '一床被面'], ["the bride's dress", '小棠の晴れ着', '小棠的嫁衣'], ['a harvest banner', '祭りの幟', '一面丰收旗'], ['the white cloth', '白い布', '那匹白布']];

/** What the old man says when a week begins. */
export const WEEK: T[] = [
  ['I was wrong for forty years, and at the right rate. Now it is your porch.', '四十年まちがえた。ちょうどいい割合でな。今日からは、おまえの縁側だ。', '我错了四十年，错得刚刚好。往后这屋檐归你了。'],
  ['Two omens now. Each one pushes a little. Take them one after the other.', 'しるしが二つになる。ひとつずつ、順に考えればいい。', '往后看两样。一样推一把，挨个儿算。'],
  ['What you did not see also speaks. A dry rope is news too.', '見えなかったものも、ものを言う。縄が乾いているのも知らせだ。', '没看见的，也在说话。井绳没潮，也是消息。'],
  ['Summer: three rainy days in ten, not four. The same swallow means less. And from now on only the very same notch earns three beans.', '夏の雨は十日に三日。同じツバメでも、春より割り引け。それと、これからは同じ目でなけりゃ豆三つはやらん。', '夏天十天只下三天，同样的燕子就没春天那么准了。还有，从今天起挂在同一格才给三颗豆。'],
  ['Three omens, and they quarrel. Ask which one can tell rain from dry best.', '三つになると、けんかを始める。どれがいちばん雨と晴れを見分けるか、だ。', '三样会吵架。想想哪一样最分得清下和不下。'],
  ['The rains: six in ten before you even look. And the cat? Look at its two rows.', '梅雨だ。何も見なくても六割。ネコか？ 二つの列をよく見てみろ。', '梅雨天，不看就有六成。猫？你看看它那两行。'],
  ['Honestly: in real weather omens lean on each other. Here each one speaks for itself, so that you can learn.', '正直に言うと、ほんとうの空ではしるし同士がつながっている。ここでは別々だ。覚えやすいようにな。', '说老实话，真的天气里兆头会互相牵着。这里让它们各说各的，是为了你好学。'],
  ['Autumn. Four omens. Lucky is not the same as right, remember that when the harvest waits.', '秋だ。四つになる。当たったのと、正しいのは別だ。刈り入れの前には、とくにな。', '秋天了，四样。碰巧说中，不等于判断对，收稻子的时候尤其要记住。'],
  ['The whole village waits for one number tonight. Give them the honest one, not the loud one.', '村じゅうが数をひとつ待っている。大きい声の数でなく、正直な数をな。', '全村都在等你一个数。给老实的那个，别给响亮的那个。'],
  ['Winter. Now dare to say one in ten. And do not blush when that one comes.', '冬だ。思いきって一割と言ってみろ。その一割が来ても、赤くなるな。', '冬天了，该说一成就敢说一成。那一成真来了，也别脸红。'],
  ['Another round of the sky. Any of the twelve may turn up.', '空がまたひとまわり。十二のどれが来るかわからん。', '天又转了一圈，十二样里哪样都可能来。'],
];
/** Why a guess was far from his. */
export const SLIP: Record<string, T> = {
  base: ['You forgot the season. Start from {0} in ten, then look at the omens.', '季節を忘れている。まず{0}割から始めて、それからしるしだ。', '你忘了季节。先从{0}成算起，再看兆头。'],
  cat: ['You listened to the cat. Five and five: it tells nothing.', 'ネコを信じたな。五と五。何も言っていない。', '你信了猫。两行都是五，它什么也没说。'],
  missing: ['You left out what was not there. That speaks as well.', '見えなかったしるしを抜かしたな。それも、ものを言う。', '没看见的那几样你没算。它们也在说话。'],
  side: ['The omens lean the other way. Go through them once more, one by one.', 'しるしは反対を向いている。ひとつずつ、もう一度見てみろ。', '兆头指的是另一边。挨个儿再看一遍。'],
  sure: ['Louder than the omens. They are not that sure.', 'しるしより声が大きい。そこまで言ってはいない。', '你说得比兆头还满，它们可没这么肯定。'],
  shy: ['Bolder. The omens say it more clearly than you do.', 'もっと思いきれ。しるしは、もっとはっきり言っている。', '再大胆些，兆头说得比你明白。'],
};
/** When it was close. */
export const NEAR: T[] = [
  ['So would I.', 'わしもそうする。', '我也这么挂。'], ['You looked first and spoke later. Good.', '先に見て、あとで言った。いいぞ。', '先看，后说，好。'], ['Whatever comes now, the board was right.', 'このあと何が来ても、札は正しい。', '接下来下不下，牌子都挂得对。'],
  ['Hm. I have nothing to add.', 'ふむ。言うことはない。', '嗯，没什么要说的。'], ['The sky may do as it likes. You did your part.', '空は好きにすればいい。おまえの仕事はすんだ。', '天爱怎样怎样，你的活儿干完了。'], ['It took me ten years to hang it there.', 'わしは、そこにかけるまで十年かかった。', '我花了十年，才会挂在那儿。'],
];

export interface Folk {
  name: T; ask: T[];
  /** What they do with the number: when it is over their line, and when not. */
  yes: T; no: T;
  /** The next day: rain and plans changed, rain and not changed, rain and either; the same for a dry day. */
  rain: [T, T, T]; dry: [T, T, T];
}
export const FOLK: Folk[] = [
  { name: ['Gui, with the cloth', '布の桂ばあ', '晒布的阿桂婆'],
    ask: [['Just tell me yes or no. No? Then a number.', '降るか降らないか。だめ？ じゃあ、何割だい。', '就说下不下。不肯？那说个数。'], ['And tomorrow? My line is full.', '明日はどうだい。竿がいっぱいなんだよ。', '明天呢？我一绳子的布呢。'], ['Well, how brave may my cloth be?', 'さて、うちの布はどれくらい勇気を出せばいい？', '说吧，我的布能有多大胆？']],
    yes: ['takes the cloth in.', '布を取りこむ。', '把布收进屋。'], no: ['leaves it out. "My sheets are braver than I am."', '出したまま。「布は私より勇気があるよ」', '不收。“我的布比我胆大。”'],
    rain: [['We ate between the linens, indoors. Lovely.', '家の中、布の間でごはん。よかったよ。', '一家人在屋里的布中间吃饭，挺美。'], ['Washed twice. It has never been so clean.', '二度洗いになったね。こんなに白いのは初めて。', '等于洗了两遍，从没这么干净过。'], ['The children played ships under the wet sheets.', 'ぬれた布の下で、子どもたちが船ごっこ。', '孩子们在湿布底下玩开船。']],
    dry: [['Dry outside, damp inside. The cloth laughed at me.', '外はからり、中はしっとり。布に笑われた。', '外头干爽，屋里潮，布都笑我。'], ['It smells of sun. Put your nose here.', 'お日さまの匂い。ほら、かいでごらん。', '一股太阳味，你来闻闻。'], ['A sparrow sat on the line all morning.', '朝じゅう、スズメが竿にとまっていたよ。', '一只麻雀在绳上蹲了一早上。']] },
  { name: ['Tang, the bride', '花嫁の小棠', '新娘小棠'],
    ask: [['Tables in the garden, or in the house?', 'お祝いの席は庭？ それとも家の中？', '酒席摆院里，还是摆屋里？'], ['Two aunts, two opinions. What is yours?', 'おばさん二人が言い合いなの。あなたは？', '两个姨说得不一样，你说呢？'], ['Say something small. Please.', '小さい数でお願いします。', '说个小点儿的数嘛。']],
    yes: ['moves the tables into the house.', '席を家の中へうつす。', '把桌子搬进屋里。'], no: ['sets the tables under the trees.', '木の下に席をならべる。', '把桌子摆到树底下。'],
    rain: [['Forty people in two rooms. Nobody wanted to go.', '二部屋に四十人。だれも帰りたがらない。', '两间屋挤了四十个人，谁都不肯走。'], ['Everybody under one table cloth, running. The best dance of all.', 'みんなでテーブルかけをかぶって走った。いちばんの踊り。', '大伙儿顶着一块桌布跑，比跳舞还热闹。'], ['Grandmother says rain on a wedding brings luck. She says it about everything.', 'おばあちゃんが「雨の祝いは縁起がいい」って。何でもそう言うの。', '奶奶说下雨天办喜事有福气。她什么天都这么说。']],
    dry: [['Dry, and we sat inside. Then we carried it all out again.', '晴れたのに家の中。あとで全部、外へ運んだ。', '没下，又把桌子一张张搬了出去。'], ['Lanterns in the pear tree until midnight.', 'ナシの木に、夜中まで灯籠。', '梨树上的灯笼亮到半夜。'], ['The band was late, the frogs were not.', '楽隊は遅れて、カエルは時間どおり。', '吹鼓手迟到了，青蛙没有。']] },
  { name: ['The harvesters', '稲刈りの一家', '割稻的一家'],
    ask: [['The rice is ripe. Tonight, or tomorrow?', '稲は実った。今夜刈るか、明日か。', '稻子熟了，今晚割还是明天割？'], ['Seven sickles are waiting for one number.', '鎌が七本、数をひとつ待ってる。', '七把镰刀，就等你一个数。'], ['We can work all night, if we must.', 'いるなら夜通しでも刈る。', '要是非得赶，通宵也行。']],
    yes: ['cuts the rice tonight, by lantern.', '今夜のうちに、灯りで刈る。', '点上灯，今晚就抢收。'], no: ['goes to bed, sickles at the door.', '鎌を戸口に置いて寝る。', '镰刀靠在门边，先睡。'],
    rain: [['All in the barn. We slept on it, in our boots.', '全部納屋に入った。長靴のまま稲の上で寝た。', '全进了仓，我们穿着靴子就睡在稻子上。'], ['Wet rice. We dried it in the school, bench by bench.', '稲がぬれて、学校の机に広げて干した。', '稻子湿了，借学校的长凳摊开来晾。'], ['Rice soup for the whole street.', '通りのみんなに、おかゆ。', '给整条街煮了粥。']],
    dry: [['Tired and dry. The youngest fell asleep standing.', 'くたびれて、晴れた。末っ子は立ったまま寝た。', '累坏了，天倒没下。最小的那个站着睡着了。'], ['Cut in the sun, with a song.', 'お日さまの下で、歌いながら刈った。', '大太阳底下，唱着歌割完的。'], ['A heron walked behind us all day.', '一日じゅう、サギがうしろを歩いてきた。', '一只白鹭跟在后头走了一天。']] },
  { name: ['Doudou, the cowherd', '牛飼いの豆豆', '放牛的豆豆'],
    ask: [['How many is seven tenths of a cow?', '牛の七割って、どこまで？', '七成头牛是到哪儿？'], ['The cat washed! Rain! Or not?', 'ネコが顔を洗った！ 雨だ！ ちがう？', '猫洗脸了！要下雨！不是吗？'], ['The far meadow has the good grass.', '遠い原っぱのほうが、草がおいしいんだ。', '远处那片草地的草才好呢。']],
    yes: ['takes the cows to the near meadow.', '近い原っぱにする。', '赶牛去近处。'], no: ['walks to the far meadow.', '遠い原っぱへ行く。', '赶牛去远处那片草地。'],
    rain: [['Home in ten minutes. The cows were faster than me.', '十分で帰れた。牛のほうが速かった。', '十分钟就到家，牛跑得比我快。'], ['We all stood under one tree. Cows are warm.', 'みんなで一本の木の下。牛って、あったかい。', '大家挤在一棵树下，牛可暖和了。'], ['The cat washes every day. I counted.', 'ネコ、毎日洗ってた。数えたんだ。', '猫原来天天都洗，我数过了。']],
    dry: [['The near grass is boring. The cows said so.', '近い草はつまんないって、牛が言ってた。', '近处的草没意思，牛说的。'], ['I saw the sea from up there! A bit of it.', '上から海が見えた！ ちょっとだけ。', '从上头看见海了！就一点点。'], ['One cow has a spot like your board.', 'きみの札みたいな模様の牛がいるよ。', '有头牛身上的花斑，跟你的牌子一个样。']] },
  { name: ['He, the ferryman', '渡し守の何さん', '摆渡的老何'],
    ask: [['A ferryman stops at eight. Not at seven.', '船を止めるのは八割から。七割じゃ止めん。', '摆渡的，八成才停船，七成不停。'], ['The river asks, not me.', '聞いてるのは川だ。おれじゃない。', '是河在问，不是我。'], ['Twelve people want to go to the market.', '市へ行くのが十二人いる。', '有十二个人要去赶集。']],
    yes: ['ties up the ferry.', '船をつなぐ。', '把船拴上。'], no: ['will cross as always.', 'いつもどおり渡す。', '照常摆渡。'],
    rain: [['Tied up. I mended the net and drank tea.', '船は休み。網を直して、お茶を飲んだ。', '船拴着，我补网，喝茶。'], ['Rowed with an umbrella in my teeth.', '傘をくわえて漕いだ。', '嘴里叼着伞划过去的。'], ['The river rose a hand. It says good evening.', '川が手のひとつぶん上がった。こんばんはって。', '河水涨了一掌高，跟你问好呢。']],
    dry: [['Sun on the water and nobody on it. Well.', '水は光って、だれも乗っていない。まあ、いいさ。', '水面亮堂堂，一个人也没有。罢了。'], ['Twelve across, and thirteen back. Someone found a goose.', '行きは十二人、帰りは十三。だれかがガチョウを連れてきた。', '去时十二个，回来十三个，有人捡了只鹅。'], ['A fish jumped in and paid its fare.', '魚が飛びこんできた。船賃だとさ。', '一条鱼跳进船里，算它付了船钱。']] },
  { name: ['Zhe, the student', '学生の阿哲', '学生阿哲'],
    ask: [['Is there a formula for this?', 'これ、公式はありますか。', '这个有公式吗？'], ['Books are heavy. An umbrella as well.', '本が重いんです。傘も重い。', '书重，伞也重。'], ['Over a half or under? That is all I need.', '半分より上か下か、それだけ教えてください。', '过不过一半？我就要知道这个。']],
    yes: ['takes an umbrella.', '傘を持っていく。', '带上伞。'], no: ['leaves the umbrella at home.', '傘は置いていく。', '不带伞。'],
    rain: [['Walked home with three people under my umbrella.', 'ぼくの傘に三人入って帰りました。', '一把伞底下走了三个人。'], ['Ran. The homework is a watercolour now.', '走りました。宿題は水彩画になりました。', '跑回来的，作业成水彩画了。'], ['The teacher drew the clouds on the board.', '先生が黒板に雲を描きました。', '老师在黑板上画了云。']],
    dry: [['Carried it for nothing. It made a good sword.', 'むだな傘でした。でも、いい刀になりました。', '白带了，不过当剑使挺好。'], ['Hands free, two rice cakes.', '両手があいて、おもちが二つ。', '两手空着，正好拿两块糕。'], ['I worked it out as well. I got a different number.', 'ぼくも計算しました。ちがう数になりました。', '我也算了一遍，跟你的不一样。']] },
  { name: ['The roofer', '屋根屋さん', '屋顶匠'],
    ask: [['Shall I go up tomorrow?', '明日、屋根に上がれるかい。', '明天上不上屋顶？'], ['Wet tiles are soap.', 'ぬれた瓦は、石けんだ。', '湿瓦片跟肥皂一样滑。'], ['Your roof is next, by the way.', 'つぎは、あんたの家の屋根だよ。', '对了，下一家就修你的。']],
    yes: ['stays on the ground.', '屋根には上がらない。', '不上屋顶。'], no: ['puts up the ladder.', 'はしごをかける。', '架好梯子。'],
    rain: [['On the ground, listening for leaks. Found three.', '下で雨もりを聞いてた。三つ見つけた。', '在屋里听哪儿漏，听出三处。'], ['Sat under my own tarpaulin and ate lunch at ten.', '自分の布の下で、十時に弁当を食べた。', '躲在自己的油布底下，十点就把饭吃了。'], ['Rain is the only one who checks my work.', 'おれの仕事を調べるのは、雨だけさ。', '会来验我活儿的，只有雨。']],
    dry: [['Sharpened every tool. Twice.', '道具をぜんぶ研いだ。二回な。', '把家伙全磨了，磨了两遍。'], ['From up there your board looks like a biscuit.', '上から見ると、あんたの札はビスケットだな。', '从上头看，你那块牌子像块饼干。'], ['A stork wants the chimney. We are talking.', 'コウノトリが煙突をほしがってる。相談中だ。', '有只鹳看上了烟囱，我们正商量。']] },
  { name: ['The carpenter', '大工さん', '谁也不信的木匠'],
    ask: [['I believe nobody. Say your number anyway.', 'だれも信じない。まあ、数は聞いておく。', '我谁也不信。数你说你的。'], ['My knee says something else.', 'おれの膝は、ちがうことを言ってる。', '我的膝盖可不这么说。'], ['Your board hangs crooked.', 'その札、曲がってるぞ。', '你那牌子挂歪了。']],
    yes: ['does what he always does.', 'いつもどおりにする。', '该干嘛还干嘛。'], no: ['does what he always does.', 'いつもどおりにする。', '该干嘛还干嘛。'],
    rain: [['I knew it. I always know it afterwards.', '知ってた。あとからなら、いつも知ってる。', '我早知道。事后我总是早知道。'], ['Wood swells. The drawer is shut until Sunday.', '木がふくらんだ。引き出しは日曜まで開かん。', '木头胀了，抽屉礼拜天才拉得开。'], ['My knee said dry. The knee is fired.', '膝は晴れと言った。膝はくびだ。', '膝盖说不下。这膝盖我不要了。']],
    dry: [['You see. Nothing. Well, you said that too.', 'ほら、降らん。まあ、おまえもそう言ったか。', '瞧，没下。嗯，你好像也说过。'], ['Good glue weather. I made you a peg. Do not thank me.', '膠がよくつく日だ。札かけを作った。礼はいらん。', '粘胶的好天气，给你做了个钩子，别谢。'], ['I will come again tomorrow. Not because I believe you.', '明日も来る。信じてるからじゃないぞ。', '明天我还来，可不是信你。']] },
];

export const VILLAGE: T[] = [['Reed Bend', '葦の曲がり', '芦苇湾'], ['Three Kilns', '三つ窯', '三窑村'], ['Goosefoot', 'ガチョウ坂', '鹅掌坡'], ['Upper Salt', '上塩', '上盐村'], ['Lantern Ford', '灯りの渡し', '灯笼渡'], ['Plum Stairs', '梅の石段', '梅子阶'], ['Back Hill', 'うしろ山', '后山坳'], ['Quiet Dam', '静かな堰', '静水坝']];
