// The Unfallen Snow, the seven chapters: every place, person and event. How they are written down is in ../chapters.ts.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files. A chapter is handed out when the one before it is over.
// Each language is written for itself; the lines say the same, not word for word.
import type { Chapter, Step } from '../chapters';

// ═════════ chapter 1 ═════════

const RITE: Step[] = [
  ['iori', 'Then take one end each. Not so tight, it isn\'t a rope.', 'では、端を片方ずつ持ってください。そんなに強く握らなくて大丈夫。綱引きじゃないので。', '那请两位各拿一头。不用抓那么紧，这不是拔河。'],
  ['iori', 'Say what was promised, and say that it is done. Both of you.', '約束したことと、それが果たされたことを、声に出して。おふたりとも。', '把当初答应的事说出来，再说它已经做到了。两位都要说。'],
  ['miller', 'I promised you your good millstone back before the harvest.', '刈り入れの前に、あんたのいい石うすを返すと約束した。', '我答应过你，收割之前把那块好磨盘还给你。'],
  ['marn', 'And there it stands. Chipped.', 'で、あそこにある。欠けてるけどね。', '它就在那儿。还磕掉了一块。'],
  ['miller', 'It was chipped when I got it!', '借りたときから欠けてたぞ！', '借来的时候就磕掉了！'],
];

