// The Unfallen Snow, chapter 6 and the epilogue: up the mountain, a small house, and home before the snow.
// Each language is written for itself; the lines say the same, not word for word.
//
// This is the part to be quiet in: few words, long waits, nothing explained that can be seen.
// Two steps are played by files of their own: { hold: true } by hold.ts, { newword: true } by newword.ts.

import type { Chapter, Step } from './chapters';
import { CHAPTER_NAMES } from './words';

/** The third thread found in the ice completes the memory. */
const THREADS: Step = { when: 'ice1 & ice2 & ice3 & !m-rope', then: [{ memory: 'm-rope' }] };

export const CHAPTER6: Chapter = {
  name: CHAPTER_NAMES[5],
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

export const CHAPTER7: Chapter = {
  name: CHAPTER_NAMES[6],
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
