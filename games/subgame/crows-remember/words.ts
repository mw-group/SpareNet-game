// Every text of the game: English, Japanese, Chinese, each written for itself.
import type { T } from './kit';

export const say = (text: T, lang: number, ...v: (string | number)[]): string => text[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[+i]));

export const W: Record<string, T> = {
  title: ['The Crows\nRemember', 'カラスは\nおぼえている', '乌鸦记得你'],
  intro: ['Scare the thieves, keep the helpers. They get used to everything.', '畑を守ろう。でも鳥は、すぐ慣れる。', '吓走偷菜的，留住吃虫的。可惜它们什么都会看腻。'],
  start: ['To the field', '畑へ行く', '去菜地'], day: ['{0}, day {1}', '{0} {1}日目', '{0}第{1}天'], year: ['Year {0}', '{0}年目', '第{0}年'],
  go: ['Let the day begin', '一日をはじめる', '开始这一天'], goShort: ['Begin', 'はじめる', '开始'], bare: ['Undress', 'ぬがせる', '全脱下'], swap: ['Trade', '入れかえ', '互换'],
  chase: ['steals {0}', '{0}かご食べる', '偷{0}筐'], stay: ['brings {0}', '{0}かごふえる', '多{0}筐'], off: ['Chase off', '追いはらう', '吓走'], keep: ['Let stay', 'のこす', '留下'],
  spoons: ['Sparrows hate noise. Try the spoons.', 'スズメは音がきらい。スプーンをどうぞ。', '麻雀怕响，试试铁勺。'], ready: ['The bar is past the line: it will fly.', 'しるしをこえた。もう、にげるよ。', '条子过线了，它会飞走。'],
  bar: ['Fill the bar past the line, and it leaves.', 'バーがしるしをこえたら、にげていく。', '条子过了线，它就走。'], barKeep: ['Stay below the line, and it stays.', 'しるしをこえなければ、いてくれる。', '不过线，它就留下。'],
  tired: ['They have seen this one.', 'もう見あきたみたい。', '这个它们看腻了。'], short: ['Not enough for the {0} yet.', '{0}には、まだたりない。', '{0}还不怕。'], over: ['Too much for the {0}: it would leave.', '{0}が、にげてしまいそう。', '太吓人了，{0}会走。'], fine: ['Just right for everybody.', 'みんなに、ちょうどいい。', '对谁都刚刚好。'],
  gone: ['The magpie has it. Back tomorrow.', 'カササギが持っていった。あした返す。', '被喜鹊拿走了，明天还。'], other: ['Field {0} wears it.', '畑{0}で着ている。', '{0}号地穿着呢。'],
  sky1: ['No wind: flutter −1', '無風：ひらひら −1', '无风：飘 −1'], sky2: ['Fog: shine −1', 'きり：きらきら −1', '大雾：亮 −1'], sky3: ['Windy: sound +1', '風：音 +1', '有风：响 +1'], sky0: ['Fine day', 'おだやか', '好天气'], next: ['Tomorrow: {0}', 'あした：{0}', '明天：{0}'],
  hurry: ['Hold to hurry', '長おしで早送り', '按住加快'], harvest: ['{0} baskets', '{0}かご', '{0}筐'], perfect: ['All right! +3', 'かんぺき！ +3', '全安排对了 +3'], eaten: ['{0} eaten', '{0}かご食べられた', '被吃{0}筐'],
  crow: ['Leave some for the crow', 'カラスにおすそわけ', '给乌鸦留一点'], left: ['Beans are on the post.', '豆は、くいの上に。', '豆子放在木桩上了。'], onward: ['Next morning', 'つぎの朝', '第二天早上'], market: ['To the market', '市へ行く', '去市集'],
  gift: ['The crow brought something', 'カラスのおくりもの', '乌鸦带来了东西'], thanks: ['Thank you', 'ありがとう', '谢谢你'], sew: ['Sew it on', 'ぬいつける', '缝上去'],
  shop: ['The market', '市', '市集'], clothes: ['Clothes', '衣しょう', '衣服'], village: ['For the village', '村のもの', '村里的东西'], buy: ['Buy', '買う', '买下'], poor: ['{0} short', 'あと{0}まい', '还差{0}枚'], home: ['Home, and to bed', '帰って、ねる', '回家睡觉'], all: ['You have everything. Even I am impressed.', 'ぜんぶそろった。さすがのわたしも、びっくり。', '你全买齐了，连我都服气。'], news: ['Next week', '来週は', '下星期'], same: ['The same birds as before', 'いつもの鳥たち', '还是这些老朋友'],
  book: ['Notebook', 'ノート', '本子'], birds: ['Birds', '鳥', '鸟'], gifts: ['Presents', 'おくりもの', '礼物'], photos: ['Photos', '写真', '照片'], unseen: ['Not met yet', 'まだ会っていない', '还没见过'], fears: ['Afraid of', 'こわいもの', '怕什么'], none: ['No photo yet. Hungry days are photographed.', 'まだない。鳥がおなかいっぱいの日に、とれる。', '还没有。鸟吃得太饱的日子会拍一张。'], sewHint: ['Choose one, then tap the scarecrow.', 'えらんで、かかしにふれる。', '挑一样，再点稻草人。'], noGift: ['Leave the crow some beans in the evening.', '夕方、カラスに豆をのこしてみて。', '傍晚给乌鸦留一点菜试试。'],
  pause: ['A short rest', 'ひと休み', '歇一会儿'], resume: ['Back to the field', '畑へもどる', '回菜地'], kept: ['Every morning is kept.', '毎朝、記録しています。', '每天早上都会记下。'], quit: ['Go home', '家に帰る', '回家'], ask: ['Ask Mother Leaf', '葉っぱ母さんにたのむ', '找叶妈妈帮忙'], lent: ['Lent: {0}, three days', '{0}を三日借りた', '借到{0}，用三天'], askLater: ['She helps once in every season.', '季節に一度、助けてくれる。', '每个季节能帮一次。'], close: ['Close', 'とじる', '合上'],
  parade: ['Every scarecrow walks tonight.', '今夜は、かかしみんなで歩こう。', '今晚，所有稻草人一起走一圈。'], spring: ['Into the next spring', 'つぎの春へ', '走进下一个春天'], picture: ['Save the picture', '画像にのこす', '存成图'], sum: ['{0} baskets in a year', '一年で{0}かご', '一年收了{0}筐'],
  forgot: ['You were away. The birds forgot everything!', 'ひさしぶり。鳥は、すっかり忘れている！', '你好些天没来，鸟全忘光了！'], tame: ['The children pick insects now.', '子ガラスは、虫をひろうようになった。', '小乌鸦改去捡虫了。'], feedKids: ['{0} of 3 evenings', '{0}／3日', '连着{0}／3天'], owner: ['Field {0}', '畑{0}', '{0}号地'],
};

