// The Unfallen Snow, chapter 1: the village without snow.
// Each language is written for itself; the lines say the same, not word for word.

import type { Chapter, Step } from './chapters';
import { CHAPTER_NAMES } from './words';

const RITE: Step[] = [
  ['iori', 'Then take one end each. Not so tight, it isn\'t a rope.', 'では、端を片方ずつ持ってください。そんなに強く握らなくて大丈夫。綱引きじゃないので。', '那请两位各拿一头。不用抓那么紧，这不是拔河。'],
  ['iori', 'Say what was promised, and say that it is done. Both of you.', '約束したことと、それが果たされたことを、声に出して。おふたりとも。', '把当初答应的事说出来，再说它已经做到了。两位都要说。'],
  ['miller', 'I promised you your good millstone back before the harvest.', '刈り入れの前に、あんたのいい石うすを返すと約束した。', '我答应过你，收割之前把那块好磨盘还给你。'],
  ['marn', 'And there it stands. Chipped.', 'で、あそこにある。欠けてるけどね。', '它就在那儿。还磕掉了一块。'],
  ['miller', 'It was chipped when I got it!', '借りたときから欠けてたぞ！', '借来的时候就磕掉了！'],
];

export const CHAPTER1: Chapter = {
  name: CHAPTER_NAMES[0],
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
        { id: 'pair', x: 760, z: 0.5, foe: ['lantern', 'looseend'], pic: 'f-lantern', tall: 150, near: 130, do: [
          { fight: ['lantern', 'looseend'] },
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