const chapter1: Chapter = {
  start: 'house', at: 620,
  memories: {
    'm-bell': [["The Bell's Girl", '鐘の娘', '敲铃的姑娘'], ['Lise rang the ferry bell three times every evening. She crossed, married Bettan, and taught the village children her ring.', 'リゼは毎晩、渡しの鐘を三つ鳴らした。やがて川を渡り、ベタンと暮らし、村の子どもたちに鳴らし方を教えた。', '莉瑟每天傍晚敲三下渡铃。后来她过了河，嫁给了贝坦，还把铃声教给了村里的孩子。']],
  },
  places: {
    // ───────── the knot-house ─────────
    house: {
      name: ['The Knot-House', '結び屋', '结屋'], pic: 'bg-house', width: 1440, floor: [-170, -310], scale: 1.12, music: 'home', air: 'dust',
      first: [
        { id: 'opening', do: [
          { dark: 0 },
          ['saya', 'Hold out your hand. No, the other one. The one you don\'t write with.', '手を出して。ううん、そっちじゃなくて。字を書かないほうの手。', '把手伸出来。不是这只，是不写字的那只。'],
          ['saya', 'There. Red, so you can find it in the dark.', 'はい、できた。赤いひもにしたよ。暗いところでも見つけられるように。', '好了。用的是红绳，天黑了你也找得到。'],
          ['iori', 'How long will you be gone?', 'どのくらいで帰ってくる？', '你要去多久？'],
          ['saya', 'I\'ll be home before the first snow falls.', '初雪が降る前に、帰ってくるよ。', '第一场雪落下来以前，我就回来。'],
          ['iori', 'That\'s not long.', 'じゃあ、すぐだね。', '那很快的。'],
          ['saya', 'No. It\'s hardly anything.', 'うん。あっという間。', '嗯。一下子就到了。'],
          ['', 'That was ten years ago.', 'それが、十年前のこと。', '那是十年前的事了。'],
          ['', 'In Hearthlee, it has not snowed since.', 'ヒダマリ村には、あれから一度も雪が降っていない。', '从那以后，向阳坪再没有下过一片雪。'],
          { chapter: 1 }, { light: 1.2 },
          ['tove', 'Iori. You\'re polishing that needle down to a toothpick.', 'イオリ。その針、磨きすぎて爪楊枝になっちまうよ。', '伊织，你那根针再磨下去就成牙签了。'],
          ['iori', 'I wanted it to be ready. For today.', '今日のために、ちゃんとしておきたくて。', '我想把它准备好。今天要用的。'],
          ['tove', 'The needle\'s been ready for a year. Today is for you.', '針のほうは一年前から準備できてるよ。今日ためされるのは、おまえさんだ。', '针一年前就准备好了。今天要看的是你。'],
          ['tove', 'Hobb and Marn are at the mill. A knot of twelve months: he promised her millstone back, and he\'s brought it. You untie it. Alone.', '粉屋のホブとマルンが水車のとこで待ってる。一年ものの結び目だ。借りた石うすを返す約束で、もう返した。それをほどいておいで。ひとりでね。', '霍布和玛恩在磨坊等着。是个一年的结：他答应还她磨盘，已经还了。你去把结解开，一个人去。'],
          ['iori', 'And if I do it wrong?', 'もし、うまくできなかったら？', '要是我做错了呢？'],
          ['tove', 'Then they\'ll quarrel. They\'d do that anyway. Off with you.', 'けんかになるだろうね。まあ、どのみちなるよ。ほら、いっといで。', '那他们就吵架。反正做对了也一样吵。去吧。'],
          { goal: ['Untie the knot at the mill', '水車小屋で結び目をほどく', '去磨坊把结解开'] }, { set: 'began' },
        ] },
        { id: 'evening', when: 'untied & !evening', do: [
          { goal: null }, { dark: 0.8 }, { wait: 0.4 },
          ['', 'By evening the shelves of the knot-house glow faintly, as they always do when the day has been good to people.', '日が暮れると、結び屋の棚はほのかに光る。だれかの約束が守られた日は、いつもそうだった。', '傍晚，结屋的架子发着淡淡的光。人们过了好日子的时候，它们总是这样。'],
          { light: 0.8 },
          ['tove', 'Well?', 'で、どうだった。', '怎么样？'],
          { ask: [['"It lit up. All the way along."', '「光ったよ。端から端まで」', '“亮了，从头亮到尾。”'], ['"They\'re still arguing."', '「ふたりとも、まだけんかしてる」', '“他们还在吵呢。”']], then: [
            [['tove', 'It does that. I\'ve seen it four thousand times, and every time I forget to breathe.', 'そうだろう。四千回は見たけどね、毎回、息をするのを忘れるよ。', '是会亮的。我看过四千回，每一回都忘了喘气。']],
            [['iori', 'About the chip. For a whole hour.', '欠けたところのことで。まる一時間。', '为了磕掉的那一块，吵了整整一个钟头。']],
          ] },
          ['tove', 'Good. A kept word is not the end of anything. It only clears the table.', 'それでいい。約束を守ったからって、何かが終わるわけじゃない。机の上が片づくだけさ。', '那就好。承诺兑现了，不是什么都结束了，只是把桌子收拾干净了。'],
          ['tove', 'You\'re a knotkeeper now. Sit. Eat. There\'s…', 'これで、おまえも一人前の結び手だ。座りな。食べな。きょうは……', '从今天起你就是结匠了。坐，吃饭。锅里有……'],
          { music: null }, { sound: 'ring' }, { wait: 0.9 }, { sound: 'ring' }, { wait: 0.9 }, { sound: 'ring' }, { wait: 0.6 },
          ['iori', 'The door bell? There\'s nobody at the door.', '戸口の鈴？　……だれもいない。', '门铃响了？门口没有人啊。'],
          { sound: 'fray' }, { music: 'uneasy' },
          ['', 'On every shelf at once, the cords bristle like frightened cats.', '棚という棚で、ひもがいっせいに毛羽立った。おびえた猫みたいに。', '所有架子上的绳子，同时炸起了毛，像受惊的猫。'],
          ['tove', 'No. No, no. Not all of them.', 'まさか。ぜんぶだなんて、そんな。', '不会的。不会全都这样的。'],
          ['iori', 'Granny, those are hundreds of promises. Nobody breaks hundreds of promises in one evening!', 'ばあば、何百もある約束だよ。ひと晩で何百も破られるなんて、ありえない！', '婆婆，这里有几百个承诺。没有人会一个晚上毁掉几百个承诺！'],
          { sound: 'door' },
          ['kit', 'Iori! Iori, Old Straw\'s got off his pole! He\'s in the street!', 'イオリねえちゃん！　わらの番人が、棒からおりた！　道を歩いてる！', '伊织姐姐！稻草老头从杆子上下来了！他在街上走！'],
          ['tove', 'Take your needle. A thing that walks on a promise can be untied like one.', '針を持っていきな。約束で歩いてるものは、約束とおなじようにほどける。', '带上你的针。靠承诺走路的东西，就能像承诺一样解开。'],
          { set: 'evening' }, { goal: ['Look for Old Straw in the village', '村でわらの番人をさがす', '去村里找稻草老头'] }, { go: 'dusk', at: 300 },
        ] },
        { id: 'night', when: 'strawdone', do: [
          { goal: null }, { music: 'home' },
          ['tove', 'Sit down before you fall down. Let me see that hand.', '倒れるまえに座りな。その手、見せてごらん。', '先坐下，别倒了。手给我看看。'],
          ['iori', 'I\'m not hurt. It\'s this.', 'けがじゃないの。これを見て。', '我没受伤。你看这个。'],
          { thread: true },
          ['', 'The red cord at her wrist has begun to fray.', '手首の赤いひもが、毛羽立ちはじめていた。', '她手腕上的红绳，也起毛了。'],
          ['iori', 'But this one isn\'t broken. It never snowed. She still has time.', 'でも、これは破られてない。雪はまだ降ってないもの。まだ、間に合うはずなのに。', '可是它没有毁啊。雪一直没有下。她还来得及的。'],
          ['iori', 'And look. When I let go, it doesn\'t hang down. It pulls.', 'それに、見て。手をはなしても、垂れないの。引っぱられてる。', '还有，你看。我松开手，它不往下垂，它在往一个方向拽。'],
          ['', 'Along every wall, the frayed cords stretch the same way: north, to Mount Hush.', '壁じゅうの毛羽立ったひもが、おなじほうへ伸びていた。北へ。しずまり山へ。', '满墙起毛的绳子都朝着同一边绷过去：北边，默山。'],
          ['tove', '…I should have told you long ago.', '……もっと早く、話しておくんだった。', '……我早就该告诉你的。'],
          { ask: [['"Told me what?"', '「話すって、何を？」', '“告诉我什么？”'], ['"Is it about Mother?"', '「お母さんのこと？」', '“是妈妈的事吗？”']], then: [
            [],
            [['tove', 'It has always been about your mother.', 'いつだって、あの子のことさ。', '一直都是你妈妈的事。']],
          ] },
          ['tove', 'That I know less than I let you think. Go to Threeford. Ask for Master Ansel at the big knot-house. He taught your mother and me both.', 'あたしが、知ったふりをしてただけってことさ。三瀬の町へお行き。大きな結び屋のアンセル師匠をたずねな。おまえの母さんも、あたしも、あの人に習った。', '告诉你，我知道的没有你以为的多。去三渡口吧，找大结屋的安塞尔师父。你母亲和我都是他教的。'],
          ['iori', 'You\'re not telling me all of it.', 'まだ、ぜんぶ話してくれてない。', '你没有全说出来。'],
          ['tove', 'No. And I\'m ashamed of it. Ask me again when you come home. That I promise.', 'ああ。情けない話だよ。帰ってきたら、もう一度きいておくれ。そのときは話す。約束だ。', '没有。我也觉得丢脸。等你回来再问我一遍，到时候我说。我答应你。'],
          { give: 'thimble' }, { give: 'tea', n: 2 },
          { dark: 0.8 }, { wait: 0.5 },
          ['', 'She sleeps badly, and leaves before the mill wheel starts.', 'よく眠れないまま、水車が回りだす前に家を出た。', '她没睡好，磨坊的水车还没转，就出了门。'],
          { light: 0.8 },
          { set: 'leave' }, { goal: ['Take the cedar slope to Threeford', '杉の坂を越えて三瀬の町へ', '走杉树坡去三渡口'] },
        ] },
      ],
      things: [
        { id: 'tove', x: 1010, z: 0.25, pic: 'n-tove', tall: 250, left: true, when: '!evening', verb: 'talk', do: [
          { when: 'untied', then: [['tove', 'The door doesn\'t need watching. Come and eat.', '戸口はほっといていい。こっちで食べな。', '门不用看着，过来吃饭。']], else: [
            ['tove', 'Both hold an end. Both say it. Then it opens by itself; you only keep the thread from running off.', 'ふたりが端を持つ。ふたりが言う。あとは勝手にほどけるさ。おまえは糸が逃げないように見てりゃいい。', '两个人各拿一头，两个人都说出来，结自己就开了。你只要看着线别跑掉。'],
          ] },
        ] },
        { id: 'tove2', x: 1010, z: 0.25, pic: 'n-tove', tall: 250, left: true, when: 'leave', verb: 'talk', do: [
          ['tove', 'Master Ansel, in Threeford. And wear your scarf. Everywhere but here, it\'s winter.', '三瀬のアンセル師匠だよ。それと、えりまきをしておいき。冬じゃないのは、ここだけなんだから。', '三渡口的安塞尔师父。围巾围上，除了我们这儿，到处都是冬天。'],
        ] },
        { id: 'shelf', x: 640, z: 0, verb: 'look', do: [
          { when: 'evening', then: [['iori', 'All of them pulling north. As if somebody had called their names.', 'みんな北へ引っぱられてる。名前を呼ばれたみたいに。', '全都往北边拽，像有人在那边喊它们的名字。']], else: [
            ['iori', 'Four hundred and twelve knots. "I\'ll pay you in spring." "I\'ll teach her to swim." "I won\'t be late again."', '結び目が四百十二。「春には払う」「泳ぎを教える」「もう遅刻しない」。', '四百一十二个结。“开春就还你。”“我教她游水。”“我再也不迟到了。”'],
            ['iori', 'That last one gets tied again every year.', '最後のは、毎年結びなおしてる。', '最后这个，每年都要重新打一次。'],
          ] },
        ] },
        { id: 'ladder', x: 1365, z: 0, verb: 'look', do: [
          ['iori', 'The attic. My bed\'s up there, under the round window. You can see the north road from it.', '屋根裏。丸窓の下に、わたしの寝床がある。北の道が見えるの。', '阁楼。我的床在圆窗底下，从那里看得见北边的路。'],
          ['iori', 'I used to sit there every evening. Now I only do it sometimes.', '前は毎晩ながめてた。いまは、たまにだけ。', '以前我每天晚上都坐在那儿看。现在只是偶尔。'],
        ] },
        { id: 'stove', x: 140, z: 0, verb: 'look', when: '!stove', do: [
          ['iori', 'Granny\'s ginger tea. One cup won\'t be missed.', 'ばあばのしょうが茶。一杯くらいなら、わからない。', '婆婆的姜茶。拿一杯她不会发现的。'],
          { give: 'tea' }, { set: 'stove' },
        ] },
      ],
      ways: [{ side: 'left', to: 'village', at: 260, when: 'began' }],
    },

    // ───────── the village by day ─────────
    village: {
      name: ['Hearthlee', 'ヒダマリ村', '向阳坪'], pic: 'bg-village', width: 2160, floor: [-165, -315], music: 'home', air: 'leaves',
      things: [
        { id: 'door', x: 210, z: 0, verb: 'enter', do: [{ go: 'house', at: 130 }] },
        { id: 'kit', x: 640, z: 0.7, pic: 'n-kit', tall: 170, verb: 'talk', when: '!evening', do: [
          { when: 'kit', then: [['kit', 'I\'m not telling anyone what I promised. That\'s the point of it.', 'なにを約束したかは、ないしょ。ないしょだから、いいんだよ。', '我答应了什么，谁也不告诉。这样才算数。']], else: [
            ['kit', 'Iori! Is it true that in other places snow comes up to the windows?', 'イオリねえちゃん！　よその村は、雪が窓まで積もるってほんと？', '伊织姐姐！别的地方雪能积到窗户那么高，是真的吗？'],
            ['iori', 'That\'s what the peddler says. Higher every year.', '行商さんはそう言ってた。年々ひどくなるって。', '货郎是这么说的，一年比一年高。'],
            ['kit', 'And here, never. Papa says we\'re lucky.', 'でも、ここには降らない。とうちゃんは、ついてるって言ってる。', '我们这儿一次都没下。爸爸说我们运气好。'],
            ['iori', '…He\'s probably right.', '……きっと、そうだね。', '……大概是吧。'],
            ['kit', 'I promised Old Straw he\'d get a new hat. He\'s watched our field since before I was born, you know.', 'おれ、わらの番人に新しい帽子をやるって約束したんだ。おれが生まれる前から、畑を見ててくれてるから。', '我答应给稻草老头一顶新帽子。我还没出生他就在看我们家的田了。'],
            { set: 'kit' },
          ] },
        ] },
        { id: 'bettan', x: 900, z: 0.2, pic: 'n-bettan', tall: 240, verb: 'talk', when: '!evening', do: [
          { when: 'm-bell', then: [['fisher', 'Three rings. Ding, ding… and the last one a bit late. She was always a bit late.', '三つ鳴らすんだ。カン、カン……さいごはちょっと遅れてな。あいつは、いつもちょっと遅れるんだ。', '敲三下。叮，叮……最后一下慢半拍。她老是慢半拍。']], else: [
            { when: 'leave', then: [
              ['fisher', 'Off down the slope, are you? Then you\'ll pass the old ferry. I heard its bell last night, and there\'s been no ferry for forty years.', '坂を下りるのかい。なら、古い渡し場を通るな。ゆうべ、あそこの鐘が鳴ってた。渡し舟なんぞ、四十年も前になくなったのに。', '要走坡道下去？那你会路过老渡口。昨晚我听见那边的铃响了，可是渡船四十年前就没有了。'],
              ['iori', 'Did you know the ferryman?', '渡し守さんを、知ってるの？', '你认识那个摆渡人吗？'],
              ['fisher', 'I knew who rang for him. My Lise. Every evening, three times, just to hear him say "Any hour, miss!" She came over for the harvest dance, and I made sure she stayed.', '鐘を鳴らすほうを知ってたのさ。うちのリゼだ。毎晩三つ鳴らしてな。「何時でもどうぞ、お嬢さん」って返事が聞きたくてよ。祭りの晩にこっちへ渡ってきて、そのままわしと一緒になった。', '我认识敲铃的人。我家莉瑟。每天傍晚敲三下，就为了听他喊一声“什么时辰都行，姑娘！”。后来她过河来跳丰收舞，就再没回去，嫁给我了。'],
              ['fisher', 'She taught every child in this village to knock like that. You too. Didn\'t you ever wonder where it came from?', '村の子どもには、みんなあの叩き方を教えてた。おまえさんにもな。どこから来たのか、ふしぎに思わなかったかい。', '村里每个孩子敲门的调子都是她教的，也教过你。你就没想过那是哪儿来的？'],
              { memory: 'm-bell' },
            ], else: [
              ['fisher', 'No fish today. They\'ve all gone down to where the water\'s cold. Sensible beasts.', 'きょうは釣れん。魚はみんな、水の冷たいほうへ行っちまった。かしこいもんだ。', '今天没鱼。都游到水冷的地方去了，聪明的东西。'],
            ] },
          ] },
        ] },
        { id: 'osk', x: 1130, z: 0.1, pic: 'n-osk', tall: 260, left: true, verb: 'talk', when: '!evening', do: [
          { when: 'osk', then: [], else: [
            ['shop', 'Knotkeeper Iori! It says so on your face. New apron, too.', 'やあ、結び手のイオリさん！　顔に書いてあるよ。前かけも新しいね。', '伊织结匠！都写在你脸上了，围裙也是新的。'],
            ['shop', 'I have tea, cord, and one honest coat. The dishonest ones I sold in Threeford.', 'お茶に、ひもに、まともな外套が一着。まともじゃないのは三瀬で売ってきた。', '有茶，有绳子，还有一件老实的外套。不老实的都在三渡口卖掉了。'],
            { set: 'osk' },
          ] },
          { shop: ['tea', 'cordage', 'shawl', 'coat2', 'button'] },
        ] },
        { id: 'notice', x: 1328, z: 0, verb: 'look', do: [
          ['', '"RELEASE. Has a promise grown heavy? Bring your knot to the Office in Threeford. We cut it free of charge. Nobody will think less of you. By order of Director Corvin."', '『解約のお知らせ。約束が重くなっていませんか。三瀬の役所へ結び目をお持ちください。無料で切ってさしあげます。だれも責めません。解約司長官 コルヴィン』', '“解约告示。您的承诺是不是太重了？请把结带到三渡口的解约司，我们免费替您剪断，没有人会怪您。司长 柯文”'],
          ['iori', 'It\'s kindly written. That\'s what bothers me.', 'やさしい書き方。それが、ひっかかる。', '写得很温和。就是这一点让我不安。'],
        ] },
        { id: 'clerk', x: 1610, z: 0.6, pic: 'n-clerk', tall: 250, left: true, verb: 'talk', when: '!evening', do: [
          ['clerk', 'Good day! Eleven households have signed already. People sleep better afterwards, miss. They tell us so.', 'こんにちは！　もう十一軒、お申し込みいただきました。よく眠れるようになると、みなさんおっしゃいますよ。', '您好！已经有十一户登记了。剪了以后睡得可香了，大家都这么说。'],
          ['iori', 'And the one at the other end of the cord? Do they sleep?', 'ひもの、もう片方の人は？　その人も、眠れてますか。', '那绳子另一头的人呢？他们睡得着吗？'],
          ['clerk', 'That is… a different form.', 'それは……別の書類になりますね。', '那是……另一张表格。'],
        ] },
        { id: 'mill', x: 1850, z: 0.35, pic: 'n-hobb', tall: 262, verb: 'talk', when: '!evening', do: [
          { when: 'untied', then: [['miller', 'It was chipped when I got it. Write that down somewhere.', '借りたときから欠けてたんだ。どっかに書いといてくれ。', '借来的时候就磕掉了。你帮我记下来。']], else: [
            ['marn', 'There she is. Good. He\'s been standing on one leg for an hour.', '来た来た。この人、一時間も片足で立ってそわそわしてたのよ。', '来了来了。他坐立不安地等了一个钟头。'],
            ['miller', 'I\'m not nervous. It\'s only that a year is long, and now it\'s over, and what do I come by for on Sundays?', 'そわそわなんかしとらん。ただ、一年ってのは長くてな。これで終わりだと、日曜に寄る用事がなくなるだろうが。', '我才没有。就是一年挺长的，现在完事了，以后礼拜天我用什么借口过来？'],
            { ask: [
              ['"You could promise something new."', '「新しい約束をすればいいのに」', '“你们可以许个新的。”'],
              ['"A knot can\'t stay tied just for company."', '「さびしいからって、結んだままにはできません」', '“不能因为舍不得，就一直系着。”'],
            ], then: [
              [['marn', 'Something new! Well. He could mend my roof.', '新しい約束！　そうねえ。屋根でも直してもらおうかしら。', '新的！嗯……他可以来修我的屋顶。'], ['miller', 'That\'s at least two winters\' work, that roof.', 'あの屋根なら、冬ふたつはかかるな。', '那屋顶，少说得修两个冬天。']],
              [['miller', 'No. I suppose not. That would be cheating the cord.', 'だな。それじゃ、ひもをだますことになる。', '也是。那就是骗绳子了。'], ['marn', 'You could simply come by, you old goat. It isn\'t forbidden.', 'ふつうに寄ればいいでしょ、この頑固じじい。だれも止めてないわよ。', '你直接来不就行了，老顽固。又没人拦你。']],
            ] },
            ...RITE,
            { sound: 'untie' }, { wait: 0.5 },
            ['', 'The knot opens like a hand. For a breath, the whole cord shines.', '結び目が、手のひらみたいに開いた。ひと息のあいだ、ひもがまるごと光った。', '结像手掌一样张开了。有那么一口气的工夫，整根绳子都在发光。'],
            ['marn', 'Oh. I\'d forgotten it does that.', 'まあ。こんなふうに光るんだったわね。', '啊。我都忘了它会这样。'],
            ['iori', '(It worked. I did it, and it worked.)', '（できた。わたしにも、できた。）', '（成了。我做的，成了。）'],
            { give: 'millring' }, { coins: 20 },
            { set: 'untied' }, { goal: ['Tell Granny Tove', 'トヴェばあに報告する', '回去告诉朵婆婆'] },
          ] },
        ] },
        { id: 'marn', x: 1965, z: 0.45, pic: 'n-marn', tall: 246, left: true, when: '!evening', verb: 'talk', do: [
          { when: 'untied', then: [['marn', 'Your mother tied that knot\'s mother, you know. She had a way of making people stand up straight.', 'わたしの昔の結び目は、あなたのお母さんが結んだのよ。あの人の前だと、みんな背すじが伸びたものだわ。', '我以前的结是你母亲打的。在她面前，人人都会把腰挺直。']], else: [['marn', 'Talk to him first. He\'s been practising his line.', '先にあの人と話してあげて。せりふを練習してたから。', '先跟他说吧，他练了好久的台词。']] },
        ] },
      ],
      ways: [
        { side: 'right', to: 'slope', at: 90, when: 'leave', no: [['iori', 'The cedar slope. Not today; they\'re waiting for me.', '杉の坂。今日はだめ。待ってる人がいる。', '那边是杉树坡。今天不行，有人在等我。']] },
      ],
    },

    // ───────── the village at dusk ─────────
    dusk: {
      name: ['Hearthlee', 'ヒダマリ村', '向阳坪'], pic: 'bg-village', width: 2160, floor: [-165, -315], tint: '#1a2350a0', music: 'uneasy', air: 'threads',
      first: [{ id: 'dusk', do: [
        ['iori', 'It\'s so quiet. Everybody\'s shut their doors.', '静か……。みんな戸を閉めてる。', '好安静。大家都把门关上了。'],
      ] }],
      things: [
        { id: 'end1', x: 700, z: 0.5, foe: ['looseend'], pic: 'f-looseend', tall: 96, near: 120, do: [
          ['iori', 'A loose end. Somebody said "only a minute", and never came back for it.', 'ほどけ糸だ。だれかが「すぐ戻る」って言ったまま、忘れていったんだ。', '是个线头。有人说了句“去去就来”，就再没回来。'],
          { fight: ['looseend'] },
        ] },
        { id: 'end2', x: 1150, z: 0.5, foe: ['looseend', 'looseend'], pic: 'f-looseend', tall: 96, near: 120, do: [
          ['iori', 'Two. If I say it out loud, I\'ll do it. That\'s how it always works with me.', 'こんどは二匹。口に出して言えば、わたしはやれる。いつもそうだったから。', '两个。我只要说出口，就一定做得到。我一直都是这样的。'],
          { fight: ['looseend', 'looseend'] },
        ] },
        { id: 'straw', x: 1700, z: 0.4, foe: ['strawman'], pic: 'f-strawman', tall: 250, left: true, near: 210, do: [
          ['straw', 'Not…back…yet. I…watch.', 'まだ……もどらん。おれは……見てる。', '还……没回来。我……看着。'],
          ['iori', 'He isn\'t angry. He\'s looking for the field\'s owner. Kit\'s grandfather… He died in spring.', '怒ってるんじゃない。畑の持ち主をさがしてるんだ。キットのおじいさん……春に、亡くなったのに。', '他不是在生气，他在找田的主人。那是小吉的爷爷……春天已经过世了。'],
          ['iori', 'You kept it, Old Straw. You kept it better than anyone. Let me help you put it down.', 'あなたは守ったよ。だれよりもちゃんと守った。だから、もうおろしていいの。手伝うから。', '你做到了，稻草老头，比谁都做得好。现在让我帮你把它放下吧。'],
          { fight: ['strawman'] },
          ['', 'The straw settles. In the hollow of his chest lies a seed-bag, tied with a farmer\'s knot, thirty years old.', 'わらが、そっとくずれた。胸のくぼみに、種袋がひとつ。三十年前の、農夫の結び目がついていた。', '稻草轻轻塌了下来。胸口的窝里有一个种子袋，打着农夫的结，已经三十年了。'],
          { set: 'strawfell' }, { walk: 'kit2', to: 1560 },
          ['kit', 'Is he… is he dead?', 'しんじゃったの……？', '他……他死了吗？'],
          ['iori', 'No. He\'s finished work. Bring the hat tomorrow and put it on the pole for him. You promised.', 'ううん。仕事がおわったの。あした、帽子を持ってきて、棒にかけてあげて。約束したでしょう。', '没有，他下班了。明天把帽子拿来，给他挂在杆子上。你答应过的。'],
          ['kit', '…I will.', '……うん。', '……嗯。'],
          { give: 'tassel' }, { set: 'strawdone' }, { goal: ['Go home to Granny Tove', 'トヴェばあのところへ帰る', '回朵婆婆那里'] },
        ] },
        { id: 'kit2', x: 1420, z: 0.8, pic: 'n-kit', tall: 170, when: 'strawfell', verb: 'talk', do: [['kit', 'A big hat. The biggest.', '大きい帽子にする。いちばん大きいやつ。', '要一顶大的。最大的那种。']] },
        { id: 'door', x: 210, z: 0, verb: 'enter', do: [
          { when: 'strawdone', then: [{ go: 'house', at: 200 }], else: [['iori', 'Not yet. He\'s still out there.', 'まだだめ。あの人が、まだ外にいる。', '还不行，他还在外面。']] },
        ] },
      ],
      ways: [],
    },

    // ───────── the cedar slope ─────────
    slope: {
      name: ['The Cedar Slope', '杉の坂', '杉树坡'], pic: 'bg-slope', width: 2160, floor: [-160, -315], music: 'road', air: 'mist',
      first: [{ id: 'slope', do: [
        ['iori', 'So this is as far as I\'ve ever been. That stone there. Mother said, "Up to the stone, no further."', 'わたしが来たことがあるのは、ここまで。あの石のところ。お母さんが「石のとこまでね」って。', '我最远只到过这里，那块石头边上。妈妈说过，“到石头为止，别再往前。”'],
        ['iori', '…I was seven. I think I may pass the stone now.', '……七つのときの話だけど。もう、越えてもいいよね。', '……那时候我七岁。现在应该可以过去了吧。'],
      ] }],
      things: [
        { id: 'stone', x: 330, z: 0, verb: 'look', do: [
          ['', 'A boundary stone. On this side moss; on the other, one hand further, old hard snow.', '境の石。こちら側には苔。手のひらひとつ向こうには、古い、かたい雪。', '一块界石。这一边长着青苔；再过去一个巴掌宽，就是又老又硬的雪。'],
          ['iori', 'It stops here. As if somebody had drawn a line.', 'ここで止まってる。だれかが線を引いたみたいに。', '到这儿就停了，像有人画了一条线。'],
          { set: 'stone' },
        ] },
        { id: 'pair', x: 760, z: 0.5, foe: ['lantern'], pic: 'f-lantern', tall: 150, near: 130, do: [
          { fight: ['lantern'] },
        ] },
        { id: 'chest', x: 1010, z: 0, verb: 'look', when: '!chest1', do: [
          ['', 'A travel box, neatly tied shut and left behind. The knot says: "For whoever is cold."', '旅の荷箱。きちんと結んで置いてある。結び目には「寒い人へ」とあった。', '一只旅行箱，扎得整整齐齐放在路边。结上写着：“给觉得冷的人。”'],
          { give: 'coat2' }, { set: 'chest1' },
        ] },
        { id: 'post', x: 1330, z: 0.25, foe: ['signpost'], pic: 'f-signpost', tall: 240, near: 110, do: [
          ['iori', 'The arm points into the ravine. How long have you been sending people wrong?', '腕が谷底をさしてる。いつから、みんなを迷わせてるの。', '它的指头指着山沟。你把人指错路，指了多久了？'],
          { fight: ['signpost'] }, { give: 'cordage' },
        ] },
        { id: 'three', x: 1720, z: 0.7, foe: ['lantern', 'lantern'], pic: 'f-lantern', tall: 150, near: 120, do: [
          { fight: ['lantern', 'lantern'] }, { give: 'soup' },
        ] },
      ],
      ways: [
        { side: 'left', to: 'village', at: 2070 },
        { side: 'right', to: 'ferry', at: 90 },
      ],
    },

    // ───────── the broken bridge ─────────
    ferry: {
      name: ['The Old Ferry', '古い渡し場', '老渡口'], pic: 'bg-ferry', width: 2160, floor: [-175, -315], music: 'road', air: 'mist',
      first: [{ id: 'ferry', do: [
        ['', 'The road ends in a bridge, and the bridge ends in the air.', '道は橋で終わり、橋は宙で終わっていた。', '路走到头是一座桥，桥走到头是半空。'],
      ] }],
      things: [
        { id: 'fire', x: 660, z: 0.2, pic: 'h-doran', tall: 300, when: '!doran', near: 190, verb: 'talk', do: [
          ['doran', 'Bridge is out.', '橋は落ちてる。', '桥断了。'],
          ['iori', 'I can see that. When will it be mended?', '見ればわかります。いつ直るんですか。', '看得出来。什么时候修好？'],
          ['doran', 'It was mended yesterday. And the day before. Every night the boards let go again.', 'きのう直した。おとといも直した。夜になると、板がまた離れる。', '昨天修好的，前天也修好过。一到晚上，板子又松开。'],
          ['iori', 'You did that? Alone?', 'あなたが？　ひとりで？', '你修的？一个人？'],
          ['doran', 'Somebody left tools here. I was cold. Hammering is warm.', '道具が落ちてた。寒かった。槌をふるとあったまる。', '有人把工具落在这儿。我冷。抡锤子暖和。'],
          ['iori', '(He\'s lying, and badly. The tools have his hands worn into them.)', '（うそだ。それも、へたなうそ。道具の柄に、この人の手の形がついてる。）', '（他在撒谎，还撒得很差。工具柄上磨出来的是他自己的手印。）'],
          { ask: [['"Will you help me across?"', '「渡るのを、手伝ってくれませんか」', '“你能帮我过去吗？”'], ['"Then I\'ll go alone."', '「じゃあ、ひとりで行きます」', '“那我自己过去。”']], then: [
            [],
            [['doran', 'You\'ll fall in. Third board.', '落ちるぞ。三枚めで。', '你会掉下去的，就在第三块板。'], ['iori', 'Then tell me which boards are good.', 'じゃあ、どの板が大丈夫か、教えてください。', '那你告诉我哪几块板是好的。']],
          ] },
          ['doran', 'I don\'t promise things.', '約束はしない。', '我不答应别人任何事。'],
          ['iori', 'I asked for help. I didn\'t ask for a promise.', '手伝ってと言っただけです。約束してとは言ってません。', '我是请你帮忙，没有叫你答应。'],
          ['doran', '…Hm.', '……ふん。', '……嗯。'],
          { sound: 'fray' },
          ['doran', 'Behind you. Duck.', 'うしろだ。かがめ。', '你后面。低头。'],
          { join: 'doran' }, { set: 'doran' },
          { fight: ['looseend', 'signpost'] },
          ['iori', 'You put out your hand before I\'d even slipped.', 'わたしがすべる前に、もう手を出してくれてた。', '我还没滑倒，你的手就已经伸过来了。'],
          ['doran', 'Bad habit.', '悪い癖だ。', '坏习惯。'],
          { goal: ['Cross the old ferry', '渡し場を越える', '从老渡口过河'] },
        ] },
        { id: 'tools', x: 330, z: 0, verb: 'look', when: 'doran & !tools', do: [
          ['iori', 'There\'s a lunch box in the tool crate. Two cups.', '道具箱に、弁当箱が。湯のみがふたつ。', '工具箱里有个饭盒，两只杯子。'],
          ['doran', 'Take one. I never know why I pack two.', 'ひとつ持ってけ。なんで二つ入れるのか、自分でもわからん。', '拿一只吧。我也不知道自己为什么总装两只。'],
          { give: 'tea', n: 2 }, { set: 'tools' },
        ] },
        { id: 'bell', x: 1560, z: 0.3, foe: ['ferrybell'], pic: 'f-ferrybell', tall: 330, left: true, near: 330, when: 'doran', wall: true, do: [
          { music: null }, { sound: 'ring' }, { wait: 0.8 }, { sound: 'ring' }, { wait: 0.8 }, { sound: 'ring' }, { wait: 0.5 },
          ['bell', 'WHO RINGS? I COME. ANY HOUR. I COME.', '鳴ラシタノハ、ダレダ。迎エニ、イク。何時デモ。迎エニ、イク。', '谁……敲的铃？我来接。什么时辰……都来接。'],
          ['doran', 'So that\'s what pulls the boards out. It thinks they\'re in the way of the boat.', '板をはがしてたのは、こいつか。舟のじゃまだと思ってるんだな。', '原来板子是它拆的。它以为桥挡了船的路。'],
          { when: 'm-bell', then: [['iori', '(Bettan\'s Lise. "Any hour, miss." It\'s still waiting for her to ring.)', '（ベタンさんの、リゼさんだ。「何時でもどうぞ」。まだ、鳴らしてくれるのを待ってるんだ。）', '（是贝坦老爹的莉瑟。“什么时辰都行，姑娘。”它还在等她敲铃。）']], else: [['iori', '(It\'s waiting for someone. If only I knew for whom.)', '（だれかを待ってるんだ。だれなのか、わかればいいのに。）', '（它在等一个人。要是我知道是谁就好了。）']] },
          { fight: ['ferrybell'], music: 'boss', calm: 'bellcalm' },
          { when: 'bellcalm', then: [
            ['', 'The bell hangs still. Then, by itself, very softly: ding, ding… and one a little late.', '鐘は静かになった。それから、ひとりでに、とても小さく。カン、カン……さいごのひとつは、ちょっと遅れて。', '铃安静下来。然后它自己轻轻响了：叮，叮……最后一下慢了半拍。'],
            { give: 'bellrope' },
          ], else: [
            ['', 'The bell sinks onto its side. The river is only a river again.', '鐘が横たわった。川は、ただの川にもどった。', '铃侧着躺了下来。河又只是一条河了。'],
          ] },
          { music: 'road' },
          ['doran', 'The boards will stay now.', 'これで、板はもう外れない。', '这下板子不会再掉了。'],
          ['iori', 'Doran. That thread on my wrist. You keep looking at it.', 'ドランさん。わたしの手首のひも、さっきから見てますね。', '多朗，你一直在看我手腕上的绳子。'],
          ['doran', 'I had one end of a cord like that once. I let go.', '昔、そういうひもの片方を持ってた。放した。', '以前我也拿过这样一根绳子的一头。我放手了。'],
          ['iori', '…', '……', '……'],
          ['doran', 'I\'m going to Threeford anyway. For nails. Don\'t read anything into it, and don\'t make me say yes.', 'どのみち三瀬へ行く。釘を買いに。深い意味はない。「はい」と言わせようとするな。', '我反正要去三渡口买钉子。别想多了，也别让我说“我答应”。'],
          ['iori', 'I wouldn\'t dream of it.', 'めっそうもない。', '我可不敢。'],
          { set: 'belldone' }, { goal: ['Go on to Threeford', '三瀬の町へ', '继续往三渡口走'] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'slope', at: 2070 },
        { side: 'right', to: 'threeford', at: 100, when: 'belldone', no: [['iori', 'Not without the bell\'s leave.', '鐘が通してくれない。', '那口铃不让我们过去。']] },
      ],
    },
  },
};

// ═════════ chapter 2 ═════════

const chapter2: Chapter = {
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
        { id: 'queue', x: 330, z: 0.15, pic: 'n-queue', tall: 256, verb: 'talk', when: '!loft', do: [
          ['queue', 'Back of the queue is over there. Oh, you\'re not here to be cut? What a pity. You look heavy.', '列の最後はあっちだよ。え、切りに来たんじゃないの？　もったいない。重たそうな顔してるのに。', '队尾在那边。哦，你不是来剪结的？可惜了，你看上去挺沉的。'],
          ['iori', 'What did you promise?', '何を約束したんですか。', '你答应过什么？'],
          ['queue', 'To visit my brother. Every spring I don\'t. Every spring it pinches. In ten minutes it won\'t pinch any more!', '兄に会いに行くって。毎年春になると、行かない。毎年春になると、ちくっとする。あと十分で、もうちくっとしないんだ！', '去看我哥哥。每年春天我都没去，每年春天心里都揪一下。再过十分钟，就再也不揪了！'],
          ['doran', 'Could also visit the brother.', '兄貴に会いに行く手もある。', '也可以去看看哥哥。'],
          ['queue', '…Ha! You\'re funny.', '……ははっ、おもしろい人だ。', '……哈！你真会说笑。'],
        ] },
        { id: 'baker', x: 540, z: 0.1, pic: 'n-baker', tall: 250, verb: 'talk', when: '!loft', do: [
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
        { id: 'couple', x: 790, z: 0.25, pic: 'n-couple', tall: 262, verb: 'talk', when: '!loft', do: [
          ['wim', 'After you, please.', 'どうぞ、お先に。', '您先请。'],
          ['ansa', 'No, no, after you. Have we met?', 'いえいえ、そちらこそ。どこかでお会いしました？', '不不，您先。我们见过吗？'],
          ['wim', 'I don\'t believe so. But you have flour on your collar, may I? …Excuse me. I don\'t know what came over me.', 'いや、ないと思います。あ、えりに粉が。失礼……すみません、つい手が。', '应该没有。您领子上沾了面粉，我来……对不起，我也不知道怎么就伸手了。'],
          ['ansa', 'How kind. Do you live near here?', 'ご親切に。お近くにお住まいですか。', '您真好心。您住在附近吗？'],
          ['wim', 'In the blue house. With… somebody.', 'あの青い家です。だれかと……いっしょに。', '住那栋蓝房子。和……一个什么人。'],
          ['ansa', 'What a coincidence.', 'まあ、偶然ですね。', '真巧啊。'],
          ['iori', '(They\'re both wearing the same mended gloves.)', '（ふたりとも、おなじ繕いかたの手袋をしてる。）', '（两个人戴着同样针脚补过的手套。）'],
        ] },
        { id: 'ansel', x: 1056, z: 0, verb: 'enter', when: '!loft', do: [{ go: 'ansel', at: 160 }] },
        { id: 'osk2', x: 1400, z: 0.15, pic: 'n-osk', tall: 260, left: true, verb: 'talk', do: [
          { when: 'osk2', then: [], else: [
            ['shop', 'We meet again! One road, two feet, that\'s how it goes.', 'また会ったね！　道は一本、足は二本。そういうもんさ。', '又见面了！路只有一条，脚有两只，就是这么回事。'],
            ['shop', 'They wanted to cut me too. I said, madam, if I had no debts, who would come looking for me?', 'おれも切られるところだった。言ってやったよ。奥さん、借りがなくなったら、だれがおれをさがしてくれるんだい、って。', '他们也想给我剪。我说，太太，我要是谁也不欠，还有谁会来找我呢？'],
            { set: 'osk2' },
          ] },
          { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle2', 'mallet2', 'spool2', 'coat2', 'button'] },
        ] },
        { id: 'ada', x: 1590, z: 0.05, pic: 'n-sister', tall: 236, verb: 'talk', when: 'arrived2', do: [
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
        { id: 'ide', x: 1765, z: 0.05, pic: 'n-sister', tall: 236, left: true, verb: 'talk', when: 'arrived2', do: [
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
        { id: 'baker2', x: 540, z: 0.1, pic: 'n-baker', tall: 250, verb: 'talk', when: 'dawn2', do: [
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
        { id: 'couple2', x: 790, z: 0.25, pic: 'n-couple', tall: 262, verb: 'talk', when: 'dawn2', do: [
          ['ansa', 'We\'ve decided to start again from the beginning. He\'s asked me to dance on Saturday.', 'わたしたち、最初からやりなおすことにしたの。土曜日に踊りませんかって、誘ってくれたのよ。', '我们决定从头开始。他约我星期六去跳舞。'],
          ['wim', 'She said she\'d think about it. I haven\'t been so nervous for… I don\'t know how long.', '考えとくって言われました。こんなに緊張するの、何年ぶりだろう。いや、わからないんですけど。', '她说要考虑一下。我好久没这么紧张了……到底多久，我也不知道。'],
          ['piri', '…Is that sad or sweet? I can\'t tell. I hate it when I can\'t tell.', '……これ、悲しいの？　いい話なの？　わかんない。わかんないの、いちばんいや。', '……这算难过还是算甜？我分不出来。我最讨厌分不出来了。'],
        ] },
        { id: 'ansel2', x: 1056, z: 0, verb: 'enter', when: 'dawn2', do: [{ go: 'ansel', at: 160 }] },
      ],
      ways: [
        { side: 'left', to: 'ferry', at: 2050 },
        { side: 'right', to: 'flat', at: 110, when: 'dawn2', no: [['iori', 'The north gate. Not before I\'ve found out about Mother.', '北の門。お母さんのことがわかるまでは、行けない。', '北门。没打听到妈妈的事以前，我不走。']] },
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
        { id: 'chair', x: 1195, z: 0, verb: 'look', do: [
          { when: 'chair', then: [['iori', 'Two hooks, side by side. T, and S.', '並んだふたつの掛け金。Tと、S。', '两个并排的挂钩，一个 T，一个 S。']], else: [
            ['iori', 'Two small hooks by the window, T and S. This is where they hung their aprons.', '窓ぎわに小さな掛け金がふたつ。TとS。ここに前かけを掛けてたんだ。', '窗边有两个小挂钩，一个 T，一个 S。她们以前就把围裙挂在这儿。'],
            ['iori', 'And a third one. C. …Granny never said there were three of them.', 'もうひとつある。C。……三人いたなんて、ばあばは言わなかった。', '还有第三个，C。……婆婆从来没说过她们是三个人。'],
            { set: 'chair' }, { give: 'cordage', n: 2 },
          ] },
        ] },
      ],
      ways: [{ side: 'left', to: 'threeford', at: 1056 }],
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
        { id: 'hoist', x: 1060, z: 0, verb: 'enter', when: 'piri', do: [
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
        { id: 'basket', x: 1010, z: 0, verb: 'look', do: [
          { when: 'bakerthread', then: [['iori', 'They\'re still warm. As if somebody had only just let go.', 'まだ、あたたかい。たったいま、だれかが手をはなしたみたいに。', '它们还是温的，好像有人刚刚才松手。']], else: [
            ['iori', 'Baskets full of cut cords. This one smells of yeast… Hedda. The baker.', '切られたひもが、かごいっぱいに。これ、イーストのにおい……パン屋のヘッダさんのだ。', '一筐一筐剪断的绳子。这根有股酵母味……是海妲，那个面包师。'],
            ['iori', 'I\'ll bring it back to her. She doesn\'t have to take it. But she ought to be asked.', '持っていってあげよう。受けとらなくてもいい。でも、聞くくらいはしなきゃ。', '我给她带回去。她不要也没关系，可总得有人问她一声。'],
            { set: 'bakerthread' }, { sound: 'got' },
          ] },
        ] },
        { id: 'stand', x: 1200, z: 0.3, foe: ['coatstand', 'snippet', 'snippet'], pic: 'f-coatstand', tall: 262, near: 130, wall: true, do: [
          ['doran', 'That coat stand was over there before.', 'あの外套掛け、さっきは向こうにあったぞ。', '那个衣帽架，刚才还在那边。'],
          ['piri', 'Somebody said, "I\'ll just hang this here, I\'m not staying." I know people like that. I AM people like that.', 'だれかが言ったんだよ。「ちょっと掛けとくだけ、すぐ帰るから」って。そういう人、いるよね。っていうか、あたしだ。', '肯定有人说过：“我挂一下就走。”我认识这种人。我就是这种人。'],
          { fight: ['coatstand', 'snippet', 'snippet'] },
        ] },
        { id: 'glove', x: 905, z: 0, verb: 'look', do: [
          { when: 'm-shears', then: [['iori', '"Rest it on Sundays." I don\'t think anybody ever did.', '「日曜日は休ませること」。たぶん、だれも守らなかったんだ。', '“星期天让它歇一歇。”恐怕从来没有人照做过。']], else: [
            ['iori', 'A leather glove, very old, nailed to the wall. There\'s a note in the thumb.', '壁に、とても古い革の手袋が打ちつけてある。親指のところに、紙が。', '墙上钉着一只很旧的皮手套，拇指里塞着一张纸条。'],
            ['', '"To whoever has the great shears after me. They have promised: never a finger. They keep it better than any person. Rest them on Sundays. Ines, cutler."', '『この大ばさみを引き継ぐ方へ。これは約束しました。指だけは、けっして切らない、と。人よりよく守ります。日曜日は休ませてやってください。刃物師イネス』', '“致接手这把大剪的人：它答应过，绝不剪到手。它比任何人都守信用。星期天请让它歇一歇。刀匠 伊内丝”'],
            { memory: 'm-shears' },
          ] },
        ] },
        { id: 'wheel', x: 1560, z: 0, verb: 'look', do: [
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
          ['iori', 'Autumn, ten years ago… Here. "Saya, of Hearthlee. To Mount Hush. In place of a child."', '十年まえの、秋……あった。「ヒダマリ村のサヤ。しずまり山へ。ひとりの子どもの、かわりに」', '十年前，秋天……有了。“向阳坪，纱夜。往默山。替一个孩子。”'],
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
      ways: [{ side: 'left', to: 'loft', at: 1060 }],
    },
  },
};

// ═════════ chapter 3 ═════════

const chapter3: Chapter = {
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
        { id: 'stones', x: 660, z: 0.5, foe: ['milestone', 'kite'], pic: 'f-milestone', tall: 130, near: 130, do: [
          ['doran', 'That milestone\'s been walking beside us for a while.', 'あの一里塚、さっきからついてくるな。', '那块里程碑跟着我们走了好一阵了。'],
          ['iori', '"We\'re nearly there." How often do people say that to children?', '「もうすぐ着くよ」。大人は子どもに、何回そう言うんだろう。', '“快到了。”大人对孩子说过多少遍啊。'],
          { fight: ['milestone', 'kite'] },
        ] },
        { id: 'marit', x: 920, z: 0.35, pic: 'n-marit', tall: 250, verb: 'talk', do: [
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
        { id: 'kites', x: 1200, z: 0.6, foe: ['kite', 'kite', 'milestone'], pic: 'f-kite', tall: 170, near: 130, do: [
          ['piri', 'Kites. In this wind. Who\'s holding the strings?', '凧だ。この風に。糸、だれが持ってるの？', '风筝。这么大的风。是谁牵着线？'],
          ['iori', 'Nobody. "We\'ll fly it when it gets warmer."', 'だれも。「あたたかくなったら、あげようね」。', '没有人。“等天暖和了，我们去放。”'],
          { fight: ['kite', 'kite', 'milestone'] },
        ] },
        { id: 'box', x: 440, z: 0, verb: 'look', do: [
          { when: 'box', then: [['iori', 'It says: "Next collection: soon."', '「次の取り集め：まもなく」と書いてある。', '上面写着：“下次开箱：不久。”']], else: [
            ['iori', 'A letter box, out here. Somebody has cleared the snow off it this morning.', 'こんなところに、郵便箱。けさ、だれかが雪をはらってある。', '这种地方有个信箱，今天早上有人把上面的雪扫掉了。'],
            ['doran', 'No footprints.', '足あとがない。', '没有脚印。'],
            { coins: 25 }, { set: 'box' },
          ] },
        ] },
        { id: 'station', x: 1485, z: 0, verb: 'enter', do: [{ go: 'station', at: 150 }] },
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
        { id: 'late', x: 890, z: 0, verb: 'look', when: 'pell', do: [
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
        { id: 'counter', x: 1150, z: 0, verb: 'look', do: [
          { when: 'pell', then: [['pell', 'Parcels nobody fetched. After ten years they belong to the station. I\'ll make you a fair price, I have to write it down, you see.', '引きとり手のないお荷物でございます。十年で、宿のものになります。お安くいたしますよ。帳面につけねばなりませんので、ただとはまいりませんが。', '没有人来领的包裹，过了十年就归邮站了。我给您算便宜点，得记账，所以不能白送。'],
            { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle3', 'mallet3', 'spool2', 'stamp2', 'coat2', 'coat3', 'button'] }],
          else: [['iori', 'Parcels, all in rows. "Not fetched."', '荷物が、きちんと並んでる。「引きとりなし」。', '一排排的包裹，都写着“无人领取”。']] },
        ] },
      ],
      ways: [{ side: 'left', to: 'flat', at: 1485 }],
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
        { side: 'right', to: 'sevenlocks', at: 110, when: 'wallclear', no: [['doran', 'Not at night. Sit down.', '夜はだめだ。すわってろ。', '夜里不能走，坐下。']] },
      ],
    },
  },
};

// ═════════ chapter 4 ═════════

const chapter4: Chapter = {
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

// ═════════ chapter 5 ═════════
// Flags other chapters may ask for: doranWord, piriWord, bakerletter and bridgename (the side stories), bridgecalm, oathcalm.

const chapter5: Chapter = {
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

// ═════════ chapter 6 ═════════
// This is the part to be quiet in: few words, long waits, nothing explained that can be seen.
// Two steps are played by files of their own: { hold: true } by hold.ts, { newword: true } by newword.ts.

/** The third thread found in the ice completes the memory. */
const THREADS: Step = { when: 'ice1 & ice2 & ice3 & !m-rope', then: [{ memory: 'm-rope' }] };

const chapter6: Chapter = {
  start: 'stairs', at: 120,
  memories: {
    'm-rope': [['Three Threads', '三本の糸', '三根线'], ['"I get up at three." "I\'ll never forgive you." "I\'ll mend your gloves." No two threads in the great rope are the same, and every one of them belongs to somebody.', '「三時に起きるよ」。「ぜったい許さない」。「手袋、つくろっておくね」。大綱の糸は、一本一本ちがう。どの糸にも、持ち主がいる。', '“我三点起床。”“我永远不原谅你。”“手套我给你补好。”那根巨绳里没有两根线是一样的，每一根都有主人。']],
  },
  places: {
    // ───────── the snow stairs ─────────
    stairs: {
      name: ['The Snow Stairs', '雪の階段', '雪阶'], pic: 'bg-stairs', width: 2160, floor: [-165, -315], music: 'mountain', air: 'snow',
      first: [{ id: 'stairs', do: [
        { dark: 0 }, { chapter: 6 }, { light: 1.6 }, { wait: 0.8 },
        ['', 'Steps. Somebody has gone up them this morning, dragging something heavy.', '石段だった。けさ、だれかが重いものを引きずって、のぼっていった跡がある。', '是石阶。今天早上有人拖着很重的东西上去过。'],
        ['piri', 'How many are there?', '何段あるの？', '有多少级啊？'],
        ['doran', 'All of them.', 'ぜんぶだ。', '要走的，全都是。'],
        { goal: ['Go up', 'のぼる', '上山'] },
      ] }],
      things: [
        { id: 'gate6', x: 250, z: 0, verb: 'look', do: [
          { when: 'gate6', then: [['iori', '(Up. Down. Up. Down. And then her.)', '（のぼり。くだり。のぼり。くだり。それから、お母さん。）', '（上山，下山，上山，下山。然后是妈妈。）']], else: [
            ['iori', 'Notches in the gate. One on the left, one on the right. Always in pairs.', '門に、刻み目がある。左にひとつ、右にひとつ。いつも、ふたつひと組。', '门上有刻痕。左边一道，右边一道，总是成对的。'],
            ['doran', 'Left is up. Right is down.', '左が、のぼり。右が、くだりだ。', '左边是上山，右边是下山。'],
            ['iori', 'So they all came home again.', 'じゃあ、みんな、ちゃんと帰ってきたんだ。', '那他们全都回家了。'],
            ['pell', 'The last pair is worn almost smooth. After that, nothing, for a very long time. And here…', 'いちばん新しい組も、もう、すりへっております。そのあとは、長いこと、何も。それから、ここに……', '最后一对已经快磨平了。后来很久很久什么都没有。然后是这儿……'],
            ['', 'One small neat notch, on the left.', '左に、小さくてきれいな刻み目が、ひとつだけ。', '左边有一道，小小的，很整齐，只有这一道。'],
            { set: 'gate6' },
          ] },
        ] },
        { id: 'sledge6', x: 610, z: 0.5, foe: ['sledge', 'sledge'], pic: 'f-sledge', tall: 130, near: 130, do: [
          ['iori', '"One more ride, and then we\'ll go in."', '「あと一回すべったら、帰ろうね」', '“再滑一次，滑完就回家。”'],
          ['piri', 'That\'s never been true. Not once. Not anywhere.', 'それ、本当だったためし、ないよね。世界じゅうで、一回も。', '这话从来没有算过数，全天下都没有。'],
          { fight: ['sledge', 'sledge'] },
        ] },
        { id: 'bottle6', x: 930, z: 0.1, verb: 'look', when: '!bottle6', do: [
          ['', 'On the edge of a step stands a small brown bottle, set down very carefully.', '石段のはしに、茶色い小びんがひとつ。とても、ていねいに置いてある。', '石阶边上放着一个棕色小瓶子，放得非常小心。'],
          ['iori', '"One spoonful, at night." It\'s full.', '「夜に、ひとさじ」。……いっぱいのままだ。', '“晚上一勺。”……还是满的。'],
          ['doran', 'He\'s been carrying that a good while.', 'ずいぶん長いこと、持ち歩いてたんだな。', '他带在身上很多年了。'],
          ['', 'She puts it in her apron.', 'イオリは、それを前かけに入れた。', '她把瓶子放进了围裙里。'],
          { set: 'bottle6' },
        ] },
        { id: 'shovel6', x: 1260, z: 0.5, foe: ['sledge', 'shovel', 'sledge'], pic: 'f-shovel', tall: 220, left: true, near: 130, do: [
          ['iori', '"I\'ll have it cleared before you\'re up."', '「起きるまえに、雪かきしておくよ」', '“你起床以前，我就把雪扫好。”'],
          ['pell', 'It is doing its best. There is simply rather a lot.', 'いっしょうけんめいなのです。ただ、雪が、いささか多うございまして。', '它已经尽力了，只是雪实在多了点。'],
          { fight: ['sledge', 'shovel', 'sledge'] },
          ['', 'Behind it, three steps have been swept clean.', 'うしろの三段だけ、きれいに雪がはらわれていた。', '它身后有三级石阶，扫得干干净净。'],
        ] },
        { id: 'rest6', x: 1660, z: 0, verb: 'look', when: '!rest6', do: [
          ['piri', 'I\'m not cold.', '寒くないよ。', '我不冷。'],
          ['pell', 'Miss Piri. If I may be so bold. I am, after all, a coat.', 'ピリさま。さしでがましいようですが。わたくし、これでも、外套でございます。', '琵莉小姐，恕我冒昧。我毕竟是一件大衣。'],
          { wait: 1.2 },
          ['', 'For a hundred steps, Pell has somebody in him.', '百段のあいだ、ペルの中には、人がいた。', '有一百级石阶的路，佩尔里面是有人的。'],
          ['piri', '…It smells of letters in here.', '……中、手紙のにおいがする。', '……里面有股信的味道。'],
          ['pell', 'Forty years. Thank you.', '四十年ぶりで、ございます。……ありがとう存じます。', '四十年了。谢谢您。'],
          { give: 'soup', n: 2 }, { set: 'rest6' },
        ] },
      ],
      ways: [{ side: 'right', to: 'corridor', at: 110 }],
    },

    // ───────── the ice corridor ─────────
    corridor: {
      name: ['The Ice Corridor', '氷の回廊', '冰廊'], pic: 'bg-corridor', width: 2160, floor: [-165, -315], music: 'mountain', air: 'threads',
      first: [{ id: 'corridor', do: [
        { wait: 0.8 },
        ['', 'Whatever has come undone in ten years has blown up here, and frozen.', '十年のあいだにほどけたものが、ぜんぶ、ここまで飛んできて、凍っていた。', '十年里散掉的东西，全都被风吹到这里，冻住了。'],
        ['pell', 'We should perhaps speak softly.', '声は、小さめにいたしましょうか。', '我们说话，也许该轻一点。'],
        { goal: ['Go through the ice', '氷の中をぬける', '穿过冰廊'] },
      ] }],
      things: [
        { id: 'ice1', x: 300, z: 0, verb: 'look', do: [
          { when: 'ice1', then: [['iori', '(Bread.)', '（パンだ。）', '（是面包。）']], else: [
            ['', 'A loose thread lies on the ice, torn out of the rope. It smells of yeast.', '綱からちぎれた糸が、氷の上に落ちている。イーストのにおいがした。', '冰上有一根从大绳里扯下来的线，闻着有股酵母味。'],
            ['iori', '"I get up at three."', '「三時に起きるよ」', '“我三点起床。”'],
            { sound: 'thread' }, { set: 'ice1' }, THREADS,
          ] },
        ] },
        { id: 'strand6', x: 560, z: 0.5, foe: ['strand', 'strand'], pic: 'f-strand', tall: 110, near: 120, do: [
          ['iori', 'I can\'t make out what it wants. It\'s hundreds, all talking at once.', '何を言ってるのか、わからない。何百も、いっぺんにしゃべってる。', '听不清它要什么。有几百个，全在同时说话。'],
          { fight: ['strand', 'strand'] },
        ] },
        { id: 'bench6', x: 800, z: 0, verb: 'look', do: [
          { when: '!bench6', then: [
            ['pell', 'I took a few of the parcels along. I have written everything down.', 'お荷物を、すこし持ってまいりました。すべて、帳面につけてございます。', '我顺便带了几个包裹出来，都记在账上了。'],
            { set: 'bench6' },
          ] },
          { shop: ['tea', 'soup', 'salts', 'cordage', 'shawl', 'needle3', 'mallet3', 'spool2', 'stamp2', 'coat3', 'button'] },
        ] },
        { id: 'ice2', x: 1030, z: 0, verb: 'look', do: [
          { when: 'ice2', then: [['doran', 'Still at it.', 'まだ、やってる。', '还没吵完。']], else: [
            ['', 'Two threads, so tangled that nobody will ever get them apart.', '二本の糸が、もう二度と離れないくらい、からまりあっている。', '两根线缠在一起，谁也别想再分开它们。'],
            ['iori', '"I\'ll never forgive you."', '「ぜったい許さない」', '“我永远不原谅你。”'],
            { sound: 'thread' }, { set: 'ice2' }, THREADS,
          ] },
        ] },
        { id: 'strands6', x: 1240, z: 0.5, foe: ['strand', 'strand', 'strand'], pic: 'f-strand', tall: 110, left: true, near: 120, do: [
          ['doran', 'More of them.', 'また来たぞ。', '又来了。'],
          { fight: ['strand', 'strand', 'strand'] },
        ] },
        { id: 'ice3', x: 1430, z: 0, verb: 'look', do: [
          { when: 'ice3', then: [['piri', 'Bet you they were lovely gloves.', 'ぜったい、いい手袋だったよ。', '那双手套一定很好看。']], else: [
            ['', 'A grey thread, darned into itself again and again.', '灰色の糸。なんども、なんども、つくろってある。', '一根灰色的线，补了又补。'],
            ['iori', '"I\'ll mend your gloves."', '「手袋、つくろっておくね」', '“手套我给你补好。”'],
            { sound: 'thread' }, { set: 'ice3' }, THREADS,
          ] },
        ] },
        { id: 'boss6', x: 1800, z: 0.35, foe: ['strand', 'greatrope', 'strand'], pic: 'f-greatrope', tall: 350, left: true, near: 330, wall: true, do: [
          { music: null }, { wait: 1 },
          ['corvin', 'Please stay where you are.', 'そこで、止まってください。', '请站在那儿，别过来。'],
          ['iori', 'Let go of it!', '綱を、はなして！', '你放手啊！'],
          ['corvin', 'I did. An hour ago.', 'はなしました。一時間まえに。', '我放了。一个钟头以前。'],
          { wait: 1 },
          ['piri', 'It belongs to nobody. So it holds on to anybody.', 'だれのものでもない綱だからさ。だれでもいいから、つかまえるんだよ。', '它谁的也不是，所以逮着谁就抓着谁。'],
          { fight: ['strand', 'greatrope', 'strand'], music: 'rope', calm: 'ropecalm' },
          { wait: 0.8 },
          { when: 'ropecalm', then: [['', 'Ten thousand threads remember whose they are. The rope opens like a hand.', '一万本の糸が、持ち主を思い出した。綱が、手のひらのように、ひらいた。', '一万根线想起了自己的主人。巨绳像手掌一样松开了。']], else: [['', 'The rope falls open, thread by thread.', '綱が、ひと糸ずつ、ほどけて落ちた。', '巨绳一根线一根线地散开，落了下来。']] },
          { set: 'rope6' }, { goal: ['See to Corvin', 'コルヴィンのようすを見る', '去看看柯文'] },
        ] },
        { id: 'corvin', x: 1800, z: 0.35, pic: 'n-corvin', tall: 268, left: true, verb: 'talk', when: 'rope6 & !cord6', do: [
          ['iori', 'This one isn\'t cut.', 'このひも、切れてない。', '这一根，不是剪断的。'],
          ['', 'A short blue cord. Both ends are whole. In the middle it is a little curled, where a knot has been.', '短い、青いひも。両端は、そのまま。まんなかだけ、結んであったところが、くるりと曲がっている。', '一根短短的蓝绳子，两头都是好的。中间有一点弯，那儿曾经打过结。'],
          ['corvin', 'That is Mila\'s. "I\'ll be back before it gets light." I came at noon.', 'ミラの、ひもです。「明るくなるまえに、帰る」。わたしが着いたのは、昼でした。', '那是米拉的。“天亮以前我就回来。”我到家的时候，是中午。'],
          ['iori', 'It\'s been untied. Properly. Somebody held your end for you.', 'これ、ほどいてあります。ちゃんと。だれかが、あなたの端を持ってくれたんです。', '它是解开的，好好解开的。有人替你拿着你那一头。'],
          { wait: 1.8 },
          ['corvin', 'There was nobody there.', '……だれも、いなかったはずです。', '……那天晚上，家里没有别人。'],
          { when: 'bottle6', then: [['', 'She gives him the little bottle. He holds it as if it were asleep.', 'イオリは、小びんを返した。眠っているものを持つように、コルヴィンはそれを受けとった。', '她把小瓶子还给他。他捧着它，像捧着一个睡着的东西。']], else: [['', 'From his coat he takes a small brown bottle, looks at it, and puts it back.', 'コルヴィンは懐から茶色い小びんを出し、見つめて、また、しまった。', '他从怀里拿出一个棕色小瓶子，看了看，又放了回去。']] },
          { set: 'cord6' }, { music: 'mountain' }, { goal: ['On, to the light', '光のほうへ', '往亮的地方走'] },
        ] },
      ],
      ways: [
        { side: 'left', to: 'stairs', at: 2050 },
        { side: 'right', to: 'hut', at: 1300, when: 'cord6', no: [['iori', 'We can\'t just leave him lying there.', 'あのままには、しておけない。', '不能把他就这么丢下。']] },
      ],
    },

    // ───────── Winter's house ─────────
    hut: {
      name: ['Winter\'s House', '冬の家', '冬的家'], pic: 'bg-hut', width: 1440, floor: [-170, -310], scale: 1.12, air: 'dust',
      first: [{ id: 'hut', do: [
        { goal: null },
        ['saya', '…and the goose said, "But this isn\'t my hat."', '「……するとガチョウが言いました。『これ、わたしの帽子じゃないわ』」', '“……鹅说：‘这不是我的帽子呀。’”'],
        ['winter', 'And then?', 'それから？', '然后呢？'],
        ['saya', 'And then…', 'それから……', '然后……'],
        { wait: 3 },
        ['saya', 'Iori.', 'イオリ。', '伊织。'],
        { wait: 2 },
        ['iori', 'It hasn\'t snowed yet.', 'まだ、雪、降ってないよ。', '雪还没下呢。'],
        { wait: 2.4 },
        ['saya', '…No. No, it hasn\'t.', '……うん。まだ、だね。', '……嗯。还没下。'],
        { music: 'hut' },
      ] }],
      things: [
        { id: 'saya', x: 560, z: 0.3, pic: 'h-saya', tall: 246, verb: 'talk', do: [
          { when: 'saya6', then: [['saya', 'Let me look. Just for a moment.', 'もうちょっとだけ、見せて。', '再让我看看，就一会儿。']], else: [
            ['saya', 'I was going to come. Every evening, I was just going to come.', '帰るつもりだったの。毎晩ね、もう帰ろうって。', '我是要回来的。每天晚上，我都正要回来。'],
            { ask: [['"I was so angry."', '「ずっと、怒ってた」', '“我一直很生气。”'], ['"I left a light on."', '「明かり、つけておいたよ」', '“我一直给你留着灯。”']], then: [
              [['saya', 'Good.', 'うん。', '应该的。'], { wait: 1.2 }, ['saya', 'You were seven. Who did your hair?', '七つだったものね。髪は、だれが結ってくれたの。', '你那时候才七岁。谁给你梳头呢？'], ['iori', 'I cut it.', '……切った。', '……剪掉了。']],
              [['saya', 'I know. On clear nights, one can see it from here.', '知ってる。晴れた夜は、ここから見えるの。', '我知道。天晴的夜里，从这儿看得见。']],
            ] },
            { wait: 1.2 }, { set: 'saya6' },
          ] },
        ] },
        { id: 'winter', x: 860, z: 0.3, pic: 'n-winter', tall: 330, left: true, verb: 'talk', do: [
          { when: 'winter6', then: [['winter', 'The goose never gets her hat. I\'ve heard it five times.', 'ガチョウの帽子は、出てこないよ。もう五回きいた。', '鹅一直没找到帽子。这个我听过五遍了。']], else: [
            ['winter', 'You have the other end.', 'きみが、もう片方を持ってるんだね。', '另外一头，在你手里。'],
            ['winter', 'She said to me, "I\'ll stay." She said to you, "I\'ll come home."', 'ぼくには、「ここにいる」って言った。きみには、「帰る」って言った。', '她对我说：“我留下来。”她对你说：“我就回来。”'],
            ['winter', 'If she goes, she lied to me. If she stays, she lied to you. So I held on to the snow.', '帰ったら、ぼくにうそをついたことになる。残ったら、きみに。だから、雪を抱えてた。', '她要走，就是骗了我。她留下，就是骗了你。我就把雪抱住了。'],
            { wait: 1 },
            { ask: [['"Isn\'t it heavy?"', '「重くない？」', '“不重吗？”'], ['"For ten years?"', '「十年も？」', '“抱了十年？”']], then: [[], []] },
            ['winter', 'My arms are tired.', 'うでが、つかれた。', '我胳膊酸了。'],
            { set: 'winter6' },
          ] },
        ] },
        { id: 'shelves6', x: 250, z: 0, verb: 'look', do: [
          { when: 'shelves6', then: [['piri', 'There\'s a goose in all of them. They\'re following me.', 'どのお話にも、ガチョウがいる。あたし、つけられてるよ。', '每个故事里都有鹅。它们是在跟着我。']], else: [
            ['', 'Little figures made of snow. One for every evening, one for every story.', '雪でできた、小さな人形。ひと晩に、ひとつ。お話ひとつに、ひとつ。', '雪捏的小人。一个晚上一个，一个故事一个。'],
            ['pell', 'Three thousand six hundred and fifty-two.', '三千六百五十二、ございます。', '一共三千六百五十二个。'],
            ['doran', 'You counted them.', '数えたのか。', '你数了？'],
            ['pell', 'One does.', 'つい。', '习惯了。'],
            { set: 'shelves6' },
          ] },
        ] },
        { id: 'corvin', x: 1240, z: 0.35, pic: 'n-corvin', tall: 268, left: true, verb: 'talk', do: [
          { when: 'corvin6', then: [['corvin', '…', '……', '……']], else: [
            ['corvin', 'I shan\'t come in. I came here to tie him up.', '中へは入りません。わたしは、縛りに来た人間です。', '我就不进去了。我是来绑他的人。'],
            ['saya', 'Corvin. It was blue, wasn\'t it?', 'コルヴィン。青いひも、だったよね。', '柯文，是那根蓝绳子吧？'],
            { wait: 1.4 },
            ['saya', 'We untied it together, she and I. Towards morning.', 'あの子と、いっしょにほどいたの。朝がた。', '是我跟她一起解开的。快天亮的时候。'],
            ['saya', '"Papa\'s on his way," she said. "That counts."', '「パパはもう、こっちに向かってるから」って。「だから、着いたのとおんなじ」って。', '她说：“爸爸已经在路上了，这就算到了。”'],
            { wait: 3 },
            ['', 'He sits down on the floor, there in the doorway.', 'コルヴィンは、戸口に、そのまま座りこんだ。', '他就在门口，坐到了地上。'],
            { wait: 1.6 },
            ['corvin:sad', 'She counted it.', '……数えて、くれたのか。', '……她给我算上了。'],
            { set: 'corvin6' },
          ] },
        ] },
        { id: 'crack6', x: 700, z: 0.5, near: 3000, when: 'saya6 & winter6 & corvin6 & !crack6', do: [
          { wait: 1.2 }, { music: null }, { sound: 'fray' }, { wait: 1.6 },
          ['winter', 'I\'m sorry.', 'ごめんね。', '对不起。'],
          { wait: 1 },
          ['winter', 'I can\'t any more.', 'もう、もてない。', '我抱不动了。'],
          { set: 'crack6' }, { go: 'summit', at: 640 },
        ] },
      ],
      ways: [],
    },

    // ───────── the summit ─────────
    summit: {
      name: ['The Top of the Mountain', '山のてっぺん', '山顶'], pic: 'bg-summit', width: 1440, floor: [-190, -315], air: 'snow', over: { pic: 'x-snow', y: 400, when: 'held6 & !new6' },
      first: [{ id: 'summit', do: [
        ['', 'Ten years of snow let go.', '十年ぶんの雪が、落ちはじめた。', '十年的雪，松开了。'],
        ['doran', 'Where do I take hold?', 'どこを持てばいい。', '我抓哪儿？'],
        ['iori:firm', 'The cord. All of you. Take the cord.', 'ひもを。みんな、このひもを持って。', '绳子。大家都抓住这根绳子。'],
        { hold: true }, { set: 'held6' },
        { wait: 1.2 },
        ['', 'It hangs there. It gets no heavier. It gets no lighter.', '雪は、そこで止まった。もう重くもならず、軽くもならない。', '雪停在那里，不再变重，也不变轻。'],
        ['winter', 'And now?', 'それで、どうするの？', '现在怎么办？'],
        ['piri', 'He\'s got a point.', 'だよね。', '问得好。'],
        { goal: ['Give Winter an answer', '冬に、こたえる', '回答冬'] },
      ] }],
      things: [
        { id: 'saya', x: 1190, z: 0.45, pic: 'h-saya', tall: 246, left: true, verb: 'talk', do: [
          { when: 'new6', then: [], else: [['saya', 'I can\'t say it for you. I\'ve already said two.', 'わたしは、言えないの。もう、ふたつも言っちゃったから。', '这句话我不能替你说。我已经说过两句了。']] },
        ] },
        { id: 'corvin', x: 200, z: 0.2, pic: 'n-corvin', tall: 268, verb: 'talk', do: [
          { when: 'new6', then: [], else: [['corvin', 'I have a pair of silver scissors in my pocket. I should like not to be asked for them.', '懐に、銀のはさみがあります。どうか、貸せと言わないでください。', '我口袋里有一把银剪刀。但愿没有人问我要。']] },
        ] },
        { id: 'winter', x: 1010, z: 0.35, pic: 'n-winter', tall: 330, left: true, verb: 'talk', when: '!new6', do: [
          ['winter', 'If she cuts it, I\'m alone. If she doesn\'t, you are.', 'ひもを切れば、ぼくがひとりになる。切らなければ、きみが。', '剪断它，我就一个人了。不剪，就是你一个人。'],
          ['iori', 'I won\'t cut it. And I\'m not waiting any more.', '切らない。もう、待つのもやめる。', '我不剪，也不等了。'],
          { wait: 1.2 },
          ['iori:firm', 'I\'ll tie a new one. With you.', '新しいのを、結ぶ。あなたと。', '我打一个新的。跟你一起打。'],
          { newword: true },
          { wait: 1.6 },
          ['doran', 'I promise.', '約束する。', '我答应。'],
          { sound: 'knot' }, { wait: 0.7 },
          ['piri', 'I promise. …It tickles.', '約束する。……くすぐったい。', '我答应。……手心痒痒的。'],
          { sound: 'knot' }, { wait: 0.7 },
          ['pell', 'It will arrive.', 'かならず、届きます。', '一定送到。'],
          { sound: 'knot' }, { wait: 1.6 },
          ['winter', 'I came early, that year. I was alone.', 'あの年、早く降りすぎたんだ。ひとりだったから。', '那一年我来早了。我一个人。'],
          { wait: 2.6 },
          ['corvin', '…Then we had better see to it that you aren\'t.', '……では、もう、ひとりにしないことです。', '……那就别再让你一个人了。'],
          { wait: 1.2 },
          ['corvin', 'I promise.', '約束します。', '我答应。'],
          { sound: 'untie' }, { wait: 1.6 }, { set: 'new6' }, { goal: ['Talk to Winter once more', 'もう一度、冬と話す', '再跟冬说句话'] },
        ] },
        { id: 'winter2', x: 1010, z: 0.35, pic: 'n-winter', tall: 330, left: true, verb: 'talk', when: 'new6', do: [
          ['winter', 'Then nobody lied.', 'じゃあ、だれも、うそをついてない。', '那就谁都没有骗谁。'],
          ['iori', 'Nobody.', 'だれも。', '谁都没有。'],
          { wait: 1.4 },
          ['winter:glad', 'May I walk you home?', 'ぼく、送っていってもいい？', '我可以去送你们吗？'],
          { ask: [['"Yes."', '「うん」', '“好。”'], ['"Slowly, though."', '「ゆっくりね」', '“那要慢慢走。”']], then: [[], []] },
          { goal: null }, { dark: 2 }, { wait: 1.2 }, { go: 'eve7', at: 1500 },
        ] },
      ],
      ways: [],
    },
  },
};

const chapter7: Chapter = {
  start: 'eve7', at: 1500,
  memories: {},
  places: {
    // ───────── the village, before ─────────
    eve7: {
      name: ['Hearthlee', 'ヒダマリ村', '向阳坪'], pic: 'bg-village', width: 2160, floor: [-160, -315], tint: '#1f2a4438',
      first: [{ id: 'eve7', do: [
        { dark: 0 }, { chapter: 7 }, { light: 2.2 }, { wait: 0.8 },
        ['winter', 'I\'ll stand here till she\'s inside.', 'あの人が家に入るまで、ここで待ってる。', '我站在这儿，等她进了家门。'],
        { goal: ['Bring her to the door', '戸口まで、送っていく', '陪她走到家门口'] },
      ] }],
      things: [
        { id: 'winter', x: 1980, z: 0.2, pic: 'n-winter', tall: 330, left: true, verb: 'talk', do: [
          ['winter', 'Go on. I\'m good at this.', '行って。ぼく、待つのは得意なんだ。', '去吧。等人我很在行。'],
        ] },
        { id: 'kit', x: 980, z: 0.7, pic: 'n-kit', tall: 170, verb: 'talk', do: [
          ['kit', 'Is that her?', 'あの人が、そう？', '是她吗？'],
          ['iori', 'That\'s her.', 'そう。', '是她。'],
          ['kit', 'She\'s real!', 'ほんとに、いたんだ！', '原来真的有啊！'],
        ] },
        { id: 'saya', x: 400, z: 0.4, pic: 'h-saya', tall: 246, left: true, verb: 'talk', do: [
          ['saya', 'The step was higher.', '段が、もっと高かった気がする。', '我记得这级台阶还要高一点。'],
          ['iori', 'You first.', 'お母さんから、入って。', '你先进。'],
          { wait: 1.4 },
          { walk: 'saya', to: 215 }, { sound: 'door' }, { dark: 1.2 }, { goal: null }, { go: 'home7', at: 330 },
        ] },
      ],
      ways: [],
    },

    // ───────── inside ─────────
    home7: {
      name: ['The Knot-House', '結び屋', '结屋'], pic: 'bg-house', width: 1440, floor: [-170, -310], scale: 1.12, air: 'dust',
      first: [
        { id: 'in7', do: [
          ['tove', 'Wipe your feet.', '足をふきな。', '把脚擦干净。'],
          { wait: 1.8 },
          ['saya', 'Yes, Mother.', '……はい、母さん。', '……知道了，妈。'],
          { wait: 3 },
          ['tove', 'The soup… The soup is hot.', 'スープが……スープが、できてるよ。', '汤……汤是热的。'],
          { set: 'in7' },
        ] },
      ],
      things: [
        { id: 'door7', x: 210, z: 0, verb: 'look', when: '!snow7', do: [
          ['', 'The door is still open.', '戸が、あいたままだった。', '门还开着。'],
          { wait: 1.4 }, { set: 'snow7' }, { go: 'first7', at: 330 },
        ] },
        { id: 'tove', x: 640, z: 0.3, pic: 'n-tove', tall: 250, verb: 'talk', do: [
          { when: 'said7', then: [['tove', 'Eat, girl.', 'ほら、食べな。', '吃吧，孩子。']], else: [
            { when: 'snow7', then: [
              ['tove', 'You asked me something, before you left.', '出かけるまえに、あたしに聞いたね。', '你走以前，问过我一件事。'],
              ['tove', 'It was your turn. She went. And I was glad it wasn\'t you. That\'s the rest of it.', 'おまえの番だった。あの子が行った。あたしは、おまえじゃなくてよかったと思った。それが、つづきさ。', '轮到的是你，去的是她。我心里想，幸好不是你。没说的，就是这一句。'],
              { wait: 2 },
              { ask: [['"Move up a little."', '「ちょっと、つめて」', '“婆婆，往那边坐坐。”'], ['"Is there any bread?"', '「パン、ある？」', '“有面包吗？”']], then: [[], []] },
              { wait: 1 }, { set: 'said7' }, { goal: ['Up to the attic, with Pell', 'ペルと、屋根裏へ', '跟佩尔上阁楼去'] },
            ], else: [['tove', 'Shut the door, there\'s a… Leave it. Leave it open.', '戸をしめな、風が……いや、いい。あけときな。', '把门关上，有风……算了，开着吧。']] },
          ] },
        ] },
        { id: 'saya', x: 860, z: 0.3, pic: 'h-saya', tall: 246, left: true, verb: 'talk', do: [
          { when: 'snow7', then: [['saya:glad', 'I was first.', 'わたしのほうが、先だった。', '是我先到的。'], ['iori', 'By about a minute.', '一分くらいね。', '早了一分钟吧。']], else: [['saya', 'You\'ve moved the kettle.', 'やかんの場所、変えたのね。', '水壶换地方了。']] },
        ] },
        { id: 'ladder7', x: 1330, z: 0, verb: 'enter', when: 'said7', do: [{ go: 'attic7', at: 180 }] },
      ],
      ways: [],
    },

    // ───────── the first snow ─────────
    first7: {
      name: ['Hearthlee', 'ヒダマリ村', '向阳坪'], pic: 'bg-village', width: 2160, floor: [-160, -315], tint: '#1f2a4448', snowWhen: 'f:first7:first7',
      first: [{ id: 'first7', do: [
        { light: 1.6 }, { wait: 2.4 },
        { snow: 1 }, { wait: 5.4 }, { sound: 'flake' }, { wait: 1.1 },
        { music: 'firstsnow' }, { snow: 2 }, { wait: 2.6 },
        ['kit', 'Iori! Something\'s coming off the sky!', 'イオリねえちゃん！　空から、なんか、はがれてきた！', '伊织姐姐！天上有东西掉下来了！'],
        ['iori', 'Hold out your hand.', '手を、出してごらん。', '把手伸出来。'],
        { wait: 1.6 },
        ['kit', '…It\'s gone.', '……消えちゃった。', '……没了。'],
        ['iori', 'There\'s another.', 'ほら、また来た。', '你看，又来了一片。'],
        { snow: 3 }, { goal: ['Tell Winter', '冬に、知らせる', '去告诉冬'] },
      ] }],
      things: [
        { id: 'door', x: 210, z: 0, verb: 'enter', when: 'bye7', do: [{ go: 'home7', at: 330 }] },
        { id: 'kit', x: 620, z: 0.7, pic: 'n-kit', tall: 170, verb: 'talk', do: [['kit', 'I\'ve eaten four.', 'もう四つ食べた。', '我已经吃了四片。']] },
        { id: 'miller', x: 1080, z: 0.25, pic: 'n-hobb', tall: 256, verb: 'talk', do: [['miller', 'Ten years I\'ve said we\'re lucky.', '十年間、うちの村はついてるって言ってきたがね。', '我说了十年，咱们村运气好。'], ['miller', '…Well. So we are.', '……まあ、ついてるよな。', '……是啊，运气是好。']] },
        { id: 'winter', x: 1980, z: 0.2, pic: 'n-winter', tall: 330, left: true, verb: 'talk', when: '!bye7', do: [
          ['winter', 'Did she get in?', '入れた？', '她进去了吗？'],
          ['iori', 'Before the first flake.', 'ひとひらめが、落ちるまえに。', '第一片落下来以前。'],
          { wait: 1.8 },
          ['winter:glad', 'Good.', 'よかった。', '那就好。'],
          { wait: 1 },
          ['winter', 'Next year I\'d like one with no goose in it.', '来年は、ガチョウの出てこないお話がいいな。', '明年，我想听一个没有鹅的故事。'],
          { walk: 'winter', to: 2300 }, { set: 'bye7' }, { goal: ['Go in to the others', 'みんなのところへ、帰る', '回屋里去'] },
        ] },
      ],
      ways: [],
    },

    // ───────── the attic ─────────
    attic7: {
      name: ['The Attic', '屋根裏部屋', '阁楼'], pic: 'bg-attic', width: 1440, floor: [-170, -310], scale: 1.12, music: 'firstsnow', air: 'dust',
      first: [{ id: 'attic7', do: [
        { dark: 0 }, { part: 'doran' }, { part: 'piri' }, { light: 0.8 }, { wait: 0.6 },
        ['pell', 'So this is the place.', 'ここで、ございますか。', '就是这里了。'],
        { wait: 1 },
        ['pell', 'Miss Iori, would you stand by the window? I should like to do this properly.', 'イオリさま、窓のそばへ。きちんと、いたしとうございます。', '伊织小姐，请您站到窗边。我想按规矩来。'],
        { goal: ['Stand by the window', '窓のそばに立つ', '站到窗边'] },
      ] }],
      things: [
        { id: 'window7', x: 720, z: 0.2, verb: 'look', when: '!letter7', do: [
          ['pell', '"Knot-House, the attic, under the round window. To be opened by Iori."', '「結び屋、屋根裏、丸窓の下。イオリさま」', '“结屋，阁楼，圆窗下。伊织收。”'],
          { sound: 'untie' }, { wait: 2.4 },
          ['', '"Iori: if the snow should get there first, take it that it was me."', '「イオリへ。もし雪のほうが先に着いたら、わたしが着いたと思ってね」', '“伊织：雪要是先到了，就当是我先到了。”'],
          { wait: 3 },
          ['iori', '…It was very nearly on time, Pell.', '……もうちょっとで、間に合うところだったね。', '……就差一点点，佩尔。'],
          ['pell', 'Ten years and one hour late. I do apologise.', '十年と一時間の、遅れでございます。申しわけございません。', '迟了十年零一个钟头。实在抱歉。'],
          { set: 'letter7' }, { goal: ['Pell wants to ask something', 'ペルが、何か言いたそう', '佩尔有话要说'] },
        ] },
        { id: 'chair7', x: 1118, z: 0.35, verb: 'talk', when: 'letter7 & !rest7', do: [
          ['pell', 'That was the last round.', '最後の配達が、すみました。', '最后一趟，送完了。'],
          { wait: 1.4 },
          ['pell', 'Would you mind very much if I sat down?', 'すわっても、よろしゅうございますか。', '我可以坐下来吗？'],
          { ask: [['"Please do."', '「どうぞ」', '“请坐。”'], ['"Take the chair by the window."', '「窓ぎわの椅子に、どうぞ」', '“坐窗边那把椅子吧。”']], then: [[], []] },
          { music: null }, { dark: 1.6 }, { part: 'pell' }, { walk: 'iori', to: 900 }, { face: 'iori', left: false }, { set: 'rest7' }, { wait: 1.6 }, { light: 2.2 }, { wait: 2.4 },
          ['', 'It looks as if somebody had come home and hung his coat over a chair.', 'だれかが帰ってきて、外套を椅子にかけた。そんなふうに、見えた。', '看上去，就像有人回到家，把大衣搭在了椅背上。'],
          { goal: null },
        ] },
        { id: 'coat7', x: 1118, z: 0.34, pic: 'n-pellrest', tall: 236, verb: 'look', when: 'rest7', do: [
          ['iori', 'Good night, Pell.', 'おやすみなさい、ペルさん。', '晚安，佩尔。'],
          { wait: 1.8 }, { dark: 1.8 }, { wait: 1.4 }, { go: 'white7', at: 330 },
        ] },
      ],
      ways: [],
    },

    // ───────── the morning after ─────────
    white7: {
      name: ['Hearthlee', 'ヒダマリ村', '向阳坪'], pic: 'bg-white', width: 2160, floor: [-160, -315], music: 'home', air: 'snow',
      first: [{ id: 'white7', do: [
        { light: 1.8 }, { wait: 1.4 },
        ['kit', 'It\'s EVERYWHERE!', 'ぜんぶ！　ぜんぶ、白い！', '到处都是！全都是！'],
        { goal: ['Say goodbye', 'みんなを、見送る', '送送大家'] },
      ] }],
      things: [
        { id: 'corvin', x: 520, z: 0.25, pic: 'n-corvin', tall: 268, verb: 'talk', do: [
          ['corvin', 'I have promised your grandmother this path by nine o\'clock.', 'おばあさまに、この道を九時までにと、約束しました。', '我答应了您外婆，九点以前把这条路扫出来。'],
          ['corvin', 'It is five to. I\'m rather nervous.', 'いま、五分まえです。……緊張するものですね。', '现在差五分。我还挺紧张的。'],
          { set: 'c7' },
        ] },
        { id: 'straw', x: 830, z: 0.2, pic: 'f-strawman', tall: 250, left: true, when: 'kit', verb: 'look', do: [
          ['', 'Old Straw is back on his pole. He has snow on his new hat.', 'わらの番人は、棒の上。新しい帽子に、雪がつもっている。', '稻草老头又回到了杆子上，新帽子上积着雪。'],
        ] },
        { id: 'doran7', x: 1120, z: 0.4, pic: 'h-doran', tall: 262, verb: 'talk', do: [
          ['doran', 'Going back to the bay. Lune says Thursday.', '三日月浜へ戻る。木曜だと、ルネが言ってる。', '我回月牙湾去。露涅说，星期四。'],
          ['iori', 'And what did you say?', 'それで、なんて答えたんですか。', '那你怎么说的？'],
          ['doran', 'Thursday.', '木曜。', '星期四。'],
          { set: 'd7' },
        ] },
        { id: 'piri7', x: 1420, z: 0.5, pic: 'h-piri', tall: 232, left: true, verb: 'talk', do: [
          ['piri', 'I\'m off. Things to sell. …I\'ll be back for supper.', 'じゃ、行くね。商売、商売。……晩ごはんまでには、戻るから。', '走啦，做生意去。……我回来吃晚饭。'],
          ['iori', 'Is that a promise?', 'それ、約束？', '这算答应了？'],
          { wait: 1 },
          ['piri', '…Yes. Keep me some soup.', '……うん。スープ、残しといて。', '……嗯。汤给我留着。'],
          { set: 'p7' },
        ] },
      ],
      ways: [
        { side: 'right', to: 'slope7', at: 420, when: 'c7 & d7 & p7', no: [['iori', 'Not without saying goodbye.', 'まだ、あいさつがすんでない。', '还没跟大家道别呢。']], do: [
          { goal: null }, { dark: 2 }, { wait: 1.6 }, { go: 'slope7', at: 420 },
        ] },
      ],
    },

    // ───────── the next autumn ─────────
    slope7: {
      name: ['Cedar Slope', '杉の坂', '杉树坡'], pic: 'bg-autumn', width: 2160, floor: [-160, -315], air: 'leaves',
      first: [{ id: 'slope7', do: [
        ['', 'The next autumn.', '次の年の、秋。', '第二年秋天。'],
        { light: 2.4 }, { wait: 1.2 },
      ] }],
      things: [
        { id: 'tove', x: 610, z: 0.2, pic: 'n-tove', tall: 250, left: true, verb: 'talk', do: [
          ['tove', 'Scarf.', 'えりまき。', '围巾。'],
          ['iori', 'I\'m wearing it.', '巻いてるよ。', '围着呢。'],
        ] },
        { id: 'saya', x: 740, z: 0.4, pic: 'h-saya', tall: 246, left: true, verb: 'talk', do: [
          { music: 'tomorrow' },
          ['iori', 'Hold out your hand. No, the other one. The one you don\'t write with.', '手を出して。ううん、そっちじゃなくて。字を書かないほうの手。', '把手伸出来。不是这只，是不写字的那只。'],
          { sound: 'knot' }, { wait: 2 },
          ['iori', 'There. Red, so you can find it in the dark.', 'はい、できた。赤いひもにしたよ。暗いところでも見つけられるように。', '好了。用的是红绳，天黑了你也找得到。'],
          { wait: 1 },
          ['tove', 'And how long will you be gone?', 'どのくらいで帰ってくるんだい。', '你要去多久？'],
          ['iori', 'I\'ll be home before the first snow falls.', '初雪が降る前に、帰ってくるよ。', '第一场雪落下来以前，我就回来。'],
          { wait: 1.6 },
          ['saya:glad', 'That\'s not long.', 'じゃあ、すぐだね。', '那很快的。'],
          ['iori', 'No. It\'s hardly anything.', 'うん。あっという間。', '嗯。一下子就到了。'],
          { wait: 1 }, { walk: 'iori', to: 1900 }, { wait: 3 }, { set: 'fin' }, { end: true },
        ] },
      ],
      ways: [],
    },
  },
};

const chapters: Chapter[] = [chapter1, chapter2, chapter3, chapter4, chapter5, chapter6, chapter7];
export default chapters;
/** Where a chapter begins, and what the signpost at the end of the one before it says. */
export const index = chapters.map((c) => ({ start: c.start, at: c.at, name: c.places[c.start].name }));
// A story has no points. Nor a shortest time: whoever goes on with a saved game may stand at the way into the next chapter.
export const limits = { score: 0 };
export const batch = 1;
