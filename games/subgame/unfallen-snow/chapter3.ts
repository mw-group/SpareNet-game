// The Unfallen Snow, chapter 3: a white plain, a post office nobody closed, and a night behind a wall of snow.
// Each language is written for itself; the lines say the same, not word for word.

import type { Chapter } from './chapters';
import { CHAPTER_NAMES } from './words';

export const CHAPTER3: Chapter = {
  name: CHAPTER_NAMES[2],
  start: 'flat', at: 100,
  memories: {
    'm-snowman': [['Aldo\'s Scarf', 'アルドのえりまき', '阿尔多的围巾'], ['Aldo was six. He built a snowman, wound his striped scarf round its neck and said: "Wait here, I\'ll be out again in a minute." Then he fell ill, and the family moved away. He is ninety now.', 'アルドは六つだった。雪だるまを作り、しまのえりまきを巻いて、「ここで待ってて、すぐ出てくるから」と言った。それから熱を出し、一家は引っこした。いまは九十歳だ。', '那年阿尔多六岁。他堆了一个雪人，给它围上自己的条纹围巾，说：“你在这儿等着，我马上出来。”后来他发了高烧，一家人搬走了。如今他九十岁。']],
  },
  places: {
    // ───────── the Long Flat ─────────
    flat: {
      name: ['The Long Flat', '長原', '长原'], pic: 'bg-flat', width: 2160, floor: [-150, -315], music: 'road', air: 'snow',
      first: [{ id: 'flat', do: [
        { dark: 0 }, { chapter: 3 }, { light: 1.2 },
        ['piri', 'This isn\'t a road. This is a sheet of paper somebody forgot to write on.', 'これ、道じゃないよ。だれかが書きわすれた紙だよ。', '这哪是路，这是一张有人忘了写字的白纸。'],
        ['doran', 'Follow the poles. Every hundred steps there\'s one.', '棒をたどれ。百歩ごとに立ってる。', '跟着杆子走，每一百步有一根。'],
        ['iori', 'In Hearthlee I\'d have been so glad of all this snow. One flake would have been enough.', 'ヒダマリ村にこの雪があったら、どんなにうれしかっただろう。ひとひらで、よかったのに。', '要是向阳坪有这么多雪，我不知会多高兴。其实只要一片就够了。'],
        ['piri', 'You WANT it to snow? Didn\'t your mother say she\'d be back before…', '降ってほしいの？　だって、お母さん、雪が降るまえに帰るって……', '你盼着下雪？你妈妈不是说下雪以前就……'],
        ['iori', 'If it snows, I know. That\'s all. Then I know, one way or the other.', '降ったら、わかるから。それだけ。どっちにしても、わかるから。', '下了，我就知道了。就是这样。不管是哪一种，总归是知道了。'],
        { goal: ['Cross the Long Flat to the north', '長原を北へわたる', '往北穿过长原'] },
      ] }],
      things: [
        { id: 'stones', x: 520, z: 0.5, foe: ['milestone', 'kite'], pic: 'f-milestone', tall: 130, near: 130, do: [
          ['doran', 'That milestone\'s been walking beside us for a while.', 'あの一里塚、さっきからついてくるな。', '那块里程碑跟着我们走了好一阵了。'],
          ['iori', '"We\'re nearly there." How often do people say that to children?', '「もうすぐ着くよ」。大人は子どもに、何回そう言うんだろう。', '“快到了。”大人对孩子说过多少遍啊。'],
          { fight: ['milestone', 'kite'] },
        ] },
        { id: 'marit', x: 840, z: 0.35, pic: 'n-marit', tall: 250, verb: 'talk', do: [
          { when: 'marit', then: [['marit', '"She has your nose." Forty times I\'ve read it. I\'m turning the sledge round. Who cares about turnips.', '「鼻が、母さんにそっくりです」。もう四十回は読んだよ。そりを、南へ向けるんだ。カブなんか知るもんか。', '“她的鼻子像您。”我读了四十遍了。我这就把雪橇掉头，谁还管什么芜菁。']], else: [
            { when: 'letter-marit', then: [
              ['iori', 'Are you Marit, of the third pole? This is for you. It\'s… a little late.', '三本めの棒の、マリットさん？　これ、あなた宛てです。すこし……おくれましたけど。', '您是第三根杆子的玛丽特吗？这是您的信。来得……晚了一点。'],
              ['marit', 'From my boy? He doesn\'t write. We quarrelled. Seven years ago he went off and slammed the…', 'せがれから？　あの子は書きゃしないよ。けんか別れでね。七年まえ、戸をたたきつけて……', '我儿子写的？他才不会写信。我们吵翻了，七年前他把门一摔就……'],
              ['', 'She reads. Then she sits down on her sledge, in the middle of the plain, and reads it again.', '読んだ。それから、原っぱのまんなかで、そりに腰をおろして、もう一度読んだ。', '她读完了。然后就在这片大平原中间，坐到雪橇上，又读了一遍。'],
              ['marit', 'It\'s from the first winter. He wrote at once. I have a granddaughter. She must be six.', '最初の冬の手紙だ。あの子、すぐに書いたんだ。孫がいるって。もう六つになるじゃないか。', '是头一年冬天写的。他当时就写了。我有个孙女，现在该有六岁了。'],
              ['marit', 'All those years I thought, he promised to write, and look. And he had. He HAD.', '書くって約束したくせにって、ずっと思ってた。書いてたんだよ。ちゃんと、書いてたんだ。', '这些年我一直想：说好了写信，你看看。可是他写了。他真的写了。'],
              { sound: 'untie' }, { give: 'coat3' }, { set: 'marit' },
            ], else: [
              ['marit', 'Turnips, turnips. If you\'re looking for shelter, there\'s the old post station. Nobody\'s there any more. There\'s always a light, though.', 'カブだよ、カブ。雪よけをさがしてるなら、古い郵便の宿があるよ。もうだれもいない。なのに、いつも明かりがついてる。', '芜菁，芜菁。你们要是找地方避雪，前面有个老邮站，早就没人了，可是总亮着灯。'],
              ['piri', 'That\'s the sort of sentence people say right before something eats them.', 'それ、何かに食べられる直前に聞くやつだよね。', '一般听到这种话，后面就该被什么东西吃掉了。'],
            ] },
          ] },
        ] },
        { id: 'kites', x: 1130, z: 0.6, foe: ['kite', 'kite', 'milestone'], pic: 'f-kite', tall: 170, near: 130, do: [
          ['piri', 'Kites. In this wind. Who\'s holding the strings?', '凧だ。この風に。糸、だれが持ってるの？', '风筝。这么大的风。是谁牵着线？'],
          ['iori', 'Nobody. "We\'ll fly it when it gets warmer."', 'だれも。「あたたかくなったら、あげようね」。', '没有人。“等天暖和了，我们去放。”'],
          { fight: ['kite', 'kite', 'milestone'] },
        ] },
        { id: 'box', x: 1390, z: 0, verb: 'look', do: [
          { when: 'box', then: [['iori', 'It says: "Next collection: soon."', '「次の取り集め：まもなく」と書いてある。', '上面写着：“下次开箱：不久。”']], else: [
            ['iori', 'A letter box, out here. Somebody has cleared the snow off it this morning.', 'こんなところに、郵便箱。けさ、だれかが雪をはらってある。', '这种地方有个信箱，今天早上有人把上面的雪扫掉了。'],
            ['doran', 'No footprints.', '足あとがない。', '没有脚印。'],
            { coins: 25 }, { set: 'box' },
          ] },
        ] },
        { id: 'station', x: 1610, z: 0, verb: 'enter', do: [{ go: 'station', at: 150 }] },
        { id: 'storm', x: 1960, z: 0.5, near: 150, when: '!pell', do: [
          ['doran', 'Sky\'s coming down. We won\'t get far tonight.', '空が落ちてくるぞ。今夜は、もう進めん。', '天要压下来了，今晚走不远。'],
          ['piri', 'There was a light back there. Even if it eats us, it\'ll be warm inside.', 'さっき、明かりがあったよ。食べられるにしても、中はあったかいでしょ。', '刚才那边有灯。就算被吃掉，肚子里好歹是暖和的。'],
          { walk: 'iori', to: 1700 }, { goal: ['Shelter in the old post station', '古い郵便の宿で雪をよける', '去老邮站避雪'] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'threeford', at: 2050 },
        { side: 'right', to: 'wall', at: 110, when: 'pell', no: [['doran', 'Not in this. We\'d walk in a circle.', 'この雪じゃ、だめだ。ぐるぐる回るだけになる。', '这种天气不行，只会原地打转。']] },
      ],
    },

    // ───────── the post station ─────────
    station: {
      name: ['The Post Station', '郵便の宿', '老邮站'], pic: 'bg-station', width: 1440, floor: [-170, -310], scale: 1.12, music: 'still', air: 'dust',
      first: [{ id: 'station', do: [
        ['', 'A lamp is burning. Letters lie in perfect stacks up to the ceiling. In between, a coat is walking up and down.', '明かりがともっている。手紙が、天井まできっちり積んである。そのあいだを、外套がひとつ、行ったり来たりしていた。', '屋里点着灯。信一摞一摞码得整整齐齐，一直堆到天花板。信堆中间，有一件大衣在走来走去。'],
        ['iori', 'Excuse us, sir. We\'re only…', 'すみません、おじゃまします。わたしたち……', '先生，打扰了，我们只是……'],
        ['', 'It turns round. There is nobody in it.', '外套がふりむいた。中には、だれもいなかった。', '它转过身来。里面没有人。'],
        ['piri', 'I SAID so! What did I say!', 'ほら！　ほら言った！　言ったでしょ！', '我说什么来着！我说什么来着！'],
        ['pell', 'Oh dear. Customers. And I haven\'t swept. Please forgive the state of the floor.', 'これはこれは。お客さまでございますか。床も掃かずに、まことに申しわけございません。', '哎呀，有客人。我地都还没扫，实在失礼了。'],
        ['pell', 'Pell. Postal service. Is it about a complaint? It usually is. I do apologise.', 'ペルと申します。郵便の者でございます。苦情でいらっしゃいますか。たいていは、そうでして。申しわけございません。', '我叫佩尔，是送信的。您是来投诉的吧？一般都是。非常抱歉。'],
        { goal: ['Talk to the coat', '外套と話す', '跟那件大衣说说话'] },
      ] }],
      things: [
        { id: 'pell', x: 760, z: 0.35, pic: 'h-pell', left: true, verb: 'talk', when: '!pell', do: [
          { when: 'swarm', then: [], else: [
            ['iori', 'You can talk. The others only ever say their promise.', 'あなたは、話せるんですね。ほかのみんなは、自分の約束しか言わないのに。', '你会说话。别的那些，都只会重复自己的承诺。'],
            ['pell', 'One reads a great deal in this work. Only the envelopes, of course.', 'この仕事は、字を読むことが多うございますから。もちろん、封筒だけでございますが。', '干这一行，字看得多了。当然，只看信封。'],
            ['pell', 'My postman hung me on that hook, forty years ago, and said, "I\'ll be back for the last round." So I thought I had better start without him.', 'わたくしを着ておりました者が、四十年まえ、あの釘に掛けて申しました。「最後の配達には戻るよ」と。それで、先に始めておこうと思いまして。', '四十年前，穿我的那位邮差把我挂在那个钩子上，说：“最后一趟我会回来的。”我就想，不如我先送起来吧。'],
            ['pell', 'All of these are delivered, or returned, or wept over. There is only… Oh, no. Not now. Pardon me, they\'re restless again.', 'ここにあるものは、すべて配りおえたか、返したか、泣いていただいたものでございます。残っておりますのは……ああ、いけません。また、さわぎだしました。', '这里的信，要么送到了，要么退回了，要么已经有人为它哭过了。只剩下……哎呀，不好，它们又闹起来了。'],
            { fight: ['lateletters', 'lateletters', 'milestone'] },
            ['pell', 'You stood in front of the pigeonholes. That was extremely kind. Nobody ever stands in front of the pigeonholes.', '棚のまえに、立ってくださいましたね。なんとご親切な。棚をかばってくださるかたなど、いままで、おひとりも。', '您挡在了信格子前面。您真是太好了，从来没有人会去护着信格子。'],
            { set: 'swarm' },
          ] },
          ['pell', 'There is one letter I could never deliver. River water got into the address. I have read it every evening for ten years.', 'ひとつだけ、お届けできない手紙がございます。宛名が、川の水でにじんでしまいまして。十年間、毎晩読んでおります。', '有一封信，我怎么也送不出去。地址被河水浸花了。十年了，我每天晚上都拿出来看。'],
          ['', 'On the envelope, only two bits can still be read: "…knot…" and "…to be opened by…". It is tied with a thin cord.', '封筒には、とぎれとぎれに「……び屋……」「……さま」とだけ読める。細いひもで、結んであった。', '信封上只看得清几个字：“……屋……”和“……收”。外面系着一根细绳。'],
          { ask: [['"Who gave it to you?"', '「だれから、あずかったの？」', '“是谁交给你的？”'], ['"That knot. I know that knot."', '「この結び方……知ってる」', '“这个结。我认得这个结。”']], then: [
            [['pell', 'A lady on her way north, in autumn. She was shivering, and she was smiling. "There\'s no hurry," she said. "Before the snow falls will do."', '秋に、北へ向かわれるご婦人でした。ふるえながら、笑っておいででした。「急がないの。雪が降るまえに着けば」と。', '是一位往北去的太太，那是秋天。她冻得直发抖，却在笑。她说：“不急，下雪以前送到就行。”']],
            [['iori', 'Twice round, and the end tucked under, so that it can\'t scratch. That\'s how my mother tied. Only she.', '二重に巻いて、端は、ちくちくしないように中へ。お母さんの結び方。お母さんだけの。', '绕两圈，线头塞到里面，免得扎手。这是我妈妈的打法，只有她这么打。'],
              ['pell', 'A lady with dark hair. She was shivering, and she was smiling. "Before the snow falls will do," she said.', '黒い髪のご婦人でした。ふるえながら、笑っておいででした。「雪が降るまえに着けばいいの」と。', '那位太太是黑头发，冻得直发抖，却在笑。她说：“下雪以前送到就行。”']],
          ] },
          { set: 'letterseen' },
          ['iori:sad', 'It has to be for me. It must be. "Iori. Knot-House. Hearthlee."', 'きっと、わたし宛てだよ。そうに決まってる。「イオリ。結び屋。ヒダマリ村」', '一定是写给我的，一定是。“向阳坪，结屋，伊织。”'],
          { wait: 1 },
          ['', 'She has read it aloud, clearly, in a good voice. The cord does not move.', 'はっきりと、よく通る声で読みあげた。ひもは、ぴくりともしない。', '她念得清清楚楚，声音也很响亮。绳子一动不动。'],
          ['pell', 'I\'m so very sorry. A letter opens to its address and to nothing else. It is… something other than that. Or somewhere other than here.', 'まことに、まことに申しわけございません。手紙は、正しい宛名にしか開きません。きっと、すこし違うのでございます。でなければ、読む場所が。', '实在、实在抱歉。信只认自己的地址。那上面写的……跟您念的不一样，要么就是，不该在这里念。'],
          ['doran', 'Then bring it along. She goes north. Your letter came from there.', 'なら、持ってついてこい。この子は北へ行く。その手紙も、北から来たんだろう。', '那就带上它一起走。她往北去，你那封信也是从北边来的。'],
          ['pell', 'Leave my post? But what if he comes for the last round?', '持ち場を離れろと？　ですが、もし、あの者が最後の配達に戻りましたら……', '离开岗位？可要是他回来送最后一趟呢？'],
          ['iori', 'This is the last round, Pell. It\'s this one.', 'ペルさん。これが、最後の配達だよ。', '佩尔，这就是最后一趟了。就是这封。'],
          { join: 'pell' }, { set: 'pell' }, { goal: ['Go on northwards with Pell', 'ペルといっしょに北へ', '跟佩尔一起继续往北'] },
          ['pell', 'Before we go, might I ask a favour? Three more, in the late box. I could never find the time. I do apologise.', 'お出かけのまえに、ひとつお願いが。遅れ箱に、あと三通ございまして。どうにも手がまわらず。申しわけございません。', '动身之前，能不能求您一件事？迟到箱里还有三封，我一直抽不出空来。非常抱歉。'],
        ] },
        { id: 'late', x: 980, z: 0, verb: 'look', when: 'pell', do: [
          { when: 'late', then: [['pell', 'Empty! I have never seen the bottom of it. It\'s blue.', '空っぽ！　底を見たのは、はじめてでございます。青かったのですねえ。', '空了！我从来没见过它的底，原来是蓝色的。']], else: [
            ['', '"Marit, by the third pole." "Whoever lives next door to the station." "The Bridge Keeper, Crescent Bay."', '「三本めの棒のそば、マリットさま」。「郵便の宿のとなりに、お住まいのかたへ」。「三日月浜、橋守さま」。', '“第三根杆子旁边，玛丽特收。”“邮站隔壁，住在那里的人收。”“月牙湾，守桥人收。”'],
            ['iori', 'The Bridge Keeper. Doran, isn\'t that…', '橋守さん……ドランさん、これって……', '守桥人……多朗，这不就是……'],
            ['doran', '…', '……', '……'],
            ['doran', 'He isn\'t there any more.', 'あそこには、もういない。', '他已经不在那儿了。'],
            ['', 'He puts the letter inside his coat without looking at it. He puts it there very carefully.', 'ドランは見もせずに、手紙を外套の内がわへ入れた。とても、ていねいに。', '他看都没看，就把信放进了大衣里面，放得非常小心。'],
            { set: 'letter-marit' }, { set: 'letter-aldo' }, { set: 'late' }, { sound: 'got' },
          ] },
        ] },
        { id: 'aldo', x: 330, z: 0.25, pic: 'n-aldo', tall: 226, verb: 'talk', do: [
          { when: 'm-snowman', then: [['aldo', 'Tell him I was going to come out again. Tell him it was only a very long minute.', '伝えておくれ。ちゃんと出ていくつもりだったって。ただ、すごく長い「すぐ」だったって。', '替我告诉它，我本来是要出去的，只是那个“马上”，实在是长了点。']], else: [
            { when: 'letter-aldo', then: [
              ['iori', 'You live next door, don\'t you? Then this is yours. From… "Lotte, at the new house."', 'おとなりに住んでるんですよね。じゃあ、これはあなた宛て。差出人は……「新しい家のロッテ」。', '您就住在隔壁吧？那这封信就是您的。寄信人是……“新家的洛蒂”。'],
              ['aldo', 'Lotte? That was my sister. She\'s been gone for thirty years. Read it to me, child, my eyes are full of milk.', 'ロッテ？　姉さんだ。死んで三十年になるよ。読んでおくれ、お嬢ちゃん。目が、牛乳みたいでね。', '洛蒂？那是我姐姐。她都走了三十年了。孩子，你念给我听吧，我的眼睛白茫茫的。'],
              ['', '"Aldo keeps asking after his snowman. He told it to wait. The fever has gone down, but Papa says we can\'t go back. Would you please tell it, whoever you are?"', '「アルドが雪だるまのことばかり聞きます。待っててと言ったんですって。熱は下がりましたが、もう戻れないと父が言います。どなたか存じませんが、雪だるまに伝えてくださいませんか」', '“阿尔多老是问他的雪人，他叫它等着。烧已经退了，可爸爸说我们回不去了。不知道您是哪一位，能不能请您去跟它说一声？”'],
              ['aldo', 'I was six. I gave it my scarf. "I\'ll be out again in a minute," I said.', '六つだった。えりまきを貸してやったんだ。「すぐ出てくるからね」って。', '那年我六岁。我把围巾给它围上，说：“我马上就出来。”'],
              ['aldo', 'When I was old I came back here to live. At night I hear somebody walking along the snow wall. Up and down. And I thought, that can\'t be. But I never went and looked.', '年をとってから、ここに戻ってきた。夜になると、だれかが雪の壁ぞいを歩いとるんだ。行ったり、来たり。まさか、と思った。けど、見にいったことはない。', '老了以后，我又搬回这里住。夜里总听见有人沿着挡雪墙走，走过来，走过去。我想，不会吧。可我从来没敢出去看。'],
              { ask: [['"Shall we tell it for you?"', '「かわりに、伝えましょうか」', '“要我们替您告诉它吗？”'], ['"Come with us."', '「いっしょに行きましょう」', '“您跟我们一起去吧。”']], then: [
                [], [['aldo', 'With these legs? I\'d be out there until I was a hundred. No. But take this.', 'この足でかい。着くまえに百になっちまう。いいんだ。かわりに、これを。', '就我这腿？走到那儿我都一百岁了。算了。不过，把这个带上吧。']],
              ] },
              ['', 'He unwinds a striped scarf from his neck. It is knitted from the same wool, seventy years later.', 'アルドは、首からしまのえりまきをほどいた。七十年あとに、おなじ毛糸で編みなおしたものだった。', '他从脖子上解下一条条纹围巾。那是七十年以后，用同样的毛线重新织的。'],
              { memory: 'm-snowman' }, { set: 'aldo' },
            ], else: [
              ['aldo', 'Visitors! Sit by the stove. The coat makes a decent tea. Don\'t ask how he tastes it.', 'お客さんかい。ストーブのそばにおすわり。この外套のいれる茶は、なかなかだよ。どうやって味見してるかは、聞くんじゃない。', '有客人！坐到炉子边上来。这大衣泡的茶还不错，别问它是怎么尝味道的。'],
              ['aldo', 'You came across the Flat? Did you sing? One always used to sing, crossing the Flat. "Winter, winter, up on high…"', '長原をわたってきたのかい。歌ったかい？　昔は、みんな歌いながらわたったもんだ。「冬さん、冬さん、山の上……」', '你们是穿过长原来的？唱歌了没有？从前过长原，都是要唱歌的。“冬啊冬，住高山……”'],
              ['iori', '"…every year we send you one." We skipped rope to that.', '「……毎年ひとり、のぼります」。それ、縄とびの歌です。', '“……每年一人上山来。”我们跳绳唱的就是这个。'],
              ['aldo', 'And then? How does it go on?', 'それから？　つづきは？', '然后呢？后面怎么唱？'],
              ['iori', 'It doesn\'t go on. That\'s where you jump out.', 'つづきは、ないですよ。そこで縄から出るんです。', '后面没有了，唱到这儿就跳出去了。'],
              ['aldo', 'Pff. Half a song. "…to sit with you and talk till dawn, and when it\'s light, to go back home." My grandmother sang it like that.', 'なんだ、半分じゃないか。「……そばにすわって、お話しして、朝になったら、帰ります」。ばあさんは、そう歌っとったよ。', '嗐，才半首。“……陪着你，说说话，天亮了，就回家。”我奶奶是这么唱的。'],
              ['pell', 'How very interesting. I have only ever heard the first half, too.', 'なんと。わたくしも、前半しか存じませんでした。', '真有意思，我也只听过前半首。'],
              { set: 'song' },
            ] },
          ] },
        ] },
        { id: 'counter', x: 1190, z: 0, verb: 'look', do: [
          { when: 'pell', then: [['pell', 'Parcels nobody fetched. After ten years they belong to the station. I\'ll make you a fair price, I have to write it down, you see.', '引きとり手のないお荷物でございます。十年で、宿のものになります。お安くいたしますよ。帳面につけねばなりませんので、ただとはまいりませんが。', '没有人来领的包裹，过了十年就归邮站了。我给您算便宜点，得记账，所以不能白送。'],
            { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle3', 'mallet3', 'spool2', 'stamp2', 'coat2', 'coat3', 'button'] }],
          else: [['iori', 'Parcels, all in rows. "Not fetched."', '荷物が、きちんと並んでる。「引きとりなし」。', '一排排的包裹，都写着“无人领取”。']] },
        ] },
      ],
      ways: [{ side: 'left', to: 'flat', at: 1610 }],
    },

    // ───────── the night behind the wall ─────────
    wall: {
      name: ['The Snow Wall', '雪よけの壁', '挡雪墙'], pic: 'bg-wall', width: 1440, floor: [-165, -315], music: 'still', air: 'snow',
      first: [
        { id: 'camp', do: [
          { dark: 0 }, { light: 1 },
          ['doran', 'We stay here. The wall keeps off the wind. Two hours each.', 'ここで夜を明かす。壁が風をよける。見張りは、二時間ずつだ。', '就在这儿过夜。墙能挡风，每人守两个钟头。'],
          ['pell', 'I don\'t sleep. But I would like a turn, if I may. It sounds companionable.', 'わたくしは眠りませんが、できれば、順番に入れていただけますか。なんだか、仲間らしゅうございます。', '我不用睡觉。不过要是可以，也排我一班吧，听着挺像伙伴的。'],
          { goal: ['Sit by the fire with the others', 'みんなと火のそばにすわる', '跟大家在火边坐一坐'] }, { set: 'camp' },
        ] },
      ],
      things: [
        { id: 'fire1', x: 380, z: 0, verb: 'look', when: 'camp & !talk1', do: [
          ['', 'Doran\'s watch. He is carving a peg that nobody needs.', 'ドランの番。だれもいらない木くぎを、けずっている。', '轮到多朗守夜。他在削一根没有人需要的木楔。'],
          ['iori', 'You had one end of a cord like mine once, you said.', 'わたしのみたいなひもを、持ってたことがあるって、言ってましたよね。', '你说过，你也握过这样一根绳子的一头。'],
          ['doran', 'Bridge at Crescent Bay. I kept it. The night of the flood there was a girl on it. Eight, nine years old. I had her by the hand.', '三日月浜の橋。おれが橋守だった。大水の夜、橋の上に女の子がいた。八つか、九つか。手は、つかんでた。', '月牙湾的桥，是我守的。发大水那天夜里，桥上有个小姑娘，八九岁吧。我抓住了她的手。'],
          ['doran', '"I won\'t let go," I said. "The bridge will hold."', '「放さない」と言った。「橋はもつ」とも。', '我说：“我不会放手，桥不会断。”'],
          ['doran', 'It didn\'t. And I did.', '橋は落ちた。おれは、放した。', '桥断了，我也放了手。'],
          { ask: [['Say nothing.', '何も言わない。', '什么都不说。'], ['"Your hand was wet. It was a flood."', '「手がぬれてたんです。大水だったんだから」', '“是水太大，手是湿的。”']], then: [
            [['doran', '…Good. Most people say something.', '……ああ。たいていのやつは、何か言う。', '……好。一般人总要说点什么。']],
            [['doran', 'I know what it was. I was there.', 'わかってる。おれが、そこにいたんだ。', '是怎么回事我知道，我就在那儿。']],
          ] },
          ['doran', 'So I don\'t say it any more. "I promise." If you want something carried, I carry it. Now sleep.', 'だから、もう言わない。「約束する」とは。運んでほしいものがあれば、運ぶ。もう寝ろ。', '所以那句话我不再说了。你有东西要扛，我替你扛。睡吧。'],
          { set: 'talk1' },
        ] },
        { id: 'fire2', x: 540, z: 0, verb: 'look', when: 'talk1 & !talk2', do: [
          ['', 'Piri\'s watch. She is wearing everybody\'s blankets.', 'ピリの番。全員ぶんの毛布にくるまっている。', '轮到琵莉守夜。所有人的毯子都裹在她身上。'],
          ['piri', 'What\'s it like? Having somebody promise you something, and you just… wait there. For ten years.', 'ねえ、どんな感じ？　だれかに約束してもらって、それで……ただ待つの。十年も。', '那是什么感觉啊？有人答应了你一件事，你就……在那儿等，等了十年。'],
          ['iori', 'Like a lamp in the window. Some days it\'s warm. Some days you only see how dark it is outside.', '窓ぎわの明かりみたい。あったかい日もあるし、外の暗さばかり見える日もある。', '像窗台上的一盏灯。有时候觉得暖和，有时候只看得见外面有多黑。'],
          ['piri', 'Nobody ever promised me anything. People promised ME. As in, to somebody else. I was six. It was about a debt.', 'あたしは、何か約束してもらったこと、ないな。約束されたのは、あたし。つまり、だれかに、渡しますって。六つのとき。借金のかたに。', '从来没有人答应过我什么。被答应出去的，是我。就是说，答应把我给别人。我六岁那年，为了还债。'],
          ['iori', '…Piri.', '……ピリ。', '……琵莉。'],
          ['piri', 'It\'s in some drawer in Sevenlocks. A nice neat knot with my name on it. Funny, isn\'t it? I\'m very expensive.', '七つ堰の、どこかの引き出しにあるんだよ。あたしの名前がついた、きれいな結び目が。笑えるでしょ。あたし、けっこう高いんだ。', '就在七闸城的哪个抽屉里，一个打得很整齐的结，上面写着我的名字。好笑吧？我可贵着呢。'],
          ['piri', 'Iori. If somebody were to… say, if there was a way to get it back, and it wasn\'t a very…', 'ねえ、イオリ。もし、だれかが……たとえばさ、取り返す方法があって、それが、あんまりその……', '伊织，要是有人……比方说，要是有个办法能拿回来，可是那个办法不太……'],
          { wait: 0.8 },
          ['piri:sad', 'Nothing. Your turn to have a blanket.', 'なんでもない。ほら、毛布、あんたの番。', '没什么。喏，毯子轮到你了。'],
          { set: 'talk2' },
        ] },
        { id: 'fire3', x: 700, z: 0, verb: 'look', when: 'talk2 & !talk3', do: [
          ['', 'Pell\'s watch. The coat stands very straight, so that the snow doesn\'t fall on the sleepers.', 'ペルの番。眠る者に雪がかからないよう、外套は、まっすぐに立っている。', '轮到佩尔守夜。大衣站得笔直，好让雪不落到睡着的人身上。'],
          ['pell', 'Miss Iori. You have untied a good many of us by now. May I ask… Does it hurt?', 'イオリさま。もう、ずいぶん大勢をほどかれましたね。おうかがいしても……痛いものでしょうか。', '伊织小姐，您已经解开过不少我们这样的了。请问……会疼吗？'],
          ['iori', 'I don\'t think so. They look as though somebody had said: you can sit down now.', '痛くないと思う。みんな、「もう、すわっていいよ」って言われたみたいな顔をするの。', '我想不会。它们的样子，像是听见有人说：你可以坐下了。'],
          ['pell', 'To sit down. Goodness. I\'ve never tried it.', 'すわる。なんと。やってみたことが、ございません。', '坐下。天哪，我还从来没试过。'],
          { sound: 'ring' },
          ['pell', 'Excuse me. Did the wall just… move?', '失礼ですが。いま、壁が……動きませんでしたか。', '不好意思，刚才那堵墙是不是……动了一下？'],
          { set: 'talk3' }, { goal: ['Look at what walks along the wall', '壁ぞいを歩くものを見にいく', '去看看沿墙走的是什么'] },
        ] },
        { id: 'boss3', x: 1130, z: 0.35, foe: ['snowman'], pic: 'f-snowman', tall: 330, left: true, near: 300, when: 'talk3', wall: true, do: [
          ['', 'Half the wall gets up. It has two coal eyes and the rest of a scarf, bleached white by eighty-four winters.', '壁の半分が、立ちあがった。炭の目がふたつ。八十四回の冬で真っ白になった、えりまきの残り。', '半堵墙站了起来。它有两只煤块做的眼睛，还有一截围巾，被八十四个冬天褪成了白色。'],
          ['snowman', 'WAIT…HERE. OUT…AGAIN…IN A MINUTE.', 'ココデ……マッテル。スグ……出テクルッテ。', '在……这里……等。马上……就……出来。'],
          ['doran', 'It holds the wall up. And every night it goes to look for him, and the wall falls.', '壁を支えてるのは、こいつだ。毎晩さがしにいって、そのたびに壁がくずれる。', '是它在撑着这堵墙。每天夜里它一走开去找那孩子，墙就塌。'],
          { when: 'm-snowman', then: [['iori', '(The scarf. It\'s the same wool.)', '（えりまき。おなじ毛糸だ。）', '（围巾。是一样的毛线。）']] },
          { fight: ['snowman'], music: 'boss', calm: 'snowcalm' },
          { when: 'snowcalm', then: [
            ['', 'It bends down, and Iori winds the scarf round its neck, twice. It touches the wool with a twig. Then it walks back to the wall and sits down, facing the little lit window of the station.', '雪だるまは身をかがめ、イオリがえりまきを二重に巻いた。小枝の手が、毛糸にふれる。それから壁に戻って、腰をおろした。宿の、小さな明るい窓のほうを向いて。', '它弯下腰，伊织把围巾在它脖子上绕了两圈。它用树枝手摸了摸毛线，然后走回墙边坐下，脸朝着邮站那扇亮着灯的小窗。'],
            ['pell', 'It sat down. It looks… very comfortable.', 'すわりました。……とても、楽そうでございます。', '它坐下了。看上去……舒服极了。'],
            { give: 'coal' },
          ], else: [
            ['', 'It falls back into the wall. The wind drops. Somewhere in the snow lies a piece of coal, still warm.', '雪だるまは、壁にもどった。風がやむ。雪の中に、炭のかけらがひとつ、まだあたたかい。', '它倒回墙里。风停了。雪里躺着一小块煤，还是热的。'],
          ] },
          { dark: 1 }, { wait: 0.6 }, { light: 1.2 }, { music: 'road' },
          ['iori', 'Morning. …Oh. Look.', '朝だ。……ねえ、見て。', '天亮了。……啊，你们看。'],
          ['', 'Below the Flat lies a city, built round seven locks. Behind it stands Mount Hush. Above the mountain hangs a cloud which does not move.', '長原の下に、七つの堰をめぐる都があった。そのうしろに、しずまり山。山の上に、動かない雲がかかっている。', '长原下面是一座城，绕着七道水闸建成。城后面就是默山，山顶上压着一团不动的云。'],
          ['doran', 'That isn\'t a cloud. That\'s snow. All of it at once.', 'あれは雲じゃない。雪だ。ぜんぶ、いっぺんの。', '那不是云，是雪。全部堆在一起的雪。'],
          { thread: true },
          ['iori', 'It pulls so hard now that it hurts.', 'ひっぱる力が、痛いくらい強くなってる。', '它现在拽得我手腕都疼了。'],
          { set: 'wallclear' }, { goal: ['Go down to Sevenlocks', '七つ堰の都へおりる', '下山去七闸城'] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'flat', at: 2050 },
        { side: 'right', to: 'wall', at: 1350, when: 'wallclear', do: [{ end: true }], no: [['doran', 'Not at night. Sit down.', '夜はだめだ。すわってろ。', '夜里不能走，坐下。']] },
      ],
    },
  },
};
