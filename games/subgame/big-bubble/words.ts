// Big Bubble, Little Bubble, every word in three languages, each written for itself.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [string, string, string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['Big Bubble,\nLittle Bubble', '大きい泡は\n追いつく', '大泡泡\n追小泡泡'],
  subtitle: ['Small ones first. The big one will catch up.', '小さいのを先に。大きいのが追いつくよ。', '先放小的，大的会追上去'],
  start: ['Take a breath', '息をすって', '吸一口气'], goOn: ['Next water', 'つぎの水へ', '去下一处'], map: ['Waters', '水めぐり', '十四处水'], help: ['How to play', '遊びかた', '怎么玩'], shop: ['Pearl shop', '真珠のお店', '珍珠铺'], album: ['Photographs', '写真', '合影'], night: ['Long night', '長い夜', '长夜'],
  first: ['Hold to blow, let go to send', '押してふくらませ、はなして上へ', '按住吹，松手放'],
  firstKeys: ['Hold Space to blow, arrows to move', 'スペースを押してふくらませ、矢印で移動', '按住空格吹，方向键换水柱'],
  letGo: ['Let go!', 'はなして！', '松手！'],
  move: ['Touch another column to go there', 'ほかの列にさわると、そこへ行く', '点另一条水柱就过去'],
  five: ['Five is too big for one breath. A small one first, then a big one', '五つは一息では無理。小さいのを先に、大きいのをあとから', '五格一口气吹不出来，先放个小的，再放大的'],
  again8: ['Like this: ~', 'こうするんだ：~', '照这样放：~'],
  big: ['Too big', '大きすぎ', '太大了'], small: ['Too small', '小さすぎ', '托不起来'], drift: ['~ drifted off', '~は流れていった', '~漂走了'],
  need: ['Lift # of ~', '~匹のうち#匹を空へ', '~ 位客人，送走 # 位'], left: ['# may drift off', '#匹までなら流れてもいい', '最多漂走 # 位'],
  passed: ['# friends in the air', '#匹、空へ', '送走了 # 位'], failed: ['Too many drifted by', '流れていった子が多すぎた', '漂走的太多了'], perfect: ['Nobody drifted off!', 'だれも流れなかった！', '一位都没漂走！'],
  largest: ['Largest bubble #', 'いちばん大きい泡 #', '最大的泡泡 # 格'], streak: ['# lifted in a row', '続けて#匹', '连着送走 # 位'],
  next: ['Next water', 'つぎの水へ', '下一处'], again: ['Again', 'もう一度', '再来一次'], back: ['Back', 'もどる', '返回'], ok: ['Got it', 'わかった', '知道了'],
  buy: ['Buy', '買う', '买下'], have: ['Yours', '手に入れた', '已经有了'], poor: ['# more pearls', 'あと#つぶ', '还差 # 颗'],
  pause: ['Breathe out', 'ひと息', '歇口气'], resume: ['Go on', 'つづける', '接着吹'], restart: ['Start again', 'はじめから', '从头来'], leave: ['Waters', '水めぐり', '去别处'],
  nightHow: ['Guests keep coming. Ten may not drift off', 'お客は次々に来る。十匹流れたらおしまい', '客人不停地来，漂走十位就结束'], nightDone: ['# lifted tonight', '今夜は#匹', '今晚送走 # 位'], nightBest: ['Best #', '最高 #', '最好 # 位'], nightSame: ['Everyone has the same guests today', '今日のお客は、みんな同じ', '今天每个人遇到的客人都一样'],
  photoHow: ['Ten of a kind in a row, none lost, and you get a photograph', '同じ子を続けて十匹。一匹も流さなければ写真がもらえる', '同一种客人连着送走十位，就留一张合影'],
  close: ['Good night', 'おやすみ', '晚安'],
  help1: ['Hold anywhere and the frog blows: the longer, the bigger, up to four. Let go and the bubble rises.', 'どこでも押しているあいだ、カエルがふくらませる。長いほど大きく、四つまで。はなすと上がっていく。', '按住哪里都行，青蛙就吹泡泡，按得越久越大，最大四格。松手，泡泡往上升。'],
  help2: ['Big bubbles rise faster. One that catches a smaller one swallows it, and the sizes add up. Two of the same never meet.', '大きい泡ほど速い。小さいのに追いつくと飲みこんで、大きさが足される。同じ大きさは会えない。', '大泡泡升得快，追上前面的小泡泡就吞下去，大小相加。一样大的永远碰不上。'],
  help3: ['Guests want exactly their number. The leaf turns yellow, then brown, and then they are gone.', 'お客がほしいのは、ぴったりの数。葉っぱが黄色、茶色になったら、もうすぐ流れてしまう。', '客人要几格就得正好几格。叶子变黄、变棕，再不来就漂走了。'],
  help4: ['For seven, send three ones and then a four. There are three columns, and you can work under all of them.', '七つなら、一つを三回、そのあと四つ。列は三本。どの下でも吹ける。', '要七格，就先放三个一格，再放一个四格。水柱有三条，可以来回照顾。'],
};
export const PLACE: Line[] = [['Pond', '池', '池塘'], ['Under the lotus', 'はすの下', '荷叶下'], ['Waterweed', '水草のふち', '水草边'], ['Old well', '古い井戸', '旧水井'], ['Fountain', '噴水', '喷泉'], ['River bend', '川の曲がり', '河湾'], ['Sunken ship', '沈んだ船', '沉船'], ['Behind the fish market', '魚市場のうら', '鱼市后面'], ['Foot of the falls', '滝の下', '瀑布脚下'], ['Ice cave', '氷のほら', '冰洞'], ['Coral', 'さんご', '珊瑚'], ['Edge of the deep', '海のふち', '海沟口'], ['On the whale', 'くじらの背', '鲸鱼背上'], ['Under the moon', '月の下', '月亮底下']];
export const GUEST: Line[] = [['The dragonfly', 'とんぼ', '蜻蜓'], ['The snail', 'かたつむり', '蜗牛'], ['The duckling', 'あひるの子', '小鸭'], ['The hedgehog', 'はりねずみ', '刺猬'], ['The cat', 'ねこ', '猫'], ['The otter', 'かわうそ', '水獭'], ['The penguin', 'ペンギン', '企鹅'], ['The raccoons', 'あらいぐま夫婦', '浣熊夫妇'], ['The little whale', 'くじらの子', '鲸鱼宝宝']];
export const THING: Line[] = [['Notched tube', '目もりの管', '刻度管'], ['Flippers', '足ひれ', '蛙蹼'], ['Resting leaf', 'ひと休みの葉', '歇脚叶'], ['Big belly', '大きなおなか', '大肚子']];
export const THING_DOES: Line[] = [['Every size holds a little longer, easier to hit', '一つ一つの目もりが長くなり、合わせやすい', '每一格停得久一点，更容易吹准'], ['From column to column in no time', '列から列へ、あっというま', '换水柱快了一倍多'], ['The first bubble of two or more rests a second', '二つ以上の最初の泡が、一秒休んで次を待つ', '两格以上的头一个泡泡会歇一秒，等后面的'], ['One breath can reach five', '一息で五つまで', '一口气能吹到五格']];
/** The old turtle, and what a kind says when it has its photograph. */
export const TURTLE: Line[] = [['The slow ones need a head start. I would know.', 'のろいのは先に出るんだ。わしのことさ。', '慢的要先走，这话说的是我。'], ['Two of the same never meet.', '同じ大きさは、いつまでも会えない。', '一样大的两个，永远碰不上。'], ['Let go. Now you can only watch.', 'はなしたら、あとは見るだけ。', '手松了，剩下的就只能看着。'], ['Three columns, one mouth. Start with the brown leaf.', '列は三本、口は一つ。茶色い葉っぱから。', '三条水柱一张嘴，先顾叶子棕的。']];
export const SAYS: Line[] = [['Higher than my wings go!', '羽より高い！', '比我自己飞得还高！'], ['Fast! So fast!', '速い、速すぎる！', '好快，太快了！'], ['I can see my mother from here.', 'お母さんが見える。', '我看见妈妈了。'], ['It did not pop. I held my spikes in.', '割れなかった。とげ、がまんしたの。', '没破，我把刺都收着呢。'], ['I meant to do that.', 'そのつもりだった。', '我本来就打算上去。'], ['My pearl came too.', '真珠もいっしょ。', '我的珍珠也一起来了。'], ['So this is flying.', 'これが、飛ぶってことか。', '原来这就是飞。'], ['Oh! The house looks tiny.', 'わあ、おうちが豆つぶだ。', '哎呀，家变得好小。'], ['Again! Again!', 'もう一回！もう一回！', '再来！再来！']];
export const ENDING: Line[] = [['Everyone is up there now.', 'みんな、上へ行った。', '大家都上去了。'], ['The frog takes one more breath,', 'カエルはもう一つ息をすって、', '青蛙又吸了一口气，'], ['and this one is for itself.', 'こんどは、自分のために。', '这一个，是吹给自己的。']];
