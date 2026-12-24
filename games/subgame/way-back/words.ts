// All texts, each language written by itself. {n} and {m} are numbers.
export type Line = [en: string, ja: string, zh: string];
const l = (en: string, ja: string, zh: string): Line => [en, ja, zh];
export const say = (t: Line, lang: string, n: string | number = '', m: string | number = ''): string => t[lang === 'ja' ? 1 : lang === 'zh' ? 2 : 0].replace('{n}', String(n)).replace('{m}', String(m));

export const WORDS = {
  title: l('Leave Some for the Way Back', '帰りのぶんも置いていく', '留一半给回程'),
  sub: l('You can’t carry enough to get there. So carry some, leave it, and come back for more.', '一度では運べない。だから途中に置いて、もどって、また行く。', '一次背不动，就分几次。放下的每一份里，都有回来的那一天。'),
  start: l('Set off', '出発', '出发'), on: l('Go on', 'つづきから', '接着走'), roads: l('The roads', '道をえらぶ', '选一条路'), house: l('The house', 'ふもとの家', '山脚的屋子'), later: l('Those who come after', 'あとから来る人', '后来的人'),
  put: l('Put one down', 'ひとつ置く', '放一份'), take: l('Take one', 'ひとつ取る', '拿一份'), rest: l('Rest a day', '一日休む', '停一天'), undo: l('Back a day', '一日もどす', '退回一天'), again: l('Same trip', '同じ往復', '照上一趟'),
  load: l('Take it along', '荷物を持つ', '背上东西'), unload: l('Leave it here', '荷物をおろす', '先不背'),
  day: l('Day {n}', '{n}日め', '第 {n} 天'), days: l('{n} days', '{n}日', '{n} 天'), few: l('At best {n} days', 'いちばん早くて{n}日', '最少 {n} 天'), yours: l('You: {n}', 'あなた：{n}日', '你：{n} 天'), new: l('Not walked yet', 'まだ歩いていない', '还没走过'), shut: l('First the road before', 'ひとつ前の道から', '先走前一条'),
  bagIs: l('The bag holds {n}', '袋は{n}つ入る', '背包装 {n} 份'), sizeIs: l('{n} places', '{n}つぶん', '占 {n} 格'), windIs: l('Wind on day {n}', '大風：{n}日め', '大风：第 {n} 天'), calm: l('No wind', '風なし', '没有大风'),
  with: l('Taking along', '持っていくもの', '带一样'), none: l('Nothing', 'なし', '不带'), go: l('Set off', '出発', '出发'), left: l('Go on, day {n}', '{n}日めからつづき', '接着走，第 {n} 天'), fresh: l('From the start', 'はじめから', '从头来'),
  walk: l('One day, one meal. Tap where to go.', '一日歩けば、一食へる。行き先を押す。', '走一天，吃一份。点哪儿就走到哪儿。'),
  green: l('Green ground is there and back.', '緑の道なら、行って帰れる。', '绿的路，去得了也回得来。'),
  far: l('Yellow: you’d get there, not back. Leave two in the cave.', '黄色は、行けるが帰れない。洞にふたつ置こう。', '黄的是走得到、回不来。在山洞里放两份。'),
  back: l('Now home for a fresh bag.', '山のふもとへもどって、また詰めよう。', '回山脚，把背包重新装满。'),
  letter: l('Now with the letter. It’s all green.', 'こんどは手紙を持って。ぜんぶ緑。', '这回背上信。路全绿了。'),
  crow: l('Crows visit the ledge every seventh day and take one.', '岩棚には、七日ごとに烏がきて、ひとつ取る。', '石台上每七天来一次乌鸦，叼走一份。'),
  wind: l('Strong wind on day {n}. You’ll sit still and still be hungry.', '{n}日めは大風。動けなくても、腹はへる。', '第 {n} 天刮大风，走不了，还是会饿。'),
  windy: l('Too windy to walk today.', '今日は風が強くて歩けない。', '今天风大，走不了。'), hungry: l('Nothing left in the bag.', '袋がからっぽ。', '背包里没粮了。'), take1: l('Take one from the ground first.', 'まず、ここの袋をひとつ取ろう。', '先从这里拿一份。'), noroom: l('Nothing can be left here.', 'ここには置けない。', '这里放不住东西。'), full: l('The bag is full.', '袋がいっぱい。', '背包满了。'), full2: l('No more fits here.', 'ここはいっぱい。', '这里放满了。'), nothing: l('Nothing lies here.', 'ここにはなにもない。', '这里没有粮。'),
  yellow: l('You won’t get back from there. Go on? Tap again.', 'そこからは帰れない。行くなら、もう一度。', '到了那儿就回不来了。还去，就再点一下。'), dark: l('Not enough food to get there.', 'そこまでの食料がない。', '粮不够走到那儿。'),
  without: l('The load is still in the camp. Tap again to go without it.', '荷物がまだ、ふもとにある。このまま行くなら、もう一度。', '东西还在山脚。就这么去，再点一下。'),
  againHint: l('“Same trip” walks the last round once more.', '「同じ往復」で、さっきの道をもう一度。', '“照上一趟”，刚才那一趟再走一遍。'),
  boxWhere: l('Where shall the stone chest stand? Tap a place.', '石の箱をどこに置く？ 場所を押す。', '石箱放在哪儿？点一个地方。'),
  owes: l('Something is still missing on the road.', 'まだ、返していないぶんがある。', '路上还有没还上的粮。'),
  came: l('He put {n} down here.', 'あの人が、ここに{n}つ置いた。', '他在这里放了 {n} 份。'), took: l('He took his {n}.', 'あの人が、{n}つ持っていった。', '他拿走了 {n} 份。'), missed: l('He found too little. {n} must be put back.', 'あの人のぶんが足りない。{n}つ返そう。', '他来拿，不够了。要还上 {n} 份。'),
  home: l('{n} days. You crossed your own footprints {m} times.', '{n}日。自分の足あとを{m}回またいだ。', '{n} 天。你踩过自己的脚印 {m} 回。'),
  fetched: l('Three days. The mule was glad of the walk.', '三日だ。ろばは散歩だと思ってる。', '三天。骡子当是散步。'),
  pinCopper: l('In {n} days or fewer', '{n}日以内', '{n} 天以内'), pinGold: l('{n} days with nothing, never fetched', '道具なし、迎えなしで{n}日', '不带东西、没人来接，{n} 天'), pinSilver: l('{n} days with something along', '道具ひとつで{n}日', '带一样东西，{n} 天'),
  thanks: l('Thanks', 'お礼', '谢礼'), next: l('Go on', 'つぎへ', '继续'), toRoads: l('To the roads', '道をえらぶ', '回到选路'),
  pause: l('A short rest', 'ひとやすみ', '歇一会儿'), goOn: l('Go on', 'つづける', '接着走'), over: l('Start this road over', 'この道をはじめから', '这条路从头来'), leave: l('To the roads', '道をえらぶ', '回到选路'),
  give: l('For {n}', 'お礼{n}で', '{n} 份谢礼'), have: l('Yours', 'ある', '已有'), things: l('For the road', '道の道具', '路上用的'), rooms: l('For the house', '家のもの', '屋里用的'), tapRoom: l('Tap something in the room.', '部屋のものを押してみる。', '点一点屋里的东西。'),
  writing: l('Somebody is walking ahead of you…', 'だれかが、先に歩いている……', '有人走在你前面……'), said: l('What do you leave behind in the cave?', '洞に、なんと書いておく？', '在洞里留一句什么话？'),
  note: l('A note in the cave', '洞の書きつけ', '山洞里的字条'),
};
export type Word = keyof typeof WORDS;

