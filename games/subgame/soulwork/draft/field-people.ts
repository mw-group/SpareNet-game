// Draft, not read by the game: what the people of the second area, the Dropfields, say. Same shape and same rules as content/people.ts; docs/FIELD.md section 7 says why they are here.
// Marks that do not exist yet: field-gable (the way across the heap is open), field-household (the boss is down). Nothing here says who was put on the pan, or by whom.
type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string[]; holds?: string; takes?: boolean; teaches?: string[]; lines: Words[]; again?: Words[] | 'all' }

export const people: Record<string, { until?: string; talks: Talk[] }> = {
  // Has been everywhere. Numbers always right, sides always the wrong way round: they are remembered as seen from above. Sits on one of the chairs.
  boaster: {
    talks: [
      { id: 'boaster-household', after: ['boaster-first', 'field-household'],
        lines: [
          ['You saw that table? I have sat at it.', 'あの食卓を見たのか。おれは着いたことがある。', '那张桌子，你看见了？我坐过。'],
          ['All right. I have seen it laid.', 'まあ、その、支度してあるのを見た。', '行吧，我见过它摆好的样子。'],
        ] },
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
  ahead: {
    until: 'field-household',
    talks: [
      { id: 'ahead-field',
        lines: [
          ['First time? Mine too. I have never been here.', 'はじめてですか。わたしもです。ここは来たことがない。', '头一回来？我也是。这里我没来过。'],
          ['Mind the fourth plank. It gives.', '四枚めの板に気をつけて。抜けます。', '当心第四块板，会塌。'],
          ['Somebody has been counting here. Poor soul.', '誰か、ここで数えていたようです。気の毒に。', '有人在这里数过数。怪可怜的。'],
        ],
        again: 'all' },
    ],
  },

  // (640 and 190 paces: to be counted again once 06 has drawn the area.) Stands at the foot of the heap, between the houses and the way up, where the rope's end meets its beginning.
  // Measures the roads. Numbers and directions, no other words. Her rope lies all round the heap.
  measurer: {
    talks: [
      { id: 'measurer-gable', after: ['measurer-first', 'field-gable'],
        lines: [
          ['A wall fell on my rope.', '縄の上に、壁が倒れた。', '有面墙倒在我绳子上。'],
          ['Straight across, one hundred and ninety. That closes too.', '突っ切れば、百九十歩。それも閉じた。', '从墙上穿过去，一百九十步。也合上了。'],
          ['Two ways, and both come out. I must be tired.', '二通りとも合う。疲れているらしい。', '两条路都对得上。我大概是累了。'],
        ],
        again: [['One hundred and ninety.', '百九十。', '一百九十。']] },
      { id: 'measurer-first',
        lines: [
          ['Six hundred and forty paces round. Back at the first one.', 'ひと回り、六百四十歩。はじめの一歩に戻った。', '绕一圈，六百四十步。回到第一步。'],
          ['It has never closed before.', '閉じたのは、はじめてだ。', '以前从来没有合上过。'],
          ['So one of the paces is wrong. I am going round again.', 'なら、どこかの一歩が違う。もう一度回る。', '那就是有一步量错了。我再走一遍。'],
        ],
        again: [
          ['Six hundred and forty.', '六百四十。', '六百四十。'],
          ['In the city I am always eleven over.', '都では、いつも十一歩あまる。', '在城里，每次都多出十一步。'],
        ] },
    ],
  },
};

export const cries: Record<string, { text: Words }> = {
  shutin: { text: ['Come in.', 'どうぞ、中へ。', '请进。'] },
  catcher: { text: ["I've got you.", 'ほら、おいで。', '有我呢。'] },
  rummager: { text: ['Not this one.', 'これじゃない。', '不是这个。'] },
  household: { text: ['Is everyone here?', 'みんな、いる？', '都在吗？'] },
};
