// Bramblepost, the words of the fourth land, the High Pass. Only text; land, rules and order stand elsewhere.
//
// The land's story: in a storm ten years ago Halvar stopped the cable, with the post in cabin four, half way over. He may only start
// it again when the far side answers. The far side has rung every evening since; the bell line is overgrown, and he hears nothing.
//
// Who        letter from                               heart in the way of                to be seen when it is broken
// halvar     Birger, who keeps the far end             the bell line on the crooked mast  the cabins run by themselves, all day
// signe      Tobit (land 1): no flour                  the spring under the bakery        smoke from the oven, no snow on the roof; with thanks-tobit crates before the door
// tove       no name; it is Halvar's voice             the foot of the sledge slope       the sledge stands at the top of the slope and can be ridden, if there is time for it
// postman    Jorun, to the courier after her: the player. He is Tove's snowman and holds the letter out; it is not in the bag.
//
// Nobody says that the sledge was Halvar's. The signs are the word "departure" in the letter and what he asks in tove-after.
//
// Which key when, beyond the usual early / letter / ask / thanks / after:
//   halvar-1, halvar-2     first meeting, then until the post bag is found (in place of halvar-early)
//   signe-after-tobit      in place of signe-after when thanks-tobit is done in land 1
//   postman-letter         at the first meeting, whenever that is; afterwards postman-after

import type { Line } from './words';

