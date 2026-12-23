// Bramblepost, the words of the third land, the Drowned Coast. Only text; land, rules and order stand elsewhere.
//
// The land's story: the toll house kept back four letters, because one stamp was missing. The sea came in, the keeper left, and
// two neighbours, two sisters and a ship have been waiting for an answer ever since, each sure that the other one is silent.
//
// Who            letter from                       heart in the way of           to be seen when it is broken
// femke          her sister Ebba (land 2)          the sandbank for the boat     smoke from Femke's chimney; with thanks-ebba Ebba and seven peat stacks on the deck
// joost          no name; it is Femke's hand       the slip with his last boat   a rowboat at the jetty, moving with the tide
// mirre          the ship Constance (see Maren)    the outermost rocks           lights in a row along the rocks at night, and one far out at sea that goes on and off
// tenant         Odila, in her office voice        none                          the mailbox crab lifts its lid: from now on a letterbox like any other
//
// Nobody says that Femke wrote to Joost. The two signs are the mesh knot (joost-letter) and the left hand (femke-early).
//
// Which key when, beyond the usual early / letter / ask / thanks / after:
//   joost-1, joost-2      first meeting, then until the post bag is found (in place of joost-early)
//   femke-after-ebba      in place of femke-after when thanks-ebba is done in land 2
//   mirre-after-maren     in place of mirre-after when thanks-maren is done in land 1
//   tenant-early, -letter, -after     no heart, no thanks

import type { Line } from './words';

