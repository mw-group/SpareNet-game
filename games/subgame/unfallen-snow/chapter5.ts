// The Unfallen Snow, chapter 5: washed ashore without the cord, a bridge that has to last the night, and a heap of cut promises.
// Each language is written for itself; the lines say the same, not word for word.
//
// Flags other chapters may ask for: doranWord, piriWord, bakerletter and bridgename (the side stories), bridgecalm, oathcalm.

import type { Chapter } from './chapters';
import { CHAPTER_NAMES } from './words';

export const CHAPTER5: Chapter = {
  name: CHAPTER_NAMES[4],
  start: 'bank', at: 200,
  memories: {
    'm-oldbridge': [['Post Four Hundred and Six', '四百六番の杭', '四百零六号桥桩'], ['Nine hundred posts stood under the old bridge at Crescent Bay. In the flood one of them did not give way. A girl of eight was holding on to it.', '三日月浜の古い橋は、九百本の杭で立っていた。大水の夜、一本だけ折れなかった。八つの女の子が、それにつかまっていた。', '月牙湾的旧桥下面有九百根桩。发大水那夜，有一根没有断。一个八岁的小姑娘正抱着它。']],
    'm-oath': [['The Keeper\'s Oath', '結び手の誓い', '结匠的誓言'], ['"What is tied here I will keep until it is fetched. Ansel." He said it once for forty thousand cords, and had it cut with all the rest.', '「ここで結ばれたものは、取りにくる日まで、わたしが預かる。アンセル」。四万本のひものために、一度だけ言った言葉。それも、ほかといっしょに切られた。', '“凡是在这里打下的结，我替你们保管，直到有人来取。安塞尔。”他为四万根绳子说过一次这句话，后来连它也一起剪掉了。']],
  },
  places: {
    // ───────── the river bank ─────────
    bank: {
      name: ['The River Bank', '河原', '河滩'], pic: 'bg-bank', width: 2160, floor: [-210, -318], music: 'still', air: 'mist',
      first: [{ id: 'wake5', do: [
        { dark: 0 }, { chapter: 5 }, { light: 1.6 },
        ['pell', 'Good morning, Miss Iori. I have taken the liberty of counting you. There is one of you.', 'おはようございます、イオリさま。勝手ながら、数えさせていただきました。おひとりでございます。', '早上好，伊织小姐。我冒昧地点了一下数，您是一位。'],
        ['iori', '…Pell. You\'re dripping.', '……ペルさん。しずくが、たれてる。', '……佩尔，你在滴水。'],
        ['pell', 'I have been wrung out twice, by a willow. It was most refreshing. I do apologise for the puddle.', '柳の木に、二度ほどしぼっていただきました。たいへん、さっぱりいたしました。水たまりは、申しわけございません。', '一棵柳树把我拧了两遍，神清气爽。地上这滩水，实在抱歉。'],
        ['iori', 'And the others?', 'ほかの、ふたりは？', '另外两个人呢？'],
        ['pell', 'I counted those as well. …I am so very sorry.', 'そちらも、数えました。……まことに、申しわけございません。', '也点过了。……非常、非常抱歉。'],
        ['', 'Round her left wrist runs a pale stripe, where for ten years there has been no sun.', 'イオリの左の手首に、白い筋がひとまわり。十年間、日に当たらなかったところだ。', '她左手腕上有一圈白印子，那儿十年没有晒过太阳。'],
        { goal: ['Look for the needle in the driftwood', '流木のあいだで、針をさがす', '在漂来的木头里找织针'] }, { set: 'began5' },
      ] }],
      things: [
        { id: 'willow', x: 430, z: 0, verb: 'look', do: [
          { when: 'needle5', then: [['pell', 'A very obliging tree.', 'たいへん、親切な木でございます。', '真是一棵热心的树。']], else: [
            ['iori', 'My needle. It\'s gone right through this branch.', 'わたしの針。枝に、つきささってる。', '我的织针，整个扎进这根树枝里了。'],
            ['pell', 'And the letter is dry. I kept it in my cap. You see, there is always room in my cap.', 'お手紙も、ぬれておりません。帽子の中に入れておきました。なにしろ、いつも空いておりますので。', '那封信也没湿，我放在帽子里了。您看，我的帽子里总是有地方的。'],
            { set: 'needle5' }, { sound: 'got' }, { goal: ['Follow the river down', '川ぞいに、下流へ', '沿着河往下游走'] },
          ] },
        ] },
        { id: 'wait5', x: 700, z: 0.5, near: 110, wall: true, when: '!needle5', verb: 'look', do: [
          ['pell', 'If I may. Your needle, first? I am a coat, miss. I can be of help against rain.', 'おそれながら、まず針をさがしませんか。わたくしは外套でございます。お役に立てるのは、雨くらいで。', '容我多嘴，先把织针找到吧？我是一件大衣，小姐，我能帮忙挡的只有雨。'],
        ] },
        { id: 'seat1', x: 860, z: 0.5, foe: ['seat'], pic: 'f-seat', tall: 170, near: 130, when: 'needle5', do: [
          ['iori', '"I\'ll save you a seat." And then nobody came to sit down. All right. I promise I\'ll set you…', '「席、とっておくね」。それきり、だれもすわりに来なかったんだ。大丈夫、わたしが、ほどいてあげるって約束……', '“我给你占个座。”后来谁也没有来坐。好，我答应你，一定把你……'],
          { wait: 0.7 },
          ['', 'Nothing draws tight. The words drop on the stones like any other words.', '何も、結ばれない。言葉は、ただの言葉みたいに、石の上に落ちた。', '什么也没有系紧。这句话跟普通的话一样，掉在了石头上。'],
          ['pell', 'Then we shall simply have to hit it. I do apologise in advance.', 'では、ただ、たたくしかございませんね。先に、おわびしておきます。', '那我们就只能直接打了。我先道个歉。'],
          { fight: ['seat'], cordless: true },
        ] },
        { id: 'stone5', x: 1030, z: 0, verb: 'look', do: [
          { when: 'truth5', then: [['pell', 'She did not press hard. I thought you might like to know it twice.', '強く押しては、おられませんでした。二度、お聞きになりたいかと思いまして。', '她写得一点都不用力。我想，这句话您也许愿意听两遍。']], else: [
            ['iori', 'Can we sit for a moment? Only a moment.', 'ちょっとだけ、すわってもいい？　ほんの、ちょっと。', '能坐一会儿吗？就一会儿。'],
            ['iori:sad', 'It was supposed to be me, Pell. Up there. I was the child.', '……あの山に行くのは、わたしだったんだって。子どもって、わたしのことだった。', '本来该上山的是我，佩尔。那个孩子就是我。'],
            { ask: [['"She must have hated it."', '「お母さん、いやだったよね」', '“她心里一定很恨吧。”'], ['"She never said a word."', '「ひとことも、言わなかった」', '“她一个字都没说过。”']], then: [[], []] },
            ['pell', 'For ten years I have read that envelope every evening. People who are angry press hard. One feels it on the back.', '十年間、毎晩あの封筒を拝見してまいりました。怒っているかたは、強く書きます。裏からさわると、わかるのです。', '那个信封我每天晚上看，看了十年。生气的人下笔重，摸摸背面就知道。'],
            ['pell', 'Hers is quite smooth.', 'あのかたのは、すべすべでございます。', '她那封，背面是平的。'],
            ['iori', '…Thank you.', '……ありがとう。', '……谢谢你。'],
            { set: 'truth5' },
          ] },
        ] },
        { id: 'boat5', x: 1560, z: 0.45, foe: ['leakboat'], pic: 'f-leakboat', tall: 170, left: true, near: 150, when: 'needle5', wall: true, do: [
          ['pell', 'That boat is limping towards us. I didn\'t know that boats could limp.', 'あの舟、足をひきずって、こちらへ来ます。舟に、ひきずる足があるとは。', '那条船一瘸一拐地朝我们走过来了。我还不知道船也会瘸。'],
          ['iori', 'It\'s got a hole. "I\'ll see to it in spring." Watch out, it\'s full of water!', '穴があいてる。「春になったら直すから」って。気をつけて、水がいっぱい入ってる！', '它有个洞。“等开春我就修。”小心，它肚子里全是水！'],
          { fight: ['leakboat'], cordless: true }, { set: 'boatdone5' },
        ] },
        { id: 'fall5', x: 1960, z: 0.5, near: 130, when: 'boatdone5', do: [
          ['iori', 'Pell. There are houses. On legs. Do you see houses on legs?', 'ペルさん。家が見える。足のはえた家。……ほんとに、ある？', '佩尔，那边有房子，房子长着腿。你也看见长腿的房子了吗？'],
          ['pell', 'I do, miss. Miss? …Miss Iori!', 'ございますとも。……イオリさま？　イオリさま！', '看见了，小姐。小姐？……伊织小姐！'],
          { dark: 0.9 }, { wait: 0.6 },
          ['', 'The last thing she feels is a coat being laid over her. It is wet, and it says sorry.', '最後におぼえているのは、外套がふわりとかけられたこと。ぬれていて、ごめんなさいと言っていた。', '她最后记得的，是有一件大衣盖到了自己身上。大衣是湿的，还在说对不起。'],
          { set: 'fell5' }, { go: 'workshop', at: 420 },
        ] },
      ],
      ways: [],
    },

    // ───────── the bridge builder's workshop ─────────
    workshop: {
      name: ['Lune\'s Workshop', 'ルネの仕事場', '露涅的工棚'], pic: 'bg-workshop', width: 1440, floor: [-170, -310], scale: 1.12, music: 'home', air: 'dust',
      first: [{ id: 'bed5', do: [
        { light: 1.2 },
        ['lune', 'She\'s awake. You can stop ironing yourself.', '起きたよ。もう、自分にアイロンかけるの、やめたら。', '她醒了。你可以别再熨自己了。'],
        ['pell', 'I only wished to look respectable when she opened her eyes.', '目をあけられたとき、きちんとしていたかったものですから。', '我只是想，她睁开眼的时候，我能体面一点。'],
        ['lune', 'You\'ve slept a whole day under my best sailcloth. Lune. I build the bridge. Soup\'s on the stove.', '丸一日寝てたよ。うちのいちばんいい帆布で。わたしはルネ。橋をつくってる。スープはストーブの上。', '你盖着我最好的帆布睡了整整一天。我叫露涅，造桥的。汤在炉子上。'],
        { goal: ['Talk to the bridge builder', '橋大工と話す', '跟造桥的姑娘说说话'] },
      ] }],
      things: [
        { id: 'soup5', x: 110, z: 0, verb: 'look', do: [
          { when: 'soup5', then: [['iori', 'There are pencil shavings in it. It\'s very good.', 'えんぴつの削りかすが入ってる。すごく、おいしい。', '汤里有铅笔屑。非常好喝。']], else: [
            ['iori', 'Fish, and something that could be glue.', '魚と、あと、にかわみたいなもの。', '有鱼，还有点像胶水的东西。'],
            ['lune', 'Barley! It\'s barley!', '麦！　麦だから！', '是大麦！大麦！'],
            { give: 'soup', n: 2 }, { set: 'soup5' },
          ] },
        ] },
        { id: 'models5', x: 420, z: 0, verb: 'look', do: [
          ['', 'Twelve little bridges stand on the shelves. Under eleven of them somebody has written in pencil: "Fell." Under the twelfth there is nothing yet.', '棚に、小さな橋が十二。十一の下には、えんぴつで「落ちた」と書いてある。十二番めの下には、まだ何もない。', '架子上有十二座小桥。其中十一座底下用铅笔写着“塌了”，第十二座底下还什么都没写。'],
          ['lune', 'One a year. I built each one, and then I poured water on it until I knew.', '一年にひとつ。つくっては、水をかけた。どこで折れるか、わかるまで。', '一年一座。造好了就往上浇水，一直浇到我看明白为止。'],
        ] },
        { id: 'post5', x: 745, z: 0, verb: 'look', do: [
          { when: 'm-oldbridge', then: [['iori', '(One out of nine hundred. It was the right one.)', '（九百本のうちの、一本。大事な一本だ。）', '（九百根里的一根。偏偏就是这一根。）']], else: [
            ['iori', 'An old post, right in the way. Somebody has burned a number into it. 406.', 'こんなまんなかに、古い杭が。焼き印がある。四〇六。', '一根旧木桩，就杵在正当中。上面烙着号码，四〇六。'],
            ['lune', 'Mind your head on it, everybody does. It stays there. It\'s from the bridge before.', '頭、ぶつけないでよ。みんなやるから。それは、動かさない。前の橋の杭なの。', '小心别撞到头，谁都撞过。这根不能挪，是从前那座桥上的。'],
            ['lune', 'Nine hundred went down the river that night. That one didn\'t. I know, because I was on it.', 'あの夜、九百本が流された。それだけ、残った。知ってるの。わたしが、つかまってたから。', '那天夜里，九百根桩子都冲走了，就它没走。我知道，因为我正抱着它。'],
            { memory: 'm-oldbridge' },
          ] },
        ] },
        { id: 'lune5a', x: 1000, z: 0.3, pic: 'n-lune', tall: 270, left: true, verb: 'talk', when: '!tonight5', do: [
          ['lune', 'So. A girl and a postman without a man, out of the river, in December. Whose idea was that?', 'で？　十二月に、川から、女の子と、中身のない郵便屋さん。だれの思いつき？', '说吧。十二月里，从河里漂来一个姑娘，外加一个没有人的邮差。谁出的主意？'],
          ['iori', 'We were four. Piri… stayed behind. And Doran had me by the hand, but there was the wheel, and the whole city.', '四人だったんです。ピリは……残って。ドランさんは、手をつかんでくれてた。でも、水門の輪があって、街があって。', '我们本来是四个人。琵莉……留下了。多朗抓着我的手，可他还得按着闸轮，后面是一整座城。'],
          { music: null }, { wait: 0.6 },
          ['', 'The plane stops in the middle of the board.', 'かんなが、板のまんなかで止まった。', '刨子在木板中间停住了。'],
          ['lune', 'Doran. Big? Says about four words a day?', 'ドラン。でっかくて、一日に四つくらいしか、しゃべらない？', '多朗。大个子？一天说不了四句话？'],
          { ask: [['"You know him?"', '「知ってるんですか」', '“你认识他？”'], ['"Five, if he\'s in a good mood."', '「機嫌がいいと、五つです」', '“心情好的时候能有五句。”']], then: [[], [['lune', '…He used to manage more.', '……前は、もうちょっと、しゃべったよ。', '……他从前话多一点。']]] },
          ['lune', 'When he let go, I caught hold of a post. I\'ve been looking for him for twelve years. Not to tell him off.', 'あの人が手をはなしたとき、わたしは杭につかまった。十二年、さがしてる。文句を言うためじゃない。', '他放手的时候，我抓住了桥桩。我找了他十二年，不是为了骂他。'],
          ['iori', 'What for, then?', 'じゃあ、なんのために？', '那是为了什么？'],
          ['lune', 'That\'s for him to hear.', 'それは、本人に言う。', '这话得当面跟他说。'],
          { music: 'home' }, { set: 'heard5' },
          { ask: [['"Can I help with anything?"', '「何か、手伝えることは？」', '“有什么我能帮忙的吗？”'], ['"I have to get back to Sevenlocks."', '「七つ堰に、もどらないと」', '“我得回七闸城去。”']], then: [
            [], [['lune', 'Then you need my bridge. It\'s the only road there is. If it\'s still there tomorrow.', 'なら、うちの橋がいるね。道は、あれ一本だから。あしたも、残ってればだけど。', '那你就得走我的桥，只有这一条路。前提是它明天还在。']],
          ] },
          ['lune', 'High water tonight. I need the long hawser from Netta, and from Old Joren the hour it peaks. My people are all on the ropes already.', '今夜、大水が来る。ネッタのところの長綱と、ヨーレンじいさんに、山がいつ来るか。うちの連中は、もうみんな綱についてるから。', '今晚涨大水。我要内塔那儿的长缆，还要问约伦老爹洪峰几点到。我的人都已经在拉绳子了。'],
          ['iori', 'The hawser, and the hour. I\'ll…', '長綱と、時間。わたし、かならず……', '长缆，还有时辰。我一定……'],
          ['iori', '…I\'ll go and see.', '……行って、きいてきます。', '……我去问问看。'],
          { set: 'tonight5' }, { goal: ['Get the hawser from Netta and ask Old Joren for the hour', 'ネッタから長綱を、ヨーレンじいさんから時間を', '找内塔拿长缆，向约伦老爹问时辰'] },
        ] },
        { id: 'door5', x: 1360, z: 0, verb: 'enter', when: 'tonight5', do: [{ go: 'bay', at: 330 }] },
      ],
      ways: [],
    },

    // ───────── Crescent Bay ─────────
    bay: {
      name: ['Crescent Bay', '三日月浜', '月牙湾'], pic: 'bg-bay', width: 2160, floor: [-195, -315], music: 'town', air: 'snow',
      first: [{ id: 'bay5', do: [
        ['iori', 'They really do have legs.', 'ほんとに、足がはえてる。', '房子真的长着腿啊。'],
        ['pell', 'So that the river can pass underneath without knocking. Very considerate, on both sides.', '川が、戸をたたかずに下を通れるように、でございますね。おたがい、たいへん思いやりがあります。', '这样河水就能从底下过去，不用敲门了。双方都很体贴。'],
      ] }],
      things: [
        { id: 'door5b', x: 250, z: 0, verb: 'enter', do: [{ go: 'workshop', at: 1280 }] },
        { id: 'boatman5', x: 900, z: 0.25, pic: 'n-boatman', tall: 256, verb: 'talk', do: [
          { when: 'roll5', then: [
            { when: 'flood5', then: [['boatman', 'Going back up today. Any answer for the baker?', '今日、のぼるよ。パン屋さんに、返事はあるかい。', '我今天回上游。要给面包师捎个回信吗？'], ['iori', 'Tell her he had two helpings.', '「おかわりしてました」って、伝えてください。', '请告诉她，那个人吃了两份。']],
              else: [['boatman', 'Whoever looks cold, it said. Don\'t look at me, I\'ve eaten.', '「寒そうな人に」だろ。おれを見るなよ、もう食った。', '信上说给觉得冷的人。别看我，我吃过了。']] },
          ], else: [
            ['boatman', 'Letter for "the girl with the yellow scarf". I\'ve asked at six landings. So far I\'ve found one goat.', '「黄色いえりまきの娘さんへ」って手紙なんだ。船着き場を六つまわって、いたのはヤギ一匹。', '有封信，写着“给围黄围巾的姑娘”。我问了六个码头，只找到一头山羊。'],
            ['pell', 'Allow me. This must be done properly. Miss Iori, would you read the address aloud?', 'おそれいります。これは、正式にいたしませんと。イオリさま、宛名を、声に出していただけますか。', '请让我来，这事得按规矩办。伊织小姐，麻烦您把地址念出来。'],
            ['iori', '"To the girl with the yellow scarf."', '「黄色いえりまきの娘さんへ」', '“给围黄围巾的姑娘。”'],
            { sound: 'untie' },
            ['pell', 'It opened! Did you see? It simply opened! …Forgive me. One so rarely sees it from this side.', '開きました！　ごらんになりましたか、開いたのです！　……失礼いたしました。こちら側から見ることは、めったにないもので。', '打开了！您看见了吗，就这么打开了！……失礼了，我很少有机会从这一边看。'],
            { when: 'baker', then: [
              ['', '"Dear child, it\'s thirty boats now, and they all want their rolls. I\'ve never been so tired, it\'s lovely. The one in the cloth is for whoever is standing on your landing and looks cold. Hedda. P.S. That\'s an order."', '「お元気ですか。いまでは三十そうが、パンを待っています。くたくたです。しあわせです。包みのパンは、そちらの船着き場で寒そうに立っている人に。ヘッダ。追伸。これは命令です」', '“孩子：现在有三十条船等着我的面包了。我从来没这么累过，真好。布里包着的那个，给站在你们码头上、看着冷的人。海妲。又及：这是命令。”'],
            ], else: [
              ['', '"Dear miss, I still get up at three. There was half a cord in my apron, and it smells of yeast. Until I know who the bread is for, I send it down the river. Give it to whoever is standing about and looks cold. The woman with the oven."', '「お嬢さん。わたしは、まだ三時に起きています。前かけに、ひもの切れはしがありました。イーストのにおいがします。だれのパンかわかるまで、川に流すことにしました。寒そうに立っている人に、あげてください。窯の女より」', '“姑娘：我还是三点起床。围裙里有半截绳子，有股酵母味。在想起来面包该给谁以前，我先让它顺着河走。请给那些站在外头、看着冷的人。有炉子的那个女人。”'],
            ] },
            ['iori', 'One roll. For whoever is standing on the landing.', 'パンが、ひとつ。立ってる人に、か。', '一个面包，给站在外头的人。'],
            { give: 'tea', n: 2 }, { set: 'roll5' },
          ] },
        ] },
        { id: 'netta5', x: 560, z: 0.15, pic: 'n-netta', tall: 246, left: true, verb: 'talk', do: [
          { when: 'hawser5', then: [
            { when: 'flood5', then: [['netta', 'Still standing! I\'ve won four pairs of socks off my brother.', '立ってる、立ってる！　兄貴との賭けに勝って、靴下四足だよ。', '还立着呢！我跟我哥打赌，赢了四双袜子。']], else: [['netta', 'Need anything else? It\'s going to be a long night, and I don\'t mean the good kind.', 'ほかに、いるものは？　長い夜になるよ。楽しくないほうの。', '还要点什么？今晚会很长，不是好玩的那种长。']] },
          ], else: [
            ['netta', 'The long hawser? There. All ninety yards of it. My nephews put it away.', '長綱？　そこだよ。五十尋、まるごと。甥っ子たちが、しまったやつがね。', '长缆？在那儿，二十五丈，一寸不少。是我那几个侄子收的。'],
            ['', 'It is one single knot, the size of a cow.', '牛ほどもある、ひとつの結び目だった。', '那是一整个大疙瘩，有一头牛那么大。'],
            ['iori', 'I can\'t tie anything just now. But nobody said that I can\'t untie.', '……いまのわたしは、結べない。でも、ほどけないとは、だれも言ってない。', '我现在打不了结。可没人说过我解不了结。'],
            { ask: [['Look for the end.', '端をさがす。', '先找绳头。'], ['Pull.', 'ひっぱる。', '用力拉。'], ['Shake it loose.', 'ゆすって、ゆるめる。', '先抖松。']], then: [
              [['netta', 'Sensible. The boys pulled.', 'かしこいね。甥っ子は、ひっぱった。', '有脑子。那几个小子就知道拉。']],
              [['netta', 'That\'s what my nephews said.', '甥っ子も、そう言ってた。', '我侄子也是这么说的。'], ['iori', '…I\'ll look for the end.', '……端を、さがします。', '……我还是找绳头吧。']],
              [['netta', 'Ooh. Now there\'s somebody who\'s met a net before.', 'おや。網をさわったことがある手だね。', '哟，一看就是碰过渔网的。']],
            ] },
            ['', 'It takes a quarter of an hour. Pell holds the loose part, and by the end he is wearing most of it.', '十五分かかった。ほどけた分はペルが持っていて、しまいには、ほとんど着ていた。', '用了一刻钟。松开的部分由佩尔拿着，到最后，大半条缆绳都穿在了他身上。'],
            ['netta', 'Well, I never. Take what you like from the shelf, the first thing\'s cheap.', 'たいしたもんだ。棚のもの、見ていきな。安くしとくよ。', '真有你的。架子上的东西随便看，给你算便宜。'],
            { set: 'hawser5' },
            { when: 'crest5', then: [{ goal: ['Take the hawser to the bridge', '長綱を橋へとどける', '把长缆送到桥上'] }], else: [{ goal: ['Ask Old Joren when the water peaks', 'ヨーレンじいさんに、水の山をきく', '向约伦老爹问洪峰的时辰'] }] },
          ] },
          { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle3', 'mallet3', 'spool2', 'stamp2', 'coat3', 'button'] },
        ] },
        { id: 'seats5', x: 1190, z: 0.6, foe: ['seat', 'seat'], pic: 'f-seat', tall: 170, near: 120, when: '!flood5', do: [
          ['pell', 'Two seats, both saved. For each other, I fear. It must have been going on for years.', 'お席が、ふたつ。どうやら、おたがいのために、とってあるようでございます。もう何年も。', '两个座位，都是占着的。恐怕是在给对方占，占了好多年了。'],
          { fight: ['seat', 'seat'], cordless: true }, { give: 'salts' },
        ] },
        { id: 'joren5', x: 1430, z: 0.2, pic: 'n-joren', tall: 240, verb: 'talk', do: [
          { when: 'crest5', then: [
            { when: 'flood5', then: [['joren', 'Eleven minutes past. I said eleven. I\'m getting old.', '十一時を、すこし過ぎとった。わしは、十一時と言うた。年かのう。', '十一点过了几分才到。我说的是十一点。老喽。']], else: [['joren', 'Eleven. My knee is never wrong. My other knee is a liar.', '十一時だ。右の膝は、はずれたことがない。左は、うそつきでな。', '十一点。我右边的膝盖从来没错过。左边那个是个骗子。']] },
          ], else: [
            ['joren', 'The peak? Wait, I\'ll ask my knee. …Eleven o\'clock. And it\'s bringing something along. Something big.', '水の山か。待て、膝にきいてみる。……十一時だ。何か、いっしょに来るぞ。でかいのが。', '洪峰？等等，我问问膝盖。……十一点。还带着个东西来，挺大的。'],
            ['iori', 'Your knee says that?', '膝が、そう言うんですか。', '这也是膝盖说的？'],
            ['joren', 'My knee was on the last bridge.', 'この膝は、前の橋にも乗っとったからな。', '我这膝盖，在上一座桥上待过。'],
            { set: 'crest5' },
            { when: 'hawser5', then: [{ goal: ['Take the hawser to the bridge', '長綱を橋へとどける', '把长缆送到桥上'] }], else: [{ goal: ['Get the long hawser from Netta', 'ネッタから長綱をもらう', '找内塔拿长缆'] }] },
          ] },
          { when: '!idea1', then: [
            ['iori', 'What\'s the bridge called?', 'あの橋、なんていう名前ですか。', '那座桥叫什么名字？'],
            ['joren', 'It isn\'t. She won\'t give it one. A name\'s a promise, she says. I say call it "Still There". Then you can see at once if it\'s true.', 'ない。ルネが、つけたがらん。名前も約束だから、とな。わしなら「まだある橋」だ。本当かどうか、見りゃわかる。', '没名字。露涅不肯起，说名字也是承诺。要我说，就叫“还在桥”。说得对不对，看一眼就知道。'],
            { set: 'idea1' },
          ] },
        ] },
        { id: 'pim5', x: 1730, z: 0.6, pic: 'n-pim', tall: 172, left: true, verb: 'talk', do: [
          { when: 'idea2', then: [['pim', 'I\'m not scared of the water. I\'m only standing here because it\'s higher.', '水なんか、こわくないもん。ここにいるのは、高いからってだけ。', '我才不怕水呢。我站在这儿，只是因为这儿高。']], else: [
            ['pim', 'Is there really nobody in him? Can I look? …Wow. It\'s so roomy.', 'ほんとに、中にだれもいないの？　見ていい？　……うわあ。ひろーい。', '他里面真的没有人吗？能看看吗？……哇，好宽敞。'],
            ['pell', 'Do mind the lining.', '裏地に、お気をつけて。', '请当心我的里子。'],
            ['pim', 'Lune says the bridge can\'t have a name till it\'s been through a flood. I\'ve got one ready! "Both Hands". Because you need both.', 'ルネねえちゃんがね、大水をこえるまで名前はつけないって。わたし、もう考えてあるよ！　「両手橋」。両手がいるから。', '露涅姐姐说，桥没扛过大水就不能有名字。我都想好啦！叫“两手桥”，因为要用两只手嘛。'],
            { set: 'idea2' },
          ] },
        ] },
      ],
      ways: [
        { side: 'right', to: 'bridge', at: 360, when: 'hawser5&crest5', no: [['iori', 'The hawser, and the hour. I can\'t turn up with half of it.', '長綱と、時間。半分だけ持っていくわけには、いかない。', '长缆和时辰，不能只带一半过去。']] },
      ],
    },

    // ───────── the new bridge ─────────
    bridge: {
      name: ['The New Bridge', '新しい橋', '新桥'], pic: 'bg-bridge', width: 2160, floor: [-205, -315], music: 'uneasy', air: 'snow',
      first: [
        { id: 'evening5', when: '!flood5', do: [
          ['', 'The planks hum underfoot. The river has come up to a hand\'s breadth below them.', '足の下で、橋板がうなっている。水は、もう手のひらひとつ下まで来ていた。', '桥板在脚下嗡嗡作响。水已经涨到只差一个巴掌宽。'],
          ['iori', 'There\'s somebody standing at the end, on the last stone. He isn\'t coming on.', '橋のたもとに、だれか立ってる。いちばん端の石の上。こっちへ、来ようとしない。', '桥头有个人，站在最后一块石头上，不肯走上来。'],
        ] },
        { id: 'dawn5', when: 'flood5', do: [
          { light: 1.8 },
          ['', 'When it grows light, the river is brown and tired and three feet lower. Two people are still holding a rope.', '明るくなると、川は茶色くつかれて、三尺も下がっていた。ふたりは、まだ綱をにぎっている。', '天亮了，河水浑黄，没了力气，落下去三尺。那两个人还握着绳子。'],
          ['joren', 'You can let go now, you two.', 'おい、もう、はなしていいんだぞ。', '喂，你们俩可以松手了。'],
          ['doran', 'In a minute.', 'もうすこし。', '再等会儿。'],
          ['lune', 'Same here.', 'わたしも。', '我也是。'],
          { when: 'roll5&!bakerletter', then: [
            ['iori', 'Here. Fresh from Threeford the day before yesterday. It\'s for whoever is standing on the landing and looks cold.', 'はい、これ。おとといの焼きたて。船着き場で、寒そうに立ってる人にって。', '给。三渡口前天刚出炉的，说是给站在码头上、看着冷的人。'],
            ['doran', 'Haven\'t got a hand free.', '手が、あいてない。', '腾不出手。'],
            ['', 'So Iori holds the roll, and he eats it out of her hand like a horse. Neither of them ever mentions it again.', 'それで、イオリがパンを持ち、ドランは馬みたいに、その手から食べた。この話は、二度とだれもしなかった。', '于是伊织拿着面包，他像马一样就着她的手吃了。这件事，两个人后来谁也没再提过。'],
            { set: 'bakerletter' },
          ] },
          { goal: ['Talk to Lune', 'ルネと話す', '跟露涅说说话'] },
        ] },
      ],
      things: [
        // The evening.
        { id: 'doran5', x: 170, z: 0.35, pic: 'h-doran', verb: 'talk', when: '!doranWord', do: [
          { when: 'met5', then: [
            { when: 'roll5&!bakerletter', then: [
              ['iori', 'I\'ve got something for you. It\'s for whoever is standing on the landing and looks cold.', 'あなたに、とどけものです。船着き場で、寒そうに立ってる人にって。', '有样东西要给你。是给站在码头上、看着冷的人的。'],
              ['doran', 'I\'m not cold.', '寒くない。', '我不冷。'],
              ['', 'He eats it in four bites, looking at the water.', '川を見ながら、四口で食べた。', '他望着河水，四口就吃完了。'],
              ['doran', 'Threeford. The one with the oven. …She\'s got better.', '三瀬の、窯のおばさんか。……腕が、あがったな。', '三渡口，那个守着炉子的。……手艺长进了。'],
              { set: 'bakerletter' },
            ], else: [['doran', 'Go on across. I\'ll keep an eye on the bank.', '先に行け。おれは、岸を見てる。', '你们先过去。我看着这边的岸。']] },
          ], else: [
            ['iori', 'Doran!', 'ドランさん！', '多朗！'],
            ['doran', '…You can\'t swim.', '……泳げないくせに。', '……你不会游泳。'],
            ['iori', 'No. Pell floats.', 'はい。ペルさんが、浮くんです。', '不会。佩尔浮得起来。'],
            ['', 'He sits down on the kerb stone, rather suddenly, as if he had only wanted to look at his boots.', 'ドランは、ふいに縁石へ腰をおろした。靴でも見たくなった、というように。', '他忽然在路边石上坐了下来，好像只是想看看自己的靴子。'],
            ['doran', 'I got the wheel shut. Then I walked down. Both banks. I thought I\'d find…', '輪は、閉めた。それから川を下った。両岸を。見つかるのは、てっきり……', '轮子我关上了，然后顺着河走下来，两边都走了。还以为会找到……'],
            ['iori', 'You found us. Come on, they need somebody strong up there.', '見つけてくれました。行きましょう。上で、力のある人がいるんです。', '你找到我们了。走吧，上面正缺个有力气的人。'],
            ['doran', 'Good bridge, that. Whoever built it knew what water does.', 'いい橋だ。水がなにをするか、わかってるやつの仕事だ。', '是座好桥。造它的人知道水会干什么。'],
            { ask: [['"Then come across."', '「なら、渡りましょう」', '“那你就过来啊。”'], ['Look at his feet.', '足もとを見る。', '看看他的脚。']], then: [
              [['doran', 'I\'ll stay on this side.', 'おれは、こっちにいる。', '我就待在这边。']],
              [['', 'The toes of his boots end exactly where the planks begin.', '靴のつま先は、橋板がはじまるところで、ぴたりと止まっていた。', '他的靴尖正好停在桥板开始的地方，一分也没有越过去。']],
            ] },
            { set: 'met5' }, { goal: ['Take the hawser to Lune', '長綱をルネにわたす', '把长缆交给露涅'] },
          ] },
        ] },
        { id: 'pier5', x: 1070, z: 0, verb: 'look', do: [
          { when: 'flood5', then: [
            { when: 'bridgecalm', then: [['', 'The old timbers lie across the piers, upstream, and part the water. It looks as if they had always been meant to.', '古い材木は、橋脚の上手に横たわり、水を分けている。はじめから、そのためにあったみたいに。', '旧木料横在桥墩的上游，把水分开，好像本来就是派这个用场的。']], else: [['', 'Splinters hang in the ropes. Lune has already chalked numbers on the larger ones.', '綱に、木切れがひっかかっている。大きいのには、もうルネがチョークで番号をふっていた。', '绳子上挂着碎木头。大块的，露涅已经用粉笔编好了号。']] },
          ], else: [['', 'On every post there is a small number in chalk. She has started counting at 407.', 'どの杭にも、チョークで小さな番号。四〇七から、はじまっている。', '每根桩子上都用粉笔写着小小的号码，是从四〇七开始数的。']] },
        ] },
        { id: 'lune5b', x: 1260, z: 0.3, pic: 'n-lune', tall: 270, left: true, verb: 'talk', when: 'met5&!doranWord', do: [
          ['lune', 'Ninety yards, and untangled! Right, we… Who\'s that down there who won\'t come on?', '五十尋、しかも、ほどけてる！　よし、これで……ねえ、あそこの、渡ってこない人、だれ？', '二十五丈，还理顺了！好，那就……那边那个不肯上桥的，是谁？'],
          ['iori', 'He says it\'s a good bridge.', '「いい橋だ」って言ってました。', '他说这是座好桥。'],
          ['', 'Lune looks for a long time. Then she puts the end of the rope over her shoulder and walks.', 'ルネは、長いこと見ていた。それから、綱の端を肩にかけて、歩きだした。', '露涅看了很久。然后她把绳头往肩上一搭，走了过去。'],
          { walk: 'lune5b', to: 290 }, { walk: 'iori', to: 410 }, { music: null },
          ['lune', 'You there. The north cable has to be held from this end till the peak is past. By hand. The winch went down the river.', 'そこの人。北の綱を、水の山が過ぎるまで、こっちで持ってて。手で。巻き上げ機は、流されたから。', '那位。北边这根缆，得有人在这头拉着，拉到洪峰过去，用手拉。绞盘已经冲走了。'],
          ['doran', 'Get somebody else. I let go. Twice now.', 'ほかをあたれ。おれは、はなした。もう二回だ。', '找别人吧。我放过手，已经两次了。'],
          ['lune', 'I know about the first time. I was on the other end.', '一回めなら、知ってる。反対の端にいたの、わたしだから。', '头一次我知道。另一头就是我。'],
          { wait: 1.6 },
          ['', 'He looks at her hands first. They are twelve years older. Then he looks at her face.', 'ドランは、まず、その手を見た。十二年ぶん、大きくなった手を。それから、顔を見た。', '他先看她的手，那双手大了十二岁。然后，他才看她的脸。'],
          ['lune', 'I caught hold of a post. I\'ve looked for you everywhere, ever since.', '杭に、つかまったの。それからずっと、あちこち、さがした。', '我抱住了一根桩子。后来我到处找你，一直在找。'],
          ['doran', '…What for?', '……なんで。', '……找我做什么。'],
          ['lune', 'Because you didn\'t know.', 'だって、知らないままでしょ。', '因为你不知道啊。'],
          { ask: [['Say nothing.', '何も言わない。', '什么都不说。'], ['Hold out the rope to him.', '綱を、さしだす。', '把绳子递给他。']], then: [[], []] },
          ['', 'The river doesn\'t wait. He takes the rope, and winds it round his fist, once, twice.', '川は、待ってくれない。ドランは綱をとり、こぶしに巻いた。ひと巻き、ふた巻き。', '河水不等人。他接过绳子，往拳头上绕了一圈，又绕了一圈。'],
          ['doran', 'I won\'t let go.', '……はなさない。', '……我不放手。'],
          ['lune', 'Say it properly.', 'ちゃんと、言って。', '好好说。'],
          ['doran', '…I promise.', '……約束する。', '……我答应你。'],
          { sound: 'kept' }, { set: 'doranWord' }, { join: 'doran' },
          ['', 'It is a grey rope, and it smells of tar. From his fist to hers, it begins to shine.', 'タールくさい、灰色の綱だ。それが、こぶしからこぶしまで、光りはじめた。', '那是一根灰扑扑的绳子，带着焦油味。从他的拳头到她的拳头，它亮了起来。'],
          ['iori:firm', '(It isn\'t red. It\'s only a rope. There\'s just somebody at both ends.)', '（赤くない。ただの綱だ。ただ、両方の端に、人がいる。）', '（它不是红的，只是一根普通的绳子。只不过，两头都有人。）'],
          { set: 'cord5' }, { goal: ['Keep watch on the river side of the bridge', '橋の、川上を見はる', '到桥中间去，盯着上游'] },
        ] },
        { id: 'lune5c', x: 290, z: 0.3, pic: 'n-lune', tall: 270, left: true, verb: 'talk', when: 'cord5&!flood5', do: [
          ['lune', 'He\'s got the bank end round the post and the rest round his arm. Go on, all of you. If anything comes, I\'ll feel it in the rope.', '端は杭にまわして、あとは腕に巻いてる。みんな、行って。何か来たら、綱でわかるから。', '他把一头绕在桩子上，另一头缠在胳膊上。你们都去吧，有东西来，我从绳子上就能感觉到。'],
        ] },
        { id: 'old5', x: 1560, z: 0.35, foe: ['oldbridge'], pic: 'f-oldbridge', tall: 330, left: true, near: 330, when: 'cord5', wall: true, do: [
          ['pell', 'I don\'t wish to alarm anybody. There is a bridge coming down the river.', 'おどかすつもりは、ございませんが。川上から、橋がひとつ、流れてまいります。', '我不想吓着各位。不过，河上漂下来了一座桥。'],
          ['oldbridge', 'WILL…HOLD. THE BRIDGE…WILL…HOLD.', '橋ハ……モツ。橋ハ……モツ。', '桥……不会断。桥……不会断。'],
          ['doran', 'That\'s mine. I said that.', '……おれの言葉だ。あれは。', '……那是我说的。那句话，是我说的。'],
          ['iori', 'It has been trying ever since.', 'あれからずっと、もとうとしてるんだ。', '它从那以后，一直在撑着。'],
          { when: 'm-oldbridge', then: [['iori', '(Post four hundred and six. Nobody ever told it.)', '（四百六番。だれも、教えてあげてないんだ。）', '（四百零六号。从来没有人告诉过它。）']] },
          { fight: ['oldbridge'], music: 'boss', calm: 'bridgecalm' },
          { when: 'bridgecalm', then: [
            ['', 'The old bridge turns in the current, quite slowly, and lays itself against the new piers, upstream. The water breaks on it. It holds.', '古い橋は、流れの中でゆっくりと向きをかえ、新しい橋脚の上手に、身を横たえた。水がくだける。橋は、もっている。', '旧桥在水流里慢慢转过身，横靠在新桥墩的上游。水撞在它身上，碎开了。它撑住了。'],
            { give: 'splice' },
          ], else: [
            ['', 'The old bridge comes apart, beam by beam, and slides through under the new one without so much as a scratch.', '古い橋は、はりの一本一本にほどけて、新しい橋の下を、きずひとつつけずに、すりぬけていった。', '旧桥散开了，一根梁一根梁地从新桥下面滑过去，连一道划痕都没有留下。'],
          ] },
          { sound: 'ring' },
          ['joren', 'Eleven o\'clock! Here it comes! HOLD ON!', '十一時だ！　来るぞ！　つかまれえ！', '十一点！来了！抓紧！'],
          { set: 'flood5' }, { dark: 1.4 }, { wait: 1 }, { go: 'bridge', at: 460 },
        ] },

        // The morning.
        { id: 'lune5d', x: 290, z: 0.3, pic: 'n-lune', tall: 270, verb: 'talk', when: 'flood5', do: [
          { when: 'letter5', then: [
            { when: 'bridgename', then: [['lune', 'I\'m carving the sign. He\'s been told he may hold the ladder.', 'いま、看板をほってるとこ。あの人には、はしごを持たせてあげる。', '我在刻桥牌。至于他，我准他扶梯子。']], else: [
              { when: 'idea1&idea2', then: [
                ['lune', 'It\'s been through its flood. I suppose it can have a name now. Only I\'m no good at that sort of thing.', '大水を、こえたからね。もう、名前をつけてもいいか。でも、そういうの、にがてなんだ。', '它扛过大水了，可以有名字了吧。只是我不擅长这个。'],
                ['iori', 'I\'ve been collecting.', 'じつは、集めてあります。', '我倒是替你收集了几个。'],
                { ask: [['"Still There"', '「まだある橋」', '“还在桥”'], ['"Both Hands"', '「両手橋」', '“两手桥”'], ['"Four Hundred and Seven"', '「四〇七」', '“四〇七”']], then: [
                  [['lune', '"Still There." You\'d see it from the bend, and know. …That\'s Joren, isn\'t it. He\'ll be unbearable.', '「まだある橋」。川のまがり角から見て、ああ、ある、って。……ヨーレンじいさんだね。いばるぞ、あの人。', '“还在桥”。船一拐过弯来，抬头就看见，哦，还在。……是约伦老爹想的吧，他要得意死了。']],
                  [['lune', '"Both Hands." Yes. One of mine, one of his.', '「両手橋」。うん。わたしのと、あの人ので、両手。', '“两手桥”。嗯，我一只，他一只。']],
                  [['lune', 'You\'ve been reading my posts. …It isn\'t the end of the old one, you see. It\'s only the next number.', '杭の番号、見たんだ。……そう。前の橋の終わりじゃなくて、つぎの番号ってだけ。', '你看了我桩子上的号。……对，这不是旧桥没了，只是接着往下数。']],
                ] },
                { sound: 'untie' },
                ['', 'She chalks it on the first plank. Pell takes off his cap to it.', 'ルネは、いちばんはじめの橋板に、チョークで書いた。ペルが、帽子をとって一礼した。', '她用粉笔把名字写在第一块桥板上。佩尔冲它脱帽行了个礼。'],
                { set: 'bridgename' }, { coins: 40 },
              ], else: [['lune', 'It could have a name now. Ask about in the bay, will you? Joren has an opinion, and Pim has a better one.', 'もう、名前をつけてもいいころかな。浜で、きいてきてくれる？　ヨーレンじいさんが何か言ってた。ピムのほうは、もっといいのを。', '现在可以起名字了。你去湾里替我问问好吗？约伦老爹有主意，皮姆的主意更好。']] },
            ] },
          ], else: [
            ['lune', 'I did write to you, you know. The week after. "To the Bridge Keeper." You never answered.', 'わたし、手紙書いたんだよ。つぎの週に。「橋守さま」って。返事、くれなかった。', '我给你写过信的，就在第二个礼拜。写着“守桥人收”。你一直没回。'],
            ['pell', 'Oh dear. Oh dear, oh dear. The late box.', 'ああ。ああ、なんということ。遅れ箱の。', '哎呀。哎呀呀。是迟到箱里的那封。'],
            ['', 'Doran reaches into his coat. The envelope is still where he put it, very carefully, at the station.', 'ドランが、外套の内に手を入れた。封筒は、宿でしまったところに、そのまま、ていねいに入っていた。', '多朗把手伸进大衣里。那封信还好好地待在老地方，在邮站时他放得那么小心。'],
            ['', '"Dear Bridge Keeper. I am all right, I had a post. Papa says you are sad. Please don\'t be. I am learning to swim. Lune."', '「はしもりさんへ。わたしはげんきです。くいがありました。おじさんがかなしんでいると、パパがいいます。かなしまないでください。およぎをならっています。ルネ」', '“守桥人叔叔：我没事，我抱住了一根桩子。爸爸说你很难过，请你不要难过。我在学游水。露涅。”'],
            ['', 'He needs a long time for four lines.', 'たった四行に、ずいぶん長くかかった。', '短短几行字，他看了很久。'],
            ['doran', 'You\'ve spelled "bridge" wrong.', '……「橋」の字が、まちがってる。', '……“桥”字写错了。'],
            ['lune', 'I can do it now.', 'いまは、書ける。', '现在会写了。'],
            { set: 'letter5' }, { goal: ['See who is coming from the city side', '都のほうから来るのは、だれ？', '看看城那边来的是谁'] },
          ] },
        ] },
        { id: 'piri5', x: 1760, z: 0.4, pic: 'h-piri', left: true, near: 230, when: 'letter5&!piriWord', do: [
          { music: null },
          ['piri', 'Don\'t say anything. Nobody say anything.', 'なにも言わないで。だれも、なにも言わないで。', '什么都别说。谁都别说话。'],
          ['', 'She has no hood on, and only one shoe. She holds out her right hand, open. It\'s empty.', '頭巾もなく、靴も片方だけ。ピリは、右手をひらいて、つきだした。からっぽだった。', '她没戴兜帽，鞋也只剩一只。她伸出右手，摊开，里面是空的。'],
          ['piri:sad', 'My name. I haven\'t got it. Go on, laugh. I had them both, one in each hand. But there\'s this grating. You only get one fist through.', 'あたしの名前。持ってこれなかった。笑いなよ。両手に、ひとつずつ持ってたの。でも、鉄格子がさ。こぶし、ひとつしか通らなくて。', '我的名字，没拿出来。笑吧。我本来两只手里各攥着一个。可是那儿有道铁栅栏，只伸得过一只拳头。'],
          { wait: 0.8 },
          ['', 'She opens the left one.', 'ピリは、左手をひらいた。', '她摊开了左手。'],
          { thread: true },
          { ask: [['"You sold it."', '「……売ったくせに」', '“是你把它卖掉的。”'], ['"You\'ve lost a shoe."', '「……靴、片方ないよ」', '“……你鞋掉了一只。”']], then: [
            [['piri', 'Yes.', 'うん。', '嗯。'], ['piri', 'I sold you. That\'s the word. I know what it costs, I looked it up.', 'あんたを、売った。そういうこと。いくらになるかも、知ってる。調べたから。', '我把你卖了，就是这么回事。我知道这是个什么价，我查过的。']],
            [['piri', 'Stop that! Stop being nice! I had a whole speech for you shouting!', 'やめてよ！　やさしくしないで！　どなられる用の、せりふ考えてきたのに！', '你别这样！别对我好！我一路上想好的话，都是给你骂我的时候用的！']],
          ] },
          ['piri', 'I won\'t lie to you. Not ever again. I…', 'もう、うそつかない。あんたには、二度と。……あたし、', '我再也不骗你了。以后都不骗。……我，'],
          ['piri', 'I promise. …That\'s the first time I\'ve said it. You\'d better put it somewhere safe.', '約束する。……はじめて言ったんだからね、これ。なくしたら、承知しないから。', '我答应你。……这三个字，我是第一次说。你最好给我收好了。'],
          ['iori', 'Then hold this end.', 'じゃあ、こっちの端、持って。', '那，你拿着这一头。'],
          { sound: 'kept' }, { set: 'piriWord' }, { join: 'piri' }, { music: 'home' },
          ['doran', 'You walked all night on one shoe.', '片方の靴で、ひと晩歩いたのか。', '一只鞋走了一夜？'],
          ['piri', 'I borrowed a cart. …I took a cart. See? It\'s started already, it\'s horrible.', '荷車を借りたの。……盗んだの。ほら、もう始まってる。最悪。', '我借了辆车。……偷了辆车。看见没，已经开始了，太可怕了。'],
          { set: 'piri5' }, { goal: ['Decide what to do next', 'これからのことを話す', '商量接下来怎么办'] },
        ] },
        { id: 'plan5', x: 1960, z: 0.4, near: 190, when: 'piri5', do: [
          ['iori', 'Did he try to cut it?', 'あの人、これを切ろうとした？', '他剪过这根绳子吗？'],
          ['piri', 'Once. The scissors went right through, and it wasn\'t cut. He just looked at it. "Of course," he said. "It isn\'t mine."', 'いっぺんだけ。はさみは閉じたのに、切れてないの。じっと見て、言ってた。「そうか。わたしの約束ではないからな」って。', '剪了一次。剪刀明明合上了，绳子却没断。他就看着它，说：“也对，这又不是我的承诺。”'],
          ['piri', 'So he\'s taken the big rope and gone up to tie the mountain down. There\'s a gate under the Archive.', 'それで、あの太い綱を持って、山をしばりにいった。文書庫の下に、門があるの。', '所以他带着那根粗绳子，上去捆那座山了。档案库底下有一道门。'],
          ['doran', 'Then that\'s our way.', 'なら、道はそこだ。', '那我们也走那儿。'],
          ['iori', 'And your knot is in there. You could carry only one. We are four.', 'ピリの結び目も、そこにある。ひとりじゃ、ひとつしか持てなかった。でも、いまは四人いるよ。', '你的结也在里面。你一个人只带得走一样，可我们有四个人。'],
          ['piri', '…There\'s something else in there now. It got up when I pulled the drawer. I didn\'t want to say.', '……いま、別のものもいるの。引き出しを抜いたら、起きちゃった。言いたくなかったけど。', '……现在里面还有别的东西。我一抽开抽屉，它就起来了。我本来不想说的。'],
          ['pell', 'But you did say. Bravo, miss.', 'でも、おっしゃいました。ごりっぱです。', '可是您说了。了不起，小姐。'],
          { set: 'plan5' }, { goal: ['Over the bridge, back to the Archive', '橋を渡って、文書庫へもどる', '过桥，回档案库去'] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'bay', at: 2040 },
        { side: 'right', to: 'archive5', at: 110, when: 'plan5', no: [['iori', 'That\'s the road to the city. Not yet.', 'あっちは、都への道。まだ、行けない。', '那是进城的路。还不是时候。']] },
      ],
    },

    // ───────── the archive, for the second time ─────────
    archive5: {
      name: ['The Archive', '文書庫', '档案库'], pic: 'bg-archive', width: 2160, floor: [-165, -315], tint: '#1a235078', music: 'uneasy', air: 'threads',
      first: [{ id: 'again5', do: [
        ['piri', 'It was tidy when I left. …It was tidier.', 'あたしが出たときは、きれいだったよ。……もうちょっとは。', '我走的时候还挺整齐的。……起码比现在整齐。'],
        ['', 'Every drawer stands open. Cut cords are crawling along the floor, all in one direction, like ants that have found something.', '引き出しが、ひとつのこらず開いている。切られたひもが、床をはっていく。何かを見つけたアリみたいに、みんなおなじほうへ。', '所有抽屉都开着。剪断的绳子在地上爬，全都朝着同一个方向，像找到了什么的蚂蚁。'],
        ['doran', 'Downstairs.', '下だな。', '在下面。'],
        { goal: ['Follow the cut cords', '切られたひもを追う', '跟着那些剪断的绳子走'] },
      ] }],
      things: [
        { id: 'halves1', x: 560, z: 0.5, foe: ['halfword', 'halfword', 'halfword'], pic: 'f-halfword', tall: 120, near: 130, do: [
          ['iori', '"I\'ll alw…" "We\'ll nev…" They were cut in the middle of the word.', '「ずっと、いっし……」「けっして、わす……」。言葉のまんなかで、切られてる。', '“我永远……”“我们绝不……”话说到一半就给剪断了。'],
          { fight: ['halfword', 'halfword', 'halfword'] },
        ] },
        { id: 'pdrawer5', x: 860, z: 0, verb: 'look', do: [
          { when: 'pdrawer5', then: [['piri', 'I stood here for quite a while, you know. With one in each hand.', 'ここで、けっこう長いこと立ってたんだ。両手に、ひとつずつ持って。', '我在这儿站了好一会儿呢，两只手里一样一个。']], else: [
            ['piri', 'P. That\'s mine. That\'s where I was, for thirteen years.', 'Pの棚。あたしのとこ。ここに、十三年いたの。', 'P 字头。这格是我的，我在里面待了十三年。'],
            ['', 'The drawer is empty. In the dust there is a small clean spot, the size of a knot.', '引き出しは、からだった。ほこりの中に、結び目ひとつぶんだけ、きれいなところがある。', '抽屉是空的。灰里有一小块干净的地方，正好一个结那么大。'],
            ['piri', 'It\'s crawled off with the others. Thanks a lot, me.', 'ほかのと、いっしょに行っちゃった。まったく、あたしってやつは。', '它跟别的一块儿爬走了。我可真行。'],
            { set: 'pdrawer5' },
          ] },
        ] },
        { id: 'crate5', x: 1210, z: 0, verb: 'look', do: [
          { when: 'm-oath', then: [['iori', 'Forty thousand cords, and he never had to look up a single name.', '四万本。それでも、名前を調べたことは一度もなかった。', '四万根绳子，他从来不用去查名字。']], else: [
            ['iori', 'Crates from Threeford. Master Ansel\'s. All cut… and here\'s one that has only one end.', '三瀬からの木箱。アンセル師匠の。ぜんぶ、切られてる……これだけ、端がひとつしかない。', '是三渡口运来的箱子，安塞尔师父的。全都剪断了……这根只有一头。'],
            ['', '"What is tied here I will keep until it is fetched. Ansel."', '「ここで結ばれたものは、取りにくる日まで、わたしが預かる。アンセル」', '“凡是在这里打下的结，我替你们保管，直到有人来取。安塞尔。”'],
            ['iori', 'The keeper\'s oath. He had that cut, too. And ever since, nobody\'s been keeping them.', '結び手の誓いだ。これも、切らせたんだ。それからずっと、だれにも預かってもらえてない。', '是结匠的誓言。他把这个也剪了。从那以后，就再没有人替它们看着了。'],
            { memory: 'm-oath' },
          ] },
        ] },
        { id: 'stuck5', x: 1560, z: 0.45, foe: ['drawer', 'halfword', 'halfword'], pic: 'f-drawer', tall: 200, left: true, near: 140, wall: true, do: [
          ['piri', 'That one never opened. I pulled at it for an hour once.', 'あれ、ぜったい開かないの。一時間ひっぱったこと、ある。', '那个从来打不开。我有一次拽了一个钟头。'],
          ['iori', '"I\'ll explain it to you later."', '「あとで、ちゃんと説明するから」', '“以后再跟你解释。”'],
          ['piri', 'Oh, one of THOSE.', 'うわ、いちばんやなやつ。', '哦，原来是这种，最讨厌了。'],
          { fight: ['drawer', 'halfword', 'halfword'] }, { give: 'soup' },
        ] },
        { id: 'stairs5', x: 1900, z: 0, verb: 'enter', do: [{ dark: 0.5 }, { go: 'mountgate', at: 130 }] },
      ],
      ways: [{ side: 'left', to: 'bridge', at: 2050 }],
    },

    // ───────── the mountain gate ─────────
    mountgate: {
      name: ['The Mountain Gate', '山の門', '山门'], pic: 'bg-mountgate', width: 1440, floor: [-200, -315], music: 'uneasy', air: 'threads',
      first: [{ id: 'gate5', do: [
        ['', 'A gate as high as a house, half open. Snow lies on the lowest step. In front of it something is breathing with a great many voices.', '家ほども高い門が、半分ひらいている。いちばん下の段には、雪。そのまえで、何かが、たくさんの声で息をしていた。', '一道房子那么高的门，半开着，最下面一级台阶上积着雪。门前有个东西，正用许许多多的声音呼吸。'],
      ] }],
      things: [
        { id: 'marks5', x: 330, z: 0, verb: 'look', do: [
          ['doran', 'Drag marks. The rope. Took it up on a sledge, by himself.', '引きずったあとだ。綱を、そりで。それも、ひとりで。', '有拖痕。他用雪橇把绳子拉上去了，一个人拉的。'],
          ['iori', 'He could have ordered somebody.', '人に、命令することもできたのに。', '他明明可以叫别人去的。'],
          ['doran', 'Yes.', 'ああ。', '嗯。'],
        ] },
        { id: 'oath5', x: 900, z: 0.35, foe: ['oath'], pic: 'f-oath', tall: 350, left: true, near: 340, wall: true, do: [
          ['oath', 'I\'LL AL… WE\'LL NEV… YOU CAN COU… ONLY UNT…', 'ズット、イッ…… ケッシテ、ワス…… マカセ…… キット、カエ……', '我永远…… 我们绝不…… 包在我身…… 一定会回……'],
          ['piri', 'Whose is it?', 'これ、だれの？', '这是谁的？'],
          ['iori', 'Nobody\'s. Everybody took their end away.', 'だれのでもない。みんな、自分の端を持って帰っちゃったから。', '谁的都不是。每个人都把自己那一头拿走了。'],
          ['doran', 'Then somebody has to take one. I won\'t let go.', 'なら、だれかが持つしかない。……おれは、はなさない。', '那总得有人来拿。……我不放手。'],
          ['piri', 'I\'ll come back for every single one. That\'s two now. It gets easier. It\'s disgusting.', 'ぜんぶ、取りにもどってくる。約束。……二回めだ。だんだん楽になるね。気持ちわる。', '我会回来，一根一根都领走。我答应。……第二次了，越说越顺口，真恶心。'],
          ['pell', 'And it will arrive. I say so quite formally.', 'かならず、お届けいたします。正式に、申しあげます。', '而且一定送到。我郑重地说。'],
          { when: 'm-oath', then: [['iori', '(I know whose job it was. And whose it could be.)', '（だれの仕事だったか、知ってる。これから、だれの仕事か、も。）', '（我知道这从前是谁的活儿，也知道以后可以是谁的。）']], else: [['iori:firm', 'And I\'ll set you free. Now it holds.', 'わたしが、ほどく。こんどは、ちゃんと結べる。', '由我来解开。这一回，系得住了。']] },
          { fight: ['oath'], music: 'boss', calm: 'oathcalm' },
          { when: 'oathcalm', then: [
            ['', 'The heap lies down. Then it sorts itself, cord by cord, into rows, just as they used to hang in Threeford.', '山が、横になった。それから、ひもは一本ずつ、三瀬の棚にかかっていたとおりに、自分で並びはじめた。', '那一大堆躺了下来。接着，绳子一根一根自己排好了队，跟当年挂在三渡口的时候一模一样。'],
            ['iori', 'Wait for me. I\'ll come and fetch you all home. That\'s my work.', '待ってて。みんな、連れて帰るから。それが、わたしの仕事だから。', '等着我，我会来接你们回家。这是我的活儿。'],
            { give: 'keephook' },
          ], else: [
            ['', 'It falls asunder into thousands of small ends. They lie still, as after a long day.', '何千という、小さな糸の端にほどけた。長い一日のあとみたいに、もう動かない。', '它散成了几千截小小的线头，静静地躺着，像忙完了长长的一天。'],
          ] },
          { set: 'oathdone' }, { music: 'still' }, { goal: ['Look for Piri\'s knot', 'ピリの結び目をさがす', '找琵莉的结'] },
        ] },
        { id: 'name5', x: 600, z: 0.1, verb: 'look', when: 'oathdone', do: [
          { when: 'name5', then: [['piri', 'I looked again. It still says goose.', 'もう一回見たけど、やっぱりガチョウって書いてある。', '我又看了一遍，上面还是写着鹅。']], else: [
            ['iori', 'Piri. This one has a label.', 'ピリ。これ、名札がついてる。', '琵莉，这个上面有标签。'],
            ['', '"Piri, aged six. Pledged against eleven coins and a goose."', '「ピリ、六歳。銅貨十一枚とガチョウ一羽のかたに」', '“琵莉，六岁。抵十一个铜板，外加一只鹅。”'],
            ['piri', 'A goose.', 'ガチョウ。', '一只鹅。'],
            ['doran', 'Perhaps it was a good goose.', '……いいガチョウだったのかもしれん。', '……没准是只好鹅。'],
            ['iori', 'There\'s something on the back. "Creditor deceased." Nine years ago. Nobody has been holding the other end.', '裏にも書いてある。「債権者、死亡」。九年まえ。もう片方は、だれも持ってなかったんだ。', '背面还有字：“债主已故。”是九年前的事。另一头，早就没有人拿着了。'],
            ['piri', '…Then who have I been running away from?', '……じゃあ、あたし、だれから逃げてたの。', '……那我一直在躲谁啊？'],
            { ask: [['"Shall I untie it?"', '「ほどこうか？」', '“我来解开它？”'], ['Give it to her.', 'ピリに、わたす。', '递给她。']], then: [[['piri', 'No. Give it here.', 'ううん。貸して。', '不，给我。']], []] },
            { sound: 'untie' },
            ['', 'She does it with her thimbles on. It doesn\'t shine. It just comes undone, like a shoelace.', '指ぬきをつけたまま、自分でほどいた。光りはしない。靴ひもみたいに、ただ、ほどけた。', '她戴着顶针，自己解开了。它没有发光，就那么松开了，像一根鞋带。'],
            { give: 'pricetag' }, { set: 'name5' }, { goal: ['Go through the mountain gate', '山の門をくぐる', '穿过山门'] },
          ] },
        ] },
        { id: 'light5', x: 850, z: 0.4, near: 130, when: 'name5', do: [
          ['pell', 'Miss Iori. Forgive me. Would you hold your wrist just so? A little nearer to my bag.', 'イオリさま。失礼ですが、お手を、そのまま。もうすこし、かばんのほうへ。', '伊织小姐，恕我冒昧，您的手腕能不能别动？再靠近我的邮包一点。'],
          { thread: true },
          ['', 'In the light of the red cord, the washed-out ink comes back, one stroke after another. "To be opened by Iori."', '赤いひもの明かりで、流れたインクが、一画ずつ、もどってきた。「イオリさま」。', '在红绳的光里，被水浸花的墨迹一笔一笔回来了：“伊织收。”'],
          ['iori', 'I said so. I said so, at the station! Why didn\'t it open?', 'わたし、言ったよね。宿で、そう言ったのに。どうして開かなかったの？', '我说过的。在邮站我就是这么念的！那它为什么没打开？'],
          ['pell', 'There is a second line. "Knot-House, the attic, under the round window." It wants to be read there. Nowhere else.', 'つづきが、ございます。「結び屋、屋根裏、丸窓の下」。そこで読め、ということでございますね。ほかでは、なく。', '后面还有一行：“结屋，阁楼，圆窗下。”它要在那儿念才行，别处都不算。'],
          { ask: [['"Then it\'s a long way yet."', '「じゃあ、まだ遠いね」', '“那还远着呢。”'], ['"She knew I\'d be sitting there."', '「あそこで待ってるって、わかってたんだ」', '“她知道我会坐在那儿等。”']], then: [[], [['pell', 'I believe she did, miss.', 'ご存じだったのだと、思います。', '我想她是知道的，小姐。']]] },
          ['pell', 'I have thought about it. I shall not deliver it. I would rather go up the mountain with you.', '考えたのでございますが、お届けするのは、やめにいたします。それよりも、ごいっしょに、山へ。', '我考虑过了，这封信我不送了。我更想陪您上山。'],
          ['iori', 'No. You promised. When we\'re back, all of us.', 'だめ。約束したでしょう。帰ってきたら。みんなで。', '不行，你答应过的。等我们回去，大家一起回去。'],
          ['pell', 'When we are back. …Very good, miss.', '帰ってきたら。……かしこまりました。', '等我们回去。……遵命，小姐。'],
          { set: 'gateopen' }, { goal: ['Go up Mount Hush', '默山へのぼる', '上默山'] },
        ] },
        { id: 'steps5', x: 1035, z: 0, verb: 'enter', when: 'oathdone', do: [
          { when: '!gateopen', then: [['iori', 'Not yet. We came to fetch something.', 'まだ。取りにきたものが、あるから。', '还不行，我们是来拿东西的。']], else: [
            ['piri', 'Snow. Stairs. Wonderful. Who\'s got the blankets?', '雪。階段。さいこう。毛布、だれが持ってる？', '雪，台阶，太棒了。毯子在谁那儿？'],
            ['doran', 'You.', 'おまえだ。', '在你那儿。'],
            { dark: 1 }, { go: 'stairs', at: 120 },
          ] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'archive5', at: 1840 },
      ],
    },
  },
};
