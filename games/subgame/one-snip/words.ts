// Every word of the game, in English, Japanese and Chinese, each written for itself.
export type T = [string, string, string];
export const say = (t: T, lang: number, ...v: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

export const W: Record<string, T> = {
  title: ['Fold, Fold,\nSnip', '折って、\nちょきん', '折几下，\n剪一刀'],
  intro: ['Fold red paper, snip, open. One cut can be eight, if you know where the folds are.', '赤い紙を折って、切って、ひらく。折り目しだいで、ひと切りが八つになる。', '红纸折一折，剪一刀，打开。会折的人，一刀就是八个。'],
  start: ['Take the scissors', 'はさみを持つ', '拿起剪刀'],
  goOn: ['Next window', 'つぎの窓へ', '去下一扇窗'],
  street: ['The street', '通りを見る', '看看这条街'],
  here: ['The street', 'この通り', '这条街'],
  shop: ['Paper box', '紙の箱', '纸盒子'],
  daily: ["Today's pattern", '今日のもよう', '今天的花样'],
  own: ['Blank paper', 'まっさらな紙', '空白的红纸'],
  later: ['After window {0}', '{0}枚目のあとで', '第 {0} 扇窗以后'],
  back: ['Back', 'もどる', '返回'],
  // On the table.
  snip: ['Snip', 'ちょきん', '剪'],
  turn: ['Turn', 'まわす', '转'],
  flip: ['Flip', 'うらがえす', '翻面'],
  open: ['Open one layer', '一枚ひらく', '打开一层'],
  pull: ['Now take the round grip and pull the paper open.', '丸いつまみを引いて、紙をひらいて。', '现在拉住圆扣，把纸打开。'],
  off: ['The scissors must stay on the paper.', 'はさみが紙からはみだすよ。', '剪刀要整个放在纸上。'],
  none: ['Nothing left to cut there.', 'そこはもう穴。', '那儿已经是洞了。'],
  out: ['No snips left. Open it, or take one back.', 'もう切れない。ひらくか、ひとつもどそう。', '刀数用完了。打开看看，或者退一步。'],
  // When it does not fit.
  wrong: ['Not this window. The house next door wants it.', 'この窓じゃないみたい。となりの家がほしいって。', '不是这扇窗的，隔壁那家想要。'],
  wrongMore: ['Blue rings: holes too many. Yellow: still missing.', '青い輪は、よけいな穴。黄色は、足りない穴。', '蓝圈是多剪的洞，黄圈是还缺的。'],
  stepBack: ['Take one back', 'ひとつもどす', '退一步'],
  give: ['Give it away', 'あげちゃう', '送给隔壁'],
  given: ['Next door, in the house of crooked patterns, a light goes on. That makes {0}.', 'となりの「ゆがみ窓の家」に、あかりがついた。これで{0}枚。', '隔壁“歪窗花”那家也亮了，已经贴了 {0} 张。'],
  hint1: ['That piece is there only once. Open the paper all the way before you cut it.', 'そこは一つだけ。ぜんぶひらいてから切るところだ。', '这块只有一个，全打开以后再剪。'],
  hint2: ['There are only two of that piece. One fold is enough for it.', 'そこは二つだけ。一回折ったところで切ればいい。', '这块只有两个，折一次的时候剪。'],
  hint4: ['Four of that piece. It wants two folds.', 'そこは四つある。二回折ったときの分だよ。', '这块有四个，折两次的时候剪。'],
  hint8: ['Eight of that piece. Cut it while the paper is thickest.', 'そこは八つ。いちばん厚いときに切ろう。', '这块有八个，趁最厚的时候剪。'],
  // When it fits.
  fits: ['There. The light comes through.', 'ほら、光が通った。', '好了，光透过来了。'],
  least: ['{0} snips. Fewer is impossible.', '{0}回。これより少なくはできない。', '{0} 刀，再少谁也剪不出来。'],
  more: ['{0} snips. {1} would do.', '{0}回で切れた。じつは{1}回でもできる。', '{0} 刀。其实 {1} 刀就够。'],
  next: ['Next window', 'つぎの窓', '下一扇窗'],
  again: ['Once more', 'もういちど', '再剪一次'],
  toStreet: ['Out to the street', '通りへ出る', '到街上看看'],
  // The pattern, larger.
  look: ['Here the pattern is large. With the pencils you can mark which holes belong together.', 'もようを大きく。色えんぴつで、いっしょに切る穴に印をつけられる。', '花样放大看。用彩铅笔把同一刀的洞涂上记号。'],
  lookOnly: ['The same pattern, large. Which holes are twins?', '大きくしたもよう。どれとどれが、ふたご？', '放大的花样。哪几个洞是一对？'],
  wipe: ['Rub out all', 'ぜんぶ消す', '全擦掉'],
  // Tools.
  lightOn: ['Held against the window: bright dots fall on holes only. Pale ones would cut too much.', '窓にかざすと、明るい点は切ってよい所。うすい点は、切りすぎになる。', '举到窗前看：亮点可以剪，淡点会剪多。'],
  keepOn: ['A fresh sheet. The first try is kept; the same button brings it back.', '新しい紙。さっきの一枚は、同じボタンでもどってくる。', '换了张新纸。刚才那张留着，再按一次就换回来。'],
  // Pause.
  pause: ['The scissors are resting', 'はさみ、ひとやすみ', '剪刀歇一会儿'],
  resume: ['Go on', 'つづける', '接着剪'],
  reset: ['A new sheet', '新しい紙で', '换张新纸'],
  // The paper box.
  shopText: ['Scraps buy paper and lamps. They change how it looks, never how it cuts.', '紙きれは、色紙やあかりと取りかえられる。変わるのは見た目だけ。', '彩纸能换新纸和新灯，只改样子，不改剪法。'],
  poor: ['Not enough scraps yet. The fewer snips, the more you keep.', '紙きれが足りない。少ない回数で切るほど、多くのこるよ。', '彩纸还不够。刀数越少，剩下的越多。'],
  using: ['in use', '使用中', '正用着'],
  owned: ['yours', '手持ち', '已有'],
  // Every day.
  today: ['Today', '今日', '今天'],
  yesterday: ['Yesterday', 'きのう', '昨天'],
  daysAgo: ['{0} days ago', '{0}日前', '{0} 天前'],
  dailyText: ['A new pattern every day. Old ones stay in the drawer for a week.', '毎日ひとつ、新しいもよう。一週間は引き出しにのこる。', '每天一张新花样，过去的在抽屉里放一个星期。'],
  // One's own.
  ownText: ['Your street. Twelve windows, and nobody says what belongs in them.', 'あなたの通り。十二の窓に、何を貼ってもいい。', '你自己的街。十二扇窗，贴什么都行。'],
  ownCut: ['Fold as you like, cut as you like. With the curve you draw a line, and what is inside falls out.', '好きに折って、好きに切る。「曲線」なら、指でかこんだ所が落ちる。', '随便折，随便剪。用曲线的时候，手指圈住的那块会掉下来。'],
  curve: ['Curve', '曲線', '曲线'],
  hang: ['Hang it', '貼る', '贴上'],
  fresh: ['New sheet', '新しい紙', '换张纸'],
  photo: ['Keep a picture', '写真にのこす', '存成图'],
  end: ['The whole street is lit. Somebody has put blank paper on your table.', '通りじゅうに、あかりがともった。机の上に、まっさらな紙がおいてある。', '整条街都亮了。你桌上多了一叠空白的红纸。'],
};

export const HOUSES: T[] = [
  ['Bakery', 'パン屋さん', '糕饼铺'], ['The Zhaos', 'チャオさんの家', '赵家'], ['Piano upstairs', '二階のピアノ', '二楼学琴的孩子'], ['The tailor', '仕立屋さん', '裁缝'],
  ['The doctor', 'お医者さん', '医生'], ['Empty house', '空き家', '空房子'], ['Noodle stand', '麺の屋台', '面摊'], ['Two sisters', 'ふたりの姉妹', '两位老姐妹'],
  ['Lamp maker', 'あかり職人', '灯匠'], ['The library', '図書室', '图书室'], ['Ferry landing', '渡し場', '渡船站'], ['Your home', 'わたしの家', '自己家'],
];
export const MOVED: T = ['New neighbours', '越してきた家族', '新搬来的一家'];

/** What is said before the first snip; the others get one of ASKS. */
export const TEACH: Record<number, T> = {
  0: ['Take the round grip on the right edge and bring it over to the left. Then one snip is two.', '右のはしの丸いつまみを、左のはしまで。そこで切れば、ひと切りで二つ。', '拉住右边的圆扣，折到左边去。这时候剪，一刀两个洞。'],
  1: ['The strip can be turned, so that it stands.', '長いはさみは、まわすと縦になる。', '条剪可以转，转过来就是竖的。'],
  3: ['This one is alike above and below. Fold it the other way.', 'こんどは上と下が同じ形。折る向きを変えよう。', '这张上下一样，换个方向折。'],
  4: ['Fold twice: then one snip makes four.', '二回折ると、ひと切りで四つ。', '折两次，一刀就是四个。'],
  7: ['New: folds from corner to corner.', '新しい折りかた。角と角を合わせる。', '新折法：角对着角。'],
  9: ['Four corners alike, one different. Open the paper all the way and snip once more. And take these pencils.', '同じ角が三つ、ちがう角が一つ。ぜんぶひらいてから、もう一回切れる。色えんぴつもどうぞ。', '有一个角不一样。全打开以后还能再剪一刀。这几支彩铅笔送你。'],
  12: ['Three folds! One snip, eight holes. This once, hold it against the window for nothing.', '三回折り！ひと切りで八つ。今回だけ、窓にかざして見てもいいよ。', '折三次！一刀八个洞。这回先让你举到窗前看一眼。'],
  13: ['Snip while it is thick, open one layer, snip again.', '厚いうちに切って、一枚ひらいて、また切る。', '厚的时候剪一刀，打开一层，再剪一刀。'],
  18: ['From now on you may hold the paper against the window, once for each.', 'これからは、一枚につき一回、窓にかざして見られる。', '从今天起，每张可以举到窗前看一回。'],
  29: ['Keep your first try and start a second one beside it.', '一枚目をのこしたまま、もう一枚ためせるようになった。', '现在可以留着一张，再另剪一张来比。'],
};
export const FIRST: T = ['The paper is folded once. Snip, then pull it open.', '紙は一回折ってある。ちょきんと切って、ひらいてみて。', '纸已经折好一次了。剪一刀，再拉开看看。'];
export const ASKS: T[] = [
  ['Which holes are twins? Begin with those.', 'ふたごの穴はどれ？ そこから始めよう。', '哪几个洞是一对？从它们开始。'],
  ['First think of what is there only twice.', '二つしかない形を、先に見つけておこう。', '先找出只有两个的那块。'],
  ['Thick paper first, thin paper last.', '厚いときが先、薄いときがあと。', '先剪厚的，后剪薄的。'],
  ['Along a fold, two halves become one.', '折り目にそって切ると、半分どうしがつながる。', '贴着折边剪，两半会连成一块。'],
  ['Fold it in your head first. That costs no paper.', 'まず頭の中で折ってみて。紙はへらない。', '先在心里折一遍，不费纸。'],
];

/** What happens behind each window once it is lit: three for every house. */
export const TALES: T[] = [
  ['“A smile! Now the buns look back at me.”', '「笑った！ パンのほうが、こっちを見てるよ。」', '“笑了！现在是包子在看我了。”'],
  ['“A little house. I shall bake its chimney.”', '「小さな家だ。煙突はわたしが焼こう。」', '“一座小屋，烟囱我来烤。”'],
  ['The cat outside takes it for a mirror.', '外のねこが、鏡だと思っている。', '外面的猫以为那是镜子。'],
  ['Grandfather has put a saucer of water under the fish.', 'おじいさんが、魚の下に水のお皿を置いた。', '爷爷在鱼底下放了一小碟水。'],
  ['They have turned the table, so that everybody sits by the window.', '机のむきを変えた。みんなが窓ぎわになるように。', '他们把桌子转了个方向，人人都靠窗。'],
  ['“Four leaves, four of us. Nobody is late for supper now.”', '「葉っぱが四まい、うちも四人。もうだれも夕飯におくれない。」', '“四片叶子，四口人，晚饭没人再迟到了。”'],
  ['“I play only when it snows in circles.”', '「雪がまるく降る日だけ弾くの。」', '“雪转着圈下的时候我才弹。”'],
  ['“Is that hole for the moon?”', '「その穴、お月さま用？」', '“那个洞是留给月亮的吗？”'],
  ['“Four, and four, and four. That is a waltz with one leg too many!”', '「四つ、四つ、四つ。足が一本多いワルツだね！」', '“四个、四个、四个，这是多了一条腿的圆舞曲！”'],
  ['“One corner is different. Good. So are all my customers.”', '「角がひとつちがう。いいね、うちのお客もみんなそう。」', '“有个角不一样，挺好，我的客人也都这样。”'],
  ['“I have measured the light. It fits.”', '「光の寸法をはかりました。ぴったりです。」', '“光我量过了，正合身。”'],
  ['“My scissors were jealous all evening.”', '「うちのはさみが、ひと晩じゅうやいていたよ。」', '“我那把剪刀吃了一晚上的醋。”'],
  ['“Eight with one snip! I have never seen such a healthy cut.”', '「一回で八つ！ こんなに元気な切り口は初めてだ。」', '“一刀八个！我没见过这么健康的刀口。”'],
  ['“One window before bed, and look out of it.”', '「寝る前に窓を一枚。よくながめること。」', '“睡前一扇窗，看一会儿再睡。”'],
  ['“My waiting room likes to wait now.”', '「待合室が、待つのを好きになったよ。」', '“我的候诊室，现在喜欢等人了。”'],
  ['Nobody at home. But the window is no longer empty.', 'だれもいない。でも、窓はもう空っぽじゃない。', '没有人，可窗子已经不空了。'],
  ['A suitcase stands by the door. It was not there before.', '戸口にかばんがひとつ。さっきはなかった。', '门口多了一只箱子，刚才还没有。'],
  ['“Is this house free? It looks as if it had waited for us.”', '「この家、あいてますか。待っていてくれたみたいで。」', '“这房子空着吗？它好像在等我们。”'],
  ['Steam on the glass, and still you can count the holes.', 'ガラスはゆげでまっ白。でも穴はちゃんと数えられる。', '玻璃上都是热气，洞还是数得清。'],
  ['“The left bird orders. The right one pays.”', '「左の鳥が注文して、右の鳥がはらうんだ。」', '“左边那只点菜，右边那只付钱。”'],
  ['“I cut my noodles that way now: fold first.”', '「麺もそうやって切ることにした。まず折る。」', '“我切面也学会了，先折再切。”'],
  ['“Hers is crooked.”', '「この人の、曲がってるの。」', '“她剪的是歪的。”'],
  ['“We share one pair of scissors and no opinions.”', '「はさみは一本、意見は二つ。」', '“我们俩一把剪刀，两个主意。”'],
  ['“Leave the mistake. It is the best part.”', '「失敗は残して。そこがいいんだから。」', '“错的那块留着，最好看。”'],
  ['“Paper first, then light. Never the other way.”', '「紙が先、あかりは後。逆はいけない。」', '“先有纸，后有灯，反过来可不行。”'],
  ['“Thicker, slower.”', '「厚いときは、ゆっくり。」', '“厚的时候，慢一点。”'],
  ['“An empty glass is only a lamp nobody has lit.”', '「からのグラスは、まだともしていないあかりだよ。」', '“空酒杯，不过是没点着的灯。”'],
  ['Somebody has borrowed every book about lanterns.', 'ちょうちんの本が、ぜんぶ貸し出し中になった。', '讲灯笼的书全被借走了。'],
  ['“Quiet, please. The pattern is thinking.”', '「お静かに。もようが考えごとをしています。」', '“请安静，花样在想事情。”'],
  ['“We have put it on the shelf for snow.”', '「雪の棚に入れておきました。」', '“我们把它放在‘雪’那一格了。”'],
  ['The ferryman steers by this window now.', '船頭さんは、この窓を目じるしに帰ってくる。', '船家现在看着这扇窗掌舵。'],
  ['Last boat at nine. The light stays on.', '最後の船は九時。あかりは、つけておく。', '末班船九点开，灯一直留着。'],
  ['“A tree by the water. The ducks have noticed.”', '「水ぎわに木が一本。かもが気づいたよ。」', '“水边多了棵树，鸭子都看见了。”'],
  ['Your own window. You have walked past it all evening.', '自分の家の窓。今夜はずっと、前を通りすぎていた。', '自己家的窗，今晚你一直从它前面走过。'],
  ['The rabbit looks out, so that you need not.', 'うさぎが外を見ていてくれる。もう休んでいい。', '兔子替你看着外面，你歇着吧。'],
  ['That is the whole street. Across the way somebody waves.', 'これで通りはぜんぶ。むかいの窓で、だれかが手をふっている。', '整条街都贴完了，对面有人在朝你招手。'],
];
