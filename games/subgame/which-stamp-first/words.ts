// Which Stamp Went First, every word in three languages, each written for itself.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [string, string, string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['Which Stamp Went First', 'どのハンコが先？', '先盖哪个章'],
  subtitle: ['The last stamp is the only whole one', 'まるごと見えるのは最後の一つだけ', '只有最后一枚看得见全身'],
  start: ['Open the ink', 'インクをあける', '打开印泥'],
  goOn: ['Next sample', 'つぎの見本', '下一张'],
  book: ['The little book', '小さな絵本', '小人书'],
  help: ['How to play', '遊びかた', '怎么玩'],
  own: ['Stamp your own', '自分で押す', '自己盖一张'],
  first1: ['Drag a stamp onto the paper. Make the sample.', 'ハンコを紙へ。見本と同じ絵にしよう', '把章拖到纸上，盖得和样张一样'],
  first2: ['Later stamps go on top', 'あとから押したほうが上', '后盖的在上面'],
  hollow: ['The ring is hollow in the middle', '丸はまんなかが空いている', '圆圈中间是空的'],
  spare: ['One of these was never used', '使っていないハンコが一つある', '有一枚根本没用过'],
  oneInk: ['All red. Look at the outline', '赤ひと色。ふちの形を見て', '全是红的，看外面的轮廓'],
  whole: ['Which one is whole? It came last', 'まるごと見えるのは？それが最後', '哪枚是完整的？它最后盖'],
  left: ['# to go', 'あと#つ', '还有 # 枚'],
  off: ['# squares are off', 'あと#マスちがう', '还差 # 格'],
  beside: ['All right, only moved a little', '絵は合ってる。ぜんぶ少しずれただけ', '图案全对，只是整张偏了'],
  off1: ['One square is off', 'あと1マスちがう', '还差 1 格'],
  tooMany: ['One stays out. Peel one off first', '一つはあまる。先にはがして', '有一枚用不上，先揭掉一枚'],
  peel: ['Peel off', 'はがす', '揭掉'],
  corner: ['Lift a corner', 'すみをめくる', '掀开一角'],
  cornerAsk: ['Which square of the sample?', '見本のどのマス？', '掀样张上的哪一格？'],
  cornerPoor: ['# sheets of blotting paper needed', '吸い取り紙が#枚いる', '要 # 张吸墨纸'],
  cornerOver: ['All eight corners are lifted', 'めくれるのは八回まで', '八次都掀完了'],
  cornerSays: ['The sample was stamped like this, top first', '見本の重なり、上から順に', '样张是这样盖的，从上往下'],
  cornerPaper: ['Paper', '紙', '白纸'],
  tell: ['This one went last. No charge.', '最後はこれ。お代はいらん。', '最后盖的是这枚，不收纸'],
  same: ['Same as the sample', '見本とぴったり', '和样张一模一样'],
  atOnce: ['Right at once', '一度でぴったり', '一次就对'],
  another: ['Another way!', '別の押しかた！', '又一种盖法！'],
  next: ['Next', 'つぎへ', '下一张'],
  again: ['Stamp again', 'もう一度', '再盖一遍'],
  back: ['Back', 'もどる', '返回'],
  ok: ['Got it', 'わかった', '知道了'],
  pause: ['A short break', 'ひとやすみ', '歇一会儿'],
  resume: ['Go on', 'つづける', '接着盖'],
  clear: ['Peel all off', '全部はがす', '全部揭掉'],
  onlyWay: ['There is only this one way', '押しかたはこれ一つ', '只有这一种盖法'],
  moreWays: ['There is another way', '別の押しかたもある', '还有别的盖法'],
  twoWays: ['Two ways found', '押しかたを二つ見つけた', '两种盖法都找到了'],
  close: ['Good morning', 'おはよう', '早上好'],
  ownNote: ['Up to nine stamps, any shape, any ink', 'ハンコは九つまで。形も色も自由', '最多九枚，形状和颜色随便挑'],
  trick: ['Add one unused', '使わない一枚を足す', '混进一枚没用的'],
  trickOn: ['One unused is in', '使わない一枚あり', '混进了一枚'],
  make: ['Make it a sample', '見本にする', '做成样张'],
  code: ['Tell this to a friend', '友だちにつたえよう', '把这个告诉朋友'],
  enter: ['Enter a code', '番号を入れる', '输入短码'],
  badCode: ['That code does not fit', 'その番号は合わない', '这个短码不对'],
  play: ['Play it', '遊ぶ', '玩这张'],
  friend: ['From a friend', '友だちの見本', '朋友的样张'],
  help1: ['Drag stamps onto the paper until it looks like the sample.', 'ハンコを紙に押して、見本と同じ絵を作る。', '把章一枚枚拖到纸上，盖出和样张一样的画。'],
  help2: ['A later stamp covers an earlier one. Only the last one is seen whole.', 'あとのハンコが先のを隠す。まるごと見えるのは最後の一つ。', '后盖的压住先盖的，只有最后一枚看得见全身。'],
  help3: ['So think backwards: take the whole one away. Which is whole now?', '逆から考える。まるごとの一つを外すと、次はどれ？', '所以要倒着想：揭掉完整的那枚，下面哪枚又完整了？'],
  help4: ['Wrong? Peel off the top stamp and go on. It costs nothing.', 'ちがったら上からはがしてやり直し。何もへらない。', '盖错了就从最上面揭，接着改，不收东西。'],
};

