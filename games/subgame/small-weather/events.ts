// Small Weather: what happens in the mornings. Each language is written for itself; * stands for the cloud's name.
import { BIG, CHILD, type Effect, type Life } from './rules';
import type { Line } from './words';

export type Who = '' | 'quill' | 'tam' | 'rook' | 'low' | 'soot' | 'cloud';
export type Mood = 'plain' | 'glad' | 'joy' | 'sleep' | 'cross' | 'sad' | 'oh' | 'unsure';
export interface Choice { label: Line; then: Line; gives: Effect; mood: Mood; keep?: string }
export interface Scene { id: string; mood?: Mood; lines: [Who, Line][]; choices: Choice[]; when?: (l: Life) => boolean }

// ───────── the first morning and the two days on which it grows ─────────

export const FIRST: Scene = {
  id: 'first', mood: 'oh', lines: [
    ['', ['In the night something came in at the window. It is about as big as a pillow, and it is raining a little on your slippers.', '夜のあいだに、窓から何かが入ってきた。枕くらいの大きさで、スリッパの上に少しだけ雨を降らせている。', '夜里有什么东西从窗口进来了。它跟枕头差不多大，正往你的拖鞋上下着一点小雨。']],
    ['quill', ['A small one! They come when they are looking for a home. I am Quill, I write down the weather. I live below, and it is dripping on my desk.', 'おや、小さい雲だね。住むところを探して、入ってくるんだよ。わたしはクイル、天気を書きとめる係。下に住んでいる。机に、しずくが落ちてくるんでね。', '哟，是朵小的！它们找家的时候就会这样进来。我叫奎尔，专管记天气。我就住楼下，水正滴在我桌子上呢。']],
    ['quill', ['Thirty days, then it is grown and goes out, and will be a weather for good. Which one? That depends on you. Twice a day it wants somebody to look after it.', '三十日たてば大きくなって、外へ出ていく。そうしたら、ずっと、ひとつの天気になる。どの天気になるかは、あんた次第。一日に二回、世話をしておやり。', '三十天，它就长大了，要出门去，从此一辈子当一种天气。当哪一种？就看你了。一天照顾它两回。']],
    ['quill', ['There is no wrong weather, mind you. I have asked every one of them.', '言っておくけど、悪い天気なんて、ないからね。ひとつ残らず、聞いてみたんだ。', '先说好，没有哪种天气是不好的。我一个一个都问过了。']],
  ], choices: [],
};
export const GROW_CHILD: Scene = {
  id: 'grow1', mood: 'glad', lines: [
    ['', ['* has grown overnight. It hangs in the window frame and tries to look as if it had always been this big.', '*は、ひと晩で大きくなった。窓わくいっぱいに浮かんで、まえからこの大きさでしたよ、という顔をしている。', '一夜之间，*长大了。它挂在窗框里，努力装出一副本来就有这么大的样子。']],
    ['quill', ['There. Now one can see where it is going. Nothing is settled yet, though. It listens to everything you do.', 'ほら。どっちへ行きそうか、見えてきた。でも、まだ決まりじゃないよ。あんたのすることを、ぜんぶ聞いているからね。', '瞧，看得出它往哪边长了。不过什么都还没定。你做的每件事，它都听着呢。']],
  ], choices: [],
};
export const GROW_BIG: Scene = {
  id: 'grow2', mood: 'joy', lines: [
    ['', ['This morning * no longer fits through the door. It has been practising: there is weather in the wardrobe.', '今朝、*はもうドアを通れない。練習していたらしい。洋服だんすの中に、天気がある。', '今天早上，*已经过不了门了。它一直在练习：衣柜里有天气。']],
    ['quill', ['Eleven days still. This is the time when they decide. Do with it what you both like best.', 'あと十一日。心を決めるのは、このころさ。ふたりがいちばん好きなことを、しておやり。', '还有十一天。它们都是在这段时间里拿主意的。做你俩最喜欢做的事吧。']],
  ], choices: [],
};
export const LAST: Scene = {
  id: 'last', mood: 'unsure', lines: [
    ['', ['The last day. * stays close to you, and looks out of the window, and stays close to you.', '最後の日。*はそばにいて、窓の外を見て、またそばにもどってくる。', '最后一天。*待在你身边，看看窗外，又回到你身边。']],
  ], choices: [
    { label: ['"I will look up every day."', '「毎日、空を見あげるよ」', '“我每天都会抬头看的。”'], then: ['It thinks this over. Then it nods, as far as a cloud can nod.', '*は考えて、それからうなずいた。雲にできるかぎり。', '它想了想，点了点头，尽一朵云所能地点了点头。'], gives: { bond: 5, joy: 3 }, mood: 'glad' },
    { label: ['"Go wherever you like."', '「好きなところへ、お行き」', '“想去哪儿就去哪儿吧。”'], then: ['It gets a little bigger. Perhaps that was all it still needed.', '少しだけ、大きくなった。足りなかったのは、そのひとことだったのかもしれない。', '它又大了一点。也许它缺的就只是这句话。'], gives: { own: 6 }, mood: 'glad' },
  ],
};

// ───────── small mishaps: how it is spoken to forms it ─────────

