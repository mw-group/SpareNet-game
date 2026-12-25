// Every word of the game, in English, Japanese and Chinese, each written for itself.
export type T = [string, string, string];
export const say = (t: T, lang: number, ...v: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

/** The forty rules as they stand in the book; number 0 is empty. */
export const RULE: T[] = [
  ['', '', ''],
  ['Wear something on your head.', '頭に何かのせること。', '头上要戴东西。'], ['No umbrellas.', 'かさは、おことわり。', '不许拿伞。'], ['Boots only.', 'ブーツの人だけ。', '只许穿靴子。'], ['The top must be white.', '上着は白。', '上衣要白的。'],
  ['No black clothes.', '黒い服は、おことわり。', '不许穿黑。'], ['Carry something in your hand.', '手に何か持つこと。', '手里要拿东西。'], ['No patterns.', '柄は、おことわり。', '不许有花纹。'], ['No sandals.', 'サンダルは、おことわり。', '不许穿凉鞋。'],
  ['Top and trousers in one colour.', '上下は同じ色。', '上下要同色。'], ['Trousers in blue or green.', 'ズボンは青か緑。', '裤子要冷色（蓝、绿）。'], ['Some red on you.', 'どこかに赤い服を。', '身上要有红。'], ['The top in red or yellow.', '上着は赤か黄。', '上衣要暖色（红、黄）。'],
  ['A flower, worn or carried.', '花を、頭か手に。', '要有花，戴着拿着都行。'], ['Stripes or checks.', 'しまか、格子。', '要条纹或格子。'], ['No white clothes.', '白い服は、おことわり。', '全身不许见白。'], ['Head and hand must not both be empty.', '頭と手、両方からっぽはだめ。', '帽子和手里不能都空着。'],
  ['With a hat, no sandals.', 'ぼうしの人は、サンダルだめ。', '戴了帽就不许穿凉鞋。'], ['With a pattern, wear a hat.', '柄の服なら、ぼうしも。', '有花纹就要戴帽。'], ['With boots, empty hands.', 'ブーツなら、手ぶらで。', '穿靴子就不许拿东西。'], ['With white, wear gloves.', '白を着たら、手ぶくろも。', '穿了白就要戴手套。'],
  ['Hat or hand: exactly one of them.', '頭か手、どちらか一つだけ。', '帽子和手里，正好有一样。'], ['With a flower on your head, carry a fan.', '頭に花なら、手にせんす。', '头上戴花的要拿扇子。'], ['Plain clothes only with leather shoes.', '無地なら、革ぐつ。', '素色只许配皮鞋。'], ['Umbrella and boots: both or neither.', 'かさとブーツは、いつも一緒。', '伞和靴子，要有都有，要没都没。'],
  ['One half red or yellow, the other blue or green.', '上下で、暖かい色と冷たい色を一つずつ。', '上下一件暖色，一件冷色。'], ['One colour all over needs a pattern.', '上下同じ色なら、柄がいる。', '上下同色就要有花纹。'], ['At least one piece in black or white.', '黒か白を、一つは着る。', '黑白至少占一件。'], ['Exactly one piece in black or white.', '黒か白は、ちょうど一つ。', '黑白正好占一件。'],
  ['The top is lighter than the trousers.', '上着のほうが、うすい色。', '上衣要比裤子浅。'], ['Plain: empty hands. Pattern: carry something.', '無地は手ぶら、柄は手に何か。', '素色空着手，有花纹拿东西。'], ['A blue or green top needs boots.', '上着が青か緑なら、ブーツ。', '冷色上衣要配靴子。'], ['No dots on a red or yellow top.', '赤や黄の上着に、水玉はだめ。', '暖色上衣不许有点子。'],
  ['Hat, pattern, something in hand: one at most.', 'ぼうし、柄、手のもの。多くて一つ。', '帽子、花纹、手里的，最多一样。'], ['Hat, pattern, something in hand: exactly two.', 'ぼうし、柄、手のもの。ちょうど二つ。', '帽子、花纹、手里的，正好两样。'], ['Hat, pattern and something in hand: all three.', 'ぼうし、柄、手のもの。三つとも。', '帽子、花纹、手里的，三样都要。'], ['Never red or yellow against blue or green.', '暖かい色と冷たい色を、ぶつけない。', '冷色和暖色不许碰在一起。'],
  ['Two colours? Then wear a hat.', '上下の色がちがうなら、ぼうし。', '上下不同色就要戴帽。'], ['Red clothes or a bouquet, not both.', '赤い服か花束、どちらか一つ。', '红衣服和花束，正好有一种。'], ['No pointed hats; round hats only with an umbrella.', 'とんがり帽はだめ。丸い帽子はかさと一緒に。', '尖帽不进，圆帽要拿伞。'], ['The trousers are lighter than the top.', 'ズボンのほうが、うすい色。', '裤子要比上衣浅。'],
];
export const PLACE: T[] = [['Hat', 'ぼうし', '帽子'], ['Top', '上着', '上衣'], ['Trousers', 'ズボン', '裤子'], ['Pattern', '柄', '花纹'], ['Shoes', 'くつ', '鞋'], ['In hand', '手', '手里']];
const COLOR: T[] = [['Black', '黒', '黑'], ['Blue', '青', '蓝'], ['Green', '緑', '绿'], ['Red', '赤', '红'], ['Yellow', '黄', '黄'], ['White', '白', '白']];
export const CHOICE: T[][] = [
  [['None', 'なし', '不戴'], ['Round', '丸い', '圆帽'], ['Pointed', 'とんがり', '尖帽'], ['Flower', '花', '戴花']], COLOR, COLOR,
  [['Plain', '無地', '素色'], ['Stripes', 'しま', '条纹'], ['Dots', '水玉', '点子'], ['Checks', '格子', '格子']], [['Leather', '革ぐつ', '皮鞋'], ['Boots', 'ブーツ', '靴子'], ['Sandals', 'サンダル', '凉鞋']], [['Nothing', '手ぶら', '空手'], ['Umbrella', 'かさ', '伞'], ['Fan', 'せんす', '扇子'], ['Bouquet', '花束', '花束'], ['Gloves', '手ぶくろ', '手套']],
];
/** Name, and what each says: when refused, when let in. */
export const FRIEND: [T, T, T][] = [
  [['Bella', 'ベラ', '贝拉'], ['The flower stays. We discussed this.', '花ははずしません。この話は済みました。', '花不摘，这事谈过了。'], ['Red is not a colour, it is a decision.', '赤は色じゃなくて、決心です。', '红不是颜色，是决心。']],
  [['Old Tall', 'のっぽさん', '老高'], ['These boots have never been refused before.', 'このブーツで断られたのは、はじめてだ。', '这双靴子还没被拦过。'], ['I ducked. Doors are made for others.', 'かがんで入った。ドアは人並み用だ。', '我低了头，门都是给别人做的。']],
  [['Mugi', 'むぎ', '小麦'], ['I did wave to him!', '手をふったのに！', '我还跟他招手了呢！'], ['My hands are free, for the cake.', '手はあけておく。ケーキ用。', '手要空着，好拿蛋糕。']],
  [['Uncle Rain', '雨おじさん', '雨伯'], ['It will rain. He will be sorry.', '今に降る。あの人も後悔する。', '会下雨的，他要后悔。'], ['See? They have an umbrella stand.', 'ほら、かさ立てがある。', '你看，里面有伞架。']],
  [['Kay', 'ケイ', '阿青'], ['My sister got in, didn’t she.', '妹は入れたんでしょう。', '我妹妹进去了，是不是。'], ['Green, top to toe, as always.', '上から下まで緑。いつもどおり。', '从上到下都是绿，老样子。']],
  [['Fay', 'フェイ', '阿白'], ['My sister got in, didn’t she.', '姉は入れたんでしょう。', '我姐姐进去了，是不是。'], ['White. Hide the soup.', '白です。スープは遠くへ。', '一身白，汤端远一点。']],
  [['The Professor', '教授', '教授'], ['I was refused. Excellent data.', '断られた。いいデータだ。', '我被拦了，好数据。'], ['One case proves nothing. Two are a habit.', '一例では何も。二例で、くせ。', '一个不算数，两个像习惯。']],
  [['Dot', 'てんてん', '点点'], ['He counted my dots. I saw it.', '水玉を数えてた。見たもん。', '他在数我的点子，我看见了。'], ['Sandals, for dancing.', 'おどるから、サンダル。', '穿凉鞋，好跳舞。']],
  [['Captain’s Lady', '船長夫人', '船长夫人'], ['I have been refused by better doors.', 'もっといい門で断られたこともあります。', '比这更好的门也拦过我。'], ['The fan is for the speeches.', 'せんすは、あいさつが長いとき用。', '扇子是听长篇讲话用的。']],
  [['The Carpenter', '大工さん', '木匠'], ['Good door, though.', 'でも、いいドアだ。', '不过门是好门。'], ['Oak. I knew it.', 'やっぱり、ナラの木だ。', '橡木的，我就知道。']],
  [['Bald Arno', 'アルノ', '光头阿诺'], ['A hat? On this? A pity.', '帽子？ この頭に？ もったいない。', '戴帽？盖住它多可惜。'], ['I shine enough for two.', '二人分、光ってるから。', '我一个人够亮两个人的。']],
  [['The Gardener', '庭師さん', '花匠'], ['The flowers are not at fault.', '花に罪はありません。', '花没有错。'], ['Somebody find a vase.', 'だれか、花びんを。', '谁去找个花瓶。']],
  [['The Poet', '詩人', '诗人'], ['Rejected. It rhymes with everything.', '門前ばらい。詩になる。', '被拒了，正好写一首。'], ['I shall describe the cake.', 'ケーキのことを書こう。', '我要写一写那块蛋糕。']],
  [['Mr Stripes', 'しま氏', '条纹先生'], ['Did he look at my shoes?', 'くつを見てた？', '他是不是看我的鞋了？'], ['Vertical. It makes the evening taller.', 'たてじまは、夜を高く見せる。', '竖条纹，显得夜晚高。']],
];
export const STREET: T[] = [['Bread Street', 'パン通り', '面包街'], ['Tailor Street', '仕立屋通り', '裁缝街'], ['Umbrella Street', 'かさ通り', '伞街'], ['Dyers’ Street', '染物通り', '染坊街'], ['Clock Street', '時計台通り', '钟楼街'], ['The Castle', 'お城', '城堡']];
export const YES: T[] = [['Good evening. Do come in.', 'こんばんは。どうぞ。', '晚上好，请进。'], ['Ah. Yes.', 'ああ。はい。', '嗯，可以。'], ['After you.', 'お先にどうぞ。', '您先请。'], ['Splendid.', 'けっこうです。', '很好。']];
export const NO: T[] = [['Not tonight.', '今夜はご遠慮を。', '今晚恐怕不行。'], ['Lovely umbrella. Goodnight.', 'すてきなかさです。おやすみなさい。', '伞很漂亮，晚安。'], ['I am afraid not.', 'あいにくですが。', '很抱歉。'], ['What a pity. Next.', '残念です。次の方。', '真可惜。下一位。']];
export const SMALL: T[] = [['I could tell you. I shan’t.', '言えますよ。言いませんが。', '我知道，但我不说。'], ['Do look. It is free.', 'どうぞ、よくご覧に。無料です。', '您慢慢看，看不要钱。'], ['I have said nothing for thirty years.', '三十年、何も言っていません。', '三十年了，我什么都没说过。'], ['You are warm. That is the lamp.', '近いですね、明かりに。', '您靠近了，靠近那盏灯了。']];

/** Name and what it is good for. */
export const GOODS: Record<string, [T, T]> = {
  folder: [['Folder', '見くらべ帳', '对照夹'], ['Puts two guests side by side and frames what differs.', '二人をならべて、ちがう所に枠がつきます。', '把两位客人并排，不同的地方加框。']],
  runner: [['Errand boy', 'おつかいの子', '试衣信使'], ['Once an evening he tries any clothes you like at the door.', '一晩に一度、好きな服で門をためしてくれます。', '每晚一次，穿你配的任意一身去试门。']],
  glass: [['Spyglass', '望遠鏡', '望远镜'], ['Once an evening: say one thing the next guest shall wear.', '一晩に一度、次の客の一か所を指定できます。', '每晚一次，指定下一位客人的某一处。']],
  lamps: [['Street lamps', '街灯', '街灯'], ['The street gets longer evenings.', '通りの夜が、長くなります。', '街上的夜晚长了一点。']], boxes: [['Flower boxes', '花箱', '花箱'], ['People slow down here.', 'みんな、ここで足をゆるめます。', '走到这里，人都会慢下来。']], cat: [['A cat', 'ねこ', '猫'], ['It gets in everywhere.', 'どの門も通れます。', '哪扇门它都进得去。']],
  lion: [['Stone lion', '石のライオン', '石狮'], ['Also says nothing.', 'こちらも無口です。', '也不爱说话。']], sign: [['Painted sign', '看板', '招牌'], ['Nobody knows what for.', '何の店かは、だれも知りません。', '没人知道是什么店。']], fountain: [['Fountain', '噴水', '喷泉'], ['For meeting in front of.', '待ち合わせに。', '约人见面用的。']],
  fire: [['Quiet fireworks', '静かな花火', '安静的烟花'], ['Only light, no bang.', '光だけ。音はしません。', '只有光，没有响声。']], uniform: [['Doorman’s coat', '門番の制服', '门童制服'], ['For evenings when the door is yours.', '自分が門番になる夜に。', '自己当门童的晚上穿。']],
};

export const W: Record<string, T> = {
  title: ['The Doorman\nWon’t Say', '門番は\nだまっている', '门童\n不肯说'],
  intro: ['He nods, he frowns, he never explains.', 'うなずくか、首をふるだけ。', '他只点头和摇头。'],
  start: ['Into the evening', '夜の街へ', '上街去'],
  who: ['Who got in? Who did not?', '入れたのは？ 入れなかったのは？', '谁进去了？谁没进去？'], dress: ['Tap a friend, then what to change.', '友だちにふれて、変える所をえらぶ。', '点一位朋友，再点要换的地方。'], hatNow: ['Give {0} something for the head.', '{0}の頭に、何かのせてみます。', '给{0}头上戴点东西。'], tryKnock: ['Now knock for all three.', '三人そろったら、ノック。', '三位都好了，就去敲门。'],
  more: ['Watch one more', 'もう一人見る', '再看一位'], knock: ['Knock', 'ノックする', '敲门'], full: ['Twenty have come by. Look at them again.', '二十人見ました。もう一度見返して。', '来过二十位了，回头再看看他们。'],
  pin: ['{0}: that stays.', '{0}：そこは、ゆずれない。', '{0}：这个不换。'], isIn: ['{0} is already in.', '{0}は、もう中です。', '{0}已经在里面了。'],
  guess: ['Which rule is it tonight?', '今夜の決まりは、どれ？', '今晚是哪条规矩？'], guessText: ['Choose once. You will know when the door opens.', '一度だけ。答えはドアが開くとき。', '只能指一次，门开了才知道对不对。'], noted: ['Noted.', '書きとめました。', '记下了。'],
  inside: ['In', '入れた', '进门'], outside: ['Out', 'だめ', '没进'],
  hint: ['{0}: “I think it is my {1}.”', '{0}「たぶん、{1}だと思う」', '{0}：“我看是我的{1}不对。”'], and: [' and ', 'と', '和'],
  so: ['So that was the rule!', 'そういう決まりだったのか！', '原来是这条规矩！'], right: ['Your card was right.', 'えらんだ札は、当たり。', '你指的那张对了。'], wrong: ['Your card was: {0}', 'えらんだ札：{0}', '你指的是：{0}'],
  s1: ['All three in', '三人とも入場', '三位都进门'], s2: ['No refusal, right card', '一度も断られず、札も当たり', '没被拦，卡也指对'], s3: ['{0} guests or fewer', '見た客が{0}人まで', '看过不超过 {0} 位'],
  dishes: ['{0} dishes left', '料理は残り{0}皿', '桌上还有 {0} 道菜'], next: ['Next door', '次の門へ', '下一扇门'], again: ['Once more', 'もう一度', '再来一次'], street: ['Street', '通りへ', '回街上'],
  shop: ['Shop', '店', '小店'], book: ['Rule book', '決まり帳', '规矩簿'], hall: ['Long table', '長いテーブル', '长桌'], own: ['Be the doorman', '門番になる', '当门童'],
  locked: ['Open five doors of {0} first.', '先に{0}の門を五つ。', '先打开{0}的五扇门。'], before: ['The door before this one comes first.', '先に、一つ前の門を。', '先过前一扇门。'], bill: ['{0}: {1} of {2} doors', '{0}：{2}のうち{1}', '{0}：{2} 扇门开了 {1} 扇'],
  later: ['After door {0}', '門{0}つのあと', '开过 {0} 扇门'], poor: ['{0} more', 'あと{0}', '还差 {0}'], wear: ['Wear', '着る', '穿上'], worn: ['Worn', '着用中', '穿着'],
  compare: ['Tap a second guest below.', '下から、もう一人えらぶ。', '在下面再点一位。'], differ: ['{0} differences', 'ちがいは{0}か所', '有 {0} 处不同'], one: ['Only one difference!', 'ちがいは一か所だけ！', '只差一处！'], look: ['Tap a guest to look closer.', '客にふれると、大きく見られます。', '点一位客人，可以放大看。'],
  runnerAsk: ['Dress the boy as you like.', 'おつかいの子に着せる服は？', '想让信使穿什么去试？'], send: ['Send him', '行かせる', '派他去'], runnerDone: ['He goes once an evening.', 'おつかいは、一晩に一度。', '信使一晚只跑一趟。'],
  glassAsk: ['What shall the next guest wear?', '次の客に、何があればいい？', '想看下一位有什么？'], glassDone: ['The glass has steamed up for tonight.', '望遠鏡は、一晩に一度。', '望远镜一晚只看一次。'],
  bookEmpty: ['Not yet known', 'まだ知らない', '还不知道'], bookText: ['Tap a card to turn it over for tonight.', '札にふれると、今夜だけ裏返せます。', '点一张卡，今晚把它翻过去。'],
  hallText: ['{0} of 14 friends have found a chair.', '十四人のうち{0}人が席につきました。', '14 位朋友里坐下了 {0} 位。'], hallAll: ['Every chair is taken. He still says nothing.', '満席です。門番は、まだだまっています。', '椅子都坐满了，门童还是什么都没说。'],
  ownText: ['Choose one or two rules for your door.', '門の決まりを、一つか二つ。', '给你的门选一条或两条规矩。'], ownWide: ['{0} of 100 would get in.', '百人のうち{0}人が入れます。', '一百个人里能进 {0} 个。'], ownBad: ['{0} of 100: too {1} for a door.', '百人のうち{0}人。{1}すぎます。', '一百个里进 {0} 个，太{1}了。'], tight: ['tight', 'きびし', '严'], loose: ['loose', 'ゆる', '松'], code: ['Code for a friend', '友だちに送る合言葉', '发给朋友的短码'], enter: ['Enter a code', '合言葉を入れる', '输入短码'], surprise: ['A strange door', '知らない門', '陌生的门'], play: ['Try it', 'ためす', '试一试'], codeBad: ['No door has this code.', 'この合言葉の門は、ありません。', '没有这个短码的门。'],
  menu: ['Pause', 'ひと休み', '歇一会儿'], go: ['Go on', '続ける', '接着来'], fresh: ['Start this door again', 'この門をやり直す', '这扇门重新来'],
  end: ['“Ah. At last, somebody looked.”', '「やっと、見てくれた方が」', '“终于有人仔细看了。”'], newStreet: ['{0} is open.', '{0}に行けます。', '可以去{0}了。'],
};