export const SEASONS: T[] = [['Spring', '春', '春'], ['Summer', '夏', '夏'], ['Autumn', '秋', '秋'], ['Winter', '冬', '冬']];
export const NATURES: T[] = [['Shine', 'きらきら', '亮'], ['Sound', '音', '响'], ['Flutter', 'ひらひら', '飘'], ['Size', '大きさ', '大'], ['Eyes', '目', '眼'], ['Smell', 'におい', '味']];
export const MEN: T[] = [['Beanpole', 'ノッポ', '杆子'], ['Bundle', 'まるた', '草包'], ['Uncle', 'おじさん', '大伯']];

export const THING: T[] = [
  ['Straw hat', '麦わら帽', '草帽'], ['Tin funnel', 'ブリキのじょうご', '铁皮漏斗'], ['Feather hat', '羽根の高ぼうし', '羽毛高帽'], ['Melon face', 'スイカの顔', '瓜皮脸'], ['Bell hat', '鈴のかさ', '斗笠铃'],
  ['Old shirt', '古いシャツ', '旧衬衫'], ['Sequin vest', 'スパンコール', '亮片马甲'], ['Raincoat', '長い雨がっぱ', '长雨衣'], ['Ribbons', '五色のぬの', '彩条布'], ['Padded coat', '綿入れ', '大棉袄'], ['Fishing net', '魚とりあみ', '渔网'],
  ['Empty glove', '片方の手ぶくろ', '空手套'], ['Spoons', 'スプーン', '铁勺串'], ['Pinwheel', '風車', '风车'], ['Flag', '旗', '旗子'], ['Eye balloon', '目玉風船', '大眼气球'], ['Rattle drum', 'でんでん太鼓', '拨浪鼓'],
  ['Mint bunch', 'ミントの束', '薄荷束'], ['Mirror', '手かがみ', '镜片'], ['Gourds', 'ひょうたん', '葫芦'], ['Painted eyes', 'かいた目', '画的眼睛'],
];