export const TALK4: Record<string, Line[]> = {
  'halvar-1': [
    ['The 10:15 is delayed. All passengers are asked to remain calm. (He looks round.) The passenger is asked to remain calm.', '10 時 15 分発は遅れております。お客さま方は落ち着いてお待ちください。（あたりを見回す。）お客さまは、落ち着いてお待ちください。', '10 点 15 分的车晚点。请各位乘客保持镇定。（他看看四周。）请这位乘客保持镇定。'],
    ['The post is in cabin four, and cabin four hangs half way over. I stopped the cable in the storm. The rule says: no start without an answer from the far side.', '郵便は四号車の中、四号車は途中で宙づりです。嵐で索道を止めました。規則では、向こう側の返事なしに動かすことはできません。', '邮件在四号车厢里，四号车厢挂在半路上。暴风雪那天我停了索道。规定写着：对面没有回应，不得开动。'],
    ['By hand it is allowed. Each lever moves the cabins on by one stretch. Then from roof to roof. The rules advise being afraid of it.', '手動なら認められています。レバー一本で、車両が一区間ずつ進みます。あとは屋根から屋根へ。規則では、怖がることが推奨されています。', '手动可以。每根拉杆能让车厢往前挪一段。然后从车顶跳到车顶。规定建议您感到害怕。'],
  ],
  'halvar-2': [['Three levers, one stretch each. If a cabin stands badly, pull again. Cabin four is the one with the snow on it. They all have snow on them. The one with the most.', 'レバーは三本、一本で一区間です。車両の位置が悪ければ、もう一度引いてください。四号車は雪の積もった車両です。どれも積もっていますね。いちばん積もった車両です。', '三根拉杆，一根管一段。车厢停得不好就再拉一次。四号车厢就是有雪的那节。都有雪。雪最多的那节。']],
  'halvar-letter': [
    ['From the far side. “Halvar, every evening at six I ring three times. That means: I am here. You do not ring back. If you have gone home, then ring once, so that I know. Birger.”', '向こう側からです。「ハルヴァル、毎晩六時に鐘を三つ鳴らしている。ここにいる、という意味だ。返事がない。家へ帰ったのなら、一つだけ鳴らしてくれ。ビルゲル」', '是对面寄来的。“哈尔瓦，我每晚六点敲三下铃，意思是：我在。你一直没回。你要是回家了，就敲一下，好让我知道。比格。”'],
    ['Every evening. And I have entered him as delayed. (He takes out a book, looks at it, and puts it away again.)', '毎晩。それを私は、遅延として記録していました。（帳面を取り出し、眺めて、またしまう。）', '每天晚上。我却一直给他记着“晚点”。（他掏出本子看了看，又收了回去。）'],
    ['The bell line runs over the crooked mast on the ridge. Something has grown round it up there, and it beats. I had taken it for the wind.', '鐘の線は、尾根の傾いた支柱を通っています。上で何かが巻きついて、脈を打っている。風の音だと思っていました。', '铃线从山脊上那根歪柱子过。上面有东西缠住了它，还一跳一跳的。我一直当是风声。'],
  ],
  'halvar-ask': [['The crooked mast. The wind carries one up. For the way down the company accepts no liability.', '傾いた支柱です。上りは風が運んでくれます。下りについて、当社は責任を負いかねます。', '就是那根歪柱子。上去有风送您。至于下来，本公司概不负责。']],
  'halvar-thanks': [
    ['Six o’clock. I rang three times. (He lifts his hand: quiet. Then he lifts one finger, and a second, and a third.)', '六時です。三つ鳴らしました。（手を上げる。静かに。それから指を一本、二本、三本と立てる。）', '六点整，我敲了三下。（他举起手，示意安静。然后竖起一根手指，两根，三根。）'],
    ['The 10:15 leaves at 10:15. I had to look up how one announces that. Please take this, it is the refund.', '10 時 15 分発は、10 時 15 分に発車します。この案内の仕方は、調べ直しました。こちらは払い戻しです。', '10 点 15 分的车，10 点 15 分开。这话怎么报站，我还得现查。这个您拿着，是退款。'],
  ],
  'halvar-after': [['We do not talk, Birger and I. We ring. Yesterday he rang four times. There is no such signal. I believe it was a joke.', 'ビルゲルとは話しません。鳴らすだけです。きのうは四つ鳴りました。そんな合図はありません。冗談だったのだと思います。', '我和比格不说话，只敲铃。昨天他敲了四下。没有这种信号。我想，他是在开玩笑。']],

  'signe-early': [
    ['In with you, and shut the door, warmth is dear. Bread? There is turnip bread. The flour stopped coming, so I bake what there is.', '入った入った、戸は閉めて。暖かさは高いんだから。パン？カブのパンならあるよ。小麦粉が来なくなったから、あるもので焼いてるの。', '快进来，把门关上，暖气可贵着呢。面包？有萝卜面包。面粉不来了，我就有什么烤什么。'],
    ['One gets used to it. (She tastes a corner.) No.', '慣れるものよ。（端をかじる。）慣れないね。', '吃着吃着就习惯了。（她尝了一小角。）没有。'],
  ],
  'signe-letter': [
    ['“Dear Signe, the mill stands still. There will be no flour until it turns. Do not be cross, and keep my little brother busy for me. Tobit.”', '「シグネさん、風車が止まりました。また回るまで、粉は送れません。怒らないでください。弟をよろしく。使ってやってください。トビト」', '“西格妮：磨坊停了，转起来之前都没有面粉。别生气。我弟弟就拜托你了，给他找点活干。托比特。”'],
    ['Ten years long I have kneaded a curse on that man into every loaf. No wonder they never rose.', 'この十年、どのパンにもあの人への悪口をこね込んできたのよ。道理で膨らまないわけだ。', '整整十年，我揉每个面包都要骂那人一句。难怪一直发不起来。'],
    ['Now there is a heart in the spring under the house. Ice in the bucket, ice in the oven. Have you ever seen an oven with icicles? Go on, look inside.', '今は家の下の泉に心臓がいてね。桶に氷、かまどにも氷。つららの下がったかまど、見たことある？ほら、のぞいてごらん。', '现在屋子底下的泉眼里有颗心。水桶结冰，炉子也结冰。你见过挂冰溜子的烤炉吗？来，往里瞧瞧。'],
  ],
  'signe-ask': [['The spring comes out under the ice, just below the house. Paper owls sit there. They steal my recipes. Good luck to them.', '泉は家のすぐ下、氷のところから湧いてる。紙のフクロウがいるよ。うちのレシピを盗むの。作れるもんなら作ってごらん。', '泉眼就在屋子下面，冰底下冒出来的地方。那儿蹲着纸猫头鹰，专偷我的食谱。让它们偷去，看它们做不做得出来。']],
  'signe-thanks': [
    ['Hear that? The snow is sliding off the roof! I am standing here in my shirt sleeves. In my shirt sleeves!', '聞こえる？屋根の雪が滑り落ちてる！私、腕まくりしてるのよ。腕まくり！', '听见没有？屋顶的雪在往下滑！我现在卷着袖子呢。卷着袖子！'],
    ['The first tray is for you. It is turnip. I know. Take the stamps as well, then it does not weigh so heavily.', '最初の一枚はあんたの分。カブだけど。わかってる。切手もつけるから、それで勘弁して。', '头一炉归你。是萝卜的，我知道。邮票也拿上，就当是赔礼。'],
  ],
  'signe-after': [['If you come past that mill one day: tell him I have stopped cursing. Well, on Sundays.', 'いつかあの風車のそばを通ったら、もう悪口は言ってないって伝えて。まあ、日曜はね。', '哪天你路过那座磨坊，就跟他说，我不骂了。嗯，星期天不骂。']],
  'signe-after-tobit': [
    ['Flour! Real flour, a whole cabin full! Here, taste. Do not say anything. Chew.', '小麦粉よ！本物の粉が、車両いっぱい！ほら、食べて。何も言わないで。噛んで。', '面粉！真正的面粉，满满一车厢！来，尝尝。别说话，嚼。'],
    ['And the boy is gone. Ten years he looked down the road every morning. Then came the word that the mill turns, and he ran. With my good rolling pin.', 'あの子は行っちゃった。十年、毎朝道を見下ろしてたの。風車が回ったって聞いたとたん、駆け出した。うちのいい麺棒を持ったままね。', '那小子走了。十年里天天早上往山下的路上望。一听说磨坊转了，撒腿就跑。还拿着我那根好擀面杖。'],
  ],

  'tove-early': [
    ['Are you the snow post? No. You are too warm. I have built a postman, so that some comes at last. He stands outside. He is never late.', '雪の郵便屋さん？ちがうね、あったかいもん。手紙が来るように、郵便屋さんを作ったの。外に立ってるよ。ぜったい遅刻しないんだ。', '你是雪邮差吗？不是，你太暖和了。我堆了个邮差，好让信能来。他站在外面，从来不迟到。'],
    ['The letter in his hand was there before he was. It was stuck on a post. I only built the man that goes with it.', '手に持ってる手紙は、先からあったの。棒に刺さってた。わたしは、手紙に合う人を作っただけ。', '他手里那封信，比他来得早。原本插在一根柱子上。我只是给信配了个人。'],
  ],
  'tove-letter': [
    ['“To the first child to be born up here.” That is me. I am also the second and the third.', '「この峠で最初に生まれる子へ」。わたしだ。二番目も三番目も、わたし。', '“给第一个在山上出生的孩子。”是我。第二个和第三个也是我。'],
    ['“Under the bench in the station there is a sledge. It pulls to the left. Departure: as soon as there is snow. From somebody who was also the only child up here.”', '「駅のベンチの下に、そりがあります。左へ曲がる癖があります。発車時刻：雪が積もりしだい。やはりここで、たった一人の子供だった者より」', '“车站的长椅底下有一架雪橇。它老往左偏。发车时间：一有雪就开。写信的人，当年也是山上唯一的孩子。”'],
    ['There is always snow! So it is leaving right now! Only there is a heart at the bottom of the slope, exactly on the left.', '雪ならいつもあるよ！じゃあ、もう発車だ！でも坂の下に心臓がいるの。ちょうど左側に。', '雪一直都有啊！那现在就发车！可是坡底下有颗心，正好在左边。'],
  ],
  'tove-ask': [['The long slope behind the houses. The ice boars sleep at the bottom. They do not like cheering. I have tried quiet cheering.', '家の裏の長い坂だよ。下で氷のイノシシが寝てるの。歓声がきらいなんだ。小さい歓声も試してみたけど、だめ。', '房子后面那道长坡。坡底睡着冰野猪。它们不喜欢欢呼。我试过小声欢呼，也不行。']],
  'tove-thanks': [
    ['Seven times down, and seven times into the same drift! It looks like me by now.', '七回すべって、七回おなじ雪だまりに突っ込んだ！もう、わたしの形になってる。', '滑了七次，七次都栽进同一个雪堆！现在那雪堆长得跟我一模一样。'],
    ['The stamps are for you. I was keeping them for when the post comes. And now it has.', '切手あげる。郵便が来たときのために、とっておいたの。だって、来たから。', '邮票给你。我一直留着，等邮件来的时候用。现在来了呀。'],
  ],
  'tove-after': [['I asked Halvar whose sledge that was. He said the rules do not provide for sledges. Then he asked if it still pulls to the left.', '誰のそりだったのって、ハルヴァルに聞いたの。規則にそりの項目はありません、だって。それから、まだ左へ曲がりますかって聞かれた。', '我问哈尔瓦那是谁的雪橇。他说，规定里没有雪橇这一条。然后他问我，它是不是还往左偏。']],

  'postman-letter': [
    ['(A postman made of snow. Very upright, he holds out a letter: “To whoever carries the bag after me.” That is you.)', '（雪でできた郵便屋さんが、背筋を伸ばして手紙を差し出している。「私の次に、かばんを持つ人へ」。あなたのことだ。）', '（一个雪做的邮差，站得笔直，把一封信递过来：“给在我之后背起邮包的人。”就是你。）'],
    ['“Change shoulders now and then. Nobody tells one that. The rest you will find out by yourself.”', '「ときどき、肩を替えて。誰も教えてくれないことだから。あとは自分でわかります」', '“背一阵就换个肩。这事没人会告诉你。别的你自己都会明白。”'],
    ['“For every letter I deliver, two new ones lie in the great hall. So I am going there to sort them, all of them. When that is done I will go home. It cannot take long.”', '「一通届けるたびに、大広間には二通増えます。だから行って、ぜんぶ仕分けてきます。終わったら家へ帰ります。長くはかからないはず」', '“我每送出一封，大厅里就多出两封。所以我去那儿，把它们全部分好。分完我就回家。用不了多久的。”'],
    ['“If you come past, knock loudly. I shall be busy. Jorun.”', '「近くまで来たら、強くノックしてください。忙しくしていると思うので。ヨルン」', '“你要是路过，敲门用力点。我大概正忙着。约伦。”'],
  ],
  'postman-after': [['(The postman holds out his empty hand. Somebody has put a mitten on it.)', '（郵便屋さんは、空になった手をまだ差し出している。誰かがミトンをはめてやったようだ。）', '（邮差还伸着那只空手。有人给它戴上了一只连指手套。）']],
};