export const TALK3: Record<string, Line[]> = {
  'joost-1': [
    ['You want to get across? I am the ferryman. The ferry lies over there. And a bit of it over there.', '渡りたいのか。渡し守は俺だ。舟はあそこにある。それと、少しはあっちにも。', '要过海？摆渡的就是我。渡船在那边。那边也有一点。'],
    ['The post? In the toll house. Held back. One stamp was missing, and the keeper was a thorough man.', '郵便か。関所の中だ。差し押さえられた。切手が一枚足りなくてな。きっちりした番人だったんだ。', '邮件？在海关里扣着呢。差一张邮票，偏偏看守是个认真的人。'],
    ['The doors in there go with the tide. The bell on the old sea-mark turns it. Or the tide rings the bell. Nobody ever wrote down which comes first.', 'あそこの扉は潮で開け閉めする。海標の鐘が潮を変える。いや、潮が鐘を鳴らすのか。どっちが先かは、誰も書いてない。', '里面的门跟着潮水开关。老航标上的钟一响，潮就变。也可能是潮一变，钟就响。哪个在先，从来没人记下来。'],
  ],
  'joost-2': [['Ring the bell and the water goes. Ring it again and it comes back. Some doors like it low, some like it high. It was the same with the keeper.', '鐘を鳴らすと水が引く。もう一度鳴らせば戻ってくる。低いのが好きな扉もあれば、高いのが好きな扉もある。番人もそうだったよ。', '敲一下钟，水就退；再敲一下，水又回来。有的门喜欢水低，有的喜欢水高。那个看守也是这脾气。']],
  'joost-letter': [
    ['“Dear ferryman, I am the one who always sat at the stern and never said a word. Now I would like to say something. Good morning.”', '「渡し守さま。いつも船尾に座って、一言も話さなかった者です。ひとつ、言いたいことがあります。おはようございます」', '“摆渡人您好：我就是那个总坐在船尾、从来不说话的人。现在我想说一句。早上好。”'],
    ['No name. (He turns the string over between his fingers.) A mesh knot. Good work, that. Tied from the left.', '名前がないな。（ひもを指先で裏返す。）網の結び目だ。いい仕事だな。左から結んである。', '没写名字。（他把系信的绳子翻过来看。）是渔网结，手艺不错。从左边打的。'],
    ['One boat I still have, up on the slip. A heart has settled in front of it and makes way for nobody. If it were gone, I would sail again. Mornings.', '舟はまだ一そう、船台の上にある。その前に心臓が居座って、誰が来てもどこうとしない。あれがなくなれば、また舟を出す。朝にな。', '我还有一条船，搁在船台上。前面蹲着颗心，谁来都不让路。它要是没了，我就再开船。早上开。'],
  ],
  'joost-ask': [['The slip runs down into the water behind the net racks. When the tide is out, one can get round behind the thing.', '船台は、網干し場の裏から海へ下りてる。潮が引けば、あれの後ろへ回れる。', '船台在晒网架后面，一直伸到水里。退潮的时候，能绕到那东西背后去。']],
  'joost-thanks': [
    ['She floats. A little crooked. So do I.', '浮いた。少し傾いてる。俺もだが。', '浮起来了。有点歪。我也一样。'],
    ['First crossing tomorrow, early. I have scrubbed the stern. For no particular reason. Here, your wages.', '最初の便は明日の朝早くだ。船尾は磨いておいた。別に理由はない。ほら、手間賃だ。', '头一班明天一早开。船尾我刷干净了。没什么特别的原因。给，你的工钱。'],
  ],
  'joost-after': [['Somebody said good morning today. I said it too. Then it was quiet, the whole way over. A good quiet.', '今朝、おはようと言われた。俺も言った。あとは向こう岸まで静かだった。いい静かさだ。', '今天有人跟我说了早上好，我也说了。然后一路都没声音，直到对岸。那种安静，挺好。']],

  'femke-early': [
    ['Careful, the needle! I work with my left hand, everybody else gets caught on it.', '気をつけて、針！私は左利きだから、みんな引っかかるの。', '小心针！我是左撇子，别人老被扎到。'],
    ['Post? If there is any, it lies in the toll house. Ask Joost. He sits at the jetty and looks at the water as if it owed him something.', '郵便？あるとしたら関所ね。ヨーストに聞いて。桟橋に座って海を見てる人。海に貸しでもあるみたいに。', '邮件？有的话也在海关里。去问约斯特吧，他坐在栈桥边盯着海，好像海欠了他什么似的。'],
  ],
  'femke-letter': [
    ['From Ebba. “If you do not want my peat, you can simply say so. I am not cross. I will write again as soon as you have written.”', 'エッバからだ。「私の泥炭が要らないなら、そう言ってくれればいい。怒ってないよ。返事が来たら、また書くから」', '是艾芭写的。“你要是不想要我的泥炭，直说就行。我没生气。等你回了信，我再写。”'],
    ['The date. That is the week I wrote to her. So we both went to the letterbox, and then we both sat down and were patient.', 'この日付。私が姉さんに書いたのも同じ週よ。二人ともポストへ行って、二人とも座って、辛抱強く待ってたわけね。', '看这日期，我给她写信也是那个星期。我们俩都去寄了信，然后都坐下来，耐心地等。'],
    ['Peat comes by boat, and a boat can only land on the sandbank. There a heart is beating, and the gulls guard it as if they had laid it.', '泥炭は舟で来る。舟が着けるのは砂州だけ。そこで心臓が脈打ってて、カモメが自分で産んだみたいに守ってるの。', '泥炭得用船运，船只能靠在沙洲上。可那儿有颗心在跳，海鸥守着它，跟自己下的蛋似的。'],
  ],
  'femke-ask': [['The sandbank comes up when the water is low. From my deck one has a fine view of the heart. I have turned the chair round.', '砂州は潮が引くと出てくる。うちの縁側からは心臓がよく見えるの。だから椅子の向きを変えたわ。', '退潮时沙洲就露出来了。从我家平台上看那颗心，看得可清楚了。所以我把椅子转了个方向。']],
  'femke-thanks': [
    ['The bank is free. I have lit the stove with the last chair but one, so that she has some smoke to steer by.', '砂州が空いた。最後から二番目の椅子をストーブにくべたの。煙が見えれば、姉さんが迷わないでしょ。', '沙洲空出来了。我把倒数第二把椅子塞进炉子烧了，她看见烟就知道往哪儿走。'],
    ['These are for you. And the letter for the ferryman, the one with the string, did he... No. No reason.', 'これ、受け取って。それで、渡し守さん宛ての、ひものかかった手紙だけど、あの人……。ううん、なんでもない。', '这些给你。还有，给摆渡人的那封信，系着绳子的，他有没有……算了，没什么。'],
  ],
  'femke-after': [['The kettle has been on since this morning. It has boiled dry twice. My sister was never on time.', '朝からやかんをかけてるの。もう二回、空になった。姉さんが時間どおりに来たことなんてないんだから。', '水从早上就烧着，已经烧干两回了。我姐姐从来没准时过。']],
  'femke-after-ebba': [
    ['She is here! She came sitting on the seventh sack. One hour in the house, and she has moved the table.', '来たの！七つ目の袋に座って。家に入って一時間で、もう食卓を動かしたのよ。', '她来了！坐在第七袋泥炭上来的。进屋才一个钟头，就把桌子挪了地方。'],
    ['It stands better there. Do not tell her.', 'そのほうがいい場所だった。姉さんには言わないで。', '挪得还挺合适。别告诉她。'],
  ],

  'mirre-early': [
    ['Stop! You are standing on Tuesday. (She points at a long row of bottles in the sand.) They wash up here. I have a hundred and seventeen.', '止まって！そこ、火曜日を踏んでる。（砂に並んだ瓶の長い列を指さす。）流れてくるの。百十七本あるんだよ。', '停！你踩到星期二了。（她指着沙子上一长排瓶子。）都是漂来的，我有一百一十七个。'],
    ['There is a paper in every one, and every one has run. I can read “well” and “light”. In the fifty-second there is a drawing of a cat.', 'ぜんぶ紙が入ってて、ぜんぶ字がにじんでるの。読めるのは「元気」と「明かり」だけ。五十二本目には猫の絵があったよ。', '每个里面都有张纸，每张字都化开了。我只认得出“平安”和“灯”。第五十二个里面画了只猫。'],
  ],
  'mirre-letter': [
    ['“To whoever picks up our bottles.” That is me! Nobody else does!', '「瓶を拾ってくれる人へ」。わたしだ！ほかに誰も拾わないもん！', '“给捡到我们瓶子的人。”就是我！别人都不捡！'],
    ['“The ink always runs, so this time by post. All well on board. We meant to land, but there was no light. We sail up and down until there is one. The Constance.”', '「字がにじむので、今回は郵便で。全員元気です。入港の夜、明かりがなかったので、ともるまで沖を行ったり来たりしています。コンスタンス号」', '“墨水老是化开，这次改用邮寄。船上人人平安。要进港的那晚，没有灯。我们就在外面来回开，等到有灯为止。康斯坦丝号。”'],
    ['Up and down! Since before I was born! Somebody has to show them a light. I have bottles, and I have candle ends. But the outermost rocks have a heart on them.', '行ったり来たり！わたしが生まれる前からだよ！誰かが明かりを見せなきゃ。瓶ならあるし、ろうそくもある。でも、いちばん沖の岩に心臓がいるの。', '来回开！从我还没出生就开始了！得有人给他们亮个灯。瓶子我有，蜡烛头我也有。可是最外面的礁石上有颗心。'],
  ],
  'mirre-ask': [['The rocks that stick out furthest. When the water goes, I count. At three hundred it is back. I have tried it with dry socks and with wet ones.', 'いちばん沖まで出てる岩だよ。水が引いたら数えるの。三百で戻ってくるから。乾いた靴下でも、ぬれた靴下でも試したよ。', '伸得最远的那些礁石。水一退我就开始数，数到三百它就回来了。干袜子试过，湿袜子也试过。']],
  'mirre-thanks': [
    ['All hundred and seventeen, with a light in each! The wind blew out nine. I lit them again. Then it blew out six.', '百十七本ぜんぶに火を入れたよ！風で九つ消えた。もう一回つけた。そしたら六つ消えた。', '一百一十七个，个个都点上了！风吹灭九个，我又点着了。然后它又吹灭六个。'],
    ['There were stamps in the bottles too, you can have them. Behind the hills there is a lighthouse with a lady in it. Somebody ought to tell her.', '瓶に切手も入ってたの。あげる。山の向こうに灯台があって、女の人が住んでるんだって。誰か教えてあげなきゃ。', '瓶子里还有邮票，给你吧。山那边有座灯塔，住着一位阿姨。得有人告诉她一声。'],
  ],
  'mirre-after': [['Last night there was a light out there. On, off, on. I answered with my blanket.', 'ゆうべ、沖に明かりが見えたの。ついて、消えて、ついた。わたしは毛布で返事したよ。', '昨晚海上有个灯，亮、灭、亮。我用毯子回答了它。']],
  'mirre-after-maren': [['The lighthouse has joined in! Now three of us are talking, and the ship can hardly get a word in.', '灯台も仲間に入ったよ！三人でおしゃべりしてるから、船がなかなか口をはさめないの。', '灯塔也加进来了！现在是三个人聊天，船都快插不上嘴了。']],

  'tenant-early': [['(A letterbox with legs. It shuts its lid. Nobody at home.)', '（脚の生えたポスト。ふたが閉まった。留守らしい。）', '（一个长了腿的邮筒。它把盖子合上了。没人在家。）']],
  'tenant-letter': [
    ['“To the occupant of the green letterbox. This box is the property of the post. Move out within fourteen days, or take over the duties. Odila, Postmistress.”', '「緑のポストにお住まいの方へ。当ポストは郵便局の所有物です。十四日以内に退去するか、業務を引き継いでください。郵便局長オディラ」', '“致绿色邮筒的住户：此筒为邮局财产。请于十四日内搬出，或接手业务。邮局局长奥蒂拉。”'],
    ['(The lid goes down. The lid goes up. It seems to be thinking about the second half of the sentence.)', '（ふたが下がる。ふたが上がる。後半について考えているようだ。）', '（盖子合上，又打开。它好像在考虑后半句。）'],
    ['(It takes the letter out of your hand, lays it inside and shuts the lid. The first post this box has had in ten years.)', '（手紙を受け取り、中にしまって、ふたを閉めた。このポストに十年ぶりに入った郵便だ。）', '（它从你手里接过信，放进肚子里，盖上盖子。这是这个邮筒十年来收到的第一封邮件。）'],
  ],
  'tenant-after': [['(It opens the lid for you, wide and official. Inside it has been swept.)', '（いかにも係員らしく、ふたを大きく開けてくれた。中は掃除してある。）', '（它郑重其事地为你敞开盖子。里面打扫过了。）']],
};

