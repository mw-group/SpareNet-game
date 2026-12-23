// The Unfallen Snow, chapter 2: a town that has its promises cut.
// Each language is written for itself; the lines say the same, not word for word.

import type { Chapter } from './chapters';
import { CHAPTER_NAMES } from './words';

export const CHAPTER2: Chapter = {
  name: CHAPTER_NAMES[1],
  start: 'threeford', at: 100,
  memories: {
    'm-shears': [['The Cutler\'s Glove', '刃物師の手袋', '刀匠的手套'], ['Ines built the great shears after an apprentice was hurt. "Never a finger", she made them promise. In forty years nobody was cut. She closed her shop long ago.', '弟子がけがをしたあと、イネスは大ばさみを作り、「指だけは、けっして切らない」と約束させた。四十年、だれひとり指を切らなかった。店はとうにたたんでいる。', '有个徒弟受过伤，伊内丝后来造了这把大剪，让它答应“绝不剪到手”。四十年里没有一个人被剪伤。她的铺子早就关了。']],
  },
  places: {
    // ───────── the town ─────────
    threeford: {
      name: ['Threeford', '三瀬の町', '三渡口'], pic: 'bg-threeford', width: 2160, floor: [-165, -315], music: 'town', air: 'snow',
      first: [
        { id: 'arrive', do: [
          { dark: 0 }, { chapter: 2 }, { light: 1 },
          ['iori', 'So many people. Is it a feast day?', 'すごい人。お祭りかな。', '这么多人。今天过节吗？'],
          ['doran', 'Cutting Day. First of the month.', '縁切りの日だ。月のはじめにやる。', '剪结日。每个月头一天。'],
          ['iori', 'They\'re queuing. With their knots in their hands. As if it were soup.', '並んでる。結び目を手に持って。炊き出しみたいに。', '他们在排队，手里捧着自己的结，像在等人分汤。'],
          ['doran', 'Well. Threeford. Here we are, and here I stop.', 'さて。三瀬だ。おれはここまで。', '好了，三渡口到了。我就送到这儿。'],
          ['iori', 'Yes. For your nails.', 'はい。釘を買うんですよね。', '嗯，你要买钉子。'],
          ['doran', '…The nail shop\'s shut.', '……釘屋が閉まってる。', '……钉子铺关着门。'],
          ['iori', 'You can\'t see the nail shop from here.', 'ここから釘屋は見えませんよ。', '从这儿看不见钉子铺啊。'],
          ['doran', 'I can tell. I\'ll walk along until it opens.', '見なくてもわかる。開くまで、そのへんを歩く。', '我感觉得到。等它开门以前，我随便走走。'],
          { goal: ['Find Master Ansel\'s knot-house', 'アンセル師匠の結び屋をさがす', '找安塞尔师父的结屋'] }, { set: 'arrived2' },
        ] },
        { id: 'morning', when: 'dawn2', do: [
          ['', 'The first of the river men are already up. Nobody is queuing in front of the Office this morning.', '川の男たちは、もう起きている。今朝、役所のまえに並ぶ人はいない。', '河上的人已经起来了。今天早上，解约司门口没有人排队。'],
          ['piri', 'Right. That was fun, nobody died, goodbye forever.', 'はい、楽しかったね、だれも死ななかったね、永遠にさようなら。', '行啦，玩得很开心，没有人死，永别啦。'],
          ['doran', 'Office is the other way. You\'re facing north.', '町の出口は逆だ。そっちは北だぞ。', '出城是另一头。你脸朝着北边。'],
          ['piri', '…North has a nicer smell. And you two would be robbed by noon.', '……北のほうが、いいにおいがするの。それに、あんたたち二人だけじゃ、昼までに身ぐるみはがれるでしょ。', '……北边比较好闻。而且就你们两个人，中午以前准被偷光。'],
          ['iori', 'By whom?', 'だれに？', '被谁偷？'],
          ['piri', 'By me, probably. So it\'s safer if I come along.', 'たぶん、あたしに。だから、いっしょに行ったほうが安全ってこと。', '大概是被我。所以我跟着你们，反而安全。'],
          { goal: ['Leave Threeford to the north, over the Long Flat', '町を出て、長原を北へ', '出三渡口，往北走长原'] },
        ] },
      ],
      things: [
        // The day.
        { id: 'queue', x: 420, z: 0.15, pic: 'n-queue', tall: 256, verb: 'talk', when: '!loft', do: [
          ['queue', 'Back of the queue is over there. Oh, you\'re not here to be cut? What a pity. You look heavy.', '列の最後はあっちだよ。え、切りに来たんじゃないの？　もったいない。重たそうな顔してるのに。', '队尾在那边。哦，你不是来剪结的？可惜了，你看上去挺沉的。'],
          ['iori', 'What did you promise?', '何を約束したんですか。', '你答应过什么？'],
          ['queue', 'To visit my brother. Every spring I don\'t. Every spring it pinches. In ten minutes it won\'t pinch any more!', '兄に会いに行くって。毎年春になると、行かない。毎年春になると、ちくっとする。あと十分で、もうちくっとしないんだ！', '去看我哥哥。每年春天我都没去，每年春天心里都揪一下。再过十分钟，就再也不揪了！'],
          ['doran', 'Could also visit the brother.', '兄貴に会いに行く手もある。', '也可以去看看哥哥。'],
          ['queue', '…Ha! You\'re funny.', '……ははっ、おもしろい人だ。', '……哈！你真会说笑。'],
        ] },
        { id: 'baker', x: 700, z: 0.1, pic: 'n-baker', tall: 250, verb: 'talk', when: '!loft', do: [
          { when: 'baker1', then: [
            ['baker', 'The oven is hot. I got up at three to heat it. Every day at three! Do you happen to know why?', '窯は熱いの。三時に起きて火を入れたのよ。毎日三時に！　ねえ、どうしてだか知らない？', '炉子是热的。我三点就起来生火了。天天三点！你知不知道是为什么？'],
          ], else: [
            ['baker', 'Good day. I… sell something here. Sit down a moment, it will come to me.', 'いらっしゃい。わたしね……ここで何か売ってるの。ちょっと座ってて。思い出すから。', '你好。我……在这儿卖点什么。你坐一下，我会想起来的。'],
            ['iori', 'It smells like bread.', 'パンのにおいがします。', '闻起来是面包。'],
            ['baker', 'Bread! Yes! How clever you are. I had myself cut this morning, you see. I feel wonderful. As light as a… as a…', 'パン！　そうそう、パン！　かしこい子ね。けさ、切ってもらったのよ。もう、いい気分。軽くって、まるで、ええと……', '面包！对！你真聪明。你看，我今天早上刚剪过。舒服极了，轻得就像一个……一个……'],
            ['iori', 'As a roll?', 'まるパン？', '像个小圆面包？'],
            ['baker', 'If you say so, dear.', 'あなたが言うなら、そうなんでしょうね。', '你说是，那就是吧。'],
            ['iori', '(Her hands keep on kneading. There\'s no dough in them.)', '（手だけが、まだこねてる。生地はないのに。）', '（她的手一直在揉，可是手里没有面团。）'],
            { set: 'baker1' },
          ] },
        ] },
        { id: 'couple', x: 960, z: 0.25, pic: 'n-couple', tall: 262, verb: 'talk', when: '!loft', do: [
          ['wim', 'After you, please.', 'どうぞ、お先に。', '您先请。'],
          ['ansa', 'No, no, after you. Have we met?', 'いえいえ、そちらこそ。どこかでお会いしました？', '不不，您先。我们见过吗？'],
          ['wim', 'I don\'t believe so. But you have flour on your collar, may I? …Excuse me. I don\'t know what came over me.', 'いや、ないと思います。あ、えりに粉が。失礼……すみません、つい手が。', '应该没有。您领子上沾了面粉，我来……对不起，我也不知道怎么就伸手了。'],
          ['ansa', 'How kind. Do you live near here?', 'ご親切に。お近くにお住まいですか。', '您真好心。您住在附近吗？'],
          ['wim', 'In the blue house. With… somebody.', 'あの青い家です。だれかと……いっしょに。', '住那栋蓝房子。和……一个什么人。'],
          ['ansa', 'What a coincidence.', 'まあ、偶然ですね。', '真巧啊。'],
          ['iori', '(They\'re both wearing the same mended gloves.)', '（ふたりとも、おなじ繕いかたの手袋をしてる。）', '（两个人戴着同样针脚补过的手套。）'],
        ] },
        { id: 'ansel', x: 1250, z: 0, verb: 'enter', when: '!loft', do: [{ go: 'ansel', at: 160 }] },
        { id: 'osk2', x: 1470, z: 0.15, pic: 'n-osk', tall: 260, left: true, verb: 'talk', do: [
          { when: 'osk2', then: [], else: [
            ['shop', 'We meet again! One road, two feet, that\'s how it goes.', 'また会ったね！　道は一本、足は二本。そういうもんさ。', '又见面了！路只有一条，脚有两只，就是这么回事。'],
            ['shop', 'They wanted to cut me too. I said, madam, if I had no debts, who would come looking for me?', 'おれも切られるところだった。言ってやったよ。奥さん、借りがなくなったら、だれがおれをさがしてくれるんだい、って。', '他们也想给我剪。我说，太太，我要是谁也不欠，还有谁会来找我呢？'],
            { set: 'osk2' },
          ] },
          { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle2', 'mallet2', 'spool2', 'coat2', 'button'] },
        ] },
        { id: 'ada', x: 1690, z: 0.05, pic: 'n-sister', tall: 236, verb: 'talk', when: 'arrived2', do: [
          { when: 'sisters', then: [['ada', 'She put salt in my tea this morning. Salt! I haven\'t slept so well in weeks.', 'あの子ったら、けさ、お茶に塩を入れたのよ。塩を！　こんなによく眠れたの、何週間ぶりかしら。', '她今天早上往我茶里放盐。盐！我好几个星期没睡得这么香了。']], else: [
            { when: 'ada1', then: [
              { when: 'ide1', then: [
                ['iori', 'Your sister says your soup is thin.', '妹さんが、あなたのスープは薄いって。', '你妹妹说，你的汤太稀。'],
                ['ada', 'Does she. How interesting. Thank you for…', 'あら、そう。おもしろいわね。わざわざ……', '是吗，有意思。谢谢你告……'],
                ['ada', '…Thin?', '……薄い？', '……太稀？'],
                { ask: [
                  ['"Like dishwater, she said."', '「お皿を洗った水みたいだって」', '“她说像洗碗水。”'],
                  ['"She said it kindly."', '「やさしく言ってましたよ」', '“她说得很客气。”'],
                ], then: [
                  [
                    ['ada', 'DISHWATER? From a woman who burns WATER? IDE! Open that window, Ide!', '洗い水ですって？　お湯を焦がす女が？　イデ！　窓を開けなさい、イデ！', '洗碗水？一个连水都能烧糊的人？伊德！你给我把窗户打开，伊德！'],
                    ['ide', 'It\'s been open since 1 o\'clock, you deaf goose!', '一時からずっと開いてるわよ、耳の遠いガチョウ！', '一点钟就开着了，你这只聋鹅！'],
                    ['ada', 'Oh. Oh, there she is.', '……ああ。ああ、いた。あの子だわ。', '哎呀。哎呀，她在这儿呢。'],
                    ['', 'The two old women stand at their windows and shout for a quarter of an hour. By the end both are crying with laughter.', 'ふたりのおばあさんは、窓ごしに十五分どなりあった。しまいには、ふたりとも涙が出るほど笑っていた。', '两位老太太隔着窗户吵了一刻钟，吵到最后，两个人都笑出了眼泪。'],
                    ['iori', 'What was it you had promised each other?', 'おふたりは、何を約束してたんですか。', '你们当初互相答应过什么？'],
                    ['ada', '"I\'ll never forgive you." We were seven. It was about a doll. We\'ve kept it for sixty-eight years, thank you very much.', '「ぜったい許さない」って。七つのとき。人形のことでね。六十八年、ちゃんと守ってきたのよ。', '“我永远不原谅你。”那年我们七岁，为了一个娃娃。六十八年了，我们一直守得好好的。'],
                    ['doran', 'And they had that cut.', 'それを切らせたのか。', '然后把这个给剪了。'],
                    ['ada', 'The young man said it was a bad sort of promise. What do young men know. Tie it again, girl. Tight.', '若い役人が、よくない約束だって言うから。若い子に何がわかるの。もう一度結んでちょうだい。きつくね。', '那个年轻人说，这是不好的承诺。年轻人懂什么。姑娘，给我们重新打上，打紧一点。'],
                    { sound: 'untie' }, { give: 'button' }, { set: 'sisters' },
                  ],
                  [['ada', 'How nice. Do give her my regards.', 'まあ、すてき。よろしく伝えてね。', '真好。替我问候她。'], ['iori', '(That\'s not going to work. It has to hurt a little.)', '（これじゃだめだ。すこしは痛くないと。）', '（这样不行，得扎她一下才有用。）']],
                ] },
              ], else: [['ada', 'The lady next door is so quiet. It makes one quite nervous.', 'おとなりの奥さん、とても静かなの。なんだか落ち着かなくて。', '隔壁那位太太太安静了，弄得人心里直发慌。']] },
            ], else: [
              ['ada', 'Good day, miss. Are you new? I live here all alone. Next door lives a lady who looks remarkably like me.', 'こんにちは、お嬢さん。はじめての方？　わたし、ここで一人暮らしなの。おとなりに、わたしにそっくりの奥さんがいてね。', '你好，姑娘，头一回来吧？我一个人住这儿。隔壁那位太太，长得跟我像极了。'],
              ['iori', 'Is she your sister?', 'ごきょうだいでは？', '她是你的姐妹吧？'],
              ['ada', 'I suppose she must be. We nod to each other. It\'s very civilised.', 'そうなんでしょうね。会えば会釈するの。とても上品なおつきあいよ。', '大概是吧。我们见了面会点点头，非常有礼貌。'],
              ['doran', 'They used to hear those two on the other bank.', '前は、向こう岸まで聞こえたもんだ。あの二人の声は。', '以前这两位的声音，对岸都听得见。'],
              { set: 'ada1' },
            ] },
          ] },
        ] },
        { id: 'ide', x: 1850, z: 0.05, pic: 'n-sister', tall: 236, left: true, verb: 'talk', when: 'arrived2', do: [
          { when: 'sisters', then: [['ide', 'I put salt in her tea. She\'ll get me back by supper. I can hardly wait.', 'あの人のお茶に塩を入れてやったわ。夕飯までには仕返しされるわね。もう、待ちきれない。', '我往她茶里放了盐。晚饭以前她准会报复我，我都等不及了。']], else: [
            { when: 'ada1', then: [
              ['iori', 'What do you think of your sister\'s cooking?', 'お姉さんの料理、どう思います？', '你觉得你姐姐做饭怎么样？'],
              ['ide', 'I wouldn\'t dream of having an opinion. …The soup is a little thin.', '意見だなんて、とんでもない。……スープが、すこし薄いかしら。', '我哪敢有什么看法。……汤是稀了一点。'],
              ['iori', '(There. That was her, for a moment.)', '（いま、ちょっとだけ、この人だった。）', '（就是这个。刚才那一下，才是她自己。）'],
              { set: 'ide1' },
            ], else: [['ide', 'What a peaceful street this is. I can\'t bear it.', 'なんて静かな通りなんでしょう。がまんできないわ。', '这条街真安静啊，安静得叫人受不了。']] },
          ] },
        ] },
        { id: 'chase', x: 1560, z: 0.5, near: 260, when: 'ledger & !loft', do: [
          ['buyer', 'STOP HER! That charm was supposed to keep me from drowning!', 'その女をつかまえろ！　おぼれないお守りだって言ったんだ！', '拦住她！她说戴了那个护身结就不会淹死！'],
          { sound: 'door' },
          ['piri', 'And did you drown? You\'re standing here! It works!', 'で、おぼれた？　いま立ってるじゃない！　効いてるじゃない！', '那你淹死了吗？你这不是站着嘛！说明灵啊！'],
          ['buyer', 'I FELL IN THE RIVER!', '川に落ちたんだぞ！', '我掉进河里了！'],
          ['', 'Somebody small and quick shoots round the corner, sees Iori, and is suddenly behind her.', '小柄な娘がすごい速さで角を曲がってきて、イオリを見るなり、その背中にかくれた。', '一个瘦小敏捷的姑娘冲过街角，看见伊织，一闪身躲到了她背后。'],
          ['piri', 'Hello, cousin! What a surprise! This is my cousin. She\'s a real knotkeeper. She\'ll pay you back.', 'あっ、いとこ！　奇遇だね！　この子、あたしのいとこ。本物の結び手なの。お金はこの子が返すから。', '表姐！好巧啊！这是我表姐，正经的结匠，钱由她还给你。'],
          ['iori', 'I have never seen you before in my…', 'わたし、あなたに会ったことなんて一度も……', '我从来没有见过你这个……'],
          ['clerk', 'A practising knotkeeper? On Cutting Day? Without a permit?', '結び手？　縁切りの日に？　営業許可は？', '执业的结匠？在剪结日？有许可证吗？'],
          { ask: [['"What is a permit?"', '「許可って、何ですか」', '“许可证是什么？”'], ['"I only came to look for a book."', '「帳面をさがしに来ただけです」', '“我只是来找一本账本。”']], then: [
            [['clerk', 'What is a… Oh dear. Oh dear, oh dear.', '何って……これはこれは。たいへんだ。', '什么是……哎呀呀，这可不得了。']],
            [['clerk', 'A book? THE book? Stay exactly where you are, miss.', '帳面？　あの帳面？　お嬢さん、そこを動かないように。', '账本？那本账本？小姐，请您待在原地别动。']],
          ] },
          ['buyer', 'All three of them! They\'re a gang!', '三人ともだ！　ぐるなんだ！', '他们三个是一伙的！'],
          ['doran', 'I\'m only here for nails.', 'おれは釘を買いに来ただけだ。', '我只是来买钉子的。'],
          ['', 'A handcart full of turnips rolls into the street all by itself. Doran is standing next to it, looking at the sky.', 'カブを積んだ荷車が、ひとりでに道へ転がりでた。そのとなりで、ドランは空を見ている。', '一辆装满芜菁的手推车自己滚到了街当中。多朗站在旁边，望着天。'],
          ['piri', 'Oh, I like him. This way! Mind the turnips!', 'わ、あの人好き。こっち！　カブに気をつけて！', '哎，我喜欢这位大叔。这边走！当心芜菁！'],
          { dark: 0.4 }, { set: 'loft' }, { go: 'loft', at: 760 },
        ] },

        // The morning after.
        { id: 'baker2', x: 700, z: 0.1, pic: 'n-baker', tall: 250, verb: 'talk', when: 'dawn2', do: [
          { when: 'baker', then: [['baker', 'Take the rolls while they\'re warm. And come back when you\'re hungry. That\'s not a promise, that\'s an order.', 'あったかいうちに持っていって。おなかがすいたら、またおいで。これは約束じゃないわ、命令よ。', '趁热把面包拿走。肚子饿了就回来。这不是承诺，这是命令。']], else: [
            { when: 'bakerthread', then: [
              ['iori', 'Hedda. This was lying in the Office. I think it\'s yours.', 'ヘッダさん。役所に落ちてました。あなたのだと思います。', '海妲，这是在解约司里找到的。我想是你的。'],
              ['', 'She turns the cut cord over in her hands. It smells of yeast.', '切れたひもを、手の中で裏返す。イースト菌のにおいがした。', '她把那段剪断的绳子在手里翻来翻去。绳子有股酵母味。'],
              ['baker', '"Fresh bread on the landing before the boats go out." I promised that to Joost. My husband. So that he\'d have something warm out there.', '「舟が出るまえに、焼きたてを船着き場に」。ヨーストとの約束。わたしの夫よ。川の上でも、あったかいものが食べられるようにって。', '“船出发以前，把刚出炉的面包送到码头。”我是答应约斯特的，我丈夫。好让他在河上有口热的吃。'],
              ['baker', 'He\'s been dead for six years.', 'あの人、六年まえに亡くなったの。', '他已经走了六年了。'],
              ['iori', 'And you still got up at three.', 'それでも、三時に起きてたんですね。', '可你还是每天三点起来。'],
              ['baker', 'The others go out too, don\'t they? They\'re cold too. …I thought it was heavy because it was sad. So I had it cut. And then I stood here and didn\'t know what my hands were for.', 'だって、ほかの人たちも川に出るでしょう。寒いのは、みんなおなじ。……悲しいから重いんだと思ったの。だから切ってもらった。そうしたら、この手が何のためにあるのか、わからなくなっちゃった。', '别人也要出船啊，别人也冷。……我还以为它重，是因为伤心，就去剪了。剪完站在这儿，不知道自己这双手是干什么用的。'],
              { ask: [
                ['"Shall I tie it as it was?"', '「もとのとおりに結びましょうか」', '“要我照原来的样子打上吗？”'],
                ['"You could promise it to the others now."', '「こんどは、みんなに約束したら？」', '“现在你可以答应别人。”'],
              ], then: [
                [['baker', 'No, child. He\'s had his bread. Tie it to the landing. To whoever is standing there.', 'ううん。あの人は、もうじゅうぶん食べたわ。船着き場に結んで。あそこに立ってる人、だれにでも。', '不用了，孩子。他的面包已经吃到了。把它系到码头上吧，谁站在那儿就给谁。']],
                [['baker', 'To whoever is standing on the landing. Yes. He\'d have liked that. He always gave half of it away.', '船着き場に立ってる人、だれにでも。そうね。あの人も喜ぶわ。いつも半分、だれかにあげてたもの。', '答应给站在码头上的每个人。好。他会高兴的，他总是把面包分一半给别人。']],
              ] },
              { sound: 'untie' },
              ['', 'One end lies in the baker\'s floury hand. The other end is taken by a sleepy boatman who only came for breakfast. The knot holds.', '片方の端は、粉だらけの手に。もう片方は、朝めしを買いにきただけの、眠そうな船頭の手に。結び目は、しっかりしまった。', '绳子一头在面包师沾满面粉的手里，另一头被一个只想来买早饭、还没睡醒的船夫接了过去。结系牢了。'],
              { give: 'soup', n: 2 }, { give: 'apron' }, { set: 'baker' },
            ], else: [['baker', 'I got up at three again. It must have been important.', 'けさも三時に起きたの。きっと、大事なことだったのね。', '我今天又是三点起来的。那一定是件很要紧的事。']] },
          ] },
        ] },
        { id: 'couple2', x: 960, z: 0.25, pic: 'n-couple', tall: 262, verb: 'talk', when: 'dawn2', do: [
          ['ansa', 'We\'ve decided to start again from the beginning. He\'s asked me to dance on Saturday.', 'わたしたち、最初からやりなおすことにしたの。土曜日に踊りませんかって、誘ってくれたのよ。', '我们决定从头开始。他约我星期六去跳舞。'],
          ['wim', 'She said she\'d think about it. I haven\'t been so nervous for… I don\'t know how long.', '考えとくって言われました。こんなに緊張するの、何年ぶりだろう。いや、わからないんですけど。', '她说要考虑一下。我好久没这么紧张了……到底多久，我也不知道。'],
          ['piri', '…Is that sad or sweet? I can\'t tell. I hate it when I can\'t tell.', '……これ、悲しいの？　いい話なの？　わかんない。わかんないの、いちばんいや。', '……这算难过还是算甜？我分不出来。我最讨厌分不出来了。'],
        ] },
        { id: 'ansel2', x: 1250, z: 0, verb: 'enter', when: 'dawn2', do: [{ go: 'ansel', at: 160 }] },
      ],
      ways: [
        { side: 'left', to: 'ferry', at: 2050 },
        { side: 'right', to: 'threeford', at: 2060, when: 'dawn2', do: [{ end: true }], no: [['iori', 'The north gate. Not before I\'ve found out about Mother.', '北の門。お母さんのことがわかるまでは、行けない。', '北门。没打听到妈妈的事以前，我不走。']] },
      ],
    },

    // ───────── the knot-house without knots ─────────
    ansel: {
      name: ['Ansel\'s Knot-House', 'アンセルの結び屋', '安塞尔的结屋'], pic: 'bg-ansel', width: 1440, floor: [-175, -310], scale: 1.12, music: 'still', air: 'dust',
      first: [{ id: 'empty', do: [
        ['iori', '…', '……', '……'],
        ['iori', 'Granny said this was the biggest knot-house in the country. Forty thousand cords.', 'ばあばが言ってた。国でいちばん大きな結び屋だって。四万本のひもがあるって。', '婆婆说过，这是全国最大的结屋，有四万根绳子。'],
        ['', 'Shelf above shelf, up to the ceiling, bare wooden pegs. Somebody has dusted them.', '天井まで続く棚に、はだかの木くぎだけが並んでいる。ほこりは、きれいに払ってあった。', '一层一层的架子直到天花板，只剩光秃秃的木钉。有人仔细掸过灰。'],
      ] }],
      things: [
        { id: 'master', x: 860, z: 0.3, pic: 'n-ansel', tall: 256, left: true, verb: 'talk', do: [
          { when: 'dawn2', then: [
            ['iori', 'Master Ansel, I read your book. You wrote her name down.', 'アンセル師匠。帳面を読みました。母の名前を、書いてくれてたんですね。', '安塞尔师父，我看过您的账本了。您记下了她的名字。'],
            ['ansel', 'Did I? Then I expect she was worth writing down.', 'そうかい？　それなら、書いておくだけの人だったんだろうねえ。', '是吗？那她一定是个值得记下来的人。'],
            ['', 'While he smiles at them, his fingers tie a small, perfect knot into the empty air.', '笑いながら、その指は、何もない空中に、小さな完ぺきな結び目をひとつ結んだ。', '他冲他们笑着，手指却在空气里打了一个小小的、完美的结。'],
          ], else: [{ when: 'ledger', then: [
            ['ansel', 'Still here? How nice. Have we been introduced?', 'まだいたのかい。うれしいねえ。はじめまして、だったかな。', '你还在啊，真好。我们认识过了吗？'],
          ], else: [
            ['ansel', 'Come in, come in! What a lot of room there is, don\'t you think? One could dance.', 'お入り、お入り！　広々してるだろう？　踊れるくらいだ。', '进来，进来！真宽敞，是不是？都能跳舞了。'],
            ['iori', 'Master Ansel? I\'m Iori, from Hearthlee. Tove sends me. You taught her. And my mother. Saya.', 'アンセル師匠ですか。ヒダマリ村のイオリです。トヴェに言われて来ました。あなたの弟子の。それから、母の。サヤの。', '是安塞尔师父吗？我是向阳坪的伊织，朵薇叫我来的。她是您的徒弟，我妈妈也是，纱夜。'],
            ['ansel', 'Saya. What a pretty name.', 'サヤ。きれいな名前だねえ。', '纱夜，好听的名字。'],
            { ask: [['"You don\'t remember her?"', '「……覚えて、いないんですか」', '“您不记得她了？”'], ['"She sat right here, at this table."', '「ここの、この机で習ったんです」', '“她以前就坐在这张桌子前面。”']], then: [
              [], [['ansel', 'At this table? It\'s a good table. I\'m sure she liked it.', 'この机で？　いい机だよ。きっと気に入ってただろうねえ。', '这张桌子？这是张好桌子，她一定很喜欢。']],
            ] },
            ['ansel', 'I had them all cut, child. My own as well. Forty years I kept other people\'s promises. I lay awake over them. And do you know, last night I slept like a stone.', 'みんな切ってもらったんだよ。自分のもね。四十年、人さまの約束を預かってきた。気になって、夜も眠れなくてねえ。それがゆうべは、石みたいに眠れたんだ。', '我全剪了，孩子，连我自己的也剪了。我替别人保管了四十年的承诺，操心得整夜睡不着。你知道吗，昨晚我睡得像块石头。'],
            ['iori', 'That\'s what stones do.', '……石は、そうでしょうね。', '……石头当然睡得着。'],
            ['ansel', 'There was a book, if that helps. I wrote things down in it. The friendly people from the Office took it along, so that I needn\'t dust it.', '帳面ならあったよ。何でも書いておいたんだ。役所の親切な人たちが持っていった。ほこりを払わなくてすむように、って。', '以前有本账，什么都记在上面。解约司那些好心人拿走了，说这样我就不用给它掸灰了。'],
            ['doran', 'The Office. By the river. Locked at night.', '役所か。川ぞいの。夜は鍵がかかる。', '解约司，在河边，夜里上锁。'],
            ['iori', 'You know that by chance?', 'たまたま、知ってるんですか。', '你碰巧知道？'],
            ['doran', 'I look at doors. Habit.', '戸を見るくせがある。', '我习惯看门。'],
            { set: 'ledger' }, { goal: ['Look for a way into the Office', '役所に入る方法をさがす', '想办法进解约司'] },
          ] }] },
        ] },
        { id: 'pegs', x: 520, z: 0, verb: 'look', do: [
          ['iori', 'There\'s a name burned under every peg. Forty years of names. He never had to look them up, Granny said.', '木くぎの下に、ひとつずつ名前が焼きつけてある。四十年ぶんの名前。師匠は一度も調べなかったって、ばあばが言ってた。', '每颗木钉下面都烙着一个名字，四十年的名字。婆婆说，他从来不用查。'],
        ] },
        { id: 'chair', x: 1180, z: 0, verb: 'look', do: [
          { when: 'chair', then: [['iori', 'Two hooks, side by side. T, and S.', '並んだふたつの掛け金。Tと、S。', '两个并排的挂钩，一个 T，一个 S。']], else: [
            ['iori', 'Two small hooks by the window, T and S. This is where they hung their aprons.', '窓ぎわに小さな掛け金がふたつ。TとS。ここに前かけを掛けてたんだ。', '窗边有两个小挂钩，一个 T，一个 S。她们以前就把围裙挂在这儿。'],
            ['iori', 'And a third one. C. …Granny never said there were three of them.', 'もうひとつある。C。……三人いたなんて、ばあばは言わなかった。', '还有第三个，C。……婆婆从来没说过她们是三个人。'],
            { set: 'chair' }, { give: 'cordage', n: 2 },
          ] },
        ] },
      ],
      ways: [{ side: 'left', to: 'threeford', at: 1250 }],
    },

    // ───────── the ferry loft ─────────
    loft: {
      name: ['The Old Ferry Loft', '古い渡し倉', '旧渡仓'], pic: 'bg-loft', width: 1440, floor: [-170, -310], scale: 1.12, music: 'still', air: 'dust',
      first: [{ id: 'hide', do: [
        ['', 'Under the roof of an old ferry store, between sacks and torn nets, three people try not to breathe.', '古い渡し倉の屋根裏。袋とやぶれた網のあいだで、三人が息をころしている。', '旧渡仓的阁楼上，麻袋和破渔网中间，三个人憋着气不敢出声。'],
        { wait: 0.8 },
        ['piri', 'They\'re gone. Piri. Pleased to meet you. Is anyone going to eat that?', '行った行った。ピリ。よろしく。ねえ、それ、だれか食べるの？', '走了。我叫琵莉，幸会。那个，有人要吃吗？'],
        ['iori', 'That\'s MY bread.', 'それ、わたしのパン！', '那是我的面包！'],
        ['piri', 'Was. And this is your purse. You should tie it on the inside. Honestly, it was like picking apples.', '「だった」ね。あと、これ、あんたの財布。内側に結んどきなよ。もう、リンゴもぐより簡単だった。', '“曾经”是。还有，这是你的钱包，该系在衣服里面的。说真的，比摘苹果还容易。'],
        ['iori', 'When did you…', 'いつのまに……', '你什么时候……'],
        ['piri', 'When I was being your cousin.', 'いとこだったとき。', '当你表妹的时候。'],
        ['doran', 'She gave it back.', '返したな。', '她还回来了。'],
        ['piri', 'It was a boring purse! …What? Don\'t look at me like that. I give things back all the time. Nearly once.', 'つまんない財布だったの！　……何よ、その目。返すことくらい、しょっちゅうあるって。いっぺんくらい。', '因为里面没什么意思！……干吗这么看我，我经常还东西的，差不多有过一次吧。'],
        { goal: ['Talk to the thief', 'どろぼうと話す', '跟这个小偷谈谈'] },
      ] }],
      things: [
        { id: 'thief', x: 560, z: 0.35, pic: 'h-piri', left: true, verb: 'talk', when: '!piri', do: [
          ['iori', 'Can you open a lock as well as a purse?', '財布みたいに、鍵も開けられる？', '你开锁也跟开钱包一样在行吗？'],
          ['piri', 'Why?', 'なんで？', '干吗？'],
          ['iori', 'I have to get into the Office. Tonight.', '役所に入りたいの。今夜。', '我得进解约司，今天晚上。'],
          ['piri', '…Ha. And there I was thinking you were the boring one.', '……へえ。つまんない子だと思ってたのに。', '……哈，我还以为你是最没意思的那个。'],
          ['', 'She looks out of the hatch at the dark building across the water for a little too long.', 'ピリは天窓から、水の向こうの黒い建物を見た。ほんのすこし、長すぎるくらい。', '她从小窗望着河对面那栋黑黢黢的房子，望得稍微久了一点。'],
          ['piri', 'I know a way. Through the hoist, over the net floor, in at the back. I\'ll take you in. I\'m not promising to take you out again.', '道なら知ってる。巻き上げ機をくぐって、網干し場をこえて、裏から入るの。連れてくだけ。帰りは約束してないからね。', '我知道怎么走。从吊货口钻过去，翻过晾网的地板，从后头进。我带你们进去，可没答应带你们出来。'],
          { ask: [['"Why do you always say that? \"I didn\'t promise."', '「どうして、いつも『約束してない』って言うの？」', '“你为什么老说‘我可没答应’？”'], ['"In is enough."', '「入れれば、それでいい」', '“能进去就够了。”']], then: [
            [],
            [['piri', 'Most people ask why I say that.', 'ふつうは聞くんだよ。なんでそう言うのって。', '一般人都会问我为什么这么说。'], ['iori', 'Why do you say that?', '……なんで、そう言うの？', '那你为什么这么说？']],
          ] },
          ['piri', 'Because then nobody can say I broke anything. Eat up. We go when the lamp-man\'s round is over.', 'そしたら、だれにも「破った」って言われないでしょ。ほら、食べて。灯りの見回りが終わったら出るよ。', '这样就没人能说我说话不算数了。快吃吧，等巡灯的走过去我们就动身。'],
          { join: 'piri' }, { set: 'piri' }, { goal: ['Climb across to the Office at night', '夜の役所へしのびこむ', '夜里潜进解约司'] },
        ] },
        { id: 'sacks', x: 330, z: 0, verb: 'look', do: [
          { when: 'sacks', then: [['piri', 'My bed. Don\'t tell anyone. Not that it\'s a secret. It\'s just nobody asked.', 'あたしの寝床。だれにも言わないでね。べつに秘密じゃないけど。だれも聞かなかっただけ。', '我睡觉的地方。别告诉别人。也不是什么秘密，就是从来没人问过。']], else: [
            ['iori', 'Somebody sleeps here. Everything is packed, ready to run.', 'だれか、ここで寝てる。荷物はぜんぶ、すぐ逃げられるようにまとめてある。', '有人睡在这儿。东西全都打好了包，随时可以跑。'],
            ['piri', 'That\'s called being tidy.', '整理整とんって言うの。', '这叫爱整齐。'],
            { give: 'salts' }, { set: 'sacks' },
          ] },
        ] },
        { id: 'moths', x: 850, z: 0.5, foe: ['snippet', 'snippet'], pic: 'f-snippet', tall: 100, near: 130, when: 'piri', do: [
          ['piri', 'Oh. Those. They come over from the Office at night. They nibble at everything that\'s tied.', 'あー、あれ。夜になると役所から飛んでくるの。結んであるものは、何でもかじるんだよね。', '哦，那些啊，夜里从解约司飞过来的，凡是系着的东西都要啃两口。'],
          ['iori', '"Just the ends." I know that sort of promise.', '「毛先だけ」。よくある約束だ。', '“只剪一点点。”这种承诺我可见多了。'],
          { fight: ['snippet', 'snippet'] },
          ['piri', 'You talk to them! You TALK to them!', 'しゃべりかけてる！　あんた、あれにしゃべりかけてる！', '你跟它们说话！你居然跟它们说话！'],
          ['doran', 'You get used to it.', 'そのうち慣れる。', '习惯了就好。'],
        ] },
        { id: 'hoist', x: 1290, z: 0, verb: 'enter', when: 'piri', do: [
          { dark: 0.5 }, { go: 'office', at: 130 },
        ] },
      ],
      ways: [],
    },

    // ───────── the Office at night ─────────
    office: {
      name: ['The Office of Release', '解約司の役所', '解约司分所'], pic: 'bg-office', width: 2160, floor: [-170, -315], music: 'uneasy', air: 'threads',
      first: [{ id: 'in', do: [
        ['piri', 'Shh. Mind the third board, it tells on you.', 'しーっ。三枚めの板に気をつけて。告げ口するから。', '嘘。当心第三块地板，它会告状。'],
        ['iori', 'So tidy. A drawer for everything.', 'きちんとしてる。何にでも引き出しがある。', '真整齐，什么都有一个抽屉。'],
        ['', 'The red cord at Iori\'s wrist stands straight out, north, like a dog that has heard its name.', 'イオリの手首の赤いひもが、北へぴんと伸びた。名前を呼ばれた犬みたいに。', '伊织手腕上的红绳直直地绷向北边，像一只听见有人叫自己名字的狗。'],
        ['piri', '…That\'s a nice cord. Is it old?', '……いいひもだね。古いの？', '……这绳子不错，有年头了吧？'],
        ['iori', 'Ten years.', '十年。', '十年了。'],
        ['piri', 'Hm.', 'ふうん。', '嗯。'],
      ] }],
      things: [
        { id: 'desk', x: 400, z: 0, verb: 'look', do: [
          { when: 'desk', then: [['doran', 'Third drawer. "Regrets." It\'s empty.', '三番めの引き出し。「後悔」。空だ。', '第三个抽屉写着“后悔”，是空的。']], else: [
            ['iori', 'A form. "Reason for release: tick one. Too heavy. Too old. Other person has died. Other person has not died."', '申込書。「解約の理由（ひとつに印）。重い。古い。相手が死亡した。相手が死亡していない」', '一张表格。“解约理由，请选一项：太重。太久。对方已去世。对方未去世。”'],
            { coins: 18 }, { set: 'desk' },
          ] },
        ] },
        { id: 'guard1', x: 640, z: 0.5, foe: ['stamptoad', 'snippet'], pic: 'f-stamptoad', tall: 130, near: 130, do: [
          ['stamp', 'Come back tomorrow. Tomorrow. Tomorrow.', '明日、おこしください。明日。明日。', '请明天再来。明天。明天。'],
          ['piri', 'It said that to me for two years.', 'あたし、二年間これ言われた。', '它跟我说了整整两年这句话。'],
          ['iori', 'You were here? What for?', 'ここに来てたの？　何しに？', '你来过这儿？来做什么？'],
          ['piri', 'Did I say me? I said a friend. Look out!', 'あたしって言った？　友だちだよ、友だち。ほら来た！', '我说我了吗？我说的是一个朋友。小心！'],
          { fight: ['stamptoad', 'snippet'] },
        ] },
        { id: 'basket', x: 860, z: 0, verb: 'look', do: [
          { when: 'bakerthread', then: [['iori', 'They\'re still warm. As if somebody had only just let go.', 'まだ、あたたかい。たったいま、だれかが手をはなしたみたいに。', '它们还是温的，好像有人刚刚才松手。']], else: [
            ['iori', 'Baskets full of cut cords. This one smells of yeast… Hedda. The baker.', '切られたひもが、かごいっぱいに。これ、イーストのにおい……パン屋のヘッダさんのだ。', '一筐一筐剪断的绳子。这根有股酵母味……是海妲，那个面包师。'],
            ['iori', 'I\'ll bring it back to her. She doesn\'t have to take it. But she ought to be asked.', '持っていってあげよう。受けとらなくてもいい。でも、聞くくらいはしなきゃ。', '我给她带回去。她不要也没关系，可总得有人问她一声。'],
            { set: 'bakerthread' }, { sound: 'got' },
          ] },
        ] },
        { id: 'stand', x: 1060, z: 0.3, foe: ['coatstand', 'snippet', 'snippet'], pic: 'f-coatstand', tall: 262, near: 130, wall: true, do: [
          ['doran', 'That coat stand was over there before.', 'あの外套掛け、さっきは向こうにあったぞ。', '那个衣帽架，刚才还在那边。'],
          ['piri', 'Somebody said, "I\'ll just hang this here, I\'m not staying." I know people like that. I AM people like that.', 'だれかが言ったんだよ。「ちょっと掛けとくだけ、すぐ帰るから」って。そういう人、いるよね。っていうか、あたしだ。', '肯定有人说过：“我挂一下就走。”我认识这种人。我就是这种人。'],
          { fight: ['coatstand', 'snippet', 'snippet'] },
        ] },
        { id: 'glove', x: 1240, z: 0, verb: 'look', do: [
          { when: 'm-shears', then: [['iori', '"Rest it on Sundays." I don\'t think anybody ever did.', '「日曜日は休ませること」。たぶん、だれも守らなかったんだ。', '“星期天让它歇一歇。”恐怕从来没有人照做过。']], else: [
            ['iori', 'A leather glove, very old, nailed to the wall. There\'s a note in the thumb.', '壁に、とても古い革の手袋が打ちつけてある。親指のところに、紙が。', '墙上钉着一只很旧的皮手套，拇指里塞着一张纸条。'],
            ['', '"To whoever has the great shears after me. They have promised: never a finger. They keep it better than any person. Rest them on Sundays. Ines, cutler."', '『この大ばさみを引き継ぐ方へ。これは約束しました。指だけは、けっして切らない、と。人よりよく守ります。日曜日は休ませてやってください。刃物師イネス』', '“致接手这把大剪的人：它答应过，绝不剪到手。它比任何人都守信用。星期天请让它歇一歇。刀匠 伊内丝”'],
            { memory: 'm-shears' },
          ] },
        ] },
        { id: 'wheel', x: 1470, z: 0, verb: 'look', do: [
          { when: 'wheel', then: [['doran', 'I\'ve moored barges on less.', '荷舟だって、もっと細いので泊めてる。', '我系过的货船，绳子都没这么粗。']], else: [
            ['doran', 'They don\'t throw the threads away. Look at this.', '切ったひもを捨ててない。見ろ。', '剪下来的线没有扔掉。你看这个。'],
            ['', 'All the cut ends run together over a great wheel, and what comes off it is a rope as thick as Doran\'s arm.', '切られたひもはみな大きな輪に集まり、そこから、ドランの腕ほどもある綱になって出ていた。', '所有剪断的线头都汇到一个大轮子上，绞出来的是一根跟多朗胳膊一样粗的绳索。'],
            ['iori', '"To the Archive, Sevenlocks. For the Director, in person." What does he need such a rope for?', '「七つ堰、文書庫行き。長官みずから受領のこと」。こんな綱、何に使うんだろう。', '“运往七闸城档案库，司长亲收。”他要这么粗的绳子做什么？'],
            ['doran', 'To hold something very big.', '何か、とてつもなく大きいものを、しばるためだ。', '为了绑住一个非常大的东西。'],
            { set: 'wheel' },
          ] },
        ] },
        { id: 'boss2', x: 1850, z: 0.35, foe: ['shears'], pic: 'f-shears', tall: 340, left: true, near: 340, wall: true, do: [
          ['iori', 'There, on the shelf behind it. The big brown book.', 'あった。あの奥の棚。茶色い、大きな帳面。', '在那儿，它后面的架子上，那本棕色的大账本。'],
          ['shears', 'NEXT, PLEASE.', '次ノ方、ドウゾ。', '下……一……位。'],
          ['piri', 'Nobody\'s working it. Who\'s working it?', 'だれも動かしてないよ。ねえ、だれが動かしてるの？', '没有人在操作它啊。谁在操作它？'],
          ['doran', 'Nobody told it to stop.', '「もういい」って、だれも言ってやらなかったんだ。', '是没有人叫它停。'],
          { when: 'm-shears', then: [['iori', '(Never a finger. I can remind it of that.)', '（指だけは、けっして切らない。それを、思い出させてあげられる。）', '（绝不剪到手。我可以提醒它这句话。）']] },
          { fight: ['shears'], music: 'boss', calm: 'shearscalm' },
          { when: 'shearscalm', then: [
            ['', 'The great blades close, slowly and exactly, as one closes the door of a room where a child is asleep.', '大きな刃が、ゆっくりと、ぴたりと閉じた。子どもの眠る部屋の戸を閉めるように。', '巨大的刀刃慢慢合拢，严丝合缝，就像有人关上孩子睡着的房间的门。'],
            { give: 'glove' },
          ], else: [['', 'The blades fall open and stay so. It\'s suddenly very quiet.', '刃がだらりと開き、そのまま動かなくなった。急に、しんとした。', '刀刃松开，不再动了。屋里一下子非常安静。']] },
          { music: 'uneasy' },
          ['iori', 'Autumn, ten years ago… Here. "Saya, of Hearthlee. To Mount Hush. In place of a child."', '十年まえの、秋……あった。「ヒダマリ村のサヤ。默山へ。ひとりの子どもの、かわりに」', '十年前，秋天……有了。“向阳坪，纱夜。往默山。替一个孩子。”'],
          ['iori', 'In place of a child. Which child?', 'かわりに……。だれの、かわりに？', '替一个孩子。替哪个孩子？'],
          { sound: 'door' },
          ['corvin', 'That is a question I can answer. Please don\'t run. The third board creaks.', 'その問いには、わたしが答えられます。どうか、逃げないで。三枚めの板は、きしみますよ。', '这个问题我可以回答。请不要跑，第三块地板会响。'],
          ['', 'A man with grey temples stands in the door, holding a lamp. He looks as if he had not slept for years, and as if he had got used to it.', '灯りを手にした男が、戸口に立っていた。こめかみが白い。何年も眠っていない顔。それに慣れてしまった顔だ。', '门口站着一个两鬓斑白的男人，手里提着灯。他像是很多年没睡过觉，而且已经习惯了。'],
          ['corvin', 'You held the pages down with two fingers, so that they wouldn\'t tear. She did that too. You are Saya\'s girl.', '紙がやぶれないように、二本の指で押さえていましたね。あの人もそうしていた。サヤの娘さんだ。', '你翻书的时候用两根手指压着纸，怕撕破。她以前也这样。你是纱夜的女儿。'],
          ['iori', 'You\'re Director Corvin. …C. The third hook.', 'コルヴィン長官……。C。三つめの、掛け金。', '你是柯文司长。……C，第三个挂钩。'],
          { ask: [['"Where is my mother?"', '「お母さんは、どこ？」', '“我妈妈在哪儿？”'], ['"What is the rope for?"', '「あの綱は、何のため？」', '“那根绳子是做什么用的？”']], then: [
            [['corvin', 'Alive. Further than that I won\'t go standing in a doorway.', '生きています。戸口で立ったまま言えるのは、そこまでです。', '她还活着。站在门口，我只能说到这里。']],
            [['corvin', 'For a mountain. You see, I do answer.', '山のためです。ほら、ちゃんとお答えするでしょう。', '为了一座山。你看，我是有问必答的。']],
          ] },
          ['corvin', 'I won\'t call the guard. Nor will I explain it to you at night, in a cold room, with that man\'s hand on a mallet.', '人は呼びません。けれど、夜ふけの寒い部屋で、槌を握った男のまえで話すことでもない。', '我不会叫人来。不过这件事，也不该深更半夜在一间冷屋子里，当着一个手按锤子的人讲。'],
          ['corvin', 'Come to Sevenlocks. I\'ll tell you where she is, and why. Every word of it will be true.', '七つ堰へおいでなさい。あの人がどこにいて、なぜそうなったのか、お話しします。うそは、ひとことも混ぜません。', '到七闸城来吧。她在哪里、为什么，我都会告诉你，每一个字都是真的。'],
          ['iori', 'Why should I believe you?', 'どうして、あなたを信じられるの。', '我凭什么相信你？'],
          ['corvin', 'I don\'t make promises. So I have never broken one. It is a great help to one\'s credibility.', 'わたしは約束をしません。ですから、破ったこともない。信用には、これがいちばん役に立ちます。', '我从不许诺，所以也从没失信过。这对信用很有帮助。'],
          ['corvin', 'The great road is under snow. You\'ll have to take the Long Flat. Dress warmly. …Miss Piri. Good evening.', '街道は雪にうもれています。長原を行くしかない。あたたかくしておいでなさい。……ピリさん。こんばんは。', '大路被雪埋了，你们只能走长原，多穿一点。……琵莉小姐，晚上好。'],
          ['piri', '…', '……', '……'],
          { sound: 'door' },
          ['doran', 'He knows you.', '知り合いか。', '他认识你。'],
          ['piri', 'Everybody knows me. I\'m delightful. Can we go? I\'m cold.', 'みんな知ってるよ。あたし、感じいいから。ねえ、もう行こ。寒い。', '谁不认识我，我这么讨人喜欢。走不走？我冷。'],
          { set: 'dawn2' }, { dark: 1 }, { wait: 0.5 }, { go: 'threeford', at: 420 },
        ] },
      ],
      ways: [{ side: 'left', to: 'loft', at: 1180 }],
    },
  },
};