export const BIRD: T[] = [['Sparrow', 'スズメ', '麻雀'], ['Crow', 'カラス', '乌鸦'], ['Dove', 'キジバト', '斑鸠'], ['Starling', 'ムクドリ', '椋鸟'], ['Magpie', 'カササギ', '喜鹊'], ['Wild goose', 'ガン', '野鹅'], ['Wagtail', 'セキレイ', '鹡鸰'], ['Swallow', 'ツバメ', '燕子'], ['Owl', 'フクロウ', '猫头鹰']];
export const ABOUT: T[] = [
  ['Three of them share one seat.', '三羽で、ひとつの席にすわる。', '三只挤一个位子。'], ['Pretends to be passing by. Pays its debts.', '通りすがりのふり。借りは返す。', '装作路过，欠的情会还。'], ['Says sorry, then eats anyway.', 'すみませんと言いながら食べる。', '一边说不好意思，一边吃。'],
  ['Copies whatever the scarecrow sounds like.', 'かかしの音を、まねして歌う。', '稻草人响什么，它就学什么。'], ['Borrows shiny things. Returns them, too.', '光るものを借りる。ちゃんと返す。', '爱借亮东西，也真的会还。'], ['Comes in a queue. Nobody leaves first.', '一列で来る。先に帰るのはいや。', '排队来，谁都不肯先走。'],
  ['Nods at every step and eats the caterpillars.', '一歩ごとにうなずき、青虫を食べる。', '走一步点一下头，专吃青虫。'], ['Flies low when the air is calm around it.', '落ちついていれば、低く飛んで虫をとる。', '身边安静，它就低低地飞着捉虫。'], ['Sleeps on the shoulder all day, works all night.', '昼は肩でねむり、夜にはたらく。', '白天睡在肩上，夜里上班。'],
];
/** What was seen of each bird, from very frightened to asleep: five pages each. */
export const PAGES: T[][] = [
  [['All feathers on end, and gone.', '羽が全部さかだって、消えた。', '毛全炸开，一溜烟没了。'], ['Dropped the bean on the way.', '豆を落として、にげた。', '飞到一半，豆子掉了。'], ['Two were for going, one was against.', '二羽は帰る派、一羽は反対。', '两只想走，一只不肯。'], ['Hopped once around the pole.', '棒のまわりを、ひとはね。', '绕着杆子跳了一圈。'], ['All three asleep in one pocket.', 'ポケットで三羽、ねむった。', '三只一起睡在口袋里。']],
  [['Left without its dignity.', '気どるのも忘れて、にげた。', '连架子都顾不上摆。'], ['“I was leaving anyway.”', '「もう帰るところだった」', '“我本来就要走。”'], ['Looked twice. Thought about it.', '二度見して、考えこんだ。', '看了两眼，想了想。'], ['Walked in like the landlord.', '大家さんの顔で入ってきた。', '像房东一样走进来。'], ['Dozed on the hat.', '帽子の上で、うとうと。', '在帽子上打盹。']],
  [['Said sorry while falling off the fence.', '「すみません」と、さくから落ちた。', '一边道歉，一边摔下篱笆。'], ['“Sorry, wrong field.”', '「すみません、畑ちがいで」', '“不好意思，走错地了。”'], ['Asked if it was a bad time.', '「おじゃまでしたか」と聞いた。', '问了一句：打扰了吗？'], ['Sorry after every bite.', 'ひと口ごとに、おわび。', '吃一口，道一次歉。'], ['Too full to be sorry.', '満腹で、おわびも出ない。', '撑得连抱歉都说不动。']],
  [['Screamed exactly like the spoons.', 'スプーンそっくりの悲鳴。', '尖叫声和铁勺一模一样。'], ['Left humming.', '鼻歌まじりに帰った。', '哼着小调走了。'], ['Tried to stare back.', 'にらみかえそうとした。', '想瞪回去试试。'], ['Sang the scarecrow its own noise.', 'かかしの音を、かかしに歌った。', '把稻草人的响声唱给它听。'], ['Snored in three voices.', '三つの声で、いびき。', '用三种声音打呼噜。']],
  [['Forgot to steal anything.', 'ぬすむのも忘れた。', '连偷东西都忘了。'], ['Counted its treasure, then left.', '宝を数えてから、帰った。', '数了数宝贝才走。'], ['Admired itself in a button.', 'ボタンに、うっとり。', '对着扣子照了半天。'], ['Took something. Only for a day.', 'ちょっと借りた。一日だけ。', '拿了一样，就借一天。'], ['Made the pocket its bank.', 'ポケットを、金庫にした。', '把口袋当了保险柜。']],
  [['The whole queue turned round at once.', '列ごと、まわれ右。', '整队一起向后转。'], ['Argued first, left second.', 'ひとしきり言いあって、帰った。', '先吵一架，再走。'], ['Sent the youngest to look.', '一番下に、見に行かせた。', '派最小的过去看看。'], ['Sat down in order of age.', '年の順に、すわった。', '按年纪大小坐好。'], ['Laid out a picnic.', 'ピクニックになった。', '摆开了野餐的架势。']],
  [['Never nodded so fast.', 'あんなに速い会釈は、はじめて。', '从没见它点头这么快。'], ['Nodded goodbye.', '会釈をして、去った。', '点点头，告辞了。'], ['Nodded, but kept a distance.', '会釈。でも少しはなれて。', '点了头，站得远远的。'], ['Walked the rows, one by one.', '一うねずつ、見まわった。', '一垄一垄地巡过去。'], ['Reported for work early.', 'はやめに出勤。', '提早来上班了。']],
  [['Was a dot in the sky by then.', 'もう、空の点だった。', '一转眼成了天上一个点。'], ['Flew past, very high.', '高いところを、通りすぎた。', '高高地飞过去了。'], ['Circled twice to make sure.', '二回まわって、たしかめた。', '绕了两圈才放心。'], ['Skimmed the bean rows.', '豆のうねを、かすめて飛んだ。', '贴着豆垄飞过去。'], ['Flew under the sleeve and back.', 'そでの下を、くぐって帰る。', '从袖子底下钻过去又回来。']],
  [['Awake at noon. Very offended.', '昼に起こされて、おかんむり。', '大中午被吵醒，很生气。'], ['Moved to a darker tree.', 'もっと暗い木へ、ひっこし。', '搬去一棵更暗的树。'], ['Opened one eye.', '片目だけ、あけた。', '睁开了一只眼。'], ['Slept on the shoulder.', '肩の上で、ねむった。', '睡在肩膀上。'], ['Dreamt aloud of mice.', 'ネズミの夢を見て、寝言。', '说梦话，梦见了老鼠。']],
];
export const KIDS: T[] = [['Child, afraid of flutter and smell', '子ガラス：ひらひらとにおいがこわい', '小乌鸦：怕飘、怕味'], ['Child, afraid only of size', '子ガラス：大きいものだけこわい', '小乌鸦：只怕大']];

