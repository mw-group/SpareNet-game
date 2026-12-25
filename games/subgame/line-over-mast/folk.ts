// The 183 people who come ashore, ship by ship: name and one sentence, English | Japanese | Chinese. Then the old man's forty nights.
import type { Lang } from './words';
const RAW: string[] = [
  // 1 Little Sardine
  `Ole|オーレ|奥莱|Thank you. That is all I have.|ありがとう。それしか持ってない。|谢谢。我身上只剩这句话了。
Marta|マルタ|玛塔|My pipe stayed dry!|パイプ、ぬれなかったよ！|我的烟斗没湿！
Jens|イェンス|延斯|Again? No. Once is plenty.|もう一回？　一回でけっこう。|再来一次？一次够了。
Tilda|ティルダ|蒂尔达|Who shot that? You? Good eye.|撃ったのはきみ？　いい目だ。|谁打的？你？好眼力。
Bo|ボー|阿博|The sardines are still aboard.|イワシはまだ船の中だ。|沙丁鱼还在船上。`,
  // 2 Suppertime
  `Greta|グレタ|格蕾塔|I left the soup on.|スープ、火にかけたまま。|汤还在火上呢。
Nils|ニルス|尼尔斯|Is there supper here?|ここ、晩ごはんある？|这儿有晚饭吗？
Aron|アロン|阿龙|I held my hat the whole way.|ずっと帽子をおさえてた。|我一路按着帽子。
Dora|ドーラ|朵拉|My feet touched a fish.|足が魚にさわった。|我的脚碰到鱼了。
Karl|カール|卡尔|So this is what land smells like.|陸って、こんな匂いか。|原来陆地是这个味道。
Ines|イネス|伊内斯|I counted the waves. Forty-one.|波をかぞえた。四十一。|我数了浪头，四十一个。`,
  // 3 Oatmeal
  `Per|ペール|佩尔|The rope sang. Did you hear?|綱が歌ってた。聞こえた？|绳子在唱歌，你听见没有？
Lotte|ロッテ|洛特|Oats everywhere. In my ears too.|どこもかしこもオーツ麦。耳にも。|到处是燕麦，耳朵里也有。
Hugo|フーゴ|雨果|I closed my eyes. Is it over?|目をつぶってた。もう着いた？|我一直闭着眼，到了吗？
Sanna|サンナ|桑娜|Tell the cook his spoon is safe.|料理長に、おたまは無事って。|告诉厨子，他的勺子没丢。
Emil|エミル|埃米尔|I am the cook. My spoon!|料理長はおれだ。おたま！|我就是厨子。我的勺子！
Vera|ヴェラ|维拉|High wind, low wind. Strange night.|上と下で風が違う。へんな夜。|高处低处两样的风，怪夜。
Tom|トム|汤姆|Can I ring your bell?|鐘、鳴らしていい？|我能敲敲你们的钟吗？`,
  // 4 Black Glove
  `Rasmus|ラスムス|拉斯穆斯|I am not dirty, that is coal.|よごれじゃない、石炭だ。|这不是脏，是煤。
Ella|エラ|艾拉|One glove left. The black one.|手袋、片方だけ。黒いほう。|手套剩一只，黑的那只。
Finn|フィン|芬恩|The mast went left, right, left...|帆柱が左、右、左って……|桅杆往左，往右，往左……
Olga|オルガ|奥尔加|Coal burns well. Take a sack next time.|石炭はよく燃える。次は一袋どうぞ。|煤好烧，下回送你们一袋。
Knut|クヌート|克努特|My mother will never believe this.|母さんは信じないな、これ。|我妈肯定不信。
Ida|イーダ|伊达|I waited for the middle too.|わたしも、まんなかを待ってた。|我也在等晃到正中。
Leo|レオ|里奥|Whose blanket is this? Mine now.|この毛布だれの？　もうぼくの。|这毯子谁的？归我了。
Maja|マヤ|玛雅|You wave with your whole arm.|腕ごとふってくれたね。|你是用整条胳膊在招手。`,
  // 5 Two Brothers
  `Anton|アントン|安东|Is my brother here yet?|兄貴、もう来てる？|我哥到了没有？
August|アウグスト|奥古斯特|I am the brother. The older one.|おれが兄貴だ。上のほう。|我就是他哥，大的那个。
Lena|レーナ|莱娜|They argued about who goes first.|どっちが先かでもめてたの。|他们为谁先走吵了半天。
Sven|スヴェン|斯文|Two masts, two hearts, one rope.|帆柱二本、心配も二倍。|两根桅杆，双份担心。
Wilma|ヴィルマ|威尔玛|My knitting is finished, by the way.|ちなみに編みものも完成した。|顺便说一句，毛衣织完了。
Oskar|オスカル|奥斯卡|I dropped a boot. Someone will wear it.|長靴を片方落とした。だれか使って。|掉了一只靴子，谁捡着谁穿。
Nora|ノーラ|诺拉|The fire. Oh, the fire.|火だ。ああ、火だ。|火。哎呀，是火。
Ivar|イヴァル|伊瓦尔|I will name my boat after you.|次の船に、きみの名をつけるよ。|下条船用你的名字。`,
  // 6 Lamp Wick
  `Signe|シグネ|西格妮|We saved the oil for the lamp.|油は、ランプのためにとっておいた。|油都省给那盏灯了。
Arvid|アルヴィド|阿尔维德|I could see your fire all night.|ひと晩じゅう、ここの火が見えた。|我整夜都看得见你们的火。
Elin|エリン|艾琳|Dark is not so bad with a rope in it.|綱が一本あれば、闇もこわくない。|黑里有根绳，就不那么黑了。
Mats|マッツ|马茨|I talked to the rope. Sorry.|綱に話しかけてた。ごめん。|我一路跟绳子说话，见笑了。
Rut|ルート|露特|Did the lamp help?|ランプ、役に立った？|那盏灯管用吗？
Isak|イサク|伊萨克|I trimmed the wick eleven times.|芯を十一回切ったよ。|灯芯我剪了十一回。
Agnes|アグネス|阿格妮丝|Your boy writes very big letters.|あの子、字がずいぶん大きいね。|你们那孩子字写得真大。
Birger|ビルゲル|比耶尔|I thought you were a star.|星かと思った。|我还以为你们是颗星星。
Stina|スティーナ|斯蒂娜|Leave a light on tomorrow too.|あしたも、明かりをつけておいて。|明天也留盏灯吧。`,
  // 7 Longwood
  `Harald|ハラルド|哈拉尔|I rode a log once. This is better.|丸太に乗ったことがある。こっちがいい。|我骑过木头，还是这个好。
Siri|シリ|西丽|Splinters! Everywhere!|とげ！　体じゅう！|刺！浑身是刺！
Gustav|グスタフ|古斯塔夫|You can keep the wood. For the roof.|木は置いていくよ。屋根にどうぞ。|木头留给你们，修屋顶吧。
Hedda|ヘッダ|赫达|I sat very, very still.|じーっとしてたんだから。|我坐得一动也没动。
Lars|ラース|拉尔斯|The third wave knew my name.|三つめの波、おれの名を知ってた。|第三个浪好像认识我。
Britta|ブリッタ|布丽塔|Is that cat waving?|あの猫、手をふってる？|那只猫在招手吗？
Edvin|エドヴィン|埃德温|I have sawdust for you. Joke.|おみやげはおがくず。冗談だよ。|带了点木屑当礼物，开玩笑的。
Kaisa|カイサ|凯萨|Let me pull the next one.|次はわたしにも巻かせて。|下一个让我来拉。
Olof|オロフ|奥洛夫|Good winch. Needs oil.|いい巻き上げ機だ。油をさしな。|好绞盘，该上油了。`,
  // 8 Tuesday
  `Berta|ベルタ|贝尔塔|I have a letter for this station!|この救護所あての手紙があるの！|有一封信就是寄给你们站的！
Rolf|ロルフ|罗尔夫|Post always arrives. Look at me.|郵便はかならず届く。おれみたいに。|邮件总会到的，你看我。
Elsa|エルサ|艾尔莎|I kept the bag above my head.|かばんは頭の上に。|邮包我一直顶在头上。
Halvar|ハルヴァル|哈尔瓦|My hands. Thank you for my hands.|手が動く。この手をありがとう。|我的手……谢谢你救了我的手。
Tuva|トゥヴァ|图娃|There are eighty letters. All dry.|手紙は八十通。ぜんぶ乾いてる。|八十封信，全是干的。
Algot|アルゴット|阿尔戈特|One stamp fell off. Forgive me.|切手が一枚はがれた。ゆるして。|掉了一张邮票，对不起。
Frida|フリーダ|弗丽达|I can feel my toes again.|足の指、もどってきた。|脚趾头又有感觉了。
Sture|ストゥーレ|斯图尔|Is it Wednesday already?|もう水曜日？|已经礼拜三了吗？
Vilgot|ヴィルゴット|维戈特|Sign here, please. Habit.|ここにサインを。くせでね。|请在这儿签字。习惯了。
Edla|エドラ|埃德拉|The Tuesday runs on Tuesdays.|火曜号は火曜に走るの。|“礼拜二”只在礼拜二开。`,
  // 9 Silver Scale
  `Torsten|トルステン|托尔斯滕|The ship went away and came back.|船が消えて、また出てきた。|船一会儿没了，一会儿又回来。
Gerda|ゲルダ|格尔达|Scales in my hair. Do I shine?|髪にうろこが。光ってる？|头发里有鱼鳞，我发亮吗？
Hjalmar|ヤルマル|亚尔马|Nine waves, then a big one.|九つ数えたら、大きいのが来る。|数到九，就来个大的。
Asta|アスタ|阿斯塔|I sang so you would hear us.|聞こえるように歌ってた。|我一直唱，好让你们听见。
Einar|エイナル|埃纳尔|I sang louder.|もっと大きく歌ったのはおれ。|唱得更响的是我。
Majken|マイケン|迈肯|He sang terribly.|ひどい歌だったけどね。|他唱得可难听了。
Uno|ウーノ|乌诺|Do you eat herring? No reason.|ニシンは好き？　いや、なんとなく。|你们吃鲱鱼吗？随便问问。
Disa|ディーサ|迪萨|I would like to sit down now.|そろそろ、すわりたいな。|我现在想坐一会儿。
Folke|フォルケ|福尔克|My knees are still at sea.|ひざだけ、まだ海の上。|我膝盖还在海上呢。
Ebba|エバ|埃芭|Good night. I mean good morning.|おやすみ。あ、おはようか。|晚安。哦，该说早上好。`,
  // 10 White Sack
  `Ruben|ルーベン|鲁本|I am salted for the winter.|冬じゅうもつくらい塩漬けだ。|我都腌好了，能放一冬天。
Saga|サーガ|萨加|The wind turned around like a dog.|風が犬みたいにくるりと回った。|风像狗一样转了个圈。
Axel|アクセル|阿克塞尔|First left, then right. Nice shooting.|左から来て、右から来て。いい腕だ。|先左后右，打得好。
Linnea|リンネア|琳内娅|I tasted the sea. Too much salt.|海を飲んだ。しょっぱすぎ。|尝了口海水，太咸。
Verner|ヴェルネル|维尔纳|The cook wants one sack back.|料理長が一袋だけ返せって。|厨子说，要回一袋盐。
Julia|ユリア|尤利娅|Do I look like a snowman?|わたし、雪だるまみたい？|我像不像雪人？
Alvar|アルヴァル|阿尔瓦|Give me the oar next time.|次はおれに櫂をくれ。|下次给我把桨。
Hanna|ハンナ|汉娜|My little one is waiting in town.|町で、ちびが待ってるの。|我家小的在镇上等我。
Gunnar|グンナル|贡纳尔|Both masts still stand. Both!|帆柱、二本とも立ってる！|两根桅杆都还立着！
Svea|スヴェア|斯韦娅|I will write to you.|手紙を書くよ。|我会给你写信的。
Valter|ヴァルテル|瓦尔特|Shake my hand. It is salty.|握手しよう。塩からいけど。|握个手，有点咸。
Doris|ドリス|多丽丝|Twelve of us. Count again, please.|十二人。もう一度かぞえて。|我们十二个，请再数一遍。`,
  // 11 Guests from the North
  `Aila|アイラ|艾拉娜|We came for your spring.|春を見にきたの。|我们是来看你们的春天的。
Mikko|ミッコ|米科|It is warm here!|ここは暖かいな！|你们这儿真暖和！
Tarja|タルヤ|塔娅|I brought cloudberry jam.|ホロムイイチゴのジャムをどうぞ。|我带了云莓酱。
Juhani|ユハニ|尤哈尼|Four seconds in the air. I counted.|四秒飛んでた。数えたよ。|绳子飞了四秒，我数了。
Outi|オウティ|奥蒂|Three masts and you chose the best.|三本のうち、いちばんいいのに当てた。|三根桅杆，你挑了最好的。
Pekka|ペッカ|佩卡|At home we would call this a breeze.|うちのほうじゃ、そよ風だ。|在我们那儿这叫微风。
Seija|セイヤ|塞娅|He is lying. He was scared.|うそ。この人、こわがってた。|他吹牛，他吓坏了。
Risto|リスト|里斯托|Do you have a sauna?|サウナはある？|有桑拿房吗？
Helka|ヘルカ|赫尔卡|Then the fire will do.|じゃあ、火でがまんする。|那火盆也行。
Onni|オンニ|翁尼|My name means luck.|おれの名前は「幸運」って意味だ。|我名字的意思是好运。
Kerttu|ケルットゥ|凯尔图|Thank you, in every language.|ありがとう。どの国のことばでも。|用哪国话都谢谢你。`,
  // 12 Old Tooth
  `Matti|マッティ|马蒂|Ice I can break. Rocks, no.|氷は割れる。岩はだめだ。|冰我破得开，石头不行。
Liisa|リーサ|丽萨|Snow in my collar.|えりに雪が。|领子里全是雪。
Eero|エーロ|埃罗|How did you see us?|どうやって見えたんだ？|你怎么看得见我们？
Aino|アイノ|艾诺|She did not. She listened.|見えてないよ。聞いてたの。|她没看见，她是听出来的。
Paavo|パーヴォ|帕沃|Old Tooth bit something hard.|老いた歯が、かたいものをかんだ。|“老牙”啃着硬东西了。
Hilkka|ヒルッカ|希尔卡|My eyelashes froze shut.|まつげが凍ってくっついた。|睫毛都冻在一起了。
Toivo|トイヴォ|托伊沃|Knock, knock. Is this land?|コンコン。ここは陸ですか。|咚咚，这里是陆地吗？
Sirkka|シルッカ|西尔卡|I knitted a cap for your gun.|大砲に帽子を編んだよ。|我给你的炮织了顶帽子。
Veikko|ヴェイッコ|维科|White sky, white sea, brown rope.|白い空、白い海、茶色い綱。|白天，白海，一根黄绳。
Irma|イルマ|伊尔玛|I followed the lamp down.|明かりについておりてきた。|我跟着灯光下来的。
Arvo|アルヴォ|阿尔沃|One day I will laugh about it.|いつか笑い話にするよ。|总有一天我会笑着讲它。
Kaarina|カーリナ|卡丽娜|He is laughing already.|もう笑ってるじゃない。|他已经在笑了。`,
  // 13 Push-Along and the barge
  `Bruno|ブルーノ|布鲁诺|The barge first! No, the tug!|はしけが先！　いや、引き船！|先救驳船！不，先救拖船！
Alma|アルマ|阿尔玛|We waited. You were busy.|待ってたよ。忙しそうだったから。|我们等着呢，看你挺忙。
Otto|オットー|奥托|I always push. Today I was pulled.|いつもは押す側。今日は引かれた。|我一向推别人，今天被人拉。
Klara|クララ|克拉拉|Is the other boat empty too?|あっちの船も、もうだれもいない？|那条船上也没人了吧？
Franz|フランツ|弗兰茨|We shouted across all night.|ひと晩じゅう、声をかけあってた。|两条船喊了一夜的话。
Paula|パウラ|保拉|He told me jokes from the barge.|はしけから、だじゃれを言ってくるの。|他在驳船上给我讲笑话。
Hans|ハンス|汉斯|Did you like the jokes?|だじゃれ、よかった？|笑话好笑吗？
Rosa|ローザ|罗莎|No. Keep telling them.|ぜんぜん。でも続けて。|不好笑，接着讲。
Fritz|フリッツ|弗里茨|Sorry about your rocks.|岩にぶつけて、ごめん。|撞了你们的礁石，不好意思。
Minna|ミンナ|明娜|I brought the kettle.|やかんを持ってきた。|我把水壶带来了。
Emmi|エミ|埃米|Tea for everybody, then.|じゃあ、みんなにお茶だ。|那就人人有茶喝。
Kurt|クルト|库尔特|Both crews. All of us. Good.|両方の船、全員。よかった。|两条船都齐了，好。`,
  // 14 Big Belly
  `Jan|ヤン|扬|She was full of coal and worry.|石炭と心配で満杯だった。|船上装满了煤和担心。
Mieke|ミーケ|米克|Four seconds I did not breathe.|四秒、息をとめてた。|整整四秒我没敢喘气。
Piet|ピート|皮特|Is there room at the fire?|火のそば、あいてる？|火边还有位子吗？
Saskia|サスキア|萨斯基娅|Two in one basket would be cosy.|二人いっしょなら、あったかいのに。|两个人一起坐就暖和了。
Joost|ヨースト|约斯特|I have a drawing for that.|その図面ならある。|这个我画过图。
Anneke|アネケ|安内克|Give him a pencil, quickly.|早く、鉛筆をわたして。|快给他支铅笔。
Dirk|ディルク|德克|Big belly, small door. Me too.|腹は大きい、戸は小さい。おれもだ。|肚子大，门小。我也是。
Femke|フェムケ|芬克|I saw the lamp swing. Every swing.|ランプのゆれを、ぜんぶ見てた。|灯每晃一下我都看着。
Cor|コール|科尔|Coal dust is good for boots.|石炭の粉は長靴にいい。|煤灰擦靴子最好。
Trijn|トレイン|特蕾恩|I never want to be this cold again.|もう、こんな寒いのはごめん。|再也不要这么冷了。`,
  // 15 Wool
  `Eoin|オーウェン|欧文|Did you hear it stop?|風がとまったの、聞こえた？|你听见风停了吗？
Maeve|メイヴ|梅芙|Ten seconds of nothing. Lovely.|十秒の「なにもない」。すてき。|十秒钟什么都没有，真好。
Declan|デクラン|德克兰|Then you fired. Lovelier.|そこで撃った。もっとすてき。|然后你放了，更好。
Brigid|ブリジッド|布丽姬|I am wrapped in the whole cargo.|積荷ぜんぶにくるまってる。|我把整船货都裹身上了。
Cormac|コーマック|科马克|Wool, wet, weighs more than me.|ぬれた羊毛は、おれより重い。|湿羊毛比我还沉。
Nuala|ヌアラ|努阿拉|Sheep would have hated this.|羊なら、いやがったろうね。|羊准不乐意。
Fergus|ファーガス|弗格斯|I owe you a jumper.|セーターを一枚、借りにしとく。|欠你一件毛衣。
Aoife|イーファ|伊法|He cannot knit. I will do it.|この人は編めない。わたしが編む。|他不会织，我来。
Ronan|ローナン|罗南|The rocks have seals on them.|岩にアザラシがいたよ。|礁石上有海豹。
Sorcha|ソーチャ|索尔哈|They clapped for you.|きみに拍手してた。|它们给你鼓掌呢。
Colm|コルム|科尔姆|Two at a time! We held hands.|二人ずつ！　手をつないできた。|一次两个！我们拉着手来的。
Una|ウーナ|乌娜|I did not want to let go.|はなしたくなかった。|我都不想松手了。`,
  // 16 Round Barrel
  `Hector|ヘクター|赫克托|My bunk is on the other half.|おれの寝床、あっちの半分だ。|我的铺在另外那半截。
Moira|モイラ|莫伊拉|The ship said crack. Then it was two.|船がぱきっと言って、二つになった。|船说了声“咔”，就成了两条。
Angus|アンガス|安格斯|I waved to the front from the back.|うしろから前に手をふった。|我从船尾朝船头招手。
Isla|アイラ・M|艾莱|I waved back.|わたしもふりかえした。|我也朝他招手。
Ewan M.|ユアン・M|尤恩·M|Which half do I send the bill to?|請求書は、どっちの半分に？|账单寄给哪半截？
Fiona|フィオナ|菲奥娜|Everybody from the bow is here?|船首のみんな、いる？|船头的人都在吗？
Duncan|ダンカン|邓肯|Everybody from the stern is here!|船尾はぜんいんいるぞ！|船尾的人都在！
Ailsa|エイルサ|艾尔莎·K|No smoking near me, please.|そばで火はやめて。油くさいの。|别在我旁边点火，我身上有油。
Rory|ローリー|罗里|I will sit over there, then.|じゃあ、あっちにすわるよ。|那我坐那边去。
Kirsty|カースティ|柯丝蒂|You hit a mast that was leaving.|流れていく帆柱に当てたのね。|那根桅杆都漂走了你还打得中。
Gregor|グレゴール|格雷戈尔|I shall draw this one day.|いつか絵に描くよ。|哪天我要把它画下来。
Lorna|ローナ|洛娜|Draw us all together.|みんないっしょに描いてね。|把我们画在一起。`,
  // 17 Early Ferry
  `Teacher Ada|アダ先生|艾达老师|Six children. I am counting. Six.|子どもは六人。数えてます。六人。|六个孩子，我数着呢，六个。
Milo|ミロ|米洛|It was like flying!|飛んでるみたいだった！|跟飞一样！
Driver Finch|フィンチ機関士|芬奇司机|First boat of the day. Every day.|毎朝いちばんの船なんだ。|每天头一班，天天如此。
Poppy|ポピー|波比|Can I go again?|もう一回のっていい？|能再坐一次吗？
Baker Hale|パン屋のヘイル|面包师黑尔|The bread is wet. Sorry, everyone.|パンがぬれた。みんな、ごめん。|面包湿了，对不起大家。
Teo|テオ|特奥|I was not scared. A bit.|こわくなかった。ちょっとだけ。|我没怕。就一点点。
Nurse Joan|看護婦ジョーン|护士琼|Hands, please. Show me all hands.|手を見せて。みんなの手。|把手伸出来，都给我看看。
Wren|レン|小鹪|My tooth fell out. Look!|歯がぬけた。見て！|我的牙掉了，你看！
Old Amos|アモスじいさん|老阿莫斯|I held on to the little one.|ちびさんにつかまってたよ。|我一路抓着那个小的。
Juno|ジュノ|朱诺|I held on to grandpa.|わたしがおじいちゃんをつかまえてた。|是我抓着爷爷。
Clerk Bell|事務員ベル|职员贝尔|I will be late for work.|会社におくれるな。|上班要迟到了。
Ned|ネッド|内德|No school today, right?|きょう学校、休みだよね？|今天不用上学了吧？
Seamstress Ivy|お針子アイヴィ|裁缝艾薇|Your sleeve is torn. Give it here.|そでが破れてる。かしなさい。|你袖子破了，拿来我缝。
Captain Reed|リード船長|里德船长|Fourteen. All fourteen. Thank you.|十四人。全員だ。ありがとう。|十四个，一个不少。谢谢。`,
  // 18 Stay Awake
  `Tove|トーヴェ|托芙|The lamp was going down. We told stories.|明かりが細くて、昔話をしてた。|灯越来越暗，我们就讲故事。
Magnus|マグヌス|马格努斯|Nobody slept. That was the rule.|だれも寝ない。それが決まり。|谁也不许睡，这是规矩。
Ylva|イルヴァ|伊尔娃|We saw your fire before you saw us.|こっちが先に、火を見つけた。|是我们先看见你们的火。
Leif|レイフ|莱夫|Twenty years on that ship.|あの船に二十年。|我在那船上待了二十年。
Runa|ルーナ|鲁娜|I painted her red every spring.|毎年春に、赤くぬってた。|每年春天都是我刷的红漆。
Sten|ステン|斯滕|She did her work to the end.|最後まで、よく働いた船だ。|她干到了最后一天。
Freja|フレヤ|弗蕾娅|I know your bell. I love your bell.|ここの鐘、知ってる。大好き。|我认得你们的钟，我喜欢它。
Troels|トロールス|特勒尔斯|Who keeps the light now?|これから、だれが灯りを？|往后谁来守灯呢？
Astrid|アストリッド|阿斯特丽德|We will find somebody.|だれか見つかるよ。|总会有人的。
Viggo|ヴィゴ|维戈|I could do it. If there is soup.|おれがやるよ。スープがあれば。|我来守，有汤就行。
Karin|カーリン|卡琳|There is soup.|スープ、あるって。|有汤。
Asger|アスゲル|阿斯格|The last hour was the long one.|最後の一時間が長かった。|最后一个钟头最长。
Gudrun|グドルン|古德伦|He sent all of us before him.|あの人、みんなを先に行かせた。|他让我们都先走。
Palle|パレ|帕勒|He said his brother shoots well.|「弟は腕がいい」って言ってた。|他说他弟弟打得准。
Solveig|ソールヴェイ|索尔薇|He has said it for forty years.|四十年、そう言ってた。|这话他说了四十年。
Ewan|ユアン|尤恩|Hello, Colin. You took your time.|やあ、コリン。おそかったな。|科林，你可真够慢的。`,
];
export interface Folk { name: string; line: string }
const AT: Record<Lang, number> = { en: 0, ja: 1, zh: 2 };
const SHIPS = RAW.map((r) => r.split('\n').map((l) => l.split('|')));
export const folk = (ship: number, i: number, lang: Lang): Folk => { const q = SHIPS[ship][i]; return { name: q[AT[lang]], line: q[3 + AT[lang]] }; };
export const COUNT = SHIPS.map((s) => s.length);

