// What the people of the second three areas say (docs/PEOPLE.md twelve, docs/STREET.md): Morning Scale Street, the Cold Foundry, the Low Pan. Same rules as content/people.ts, into which it goes when the areas are there.
// Marks still to be made: pillar-streetdoor (door), up-3 and up-4 (first weapon that far), street-shop-a, -b, -c (enough was paid there: the house is empty), low-bearer (the boss of the Low Pan). Things: shoe-tag, neighbours.
type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string[]; holds?: string; takes?: boolean; /** Handed to the hero after the last line. */ gives?: string; teaches?: string[]; lines: Words[]; again?: Words[] | 'all' }
interface Person { until?: string; away?: [string, string]; talks: Talk[] }

export const people: Record<string, Person> = {
  // ───────── Morning Scale Street ─────────
  // Grinds, and forges nothing new. Speaks to the blade, in halves of sentences. The hands shake; that is seen, not said.
  grinder: {
    talks: [
      { id: 'grinder-gift', after: ['grinder-three', 'up-4'], gives: 'rivet',
        lines: [
          ['This box of filings. I was saving it for myself.', 'この箱の粉。自分で使うつもりで、貯めてた。', '这一匣铁末，本来是给自己攒的。'],
          ['It came off blades. Let it go back to one.', '刃から落ちたものだ。刃に返すよ。', '刀上磨下来的，还给刀。'],
          ['My doorstep has gone up two steps. I shall have to jump.', '敷居が、二段も上がった。跳ばなきゃ出られない。', '门槛高了两级。出门得跳了。'],
        ],
        again: [['Do not stand there. Grind.', '突っ立ってないで。研ぎな。', '别站着。磨。']] },
      { id: 'grinder-three', after: ['grinder-first', 'up-3'],
        lines: [
          ['Three times over. Good.', '三度めだね。よし。', '第三遍了。行。'],
          ['I mean the stone. Not you.', '砥石のことだよ。あんたじゃない。', '我说石头，没说你。'],
          ['The rest you do yourself. I will stand here and scold.', 'あとは自分でやりな。横で叱ってやる。', '剩下的你自己来。我在边上骂。'],
        ],
        again: [['Crooked.', '曲がってる。', '歪了。'], ['Again.', 'もう一度。', '重来。']] },
      { id: 'grinder-shop', after: ['grinder-first', 'street-shop-b'],
        lines: [
          ['The shop across has closed. I helped to paint the door.', '向かいが閉まった。戸は、わたしも塗ったよ。', '对面关了门。漆，我也去刷了。'],
          ['A small knife was left with me, to be ground. It is done.', '小刀を一本、預かったままだ。研ぎあがってる。', '还有把小刀放在我这儿。磨好了。'],
        ],
        again: [['Point to the wall.', '切っ先は、壁へ。', '刀尖朝墙。']] },
      { id: 'grinder-first',
        lines: [
          ['Put it down. Point to the wall.', '置きな。切っ先は、壁へ。', '放下。刀尖朝墙。'],
          ['Two nicks. It has been cutting lead.', '刃こぼれが二つ。鉛を斬ったね。', '缺了两处。砍过铅。'],
          ['The filings stay here. I take nothing else.', '鉄の粉は置いていきな。ほかは要らない。', '铁末归我。别的不收。'],
        ],
        again: [['I do not praise. None I praised came back.', 'ほめないよ。ほめた刃は、どれも帰ってこなかった。', '别想我夸。我夸过的刀，都没回来。']] },
    ],
  },

  // The measurer, on the street: the rope goes once round it. Numbers and directions. The pillar's `measurer` gets `until: 'pillar-streetdoor'`.
  'measurer-street': {
    away: ['pillar-westgate', 'field-household'],
    talks: [
      { id: 'measurer-street-low', after: ['measurer-street-first', 'low-bearer'],
        lines: [
          ['Seven paces over. Yesterday it was eleven.', '七歩あまる。きのうは、十一歩だった。', '多出七步。昨天是十一步。'],
          ['Same rope.', '縄は同じ。', '绳子没有换过。'],
          ['The street is shorter. No door is missing.', '通りが縮んだ。戸は、ひとつも減っていない。', '街短了。门一扇也没少。'],
        ],
        again: [['Seven.', '七歩。', '七步。']] },
      { id: 'measurer-street-shop', after: ['measurer-street-first', 'street-shop-a'],
        lines: [
          ['That window was three steps down yesterday. Today, three steps up.', 'あの窓は、きのう三段低かった。今日は、三段高い。', '那扇窗，昨天低三级。今天高三级。'],
          ['By the stair, six steps. By the road, none.', '段で数えれば、六段。歩けば、零歩。', '数台阶，六级。走路，零步。'],
          ['I have written none.', '零、と書いた。', '我记的是零。'],
        ],
        again: [['Eleven, all the same.', 'それでも、十一歩。', '还是十一步。']] },
      { id: 'measurer-street-tower', after: ['measurer-street-first', 'measurer-first'],
        lines: [
          ['One pace over, in the tower. Eleven, on the street.', '塔の中で、一歩。通りで、十一歩。', '塔里多一步。街上多十一步。'],
          ['The farther out, the more of them.', '外へ行くほど、多くあまる。', '越往外，多得越多。'],
          ['There is no such rule. I have looked.', 'そんな決まりはない。調べた。', '没有这种规矩。我查过。'],
        ],
        again: [['Eleven.', '十一歩。', '十一步。']] },
      { id: 'measurer-street-first',
        lines: [
          ['Once round the street. Eleven paces over.', '通りをひと回り。十一歩あまる。', '绕街一圈，多出十一步。'],
          ['Every corner measured twice.', '曲がり角は、どれも二度測った。', '每个拐弯都量过两遍。'],
          ['It is not the corners.', '角のせいではない。', '不是拐弯的错。'],
        ],
        again: [['Eleven.', '十一歩。', '十一步。']] },
    ],
  },

  // ───────── The Cold Foundry ─────────
  // One step ahead, once more for the first time. Sits at the end of the broken pier, where the grooves stop, and looks at the empty place.
  'ahead-foundry': {
    away: ['gate-swallower', 'field-household'],
    talks: [
      { id: 'ahead-foundry-ship', after: ['ahead-foundry-first', 'low-bearer'],
        lines: [
          ['First time? Look. The ship has come.', 'はじめてですか。ほら、船が来ましたよ。', '头一回来？您看，船来了。'],
          ['I always said there was one. I forget to whom.', '船があると、わたしは言っていたんです。誰に言ったのか。', '我说过有船的。对谁说的，忘了。'],
          ['After you.', 'お先に、どうぞ。', '您先请。'],
        ],
        again: 'all' },
      { id: 'ahead-foundry-fish', after: ['ahead-foundry-first', 'bowls-ahead'],
        lines: [
          ['First time? Somebody gave me fish broth on the way.', 'はじめてですか。途中で、魚の汁をもらいました。', '头一回来？路上有人给了我一碗鱼汤。'],
          ['I never cared for fish.', '魚は、昔から苦手です。', '我从来不爱吃鱼。'],
          ['I finished it. I cannot think why.', 'ぜんぶ飲みました。なぜでしょうね。', '全喝完了。不知道为什么。'],
        ],
        again: 'all' },
      { id: 'ahead-foundry-cold', after: ['ahead-foundry-first', 'ahead-first'],
        lines: [
          ['First time? It looks like milk. It is cold.', 'はじめてですか。乳みたいに見えて、冷たいんですよ。', '头一回来？看着像牛奶，是凉的。'],
          ['I fell in once. That is, I was told so.', '一度、落ちました。いえ、そう聞きました。', '我掉进去过一次。我是说，听人讲的。'],
          ['Roll, and it comes off. Three times should do.', '転がれば、はがれます。三度もやれば。', '打个滚就掉了。滚三次，差不多。'],
        ],
        again: 'all' },
      { id: 'ahead-foundry-first',
        lines: [
          ['First time? I believe there used to be a ship here.', 'はじめてですか。ここには、船があったような気がします。', '头一回来？从前这里好像有条船。'],
          ['I thought I would wait a little.', '少し、待ってみようかと。', '我想着，等一等看。'],
          ['Mind the grooves. They go on, and the floor does not.', '溝に気をつけて。床のほうが、先に終わります。', '当心那两道槽。槽没有完，地先完了。'],
        ],
        again: 'all' },
    ],
  },

  // ───────── The Low Pan ─────────
  // Came down from the street to take back what the scale has taken. All blocks are alike.
  claimer: {
    talks: [
      { id: 'claimer-found', after: ['claimer-first', 'low-bearer'],
        lines: [
          ['Here it is. This one, I think.', 'ありました。たぶん、これです。', '找到了。大概是这一块。'],
          ['I picked it up, and my legs knew it.', '持ちあげたら、足のほうがわかりました。', '一抱起来，腿就知道了。'],
          ['And if it is not mine, never mind. Somebody has to claim it.', '違っていても、いいんです。誰かが引き取らないと。', '不是我的也行。总得有人领。'],
        ],
        again: [['Heavy. Yes.', '重いですね。ええ。', '沉。是沉。']] },
      { id: 'claimer-tag', after: ['claimer-first'], holds: 'shoe-tag',
        lines: [
          ['That tag is not mine. It says shoes.', 'その札は、わたしのじゃない。靴、と書いてある。', '那块牌子不是我的。写的是鞋。'],
          ['Twenty-six pairs. Who walks that much?', '二十六足。そんなに歩く人が、いますかね。', '二十六双。谁走得了那么多路。'],
        ],
        again: [['Not this one either.', 'これも、違う。', '这块也不是。']] },
      { id: 'claimer-first',
        lines: [
          ['I have come for mine.', 'わたしのを、返してもらいに来ました。', '我来取回我的那一份。'],
          ['Nobody wrote down which heap.', 'どの山なのか、書いてないんです。', '在哪一堆，没有写。'],
          ['One knows one\'s own. Surely.', '自分のなら、見ればわかるでしょう。', '自己的，总认得出来吧。'],
        ],
        again: [['Not this one.', 'これは、違う。', '这块不是。'], ['Not this one either.', 'これも、違う。', '这块也不是。']] },
    ],
  },
};