/** Presents of the crow, in the order of GIFTS in art.ts: name, and what Ding says. */
export const GIFT: [T, T][] = [
  [['Shell', '貝がら', '贝壳'], ['The sea is three days away. It walked?', '海まで三日。歩いて行ったの？', '海边要走三天，它走着去的？']], [['Brass button', '真ちゅうのボタン', '铜扣'], ['Coat-kou is missing one just like it.', '阿コウさん、同じのをなくしてたよ。', '阿扣正好丢了一颗一样的。']],
  [['Blue glass', '青いガラス', '蓝玻璃'], ['The whole field turns blue!', '畑がぜんぶ青くなる！', '透过它看，菜地全是蓝的！']], [['Round key', '丸いかぎ', '圆头钥匙'], ['It opens nothing here. I tried.', 'うちのは開かない。もうためした。', '家里的锁我都试过，全打不开。']],
  [['Marble', 'ビー玉', '玻璃珠'], ['There is a storm inside.', '中に、あらしがいる。', '里面关着一场风暴。']], [['Ribbon', 'リボン', '丝带'], ['For me? No, for the scarecrow. Fine.', 'わたしに？ ちがうの。いいけど。', '给我的？哦，给稻草人的。行吧。']],
  [['Cogwheel', '歯車', '齿轮'], ['Some clock is late now.', 'どこかの時計が、おくれてる。', '不知哪座钟要走慢了。']], [['Acorn', 'どんぐり', '橡果'], ['It still wears its hat.', 'まだ、帽子をかぶってる。', '它还戴着帽子呢。']],
  [['Lucky stone', 'しましまの石', '花纹石'], ['One white line, all the way round.', '白い線が、ぐるっとつながってる。', '一道白线，绕了整整一圈。']], [['Thimble', '指ぬき', '顶针'], ['A bucket for ants.', 'アリさんのバケツ。', '给蚂蚁当水桶正好。']],
  [['Tin star', 'ブリキの星', '铁皮星'], ['It took down a star. Only a small one.', '星をひとつ取ってきた。小さいの。', '它摘了一颗星，小的那种。']], [['Its own feather', '自分の羽', '自己的羽毛'], ['That is not a present. That is a signature.', 'これは、おくりものじゃなくて、サイン。', '这不是礼物，这是签名。']],
  [['Three beads', 'みっつの玉', '三颗珠子'], ['One for each of us.', 'みんなに、ひとつずつ。', '我们三个，一人一颗。']], [['Cork', 'コルクせん', '软木塞'], ['It floats. The crow tested it first.', 'うくんだよ。カラスが先にためした。', '能浮起来，乌鸦先试过了。']],
  [['Old coin', '昔のお金', '古钱'], ['It paid for the beans!', '豆の代金だ！', '它这是付豆子钱！']], [['Doll cup', 'ままごとのコップ', '过家家的杯子'], ['Tea for a beetle.', 'カブトムシのお茶会に。', '请甲虫喝茶用。']],
  [['Spring', 'バネ', '弹簧'], ['Boing. All morning. Sorry.', 'びよん。朝からずっと。ごめん。', '弹了一早上，对不起。']], [['Chess piece', 'こま', '棋子'], ['Somebody is playing with a bean instead.', 'だれかが、豆で代わりをしてる。', '有人正拿豆子顶替它。']],
  [['Stopped watch', '止まった時計', '停了的表'], ['Twice a day it is right.', '一日に二回は、合ってる。', '一天有两回是准的。']], [['Folded note', 'たたんだ手紙', '折起来的纸条'], ['It says: milk, eggs, string.', '「牛乳、たまご、ひも」だって。', '写着：牛奶、鸡蛋、绳子。']],
  [['Half a key', '半分のかぎ', '半把钥匙'], ['Who has the other half?', 'もう半分は、だれ？', '另一半在谁那儿？']], [['Fish hook', 'つりばり', '鱼钩'], ['Careful. It was, too.', '気をつけて。カラスも気をつけてた。', '小心点，它也是小心叼来的。']],
  [['Paper clip', 'クリップ', '回形针'], ['For its important papers.', '大事な書類用だって。', '它说是夹重要文件的。']], [['Golden leaf', '金色の葉', '金叶子'], ['Autumn kept one back.', '秋が、一まいのこしておいた。', '秋天特意留了一片。']],
  [['Lens', 'レンズ', '镜片'], ['Its eye is as big as the moon in it!', 'のぞくと、カラスの目が月みたい！', '从这儿看，它的眼睛像月亮！']], [['Whistle', '笛', '哨子'], ['I blew it. Nine birds came. Oops.', 'ふいたら九羽来た。しまった。', '我吹了一下，来了九只鸟。糟糕。']],
  [['Tiny doll', '小さな人形', '小人偶'], ['It looks like Mother Leaf!', '葉っぱ母さんに、にてる！', '长得像叶妈妈！']], [['Toy ring', 'おもちゃの指輪', '玩具戒指'], ['The crow bowed. I bowed back.', 'おじぎされたから、おじぎした。', '它鞠躬，我也鞠了一躬。']],
];
/** Ding gives the crow another name every day. */
export const NAMES: T[] = [['Gerald', 'ゴンザ', '老郭'], ['Mr Ink', 'スミさん', '墨先生'], ['Button', 'ボタン', '扣子'], ['The Mayor', '村長', '村长'], ['Pepper', 'コショウ', '胡椒'], ['Colonel', '大佐', '上校'], ['Umbrella', 'コウモリ', '雨伞'], ['Mrs Night', '夜さん', '夜太太'], ['Raisin', 'ほしブドウ', '葡萄干'], ['Boots', 'ナガグツ', '靴子'], ['Professor', '先生', '教授'], ['Coal', 'セキタン', '煤球'], ['Olive', 'オリーブ', '橄榄'], ['Captain', '船長', '船长']];