export const WORDS4: Record<string, Line> = {
  'goal4-halvar': ['Go up to the cable station', '索道の駅へ登る', '上山到索道站去'],
  'goal4-cabins': ['Move the cabins with the three levers', '三本のレバーで車両を動かす', '用三根拉杆挪动车厢'],
  'goal4-four': ['From roof to roof to cabin four, and fetch the post bag', '屋根から屋根へ、四号車の郵便かばんを取る', '踩着车顶跳到四号车厢，取回邮包'],
  'goal4-letters': ['Deliver the letters from cabin four', '四号車の手紙を届ける', '把四号车厢里的信送到'],
  'goal4-gate': ['Glide from the pass to the gate and blow the horn', '峠から門まで凧で飛び、ラッパを吹く', '从隘口滑翔到大门前，吹响邮号'],
  post4Text: ['Three letters, frozen stiff: for Halvar, for Signe, and for “the first child to be born up here”.', '凍りついた手紙が三通。ハルヴァル、シグネ、そして「この峠で最初に生まれる子」宛て。', '三封信，冻得硬邦邦的：给哈尔瓦、西格妮，还有“第一个在山上出生的孩子”。'],
  lever: ['Pull the lever', 'レバーを引く', '拉动拉杆'], cabins: ['The cabins move on', '車両が進む', '车厢往前移动了'], sledge: ['Ride', '乗る', '坐上去'], cable4: ['The cable runs again', '索道が動きだした', '索道又开动了'],
  'box4-station': ['Cable station', '索道の駅', '索道站'], 'box4-hut': ['Bakery', 'パン屋', '面包房'], 'box4-slope': ['Sledge slope', 'そりの坂', '雪橇坡'], 'box4-mast': ['Crooked mast', '傾いた支柱', '歪柱子'], 'box4-saddle': ['Highest point', '峠のてっぺん', '最高点'], 'box4-fall': ['Frozen fall', '凍った滝', '冰瀑'], 'box4-gate': ['Pass gate', '峠の門', '隘口大门'],
  end4: ['Everything goes downhill from here', 'ここからは、下り坂', '从这儿开始都是下坡'],
  endText4: ['Below the clouds the land is red. In the middle of it stands a hall, and a lamp is burning in it.', '雲の下の土地は赤い。その真ん中に大きな館があり、灯がひとつともっている。', '云层下的土地是红色的。正中间立着一座大厅，里面亮着一盏灯。'],
  halvar: ['Halvar', 'ハルヴァル', '哈尔瓦'], signe: ['Signe', 'シグネ', '西格妮'], tove: ['Tove', 'トーヴェ', '托薇'], postman: ['Postman of snow', '雪の郵便屋さん', '雪邮差'],
};

