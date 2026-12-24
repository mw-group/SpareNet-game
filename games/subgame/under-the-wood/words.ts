// Every word the player reads: English|Japanese|Chinese.

/** One line in the player's language, with {0}, {1} filled in. */
export const say = (line: string, lang: number, ...v: (string | number)[]): string => v.reduce<string>((s, q, i) => s.split('{' + i + '}').join(String(q)), line.split('|')[lang]);

export const W: Record<string, string> = {
  title: 'Market Under\nthe Wood|森の下の\n相場|林子底下\n的行情',
  intro: 'The trees have sun and no phosphorus. You have the opposite. Shall we trade?|木には日の光があって、リンがない。あなたは逆。取り引きしませんか。|树有太阳，没有磷。你正好相反。做个买卖？',
  start: 'Trade|はじめる|做买卖', goOn: 'Back under the wood|つづきへ|回林子底下', listen: 'Listen|音を聞く|进去听听',
  hold: 'Hold the bright tip. It will push.|光る先っぽを押さえて。ぐいっと進むよ。|按住发亮的尖，它会往前拱。',
  rolls: 'Blue goes to the birch. Gold comes back.|青いのがシラカバへ。金色のがもどってくる。|蓝的滚去白桦，金的滚回来。',
  tapHazel: 'Next to it a root has gone thin. Tap it.|となりの根がやせている。ふれてみて。|旁边那条根瘪着，点它一下。',
  joinHazel: 'It pays better. Connect it, it takes one of your cells.|払いはこっちのほうがいい。つなごう。ひとます使う。|它给得多。连上，占你一格。',
  tapHole: 'Two buyers now. The old root hole has blue in it too.|買い手が二本になった。古い根の穴にも、青いのがある。|买主有两棵了。老根洞里也有蓝的，点它。',
  tapLonger: 'With sugar the net grows longer.|糖があれば、網をのばせる。|有了糖，网就能长长。',
  tapLetGo: 'A thread can be let go at any time. Its cells come back at once.|糸はいつでもほどける。ますは、すぐもどる。|丝随时能拆，格数马上还给你。',
  connect: 'Connect|つなぐ|连上', letGo: 'Let go|ほどく|拆掉', need: '{0} short|あと{0}ます|还差{0}格', growing: 'On its way|のびている|正在长',
  cells: '{0}|{0}ます|{0}格', longer: 'One longer|ひとます のばす|长一格', look: 'In 6 hours|6時間あと|过六小时', raise: 'Feed the sapling|苗を育てる|养这棵苗',
  placeNow: '{0} of {1} left. It gives {2} an hour, and gathers {3} by itself.|のこり {1}のうち{0}。いま一時間に{2}とれて、{3}ずつたまる。|还剩 {0} / {1}。现在一小时吸 {2}，自己积 {3}。',
  antler: '{0} of {1} left. It gives {2} an hour. When it is gone, it is gone.|のこり {1}のうち{0}。いま一時間に{2}。食べたら、もうふえない。|还剩 {0} / {1}。现在一小时吸 {2}，吃完就没有了。',
  treeNow: 'Pays {0} a grain, takes up to {1} an hour. {2}|ひとつぶに{0}。一時間に{1}つぶまで。{2}|一粒付 {0}，一小时最多要 {1}。{2}',
  hungry: 'Starving.|おなかがぺこぺこ。|饿坏了。', so: 'Could eat.|まだ食べられる。|还吃得下。', full: 'Nearly full, so it pays less.|もうすぐ満腹。払いは落ちている。|快饱了，价钱往下掉。',
  yellowNow: 'Turning yellow. {0} more grains within {1} hours.|黄色くなってきた。あと{1}時間のうちに、{0}つぶ。|叶子在黄。{1} 小时里还要 {0} 粒。',
  saplingNow: 'At its foot: a sapling in the dark.|足もとに、日のあたらない苗がある。|脚下有棵照不到太阳的小苗。', saplingUp: 'Its sapling is alive.|足もとの苗は、元気。|脚下那棵苗活了。',
  poor: 'Not enough sugar yet: {0} more.|糖がたりない。あと{0}。|糖不够，还差 {0}。', noCells: 'The net is {0} short. Let something go, or grow longer.|網が{0}ますたりない。どこかをほどくか、のばそう。|网还差 {0} 格。拆一头，或者长一格。',
  ahead: 'Left like this, six hours bring about {0} sugar.|このままで6時間たつと、糖はだいたい{0}。|照这样过六个钟头，大约挣 {0} 糖。', more: ' That is {0} more than last time you looked.| さっき見たときより{0}多い。|比刚才那样多 {0}。', less: ' That is {0} less than last time you looked.| さっき見たときより{0}少ない。|比刚才那样少 {0}。', runsOut: ' Nearly empty by then: {0}.| そのころ空っぽに近いのは、{0}。|那时候快吃空的：{0}。',
  back: 'While you were up there, the wood paid you {0}.|上にいるあいだに、森から{0}とどいた。|你在上头的时候，林子付来 {0} 糖。',
  backEmpty: 'Nearly empty: {0}.|空っぽに近い：{0}。|快空了：{0}。', backFull: 'Full again: {0}.|またいっぱい：{0}。|又满了：{0}。', comma: ', |、|、',
  nearly: '{0}: four fifths gone. A thread draws less and less there.|{0}は、もう八割なくなった。吸える量もへっていく。|{0}已经吃掉八成了，越来越吸不动。',
  yellow: 'Two trees are turning yellow. You can reach one.|二本の木が黄色くなりだした。届くのは一本。|两棵树黄了叶子，你够得着一棵。', yellowOne: 'A tree is turning yellow: {0}.|木が一本、黄色くなりだした。{0}だ。|一棵树黄了叶子：{0}。',
  saved: '{0} is green again. It pays better now, and its sapling costs less.|{0}に緑がもどった。払いがよくなり、足もとの苗も安くなった。|{0}缓过来了。往后给得更多，脚下的苗也好养了。',
  lost: '{0} dropped its leaves early. For a while it pays less.|{0}は早めに葉を落とした。しばらくは払いが少ない。|{0}早早落了叶，往后一阵子给得少。',
  slow: 'From now on the wood keeps real time. Set your threads the way you like, then go up and do something else.|ここからは、森の時間も本当の時計どおり。糸を好きなようにつないだら、上でほかのことをしておいで。|从现在起，林子跟着真的钟走。把丝摆好，就上去忙别的吧。',
  everyone: 'Everyone is fed. You may go.|みんな満腹。もう行っていいよ。|都喂饱了，你可以走了。',
  newTree: 'The net reaches further now. {0} is within reach.|網が遠くまで届くようになった。{0}に手が届く。|网够得着更远了：{0}。',
  menu: 'Quiet for a moment|ちょっと静かに|歇一歇', resume: 'Go on|つづける|接着来', quit: 'To the title|タイトルへ|回标题', letters: 'News of the wood|森のたより|林子的行情', none: 'No news yet.|まだ何もとどいていない。|还没有消息。',
  book: 'Eight saplings|八本の苗|八棵苗', bookText: 'They cannot pay. Nobody will thank you with sugar for this.|苗は払えない。育てても、糖はもらえない。|它们付不起，养了也没有人给你糖。', alive: 'alive|元気|活了', unknown: 'too far to see|まだ見えない|还看不见',
  end1: 'Up there a gap opened in the leaves.|上のほうで、葉のあいだがすこし開いた。|上头的叶子，让开了一小块。', end2: 'The smallest one has just paid you. One drop.|いちばん小さい木が、はじめて払ってくれた。ひとしずく。|最小的那棵付了你第一回，一滴。',
  end3: 'You earned {0} sugar and turned {1} trees green again, in {2} days.|かせいだ糖は{0}。緑がもどった木は{1}本。{2}日かかった。|一共挣了 {0} 糖，缓过来 {1} 棵树，用了 {2} 天。',
  end4: 'The books are closed. The market stays open, and you may come and listen.|帳簿はここまで。市はまだ開いているから、いつでも聞きにおいで。|账本合上了，买卖还开着。想听的时候就下来听。',
  stay: 'Stay and listen|のこって聞く|留下来听', nextLine: 'Next|つぎ|往下',
  listenHint: 'Nothing to count any more. Tap a tree.|もう数えなくていい。木にふれてみて。|不用再算账了。点一棵树，听它说话。',
};

