// What the people say, area by area, and what the foes say once the letter writer has taught it. Every text is [English, Japanese, Chinese], each written by itself.
// Who walks from one area to another stands in this list once for each (`measurer`, `measurer-field`), and is never in two of them at a time.
// Nobody gives orders, nobody tells the past, nobody has a name on the screen. What must not be said aloud in the first area: docs/TRACES.md. Proof: check-people.mjs.
//
// How a talk is chosen: from the top, the first one that has not been had, whose `after` marks are all in `deeds.done` and whose `holds` lies in the bag.
// Having had it is itself a mark, its id, put into `deeds.done`. One line per press; the hero is free again after the last.
// When none is left: one line of the `again` of the talk that was had last, the next one at each press, then silence until the hero rests. `again: 'all'` says that talk once more, every time.
type Words = [en: string, ja: string, zh: string];
interface Talk {
  id: string;
  /** Marks of `deeds.done`: a talk, a door, a thing picked up, a boss that is down. */
  after?: string[];
  /** Not any more once one of these is set. */
  unless?: string[];
  /** Only after a rest since this mark was set: what the lines tell happens while he rests, or was "yesterday". */
  slept?: string;
  /** Once this mark is set only so many of the lines are said: the others would not be true any more. */
  cut?: [mark: string, lines: number];
  /** A thing the hero must carry; `takes` hands one of it over. */
  holds?: string; takes?: boolean;
  /** One of these is handed to the hero after the last line. */
  gives?: string;
  /** How many of it, one if left out. */
  many?: number;
  /** Foes whose words can be read from now on (ids of foes.ts). */
  teaches?: string[];
  lines: Words[];
  again?: Words[] | 'all';
}
interface Person { /** Not here before this mark is set, or all of these. */ from?: string | string[]; /** Gone for good once this mark is set, or one of these. */ until?: string | string[]; /** But not before this has been heard, however late. */ stays?: string; /** Somewhere else from the first mark until the second. */ away?: [string, string]; talks: Talk[] }

