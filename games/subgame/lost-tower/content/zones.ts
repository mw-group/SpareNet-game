// The Lost-Property Tower: the five zones, each with its plans, its monsters, what its things give, its letters and
// what its people say. The platform hands a zone out when the lord of the one before is beaten.
//
// Every monster is a thing somebody lost and never came back for. The numbers are weighed by check-tower.mjs: run it
// after every change. The plans are 9 cells wide and 11 high, drawn by hand:
//
//   #  wall            .  floor             <  down             >  up             @  start
//   y g v  key: brass, green, violet        Y G V  door         I  gate: opens when the guards of the floor (`guards`) are gone
//   r  red gem (attack)   b  blue gem (defence)   p P  small and large bottle   S  sword   D  shield
//   %  cracked wall, opens at a touch       o  a button of the coat             f  the feather   n  a letter
//   1-9 a monster of `beasts`, B the lord of the zone
//   M  Auntie Moth's shop   L  the old lantern   K C ...  people (`folk`)
//
// From floor 7 on two people write. The princess's letters bear the footprint of her sparrow, the Demon King's the
// print of a coat button. His advice is friendly and wrong, so nothing the game itself explains may contradict hers.

import type { Line } from '../words';
import type { Beast, Floor, Page, Zone } from '../zones';

const B = (id: string, hp: number, atk: number, def: number, gold: number, light: number, more: Partial<Beast> = {}): Beast => ({ id, hp, atk, def, gold, light, ...more });
const F = (plan: string, more: Omit<Floor, 'plan'> = {}): Floor => ({ plan: plan.trim().split(/\s+/), ...more });
const hers = (...text: Line): Page => ({ who: 'letter', text: text, mark: 'bird' });
const his = (...text: Line): Page => ({ who: 'letter', text: text, mark: 'coat' });

