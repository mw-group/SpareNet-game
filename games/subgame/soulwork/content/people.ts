// What the people of the first area say, and what the foes say once the letter writer has taught it. Every text is [English, Japanese, Chinese], each written by itself.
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
  /** Foes whose words can be read from now on (ids of foes.ts). */
  teaches?: string[];
  lines: Words[];
  again?: Words[] | 'all';
}
interface Person { /** Gone for good once this mark is set. */ until?: string; talks: Talk[] }

const people: Record<string, Person> = {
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
      { id: 'bowls-fish', after: ['bowls-first'], holds: 'fish', takes: true,
        lines: [
          ['Fish. That cuts into seven.', '魚か。七つに切れるね。', '鱼。切得出七份。'],
          ['Ribbon off first. Somebody tied that.', '紐を先にほどきな。誰かが結んだんだ。', '彩绳先解下来。有人系的。'],
        ],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-leek', after: ['bowls-first'], holds: 'leek', takes: true,
        lines: [['Cliff leek. Cut fine, it goes round seven.', '崖ねぎだね。細かく刻めば、七つに行きわたる。', '崖葱。切细一点，七只碗都有。']],
        again: [['Eat.', 'お食べ。', '吃。']] },
      { id: 'bowls-first',
        lines: [['Hands.', '手。', '手。'], ['They can hold a bowl. Sit.', '椀は持てるね。お座り。', '还能端碗。坐。']],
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
      { id: 'keeper-tag', after: ['keeper-first'], holds: 'luggage-tag',
        lines: [
          ['That tag is not yours.', 'その札は、お客さまのものではございません。', '这块牌子不是您的。'],
          ['I have dusted that one this morning.', 'そちらのお品は、今朝も拭いておきました。', '那一件，今早刚擦过。'],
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
      { id: 'scribe-first', teaches: ['tethered', 'swallower'],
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
          ['On the left it hurts for less long.', '左のほうが、痛いのが短くてすみます。', '左边疼得短一点。'],
          ['If it gets too much, back away towards the pit. He will not follow.', 'つらくなったら、穴のほうへ下がるといい。追ってきません。', '撑不住了，就往坑那边退。他不追。'],
        ],
        again: 'all' },
    ],
  },
};

/** What each foe says, over and over, while it was alive and since. Shown half a second before the blow `before`, once it has been taught. */
const cries: Record<string, { before: string; text: Words }> = {
  tethered: { before: 'stonefall', text: ["Don't let go.", 'はなさないで。', '别松手。'] },
  leadback: { before: 'haul', text: ['Put it on me.', 'おれにつけて。', '算我的。'] },
  hookarm: { before: 'cast', text: ['Next.', 'つぎのかた。', '下一位。'] },
  swallower: { before: 'gulp', text: ['Too light. Go back.', '軽すぎる。帰れ。', '太轻。回去。'] },
};

export default { people, cries };