/** What people say on certain mornings of the first year; who: 0 Mother Leaf, 1 Coat-kou the peddler, 2 Ding. */
export const STORY: Record<number, [number, T][]> = {
  1: [[0, ['Stand straight, dear. You are made of straw, not sorrow.', 'しゃんと立って。わらでできてるんだから。', '站直了，你是草做的，不是愁做的。']]],
  2: [[0, ['The same sparrow, a bit braver. What it saw yesterday frightens it less today.', '同じスズメ。きのう見たものは、今日は少しこわくない。', '还是那只麻雀，胆子大了一点。昨天见过的，今天就没那么怕。']]],
  4: [[0, ['Leave a noise at home for a visit or two, and it is new again.', '一度か二度休ませれば、また新しくなる。', '停一两回不用，它又会当新鲜的怕。']]],
  6: [[2, ['A crow! Today he is called Gerald. He minds shine and eyes.', 'カラスだ！ 今日の名前はゴンザ。光るものと目がきらい。', '乌鸦！它今天叫老郭，怕反光，也怕眼睛。']], [0, ['Two kinds a day now. Beans for us, a bean for the crow.', 'これからは一日に二種類。豆はうちに、一つぶはカラスに。', '往后每天来两种。豆子归我们，一颗归乌鸦。']]],
  8: [[1, ['Every seventh evening I am at the market. Hardly worn, slightly pecked.', '七日ごとに市に出るよ。ほぼ新品。少しつつかれただけ。', '每到第七天晚上我都在市集。几乎全新，只被啄过几下。']]],
  11: [[0, ['Doves. Very polite. Watch the beans, not the manners.', 'キジバト。礼儀正しいけど、見るのは豆のほう。', '斑鸠来了，很有礼貌。别光看礼貌，看着豆子。']]],
  16: [[0, ['Leave the wagtail. She works here.', 'セキレイは追わないで。うちの働き手よ。', '别吓鹡鸰，它在这儿上班。']]],
  21: [[2, ['Geese! In a queue! They are only afraid of something BIG.', 'ガンの行列！ 大きいものだけは、こわいんだって。', '野鹅排着队来了！它们就怕个头大的。']]],
  22: [[0, ['The pumpkin field is yours, too. This is Bundle. One coat cannot hang on two poles.', 'かぼちゃ畑もおねがい。こちらは、まるた。服は一度に一人分ね。', '南瓜地也交给你了，这是草包。一件衣服可不能同时穿在两个身上。']]],
  29: [[0, ['Summer. Everything grows, even the appetite.', '夏だね。なんでも育つ。食欲もね。', '夏天了，什么都在长，胃口也在长。']]],
  36: [[2, ['Swallows fly low when nothing flaps near them. Low is where the insects are!', 'まわりがひらひらしなければ、ツバメは低く飛ぶ。虫はそこにいる！', '身边没东西乱飘，燕子就飞得低，虫子都在低处！']]],
  43: [[1, ['Starlings only care about eyes. I happen to sell eyes.', 'ムクドリが気にするのは目だけ。目なら、うちにある。', '椋鸟只认眼睛。巧了，我正好卖眼睛。']]],
  57: [[0, ['Autumn, and the apple field. Uncle will stand there. He turns his head by himself. Do not ask.', '秋だ。りんご畑には、おじさんが立つよ。首は勝手に回る。わけは聞かないで。', '秋天了，果园也开了。那儿站的是大伯，他自己会转头，别问为什么。']]],
  64: [[1, ['A magpie that stays takes something shiny for a day. No refunds from birds.', 'カササギは、いすわると光るものを一日借りる。鳥の返品はお断り。', '喜鹊要是坐下来，会借走一样亮东西，第二天还。鸟退的货我不收。']]],
  71: [[2, ['Shh. An owl. It wants dark and quiet, and a shoulder.', 'しーっ、フクロウ。暗くて静かな肩がほしいんだって。', '嘘，猫头鹰。它要暗，要静，还要一个肩膀。']]],
  85: [[0, ['Winter. Fewer birds, emptier bellies.', '冬だよ。鳥はへって、おなかはもっとへっている。', '冬天，鸟少了，肚子更空了。']]],
  92: [[0, ['The geese are back. One of them eats like three others.', 'ガンが帰ってきた。一羽で三羽分、食べるよ。', '野鹅回来了，一只的饭量顶别人三只。']]],
  106: [[2, ['Seven more days, then all scarecrows go for a walk. Dress ours nicely!', 'あと七日で、かかしの行列。おしゃれさせてね！', '再过七天，稻草人要一起出门走走。给咱们的打扮好看点！']]],
};
export const SECOND: [number, T][] = [[2, ['He bowed! And he has brought two children! One minds flutter and smell, the other only size.', 'おじぎした！ 子どもを二羽つれてる！ 一羽はひらひらとにおい、もう一羽は大きさだけがこわい。', '它鞠躬了！还带来两个孩子！一个怕飘和怪味，另一个只怕大的。']], [0, ['Frighten the child, and the crow leaves with it. The other birds have changed their minds over the winter, too. Look again.', '子どもがにげれば、親もついて行く。ほかの鳥も、冬のあいだに気が変わったみたい。もう一度よく見て。', '吓着孩子，大的也会跟着走。别的鸟过了一冬，怕的东西也换了，重新看看吧。']]];
export const LEAF: T[] = [['Nothing left but the stalks. Take this, for three days.', 'のこったのは、くきだけ。これを三日、貸してあげる。', '只剩秆子了。这个借你用三天。'], ['Every field has such a week.', 'どの畑にも、こんな週はある。', '哪块地都有这样的一个星期。']];
export const COAT: T[] = [['Hardly worn. Slightly pecked.', 'ほぼ新品。少しつつかれただけ。', '几乎全新，只被啄过几下。'], ['Mirrors? For a turnip field? Excellent taste.', 'カブ畑に鏡？ いい趣味だ。', '萝卜地挂镜子？有眼光。'], ['No refunds from birds.', '鳥の返品はお断り。', '鸟退的货我不收。'], ['The moths swear they never touched it.', '虫はくってないと、虫が言ってる。', '虫子发誓没咬过它。'], ['It fits anyone without knees.', 'ひざのない人なら、だれでも合う。', '没有膝盖的，穿着都合身。'], ['I wore it myself. Birds stayed away. So did friends.', '自分でも着てみた。鳥は来ない。友だちも来ない。', '我自己穿过，鸟不来，朋友也不来。'], ['Last one. Until next week.', 'さいごの一つ。来週まではね。', '最后一件，下星期才会再有。'], ['For you, the same price as for everybody.', 'あなただけに、みんなと同じ値段。', '给你个价，和大家一样。']];
export const DING: T[] = [['Today he is called {0}.', '今日の名前は{0}。', '它今天叫{0}。'], ['{0} looked at me sideways!', '{0}が、横目で見た！', '{0}斜着眼看我！'], ['Good morning, {0}!', 'おはよう、{0}！', '早上好，{0}！']];
export const DECOR: T[] = [['Bench', '長いす', '长椅'], ['Well', '井戸', '石井'], ['Lights', '豆電球', '灯串'], ['Letter box', 'ポスト', '邮箱'], ['Flower bed', '花だん', '花坛'], ['Bird house', '巣箱', '鸟屋'], ['Signpost', '道しるべ', '路牌'], ['Swing', 'ぶらんこ', '秋千'], ['Bird bath', '水飲み', '石水盆'], ['Windmill', '小さな風車', '小风车'], ['Bonfire', 'たき火', '篝火'], ['Street lamp', '街灯', '路灯']];
