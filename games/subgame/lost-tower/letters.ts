// The Lost-Property Tower: the letters on the floors, what the lords of the zones say, and the two endings.
//
// From floor 7 on two people write. The princess's letters bear the footprint of her sparrow, the Demon King's the
// print of a coat button. His advice is friendly and wrong, so nothing the game itself explains may contradict hers.

import type { Line } from './words';

/** `who` is a name in NAMES and a picture; `mark` is what stands at the foot of a letter. */
export interface Page { who: string; text: Line; mark?: 'bird' | 'coat' }

const hers = (...text: Line): Page => ({ who: 'letter', text: text, mark: 'bird' });
const his = (...text: Line): Page => ({ who: 'letter', text: text, mark: 'coat' });

/** By floor, counted from 0. */
export const LETTERS: Record<number, Page[]> = {
  0: [
    hers('To whoever comes after me:\nCount before you strike. The things in here do exactly the harm they show, no more and no less. So you can always know. That is a comfort, once you are used to it.', 'あとから来る人へ。\nなぐる前に、数えること。ここの魔物は、見えている数の分だけ痛い。それより多くも、少なくもない。だから、いつでも先にわかるの。慣れると、けっこう心強いよ。', '给后面上来的人：\n动手之前先数一数。这里的怪物，写着多少就打多少，一点不多，一点不少。所以你总能提前知道。习惯了以后，还挺让人安心的。'),
    hers('P.S. If you have a sword and a sense of direction, I would be glad of both. Top floor.\n— Linnet', '追伸。剣と方向感覚を持っている人なら、大歓迎。いちばん上にいます。\nリネットより', '又：要是你既有剑又认路，那就太好了。我在顶层。\n琳奈'),
  ],
  3: [hers('The cook on this floor does not know his own name. I looked in his pockets with him: nothing. I think the coat stand has his coat. It has everybody\'s coat.\n— Linnet', 'この階のコックさん、自分の名前がわからないの。いっしょにポケットを探したけど、なんにもなし。上着はコート掛けが持っていると思う。みんなの上着を、持っているから。\nリネット', '这一层的厨师不记得自己叫什么。我陪他翻遍了口袋，什么也没有。我猜他的外套在老衣帽架那里。大家的外套都在它那里。\n琳奈')],
  5: [hers('The old stand sleeps on its feet. I walked past on tiptoe, but my shoe squeaked on the last step, and now it is awake. Sorry about that.\nLook at both side rooms before you go to it.\n— Linnet', '古株さんは、立ったまま眠るの。つま先で通りぬけたのに、最後の一段で靴がキュッと鳴って……起こしちゃった。ごめんね。\nあの人のところへ行く前に、左右の部屋を見ておいて。\nリネット', '老衣帽架是站着睡觉的。我踮着脚溜过去，结果最后一级台阶上鞋子“吱”了一声，把它吵醒了。对不起呀。\n去找它之前，先看看左右两间屋子。\n琳奈')],
  6: [his('Dear friend,\nwhat lovely progress! From here on keys are plentiful, so do open every door the moment you see it.\nWarmly yours,\nPrincess Linnet', '親愛なる友へ。\nすばらしい進みぐあいです！ ここから先、鍵はいくらでもあります。扉は、見つけしだいどんどん開けましょう。\nあなたのリネット姫より', '亲爱的朋友：\n进展真是可喜！从这里开始钥匙多得很，看见门就只管打开吧。\n你诚挚的\n琳奈公主')],
  9: [hers('Have you been getting letters from me that sound like an invitation to tea? Those are not mine.\nPip, my sparrow, stands on every page while I write. Look at the foot of the paper: if there is no Pip, there is no truth in it.\n— Linnet', 'お茶会の招待状みたいな手紙、届いてない？ それ、わたしじゃないよ。\n書いているあいだ、すずめのピップがかならず紙に乗るの。手紙の下を見て。ピップの足あとがなければ、中身もうそ。\nリネット', '你有没有收到过像茶会请帖那样的信？那不是我写的。\n我写信的时候，麻雀皮普总要站在纸上。看看信的下角：没有皮普的脚印，里面就没有真话。\n琳奈')],
  10: [his('Dear friend,\na crack in a wall is only old plaster. Behind it there is nothing at all, and dust besides. Do walk on.\nEver yours,\nPrincess Linnet', '親愛なる友へ。\n壁のひびは、古いしっくいのせいです。うしろには何もなく、ほこりばかり。どうぞお通りすぎください。\nいつもあなたのリネット姫より', '亲爱的朋友：\n墙上的裂缝不过是灰泥旧了，后面什么也没有，只有灰尘。请直接往前走。\n永远属于你的\n琳奈公主')],
  11: [hers('The bear has one eye, and it cries out of that one only. Somebody told it to wait on the shelf, "just until Sunday". It has counted every Sunday since.\nIt will not let you by. Be quick about it, and be kind.\n— Linnet', 'くまさんは片目で、その目だけで泣くの。「日曜日まで、棚で待っててね」って言われたんだって。それから、日曜日をずっと数えてる。\n通してはくれないよ。早く、でもやさしく、終わらせてあげて。\nリネット', '大熊只有一只眼睛，也就只用那一只眼睛哭。当年有人叫它“在架子上等到星期天”，从那以后它把每个星期天都数过来了。\n它不会放你过去的。动作快一点，也温柔一点。\n琳奈')],
  12: [his('Dear friend,\ndo rest your eyes by the reading lamps. They are gentle creatures and would never, never strike first.\nFaithfully,\nPrincess Linnet', '親愛なる友へ。\n読書灯のそばで、目を休めてください。おとなしい生き物で、先に手を出すことなど、けっして、けっしてありません。\nかしこ\nリネット姫', '亲爱的朋友：\n请在台灯旁边歇歇眼睛。它们性情温和，绝不会，绝不会先动手。\n此致\n琳奈公主')],
  15: [
    hers('I should tell you how I came to be up here. Nobody carried me off. My father talks in his sleep. Always the same word, very softly, the way one calls somebody small. In the morning he says it was nothing.', 'わたしがここにいるわけを、話しておくね。さらわれたんじゃないの。父は寝言を言うの。いつも同じことばを、小さな子を呼ぶみたいに、そっと。朝になると「なんでもない」って。', '我得告诉你，我是怎么到这上面来的。没有人抓我。父亲睡觉时会说梦话，总是同一个词，轻轻的，像在喊一个很小的人。到了早上，他说没什么。'),
    hers('So one night I got up and went to find whoever it was. I only never managed to hear the word clearly.\n— Linnet', 'だからある夜、その人をさがしに出たの。ただ、そのことばだけは、どうしてもはっきり聞きとれなかった。\nリネット', '所以有天夜里我爬起来，去找那个人。只是那个词，我始终没听清楚。\n琳奈'),
  ],
  17: [his('Dear friend,\nthe old lady with the spectacles has read too much and knows nothing. Old buttons, too, are of no value. Kindly throw yours away.\nPrincess Linnet', '親愛なる友へ。\nめがねのおばあさんは本の読みすぎで、なにも知りません。古いボタンにも値打ちはありません。お持ちのものは、捨ててくださいますよう。\nリネット姫', '亲爱的朋友：\n那位戴眼镜的老太太书读得太多，其实什么都不知道。旧扣子也不值钱，您手上的请扔掉吧。\n琳奈公主')],
  18: [hers('Every clock on these floors shows ten past four. I asked the big one why. It said: "Because that is when he was called in to tea."\nWho was? It would not say, and it would not go on.\n— Linnet', 'このあたりの時計は、どれも四時十分を指してる。大きな時計にわけを聞いたら、「お茶に呼ばれたのが、その時刻だったから」だって。\nだれが？ それは言わない。針も、動かさない。\nリネット', '这几层的钟全都停在四点十分。我问那座大钟为什么，它说：“因为他就是那时候被叫去喝茶的。”\n谁？它不肯说，也不肯再走。\n琳奈')],
  22: [his('Dear friend,\nare you not tired? There must be somebody who is looking for you. Go home to them. One should go home, if one is looked for.\nI would, in your place.\nPrincess L', '親愛なる友へ。\nおつかれではありませんか。あなたのことをさがしている人が、いるはずです。その人のところへ、お帰りなさい。さがしてもらえるのなら、帰るべきです。\nわたしなら、そうします。\nリネット ひ', '亲爱的朋友：\n您不累吗？一定有人在找您吧。回到他们身边去吧。有人找的话，就应该回家。\n换了我，我会的。\n琳奈公')],
  24: [
    hers('Now the part I have been putting off. My door is not locked. It was, the first night. Since then I could have walked down any time.', 'ずっと書けなかったことを、書くね。わたしの部屋の扉、鍵はかかってないの。かかっていたのは、最初の夜だけ。いつでも下りられた。', '现在说说我一直没敢写的事。我的门没有上锁。只有第一天夜里锁过，后来我随时都能走下去。'),
    hers('But he sits outside it, and when he thinks I sleep, he asks whether I am still there. Whoever gets found, goes away: that is all he knows of the world.\nHe strikes hard. But he has one weak spot. He would turn round, if anybody called him by his name.\nNobody remembers it.\n— Linnet', 'でもね、扉の外にあの人がすわっていて、わたしが眠ったと思うと、「まだいるか」って聞くの。見つけてもらえたら、いなくなる。あの人が知っている世界は、それだけ。\n力は強いよ。でも、弱いところがひとつ。名前で呼ばれたら、きっとふり向く。\nその名前を、だれもおぼえていないの。\nリネット', '可是他就坐在门外，以为我睡着了，就会问一句：“你还在吗？”谁被找到了，谁就会离开，他对这个世界只知道这么多。\n他出手很重。不过有一个弱点：要是有人叫他的名字，他一定会回头。\n只是那个名字，谁也不记得了。\n琳奈')],
  27: [his('This one I sign myself.\nYou have come a long way with my buttons in your pocket. I had five. I was very smart, once, in blue.\nDo not come up. I am not good at losing people.\nGloam', '今度は、自分の名前で書く。\nわしのボタンをポケットに入れて、はるばる来たな。五つあった。青い上着で、むかしは、しゃれたものだった。\n上がってくるな。わしは、人をなくすのが、苦手だ。\nグロウム', '这一封我用自己的名字。\n你口袋里装着我的扣子，走了这么远。原来一共五颗。从前我穿着蓝外套，很神气的。\n别上来。失去别人这件事，我做不好。\n格洛姆')],
  29: [hers('You are here! I can hear your boots.\nHe is behind the next door and he is afraid. That makes him dangerous, so mind your numbers one last time.\nIf you do know his name: say it.\n— Linnet', '来てくれたんだね！ 靴の音がする。\n次の扉の向こうにいるのが、あの人。こわがってる。だから、あぶないの。最後にもう一度、ちゃんと数えて。\nもし名前を知っているなら、呼んであげて。\nリネット', '你来了！我听见你的靴子声了。\n他就在下一道门后面，他很害怕。害怕的人才危险，所以最后再仔细算一次。\n要是你知道他的名字，就叫他一声。\n琳奈')],
};

