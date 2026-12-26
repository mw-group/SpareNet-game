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
interface Person { /** Gone for good once this mark is set. */ until?: string; /** Somewhere else from the first mark until the second. */ away?: [string, string]; talks: Talk[] }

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
      { id: 'bowls-fish', after: ['bowls-first'], holds: 'fish', takes: true,
        lines: [
          ['Fish. That cuts into seven.', '魚か。七つに切れるね。', '鱼。切得出七份。'],
          ['Ribbon off first. Somebody tied that.', '紐を先にほどきな。誰かが結んだんだ。', '彩绳先解下来。有人系的。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-leek', after: ['bowls-first'], holds: 'leek', takes: true,
        lines: [['Cliff leek. Cut fine, it goes round seven.', '崖ねぎだね。細かく刻めば、七つに行きわたる。', '崖葱。切细一点，七只碗都有。']],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-tomato', after: ['bowls-first'], holds: 'tomato', takes: true,
        lines: [['A tomato. That one is not for cutting. It goes in the middle.', 'トマトだね。これは切らない。真ん中に置く。', '番茄。这个不切，摆在中间。']],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-jam', after: ['bowls-first'], holds: 'jam', takes: true,
        lines: [
          ['"For when you are back."', '「帰ってきたら」、か。', '“等你回来再开。”'],
          ['Then it stays shut. Put it on the shelf.', 'なら、開けない。棚に置いときな。', '那就不开。放架子上。'],
        ],
        again: [['There is broth. Eat.', '汁があるよ。お食べ。', '有汤。吃。']] },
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
          ['It is a return. We take things in. We never send them back.', '返品票でございます。当方は、お返しはいたしません。', '这是退回单。我们只收，从来不退。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
      { id: 'keeper-tag', after: ['keeper-first'], holds: 'luggage-tag',
        lines: [
          ['That tag is not yours.', 'その札は、お客さまのものではございません。', '这块牌子不是您的。'],
          ['I dusted that one this morning.', 'そちらのお品は、今朝も拭いておきました。', '那一件，今早刚擦过。'],
        ],
        again: [['Mind the step.', '段差に、お気をつけください。', '慢走，当心台阶。']] },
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
          ['"Look again." "Look again." "Good." Nobody asks what was seen.', '「見なおせ」「見なおせ」「よし」。何が見えたのか、誰も訊かない。', '“再看。”“再看。”“好。”没有人问看见了什么。'],
          ['On the stairs they pass on, "As before."', '階段では「変わりなし」と言い送っています。', '楼梯上一声声传的是，“照旧。”'],
          ['On the wall, "Nought is here." At the props, "A little more."', '壁では「ここが零」。支えのところでは「もうすこし」。', '墙上是，“这里才是。”撑子下面是，“再一点。”'],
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
      { id: 'scribe-first', teaches: ['tethered', 'swallower', 'household', 'straightener'],
        lines: [
          ['"Is anyone here." You mean, "Is anyone still here."', '「誰かいますか」。「まだ、誰かいますか」ですね。', '“这里有人吗。”您是想说，“这里还有人吗。”'],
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
          ['On the left it hurts, but not for as long.', '左のほうが、痛いのが短くてすみます。', '左边疼得短一点。'],
          ['If it gets too much, back away towards the pit.', 'つらくなったら、穴のほうへ下がるといい。', '撑不住了，就往坑那边退。'],
        ],
        again: 'all' },
    ],
  },

  // ───────── The Dropfields ─────────
  // Has been everywhere. Numbers always right, sides always the wrong way round: they are remembered as seen from above. Sits on one of the chairs.
  boaster: {
    talks: [
      { id: 'boaster-household', after: ['boaster-first', 'field-household'],
        lines: [
          ['You saw that table? I have sat at it.', 'あの食卓を見たのか。おれは着いたことがある。', '那张桌子，你看见了？我坐过。'],
          ['All right. I have seen it laid.', 'まあ、その、支度してあるのを見た。', '行吧，我见过它摆好的样子。'],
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
        again: [['Got there, too.', 'しかも、着いた。', '还走到了。']] },
      { id: 'boaster-marks', after: ['boaster-first', 'field-gable'],
        lines: [
          ['That house with the pencil marks? Went by it again today.', '背丈のしるしがある家か。今日も前を通ったよ。', '画着身高的那一家？今天又路过了。'],
          ['No taste, those people. Who keeps a table with five legs?', '趣味が悪いね。脚が五本の机なんて、誰が置く。', '品味不行。谁家会留一张五条腿的桌子。'],
          ['The fifth one is for kicking.', '五本めは、蹴るためにあるんだ。', '第五条是拿来踢的。'],
        ],
        again: [['How do I know? Everybody knows.', 'なぜ知ってるって。みんな知ってるさ。', '我怎么知道？谁都知道。']] },
      { id: 'boaster-first',
        lines: [
          ['Nine clocks, a table with five legs, a door you can walk round. Seen them all.', '時計が九つ、脚が五本の机、裏へ回れる扉。ぜんぶ見たね。', '九座钟，五条腿的桌子，绕得过去的门。我都见过。'],
          ['Nineteen keys, under the third bed on the left.', '鍵が十九本。左から三つめの寝台の下だ。', '十九把钥匙，在左边第三张床底下。'],
        ],
        again: [['Third on the left. I was standing right there.', '左から三つめ。そこに立って見たんだ。', '左边第三张。我就站在那儿看的。']] },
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
          ['First time? Mine too. I have never been here.', 'はじめてですか。わたしもです。ここは来たことがない。', '头一回来？我也是。这里我没来过。'],
          ['Mind the fourth plank. It gives.', '四枚めの板に気をつけて。抜けます。', '当心第四块板，会塌。'],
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
    until: 'pillar-streetdoor', away: ['pillar-westgate', 'field-household'],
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
};

/** What each foe says, over and over, while it was alive and since. Shown half a second before the blow `before`, once it has been taught. */
const cries: Record<string, { before: string; text: Words }> = {
  tethered: { before: 'stonefall', text: ["Don't let go.", 'はなさないで。', '别松手。'] },
  leadback: { before: 'haul', text: ['Put it on me.', 'おれにつけて。', '算我的。'] },
  hookarm: { before: 'cast', text: ['Next.', 'つぎのかた。', '下一位。'] },
  swallower: { before: 'gulp', text: ['Too light. Go back.', '軽すぎる。帰れ。', '太轻。回去。'] },
  shutin: { before: 'gulp', text: ['Come in.', 'どうぞ、中へ。', '请进。'] },
  catcher: { before: 'catch', text: ["I've got you.", 'ほら、おいで。', '有我呢。'] },
  rummager: { before: 'throw3', text: ['Not this one.', 'これじゃない。', '不是这个。'] },
  household: { before: 'grab', text: ['Is everyone here?', 'みんな、いる？', '都在吗？'] },
  leaner: { before: 'lean', text: ['A little more.', 'もうすこし。', '再一点。'] },
  recarver: { before: 'chisel', text: ['Nought is here.', 'ここが零。', '这里才是。'] },
  caller: { before: 'call', text: ['As before.', '変わりなし。', '照旧。'] },
  straightener: { before: 'rule', text: ['It is not crooked.', '曲がってなどいない。', '没有歪。'] },
};

export default { people, cries };
