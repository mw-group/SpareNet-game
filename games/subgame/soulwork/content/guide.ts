// What the lamplighter says (docs/GUIDE.md, words by 04 and 09). Every text is [English, Japanese, Chinese]. guide.ts chooses, play.ts shows.
// Nobody says who she is, and she does not either.
//
// `talks`: from the top, the first one that fits and was not had; its id is then put into `deeds.done`. All conditions that are written must hold:
//   after   a mark in `deeds.done`: a boss, a door, a thing, a talk        at     at this rest point        area   in this area
//   by      what killed him last: a foe's kind, or 'fall'                  deaths he has died so often      lamps  so many lamps burn
//   carries he has weight on him   pressed  over the limit   empty  none at all   road  he has laid down more at once than a point costs
type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string; at?: string; area?: string; by?: string; deaths?: number; lamps?: number; carries?: true; pressed?: true; empty?: true; road?: true; lines: Words[] }

/** In passing, the first time he comes near the first lamp, and when it burns. */
const meet: Words[] = [
    ['Your feet reach the ground.', 'あなた、足が地につくのね。', '你的脚，踩得到地。'],
    ['Light the lamp, so that I can see you when you come floating.', '灯をつけて。あなたが浮いてきたら、見えるように。', '把灯点上。你飘起来，我才看得见。'],
  ];
const lit: Words[] = [
    ['The ones ahead have stones tied to their feet.', 'この先の者は、足に石をつないでいる。', '前面那几个，脚上拴着石头。'],
    ['They are slowest when the stone comes down. Wait for that.', '石が落ちたとき、いちばん遅い。それまで待って。', '石头落地的那一下最慢。等到那时候。'],
  ];
/** She hands him the flask, as soon as the first lamp burns and before the stones are spoken of. */
const flask: Words[] = [
    ['Here. Stand it under the lamp, and it fills by itself.', 'はい、これ。灯の下に置けば、ひとりでに満ちるの。', '给你。放在灯底下，自己会满。'],
    ['Drink when it hurts. Until then, keep it.', '痛くなったら、飲んで。それまでは、とっておいて。', '疼了再喝。不疼，先留着。'],
  ];