const people: Record<string, Person> = {
  // ───────── The Weighing Gate ─────────
  // Sets the bowls, at the first lamp. Speaks of food and numbers only.
  bowls: {
    talks: [
      { id: 'bowls-gate', after: ['bowls-first', 'gate-swallower'],
        lines: [
          ["The doorkeeper's has gone cold again.", '門番のぶん、また冷めた。', '门口那位的，又凉了。'],
          ['Big eater. Two bowls, every meal.', 'よく食べる人でね。いつも二杯。', '胃口大，一顿要两碗。'],
          ['You came from up there. Did you see him?', '上から来たんだろう。見なかったかい。', '你从上面来的，看见他没有？'],
        ],
        again: [['Seven bowls. Same as ever.', '七つだよ。いつもどおり。', '七只。照旧。']] },
      { id: 'bowls-mud', after: ['bowls-first', 'mud-spade'],
        lines: [
          ['Mud on your shoes.', '靴に、泥がついてる。', '鞋上是泥。'],
          ['It is soft down there, I suppose.', '下は、柔らかいんだろうね。', '底下是软的吧。'],
          ['Leave them on. A floor can be swept.', '脱がなくていい。床は、掃けば済む。', '别脱了。地脏了能扫。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-keep', after: ['bowls-first', 'low-bearer'],
        lines: [
          ['Seven bowls. Some have not been touched for days.', '七つ。何日も、手つかずのもあるけどね。', '七只。有几只，好些天没动过了。'],
          ['I do not clear them.', '椀は、下げないよ。', '碗我不收。'],
          ['If I did, it would be me saying he is not coming back.', '下げたら、もう帰らないって、わたしが言ったことになる。', '收了，就是我说他不回来了。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-wood', after: ['bowls-first', 'field-household'],
        lines: [
          ['Plenty of firewood today. Table legs. Bed legs.', '今日は薪が多い。机の脚、寝台の脚。', '今天柴多。桌子腿，床腿。'],
          ['The broth boils fast on it.', '汁が、早く煮える。', '汤开得快。'],
        ],
        again: [['Seven bowls. Same as ever.', '七つだよ。いつもどおり。', '七只。照旧。']] },
      { id: 'bowls-ahead', after: ['bowls-fish', 'ahead-field-first'],
        lines: [
          ['The one who always goes ahead has left the fish.', 'いつも先に行くあの人、魚を残したよ。', '总走在前头的那位，把鱼剩下了。'],
          ['Used to eat it bones and all.', '前は、骨まで食べたのに。', '从前连骨头都嚼了吃。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-fish', after: ['bowls-first'], holds: 'fish', takes: true, gives: 'flask-more',
        lines: [
          ['Fish. That cuts into seven.', '魚か。七つに切れるね。', '鱼。切得出七份。'],
          ['Ribbon off first. Somebody tied that.', '紐を先にほどきな。誰かが結んだんだ。', '彩绳先解下来。有人系的。'],
          ['Keep the ribbon. It will still hold a knot.', '紐は、持っておいき。まだ丈夫だよ。', '绳子你拿去，还结实。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-leek', after: ['bowls-first'], holds: 'leek', takes: true, gives: 'flask-better',
        lines: [
          ['Cliff leek. Cut fine, it goes round seven.', '崖ねぎだね。細かく刻めば、七つに行きわたる。', '崖葱。切细一点，七只碗都有。'],
          ['Here, some salt. The broth has enough.', '塩をあげよう。汁のほうは、足りてるから。', '盐给你一块。汤里够咸了。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-tomato', after: ['bowls-first'], holds: 'tomato', takes: true, gives: 'flask-better',
        lines: [
          ['A tomato. That one is not for cutting. It goes in the middle.', 'トマトだね。これは切らない。真ん中に置く。', '番茄。这个不切，摆在中间。'],
          ['Salt goes with a tomato. Nobody is eating this one, so you have it.', 'トマトには塩なんだけどね。これは食べないから、あんたにあげる。', '番茄该配盐。这个不吃，盐你拿去。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-jam', after: ['bowls-first'], holds: 'jam', takes: true, gives: 'flask-more',
        lines: [
          ['"For when you are back."', '「帰ってきたら」、か。', '“等你回来再开。”'],
          ['Then it stays shut. Put it on the shelf.', 'なら、開けない。棚に置いときな。', '那就不开。放架子上。'],
          ['Take the cord that was round it. A shelf has no use for one.', '巻いてあった紐は、持っておいき。棚に置くなら、いらないから。', '罐子上的绳子你拿去。放着不动，用不着捆。'],
        ],
        again: [['There is broth. Eat.', '汁があるよ。お食べ。', '有汤。吃。']] },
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
      { id: 'bowls-first',
        lines: [['Hands.', '手。', '手。'], ['They can hold a bowl. Sit.', '椀は持てるね。まあ、お掛け。', '还能端碗。坐。']],
        again: [['Seven bowls. Seven, today.', '七つ。今日は、七つ。', '七只。今天七只。'], ['Eat.', 'お食べ。', '吃。']] },
    ],
  },

  // Minds the cupboard, at the side of the hall. Speaks like a receipt.
  keeper: {
    talks: [
      { id: 'keeper-left', after: ['keeper-first', 'gate-swallower'],
        lines: [
          ['Something has been left here for you.', 'お客さまあてのお預かりが、一点ございます。', '有人替您寄了一件。'],
          ['Your tag?', '札は、お持ちですか。', '牌子呢？'],
        ],
        again: [['Without the tag, I cannot hand it over.', '札がなければ、お渡しできません。', '没有牌子，不能给您。']] },
      { id: 'keeper-returned', after: ['keeper-first'], holds: 'slip-returned',
        lines: [
          ['That is not one of our receipts.', 'それは、当方の預かり証ではございません。', '这不是我们的收条。'],
          ['It is a return. We take things in. We never send them back.', '返品票でございます。当方からお返しすることは、ございません。', '这是退回单。我们只收，从来不退。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
      { id: 'keeper-recall', after: ['keeper-first'], holds: 'recall-slip',
        lines: [
          ['A receipt. Not one of ours.', '受取証でございますね。当方のものではございません。', '是收条。不是我们开的。'],
          ['We have never taken all of it from anybody.', 'すべてをお預かりしたことは、一度もございません。', '我们从来没有收过谁的全部。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
      { id: 'keeper-tag', after: ['keeper-first'], holds: 'luggage-tag',
        lines: [
          ['That tag is not yours.', 'その札は、お客さまのものではございません。', '这块牌子不是您的。'],
          ['I dusted that one this morning.', 'そちらのお品は、今朝も拭いておきました。', '那一件，今早刚擦过。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
      { id: 'keeper-shoes', after: ['keeper-left'], holds: 'shoe-tag', takes: true, gives: 'old-shoes',
        lines: [
          ['The tag is in order. Twenty-six pairs.', '札を確かに拝見いたしました。二十六足でございます。', '牌子没有错。一共二十六双。'],
          ['One more was brought every few years, always a little larger.', '何年かおきに一足。少しずつ、大きくなりました。', '每隔几年添一双，一双比一双大。'],
          ['No name was left. The hands smelled of lead.', 'お名前は伺っておりません。手が、鉛のにおいでした。', '寄的人没有留名字。手上有铅味。'],
          ['The last pair has not been worn. Please.', 'いちばん新しい一足は、まだ履かれておりません。どうぞ。', '最后一双还没有人穿过。请。'],
        ],
        again: [['The cupboard is one shelf lighter.', '棚がひとつ、空きました。', '柜子空出来一格。']] },
      { id: 'keeper-first',
        lines: [
          ['Leaving, or collecting?', 'お預けですか。お受け取りですか。', '寄，还是取？'],
          ['You have left nothing here.', 'お客さまからのお預かりは、ございません。', '您没有东西寄在这里。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
    ],
  },

  // Writes letters for others, at the end of the cliff. Says the other's words again, only more exactly. The hero is never heard; one learns from the scribe what was asked.
  scribe: {
    talks: [
      { id: 'scribe-gate', after: ['scribe-first', 'gate-swallower'],
        lines: [
          ['It has gone quiet at the gate.', '門のほうが、静かになりました。', '城门那边，没有声音了。'],
          ['I never got it down for certain. "Too light." Or was it "So light."', 'とうとう聞き取れませんでした。「軽すぎる」か、「軽いなあ」か。', '有一句一直没听准。是“太轻”，还是“真轻啊”。'],
        ] },
      { id: 'scribe-household', after: ['scribe-first', 'field-household'],
        lines: [
          ['Every night they counted, and every night they were one short.', '毎晩数えて、毎晩ひとり足りませんでした。', '他们每天夜里点数，每天都差一个。'],
          ['Last night nobody counted.', 'ゆうべは、誰も数えませんでした。', '昨夜，没有人点数了。'],
        ] },
      { id: 'scribe-straight', after: ['scribe-first', 'pillar-straightener'],
        lines: [
          ['"It is not crooked." I have written it down.', '「曲がってなどいない」。書き取りました。', '“没有歪。”我记下来了。'],
          ['Look. The line slopes.', 'ほら。行が、傾いています。', '您看，这一行是斜的。'],
        ] },
      { id: 'scribe-reports', after: ['scribe-first'], holds: 'needle-reports', teaches: ['caller', 'recarver', 'leaner'],
        lines: [
          ['"Look again." "Look again." "Good." Nobody asks what was seen.', '「見なおせ」「見なおせ」「よし」。何が見えたのか、誰も訊きません。', '“再看。”“再看。”“好。”没有人问看见了什么。'],
          ['On the stairs they pass on, "As before."', '階段では「変わりなし」と言い送っています。', '楼梯上一声声传的是，“照旧。”'],
          ['On the wall, "Nought is here." At the props, "A little more."', '壁では「ここが零」。支えのところでは「もう少し」。', '墙上是，“这里才是。”撑子下面是，“再一点。”'],
        ] },
      { id: 'scribe-list', after: ['scribe-first'], holds: 'list-monday', teaches: ['shutin'],
        lines: [
          ['"He asked where the chair was." There is no answer written down.', '「椅子はどこかと訊いたため」。答えは、書いてありません。', '“他问椅子去哪了。”没有写怎么答的。'],
          ['Inside the wardrobes, it is, "Come in."', '戸棚の中の人は、「どうぞ、中へ」と。', '柜子里的那些人说的是，“请进。”'],
        ] },
      { id: 'scribe-letter', after: ['scribe-first'], holds: 'letter-up', teaches: ['catcher', 'rummager'],
        lines: [
          ['"Do not think of me too much." You mean, "Think of me."', '「あまり思い出さないこと」。「思い出して」、ですね。', '“不要太想我。”是想说，“想我。”'],
          ['Those with their arms out say, "I\'ve got you."', '腕を広げている人は、「ほら、おいで」。', '张着手臂的那些说，“有我呢。”'],
          ['Those who dig say, "Not this one."', '掘り返している人は、「これじゃない」。', '翻东西的那些说，“不是这个。”'],
        ] },
      { id: 'scribe-hook', after: ['scribe-first'], holds: 'weigher-rules', teaches: ['hookarm'],
        lines: [
          ['"Do not ask what it is." So they had one thing left to say.', '「それが何かを、訊かぬこと」。言えることは、ひとつしか残りません。', '“不许问称的是什么。”那就只剩一句可说了。'],
          ['"Next."', '「つぎのかた」。', '“下一位。”'],
        ] },
      { id: 'scribe-lead', after: ['scribe-first'], holds: 'bearer-terms', teaches: ['leadback'],
        lines: [
          ['"Carry for others." They put it differently.', '「代わり背負い」。本人たちは、そうは言いません。', '“代人背负。”他们自己不这么说。'],
          ['They say, "Put it on me."', '「おれにつけて」と言うんです。', '他们说，“算我的。”'],
        ] },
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
      { id: 'scribe-copyist', after: ['scribe-first'], holds: 'last-report', teaches: ['copyist'],
        lines: [
          ['It writes, "As before."', '「変わりなし」と書いています。', '它写的是，“照旧。”'],
          ['Twice it very nearly wrote something else.', '二度、べつのことを書きかけています。', '有两回，它差一点写了别的。'],
          ['One of them writes an address. I posted it. Nobody has come for it.', 'ひとりは、宛先を書いています。出しておきました。受け取りは、まだ。', '有一只写的是地址。我替它寄了，没有人来取。'],
        ] },
      { id: 'scribe-farewell', after: ['scribe-first'], holds: 'farewell', teaches: ['unsettled', 'planted'],
        lines: [
          ['The thin ones say, "Let me lie down."', '薄いほうは、「少し、寝かせて」。', '薄的那些说，“让我躺一会儿。”'],
          ['The others say, "Deeper."', 'もう一方は、「もう少し、深く」。', '另一种说，“再深一点。”'],
          ['One may leave them be, I think.', 'そっとしておいて、いいと思います。', '我想，可以不去打扰。'],
        ] },
      { id: 'scribe-chain', after: ['scribe-first'], holds: 'night-notes', teaches: ['listener', 'linked', 'scraper'],
        lines: [
          ['The one with its ear to the iron says, "Not so loud."', '鉄に耳をあてた者は、「もう少し、静かに」。', '耳朵贴着铁的说，“小声点。”'],
          ['Those who hold hands ask, "Can you reach?"', '手をつないだ者たちは、「届く？」と。', '手拉着手的那些问，“够得着吗？”'],
          ['The one who scrapes says, "Thicker again."', '削る者は、「また、厚くなった」。', '刮个不停的说，“又厚了。”'],
          ['All of them seem to be speaking to somebody upstairs.', 'みな、上の階の誰かに言っているようです。', '听着，都像在对楼上说话。'],
        ] },
      { id: 'scribe-names', after: ['scribe-first'], holds: 'own-line', teaches: ['gatherer'],
        lines: [
          ['A page of names. The last one is his own.', '名前ばかりの紙です。最後のひとつは、本人の。', '一整页名字。最后一个是他自己。'],
          ['What he says is, "Hold on."', 'あの者が言うのは、「つかまって」。', '他说的是，“抓紧。”'],
          ['To whom, it does not say.', '誰に、とは書いてありません。', '对谁说的，没有写。'],
        ] },
      { id: 'scribe-rules', after: ['scribe-first'], holds: 'house-rules', teaches: ['inverted', 'sweeper', 'knotter'],
        lines: [
          ['The one with the board says, "Good morning." Nothing else.', '板を押す者は、「おはようございます」。それだけです。', '拿推板的说，“早上好。”没有别的。'],
          ['On the ceiling it is, "Don\'t look down."', '天井では、「下を、見ないで」。', '天花板上是，“别往下看。”'],
          ['The one with the ropes says, "You won\'t get lost."', '綱の者は、「もう、なくさない」。', '打结的说，“不会丢了。”'],
          ['Polite, all of them.', 'みな、礼儀正しい人たちです。', '都很有礼貌。'],
        ] },
      { id: 'scribe-neighbours', after: ['scribe-first'], holds: 'neighbours', teaches: ['weigher', 'underfloor', 'hungout'],
        lines: [
          ['"We are so glad for them." You mean, "When is it our turn?"', '「ほんとうに、おめでたい」。「うちの番は、いつ」、ですね。', '“真替他们高兴。”是想说，“什么时候轮到我家。”'],
          ['The one who goes from door to door only says, "Heavier than before."', '戸ごとに回る者は、「きのうより、重い」。', '挨家称的那些说，“比昨天重。”'],
          ['Under the floor it is, "It\'s mine." On the line, "Peg me tighter."', '床下では「わたしのだ」。綱の上では「きつく留めて」。', '地板下是，“是我的。”绳上是，“夹紧一点。”'],
        ] },
      { id: 'scribe-seventeen', after: ['scribe-first'], holds: 'seventeen', teaches: ['ladler', 'miscast', 'trimmer', 'striker'],
        lines: [
          ['"Keep it." You mean, "I cannot do it again."', '「とっておけ」。「もう、できない」、ですね。', '“留着吧。”是想说，“我下不了手了。”'],
          ['At the pool they say, "Once more." And at the bench, "Too much."', '池のそばでは「もう一度」。台のほうでは「はみだしてる」。', '池子边上是，“再来一遍。”台子那边是，“多了。”'],
          ['And what was melted down says, "Not forgotten."', '溶かされたものは、「まだ、覚えてる」と。', '化掉的那些说，“还记得。”'],
          ['The two with hammers only say, "Your turn."', '槌の二人は、「つぎ、そっち」。それだけです。', '拿锤的两个只说，“该你了。”'],
        ] },
      { id: 'scribe-first', cut: ['gate-swallower', 2], teaches: ['tethered', 'swallower', 'household', 'straightener'],
        lines: [
          ['"Is anyone here." You mean, "Is anyone still here."', '「誰かいますか」。「まだ、誰かいますか」、ですね。', '“这里有人吗。”您是想说，“这里还有人吗。”'],
          ['Yes.', 'います。', '有的。'],
          ['Listen, outside. That is no howl.', '外を聞いてください。あれは、吠えているのではありません。', '您听外面。那不是在吼。'],
          ['It is three words. The same three, over and over.', 'ひとことです。同じひとことを、くり返しています。', '是三个字。一遍一遍，就这三个字。'],
        ],
        again: [['If you find it written down, bring it to me.', '書いたものがあれば、見せてください。', '有写着字的，拿来我看看。']] },
    ],
  },

  // Always one step ahead, sits before the city gate. Wakes again like the hero, and loses something each time without knowing it: that is why the same words come back each time.
  ahead: {
    until: 'gate-swallower',
    talks: [
      { id: 'ahead-first',
        lines: [
          ['First time? Keep to the left in there.', 'はじめてですか。中では、左へ。', '头一回来？进去以后靠左。'],
          ['On the left it hurts, but not for as long.', '左なら、痛いのが短くてすみます。', '左边疼得短一点。'],
          ['If it gets too much, back away towards the pit.', 'つらくなったら、穴のほうへ下がるといいですよ。', '撑不住了，就往坑那边退。'],
        ],
        again: 'all' },
    ],
  },

  // ───────── The Dropfields ─────────
  // Has been everywhere. Numbers always right, sides always the wrong way round: they are remembered as seen from above. Sits on one of the chairs.
  boaster: {
    talks: [
      { id: 'boaster-recall', after: ['boaster-first'], holds: 'recall-slip',
        lines: [
          ['Let me see. "Received: all of it." What a dreadful hand.', '見せてみな。「受領。すべて」。ひどい字だ。', '我看看。“收到：全部。”这字真难看。'],
          ['That calls for a story. A white house. A chair by the window.', 'ひとつ話してやろう。白い家だ。窓ぎわに、椅子がある。', '给你讲一个。白房子，窗边放着一把椅子。'],
          ['Second door on the right. The key is on top of the frame.', '右の、二つ目の扉。鍵は、戸枠の上だ。', '右边第二扇门。钥匙在门框上头。'],
          ['I\'ve never been there, mind.', '行ったことは、ないけどな。', '那地方我可没去过。'],
        ],
        again: [['Now the fourth on the left, that is worth a look.', '見るなら、左の四つ目だな。', '要看就看左边第四扇。']] },
      { id: 'boaster-household', after: ['boaster-first', 'field-household'],
        lines: [
          ['You saw that table? I\'ve sat at it.', 'あの食卓を見たのか。おれは着いたことがある。', '那张桌子，你看见了？我坐过。'],
          ['All right. I\'ve seen it laid.', 'まあ、その、支度してあるのを見た。', '行吧，我见过它摆好的样子。'],
        ] },
      { id: 'boaster-tower', after: ['boaster-first', 'pillar-straightener'],
        lines: [
          ['The Pillar? Been to the top. Straight as a rule.', '秤柱か。てっぺんまで行った。まっすぐだったね。', '秤柱？我上过顶。笔直。'],
          ['From inside, I mean.', 'その、中から見ればな。', '我是说，从里面看。'],
        ] },
      { id: 'boaster-measurer', after: ['boaster-first', 'measurer-field-first'],
        lines: [
          ['The one with the rope asked me the way. Left, I said.', '縄の人に道を訊かれた。左だ、と言ってやった。', '拉绳子的那位来问路。我说，往左。'],
          ['Went right. No manners.', '右へ行ったよ。失礼な話だ。', '人家往右走了。真没礼貌。'],
        ],
        again: [['Got there, too.', 'しかも、着いたんだとさ。', '还走到了。']] },
      { id: 'boaster-marks', after: ['boaster-first', 'field-gable'],
        lines: [
          ['That house with the pencil marks? Went by it again today.', '背丈のしるしがある家か。今日も前を通ったよ。', '画着身高的那一家？今天又路过了。'],
          ['No taste, those people. Who keeps a table with five legs?', '趣味が悪いね。脚が五本の机なんて、誰が置く。', '品味不行。谁家会留一张五条腿的桌子。'],
          ['The fifth one is for kicking.', '五本目は、蹴るためにあるんだ。', '第五条是拿来踢的。'],
        ],
        again: [['How do I know? Everybody knows.', 'なぜ知ってるって。みんな知ってるさ。', '我怎么知道？谁都知道。']] },
      { id: 'boaster-street', after: ['boaster-first', 'measurer-street-first'],
        lines: [
          ['Morning Scale Street? I have a house there. Ten steps down.', '朝秤通り？　家があるよ。十段下がってる。', '早秤街？我有间屋子。低下去十级。'],
          ['All right. I\'ve swept a floor there.', 'まあ、その、床を掃いたことがある。', '行吧，我去帮人扫过地。'],
        ] },
      { id: 'boaster-first',
        lines: [
          ['Nine clocks, a table with five legs, a door you can walk round. Seen them all.', '時計が九つ、脚が五本の机、裏へ回れる扉。ぜんぶ見たね。', '九座钟，五条腿的桌子，绕得过去的门。我都见过。'],
          ['Nineteen keys, under the third bed on the left.', '鍵が十九本。左から三つ目の寝台の下だ。', '十九把钥匙，在左边第三张床底下。'],
        ],
        again: [['Third on the left. I was standing right there.', '左から三つ目。そこに立って見たんだ。', '左边第三张。我就站在那儿看的。']] },
    ],
  },

  // One step ahead, at the notched board. Says the words of the gate again, for a place already lived in.
  'ahead-field': {
    until: 'field-household',
    talks: [
      { id: 'ahead-field-notches', after: ['ahead-field-first'], holds: 'notch-board',
        lines: [
          ['Did you cut these? Neatly done.', 'これは、あなたが刻んだのですか。きれいなものです。', '这些是您刻的？真整齐。'],
          ['One begins again when one has lost count.', '数を忘れると、また一からですね。', '数忘了，就只好从头来。'],
          ['I have a knife just like it.', '同じ小刀を、わたしも持っています。', '这样的刀，我也有一把。'],
        ],
        again: 'all' },
      { id: 'ahead-field-first',
        lines: [
          ['First time? Mine too. I have never been here.', 'はじめてですか。わたしもです。ここは、来たことがなくて。', '头一回来？我也是。这里我没来过。'],
          ['Mind the fourth plank. It gives.', '四枚目の板に気をつけて。抜けます。', '当心第四块板，会塌。'],
          ['Somebody has been counting here. Poor soul.', '誰か、ここで数えていたようです。気の毒に。', '有人在这里数过数。怪可怜的。'],
        ],
        again: 'all' },
    ],
  },

  // (273 and 193 paces are true: 205 and 145 metres at 0.75.) Stands at the foot of the heap, between the houses and the way up, where the rope's end meets its beginning.
  // Measures the roads. Numbers and directions, no other words. Her rope lies all round the heap.
  'measurer-field': {
    until: 'field-household',
    talks: [
      { id: 'measurer-field-left', after: ['measurer-field-first', 'boaster-first'],
        lines: [
          ['The one on the chair says left. So I go right.', '椅子の人は左と言う。だから右へ行く。', '椅子上那位说往左，我就往右。'],
          ['Thirty times. Never once wrong.', '三十回。外れたことがない。', '三十次，一次没错过。'],
        ],
        again: [['Two hundred and seventy-three.', '二百七十三。', '两百七十三。']] },
      { id: 'measurer-field-gable', after: ['measurer-field-first', 'field-gable'],
        lines: [
          ['A wall fell on my rope.', '縄の上に、壁が倒れた。', '有面墙倒在我绳子上。'],
          ['Straight across, one hundred and ninety-three. That closes too.', '突っ切れば、百九十三歩。それも閉じた。', '从墙上穿过去，一百九十三步。也合上了。'],
          ['Two ways, and both come out. I must be tired.', '二通りとも合う。疲れているらしい。', '两条路都对得上。我大概是累了。'],
        ],
        again: [['One hundred and ninety-three.', '百九十三。', '一百九十三。']] },
      { id: 'measurer-field-first',
        lines: [
          ['Two hundred and seventy-three paces round. Back at the first one.', 'ひと回り、二百七十三歩。はじめの一歩に戻った。', '绕一圈，两百七十三步。回到第一步。'],
          ['It has never closed before.', '閉じたのは、はじめてだ。', '以前从来没有合上过。'],
          ['So one of the paces is wrong. I am going round again.', 'なら、どこかの一歩が違う。もう一度回る。', '那就是有一步量错了。我再走一遍。'],
        ],
        again: [
          ['Two hundred and seventy-three.', '二百七十三。', '两百七十三。'],
          ['In the city I am always eleven over.', '都では、いつも十一歩あまる。', '在城里，每次都多出十一步。'],
        ] },
    ],
  },

  // ───────── The Pillar, halfway up ─────────
  // The measurer again, met here first: at the lamp, her rope lies from the worn hollow in the floor to the tip of the needle.
  measurer: {
    // Until he has met her on the street: the door between is open in old saves already.
    until: 'measurer-street-first', away: ['pillar-westgate', 'field-household'],
    talks: [
      { id: 'measurer-back', after: ['measurer-first', 'measurer-field-first', 'field-household'],
        lines: [
          ['Out there it closes. In here, one pace too many.', '外では閉じた。中では、一歩あまる。', '外面合得上。里面多一步。'],
          ['Same rope. Same feet.', '縄は同じ。足も同じ。', '绳子一样。脚也一样。'],
        ],
        again: [['One pace.', '一歩。', '一步。']] },
      { id: 'measurer-plumb', after: ['measurer-first', 'pillar-plumb'],
        lines: [
          ['The rope is dry.', '縄は、乾いている。', '绳子是干的。'],
          ['The lead hangs over the hollow. The needle does not.', '錘は、くぼみの真上。針は、違う。', '铅坠正对着窝。针没有。'],
          ['Then the tower has taken a pace. Towers do not walk.', 'なら、塔が一歩動いた。塔は歩かない。', '那就是塔走了一步。塔不会走路。'],
        ],
        again: [['One pace.', '一歩。', '一步。']] },
      { id: 'measurer-first',
        lines: [
          ['Hollow to needle, one pace.', 'くぼみから針まで、一歩。', '从窝到针，一步。'],
          ['The plan says none.', '図面では、零歩。', '图纸上是零步。'],
          ['The rope is damp. I will dry it and measure again.', '縄が湿っている。乾かして、測りなおす。', '绳子受潮了。晾干再量。'],
        ],
        again: [['One pace.', '一歩。', '一步。'], ['Still one.', 'まだ、一歩。', '还是一步。']] },
    ],
  },

  // ───────── Morning Scale Street ─────────
  // Grinds, and forges nothing new. Speaks to the blade, in halves of sentences. The hands shake; that is seen, not said.
  grinder: {
    talks: [
      { id: 'grinder-gift', after: ['grinder-first', 'up-4'], gives: 'rivet', many: 2,
        lines: [
          ['Ground four times over. I haven\'t seen many.', '四度、研いである。そう何本も、お目にかかれないよ。', '四遍。磨到这么多遍的，我没见过几把。'],
          ['Two studs. I got them for my filings.', '鋲が二つ。貯めた粉と、換えてきた。', '两颗铜钉。拿攒的铁末换来的。'],
          ['The filings came off blades. Let it go back to one.', '刃から落ちた粉だ。刃に返すよ。', '铁末是刀上磨下来的，还给刀。'],
          ['My doorstep has gone up two steps. I\'ll have to jump.', '敷居が、二段も上がった。跳ばなきゃ出られない。', '门槛高了两级。出门得跳了。'],
        ],
        again: [['Don\'t stand there. Grind.', '突っ立ってないで。研ぎな。', '别站着。磨。']] },
      { id: 'grinder-chain', after: ['grinder-first', 'pair-first'], unless: ['chain-cut', 'chain-pulled'],
        lines: [
          ['A chain. You want it cut?', '鎖か。切りたいのかい。', '链子。你要断开？'],
          ['Did they both say so?', '二人とも、そう言ったのかい。', '他们两个都开口了？'],
          ['I\'m asking a third time. Then I grind.', '訊くのは、これで三度目だよ。そしたら研ぐ。', '我问第三遍。问完就磨。'],
          ['One stroke will do it now. Point to the wall.', 'これなら、一太刀だ。切っ先は、壁へ。', '现在一下就断。刀尖朝墙。'],
        ],
        again: [['I did not ask why.', 'わけは、訊かなかったよ。', '为什么，我没问。']] },
      { id: 'grinder-three', after: ['grinder-first', 'up-3'], unless: ['up-4'],
        lines: [
          ['Three times over. Good.', '三度目だね。よし。', '第三遍了。行。'],
          ['I mean the stone. Not you.', '砥石のことだよ。あんたじゃない。', '我说石头，没说你。'],
          ['The rest you do yourself. I\'ll stand here and scold.', 'あとは自分でやりな。横で叱ってやる。', '剩下的你自己来。我在边上骂。'],
        ],
        again: [['Crooked.', '曲がってる。', '歪了。'], ['Again.', 'もう一度。', '重来。']] },
      { id: 'grinder-shop', after: ['grinder-first', 'shop-b-3'], slept: 'shop-b-3',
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
        again: [['I don\'t praise. None I praised came back.', 'ほめないよ。ほめた刃は、どれも帰ってこなかった。', '别想我夸。我夸过的刀，都没回来。']] },
    ],
  },

  // The measurer, on the street: the rope goes once round it. Numbers and directions.
  'measurer-street': {
    away: ['pillar-westgate', 'field-household'],
    talks: [
      // Oldest first: her sums go eleven, seven, one, and must not jump back.
      { id: 'measurer-street-first',
        lines: [
          ['Once round the street. Eleven paces over.', '通りをひと回り。十一歩あまる。', '绕街一圈，多出十一步。'],
          ['Every corner measured twice.', '曲がり角は、どれも二度測った。', '每个拐弯都量过两遍。'],
          ['It is not the corners.', '角のせいではない。', '不是拐弯的错。'],
        ],
        again: [['Eleven.', '十一歩。', '十一步。']] },
      { id: 'measurer-street-tower', after: ['measurer-street-first', 'measurer-first'], unless: ['low-bearer'],
        lines: [
          ['One pace over, in the tower. Eleven, on the street.', '塔の中で、一歩。通りで、十一歩。', '塔里多一步。街上多十一步。'],
          ['The farther out, the more of them.', '外へ行くほど、多くあまる。', '越往外，多得越多。'],
          ['There is no such rule. I have looked.', 'そんな決まりはない。調べた。', '没有这种规矩。我查过。'],
        ],
        again: [['Eleven.', '十一歩。', '十一步。']] },
      { id: 'measurer-street-shop', after: ['measurer-street-first', 'shop-a-3'], unless: ['low-bearer'], slept: 'shop-a-3',
        lines: [
          ['That window was three steps down yesterday. Today, three steps up.', 'あの窓は、きのう三段低かった。今日は、三段高い。', '那扇窗，昨天低三级。今天高三级。'],
          ['By the stair, six steps. By the road, none.', '段で数えれば、六段。歩けば、零歩。', '数台阶，六级。走路，零步。'],
          ['I have written none.', '零、と書いた。', '我记的是零。'],
        ],
        again: [['Eleven, all the same.', 'それでも、十一歩。', '还是十一步。']] },
      { id: 'measurer-street-low', after: ['measurer-street-first', 'low-bearer'], unless: ['high-gatherer'], slept: 'measurer-street-first',
        lines: [
          ['Seven paces over. Yesterday it was eleven.', '七歩あまる。きのうは、十一歩だった。', '多出七步。昨天是十一步。'],
          ['Same rope.', '縄は同じ。', '绳子没有换过。'],
          ['The street is shorter. No door is missing.', '通りが縮んだ。戸は、ひとつも減っていない。', '街短了。门一扇也没少。'],
        ],
        again: [['Seven.', '七歩。', '七步。']] },
      { id: 'measurer-street-high', after: ['measurer-street-first', 'high-gatherer'], slept: 'measurer-street-first',
        lines: [
          ['One pace over. That is all.', '一歩あまる。それだけ。', '多出一步。没有别的了。'],
          ['Nine times round, looking for it.', 'それを探して、九回まわった。', '为了找它，绕了九圈。'],
          ['It is not on this street.', 'この通りには、ない。', '不在这条街上。'],
        ],
        again: [['One.', '一歩。', '一步。']] },
    ],
  },

  // ───────── The Cold Foundry ─────────
  // One step ahead, once more for the first time. Sits at the end of the broken pier, where the grooves stop, and looks at the empty place.
  'ahead-foundry': {
    // He goes to the beam once the way there is open and he has seen the ship. Until then he sits here, and nothing says so.
    until: 'beam-out', stays: 'ahead-foundry-ship', away: ['gate-swallower', 'field-household'],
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
          ['First time? It looks like milk. It is cold.', 'はじめてですか。牛乳みたいに見えて、冷たいんですよ。', '头一回来？看着像牛奶，是凉的。'],
          ['I fell in once. That is, I was told so.', '一度、落ちました。いえ、そう聞きました。', '我掉进去过一次。我是说，听人讲的。'],
          ['Roll, and it comes off. Three times should do.', '転がれば、はがれます。三度もやれば。', '打个滚就掉了。滚三次，差不多。'],
        ],
        again: 'all' },
      { id: 'ahead-foundry-first',
        lines: [
          ['First time? I believe there used to be a ship here.', 'はじめてですか。ここには、船があったような気がします。', '头一回来？从前这里好像有条船。'],
          ['I thought I would wait a little.', '少し、待ってみようかと。', '我想着，等一等看。'],
          ['Mind your step. There was no rail last time either.', '足もとに気をつけて。前に来たときも、手すりはありませんでした。', '当心脚下。上回来，这里也没有栏杆。'],
          ['The lead does not go this way. They carry it in by the low door.', '鉛は、こちらへは来ません。壁の低い戸口から、運びこむんです。', '铅不走这边。都从墙上那个矮门背进去。'],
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
          ['That tag is not mine. It says shoes.', 'その札は、わたしのじゃありません。靴、と書いてあります。', '那块牌子不是我的。写的是鞋。'],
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

  // ───────── The Chain ─────────
  // Two on one chain, at the gap in the last link: the light one floats above, the heavy one hangs below. One figure, one talk; the lines go by turns, and the light one begins (`again` too).
  // Neither knows which of them is the prisoner. The hero cuts the chain, or stands heavy on the iron until it slips and both are back on the floor, or walks past.
  pair: {
    until: ['chain-cut', 'chain-pulled'],
    talks: [
      { id: 'pair-paper', after: ['pair-first'], holds: 'escort-order',
        lines: [
          ['Is that the order? Whose name is on it?', 'それ、あの書状か。名前は、どっちだ。', '是那张文书？上面写的谁？'],
          ['There is a hole where the name was.', '名前のとこ、穴があいてる。', '写名字的地方是个洞。'],
          ['Then it will be me.', 'じゃあ、おれだな。', '那就是我。'],
          ['No. Me.', 'いや、おれだ。', '不，是我。'],
        ],
        again: [['Call it an even day.', '今日は、偶数の日ってことにしよう。', '今天就算双日吧。'], ['Fine.', 'いいよ。', '行。']] },
      { id: 'pair-first',
        lines: [
          ['We agreed. Odd days he is the prisoner. Even days, I am.', '決めたんだ。奇数の日はあいつが囚人、偶数の日はおれ。', '说好的，单日他是犯人，双日我是。'],
          ['And what is the date today?', 'で、今日は何日だ。', '那今天几号？'],
          ['That\'s what we\'re quarrelling about.', 'だから、もめてる。', '所以才吵。'],
        ],
        again: [['I\'ve got you.', 'つかまえてるからな。', '我拉着你呢。'], ['No. I\'ve got you.', 'いや、つかまえてるのは、こっちだ。', '是我拉着你。']] },
    ],
  },
  // The same two, back on the floor, up and down Morning Scale Street.
  'pair-street': {
    from: 'chain-pulled',
    talks: [
      { id: 'pair-street-first',
        lines: [
          ['You walk too fast.', '速いよ。', '你走太快。'],
          ['You walk too slowly.', 'そっちが、遅いんだ。', '是你走太慢。'],
          ['What is the date today?', '今日は、何日だ。', '今天几号？'],
          ['Odd, I believe.', '奇数、だったかな。', '好像是单日。'],
        ],
        again: [['Then it is your turn.', 'じゃあ、おまえの番だ。', '那该你了。'], ['I know.', 'わかってる。', '知道。']] },
    ],
  },

  // ───────── The Beam ─────────
  // One step ahead, for the last time: beside the empty pan, his case at his feet. Only if his ship was seen (docs/PEOPLE.md 14). What comes after this is in `ends`.
  'ahead-beam': {
    from: ['ahead-foundry-ship', 'beam-shadow'],
    talks: [
      { id: 'ahead-beam-first',
        lines: [
          ['My turn, I think. I have practised this one.', 'わたしの番ですね。これは、練習しました。', '该我了吧。这个我练过。'],
        ],
        again: 'all' },
    ],
  },
};

/** What each foe says, over and over, while it was alive and since. Shown half a second before the blow `before`, once it has been taught. */
const cries: Record<string, { before: string | string[]; text: Words }> = {
  tethered: { before: 'stonefall', text: ["Don't let go.", 'はなさないで。', '别松手。'] },
  leadback: { before: 'haul', text: ['Put it on me.', 'おれにつけて。', '算我的。'] },
  hookarm: { before: 'cast', text: ['Next.', 'つぎのかた。', '下一位。'] },
  swallower: { before: 'gulp', text: ['Too light. Go back.', '軽すぎる。帰れ。', '太轻。回去。'] },
  shutin: { before: 'gulp', text: ['Come in.', 'どうぞ、中へ。', '请进。'] },
  catcher: { before: 'catch', text: ["I've got you.", 'ほら、おいで。', '有我呢。'] },
  rummager: { before: 'throw3', text: ['Not this one.', 'これじゃない。', '不是这个。'] },
  household: { before: 'grab', text: ['Is everyone here?', 'みんな、いる？', '都在吗？'] },
  leaner: { before: 'lean', text: ['A little more.', 'もう少し。', '再一点。'] },
  recarver: { before: 'chisel', text: ['Nought is here.', 'ここが零。', '这里才是。'] },
  caller: { before: 'call', text: ['As before.', '変わりなし。', '照旧。'] },
  straightener: { before: 'rule', text: ['It is not crooked.', '曲がってなどいない。', '没有歪。'] },
  weigher: { before: 'dip', text: ['Heavier than before.', 'きのうより、重い。', '比昨天重。'] },
  underfloor: { before: 'clutch', text: ["It's mine.", 'わたしのだ。', '是我的。'] },
  hungout: { before: 'drop', text: ['Peg me tighter.', 'きつく留めて。', '夹紧一点。'] },
  ladler: { before: 'fill', text: ['Once more.', 'もう一度。', '再来一遍。'] },
  miscast: { before: 'lash', text: ['Not forgotten.', 'まだ、覚えてる。', '还记得。'] },
  trimmer: { before: 'clip', text: ['Too much.', 'はみだしてる。', '多了。'] },
  striker: { before: 'first', text: ['Your turn.', 'つぎ、そっち。', '该你了。'] },
  paving: { before: 'tremble', text: ['Step here.', 'こっちを踏んで。', '踩这边。'] },
  turntaker: { before: 'kneel', text: ['My turn now.', 'こんどは、わたし。', '换我了。'] },
  sunk: { before: 'reach', text: ['Pull me up.', '引きあげて。', '拉我一把。'] },
  allbearer: { before: ['offer', 'empty'], text: ['Give it to me.', 'こちらへ。', '给我吧。'] },
  // Areas eight to ten: `before` is filled in when their blows are there.
  inverted: { before: 'drop', text: ["Don't look down.", '下を、見ないで。', '别往下看。'] },
  sweeper: { before: 'bow', text: ['Good morning.', 'おはようございます。', '早上好。'] },
  knotter: { before: 'noose', text: ["You won't get lost.", 'もう、なくさない。', '不会丢了。'] },
  gatherer: { before: 'noose', text: ['Hold on.', 'つかまって。', '抓紧。'] },
  listener: { before: '', text: ['Not so loud.', 'もう少し、静かに。', '小声点。'] },
  linked: { before: '', text: ['Can you reach?', '届く？', '够得着吗？'] },
  scraper: { before: '', text: ['Thicker again.', 'また、厚くなった。', '又厚了。'] },
  unsettled: { before: '', text: ['Let me lie down.', '少し、寝かせて。', '让我躺一会儿。'] },
  planted: { before: '', text: ['Deeper.', 'もう少し、深く。', '再深一点。'] },
  copyist: { before: '', text: ['As before.', '変わりなし。', '照旧。'] },
};

/** Behind the windows of Morning Scale Street; overhead in the High Pan, through the ceiling (`morning`, `chair`, `forgot`, each in one place only); and `address`, what the one copyist writes who never strikes. Nobody is ever seen. One line after the other, over the window, from some way off; whoever comes nearer hears nothing any more (street.ts). */
const voices: Record<string, Words[]> = {
  coat: [['"Not that coat. One hears you walk in it."', '「その服はよしな。歩くと音がする」', '“别穿那件。走路有声音。”'], ['"It is the only warm one."', '「あったかいのは、これだけなんだ」', '“就这一件暖和。”']],
  same: [['"How much, yesterday?"', '「きのうは、いくつだった」', '“昨天称了多少？”'], ['"The same as the day before."', '「おとといと同じ」', '“和前天一样。”'], ['"Good."', '「よし」', '“好。”']],
  steps: [['"Next door has another step."', '「隣、また一段ふえたよ」', '“隔壁又添了一级。”'], ['"Do not stare."', '「じろじろ見るんじゃない」', '“别盯着看。”']],
  sum: [['"Three hundred and six. Three hundred and seven."', '「三百六。三百七」', '“三百零六。三百零七。”'], ['"Supper."', '「ごはんだよ」', '“吃饭了。”'], ['"One. Two."', '「一。二」', '“一。二。”']],
  paint: [['"When we have enough, what colour for the door?"', '「足りたら、戸は何色にする」', '“攒够了，门漆什么颜色？”'], ['"The same as everybody."', '「みんなと同じでいい」', '“和大家一样。”']],
  horn: [['"There goes the horn again."', '「また、ラッパが言ってる」', '“喇叭又在说了。”'], ['"Somebody will go."', '「誰かが行くさ」', '“总有人去的。”']],
  lighter: [['"We are all a little lighter today."', '「今日は、みんな少し軽いね」', '“今天，大家都轻了一点。”'], ['"Who took it?"', '「誰が、取ったんだ」', '“谁拿走的？”']],
  morning: [['"Good morning."', '「おはようございます」', '“早上好。”'], ['"Good morning. Light again today."', '「おはようございます。今日も、軽いですね」', '“早上好。今天也很轻。”']],
  chair: [['"Was there not a chair here?"', '「ここに、椅子がありませんでしたか」', '“这里原来是不是有把椅子？”'], ['"Kindly do not ask twice."', '「二度は、お尋ねにならないで」', '“请不要问第二遍。”']],
  forgot: [['"Good morning."', '「おはようございます」', '“早上好。”'], ['"Now what was I going to say."', '「いま、何を言おうとしたのでしょう」', '“刚才我要说什么来着。”']],
  address: [['"Morning Scale Street, seventh window. Leave the light on."', '「朝秤通り、七つ目の窓。灯りは、つけておく」', '“早秤街，第七扇窗。灯留着。”']],
};
/** Windows that are dark until this mark is set. */
const later: Record<string, string> = { lighter: 'low-bearer' };

/** The last words. `ask`: he stands on the scale and asks, and only here the hero answers; both answers lead to the same end. The rest is said by the one who sets the bowls, at her table, one line in each end. */
const ends: Record<string, Words> = {
  ask: ['This time, did the needle move?', '今度は、針、動きましたか。', '这回，指针歪了没有？'],
  no: ['No.', 'いいえ。', '没有。'],
  noThen: ['Good. Keep left on your way back.', 'よかった。帰りは、左寄りで。', '那就好。回去靠左走。'],
  little: ['A little.', '少しだけ。', '歪了一点。'],
  littleThen: ['I see. I can still stand on it.', 'そうですか。でも、立っていられます。', '是吗。那也站得住。'],
  given: ['I can clear the bowls now.', '椀、もう下げていいね。', '碗，可以收了。'],
  cut: ['Sit. There will be some tomorrow, too.', '座って。明日もあるよ。', '坐吧。明天也有。'],
  stood: ['His can cool a little first.', 'あの人のは、少し冷ましておくよ。', '他那碗，先凉一凉。'],
};

export default { people, cries, voices, later, ends };
