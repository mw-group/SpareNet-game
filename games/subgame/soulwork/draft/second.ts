// What the people of the second three areas say (docs/PEOPLE.md twelve, docs/STREET.md): Morning Scale Street, the Cold Foundry, the Low Pan. Same rules as content/people.ts, into which it goes when the areas are there.
// Marks still to be made: pillar-street (door), up-3 and up-4 (first weapon that far), shop-a-1 to shop-c-3 (paid there so far, street.ts; at -3 the house is empty), low-bearer (the boss of the Low Pan). Things: shoe-tag, neighbours.
type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string[]; holds?: string; takes?: boolean; /** Handed to the hero after the last line. */ gives?: string; /** How many of it, one if left out. */ many?: number; teaches?: string[]; lines: Words[]; again?: Words[] | 'all' }
interface Person { until?: string; away?: [string, string]; talks: Talk[] }

export const people: Record<string, Person> = {
  // ───────── Morning Scale Street ─────────
  // Grinds, and forges nothing new. Speaks to the blade, in halves of sentences. The hands shake; that is seen, not said.
  grinder: {
    talks: [
      { id: 'grinder-gift', after: ['up-4'], gives: 'rivet', many: 2,
        lines: [
          ['Four times over. I have not seen many.', '四度、研いである。そう何本も見ていない。', '四遍。磨到这么多遍的，我没见过几把。'],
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
      { id: 'grinder-shop', after: ['grinder-first', 'shop-b-3'],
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

  // The measurer, on the street: the rope goes once round it. Numbers and directions. The pillar's `measurer` gets `until: 'pillar-street'` on the day this moves into content, not before: that door is already in old saves, and nobody would stand on the street yet.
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
      { id: 'measurer-street-shop', after: ['measurer-street-first', 'shop-a-3'],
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
          ['Mind your step. There was no rail last time either.', '足もとに気をつけて。前に来たときも、手すりはなかった。', '当心脚下。上回来，这里也没有栏杆。'],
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
          ['A window there. A kettle. Mine is this square one, I think.', 'そこに窓。やかんもある。わたしのは、たぶん、この四角いのです。', '那边有窗，有壶。我的，大概是方的这一块。'],
          ['I picked it up, and my legs knew it.', '持ちあげたら、足のほうがわかりました。', '一抱起来，腿就知道了。'],
          ['And if it is not mine, never mind. Somebody has to claim it.', '違っていても、いいんです。誰かが引き取らないと。', '不是我的也行。总得有人领。'],
        ],
        again: [['Heavy. Yes.', '重いですね。ええ。', '沉。是沉。']] },
      { id: 'claimer-tag', after: ['claimer-found'], holds: 'shoe-tag',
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
  lighter: [['"We are all a little lighter today."', '「今日は、みんな少し軽いね」', '“今天，大家都轻了一点。”'], ['"Who took it?"', '「誰が、取ったんだ」', '“谁拿走的？”']],
};
/** Windows that are dark until something has been done. */
export const later: Record<string, string> = { lighter: 'low-bearer' };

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
      { id: 'bowls-shoes', after: ['bowls-first', 'keeper-shoes'],
        lines: [
          ['New shoes. Go round the wet part.', '新しい靴だね。濡れたところは、よけて。', '换鞋了。湿的地方绕一下。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
  ],
  scribe: [
      { id: 'scribe-shoes', after: ['scribe-first', 'keeper-shoes'],
        lines: [
          ['Twenty-six pairs, I hear, and not one note.', '靴が二十六足。書きつけは、一枚もなかったそうですね。', '听说二十六双鞋，一张字条也没有。'],
          ['Where nothing is written, I cannot read.', '字のないものは、わたしには読めません。', '没有写字的，我读不出来。'],
        ] },
      { id: 'scribe-turns', after: ['scribe-first'], holds: 'turns', teaches: ['turntaker'],
        lines: [
          ['"Each of us one stretch." You mean, "Let me."', '「一人ひと区切りずつ」。「わたしが」、ですね。', '“一人一段。”是想说，“我来。”'],
          ['The two on the road say, "My turn now."', '道にいる二人は、「こんどは、わたし」と。', '路上那两个说的是，“换我了。”'],
          ['Only one of them says it.', '言っているのは、ひとりだけです。', '说话的，只有一个。'],
        ] },
      { id: 'scribe-fifth', after: ['scribe-first'], holds: 'fifth-street', teaches: ['paving', 'sunk'],
        lines: [
          ['"Residents of the Fourth." You mean, "We did not wait."', '「四番通りの皆さまは」。「待ちませんでした」、ですね。', '“第四条街的各位。”是想说，“我们没有等。”'],
          ['The one lying in the road says, "Step here."', '道に伏せている者は、「こっちを踏んで」。', '趴在路上的说，“踩这边。”'],
          ['By the dark windows it is, "Pull me up."', '灯の消えた窓のそばでは、「引きあげて」。', '灯灭了的窗子边上，是，“拉我一把。”'],
        ] },
      { id: 'scribe-put', after: ['scribe-first'], holds: 'put-it-here', teaches: ['allbearer'],
        lines: [
          ['"Leave it with me."', '「ここに、置いていきな」。', '“先放我这儿。”'],
          ['It means that. Nothing else.', 'そのままの意味です。ほかには、何も。', '就是这个意思。没有别的。'],
        ] },
      { id: 'scribe-neighbours', after: ['scribe-first'], holds: 'neighbours', teaches: ['weigher', 'underfloor', 'hungout'],
        lines: [
          ['"We are so glad for them." You mean, "When is it our turn?"', '「ほんとうに、おめでたい」。「うちの番は、いつ」、ですね。', '“真替他们高兴。”是想说，“什么时候轮到我家。”'],
          ['The one who goes from door to door says, "Heavier than yesterday."', '戸ごとに回る者は、「昨日より、重い」。', '挨家称的那些说，“比昨天重。”'],
          ['Under the floor it is, "It\'s mine." On the line, "Peg me tighter."', '床下では「わたしのだ」。綱の上では「もっと、きつく留めて」。', '地板下是，“是我的。”绳上是，“夹紧一点。”'],
        ] },
    { id: 'scribe-seventeen', after: ['scribe-first'], holds: 'seventeen', teaches: ['ladler', 'miscast', 'trimmer', 'striker'],
      lines: [
        ['"Keep it." You mean, "I cannot do it again."', '「とっておけ」。「もう、できない」、ですね。', '“留着吧。”是想说，“我下不了手了。”'],
        ['At the pool they say, "Once more." And at the bench, "Too much."', '池のそばでは「もういちど」。台のほうでは「はみだしてる」。', '池子边上是，“再来一遍。”台子那边是，“多了。”'],
        ['And what was melted down says, "Not forgotten."', '溶かされたものは、「まだ、覚えてる」と。', '化掉的那些说，“还记得。”'],
        ['The two with hammers only say, "Your turn."', '槌の二人は、「つぎ、そっち」。それだけです。', '拿锤的两个只说，“该你了。”'],
      ] },
  ],
};

/** What the foes of the street and the foundry say (docs/STREET.md, FOUNDRY.md, LOWPAN.md, FOES2.md). `before`: the blow it is said with (docs/FOES.md). */
export const cries: Record<string, { before: string | string[]; text: Words }> = {
  weigher: { before: 'dip', text: ['Heavier.', '昨日より、重い。', '比昨天重。'] },
  underfloor: { before: 'clutch', text: ["It's mine.", 'わたしのだ。', '是我的。'] },
  hungout: { before: 'drop', text: ['Peg me tighter.', 'きつく留めて。', '夹紧一点。'] },
  ladler: { before: 'fill', text: ['Once more.', 'もういちど。', '再来一遍。'] },
  miscast: { before: 'lash', text: ['Not forgotten.', 'まだ、覚えてる。', '还记得。'] },
  trimmer: { before: 'clip', text: ['Too much.', 'はみだしてる。', '多了。'] },
  striker: { before: 'first', text: ['Your turn.', 'つぎ、そっち。', '该你了。'] },
  paving: { before: 'tremble', text: ['Step here.', 'こっちを踏んで。', '踩这边。'] },
  turntaker: { before: 'kneel', text: ['My turn now.', 'こんどは、わたし。', '换我了。'] },
  sunk: { before: 'reach', text: ['Pull me up.', '引きあげて。', '拉我一把。'] },
  allbearer: { before: ['offer', 'empty'], text: ['Give it to me.', 'こちらへ。', '给我吧。'] },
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
    ['One heavy blow cuts the line. What comes down after that is only a cloth.', '重い一撃で、綱が切れる。そのあと下りてくるのは、ただの布。', '重重砍一下，绳子就断。飘下来的，只是一块布了。'],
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
  { id: 'guide-by-striker', by: 'striker', lines: [
    ['Those two strike in turn, and never lose the beat. Listen.', 'あの二人は、かわるがわる打つ。拍子は乱れない。聞いて。', '那两个一人一下，拍子从来不乱。听。'],
    ['Turn one hammer aside, and the other comes down on its back.', '片方の槌をはじけば、もう片方が、その背中に落ちる。', '弹开一把锤，另一把就落在它背上。'],
    ['When one is gone, the other goes on. It is only keeping time.', 'ひとりになっても、打ちつづける。拍子を取っているだけ。', '少了一个，另一个还在打。它只是在数拍子。'],
  ] },
  { id: 'guide-by-paving', by: 'paving', lines: [
    ['One slab in the road stands a finger higher. No dust in its cracks.', '道の石板が一枚、指一本ぶん高い。すきまに、ほこりがない。', '路上有块石板，高出一指，缝里没有灰。'],
    ['It gets up when somebody light steps on it.', '軽い人が踏むと、起きあがるの。', '轻的人踩上去，它会站起来。'],
    ['Carry enough, and it cannot. Then stay where you are.', '重ければ、起きられない。そのまま、踏んでいて。', '身上够重，它就起不来。踩着别动。'],
  ] },
  { id: 'guide-by-turntaker', by: 'turntaker', lines: [
    ['There are two of them. Count both.', 'あれは、ふたり。両方、数えて。', '那是两个人。两个都要数。'],
    ['When the lower one is done, it kneels, and they change.', '下のほうが力つきると、ひざをついて、入れかわる。', '底下的没力气了，就跪下来，两个人换。'],
    ['After that it is slower, and heavier.', 'そのあとは、遅くて、重い。', '换过以后，走得慢，也更重。'],
  ] },
  { id: 'guide-by-sunk', by: 'sunk', lines: [
    ['A ripple in the lead, coming your way: that is a hand.', '鉛に波が立って、こちらへ来たら、それは手。', '铅面上一道波纹朝你来，那是手。'],
    ['If you are light, it pulls you down. If you are heavy, you pull it out.', '軽ければ、引きこまれる。重ければ、引きあげてしまう。', '你轻，它拉你下去。你重，它给你带出来。'],
    ['It cannot leave the lead. Stone is safe.', '鉛の外へは出られない。石の上なら、平気。', '它离不开铅。站在石头上就没事。'],
  ] },
  { id: 'guide-windows', area: 'low', lines: [
    ['What shines under your feet is windows.', '足もとで光っているのは、窓。', '脚底下亮着的，是窗。'],
    ['When you walk over, they dim. Somebody has made room.', 'あなたが通ると、少し暗くなる。誰かが、よけてくれたの。', '你走过去，灯会暗一下。是有人让开了。'],
    ['When I walk over, they stay as they are.', 'わたしが通っても、そのまま。', '我走过去，灯不暗。'],
  ] },
  { id: 'guide-sinking', area: 'low', lines: [
    ['Some of this street sinks under those who carry much.', 'この通りは、重い人が乗ると、沈むところがある。', '这条街，有几处，重的人站上去会沉。'],
    ['There is another street below. It goes on just the same.', '下に、もう一本、通りがある。そちらからも行ける。', '底下还有一条街，一样走得通。'],
    ['I stood there a long while. I am still up here.', 'わたしも、長いこと立ってみた。まだ、上にいる。', '我也站上去过，站了很久。我还在上面。'],
  ] },
];
