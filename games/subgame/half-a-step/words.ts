// All words, each language written for itself.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('Half a Step', '半歩', '半步'), tagline: l('Close enough to hit is close enough to be hit.', '届くなら、届かれる。', '你够得着他，他也够得着你。'),
  start: l('Step in', '一手、願います', '请赐教'), halls: l('Halls', '道場', '道场'), steps: l('Footwork', '足さばき', '步法'), duo: l('Two of us', 'ふたりで', '两人对打'), row: l('A hundred tags', '百人札', '百人木札'), back: l('Back', 'もどる', '返回'), again: l('Once more', 'もう一本', '再来一场'), next: l('Next one', '次の人', '下一位'), go: l('Go on', 'つづける', '继续'), rest: l('Breathe a moment', 'ひと休み', '歇一口气'), leave: l('Leave the floor', '道場を出る', '离场'), redo: l('Start over', 'はじめから', '从头再来'),
  in: l('In', '進', '进'), out: l('Back', '退', '退'), hit: l('Hit', '打', '打'), press: l('Hold: press.  Let go: give way', '押しつづける＝押す　離す＝いなす', '按住＝压　放开＝松'),
  short: l('Short by half a step', '半歩、足りない', '差半步'), shorter: l('Too far', 'まだ遠い', '还远着呢'), four: l('You stood at four', '四歩の間にいた', '你站在四步上'), five: l('That sword reaches five', 'あの剣は五歩とどく', '他的剑够得着五步'), breathe: l('Breathe', 'ひと呼吸', '喘口气'), both: l('Neither', '相打ち', '不分先后'), edge: l('Off the floor', '場外', '退出场外'), clean: l('Right on four', 'ぴたり、四歩', '正好四步'), call: l('Closer, please', '間を詰めて', '走近些'),
  won: l('Take the tag', '札をもらう', '收下木札'), lost: l('He keeps his tag', '札は渡らない', '木札还在他手里'), red: l('Three to nil', '三本、取りきった', '三比零'), learn: l('Written on the back', '札の裏に一行', '木札背面多了一行'), prize: l('+#', '+#', '+#'), cost: l('Learn · #', 'おぼえる・#', '学会 · #'), known: l('Learned', '身についた', '已经会了'),
  first: l('Stand at five. He cannot reach you there', '五歩はなれれば、届かない', '站在五步外，他够不着'), second: l('He missed! Step in and hit', '空振りだ。進んで、打つ', '他打空了，进一步，打'), dodge: l('His shoulder goes up: back!', '肩が上がったら、退く', '他一抬肩，就退'), keys: l('← →  half a step      Space  hit', '← → 半歩　　Space 打つ', '← → 走半步　　空格 打'), pads: l('Left / right  half a step      A  hit', '左右で半歩　　A 打つ', '左右 走半步　　A 打'),
  none: l('No footwork', '足さばきなし', '不用步法'), all: l('All footwork', '足さばきすべて', '八样都用'), points: l('First to #', '#本先取', '先得 # 分'), one: l('White', '白', '白'), two: l('Black', '黒', '黑'), takes: l('# wins', '#の勝ち', '# 胜'), duokeys: l('White: A D, W to hit      Black: ← →, ↑ to hit', '白 A D と W　　黒 ← → と ↑', '白：A D 走，W 打　　黑：← → 走，↑ 打'),
  rowof: l('Row #', '#の組', '第 # 组'), beaten: l('# tags', '#枚', '# 块'), best: l('Best #', '最高 #', '最好 #'), lives: l('Ten may be lost. Three in a row give one back', '十本まで失える。三人つづけて勝てば一本もどる', '可以丢十分，连赢三人还回一分'), opens: l('Thirty tags open the next row', '三十枚で次の組がひらく', '拿到三十块，开下一组'), over: l('Enough for today', '今日はここまで', '今天就到这里'), hundred: l('A hundred. The wall is full', '百人。壁がいっぱいになった', '一百人，墙挂满了'),
  blank: l('Nothing is written on the back yet', '札の裏は、まだ白い', '木札背面还没有字'),
  end: l('He stepped back. Half a step, for you.', '先生が、半歩さがった。', '先生真的退了半步。'), tags: l('Tags', '木札', '木札'), reds: l('Red seals', '赤い印', '红印'),
};
export const HALL: Line[] = [l('The River Hut', '川べりの小屋', '河边的小屋'), l('The Stage', '芝居の舞台', '戏台'), l('The Winter Hall', '冬の道場', '冬天的道场'), l('The Lamplit Corridor', '灯りの廊下', '灯下的走廊'), l('On the Mountain', '山の上', '山上')];
export const SKILL: Record<string, { name: Line; text: Line }> = {
  breath: { name: l('Long breath', '長い息', '长气'), text: l('Four steps in one breath, not three.', 'ひと息で四歩まで。', '一口气走四步，原来三步。') }, feet: { name: l('Light feet', '軽い足', '轻脚'), text: l('Every half step a little quicker.', '半歩がすこし速くなる。', '每半步快一点。') }, quick: { name: l('Quick back', '早い戻り', '快收'), text: l('After a miss the sword is back sooner.', '空振りのあと、早くもどる。', '打空以后，收剑更快。') }, answer: { name: l('The answer', '返し', '回手'), text: l('After you slip his sword, yours comes at once.', 'かわした直後の一打が、さらに速い。', '躲过以后的那一剑更快。') },
  stand: { name: l('Standing firm', '腰をすえる', '站稳'), text: l('Stand half a second and breath comes back twice as fast.', '半秒とまると、息が倍の速さでもどる。', '停半秒后，气回得快一倍。') }, bind: { name: l('Giving way', 'いなし', '压剑抢先'), text: l('When he falls past your sword, he falls longer.', 'いなされた相手が、長くよろける。', '他压空了，要晃得更久。') }, hop: { name: l('Small stamp', '小さな踏み', '小踏步'), text: l('In and back together: a step that goes nowhere. Costs no breath.', '進と退を同時に。進むふりだけ、息はへらない。', '同时按进和退：看着像进，不花气。') }, long: { name: l('The long hit', '送り打ち', '送剑'), text: l('In and hit together, once a point: reaches five.', '進と打を同時に、一本に一度。五歩とどく。', '同时按进和打，每分一次，够得着五步。') },
};
/** Name, the habit, and how to win; the last two are written on the back of the tag after a loss. */
export const FOE: { name: Line; habit: Line; win: Line }[] = [
  [l('Matsu, eight', 'まつ、八つ', '阿松，八岁'), l('You come to four, he hits.', '四歩に入ると、すぐ打つ。', '你一进四步，他就打。'), l('In, back, let it pass, then hit.', '入って、退いて、やりすごして打つ。', '进，退，让他打空，再打。')],
  [l('The tofu seller', '豆腐屋', '卖豆腐的'), l('Every step back is followed by one in.', '一度さがると、必ず一度進む。', '每退一次，必进一次。'), l('Hit when he comes back in.', '進んでくるところを打つ。', '他再进来的时候打。')],
  [l('The dozing one', '居眠りさん', '打瞌睡的'), l('Four seconds of sleep, then two steps at once.', '四秒ねむって、いきなり二歩。', '静四秒，突然连进两步。'), l('Do not stand at five or six when he wakes.', '起きるころ、五、六歩に立たない。', '他快醒时，别站在五六步。')],
  [l('Two Braids', 'おさげ', '双辫子'), l('After a miss she always hits again.', '空振りのあと、必ずもう一度打つ。', '打空以后，一定再打一下。'), l('Wait for the second miss.', '二度目の空振りを待つ。', '等第二下也空了再还。')],
  [l('The big one', '大男', '大个子'), l('His sword reaches five. Slow to pull back.', '五歩とどく。もどりは遅い。', '剑够得着五步，收得慢。'), l('Six is safe. Slip one, then two steps in.', '六歩なら安全。かわして二歩入る。', '六步外安全。躲过一剑，进两步。')],
  [l('Ago, the elder', '兄弟子 アゴ', '师兄 阿梧'), l('Never hits first. He only answers.', '先には打たない。返すだけ。', '只还手，从不先打。'), l('Drive him to the edge, then hit.', '端まで追いつめて打つ。', '把他逼到场边再打。')],
  [l('The counter', '数える人', '数数的人'), l('Counts to five and hits. Watch his lips.', '五まで数えて打つ。口が動く。', '数到五就打，嘴在动。'), l('Be gone at five, back at once.', '五で退いて、すぐ返す。', '数到五你就退，马上还手。')],
  [l('The laugher', '笑い上戸', '爱笑的'), l('Lifts three times. The third is real.', '三度かまえる。本物は三度目。', '抬肩三次，第三次才是真的。'), l('Hit into the first two.', 'はじめの二度のうちに打つ。', '头两次抬肩时就打他。')],
  [l('The actor', '役者', '戏子'), l('Half a step in, and straight out again.', '半歩入って、すぐもどる。', '假进半步，马上退。'), l('Follow him when he goes back.', 'もどるところへ、ついて入る。', '他退的时候跟进去。')],
  [l('The long sword', '長い剣の娘', '长剑的姑娘'), l('She reaches five, too.', 'この人も、五歩とどく。', '她也够得着五步。'), l('Come in from six right after her miss.', '空振りを見て、六歩から入る。', '看她打空，从六步外进来。')],
  [l('The carpenter', '大工', '木匠'), l('Pushes people to the edge.', '人を端へ押していく。', '把人往场边逼。'), l('Do not run. Hit when he steps in.', '逃げずに、進む足を打つ。', '别逃，他一进就打。')],
  [l('The boatman', '船頭', '船夫'), l('He always walks two at a time.', 'いつも二歩ずつ歩く。', '每次走都是两步。'), l('From six he lands on four. Be ready.', '六歩からなら四歩に着く。そこを打つ。', '他从六步走来，正好落在四步。')],
  [l('The one at the edge', '端に立つ人', '站在边上的'), l('Back to the edge, waiting for you to hurry.', '端を背に、焦るのを待つ。', '背靠场边，等你急。'), l('In and out until he hits air.', '出入りして、空振りさせる。', '进进出出，骗他打空。')],
  [l('Twin, the elder', 'ふたごの兄', '双胞胎 哥哥'), l('Only ever goes forward.', '進むだけ。', '只进不退。'), l('Stand still and hit when he arrives.', '待って、着いたところを打つ。', '站着等，他一到就打。')],
  [l('Twin, the younger', 'ふたごの弟', '双胞胎 弟弟'), l('Only ever goes back.', 'さがるだけ。', '只退不进。'), l('At the edge there is nowhere to go.', '端まで行けば、もうさがれない。', '到了场边，他就没处退了。')],
  [l('The smith', '鍛冶屋', '铁匠'), l('When swords meet, he always presses.', '剣が合うと、必ず押す。', '两剑相碰，他一定往下压。'), l('Let go, and hit as he falls.', '力をぬいて、よろけたら打つ。', '你先松，他扑空就打。')],
  [l('The sweeping monk', '掃除の僧', '扫地僧'), l('When swords meet, he gives way first.', '剣が合うと、先にぬく。', '压剑时他先松，等你扑空。'), l('Let go together with him.', 'いっしょに力をぬく。', '跟他一起松。')],
  [l('Master of winter', '冬の道場主', '冬天的道场主'), l('Wax on the floor: a step is a step and a half.', '床に蝋。半歩が一歩半になる。', '地板打了蜡，一步滑成一步半。'), l('Count again. Stop at four and a half.', '数えなおす。四歩半で止まる。', '重新数，停在四步半。')],
  [l('The long robe', '長衣の人', '穿长袍的'), l('No feet to see, but honest shoulders.', '足は見えない。肩は正直。', '看不见脚，肩很老实。'), l('Look only at the shoulder.', '肩だけを見る。', '只看肩。')],
  [l('The shadow player', '影芝居', '影子戏班'), l('Only a shadow. The first lift is false.', '影だけ。はじめの構えは嘘。', '只有影子，第一次抬肩是假的。'), l('Wait for the second.', '二度目を待つ。', '等第二次。')],
  [l('The hot one', 'せっかち', '急性子'), l('After a point he is in a hurry.', '一本取ると、もっと急ぐ。', '得分以后更急。'), l('The more he wins, the more he misses.', '勝つほど、よく空振る。', '他越赢越容易打空。')],
  [l('The slow one', 'のんびり', '慢性子'), l('After losing a point he is slower still.', '一本取られると、もっと遅くなる。', '丢分以后更慢。'), l('Take the first point. The rest is patience.', '一本目がすべて。あとは根気。', '先拿第一分，剩下靠耐心。')],
  [l('Three masks', '三つの面', '三张面具'), l('A new face for every point he loses.', '取られるたび、面が変わる。', '每丢一分，换一种打法。'), l('Matsu, then Ago, then the actor.', 'まつ、アゴ、役者の順。', '先是阿松，再是阿梧，再是戏子。')],
  [l('The writer', '書の先生', '写字先生'), l('His steps write a word. In, in, out, in, in, hit.', '足で字を書く。進進退進進、打。', '走的是一个字：进进退进进，打。'), l('Read the word, be gone at the last stroke.', '字を読んで、最後の一画で退く。', '看懂这个字，最后一笔时退开。')],
  [l('Together', '道づれ', '同归的人'), l('He hits when you hit.', 'こちらが打つと、同時に打つ。', '总和你同时出手。'), l('Make him hit air, then answer.', '空振りさせてから返す。', '先骗他打空，再还手。')],
  [l('The blind player', '盲の琴ひき', '盲琴师'), l('He hears steps. Stand still, and you are gone.', '足音を聞く。止まれば見失う。', '听脚步。你停着，他就不知道。'), l('Let him come, without a sound.', '音を立てず、来るのを待つ。', '别出声，等他自己走近。')],
  [l('The collector', '剣譜あつめ', '剑谱收藏家'), l('Twelve moves by the book, then again.', '本のとおり十二手、またはじめから。', '照着谱，十二手一轮。'), l('After the tenth he rests.', '十手目のあとに、ひと休みする。', '第十手以后他会歇一下。')],
  [l('The mirror', '鏡', '镜子'), l('He does what you did in the point before.', '前の一本で、こちらがした通りに動く。', '用你上一分的走法。'), l('Lose no time thinking. Do something new.', '前とちがうことをする。', '别重复，换个走法。')],
  [l('Ago, ten years on', 'アゴ、十年後', '师兄 阿梧，十年后'), l('Now he does hit first.', '先に打つようになった。', '会先打了。'), l('He comes when you are out of breath.', '息が切れると来る。', '你气空了他就来。')],
  [l('The teacher', '先生', '先生'), l('He does nothing. He waits for you to be wrong.', '何もしない。まちがえるのを待つ。', '站着不动，等你自己走错。'), l('In, out, in. Give him a mistake that is not one.', '出て、入る。まちがえたふりをする。', '进进退退，装作走错给他看。')],
].map(([name, habit, win]) => ({ name: name, habit: habit, win: win }));
/** What the teacher says between the halls. */
export const SAYS: Line[] = [l("You're fast. That's why you lose.", '速いな。だから負ける。', '你手快，所以输。'), l("Don't watch the sword. It only goes where he already is.", '剣を見るな。剣はあとから来る。', '别看剑，剑是最后才到的。'), l('Forty years I taught one thing. Half a step.', '四十年、半歩だけを教えた。', '我教了四十年，只教半步。'), l('Whoever gives way first is not always the one who loses.', '先にゆずる者が、負けるとはかぎらない。', '先让的人，不一定输。'), l('I gave you half a step. What will you do with it?', '半歩、譲った。さあ、どうする。', '我让了你半步。你拿它做什么？')];