export const WORDS3: Record<string, Line> = {
  'goal3-joost': ['Find the ferryman by the jetty', '桟橋の渡し守を探す', '到栈桥边找摆渡人'],
  'goal3-bell': ['Climb the leaning sea-mark and ring its bell', '傾いた海標に登り、鐘を鳴らす', '爬上歪斜的航标，敲响大钟'],
  'goal3-toll': ['Go through the toll house with the tide and fetch the post bag', '潮に合わせて関所を抜け、郵便かばんを取る', '趁着潮水穿过海关，取回邮包'],
  'goal3-letters': ['Deliver the letters that were held back', '差し押さえられていた手紙を届ける', '把扣下的信送到'],
  'goal3-stairs': ['At low tide, climb the stairs in the cliff and blow the horn', '潮が引いたら崖の階段を登り、ラッパを吹く', '退潮后登上悬崖石阶，吹响邮号'],
  post3Text: ['Four letters, one stamp short: for Femke, Joost, Mirre and “the occupant”.', '手紙が四通、切手が一枚足りない。フェムケ、ヨースト、ミレ、そして「お住まいの方」宛て。', '四封信，差一张邮票：给芬可、约斯特、米蕾，还有“住户”。'],
  tideLow: ['The sea draws back', '潮が引いていく', '潮水退了'], tideHigh: ['The sea comes in', '潮が満ちてくる', '潮水涨上来了'], tideSoon: ['The tide turns in # seconds', 'あと # 秒で潮が変わる', '还有 # 秒潮水就要变了'],
  // The tide posts, the wheels of the toll house, the boat.
  callLow: ['Send the sea away', '海を帰らせる', '让海退下'], callHigh: ['Call the sea', '海を呼ぶ', '叫海回来'],
  tideDumb: ['It does not listen to you yet', 'まだ言うことを聞かない', '它还不听你的'],
  tideFirst: ['The sea has heard the bell. From now on it listens to every tide post too', '海が鐘を聞きつけた。これからは、どの潮柱の言うことも聞く', '海听见了钟声。从现在起，每根潮柱它都听'],
  wheel: ['Turn the wheel', '輪を回す', '转动轮子'],
  wheelsLeft: ['One wheel has turned. The other room likes the sea the other way round', '輪がひとつ回った。もうひとつの部屋は、逆の潮がお好みだ', '转好一个轮子。另一间房喜欢相反的潮水'],
  wheelsDone: ['The last door rolls open', '最後の扉が転がって開いた', '最后一扇门滚开了'],
  'goal3-wheels': ['Turn both wheels: one room opens at low water, one at high', '輪を二つ回す：引き潮で開く部屋と、満ち潮で開く部屋', '转动两个轮子：一间退潮时开，一间涨潮时开'],
  aground: ['The boat sits on sand', '舟が砂に乗り上げた', '船搁浅了'],
  tryBoat: ['Row with @. Out again: #', '@で漕ぐ。降りる：#', '用@划船，按#下船'],
  bell3: ['Ring the bell', '鐘を鳴らす', '敲钟'], ferry: ['Get in', '舟に乗る', '上船'], read: ['Read', '読む', '看看'],
  // Headings of two things to read that are no boards.
  wreck3: ['The old ferry', '古い渡し舟', '旧渡船'], bottle3: ['A letter in a bottle', '瓶の中の手紙', '瓶子里的信'],
  'box3-stilts': ['Stilt houses', '高床の村', '高脚屋'], 'box3-jetty': ['Ferry landing', '渡し場', '渡口'], 'box3-mark': ['Sea-mark', '海標', '老航标'], 'box3-toll': ['Toll house', '関所', '海关'], 'box3-slip': ['Old slip', '古い船台', '旧船台'], 'box3-bottles': ['Bottle beach', '瓶の浜', '瓶子滩'], 'box3-stairs': ['Cliff stairs', '崖の階段', '悬崖石阶'], 'box3-tenant': ['The occupant', 'お住まいの方', '住户'],
  end3: ['One thousand two hundred and five steps', '千二百五段', '一千二百零五级'],
  endText3: ['Above the cliff it smells of snow. The coast stays open behind you, and the ferry sails every morning.', '崖の上は雪の匂いがする。海岸へはいつでも戻れる。渡し舟は毎朝出ている。', '悬崖上面有雪的味道。海岸随时都能回来，渡船每天早上都开。'],
  femke: ['Femke', 'フェムケ', '芬可'], joost: ['Joost', 'ヨースト', '约斯特'], mirre: ['Mirre', 'ミレ', '米蕾'], tenant: ['The occupant', 'お住まいの方', '住户'],
};

