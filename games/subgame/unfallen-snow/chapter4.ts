// The Unfallen Snow, chapter 4: the capital, where everything is correct, and a man who has never told a lie.
// Each language is written for itself; the lines say the same, not word for word.

import type { Chapter } from './chapters';
import { CHAPTER_NAMES } from './words';

export const CHAPTER4: Chapter = {
  name: CHAPTER_NAMES[3],
  start: 'sevenlocks', at: 100,
  memories: {
    'm-lock': [['The Smith\'s Plaque', '鍛冶屋の銘板', '铁匠的铭牌'], ['After the great flood the smith Orla forged the last lock and told it: "Hold back the water until the children have learned to swim." That was a hundred and ten years ago. The swimming school is just round the corner.', '大水のあと、鍛冶屋のオルラが最後の錠を打ち、こう言い聞かせた。「子どもたちが泳げるようになるまで、水を止めておくれ」。百十年まえのことだ。水泳学校は、すぐそこの角にある。', '大水过后，铁匠奥拉打出了最后一把锁，嘱咐它说：“把水挡住，直到孩子们学会游泳。”那是一百一十年前的事。游泳学校就在街角。']],
  },
  places: {
    // ───────── the street of locks ─────────
    sevenlocks: {
      name: ['Sevenlocks', '七つ堰の都', '七闸城'], pic: 'bg-capital', width: 2160, floor: [-160, -315], music: 'city', air: 'snow',
      first: [{ id: 'city', do: [
        { dark: 0 }, { chapter: 4 }, { light: 1.2 },
        ['clerk', 'Name? …Never mind. Four persons, one of them a coat. You\'re expected.', 'お名前は。……いえ、けっこうです。四名さま、うち外套が一着。うかがっております。', '姓名？……不必了。四位，其中一位是大衣。已经有人交代过了。'],
        ['doran', 'Expected. I don\'t like that word.', 'うかがってる、か。気に入らん言葉だ。', '交代过了。这话我不爱听。'],
        ['clerk', 'The Director asks you not to hurry. The archive is open until you come.', '長官からは、急がなくてよいと。文書庫は、みなさまがおいでになるまで開いております。', '司长说不用着急，你们什么时候到，档案库就开到什么时候。'],
        ['piri', '…Nice town, isn\'t it. So tidy. You could lose your mind here and somebody would hand it in.', '……いい街だよね。きちんとしてて。ここで正気をなくしたら、だれかが届けてくれそう。', '……这城挺好的，多整齐。你在这儿丢了魂，都会有人捡到交上去。'],
        { goal: ['Go to the archive', '文書庫へ行く', '去档案库'] },
      ] }],
      things: [
        { id: 'umbrellas', x: 460, z: 0.5, foe: ['umbrella', 'umbrella'], pic: 'f-umbrella', tall: 190, near: 130, do: [
          ['pell', 'Lost property. "I\'ll bring it back tomorrow." I\'m afraid it is always umbrellas.', '忘れ物でございますね。「明日、返すね」。たいてい、傘でございます。', '是失物。“明天就还你。”不好意思，十有八九都是伞。'],
          { fight: ['umbrella', 'umbrella', 'kite'] },
        ] },
        { id: 'osk4', x: 720, z: 0.15, pic: 'n-osk', tall: 260, verb: 'talk', do: [
          { when: 'osk4', then: [], else: [
            ['shop', 'You again! I took the great road. Under the snow, mind you. Don\'t ask.', 'また会ったな！　街道を来たんだよ。雪の下をな。聞かないでくれ。', '又见面了！我走的大路，从雪底下走的。别问。'],
            ['shop', 'They don\'t haggle here. It\'s dreadful. I say twelve, they pay twelve. I feel like a thief.', 'ここの連中は値切らないんだ。ひどい街だよ。十二と言えば十二はらう。泥棒になった気分だ。', '这儿的人不还价，太难受了。我说十二，他们就给十二，弄得我像个贼。'],
            { set: 'osk4' },
          ] },
          { shop: ['soup', 'tea', 'salts', 'cordage', 'shawl', 'needle3', 'mallet3', 'spool3', 'stamp3', 'coat3', 'button', 'button2'] },
        ] },
        { id: 'plaque', x: 1344, z: 0, verb: 'look', do: [
          { when: 'm-lock', then: [['doran', 'Holding back water till the children can swim. That\'s a decent job.', '子どもが泳げるようになるまで、水を止める。まっとうな仕事だ。', '把水挡住，挡到孩子们会游泳。是份正经差事。']], else: [
            ['iori', 'There\'s a plaque under the soot. "Orla, smith. To the seventh lock."', 'すすの下に、銘板がある。「鍛冶屋オルラより、七つめの錠へ」。', '煤灰底下有块铭牌。“铁匠奥拉，致第七把锁。”'],
            ['', '"Hold back the water until the children have learned to swim. You may rest then."', '「子どもたちが泳げるようになるまで、水を止めておくれ。そうしたら、休んでいい」', '“把水挡住，直到孩子们学会游泳。到那时你就可以休息了。”'],
            ['pell', 'There is a swimming school round the corner. Founded a hundred and four years ago. I delivered the invitations to its jubilee.', '角を曲がったところに、水泳学校がございます。創立百四年。記念祭の招待状を、配達いたしました。', '街角就有一所游泳学校，建校一百零四年了。校庆的请帖还是我送的。'],
            { memory: 'm-lock' },
          ] },
        ] },
        { id: 'glasses', x: 1040, z: 0.55, foe: ['hourglass', 'umbrella'], pic: 'f-hourglass', tall: 200, near: 130, do: [
          ['iori', '"Five more minutes, then I\'ll play with you."', '「あと五分。そうしたら、遊んであげる」', '“再等五分钟，我就陪你玩。”'],
          ['hourglass', 'FIVE MORE MINUTES. FIVE MORE MINUTES.', 'アト五分。アト五分。', '再等……五分钟。再等……五分钟。'],
          { fight: ['hourglass', 'umbrella'] },
        ] },
        { id: 'porter', x: 1670, z: 0.2, pic: 'n-porter', tall: 246, left: true, verb: 'talk', do: [
          { when: 'porter', then: [['porter', 'Wipe your feet. He never says anything, but he sees it.', '足をふいてお入り。長官は何も言わないけど、見てるからね。', '把脚擦干净。他嘴上不说，眼睛可看着呢。']], else: [
            ['porter', 'To the Director? He\'s in. He\'s always in. He\'s got a house with a blue door, and I don\'t believe the key still turns.', '長官にご用？　おいでだよ。いつだって、おいでだ。青い戸の家があるんだけどね、鍵がまだ回るかどうか。', '找司长？在呢，他总是在。他家里有扇蓝色的门，我看那钥匙都转不动了。'],
            ['iori', 'Does nobody wait for him there?', 'だれも、待ってないんですか。', '家里没有人等他吗？'],
            ['porter', 'There was somebody. Mila. Seven years old, and a laugh like a dropped tray. She fell ill one autumn. He went for the medicine himself. "I\'ll be back before it gets light," he told her.', 'いたよ。ミラっていう子がね。七つで、お盆を落っことしたみたいに笑う子だった。ある秋に病気になって、薬は、あの人が自分で取りにいった。「明るくなるまえに帰る」って、約束してね。', '有过一个，叫米拉，七岁，笑起来像打翻了一盘杯子。有一年秋天她病了，他亲自去取药，对她说：“天亮以前我就回来。”'],
            ['porter', 'And that night it snowed. Six weeks early, up to the window sills. He walked. He got home at noon, with the bottle in his hand.', 'その晩に、雪がきたんだ。六週間も早く、窓の高さまで。あの人は歩いたよ。着いたのは昼だった。薬びんを、にぎりしめたまま。', '偏偏那天夜里下了雪，早了六个星期，一直堆到窗台。他是走回来的，到家已经中午了，手里还攥着药瓶。'],
            ['doran', '…', '……', '……'],
            ['porter', 'Since then he doesn\'t promise anybody anything. And he\'s made a law of it.', 'それからだよ。だれにも、何も約束しなくなった。それを、法律にまでしちまった。', '从那以后，他不再答应任何人任何事，还把这个变成了一条法律。'],
            { set: 'porter' }, { give: 'soup' },
          ] },
        ] },
        { id: 'archive', x: 2060, z: 0, verb: 'enter', do: [{ go: 'archive', at: 130 }] },
      ],
      ways: [{ side: 'left', to: 'wall', at: 1340 }],
    },

    // ───────── the archive ─────────
    archive: {
      name: ['The Archive', '文書庫', '档案库'], pic: 'bg-archive', width: 2160, floor: [-165, -315], music: 'city', air: 'dust',
      first: [{ id: 'archive', do: [
        ['pell', 'Four million knots. All cut. All filed. Oh, it\'s beautiful. Oh, it\'s terrible.', '四百万の結び目。すべて切られて、すべて整理されて。ああ、美しい。ああ、おそろしい。', '四百万个结。全都剪断了，全都归了档。啊，真漂亮。啊，真可怕。'],
        ['corvin', 'Come in. There is tea. I would have been glad to fetch you, but you\'d have thought I was arresting you.', 'お入りなさい。お茶があります。お迎えにあがりたかったのですが、それでは逮捕だと思われるでしょう。', '请进，有热茶。我本来想去接你们，又怕你们以为是来抓人的。'],
        ['corvin', 'I said I would tell you everything. It\'s in three pieces. We can stop after each.', 'すべてお話しすると言いましたね。三つに分けてあります。ひとつごとに、やめてもかまいません。', '我说过会把一切都告诉你。一共三段，每说完一段，你都可以叫停。'],
        { goal: ['Listen to Corvin: the drawer, the window, the table', 'コルヴィンの話を聞く（引き出し、窓、机）', '听柯文说：抽屉、窗户、桌子'] },
      ] }],
      things: [
        { id: 'toads', x: 400, z: 0.65, foe: ['stamptoad', 'hourglass', 'stamptoad'], pic: 'f-stamptoad', tall: 130, near: 120, do: [
          ['corvin', 'I\'m sorry. They get in at night. It\'s all these answers people were promised for tomorrow. Please, may I… no? As you like.', '申しわけない。夜になると入りこむのです。「明日お返事します」が、これだけありますから。お手伝いを……いりませんか。では。', '抱歉，它们夜里总会钻进来。都怪那些说好了“明天答复”的话。要不要我……不用？那请便。'],
          { fight: ['stamptoad', 'hourglass', 'stamptoad'] },
          ['corvin', 'You untie them. I had always wondered what that looks like. We only ever cut.', 'ほどくのですね。どんなふうなのか、ずっと気になっていました。わたしたちは、切るだけですから。', '你是把它们解开。我一直想知道那是什么样子，我们从来只是剪。'],
        ] },
        { id: 'drawer', x: 700, z: 0, verb: 'look', do: [
          { when: 'truth1', then: [['iori', 'My name. In ink. I was seven.', 'わたしの名前。インクで。七つだった。', '我的名字，用墨水写的。那年我七岁。']], else: [
            { walk: 'corvin', to: 880 },
            ['corvin', 'The old books say: when the winters turn bad, one child goes up Mount Hush and stays with Winter. Nobody living had ever seen it done. Then the winters turned bad.', '古い書物に、こうあります。冬が荒れたら、子どもがひとり默山へ登り、冬のそばに残る。見たことのある者は、もういませんでした。そこへ、冬が荒れだしたのです。', '老书上写着：冬天变坏了，就要有一个孩子上默山，留在冬的身边。活着的人谁也没见过。后来，冬天真的变坏了。'],
            ['iori', '"Winter, winter, up on high, every year we send you one…"', '「冬さん、冬さん、山の上。毎年ひとり、のぼります……」', '“冬啊冬，住高山，每年一人上山来……”'],
            ['corvin', 'People stopped telling the children what the song means. They draw lots, quietly. This is the slip from ten years ago.', '歌の意味を、子どもに教えなくなりましてね。くじは、ひそかに引かれます。これが、十年まえの札です。', '后来大人不再告诉孩子这首歌是什么意思了。签是悄悄抽的。这是十年前的那一张。'],
            ['', 'A small grey card. In careful clerk\'s writing: "Iori, of the Knot-House, Hearthlee. Seven years."', '小さな灰色の札。役人のていねいな字で、「ヒダマリ村、結び屋のイオリ。七歳」。', '一张灰色的小卡片。小吏工工整整地写着：“向阳坪，结屋，伊织。七岁。”'],
            ['iori:sad', 'In place of a child…', 'ひとりの子どもの、かわりに……', '替一个孩子……'],
            ['corvin', 'In place of you. She stood where you\'re standing now and said, "Write my name over it." I did.', 'あなたのかわりに、です。あの人は、いまあなたのいるところに立って、「上から、わたしの名前を書いて」と。わたしが書きました。', '是替你。她当时就站在你现在站的地方，说：“把我的名字写在上面。”是我写的。'],
            { set: 'truth1' },
          ] },
        ] },
        { id: 'corvin', x: 1000, z: 0.3, pic: 'n-corvin', tall: 268, left: true, verb: 'talk', do: [
          { when: 'truth3', then: [['corvin', 'I won\'t force you. Take the night. The mountain won\'t give us many more.', '無理にとは言いません。ひと晩、考えなさい。山がくれる夜は、もう多くはありませんが。', '我不会逼你，想一个晚上吧。只是山留给我们的夜晚不多了。']], else: [
            { when: 'truth2', then: [['corvin', 'The table. I\'d rather you sat down for it. But you won\'t, will you.', '次は、机です。すわって聞いてほしいのですが。……すわらないでしょうね。', '该去桌子那边了。我希望你能坐下来听。不过你不会坐的，是吧。']], else: [
              { when: 'truth1', then: [['corvin', 'The window, please. It\'s easier to see than to explain.', '窓へどうぞ。ご説明するより、見ていただくほうが早い。', '请到窗边来，看一眼比我说得清楚。']], else: [
                ['corvin', 'The drawer on the left. It isn\'t locked. None of them are.', '左の引き出しを。鍵はかかっていません。どれにも、かけていないのです。', '左边那个抽屉。没有上锁，这里的都不上锁。'],
              ] },
            ] },
          ] },
        ] },
        { id: 'window', x: 1470, z: 0, verb: 'look', when: 'truth1', do: [
          { when: 'truth2', then: [['doran', 'Ten years of snow. All in one place.', '十年ぶんの雪が、ひとところに。', '十年的雪，全在一个地方。']], else: [
            { walk: 'corvin', to: 1480 },
            ['corvin', 'Your mother made two promises. To Winter she said, "I will stay with you." And to you?', 'お母さんは、約束をふたつしました。冬には、「ここにいて、そばにいる」と。では、あなたには？', '你母亲许了两个诺。她对冬说：“我留下来陪你。”那她对你说了什么？'],
            ['iori', '"I\'ll be home before the first snow."', '「初雪のまえに、帰ってくる」。', '“第一场雪以前，我就回来。”'],
            ['corvin', 'They can\'t both be kept. Winter sets great store by a word that\'s been given. He didn\'t want to make a liar of her.', '両方は守れません。冬は、口にされた言葉を何より重んじます。あの人を、うそつきにしたくなかった。', '这两个不可能都兑现。冬最看重说出口的话，他不愿意让她变成说谎的人。'],
            ['corvin', 'So he has never let the first snow fall on Hearthlee. As long as it hasn\'t fallen, she isn\'t late.', 'ですから、ヒダマリ村に初雪を降らせていないのです。降らないうちは、遅刻にならない。', '所以他一直没有让第一场雪落在向阳坪。只要它不落，她就不算迟到。'],
            { wait: 1 },
            ['iori:sad', 'It\'s because of me. That it doesn\'t snow. All of it.', 'わたしの、せいだったんだ。雪が降らないのも、ぜんぶ。', '是因为我。不下雪，还有这一切，都是因为我。'],
            ['corvin', 'Because of a kindness. It hangs up there, ten winters of it. And the knot that holds it is pulling every other knot in the land to pieces.', 'やさしさの、せいです。十年ぶんの冬が、あそこに吊るされている。それを支える結び目が、国じゅうの結び目を引きちぎっているのです。', '是因为一片好意。十个冬天的雪都悬在那上面。拽住它的那个结，正把全国别的结一个个扯散。'],
            { thread: true },
            { set: 'truth2' },
          ] },
        ] },
        { id: 'table', x: 1740, z: 0, verb: 'look', when: 'truth2', do: [
          { when: 'truth3', then: [['iori', 'The scissors are still there. Nobody has put them away.', 'はさみは、まだそこにある。だれも、片づけていない。', '剪刀还放在那里，没有人收走。']], else: [
            { walk: 'corvin', to: 1840 },
            ['', 'A pair of small silver scissors lies on a clean cloth.', 'きれいな布の上に、小さな銀のはさみが置いてあった。', '一块干净的布上，放着一把小小的银剪刀。'],
            ['corvin', 'Cut the cord, and she no longer owes you anything. The snow may come down, a little at a time, as snow should. The country lives.', 'そのひもを切れば、お母さんはもう、あなたに何の借りもない。雪は、雪らしく、すこしずつ降ります。国は助かる。', '剪断那根绳子，她就不再欠你什么。雪会像雪该有的样子，一点一点落下来。国家就得救了。'],
            ['doran', 'And her mother?', 'で、母親は。', '那她母亲呢？'],
            ['corvin', 'Stays where she is. She would have forgotten that anybody is waiting. I believe it doesn\'t hurt.', 'あのままです。だれかが待っていることも、忘れるでしょう。痛みはないはずです。', '会留在那里。她会忘记有人在等她。我想，不会疼的。'],
            { ask: [['Take up the scissors.', 'はさみを手にとる。', '拿起剪刀。'], ['Don\'t touch them.', 'さわらない。', '不去碰它。']], then: [
              [['', 'They are light, and very cold. Iori lays the blade against the red cord. The cord doesn\'t shrink away. It nestles against it, like a cat that suspects nothing.', '軽くて、ひどく冷たい。赤いひもに、刃をあてる。ひもは逃げなかった。何も知らない猫みたいに、すり寄ってきた。', '剪刀很轻，冰得厉害。伊织把刀刃贴在红绳上。红绳没有躲，反而像一只毫无防备的猫，蹭了过来。'],
                ['iori:sad', 'I can\'t.', '……できない。', '……我做不到。']],
              [['iori', 'She tied it twice round. So that it wouldn\'t scratch.', '二重に巻いてくれたの。ちくちくしないように。', '她给我绕了两圈，怕扎着我。']],
            ] },
            ['corvin', 'I know. I couldn\'t have either. Sleep on it. But the mountain won\'t last this winter.', 'わかります。わたしにも、できなかったでしょう。ひと晩おやすみなさい。ただ、山はこの冬を越せません。', '我明白，换作我也下不了手。睡一觉再说吧。只是，山撑不过这个冬天。'],
            ['piri', 'Come on. Come ON, Iori. Not through the front, there are people everywhere. I know another way out.', '行こ。ねえ、行こう、イオリ。表はだめ、人がいっぱいいる。別の出口、知ってるから。', '走吧。快走吧，伊织。别走前门，到处是人。我知道另一条路。'],
            ['doran', 'How do you know another way out of the archive?', 'なんで、おまえが文書庫の抜け道を知ってる。', '你怎么会知道档案库有别的出口？'],
            ['piri', 'I know another way out of everywhere.', 'あたしは、どこだって抜け道を知ってるの。', '哪儿的别的出口我都知道。'],
            { set: 'truth3' }, { goal: ['Follow Piri down to the locks', 'ピリについて水門へおりる', '跟着琵莉下到水闸'] },
          ] },
        ] },
        { id: 'stairs', x: 2070, z: 0, verb: 'enter', when: 'truth3', do: [{ dark: 0.5 }, { go: 'lock', at: 130 }] },
      ],
      ways: [{ side: 'left', to: 'sevenlocks', at: 2000 }],
    },

    // ───────── under the city ─────────
    lock: {
      name: ['The Seventh Lock', '七つめの水門', '第七道闸'], pic: 'bg-lock', width: 2160, floor: [-165, -315], music: 'uneasy', air: 'mist',
      first: [{ id: 'lock', do: [
        { light: 0.8 },
        ['pell', 'It\'s very damp. I shall crease.', 'ずいぶん湿っておりますね。しわになりそうです。', '这里好潮，我要起皱了。'],
        ['doran', 'That\'s the whole river, behind that wall. I can hear it lean.', 'あの壁のむこうに、川が丸ごとある。もたれかかってる音がする。', '那堵墙后面就是整条河。我听得见它靠在墙上的声音。'],
        ['piri', 'Just along here. Not far. …You\'re all very slow today.', 'こっち。すぐだから。……みんな、今日は歩くの遅いね。', '就往这边，不远了。……你们今天怎么都走得这么慢。'],
      ] }],
      things: [
        { id: 'drips', x: 520, z: 0.5, foe: ['hourglass', 'umbrella', 'umbrella'], pic: 'f-hourglass', tall: 200, near: 130, do: [{ fight: ['umbrella', 'hourglass', 'umbrella'] }] },
        { id: 'rail', x: 820, z: 0, verb: 'look', do: [
          { when: 'rail', then: [['doran', 'Good posts. Whoever did this meant it.', 'いい杭だ。これを打ったやつは、本気だった。', '桩子打得好。干这活的人是认真的。']], else: [
            ['doran', 'If something happens: hold on to a post. Not to me.', '何かあったら、杭につかまれ。おれじゃなく。', '要是出了事，抓住桩子，别抓我。'],
            ['iori', 'Why not to you?', 'どうして、ドランさんじゃだめなの？', '为什么不能抓你？'],
            ['doran', 'You know why.', '知ってるだろう。', '你知道为什么。'],
            { set: 'rail' }, { give: 'cordage' },
          ] },
        ] },
        { id: 'piriwait', x: 1080, z: 0.3, near: 150, do: [
          ['piri', 'Iori? If somebody does something really stupid, and it\'s because of something really old…', 'ねえ、イオリ。だれかが、すごくばかなことをして、それが、すごく昔のことのせいだったら……', '伊织？要是有人干了件特别蠢的事，又是因为一件特别早以前的事……'],
          ['iori', 'Then I\'d want to know about the old thing first.', 'そしたら、先に、その昔のことを聞きたいな。', '那我会想先听听以前那件事。'],
          ['piri:sad', '…Yes. You would. Give me your hand, it\'s slippery here.', '……うん。あんたは、そうだよね。手、かして。ここ、すべるから。', '……是啊，你就是这样的人。手给我，这儿滑。'],
          ['', 'She holds Iori\'s left hand for a moment. Her fingers are ice-cold, and very quick.', 'ピリは、イオリの左手をしばらく握っていた。氷のように冷たくて、とても素早い指だった。', '她握了一会儿伊织的左手。她的手指冰凉，而且非常灵巧。'],
        ] },
        { id: 'boss4', x: 1560, z: 0.35, foe: ['gatelock'], pic: 'f-gatelock', tall: 340, left: true, near: 330, wall: true, do: [
          ['gatelock', 'NOBODY. THROUGH. HERE.', 'ダレモ……トオサナイ。', '谁……也……不许……过。'],
          ['doran', 'It\'s been holding back the water, all by itself. And they\'ve hung a cord on it to hold more.', 'ひとりで水を止めてたのか。そこへ、もっと止めろと綱までかけやがって。', '它一个人一直挡着水。他们还往它身上拴绳子，要它挡得更多。'],
          { when: 'm-lock', then: [['iori', '(Until the children have learned to swim. They have.)', '（子どもたちが、泳げるようになるまで。もう、みんな泳げるよ。）', '（直到孩子们学会游泳。他们早就学会了。）']] },
          { fight: ['gatelock'], music: 'boss', calm: 'lockcalm' },
          { when: 'lockcalm', then: [
            ['', 'It opens its bolt a finger\'s breadth, as if to breathe out. Behind it, the river does what it is told, for a little while longer.', '錠は、息をつくように、かんぬきを指一本ぶんだけゆるめた。そのうしろで川は、もうしばらくのあいだ、言うことを聞いていた。', '它把锁舌松开了一指宽，像是呼出一口气。身后的河水，还肯再听一会儿话。'],
            { give: 'bolt' },
          ], else: [['', 'The great lock drops its arms. Far behind the wall something begins to creak.', '大きな錠が、腕をおろした。壁のずっと奥で、何かがきしみはじめる。', '大锁垂下了手臂。墙后面很远的地方，有什么东西开始吱嘎作响。']] },
          { music: null }, { wait: 0.6 },
          ['iori', 'I wanted to give a word just now. And there was nothing at my wrist.', 'いま、約束しようとしたのに。手首に、何もなかった。', '刚才我想许诺，可是手腕上什么都没有。'],
          ['doran', 'Where\'s the cord?', 'ひもは、どこだ。', '绳子呢？'],
          ['', 'Piri has taken three steps back. She is holding it in both hands, as one holds a bird.', 'ピリが、三歩さがっていた。両手で、小鳥でも持つように、それを持っていた。', '琵莉退开了三步。她双手捧着它，像捧着一只小鸟。'],
          { music: 'uneasy' },
          ['piri:sad', 'It came off quite easily. It only does that for somebody you trust. I read that on a form.', 'すっと、ほどけたよ。信じてる相手にしか、ほどけないんだって。書類に書いてあった。', '很容易就解下来了。只有你信任的人才解得开，我在一张表格上看到的。'],
          { sound: 'door' },
          ['corvin', 'Thank you, Miss Piri. Please don\'t shout at her. She was six when she was signed away. I offered her her own name.', 'ありがとう、ピリさん。どうか、この人を責めないで。六つで売り渡された子です。わたしは、本人の名前を返すと持ちかけた。', '谢谢你，琵莉小姐。请不要骂她。她六岁就被签字抵了出去，我开的条件，是把她自己的名字还给她。'],
          { ask: [['"You could have told me."', '「言ってくれれば、よかったのに」', '“你可以告诉我的。”'], ['Say nothing.', '何も言わない。', '什么都不说。']], then: [
            [['piri:sad', 'I tried. By the fire. You gave me a BLANKET.', '言おうとしたよ。焚き火のとき。そしたらあんた、毛布なんか、くれるから。', '我试过，就在火堆旁边。可你偏偏给了我一条毯子。']],
            [['piri:sad', 'Say something. Call me something. Please.', '何か言ってよ。ののしってよ。お願いだから。', '你说句话啊，骂我也行。求你了。']],
          ] },
          ['piri:sad', 'And my knot? You said, when you have the red one.', '……で、あたしの結び目は？　赤いのを渡したら、って言ったよね。', '那我的结呢？你说过，拿到红的就给我。'],
          ['corvin', 'I said, when it is done. I choose my words carefully. It lies in its drawer. You may stay beside it.', '「済んだら」と申しました。言葉は、よく選んでいます。あなたの結び目は、引き出しの中です。そばにいて、かまいません。', '我说的是“事成以后”，我用词一向很小心。它还在抽屉里，你可以待在它旁边。'],
          { sound: 'smash' },
          ['', 'Behind the wall, something gives way. The floor tilts. Water stands in the air like glass, and then it doesn\'t stand any more.', '壁の奥で、何かが折れた。床がかたむく。水がガラスのように宙に立ち、そして、もう立ってはいなかった。', '墙后面有什么断了。地面一斜，水像玻璃一样立在半空，然后就不再立着了。'],
          ['iori', 'Doran!', 'ドランさん！', '多朗！'],
          ['', 'He has her. By the left wrist, where the cord had been. His other hand is on the wheel of the lock, and the wheel is turning.', 'つかんでいた。左の手首を。ひものあった、その場所を。もう片方の手は水門の輪にあり、輪は回りはじめていた。', '他抓住了她，抓着她的左手腕，就是原来系红绳的地方。他另一只手按着闸轮，轮子正在转。'],
          ['doran', 'If I let go of the wheel, the whole city…', '輪を放せば、街ごと……', '我要是松开轮子，整座城就……'],
          { ask: [['"Don\'t let go."', '「放さないで」', '“别放手。”'], ['"I can swim."', '「わたし、泳げるよ」', '“我会游泳。”']], then: [
            [['doran', 'I…', 'おれは……', '我……'],
              ['iori', '…No. The wheel, Doran. Hold the wheel. I can swim.', '……ううん。輪のほう。輪を持ってて、ドランさん。わたし、泳げるから。', '……不。轮子，多朗，抓住轮子。我会游泳。']],
            [['doran', 'Don\'t say that. Not you, too.', 'やめろ。おまえまで、そんなことを言うな。', '别说这种话，怎么连你也这样。']],
          ] },
          ['', 'She can\'t swim. There is no river in Hearthlee. He knows it.', '泳げない。ヒダマリ村に川はない。ドランは、それを知っている。', '她不会游泳。向阳坪没有河。他是知道的。'],
          { wait: 1 },
          ['', 'He lets go.', 'ドランは、手を放した。', '他放了手。'],
          ['pell', 'Excuse me. Pardon. I float.', '失礼。ごめんくださいませ。わたくし、浮きますので。', '借过，不好意思，我浮得起来。'],
          ['', 'And the empty coat jumps after her, with its arms spread wide.', '空っぽの外套が、両腕をいっぱいに広げて、あとを追って飛びこんだ。', '那件空荡荡的大衣张开双臂，跟着她跳了下去。'],
          { set: 'fell' }, { goal: null }, { dark: 1 }, { wait: 1 },
          ['corvin', '…That was not the plan. Get lamps. Get boats. And have the great rope taken up. We leave for the mountain tonight.', '……こんなはずでは。明かりを。舟を出しなさい。それから、大綱を上へ。今夜、山へ発ちます。', '……不该是这样的。拿灯来，放船去找。还有，把那根大绳运上去，今晚就进山。'],
          { part: 'doran' }, { part: 'piri' }, { go: 'bank', at: 200 },
        ] },
      ],
      ways: [{ side: 'left', to: 'archive', at: 2010 }],
    },
  },
};
