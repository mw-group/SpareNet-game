// Every text of the Hearsay Atlas, each language written by itself.

import type { Mark, Rel, Thing, Who } from './rules';
import type { Lang } from './stage';

export interface Line { en: string; ja: string; zh: string }
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });
export const say = (a: Line, lang: Lang, n: string | number = '', m: string | number = ''): string => a[lang].replace('{n}', String(n)).replace('{m}', String(m));

export const WORDS = {
  title: l('The Hearsay Atlas', 'うわさの地図帳', '道听途说地图册'), sub: l('Everyone here remembers where things are.\nSome of them are wrong.', '島の人はみんな、場所を知っているという。\n何人かは、思いちがい。', '岛上的人都说自己记得，\n其中有几个记错了。'),
  start: l('Open the atlas', '地図帳をひらく', '翻开地图册'), on: l('Back to the isle', '島へもどる', '回到岛上'), atlas: l('The atlas', '地図帳', '地图册'), basket: l('Sewing box', '針箱', '针线盒'), second: l('Second book', '二冊め', '第二册'), first: l('First book', '一冊め', '第一册'),
  skip: l('Hear them all at once', 'いちどに聞く', '一起听完'),
  setOut: l('Set out', '出かける', '出门'), home: l('Back to the pier', '桟橋へもどる', '回码头'), compare: l('What clashes', '食いちがい', '对不上的'), all: l('All of it', 'ぜんぶ', '全部'), day: l('Day {n}', '{n}日め', '第 {n} 天'), clear: l('Take all off', 'はずす', '全拿下来'),
  wrong0: l('Everybody here remembers it right.', 'ここの人は、みんな正しい。', '这里的人都没记错。'), wrong1: l('One of these {n} has it wrong.', 'この{n}人のうち、ひとりが思いちがい。', '这 {n} 个人里，有一个记错了。'), wrong2: l('Two of these {n} have it wrong.', 'この{n}人のうち、ふたりが思いちがい。', '这 {n} 个人里，有两个记错了。'), wrong3: l('Three of these {n} have it wrong.', 'この{n}人のうち、三人が思いちがい。', '这 {n} 个人里，有三个记错了。'),
  clashes: l('Clashing: {n} of {m}', '食いちがい {n}／{m}人', '对不上 {n} / {m} 人'), could: l('This could be it.', 'これかもしれない。', '说不定就是这样。'),
  hintLay: l('Put the patch where they say it is.', '言われたところに、布を置く。', '照他们说的，把布片放上去。'), hintSet: l('Now walk there and see.', '歩いて、たしかめよう。', '走过去看看。'), hintWalk: l('Drag from the pier, or tap a place.', '桟橋から指でなぞる。場所を押してもいい。', '从码头拖着走，或者点一个地方。'), hintFog: l('Something’s there. Lay a patch on it and come back.', '何かある。布を置いて、また来よう。', '那儿有个东西。放块布片，再来看。'), hintDoubt: l('Tap a face to doubt them. Guess before you set out.', '顔を押すと、あやしい印。出かける前に当てよう。', '点一下头像，记上“我不信”。出门前猜中才算。'), hintDue: l('“Due” means in one straight line.', '「真北」「真東」は、まっすぐ一列。', '“正北”“正东”，要在一条直线上。'), hintCrack: l('Torn thread: this doesn’t fit your patches. It isn’t proof.', 'ほつれは、いまの置きかたと合わないしるし。まちがいとは限らない。', '线断开，是和现在的摆法对不上，不一定就是他错。'), hintStart: l('With the boat, start from any water.', '小舟なら、どの水辺からでも。', '有小船，哪片水边都能出发。'), hintAsk: l('Whom do you ask again?', 'だれに、もう一度きく？', '再问谁一次？'), hintSide: l('Tap a patch to see who speaks of it.', '布を押すと、その話だけ出る。', '点一块布片，只看提到它的话。'),
  dark: l('It’s getting dark. You go back.', '日が暮れた。桟橋へもどる。', '天黑了，回码头。'), sure: l('This much I’m sure of.', 'ここだけは、まちがいない。', '这一句，我敢保证。'),
  drawn: l('Drawn in {n} days', '{n}日で描けた', '{n} 天画完'), drawn1: l('Drawn in one day', '一日で描けた', '一天画完'), took: l('Red thread, {n} spools', '赤い糸 {n}巻', '红线 {n} 卷'), quick: l('In {n} days or fewer', '{n}日いないに', '{n} 天以内'), guess: l('You knew who it was', 'だれの思いちがいか、当てた', '猜中是谁记错'), whole: l('The isle is drawn', '島が描けた', '画完这座岛'),
  next: l('Turn the page', '頁をめくる', '翻页'), toAtlas: l('To the atlas', '地図帳へ', '看地图册'), back: l('Back', 'もどる', '返回'), rest: l('Needle down', '針を置く', '放下针'), resume: l('Go on', 'つづける', '接着画'), leave: l('Close the atlas', '地図帳を閉じる', '合上地图册'), kept: l('Every stitch stays where it is.', '縫ったところは、そのまま残る。', '缝好的都还在。'), again: l('Draw it anew', 'はじめから描く', '重新画'),
  take: l('What comes along?', '何を持っていく？', '带哪样去？'), none: l('Nothing', '持たない', '不带'), take2: l('Two pockets: choose two.', 'ポケットふたつ。二つまで。', '两个口袋，可以带两样。'), go: l('Go ashore', '上陸する', '上岸'), buy: l('{n} spools', '{n}巻', '{n} 卷'), owned: l('Yours', '持っている', '有了'), few: l('Each isle you draw brings red thread.', '島をひとつ描くと、赤い糸がもらえる。', '每画完一座岛，就得几卷红线。'), frill: l('A new border for the pages', '頁のふちかざり', '页边花样'),
  shut2: l('Opens after six isles', '六つ描くと、ひらく', '画完六座就能翻开'), page: l('Page {n}', '{n}頁', '第 {n} 页'), middle: l('Where the master never went', '師匠が行かなかった島', '师父没去过的岛'), more: l('Yet another isle, no. {n}', 'まだある島 その{n}', '还有一座，第 {n} 座'), sewing: l('Looking for the next isle…', 'つぎの島をさがしている…', '正在找下一座岛……'), name: l('What will you call it?', '名前をつけよう', '给它起个名字'), scraps: l('Every page you draw uncovers a piece.', '頁をひとつ描くと、布が一枚はがれる。', '画完一页，就揭开一块。'),
  end1: l('“All of it hearsay,” the master wrote on the first page.\nNow it isn’t.', '最初の頁に、師匠は「ぜんぶ聞いた話」と書いた。\nもう、そうではない。', '师父在第一页写过：都是听说的。\n现在不是了。'), margin: l('In the margin: ', '余白に：', '页边写着：'),
} satisfies Record<string, Line>;
export type Word = keyof typeof WORDS;