export const LORD_WORDS: Record<string, { before: Line; after: Line }> = {
  stand: {
    before: ['No coats without a ticket! No tickets without a coat!', '札のないお客に、上着は渡せません！ 上着のないお客に、札は出せません！', '没有号牌，不还外套！没有外套，不发号牌！'],
    after: ['...Closing time already? Then take them. Take them all home.', '……もう閉館の時間ですか。では、どうぞ。みんな、おうちへ連れて帰ってやってください。', '……已经打烊了？那就拿去吧，把它们都带回家。'],
  },
  bear: {
    before: ['Is it Sunday? No? Then nobody leaves the shelf. Nobody.', 'もう日曜日？ ちがうの？ じゃあ、だれも棚から下りちゃだめ。だれも。', '到星期天了吗？没有？那谁也不许离开架子。谁也不许。'],
    after: ['Oh. It is Sunday. It has been Sunday quite often, has it not?', 'あれ。日曜日だ。日曜日なら、もう何度も来てたんだね。', '哦，是星期天了。星期天其实已经来过好多次了，对不对？'],
  },
  index: {
    before: ['Silence! You are not entered. What is not entered does not exist, and what does not exist may not pass.', '静粛に！ あなたの記載がありません。記載のない者は存在しません。存在しない者を、お通しできません。', '肃静！目录里没有你。没登记的就不存在，不存在的不得通过。'],
    after: ['Correction. One visitor. Fines: none. Return date: whenever you like.', '訂正します。来館者、一名。延滞金、なし。返却日、いつでもどうぞ。', '更正：来访者一名。罚款，无。归还日期，随您方便。'],
  },
  clock: {
    before: ['It is ten past four. It will stay ten past four until he comes back down the stairs.', '四時十分である。あの子が階段を下りてもどるまで、ずっと四時十分である。', '现在是四点十分。在他从楼梯上回来之前，一直都是四点十分。'],
    after: ['...Eleven minutes past. I had forgotten how light that feels.', '……四時、十一分。ああ、こんなに身が軽いものだったか。', '……四点十一分。我都忘了，往前走一步原来这么轻松。'],
  },
  gloam: {
    before: ['So you have come to find her. Everybody comes to find somebody. In all these years nobody has climbed one stair for me.', 'あの娘を、さがしに来たか。だれもが、だれかをさがしに来る。わしのために階段を一段でも上った者は、ついぞおらん。', '你是来找她的。人人都是来找谁的。这么多年，没有一个人为我爬过一级楼梯。'],
    after: ['Go, then. Take her. The one who is found goes away. I knew it.', '行け。連れていけ。見つけてもらった者は、いなくなる。わかっておった。', '走吧，带她走。被找到的人总要离开的。我早就知道。'],
  },
};
/** What the Demon King says to somebody who knows his name. */
export const NAMED: { before: Page[]; after: Line } = {
  before: [
    { who: 'gloam', text: LORD_WORDS.gloam.before },
    { who: 'pim', text: ['Buttons. That is your name. He told me himself.', 'ボタン。それが、あなたの名前です。あの人が、自分の口で教えてくれました。', '扣扣。这就是你的名字。是他亲口告诉我的。'] },
    { who: 'gloam', text: ['...Who said that? Nobody says that. Stop it! My hands are shaking, I cannot aim like this!', '……だれだ、いま呼んだのは。そんなふうに呼ぶ者は、もう……やめろ！ 手がふるえて、ねらいが定まらん！', '……谁？谁在叫我？早就没有人这样叫我了……别叫了！我的手在抖，都打不准了！'] },
  ],
  after: ['Did he really say it? Out loud? ...Say it once more.', 'ほんとうに、あの子が言ったのか。声に出して？ ……もう一度、呼んでくれ。', '真的是他说的？说出声来了？……再叫我一次。'],
};