export const TREE = ['Birch|シラカバ|白桦', 'Hazel|ハシバミ|榛树', 'Maple|カエデ|枫树', 'Oak|ナラ|橡树', 'Lime|シナノキ|椴树', 'Beech|ブナ|水青冈', 'Fir|モミ|冷杉', 'The old oak|古いナラ|老橡'];
export const PLACE = ['Soil at your feet|足もとの土|脚边的土', 'Old root hole|古い根の穴|老根洞', 'Snail shells|かたつむりの殻|蜗牛壳堆', 'Rotten log|くさった丸太|烂木头', 'Old antler|古い角|旧鹿角', 'River sand|川の砂|河沙', 'Near crack|近い石の割れ目|近石缝', 'Leaf bed|落ち葉のとこ|落叶床', 'Deep crack|深い石の割れ目|深石缝', 'Old mine|古い坑道|老矿坑'];

/** What each tree says: on first meeting, now and then, when saved, and once its sapling lives (what it never says otherwise). */
export const TALK: { hello: string; chat: string; saved: string; raised: string }[] = [
  { hello: 'You\'re new. Dig left, everyone digs left.|新顔だね。左を掘りな、みんな左だ。|新来的吧，往左钻，大家都往左。', chat: 'I pay on time. Ask anyone.|払いは早いよ。だれにでも聞いて。|我付账从不拖，你去问。', saved: 'I was not ill. I was trying on yellow.|病気じゃないよ。黄色を着てみただけ。|我没病，我就是试试黄的。', raised: 'I talk so much because it is dark down there for the small one. It likes a voice.|よくしゃべるのはね、下の子が暗がりにいるから。声がするといいんだって。|我话多，是因为底下那棵小的怕黑，有人出声它就不怕了。' },
  { hello: 'Has the squirrel been? No? Then let us trade.|リスは来た？ まだ？ じゃあ、取り引きしよう。|松鼠来过没有？没有？那先做买卖。', chat: 'If the squirrel asks, I gave everything to you.|リスに聞かれたら、ぜんぶきみにあげたと言って。|松鼠要是问起来，就说都给你了。', saved: 'Better. Do I look like a tree with nuts again?|よくなった。また実のなる木に見える？|好多了。看着又像棵结果子的树了吧？', raised: 'The squirrel planted that one. By mistake. Best thing it ever did.|あの子はリスが植えたんだ。うっかりね。リスのいちばんのお手柄。|那棵是松鼠种下的，忘了挖。它这辈子就干成这么一件大事。' },
  { hello: 'Before we begin: my best side is the left one.|はじめに言っておく。きれいに見えるのは左側。|先说好，我左边比较上相。', chat: 'Everyone looks at me in autumn. Nobody asks what I eat.|秋になると、みんなこっちを見る。何を食べてるかは、だれも聞かない。|秋天人人都看我，没有一个问我吃的什么。', saved: 'That yellow was not my yellow. I choose my own.|あの黄色は、ぼくの黄色じゃない。色は自分でえらぶ。|刚才那种黄不是我的黄。我的颜色我自己挑。', raised: 'It turned one leaf red today. One. I told everybody.|あの子、きょう葉を一枚、赤くした。一枚だけ。みんなに話したよ。|它今天红了一片叶子，就一片。我跟谁都说了。' },
  { hello: 'Good. ... Morning.|おは。……よう。|早。……上好。', chat: 'I was going to say something. ... It will come.|何か言おうとしてた。……そのうち出てくる。|我刚才想说句什么。……会想起来的。', saved: 'That was. ... Kind.|どうも。……ありがとう。|多。……谢。', raised: 'It asked me a question last spring. ... I have the answer now.|この前の春、あの子に聞かれたことがある。……答えが、いま出た。|去年春天它问过我一句话。……我现在想好怎么答了。' },
  { hello: 'Speak up. The bees are here.|もっと大きな声で。ハチが来てるんだ。|大声点，蜜蜂来了。', chat: 'What? No, I have enough honey. Oh. Phosphorus.|え？ はちみつは、もういいよ。ああ、リンか。|什么？蜜够了。哦，你说磷。', saved: 'I can hear you perfectly now. Thank you.|いまは、よく聞こえるよ。ありがとう。|这会儿听得清清楚楚了，谢谢你。', raised: 'The bees went quiet today. They were looking at the small one too.|きょうはハチが静かだった。みんなで、あの小さいのを見てたんだ。|今天蜜蜂都没出声，它们也在看那棵小的。' },
  { hello: 'I am told I stand in everybody\'s light. Come in anyway.|日かげになって迷惑だと言われる。まあ、おはいり。|都说我挡光。不嫌弃的话，进来坐。', chat: 'I tried to fold my leaves a little. It does not work.|葉をすこしたたもうとしたんだ。できなかった。|我想把叶子收一收，收不起来。', saved: 'You could have let me go thin. There would have been more light.|わたしがやせたら、もっと明るくなったのにね。|其实让我瘦下去，底下还能亮堂些。', raised: 'I moved one branch. It took me eleven years. Look at it now.|枝を一本よけた。十一年かかった。ほら、見てやって。|我挪开了一根枝子，挪了十一年。你看它现在。' },
  { hello: 'I do not sleep in winter. Come any time.|冬も眠らない。いつでもおいで。|我冬天也不睡，什么时候来都行。', chat: 'At night the snow is quite loud. You would not know.|夜の雪は、けっこう音がする。下にいると知らないだろうね。|夜里的雪声音挺大的，你在底下不知道。', saved: 'For a tree that is always green, that was embarrassing.|いつも緑の木としては、きまりが悪かった。|一年到头都绿的树黄了叶子，怪不好意思的。', raised: 'I used to count the nights alone. Now somebody counts wrong next to me.|夜は、ひとりで数えていた。いまは、となりで数えまちがえる子がいる。|从前夜里我一个人数星星。如今旁边有一个，老是数错。' },
  { hello: 'There was a net before you. It talked less.|おまえの前にも網がいた。もっと無口だった。|你之前也有一张网，话比你少。', chat: 'Two hundred and sixty rings. I have never been full.|年輪は二百六十。満腹になったことはない。|二百六十圈，我从没吃饱过。', saved: 'I have dropped my leaves two hundred and sixty times. This one I felt.|葉は二百六十ぺん落とした。こんどのは、こたえた。|叶子我落过二百六十回，这一回是真疼。', raised: 'Send mine to the small one tonight. Do not tell it.|今夜の分は、あの小さいのに。本人には言うな。|今晚我那份给那棵小的，别告诉它。' },
];
export const BIRCH_HINT = 'That spot is empty. Let go. Threads don\'t hurt.|そこはもう空っぽ。ほどきな。糸は痛がらないよ。|那儿吃空了，拆了吧，丝又不会疼。';
export const OAK_HINT = 'The net is long enough. Look down at the small ones.|網はもう十分長い。足もとを見てやれ。|网够长了，低头看看那些小的。';

