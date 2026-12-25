// Open at Eight: every word in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'en' | 'ja' | 'zh';
export type Words = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
/** `#1`, `#2` are filled in. */
export const say = (x: Words, l: Lang, ...a: (string | number)[]): string => x[l].replace(/#(\d)/g, (_, n) => String(a[+n - 1] ?? ''));

export const TITLE = w('Open at Eight', '八時に咲く', '八点开花');
export const FLOWER: Words[] = [
  w('Moonflower', '夕顔', '夕颜'), w('Night jasmine', '夜香木', '夜茉莉'), w('Star lily', '彼岸の星', '星石蒜'), w('White tobacco', '花たばこ', '白烟草'), w('Pink', '撫子', '石竹'),
  w('Evening primrose', '月見草', '月见草'), w('Larkspur', '飛燕草', '飞燕'), w('Night cereus', '月下美人', '昙花'), w('Morning bell', '朝の鈴', '朝铃'), w('Night waterlily', '夜の睡蓮', '夜睡莲'),
];
export const HABIT: Words[] = [
  w('The easy one.', 'いちばん気さく。', '最好说话。'), w('Neither fast nor slow.', '急がず、のんびりもせず。', '不快也不慢。'), w('Wants it a little early.', 'すこし早めがお好き。', '要早一点。'), w('Water it right at the start.', 'はじまったら、まずこの子。', '一开场就浇它。'), w('Looks like a moonflower. Closes sooner.', '夕顔に似て、気がみじかい。', '看着像夕颜，谢得早。'),
  w('First of all, before it is dark.', '暗くなる前の、いちばん手。', '天没黑就先浇它。'), w('Waits for nobody.', 'だれも待たない。', '不等人。'), w('The event of the evening.', '今夜の主役。', '一晚的头等大事。'), w('Twelve seconds, then twelve more.', '十二秒で咲き、十二秒で閉じる。', '十二秒开，十二秒谢。'), w('Slow to come, quick to go.', '来るのはゆっくり、帰るのは早い。', '来得最慢，走得最快。'),
];
export const TOOL: Record<string, [Words, Words]> = {
  can4: [w('Bigger can', '中のじょうろ', '中水壶'), w('Waters 4 flowers', '一杯で4本', '一壶浇 4 棵')], sandals: [w('Straw sandals', 'わらじ', '草鞋'), w('Walk a little faster', '足がすこし速くなる', '走得快一点')], can5: [w('Large can', '大きなじょうろ', '大水壶'), w('Waters 5 flowers', '一杯で5本', '一壶浇 5 棵')],
  spout: [w('Wide spout', '広い口', '宽壶嘴'), w('Done in 1.5 seconds', '水やりが1.5秒に', '浇一棵 1.5 秒')], can7: [w('Copper can', '銅のじょうろ', '铜水壶'), w('Waters 7 flowers', '一杯で7本', '一壶浇 7 棵')], soft: [w('Soft shoes', 'やわらかい靴', '软底鞋'), w('Walk faster still', '足がもっと速くなる', '走得更快')], watch: [w('Pocket watch', '懐中時計', '怀表'), w('Shows the best second, right by the flower', '花のそばで、いちばんいい一秒を指す', '站在花旁，指出最好的那一秒')],
};
export const GUEST: Words[] = [
  w('Grandmother next door', 'となりのおばあさん', '隔壁奶奶'), w('The baker, late from work', '仕事帰りのパン屋さん', '晚下班的面包师'), w('Three children', '三人の子ども', '三个孩子'), w('Back from the sea', '海から帰った人', '出海回来的人'), w('A painter of nights', '夜を描く人', '画夜景的人'),
  w('The teacher from the observatory', '天文台の先生', '天文台的老师'), w('Two on their first evening', 'はじめてのふたり', '第一次约会的两位'), w('A doctor who cannot sleep', '眠れない医者', '失眠的医生'), w('The firework maker', '花火師', '放烟火的师傅'), w('Someone who planted here before', '昔、ここに植えた人', '从前种下这座园子的人'),
];
/** Three lines each: at the first evening, at the second, and when everything is open. */
export const TALK: Words[][] = [
  [w('I only came to borrow sugar.', 'お砂糖を借りにきただけなのに。', '我本来只是来借点糖。'), w('They waited for me?', 'わたしを待ってたの？', '它们是在等我？'), w('Come, child, sit. You ran all evening.', 'おすわり。ずっと走ってたでしょう。', '坐会儿，你跑了一晚上。')],
  [w('I bake from three. At eight my day is over.', '三時から焼いて、八時でおしまい。', '我三点起来烤面包，八点一天就完了。'), w('Bread rises, too. You know about waiting.', 'パンもふくらむまで待つ。わかるでしょう。', '面包也要等它发，你懂的。'), w('I left something warm on the bench.', 'ベンチに、あたたかいの置いとくよ。', '长椅上给你留了个热的。')],
  [w('Which one is mine?', 'ぼくのは、どれ？', '哪一棵是我的？'), w('We counted to eight. Three times!', '八つ数えたよ。三回も！', '我们数到八了，数了三遍！'), w('Nobody pushed. Nobody picked. Promise.', 'おしてない。とってない。ほんとだよ。', '没有挤，也没有摘，真的。')],
  [w('Four months of blue. Then this.', '四か月、青ばかり。そして、これ。', '看了四个月的蓝，然后是这个。'), w('Out there I missed smells most.', '沖では、匂いがいちばん恋しい。', '在海上，最想的是气味。'), w('I will tell the others it exists.', '仲間に話すよ。ほんとにあるって。', '我要告诉船上的人，真有这么个地方。')],
  [w('Please, nobody light a lamp.', 'どうか、灯りはつけないで。', '拜托，谁也别点灯。'), w('Black is never black. Look at that corner.', '黒は、黒じゃない。あの隅を見て。', '黑从来不是黑，你看那个角。'), w('I brought too few colours.', '絵の具が、足りなかった。', '颜料带少了。')],
  [w('Your stars open later than mine.', 'きみの星は、うちのより遅いね。', '你的星星比我的开得晚。'), w('Eight sharp. We should hire you.', '八時ちょうど。うちに来ないか。', '八点整。真该请你去我们那儿。'), w('Tonight I forgot to look up.', '今夜は、上を見るのを忘れた。', '今晚我忘了抬头。')],
  [w('Could that corner be the first thing we see?', 'あの隅が、最初に見えたらいいな。', '能让我们先看见那个角吗？'), w('I had something to say. Later, then.', '言うことがあったのに。あとでいいや。', '我本来有话要说，等会儿再说吧。'), w('We will come back in a year. Both of us.', '一年後に来ます。ふたりで。', '一年以后再来，两个人一起。')],
  [w("I had an hour. I'm glad it was this one.", '一時間だけ空いて。この一時間でよかった。', '我就一个钟头空，幸好是这个钟头。'), w('Which one is the slow one?', 'いちばんのんびりなのは、どれです？', '哪一棵最慢？'), w('I think I could sleep now.', '今夜は、ねむれそうです。', '我觉得今晚睡得着了。')],
  [w('Mine are over in four seconds.', 'おれの花は、四秒で終わる。', '我的花四秒就没了。'), w('You light them one by one. So do I.', 'ひとつずつ火を入れる。おなじだな。', '一个一个点着，跟我一样。'), w('No bang at all. I like it.', '音がない。いいもんだ。', '一声都不响，真好。')],
  [w('You water the cereus first. Good.', '月下美人から水を。そう、それでいい。', '先浇昙花，对。'), w('I never managed all eighteen.', '十八本ぜんぶは、わたしにもできなかった。', '十八棵全开，我一次也没做到。'), w('Leave the gate open tonight.', '今夜は、門をあけたままに。', '今晚门就别关了。')],
];
/** Twenty pages somebody left on the bench. Together they say why the garden opens at eight. */
export const PAGES: Words[] = [
  w('She drives the last tram. It passes our gate at eight.', '妻は終電の運転士。八時に、うちの門の前を通る。', '她开末班电车，八点从我们门口过。'), w('For four seconds she can look over the hedge.', '四秒だけ、垣根ごしに庭が見える。', '有四秒钟，她能越过树篱看一眼。'), w('Roses are asleep by then. I pulled up the roses.', 'その頃、薔薇は眠っている。薔薇は抜いた。', '那时候玫瑰都睡了。我把玫瑰拔了。'), w('A man at the market sold me seeds that open in the dark.', '市場で、暗くなると咲く種を買った。', '在集市上买到天黑才开的种子。'), w('First evening: three flowers, all of them ten minutes late.', '一日目。三輪とも、十分遅刻。', '头一晚，三朵，都晚了十分钟。'),
  w('Now I write down how long each one takes.', 'どれが何分で咲くか、書いておくことにした。', '从今天起，每种要等多久，我都记下来。'), w('She rang the bell! One was open.', 'ベルが鳴った！ 一輪、咲いていた。', '她拉铃了！有一朵开着。'), w('I dug a second bed across the stream and got my feet wet.', '小川の向こうにも花壇を。足はびしょぬれ。', '在小溪那边又挖了一片，鞋全湿了。'), w('She says I may move the jasmine. From the tram it hides the lily.', '夜香木を動かしてと言われた。電車からは百合が隠れるそうだ。', '她说茉莉得挪一挪，从车上看，它挡着石蒜。'), w('Thirty years I walked slowly. Now I run with a watering can.', '三十年のんびり歩いてきた。いまはじょうろを持って走る。', '慢悠悠走了三十年，现在提着水壶跑。'),
  w('The primrose must be watered while she is still having tea.', '月見草の水やりは、妻がまだお茶を飲んでいる頃。', '浇月见草的时候，她还在喝茶呢。'), w('Rain. The flowers did not need me. I stood there anyway.', '雨。花にわたしは要らなかった。それでも立っていた。', '下雨。花用不着我，我还是站着。'), w('The passengers have begun to sit on the left side.', '乗客が、左側に座るようになった。', '乘客开始都坐到左边了。'), w('A boy got off one stop early, just to look.', '見るためだけに、一つ手前で降りた子がいた。', '有个孩子提早一站下车，就为了看。'), w('The cereus opened once a year for my father. For her, it does every evening.', '父のときは年に一度だった月下美人が、妻には毎晩咲く。', '昙花给我父亲一年开一次，给她天天开。'),
  w('Her last evening at the wheel. I left the gate open.', '妻の最後の運転の日。門をあけておいた。', '她最后一次开车，我把门开着。'), w('The tram stopped. It is not supposed to stop here.', '電車がとまった。ここは駅じゃないのに。', '电车停下了，这儿本来没有站。'), w('Everyone got off. Forty people and a dog.', 'みんな降りてきた。四十人と、犬が一匹。', '大家都下来了，四十个人，一条狗。'), w('Now she sits on the bench and tells me I am late.', 'いまは妻がベンチに座って、遅いよ、と言う。', '现在她坐在长椅上，说我又晚了。'), w('Whoever has the can after me: eight o\'clock. Somebody will be passing.', 'このじょうろを継ぐ人へ。八時です。きっと、だれかが通ります。', '给以后提这把壶的人：八点。总会有人路过的。'),
];
export const T = {
  under: w('The gate opens at eight. So should the flowers.', '門がひらくのは八時。花も、おなじ時間に。', '门八点开，花也要八点开。'),
  begin: w('Begin the evening', '夕方をはじめる', '今晚开始'), nights: w('Evenings', '夜の一覧', '每一晚'), shed: w('Tool shed', '道具小屋', '工具棚'), pages: w('Notes from the bench', 'ベンチの手記', '长椅上的笔记'), own: w('A garden of my own', 'わたしの庭', '自己的园子'), help: w('How it works', 'あそびかた', '怎么玩'),
  night: w('Evening #1', '#1日目の夜', '第 #1 晚'), wants: w('#1 of #2 open at eight', '八時に #2本中 #1本', '八点要开 #1 棵，一共 #2 棵'), all: w('All open', 'ぜんぶ咲いた', '一棵不少'), locked: w('Not yet', 'まだ先', '还没到'),
  look: w('Look round first. The evening waits.', 'まずは見てまわって。夕方は待ってくれる。', '先看看园子，不着急。'), start: w('Start the clock', '時計をうごかす', '开始走钟'), order: w('Tap flowers to note an order', '花をタップすると順番のメモ', '点花可以记个次序'), place: w('Drag the two loose flowers where you like', '二本は、好きな場所へ動かせます', '这两棵花可以拖到你喜欢的地方'), corner: w('Flowers with a ribbon must all be open', 'リボンの花は、ぜんぶ咲かせて', '系丝带的花必须都开'),
  first1: w('Tap a flower to walk there', '花をタップして、そばへ', '点一棵花，走过去'), first1k: w('Walk to a flower with the arrows', '矢印キーで花のそばへ', '用方向键走到花旁边'), first2: w('Tap it again to water it', 'もう一度タップで水やり', '再点一下，给它浇水'), first2k: w('Press Space to water it', 'スペースキーで水やり', '按空格浇水'), first3: w('Water now, bloom later', '水はいま、花はあとで', '现在浇，过一会儿才开'), band: w('The bright part must cover eight o\'clock', '明るいところを、八時にかさねて', '让亮的那段盖住八点'), wait: w('Not yet. Wait beside it a little', 'まだ早い。そばで少し待って', '还早，在旁边等一等'), now: w('Now!', 'いま！', '就是现在！'),
  empty: w('Empty. The well is over there', 'からっぽ。井戸はあちら', '空了，井在那边'), full: w('Full again', '満タン', '打满了'), just: w('just right', 'ぴったり', '正好'), early: w('#1 s early', '#1秒早い', '早 #1 秒'), late: w('#1 s late', '#1秒遅い', '晚 #1 秒'), dry: w('no water', '水なし', '没浇'), once: w('It has had its water', 'もう水はもらったよ', '这棵浇过了'), noband: w('From tonight the bands hide. The two numbers stay: wait, open', '今夜から帯はかくれます。残るのは二つの数字、待つ・咲く', '今晚起时间带收起来，只留两个数：等多久、开多久'), eye: w('Eye: every band for two seconds', '目のボタンで、帯が二秒だけ見える', '按眼睛，时间带出现两秒'),
  sec: w('#1 s to eight', '八時まで #1秒', '离八点 #1 秒'), eight: w('Eight o\'clock. Look at them.', '八時です。ほら、見て。', '八点了，你看。'), missed: w('#1 still asleep, or already gone', '#1本は、まだか、もう。', '有 #1 棵没赶上'), cornerMiss: w('The corner they asked for was not open', '約束の隅が、咲いていなかった', '他们想先看见的那个角没有全开'), got: w('#1 open', '#1本 咲いた', '开了 #1 棵'),
  again: w('Same garden, tomorrow evening', 'あしたの夕方、おなじ庭で', '明晚，还是这园子'), next: w('Next evening', 'つぎの夜へ', '下一晚'), list: w('Evenings', '夜の一覧', '每一晚'), page: w('A page lies on the bench', 'ベンチに一枚の紙', '长椅上有一页纸'), half: w('half', '半分', '一半'),
  buy: w('Buy', '買う', '买'), have: w('Yours', 'もってる', '有了'), more: w('#1 more', 'あと #1', '还差 #1'), empties: w('Nothing here yet. When all flowers of an evening open, a page is left on the bench.', 'まだ何もありません。一晩の花がぜんぶ咲くと、ベンチに一枚残ります。', '还什么都没有。哪一晚的花全开了，长椅上就多一页。'),
  resume: w('Go on', 'つづける', '继续'), redo: w('Again', 'もう一度', '重来'), title: w('To the start page', 'はじめの画面へ', '回到开头'), paused: w('The clock stands still', '時計はとまっています', '钟停着'), back: w('Back', 'もどる', '回去'), close: w('Close', '閉じる', '关上'),
  plant: w('Pick a flower, tap a plot', '花をえらんで、花壇をタップ', '选一种花，点一块地'), clear: w('Empty it', 'ぜんぶ抜く', '清空'), openIn: w('Gate opens after #1 s', '門がひらくまで #1秒', '#1 秒后开门'), try: w('Water it', '水をやる', '来浇'), unfair: w('Not even a perfect gardener gets nine in ten open here. Give more time or fewer flowers.', '名人でも九割は咲かせられません。時間をのばすか、花をへらして。', '再厉害的人也开不了九成。时间长一点，或者少种几棵。'), few: w('Plant at least three', '三本は植えて', '至少种三棵'), code: w('Code of this garden. Send it to a friend, or paste theirs:', '庭の合言葉。友だちに送ったり、もらったのを貼ったり：', '园子的暗号，发给朋友，或者把朋友的贴进来：'), visit: w('Visit', 'たずねる', '去看看'), badcode: w('No garden with this code', 'その合言葉の庭はありません', '没有这个暗号的园子'), after: w('Opens after the last evening', '最後の夜のあとで', '走完最后一晚以后'), best: w('Best: #1 of #2', '最高 #2本中 #1本', '最好：#2 棵开了 #1 棵'),
  how1: w('After its water every flower waits: the thin line. Then it stays open for a while: the bright bar. When the bright bar covers the lamp of eight o\'clock, that is the moment for the water.', '細い線は、水のあと待つ時間。明るい帯は、咲いている時間。明るい帯が八時の灯りにかさなったら、水やりの時。', '细线是浇完要等的时间，亮条是开着的时间。亮条盖住八点那盏灯的时候，就该浇它。'), how2: w('Slow ones first, quick ones last. One watering for each flower. The can runs dry: fill it at the well.', 'のんびり屋から先に、せっかちは最後に。水やりは一本に一度だけ。じょうろが空になったら井戸へ。', '慢的先浇，快的后浇。每棵只能浇一次。壶空了，回井边打水。'), touch: w('Tap: walk · tap the flower beside you: water', 'タップで歩く・そばの花をタップで水やり', '点哪儿走到哪儿 · 点身边的花就浇'), keys: w('Arrows: walk · Space: water · Tab: bands · Esc: pause', '矢印：歩く・スペース：水やり・Tab：帯・Esc：とめる', '方向键走 · 空格浇 · Tab 看时间带 · Esc 停'), pad: w('Stick: walk · A: water · X: bands · Start: pause', 'スティック：歩く・A：水やり・X：帯・Start：とめる', '摇杆走 · A 浇 · X 看时间带 · Start 停'),
  finale: w('Twenty evenings. The garden opens at eight, whoever passes.', '二十の夜。だれが通っても、庭は八時に咲く。', '二十晚。不管谁路过，园子都在八点开。'),
};