export const DAYS_ALL: Scene[] = [
  { id: 'puddle', mood: 'unsure', lines: [['', ['There is a puddle in your bed. * hangs in the farthest corner and studies the ceiling.', 'ベッドに水たまりができている。*は一番遠いすみで、天井をながめている。', '你床上有一摊水。*挂在最远的角落里，认真地研究天花板。']]], choices: [
    { label: ['Scold it', 'しかる', '训它一顿'], then: ['It swallows the rest of the rain. You can hear it slosh.', '残りの雨を、ごくんと飲みこんだ。たぷんと音がする。', '它把剩下的雨全咽了下去，肚子里哗啦一响。'], gives: { wet: -4, wild: -2, bond: -3 }, mood: 'sad' },
    { label: ['Laugh', '笑う', '笑出来'], then: ['It laughs too. Now the pillow is wet as well.', '*も笑った。これで枕もぬれた。', '它也笑了。这下枕头也湿了。'], gives: { wet: 4, joy: 4 }, mood: 'joy' },
    { label: ['Say it is all right', 'だいじょうぶと言う', '说没关系'], then: ['It comes out of its corner and dries your ear by breathing at it.', 'すみから出てきて、耳に息をふきかけて、かわかしてくれた。', '它从角落里出来，对着你的耳朵呼气，帮你吹干。'], gives: { warm: 3, bond: 4 }, mood: 'glad' },
  ] },
  { id: 'soup', mood: 'joy', lines: [['', ['* has discovered your soup. It sits right in the steam and swells up with a happy look.', '*がスープを見つけた。湯気のまんなかにすわって、うっとり、ふくらんでいる。', '*发现了你的汤。它一屁股坐在热气里，美滋滋地鼓了起来。']]], choices: [
    { label: ['Give it the whole pot', 'なべごとあげる', '整锅都给它'], then: ['For the rest of the day it smells of leek and is deeply content.', 'その日はずっとネギのにおいがして、しあわせそうだった。', '那一整天它都有股大葱味，心满意足。'], gives: { warm: 4, wet: 3, bond: 1 }, mood: 'joy' },
    { label: ['Blow the soup cold', 'さましてしまう', '把汤吹凉'], then: ['It looks at you, then at the soup, then blows too. The soup freezes over.', 'こっちを見て、スープを見て、いっしょに吹いた。スープに氷がはった。', '它看看你，看看汤，也跟着吹。汤面结了一层冰。'], gives: { warm: -4, wild: 1, joy: 1 }, mood: 'oh' },
  ] },
  { id: 'hat', mood: 'glad', lines: [['', ['A gust, and the postman\'s cap is gone. * comes home very quickly and very innocently. There is something under it.', 'ぴゅうっと吹いて、郵便屋さんの帽子が消えた。*が、大いそぎで、すました顔で帰ってきた。体の下に、何かある。', '一阵风，邮递员的帽子不见了。*飞快地回来了，一脸无辜，身子底下藏着什么东西。']]], choices: [
    { label: ['"Take it back. Now."', '「返してきなさい。いますぐ」', '“马上还回去。”'], then: ['It carries the cap back at walking pace, and puts it on him the right way round.', 'ゆっくり歩く速さで返しにいって、まっすぐかぶせてあげた。', '它慢吞吞地把帽子送了回去，还给人家端端正正地戴好。'], gives: { wild: -4, bond: 1 }, mood: 'unsure' },
    { label: ['Try the cap on', 'かぶってみる', '戴上试试'], then: ['It suits you. The next morning there are four caps on the bed post.', 'よく似合う。次の朝、ベッドの柱に、帽子が四つかかっていた。', '挺合适。第二天早上，床柱上挂了四顶帽子。'], gives: { wild: 4, joy: 3, own: 1 }, mood: 'joy' },
    { label: ['Go back with it together', 'いっしょに返しにいく', '陪它一起去还'], then: ['The postman says he has always wanted to meet a cloud. They shake hands. His sleeve is wet for a week.', '郵便屋さんは、いちど雲に会ってみたかったそうだ。握手をした。そでは一週間ぬれたまま。', '邮递员说，他一直想认识一朵云。他们握了手，他的袖子湿了一个星期。'], gives: { bond: 4, wet: 2 }, mood: 'glad' },
  ] },
  { id: 'dark', mood: 'sad', lines: [['', ['In the night * comes to your bed. Outside a big storm goes by, a real one, and it has made itself as small as a glove.', '夜中に*がベッドへ来た。外を大きな嵐が通っていく。本物だ。*は手袋くらいに縮こまっている。', '半夜，*来到你床边。外面正过着一场大风暴，真正的那种。它把自己缩得只有手套那么大。']]], choices: [
    { label: ['Lift the blanket', 'ふとんを持ちあげる', '掀开被子'], then: ['It is like sleeping beside a wet cat. You would not have missed it.', 'ぬれた猫と寝るみたいだ。でも、わるくない。', '像跟一只湿猫睡在一起。不过你一点也不后悔。'], gives: { bond: 6, warm: 2 }, mood: 'sleep' },
    { label: ['Go to the window with it', 'いっしょに窓へ行く', '陪它到窗边去看'], then: ['You count between flash and bang. At "nine" it dares to say boom itself. Very quietly.', '光ってから鳴るまで、いっしょに数えた。九つめで、*も「どん」と言ってみた。とても小さく。', '你们一起数闪电和雷声之间隔几下。数到九，它也壮着胆子说了一声“轰”。声音很小。'], gives: { wild: 4, own: 3 }, mood: 'oh' },
    { label: ['"You are a big cloud."', '「もう大きい雲でしょう」', '“你都是大云了。”'], then: ['It goes back to its corner and is a big cloud all night, with its eyes open.', 'すみへもどって、ひと晩じゅう、大きい雲でいた。目をあけたまま。', '它回到角落里，睁着眼睛当了一整夜的大云。'], gives: { own: 5, bond: -2, warm: -1 }, mood: 'sad' },
  ] },
  { id: 'mirror', mood: 'oh', lines: [['', ['* has found the mirror. There is another cloud in there! It waves. The other waves too. At exactly the same time, how rude.', '*が鏡を見つけた。中に、べつの雲がいる。手をふると、むこうもふる。ぴったり同時に。失礼なやつだ。', '*发现了镜子。里面有另一朵云！它挥挥手，那朵也挥挥手，还偏要同时挥，真没礼貌。']]], choices: [
    { label: ['Explain mirrors', '鏡の話をする', '解释镜子是什么'], then: ['It listens to the end. Then it says goodbye to the other cloud, just in case.', '最後まで聞いて、それから念のため、むこうの雲にさよならを言った。', '它听完了。然后还是跟那朵云道了别，以防万一。'], gives: { wild: -3, own: 2 }, mood: 'plain' },
    { label: ['Greet the other cloud', 'むこうの雲にあいさつする', '跟那朵云打招呼'], then: ['Now there are four of you. It is a merry morning.', 'これで四人になった。にぎやかな朝だ。', '这下你们有四个了。真是个热闹的早上。'], gives: { joy: 5, bond: 1 }, mood: 'joy' },
  ] },
  { id: 'plant', mood: 'glad', lines: [['', ['The geranium on the sill has been dead since spring. * hangs above it and looks at you as if to ask whether it may.', '窓辺のゼラニウムは、春から枯れたままだ。*がその上に浮かんで、いい？という顔でこっちを見る。', '窗台上的天竺葵从春天起就枯了。*悬在它上方，看着你，像在问：可以吗？']]], choices: [
    { label: ['"Rain on it."', '「降ってあげて」', '“给它下点雨吧。”'], then: ['It rains for a whole hour, drop by drop. Four days later there is a green point.', '一時間かけて、一滴ずつ降った。四日あと、緑の点がひとつ。', '它一滴一滴，下了整整一个钟头。四天后，冒出一个绿点。'], gives: { wet: 5, bond: 1 }, mood: 'glad' },
    { label: ['"Let the sun do it."', '「お日さまに、まかせよう」', '“让太阳来吧。”'], then: ['It moves aside, and holds the curtain back all day.', '*はわきへよけて、一日じゅうカーテンをおさえていた。', '它让到一边，一整天都替你撩着窗帘。'], gives: { warm: 4, wet: -2 }, mood: 'plain' },
    { label: ['"It is resting. Leave it."', '「休んでいるんだ。そっとしておこう」', '“它在休息，别吵它。”'], then: ['It understands that better than you do. They rest together.', '*のほうが、よくわかっているらしい。ふたりで休んでいる。', '这一点它比你更懂。它俩一起休息。'], gives: { wild: -4, own: 2 }, mood: 'sleep' },
  ] },
  { id: 'socks', mood: 'joy', lines: [['', ['It is snowing. Only in the drawer with the socks.', '雪が降っている。くつ下の引き出しの中だけに。', '下雪了。只下在放袜子的抽屉里。']]], choices: [
    { label: ['Shut the drawer', '引き出しをしめる', '关上抽屉'], then: ['From inside comes a small disappointed "oh".', '中から、がっかりした声で「あ」と聞こえた。', '抽屉里传来一声小小的、失望的“啊”。'], gives: { warm: 3, bond: -1 }, mood: 'sad' },
    { label: ['Build a very small snowman', 'とても小さい雪だるまを作る', '堆一个很小很小的雪人'], then: ['It has a button for a hat. * guards it until noon.', '帽子はボタン。*はお昼まで、番をしていた。', '雪人拿纽扣当帽子。*一直守着它，守到中午。'], gives: { warm: -5, joy: 3 }, mood: 'joy' },
    { label: ['Wear the cold socks', '冷たいくつ下をはく', '穿上冰袜子'], then: ['You say nothing. * says nothing. You both know.', 'あなたは何も言わない。*も何も言わない。でも、わかっている。', '你什么也没说。*什么也没说。你俩心里都明白。'], gives: { warm: -3, wild: -2, bond: 2 }, mood: 'unsure' },
  ] },
  { id: 'sheep', mood: 'oh', lines: [['', ['A flock of big white clouds goes by. * presses its nose to the window pane. One of them slows down and looks back.', '大きな白い雲の群れが通る。*は窓ガラスに鼻をおしつける。一つが速さをゆるめて、ふりかえった。', '一群大白云从窗外经过。*把鼻子贴在玻璃上。其中一朵放慢了速度，回头看了看。']]], choices: [
    { label: ['Open the window', '窓を開ける', '打开窗户'], then: ['It is back by evening, with grass in its rim and a great deal to say.', '夕方には帰ってきた。ふちに草をつけて、話したいことが山ほどある。', '傍晚它回来了，边上沾着草，有一肚子话要说。'], gives: { own: 6, wild: 2 }, mood: 'joy' },
    { label: ['Wave with it', 'いっしょに手をふる', '和它一起挥手'], then: ['The big one waves too. That is why there was a gap in the clouds today, at ten past nine.', '大きな雲も手をふった。今日の九時十分に、雲のすきまができたのは、そのせいだ。', '那朵大云也挥了挥手。今天九点十分，云层里忽然有个缺口，就是这么来的。'], gives: { bond: 4, joy: 3 }, mood: 'glad' },
  ] },
  { id: 'candlelight', mood: 'oh', when: (l) => l.day > 3, lines: [['', ['* has put out your reading lamp. Then the candle. Then it looks at the stove.', '*が読書用のランプを消した。つぎに、ろうそく。それから、ストーブを見ている。', '*弄灭了你看书的灯，接着是蜡烛。现在它正看着炉子。']]], choices: [
    { label: ['"Not the stove!"', '「ストーブはだめ」', '“炉子不行！”'], then: ['It stops at once, and lies down on the warm tiles as if it had meant to do just that.', 'ぴたりと止まって、あたたかいタイルの上に寝そべった。はじめからそのつもりでしたよ、と。', '它立刻停住，顺势躺到暖和的炉砖上，好像本来就打算这么做。'], gives: { warm: 5, wild: -1 }, mood: 'glad' },
    { label: ['Tell stories in the dark', '暗いなかで、お話をする', '摸黑讲故事'], then: ['At the best place it glows a little, without noticing.', 'いいところで、自分でも気づかずに、少し光った。', '讲到最精彩的地方，它自己都没察觉，微微亮了一下。'], gives: { wild: -3, bond: 4 }, mood: 'glad' },
    { label: ['Let it do as it likes', '好きにさせる', '由它去'], then: ['Now it is dark, cold and very quiet. * is proud of all three.', '暗くて、寒くて、とても静かだ。*は、三つともじまんらしい。', '现在又黑又冷，还特别安静。这三样，*都很得意。'], gives: { warm: -4, own: 4 }, mood: 'joy' },
  ] },
  { id: 'sneeze', mood: 'unsure', lines: [['', ['* has to sneeze. It is taking a very long run-up.', '*がくしゃみをしそうだ。とても長い助走をとっている。', '*要打喷嚏了。它助跑了好长一段。']]], choices: [
    { label: ['Hold everything tight', 'ぜんぶ、おさえる', '把东西全按住'], then: ['Nothing falls down. Only the picture of your aunt now hangs the other way round.', '何も落ちなかった。ただ、おばさんの写真が、うしろ向きになった。', '什么也没掉下来，只是你姑妈的照片转了个面。'], gives: { wild: 3, bond: 1 }, mood: 'oh' },
    { label: ['Hold its nose', '鼻をつまむ', '捏住它的鼻子'], then: ['It passes. Two days later there is a small thunderclap in the bread bin.', 'おさまった。二日あと、パン入れの中で、小さな雷が鳴った。', '憋回去了。两天后，面包盒里响了一声小雷。'], gives: { wild: -4, wet: 1 }, mood: 'cross' },
    { label: ['Sneeze along', 'いっしょにくしゃみをする', '陪它一起打'], then: ['Yours is louder. * is deeply impressed.', 'あなたのほうが大きかった。*は、すっかり感心している。', '你的更响。*佩服得不得了。'], gives: { joy: 6 }, mood: 'joy' },
  ] },
  { id: 'jar', mood: 'cross', lines: [['', ['* does not want to come out of the jam jar. How it got in, nobody can say.', '*がジャムのびんから出てこない。どうやって入ったのかは、だれにもわからない。', '*不肯从果酱瓶里出来。它是怎么进去的，谁也说不清。']]], choices: [
    { label: ['Wait beside the jar', 'びんのそばで待つ', '守在瓶子旁边等'], then: ['You read aloud. On page twelve something soft settles on your shoulder.', '本を読んであげた。十二ページめで、肩にふわりと何かがのった。', '你念书给它听。念到第十二页，有个软软的东西落在你肩上。'], gives: { bond: 5, wild: -1 }, mood: 'glad' },
    { label: ['Put the lid on, for fun', 'ふざけて、ふたをする', '开玩笑，盖上盖子'], then: ['The lid is stuck to the ceiling now. It will stay there.', 'ふたは天井にくっついた。もう取れない。', '盖子现在粘在天花板上，下不来了。'], gives: { wild: 5, bond: -2 }, mood: 'cross' },
    { label: ['Leave it in peace', 'そっとしておく', '不去打扰它'], then: ['In the evening the jar is empty, washed and dried.', '夕方、びんは空で、洗って、ふいてあった。', '到了晚上，瓶子空了，洗得干干净净，还擦干了。'], gives: { own: 5, wet: -2 }, mood: 'plain' },
  ] },
  { id: 'bath', mood: 'joy', lines: [['', ['Somebody has drunk the bath. * is lying in the empty tub, three times as big as yesterday, and cannot get up.', 'だれかが、おふろのお湯を飲んでしまった。からの湯ぶねに、きのうの三倍になった*が寝ている。起きあがれない。', '有人把洗澡水喝光了。*躺在空浴缸里，比昨天大了三倍，起不来了。']]], choices: [
    { label: ['Wring it out', 'しぼる', '把它拧干'], then: ['It giggles so much that you have to begin three times. The hall is very clean now.', 'くすぐったがるので、三回やりなおした。廊下がとてもきれいになった。', '它咯咯直笑，你重来了三回才拧成。走廊现在干净极了。'], gives: { wet: -5, joy: 3 }, mood: 'joy' },
    { label: ['Let it be big', '大きいままにしておく', '就让它这么大'], then: ['It floats through the flat like a zeppelin and is careful with the lamps.', '飛行船みたいに部屋をただよって、ランプに気をつけている。', '它像飞艇一样在屋里飘来飘去，小心地绕开每盏灯。'], gives: { wet: 5, own: 2 }, mood: 'glad' },
  ] },
  { id: 'window', mood: 'joy', when: (l) => l.day > 4, lines: [['', ['* has drawn on the window with its breath. It might be you. It might also be a potato.', '*が、息でくもらせた窓に、絵をかいた。あなたかもしれない。じゃがいもかもしれない。', '*在窗玻璃上呵气，画了一幅画。可能是你，也可能是一颗土豆。']]], choices: [
    { label: ['"That is me!"', '「わたしだ」', '“这是我！”'], then: ['It was a potato. But from now on it is you.', 'じゃがいもだった。でも、これからは、あなただ。', '本来是土豆。不过从今以后，就是你了。'], gives: { bond: 5, warm: 1 }, mood: 'glad' },
    { label: ['Draw something beside it', 'となりに、何かをかく', '在旁边也画一个'], then: ['By noon the whole pane is full, and frozen, so that it keeps.', 'お昼には窓いっぱいになった。消えないように、凍らせてある。', '到中午，整块玻璃都画满了，还冻了起来，好留住它。'], gives: { warm: -4, joy: 4 }, mood: 'joy' },
  ] },
  { id: 'clock', mood: 'plain', when: (l) => l.day > 5, lines: [['', ['The tower clock has stopped, there is a cloud in the works. The mayor asks whose it is.', '塔の時計が止まった。歯車に、雲がはさまっている。町長が、だれの雲かとたずねている。', '钟楼的大钟停了，齿轮里卡着一朵云。镇长在问，这是谁家的。']]], choices: [
    { label: ['"Mine. I am sorry."', '「うちのです。すみません」', '“我家的，对不起。”'], then: ['* hears that. The word "mine" it takes home, and turns over all evening.', '*は聞いていた。「うちの」という言葉を持って帰って、夜までころがしていた。', '*听见了。它把“我家的”这三个字带回家，翻来覆去想了一晚上。'], gives: { bond: 6 }, mood: 'glad' },
    { label: ['"It belongs to nobody."', '「だれのものでもありません」', '“它不属于任何人。”'], then: ['The mayor writes that down. * sits up very straight.', '町長は書きとめた。*は、しゃんと背すじをのばした。', '镇长记了下来。*把腰板挺得笔直。'], gives: { own: 6 }, mood: 'plain' },
    { label: ['"What cloud?"', '「雲？どこに？」', '“云？什么云？”'], then: ['You both run. It is the best morning in weeks.', 'ふたりで走って逃げた。ここ何週間かで、いちばんいい朝だ。', '你俩撒腿就跑。这是好几个星期以来最棒的一个早上。'], gives: { wild: 5, joy: 4 }, mood: 'joy' },
  ] },
  { id: 'market', mood: 'oh', when: (l) => l.day > 6, lines: [['', ['At the market a man wants to buy *. "For my window," he says. "Mine is only ever blue."', '市場で、ある人が*を買いたいと言う。「うちの窓に。いつも青いばっかりでね」', '集市上，有人想买*。“摆在我窗口，”他说，“我那儿永远只有蓝天。”']]], choices: [
    { label: ['"It is not for sale."', '「売りものではありません」', '“不卖。”'], then: ['On the way home * holds on to your sleeve.', '帰り道、*はずっと、そでをつかんでいた。', '回家的路上，*一直抓着你的袖子。'], gives: { bond: 5, wild: -1 }, mood: 'glad' },
    { label: ['"Shall we visit you?"', '「遊びにいきましょうか」', '“我们去您家坐坐？”'], then: ['You do. The man sits under the first grey sky of his life and is quite moved.', '遊びにいった。その人は、生まれてはじめての、くもり空の下で、しみじみしていた。', '你们真去了。那人坐在他这辈子头一片阴天底下，感动得不行。'], gives: { warm: 2, wet: 2, joy: 3 }, mood: 'joy' },
  ] },
  { id: 'choir', mood: 'unsure', when: (l) => l.day > 8, lines: [['', ['The church choir is rehearsing. * joins in from the roof, on one single deep note. The windows hum.', '教会の聖歌隊が練習中だ。*が屋根の上から、低い音ひとつで加わった。窓がぶんぶん鳴る。', '教堂唱诗班在排练。*在屋顶上加入了，从头到尾只唱一个低音，窗子嗡嗡直响。']]], choices: [
    { label: ['Hush it', 'しーっと言う', '嘘，让它小声'], then: ['It breathes the note instead. The candles all lean to one side and listen.', '声のかわりに、息で歌った。ろうそくがみんな、同じほうへかたむいて聞いている。', '它改用气声唱。所有的蜡烛都歪向一边，听着。'], gives: { wild: -5, own: 1 }, mood: 'plain' },
    { label: ['Conduct', '指揮をする', '给它打拍子'], then: ['The last chord takes the roof tiles with it. The choir master is in tears, of one kind or another.', '最後の和音で、かわらが飛んだ。指揮者は泣いている。どっちの涙かは、わからない。', '最后一个和弦把瓦片都掀飞了。指挥流下了眼泪，说不清是哪一种。'], gives: { wild: 5, joy: 3 }, mood: 'joy' },
  ] },
  { id: 'hide', mood: 'unsure', when: (l) => l.day > 9, lines: [['', ['* wants to play hide and seek. It hides in the fog. It is, you point out, the fog.', '*がかくれんぼをしたがる。霧にかくれた。でも、その霧が、*だ。', '*想玩捉迷藏。它躲进了雾里。可是，那雾就是它自己呀。']]], choices: [
    { label: ['Search for a long time', '長いこと探す', '找很久很久'], then: ['"Where can it be," you say, standing in the middle of it. It shakes with laughter. Everything gets damp.', '「どこかなあ」と、*のまんなかで言う。*は笑いをこらえて、あたりがしっとりした。', '“在哪儿呢？”你站在它正中间说。它憋着笑，周围全潮了。'], gives: { wet: 3, bond: 3, joy: 3 }, mood: 'joy' },
    { label: ['Hide as well', '自分もかくれる', '你也躲起来'], then: ['Nobody finds anybody. It is wonderfully quiet until supper.', 'だれも、だれも見つけない。夕ごはんまで、すばらしく静かだった。', '谁也没找着谁。直到晚饭前，都安静得美妙极了。'], gives: { own: 5, wild: -4 }, mood: 'sleep' },
  ] },
  { id: 'heat', mood: 'sad', when: (l) => l.day > 9, lines: [['', ['It is the hottest day of the year. The butter has gone, the tar is soft, and all the town looks up at your window.', '一年でいちばん暑い日。バターは消え、道はやわらかくなり、町じゅうが、うちの窓を見あげている。', '一年里最热的一天。黄油化没了，柏油路软了，全镇的人都抬头望着你家窗户。']]], choices: [
    { label: ['"A little shade, please."', '「少し、日かげをお願い」', '“请给大家一点阴凉。”'], then: ['It makes itself thin and wide like a sheet. In the square they put their hats to their hearts.', 'シーツみたいに、うすく広くなった。広場では、みんなが帽子を胸にあてた。', '它把自己铺得又薄又宽，像一张床单。广场上，大家都把帽子按在胸前。'], gives: { warm: -4, bond: 3 }, mood: 'glad' },
    { label: ['"A proper downpour!"', '「どしゃぶりで」', '“来一场痛快的大雨！”'], then: ['Four minutes. The children still talk about it, and so does the man with the open car.', '四分間。子どもたちは、いまでもその話をする。屋根のない車の人も。', '四分钟。孩子们到现在还念叨，那位开敞篷车的先生也是。'], gives: { wet: 5, wild: 3 }, mood: 'joy' },
    { label: ['"Stay in, enjoy the sun."', '「うちで、日なたぼっこしよう」', '“待在家晒太阳吧。”'], then: ['You lie on the floor boards, both of you, and get rounder and more golden by the hour.', '床板の上に、ふたりで寝ころんだ。時間がたつほど、まるく、こんがりしていく。', '你俩躺在地板上，晒得一会儿比一会儿圆，一会儿比一会儿金黄。'], gives: { warm: 5, wet: -3 }, mood: 'sleep' },
  ] },
  { id: 'cloudlet', mood: 'oh', when: (l) => l.day >= BIG, lines: [['', ['Somebody even smaller has come in at the window: a wisp, no bigger than a sock. It cries. * looks at you for help.', '窓から、もっと小さいのが入ってきた。くつ下くらいの、ほんの切れはしの雲だ。泣いている。*が、助けて、とこっちを見る。', '窗口又进来一个更小的：一小缕云，跟袜子差不多大，在哭。*用求助的眼神看着你。']]], choices: [
    { label: ['"You know what to do."', '「どうすればいいか、知ってるでしょう」', '“你知道该怎么做的。”'], then: ['It thinks of what you would do. Then it does that. Word for word.', '*は、あなたならどうするかを考えた。そして、そのとおりにした。言葉まで、そっくり。', '它想了想你会怎么做，然后就那样做了，连说的话都一字不差。'], gives: { bond: 5, warm: 3, own: 2 }, mood: 'glad' },
    { label: ['Take the little one in your arms', '小さいのを抱きあげる', '把小家伙抱起来'], then: ['* watches closely. A moment later there is not much room in your arms.', '*はじっと見ていた。すぐに、腕の中がいっぱいになった。', '*看得很仔细。过了一会儿，你怀里就挤满了。'], gives: { wet: 2, bond: 3, joy: 2 }, mood: 'unsure' },
    { label: ['Let the two sort it out', 'ふたりにまかせる', '让它俩自己解决'], then: ['There is a rumbling behind the door, then giggling. In the evening the wisp flies home, on its own.', 'ドアのむこうで、ごろごろ、それから、くすくす。夕方、小さいのは、ひとりで飛んで帰った。', '门后先是一阵轰隆，接着是一阵咯咯笑。傍晚，小家伙自己飞回家了。'], gives: { own: 4, wild: 3 }, mood: 'joy' },
  ] },
  { id: 'form', mood: 'unsure', when: (l) => l.day >= BIG, lines: [
    ['quill', ['I need it for my book. "Occupation", it says here. What does it want to be?', '帳面に書くんだけどね。「職業」という欄がある。この子は、何になりたいんだい。', '我得登记一下。这儿有一栏叫“职业”。它想当什么？']],
    ['', ['* has never thought about it. Now it thinks so hard that the ink runs.', '*は、考えたこともなかった。いっしょうけんめい考えて、インクがにじんだ。', '*从来没想过这个问题。它想得太用力，墨水都洇开了。']]], choices: [
    { label: ['"Something loud."', '「にぎやかなもの」', '“响亮一点的。”'], then: ['Miss Quill writes it down in capitals.', 'クイルさんは、大きな字で書いた。', '奎尔小姐用大字写了下来。'], gives: { wild: 5 }, mood: 'joy' },
    { label: ['"Something quiet."', '「静かなもの」', '“安静一点的。”'], then: ['Miss Quill writes it down in pencil, so that it does not scratch.', 'クイルさんは、音がしないように、鉛筆で書いた。', '奎尔小姐换了铅笔来写，免得沙沙响。'], gives: { wild: -5 }, mood: 'glad' },
    { label: ['"It will tell you itself."', '「そのうち、自分で言いますよ」', '“它自己会告诉您的。”'], then: ['Miss Quill leaves three lines free. * looks at them for a long time.', 'クイルさんは三行あけておいた。*は、その空いたところを長いあいだ見ていた。', '奎尔小姐空出了三行。*对着那几行空白看了很久。'], gives: { own: 5, bond: 1 }, mood: 'plain' },
  ] },
];