/** A sapling, just alive. One for each tree, in the order they are raised. */
export const SMALL = ['Something warm came. Was it you?|あったかいものが来た。あなた？|有点暖的东西过来了，是你吗？', 'Is it morning up there?|上は、もう朝？|上头天亮了吗？', 'I can\'t pay. I counted.|払えないの。数えてみた。|我付不起，我数过了。', 'I have four leaves. Which one do you want?|葉っぱが四枚あるよ。どれがほしい？|我有四片叶子，你要哪一片？', 'The big one says you are very old. You sound new.|大きいのが、あなたはずっと昔からいるって。声は新しいのにね。|大的说你很老很老了。可你听着像新的。', 'I grew. You can\'t see it from there. I did.|のびたよ。そこからじゃ見えないけど、のびた。|我长了一点。你那儿看不见，可是真的长了。', 'When I am tall I will be a good customer.|大きくなったら、いいお客になるね。|等我长高了，做你的老主顾。', 'Wait. I have something. I made it myself.|待って。あげるものがある。自分でつくったの。|等一下，我有东西给你，我自己做的。'];

/** One piece of news a day. Only news; it changes no number. */
export const NEWS = [
  'The squirrel buried the maple\'s seeds in the wrong place. The maple says never mind.|リスがカエデの種をちがう場所に埋めた。カエデは、かまわないと言っている。|松鼠把枫树的种子埋错了地方，枫树说不要紧。',
  'A mole asked the way to the river. Eleven roots answered, eleven ways.|モグラが川への道をたずねた。十一本の根が、十一とおりに答えた。|鼹鼠打听去河边怎么走，十一条根指了十一个方向。',
  'It rained on the west side only. The east side is not speaking to the west side.|雨は西側だけに降った。東側は、西側と口をきいていない。|雨只下在西边，东边今天不跟西边说话。',
  'Somebody left one mitten on the path. A beetle has moved in.|道に手ぶくろが片方。もう甲虫が住んでいる。|小路上有人落了一只手套，甲虫已经搬进去了。',
  'The woodpecker apologised to the fir. Then it went on.|キツツキがモミにあやまった。それから、つづけた。|啄木鸟给冷杉赔了个不是，接着敲。',
  'The oldest snail finished crossing the path. It began in spring.|いちばん年上のかたつむりが、道をわたりおえた。出発は春だった。|最老的那只蜗牛过完马路了，它是春天出发的。',
  'Moonlight reached the ground for a quarter of an hour. Everyone pretended to sleep.|月の光が十五分だけ地面にとどいた。みんな寝たふりをした。|月光照到地上，照了一刻钟。大家都装睡。',
  'Two mushrooms came up in the same place and are very polite about it.|きのこが二本、同じ場所に出てしまい、おたがいに遠慮している。|两朵蘑菇长到一处去了，正在互相让。',
  'A child counted the trees and got to forty. That is not right, but nobody minds.|子どもが木を数えて、四十だと言った。ちがうけれど、だれも気にしない。|有个孩子数树，数出四十棵。数错了，没有人计较。',
  'The stone by the stream moved a little. It says it did not.|沢の石がすこし動いた。本人は動いていないと言う。|溪边那块石头挪了一点，它自己不承认。',
  'The spider has taken down its web to wash the dew off.|クモが、露を落とすといって網をたたんだ。|蜘蛛把网收了，说要抖抖露水。',
  'An acorn fell on the hedgehog. Both are resting.|どんぐりがハリネズミに落ちた。どちらも休んでいる。|一颗橡子砸了刺猬，双方都在休息。',
  'The wind read the whole wood aloud and lost its place.|風が森をはじめから声に出して読み、とちゅうでわからなくなった。|风把整片林子念了一遍，念串行了。',
  'The worms held a meeting. It is still going on, in two halves.|ミミズが会議をひらいた。いまも、半分ずつつづいている。|蚯蚓开会，还没开完，分成两头在开。',
  'A fox slept against the lime. The lime did not move all night, which was easy.|キツネがシナノキにもたれて眠った。シナノキは朝まで動かなかった。得意なことだ。|狐狸靠着椴树睡了一夜，椴树一动没动，这个它拿手。',
  'The ferns have opened. They would like it noted that they were first.|シダがひらいた。いちばんのりだと書いておいてほしいそうだ。|蕨菜展开了，请大家记住，是它先开的。',
  'Someone carved a heart into a dead log. The log is flattered.|だれかが、たおれた木にハートを彫った。木はまんざらでもない。|有人在枯木头上刻了颗心，木头挺受用。',
  'The pond froze for one night, to see what it was like.|池が一晩だけこおった。ためしに、だそうだ。|池塘冻了一夜，说是想试试。',
  'The owl asks who. It has been told many times.|フクロウが「だれ」と聞く。何度も教えたのに。|猫头鹰又问“谁”。跟它说过好多回了。',
  'A leaf took four minutes to come down. A new record for the beech.|葉が一枚、落ちるのに四分かかった。ブナの新記録。|有片叶子落了四分钟才到地，水青冈的新纪录。',
  'The ants have closed the road by the stump. No reason was given.|アリが切り株の前の道をとめた。理由は言わない。|蚂蚁把树桩那条路封了，没说为什么。',
  'Rain is expected. The moss has been ready since Tuesday.|雨になりそうだ。コケは火曜日から待っている。|快下雨了，苔藓从星期二就准备好了。',
  'A deer drank from a footprint. It was its own.|シカが足あとの水を飲んだ。自分の足あとだった。|鹿喝了一个脚印里的水，是它自己踩的。',
  'The cuckoo is looking for a flat. Not to pay for it, it says.|カッコウが家をさがしている。払う気はないそうだ。|布谷鸟在找房子，说不打算付钱。',
  'The birch was quiet for one hour. Three neighbours asked if it was well.|シラカバが一時間だまっていた。ご近所が三本、具合を聞きにきた。|白桦有一个钟头没说话，三家邻居来问它是不是病了。',
  'The stream found a shorter way and does not like it. It has gone back.|沢が近道を見つけたが、気に入らず、もどった。|小溪找到一条近路，不喜欢，又绕回去了。',
  'Two beetles are arguing about who owns the dark.|甲虫が二匹、暗がりはどちらのものかで言いあっている。|两只甲虫在争黑影子归谁。',
  'A bell was heard from the village. The fir counted along and got one more.|村の鐘がきこえた。モミもいっしょに数え、ひとつ多かった。|听见村里敲钟。冷杉跟着数，多数了一下。',
  'The blackberries say they are ready. The thorns say they are not.|キイチゴは、もういいよと言う。とげは、まだだよと言う。|黑莓说可以摘了，刺说不行。',
  'Something large walked past above and hummed.|上を、何か大きなものが鼻歌をうたって通った。|上头走过去一个很大的东西，还哼着歌。',
  'The mole found the river. It asks for the way back.|モグラが川に着いた。帰り道を聞いている。|鼹鼠到河边了，现在打听怎么回去。',
  'First frost. The spider is proud of its web and has told no one, so that everyone should notice.|初霜。クモは網が自慢だが、だまっている。気づいてほしいからだ。|头一场霜。蜘蛛的网好看极了，它不说，等大家自己发现。',
  'The mitten on the path has been collected. The beetle would like a word.|道の手ぶくろを、だれかが取りにきた。甲虫が話があるそうだ。|那只手套被人捡走了，甲虫想找他谈谈。',
  'It snowed, but only in the tops. Down here it is a rumour.|雪が降った。こずえだけに。下ではうわさになっている。|下雪了，只下在树梢上。底下的都是听说。',
  'A seed nobody remembers has opened. The maple says never mind.|だれもおぼえていない種が、芽を出した。カエデは、かまわないと言っている。|有颗谁也不记得的种子发了芽，枫树说不要紧。',
  'No news today. The wood says that is the good kind.|きょうは何もない。森は、それがいちばんだと言う。|今天没有消息。林子说，这就是好消息。',
];
