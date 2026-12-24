// Every word of the game: English, Japanese, Chinese, each written for itself.
export type Line = [string, string, string];

export const WORDS: Record<string, Line> = {
  title: ['Nine-Day\nKiln', '九日窯', '九天窑'],
  sub: ['The fire keeps going after you leave.\nIt always tells the truth.', '離れているあいだも、\n火は嘘をつかない。', '你走开了，火还在烧，\n而且从不骗人。'],
  go: ['To the kiln', '窯へ', '去窑场'],
  help: ['How to play', '遊び方', '怎么玩'],
  close: ['Close', 'とじる', '关上'],
  back: ['To the front page', '表紙へもどる', '回标题页'],
  menu: ['A short rest', 'ひと休み', '歇一下'],
  resume: ['Go on', 'つづける', '接着来'],
  // The yard
  seal: ['Seal the door', '窯をとじる', '封窑'],
  dayLeft: ['Give every day its fire', '九日ぶん、決めてから', '九天都要排好火'],
  noPots: ['Put a pot in first', 'まず、ひとつ入れて', '先摆一只坯'],
  open: ['Take the bricks down', '窯をひらく', '拆砖开窑'],
  swipe: ['Rub the bricks away, front to back', 'れんがをなでて外す。手前から奥へ', '用手指抹开砖，从前往后'],
  carry: ['Bring them out', '運び出す', '收货'],
  done: ['On to the next', 'つぎの窯へ', '接着排下一窑'],
  hotCool: ['Front is hot, back is cool', '手前は熱く、奥はぬるい', '前面热，后面凉'],
  firstPut: ['Tap a place to put a pot there', '場所をタップして、器を置く', '点一下格子，摆上坯'],
  firstDay: ['Tap an empty day to burn pine', '空いた日をタップして、松をくべる', '点一下空着的日子，添松柴'],
  shutNew: ['New: less air. It changes the colours', '新しい火。空気をしぼると、色が変わる', '多了一种火：闭风，颜色会变'],
  firstSeal: ['Ready. Seal the door.', 'これでよし。窯をとじよう。', '可以封窑了'],
  burning: ['Day {0} of 9. {1} to go.', '九日のうち{0}日目。あと{1}。', '第 {0} 天，还要{1}。'],
  ready: ["It's ready. It will wait.", '焼けました。待っています。', '烧好了，不急。'],
  away: ['Go if you like. The fire goes on without you.', '離れても、火は燃えつづけます。', '走开也行，火自己会烧。'],
  sec: ['{0} s', '{0}秒', ' {0} 秒'], min: ['{0} min', '{0}分', ' {0} 分钟'], hour: ['{0} h {1} min', '{0}時間{1}分', ' {0} 小时 {1} 分'],
  wood: ['Wood {0}', '薪代 {0}', '柴土 {0}'],
  firing: ['Firing {0}', '{0}窯め', '第 {0} 窑'],
  newSeen: ["You haven't seen this one before.", 'はじめて見る色です。', '这个颜色，你没见过。'],
  // Fires
  pine: ['Pine', '松の薪', '松柴'], hard: ['Hardwood', '堅い薪', '硬柴'], shut: ['Less air', '空気をしぼる', '闭风'], rest: ['Rest', '休む', '歇一天'],
  pineDo: ['Slow heat, much ash', 'ゆっくり熱く、灰が多い', '热得慢，灰多'], hardDo: ['Quick heat, little ash. Cracks pots on days 1 and 2', 'すぐ熱く、灰は少ない。はじめの二日は割れやすい', '热得快，灰少。头两天用，坯会裂'], shutDo: ['Close air. Counts from the fifth day on', '火がこもる。五日目から効く', '火变闷，第五天起才算'], restDo: ['It cools down', '冷める', '窑会凉下来'],
  // Glazes and shapes
  bare: ['Bare clay', '土のまま', '无釉'], woodG: ['Wood ash', '灰の釉', '草木灰釉'], ironG: ['Iron', '鉄の釉', '铁釉'], stoneG: ['Feldspar', '長石の釉', '长石釉'],
  cup: ['Cup', '湯のみ', '杯'], bowl: ['Bowl', '鉢', '碗'], vase: ['Vase', '花入れ', '瓶'], jar: ['Jar', '大つぼ', '罐'], gift: ["Mr Mo's pot", '墨さんの器', '墨先生的坯'],
  jarNo: ['A jar needs two levels.', '大つぼは二段ぶん要る。', '大罐要占上下两层。'],
  // A finished pot
  place: ['Row {0}, level {1}', '手前から{0}列、{1}段', '第 {0} 排，第 {1} 层'],
  hotter: ['{0} degrees more, and it is: {1}', 'あと{0}度高ければ「{1}」', '再高 {0} 度，就是{1}'], cooler: ['{0} degrees less, and it is: {1}', 'あと{0}度低ければ「{1}」', '再低 {0} 度，就是{1}'],
  ashier: ['A little more ash, and it is: {1}', '灰がもうすこしで「{1}」', '再多一点灰，就是{1}'], cleaner: ['A little less ash, and it is: {1}', '灰がすこし少なければ「{1}」', '少一点灰，就是{1}'],
  closer: ['A little closer air, and it is: {1}', 'もうすこし火をこもらせれば「{1}」', '再闷一点，就是{1}'], airier: ['A little more air, and it is: {1}', 'すこし空気があれば「{1}」', '再透点气，就是{1}'],
  sure: ['Well inside its colour.', 'しっかり、この色。', '稳稳的，就是这个颜色。'],
  measured: ['{0}°   ash {1}   close {2}', '{0}度　灰{1}　こもり{2}', '{0} 度　灰 {1}　闷 {2}'],
  crackWhy: ['Two quick days at the start were too much for the front.', 'はじめの二日が急すぎた。', '头两天火太急，前排受不了。'],
  // Settling
  account: ['What it brought', 'こんどの売り上げ', '这一窑卖了'],
  orderPaid: ['Order filled', '注文の品', '客人订的'], stallPaid: ['Sold at the stall', '店で売れた', '摊上卖的'], halfPaid: ['of these {0} at half price: too many alike', 'うち{0}つは半額。同じ色が多すぎた', '其中 {0} 件半价，同色太多'], freshPaid: ['New colours', '新しい色', '新颜色'],
  // Orders
  need: ['{0} still to come', 'あと{0}つ', '还差 {0} 件'],
  together: ['all from one firing', 'ひと窯でそろえて', '要同一窑的'],
  swapIt: ['Ask for another', 'ほかの注文にする', '换一张'],
  swapped: ['One change per firing', 'かえられるのは、ひと窯に一枚', '一窑只能换一张'],
  pays: ['Pays {0}', '代金 {0}', '给 {0} 文'],
  // Shop
  shop: ['For the kiln', '窯の道具', '添置'],
  buy: ['Take it', '買う', '买下'],
  then: ['Then: {0}', '次は {0}', '再往后：{0}'],
  soldOut: ['The kiln has everything it needs.', '窯には、もう何もかもある。', '这座窑什么都不缺了。'],
  // Trial kiln
  trial: ['The small kiln', '小さな窯', '小试窑'],
  trialSub: ['One pot, twenty-five seconds', 'ひとつだけ、二十五秒', '就烧一件，二十五秒'],
  trialHow: ['Uses the nine days you have set. Pick a glaze and a place.', '決めてある九日で焼く。釉と場所をえらんで。', '照你排的九天烧，选釉，再选放哪儿。'],
  again: ['Another one', 'もう一度', '再试一件'],
  trialGo: ['Fire it: {0}', '焼く（{0}）', '烧，{0} 文'],
  // Book
  book: ['The fire book', '火の帖', '火谱'],
  found: ['{0} of 17 colours', '17色のうち {0}色', '17 种颜色，见过 {0} 种'],
  firstOn: ['First seen in firing {0}', '{0}窯めではじめて', '第 {0} 窑第一次见到'],
  useIt: ['Set the kiln like that', 'このとおりに並べる', '照这一窑排'],
  unknown: ['Not seen yet', 'まだ見ていない色', '还没见过'],
  // Pupil
  pupil: ['The pupil remembers', '弟子がおぼえる', '学徒记着的方子'],
  keep: ['Remember this', 'おぼえて', '记下来'], load: ['Do that one', 'これで', '照这张'], emptySlot: ['nothing yet', 'まだ何もない', '还空着'],
  // The show
  show: ['The hundred-year show', '百年展', '百年展'],
  showSub: ['One firing says one thing.', 'ひと窯で、ひとつのことを言う。', '一窑说一件事。'],
  shown: ['Shown', '展示中', '已展出'],
  showNew: ['This firing goes into the show: {0}', 'この窯は百年展へ：{0}', '这一窑进了展室：{0}'],
  mark: ['Your mark', 'しるし', '你的印记'],
  moComes: ['Mr Mo has left a pot of his own. It can be fired once.', '墨さんが自分の器を置いていった。焼けるのは一度だけ。', '墨先生留下一只自己捏的坯，只能烧一次。'],
};
export const TONES: Record<string, Line> = {
  plain: ['Plain clay', '素焼き色', '素胎'], peach: ['Peach blush', '桃の色', '桃红'], bark: ['Pine bark', '松の皮', '松皮'], jade: ['Jade drops', '玉だれ', '玉滴'],
  milk: ['Milk ash', '乳の色', '乳灰'], honey: ['Honey', '蜜の色', '蜜黄'], green: ['Pale green', '青', '青'], water: ['Water blue', '水の青', '水青'],
  tea: ['Tea brown', '茶の色', '茶褐'], black: ['Lacquer black', '漆の黒', '漆黑'], oil: ['Oil stars', '油の星', '油星'], persimmon: ['Persimmon', '柿の赤', '柿红'], rust: ['Rust', '鉄さび', '铁锈'],
  shell: ['Powder shell', '粉のから', '粉壳'], blush: ['Scarlet rim', '緋のふち', '绯边'], snow: ['Snow', '雪の白', '雪白'], mist: ['Violet mist', '紫の霧', '紫雾'],
  raw: ['Not hot enough', '火が足りない', '火没到'], slump: ['Too hot, sat down', '熱すぎた', '太热，塌了'], nameless: ['No name yet', '名のない色', '无名色'], crack: ['Cracked', '割れた', '裂了'],
};
/** For a colour nobody has seen yet: the one thing to try. */
export const TRY: Record<string, Line> = {
  plain: ['Bare clay, with hardly any ash about', '土のまま、灰をほとんどかけずに', '不上釉，灰少少的'], peach: ['Bare clay, and a little ash', '土のまま、灰をすこし', '不上釉，沾一点灰'], bark: ['Bare clay near the front, more pine', '土のまま、手前で、松を多めに', '不上釉，放前面，多烧松柴'], jade: ['Bare clay, very hot, and ash until it runs', '土のまま、うんと熱く、灰がとけて流れるまで', '不上釉，很热，灰多到流下来'],
  milk: ['Wood ash, only just hot enough', '灰の釉、火はぎりぎりで', '草木灰釉，刚刚够热'], honey: ['Wood ash with plenty of air', '灰の釉、空気をたっぷり', '草木灰釉，透着气烧'], green: ['Wood ash, less air in the last days, not too hot', '灰の釉、終わりの日に空気をしぼる。熱すぎずに', '草木灰釉，最后几天闷一闷，别太热'], water: ['Wood ash, less air, and hotter still', '灰の釉、空気をしぼって、もっと熱く', '草木灰釉，闷着，再热一点'],
  tea: ['Iron, in a cool place', '鉄の釉、ぬるい場所で', '铁釉，放在凉的地方'], black: ['Iron, hot enough', '鉄の釉、しっかり熱く', '铁釉，烧够热'], oil: ['Iron, fairly hot, and two close days or more', '鉄の釉、かなり熱く、二日よりこもらせて', '铁釉，挺热，再闷两天以上'], persimmon: ['Iron, hotter than black, with air', '鉄の釉、黒よりも熱く、空気を入れて', '铁釉，比漆黑还热，透着气'], rust: ['Iron, very hot, and close', '鉄の釉、うんと熱く、こもらせて', '铁釉，很热，还闷着'],
  shell: ['Feldspar, only just hot enough', '長石の釉、火はぎりぎりで', '长石釉，刚刚够热'], blush: ['Feldspar, cool, clean and airy', '長石の釉、ぬるめに、灰も少なく、空気を入れて', '长石釉，凉一些，灰少，透着气'], snow: ['Feldspar, hot', '長石の釉、熱く', '长石釉，热一些'], mist: ['Feldspar, hot, and as close as it will go', '長石の釉、熱く、できるだけこもらせて', '长石釉，热，再闷到底'],
};
export const WARE: Record<string, [Line, Line]> = {
  wood: [['Wood-ash glaze', '灰の釉', '草木灰釉'], ['Four new colours. Less air turns yellow into green.', '新しい四色。空気をしぼると、黄が青になる。', '多四种颜色。闷一闷，黄的会变青。']], row4: [['A fourth row', '四列め', '第四排'], ['Two more places, cool ones', '場所がふたつふえる。ぬるいところ', '多两格，是凉的']],
  iron: [['Iron glaze', '鉄の釉', '铁釉'], ['Five colours, and a few degrees decide between them', '五色。わずかな熱さで色が変わる', '五种颜色，差几度就是另一种']], cones: [['Test cones', 'ためし錐', '测火片'], ['Shows the true heat, ash and air of every pot', '器ごとの熱さ、灰、こもりが見える', '看得见每一件的温度、灰和闷']],
  loft: [['A loft', '三段め', '高架'], ['A third level, hotter and cleaner. Vases can be fired.', '三段めは熱くて灰が少ない。花入れも焼ける', '第三层更热，灰更少，还能烧瓶']], stone: [['Feldspar glaze', '長石の釉', '长石釉'], ['Four colours, snow and violet among them', '雪の白から紫の霧まで四色', '四种颜色，从雪白到紫雾']],
  brick: [['Thick bricks', '厚いれんが', '厚砖'], ['The whole kiln ten degrees hotter. Old plans have to move.', '窯ぜんたいが十度熱くなる。前の並べ方は見なおし', '整座窑热十度，旧方子要重排']], row5: [['A fifth row', '五列め', '第五排'], ['Three more places at the far end', '奥に場所が三つふえる', '最里面多三格']],
  pupil: [['A pupil', '弟子', '学徒'], ['Remembers five plans and sets them up for you', '五つの並べ方をおぼえて、並べてくれる', '记住五张方子，替你摆好']], name: [['Your own name', '自分の名', '名款'], ['Everything sells for a fifth more. People ask for sets.', '二割高く売れる。そろいの注文も来る', '卖价多两成，有人来订成套的']],
  saggar: [['Big saggars', '大きなさや', '大匣钵'], ['Jars can be fired. They take two levels and keep ash off what stands behind.', '大つぼが焼ける。二段ぶんとり、うしろの灰をさえぎる', '能烧大罐。占两层，还会挡住身后的灰']], rebuild: [['The old kiln, rebuilt', '古い窯の建てなおし', '老窑重修'], ['A fifth more again, and the hundred-year show opens', 'さらに二割高く。百年展がひらく', '卖价再多两成，百年展开门']],
};
export const THEME: Record<string, Line> = {
  nine: ['Nine colours in one firing', 'ひと窯に九つの色', '一窑九种颜色'], pine: ['Nothing but pine, twelve good pots', '松だけで、よい器を十二', '只烧松柴，十二件都成'], jadeRow: ['A whole row of jade drops', '一列ぜんぶ、玉だれ', '一整排玉滴'], fade: ['One level from white to black', '一段が、白から黒へ', '一层从白排到黑'],
  one: ['Twelve pots, one colour', '十二こ、みんな同じ色', '十二件，同一种颜色'], four: ['Three good pots of every glaze', 'どの釉も三つずつ', '四种釉，每种成三件'], idle: ['Two days of rest, and nothing spoilt', '二日休んで、ひとつも失敗なし', '歇两天，还一件不坏'], cheap: ['Water blue and violet mist for 24 of wood', '薪代24で、水の青と紫の霧', '柴钱不过 24，烧出水青和紫雾'],
  rare: ['Three of the four rare ones together', 'めずらしい四色のうち三つ', '四种难得的，一窑出三种'], jars: ['Four jars, four colours', '大つぼ四つ、四つの色', '四只大罐，四种颜色'], autumn: ['Autumn: twelve pots, no cold colour', '秋。十二こ、つめたい色はなし', '秋天：十二件，没有冷色'], sea: ['The sea: twelve pots, no warm colour', '海。十二こ、あたたかい色はなし', '海边：十二件，没有暖色'],
};
/** Kuan of the noodle shop, Granny Ash, Mr Mo. */
export const NAMES: Line[] = [['Old Kuan', '寛さん', '老宽'], ['Granny Ash', '灰ばあ', '灰婆婆'], ['Mr Mo', '墨さん', '墨先生']];
export const TALK: Line[][] = [
  [['Six bowls. Well. Five, now.', 'どんぶり六つ。……いや、今五つになった。', '要六个碗。呃，现在是五个了。'], ['Any colour that hides soup.', '汁のしみが目立たない色なら、なんでも。', '只要看不出汤渍，什么颜色都行。'], ["The brown one sold more noodles. Don't ask me why.", '茶色の器だと、なぜか麺が売れるんだ。', '换了褐色的碗，面卖得更多，别问我为什么。']],
  [["Change one thing. If you change two, the kiln won't say which.", '変えるのはひとつだけ。ふたつ変えると、窯はどっちか教えてくれないよ。', '一次只改一样。改两样，窑不会告诉你是哪一样。'], ["Give it here. ...Ah. That's a blue.", '貸してごらん。……ああ、青だね、これは。', '给我摸摸。……嗯，是青的。'], ["I burned forty years of bad pots. You're ahead of me.", 'わたしは四十年、しくじったよ。あんたのほうが早い。', '我烧坏了四十年，你比我快。']],
  [['It is nearly quiet.', 'もう少しで、静かな色になる。', '差一点，就安静了。'], ['I will take the cracked one as well.', '割れたほうも、いただこう。', '裂的那件，我也要。'], ['Two degrees less. Perhaps three.', 'あと二度低く。いや、三度か。', '再低两度。也许三度。']],
];
/** What Mr Mo says to his own pot, by what became of it: dull, warm, cool, dark, spoilt. */
export const MO: Line[] = [['So it is the clay itself. Good. It does not pretend.', '土そのものですね。いい。つくろっていない。', '原来是土自己的颜色。好，不装。'], ['Warm. I will drink from it in January.', 'あたたかい。一月に、これで飲みます。', '暖的。正月里我用它喝茶。'], ['I can hear rain in this one.', 'この器からは、雨の音がする。', '这一只里，听得见下雨。'], ['Dark enough to see the tea.', '茶がよく見える暗さだ。', '够暗，茶才看得清。'], ['It did its best. It stays on the sill.', 'よくがんばった。窓辺に置いておこう。', '它尽力了。就放窗台上。']];
export const HELP: Line[] = [
  ['Put pots into the kiln. The front is hot and dusty with ash, the back cool and clean, the upper level hotter.', '器を窯に入れる。手前は熱くて灰が多く、奥はぬるくて灰が少ない。上の段ほど熱い。', '把坯摆进窑。前面热、灰多，后面凉、灰少，上层更热。'],
  ['Give each of the nine days its fire. All the heat adds up, pine brings the ash.', '九日ぶんの火を決める。熱さは足し算、灰は松の薪から。', '给九天各选一种火。热是加起来算的，灰是松柴带来的。'],
  ['Less air changes the colours, but only from the fifth day on.', '空気をしぼると色が変わる。効くのは五日目から。', '闭风会改变颜色，第五天起才算。'],
  ['There is no luck in it. The same pots and the same nine days give the same colours, every time.', '運はない。同じ並べ方、同じ九日なら、いつも同じ色。', '没有运气。同样的摆法、同样的九天，颜色永远一样。'],
  ['Three of a colour sell well. From the fourth one on they bring half, and the last firing counts too.', '同じ色は三つまでよく売れる。四つめからは半額。前の窯の分も数える。', '同一种颜色，三件以内好卖，第四件起半价，上一窑的也算在内。'],
];