// ───────── the neighbours: five stories of three scenes ─────────

export const STORIES: Record<string, Scene[]> = {
  kite: [
    { id: 'kite1', lines: [
      ['tam', ['Is it true you have a cloud? I built a kite. It does not fly. Everybody says there is no wind in Underbrim, because of the mountain.', '雲がいるって、ほんと？ぼく、凧を作ったんだ。飛ばないけど。山があるから、アンダーブリムには風がないんだって。', '听说你家有朵云，是真的吗？我做了个风筝，飞不起来。大家都说，因为那座山，檐下镇没有风。']],
      ['', ['* looks at the kite from all sides. Then it takes a very deep breath.', '*は凧をぐるりとながめた。それから、大きく息をすった。', '*把风筝前后左右看了一遍，然后深深吸了一口气。']]], choices: [
      { label: ['"Blow, as hard as you can!"', '「思いっきり、ふいて」', '“使劲吹！”'], then: ['The kite flies. For three seconds. Then it flies through the baker\'s window. Tam beams.', '凧が飛んだ。三秒だけ。それから、パン屋の窓へ飛びこんだ。タムの顔がかがやいた。', '风筝飞了，飞了三秒，然后飞进了面包店的窗户。塔姆笑开了花。'], gives: { wild: 4, joy: 2 }, mood: 'joy' },
      { label: ['"Gently. Just try."', '「そっと。ためしに」', '“轻一点，先试试。”'], then: ['The kite lifts its nose, like somebody who has heard his name. "It moved," whispers Tam.', '凧が、名前を呼ばれたみたいに、鼻先を上げた。「動いた」と、タムがささやいた。', '风筝抬了抬头，像听见有人叫它的名字。“它动了，”塔姆小声说。'], gives: { wild: -2, bond: 3 }, mood: 'glad' },
    ] },
    { id: 'kite2', lines: [
      ['tam', ['The others say it is cheating, with a cloud. They say a real kite needs a real wind.', 'みんなが、雲がいるのはずるいって。ほんものの凧には、ほんものの風がいるんだって。', '他们说有云帮忙是作弊，说真正的风筝要用真正的风。']],
      ['', ['He holds the kite so that one cannot see the torn corner.', 'やぶれた角が見えないように、凧をかかえている。', '他抱着风筝，不让人看见撕破的那个角。']]], choices: [
      { label: ['"And what is * then?"', '「じゃあ、*は何なの」', '“那*又算什么？”'], then: ['Tam thinks. Then he grins. "The realest one there is," he says, and * swells by a hand\'s breadth.', 'タムは考えて、にやっとした。「いちばん、ほんもの」。*が、手のひとつぶん、ふくらんだ。', '塔姆想了想，咧嘴笑了：“它才是最真的。”*一下子胖了一圈。'], gives: { own: 4, wild: 2, joy: 2 }, mood: 'glad' },
      { label: ['Mend the kite together', 'いっしょに凧をなおす', '一起把风筝补好'], then: ['Paper, paste, three pairs of hands, one of them damp. It takes all afternoon to dry.', '紙と、のりと、三人の手。ひとりの手はぬれている。かわくのに、夕方までかかった。', '纸、浆糊、三双手，其中一双是湿的。晾干花了整整一个下午。'], gives: { bond: 4, wild: -2, wet: 1 }, mood: 'glad' },
    ] },
    { id: 'kite3', lines: [
      ['tam', ['Tomorrow is the kite day in the next valley. They have a wind there. I am going. Alone.', 'あした、となりの谷で凧の日があるんだ。あそこには風がある。行ってくる。ひとりで。', '明天隔壁山谷有风筝节，那边有风。我要去，一个人去。']],
      ['tam', ['I wanted * to have the old one. It was the first to fly in Underbrim.', '古いほうは、*にあげたくて。アンダーブリムで、はじめて飛んだ凧だから。', '旧的那个，我想送给*。它是檐下镇第一个飞起来的风筝。']]], choices: [
      { label: ['Watch him go from the window', '窓から見送る', '在窗口目送他'], then: ['When he is over the hill, a small wind comes up behind him. It would be hard to prove who that was.', '丘をこえるころ、背中のほうから、小さな風がふいた。だれだったのか、証拠はない。', '他翻过山坡的时候，身后起了一阵小风。那是谁干的，很难说得清。'], gives: { own: 3, wild: 2, bond: 2 }, mood: 'glad', keep: 'kite' },
    ] },
  ],
  wash: [
    { id: 'wash1', mood: 'unsure', lines: [
      ['rook', ['You there with the cloud! Eleven sheets! Eleven! They were dry!', 'ちょっと、雲のうちの人。シーツ十一枚。十一枚だよ。かわいてたんだよ。', '养云的那位！十一条床单！十一条！本来都干了！']],
      ['', ['* tries to hide behind you. It is far too wide for that.', '*はあなたのうしろにかくれようとした。はみ出している。', '*想躲到你身后，可惜它太宽了。']]], choices: [
      { label: ['Wring out eleven sheets', 'シーツを十一枚しぼる', '帮忙拧十一条床单'], then: ['At the seventh she begins to hum. At the eleventh she gives you each a biscuit.', '七枚めで、おばさんは鼻歌をはじめた。十一枚めで、ふたりにビスケットをくれた。', '拧到第七条，她哼起了歌。拧到第十一条，她给了你俩一人一块饼干。'], gives: { wet: -3, bond: 3 }, mood: 'glad' },
      { label: ['"* will blow them dry."', '「*がかわかします」', '“让*给您吹干。”'], then: ['They dry in no time. One dries in the next village.', 'あっというまに、かわいた。一枚は、となり村でかわいた。', '一转眼就干了。其中一条是在隔壁村干的。'], gives: { wild: 4, wet: -2 }, mood: 'joy' },
      { label: ['"It is only little."', '「まだ小さいんです」', '“它还小呢。”'], then: ['She looks at it. "So were my four," she says, more quietly.', 'おばさんは*を見た。「うちの四人もそうだったよ」と、少し小さな声で言った。', '她看了看它，声音低了一些：“我家那四个，当年也是。”'], gives: { bond: 3, warm: 2 }, mood: 'sad' },
    ] },
    { id: 'wash2', lines: [
      ['rook', ['I have thought about it. My line needs a morning breeze and an hour of soft water for the woollens. I pay in biscuits.', '考えたんだけどね。物干しには朝の風、毛糸ものには、やわらかい水が一時間。お代はビスケットで。', '我想过了。晾衣绳要点晨风，洗毛衣要一个钟头的软水。工钱用饼干付。']]], choices: [
      { label: ['"* would like the job."', '「*が、やります」', '“*愿意干。”'], then: ['It works. It has never been so punctual, or so round.', '働いた。こんなに時間を守ったことも、こんなに丸くなったこともない。', '它上班了。它从来没这么准时过，也从来没这么圆过。'], gives: { warm: 2, wet: 3, bond: 1 }, mood: 'joy' },
      { label: ['"Ask it yourself."', '「本人に聞いてください」', '“您自己问它。”'], then: ['She does, and even takes off her scarf. * is so honoured that it says yes twice.', 'おばさんはスカーフまで取って、たずねた。*は光栄のあまり、二回うなずいた。', '她真问了，还特意摘下头巾。*太荣幸了，连着答应了两遍。'], gives: { own: 5, joy: 2 }, mood: 'glad' },
    ] },
    { id: 'wash3', lines: [
      ['rook', ['My youngest is getting married. In white, outside, on the meadow. I will not say what kind of weather I would like.', '末の子が結婚するんだ。白い服で、外の草原で。どんな天気がいいかなんて、言わないよ。', '我家老幺要结婚了，穿白的，在外面草地上办。想要什么天气，我可不说。']],
      ['rook', ['I only want to say: * is invited. Whatever it does.', 'ただ、*も招待するよ。何をしでかしてもね。', '我只说一句：*也请来，它干什么都行。']]], choices: [
      { label: ['Go, all three of you', 'みんなで行く', '大家一起去'], then: ['There were four drops, exactly at "yes". Auntie Rook says it was she who cried. The peg is for *.', '「はい」のところで、ちょうど四滴。泣いたのは自分だと、おばさんは言う。洗濯ばさみは、*に。', '正好在说“愿意”的时候，落下四滴雨。鲁克大婶一口咬定，那是她自己哭的。这个夹子送给*。'], gives: { joy: 4, wet: 1, bond: 2 }, mood: 'joy', keep: 'peg' },
    ] },
  ],
  crow: [
    { id: 'crow1', mood: 'oh', lines: [
      ['', ['A crow is sitting on the sill. It looks at *, at you, at your silver spoon.', '窓辺にカラスがいる。*を見て、あなたを見て、銀のスプーンを見る。', '窗台上落着一只乌鸦。它看看*，看看你，又看看你的银勺子。']],
      ['soot', ['Kra. (That means: nice cloud. Would be a pity if something happened to the spoon.)', 'カア。（いい雲ですね。スプーンに何かあったら残念ですよね、という意味）', '嘎。（意思是：云不错。勺子要是出点什么事，可就可惜了。）']]], choices: [
      { label: ['Give it the spoon', 'スプーンをあげる', '把勺子给它'], then: ['It bows. The next day a button lies on the sill, polished.', 'おじぎをした。次の日、窓辺に、みがいたボタンがひとつ。', '它鞠了一躬。第二天，窗台上放着一颗擦得锃亮的扣子。'], gives: { bond: 2, wild: -2, joy: 2 }, mood: 'glad' },
      { label: ['Set * on it', '*をけしかける', '让*去赶它'], then: ['They chase each other twice round the church tower. It looks a good deal like fun.', '教会の塔を二周、追いかけっこをした。どう見ても楽しそうだ。', '它俩绕着教堂尖塔追了两圈。怎么看都像在玩。'], gives: { wild: 4, own: 1 }, mood: 'joy' },
    ] },
    { id: 'crow2', mood: 'sad', lines: [
      ['', ['Soot sits on the stove pipe with one wing hanging down. It would rather not talk about it.', 'スートが、えんとつのふちに、片ほうの羽をたらしてすわっている。その話はしたくないらしい。', '煤球蹲在烟囱管上，一只翅膀耷拉着。它不太想谈这件事。']]], choices: [
      { label: ['Let * carry it home', '*に、はこばせる', '让*送它回家'], then: ['A crow on a cloud. Three people in town gave up wine that evening.', '雲に乗ったカラス。その晩、町で三人がお酒をやめた。', '一只乌鸦坐在云上。那天晚上，镇上有三个人戒了酒。'], gives: { bond: 3, wild: -3 }, mood: 'glad' },
      { label: ['Cool the wing', '羽を冷やす', '给翅膀冰敷'], then: ['* breathes frost, very thinly. Soot shuts one eye, then the other.', '*がうすく、霜をふきかけた。スートは片目をとじ、もう片方もとじた。', '*呵出薄薄的一层霜。煤球闭上一只眼睛，又闭上另一只。'], gives: { warm: -4, bond: 2 }, mood: 'glad' },
      { label: ['Keep it warm by the stove', 'ストーブのそばで温める', '让它在炉边烤火'], then: ['It stays four days, sorts your cutlery and leaves without a word.', '四日いて、食器を大きさ順にならべて、だまって出ていった。', '它住了四天，把你的刀叉按大小排好，一声不吭地走了。'], gives: { warm: 4, wet: -2 }, mood: 'glad' },
    ] },
    { id: 'crow3', lines: [
      ['soot', ['Kra. (That means: flies again.)', 'カア。（また飛べる、という意味）', '嘎。（意思是：又能飞了。）']],
      ['', ['It has brought its best button, and one of its own feathers. It pushes both over to *, without looking.', 'いちばんいいボタンと、自分の羽を一枚、持ってきた。そっぽを向いたまま、*のほうへ押しやる。', '它带来了最好的一颗扣子，还有自己的一根羽毛。它眼睛看着别处，把两样东西推到*面前。']]], choices: [
      { label: ['Find your spoon beside it', 'スプーンも、そこにあった', '发现勺子也在旁边'], then: ['It has been polished as well. There is a crow\'s beak mark on it that will not come off.', 'こちらも、みがいてある。くちばしのあとが、ひとつ。もう取れない。', '勺子也擦过了，上面留了一个乌鸦嘴的印子，再也擦不掉。'], gives: { own: 3, bond: 2, joy: 2 }, mood: 'joy', keep: 'button' },
    ] },
  ],
  sea: [
    { id: 'sea1', mood: 'unsure', lines: [
      ['low', ['Forty years at sea. And then one night. Since then I go indoors when it so much as drizzles. And now they say you are raising one.', '海に四十年。それが、あの晩ひとつでな。小雨でも家にはいるようになった。ところが、あんた、そいつを育てているそうじゃないか。', '我在海上四十年，后来碰上了那一夜。打那以后，下点毛毛雨我都要躲进屋。可听说，你家正养着一朵。']],
      ['', ['He stands two steps farther from * than is polite.', '*から、礼儀より二歩ぶん遠くに立っている。', '他站的地方，比礼貌的距离还远了两步。']]], choices: [
      { label: ['"It is afraid as well."', '「この子も、こわいんです」', '“它也害怕。”'], then: ['"Of what?" "Of your voice." The Captain says, much more quietly: "I see."', '「何が」「船長さんの声が」。船長は、ずっと小さな声で「そうか」と言った。', '“怕什么？”“怕您的嗓门。”船长把声音放低了许多：“这样啊。”'], gives: { wild: -3, bond: 3 }, mood: 'glad' },
      { label: ['"What was that night?"', '「どんな晩だったんですか」', '“那一夜怎么了？”'], then: ['He tells it. * listens until the end, and has quite forgotten to float.', '船長は話した。*は終わりまで聞いて、浮かぶのを、すっかり忘れていた。', '他讲了。*一直听到最后，连飘着都忘了。'], gives: { wet: 3, own: 2 }, mood: 'sad' },
    ] },
    { id: 'sea2', lines: [
      ['low', ['I have been thinking of the small one. One could take it out on the water. In the harbour basin. In the rowing boat. With a rope on.', 'あの小さいののことを考えていた。水の上へ、つれていくのはどうだ。港の中を。手こぎの舟で。綱をつけてな。', '我一直惦记着那个小的。可以带它去水上看看，就在港湾里，坐小划艇，拴着绳子。']]], choices: [
      { label: ['* gets the rope', '綱は*につける', '绳子拴在*身上'], then: ['The Captain rows. * pulls. In truth nobody has the other on the rope.', '船長がこぐ。*がひっぱる。ほんとうは、どっちが綱につながれているのやら。', '船长划，*拉。其实说不清是谁牵着谁。'], gives: { bond: 3, wet: 2, wild: -1 }, mood: 'glad' },
      { label: ['The Captain gets the rope', '綱は船長につける', '绳子拴在船长身上'], then: ['He laughs. The gulls fly up, so long have they not heard that.', '船長が笑った。ひさしぶりに聞いたので、カモメがいっせいに飛びたった。', '他笑了。海鸥太久没听过这个声音，呼啦一下全飞了起来。'], gives: { joy: 4, wild: 3 }, mood: 'joy' },
    ] },
    { id: 'sea3', lines: [
      ['low', ['I was out there last night. In the rain. On purpose. It is only water, you know. I had forgotten that.', 'ゆうべ、外へ出た。雨の中を。わざとだ。なあに、ただの水だ。忘れておったよ。', '昨晚我出去了，在雨里，故意的。不过是水嘛。我都忘了。']],
      ['low', ['This one always showed me the way home. I know the way now. * will need it more.', 'これは、いつも帰り道を教えてくれた。もう道はわかる。*のほうが、いるだろう。', '这东西一直给我指回家的路。路我现在认得了，*比我更用得着。']]], choices: [
      { label: ['Put it on the shelf', '棚に置く', '把它摆到架子上'], then: ['The needle does not point north. It points to your window. It has always done that, says the Captain, and winks.', '針は北をささない。この窓をさしている。むかしからそうだ、と船長は片目をつぶった。', '指针不指北，指着你家窗户。船长眨眨眼说，它向来如此。'], gives: { own: 3, bond: 3 }, mood: 'glad', keep: 'compass' },
    ] },
  ],
  glass: [
    { id: 'glass1', lines: [
      ['quill', ['Would it do me a favour? My barometer has stood at "changeable" since the spring. I should like to know whether it lies.', 'ひとつ、頼まれてくれないか。うちの晴雨計が、春からずっと「変わりやすい」のままでね。うそをついているのか、知りたいんだ。', '能不能请它帮个忙？我那只晴雨表从春天起就一直停在“多变”上。我想知道它是不是在说谎。']]], choices: [
      { label: ['Let * breathe on it', '*に、息をかけてもらう', '让*对它呵口气'], then: ['The needle goes once round and stops at "changeable". "Honest, then," says Miss Quill.', '針はぐるりと回って、「変わりやすい」で止まった。「正直者だ」とクイルさんは言った。', '指针转了一整圈，又停在“多变”上。“那就是老实的，”奎尔小姐说。'], gives: { wet: 2, joy: 2, bond: 1 }, mood: 'glad' },
      { label: ['Tap it, as one does', 'こつんと、たたく', '照老规矩敲一敲'], then: ['* taps along. Something small falls off inside. Now it says "changeable" upside down.', '*もまねをして、こつん。中で、小さな何かが落ちた。さかさまの「変わりやすい」になった。', '*也跟着敲。里面有个小东西掉了，现在它倒着写“多变”。'], gives: { wild: 4, joy: 1 }, mood: 'oh' },
    ] },
    { id: 'glass2', lines: [
      ['quill', ['Forty years I have written down what the weather was. Nobody ever asked me what I would have liked.', '四十年、どんな天気だったかを書いてきた。どんな天気がよかったかは、だれも聞いてくれなかったね。', '四十年来，我一直记着天气是什么样。从来没有人问过我，想要什么样的。']]], choices: [
      { label: ['"And? What would you like?"', '「で、どんな天気がいいんですか」', '“那您想要什么样的？”'], then: ['She does not have to think. "The first warm evening, when one leaves the coat at home and is right." * makes a note.', 'すぐに答えた。「コートを置いて出かけて、正解だった、最初のあたたかい晩」。*は、おぼえた。', '她不假思索：“头一个暖和的傍晚，出门没穿外套，结果穿对了。”*记住了。'], gives: { warm: 4, bond: 2 }, mood: 'glad' },
      { label: ['Say nothing, pour tea', '何も言わず、お茶をつぐ', '什么也不说，给她倒茶'], then: ['You sit there, the three of you, until it gets dark. In the book it says: "Pleasant."', '暗くなるまで、三人ですわっていた。帳面には、「心地よし」と書いてある。', '你们三个就那么坐着，坐到天黑。本子上记着：“宜人。”'], gives: { wild: -4, warm: 1, own: 1 }, mood: 'sleep' },
    ] },
    { id: 'glass3', lines: [
      ['quill', ['Here, the barometer. I do not need it any more. I have found that I can also just look out.', 'これ、晴雨計。もういらないんだ。窓の外を見ればいいと、気がついてね。', '给，晴雨表。我用不着了。我发现，往窗外看一眼就行。']],
      ['', ['For the first time you see her without a pencil behind her ear.', 'クイルさんの耳に鉛筆がないのを、はじめて見た。', '你头一回看见她耳朵后面没夹着铅笔。']]], choices: [
      { label: ['Look out together', 'いっしょに窓の外を見る', '一起往外看'], then: ['"Changeable," says Miss Quill, and sounds very pleased.', '「変わりやすい」とクイルさんは言った。とても、うれしそうに。', '“多变。”奎尔小姐说，听起来高兴极了。'], gives: { joy: 3, bond: 3 }, mood: 'glad', keep: 'glass' },
    ] },
  ],
};

/** What happens this morning, if anything. `known` are the mishaps of earlier lives: new ones come first. */
export function morning(l: Life, known: string[], storyDays: number[][], rnd: () => number): Scene | null {
  if (l.day === 1) return FIRST;
  if (l.day === CHILD) return GROW_CHILD;
  if (l.day === BIG) return GROW_BIG;
  if (l.day === 30) return LAST;
  for (let i = 0; i < 2; i++) { const at = storyDays[i].indexOf(l.day); if (at >= 0) return STORIES[l.stories[i]][at]; }
  if (l.day % 5 === 3) return null;
  const open = DAYS_ALL.filter((e) => l.seen.indexOf(e.id) < 0 && (!e.when || e.when(l))), fresh = open.filter((e) => known.indexOf(e.id) < 0);
  const from = fresh.length ? fresh : open;
  return from.length ? from[Math.floor(rnd() * from.length) % from.length] : null;
}