const NIGHTS = `First night on the gun. My hands shook more than the ship.|初めての夜番。船よりも、手のほうがふるえた。|头一回守炮，手比船晃得还厉害。
Hit on the third. Mother pretended not to be proud.|三発目で当たった。母さんは知らん顔で喜んでた。|第三发打中，妈妈装作不高兴，其实高兴。
Black as a pocket. I aimed at a cough.|ポケットの中みたいな闇。せきの音を狙った。|黑得像口袋里，我瞄着一声咳嗽打的。
Ewan carried the powder. He sang the whole time.|ユアンが火薬を運んだ。ずっと歌いながら。|尤恩搬药包，一路唱着歌。
They paid us in turnips. Good turnips.|お礼はカブだった。いいカブだ。|人家拿萝卜谢我们，好萝卜。
Bought new boots. Got them wet at once.|新しい長靴。その晩にぬらした。|买了双新靴子，当晚就湿了。
Snow. Ewan rang the bell so I knew where home was.|雪。帰る方角がわかるよう、ユアンが鐘を鳴らした。|下雪。尤恩敲着钟，好让我知道家在哪边。
Aimed off by a barn. The wind liked it.|納屋ひとつぶん、ずらして狙った。風の気に入った。|偏了一个谷仓那么远去瞄，风很满意。
A dog came ashore first. Then everybody smiled.|最初に犬が来た。それでみんな笑った。|头一个上岸的是狗，大家都笑了。
Rope number two hundred. I keep the end of it.|二百本目の綱。はしっこを取ってある。|第二百根绳，绳头我留着。
Quiet sea, loud heart.|海は静か、胸はうるさい。|海很静，心很吵。
Wind went round like a dance partner.|風が、踊りの相手みたいに回った。|风像跳舞的一样转着圈。
We shared one pair of gloves, left hand me.|手袋は一組を二人で。左がおれ。|两个人一副手套，我戴左手。
The captain asked for my name. I forgot it.|船長に名前を聞かれて、忘れてた。|船长问我叫什么，我一时想不起来。
Waited for a hole in the wind. There was one.|風の切れ目を待った。ちゃんとあった。|等风的缝，还真有一个。
Ewan wants to go on the lightship. I said nothing.|ユアンが灯台船に乗りたいと言う。黙っていた。|尤恩想上灯塔船，我没吭声。
Two ropes. My best night. I told nobody but this book.|綱二本。いちばんの夜。この本にだけ書く。|只用两根绳，最好的一晚，只告诉这本子。
Repaired the roof with a table.|机で屋根を直した。|拿桌子补了屋顶。
A whole crew of tenors. The fire enjoyed it.|全員が歌うたい。火も楽しそうだった。|一船人都会唱，火也高兴。
Thirty people for breakfast. Eleven eggs.|朝めしに三十人。卵は十一個。|三十个人吃早饭，十一个鸡蛋。
Ewan left with the lightship today. Good sea for it.|きょう、ユアンが灯台船で発った。いい海だ。|今天尤恩跟灯塔船走了，海面不错。
Loaded the gun alone. It takes longer than twice.|ひとりで装填。二倍より長くかかる。|一个人装炮，不止慢一倍。
Out there his light went on. I set my watch by it.|沖に、あいつの灯がともる。時計を合わせた。|海上他的灯亮了，我拿它对表。
Big waves. Counted them aloud, for company.|大波。さびしいから声に出して数えた。|大浪，出声数着，当个伴。
Letter from Ewan: "Soup every day. Send pepper."|ユアンの手紙「毎日スープ。こしょうを送れ」|尤恩来信：“天天喝汤，寄点胡椒。”
Sent pepper.|こしょうを送った。|寄了胡椒。
Smoke said left, ribbon said right. I believed the smoke.|煙は左、布は右。煙を信じた。|烟说左，布条说右，我信了烟。
A child asked if the gun was sad. I had to think.|子どもに「大砲は悲しいの」と聞かれ、考えこんだ。|有个孩子问大炮伤不伤心，我想了半天。
Snowed in. Dug out the gun before the door.|雪にうまった。戸より先に大砲を掘った。|大雪封门，先挖出炮，再挖门。
Good rope. Bad knees.|綱はいい。ひざが悪い。|绳子好，膝盖不好。
Someone left a pie on the step. I know who.|階段にパイ。だれだか知ってる。|台阶上有人放了个派，我知道是谁。
Read the whole log to the cat. She left at page nine.|猫に日誌を読んだ。九ページで出ていった。|给猫念日志，念到第九页它走了。
Storm all week. The light out there never missed.|嵐が一週間。沖の灯は一度も休まない。|刮了一礼拜，海上那盏灯没缺过一次。
I was tired. I should have said so.|疲れていた。そう言えばよかった。|我累了，早该说出来。
Tried to teach the new boy. He taught me.|新入りに教えるつもりが、教わった。|想教教新来的，反倒是他教了我。
Wind fourteen. The lightship moved in the night.|風十四。夜のあいだに灯台船が動いた。|风十四，灯塔船夜里挪了地方。
They say she dragged her anchor. Ewan says it is nothing.|錨を引きずったらしい。ユアンは平気だと言う。|听说她拖了锚，尤恩说没事。
Slept in my coat, by the gun.|外套のまま、大砲のそばで寝た。|穿着外套在炮旁边睡的。
Rockets from the lightship. Going out.|灯台船から火箭。出る。|灯塔船放了信号，出动。
Missed. By a coat's width. They stayed out there another winter.|外した。上着一枚ぶん。みんな、もうひと冬、沖に残った。|打丢了，差一件外套那么宽。他们又在海上过了一个冬天。`.split('\n').map((l) => l.split('|'));
export const nightLine = (page: number, lang: Lang): string => NIGHTS[page][AT[lang]];