/** The end, told in pages beside a picture. The second is for those who found all five buttons and the name. */
export const ENDINGS: Record<1 | 2, Line[]> = {
  1: [
    ['When the great cloak fell, there was hardly anything in it: a doll in blue velvet, no taller than a loaf of bread, with the coat hanging open. Linnet picked it up before anybody could step on it.', '大きなマントがくずれ落ちると、中には、ほとんどなにもなかった。青いビロードの人形がひとつ。パンひとつ分の背たけで、上着の前がひらいている。だれかにふまれる前に、リネットがひろい上げた。', '巨大的斗篷塌了下来，里面几乎什么也没有：一个穿蓝丝绒的布娃娃，只有一条面包那么高，外套敞着。琳奈赶在别人踩到之前，把它捡了起来。'],
    ['They walked down all thirty floors together. Bram had laid for three. The old king held his daughter for a long time. Then he saw the doll, and turned to the window, and said nothing.', '三十の階を、いっしょに歩いて下りた。ブラムは三人分の皿を並べていた。老いた王は、娘を長いこと抱きしめた。それから人形に気づき、窓のほうを向いて、なにも言わなかった。', '他们一起走下三十层楼。布拉姆摆好了三副碗筷。老国王抱着女儿，抱了很久。然后他看见了那个娃娃，转身对着窗户，什么也没说。'],
    ['It has a shelf in the lost-property office now. On the label stands: "Doll. Blue. Owner unknown." Some evenings Pim thinks it looks at the door. Something is still missing here.', '人形はいま、忘れもの係の棚にいる。札には「人形。青。持ち主、不明」。夕方になると、扉のほうを見ているような気がして、ピムは手を止める。まだ、なにかが足りない。', '现在它住在失物招领处的架子上，标签写着：“布娃娃，蓝色，失主不明。”有些傍晚，皮姆觉得它在望着门口。这里好像还缺了点什么。'],
  ],
  2: [
    ['The great cloak fell, and in it sat a doll in blue velvet, no taller than a loaf of bread. Linnet took needle and thread out of her hair. One, two, three, four, five. The coat closed, as if it had never been open.', '大きなマントがくずれ落ちて、中に、青いビロードの人形がすわっていた。パンひとつ分の背たけだ。リネットは髪から針と糸を抜いた。ひとつ、ふたつ、みっつ、よっつ、いつつ。上着の前が、きちんと閉じた。', '巨大的斗篷塌了下来，里面坐着一个穿蓝丝绒的布娃娃，只有一条面包那么高。琳奈从头发里抽出针线。一颗，两颗，三颗，四颗，五颗。外套扣上了，好像从来没有散开过。'],
    ['Halfway down the stairs somebody was coming up. He was out of breath, he had lost his crown on the ninth floor, and he had not climbed a stair in years. "Buttons," said the old king. "I am so late."', '階段のとちゅうで、下から上ってくる人がいた。息を切らし、かんむりは九階で落とし、階段など何年も上ったことのない人だ。\n「ボタン」と、老いた王は言った。「こんなに、おそくなってしまった」', '下到一半，有人正从下面爬上来。他气喘吁吁，王冠掉在了第九层，已经好多年没爬过楼梯了。“扣扣，”老国王说，“我来得太晚了。”'],
    ['Nobody says what the doll answered. But that night all the windows of the tower went out, one after another, from the top down, like in a house where at last everybody is home.', '人形がなんと答えたかは、だれも話さない。けれどその夜、塔の窓の明かりが、上から順に、ひとつずつ消えていった。やっとみんなが帰ってきた、家のように。', '娃娃回答了什么，谁也没有说。不过那天夜里，塔上的窗户从顶层开始，一盏一盏熄了灯，就像一户人家，终于所有人都回来了。'],
    ['In the lost-property office a shelf is empty. The label is still there. Pim has crossed out one word and written another over it: "Doll. Blue. Fetched."', '忘れもの係の棚が、ひとつ空いている。札だけは残してある。ピムが線を引いて、書き直した。「人形。青。お迎え、あり」', '失物招领处有一格架子空了，标签还留着。皮姆划掉几个字，重新写上：“布娃娃，蓝色，已领走。”'],
  ],
};