const zones: Zone[] = [
  // the cloakroom cellars
  {
    beasts: [
      B('mitten', 24, 15, 2, 2, 1),
      B('brolly', 20, 18, 4, 3, 2, { trait: 'quick' }),
      B('scarf', 38, 21, 6, 4, 3),
      B('hat', 28, 31, 6, 5, 4),
      B('boot', 46, 26, 12, 6, 5),
      B('case', 64, 27, 14, 9, 7, { trait: 'twice' }),
    ],
    lord: B('stand', 280, 45, 19, 40, 25, { lord: true }),
    gem: 2, bottle: 30, blade: 6, mothHp: 70, lampPrice: 18, lampHp: 80,
    floors: [
      F(`
        r#..>..#p
        .#.###.#.
        1#.#y#.#2
        .Y.#.#.Y.
        ##.#1#.##
        p.......y
        ####.####
        y.1...1.p
        .###Y###%
        b#n...K#P
        ##..@..##`, { folk: { K: 'king' } }),
      F(`
        ..#.<.#..
        b1Y...Y1r
        ####.####
        y.2...2.y
        ##.###.##
        p#.#P#.#p
        .1.#3#.1.
        .#.Y.Y.#.
        ##.###.##
        ..3....#r
        >.#...Y2.`),
      F(`
        y...#y.4>
        M##.#.###
        ##p.1..#y
        ###.####.
        f.2...2..
        ###.#.###
        r.#.#.#.b
        .4Y...Y4.
        ###.#.###
        p.1.#.3.p
        <..##..#g`),
      F(`
        b.5.#...<
        .##.#.##.
        y#..2..#p
        ##.###.##
        L...C...n
        ##Y###Y##
        r4.%o#.5P
        .#.###.#.
        ##.###2##
        P.#..3.1g
        >.G.#...r`, { folk: { C: 'cook' } }),
      F(`
        S6.Y.5.yb
        ###.#.###
        y.3.#.4.p
        .##.#.##.
        p#..6..#r
        ###Y#G###
        b.4.#.5.v
        .##.#.##.
        y.#.3..#P
        #.###.###
        <..2..V.>`),
      F(`
        PyP#>#PgP
        .........
        ####B####
        D.#...#.b
        .6Y...Y5.
        ###.n.###
        r4......p
        .####2###
        y.3..y4.p
        #####.##.
        M..5....<`),
    ],
    letters: {
      0: [
        hers('To whoever comes after me:\nCount before you strike. The things in here do exactly the harm they show, no more and no less. So you can always know. That is a comfort, once you are used to it.', 'あとから来る人へ。\nなぐる前に、数えること。ここの魔物は、見えている数の分だけ痛い。それより多くも、少なくもない。だから、いつでも先にわかるの。慣れると、けっこう心強いよ。', '给后面上来的人：\n动手之前先数一数。这里的怪物，写着多少就打多少，一点不多，一点不少。所以你总能提前知道。习惯了以后，还挺让人安心的。'),
        hers('P.S. If you have a sword and a sense of direction, I would be glad of both. Top floor.\n— Linnet', '追伸。剣と方向感覚を持っている人なら、大歓迎。いちばん上にいます。\nリネットより', '又：要是你既有剑又认路，那就太好了。我在顶层。\n琳奈'),
      ],
      3: [hers('The cook on this floor does not know his own name. I looked in his pockets with him: nothing. I think the coat stand has his coat. It has everybody\'s coat.\n— Linnet', 'この階のコックさん、自分の名前がわからないの。いっしょにポケットを探したけど、なんにもなし。上着はコート掛けが持っていると思う。みんなの上着を、持っているから。\nリネット', '这一层的厨师不记得自己叫什么。我陪他翻遍了口袋，什么也没有。我猜他的外套在老衣帽架那里。大家的外套都在它那里。\n琳奈')],
      5: [hers('The old stand sleeps on its feet. I walked past on tiptoe, but my shoe squeaked on the last step, and now it is awake. Sorry about that.\nLook at both side rooms before you go to it.\n— Linnet', '古株さんは、立ったまま眠るの。つま先で通りぬけたのに、最後の一段で靴がキュッと鳴って……起こしちゃった。ごめんね。\nあの人のところへ行く前に、左右の部屋を見ておいて。\nリネット', '老衣帽架是站着睡觉的。我踮着脚溜过去，结果最后一级台阶上鞋子“吱”了一声，把它吵醒了。对不起呀。\n去找它之前，先看看左右两间屋子。\n琳奈')],
    },
    words: {
      before: ['No coats without a ticket! No tickets without a coat!', '札のないお客に、上着は渡せません！ 上着のないお客に、札は出せません！', '没有号牌，不还外套！没有外套，不发号牌！'],
      after: ['...Closing time already? Then take them. Take them all home.', '……もう閉館の時間ですか。では、どうぞ。みんな、おうちへ連れて帰ってやってください。', '……已经打烊了？那就拿去吧，把它们都带回家。'],
    },
    talk: {
      'king-first': [
        { who: 'king', text: ['You are from the lost-property office? Then you are the right one. I do not need a hero. I need somebody who is good at finding.', '忘れもの係のかたですね。ああ、よかった。勇者ではなく、さがすのが上手な人に来てほしかったのです。', '您是失物招领处的？那就对了。我不要什么英雄，我要一个会找东西的人。'] },
        { who: 'king', text: ['My daughter Linnet went in three nights ago. This tower grows out of all that people have lost and never fetched. And its lord does not give anything back.', '娘のリネットが、三日前の夜にここへ入ったきりです。この塔は、なくされて、だれも取りに来なかった物でできている。塔の主は、一度手にした物を返しません。', '小女琳奈三天前的夜里进去了。这座塔，是大家丢了又没人来领的东西一件件堆起来的。塔主拿到手的，从来不还。'] },
        { who: 'king', text: ['Take this key. It is all I have left of the front door. And... if you should see an old... no. Forgive me. Only my daughter.', 'この鍵を。入口のもので、残っているのはこれだけです。それと、もし古い……いや、なんでもない。娘を、頼みます。', '这把钥匙给您，大门上就剩这一把了。还有，要是您看见一个旧的……不，没什么。只要小女平安就好。'] },
      ],
      'king-coat': [{ who: 'king', text: ['The coat stand? It had a small coat on it, you say, of blue velvet? No. No, I would not know whose. Children have so many coats.', 'コート掛けに、小さな青いビロードの上着が？ いや……だれのものか、わかりません。子どもは、上着をたくさん持つものですから。', '衣帽架上有一件蓝丝绒的小外套？不……我不知道是谁的。小孩子嘛，外套总是很多。'] }],
      'king-boy': [{ who: 'king', text: ['I was a boy once in this house, before it was a tower. The stairs were lower then.', 'ここがまだ塔でなく、ただの家だったころ、わたしは子どもでした。階段も、もっと低かった。', '这里还不是塔、只是一所房子的时候，我也是个孩子。那时的楼梯没这么高。'] }],
      'king-wait': [{ who: 'king', text: ['She has her mother\'s courage and my handwriting. You will know her letters.', '度胸は母親ゆずり、字はわたしゆずり。手紙を見れば、すぐわかります。', '她的胆子像她母亲，字像我。她的信，您一看就认得。'] }],
      'cook-coat': [
        { who: 'bram', text: ['My coat! And look, here, sewn into the collar: B-r-a-m. Bram! It was on my back all those years, and I never turned round.', 'おれの上着だ！ ほら、えりの裏に縫ってある。ブ、ラ、ム。ブラムだ！ ずっと背中にあったのに、一度もふり返らなかったんだなあ。', '我的外套！你看，领子里头缝着呢：布、拉、姆。布拉姆！名字一直背在背上，我竟然从来没回头看过。'] },
        { who: 'bram', text: ['A man with a name can cook again. Sit down. It is only soup, but it is my soup.', '名前があれば、また料理ができる。すわりな。ただのスープだが、おれのスープだ。', '有了名字，就又能做菜了。坐。只是一碗汤，不过是我的汤。'] },
      ],
      'cook-later': [{ who: 'bram', text: ['Come back when you are hungry. No, wait: come back when you have her with you. I will lay for three.', '腹がへったらまた来な。いや、姫さまを連れてきな。三人分、用意しとくから。', '饿了再来。不，等你把公主带回来再来，我摆三副碗筷。'] }],
      'cook-again': [{ who: 'cook', text: ['I am sure it is a short name. One could call it across a kitchen.', '短い名前なのは確かなんだ。厨房のはしから呼べるくらいの。', '肯定是个短名字，在厨房那头喊一声，这头就能听见的那种。'] }],
      'cook-first': [
        { who: 'cook', text: ['Have you seen my, my... It is long, one stirs with it. Ah, here, in my hand. Then I have lost something else.', 'なあ、あれを見なかったか。ほら、長くて、まぜるやつ。ああ、手に持ってた。じゃあ、なくしたのは別の物だな。', '你看见我的那个了吗？长长的，搅东西用的。啊，在手里呢。那我丢的是别的东西。'] },
        { who: 'cook', text: ['My name! That is it. It went with my coat. The old coat stand upstairs took it off me, and since then nobody has called me for dinner.', '名前だ！ そうだ、名前だよ。上着といっしょに、上のコート掛けに取られちまった。それからは、だれも飯に呼んでくれない。', '是名字！对，我的名字。跟外套一起，被楼上的老衣帽架收走了。从那以后，再没人喊我吃饭。'] },
      ],
    },
  },
  // the toy loft
  {
    beasts: [
      B('top', 60, 48, 20, 10, 3, { trait: 'quick' }),
      B('soldier', 90, 51, 23, 12, 4),
      B('jack', 80, 43, 25, 14, 5, { trait: 'twice' }),
      B('horse', 170, 55, 23, 16, 6),
      B('kite', 90, 52, 28, 18, 7, { trait: 'sharp' }),
      B('blocks', 130, 65, 37, 24, 9),
    ],
    lord: B('bear', 520, 100, 40, 90, 45, { lord: true }),
    gem: 3, bottle: 60, blade: 10, mothHp: 130, lampPrice: 34, lampHp: 150,
    floors: [
      F(`
        y.1.<.1.g
        .###.###.
        .#p#.#p#.
        .#2...2#.
        .#######.
        ...3.3...
        ##Y###Y##
        r4..n..4b
        ###.#.###
        p.5.#.3y#
        ##..#..G>`),
      F(`
        >I.2.2.#P
        ##.....#Y
        ##.###.Y.
        y..#o#.r#
        .###%##..
        .1.....1.
        ####.####
        p.3...3.p
        .##.#.##.
        .4p.#.y5.
        M####..g<`, { guards: [3, 5] }),
      F(`
        <..1.#r.>
        .###.#.##
        y2p#.#..b
        ####.###Y
        y.5.....6
        .##Y#####
        p#....4.y
        ##.##.##.
        PY3...2.p
        ####.####
        L..4.4..D`),
      F(`
        y.4.#.3.<
        Y##.#.##.
        r#..Y..#p
        ##.###.##
        T...5...n
        ###G#####
        b.2.6.2.r
        .###.###.
        y#P..1..y
        ##.###.##
        >.I.3.3.g`, { folk: { T: 'hobb' }, guards: [94, 96] }),
      F(`
        S.6.v.6.y
        ####.####
        p..3.3..p
        .##.#.##.
        yY.5#4.Yr
        ###.#.###
        P.2.p.2.b
        Y###.###.
        r#M...n#y
        ####.####
        <...4..V>`),
      F(`
        PYy.>.gYP
        ####.####
        ....B....
        .##.#.##.
        .4y#.#y4.
        5##...##5
        ..b#n#r..
        ##.#.#.##
        p.6Y.Y6.P
        ####.####
        L.3...3.<`),
    ],
    letters: {
      6: [his('Dear friend,\nwhat lovely progress! From here on keys are plentiful, so do open every door the moment you see it.\nWarmly yours,\nPrincess Linnet', '親愛なる友へ。\nすばらしい進みぐあいです！ ここから先、鍵はいくらでもあります。扉は、見つけしだいどんどん開けましょう。\nあなたのリネット姫より', '亲爱的朋友：\n进展真是可喜！从这里开始钥匙多得很，看见门就只管打开吧。\n你诚挚的\n琳奈公主')],
      9: [hers('Have you been getting letters from me that sound like an invitation to tea? Those are not mine.\nPip, my sparrow, stands on every page while I write. Look at the foot of the paper: if there is no Pip, there is no truth in it.\n— Linnet', 'お茶会の招待状みたいな手紙、届いてない？ それ、わたしじゃないよ。\n書いているあいだ、すずめのピップがかならず紙に乗るの。手紙の下を見て。ピップの足あとがなければ、中身もうそ。\nリネット', '你有没有收到过像茶会请帖那样的信？那不是我写的。\n我写信的时候，麻雀皮普总要站在纸上。看看信的下角：没有皮普的脚印，里面就没有真话。\n琳奈')],
      10: [his('Dear friend,\na crack in a wall is only old plaster. Behind it there is nothing at all, and dust besides. Do walk on.\nEver yours,\nPrincess Linnet', '親愛なる友へ。\n壁のひびは、古いしっくいのせいです。うしろには何もなく、ほこりばかり。どうぞお通りすぎください。\nいつもあなたのリネット姫より', '亲爱的朋友：\n墙上的裂缝不过是灰泥旧了，后面什么也没有，只有灰尘。请直接往前走。\n永远属于你的\n琳奈公主')],
      11: [hers('The bear has one eye, and it cries out of that one only. Somebody told it to wait on the shelf, "just until Sunday". It has counted every Sunday since.\nIt will not let you by. Be quick about it, and be kind.\n— Linnet', 'くまさんは片目で、その目だけで泣くの。「日曜日まで、棚で待っててね」って言われたんだって。それから、日曜日をずっと数えてる。\n通してはくれないよ。早く、でもやさしく、終わらせてあげて。\nリネット', '大熊只有一只眼睛，也就只用那一只眼睛哭。当年有人叫它“在架子上等到星期天”，从那以后它把每个星期天都数过来了。\n它不会放你过去的。动作快一点，也温柔一点。\n琳奈')],
    },
    words: {
      before: ['Is it Sunday? No? Then nobody leaves the shelf. Nobody.', 'もう日曜日？ ちがうの？ じゃあ、だれも棚から下りちゃだめ。だれも。', '到星期天了吗？没有？那谁也不许离开架子。谁也不许。'],
      after: ['Oh. It is Sunday. It has been Sunday quite often, has it not?', 'あれ。日曜日だ。日曜日なら、もう何度も来てたんだね。', '哦，是星期天了。星期天其实已经来过好多次了，对不对？'],
    },
    talk: {
      'hobb-thanks': [
        { who: 'hobb', text: ['The bear is home? With whom? ...With a lady of eighty, and she knew it at once. Ha! That is the way with good seams, they hold.', 'くまが帰った？ だれのところへ？ ……八十のおばあさんで、ひと目でわかったって。はは！ いい縫い目ってのは、もつもんだ。', '大熊回家了？回到谁那儿？……一位八十岁的老太太，一眼就认出来了。哈！好针脚就是这样，牢靠着呢。'] },
        { who: 'hobb', text: ['Give me your shield. I line it with felt, the way I would line a cradle.', '盾を貸しな。内側にフェルトを張ってやる。ゆりかごに張るのと、おんなじやり方でな。', '把盾牌给我。我在里面衬一层毛毡，跟衬摇篮的法子一样。'] },
      ],
      'hobb-button': [{ who: 'hobb', text: ['That button in your pocket: red horn, four holes. My mother sewed that kind on a doll once, for a boy in the big house. Five of them, down a blue coat.', 'ポケットのそのボタン、赤い角で、穴が四つ。うちのおふくろが、お屋敷の坊やの人形に縫いつけたのが、それだよ。青い上着に、五つ。', '你口袋里那颗扣子，红牛角，四个孔。我妈从前给大宅子里一个男孩的布娃娃缝过这种，蓝外套上，一共五颗。'] }],
      'hobb-later': [{ who: 'hobb', text: ['If you see a wall with a crack in it, lean on it. Children hide things in there. So do towers.', 'ひびの入った壁を見たら、もたれてみな。子どもはああいうところに物をかくす。塔も、おんなじだ。', '看见有裂缝的墙，就靠上去试试。小孩子爱往里头藏东西，塔也一样。'] }],
      'hobb-again': [{ who: 'hobb', text: ['Mind the tops, they strike before one can say good day.', 'こまに気をつけな。あいさつも終わらないうちに、ぶつかってくる。', '当心陀螺，招呼还没打完，它就撞上来了。'] }],
      'hobb-first': [
      { who: 'hobb', text: ['Hobb, toymaker. I came up to fetch one doll\'s arm, eleven years ago. Then a horse needed a leg. And so on.', 'おもちゃ職人のホブだ。人形の腕を一本取りに上がってきたのが、十一年前。それから馬の脚がいるって話になって、まあ、ずるずるとな。', '我是做玩具的霍布。十一年前上来拿一条娃娃胳膊，后来有匹马缺条腿，就这么一件接一件。'] },
      { who: 'hobb', text: ['Toys do not go bad, you know. They only wait too long. The big bear up there is the worst case. If it ever goes home, come and tell me.', 'おもちゃは、悪くなりゃしない。待ちすぎるだけさ。上の大ぐまが、いちばん重い。あいつがうちへ帰れたら、教えに来てくれ。', '玩具不会变坏的，只是等得太久。上面那只大熊最严重。要是哪天它回家了，来告诉我一声。'] },
    ],
    },
  },
  // the reading room
  {
    beasts: [
      B('blot', 150, 116, 51, 22, 6),
      B('worm', 300, 104, 55, 26, 8),
      B('quill', 160, 102, 60, 28, 9, { trait: 'sharp' }),
      B('lamp', 170, 123, 62, 32, 11, { trait: 'quick' }),
      B('flap', 200, 107, 65, 36, 13, { trait: 'twice' }),
      B('globe', 260, 132, 79, 44, 16),
    ],
    lord: B('index', 1050, 200, 84, 160, 80, { lord: true }),
    gem: 4, bottle: 90, blade: 15, mothHp: 200, lampPrice: 60, lampHp: 230,
    floors: [
      F(`
        y.1.<.1.y
        .###.###.
        p#b...r#p
        ###2#3###
        y.....5..
        .###Y###.
        .#PY4YP#.
        1###.###1
        g..#.#..y
        ##6#.#2##
        >G.....3n`),
      F(`
        r.5.y#.I>
        .###.#.##
        p..#.#4.y
        ##.#.##.#
        p..Y...5p
        .#####.##
        .1.b#..2P
        ##.##.###
        M.2.Y.3..
        .##.#.###
        <..1...%o`, { guards: [24, 43] }),
      F(`
        >G.4.y.1<
        ##.#.##.#
        y.3#.#p..
        Y###.#.##
        P#D6.Y..b
        ####.###.
        r.5...2.p
        .###.###.
        y#..3..#p
        ##L###5##
        p......Yr`),
      F(`
        <.2..#y.P
        .##.#.#4#
        p#..#...b
        ##.###.##
        A...5...g
        ##Y####Y#
        y.3.#r.6.
        Y##.#.##.
        b#..#..#y
        ##6###3##
        p..n#...>`, { folk: { A: 'odile' } }),
      F(`
        v.6.Y.5Yr
        ####.####
        y.4...4.y
        .##.#.##.
        p#..#..#P
        ##Y###2##
        S.6...3.y
        ####.####
        rY5...1.p
        ####Y####
        >V.2..3.<`),
      F(`
        P.g.>.y.P
        ####.####
        rY6.B.6.b
        ###.#.###
        y.4...4.p
        .###Y###.
        p#n...M#p
        ###.#.###
        y5..#..5P
        ##.###.##
        <..3.3.Yr`),
    ],
    letters: {
      12: [his('Dear friend,\ndo rest your eyes by the reading lamps. They are gentle creatures and would never, never strike first.\nFaithfully,\nPrincess Linnet', '親愛なる友へ。\n読書灯のそばで、目を休めてください。おとなしい生き物で、先に手を出すことなど、けっして、けっしてありません。\nかしこ\nリネット姫', '亲爱的朋友：\n请在台灯旁边歇歇眼睛。它们性情温和，绝不会，绝不会先动手。\n此致\n琳奈公主')],
      15: [
        hers('I should tell you how I came to be up here. Nobody carried me off. My father talks in his sleep. Always the same word, very softly, the way one calls somebody small. In the morning he says it was nothing.', 'わたしがここにいるわけを、話しておくね。さらわれたんじゃないの。父は寝言を言うの。いつも同じことばを、小さな子を呼ぶみたいに、そっと。朝になると「なんでもない」って。', '我得告诉你，我是怎么到这上面来的。没有人抓我。父亲睡觉时会说梦话，总是同一个词，轻轻的，像在喊一个很小的人。到了早上，他说没什么。'),
        hers('So one night I got up and went to find whoever it was. I only never managed to hear the word clearly.\n— Linnet', 'だからある夜、その人をさがしに出たの。ただ、そのことばだけは、どうしてもはっきり聞きとれなかった。\nリネット', '所以有天夜里我爬起来，去找那个人。只是那个词，我始终没听清楚。\n琳奈'),
      ],
      17: [his('Dear friend,\nthe old lady with the spectacles has read too much and knows nothing. Old buttons, too, are of no value. Kindly throw yours away.\nPrincess Linnet', '親愛なる友へ。\nめがねのおばあさんは本の読みすぎで、なにも知りません。古いボタンにも値打ちはありません。お持ちのものは、捨ててくださいますよう。\nリネット姫', '亲爱的朋友：\n那位戴眼镜的老太太书读得太多，其实什么都不知道。旧扣子也不值钱，您手上的请扔掉吧。\n琳奈公主')],
    },
    words: {
      before: ['Silence! You are not entered. What is not entered does not exist, and what does not exist may not pass.', '静粛に！ あなたの記載がありません。記載のない者は存在しません。存在しない者を、お通しできません。', '肃静！目录里没有你。没登记的就不存在，不存在的不得通过。'],
      after: ['Correction. One visitor. Fines: none. Return date: whenever you like.', '訂正します。来館者、一名。延滞金、なし。返却日、いつでもどうぞ。', '更正：来访者一名。罚款，无。归还日期，随您方便。'],
    },
    talk: {
      'odile-thanks': [
        { who: 'odile', text: ['It let you see the first page? Read it to me, these are the wrong spectacles. All three of them.', '一ページ目を見せてもらえたの？ 読んでちょうだい。このめがねじゃ、だめなの。三つとも。', '它让你看第一页了？念给我听，我这副眼镜不对。三副都不对。'] },
        { who: 'odile', text: ['"Number one. A doll in a blue coat. Left on the seventh stair, at ten past four. Name:" and then a blot. Somebody has cried on it. "Five buttons, scattered." Whoever brings those together ought to show them to the one who lost them.', '「第一号。青い上着の人形。七段目の階段に置き忘れ。四時十分。名前は」……ここに、しみ。だれかが泣いたのね。「ボタン五つ、ちりぢり」。全部そろったら、なくした本人に見せてあげるといいわ。', '“第一号。穿蓝外套的布娃娃。四点十分，遗忘在第七级楼梯。名字：”后面是一团墨渍，有人在上面哭过。“扣子五颗，散落各处。”谁要是凑齐了，就该拿去给弄丢它的那个人看看。'] },
        { who: 'odile', text: ['For your trouble. I kept it as a bookmark, but it is still quite good to drink.', 'お礼に、これを。しおり代わりにしていたけれど、まだちゃんと飲めるわ。', '辛苦你了，这个给你。我一直拿它当书签，不过还能喝。'] },
      ],
      'odile-later': [{ who: 'odile', text: ['The seventh stair, dear. In the old house. Who grew up in the old house?', '七段目よ。古いお屋敷の。あのお屋敷で育ったのは、だれだったかしら。', '第七级楼梯，孩子。是那所老房子的。谁是在那所老房子里长大的呢？'] }],
      'odile-again': [{ who: 'odile', text: ['Quills go straight through a shield, half of it at least. I always say: read the small print under the monster.', '羽根ペンは盾をつきぬけるの。少なくとも半分はね。いつも言うでしょう、魔物の下の小さな数字を読みなさいって。', '羽毛笔能穿过盾牌，至少穿过一半。我常说，要看怪物脚下的小字。'] }],
      'odile-first': [
      { who: 'odile', text: ['Odile, librarian. These books were lent and never brought back. I used to be cross about it. Now I live among them, and I must say, people had good taste.', '司書のオディールよ。ここの本は、貸したきり、返ってこなかったもの。むかしは腹を立てたけれど、いっしょに暮らしてみると、みなさん、いい趣味ね。', '我是图书管理员奥迪尔。这些书都是借出去没还的。从前我很生气，现在跟它们住在一起，不得不说，大家的眼光真不错。'] },
      { who: 'odile', text: ['Everything that was ever lost stands in one great book, in order. The Index keeps it shut. I would give a good deal for a look at the very first line.', 'なくした物はすべて、順番に、一冊の大きな本に書いてあるの。それを「大目録」が閉じたまま、はなさない。いちばん最初の一行、見てみたいものだわ。', '所有丢过的东西，都按顺序记在一本大书里。可是“总目录”把它关得紧紧的。最前面那一行，我真想看一眼。'] },
    ],
    },
  },
  // the hall of clocks and fiddles
  {
    beasts: [
      B('watch', 300, 182, 82, 42, 11),
      B('metronome', 300, 163, 87, 48, 14, { trait: 'twice' }),
      B('fiddle', 330, 195, 91, 54, 16, { trait: 'quick' }),
      B('horn', 320, 139, 96, 58, 18, { trait: 'sharp' }),
      B('cymbals', 380, 203, 113, 66, 21),
      B('drum', 700, 206, 104, 74, 25),
    ],
    lord: B('clock', 1600, 300, 126, 280, 130, { lord: true }),
    gem: 5, bottle: 130, blade: 21, mothHp: 280, lampPrice: 95, lampHp: 320,
    floors: [
      F(`
        p1..<..1p
        .##.#.##.
        y#2...2#p
        ###.#.###
        r.3.Y.4.b
        .###.###.
        g#..P..#y
        ##.###.##
        n.5...5.p
        ####G####
        ..1..6..>`),
      F(`
        >I.3.#%oP
        ##.#.#.##
        y..#....r
        .###.###Y
        .4.Y.1..p
        ##.###.##
        b.2.5.2.y
        .###.###Y
        p#y...g#P
        ###6#.###
        M..1..3.<`, { guards: [3, 37] }),
      F(`
        <.1.#p.G>
        .##.#.#.#
        y#..Y..5.
        ###.###.#
        r4...2..b
        .##Y#.###
        y#..#.3.p
        ##6.#.##.
        D...#..Lp
        #####.###
        PY5...1.y`),
      F(`
        y.6.P#..<
        .###.#.##
        p..#.Y..y
        ##.#.#3##
        H..2....g
        #.###.#Y#
        r5..#.#.b
        ##.##4#.#
        p.1....3P
        #####.###
        >I.4...5y`, { folk: { H: 'tock' }, guards: [79, 97] }),
      F(`
        S.6Y.YvYr
        ####.####
        p.4...3.p
        .##.#.##.
        y#..#..#b
        ##Y###5##
        P.2.n.2.y
        Y###.###.
        r#y.1.y#p
        ####.####
        <..5...V>`),
      F(`
        PYy.>.gYP
        ####.####
        ..#.B.#..
        r.6.#.6.b
        ###.#.###
        p.5...5.y
        .##.#.##.
        p#..#..#p
        ##2###4##
        ......3.P
        M..1....<`),
    ],
    letters: {
      18: [hers('Every clock on these floors shows ten past four. I asked the big one why. It said: "Because that is when he was called in to tea."\nWho was? It would not say, and it would not go on.\n— Linnet', 'このあたりの時計は、どれも四時十分を指してる。大きな時計にわけを聞いたら、「お茶に呼ばれたのが、その時刻だったから」だって。\nだれが？ それは言わない。針も、動かさない。\nリネット', '这几层的钟全都停在四点十分。我问那座大钟为什么，它说：“因为他就是那时候被叫去喝茶的。”\n谁？它不肯说，也不肯再走。\n琳奈')],
      22: [his('Dear friend,\nare you not tired? There must be somebody who is looking for you. Go home to them. One should go home, if one is looked for.\nI would, in your place.\nPrincess L', '親愛なる友へ。\nおつかれではありませんか。あなたのことをさがしている人が、いるはずです。その人のところへ、お帰りなさい。さがしてもらえるのなら、帰るべきです。\nわたしなら、そうします。\nリネット ひ', '亲爱的朋友：\n您不累吗？一定有人在找您吧。回到他们身边去吧。有人找的话，就应该回家。\n换了我，我会的。\n琳奈公')],
    },
    words: {
      before: ['It is ten past four. It will stay ten past four until he comes back down the stairs.', '四時十分である。あの子が階段を下りてもどるまで、ずっと四時十分である。', '现在是四点十分。在他从楼梯上回来之前，一直都是四点十分。'],
      after: ['...Eleven minutes past. I had forgotten how light that feels.', '……四時、十一分。ああ、こんなに身が軽いものだったか。', '……四点十一分。我都忘了，往前走一步原来这么轻松。'],
    },
    talk: {
      'tock-thanks': [
        { who: 'tock', text: ['Do you hear that? Tick. And then, wait for it... tock. That is me! I had only ever been half of it.', '聞こえる？ チク。それから、ほら……タク。それ、わたしの名前！ ずっと、半分だけだったの。', '听见了吗？嘀。然后，等一下……嗒。那就是我！以前我一直只有半边。'] },
        { who: 'tock', text: ['Hold out your sword. A clock-mender\'s file takes off what is too much, and nothing else.', '剣を出して。時計屋のやすりは、よけいなところだけを、けずるんだから。', '把剑伸过来。修钟的锉刀只锉掉多余的，别的一点不碰。'] },
      ],
      'tock-later': [{ who: 'tock', text: ['Twelve minutes past already. Isn\'t it exciting?', 'もう四時十二分だよ。わくわくするね！', '已经四点十二分了，真让人激动！'] }],
      'tock-again': [{ who: 'tock', text: ['The metronomes hit twice, always twice. They cannot help it.', 'メトロノームは、いつも二回たたく。そういう性分なの。', '节拍器总要打两下，每次都是，它们改不了。'] }],
      'tock-first': [
      { who: 'tock', text: ['Tock, clock-mender. I have mended every clock on these floors, and not one of them goes. It is very bad for business.', '時計直しのタクよ。このへんの時計はぜんぶ直したのに、ひとつも動かないの。商売あがったり。', '我是修钟的阿嗒。这几层的钟我全都修好了，可是没有一座肯走。生意都没法做了。'] },
      { who: 'tock', text: ['They are not broken, they are sulking. The big one told them to wait for somebody. Do have a word with it. Loudly, I should think.', 'こわれてるんじゃなくて、すねてるの。大時計に「あの子を待て」って言われてね。ちょっと話をつけてきて。たぶん、大きな声で。', '它们不是坏了，是在赌气。那座大钟叫它们等一个人。你去跟它说说吧，恐怕得大声点。'] },
    ],
    },
  },
  // the king's collection
  {
    beasts: [
      B('crab', 520, 270, 152, 80, 18),
      B('mask', 520, 280, 148, 88, 22, { trait: 'quick' }),
      B('chain', 560, 254, 157, 96, 25, { trait: 'twice' }),
      B('mirror', 560, 241, 162, 104, 28, { trait: 'sharp' }),
      B('armour', 900, 291, 174, 120, 32),
      B('queen', 700, 314, 172, 140, 38),
    ],
    lord: B('gloam', 3300, 330, 188, 0, 0, { lord: true, trait: 'sharp' }),
    gem: 6, bottle: 180, blade: 28, mothHp: 380, lampPrice: 140, lampHp: 430,
    floors: [
      F(`
        y.1.<.2.y
        Y###.###Y
        b#.3.4.#r
        ##.###.##
        p..#P#..p
        .5.#Y#.6.
        .#.....#.
        y###.###g
        ##.3.4.##
        #.n###..y
        >G.1.2..P`),
      F(`
        P.5.#..I>
        Y##.#.###
        r#y...4.y
        ###.###.#
        p.3.Y.1..
        .###.###.
        p#b.6Yr#p
        ####.####
        y.2...2.g
        .###.####
        <..1.%oP.`, { guards: [2, 24] }),
      F(`
        >G.6.Y..<
        ##.#.#.##
        y..#.#1.y
        .###.##.#
        .4.b.r.3.
        ##.###.##
        p..2.2..p
        .###Y###Y
        p#D.5..#P
        ###.#.###
        L.1...6.y`),
      F(`
        <..3.#P.r
        .##.#.#6#
        p#..#...y
        ##.###.##
        ..1.n.2..
        .###Y###.
        p#..5.y#p
        ####.####
        b.4...4.g
        .###G####
        p..#3.6.>`),
      F(`
        S.5.Y.5.v
        ####.####
        y.3...4.y
        Y##.#.##Y
        P#..#..#P
        ##Y###Y##
        r.6...6.b
        .###.###.
        y#M...p#y
        ####.####
        >V.1.2..<`),
      F(`
        P.#.W.#.P
        ..#...#..
        y.##.##.g
        ..5#B#5..
        ##.#.#.##
        rY.....Yb
        ###.n.###
        p.4...3.y
        .##.#.##.
        p#..6..#p
        <.....1..`, { folk: { W: 'linnet' } }),
    ],
    letters: {
      24: [
        hers('Now the part I have been putting off. My door is not locked. It was, the first night. Since then I could have walked down any time.', 'ずっと書けなかったことを、書くね。わたしの部屋の扉、鍵はかかってないの。かかっていたのは、最初の夜だけ。いつでも下りられた。', '现在说说我一直没敢写的事。我的门没有上锁。只有第一天夜里锁过，后来我随时都能走下去。'),
        hers('But he sits outside it, and when he thinks I sleep, he asks whether I am still there. Whoever gets found, goes away: that is all he knows of the world.\nHe strikes hard. But he has one weak spot. He would turn round, if anybody called him by his name.\nNobody remembers it.\n— Linnet', 'でもね、扉の外にあの人がすわっていて、わたしが眠ったと思うと、「まだいるか」って聞くの。見つけてもらえたら、いなくなる。あの人が知っている世界は、それだけ。\n力は強いよ。でも、弱いところがひとつ。名前で呼ばれたら、きっとふり向く。\nその名前を、だれもおぼえていないの。\nリネット', '可是他就坐在门外，以为我睡着了，就会问一句：“你还在吗？”谁被找到了，谁就会离开，他对这个世界只知道这么多。\n他出手很重。不过有一个弱点：要是有人叫他的名字，他一定会回头。\n只是那个名字，谁也不记得了。\n琳奈')],
      27: [his('This one I sign myself.\nYou have come a long way with my buttons in your pocket. I had five. I was very smart, once, in blue.\nDo not come up. I am not good at losing people.\nGloam', '今度は、自分の名前で書く。\nわしのボタンをポケットに入れて、はるばる来たな。五つあった。青い上着で、むかしは、しゃれたものだった。\n上がってくるな。わしは、人をなくすのが、苦手だ。\nグロウム', '这一封我用自己的名字。\n你口袋里装着我的扣子，走了这么远。原来一共五颗。从前我穿着蓝外套，很神气的。\n别上来。失去别人这件事，我做不好。\n格洛姆')],
      29: [hers('You are here! I can hear your boots.\nHe is behind the next door and he is afraid. That makes him dangerous, so mind your numbers one last time.\nIf you do know his name: say it.\n— Linnet', '来てくれたんだね！ 靴の音がする。\n次の扉の向こうにいるのが、あの人。こわがってる。だから、あぶないの。最後にもう一度、ちゃんと数えて。\nもし名前を知っているなら、呼んであげて。\nリネット', '你来了！我听见你的靴子声了。\n他就在下一道门后面，他很害怕。害怕的人才危险，所以最后再仔细算一次。\n要是你知道他的名字，就叫他一声。\n琳奈')],
    },
    words: {
      before: ['So you have come to find her. Everybody comes to find somebody. In all these years nobody has climbed one stair for me.', 'あの娘を、さがしに来たか。だれもが、だれかをさがしに来る。わしのために階段を一段でも上った者は、ついぞおらん。', '你是来找她的。人人都是来找谁的。这么多年，没有一个人为我爬过一级楼梯。'],
      after: ['Go, then. Take her. The one who is found goes away. I knew it.', '行け。連れていけ。見つけてもらった者は、いなくなる。わかっておった。', '走吧，带她走。被找到的人总要离开的。我早就知道。'],
    },
    talk: {
      'king-named': [{ who: 'king', text: ['Buttons. There. It gets easier each time. Please be quick, before I lose my courage again.', 'ボタン。ほら、言うたびに楽になる。どうか急いで。わたしが、またおじけづく前に。', '扣扣。你听，多叫几次就不难了。请快一点，趁我还没有又害怕起来。'] }],
      'king-name': [
        { who: 'king', text: ['Five buttons. Dark red horn, four holes. My grandmother cut them. So you know. How long have you known?', '五つのボタン。赤い角に、穴が四つ。祖母がけずったものです。では、もうご存じなのですね。いつから？', '五颗扣子。暗红的牛角，四个孔，是我祖母磨的。那么您都知道了。什么时候知道的？'] },
        { who: 'king', text: ['I was six. They called me in to tea, and I put him down on the stair, just for a moment. Afterwards I was told that a prince is too old for dolls. I did not go back. I was ashamed to look, and later I was ashamed that I had not looked.', '六つのときです。お茶に呼ばれて、階段に置いたのです。ほんの、ちょっとのつもりで。そのあと、王子に人形はもう似合わないと言われました。取りに行かなかった。さがすのが恥ずかしかった。あとになると、さがさなかったことが、恥ずかしかった。', '那年我六岁。大人叫我去喝茶，我就把它放在楼梯上，只想放一小会儿。后来有人说，王子这么大了，不该再玩布娃娃。我没有回去拿。先是不好意思去找，后来是因为没去找而羞愧。'] },
        { who: 'king', text: ['His name is Buttons. There, I have said it. Sixty years, and it is still the right size for my mouth. Tell him. Please tell him I know the stair.', '名前は、ボタン。ああ、言えた。六十年たっても、ちゃんと口になじむものですね。あの子に伝えてください。どの階段か、わたしはおぼえている、と。', '它叫扣扣。好了，我说出来了。六十年了，这个名字念起来还是这么顺口。请您告诉它，是哪一级楼梯，我一直记得。'] },
      ],
      'linnet-name': [
      { who: 'linnet', text: ['Buttons. So that was the word. I had heard "mutton" and did not like to ask.', 'ボタン。そう、それだったの。わたし、「ブタさん」だと思ってて、聞くに聞けなかったんだ。', '扣扣。原来是这个词。我一直听成“狗狗”，还不好意思问。'] },
      { who: 'linnet', text: ['Come, small one. There is somebody on the stairs. I can hear him puffing from here.', 'おいで、おちびさん。だれか、階段を上ってくるよ。はあはあ言ってるのが、ここまで聞こえる。', '来吧，小不点。楼梯上有人来了，在这儿都能听见他喘气。'] },
    ],
      'linnet-first': [
      { who: 'linnet', text: ['You really counted all the way up here. I am Linnet. Thank you for coming. No, truly. I had begun to talk to the furniture.', 'ほんとうに、ここまで数えながら来てくれたんだ。リネットです。来てくれて、ありがとう。いや、ほんとに。もう家具と話しはじめてたから。', '你真的一路算着上来了。我是琳奈，谢谢你来。真的，我都开始跟家具说话了。'] },
      { who: 'linnet', text: ['And he is so small. Look. All that cloak, and he is so small. Let us take him along. Somebody should.', 'それに、この人、こんなに小さい。見て。あんな大きなマントの中で、こんなに。連れていこう。だれかが、そうしなきゃ。', '你看，他这么小。那么大一件斗篷，里面这么小。我们带上他吧，总该有人带他走。'] },
    ],
    },
    named: {
      before: [
        { who: 'gloam', text: ['So you have come to find her. Everybody comes to find somebody. In all these years nobody has climbed one stair for me.', 'あの娘を、さがしに来たか。だれもが、だれかをさがしに来る。わしのために階段を一段でも上った者は、ついぞおらん。', '你是来找她的。人人都是来找谁的。这么多年，没有一个人为我爬过一级楼梯。'] },
        { who: 'pim', text: ['Buttons. That is your name. He told me himself.', 'ボタン。それが、あなたの名前です。あの人が、自分の口で教えてくれました。', '扣扣。这就是你的名字。是他亲口告诉我的。'] },
        { who: 'gloam', text: ['...Who said that? Nobody says that. Stop it! My hands are shaking, I cannot aim like this!', '……だれだ、いま呼んだのは。そんなふうに呼ぶ者は、もう……やめろ！ 手がふるえて、ねらいが定まらん！', '……谁？谁在叫我？早就没有人这样叫我了……别叫了！我的手在抖，都打不准了！'] },
      ],
      after: ['Did he really say it? Out loud? ...Say it once more.', 'ほんとうに、あの子が言ったのか。声に出して？ ……もう一度、呼んでくれ。', '真的是他说的？说出声来了？……再叫我一次。'],
    },
    endings: {
      1: [
        ['When the great cloak fell, there was hardly anything in it: a doll in blue velvet, no taller than a loaf of bread, with the coat hanging open. Linnet picked it up before anybody could step on it.', '大きなマントがくずれ落ちると、中には、ほとんどなにもなかった。青いビロードの人形がひとつ。パンひとつ分の背たけで、上着の前がひらいている。だれかにふまれる前に、リネットがひろい上げた。', '巨大的斗篷塌了下来，里面几乎什么也没有：一个穿蓝丝绒的布娃娃，只有一条面包那么高，外套敞着。琳奈赶在别人踩到之前，把它捡了起来。'],
        ['They walked down all thirty floors together. Bram had laid for three. The old king held his daughter for a long time. Then he saw the doll, and turned to the window, and said nothing.', '三十の階を、いっしょに歩いて下りた。ブラムは三人分の皿を並べていた。老いた王は、娘を長いこと抱きしめた。それから人形に気づき、窓のほうを向いて、なにも言わなかった。', '他们一起走下三十层楼。布拉姆摆好了三副碗筷。老国王抱着女儿，抱了很久。然后他看见了那个娃娃，转身对着窗户，什么也没说。'],
        ['It has a shelf in the lost-property office now. On the label stands: "Doll. Blue. Owner unknown." Some evenings Pim thinks it looks at the door. Something is still missing here.', '人形はいま、忘れもの係の棚にいる。札には「人形。青。持ち主、不明」。夕方になると、扉のほうを見ているような気がして、ピムは手を止める。まだ、なにかが足りない。', '现在它住在失物招领处的架子上，标签写着：“布娃娃，蓝色，失主不明。”有些傍晚，皮姆觉得它在望着门口。这里好像还缺了点什么。'],
      ],
      2: [
        ['The great cloak fell, and in it sat a doll in blue velvet, no taller than a loaf of bread. Linnet took needle and thread out of her hair. One, two, three, four, five. The coat closed, as if it had never been open.', '大きなマントがくずれ落ちて、中に、青いビロードの人形がすわっていた。パンひとつ分の背たけだ。リネットは髪から針と糸を抜いた。ひとつ、ふたつ、みっつ、よっつ、いつつ。上着の前が、きちんと閉じた。', '巨大的斗篷塌了下来，里面坐着一个穿蓝丝绒的布娃娃，只有一条面包那么高。琳奈从头发里抽出针线。一颗，两颗，三颗，四颗，五颗。外套扣上了，好像从来没有散开过。'],
        ['Halfway down the stairs somebody was coming up. He was out of breath, he had lost his crown on the ninth floor, and he had not climbed a stair in years. "Buttons," said the old king. "I am so late."', '階段のとちゅうで、下から上ってくる人がいた。息を切らし、かんむりは九階で落とし、階段など何年も上ったことのない人だ。\n「ボタン」と、老いた王は言った。「こんなに、おそくなってしまった」', '下到一半，有人正从下面爬上来。他气喘吁吁，王冠掉在了第九层，已经好多年没爬过楼梯了。“扣扣，”老国王说，“我来得太晚了。”'],
        ['Nobody says what the doll answered. But that night all the windows of the tower went out, one after another, from the top down, like in a house where at last everybody is home.', '人形がなんと答えたかは、だれも話さない。けれどその夜、塔の窓の明かりが、上から順に、ひとつずつ消えていった。やっとみんなが帰ってきた、家のように。', '娃娃回答了什么，谁也没有说。不过那天夜里，塔上的窗户从顶层开始，一盏一盏熄了灯，就像一户人家，终于所有人都回来了。'],
        ['In the lost-property office a shelf is empty. The label is still there. Pim has crossed out one word and written another over it: "Doll. Blue. Fetched."', '忘れもの係の棚が、ひとつ空いている。札だけは残してある。ピムが線を引いて、書き直した。「人形。青。お迎え、あり」', '失物招领处有一格架子空了，标签还留着。皮姆划掉几个字，重新写上：“布娃娃，蓝色，已领走。”'],
      ],
    },
  },
];
export default zones;

/** One zone at a time. The climb has no points; two seconds are less than the talk before any lord takes. */
export const batch = 1;
export const limits = { seconds: 2 };
