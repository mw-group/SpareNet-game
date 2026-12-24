// All words, each language written for itself.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('Not Next to Each Other', 'はなれて座って', '坐开一点'), tagline: l('Two is company. Three is forty minutes about pickles.', '三人そろうと、もう芝居どころじゃない。', '两个安静，三个就聊到散场。'),
  start: l('Open the doors', '開場', '开门迎客'), back: l('Back', 'もどる', '返回'), go: l('Go on', 'つづける', '接着来'), again: l('Open the doors again', 'もういちど開場', '再开一次门'), next: l('Next show', 'つぎの芝居', '下一场'), map: l('The hallway', 'ろうかへ', '回走廊'), rest: l('A short break', 'ひとやすみ', '歇一会儿'),
  first: l('Tap a seat', '席をえらんで', '点一个座位'), three: l('Three in a row will chat', '三人つながると、しゃべりだす', '三个连上就会聊起来'), wait: l('Would you wait here?', 'こちらで少々お待ちを', '您先在这儿坐会儿'), waitHow: l('Tap the bench to let someone wait', 'ベンチをさわると、待ってもらえる', '点长凳，请人先坐着等'), call: l('Now find a seat', 'では、お席へ', '来，给您找个座'), none: l('No seat for this one', 'お席が、ありません', '没有合适的位子了'), hat: l('Nobody sits behind the hat', '帽子のうしろは空けて', '帽子后面坐不了人'), pair: l('Side by side, please', 'となりどうしで', '要并肩的两个位子'), kid: l('First two rows only', '前の二列だけ', '只坐前两排'), aisle: l('Across the aisle is far enough', '通路をはさめば、だいじょうぶ', '隔着过道就不算挨着'), chat: l('Off they go, still talking', 'しゃべりながら、出ていった', '聊着聊着就出去了'), benchfull: l('The bench is full', 'ベンチは、いっぱい', '长凳坐满了'), filled: l('Every seat is taken. Curtain up?', '満席です。幕をどうぞ', '坐满了，可以开幕了'), enough: l('No seat for this one. You may raise the curtain', 'この方の席はなし。もう開演できます', '这位没座了。人已经够，可以开幕'), last: l('Everybody is in. Raise the curtain?', 'みなさん入りました。幕をあける？', '人都进来了，开幕吗？'), sorry: l('Sorry, not tonight', '今夜は、ごめんなさい', '对不住，请回吧'),
  up: l('Curtain up!', '開演です', '开幕！'), full: l('A full house!', '大入り！', '满堂彩！'), few: l('Too many empty chairs', '空席が、めだちます', '空位子太多了'), missing: l('# more would do', 'あと # 人で、足りた', '再坐 # 位就够了'), sat: l('# seated', '# 人 着席', '坐了 # 位'), best: l('Best: #', 'これまで: # 人', '最多坐过 # 位'), raise: l('Raise the curtain', '幕をあける', '开幕'), skip: l('Tap to go on', 'さわると、つづく', '点一下继续'),
  repairs: l('Repairs', '手入れ', '修戏院'), cost: l('# tickets', '切符 # 枚', '票钱 #'), have: l('Done', 'できました', '修好了'), curtains: l('Curtains', 'どんちょう', '幕布'), curtain: l('# tickets each', '一枚、切符 #', '每幅票钱 #'), extra: l('Extra evening', '追加公演', '加座'), extraOn: l('New: the same shows, the guests in another order.', 'あたらしい目あて：おなじ芝居、お客さんの順番はべつ。', '新的玩法“加座”：同一出戏，客人换个次序来。'), usual: l('As before', 'いつもの順', '照原来的'), chalkOn: l('Tap an empty seat to mark it', '空いた席に、しるしをつける', '在空位上画记号'), sheetOn: l('Where they sat last time', 'まえの席', '上一回的坐法'),
  own: l('My own evening', 'じぶんの公演', '自己排一场'), rows: l('Rows', '列', '排'), cols: l('Seats', '席', '座'), pairs: l('Pairs', 'ふたり連れ', '并肩的'), hats: l('Hats', '帽子', '高帽'), kids: l('Children', '子ども', '小孩'), aisleOf: l('Aisle', '通路', '过道'), fams: l('Families', '家族', '几家'), other: l('Other guests', 'お客さんを入れかえ', '换一批客人'), test: l('Rehearse', 'けいこする', '先排练一遍'), testing: l('Rehearsing', 'けいこ中', '正在排练'), found: l('An usher seated #', '案内係は # 人すわらせた', '带位员坐下了 # 位'), play: l('Open the doors', '開場', '开门'), night: l('Tonight', '今夜', '今晚'),
  end: l('That night, nobody talked', 'その夜は、だれもしゃべらなかった', '那一晚，没有人聊天'), endText: l('They stood up and sat down again, all mixed, three in a row and more. They were looking at you. Take a bow.', '立ちあがって、もういちど座った。三人も四人もまざって。みんな、きみを見てる。おじぎを。', '他们站起来，又混着坐成一片，三个四个连着的都有。他们都看着你。鞠个躬吧。'), yes: l('Take a bow', 'おじぎする', '鞠躬'), signs: l('+ - < > / × 0 1 2 3 4 5 6 7 8 9', '＋－', '＋－'),
};
export const REPAIR: Record<string, { name: Line; text: Line }> = {
  lamp: { name: l('Lamp in the hall', '玄関のあかり', '门厅的灯'), text: l('See five guests ahead instead of three.', '五人先まで見える。', '后面的客人，看得见五位。') }, chalk: { name: l('Usher\'s chalk', '案内係のチョーク', '带位的粉笔'), text: l('Mark empty seats for a family.', '空席に、どの家の席かしるす。', '在空位上画记号，留给哪家。') }, chairs: { name: l('Talking chairs', '話すいす', '会说话的座位'), text: l('A seat only one family can take shows whose it is.', '一家しか座れない席は、その家の色になる。', '只剩一家能坐的位子，椅背变成那家的颜色。') }, sheet: { name: l('Old programme', '古いプログラム', '旧节目单'), text: l('Shows where everyone sat last time.', 'まえに、だれがどこに座ったか。', '印着这一场上一回的坐法。') }, book: { name: l('Playwright\'s book', '芝居の台本', '排戏的本子'), text: l('Put on an evening of your own.', 'じぶんで、一晩をつくる。', '自己定排数和客人，排一场。') },
};
/** Twenty-four plays: what is on the poster, and the two lines the players say. */
export const PLAYS: { name: Line; a: Line; b: Line }[] = [
  { name: l('The Talking Aubergine', 'しゃべるナス', '会说话的茄子'), a: l('It says it is not ripe.', 'まだ食べごろじゃないって。', '它说它还没熟。'), b: l('They all say that.', 'みんな、そう言うのよ。', '个个都这么说。') },
  { name: l('Three Barbers', '三人の床屋', '三个理发师'), a: l('Who cuts the barbers\' hair?', '床屋の髪は、だれが切る？', '理发师的头谁来剃？'), b: l('That is why there are three.', 'だから三人いるんだ。', '所以才要三个。') },
  { name: l('The Mountain That Would Not Move', 'うごかない山', '搬不走的山'), a: l('Push!', 'おせ！', '使劲推！'), b: l('It has just sat down.', 'いま座ったところだって。', '它说刚坐下。') },
  { name: l('Two Pots', 'ふたつの鍋', '两口锅'), a: l('Yours boils faster.', 'そっちのほうが、早くわく。', '你那口开得快。'), b: l('Stop looking at mine.', 'うちの鍋を見ないで。', '别老看我家的锅。') },
  { name: l('Crossing the River', '川をわたる', '过河'), a: l('Is it deep?', '深いですか？', '水深不深？'), b: l('Only in the middle.', 'まんなかだけ。', '就中间深。') },
  { name: l('Uncle\'s Ear', 'おじさんの耳', '大伯的耳朵'), a: l('Uncle! Dinner!', 'おじさん！ ごはん！', '大伯！吃饭！'), b: l('Thinner? Thank you.', 'ごめん？ いいよ、いいよ。', '吃蒜？我不吃蒜。') },
  { name: l('A Borrowed Umbrella', 'かりた傘', '借伞'), a: l('I came to bring it back.', '傘を返しに来ました。', '我来还伞。'), b: l('Now? It is raining.', 'いま？ ふってますよ。', '现在还？外头下着呢。') },
  { name: l('Wedding on a Boat', '船の上の婚礼', '船上的婚礼'), a: l('Do you take this man?', 'この人を夫としますか。', '你愿意吗？'), b: l('Ask me on land.', '陸で聞いてください。', '上了岸再问我。') },
  { name: l('The Hat Trick', '帽子の手品', '帽子戏法'), a: l('Nothing in the hat!', '帽子はからっぽ！', '帽子里什么也没有！'), b: l('I am not nothing.', 'からっぽとは、しつれいな。', '谁说我什么也不是。') },
  { name: l('Trouble of a Tall Man', 'のっぽの悩み', '高个子的烦恼'), a: l('How is the weather up there?', '上の天気は、どう？', '上头天气怎么样？'), b: l('I hear only that.', 'それしか聞かれない。', '人人就问我这一句。') },
  { name: l('One Pair of Socks', 'くつした一足', '一双袜子'), a: l('They do not match.', '色がちがう。', '这两只不是一双。'), b: l('They have been together nine years.', 'もう九年、いっしょです。', '它们在一起九年了。') },
  { name: l('A Winter Without Snow', '雪のふらない冬', '不下雪的冬天'), a: l('Shall we wait for snow?', '雪を待とうか。', '再等等雪？'), b: l('I cannot wait much longer.', 'ぼくは、もう待てない。', '我可等不了多久了。') },
  { name: l('Bear Goes to School', 'こぐま、学校へ', '小熊上学'), a: l('What did you learn?', 'なにを習った？', '今天学了什么？'), b: l('That school is in winter.', '学校は、冬にもあるって。', '冬天也要上学。') },
  { name: l('The Candy Trial', '飴のさいばん', '糖果审判'), a: l('Who ate the witness?', '証人を食べたのは、だれ？', '是谁把证人吃了？'), b: l('It was sweet of him to come.', 'あまい証人でした。', '那位证人，嘴很甜。') },
  { name: l('The General Is Lost', '将軍、道にまよう', '将军迷路'), a: l('Ask someone the way.', '道を聞きましょう。', '找个人问路吧。'), b: l('A general never asks. Attack that tree.', '将軍は聞かぬ。あの木をせめろ。', '将军不问路。攻下那棵树。') },
  { name: l('Whose Hen Is It?', 'だれのニワトリ', '谁家的鸡'), a: l('The hen is mine.', 'ニワトリは、うちのだ。', '鸡是我家的。'), b: l('Then the eggs are for you to clean.', 'では、庭のそうじも、そちらで。', '那院子也归你家扫。') },
  { name: l('Moon in the Well', '井戸の月', '井底月亮'), a: l('The moon fell in!', '月がおちた！', '月亮掉井里了！'), b: l('Again? Fetch the bucket.', 'また？ おけ、持ってきて。', '又掉了？拿桶来。') },
  { name: l('Three Rains', '三度の雨', '三场雨'), a: l('It stopped.', 'やんだ。', '停了。'), b: l('That was only the second.', 'いまのは、まだ二度目。', '这才第二场。') },
  { name: l('Bread at Midnight', '真夜中のパン', '半夜的面包'), a: l('Who is baking at this hour?', 'こんな時間に、だれが？', '这么晚谁在烤面包？'), b: l('Somebody honest. Smell it.', 'いい人だよ。においで分かる。', '好人。你闻闻。') },
  { name: l('The Man Who Slept Standing', '立って寝る男', '站着睡觉的人'), a: l('Is he asleep?', '寝てるの？', '他睡着了？'), b: l('He is the night guard.', '夜の見はりです。', '他是值夜班的。') },
  { name: l('North Shop, South Shop', '北の店、南の店', '南北铺子'), a: l('Everything half price!', 'ぜんぶ半額！', '全场半价！'), b: l('Here too. Twice.', 'うちは、半額の半額！', '我家半价再半价！') },
  { name: l('Sixteen Couples', '十六組', '十六对'), a: l('Which one is mine?', 'わたしの相手は、どれ？', '哪个是我家那位？'), b: l('The one looking for you.', 'きみをさがしてる人。', '正找你的那个。') },
  { name: l('One Hundred Hats', '帽子が百こ', '一百顶帽子'), a: l('Nobody needs a hundred hats.', '百こも、いらないでしょう。', '谁用得着一百顶帽子。'), b: l('That is why I am selling them.', 'だから売ってるんです。', '所以我才卖啊。') },
  { name: l('New Year\'s Eve', '大みそか', '跨年'), a: l('Ten, nine, eight...', '十、九、八……', '十、九、八……'), b: l('Slower. I like this one.', 'ゆっくりね。いい年だったから。', '慢点数，今年挺好的。') },
];
/** What the usher, the aunt and the owner say between the evenings. */
export const BEAN: Line[] = [l('This way. No, not that way.', 'こちらへ。あ、そっちじゃなくて。', '这边请。哎，不是那边。'), l('They are lovely, two at a time.', '二人ずつなら、いい人たちなんです。', '一次来两个，都是好人。'), l('I dream in seat numbers.', '夢にも座席番号が出ます。', '我做梦都在数座位。')];
export const TOLD: { who: 'aunt' | 'owner'; text: Line }[] = [
  { who: 'owner', text: l('An empty seat claps very badly.', '空席は、拍手がへたでね。', '空椅子不会鼓掌。') }, { who: 'aunt', text: l('Is that my cousin? COUSIN!', 'あれ、いとこじゃない？ いとこー！', '那不是我表妹吗？表妹——！') }, { who: 'aunt', text: l('I am not talking. I am whispering loudly.', 'しゃべってないわよ。大きめのひそひそよ。', '我没说话，我这是悄悄话，嗓门大点。') }, { who: 'owner', text: l('Sixty years ago they fell out over how a play ended.', '六十年まえ、芝居の結末でけんかしたんだ。', '六十年前，为一出戏的结局吵翻的。') }, { who: 'aunt', text: l('Somebody passed me melon seeds. A Blue one!', 'たねを回してくれたの。青いマフラーの人がよ！', '有人给我递瓜子，还是蓝围巾那家的！') }, { who: 'owner', text: l('Sixty years. Same argument.', '六十年、同じけんかだ。', '六十年了，吵的还是那出戏。') }, { who: 'aunt', text: l('Fine. But I am waving.', 'わかったわ。手だけ振るから。', '行吧，那我挥挥手总可以。') }, { who: 'owner', text: l('Leave the lights. They are still sitting.', 'あかり、消すなよ。まだ座ってる。', '灯先别关，他们还坐着呢。') },
];
export const PEOPLE: Record<string, Line> = { aunt: l('Aunt Red', '赤い家のおばさん', '贝家大姑'), owner: l('The owner', '小屋の主人', '戏院老板') };