/** Signs and finds: one box each. The remark before each says where it should stand. */
export const FINDS3: Record<string, Line> = {
  // A board before the toll house.
  'read3-toll': ['TOLL. Person 1. Goat 2. Cart 3. Sea: free. (The last line is in a shakier hand.)', '通行料。人 1、山羊 2、荷車 3。海：無料。（最後の行だけ、字が弱々しい。）', '过关费：人 1，山羊 2，车 3。海：免费。（最后一行的字有点抖。）'],
  // The first room of the toll house.
  'read3-book': ['The keeper’s book. Last entry: “The sea. Came in at the front, went out at the back. Did not pay.”', '番人の帳簿。最後の記録。「海。表から入り、裏から出る。支払いなし」', '看守的登记簿。最后一条：“海。从前门进，后门出。没付钱。”'],
  // Beside the chest with the post bag.
  'read3-owed': ['A slip of paper: “I owe one stamp. I will bring it on my way back. Jorun, post.” Below it a stroke for every day, until the paper was full.', '紙切れが一枚。「切手一枚、借り。帰りに持ってきます。郵便、ヨルン」。その下に一日一本の線。紙がいっぱいになるまで続いている。', '一张字条：“欠邮票一张，回来时补上。邮差约伦。”下面一天画一道杠，一直画到纸满为止。'],
  // A tide post in the village.
  'read3-post': ['Marks for every flood. At the very top: “Here Grandmother’s table went by. The soup was still on it.”', '大潮のたびに刻んだ印。いちばん上に「ここをおばあちゃんの食卓が流れていった。スープものったまま」', '每次大潮都刻了一道。最上面写着：“奶奶的饭桌从这儿漂过去了。汤还在上面。”'],
  // The wreck of the old ferry.
  'read3-wreck': ['The name still stands on the stern: PUNCTUAL. The clock at the wheel has stopped. Five minutes early.', '船尾に名前が残っている。「定刻丸」。舵のそばの時計は止まっていた。五分早い。', '船尾还留着船名：“准点号”。舵旁的钟停了，停在提前五分钟的地方。'],
  // Scratched into the top of the sea-mark.
  'read3-mark': ['“Slept up here, sitting. The bell is no bed. Only two more lands. J.”', '「ここで座って眠った。鐘は寝床に向かない。あと二つで終わり。J」', '“坐着在这儿睡了一觉。钟当不了床。还剩两个地方。J”'],
  // A bottle alone, on a beach far from Mirre's row.
  'read3-bottle': ['“...all well... no light... until...” The rest has run. In the corner there is a cat.', '「……元気……明かりが……まで……」。あとはにじんでいる。隅に猫が描いてある。', '“……平安……没有灯……为止……”剩下的都化开了。角落里画着一只猫。'],
  // The reef in the deep water; only the boat gets there.
  'read3-reef': ['In white paint, as tall as a man: CAREFUL, ROCK! It can only be read by somebody standing on the rock.', '人の背丈ほどもある白い字で「岩あり、注意！」。岩の上に立った人にしか読めない。', '一人高的白漆大字：“当心礁石！”只有站在礁石上才看得见。'],
  // The small isle, in a tin.
  'read3-isle': ['A visitors’ book in a tin. A single entry: “Nobody here either. Very pleasant. Ansgar.”', '缶に入った来客帳。書き込みはひとつだけ。「ここにも誰もいない。たいへん快適。アンスガー」', '铁罐里有本访客簿，只有一条留言：“这儿也没人。十分惬意。安斯加。”'],
  // The board at the foot of the cliff stairs, dry only at low tide.
  'read3-stairs': ['HIGH PASS. 1204 STEPS. Somebody has corrected it: 1205.', '「高い峠まで 1204 段」。誰かが直してある。1205 段。', '“高山隘口，1204 级台阶”。有人改过：1205 级。'],
  // Joost's jetty, by the boat; only after his heart is broken.
  'read3-times': ['FERRY. Departs: mornings. Returns: when we have finished being quiet.', '渡し舟。出発：朝。戻り：黙り終えたら。', '渡船。开船：早上。返航：安静够了就回来。'],
};

// To be seen, without words (models that are there):
// - Mirre's beach: shells and traps laid out in rows of seven, a week each.
// - Joost's jetty: two traps as seats, side by side, shells round only one of them. Nobody has sat there.
// - In the toll house a rowboat jammed in a doorway, a metre and a half above the floor: that is how high the sea came.
// - On the top of the sea-mark a rolled-up net, as a pillow.