/** What he brings for the flask: once, whatever it is, then to each kind its first line once and the others by turns, and the last when no more goes in. */
const took: Words = ['I am not always here, and still you kept it for me.', 'いつもいるとは限らないのに。持っていてくれたの。', '我不一定在的。你还一直带着。'];
const takes: Record<'more' | 'better', { first: Words; then: Words[]; last: Words }> = {
  more: {
    first: ['Hold the flask. One knot, one mouthful more.', '瓶を持っていて。結び目ひとつで、ひと口ふえる。', '瓶子拿着。打一个结，多一口。'],
    then: [
      ['Lend me a finger. Press here.', '指、貸して。ここを押さえて。', '手指借我。按住这里。'],
      ['I tie them tight.', 'きつく結んでおくね。', '我打得很紧。'],
      ['Somebody tied this before. It knows the way.', '前にも結んだことのある紐。くせがついている。', '这绳子从前打过结，自己会往那边弯。'],
    ],
    last: ['There is no room for another knot.', 'もう、結ぶところがない。', '没有地方再打结了。'],
  },
  better: {
    first: ['A little salt. It will stay with you longer.', '塩を少し。そのほうが、体に残るの。', '放一点盐。喝下去，留得住。'],
    then: [
      ['Do not lick it.', 'なめないで。', '别舔。'],
      ['It melts slowly. Wait.', 'ゆっくり溶けるの。待って。', '化得慢，等一等。'],
      ['This one is old. Hardly any taste left.', 'これは古い塩。もう、あまり味がしない。', '这块很旧了，不怎么咸。'],
    ],
    last: ['Any more, and it would be bitter.', 'これ以上は、苦くなる。', '再放就苦了。'],
  },
};
/** In passing, when he wakes at her lamp, from so many deaths on. */
const woke: [deaths: number, line: Words][] = [
  [1, ['Got you. A little higher and I could not have reached.', 'つかまえた。もう少し高かったら、届かなかった。', '抓住了。再高一点，我就够不着了。']],
  [3, ['The wind did not take you. That was luck.', '風に連れていかれなかったのね。運がいい。', '没让风带走。算你走运。']],
  [7, ['I know you by the way you float now.', '浮いて帰ってくる姿、もう覚えた。', '你飘回来的样子，我认得了。']],
  [15, ['Sit a while. The lamp is in no hurry.', '少し座っていって。灯は、急かさないから。', '在这儿坐一会儿。灯不催人。']],
  [30, ['I used to count. Now I only catch.', '数えていたの。もうやめた。受けとめるだけ。', '我数过。后来不数了，只管接。']],
];
const lies: Words = ['Your weight still lies where you fell.', 'あなたの重みは、まだ、倒れたところにある。', '你的重量，还在倒下的地方。'];
const ship: Words = ['Over in the Cold Foundry, somebody is still waiting for a ship.', '冷たい鋳場で、まだ船を待っている人がいるの。', '冷铸坊那边，还有人在等船。'];
const basket: Words = ['There is a basket by the great rope in the Dropfields. It only lifts the light.', '落とし野の太い綱のそばの籠、軽い人しか上げないの。', '坠物原的大绳子旁边有只篮子，只提得动轻的人。'];
const talks: Talk[] = [
  // He has thrown down one of the great ones. The weight may be gone from him by now, so she speaks of what she heard as he came.
  { id: 'guide-swallower', after: 'gate-swallower', lines: [
    ['The great scale moved. The cord gave me a tug.', '大秤が動いた。紐が、わたしを引いた。', '大秤动了。绳子把我拽了一下。'],
    ['Of all you came carrying, one part was still warm.', 'あなたが抱えてきたなかに、まだ温かいのが、ひとつあった。', '你带过来的里面，有一份是温的。'],
    ['The others are all cold. Only that one.', 'ほかは、みんな冷たい。温かいのは、それだけ。', '别的都凉。就那一份。'],
    ['Your hands smell of lead. Wash them before you eat.', '手が鉛くさい。洗ってから、食べに行きなさい。', '你手上全是铅味。先洗手，再去吃饭。'],
  ] },
  { id: 'guide-household', after: 'field-household', lines: [
    ['At night there used to be the sound of chairs over there.', '前は、夜になると椅子の音がしたの。', '从前夜里，那边总有椅子响。'],
    ['Not last night. I listened until it was light.', 'ゆうべは、しなかった。明るくなるまで、耳をすませていたのに。', '昨晚没有。我听到天亮。'],
    ['Several people are in what you brought from there. They will not come apart.', 'そこから持ってきたのは、ひとりぶんじゃない。何人もいて、離れないの。', '你从那边带来的一份，里面有好几个人。分不开。'],
    ['Leave them so. They like it crowded.', 'そのままにしてあげて。狭いのが、いいみたい。', '别去分。他们喜欢挤着。'],
  ] },
  { id: 'guide-straightener', after: 'pillar-straightener', lines: [
    ['Nobody draws the line any more.', 'もう、線を引く人はいない。', '没有人再画线了。'],
    ['You came down those stairs leaning. Did you know?', '階段を、傾いて下りてきたのよ。気がついていた？', '你刚才是斜着走下来的。自己没觉得吧。'],
    ['The part you brought from up there will not lie flat.', '上から持ってきたぶんが、どうしても平らにならないの。', '上面带下来的那一份，怎么也放不平。'],
    ['One can stand crooked. You do.', '傾いたままでも、立てるのね。あなたを見ていて、そう思う。', '歪着也能站。我看你就是。'],
  ] },
  // How he died last.
  { id: 'guide-allbearer', after: 'low-bearer', lines: [
    ['The great scale went a long way. I held on to the lamp.', '大秤が、大きく動いた。灯に、しがみついていたの。', '大秤走了好大一段。我抱着灯，没松手。'],
    ['The white end hangs lower now.', '白いほうが、低くなったの。', '白的那边，低下来了。'],
    ['Beside the great rope in the Dropfields, a basket has come down.', '落とし野の太い綱のそばに、籠がひとつ、下りてきている。', '坠物原的大绳子旁边，垂下来一只篮子。'],
    ['What you brought was not one part. There were many.', 'あなたが持ってきたのは、ひとつじゃなかった。たくさん。', '你带来的不是一份，是很多份。'],
    ['All neatly stacked. A careful person.', 'どれも、きちんと積んであった。ていねいな人ね。', '码得整整齐齐。是个仔细的人。'],
  ] },
  { id: 'guide-gatherer', after: 'high-gatherer', lines: [
    ['It is level. My lamp hangs straight, for once.', '水平になった。灯が、はじめてまっすぐ下がっている。', '平了。我的灯头一回挂得直。'],
    ['The topmost door on Morning Scale Street was always barred.', '朝秤通りのいちばん上の戸は、ずっと閂がかかっていた。', '早秤街最高的那扇门，一直闩着。'],
    ['When the scale came level, I heard the bar drop.', '水平になったとき、閂の落ちる音がしたの。', '秤平的时候，我听见那边门闩掉了。'],
    ['There was rope in what you brought. Every end was tied off.', 'あなたが持ってきたなかに、綱があった。端は、ぜんぶ留めてあった。', '你带来的里面有绳子。绳头全都系好了。'],
    ['One person should not have to hold that many.', 'あんなに、ひとりで持つものじゃない。', '一个人，不该拉那么多根。'],
  ] },
  { id: 'guide-by-fall', by: 'fall', lines: [
    ['You fell. I heard the wind change its tune.', '落ちたのね。風の音が、変わったもの。', '你是掉下去的。我听见风换了个声音。'],
    ['I like to look down from the edge too. But I have a cord, and you have none.', 'わたしも、端から下をのぞくのが好き。でも、紐がある。あなたにはない。', '我也爱站在边上往下看。可我有绳子，你没有。'],
    ['Next time you come to an edge, stop one step before it.', '次に端まで来たら、一歩手前で止まって。', '下次走到边上，早一步停下来。'],
  ] },
  { id: 'guide-by-tethered', by: 'tethered', lines: [
    ['The tethered. They swing the stone, and the stone takes them along.', '石をつないだ者ね。石を振ると、体のほうがついていくの。', '是拴脚的吧。他们抡的是石头，跟着走的是人。'],
    ['Wait for it to drop. It lies there a good while before they can lift it.', '落ちるのを待って。持ち上げるまで、ずいぶんかかる。', '等石头落地。要好一会儿，他们才提得起来。'],
    ['Strike once then, or twice. Not a third time.', 'そのあいだに一度か、二度。三度目は、欲ばり。', '趁那时候砍一下，两下。第三下就贪了。'],
  ] },
  { id: 'guide-by-bearer', by: 'leadback', lines: [
    ['There is lead all over that back. You could strike it until evening.', 'あの背中は、ぜんぶ鉛。夕方まで斬っても、だめ。', '背铅的，后背全是铅。砍到天黑也没有用。'],
    ['Let him swing at nothing. The lead pulls him over.', '空振りさせて。鉛が、勝手に引き倒すから。', '让他抡个空。铅自己会把他拽倒。'],
    ['What one carries shows when one falls.', '何を背負っているかは、転んだときにわかる。', '背着什么，摔倒的时候才看得出来。'],
  ] },
  { id: 'guide-by-hookhand', by: 'hookarm', lines: [
    ['Got hooked? The hook flies straight.', '引っかけられた？　鉤は、まっすぐ飛んでくる。', '让钩子钩着了？钩子是直着飞过来的。'],
    ['One step to the side, and it goes past.', '横に一歩で、通りすぎる。', '往旁边走一步，它就过去了。'],
    ['Knock it back, if you dare. Then he is the one who gets dragged.', 'こわくなければ、弾き返して。引きずられるのは、向こうになる。', '不怕的话，把钩子弹回去。那就是他被拖过来。'],
  ] },
  { id: 'guide-by-swallower', by: 'swallower', lines: [
    ['The swallower stands up tall before it falls on you. Step away.', '分銅呑みは、背を伸ばしたら、倒れこんでくるの。よけて。', '吞砝码的一挺直，就要压下来。让开。'],
    ['When its head goes back, it is about to spit. Stay close to its feet.', '頭をそらしたら、吐くの。足もとへ寄って。', '头往后仰，是要吐。贴着它的脚。'],
    ['Once it is empty, it floats. Watch the shadow on the ground.', '吐ききると、浮きあがる。地面の影を見て。', '吐空了，它会飘。看地上的影子。'],
  ] },
  { id: 'guide-by-catcher', by: 'catcher', lines: [
    ['The catcher cannot see you. He only listens.', '抱きとめる人は、あなたが見えないの。聞いているだけ。', '接人的看不见你。他只会听。'],
    ['Whatever comes from above, he takes for the one he waits for.', '上から来るものは、なんでも、待っていた人だと思うの。', '从上面来的，他都当是等的那个人。'],
    ['Throw him something. He will catch that too.', '何か投げてみて。それも、抱きとめるから。', '扔一样东西过去，他也接。'],
  ] },
  { id: 'guide-by-shutin', by: 'shutin', lines: [
    ['So many wardrobes, and one that is not quite shut.', 'あんなに戸棚があって、ひとつだけ、閉まりきっていない。', '那么多柜子，就一只没有关严。'],
    ['Do not strike the doors. Wait until they open.', '戸を斬ってもだめ。開くまで待って。', '别砍柜门。等它自己开。'],
    ['Or strike it from behind. It falls on its face, and takes long to get up.', 'それか、後ろから斬って。前へ倒れて、起きるのに長くかかる。', '要不就绕到背后砍一刀。它往前扑倒，爬起来要很久。'],
  ] },
  { id: 'guide-by-rummager', by: 'rummager', lines: [
    ['It never meant to hit you. It throws things behind it, and there you stood.', 'あなたを狙ったんじゃないの。後ろへ放った先に、あなたがいた。', '翻东西的不是要打你。它往后扔，你正好站在后面。'],
    ['Strike the bundle on its back.', '背中の包みを、狙って。', '打它背上那包。'],
    ['When that bursts, it sits down and sorts it all again. It has no time for you.', '包みが破けると、座りこんで、また選り分ける。あなたどころじゃなくなる。', '包一散，它就坐下来从头拣，顾不上你了。'],
  ] },
  { id: 'guide-by-leaner', by: 'leaner', lines: [
    ['The one who pushes cannot stop.', '肩で押してくる人は、自分では止まれないの。', '顶着的，自己停不下来。'],
    ['Wait until he comes. Then step aside, and let him have the wall.', '走りだすのを待って、よけて。あとは、壁に譲ってあげて。', '等他冲起来，你再让开，让他去顶墙。'],
    ['Carry a lot, and he can hardly move you. But then there are the stairs.', '重くしていれば、押されにくい。そのかわり、階段がつらい。', '身上沉一点，他就推不动你。可是上楼梯也累。'],
  ] },
  { id: 'guide-by-recarver', by: 'recarver', lines: [
    ['The one with the chisel draws first. Then he strikes.', 'のみを持つ人は、先に線を引く。それから打つの。', '拿凿子的先画线，再下手。'],
    ['Do not look at him. Look at the line.', '人を見ないで。線を見て。', '别看他，看线。'],
    ['He depends on a rope, as I do. A bit of lead, well thrown, and he is down.', 'わたしと同じで、綱だけが頼り。鉛くずをうまく当てれば、落ちる。', '他和我一样，全靠绳子。碎铅打中了，他就掉下来。'],
  ] },
  // What she sees of the weight on him.
  { id: 'guide-by-weigher', by: 'weigher', lines: [
    ['The one with the hand scale weighs first and strikes after.', '手秤を持った者は、まず量って、それから打つの。', '收早秤的先称人，再打人。'],
    ['Set down what you carry. It bends to weigh the heap, and does not look at you.', '持っているものを置いて。山のほうを量ろうとかがむから、あなたを見なくなる。', '把身上的放在地上。它弯腰去称，就不看你了。'],
    ['Go past with nothing, and it nods.', '何も持たずに通れば、うなずいてくれる。', '空着走过去，它还会点头。'],
  ] },
  { id: 'guide-by-underfloor', by: 'underfloor', lines: [
    ['Under the boards they see nothing. They hear the boards.', '床の下からは、見えないの。板の音を聞いている。', '地板底下看不见你。它听的是板子。'],
    ['Tread lightly, and nobody is at home.', '軽く歩けば、留守のまま。', '走轻一点，就当家里没有人。'],
    ['When the hand has missed, it lies there a while. Strike the hand.', '手は、つかみそこねると、しばらく板の上にある。そこを。', '手抓空了，会在板上趴一会儿。砍那只手。'],
  ] },
  { id: 'guide-by-hungout', by: 'hungout', lines: [
    ['They cannot leave the line they hang on.', '吊られている綱からは、離れられないの。', '晾着的，离不开那根绳子。'],
    ['Stand between two lines, and they cannot reach.', '綱と綱のあいだに立てば、届かない。', '站在两根绳子中间，它够不着。'],
    ['One heavy blow cuts the line. What comes down after that is only clothes.', '重い一撃で、綱が切れる。そのあと下りてくるのは、ただの服。', '重重砍一下，绳子就断。飘下来的，只是一身衣服了。'],
  ] },
  { id: 'guide-by-ladler', by: 'ladler', lines: [
    ['Once it has emptied the ladle, it has to go back to the pool.', '柄杓を空けたら、池まで汲みに戻るの。', '泼完那一勺，它得回池边去舀。'],
    ['On the way the ladle is empty.', '戻るあいだ、柄杓は空。', '路上，勺是空的。'],
    ['Walk with it. Do not let it arrive.', 'ついて行って。たどり着かせないで。', '跟上去。别让它走到。'],
  ] },
  { id: 'guide-by-miscast', by: 'miscast', lines: [
    ['Break it, and it stands up again as something else.', '崩しても、別の形でまた立ちあがる。', '打散了，它换个样子再站起来。'],
    ['While it lies about, there is a small bright piece in the middle.', '散らばっているとき、真ん中に、小さく光るところがある。', '散开的时候，中间有一小块亮的。'],
    ['Strike that. The rest is only lead.', 'そこを。ほかは、ただの鉛。', '打那一块。别的都只是铅。'],
  ] },
  { id: 'guide-by-trimmer', by: 'trimmer', lines: [
    ['The one who trims cannot bear anything that sticks out.', '縁を切りそろえる者は、はみだしたものが、がまんできないの。', '修边的，见不得有东西多出来。'],
    ['Hold up a shield, and it goes for the shield. Keep your arms in.', '盾を上げれば、盾を切りにくる。腕は、引いておいて。', '你举着盾，它就剪盾。把手收起来。'],
    ['Lead on your legs? Let it trim you.', '足に鉛がついた？　なら、切ってもらえばいい。', '腿上沾了铅？那就让它来剪。'],
  ] },
  { id: 'guide-by-striker', by: 'striker', lines: [
    ['Those two strike in turn, and never lose the beat. Listen.', 'あの二人は、かわるがわる打つ。拍子は乱れない。聞いて。', '那两个一人一下，拍子从来不乱。听。'],
    ['Turn one hammer aside, and the other comes down on its back.', '片方の槌をはじけば、もう片方が、その背中に落ちる。', '弹开一把锤，另一把就落在它背上。'],
    ['When one is gone, the other goes on. It is only keeping time.', 'ひとりになっても、打ちつづける。拍子を取っているだけ。', '少了一个，另一个还在打。它只是在数拍子。'],
  ] },
  { id: 'guide-by-paving', by: 'paving', lines: [
    ['One slab in the road stands a finger higher. No dust in its cracks.', '道の石板が一枚、指一本ぶん高い。隙間に、埃がない。', '路上有块石板，高出一指，缝里没有灰。'],
    ['It gets up when somebody light steps on it.', '軽い人が踏むと、起きあがるの。', '轻的人踩上去，它会站起来。'],
    ['Carry enough, and it cannot. Then stay where you are.', '重ければ、起きられない。そのまま、踏んでいて。', '身上够重，它就起不来。踩着别动。'],
  ] },
  { id: 'guide-by-turntaker', by: 'turntaker', lines: [
    ['What comes along so bent is two people. Count both.', '背負って歩いてくるのは、ふたり。両方、数えて。', '背着走来的，是两个人。两个都要数。'],
    ['When the lower one is done, it kneels, and they change.', '下のほうが力つきると、膝をついて、入れかわる。', '底下的没力气了，就跪下来，两个人换。'],
    ['After that it is slower, and heavier.', 'そのあとは、遅くて、重い。', '换过以后，走得慢，也更重。'],
  ] },
  { id: 'guide-by-sunk', by: 'sunk', lines: [
    ['A ripple in the lead, coming your way: that is a hand.', '鉛に波が立って、こちらへ来たら、それは手。', '铅面上一道波纹朝你来，那是手。'],
    ['If you are light, it pulls you down. If you are heavy, you pull it out.', '軽ければ、引きこまれる。重ければ、引きあげてしまう。', '你轻，它把你拉下去。你重，就把它带出来了。'],
    ['It cannot leave the lead. Stone is safe.', '鉛の外へは出られない。石の上なら、平気。', '它离不开铅。站在石头上就没事。'],
  ] },
  { id: 'guide-by-inverted', by: 'inverted', lines: [
    ['It is above you. Watch the floor: the shadow stops first.', '頭の上にいるの。床を見て。先に、影が止まるから。', '它在你头顶上。看地，影子会先停住。'],
    ['Where there is no ceiling, it has nothing to hold on to.', '天井のない所では、つかまるものがない。', '没有天花板的地方，它抓不住东西。'],
  ] },
  { id: 'guide-by-sweeper', by: 'sweeper', lines: [
    ['The board does not hurt. What lies behind you does.', '板は、痛くないの。こわいのは、あなたの後ろ。', '板子不疼。要当心的是你背后。'],
    ['It has to pull the board back. That takes a while.', '押したあと、板を引き戻すのに時間がかかる。', '推完了，它要把板子收回来，慢得很。'],
  ] },
  { id: 'guide-by-knotter', by: 'knotter', lines: [
    ['A slack rope cannot be cut. Walk until it is tight.', 'たるんだ綱は、切れない。張るまで歩いて。', '绳子松着砍不断。走到它绷直。'],
    ['Then strike once, hard.', 'そこで、一度、強く。', '然后重重砍一下。'],
  ] },
  { id: 'guide-by-listener', by: 'listener', lines: [
    ['The one with its ear to the iron is listening. Keep to the felt.', '鉄に耳をあてた者は、音を聞いているの。毛氈の上を歩いて。', '耳朵贴着铁的，听的是响声。走毡子上。'],
    ['Come up to it quietly, and there is nothing it can do.', 'そっとそばまで行けば、もう何もできない。', '轻轻走到它跟前，它就没办法了。'],
  ] },
  { id: 'guide-by-linked', by: 'linked', lines: [
    ['Those who hold hands lift you if you are light. If you are heavy, you bring them down.', '手をつないだ者たちは、あなたが軽ければ引きあげる。重ければ、落ちてくる。', '手拉着手的，你轻就提你上去，你重就被你拽下来。'],
    ['Where they set you down, look about you.', '下ろされた所で、まわりを、よく見て。', '把你放下的地方，四处看看。'],
  ] },
  { id: 'guide-by-scraper', by: 'scraper', lines: [
    ['In the red dust, it cannot see you either.', '赤い粉の中では、向こうも、あなたが見えていない。', '红粉里面，它也看不见你。'],
    ['The bag is on its back.', '粉の袋は、背中にある。', '粉袋子在它背上。'],
  ] },
  { id: 'guide-by-unsettled', by: 'unsettled', lines: [
    ['The one that cannot lie still only wants something heavy on top of it.', '眠れない者は、重いものに乗っていてほしいだけなの。', '躺不住的，只是想有个重的压着。'],
    ['You can also let it sleep.', 'そのまま、寝かせておいてもいい。', '也可以让它睡。'],
  ] },
  { id: 'guide-by-planted', by: 'planted', lines: [
    ['The one planted in the ground: set a little weight down in front of it.', '土に植わった者には、目の前に、重みを少し置いてあげて。', '栽在土里的，在它面前放下一点重量。'],
    ['It will keep still after that.', 'そうすれば、もう動かないから。', '它就不再动了。'],
  ] },
  { id: 'guide-by-copyist', by: 'copyist', lines: [
    ['Wet ink is slippery. Wait until it is dry.', '濡れた墨は、すべるの。乾くまで待って。', '湿的墨会滑。等它干。'],
    ['When a page is done, it stops to blow on it.', '一枚書き終えると、手を止めて、吹いて乾かす。', '写完一张，它会停下来吹一吹。'],
  ] },
  { id: 'guide-pressed', pressed: true, lines: [
    ['You are bending the lamp cord.', '灯の紐が、たわんでいる。', '灯绳都让你压弯了。'],
    ['You take one step, and the floor answers twice.', 'あなたが一歩あるくと、床が二度鳴るの。', '你走一步，地上响两声。'],
    ['Take it in, or set it down. But do not walk out like this.', '身に沈めるか、置くかして。そのまま行かないで。', '沉进身体，或者放下来。别这样走出去。'],
  ] },
  { id: 'guide-lay', carries: true, lines: [
    ['I can hear you walk now. Too heavy, and you will not roll far.', '足音がするようになったね。重いと、遠くへは転がれない。', '你走路有声音了。太沉，就滚不远。'],
    ['You may set it down. It does not run away.', '地面に置いてもいい。逃げたりしないから。', '放在地上也行。它不会自己跑掉。'],
    ['One place only. Set down more, and the first is gone.', 'ただ、一か所だけ。次に置けば、前のは消える。', '只记得住一处。再放，先前那处就没了。'],
  ] },
  { id: 'guide-road', road: true, lines: [
    ['You left all that on the road. The road does not complain.', 'あんなに、道に置いてきたのね。道は、重いとは言わない。', '你把那么多放在路上了。路不嫌沉。'],
    ['Some will come to look at it, and look so hard that they do not hear you pass.', 'のぞきに来る者がいる。見とれて、後ろを通っても気がつかない。', '有几个会过去看，看得出神，你从背后走过也不知道。'],
    ['Only remember where. One heap looks much like another.', '場所だけは、覚えておいて。置いてしまえば、どれも似ているから。', '就是要记得在哪。放下来以后，看着都差不多。'],
  ] },
  // The lamps.
  { id: 'guide-board', at: 'gate-lamp2', lines: [
    ['That board is there for those who leave.', 'あの立て札は、出ていく人のために立っている。', '那块牌子，是写给出城的人看的。'],
    ['The paint is like new. Not one fingermark.', '塗りは新しいまま。指の跡ひとつ、ないの。', '漆还是新的，一个指印都没有。'],
    ['I dust it now and then. Somebody ought to look at it.', '埃は、わたしが払っている。誰かが見てあげないと。', '灰是我掸的。总得有人看它一眼。'],
  ] },
  { id: 'guide-porch', at: 'field-porch', lines: [
    ['The wind is strong here. Chairs fly. I have tied the cord twice.', 'ここは風が強い。椅子も飛ぶの。紐は二重に結んである。', '这里风大，椅子都会飞。我把绳子打了两个结。'],
    ['When it gets dark around you, walk on. Something is coming down.', 'まわりが暗くなったら、歩いて。何か落ちてくるから。', '身边忽然暗了，就快走开。有东西要落下来。'],
    ['Yesterday it was a chair. The seat still had a hollow in it.', 'きのうは、椅子だった。座るところが、まだへこんでいた。', '昨天落下来一把椅子。坐垫上还有个窝。'],
  ] },
  { id: 'guide-table', at: 'field-table', lines: [
    ['The table is laid. One chair is drawn back a little.', '支度のできた食卓。椅子がひとつ、少し引いてある。', '桌子摆好了。有一把椅子，往外拉开了一点。'],
    ['Nobody sits down. The wind goes round it too.', '誰も座らない。風も、よけて通るの。', '没有人坐。风来了，也绕开走。'],
    ['If you are tired, sit by the lamp. That one is taken, I think.', '疲れたなら、灯のそばに座って。あの席は、たぶん、ふさがっている。', '你要是累了，坐在灯旁边。那一把，大概是有人的。'],
  ] },
  { id: 'guide-foot', at: 'pillar-foot', lines: [
    ['Look down and you feel you weigh something. I look down often.', '下を見ると、重くなった気がする。わたしは、よく下を見る。', '往下看，会觉得自己有分量。我常往下看。'],
    ['Wind comes in at the west opening. When a chair falls, it sounds there first.', '西の口から、風が入るの。椅子が落ちると、まずあそこで音がする。', '西边那个口子有风。椅子掉下来，那边先响。'],
    ['They call "as before" up there, floor after floor.', '上では、「変わりなし」と呼んでいる。一階ずつ、上へ。', '上面有人喊“照旧”。一层一层，喊上去。'],
    ['I have never heard them call anything else.', 'ほかの言葉は、聞いたことがない。', '我没有听他们喊过别的。'],
    ['Go up behind them, softly, and they will not call at all.', '後ろから、そっと上がれば、呼ばれもしない。', '轻轻地从背后上去，他们连这一句也不喊。'],
  ] },
  { id: 'guide-street', area: 'street', lines: [
    ['On this street they stop talking when I come near.', 'この通りでは、近づくと、みんな黙るの。', '这条街上，人一走近，就都不说话了。'],
    ['I walk away, and they go on.', '離れると、また話しだす。', '你走开，他们又说。'],
    ['I listened. It was about supper.', '聞いていたの。晩のおかずの話だった。', '我听了一会儿。说的是晚上吃什么。'],
  ] },
  { id: 'guide-fog', area: 'street', lamps: 7, lines: [
    ['The fog is wet. What is wet hangs lower.', '霧は濡れている。濡れたものは、少し下がるの。', '雾是湿的。东西湿了，就沉一点。'],
    ['I stood in it all morning.', '朝のあいだ、ずっと立っていた。', '我在雾里站了一早上。'],
    ['My hair hung down once. Only for a moment.', '一度だけ、髪が垂れた。ほんの少しのあいだ。', '头发垂下来过一次。就一小会儿。'],
  ] },
  { id: 'guide-lead-dog', area: 'foundry', lines: [
    ['There is a dog on the topmost shelf.', 'いちばん上の棚に、犬がいる。', '最上面那层架子上，有一条狗。'],
    ['One floor down it is there again. Farther down, somebody has to tell you.', '一つ下にも、いる。もっと下では、教わらないとわからない。', '下一层还是它。再往下，要有人告诉你，才知道。'],
    ['I still call it a dog.', 'わたしは、まだ犬と呼んでいる。', '我还是叫它狗。'],
  ] },
  { id: 'guide-white', area: 'foundry', lines: [
    ['This white is cold.', 'ここの白は、冷たいの。', '这里的白，是凉的。'],
    ['I held my hand over it, and could not find my hand.', '手をかざしてみた。どれが手か、わからなくなった。', '我把手伸到上面，找不到手在哪里了。'],
    ['Then it dripped. So that was the pool.', 'ぽたりと落ちた。それで、そっちが池だとわかったの。', '后来滴了一声。那边是池子。'],
  ] },
  { id: 'guide-windows', area: 'low', lines: [
    ['What shines under your feet is windows.', '足もとで光っているのは、窓。', '脚底下亮着的，是窗。'],
    ['When you walk over, they dim. Somebody has made room.', 'あなたが通ると、少し暗くなる。誰かが、よけてくれたの。', '你走过去，灯会暗一下。是有人让开了。'],
    ['When I walk over, they stay as they are.', 'わたしが通っても、そのまま。', '我走过去，灯不暗。'],
  ] },
  { id: 'guide-sinking', area: 'low', lines: [
    ['Some of this street sinks under those who carry much.', 'この通りは、重い人が乗ると、沈むところがある。', '这条街，有几处，重的人站上去会沉。'],
    ['There is another street below. It goes on just the same.', '下に、もう一本、通りがある。そちらからも行ける。', '底下还有一条街，一样走得通。'],
    ['I stood there a long while. I am still up here.', 'わたしも、長いこと立ってみた。まだ、上にいる。', '我也站上去过，站了很久。我还在上面。'],
  ] },
  { id: 'guide-high', area: 'high', lines: [
    ['It is worn very bright, up there.', '上のほうが、よく光っている。', '上面磨得很亮。'],
  ] },
  { id: 'guide-chain', area: 'chain', lines: [
    ['Somebody has just changed the padding.', '誰か、詰めものを替えたばかりね。', '有人刚换过垫的。'],
  ] },
  { id: 'guide-mud', area: 'mud', lines: [
    ['It is soft.', '柔らかい。', '是软的。'],
  ] },
  { id: 'guide-receipts', area: 'gate', lamps: 2, lines: [
    ['There are receipts on the floor of the weighing hall.', '量りの間の床に、預かり証が落ちているの。', '称重厅的地上，掉着几张收条。'],
    ['I wanted to pick one up. When I bend down, my feet go up.', '一枚、拾おうとしたの。かがむと、足が上がってしまう。', '我想捡一张。一弯腰，脚就上去了。'],
    ['So I have only read the ones that lie face up.', 'だから、表を向いているのしか、読んでいない。', '所以只看过正面朝上的那几张。'],
    ['They all say thank you.', '「ありがとうございました」。どれも、そう終わっている。', '每张最后都写着“多谢光临”。'],
  ] },
  // Her feet: they come down with every lamp that burns.
  { id: 'guide-sand', lamps: 5, lines: [
    ['I stepped on a grain of sand. It hurt. How good.', '砂を一粒、踏んだ。痛い。うれしい。', '踩到一粒沙子。疼。真好。'],
    ['I have not taken my foot off it yet.', 'まだ、足をどけていないの。', '我到现在还没舍得挪开。'],
    ['You step on them all day. You must be used to it.', 'あなたは一日じゅう踏んでいるのね。もう、慣れてしまった？', '你天天踩着，大概早就不觉得了。'],
  ] },
  { id: 'guide-slack', lamps: 3, lines: [
    ['The cord went slack just now. I did not float.', 'さっき、紐がゆるんだ。でも、浮かなかった。', '刚才绳子松了一下。我没飘。'],
    ['I tried it once more. I still did not float.', 'もう一度、試してみた。やっぱり、浮かなかった。', '我又试了一次。还是没飘。'],
    ['Do not laugh. Try it yourself, some day.', '笑わないで。あなたも、いつか試してみて。', '别笑。哪天你也试试。'],
  ] },
  { id: 'guide-who', lamps: 2, lines: [
    ['You want to ask who I am.', '誰なのか、訊きたいのね。', '你想问我是谁。'],
    ['The lamp is lit and you can see me. That will do.', '灯がついていて、わたしが見える。それでいいでしょう。', '灯亮着，你看得见我，就行了。'],
    ['I have not asked you either.', 'わたしも、あなたに訊いていない。', '我也没有问过你。'],
  ] },
  { id: 'guide-often', deaths: 6, lines: [
    ['You always come back feet first.', 'あなたは、いつも足から帰ってくる。', '你每次飘回来，都是脚先到。'],
    ['Some come head first. They are dizzy when they stand up.', '頭から来る人もいるの。立つとき、目が回る。', '有的人是头先到。站起来会晕。'],
    ['You are easy to catch.', 'あなたは、受けとめやすい。', '你算好接的。'],
  ] },
  { id: 'guide-light', empty: true, lines: [
    ['As light as I am today. Keep out of the wind.', '今日は、わたしと同じくらい軽い。風の通り道に立たないで。', '今天和我一样轻。别站在风口。'],
    ['Thin boards will hold you like this. Go and look, before you pick up more.', 'いまなら、薄い板でも渡れる。拾う前に、見ておいで。', '这样走薄木板，不会塌。趁还没有捡东西，去看看。'],
    ['But do not get too fond of it. One forgets how to tread.', 'でも、好きになりすぎないで。踏み方を、忘れるから。', '可别太喜欢了。轻惯了，会忘记怎么往下踩。'],
  ] },
  // What she hears in the weight he carries, and between them this and that.
  { id: 'guide-soup', carries: true, lines: [
    ['Keep still. Something on you is making a sound.', '動かないで。あなたの中で、何か鳴っている。', '别动。你身上有一点在响。'],
    ['Somebody is worried about the soup on the stove.', '誰かが、鍋の汁を気にしている。', '有人惦记着锅里的汤。'],
    ['The fire must have gone out long ago. Even so.', '火は、とっくに消えたはず。それでも、まだ。', '火大概早就灭了。还在惦记。'],
  ] },
  { id: 'guide-hair', lines: [
    ['My hair keeps going up. I press it down, and up it goes.', '髪が、すぐ上へ行くの。押さえても、また上がる。', '头发老往上跑。按下去，又上来。'],
    ['I have given it up.', 'もう、あきらめた。', '后来我就不管它了。'],
    ['Look which way it drifts, and you know where the wind comes from.', 'どちらへ流れるか見れば、風の向きがわかる。便利でしょう。', '你看它往哪边飘，就知道风从哪边来。也算有用。'],
  ] },
  { id: 'guide-dog', carries: true, lines: [
    ['One of those you carry keeps going round your feet.', 'あなたの持っているひとつが、足もとをぐるぐる回っている。', '你身上有一份，老绕着你的脚转。'],
    ['Somebody could not part with a dog.', '犬と、別れたくなかった人の。', '是有人舍不得一条狗。'],
    ['Walk a little slower. It likes that.', '少し、ゆっくり歩いて。よろこぶから。', '你走慢一点。它喜欢。'],
  ] },
  { id: 'guide-debt', carries: true, lines: [
    ['There is a debt in there that was never paid. A very small one.', '返していないお金が、ひとつある。ほんの少し。', '里面有一笔没还的钱。很小的一笔。'],
    ['So small that both forgot how much.', 'あんまり少なくて、ふたりとも、いくらだったか忘れた。', '小到两个人都忘了是多少。'],
    ['The sum is gone. The weight has stayed.', '額は消えて、重さだけ残ったの。', '数目没有了，重量还在。'],
  ] },
  { id: 'guide-sleep', lines: [
    ['I do not sleep much. When I shut my eyes I cannot tell which way is down.', 'あまり眠らないの。目を閉じると、どちらが下か、わからなくなる。', '我睡得少。一闭眼，就分不清哪边是下面。'],
    ['You sleep downwards. I have watched it. So steady.', 'あなたは、下へ向かって眠るのね。見ていた。とても、落ち着いている。', '你是往下睡的。我看过。真稳。'],
    ['Lie down, if you like. I will wake you if the wind turns.', '横になってもいいのよ。風が変わったら、起こすから。', '想躺就躺一会儿。风向变了，我叫你。'],
  ] },
  { id: 'guide-knock', carries: true, lines: [
    ['Hush. One of those you carry is listening for a knock.', 'しっ。あなたの中に、戸を叩く音を待っている人がいる。', '嘘。你身上有人在等敲门。'],
    ['I knocked on the lamp post just now.', 'いま、灯の柱を叩いてみたの。', '我刚才敲了敲灯柱。'],
    ['It grew a little lighter. Perhaps I imagined it.', '少し、軽くなった。気のせいかもしれない。', '它轻了一点。也许是我听错了。'],
  ] },
  { id: 'guide-unsaid', carries: true, lines: [
    ['Somebody here had one thing to say, and never said it.', '言えなかった一言がある。一生ぶん。', '有个人，有句话一辈子没说出口。'],
    ['It sits on your left shoulder. That one hangs lower.', '左の肩に乗っている。そちらが、少し下がっているもの。', '就压在你左边肩上。你左肩低一点。'],
    ['What it was, I cannot hear. It was never said.', '何の言葉かは、聞こえない。言わなかったから。', '是什么话，我听不出来。没有说出口的，听不见。'],
  ] },
  { id: 'guide-home', carries: true, lines: [
    ['One of them is the way home. Every turn of it.', 'ひとつは、帰り道。曲がり角を、ぜんぶ覚えている。', '有一份是回家的路。每个拐弯都记着。'],
    ['At the third turn there is a branch. One has to duck.', '三つ目の角に、枝が出ている。頭を下げないと。', '第三个拐弯有根树枝，要低头。'],
    ['You ducked just now, coming here. There is no tree.', 'さっき、頭を下げて来たでしょう。ここに、木はないのに。', '你刚才走过来，低了一下头。这里没有树。'],
  ] },
  { id: 'guide-sorry', carries: true, lines: [
    ['You are carrying a sorry. It came too late.', '「ごめんなさい」を、ひとつ抱えているのね。間に合わなかったの。', '你身上有一声对不起。说晚了。'],
    ['Beside it lies one that was waiting to hear it.', 'その隣に、それを待っていたのがいる。', '旁边还有一份，是在等这一声的。'],
    ['So close together, and neither knows.', 'あんなに近くにいて、どちらも知らない。', '挨得这么近，谁都不知道。'],
  ] },
  { id: 'guide-glad', carries: true, lines: [
    ['No sorrow in this one. Only tired.', 'これには、悲しみは入っていない。疲れただけ。', '这一份里没有伤心，只是累。'],
    ['The one beside it is gladness.', '隣のは、うれしかったこと。', '挨着它的那一份，是高兴。'],
    ['That weighs something too. Did nobody tell you?', 'それにも重さがあるの。誰も教えてくれなかった？', '高兴也有重量的。没有人告诉过你吗？'],
  ] },
];
/** When all is said: one of these each time. */
const idle: Words[] = [
    ['This lamp needs no oil.', 'この灯に、油はいらないの。', '这灯不用添油。'],
    ['The wind is dropping.', '風が、やんできた。', '风小了。'],
    ['Go on. I will mind the lamp.', '行きなさい。灯は見ているから。', '去吧。灯我看着。'],
  ];

export default { meet, lit, flask, took, takes, woke, lies, ship, basket, talks, idle };