/** Behind the windows of the street. Nobody is ever seen. Read above the window from some way off, one line after the other; whoever comes nearer hears nothing any more. */
export const voices: Record<string, Words[]> = {
  coat: [['"Not that coat. One hears you walk in it."', '「その服はよしな。歩くと音がする」', '“别穿那件。走路有声音。”'], ['"It is the only warm one."', '「あったかいのは、これだけなんだ」', '“就这一件暖和。”']],
  same: [['"How much, yesterday?"', '「きのうは、いくつだった」', '“昨天称了多少？”'], ['"The same as the day before."', '「おとといと同じ」', '“和前天一样。”'], ['"Good."', '「よし」', '“好。”']],
  steps: [['"Next door has another step."', '「隣、また一段ふえたよ」', '“隔壁又添了一级。”'], ['"Do not stare."', '「じろじろ見るんじゃない」', '“别盯着看。”']],
  sum: [['"Three hundred and six. Three hundred and seven."', '「三百六。三百七」', '“三百零六。三百零七。”'], ['"Supper."', '「ごはんだよ」', '“吃饭了。”'], ['"One. Two."', '「一。二」', '“一。二。”']],
  paint: [['"When we have enough, what colour for the door?"', '「足りたら、戸は何色にする」', '“攒够了，门漆什么颜色？”'], ['"The same as everybody."', '「みんなと同じでいい」', '“和大家一样。”']],
  horn: [['"There goes the horn again."', '「また喇叭が言ってる」', '“喇叭又在说了。”'], ['"Somebody will go."', '「誰かが行くさ」', '“总有人去的。”']],
};