export const MARK: Record<Mark, Line> = {
  pier: l('pier', '桟橋', '码头'), ferry: l('ferry', '渡し舟', '渡船'), mill: l('mill', '粉ひき小屋', '磨坊'), orchard: l('orchard', '果樹園', '果园'), well: l('well', '井戸', '水井'), kiln: l('charcoal kiln', '炭焼き窯', '炭窑'),
  bridge: l('old bridge', '古い橋', '旧桥'), light: l('lighthouse', '灯台', '灯塔'), bell: l('bell tower', '鐘つき堂', '钟楼'), inn: l('inn', '宿', '驿站'), tea: l('tea stall', '茶店', '茶棚'), statue: l('stone figure', '石像', '石像'),
};
/** Between the two marks, and after them. */
export const REL: Record<Rel, [Line, Line]> = {
  e: [l('is east of', 'は', '在'), l('', 'の東', '东边')], w: [l('is west of', 'は', '在'), l('', 'の西', '西边')], s: [l('is south of', 'は', '在'), l('', 'の南', '南边')], n: [l('is north of', 'は', '在'), l('', 'の北', '北边')],
  N: [l('is due north of', 'は', '在'), l('', 'の真北', '正北')], E: [l('is due east of', 'は', '在'), l('', 'の真東', '正东')], 1: [l('is next to', 'は', '挨着'), l('', 'のとなり', '')], 2: [l('is 2 steps from', 'は', '离'), l('', 'から2歩', '两步')], 3: [l('is 3 steps from', 'は', '离'), l('', 'から3歩', '三步')], 4: [l('is 4 steps from', 'は', '离'), l('', 'から4歩', '四步')],
};
export function sentence(a: Mark, rel: Rel, b: Mark, lang: Lang): string {
  const x = MARK[a][lang], y = MARK[b][lang], [m, z] = REL[rel];
  return lang === 'en' ? `The ${x} ${m.en} the ${y}.` : lang === 'ja' ? `${x}${m.ja}${y}${z.ja}。` : `${x}${m.zh}${y}${z.zh}。`;
}
/** Where a mark can stand. */
export const GROUNDS: Record<string, Line> = { p: l('plain', '平地', '平地'), h: l('hills', '丘', '坡'), r: l('river', '川', '河'), w: l('woods', '林', '林子'), s: l('sea', '海', '海') };
export const ONLY = l('{n}: only on {m}', '{n}：{m}にしかない', '{n}：只在{m}');

