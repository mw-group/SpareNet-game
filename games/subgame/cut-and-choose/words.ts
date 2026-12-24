// You Cut, I Choose, every word in English, Japanese and Chinese.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [string, string, string];
export const pick = (l: Line, lang: Lang): string => l[lang === 'ja' ? 1 : lang === 'zh' ? 2 : 0];

export const WORDS: Record<string, Line> = {
  title: ['You Cut,\nI Choose', '切る人、\nえらぶ人', '你切\n我选'],
  subtitle: ['The fairest rule there is. Find out what they love.', 'いちばん公平な分け方で、いちばん得をしよう。', '最公平的分法，也有人吃得更值。'],
  start: ['Have a guest over', 'お客さんを呼ぶ', '请一位客人'], goOn: ['Next guest', 'つぎのお客さん', '下一位客人'], duo: ['Two at the table', '二人で食べる', '两个人吃'], help: ['How it works', 'あそびかた', '怎么玩'], shop: ['Candy papers', '包み紙とこうかん', '糖纸换东西'], pairs: ['Bring a friend', '友だちも一緒に', '带朋友来'], book: ['Guests', 'お客さん帳', '客人小本子'],
  back: ['Back', 'もどる', '返回'], ok: ['OK', 'わかった', '知道了'], again: ['Once more', 'もう一度', '再请一次'], next: ['Next guest', 'つぎのお客さん', '下一位'],
  pause: ['Tea break', 'お茶をひと口', '先喝口茶'], resume: ['Go on', 'つづける', '继续'], leave: ['End the visit', 'お開きにする', '散席'],
  cut: ['Cut', '切る', '切'], drag: ['Draw a line across the cake', 'ケーキに線をひいてみて', '在蛋糕上划一条线'], dragKeys: ['Arrows turn and move the knife', '矢印キーでナイフを回す・動かす', '方向键转刀、移刀'],
  ghost: ['Try the dotted line', '点線にそって切ってみよう', '照着虚线切切看'], more: ['One more cut', 'もう一回切る', '再切一刀'], whole: ['The house stays whole', 'チョコの家は切れない', '巧克力房子切不开'], crumbs: ['That is only crumbs', 'それじゃ、くずだけ', '那只是一点渣'],
  numbers: ['The numbers are your own taste', '数字は、自分にとってのおいしさ', '数字是你自己觉得值多少'],
  choose: ['Take a piece. They are watching', '好きなほうをどうぞ。見られてるよ', '挑一块，对方在看着呢'], theirs: ['Now they choose', 'えらぶのは、あちら', '轮到对方挑'], cutting: ['They are cutting', 'あちらが切る番', '这次对方切'], last: ['Whoever cuts gets the last piece', '切った人は、最後の一切れ', '切的人拿最后一块'],
  me: ['Me', 'わたし', '我'], unknown: ['Watch what they eat first', '先に食べるものを見よう', '看对方先吃什么'],
  meal: ['Ate well', 'おいしさ', '吃得值'], exact: ['Cut evenly', 'ぴったり度', '切得准'], goal: ['Goal #', '目標 #', '要到 #'], got: ['#', '#', '#'], best: ['Best #', 'これまで #', '最好 #'],
  passed: ['You ate well', 'おいしくいただきました', '吃得真值'], failed: ['They knew you better', '相手のほうが一枚うわて', '对方更懂你一点'], reveal: ['So that is what they like!', 'そっちが好きだったの！', '原来爱吃这个！'],
  could: ['Dark: the cut. Gold: the best one', '濃い線が実際、金がいちばん得な線', '深色是切的，金线最划算'], perfect: ['Every cut was just right', 'どの一刀も、ばっちり', '每一刀都正好'], both: ['Both of you ate well', '二人とも大満足', '双双满意'], notes: ['The notes stay for next time', 'メモは次も残る', '小本子记着，下次还能用'],
  first: ['ate first', '先に食べた', '先吃的'], rim: ['left over', '残した', '剩下的'],
  guest: ['Guest #', '#人目', '第 # 位'], locked: ['Not yet here', 'まだ来ていない', '还没来'], invite: ['Invite', '招待する', '请进来'], shape: ['Cake', 'ケーキの形', '蛋糕样子'],
  pack: ['Take two along', '二つまで持っていける', '每次带两样'], worn: ['With you', '持っていく', '带着'], take: ['Take', '持つ', '带上'], price: ['#', '#', '#'], owned: ['Yours', 'もう持っている', '已经有了'], poor: ['# short', 'あと#枚', '还差 # 张'],
  spoon: ['What shall I add?', '何をのせる？', '添哪一样？'], spoonAt: ['Tap the cake', 'ケーキのどこに？', '点蛋糕，放在哪里'], swap1: ['Swap two: tap the first', '入れかえる一つ目を', '对调两颗，先点一颗'], swap2: ['And the second', 'もう一つを', '再点另一颗'],
  duoHow: ['Two people, one phone. Each has a secret taste. Six cakes, take turns cutting.', '一台で二人。好みは秘密。六つのケーキを、かわりばんこに切る。', '两个人用一部手机。口味各自保密，六只蛋糕轮流切。'], red: ['Red', '赤', '红方'], blue: ['Blue', '青', '蓝方'],
  hand: ['Hand it to #', '#の人にわたして', '交给#'], alone: ['The other looks away', 'もう一人は見ないでね', '另一位请别看'], show: ['Show my taste', '自分の好みを見る', '看我的口味'], write: ['Tap to change what you like', 'おすと、好きの度合いがかわる', '点一下，可以改喜欢的程度'], hide: ['Hide it', 'かくす', '收起来'],
  cuts: ['# cuts', '#が切る', '#来切'], takes: ['# chooses', '#がえらぶ', '#来挑'], wins: ['# ate better', '#のほうが、おいしく食べた', '#吃得更值'], even: ['Exactly the same!', 'ぴったり同じ！', '一模一样！'], cards: ['The cards are turned', '好みの答えあわせ', '翻开口味卡'], pairTwo: ['Choose two guests', 'お客さんを二人えらぶ', '选两位客人'],
  help1: ['One person cuts the cake, the other chooses first. That is the whole rule.', '一人が切って、もう一人が先にえらぶ。きまりはそれだけ。', '一个人切，另一个人先挑。规矩就这一条。'],
  help2: ['Everyone likes different things. The numbers show what each piece is worth to you.', '好きなものは人それぞれ。数字は、自分にとってのおいしさ。', '每个人爱吃的不一样。数字是这块在你心里值多少。'],
  help3: ['Put what they love on one side and what you love on the other. They will gladly take theirs.', '相手の好物を片方に、自分の好物をもう片方に。喜んで持っていってくれる。', '把对方爱吃的切到一边，你爱吃的留在另一边，对方会高高兴兴拿走。'],
  help4: ['Watch them eat: the favourite goes first, what they dislike stays on the plate. The notebook keeps it.', '食べ方を見よう。好物から食べて、きらいな物は皿に残す。メモは残る。', '看对方怎么吃：最爱的先吃，不爱的留在盘边。小本子会记下来。'],
  help5: ['When they cut and you choose, they learn about you too.', '相手が切って自分がえらぶとき、こちらの好みも見られている。', '对方切、你来挑的时候，对方也在看你爱吃什么。'],
  close: ['Good night', 'おやすみなさい', '晚安'], all15: ['All fifteen, both happy: # / 15', '二人とも大満足：# / 15', '双双满意：# / 15'],
};
export const KINDNAME: Line[] = [['Strawberry', 'いちご', '草莓'], ['Chocolate', 'チョコ', '巧克力'], ['Cream', 'クリーム', '奶油花'], ['Walnut', 'くるみ', '核桃'], ['Sugar star', '金平糖', '金平糖']];
export const SHAPE: Line[] = [['Round', 'まる', '圆的'], ['Square', 'しかく', '方的'], ['Ring', 'ドーナツ', '甜甜圈'], ['Slab', 'ロール', '长条']];
export const TOOLS: [Line, Line][] = [
  [['Sprinkle spoon', 'トッピングさじ', '撒糖勺'], ['Twice a visit: add one thing before you cut', '一回の招待で二度、切る前に一つのせられる', '每次请客两回，切之前添一颗']],
  [['Long fork', '長いフォーク', '长柄叉'], ['You see one more thing they eat', '食べる順番が、もう一つ見える', '多看见一样对方怎么吃']],
  [['Lace knife', 'レースナイフ', '花边刀'], ['The cut can bend a little', '切り口を、すこし曲げられる', '这一刀可以带一点弯']],
  [['Napkin', 'ナプキン', '盖布'], ['They learn only half as much about you', 'こちらの好みが、半分しかばれない', '对方只能看出你一半的口味']],
  [['Turntable', '回転台', '转盘'], ['Once a visit: swap two things after they cut', '一回の招待で一度、相手が切ったあと二つ入れかえ', '每次请客一回，对方切完后对调两颗']],
  [['Notebook', 'メモ帳', '小本子'], ['', '', '']],
  [['Cake shapes', 'ケーキの型', '蛋糕模子'], ['Another shape for guests who come again', '二度目のお客さんに、ちがう形を', '再来的客人可以吃别的形状']],
];
export const BOOK: Line[] = [['Shows how much they seem to like each thing', 'どれくらい好きか、見当をつけてくれる', '帮你估一估对方有多喜欢'], ['Marks the piece they would probably take', 'どちらを取りそうか、印がつく', '切之前标出对方大概会拿哪块'], ['Remembers twice as much', '二倍たくさん覚えている', '能记两倍多']];
/** Name, first words, a true word for those who come a third time, a word at the end. */
export const GUEST: [Line, Line, Line, Line][] = [
  [['Hotaru next door', 'となりのほたる', '隔壁的小萤'], ['Strawberries! I mean… any piece is fine.', 'いちご！……じゃなくて、どっちでもいいよ。', '草莓！啊不是，哪块都行。'], ['You can have the nuts. All of them.', 'くるみはあげる。ぜんぶあげる。', '核桃给你，全都给你。'], ['How did you know?', 'なんでわかったの？', '你怎么知道的？']],
  [['Jun, the paper boy', '新聞配達のジュン', '送报的阿顺'], ['Ten minutes. Then the evening papers.', '十分だけ。夕刊があるから。', '只能坐十分钟，还要送晚报。'], ['Chocolate gets me up the hill.', '坂道はチョコで登るんだ。', '上坡全靠巧克力。'], ['That kept me going till the last house!', '最後の家まで走れそう！', '这下能一口气送到最后一家！']],
  [['The dressmaker', '仕立屋のおかみさん', '裁缝铺老板娘'], ['Cut it straight, dear. I will notice.', 'まっすぐ切ってね。見ればわかるから。', '切直一点，我看得出来的。'], ['Cream goes with everything. Like white thread.', 'クリームは白い糸。何にでも合うの。', '奶油像白线，配什么都好。'], ['Measured to perfection.', '寸法ぴったりね。', '尺寸刚刚好。']],
  [['The carpenter', '大工の親方', '木匠师傅'], ['…Even. Both sides.', '……両方、同じに。', '……两边，一样。'], ['My father liked walnuts too.', 'おやじも、くるみが好きだった。', '我爹也爱吃核桃。'], ['Hm. Level.', 'うん。水平だ。', '嗯，平的。']],
  [['The twins', 'ふたごのイチとニイ', '双胞胎阿一和阿二'], ['We always share everything! Except cake.', 'なんでも半分こ！ケーキ以外はね。', '我们什么都平分！蛋糕不算。'], ['He is chocolate. I am strawberry. Obviously.', 'あっちはチョコ、ぼくはいちご。見ればわかるよ。', '他是巧克力，我是草莓，看就知道了。'], ['Nobody cried today!', '今日はだれも泣かなかった！', '今天谁都没哭！']],
  [['The dentist', '歯医者さん', '牙医'], ['Just a small one. I know what sugar does.', '小さいのを。砂糖のこわさは知ってるので。', '小块就好，糖的厉害我清楚。'], ['Nuts and chocolate? Never. The fillings!', 'くるみとチョコは絶対だめ。詰め物が！', '核桃和巧克力绝对不碰，补的牙会掉。'], ['Now brush your teeth. Both of us.', 'さあ、二人とも歯をみがこう。', '好了，咱们俩都去刷牙。']],
  [['The climber', '登山家', '登山客'], ['Is that side higher? I take the high side.', 'そっちのほうが高い？高いほうにする。', '那边是不是高一点？我要高的。'], ['On a mountain you count the slices, not the toppings.', '山では、上の飾りより、厚みがだいじ。', '山上看的是厚，不是上面有什么。'], ['Best view I ever ate.', 'いちばんおいしい眺めだった。', '这是我吃过最好的风景。']],
  [['The florist', '花屋のおねえさん', '花店姐姐'], ['Today I feel like… ask me again later.', '今日の気分は……あとでまた聞いて。', '今天想吃……等下再问我。'], ['After two cakes I want something else. Always.', '二つ食べたら、好みがかわるの。いつも。', '吃完两只，我就想换口味，每次都这样。'], ['You noticed! Even my flowers do not.', '気づいてくれたの！花も気づかないのに。', '你看出来了！花都看不出来。']],
  [['The old captain', '引退した船長', '退休的船长'], ['Did I tell you about the whale and the cake?', 'クジラとケーキの話はしたかな？', '我讲过鲸鱼和蛋糕的事吗？'], ['Strawberries keep the scurvy away.', 'いちごは航海病の薬だ。', '草莓能治海上的病。'], ['Fair winds, and a fair slice.', 'いい風、いい一切れ。', '顺风，好蛋糕。']],
  [['The clown', '劇場のピエロ', '戏院的小丑'], ['Watch my hands. No, the other ones.', '手をよく見て。ちがう、こっちの手。', '看我的手。不对，是另一只。'], ['Once in every show I take the wrong one. It is an act.', '一回だけ、わざとはずすのが芸なんだ。', '每场我都会故意拿错一次，那是演的。'], ['You laughed! That is my favourite topping.', '笑ったね！それが一番の好物さ。', '你笑了！这才是我最爱吃的。']],
  [['The antique dealer', '骨董屋', '古董商'], ['Sugar stars? Dreadful things. Give me that side.', '金平糖？あんなもの。……そちらを頂こう。', '金平糖？俗气。那一边给我吧。'], ['Never trust a face at the table. Trust the plate.', '食卓で顔を信じてはいけない。皿を見なさい。', '饭桌上别信人的脸，要看盘子。'], ['You looked at my plate. Clever.', '皿を見たな。やるじゃないか。', '你看了我的盘子。聪明。']],
  [['The painter', '絵かき', '画家'], ['Do not cut the house! It took me all morning.', '家は切らないで！朝からかけて作ったの。', '房子别切！我做了一上午。'], ['All colours are lovely. Only brown nuts are dull.', 'どの色もすてき。くるみの茶色だけ、つまらない。', '什么颜色都好看，就核桃的棕色没意思。'], ['I will paint this one before I eat it.', '食べる前に、一枚かくね。', '吃之前我要先画下来。']],
  [['A family of three', '三人家族', '一家三口'], ['Papa cuts too thick. Let someone else.', 'パパは切るのが下手なの。だれか切って。', '爸爸切得太厚了，换个人切吧。'], ['Papa red, Mama brown, the little one cream.', 'パパは赤、ママは茶色、ちびはクリーム。', '爸爸爱红的，妈妈爱棕的，小的爱奶油。'], ['The little one even said thank you!', 'ちびが、ありがとうって言った！', '小的那个还说了谢谢！']],
  [['The pastry teacher', 'お菓子学校の先生', '甜点学校老师'], ['I am grading you. Do not mind me.', '採点してますけど、気にしないで。', '我在打分，你别在意。'], ['I like cream a little more. I should not say so.', 'クリームがすこしだけ好き。言っちゃだめなのに。', '奶油我多喜欢一点点，这话不该说的。'], ['Full marks. And I never give those.', '満点。めったにつけないのよ。', '满分。我可从来不给的。']],
  [['Grandmother, her birthday', 'おばあちゃんの誕生日', '奶奶的生日'], ['I cut it the way you like it.', 'おまえの好きなように切ったよ。', '按你爱吃的切的。'], ['You used to pick out the walnuts for me. And eat them.', '昔は、くるみをよけてくれたねえ。自分の口に。', '你小时候替我把核桃挑出来，然后自己吃了。'], ['Take the big one. I already ate.', '大きいほうをお食べ。わたしはもう食べたから。', '拿大块的，我吃过了。']],
];
export const ENDING: Line[] = [['The candles are out, the plates are empty.', 'ろうそくは消えて、お皿はからっぽ。', '蜡烛吹了，盘子空了。'], ['Fifteen people, and nobody likes quite the same.', '十五組いて、好みが同じ人はいなかった。', '来了十五家客人，没有谁的口味一模一样。'], ['That is why there was enough for everyone.', 'だから、みんなに行きわたった。', '所以，每个人都吃得够。']];
export const RECIPE: Line = ['Grandmother gives you her recipe.', 'おばあちゃんがレシピをくれた。', '奶奶把食谱给了你。'];
