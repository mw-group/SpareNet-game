// Case 2, the footprints from the storehouse: what can be asked, and what everybody answers.
import type { Topic } from './types';

export const topics: Topic[] = [
  // ── Tomi ──
  { id: 't2_dark', who: 'tomi', ask: ['Before the light failed', '停電の前のこと', '停电之前'], gives: ['s2_desk'], says: [
    ['tomi', 'From 7:15 to 7:38 Mr. Ishimori sat across my desk and beat down the price. He said "regrettably" eleven times.', '7時15分から38分まで、石森さんが帳場の向かいで値切ってた。「あいにく」を十一回。', '七点十五分到三十八分，石森先生坐在柜台对面砍价，说了十一次“遗憾”。'],
    ['tomi', 'Neither of us got up. A person who gets up has lost.', 'どっちも一度も立っちゃいない。先に立ったほうの負けだからね。', '我们俩谁也没起过身。谁先站起来谁就输了。']] },
  { id: 't2_valley', who: 'tomi', ask: ['So it was not the storm?', '嵐のせいではないと？', '不是暴风雪造成的？'], says: [
    ['tomi', 'At eleven the clouds went. You can see down to the village. Every window lit, sixty-two of them. Only we are dark.', '11時に雲が切れた。ふもとの村が見える。窓の明かりが六十二。暗いのはうちだけだ。', '十一点云散了，能看到山下的村子。六十二扇窗全亮着，只有我们是黑的。'],
    ['tomi', 'So nobody took the light from the pass. Somebody took it from me.', '峠の明かりが消えたんじゃない。だれかが、うちの明かりを消したのさ。', '所以不是山上没电，是有人拿走了我家的电。']] },
  { id: 't2_bath', who: 'tomi', need: ['t2_dark'], ask: ['Did you hear anything?', '何か聞こえましたか', '您听到什么了吗？'], gives: ['s2_song'], says: [
    ['tomi', 'The bath is behind the desk. From ten past seven until the light went, somebody sang bus stops in there. All fourteen, there and back.', '帳場の裏が風呂場だ。7時10分から停電まで、だれかがバス停をうたってた。十四か所、行きも帰りも。', '浴室就在柜台后面。从七点十分到停电，一直有人在里头唱巴士站名。十四站，去一遍回一遍。'],
    ['tomi', 'There is only one man who does that. He was flat on "Temple Gate".', 'そんな男は一人しかいないよ。「山門前」で音がはずれてた。', '会干这种事的男人只有一个。“山门前”那站他唱走了音。']] },
  { id: 't2_oil', who: 'tomi', need: ['box'], ask: ['Lamps instead of electricity', '電気よりランプのほうが安い？', '油灯比用电省钱？'], gives: ['s2_oil'], says: [
    ['tomi', 'You think I did it to save money? One evening of oil for nine lamps costs as much as six days of electricity. I have counted.', 'あたしが節約でやったとでも？九つともせば、一晩の油で電気六日分だ。勘定したよ。', '你以为是我为了省钱？九盏灯烧一晚的油，抵六天的电费。我算过。']] },
  { id: 't2_nine', who: 'tomi', need: ['x2_minase'], ask: ['The nine lamps', '九つのランプ', '九盏灯'], says: [
    ['tomi*', 'All nine have been lit twice. Tonight, and twenty-nine years ago.', '九つ全部ともしたのは二度だけ。今夜と、二十九年前だ。', '九盏全点亮，一共只有两回。今晚，还有二十九年前。'],
    ['tomi', 'That time a bus was stuck below the pass. My husband rang, and I put a lamp in every window. They came up through the snow in a line, holding a rope.', 'あのときはバスが峠の下で動けなくなった。うちの人が鈴を鳴らして、あたしは窓という窓にランプを置いた。みんな一本の綱につかまって、雪の中を上がってきたよ。', '那回一辆巴士困在岭下。我那口子摇铃，我在每扇窗里放一盏灯。他们抓着一根绳子，排成一行从雪里走上来。']] },
  // ── Genji ──
  { id: 'g2_key', who: 'genji', ask: ['The storehouse key', '蔵の鍵', '仓库的钥匙'], gives: ['s2_genji'], says: [
    ['genji', 'Hung on its hook by the back door all evening. I had it in view like a pan of hot oil.', 'ひと晩じゅう裏口の鉤にかかってた。揚げ鍋みてえに、目を離さなかったぞ。', '整个晚上都挂在后门的钩子上。我像盯油锅一样盯着它。'],
    ['', 'He says it rather loudly, for a man standing one step away.', 'すぐ目の前にいる人にしては、声が大きい。', '他就站在一步开外，嗓门却大得出奇。']] },
  { id: 'g2_time', who: 'genji', ask: ['Between seven and 7:40', '7時から停電まで', '七点到停电'], gives: ['s2_stove'], says: [
    ['genji', 'Washing up. From 7:15 to 7:33 Nao stood here with me and filled hot-water bottles. Spilled four times.', '洗い物だ。7時15分から33分まで、なおがここで湯たんぽに湯を入れてた。四回こぼした。', '洗碗。七点十五到三十三分，奈绪就在我旁边灌汤婆子，洒了四回。'],
    ['genji', 'The half-past weather came on, I wrote it down over her puddles. It is in the book.', 'その水たまりの上で、30分の天気を書いた。帳面にある。', '半点的天气预报，我是踩着她的水洼记下来的。本子上有。']] },
  { id: 'g2_dinner', who: 'genji', ask: ['Was everybody at dinner?', '夕食は全員いましたか', '晚饭大家都在吗？'], gives: ['s2_dinner'], says: [
    ['genji', 'Half past six. Eight plates went out, eight people ate, eight plates came back. All of you were there until seven.', '6時半だ。皿を八枚出して、八人食って、八枚戻った。7時まで全員いた。', '六点半。端出去八个盘子，八个人吃，收回来八个盘子。七点以前你们一个不少。'],
    ['genji', 'One plate had the carrots left on it. I know whose.', '一枚だけ、にんじんが残ってた。だれのかは知ってる。', '有一个盘子剩了胡萝卜。是谁的，我心里有数。']] },
  { id: 'g2_song', who: 'genji', need: ['oldphoto'], ask: ['Does anybody here hum?', 'ここで鼻歌をうたう人は？', '这里有谁爱哼歌？'], says: [
    ['genji*', '...Who wants to know?', '……だれが知りたがってる。', '……谁想知道？'],
    ['genji', 'Kettles hum. Drains hum. Ask the kettle.', 'やかんは鳴る。排水口も鳴る。やかんに聞け。', '水壶会哼，下水道会哼。你去问水壶。']] },
  // ── Dobashi, peeling potatoes ──
  { id: 'd2_night', who: 'dobashi', ask: ['Between seven and 7:40', '7時から停電まで', '七点到停电'], gives: ['s2_dobashi'], says: [
    ['dobashi', 'From seven until the lights went out I sat in my bus, heater on, cap on.', '7時から停電まで、バスの運転席におりました。ヒーターをつけて、帽子もかぶって。', '从七点到停电，我一直坐在我的巴士里，开着暖气，戴着帽子。'],
    ['dobashi', 'A driver does not leave his vehicle alone. It gets lonely, you know. Mind the bucket, please.', '運転手は車を一人にしないものです。さびしがりますからね。足もとのバケツにご注意ください。', '司机不能让车子孤零零的，它会寂寞的。请当心脚下的桶。']] },
  { id: 'd2_potato', who: 'dobashi', ask: ['Potatoes, Mr. Dobashi?', 'お芋ですか、土橋さん', '在削土豆啊'], says: [
    ['dobashi', 'Forty-one down, and Mr. Genji says we are not even at the first stop.', '四十一個むきました。源さんに言わせると、まだ始発も出てないそうです。', '削了四十一个。源师傅说，连始发站都还没开出去呢。'],
    ['dobashi', 'It was a very good custard. I regret nothing. I regret a little.', 'でも、いいプリンでした。悔いはありません。……少しあります。', '那真是个好布丁。我不后悔。……有一点后悔。']] },
  { id: 'd2_line', who: 'dobashi', need: ['x2_dobashi'], ask: ['The line will be closed?', '路線がなくなるんですか', '这条线要停运？'], says: [
    ['dobashi*', 'On the last of March. Twenty-nine years ago I began on this line as a conductor boy, and in spring I shall turn the sign to "Out of service" myself.', '三月いっぱいで。二十九年前、車掌の見習いで乗ったのがこの路線です。春には、自分の手で「回送」の札にします。', '到三月底。二十九年前，我就是在这条线上当见习售票员的。开春以后，我要亲手把牌子翻成“停止载客”。'],
    ['dobashi', 'Please do not tell the others yet. They would all be nice to me, and then I could not hold my face.', 'みなさんには、まだ内緒で。やさしくされると、顔がもたないので。', '先别告诉大家。他们一对我好，我这张脸就绷不住了。']] },
  { id: 'd2_store', who: 'dobashi', need: ['box'], ask: ['Who opened the storehouse?', '蔵を開けたのは？', '仓库是谁打开的？'], says: [
    ['dobashi', 'Mr. Genji and I, at twenty past eleven, well to the side, so as not to spoil the tracks. Until then nothing led there, on my cap. The door was not locked. The key was simply stuck in it.', '源さんとわたしで、11時20分に。足あとを踏まないよう、ずっと端を通りました。それまで行きの跡は一つもなし、帽子にかけて。戸に錠はかかってなくて、鍵がささったままでした。', '是源师傅和我，十一点二十分，远远靠着边走的，免得踩坏脚印。在那以前，一个走过去的脚印都没有，我拿帽子担保。门没锁，钥匙就插在上面。'],
    ['dobashi', 'Nobody inside. We looked behind every barrel. I may have shouted a little.', '中にはだれも。樽のうしろも全部見ました。少し叫んだかもしれません。', '里面没人。每只桶后面都看过了。我可能稍微叫了几声。']] },
  // ── Ishimori ──
  { id: 'i2_store', who: 'ishimori', ask: ['Do you know the storehouse?', '蔵をご存じですか', '您知道仓库吗？'], gives: ['s2_ishi'], says: [
    ['ishimori', 'The storehouse? I have never set foot in it. I should not even know in which direction to regret it.', '蔵、でございますか。足を踏み入れたことはございません。どちらの方角かも存じませんので。', '仓库？鄙人从未踏足。就连在哪个方向，也无从知晓。']] },
  { id: 'i2_cane', who: 'ishimori', need: ['steps'], ask: ['Do you walk with a stick?', '杖はお使いですか', '您用手杖吗？'], says: [
    ['ishimori', 'In snow, always. One stick, one ferrule, one hole. I am a man of simple punctuation.', '雪の日は必ず。杖は一本、石突きも一つ、穴も一つ。わたくしの句読点は簡素でして。', '下雪天必用。一根手杖，一个杖尖，一个洞。鄙人的标点一向简洁。'],
    ['ishimori', 'Three holes, you say? That would be a stick with company.', '穴が三つ？それはまた、お連れの多い杖でございますな。', '三个洞？那可真是一根热闹的手杖。']] },
  { id: 'i2_bell', who: 'ishimori', ask: ['And the bell?', '鈴のほうは', '那只铃呢？'], says: [
    ['ishimori', 'I find myself listening for it. It is most unprofessional. One should not like a thing before one owns it.', 'つい、鳴るのを待っておりまして。商売人としては失格です。手に入れる前に好きになっては、いけません。', '鄙人竟在等它响。实在有失行规。东西到手之前，是不该喜欢上的。']] },
  // ── Nao ──
  { id: 'n2_round', who: 'nao', ask: ['Your round with the bottles', '湯たんぽを配ったとき', '送汤婆子的时候'], gives: ['s2_nao'], says: [
    ['nao', 'Pine room first, then Crane, no wait, yes, Crane. Ms. Minase was in her room at 7:36! I put the bottle right into her hands.', '松の間、それから鶴の間、あ、ちがう、いや合ってる、鶴です。水瀬さん、7時36分に部屋にいました！ちゃんと手わたししました。', '先是松间，再是鹤间，啊不对，对的，鹤间。水濑小姐七点三十六分在房间里！我亲手交到她手上的。'],
    ['nao', 'That\'s the rule. Into the hands. Mrs. Kasai is very strict about the hands.', '手わたしが、きまりなので。おかみさん、そこはすっごくきびしいんです。', '规矩就是要亲手交。老板娘在这一点上特别严。']] },
  { id: 'n2_count', who: 'nao', ask: ['How many mistakes by now?', '失敗はいくつになった？', '现在第几个错了？'], says: [
    ['nao', 'Still two hundred and six! Because two hundred and seven is hers. She wrote it down with her own name. I nearly cried.', 'まだ二百六です！二百七はおかみさんのだから。自分の名前で書いてくれて。わたし、泣きそうで。', '还是二百零六！因为第二百零七个是她的。她写上了自己的名字，我差点哭出来。']] },
  { id: 'n2_boots', who: 'nao', need: ['steps'], ask: ['The straw boots', 'わらぐつのこと', '草靴'], says: [
    ['nao', 'By the back door, one pair, one size, for everybody. They fit Mr. Dobashi and they fit me. I mean, they don\'t fit either of us.', '裏口に一足だけです。みんなで使うやつ。土橋さんにもわたしにも合います。っていうか、どっちにも合いません。', '后门就一双，一个尺码，大家共用。土桥先生能穿，我也能穿。我是说，谁穿都不合脚。'],
    ['nao', 'Taichi can\'t walk in them at all. He stands in them like in two buckets.', '太一くんは、ぜんぜん歩けないです。バケツに立ってるみたいになっちゃう。', '太一穿着根本走不了路，像站在两只水桶里。']] },
  // ── Minase ──
  { id: 'm2_time', who: 'minase', ask: ['The four minutes', '空白の4分', '那四分钟'], gives: ['s2_minase'], says: [
    ['me', 'You said "19:44 to 19:55". The light failed at 19:40.', '「19時44分から」とおっしゃいました。停電は19時40分です。', '您说的是“19点44分到55分”。停电是19点40分。'],
    ['minase', 'You noticed. Then add this. 19:20 to 19:40, at the window of my room. Falling snow against the lamp. Last frame at 19:36: large flakes.', '気づいたか。では追加。19時20分から40分、自室の窓辺。明かりごしに降る雪。最後の一枚は19時36分、大きな雪片。', '你注意到了。那就补上。19点20分到40分，在自己房间窗边，逆着灯光拍落雪。最后一张19点36分，雪片很大。'],
    ['minase', 'After that I looked for my torch.', 'そのあとは、懐中電灯を探していた。', '之后在找手电筒。']] },
  { id: 'm2_books', who: 'minase', ask: ['What are you reading here?', '何を読んでいるんですか', '您在这儿看什么？'], says: [
    ['minase', 'Guest books. Forty years of them. People write the date and the weather. Almost nobody writes why they came.', '宿帳。四十年分。みんな日付と天気は書く。なぜ来たかは、ほとんどだれも書かない。', '登记簿，四十年的。人人都写日期和天气，几乎没人写自己为什么来。'],
    ['minase', 'The one I want is behind glass. Mrs. Kasai has the key.', '読みたい一冊は、ガラス戸の中。鍵はおかみさんが持っている。', '我想看的那本锁在玻璃柜里。钥匙在老板娘手上。']] },
  { id: 'm2_legs', who: 'minase', need: ['steps'], ask: ['May I see your tripod?', '三脚を見せてもらえますか', '能看看您的三脚架吗？'], says: [
    ['minase', 'Three legs. When it is folded, the three points stand close together. I use it as a walking stick.', '脚は三本。たたむと、先が三つ寄る。歩くときは杖にする。', '三条腿。收起来的时候，三个尖并在一起。走路时我拿它当手杖。'],
    ['minase', '...You have already seen the holes.', '……穴は、もう見たのだろう。', '……那些洞，你已经看到了吧。']] },
  { id: 'm2_sale', who: 'minase', need: ['x2_minase'], ask: ['Whom were you looking for?', 'だれを探しているんですか', '您在找谁？'], says: [
    ['minase*', 'Somebody whose face I never saw. It was dark, and I was five. I know his back, and one tune.', '顔は見ていない。暗かったし、わたしは五歳だった。知っているのは背中と、ひとつの節だけ。', '一个我没看到脸的人。那时天黑，我五岁。我只记得他的背，和一段曲子。'],
    ['minase', 'You cannot photograph a tune.', '節は、写真に写らない。', '曲子是拍不下来的。']] },
  // ── Taichi, who should be asleep ──
  { id: 'c2_awake', who: 'taichi', ask: ['Should you not be asleep?', 'もう寝る時間では？', '你不是该睡了吗？'], says: [
    ['taichi', 'I am asleep. I\'m just doing it with my eyes open. Is that allowed?', '寝てるよ。目をあけて寝てるだけ。それって、いいの？', '我睡着呢，只是睁着眼睛睡。这样可以吗？'],
    ['taichi', 'Is it true that somebody came out of the storehouse who never went in? Like a ghost? Or like a chick?', '入ってないのに、蔵から出てきた人がいるってほんと？おばけ？それとも、ひよこみたいに？', '听说有人没进仓库却从里面走出来了，真的吗？是鬼吗？还是像小鸡那样？']] },
  { id: 'c2_snow', who: 'taichi', ask: ['What did you see from here?', 'ここから何が見えた？', '你从这儿看到了什么？'], gives: ['s2_taichi'], says: [
    ['taichi', 'I was at the window. The snow stopped exactly when the clock went dong for half past seven. Like somebody turned it off!', '窓から見てたんだ。時計が7時半のボーンって鳴ったとき、ぴたって雪がやんだ。スイッチ切ったみたいに！', '我在窗边看着呢。钟敲七点半“当”的那一下，雪正好停了，像有人关了开关！'],
    ['taichi', 'And later there was a little light inside the storehouse. I told Nao, but she said I was dreaming.', 'そのあと、蔵の中にちっちゃい明かりが見えたの。なおちゃんに言ったら、夢だって言われた。', '后来仓库里面还有一点小小的亮光。我告诉奈绪，她说我在做梦。']] },
  { id: 'c2_plan', who: 'taichi', need: ['box'], ask: ['Did you know it would go dark?', '暗くなるって知ってた？', '你事先知道会停电吗？'], gives: ['s2_taichi2'], says: [
    ['taichi', 'No! Nobody helped me with the bell. It got dark, and then I thought: now!', 'ううん！鈴のことは、だれも手つだってない。暗くなって、それで「いまだ！」って思ったの。', '不知道！铃的事没有人帮我。突然黑了，我才想：就是现在！'],
    ['taichi', 'Is it worse if you didn\'t plan it, or better?', '計画してないほうが、悪いの？いいの？', '没有计划好的，是更坏还是更好？']] },
];
