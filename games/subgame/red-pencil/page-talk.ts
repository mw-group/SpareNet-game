// Case 3, the twelfth guest: what can be asked, and what everybody answers.
import type { Topic } from './types';

export const topics: Topic[] = [
  // ── Tomi ──
  { id: 't3_lamps', who: 'tomi', ask: ['The night of the lamps', 'ランプの夜のこと', '点灯的那一夜'], gives: ['s3_tomi'], says: [
    ['tomi', 'Eleven guests. The whole bus and not one more. I counted them in at the door.', '客は十一人。バスの分だけ、あとはいない。戸口であたしが数えたんだ。', '十一位客人，就是那一车人，一个也不多。是我站在门口数进来的。'],
    ['', 'She says the number a little too quickly. With her, numbers usually take their time.', '数を言うのが、少しだけ早い。この人の数は、いつもはもっとゆっくり出てくる。', '这个数字她说得快了一点。平时从她嘴里出来的数字，总是不慌不忙的。']] },
  { id: 't3_night', who: 'tomi', ask: ['Where were you tonight?', '今夜はどちらに？', '今晚您在哪儿？'], says: [
    ['tomi', 'Ask me something that can be answered with a number.', '数で答えられることを聞いとくれ。', '问点能用数字回答的吧。'],
    ['me', 'How many hours did you sleep?', '何時間、眠りましたか。', '您睡了几个小时？'],
    ['tomi', '...At my age one stops counting that.', '……この年になると、そいつは数えなくなるね。', '……到我这个年纪，这个就不数了。']] },
  { id: 't3_key', who: 'tomi', ask: ['The key to the glass door', 'ガラス戸の鍵', '玻璃柜的钥匙'], says: [
    ['tomi', 'On the nail behind the clock. Has been for fifty years. The whole house knows, and since yesterday I dare say every guest.', '時計の裏の釘だ。五十年そこにある。家の者はみんな知ってる。きのうからは、客もみんな知ってるだろうさ。', '挂在钟后面的钉子上，五十年都在那儿。家里人都知道。从昨天起，恐怕每位客人也都知道了。']] },
  { id: 't3_husband', who: 'tomi', need: ['x3_tomi'], ask: ['Your husband rang the bell', 'ご主人が鈴を鳴らしたんですね', '是您丈夫摇的铃'], says: [
    ['tomi*', 'Four hours, outside the door. I told him to change hands. He said the people out there were walking on the sound, and one does not change a floor under people\'s feet.', '四時間、戸の外でね。手を替えろと言ったのさ。そしたら、みんなは音の上を歩いてるんだ、足もとの床を替えられるか、って。', '在门外摇了四个小时。我叫他换换手。他说外头的人正踩着这声音走呢，哪有把人家脚底下的地板换掉的。'],
    ['tomi', 'He was not a man of many words. That was the longest sentence I ever got.', '口数の少ない人だった。あれがいちばん長い台詞だったよ。', '他是个话少的人。那是我从他嘴里听到的最长的一句话。']] },
  // ── Genji ──
  { id: 'g3_page', who: 'genji', ask: ['Do you know about the missing page?', 'なくなったページのことを', '那一页不见了，您知道吗？'], gives: ['s3_genji'], says: [
    ['genji', 'It was me.', 'おれだ。', '是我干的。'],
    ['me', 'I had not finished asking.', 'まだ聞きおわっていません。', '我还没有问完呢。'],
    ['genji', 'At two o\'clock I tore it out, with these hands, and burnt it in the stove. That is all. Close your book.', '2時に、この手でびりっと破って、かまどで燃やした。それだけだ。もう手帳をしまえ。', '两点钟，我用这双手把它撕下来，塞进炉灶烧了。就这么回事。合上你的本子吧。']] },
  { id: 'g3_breakfast', who: 'genji', ask: ['Is there breakfast?', '朝ごはんは？', '有早饭吗？'], says: [
    ['genji', 'Five in the morning is not breakfast. It is a mistake with an egg in it.', '朝の5時は朝飯じゃねえ。玉子の入った手ちがいだ。', '早上五点吃的不叫早饭，叫加了鸡蛋的差错。'],
    ['genji', '...Sit down. You have not eaten since the soup.', '……座れ。あの汁から何も食ってねえだろう。', '……坐下。你从那碗汤以后就没吃过东西。']] },
  { id: 'g3_knives', who: 'genji', need: ['x3_genji'], ask: ['May I look into your knife roll?', '包丁の巻き布を見ても？', '能看看您的刀卷吗？'], gives: ['s3_knives'], says: [
    ['genji', 'There. Seven knives and a whetstone, nothing else. The old one says "Seagull House". That was mine.', 'ほれ。包丁七本に砥石、ほかには何もねえ。古い一本に「かもめ亭」とある。おれの店だった。', '喏。七把刀，一块磨刀石，没别的。旧的那把刻着“海鸥亭”，那曾经是我的店。'],
    ['genji*', 'I came up here with one knife. The other six are from her. One every fifth New Year. She never said what for.', 'ここへ来たときは一本だった。あとの六本は、おかみがくれた。五年に一本、正月に。何の礼かは、一度も言わねえ。', '我上山来的时候只有一把。另外六把是老板娘给的，每隔五年，过年时给一把。为了什么，她从来没说过。']] },
  { id: 'g3_tune', who: 'genji', need: ['x3_genji'], ask: ['What do you hum when you cook?', '料理のとき、何をうたうんですか', '您做菜时哼的是什么？'], says: [
    ['genji*', 'I don\'t hum. ...It is what one hums to a child so that it does not fall asleep in the cold.', 'うたわねえ。……ありゃあ、寒いところで子どもを寝かせねえための節だ。', '我不哼歌。……那是在冷天里哼给孩子听，不让孩子睡着的调子。']] },
  // ── Dobashi ──
  { id: 'd3_bus', who: 'dobashi', ask: ['The bus in the blizzard', '吹雪のバスのこと', '暴风雪里的巴士'], gives: ['s3_dobashi'], says: [
    ['dobashi', 'Before my time, I\'m afraid. I joined the line that spring, when everything had melted.', 'あいにく、わたしの入る前でして。入社はその年の春、雪がすっかり解けてからです。', '可惜，那是我入职之前的事。我是那年春天雪化光了才来的。'],
    ['dobashi', 'Next question, please. Move right down inside.', 'つぎのご質問をどうぞ。中ほどまでお進みください。', '下一个问题，请。请往里走。']] },
  { id: 'd3_sleep', who: 'dobashi', ask: ['Did you hear anything tonight?', '夜中に何か聞きましたか', '夜里听到什么了吗？'], says: [
    ['dobashi', 'Only myself. Mr. Ishimori kindly kept a list. I am told I snored from one to half past four, with a transfer at three.', '自分のいびきだけです。石森さんがご親切に記録を。1時から4時半まで、途中3時に乗りかえがあったそうで。', '只听到我自己。石森先生好心做了记录：据说我从一点打呼噜打到四点半，三点还换乘了一次。']] },
  { id: 'd3_girl', who: 'dobashi', need: ['x3_dobashi'], ask: ['Does Ms. Minase know?', '水瀬さんは知っていますか', '水濑小姐知道吗？'], says: [
    ['dobashi*', 'That I am the boy who lost the road? No. She thanked me for the potatoes yesterday, and I nearly announced it.', '道を見失った車掌がわたしだと？いいえ。きのう、お芋のお礼を言われて、あやうく放送するところでした。', '知道我就是当年那个迷了路的小伙子？不知道。昨天她还为土豆谢我，我差一点就报站了。'],
    ['dobashi', 'She was so small. Her mittens were on a string round her neck, and she asked me whether snow gets tired.', 'こんなに小さくてね。ひものついた手袋を首にかけて、「雪はつかれないの」って聞くんです。', '她那时那么小，手套用绳子挂在脖子上，问我：雪会不会累？']] },
  // ── Ishimori ──
  { id: 'i3_books', who: 'ishimori', ask: ['The old guest books', '古い宿帳のこと', '那些旧登记簿'], gives: ['s3_ishi'], says: [
    ['ishimori', 'At ten last night Mrs. Kasai let me leaf through them. I count leaves; it is a habit of the trade. That winter\'s was complete.', 'ゆうべ十時、拝見いたしました。紙の数を数えるのは商売の癖でして。あの冬の一冊は、一枚も欠けておりませんでした。', '昨晚十点，葛西太太准鄙人翻看。数页数是这一行的毛病。那年冬天的一册，一页不缺。'],
    ['ishimori', 'I count, I do not read. Reading other people\'s names is a different trade, and a less honest one.', '数えるだけで、読みはいたしません。人さまの名を読むのは別の商売、しかも、あまり上品ではないほうの。', '鄙人只数，不读。读别人的名字是另一门行当，而且不那么体面。']] },
  { id: 'i3_bell', who: 'ishimori', ask: ['Have you seen the bell this morning?', '今朝、鈴を見ましたか', '今早您看过铃吗？'], gives: ['s3_bell'], says: [
    ['ishimori', 'A quarter of an hour ago. To say good morning. Inside there was nothing but its own old letters.', '十五分ほど前に。朝のごあいさつです。中には、もとからの古い文字のほか、何もございません。', '一刻钟前。算是道声早安。里面除了它自己的旧字，空无一物。'],
    ['me', 'What do the letters say?', '何と書いてあるんですか。', '那些字写的是什么？'],
    ['ishimori*', '"Here." Only that, all the way round. "Here, here, here." I have dealt in antiques for forty years, and I had to sit down.', '「ここ」と。それだけが、ぐるりと。「ここ、ここ、ここ」。この道四十年ですが、思わず座りこみました。', '“在这里”。只有这几个字，绕了整整一圈。“在这里，在这里，在这里”。鄙人干这行四十年，竟不由得坐了下来。']] },
  { id: 'i3_count', who: 'ishimori', need: ['newbook'], ask: ['Would you count these leaves?', 'この紙も数えてもらえますか', '能请您数数这本吗？'], gives: ['s3_count'], says: [
    ['ishimori', 'With pleasure. ...Forty-seven, forty-eight. And forty-nine.', '喜んで。……四十七、四十八。そして、四十九。', '乐意之至。……四十七，四十八。还有，四十九。'],
    ['ishimori', 'This paper maker binds forty-eight leaves, never more. One of them seems to have arrived rather late.', 'この紙屋の帳面は、必ず四十八枚。一枚だけ、遅れてお着きになったようで。', '这家纸铺的册子向来是四十八页，从不多订。其中一位，似乎来得晚了些。']] },
  { id: 'i3_sale', who: 'ishimori', ask: ['Nine o\'clock is close', 'もうすぐ九時ですね', '快九点了'], says: [
    ['ishimori', 'I have wound my watch very slowly this morning. It does not seem to help.', '今朝は、時計のねじをたいそうゆっくり巻きました。効き目はないようで。', '今早鄙人上表弦上得格外慢，看来并没有用。']] },
  // ── Nao ──
  { id: 'n3_night', who: 'nao', ask: ['Did you notice anything?', '何か気づいた？', '你注意到什么了吗？'], gives: ['s3_nao'], says: [
    ['nao', 'Me? I slept like a stone! From midnight until Mrs. Kasai called at half past four.', 'わたしですか？ぐっすりでした！12時から、4時半におかみさんに呼ばれるまで。', '我？我睡得像石头一样！从十二点一直睡到四点半老板娘喊人。'],
    ['nao', 'I didn\'t see anything, I didn\'t hear anything. No light. I mean, what light? Nobody said light.', '何も見てないし、何も聞いてないです。明かりなんて。え、明かりって何ですか？だれも言ってませんよね。', '什么都没看见，什么都没听见。什么灯光啊。我是说，哪来的灯光？没人提过灯光吧。'],
    ['', 'There is eraser dust on her sleeve.', '袖に、消しくずがついている。', '她的袖子上沾着橡皮屑。']] },
  { id: 'n3_exam', who: 'nao', need: ['study'], ask: ['Integrals at three in the morning', '夜中の3時に積分', '凌晨三点做积分'], says: [
    ['nao', 'It\'s the only time nobody needs hot water! And no. 5 was right, on the first try, I checked it four times.', 'お湯をたのまれないの、その時間だけなんです！それに五番、一発で合ってたんですよ。四回たしかめました。', '只有那个时候没人找我要热水！而且第五题我一次就做对了，我检查了四遍。'],
    ['nao', 'Mrs. Kasai says she only counts mistakes because somebody has to count the rest, too. I don\'t know what she means.', 'おかみさんが言うんです。失敗を数えるのは、残りも数えるためだって。どういう意味なんだろう。', '老板娘说，她数我的错，是因为剩下的那些也得有人数。我不明白是什么意思。']] },
  // ── Minase ──
  { id: 'm3_night', who: 'minase', ask: ['Your night', '今夜の記録', '您的这一夜'], gives: ['s3_minase'], says: [
    ['minase', '01:00 to 03:00, library, in front of the glass door. I looked at the back of that book for two hours.', '1時から3時、書庫、ガラス戸の前。あの一冊の背を、二時間見ていた。', '1点到3点，书房，玻璃柜前。我对着那本书的书脊看了两个小时。'],
    ['minase', 'It was whole. All its red knots faded alike. Then I went to bed. That was a mistake.', '無事だった。赤い結び目は全部、同じように色あせていた。それから寝た。失敗だった。', '它完好无损，红线结全都一样褪了色。然后我去睡了。那是个错误。'],
    ['minase', 'I want that page read aloud. Not hidden.', 'あのページを、声に出して読みたい。かくしたいんじゃない。', '我想让人把那一页念出来，不是藏起来。']] },
  { id: 'm3_man', who: 'minase', ask: ['The man who carried you', 'おぶってくれた人', '背您的那个人'], says: [
    ['minase', 'His coat was white. I thought he was made of snow. He smelled of onions.', '白い服だった。雪でできている人だと思った。玉ねぎのにおいがした。', '他穿着白衣服，我以为他是雪做的。他身上有洋葱味。'],
    ['minase', 'He said: do not sleep, count the lights. I counted nine. I have been counting ever since.', '「寝るな、明かりを数えろ」と言われた。九つ数えた。それからずっと、数えている。', '他说：别睡，数灯。我数到了九。从那以后，我一直在数。']] },
  { id: 'm3_if', who: 'minase', need: ['x3_tomi'], ask: ['And if he does not want to be found?', '見つかりたくない人だったら？', '如果他不想被找到呢？'], says: [
    ['minase*', '...Then I would like him to know that the girl did not fall asleep. That is all. He need not turn round.', '……それなら、あの子は眠らなかったと、それだけ伝えたい。ふり向かなくていい。', '……那我只想让他知道，那个女孩没有睡着。就这些。他不用回头。']] },
  // ── Taichi ──
  { id: 'c3_night', who: 'taichi', ask: ['Did you sleep well?', 'よく眠れた？', '睡得好吗？'], gives: ['s3_taichi'], says: [
    ['taichi', 'Grandma was asleep next to me the whole night. I was there the whole night, too. We both didn\'t get up at all.', 'ばあちゃんは、ひと晩じゅうとなりで寝てたよ。ぼくもずっといた。二人とも、一回も起きてない。', '奶奶整个晚上都睡在我旁边。我也整晚都在。我们俩一次都没起来过。'],
    ['me', 'I only asked whether you slept well.', 'よく眠れたか、聞いただけだよ。', '我只是问你睡得好不好呀。'],
    ['taichi', 'Oh. Yes. Did you?', 'あ。うん。……そっちは？', '哦，好。……你呢？']] },
  { id: 'c3_shoes', who: 'taichi', ask: ['Your shoelace is open', 'くつひも、ほどけてるよ', '你鞋带松了'], gives: ['s3_bow'], says: [
    ['taichi', 'I can\'t do knots. Mine come undone when I look at them. Nao ties my shoes, or Grandma does, with the double one.', 'むすぶの、にがて。ぼくのは見てるだけでほどける。なおちゃんか、ばあちゃんがやってくれる。ばあちゃんのは二重のやつ。', '我不会打结，我打的结看一眼就散了。奈绪帮我系，要不就是奶奶，奶奶打的是双结。'],
    ['taichi', 'Can you be a proofreader if you can\'t tie your shoes?', 'くつひもむすべなくても、校正になれる？', '不会系鞋带也能当校对吗？']] },
  { id: 'c3_hide', who: 'taichi', need: ['x3_taichi'], ask: ['Is it bad to hide something?', 'かくすのって悪いこと？', '藏东西是坏事吗？'], says: [
    ['taichi', 'I hid the bell so that it could stay. Maybe she hid the page so that somebody can stay.', 'ぼくは、鈴がここにいられるようにかくしたんだ。ばあちゃんも、だれかがここにいられるように、かくしたのかも。', '我把铃藏起来，是想让它留下。也许奶奶把那一页藏起来，是想让某个人留下。'],
    ['', 'You write that down. It is not a clue. You just do not want to lose it.', 'あなたはそれを書きとめる。手がかりではない。ただ、なくしたくなかった。', '你把这句话记了下来。它不是线索，你只是不想把它弄丢。']] },
];