/** Signs and finds: one box each. The remark before each says where it should stand. */
export const FINDS4: Record<string, Line> = {
  // The hall of the station.
  'read4-board': ['DEPARTURES. 10:15, far side: delayed by 10 years and 4 days. We apologise for the inconvenience.', '発車案内。10 時 15 分、向こう側行き：十年と四日遅れ。ご迷惑をおかけしております。', '发车时刻：10 点 15 分，开往对面，晚点十年零四天。给您带来不便，敬请谅解。'],
  // By the bell in the station.
  'read4-code': ['BELL SIGNALS. One: stop. Two: pull. Three: I am here.', '鐘の合図。一つ：止めろ。二つ：引け。三つ：ここにいる。', '铃声信号。一下：停。两下：拉。三下：我在。'],
  // The guest book, on the bench of the station.
  'read4-guests': ['The guest book. “One night. In the morning the bag was heavier than in the evening. Nobody had put anything in. J.”', '宿帳。「一泊。朝になると、かばんが前の晩より重かった。誰も何も入れていないのに。J」', '留言簿：“住了一晚。早上的邮包比前一晚重。谁也没往里放东西。J”'],
  // In or beside cabin four.
  'read4-four': ['CABIN 4. Passengers: none. Luggage: one post bag, one sausage. The sausage has been crossed out by a beak.', '四号車。乗客：なし。荷物：郵便かばん一つ、ソーセージ一本。ソーセージの項は、くちばしで消してある。', '四号车厢。乘客：无。行李：邮包一个，香肠一根。香肠那一项被鸟嘴划掉了。'],
  // The foot of any mast that one passes.
  'read4-mast': ['MASTS. Greased by: Halvar. Last greased: this morning. The grease is fresh.', '支柱。給油担当：ハルヴァル。前回の給油：今朝。油はまだ新しい。', '索道支柱。加油人：哈尔瓦。上次加油：今天早上。油还是新的。'],
  // Before the bakery.
  'read4-prices': ['TODAY. Turnip bread. Turnip cake. Turnips: sold out.', '本日のおすすめ。カブのパン。カブのケーキ。カブ：売り切れ。', '今日供应：萝卜面包，萝卜蛋糕。萝卜：售完。'],
  // The stone on the saddle.
  'read4-top': ['HIGHEST POINT. FROM HERE EVERYTHING GOES DOWNHILL. Scratched below it: “Except the way back. J.”', '「峠のてっぺん。ここからはすべて下り坂」。その下に引っかいた字。「帰り道以外は。J」', '“最高点。从此一路下坡。”下面刻着一行小字：“除了回去的路。J”'],
  // The string of flags.
  'read4-flags': ['Little flags, sewn from old envelopes. The stamps all look into the wind.', '古い封筒を縫い合わせた小さな旗。切手はどれも、風のほうを向いている。', '一串小旗，用旧信封缝的。邮票全都迎着风。'],
};

// To be seen, without words (models that are there):
// - Before the station three benches or crates in a row, swept clean of snow, and one track of boots that goes to the bell and back.
// - A row of snowmen up the pass, each one a little smaller towards the hut: Tove has practised.
// - At the top of the sledge slope two grooves in the snow that bend to the left.
// - On the saddle a cairn, and beside it a second, half built.
