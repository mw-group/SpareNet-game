// Every text of the game, written for each language by itself.
import type { Line } from './ui';

export const T = {
  title: ['Room for One Crab', 'やどかり、また引っこし', '寄居蟹又要搬家'], under: ['You grow. The shell doesn\'t. Pack what fits.', '体は大きくなる。殻はならない。', '身子会长，壳不会。'],
  start: ['Come in', 'おじゃまします', '进去看看'], go: ['Go on', 'つづきから', '接着住'], street: ['Shell Street', '貝がら通り', '贝壳街'], how: ['How it works', 'あそびかた', '怎么玩'],
  brave: ['brave', '勇気', '勇'], neat: ['neat', 'きちんと', '细'], friendly: ['friendly', 'なかよし', '亲'], dreamy: ['dreamy', 'ゆめ', '梦'],
  need: ['Wants {1} {0} marks', '「{0}」が{1}こ、ほしい', '要 {1} 点“{0}”'], roomLeft: ['and {0} empty cells', 'と、空き{0}マス', '还要空 {0} 格'],
  pick: ['The tide brought three. Keep one.', '潮が三つ、はこんできた。ひとつだけ。', '潮水送来三样，留一样。'], pick1: ['Something came in with the tide.', '潮に、なにか流れてきた。', '潮水冲来一样东西。'],
  drag: ['Drag the lamp next to the bed.', 'ランプを、ベッドのとなりへ。', '把小灯拖到床边。'], twice: ['Things next to the bed count twice.', 'ベッドのとなりは、二倍。', '挨着床的，算两倍。'], nail: ['One more, next to the bed.', 'もうひとつ、ベッドのとなりへ。', '再来一样，也放到床边。'],
  turn: ['Tap a thing to turn it.', 'タップで、まわせる。', '点一下东西，它就转个方向。'], turnK: ['R turns it.', 'Rキーで、まわせる。', '按 R 转方向。'],
  wait: ['One more tide', 'もう一回、潮を待つ', '再等一次潮水'], waitAsk: ['It will want something back: {0}', 'かわりに、{0}をもっていく。', '潮水不会白来，要卷走{0}。'], waitFree: ['This one is free.', '今回は、ただ。', '这一次不用赔。'],
  not: ['Not these', 'これじゃない', '不要这三件'], run: ['Move out!', '引っこし！', '搬家！'], undo: ['Undo', 'もどす', '撤回'], paint: ['Paint', 'ぬる', '刷花纹'], painted: ['New coat', 'ぬりたて', '刚刷过'],
  gone: ['The tide took {0}.', '{0}は、潮がもっていった。', '{0}被潮水卷走了。'], full: ['It does not fit there.', 'そこには、入らない。', '那儿放不下。'], stuckTurn: ['No room to turn.', 'まわす場所がない。', '这儿转不开。'],
  short: ['He counted the claw marks twice. {0} short.', '爪のしるしを二回かぞえた。{0}たりない。', '他把爪印数了两遍，还差 {0} 个。'], shortRoom: ['It is full. {0} cells should stay empty.', 'いっぱいだ。{0}マスは空けておく。', '太满了，要空出 {0} 格。'], ready: ['That will do. The next shell is waiting.', 'これなら、だいじょうぶ。次の殻が待っている。', '够了。下一个壳在等着。'],
  mouth: ['At the door', '入り口', '壳口'], poor: ['Not enough sand.', '砂がたりない。', '亮沙不够。'],
  pack: ['Drag up what comes along.', 'もっていくものを、上へ。', '要带走的，拖到上面。'], newHome: ['Next: {0}', 'つぎ：{0}', '新家：{0}'], old: ['Stays here', 'おいていく', '留在这儿'], off: ['Off we go', '出発', '出发'], ask: ['Leave these for the next crab?', 'これは、次の子にゆずる？', '这些就留给下一位？'], askAll: ['Nothing stays behind. Go?', 'のこすものは、ない。行く？', '什么都不留下。走吗？'], yes: ['Yes. Run!', 'うん。走れ！', '好。快跑！'], no: ['Wait', 'まって', '等等'], fog: ['After that? Fog.', 'その先は、霧のなか。', '再往后，雾里看不清。'],
  skip: ['Tap to skip', 'タップでとばす', '点一下跳过'], moved: ['{0} has moved in.', '{0}が、引っこしてきた。', '{0}搬进来了。'], sent: ['from {0}', '{0}より', '{0}托来的'],
  sand: ['Bright sand', 'ひかる砂', '亮沙'], best: ['Best here: {0}', 'ここの最高：{0}', '这儿的最高点数：{0}'], again: ['Move out from here again', 'ここから、もう一度', '从这儿重新搬一次'], album: ['Neighbours met: {0} of 55', '会った住人：{0}／55', '见过的房客：{0} / 55'], empty: ['Nobody lives here yet.', 'まだ、だれもいない。', '还没有人住。'], here: ['Here he lives now.', 'いま住んでいるところ。', '他现在住这儿。'],
  end1: ['A few cells are still empty.', '使っていないマスが、いくつかある。', '还空着几格。'], end2: ['Knock, knock.', 'とん、とん。', '咚，咚。'], end3: ['It is {0}, one size bigger. And it has brought {1}.', '{0}だ。ひとまわり大きくなって、{1}をもってきた。', '是{0}，长大了一号，还把{1}带回来了。'], end3b: ['It is {0}, one size bigger. “I only came to say thank you.”', '{0}だ。ひとまわり大きくなって。「お礼が言いたくて」', '是{0}，长大了一号：“我就是来说声谢谢。”'], end4: ['There is a little room left. On purpose.', 'すこしだけ空けてある。わざとね。', '还空着一点地方。特意的。'], photo: ['{0} lived in all twelve homes with him.', '{0}は、十二の家にずっといっしょだった。', '{0}陪他住遍了十二个家。'],
  paused: ['Tide out', 'ひとやすみ', '歇一会儿'], resume: ['Go on', 'つづける', '接着来'], quit: ['To the street', '通りへ', '回街上'], back: ['Back', 'もどる', '返回'],
  h1: ['The tide brings three things. Keep one, twice in every home.', '潮が三つはこんでくる。ひとつえらぶ。ひとつの家で、二回。', '潮水冲来三样，留一样。每个家有两次。'], h2: ['Drag them into the shell. Next to the bed they count twice. A tap turns them.', '殻のなかへドラッグ。ベッドのとなりは二倍。タップでまわる。', '拖进壳里。挨着床算两倍，点一下转方向。'], h3: ['Enough claw marks, and he dares to move. Only what fits into the new shell comes along.', 'しるしがそろえば、引っこせる。もっていけるのは、新しい殻に入るものだけ。', '爪印够了，他就敢搬家。新壳装得下的，才带得走。'], h4: ['You may wait for more tides. Each takes one thing that is not beside the bed.', '潮は、もっと待ってもいい。そのたび、ベッドにふれていないものが、ひとつ消える。', '可以再等潮水。每等一次，会卷走一件没挨着床的。'], keys: ['Arrows and Enter pick up and put down, R turns, Backspace undoes. Pad: A, X, B.', '矢印とEnterでもつ・おく。Rでまわす。Backspaceでもどす。パッドはA、X、B。', '方向键和回车拿起、放下，R 转，退格撤回。手柄是 A、X、B。'],
} satisfies Record<string, Line>;
export const KINDS: Line[] = [T.brave, T.neat, T.friendly, T.dreamy];

