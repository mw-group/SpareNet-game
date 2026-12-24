// Ice to Share: every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { Kind, Look, Tool } from './ice';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((t, v, i) => t.replace('#' + (i + 1), String(v)), l[lang]);

export const TITLE: Record<Lang, string[]> = { en: ['Ice', 'to Share'], ja: ['こおりの', 'わけまえ'], zh: ['分你', '一块冰'] };
export const T = {
  under: w('One sheet of ice, a lot of friends.\nCut kindly. Cut carefully.', '氷はひとつ、ともだちたくさん。\nやさしく、よく見て切ろう。', '冰就这么一块，朋友可不少，\n看准了再切。'),
  start: w('Set off', 'しゅっぱつ', '出发'), map: w('The way', '海の道', '航线'), today: w('Odd ice today', 'きょうの変な氷', '今天的怪冰'), far: w('Drift on', 'どこまでも', '一直漂'), help: w('How it works', 'あそびかた', '怎么玩'), sled: w('Sled', 'そり', '雪橇'), album: w('Album', 'アルバム', '图鉴'), tales: w('Tales', 'おはなし', '路上的故事'),
  swipe: w('Swipe across the ice', '氷の上を、すーっと', '在冰上划一刀'), prints: w('Four of them. Cut along their footprints', '四羽ぶん。足あとを目じるしに', '来了四只，照着脚印切'),
  bright: w('They get the bright piece. Tap the other to swap', '光っているほうをあげるよ。もう片方をタップで交代', '亮的那块给他们，点另一块就换'),
  small: w('Too small to stand on. Try a bigger piece', 'せますぎた。もうすこし大きく', '太小了站不住，切大一点'),
  melts: w('Pointy edges melt first', 'とがったところから、とけていく', '尖的地方先化'), me: w('I take up exactly one', 'ぼくが、ちょうど「1」', '我站的地方，正好是 1'),
  just: w('Just right!', 'ぴったり！', '刚刚好！'), more: w('+#1%', '+#1%', '多了 #1%'), less: w('−#1%', '−#1%', '少了 #1%'),
  whale: w('The whale will take the rest', 'のこりは、クジラさんにおまかせ', '剩下的，鲸鱼送一程'), land: w('Land! And look how much is left', '着いた！こんなにのこったよ', '到岸了，还剩这么大一块'),
  fog: w('Fog. Who comes next?', '霧だ。つぎはだれ？', '起雾了，下一家是谁？'), crack: w('Old ice. A cut near the crack runs along it', '古い氷。ひびの近くは、ひびにそって割れる', '旧冰上有裂缝，挨着它切就顺着裂开'), bags: w('With bags: twice as long as wide, please', '荷物つき。はばの二倍の長さがいるよ', '带了行李，要长条的，长是宽的两倍'), warm: w('Warm water ahead. Twice the melting', 'この先、あたたかい海。二倍とけるよ', '前面是暖流，冰会化得快一倍'),
  farHow: w('Just right, and the ice grows back', 'ぴったりなら、氷がまたふえる', '切得刚刚好，冰就长回来一圈'),
  again: w('Once more', 'もういちど', '再来一趟'), next: w('Next trip', 'つぎの旅', '下一趟'), back: w('Back', 'もどる', '回去'), title: w('Title', 'タイトル', '标题'), close: w('Close', 'とじる', '关上'), ok: w('All right', 'わかった', '知道了'),
  paused: w('Drifting', 'ぷかぷか', '先漂一会儿'), resume: w('Go on', 'つづける', '接着切'), quit: w('Start this trip again', 'はじめから', '这一趟重来'),
  bias: w('On average you gave #1% too much', 'へいきん #1% あげすぎ', '平均多给了 #1%'), biasLess: w('On average you gave #1% too little', 'へいきん #1% すくなめ', '平均少给了 #1%'), biasNone: w('What an eye', 'いい目をしてる', '眼睛真准'),
  left: w('#1 left for me', 'ぼくのぶん #1', '我还剩 #1'), served: w('#1 of #2 on their way', '#2組のうち #1組を見送った', '#2 家送走了 #1 家'), farGot: w('#1 on their way', '#1組を見送った', '送走了 #1 家'), best: w('Best #1', '最高 #1', '最好 #1'), allRight: w('Every cut just right', 'ぜんぶ、ぴったり', '全都刚刚好'), fresh: w('New in the album', 'アルバムにふえた', '图鉴里多了'),
  buy: w('Take', '買う', '买下'), have: w('yours', 'もってる', '有了'), poor: w('#1 short', 'あと#1', '还差 #1'), tell: w('Listen  #1', '聞く  #1', '听一段  #1'), told: w('All told', 'ぜんぶ聞いた', '都听完了'), talesHow: w('A fish loosens the tongue', '魚をあげると、話してくれる', '送几条鱼，就肯讲了'),
  day: w('The same ice for everyone today. Cut it as often as you like.', 'きょうは世界じゅう同じ氷。なんどでも切っていいよ。', '今天大家的冰都一样，切多少次都行。'),
  over: w('Home', 'ただいま', '到家了'), overHow: w('Eighteen trips, and everybody arrived. Now drift as far as you like.', '十八の旅、みんな着いたよ。あとは、どこまでもどうぞ。', '十八趟，大家都到了。现在想漂多远就漂多远。'),
  h1: w('A number over their heads: that much room they need. A small penguin takes up 1.', '頭の上の数だけ、場所がいる。ちいさなペンギンで「1」。', '头上的数是要多大的地方，一只小企鹅占 1。'), h2: w('Swipe a line. The bright half is theirs. No numbers while you cut, only your eyes.', '線を引くと、光るほうがあの子たちのぶん。切るあいだ数字は出ないよ。', '划一条线，亮的那半归他们。切的时候没有数字，靠眼睛。'), h3: w('Within 5% is just right, and they give you a fish. Too small, and it crumbles.', '5%いないなら「ぴったり」。魚をくれる。小さすぎると、くだける。', '差不到 5% 就是刚刚好，会送你一条鱼。太小就碎了。'), h4: w('Your ice melts along its edge. Keep it round and it lasts.', '氷はふちからとける。まるくのこすと長もち。', '冰从边上化，留得圆一点，能撑更久。'),
  touch: w('Draw the line with a finger, let go to cut. Beside the ice nothing is cut.', '指で線を引いて、はなすと切れる。氷の外なら、切れない。', '手指划线，松手就切；没划到冰就不算。'), keys: w('Arrows move the line, Q and E turn it, Space cuts, X swaps, Esc pauses', '矢印：線を動かす　Q・E：回す　スペース：切る　X：交代　Esc：休む', '方向键移线，Q、E 转，空格切，X 换一块，Esc 暂停'), pad: w('Stick moves the line, LB and RB turn it, A cuts, X swaps, Start pauses', 'スティック：線　LB・RB：回す　A：切る　X：交代　Start：休む', '摇杆移线，LB、RB 转，A 切，X 换，Start 暂停'),
};
export const SEA: Line[] = [w('Bay of leaving', '旅立ちの入江', '出发的湾'), w('Blue channel', '青い水路', '蓝水道'), w('In the fog', '霧のなか', '雾里'), w('Seal reef', 'あざらし岩', '海豹礁'), w('Old ice', '古い氷', '旧冰'), w('Luggage bay', '荷物の入江', '行李湾'), w('Warm water', 'あたたかい流れ', '暖流'), w('Walrus beach', 'セイウチの浜', '海象滩'), w('Land in sight', '岸が見える', '看得见岸')];
export const TOOL: Record<Tool, [Line, Line]> = {
  mat: [w('Straw mat', 'むしろ', '草席'), w('The edge melts more slowly', 'ふちが、とけにくくなる', '冰边化得慢一点')], step: [w('Small shadow', '小さなかげ', '小影子'), w('Beside the cut a shadow of 1 stands', '線のそばに「1」のかげが立つ', '切线旁站着一只 1 的影子')],
  squeeze: [w('Squeeze up', 'つめてつめて', '挤一挤'), w('Nine tenths of the room will do', '九割の広さでも立てる', '有九成大就站得下')], steps: [w('Big shadow', '大きなかげ', '大影子'), w('The shadow shows 4', 'かげが「4」になる', '影子变成 4 那么大')],
  mat2: [w('Thick mat', '厚いむしろ', '厚草席'), w('Melts more slowly still', 'もっと、とけにくい', '化得更慢')], squeeze2: [w('Squeeze more', 'もっとつめて', '再挤一挤'), w('A little less still will do', 'もうすこしせまくても平気', '再小一点也站得下')],
};
export const NAME: Record<Kind, Line> = { emperor: w('Two and an egg', 'ふたりと卵', '两口子和蛋'), rock: w('Four brothers', '四兄弟', '四兄弟'), blue: w('Five little blues', 'こがたの五羽', '小蓝五只'), choir: w('The choir', '合唱隊', '合唱队'), seal: w('Seal and pup', 'あざらし親子', '海豹母子'), walrus: w('Old walrus', 'セイウチのだんな', '海象老爷'), bear: w('Lost bear', 'まいごのクマ', '迷路熊') };
/** Arriving, just right, too small. */
export const TALK: Record<Kind, [Line, Line, Line]> = {
  emperor: [w('Mind the egg.', '卵がいますので。', '小心，有蛋。'), w('It moved! It likes it.', '動いた！気に入ったって。', '蛋动了，它喜欢！'), w('The egg says no.', '卵が、いやだって。', '蛋说不行。')],
  rock: [w('We hop. All at once.', 'とぶぞ。せーの。', '我们用跳的，一起跳。'), w('Landed! All four!', '着地！四羽とも！', '四只都落稳了！'), w('Who pushed?', 'だれだ、おしたの。', '谁推的？')],
  blue: [w('One, two, three, four… wait.', 'いち、に、さん、し…あれ？', '一、二、三、四……等等。'), w('Five! Nobody forgotten!', '五羽！わすれものなし！', '五只！一只没忘！'), w('Five is a lot, it turns out.', '五羽って、多いんだね。', '原来五只也挺多的。')],
  choir: [w('Mi mi mi. Is there an echo?', 'ミミミ。よくひびく？', '咪咪咪，这儿有回声吗？'), w('Laaa! In tune!', 'ラー！そろった！', '啦——！都在调上！'), w('That was a wrong note.', '今のは、まちがえた音。', '这一声走调了。')],
  seal: [w('We lie down. It takes room.', '寝そべるので、場所をとります。', '我们躺着，占地方。'), w('Soft. The little one sleeps.', 'ふう。この子、もう寝たわ。', '真舒服，小的已经睡着了。'), w('Her tail is in the water.', 'しっぽが、水のなか。', '尾巴还在水里呢。')],
  walrus: [w('Oh, a small piece will do.', 'いやいや、小さいので。', '我嘛，小小一块就行。'), w('Generous child.', '気前のいい子だ。', '真是个大方的孩子。'), w('Hm. Smaller than I said.', 'ふむ。言ったより小さい。', '嗯……比我说的还小。')],
  bear: [w('Is this the way to the north?', '北は、こっちですか。', '请问，去北边是走这儿吗？'), w('I\'ll stand very still.', 'じっとしてます。', '我保证一动不动。'), w('The map says "sea". Helpful.', '地図には「海」とだけ。', '地图上就写着一个“海”。')],
};
export const HERO: Line[] = [w('This big? Or this big?', 'これくらい？これくらい？', '这么大？还是这么大？'), w('My toes are wet.', 'つま先がぬれてきた。', '我脚趾头湿了。'), w('There\'s room. There\'s always room.', 'あいてるよ。いつだって。', '有地方，总会有地方的。')];
export const TALE: Record<Kind, [Line, Line, Line]> = {
  emperor: [w('We take turns with the egg. He counts the waves, I count him.', '卵は交代で。あの人は波をかぞえて、わたしはあの人をかぞえるの。', '蛋是轮着抱的。他数浪，我数他。'), w('Last winter it rolled away. Eleven of us ran. Nobody has told it yet.', '去年の冬、ころがったの。十一羽で走ったわ。この子には、まだないしょ。', '去年冬天它滚走了，我们十一只一起追。这事还没告诉它。'), w('When it hatches, the first thing it sees should be a sheet of ice that somebody shared.', '生まれて最初に見るのが、だれかが分けてくれた氷だといいな。', '等它出壳，第一眼看见的，最好是别人分来的一块冰。')],
  rock: [w('Our eyebrows? Wind. Then we liked them.', 'このまゆ毛？風のせい。でも気に入ってる。', '眉毛啊？风吹的。后来觉得挺好看。'), w('We never walk. The third one tried once. He was very bored.', '歩かない主義。三番目が一度やってみたら、たいくつだったって。', '我们从来不走路。老三走过一次，说闷死了。'), w('Four brothers, one jump. If one is late, three jump twice.', '四羽で、ひとつのジャンプ。一羽おくれたら、三羽がもう一度とぶ。', '四兄弟跳一下。有一个慢了，另外三个就陪他再跳一下。')],
  blue: [w('We count every hour. It is always four, and then somebody says "me".', '一時間ごとに数える。いつも四羽で、それから「ぼくも」って声がする。', '每个钟头数一次，每次都是四，然后有一个说：“还有我。”'), w('The one who gets forgotten is a different one each time. We think it is fair.', 'わすれられるのは、毎回ちがう子。だから公平なんだ。', '每回忘掉的都不是同一只，所以很公平。'), w('Now we count aloud, starting with ourselves. It is five every time.', 'いまは、自分から声に出して数える。ちゃんと五羽になるよ。', '现在我们从自己开始数，回回都是五。')],
  choir: [w('We know one song. It has one word. The word is "ice".', '歌はひとつ。ことばもひとつ。「こおり」。', '我们会一首歌，歌词一个字：冰。'), w('The second from the left only moves the beak. We all know. It is a very good beak.', '左から二番目は口だけ。みんな知ってる。いい口なんだ。', '左边第二只只动嘴。大家都知道，那嘴动得真好。'), w('On land there will be an echo. We have been practising the pauses.', '岸に着いたら、こだまが返るはず。だから「間」を練習してる。', '到了岸上会有回声，所以我们一直在练怎么停。')],
  seal: [w('She asks why the ice gets smaller. I say it is saying goodbye slowly.', 'どうして氷はちいさくなるのって。ゆっくりさよならしてるのよ、と答えたわ。', '她问冰为什么越来越小，我说它在慢慢地说再见。'), w('She can swim already. She says she cannot, so that I carry her.', 'もう泳げるのよ。泳げないふりをするの。だっこがいいから。', '她早就会游泳了，偏说不会，好让我背。'), w('One day she will share ice with me. I am in no hurry.', 'いつか、この子がわたしに氷を分けてくれる。いそがないけどね。', '有一天会轮到她给我分冰，我不急。')],
  walrus: [w('A small piece, I always say. If I said "big", you would worry.', '小さいのでいい、と言うんだ。大きいのと言えば、きみが心配する。', '我总说小小一块就行。说要大的，你会为难。'), w('My mother cut ice too. For herself she kept the piece with the best view.', '母も氷を分けるひとでね。自分には、ながめのいいところをのこした。', '我母亲也分冰。她给自己留的，总是看得最远的那一块。'), w('It was never about the ice, child. Somebody asked me how much room I need.', '氷のことじゃないのさ。どれくらい場所がいるか、きいてくれたことだよ。', '其实不是为了冰。是因为有人问我：你要多大的地方？')],
  bear: [w('The map was a present. It is of a different ocean, but it is a present.', '地図はもらいもの。べつの海のだけど、もらいものだから。', '地图是别人送的。画的是另一片海，可到底是送的。'), w('I turned left at the big star. There were two big stars.', '大きな星で左へまがった。大きな星が、ふたつあった。', '我在大星星那里左转。结果有两颗大星星。'), w('I think I will stop looking for the north. It is quite nice where everyone is.', '北をさがすのは、もうやめようかな。みんながいるところ、いいですね。', '我想不找北边了。大家在的地方就挺好。')],
};
export const LOOK: Record<Look, Line> = {
  first: w('First cut', 'はじめの一切れ', '第一刀'), just: w('Just right', 'ぴったり', '刚刚好'), hair: w('By a hair', '髪の毛ひとすじ', '差一根头发'), dot: w('Not even that', 'それすらない', '连头发也没差'), triangle: w('Three corners', 'さんかく', '三个角'), square: w('Four corners', 'しかく', '四个角'), round: w('Almost round', 'まんまる', '圆圆的'), long: w('Long one', 'ながい', '长长一条'), needle: w('Needle', '針みたい', '像根针'), half: w('Half and half', 'はんぶんこ', '一人一半'), bigger: w('The bigger half', '大きいほう', '给了大的'), gift: w('Far too kind', 'おひとよし', '太大方了'),
  crash: w('Crumbled', 'くだけた', '碎了'), again: w('Second try', 'やりなおし', '第二刀才准'), three: w('Three in a row', '三つつづけて', '连着三次'), five: w('Five in a row', '五つつづけて', '连着五次'), all: w('A whole trip', '旅ぜんぶ', '一趟全准'), crumb: w('A crumb for me', 'ぼくは、かけら', '只剩一点点'), home: w('Room to dance', 'おどれるくらい', '剩得能跳舞'), crack: w('Along the crack', 'ひびにそって', '顺着裂缝'), bags: w('Bags and all', '荷物ごと', '连行李都合适'), warm: w('In warm water', 'あたたかい海で', '暖流里也准'), walrus: w('The old man\'s fit', 'だんなサイズ', '老爷的尺寸'), bear: w('Bear shaped', 'クマサイズ', '熊的尺寸'),
};
