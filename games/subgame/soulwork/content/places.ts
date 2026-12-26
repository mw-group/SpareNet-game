// Names of areas, rest points and foes; boards; and what the eye finds when it stops at something. [English, Japanese, Chinese].
// The first word of an id says what it is: area, rest, foe have a name; board (put up by the gate, polite and unreasonable) and look (only what is seen) have a text.
type Words = [en: string, ja: string, zh: string];

const places: Record<string, { name?: Words; text?: Words }> = {
  title: { name: ['Lighter Than the Dead', '死者より軽く', '比死者更轻'] },
  city: { name: ['Counterpoise', '吊り都', '悬衡城'] },
  lamp: { name: ['Scale Lamp', '秤灯', '秤灯'] },

  'area-gate': { name: ['The Weighing Gate', '量り関', '验重口'] },
  'area-street': { name: ['Morning Scale Street', '朝秤通り', '早秤街'] },
  'area-pillar': { name: ['The Pillar', '秤柱', '秤柱'] },
  'area-field': { name: ['The Dropfields', '落とし野', '坠物原'] },
  'area-foundry': { name: ['The Cold Foundry', '冷たい鋳場', '冷铸坊'] },
  'area-low': { name: ['The Low Pan', '下の皿', '低盘'] },
  'area-chain': { name: ['The Chain', '吊り鎖', '吊链'] },
  'area-high': { name: ['The High Pan', '上の皿', '高盘'] },
  'area-beam': { name: ['The Beam', '大竿', '大梁'] },
  'area-mud': { name: ['The Mud Bed', '泥の床', '泥床'] },

  'rest-pit': { name: ['The Pit', '捨て穴', '弃物坑'] },
  'rest-hall': { name: ['The Weighing Hall', '量りの間', '称重厅'] },

  'foe-tethered': { name: ['The Tethered', '石結い', '拴脚的'] },
  'foe-bearer': { name: ['The Bearer', '鉛負い', '背铅的'] },
  'foe-hookhand': { name: ['The Hookhand', '鉤腕', '钩秤的'] },
  'foe-swallower': { name: ['The Swallower of Weights', '分銅呑み', '吞砝码的'] },

  // ───────── Boards ─────────
  'board-pit': { text: ['Make certain it weighs nothing before you throw it in.', '投げ入れる前に、零であることを確かめること', '倒掉以前，请确认已经是零。'] },
  'board-ramp': { text: ['Weighing Gate ahead. Decide beforehand what you can do without.', 'この先、量り関。手放すものを決めておくこと', '前方验重口。请先想好，不要什么。'] },
  'board-hall': { text: ['Stand still. Do not look back.', '動かないこと。ふり返らないこと', '站稳。不要回头。'] },
  'board-scale': { text: [
    'Out of use. No one is heavy enough.\nScratched below: "It still goes down."',
    '使用中止。重さの足りる者なし\n下に引っかき傷で。「まだ下りる」',
    '停用。没有人够重。\n下面有人刻了一行：“它还会下去。”',
  ] },
  'board-bearers': { text: ['Bearers wanted. Today, and tomorrow as well.', '鉛負い募集。本日も、明日も', '招人代背。今天招，明天也招。'] },
  'board-bridge': { text: ['Bears one person, travelling light. Set down what you carry.', '軽い者だけ渡れる。荷は置いてゆくこと', '此桥只托得住轻的人。身上的，先放下。'] },
  'board-lift': { text: ['Goes down for the heavy. The light need not wait.', '重い者のみ下りる。軽い者は待つに及ばず', '够重才往下走。轻的不必等。'] },
  'board-cliff': { text: ['Strong wind. Tie down your family.', '強風。ご家族は、しっかりつなぐこと', '风大。请拴好家人。'] },
  'board-leaving': { text: [
    'No weighing for those who leave.\nThe paint is as good as new.',
    '出る者は、量らない\n塗りは、新品のままだ。',
    '出城的人不必过秤。\n牌子上的漆还是新的。',
  ] },

  // ───────── Looked at ─────────
  'look-bowl': { text: ['A bowl. Washed, and turned upside down to dry.', '椀がひとつ。洗って、伏せてある。', '一只碗。洗过，倒扣着。'] },
  'look-cloth': { text: [
    'A note, on a folded cloth. "I took what was inside. Forgive me. I left the fish. I never cared for fish."',
    '畳んだ布の上に、書き置き。「中身はいただきました。すみません。魚は置いていきます。昔から苦手なので」',
    '叠好的布上压着一张纸：“里面的我拿了，对不住。鱼留下了，我从来不爱吃鱼。”',
  ] },
  'look-blanket': { text: ['A mended blanket. The patches are thick oxhide.', '繕った毛布。つぎは、厚い牛革だ。', '一条补过的毯子。补丁是厚牛皮的。'] },
  'look-steps': { text: [
    'Footholds cut into the wall of the pit. Low down they are close together. Higher up they are farther apart.',
    '穴の壁に刻んだ足がかり。下のほうは間が狭く、上へ行くほど広くなる。',
    '坑壁上凿出来的脚窝。底下的挨得很近，越往上，隔得越开。',
  ] },
  'look-pan': { text: [
    'The smallest pan in the hall. A cloth is folded in the bottom of it.\nThere is dust on everything here. There is none on the cloth.',
    '広間でいちばん小さい皿。底に、畳んだ布が敷いてある。\nどこもかしこも埃だらけだ。布の上にだけ、ない。',
    '厅里最小的一只秤盘，盘底垫着一块叠好的布。\n这里到处是灰。布上没有。',
  ] },
  'look-stool': { text: [
    "The doorkeeper's stool.\nTwo hollows are worn into the stone where his feet were.",
    '門番の腰掛け。\n足もとの石が、二つ、すり減ってくぼんでいる。',
    '看门人的凳子。\n脚下的石头，磨出了两个窝。',
  ] },
  'look-crates': { text: ['Every label is in a different hand. Every crate is the same size.', '札の字は、どれも違う。箱の大きさは、どれも同じだ。', '签条上的字各不相同。箱子全都一样大。'] },
  'look-receipts': { text: ['Receipts, ankle deep.', '預かり証が、くるぶしまで積もっている。', '收条，积到脚踝那么深。'] },
  'look-view': { text: ['Up there, the underside of a city. Down there, its lights.', '上に、都の底。下に、都の灯。', '抬头，是一座城的底。低头，是一座城的灯。'] },

  // ═════════ The second area, the Dropfields: docs/FIELD.md ═════════
  'rest-porch': { name: ['The West Porch', '西の軒先', '西门檐下'] },
  'rest-table': { name: ['The Laid Table', '支度のできた食卓', '摆好的桌子'] },

  'foe-shutin': { name: ['The Shut-In', '戸棚ごもり', '关着门的'] },
  'foe-catcher': { name: ['The Catcher', '抱きとめ', '接人的'] },
  'foe-rummager': { name: ['The Rummager', 'かきまわし', '翻东西的'] },
  'foe-household': { name: ['The Household', '一つ屋根', '一家子'] },

  // ───────── Boards that fell from above: polite, unreasonable ─────────
  'board-cup': { text: ['Residents are asked not to keep the same cup for more than a year.', '同じ湯呑みを、一年を越えてお使いにならぬよう', '同一只杯子，请不要用满一年。'] },
  'board-missing': { text: ['If someone is missing, kindly do not ask twice.', 'お姿の見えない方について、二度はお尋ねにならぬよう', '有人不见了，请不要问第二遍。'] },
  'board-morning': { text: ['Good morning. Please be as you were yesterday, or less.', 'おはようございます。本日も、昨日より重くなりませぬよう', '早上好。请和昨天一样，或者更轻。'] },
  // ───────── Written by those who live here ─────────
  'board-shadow': { text: ['When it gets dark over you, step aside.', '頭の上が暗くなったら、よけること', '头顶忽然暗了，就让一让。'] },
  'board-planks': { text: ['Holds a person, or his things. Not both.', '渡れるのは、人か荷物か、どちらか一方に限る', '托得住人，也托得住行李。不能一起。'] },
  'board-ours': { text: ['Occupied. We are only waiting for the walls.', '住んでいます。あとは壁だけです', '有人住。只差墙了。'] },

  // ───────── Looked at ─────────
  'look-chairs': { text: ['Chairs, all over the plain. Every one has been tipped back to look up.', '野いちめんの椅子。どれも、空を見上げる角度に傾けてある。', '满地的椅子。每一把都向后斜着，好抬头看。'] },
  'look-mat': { text: ['A doormat. No door, no wall. It is worn all the same.', '玄関の敷物。扉も壁もない。それでも、擦り切れている。', '一块门垫。没有门，也没有墙。它还是磨破了。'] },
  'look-marks': { text: ['Pencil marks climb the door frame, a little higher every year.\nThey go on past the top, onto a wall that is not here.', '戸口の柱に、背丈のしるし。年ごとに、少しずつ高い。\n上まで来て、その先の壁に続いている。壁は、ここにはない。', '门框上一道道量身高的铅笔印，一年一道。\n画到顶了，又接着画到墙上。墙不在这里。'] },
  'look-table5': { text: ['A table with five legs. None of them was added later.', '脚の五本ある机。あとから継いだ脚は、一本もない。', '一张五条腿的桌子。没有一条是后来加的。'] },
  'look-clocks': { text: ['Nine clocks, all ticking. No two agree, and nobody has set them right.', '時計が九つ。みな動いている。ひとつも合っていないし、合わせた跡もない。', '九座钟都在走，没有两座一样。也没有人去拨。'] },
  'look-plot': { text: ['A plot, fenced off, with a spade standing in it.\nThe ground has never been broken.', '囲いをした一画に、鋤が立ててある。\n土は、一度も掘られていない。', '围好的一块地，插着一把铲子。\n土从来没有动过。'] },
  'look-rope': { text: ['The rope goes all the way up to the city. The knot is down here.\nThere are fresh finger marks on it.', '縄は、上の都まで続いている。結び目は、こちらにある。\n指の跡が、まだ新しい。', '绳子一直通到上面的城。结打在这一头。\n上面有新的手指印。'] },
  'look-wardrobe': { text: ['A wardrobe, empty. The handle has been taken off the front and put on the inside.', '空の衣装戸棚。取っ手が表から外され、内側に付けてある。', '一只空衣柜。把手从外面拆下来，装到里面去了。'] },
  'look-mattress': { text: ['Mattresses, eight deep, just where the shadows fall.\nOnly the top one is clean.', '敷き布団が八枚、影の落ちる所に重ねてある。\nいちばん上の一枚だけ、汚れていない。', '床垫铺了八层，正好在影子落下来的地方。\n只有最上面那一层是干净的。'] },
  'look-wanted': { text: ['"Lost: a small blue cup, chipped, with a bird on it."\nLower down: "Lost: a cup." Lower still: "Lost."', '「探しています。青い小さな湯呑み。縁に欠け、鳥の絵」\n下に「探しています。湯呑み」。さらに下に「探しています」', '“寻物：蓝色小杯子，缺一个口，画着一只鸟。”\n下面一行：“寻物：杯子。”再下面：“寻物。”'] },
  'look-names': { text: ['Names on the door, each in a different hand.\nThey all have the same surname.', '戸口に名前が並ぶ。筆跡は、どれも違う。\n名字は、みな同じだ。', '门上写着一排名字，笔迹个个不同。\n姓都一样。'] },
  'look-seat': { text: ['The table is laid. One chair has been pulled out a little.', '食卓の支度ができている。椅子がひとつ、少しだけ引いてある。', '桌子摆好了。有一把椅子，往外拉开了一点。'] },
  'look-path': { text: ['A path, one person wide. It goes round things, and is straight everywhere else.', '人ひとりぶんの細道。物をよけるほかは、まっすぐ続く。', '一条小路，只有一个人宽。遇到东西就绕，别的地方都是直的。'] },
  'look-bolt': { text: ['The bolt is on this side. It has been wrapped in cloth.', '閂は、こちら側にある。布が巻いてある。', '插销在这一边，上面裹着布。'] },

  // ═════════ The third area, the Pillar: docs/PILLAR.md ═════════
  'rest-foot': { name: ['The Foot of the Pillar', '柱の根もと', '柱脚'] },

  'foe-leaner': { name: ['The Leaner', '肩支え', '顶着的'] },
  'foe-recarver': { name: ['The Recarver', '零刻み', '改零的'] },
  'foe-caller': { name: ['The Caller', '読みあげ', '报数的'] },
  'foe-straightener': { name: ['The Straightener', '歪み直し', '扶正的'] },

  'board-needle': { text: ['The needle is not a subject for conversation.', '針の話は、お控えください', '指针不宜谈论。'] },
  'board-stairs': { text: ['These stairs are level. If you find otherwise, sit down for a while.', 'この階段は水平である。そう思えぬ者は、しばらく休むこと', '楼梯是平的。觉得不平的人，请先坐一会儿。'] },
  'board-call': { text: ['One call to each floor. The call is "As before."', '各階、ひと声ずつ。言葉は「変わりなし」', '每层报一声。报“照旧”。'] },
  'board-west': { text: ['There is nothing outside the west gate. Kindly do not look.', '西門の外には、何もない。見に行かぬこと', '西门外面什么也没有。请不要去看。'] },
  'board-east': { text: ['Lead goes east. People go up.', '鉛は東へ。人は上へ', '铅往东。人往上。'] },

  'look-hollow': { text: ['A small round hollow in the stone, polished by long use. There is nothing in it.', '石の床に、小さな丸いくぼみ。長く使われて光っている。何も、はまっていない。', '石地上一个小圆窝，用得发亮。里面什么也没有。'] },
  'look-noughts': { text: ['A nought, struck out. Beside it a nought, struck out.', '零。消してある。となりに、零。消してある。', '一个零，划掉了。旁边一个零，也划掉了。'] },
  'look-newest': { text: ['A nought. The stone dust under it has not been swept up yet.', '零。下に落ちた石の粉は、まだ掃かれていない。', '一个零。底下的石粉还没有扫。'] },
  'look-props': { text: ['Wooden props, dozens of them, set against the needle. Every one has snapped.', '針に当てた木のつっかい棒が、何十本も。一本残らず、折れている。', '几十根木撑，顶在针上。没有一根不是断的。'] },
  'look-feet': { text: ['Two rows of hollows in the floor, deepest at the toes.', '床に、足の形のくぼみが二列。つま先のほうが、深い。', '地上两排脚印形的坑，脚尖那一头最深。'] },
  'look-rail': { text: [
    'A note under a stone. "The railing ends here. For whoever comes next, and for myself."',
    '石の下に、書き置き。「手すりは、ここまで。次に来る方へ。それから、自分へ」',
    '石头下压着一张纸：“栏杆到这里就没有了。写给下一位，也写给我自己。”',
  ] },
  'look-stairs': { text: [
    'Behind the door, stalls are being set up. People live in there.\nThey have not opened yet today.',
    '扉の向こうで、店を並べる音がする。人が住んでいる。\n今日は、まだ開けていないだけだ。',
    '门里面有人在摆摊，听得见推车声、敲锅声。里面住着人。\n只是今天还没有开门。',
  ] },
  'look-corner': { text: ['Buttons, a pencil, three marbles. They have all ended up in the same corner.', '釦、鉛筆、ビー玉が三つ。みな、同じ隅に寄っている。', '扣子、铅笔、三颗玻璃珠，都在同一个墙角里。'] },
  'look-wedges': { text: ['A chip of wood under the bowl. Bricks under two legs of the bed.', '椀の下に、木の切れ端。寝台の脚の二本には、煉瓦。', '碗底垫着木片，床有两只脚垫着砖。'] },

  // ═════════ The fourth area, Morning Scale Street: docs/STREET.md ═════════
  'rest-gatehouse': { name: ['The Gatehouse', '門楼', '门楼'] },
  'rest-corner': { name: ['The Windy Corner', '風の角', '风口'] },
  'foe-weigher': { name: ['The Morning Weigher', '朝の取り立て人', '收早秤的'] },
  'foe-underfloor': { name: ['The Underfloor', '床下', '压在底下的'] },
  'foe-hungout': { name: ['The Hung-Out', '吊り干し', '晾着的'] },
  'board-daily': { text: ['Every morning, with both feet. Shoes may be kept on.', '毎朝、両足で乗ること。履物はそのままでよい', '每天早上，双脚站上来。鞋可以不脱。'] },
  'board-hems': { text: ['Hems wider than two fingers will be opened.', '指二本より広い裾は、その場でほどく', '衣摆宽过两指的，当场拆开。'] },
  'board-bell': { text: ['After the bell, nobody is asleep.', '鐘のあとは、眠っている者はいない', '铃响以后，没有人在睡觉。'] },
  'board-chute': { text: ['For weight only. Residents take the stairs.', '重みに限る。住民は、階段をお使いください', '只送重量。居民请走楼梯。'] },
  'look-lowstep': { text: ['Nine steps down to this door.\nThe first is worn hollow. The last still has sawdust on it.', 'この戸までは、下り九段。\nいちばん上は、すり減ってくぼんでいる。いちばん下には、まだ木くずがついている。', '往下九级，才到这家的门口。\n最上面一级磨凹了。最下面一级还沾着木屑。'] },
  'look-lasts': { text: ['Wooden lasts in a row, from the length of a palm to that of a grown man\'s foot.\nOn every pair the big toe bends inwards in the same way.', '靴の木型が並んでいる。手のひらほどのものから、大人の足ほどのものまで。\nどの一足も、親指の曲がり方が同じだ。', '一排木头鞋楦，从巴掌长，到大人的脚那么长。\n每一双的大脚趾，都往里弯得一模一样。'] },
  'look-rings': { text: ['Seven rings, worn into the table by seven bowls.\nOne is twice as deep as the others.', '机に、椀の跡が七つ。\nひとつだけ、ほかの倍も深い。', '桌面上磨出了七个碗印。\n有一个，比别的深一倍。'] },
  'look-doorscale': { text: ['Every door has its scale.\nThere is nothing on this one. The needle sits a hair to one side.', 'どの戸口にも、秤がある。\nこの秤には、何も載っていない。針は、髪一本ぶん寄っている。', '家家门口都有一杆小秤。\n这一杆上什么也没有，针偏着一根头发。'] },
  'look-horn': { text: ['A brass horn, as large as a door. Every morning it says the same thing.\n"Will someone go and set the scale level."', '戸ほどもある、真鍮の喇叭。毎朝、同じことを言う。\n「誰か、秤を水平にしに行ってください」', '一只铜喇叭，有一扇门那么大。每天早上说同一句话。\n“谁去把秤放平。”'] },
  'look-takeall': { text: ['"Take it all."\nA stone holds the paper down. It has been washed.', '「ぜんぶ、持っていって」\n紙の上に、石がひとつ。洗ってある。', '“都拿去吧。”\n纸上压着一块石头，是洗过的。'] },
  'look-landgate': { text: ['A gate as wide as the street, with a threshold and a bell.\nOutside there is nothing to stand on.', '通りと同じ幅の門。敷居も、呼び鈴もある。\n外には、立つところがない。', '一扇和街一样宽的大门，有门槛，也有门铃。\n外面没有地方可以站。'] },
  'look-cable': { text: ['A rope as thick as an arm comes in through the roof.\nThe floor below it is strewn with straw, as if for somebody to land on.', '腕ほどの太さの綱が、屋根から入ってきている。\nその下に、藁が敷いてある。誰かが降りてくるかのように。', '一根胳膊粗的绳子，从屋顶上穿进来。\n底下铺着稻草，像是等着谁落下来。'] },
  'look-window': { text: ['A window with no house across from it.\nThe sill is polished, as if people had leaned here to talk across.', '向かいに家のない窓。\n窓の台は磨かれている。ここに寄りかかって、向こうと話していたかのように。', '一扇窗，对面没有人家。\n窗台磨得很亮，像常有人靠在这里，和对面说话。'] },

  // ═════════ The fifth area, the Cold Foundry: docs/FOUNDRY.md ═════════
  'rest-well': { name: ['Halfway Down the Well', '井戸の中ほど', '井腰'] },
  'foe-ladler': { name: ['The Ladler', '鉛すくい', '舀铅的'] },
  'foe-miscast': { name: ['The Miscast', '鋳そこない', '不成形的'] },
  'foe-trimmer': { name: ['The Trimmer', '縁とり', '修边的'] },
  'foe-striker': { name: ['The Two Strikers', '相槌', '对锤的'] },
  'board-square': { text: ['Square ones only. All others go back in the pool.', '四角いものに限る。ほかは、池へ戻すこと', '只收方的。不方的，放回池里。'] },
  'board-dots': { text: ['One dot for each casting. Do not count aloud.', '鋳直すたびに、点をひとつ。声に出して数えないこと', '重铸一遍，敲一个点。不要数出声。'] },
  'board-chain': { text: ['Look down before you pull.', '引く前に、下を見ること', '拉链子以前，先看下面。'] },
  'board-pier': { text: ['The ship is always there. Push.', '船は、いつもいる。押すこと', '船一直都在。只管推。'] },
  'look-shelf1': { text: ['Six things cast in lead. A window half open. A dog lying down. A jug.\nAn umbrella. A chair. A stretch of road with a bend in it.', '鉛の鋳物が六つ。半分開いた窓。伏せた犬。水差し。\n傘。椅子。曲がり角のある、道ひと切れ。', '六件铅铸的东西。半开的窗。趴着的狗。水壶。\n伞。椅子。一段有拐弯的路。'] },
  'look-shelf3': { text: ['Six things cast in lead.\nThe second may be a dog.', '鉛の鋳物が六つ。\n二つめは、たぶん、犬だ。', '六件铅铸的东西。\n第二件，大概是一条狗。'] },
  'look-shelf5': { text: ['Six blocks of lead.', '四角い鉛が六つ。', '六块方铅。'] },
  'look-gap': { text: ['One place on the shelf is empty.\nThere is dust to the left of it and to the right.', '棚に、ひとつぶんの空きがある。\n右にも左にも、埃が積もっている。', '架子上空着一格。\n左边右边都积了灰。'] },
  'look-makeup': { text: ['A row of moulds, each as small as a grain of rice. "To make up the difference."\nThere is nothing in any of them.', '米粒ほどの鋳型が、一列。「不足を補う分」とある。\nどれも、空のままだ。', '一排模子，个个小得像米粒，刻着“补差”。\n里面全是空的。'] },
  'look-block': { text: ['The block between the two of them.\nIt could not be any squarer.', '二人のあいだにあった鉛。\nこれ以上は、四角くならない。', '两个人中间的那块铅。\n早就方得不能再方了。'] },
  'look-back': { text: ['A hollow in the wall, twice as broad as any man.\nTwo small ones in the floor, where the heels were.', '壁に、大きなくぼみ。人ふたりぶんの幅がある。\n床にも、小さいのが二つ。かかとの跡だ。', '墙上磨出一个窝，有两个人那么宽。\n地上还有两个小的，是脚跟。'] },
  'look-grooves': { text: ['Two grooves in the stone, deep enough to hide a foot.\nThey run straight on. The floor stops first.', '石に、溝が二本。足が隠れるほど深い。\nまっすぐ続いている。床のほうが、先に終わる。', '石地上两道槽，深得埋得住脚。\n槽一直往前。地先完了。'] },

  // ═════════ The sixth area, the Low Pan: docs/LOWPAN.md ═════════
  'rest-mooring': { name: ['The Mooring Gate', '舫いの門', '泊门'] },
  'rest-wellhead': { name: ['The Wellhead', '井戸端', '井台'] },
  'foe-paving': { name: ['The Paving', '敷かれたもの', '垫着的'] },
  'foe-turntaker': { name: ['The Turn-Takers', '代わりばんこ', '轮着背的'] },
  'foe-sunk': { name: ['The Sunk', '沈んだ手', '陷着的'] },
  'foe-allbearer': { name: ['The Bearer of All', '肩代わり', '替众人背的'] },
  'board-mooring': { text: ['The Low Pan is not sinking. Everything else is rising.', '下の皿は沈んでいない。よそが上がっているのである', '低盘没有往下沉。是别处在往上升。'] },
  'board-roof': { text: ['Kindly wipe your shoes. You are on somebody\'s roof.', '履物をぬぐってください。ここは、よその家の屋根です', '请擦干净鞋底。这里是别人家的屋顶。'] },
  'board-props': { text: ['Do not lean on anything.', '何にも寄りかからないこと', '什么都不要靠。'] },
  'board-load': { text: ['Set it down here. There is no need to thank anybody.', 'ここに下ろすこと。礼には及ばない', '放在这里就好。不必道谢。'] },
  'look-root': { text: ['A slab of stone, set upright. It does not move.\nMud has come in underneath and dried.', '石の板が、立ててある。押しても動かない。\n下の隙間から泥が入って、乾いている。', '一块竖着的石板，推不动。\n底下的缝里进来过泥，已经干了。'] },
  'look-pane': { text: ['A window in the ground. The glass is clean.\nIt has been wiped from the other side.', '地面に窓がある。硝子は、きれいだ。\n拭いてあるのは、向こう側だ。', '地上有一扇窗，玻璃很干净。\n是从底下那一面擦的。'] },
  'look-halfdoor': { text: ['The upper half of a door.\nThe bell pull hangs at the height of a shin.', '戸の、上半分。\n呼び鈴の紐が、すねの高さに下がっている。', '一扇门，只露出上半截。\n门铃的绳子，垂在小腿那么高。'] },
  'look-layers': { text: ['A post on a slab. The slab on a roof.\nThe roof on a post.', '柱の下に、敷石。敷石の下に、屋根。\n屋根の下に、柱。', '柱子下面是石板。石板下面是屋顶。\n屋顶下面是柱子。'] },
  'look-swept': { text: ['A bare patch, large enough for one to sit.\nIt has been swept.', 'ひとり座れるほどの、空いた場所。\n掃いてある。', '空着的一小块地，坐得下一个人。\n扫过。'] },
  'look-nolist': { text: ['No names on this wall, and no sums.\nA piece of chalk lies ready. It has never been used.', 'この壁には、名前も、数もない。\n白墨がひとつ置いてある。使った跡はない。', '这面墙上没有名字，也没有数目。\n粉笔倒是备着一支，没有用过。'] },
  'look-oldcast': { text: ['Things cast in lead. A window. A dog. A jug.\nThere is one dot under each.', '鉛の鋳物。窓。犬。水差し。\n裏の点は、どれも、ひとつだけ。', '铅铸的东西。窗。狗。水壶。\n底下都只有一个点。'] },
  'look-firstlead': { text: ['The lowest piece of lead in the pan. It is small and round.\nIt bears no stamp.', '皿のいちばん底にある鉛。小さくて、丸い。\n刻印はない。', '盘底最下面的一块铅，又小又圆。\n没有戳记。'] },
};
export default places;