/** For those of the first three areas, put before their `-first`. */
export const more: Record<string, Talk[]> = {
  keeper: [
    { id: 'keeper-shoes', after: ['keeper-left'], holds: 'shoe-tag', takes: true, gives: 'old-shoes',
      lines: [
        ['The tag is in order. Twenty-six pairs.', '札を確かに拝見しました。二十六足でございます。', '牌子没有错。一共二十六双。'],
        ['One more was brought every few years, always a little larger.', '何年かおきに一足。少しずつ、大きくなりました。', '每隔几年添一双，一双比一双大。'],
        ['No name was left. The hands smelled of lead.', 'お名前は伺っておりません。手が、鉛のにおいでした。', '寄的人没有留名字。手上有铅味。'],
        ['The last pair has not been worn. Please.', 'いちばん新しい一足は、まだ履かれておりません。どうぞ。', '最后一双还没有人穿过。请。'],
      ],
      again: [['The cupboard is one shelf lighter.', '棚がひとつ、空きました。', '柜子空出来一格。']] },
  ],
  boaster: [
    { id: 'boaster-street', after: ['boaster-first', 'measurer-street-first'],
        lines: [
          ['Morning Scale Street? I have a house there. Ten steps down.', '朝秤通り？　家があるよ。十段下がってる。', '早秤街？我有间屋子。低下去十级。'],
          ['All right. I have swept a floor there.', 'まあ、その、床を掃いたことがある。', '行吧，我去帮人扫过地。'],
        ] },
  ],
  bowls: [
      { id: 'bowls-neighbours', after: ['bowls-first'], holds: 'neighbours',
        lines: [
          ['Money for paint again? I have given four times.', 'また塗り代かい。わたしは四回出したよ。', '又凑漆钱？我出过四回。'],
          ['They all washed their bowls before they went.', 'みんな、椀を洗ってから行ったね。', '他们走以前，碗都洗干净了。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
  ],
  scribe: [
      { id: 'scribe-neighbours', after: ['scribe-first'], holds: 'neighbours', teaches: ['weigher', 'underfloor', 'hungout'],
        lines: [
          ['"We are so glad for them." You mean, "When is it our turn?"', '「ほんとうに、おめでたい」。「うちの番は、いつ」、ですね。', '“真替他们高兴。”是想说，“什么时候轮到我家。”'],
          ['The one who goes from door to door says, "Heavier than yesterday."', '戸ごとに回る者は、「昨日より、重い」。', '挨家称的那些说，“比昨天重。”'],
          ['Under the floor it is, "It\'s mine." On the line, "Peg me tighter."', '床下では「わたしのだ」。綱の上では「もっと、きつく留めて」。', '地板下是，“是我的。”绳上是，“夹紧一点。”'],
        ] },
    { id: 'scribe-seventeen', after: ['scribe-first'], holds: 'seventeen', teaches: ['ladler', 'miscast', 'trimmer'],
      lines: [
        ['"Keep it." You mean, "I cannot do it again."', '「とっておけ」。「もう、できない」、ですね。', '“留着吧。”是想说，“我下不了手了。”'],
        ['At the pool they say, "Once more." And at the bench, "Too much."', '池のそばでは「もういちど」。台のほうでは「はみだしてる」。', '池子边上是，“再来一遍。”台子那边是，“多了。”'],
        ['And what was melted down says, "Not forgotten."', '溶かされたものは、「まだ、覚えてる」と。', '化掉的那些说，“还记得。”'],
      ] },
  ],
};

/** What the foes of the street and the foundry say (docs/STREET.md, docs/FOUNDRY.md). `before`: 02 fills in the blow. */
export const cries: Record<string, { before: string; text: Words }> = {
  weigher: { before: '', text: ['Heavier.', '昨日より、重い。', '比昨天重。'] },
  underfloor: { before: '', text: ["It's mine.", 'わたしのだ。', '是我的。'] },
  hungout: { before: '', text: ['Peg me tighter.', 'きつく留めて。', '夹紧一点。'] },
  ladler: { before: '', text: ['Once more.', 'もういちど。', '再来一遍。'] },
  miscast: { before: '', text: ['Not forgotten.', 'まだ、覚えてる。', '还记得。'] },
  trimmer: { before: '', text: ['Too much.', 'はみだしてる。', '多了。'] },
};

/** The lamplighter on the street and in the foundry, for content/guide.ts; `by` goes to the others of that kind. */
export const guide = [
  { id: 'guide-by-weigher', by: 'weigher', lines: [
    ['That one weighs first and strikes after.', 'あれは、まず量って、それから打つの。', '收早秤的先称人，再打人。'],
    ['Set down what you carry. It bends to weigh the heap, and does not look at you.', '持っているものを置いて。山のほうを量ろうと、かがむから。あなたを見ていない。', '把身上的放在地上。它弯腰去称，就不看你了。'],
    ['Go past with nothing, and it nods.', '何も持たずに通れば、うなずいてくれる。', '空着走过去，它还会点头。'],
  ] },
  { id: 'guide-by-underfloor', by: 'underfloor', lines: [
    ['Under the boards they see nothing. They hear the boards.', '床の下からは、見えないの。板の音を聞いている。', '地板底下看不见你。它听的是板子。'],
    ['Tread light, and nobody is at home.', '軽く歩けば、留守のまま。', '走轻一点，就当家里没有人。'],
    ['When the hand has missed, it lies there a while. Strike the hand.', '手は、つかみそこねると、しばらく板の上にある。そこを。', '手抓空了，会在板上趴一会儿。砍那只手。'],
  ] },
  { id: 'guide-by-hungout', by: 'hungout', lines: [
    ['They cannot leave the line they hang on.', '吊られている綱からは、離れられないの。', '晾着的，离不开那根绳子。'],
    ['Stand between two lines, and they cannot reach.', '綱と綱のあいだに立てば、届かない。', '站在两根绳子中间，它够不着。'],
    ['A heavy blow cuts the line. Then they come down slowly. Let them.', '重い一撃なら、綱が切れる。ゆっくり下りてくる。待ってあげて。', '重重砍一下，绳子就断。它下来得很慢，等一等。'],
  ] },
  { id: 'guide-street', area: 'street', lines: [
    ['On this street they stop talking when one comes near.', 'この通りでは、近づくと、みんな黙るの。', '这条街上，人一走近，就都不说话了。'],
    ['One goes away, and they go on.', '離れると、また話しだす。', '你走开，他们又说。'],
    ['I listened. It was about supper.', '聞いていたの。晩のおかずの話だった。', '我听了一会儿。说的是晚上吃什么。'],
  ] },
  { id: 'guide-fog', area: 'street', lamps: 7, lines: [
    ['The fog is wet. What is wet hangs lower.', '霧は濡れている。濡れたものは、少し下がるの。', '雾是湿的。东西湿了，就沉一点。'],
    ['I stood in it all morning.', '朝のあいだ、ずっと立っていた。', '我在雾里站了一早上。'],
    ['My hair hung down once. Only for a moment.', '一度だけ、髪が垂れた。ほんの少しのあいだ。', '头发垂下来过一次。就一小会儿。'],
  ] },
  { id: 'guide-by-ladler', by: 'ladler', lines: [
    ['Once the ladle is poured, it has to go back to the pool.', 'ひしゃくを空けたら、池まで汲みに戻るの。', '泼完那一勺，它得回池边去舀。'],
    ['On the way the ladle is empty.', '戻るあいだ、ひしゃくは空。', '路上，勺是空的。'],
    ['Walk with it. Do not let it arrive.', 'ついて行って。着かせないで。', '跟上去。别让它走到。'],
  ] },
  { id: 'guide-by-miscast', by: 'miscast', lines: [
    ['Break it, and it stands up again as something else.', '崩しても、別の形でまた立ちあがる。', '打散了，它换个样子再站起来。'],
    ['While it lies about, there is a small bright piece in the middle.', '散らばっているとき、真ん中に、小さく光るところがある。', '散开的时候，中间有一小块亮的。'],
    ['Strike that. The rest is only lead.', 'そこを。ほかは、ただの鉛。', '打那一块。别的都只是铅。'],
  ] },
  { id: 'guide-by-trimmer', by: 'trimmer', lines: [
    ['That one cannot bear anything that sticks out.', 'あれは、はみだしたものが、がまんできないの。', '修边的，见不得有东西多出来。'],
    ['Hold up a shield, and it goes for the shield. Keep your arms in.', '盾を上げれば、盾を切りにくる。腕は、引いておいて。', '你举着盾，它就剪盾。把手收起来。'],
    ['Lead on your legs? Let it trim you.', '足に鉛がついた？　なら、切ってもらえばいい。', '腿上沾了铅？那就让它来剪。'],
  ] },
  { id: 'guide-lead-dog', area: 'foundry', lines: [
    ['There is a dog on the topmost shelf.', 'いちばん上の棚に、犬がいる。', '最上面那层架子上，有一条狗。'],
    ['One floor down it is there again. Farther down, somebody has to tell you.', '一つ下にも、いる。もっと下では、教わらないとわからない。', '下一层还是它。再往下，要有人告诉你，才知道。'],
    ['I still call it a dog.', 'わたしは、まだ犬と呼んでいる。', '我还是叫它狗。'],
  ] },
  { id: 'guide-white', area: 'foundry', lines: [
    ['This white is cold.', 'ここの白は、冷たいの。', '这里的白，是凉的。'],
    ['I held my hand over it, and could not find my hand.', '手をかざしてみた。どれが手か、わからなくなった。', '我把手伸到上面，找不到手在哪里了。'],
    ['Then it dripped. So that was the pool.', 'ぽたりと落ちた。だから、そちらが池。', '后来滴了一声。那边是池子。'],
  ] },
];