export const HOMES: Record<string, [name: Line, arrive: Line]> = {
  winkle: [['Periwinkle', 'タマキビ', '滨螺'], ['It is not cold. He is only curled up.', '寒くない。まるまってるだけ。', '不冷。他只是缩着。']],
  whelk: [['Dog whelk', 'ムシロガイ', '织纹螺'], ['Two corners are missing. Who took them?', '角がふたつない。だれがもってったの。', '缺了两个角。谁拿走了？']],
  moon: [['Moon snail', 'タマガイ', '玉螺'], ['A hall! He has a hall now.', 'ろうかだ。家にろうかがある。', '有走廊了！家里有走廊了！']],
  turret: [['Auger shell', 'タケノコガイ', '锥螺'], ['Everything he owns has rolled to the left.', 'もちものが、みんな左へころがった。', '家当全滚到左边去了。']],
  coconut: [['Half a coconut', 'ヤシの実の半分', '裂开的椰壳'], ['It is not a shell. Do not tell anybody.', '貝じゃない。ないしょだよ。', '这不是螺。别说出去。']],
  turban: [['Turban shell', 'サザエ', '蝾螺'], ['It smells of soup. He decided not to ask.', 'スープのにおいがする。きかないことにした。', '有股汤味儿。他决定不问。']],
  teacup: [['Old teacup', '古いティーカップ', '旧茶杯'], ['Corners! Real corners!', '角だ！　ほんとうの角だ！', '方的！终于是方的！']],
  conch: [['Conch', 'マガキガイ', '凤螺'], ['The roof slopes. So does the bed.', '屋根がななめ。ベッドもななめ。', '屋顶是斜的，床也是斜的。']],
  trumpet: [['Toy trumpet', 'おもちゃのラッパ', '玩具喇叭'], ['When he snores, the beach dances.', 'いびきをかくと、浜がおどりだす。', '他一打呼噜，沙滩上就跳舞。']],
  triton: [['Triton', 'ホラガイ', '法螺'], ['Behind him there is a whole street by now.', 'うしろには、もう通りがひとつできている。', '身后已经排出一条街了。']],
  lampshade: [['Glass lampshade', 'ガラスのランプシェード', '玻璃灯罩'], ['One can see right in. The whole street came to look.', '中がまる見え。通りじゅうが見にきた。', '外面看得一清二楚，整条街都来参观。']],
  great: [['Giant triton', '大ホラガイ', '大法螺'], ['So big. He says good night twice, once for each end.', '広い。おやすみを、両はしに一回ずつ言う。', '太大了。睡前要说两遍晚安，一头一遍。']],
};
export const GOODS: Record<string, [name: Line, past: Line]> = {
  bed: [['his bed', 'ベッド', '床'], ['A bed. It goes wherever he goes.', 'ベッド。どこへでも、いっしょ。', '床。人到哪儿，它到哪儿。']],
  lamp: [['the stone lamp', '石のランプ', '小石灯'], ['Lit since the last eclipse.', '前の日食から、つけっぱなし。', '上回日食以后就没灭过。']], bead: [['the glass bead', 'ガラス玉', '玻璃珠'], ['Won in a game nobody remembers.', 'だれもおぼえていない勝負で、もらった。', '赢来的。赢了什么，没人记得。']], nail: [['the ship\'s nail', '船のくぎ', '船钉'], ['Held a ship together. The rest is history.', '船をひとつ、とめていた。むかしの話。', '钉过一条大船。都是从前的事了。']],
  cork: [['the cork', 'コルク', '软木塞'], ['Cannot sink. Has tried.', 'しずめない。ためしたことはある。', '沉不下去。它试过。']], thimble: [['the thimble', '指ぬき', '顶针帽'], ['Protected one thumb for forty years.', '親指を一本、四十年まもった。', '护了一根大拇指四十年。']], comb: [['the fishbone comb', '魚の骨のくし', '鱼骨梳'], ['For people with hair.', '毛のある人むけ。', '给有头发的人用的。']],
  cap: [['the bottle-cap shield', '王冠のたて', '瓶盖盾'], ['Has stopped a sandstorm. A small one.', '砂あらしをふせいだ。小さいやつを。', '挡过沙暴。挺小的那种。']], yarn: [['the ball of yarn', '毛糸玉', '棉线团'], ['One end of it is still at sea.', '片はしは、まだ海のなか。', '另一头还在海里。']], stamp: [['the old stamp', '古い切手', '旧邮票'], ['Was meant to go to Brazil.', 'ほんとうは、ブラジルへ行くはずだった。', '本来是要去巴西的。']],
  abacus: [['the counting beads', 'そろばん玉', '算盘珠'], ['Three and four make seven. It is sure.', '三たす四は七。自信がある。', '三加四等于七。它敢保证。']], conch: [['the horn', 'ほら貝の笛', '海螺号'], ['Calls everybody. Nobody comes.', 'みんなを呼ぶ。だれも来ない。', '一吹全都听见，一个也不来。']], crayon: [['half a crayon', 'クレヨンの半分', '半截蜡笔'], ['The other half became a sunset.', 'もう半分は、夕やけになった。', '另外半截画成了晚霞。']],
  peg: [['the clothes peg', '洗たくばさみ', '木夹子'], ['Once held an elephant. On a shirt.', 'ゾウをつかまえた。シャツの柄の。', '夹住过一头大象。衬衫上印的。']], sandglass: [['the sandglass', '砂時計', '沙漏'], ['Full of cousins, says the beach.', '砂浜いわく「なかは、みんな親せき」。', '沙滩说，里面全是亲戚。']], soldier: [['the tin soldier', 'すずの兵隊', '锡兵'], ['Still waiting for the order to sit down.', '「すわれ」の命令を、まだ待っている。', '还在等“稍息”的口令。']],
  bowl: [['the shell bowl', '貝の器', '贝壳碗'], ['Was somebody\'s front door.', 'だれかの、玄関だった。', '原来是谁家的大门。']], button: [['the button table', 'ボタンのテーブル', '纽扣桌'], ['Four seats, all of them holes.', '席は四つ。ぜんぶ穴。', '四个座位，全是洞。']], spoon: [['the teaspoon', 'ティースプーン', '茶匙'], ['Eight years in a restaurant. Stirring department.', '食堂に八年つとめた。まぜる係。', '在餐厅干过八年，搅拌部。']],
  quill: [['the quill', '羽ペン', '羽毛笔'], ['Wrote two letters. Sent one.', '手紙を二通書いた。出したのは一通。', '写过两封信，寄了一封。']], scope: [['the kaleidoscope', '万華鏡', '万花筒'], ['Has never seen the same thing twice.', 'おなじものを、二度見たことがない。', '没见过两样相同的东西。']], bell: [['the bell', 'すず', '铃铛'], ['Needs a little room, or it only mumbles.', 'まわりに空きがないと、もごもご言うだけ。', '旁边得留点空，不然只会嘟囔。']],
  compass: [['the compass', '方位磁石', '指南针'], ['North is there. It insists.', '北は、あっち。ゆずらない。', '北在那边。它很坚持。']], starfish: [['the starfish rug', 'ヒトデのじゅうたん', '海星毯'], ['It is asleep. Probably.', '寝ているだけ。たぶん。', '它只是睡着了。大概。']], coral: [['the coral branch', 'サンゴの枝', '珊瑚枝'], ['A bit of everything, like a good market.', 'いろいろ、すこしずつ。いい市場みたい。', '什么都有一点，像个好集市。']],
  bridge: [['the violin bridge', 'バイオリンのこま', '小提琴琴桥'], ['Still hums when it rains.', '雨がふると、まだ鳴る。', '下雨天还会哼。']], kite: [['the kite\'s tail', 'たこのしっぽ', '风筝尾巴'], ['The kite went on without it.', 'たこは、おいて行ってしまった。', '风筝没等它，自己飞走了。']], lens: [['the magnifying glass', '虫めがね', '放大镜'], ['Makes small worries bigger.', '小さな心配を、大きくする。', '能把小心事放得很大。']],
  tower: [['the model lighthouse', '灯台の模型', '灯塔模型'], ['One moth believes in it.', '蛾が一ぴき、信じている。', '有一只蛾子信以为真。']], frame: [['the picture frame', '写真立て', '相框'], ['The people in it are still smiling.', '写真の人は、まだわらっている。', '里面的人到现在还在笑。']], anchor: [['the anchor sign', 'いかりの看板', '锚牌'], ['It hung over a door that is gone.', 'もうない店の、看板だった。', '那家店没了，招牌还在。']],
};
/** The crab, now and then. */
export const CRAB: Line[] = [
  ['“I am not hiding. I live here.”', '「隠れてない。住んでるの」', '“我没躲。我住这儿。”'], ['“It was not tight. I was being cosy.”', '「きつくなかった。くつろいでただけ」', '“不是挤，是温馨。”'], ['“Did anyone see me run?”', '「走ってるとこ、だれか見た？」', '“刚才有人看见我跑吗？”'],
  ['“I was going to move anyway.”', '「もともと、引っこす気だった」', '“我本来就想搬。”'], ['“The bed stays by me. That is a rule.”', '「ベッドは、そばに。きまりだから」', '“床得挨着我。这是规矩。”'], ['“I heard a gull. No, a small wind. No, a gull.”', '「カモメの声。いや、風。いや、カモメ」', '“有海鸥。不对，是风。不对，是海鸥。”'],
];
/** Number Eight, the young neighbour. */
export const EIGHT: Line[] = [
  ['“Is that a lamp? I\'d eat it. No? Next to the bed? Oh, that\'s clever!”', '「それランプ？　食べるの？　ちがう？　ベッドの横？　へえ、あったまいい！」', '“那是灯啊？能吃吗？不吃？放床边？哎呀，你真聪明！”'], ['“I moved nine times this week! Or eight. Once I got lost and moved into the same one.”', '「今週、九回も引っこした！　あ、八回か。一回は、迷って同じ殻にもどった」', '“我这礼拜搬了九回！不对，八回，有一回走迷了又住回去了。”'], ['“Don\'t wait for the tide, it took my door. Well, a door. I think it was yours.”', '「潮は待たないほうがいいよ、ドアもってかれた。あ、きみのドアかも」', '“别老等潮水，它把我的门卷走了。嗯……好像是你的门。”'],
  ['“Long things go along the wall. I read that. On a long thing.”', '「長いものは壁ぞいに。長いものに、そう書いてあった」', '“长的东西要靠墙放。我在一根长东西上看到的。”'], ['“You live in a coconut? Can I lick it?”', '「ヤシの実に住んでるの？　なめていい？」', '“你住椰子里？我能舔一口吗？”'], ['“I had soup in my house, too. Then I noticed it was my bath.”', '「うちにもスープがあった。よく見たら、おふろだった」', '“我家也有过汤。后来发现那是洗澡水。”'],
  ['“Square! How do you turn round in it? In squares?”', '「四角い！　中でどうやってまわるの？　四角く？」」', '“方的！你在里头怎么转身？方着转？”'], ['“The neighbours send you things? I only get sand. Mine is a different brand, though.”', '「ご近所から、とどくの？　ぼくのとこは砂だけ。ちょっとちがう砂だけどね」', '“街坊还给你捎东西？我只收到过沙子。不过跟这儿的沙子不一样。”'], ['“Blow it! Blow it! Oh. You live in it. Sorry.”', '「ふいて！　ふいて！　あ、住んでるんだ。ごめん」', '“吹一下！吹一下！哦，你住里头。对不起。”'],
  ['“I counted your street. Eleven! Or I counted one twice. Or ten times.”', '「通りの家、かぞえたよ。十一！　一軒を二回かぞえたかも。十回かも」', '“我数了你们街，十一家！也可能有一家数了两遍。或者十遍。”'], ['“I can see you! Can you see me? I\'m the one waving. No, the other one.”', '「見えるよ！　こっちも見える？　手をふってるのがぼく。ちがう、そっちじゃないほう」', '“我看得见你！你看得见我吗？挥手的那个是我。不对，另外那个。”'], ['“When you\'re done being big, can I have it?”', '「大きいのにあきたら、つぎ、ぼくね」', '“你要是大够了，下一个轮到我住啊。”'],
];
/** Tenants of the eleven old shells: a name, and what they say about their shell. */
export const TENANTS: [name: Line, line: Line][] = [
  [['Pip', 'ピコ', '小豆'], ['“It is exactly as big as me!”', '「ぴったり、ぼくの大きさ！」', '“刚好跟我一样大！”']], [['Mrs Whelk', 'ムシロさん', '织太太'], ['“I hang my hat in the missing corner.”', '「ない角に、ぼうしをかけてるの」', '“缺的那个角，我用来挂帽子。”']], [['Uncle Corridor', 'ろうかのおじさん', '走廊大叔'], ['“I walk up and down it. It is a good corridor.”', '「行ったり来たりしている。いいろうかだ」', '“我每天来回走。是条好走廊。”']],
  [['Slim', 'ほそみさん', '瘦瘦'], ['“At last a home for a crab with a figure.”', '「やっと、体形のわかる家にあえた」', '“总算有个显身材的家。”']], [['Coco', 'ココ', '可可'], ['“I ate one wall. It has grown roomier.”', '「壁を一枚食べた。広くなったよ」', '“我吃了一面墙，宽敞多了。”']], [['Old Turban', 'サザじい', '蝾爷爷'], ['“Soup? What soup? I smell nothing.”', '「スープ？　なんのことかね。におわんよ」', '“汤？什么汤？我没闻见。”']],
  [['Miss Saucer', 'ソーサー嬢', '碟子小姐'], ['“Tea is at four. Bring your own water.”', '「お茶は四時。お湯は、ご持参で」', '“四点喝茶，水请自带。”']], [['Slope', 'ナナメ', '斜斜'], ['“I sleep standing up. By accident.”', '「立ったまま寝てる。ぐうぜんね」', '“我站着睡。不是故意的。”']], [['Toot', 'プープー', '嘟嘟'], ['“Sorry about this morning. And last night. Toot.”', '「けさは、ごめん。ゆうべも。プー」', '“早上对不起，昨晚也对不起。嘟。”']],
  [['The Captain', '船長', '船长'], ['“From up here I can see my old house!”', '「ここから、前の家が見えるぞ！」', '“从这儿能看见我从前的家！”']], [['Lucy Glass', 'ルーチェ', '玻璃露露'], ['“Everybody waves. I wave back all day.”', '「みんなが手をふるの。一日じゅう、ふりかえしてる」', '“人人都朝我挥手，我挥回去，挥了一整天。”']],
];
/** What they are like depends on what was left for them: brave, neat, friendly, dreamy, or nothing. Two sentences each. */
export const MANNERS: Line[][] = [
  [['“Halt! Who goes there? Oh. Go on, then.”', '「止まれ！　だれだ！　……あ、どうぞ」', '“站住！什么人？……哦，过吧。”'], ['“I piled up nine pebbles. Nothing has attacked us since.”', '「小石を九つ積んだ。それから一度も、おそわれていない」', '“我在门口堆了九块石子，之后再没人来犯。”'], ['“{0} stands by the door. We take turns being brave.”', '「{0}は戸口に。勇気は、かわりばんこ」', '“{0}放在门口。我俩轮着勇敢。”']],
  [['“Wipe your feet. All of them.”', '「足をふいて。ぜんぶ」', '“擦擦脚。每一只。”'], ['“I swept the beach today. Tomorrow the other half.”', '「きょうは浜をはいた。あしたは、のこり半分」', '“今天把沙滩扫了，明天扫另一半。”'], ['“{0} is polished every morning. You may look, not touch.”', '「{0}は毎朝みがいてます。見るだけね」', '“{0}我每天早上擦一遍。只许看，不许摸。”']],
  [['“Come in, come in! There are three of us already.”', '「はいって、はいって！　もう三人いるけど」', '“进来进来！里头已经有三位了。”'], ['“Stay for supper. We do not know what it is yet.”', '「ごはん食べてって。なにかは、まだわからない」', '“吃了晚饭再走。吃什么还没定。”'], ['“Everybody loves {0}. I think they come for that.”', '「みんな{0}が大すき。目あては、たぶんそれ」', '“人人都喜欢{0}，我看都是冲它来的。”']],
  [['“Shh. The moon is about to say something.”', '「しっ。月が、なにか言うところ」', '“嘘，月亮要说话了。”'], ['“I have named all the waves. They keep leaving.”', '「波に、ぜんぶ名まえをつけた。みんな帰っちゃう」', '“我给每个浪都起了名字，可它们老是走。”'], ['“At night I look at {0} until it becomes something else.”', '「夜は{0}をながめるの。べつのものに見えてくるまで」', '“夜里我盯着{0}看，看到它变成别的东西。”']],
  [['“Look at all this space!”', '「見て、この広さ！」', '“瞧瞧，多宽敞！”'], ['“I had a spoon once. We parted as friends.”', '「昔スプーンがいてね。円満に別れたよ」', '“我有过一把勺子，好聚好散。”'], ['“Come in, come in. Sit on the floor. All of it.”', '「どうぞどうぞ。床に、すきなだけすわって」', '“请进请进，地上随便坐，哪儿都行。”']],
];