/** The ten roads: name, what is carried, who waits, the note in the first cave, what is said at the door, and what is sent afterwards. */
export interface Place { name: Line; thing: Line; who: Line; note: Line; door: Line[]; gift: Line; about: Line }
export const PLACES: Place[] = [
  { name: l('Mill Slope', '粉ひきの坂', '磨坊坡'), thing: l('a letter', '手紙', '一封信'), who: l('The two at the mill', '粉ひきのきょうだい', '磨坊的姐弟'), note: l('Left over. For whoever comes next.', 'あまったぶん。あとから来る人へ。', '多出来的，给后来的人。'),
    door: [l('It’s from our aunt. She lives an hour away.', 'おばさんからだ。歩いて一時間のところに住んでる。', '是姑妈寄的。她住得离我们一个钟头。'), l('She says we never visit.', '「ちっとも会いにこない」だって。', '她说我们从来不去看她。')], gift: l('A bag of flour', '小麦粉の袋', '一小袋面粉'), about: l('Finely ground. They argued about whose it was, so it has two names on it.', 'よくひいてある。どちらの粉かでもめて、名前がふたつ書いてある。', '磨得很细。姐弟俩争是谁磨的，袋上写了两个名字。') },
  { name: l('Two Springs', 'ふたつ泉', '两眼泉'), thing: l('a pump handle', 'ポンプの取っ手', '水泵的把手'), who: l('The old one at the spring', '泉の番人', '看泉的老人'), note: l('The second spring tastes better. Drink there.', '二番めの泉のほうがうまい。飲むなら、あっちで。', '第二眼泉的水好喝。要喝到那儿喝。'),
    door: [l('Thirty years I’ve pulled that pump with a spoon.', '三十年、さじで動かしてきたんだ。', '三十年了，我一直拿勺子摇这个泵。'), l('Now what do I do with the spoon?', 'さて、このさじはどうしよう。', '那这把勺子拿来干什么呢。')], gift: l('A bent spoon', '曲がったさじ', '一把弯勺子'), about: l('“It has earned a rest.” It still stirs tea.', '「もう休ませてやってくれ」。お茶なら、まだまぜられる。', '“让它歇歇吧。”搅茶还能用。') },
  { name: l('Windgate', '風の口', '风口'), thing: l('a pair of glasses', '眼鏡', '一副眼镜'), who: l('The weather watcher', '風を見る人', '气象员'), note: l('Don’t trust the ledge. The crows can count to seven.', '岩棚はあてにするな。烏は七まで数えられる。', '石台靠不住。乌鸦会数到七。'),
    door: [l('I thought you were a goat. Then I thought you were two goats.', 'やぎかと思った。それから、二ひきのやぎかと。', '我以为你是羊，后来以为是两只羊。'), l('Oh. There are leaves on that tree.', 'おや。あの木、葉っぱがある。', '咦，那棵树有叶子。'), l('The fifth was windy. I wrote it myself.', '{n}日めは大風。わたしが書いたんです。', '第五天有大风，是我写的。')], gift: l('A wind calendar', '風のこよみ', '一本风历'), about: l('Every windy day of next year, and a goat drawn on each page.', '来年の大風の日がぜんぶ。どの頁にも、やぎの絵。', '明年刮风的日子都在上头，每页画着一只羊。') },
  { name: l('Long Ridge', '長い尾根', '长梁'), thing: l('a fiddle string', '琴の弦', '一根琴弦'), who: l('The shepherd with the fiddle', '琴をひく羊飼い', '拉琴的牧羊人'), note: l('I heard music up here. Or I was hungry.', '音楽がきこえた。腹がへっていただけかもしれない。', '在这儿听见有人拉琴，也可能是饿的。'),
    door: [l('With three strings I knew nine songs.', '三本の弦で、九つ弾けた。', '三根弦的时候，我会九支曲子。'), l('With four… also nine. But listen to the ninth.', '四本でも……九つだな。だが、九つめを聴いてくれ。', '四根弦……还是九支。不过你听听第九支。')], gift: l('A curl of old string', '古い弦', '一圈旧琴弦'), about: l('Hung on the nail by the door. On windy days it knows one note.', '戸口の釘にかけてある。風の日は、ひと声だけ鳴る。', '挂在门边的钉子上，刮风天会响一个音。') },
  { name: l('Old Mine', '古い鉱山', '旧矿'), thing: l('a small stove', '小さな炉', '一只小炉子'), who: l('The couple at the mine', '鉱山の夫婦', '守旧矿的夫妻'), note: l('Heavy load? Go twice before you go once.', '荷が重いなら、一度で行くまえに二度行け。', '东西重，就先走两趟，再走那一趟。'),
    door: [l('A stove! He’ll stop putting his feet on me.', '炉だわ。これで、冷たい足をのせられずにすむ。', '炉子来了，他总算不用拿脚贴着我了。'), l('I’ll miss it.', 'ちょっと、さみしいな。', '我倒有点舍不得。')], gift: l('A lump of ore', '鉱石のかけら', '一块矿石'), about: l('No silver in it. “But it looks as if.”', '銀は入っていない。「でも、入っていそうでしょう」', '里头没有银子。“可是看着像有。”') },
  { name: l('Twin Caves', 'ふたご洞', '双洞'), thing: l('a pane of glass', '窓ガラス', '一块窗玻璃'), who: l('The one who paints windows', '窓を描く人', '画窗的人'), note: l('Near cave for the carrier. Far cave for the messenger. Both are you.', '近い洞は運ぶ人へ、遠い洞は届ける人へ。どちらも自分だが。', '近的洞留给搬粮的，远的洞留给送信的。两个都是自己。'),
    door: [l('I’ve been painting the view on the wall.', '壁に、景色を描いてたんだ。', '我一直把外面画在墙上。'), l('…Mine had more sun.', '……わたしの絵のほうが、晴れてるね。', '……我画的那个太阳大一些。')], gift: l('A painted window', '描いた窓', '一扇画出来的窗'), about: l('The old view. The weather in it is always good.', 'まえの景色。いつでもいい天気。', '原来那片风景，天气一直很好。') },
  { name: l('Sea of Stones', '石の海', '石海'), thing: l('seed potatoes', '種いも', '一筐种子土豆'), who: l('The retired cook', '引退した料理人', '种土豆的退伍厨师'), note: l('My bag is lighter than I remember. Did I count this one already?', '袋が、思ったより軽い。これ、もう数えたかな。', '背包比我记得的轻。这一份是不是数过了？'),
    door: [l('Cooked for four hundred, every day. Now for one.', '毎日四百人ぶん作ってた。いまは、ひとりぶん。', '以前一天做四百个人的饭，现在做一个人的。'), l('I still make too much. Sit down.', 'それでも作りすぎる。まあ、すわれ。', '还是老做多。坐吧。')], gift: l('Forty potatoes', 'じゃがいも四十個', '四十个土豆'), about: l('“Just a few,” says the slip.', '「ほんの少しですが」と書いてある。', '附的条子上写着“一点点”。') },
  { name: l('Broken Bridge', '落ちた橋', '断桥'), thing: l('a winch', '巻き上げ機', '一架绞盘'), who: l('The two mending the bridge', '橋をなおす母と娘', '修桥的母女'), note: l('Writing this in the dark. Hope it says what I think.', '暗くて書いている。思ったとおりの字ならいいが。', '摸着黑写的，但愿写的是我想的那几个字。'),
    door: [l('Mother says a week. She said that at midsummer.', '母さんは「一週間」って。夏至にも、そう言ってた。', '我妈说一个礼拜。夏至那天她也这么说。'), l('It’s a different week.', 'あれは、べつの一週間よ。', '那是另一个礼拜。')], gift: l('A bridge bolt', '橋のボルト', '一颗桥上的螺栓'), about: l('One was left over. They’re looking for where it belongs.', 'ひとつあまった。どこのぶんか、いま探しているそうだ。', '多出来的一颗。她们还在找它该在哪儿。') },
  { name: l('Salt Lake', '塩の湖', '盐湖'), thing: l('a cat', 'ねこ一匹', '一只猫'), who: l('The child at the salt lake', '湖のほとりの子', '盐湖边的孩子'), note: l('Too tired to count. I’ll leave the counting here.', 'もう数えられない。数えるのは、ここに置いていく。', '累得数不动了。数数这件事，先搁在这儿。'),
    door: [l('I asked for a cat with four white feet.', '足の白いねこを、たのんだの。', '我要的是四只脚都白的猫。'), l('It has three. It’s better.', 'この子は三本だけ。このほうがいい。', '它只有三只白的。这样更好。')], gift: l('A drawing of the cat', 'ねこの絵', '一张猫的画'), about: l('All four feet are white. The cat has been in the salt.', '足は四本とも白い。塩の上を歩いたんだって。', '画上四只脚都是白的，它踩了盐。') },
  { name: l('Cloudtop Station', '雲の上の駅', '云顶站'), thing: l('a new clock', '新しい時計', '一只新的钟'), who: l('The clock keeper', '時計の番人', '守钟人'), note: l('…enough to arrive.', '……着くだけは、ある。', '……够走到。'),
    door: [l('So you found my notes. My hand got worse, didn’t it.', '書きつけを見つけたのか。だんだん、字がひどくなったろう。', '你看见那些字条了。越写越难看吧。'), l('I had enough to arrive. I’d forgotten the other half.', '着くだけのぶんはあった。もう半分を忘れてたんだ。', '我带的够走到，忘了另外一半。'), l('It’s a good place to have forgotten it.', '忘れるには、いいところだよ。', '忘在这种地方，也不坏。'), l('Leave what’s over. Someone always miscounts.', 'あまったら置いていけ。かならず、だれかが数えまちがう。', '多的就留下吧，总有人算错。')], gift: l('The old clock', '古い時計', '那只旧钟'), about: l('It runs a day behind. He says that’s how he likes it.', '一日おくれている。それが好きなんだそうだ。', '慢了一天。他说他就喜欢这样。') },
];
export const GOODS: Record<string, { name: Line; text: Line }> = {
  whistle: { name: l('Whistle', '呼び笛', '哨子'), text: l('Being fetched no longer costs three days more.', '迎えにきてもらっても、よけいな三日がかからない。', '被接回来时，不再多花三天。') },
  box: { name: l('Stone chest', '石の箱', '石箱'), text: l('Stands where you like, one meal in it. Crows can’t open it.', '好きなところに置ける。はじめに一食入り。烏にもあけられない。', '放在你选的地方，里头先有一份粮，乌鸦叼不走。') },
  tent: { name: l('Tent', 'テント', '帐篷'), text: l('Two meals keep anywhere, and windy days cost none.', '道のどこでもふたつ置ける。大風の日は、へらない。', '路上每处都能放两份，大风天不吃粮。') },
  bag: { name: l('Big bag', '大きな袋', '大背包'), text: l('Holds one more.', 'もうひとつ入る。', '多装一份。') },
};
/** What the house gets, and what is there to say about it. */
export const ROOM: { name: Line; text: Line }[] = [
  { name: l('Lamp', 'ランプ', '油灯'), text: l('Can be seen from the first cave, if one knows where to look.', '一つめの洞からも見える。どこを見るか知っていれば。', '从第一个山洞能看见它，得知道往哪儿看。') },
  { name: l('Kettle', 'やかん', '水壶'), text: l('Boils exactly when somebody sits down.', 'だれかが腰をおろすと、ちょうどわく。', '总在有人刚坐下的时候开。') },
  { name: l('Curtain', 'カーテン', '窗帘'), text: l('It was meant to be blue all over. The dye was carried, too.', 'ぜんぶ青になるはずだった。染め粉も、運んできたから。', '本来要染成全蓝的。染料也是背上来的。') },
  { name: l('Shelf', '棚', '架子'), text: l('For things that come from up there.', '上から届いたものを、のせる棚。', '放上头寄来的东西。') },
  { name: l('Rug', '敷物', '地毯'), text: l('The first thing one’s feet ask about.', '足が、まっさきに会いたがる。', '回来以后，脚最先想到它。') },
  { name: l('Bench', '長いす', '长凳'), text: l('Room for two. The mule man sits at the end.', 'ふたりすわれる。迎えの人は、いつもはしっこ。', '坐得下两个人。赶骡子的总坐边上。') },
  { name: l('Map', '地図', '地图'), text: l('Drawn from memory, so it is mostly caves.', 'おぼえて描いたから、ほとんど洞ばかり。', '凭记性画的，所以差不多全是山洞。') },
  { name: l('Flower pot', '植木鉢', '花盆'), text: l('Watered every time you set off. It’s doing well.', '出かけるたびに水をやる。よく育っている。', '每次出门浇一回水，长得很好。') },
];
export const MULE: Line[] = [
  l('The mule man says nothing. He has brought soup.', '迎えの人はなにも言わない。汁を持ってきてくれた。', '赶骡子的人什么也没说，带了一壶汤。'),
  l('You count going. Nobody counts coming.', 'みんな行きは数える。帰りは数えない。', '去的路人人会算，回来的没人算。'),
  l('What’s up there stays up there. Nobody touches another man’s bag.', '置いたものはそのままだ。人の袋には、だれもさわらん。', '放在上头的还在上头，没人动别人的袋子。'),
  l('The mule knows this stone. It’s your stone by now.', 'ろばが、この石をおぼえた。もう、あんたの石だな。', '骡子认得这块石头了，算是你的石头。'),
  l('I had one like you. She’s a very good walker today.', 'あんたみたいなのがいたよ。いまじゃ、いちばんの歩き手だ。', '以前也有个你这样的，现在她走得最好。'),
  l('No hurry. I was going up anyway. I wasn’t, but still.', 'いいさ、ついでだ。ついでじゃないが、いいさ。', '不急，我正好上来。其实不正好，也不急。'),
];
/** What one can leave behind in a cave, and what the next one answers. */
export const LEFT: { said: Line; answer: Line }[] = [
  { said: l('Two are for you.', 'ふたつは、あなたに。', '有两份是给你的。'), answer: l('Took one. The other is for the next.', 'ひとつもらった。もうひとつは、つぎの人に。', '我拿了一份，另一份给下一个。') },
  { said: l('The view is better on the way back.', '景色は、帰りのほうがいい。', '回来的时候风景更好。'), answer: l('You were right about the view.', '景色のこと、ほんとうだった。', '风景的事，你说得对。') },
  { said: l('Count the days, not the steps.', '歩数じゃなくて、日を数えて。', '数日子，别数步子。'), answer: l('Counted both. Now I’m tired twice.', '両方数えた。二倍つかれた。', '两样都数了，累了两回。') },
  { said: l('Sorry about the crumbs.', 'パンくず、ごめんなさい。', '对不起，掉了些渣。'), answer: l('A mouse says thank you.', 'ねずみが、ありがとうって。', '有只老鼠说谢谢。') },
  { said: l('Sit down for a moment.', 'ちょっと、すわっていって。', '坐一会儿再走吧。'), answer: l('Sat down for a day. It was windy.', '一日すわってた。大風だったから。', '坐了一整天，刮大风。') },
  { said: l('Somebody was glad of this.', 'これで助かった人がいる。', '有人靠这个走回来了。'), answer: l('Somebody is, again.', 'また、ひとり助かった。', '又有一个。') },
];
/** What the note on such a road says about the food: give back, wrong place, two days ahead. */
export const ASKS: { name: Line; note: Line }[] = [
  { name: l('Give it back', '借りたら返す', '还得上'), note: l('Use what you need. When you’re done, as much should lie here as before.', '使っていい。終わったとき、もとの数だけあればいい。', '尽管用。走完的时候，这里的粮和原来一样多就行。') },
  { name: l('Wrong place', '置きまちがい', '放错了'), note: l('I put it in the wrong cave. The numbers on the stones say how it should be.', '洞をまちがえて置いた。石に書いた数が、ほんとうの数。', '我放错洞了。石头上写的数，才是该放的。') },
  { name: l('Two days ahead', '二日まえの人', '前后脚'), note: l('I’m just ahead of you. My days are in your calendar. Borrow, but be back before me.', 'すこし先を歩いている。わたしの来る日は、こよみに。借りていいが、それまでに返して。', '我走在你前面一点，哪天到哪儿写在日历上。可以借，赶在我来拿以前放回去。') },
];
export const CLOSING: Line = l('There are two bags in the cave. One isn’t yours.', '洞に袋がふたつ。ひとつは、あなたのじゃない。', '洞里有两袋粮，有一袋不是你的。');