export const PEOPLE: Record<Who, { name: Line; hello: Line[]; oh: Line }> = {
  boatman: { name: l('the ferryman', '船頭', '船老大'), hello: [l('Forty years on this water. Everybody knows this.', 'この海で四十年だ。だれでも知ってる。', '我在这片海上四十年，谁不知道。'), l('Write it down. You won’t hear it better.', '書いときな。これより確かな話はない。', '记下来，没有比我更准的。')], oh: l('East, west, it’s a round world.', '東も西も、地球は丸い。', '东边西边，反正地是圆的。') },
  tea: { name: l('the tea seller', '茶売り', '卖茶的'), hello: [l('Sit down first. Then I’ll tell you.', 'まあ座って。それから話すよ。', '先坐下，再跟你说。'), l('I carry the kettle past there every day.', '毎日、やかんを提げて通るもの。', '我天天提着壶从那儿过。')], oh: l('Ah, there it was. The tea was too hot that day.', 'ああ、そこかい。あの日はお茶が熱すぎた。', '啊，在那边啊。那天茶太烫了。') },
  shepherd: { name: l('the shepherd', '羊飼い', '放羊的'), hello: [l('The sheep know the way. I follow.', '道は羊が知ってる。わたしは後ろ。', '羊认得路，我跟着走。'), l('Seen from up the hill, it’s like this.', '丘の上から見ると、こうだよ。', '从坡上看下去，是这样的。')], oh: l('One of the sheep must have turned me round.', '羊が一匹、逆を向いてたんだな。', '准是有只羊站反了。') },
  post: { name: l('the postwoman', '郵便屋', '邮差'), hello: [l('Three letters a day, always the same round.', '一日三通、いつも同じ道。', '一天三封信，总走那条路。'), l('I only say what I’ve walked.', '歩いたことだけ言います。', '我只说我走过的。')], oh: l('So that’s why they never answer.', 'どうりで返事が来ないわけだ。', '怪不得他们从来不回信。') },
  mender: { name: l('the bridge mender', '橋なおし', '修桥的'), hello: [l('I measured it. With this very stick.', '測ったんだよ。この棒でね。', '我量过，就用这根棍子。'), l('Water tells you where things are.', '水を見れば、場所はわかる。', '看水就知道东西在哪儿。')], oh: l('The stick was the wrong way up.', '棒が、さかさまだった。', '棍子拿倒了。') },
  school: { name: l('the schoolboy', '小学生', '小学生'), hello: [l('They’re steps. My steps.', '歩数はね、ぼくの歩数だよ。', '说几步，都是我的步子。'), l('I counted twice and got the same.', '二回かぞえて、おなじだった。', '我数了两遍，一样的。')], oh: l('Then my legs have grown.', 'じゃあ、足がのびたんだ。', '那就是我的腿长长了。') },
  keeper: { name: l('the lamp keeper', '灯台守', '守灯的'), hello: [l('At night I see all of it.', '夜は、ぜんぶ見えるんです。', '夜里，我全都看得见。'), l('It’s quiet up there. One remembers.', '上は静かでね。よく覚えてる。', '上面安静，记得牢。')], oh: l('It looked different in the dark.', '暗いと、ちがって見えてね。', '天黑，看着不一样。') },
  watch: { name: l('the night watch', '夜回り', '打更的'), hello: [l('Twice round the isle, every night.', '毎晩、島をふたまわり。', '每天夜里，绕岛两圈。'), l('I could walk it asleep. I sometimes do.', '寝ながらでも歩ける。たまに寝てる。', '闭着眼都能走，有时候真闭着。')], oh: l('I may have been asleep for that bit.', 'そこは、寝てたかもしれん。', '走到那段，我大概睡着了。') },
  master: { name: l('your old master', '師匠', '师父'), hello: [l('The tea stall is east of the pier. I had tea there.', '茶店は桟橋の東だ。そこで飲んだ。', '茶棚在码头东边，我在那儿喝过茶。')], oh: l('Leave my mistake in the margin. It was a good day.', 'まちがいは余白に残しておけ。いい日だったんだ。', '把我记错的写在页边吧，那天挺好的。') },
};
export const ISLE: { name: Line; way?: Line; margin: Line }[] = [
  { name: l('Three Stakes', '三本杭', '三棵桩'), margin: l('Bridge moved overnight. Two people saw it.', '橋が夜のうちに動いた。見た人がふたり。', '桥一夜之间挪了地方，有两个人看见。') }, { name: l('Little Crossing', '小さな渡し', '小渡'), margin: l('The mill grinds only fog here.', 'ここの臼は、霧しかひかない。', '这里的磨，只磨雾。') },
  { name: l('The Wrong Way Round', 'あべこべ', '说反了'), margin: l('The boy’s left is the ferryman’s right.', '子どもの左は、船頭の右。', '小孩的左边，是船老大的右边。') }, { name: l('Stone Figure Isle', '石像の島', '石像岛'), margin: l('It turns its head when you count it.', '数えると、顔をそむける。', '你一数，它就转过头去。') },
  { name: l('Ripe Plums', '実のなるころ', '果子熟了'), margin: l('Orchard: sour. Also said to be a wood.', '果樹園、すっぱい。林だという人もいる。', '果园，酸的。也有人说那是林子。') }, { name: l('The South Bank', '南の岸', '南岸'), margin: l('Everyone points with the hand that holds the cup.', 'みな、湯のみを持った手で指す。', '人人都用端着茶杯的那只手指路。') },
  { name: l('Fog Creek', '霧の浦', '雾浦'), way: l('We don’t say which way, in this fog. Only how far.', 'この霧だ、向きは言わないよ。遠さだけ。', '雾这么大，不说方向，只说远近。'), margin: l('Heard a well. Did not see it.', '井戸の音だけ、聞いた。', '听见了井，没看见井。') }, { name: l('Midriver', '川のまんなか', '河心'), way: l('You’re in the middle. It goes off on all sides.', 'ここは真ん中。どっちへも道がある。', '你站在正中间，四面都有路。'), margin: l('Slept on the pier. It slept too.', '桟橋で寝た。桟橋も寝ていた。', '在码头睡了一夜，码头也睡了。') },
  { name: l('The Same Story', '口うら', '对过口供'), way: l('Ask anybody. They’ll tell you the same.', 'だれにきいても、おなじ話さ。', '你问谁都一样，说法都相同。'), margin: l('Two agreed. That ought to have warned me.', 'ふたりの話が合った。そこで疑うべきだった。', '有两个人说得一样，我那时就该起疑。') }, { name: l('Nobody Counts', '数えない島', '不数步子'), way: l('Nobody counts steps here. Life’s too short.', 'ここじゃ歩数は数えない。日が暮れる。', '我们这儿没人数步子。'), margin: l('Asked how far. They laughed.', '遠さをきいたら、笑われた。', '问了句有多远，他们笑了半天。') },
  { name: l('Every Doorstep', 'それぞれの戸口', '各家门口'), way: l('I only know my own doorstep. Ask next door.', 'うちの前しか知らないよ。おとなりにきいて。', '我只说自己家门口的，别家你问别家。'), margin: l('Eight doors, eight middles of the world.', '戸が八つ、世界の真ん中も八つ。', '八扇门，八个世界正中央。') }, { name: l('They All Saw It', 'みんな見たという', '都说见过'), margin: l('Tea stall, east of the pier. I was there. I think.', '茶店、桟橋の東。行った。たぶん。', '茶棚，码头东边。我去过，大概。') },
];
/** What the ways of talking are called in the second book. */
export const WAYS: Line[] = [l('Only how far', '遠さだけ', '只说远近'), l('From the middle', 'まんなかから', '码头在中间'), l('The same story', '口うら', '对过口供'), l('Only which way', '向きだけ', '只说方向'), l('Own doorstep', '戸口だけ', '各说各家')];
/** Out of these the names of nameless isles are put together. */
export const NAMES: [Line[], Line[]] = [
  [l('Left Shoe', '片方のくつ', '一只鞋'), l('Cold Soup', 'さめた汁', '凉了的汤'), l('Two Umbrellas', '二本の傘', '两把伞'), l('Late Bell', '遅れた鐘', '晚钟'), l('Seven Gulls', '七羽のかもめ', '七只鸥'), l('Salt', '塩', '盐'), l('Borrowed Ladder', '借りたはしご', '借来的梯子'), l('Half a Moon', '半月', '半个月亮'), l('Buttons', 'ボタン', '扣子'), l('Slow Letter', '遅い手紙', '慢信')],
  [l('Isle', '島', '岛'), l('Rock', '岩', '礁'), l('Shore', '浜', '滩'), l('Landing', '渡し場', '渡口')],
];
export const ITEM: Record<Thing, { name: Line; text: Line }> = {
  snack: { name: l('A paper bag of buns', '蒸しパンの紙袋', '一袋点心'), text: l('Once on each isle, ask somebody again. One sentence is surely true.', '島ごとに一度、だれかにきき直せる。確かなひとことがわかる。', '每座岛可以再问一个人，他会指出保证没错的一句。') }, shoes: { name: l('Thick soles', '厚底の靴', '厚底鞋'), text: l('Twelve steps a day.', '一日に十二歩。', '每天能走十二步。') },
  glass: { name: l('Spyglass', '遠めがね', '望远镜'), text: l('On a hill you also see the four places around you.', '丘の上では、まわり四つも見える。', '站在坡上，上下左右四处也看得见。') }, pocket: { name: l('A second pocket', 'もうひとつのポケット', '第二个口袋'), text: l('Take two things along.', '二つ持っていける。', '一次带两样。') },
  dyes: { name: l('Dyes', '染め粉', '染料'), text: l('Four colours of cloth for your maps.', '地図の布を、四色から選べる。', '地图的底布，有四种颜色可换。') }, boat: { name: l('Small boat', '小舟', '小船'), text: l('Water costs one step, and you may start from any water.', '水の上も一歩。どの水辺からでも出かけられる。', '水上一格只算一步，哪片水边都能出发。') },
};