/** Names of the shapes and inks, for the corner. */
export const SHAPE: Line[] = [['square', '四角', '方块'], ['bar', '横棒', '长条'], ['post', '縦棒', '竖条'], ['cross', '十字', '十字'], ['ring', '丸', '圆圈'], ['roof', '屋根', '屋顶'], ['stairs', '階段', '台阶'], ['gate', '門', '门框'], ['big square', '大四角', '大方'], ['X', 'ばつ', '叉'], ['comb', 'くし', '梳子'], ['slash', 'ななめ', '斜线']];
export const INK: Line[] = [['Red ', '赤の', '红'], ['Blue ', '青の', '蓝'], ['Green ', '緑の', '绿']];

/** Four chapters: a name and what happens. Six pictures belong to each. */
export const CHAPTERS: { name: Line; tale: Line }[] = [
  { name: ['Lights out', '灯りが消えて', '熄灯以后'], tale: ['The shop is closed. The ink is still open.', '店はもう閉まった。インクのふたは、あいている。', '文具店关门了，印泥的盖子没盖。'] },
  { name: ['Who sat on whom', 'だれがだれの上', '谁压住了谁'], tale: ['Everybody wants to be on top. The night gets loud.', 'みんな上になりたがる。夜がにぎやかになってきた。', '谁都想在最上面，夜里热闹起来了。'] },
  { name: ['One ink is missing', 'インクが足りない', '少了一种颜色'], tale: ['The green runs dry. Somebody says: then all red!', '緑がかすれた。だれかが言う。じゃあ、ぜんぶ赤で！', '绿的快干了。有人说，那就全用红的！'] },
  { name: ['Before the morning', '朝になる前に', '天亮以前'], tale: ['One more picture, all together, and nobody was up at all.', 'みんなでもう一枚。朝になったら、だれも起きていなかったことに。', '大家再盖一张。天亮以后，谁也没起来过。'] },
];
/** What the four of the shop see in each picture: 0 the date stamp, 1 the stamp Read, 2 the blotter, 3 the lace ruler. */
export const SEEN: [number, Line][] = [
  [0, ['An arrow through a hoop. First of the night. Noted.', '輪をくぐる矢。今夜の一枚目。記録した。', '一支箭穿过圈。今晚第一张，记下了。']],
  [1, ['A flag! Mine! Red!', '旗だ！おれの！赤い！', '旗子！我的！红的！']],
  [3, ['A house with a tree. The tree could use a bow.', 'おうちと木。木にリボンがほしいわ。', '一座房子一棵树，树上该系个结。']],
  [2, ['A lamp. Mm. Still on.', '街灯。ん。まだついてる。', '路灯。嗯，还亮着。']],
  [1, ['A dog! It bites its tail! Ha!', '犬だ！自分のしっぽをかんでる！', '一只狗！在咬自己尾巴！哈！']],
  [0, ['Up the stairs, there is the hut. Chapter one is full.', '階段の上に小屋。これで一章だ。', '上了台阶是小屋，第一章齐了。']],
  [3, ['Two gentlemen carry a table. Mind the corners.', '紳士が二人、机を運んでいるの。角に気をつけて。', '两位先生抬桌子，小心桌角。']],
  [2, ['Windmill. On a table. Why not.', '風車。机の上。まあ、いいか。', '风车，放在桌上。也行吧。']],
  [1, ['A present with legs! After it!', '足の生えたプレゼント！追え！', '礼物长腿跑了！追！']],
  [0, ['A television set. With an aerial. From my best years.', 'テレビだ。アンテナつき。私の若いころの。', '电视机，带天线，我年轻时候的那种。']],
  [3, ['A dragon boat. Someone forgot the lanterns.', '竜の舟ね。ちょうちんを忘れてる。', '龙船。灯笼忘挂了。']],
  [1, ['A man with a hat falls off a bench! Again!', '帽子の人がベンチから落ちた！もう一回！', '戴帽子的从长凳上摔下来了！再来！']],
  [2, ['Someone caught a fish. Green one. Big.', '魚が釣れてる。緑の。大きい。', '钓上来一条鱼。绿的，挺大。']],
  [3, ['A face at the window. She has seen us!', '窓に顔が。見られたわ！', '窗口有张脸，她看见我们了！']],
  [0, ['Too much luggage for one bench. As every year.', 'ベンチ一つに荷物が多すぎる。毎年のことだ。', '一条长椅放不下这些行李，年年如此。']],
  [2, ['Station. At night. Everybody pushes.', '駅。夜の。みんな押してる。', '夜里的车站，都在挤。']],
  [1, ['ALL RED! An elephant! The best one ever!', 'ぜんぶ赤！ゾウだ！最高の一枚！', '全是红的！大象！这张最好！']],
  [3, ['Flowers on a green box. At last, some taste.', '緑の箱にお花。やっと趣味のいい絵。', '绿盒子上插着花，总算有点品味。']],
  [0, ['Two ships. Neither gave way. I have the time of it.', '船が二そう。どちらもゆずらず。時刻は控えてある。', '两条船，谁也没让，时间我记着。']],
  [2, ['Somebody hides behind the box. I say nothing.', '箱のうしろにだれかいる。言わないけど。', '箱子后面藏着人，我不说。']],
  [1, ['Nine of us! On one paper! Who pushed?', '九つで一枚！だれだ押したの！', '九枚挤一张纸！谁推我！']],
  [3, ['A red tablecloth, and the cat is under it.', '赤いテーブルかけ。下にネコがいるの。', '红桌布，猫在底下呢。']],
  [2, ['A crab. It waves. I wave back.', 'カニ。手をふってる。ふりかえす。', '螃蟹在招手，我也招招手。']],
  [0, ['The cover. Stand still, everybody. Today. Clear and square.', '表紙だ。みんな動くな。本日。くっきり、まっすぐ。', '封面。都站好别动。今天，清清楚楚，端端正正。']],
];
/** While a sample is on the table, one of the four says this. */
export const CHAT: [number, Line][] = [
  [0, ['Ask who is on top. Then ask again.', 'いちばん上はだれか。はがして、また聞く。', '先问谁在最上面，揭了，再问一遍。']],
  [1, ['Stamp first, look later!', 'まず押す、見るのはあと！', '先盖了再说！']],
  [2, ['Mm. Corners tell a lot.', 'ん。角を見ればわかる。', '嗯，看角就知道了。']],
  [3, ['Not every edge is where it seems.', 'ふちは、見えるとおりとは限らないの。', '边在哪儿，看着的不一定准。']],
];
export const ENDING: Line[] = [
  ['Twenty-four pictures, one little book.', '二十四枚の絵が、一さつの本になった。', '二十四张画，贴成一本小人书。'],
  ['The key turns in the door.', '入口で、かぎの回る音がする。', '门口有钥匙响。'],
  ['Nobody was up at all.', 'だれも起きてなんか、いなかった。', '谁也没起来过。'],
];
