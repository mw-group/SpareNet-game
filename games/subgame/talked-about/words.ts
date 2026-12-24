// Every other word the player reads: English|Japanese|Chinese. The scenes behind the doors are in skits.ts.
import type { Teller } from './rules';

/** One line in the player's language, with {0}, {1} filled in. */
export const say = (line: string, lang: number, ...v: (string | number)[]): string => v.reduce<string>((s, q, i) => s.split('{' + i + '}').join(String(q)), line.split('|')[lang]);

export const W: Record<string, string> = {
  title: 'They Heard\nAbout You|うわさが\n先に着く|名声\n先到',
  intro: 'You walk to the next town. Your reputation gets there first, and it has changed on the way.|次の町へ歩く。うわさのほうが先に着いて、途中で少し変わっている。|你往下一座镇走，名声先到了，路上还走了样。',
  start: 'Set out|出かける|上路', goOn: 'Walk on|つづきを歩く|接着走', again: 'Set out again|もう一度出かける|再走一趟', book: 'Notebook|手帳|本子', stall: 'Ticket stall|券の店|换票摊', road: 'The road|道の図|路图',
  strength: 'Strength|力|力', kindness: 'Kindness|情け|善', skill: 'Skill|腕|巧',
  now: 'You here|今のあなた|现在的你', there: 'What they will hear|次の町で聞く名|下一镇听见的', before: 'After your deed|したことのあと|做完以后',
  next: 'Next: {0}|次は {0}|下一站：{0}', far: 'And after that, {0}|その次は {0}|再下一站：{0}', farDoor: 'Goosemarket already asks for this one|がちょう市が、もうこの人を探している|鹅市早就在找这样的人',
  pickDeed: 'What will you do in this town?|この町で、何をする？|在这座镇做件什么事？', pickTeller: 'Who shall walk ahead and tell?|だれに先に行ってもらう？|托谁先走一步，去传话？',
  send: 'Send word with them|この人に頼む|托他先走', chooseDeed: 'Choose something to do|することをえらぶ|先挑一件事', chooseTeller: 'Choose who tells it|話す人をえらぶ|再挑传话的人',
  plan: 'Plan|下書き|打算',
  expected: 'They were expecting you. Well, someone like you.|お待ちしてました。あなたのような、だれかを。|他们在等你。等一个像你的人。',
  welcome: 'Welcome, {0}!|ようこそ、{0}！|热烈欢迎{0}！',
  nobody: 'nobody in particular|とくに何でもない人|一位没什么名气的人',
  toWork: 'Now, the day\'s work|さて、今日のこと|好，办今天的事', tapDoor: 'Tap an open door|開いた戸にふれて|点一下开着的门',
  noDoor: 'No door opened. That happens to the best of names.|どの戸も開かない。そういう日もある。|一扇门也没开。再好的名声也有这种日子。',
  needs: 'This door wants: {0}|この戸がほしいのは、{0}|这扇门要的是：{0}', least: '{0} {1} or more|{0}が{1}以上|{0}不少于{1}', most: '{0} {1} or less|{0}が{1}以下|{0}不多于{1}', and: ' and |、|，',
  hintWith: 'One step back: with {0}, your name must be {1} before they set out.|ひとつもどって考える。{0}に頼むなら、出発までに {1}。|倒着想一步：托{0}的话，出发时得是{1}。',
  hintNo: 'From here it stays shut. That one needed a thought a town earlier.|ここからでは、もう開かない。ひとつ前の町で考えておく戸だった。|从这儿已经开不了了，得早一座镇就想好。',
  hintYes: 'Like this it opens.|このままで開く。|照这样，它会开。',
  firstDeed: 'The clock-mender cannot reach a screw. Tap what you will do.|時計なおしの人の手がねじに届かない。することにふれて。|修钟的人够不着一颗螺丝。点一件你要做的事。',
  firstTeller: 'He makes everything bigger. Good, if you want it bigger.|この人は何でも大きく言う。大きくしたいなら、ちょうどいい。|他什么都往大里说。你要是想大，正好。',
  firstSign: 'Three doors in the next town. Which of them shall open for you?|次の町に戸が三つ。どれに開いてもらおうか。|下一镇有三扇门，想让哪一扇为你开？',
  paused: 'A rest by the road|道ばたでひと休み|路边歇一歇', resume: 'Walk on|つづける|接着走', quit: 'To the title|タイトルへ|回标题',
  walkSum: 'This walk opened doors worth {0}|今回の道で開いた戸：{0}枚ぶん|这一趟开的门：值{0}枚', walkBest: 'Your best walk: {0}. The best there is: 39.|いちばんよかった道：{0}。最高は39。|你最好的一趟：{0}。最多能有39。',
  doors: 'Doors seen: {0} of 27|見た戸：27のうち{0}|见过的门：{0} / 27',
  bookLeft: 'What I did|わたしのしたこと|我做的', bookRight: 'What they said|言われたこと|他们说的', bookEnd: 'Left page: what you did. Right page: what they said.|左は、したこと。右は、言われたこと。|左页是你做的，右页是他们说的。',
  bookEmpty: 'Nothing written yet.|まだ何も書いていない。|还什么都没写。', bookDoors: 'Behind the doors|戸のむこう|门后面的人', 
  unseen: 'not opened yet|まだ開いていない|还没开过',
  wear: 'Wear|かぶる|戴上', worn: 'Worn|着用|戴着', poor: 'Not enough tickets yet.|券がまだたりない。|票还不够。',
  pencil: 'Pencil|鉛筆|铅笔', pencilText: 'Try out the next town too, on the back of the sign.|看板の裏に、次の町ですることまで下書きできる。|在路牌背面写打算：下一镇做什么、托谁，先算出来。',
  scope: 'Telescope|遠めがね|远望筒', scopeText: 'Signs also show the doors two towns away.|どの看板にも、二つ先の町の戸が見える。|每块路牌上，还看得见再下一镇的门。',
  coach: 'Return ticket|もどりの切符|回头车票', coachText: 'Start again from any town you walked through.|通ったことのある町から、どこからでもやり直せる。|走过的镇，从哪一座重新出发都行。',
  hatsText: 'People change what they say.|道の人の言うことが変わる。|路上的人会改口。',
  seatsText: 'The same play, seen from elsewhere.|同じ芝居を、ちがう場所から。|同一出戏，换个地方看。',
  play: 'The Great Play|大芝居|大戏', stand: 'Standing room|立ち見|站票', seat1: 'Third class|三等席|三等座', seat2: 'Second class|二等席|二等座', seat3: 'First class|一等席|一等座',
  playName: '"The One They Heard About"|「うわさのひと」|《都说有这么个人》', onward: 'Go on|つづき|往下看', 
  planTitle: 'Written on the back of the sign|看板の裏の下書き|写在路牌背面', planFirst: 'First choose a deed and a teller for this town.|まず、この町ですることと話す人をえらんで。|先把这座镇的事和传话的人挑好。', planThen: 'Then in {0}:|それから {0}で：|然后在{0}：',
  planDoors: 'Doors there|そこの戸|那儿的门', planBlind: 'You have not been there, so you do not know its doors.|まだ行ったことがないので、戸はわからない。|那儿还没去过，不知道有什么门。', 
  roadText: 'Tap a town to start again from there.|町にふれると、そこからやり直す。|点一座镇，从那儿重新出发。', roadLock: 'With a return ticket you can start again from any of them.|もどりの切符があれば、どの町からでもやり直せる。|有了回头车票，从哪座镇都能重新出发。',
  allDone: 'All twenty-seven doors have been opened. Tell somebody. It does not matter if it comes out wrong.|二十七の戸が、みんな開いた。だれかに話そう。少しちがって伝わっても、かまわない。|二十七扇门都开过了。去讲给别人听吧，讲走样了也行。',
  nextWish: 'Still closed: {0}. They are waiting for {1}.|まだ開かない戸：{0}。待っているのは、{1}。|还关着的门：{0}，等的是“{1}”。',
};
export const FAMES = [W.strength, W.kindness, W.skill];

export const TOWNNAMES = ['Screwturn|ねじの町|拧螺丝镇', 'Bridgehead|橋のたもと|桥头镇', 'Fishdry|干物の浜|晒鱼镇', 'Three Wells|三つ井戸|三口井', 'Halfhill|坂の途中|半坡', 'Goosemarket|がちょう市|鹅市', 'Old Battery|古砲台|旧炮台', 'Hush|しずかな町|静镇', 'Big Market|大市|大集', 'The Stage|芝居小屋|戏台'];

/** What a town says when none of your parts means anything to it. */
export const WHO = [
  '', 'And you are...? We were told somebody would come. It is always somebody.|どちらさまで？ だれか来るとは聞いてましたが。いつもだれかは来るんです。|您是哪位？听说有个人要来。反正总有个人要来。',
  'And you are...? Never mind. Have a fish. Not that one.|どちらさまで？ まあいいや、一匹どうぞ。それじゃないやつ。|您是哪位？没关系，拿条鱼吧。不是那条。',
  'And you are...? If you are the plumber, we did not call.|どちらさまで？ 水道の人なら、呼んでません。|您是哪位？要是修水管的，我们没叫过。',
  'And you are...? You climbed all this way to be nobody?|どちらさまで？ この坂をのぼって、だれでもないとは。|您是哪位？爬这么高的坡上来，就是来当个没名的人？',
  'And you are...? The geese do not know you either. We asked.|どちらさまで？ ガチョウにも聞きましたが、知らないと。|您是哪位？我们问过鹅了，鹅也不认识。',
  'And you are...? Please sign here that you are not important.|どちらさまで？ 「重要人物ではない」と、ここにご署名を。|您是哪位？请在这儿签个字，证明您不是什么要紧人物。',
  '(A small sign is held up: "And you are...?" On the back: "Ah.")|（小さな札。「どちらさまで？」裏には「ああ」）|（有人举起小牌子：“您是哪位？”翻过来：“哦。”）',
  'And you are...? Wait, do not tell me. No. I do not know.|どちらさまで？ 待って、言わないで。……うん、わからない。|您是哪位？等等，先别说，让我猜。……嗯，猜不出来。',
  'And you are...? The audience? Oh good, we needed one.|どちらさまで？ お客さん？ よかった、一人ほしかったんです。|您是哪位？观众？太好了，正缺一位。',
];

/** Whom people take you for: [part][good or bad][how much, 1 to 3]. Fits after "Welcome," and after "He says you are". */
export const RUMOURS: string[][][] = [
  [['the one who carries two sacks at once|袋をふたつ、いっぺんに運ぶ人|一次扛两袋面的人', 'the one who carried a well to the shade|井戸を日かげへ移した人|把一口井搬到树荫下的人', 'the one who beat three oxen|牛三頭に勝った人|赢过三头牛的人'],
    ['the one a door blew over|戸の風でころんだ人|被一扇门扇倒的人', 'the one who lifts a spoon with both hands|さじを両手で持つ人|拿勺子要用两只手的人', 'the one a goose carries to bed|ガチョウに寝床まで運ばれる人|每晚由鹅驮上床的人']],
  [['the one who gives up the good seat|いい席をゆずる人|总把好位子让出来的人', 'the one who sees lost geese home|迷子のガチョウまで送る人|连走丢的鹅都送回家的人', 'the one who gave away their roof in the rain|雨の日に、自分の屋根をあげた人|下雨天把自家屋顶送人的人'],
    ['the one who takes the last dumpling|最後のだんごを取る人|把最后一个饺子夹走的人', 'the one who charges for shade|日かげの代金を取る人|乘凉都要收钱的人', 'the one who stole a whole bridge|橋をまるごと盗んだ人|偷走一整座桥的人']],
  [['the one who mends clocks|時計をなおす人|会修钟的人', 'the one who takes the pulse of fish|魚の脈をとる人|会给鱼把脉的人', 'the one who built a tower with a spoon|さじ一本で塔を建てた人|用一把勺子盖起一座塔的人'],
    ['the one who buttons coats wrong|ボタンをかけちがえる人|扣子总是扣错的人', 'the one who nailed a ladder to itself|はしごにはしごを打ちつけた人|把梯子钉在梯子上的人', 'the one who mended a roof and lost the house|屋根をなおして、家をなくした人|修好了屋顶、弄丢了房子的人']],
];

export const TELLERS: Record<Teller, { name: string; rule: string; lines: string[] }> = {
  carter: { name: 'the carter|車夫|车夫', rule: 'What stands out most: 1 more|いちばん目立つものを、もう1大きく|最突出的那样，再加1', lines: ['One screw? I said he built the tower.|ねじ一本？ 塔を建てたって言っといたよ。|一颗螺丝？我说他盖了座塔。', 'I never lie. I round up.|嘘は言わん。切り上げるだけだ。|我从不撒谎，我只是往上凑整。', 'Hop on. No? Then you walk everywhere. Barefoot.|乗らない？ じゃあ、どこへでも歩く人だ。はだしでな。|不坐车？那你就是走遍天下的人，还光着脚。', 'And that is putting it mildly!|これでも、ひかえめに言ってるんだ！|这还是往少里说！'] },
  pedlar: { name: 'the pedlar|行商人|货郎', rule: 'Forgets strength: it becomes 0|力は忘れる。0になる|不记得力气，力变成0', lines: ['Strength? You cannot sell strength.|力？ 力は売れないからねえ。|力气？力气又不卖。', 'Kind, clever... was there a third thing?|やさしくて、器用で……三つ目は何だっけ。|心善，手巧……第三样是什么来着？', 'I remember what fits in the tray.|箱に入るぶんだけ覚えてる。|装得进担子的，我才记得。'] },
  story: { name: 'the storyteller|講釈師|说书人', rule: 'Swaps them: kindness to strength, skill to kindness, strength to skill|取りちがえる。情け→力、腕→情け、力→腕|张冠李戴：善说成力，巧说成善，力说成巧', lines: ['Anyway, there is such a person.|とにかく、そういう人がいる。|反正有这么个人。', 'It was you, or the other one. It is better with you.|あんただったか、別の人だったか。あんたのほうが話になる。|是你，还是另外那位来着？安在你身上好听。', 'I never forget a story. Only who was in it.|話は忘れんよ。だれの話か忘れるだけで。|故事我从来不忘，只是忘了说的是谁。'] },
  granny: { name: 'the old lady|おばあさん|老太太', rule: 'What stands out most: 1 calmer. Then kindness 1 more|目立つものを1おだやかに。それから情けを1足す|最突出的往0减1，然后善加1', lines: ['Such a good child.|いい子だよ。|是个好孩子。', 'Oh, he did not mean it. He was hungry.|悪気はないの。おなかがすいてたのよ。|哎，他不是有意的，他就是饿了。', 'He reminds me of my grandson. They all do.|孫に似てるの。みんな似てるの。|像我孙子。谁都像我孙子。'] },
  kid: { name: 'the kid|子ども|小孩', rule: 'What stands out most: turned round, good to bad, bad to good|いちばん目立つものが逆になる。よいは悪い、悪いはよい|最突出的那样，正的说成负的，负的说成正的', lines: ['I said it exactly how you said it. Backwards.|言われたとおりに言ったよ。逆から。|我就照你说的说的，倒着说。', 'The kindest thief ever!|いちばん優しいどろぼうだよ！|他是最好心的小偷！', 'Can I have your hat when you are famous?|有名になったら、その帽子ちょうだい。|你出名了，帽子能给我吗？'] },
  mute: { name: 'the silent man|だまった人|哑巴', rule: 'Shows only half with his hands: everything 1 closer to 0|手まねで半分だけ。どれも0へ1近づく|只比划得出一半：三样都往0减1', lines: ['(He draws something in the air. It could be you, or a chair.)|（空中に何か描いた。あなたか、椅子か）|（他在空中画了个东西，像你，也像把椅子。）', '(He shows how tall you are. Then he shows how tall a goose is.)|（背の高さを手で示し、次にガチョウの高さを示した）|（他比了比你有多高，又比了比鹅有多高。）', '(He nods. That was the whole story.)|（うなずいた。話はそれで全部）|（他点点头。讲完了。）'] },
};

/** What can be done in the first nine towns, in the order of rules.ts: what you do, and how it went. */
export const DEEDS: { name: string; did: string }[][] = [
  [
    { name: 'Turn a screw for the clock-mender, with a spoon|時計なおしの人のねじを、さじでしめる|用勺子替修钟的拧一颗螺丝', did: 'Click. The clock says ten past something.|かちり。時計は、何時か十分すぎをさした。|咔哒一声。钟走了，几点零十分。' },
    { name: 'Stand in the queue for somebody who has to sneeze|くしゃみの出そうな人の代わりに列に並ぶ|有人要打喷嚏，替他排队', did: 'He sneezes, comes back, and the queue has moved on without either of you.|くしゃみをしてもどると、列はもう二人ぶん先に行っていた。|他打完回来，队伍已经把你们俩都落下了。' },
    { name: 'Move the bench into the sun|長椅子を日なたへ運ぶ|把长凳搬到太阳底下', did: 'Two old men are still sitting on it. They thank you for the ride.|おじいさんが二人すわったままだった。乗りごこちをほめられた。|上面还坐着两位老人，直夸坐得稳。' },
  ],
  [
    { name: 'Free a kite from the weathercock|風見鶏から凧をはずす|把风筝从风信鸡上解下来', did: 'The kite is free. The weathercock now points at you.|凧はとれた。風見鶏はあなたをさしている。|风筝解下来了，风信鸡从此指着你。' },
    { name: 'Take the bridge barrier apart, without asking|橋の通せんぼを、だまってばらす|不打招呼，把拦桥杆拆了', did: 'It makes a very good swing. The keeper has not seen it yet.|いいブランコになった。番人はまだ気づいていない。|改成了一架好秋千。守桥的还没看见。' },
    { name: 'Give your lunch to three dogs and sit down, dizzy|弁当を犬三匹にやって、ふらふらすわる|午饭给了三条狗，饿得坐下了', did: 'One of the dogs brings you a crust. It is your own crust.|一匹がパンの耳を持ってきた。あなたのパンの耳だ。|有条狗叼来一块面包皮，就是你的那块。' },
  ],
  [
    { name: 'Tighten every fishing line in town, across somebody\'s laundry|浜じゅうの糸を張りなおす。人の洗濯物ごしに|把晒鱼绳全绷紧，从人家衣服上过', did: 'The fish hang beautifully. So do four shirts, rather high.|干物がきれいに並んだ。シャツも四枚、だいぶ高いところに。|鱼挂得真整齐。还有四件衬衫，挂得特别高。' },
    { name: 'Mend an old net all through the night|古い網を夜どおし繕う|熬一夜，补一张旧渔网', did: 'It is whole again. You are asleep in it.|網はなおった。あなたはその中で寝ている。|网补好了，你在网里睡着了。' },
    { name: 'Fold a thousand paper fish and forget to eat|紙の魚を千匹折って、食事を忘れる|折一千条纸鱼，忘了吃饭', did: 'The cats are furious.|猫たちが怒っている。|全镇的猫都生气了。' },
  ],
  [
    { name: 'Carry somebody\'s boat to the other end of town|人の舟を町のはずれまで担いでいく|把人家的船扛到镇子那头', did: 'You had asked first. You had asked the wrong person.|ことわってはおいた。別の人に。|问过了才扛的，只是问错了人。' },
    { name: 'Draw water for every horse in the yard|庭の馬ぜんぶに水をくむ|给满院子的马打水', did: 'The last horse was not thirsty. It just wanted to be asked.|最後の馬は、のどは渇いていない。聞いてほしかっただけ。|最后那匹不渴，它就想有人问它一声。' },
    { name: 'Lend your coat and catch the cold yourself|上着を貸して、自分が風邪をひく|外套借给人，自己着了凉', did: 'The coat comes back with a sandwich in it. You are too hoarse to say thanks.|上着はサンドイッチ入りで返ってきた。声が出なくて礼も言えない。|外套还回来，口袋里有块饼。你嗓子哑得道不了谢。' },
  ],
  [
    { name: 'Push a cart up the hill|荷車を坂の上まで押す|把一辆车推上坡', did: 'The driver was asleep. He wanted to go down.|御者は寝ていた。下へ行くところだったそうだ。|赶车的睡着了。人家本来是要下坡。' },
    { name: 'Roll a rock out of your way, into everyone else\'s|じゃまな岩を、みんなの道へころがす|把挡路的石头滚到别人路上', did: 'Your road is clear. Behind you people begin to have opinions.|自分の道はあいた。うしろで何か言われはじめた。|你的路通了，后面开始有人议论。' },
    { name: 'Lift a wardrobe through the window, then the window through the wall|たんすを窓から入れ、窓ごと壁に入れる|搬衣柜进窗户，连窗户也搬进去了', did: 'It is in. It is upside down, and it hums.|入った。さかさまで、低くうなっている。|进去了，倒着放的，还嗡嗡响。' },
    { name: 'Help a child knit a scarf|子どものえりまき編みを手伝う|帮小孩织围巾', did: 'It has three ends and one sleeve. The child will not take it off.|端が三つ、袖が一つ。その子はもう脱がない。|三个头，一只袖子。小孩戴上就不肯摘了。' },
  ],
  [
    { name: 'Hold the gate against forty geese|四十羽のガチョウを門でくいとめる|顶住大门，挡四十只鹅', did: 'You hold it. They walk round the side.|くいとめた。ガチョウは横から回っていった。|门顶住了，鹅从旁边绕过去了。' },
    { name: 'Talk a goose into going home|ガチョウを説きふせて家に帰す|好说歹说，把一只鹅劝回家', did: 'It goes. At the corner it looks back once.|帰っていった。角で一度だけふり返った。|它走了，到拐角还回头看了一眼。' },
    { name: 'Settle a quarrel over a pot of soup|ひと鍋のスープのけんかを裁く|给两口子断一锅汤的案子', did: 'Both are right. Both are wet. So are you.|どちらも正しい。どちらもびしょぬれ。あなたも。|两个人都有理，两个人都湿了，你也湿了。' },
    { name: 'Build a goose alarm that works best at night|夜によく鳴るガチョウよけを作る|做个防鹅铃，专在夜里响', did: 'Nobody slept. The geese thought it was music.|だれも眠れなかった。ガチョウは音楽だと思ったらしい。|全镇没睡。鹅以为是奏乐呢。' },
  ],
  [
    { name: 'Stand still all day so the swallows can finish their nest|つばめが巣を作るまで一日じっと立つ|站一天不动，等燕子把窝搭完', did: 'It is a good nest. You will need another hat.|いい巣ができた。帽子は別のを用意しよう。|窝搭得真好。你得换顶帽子了。' },
    { name: 'Pick a rusty lock with a hairpin until your arms give out|さびた錠前をヘアピンで。腕が上がらなくなるまで|拿发夹捅开一把锈锁，捅到胳膊抬不起来', did: 'It opens. There is another lock behind it.|開いた。うしろに錠前がもうひとつあった。|开了，后面还有一把锁。' },
    { name: 'Give all the guards the day off, and lose the key|番兵みんなに休みをやり、鍵をなくす|放卫兵一天假，然后把钥匙丢了', did: 'They come back sunburnt and happy, and climb in by the window.|みんな日に焼けて帰ってきて、窓から入った。|卫兵们晒得红红的回来，从窗户爬了进去。' },
    { name: 'Turn the old cannon into a merry-go-round, and charge for it|古い大砲を回る木馬にして、金を取る|把旧大炮改成旋转木马，还收钱', did: 'The general rides twice. You charge him three times.|将軍が二回乗った。三回ぶんもらった。|将军坐了两圈，你收了他三圈的钱。' },
  ],
  [
    { name: 'Cure a squeaking gate by carrying it off|きしむ門を、持ち去ってしずめる|门吱吱响，干脆扛走', did: 'Not a sound. Not a gate, either.|音はしない。門もない。|不响了，门也没了。' },
    { name: 'Take the town bell away for a rest|町の鐘を、休ませるため運び出す|把镇上的钟扛走，让它歇歇', did: 'It rings the whole way. You nod to everybody.|道みち鳴りつづけた。みんなに会釈しておいた。|它响了一路，你跟每个人点头。' },
    { name: 'Teach a parrot to snore like the mayor|おうむに町長のいびきを教える|教鹦鹉学镇长打呼噜', did: 'The mayor now sleeps in the garden. The parrot has his bed.|町長は庭で寝ている。寝床はおうむのもの。|镇长搬到院子里去睡，床归了鹦鹉。' },
    { name: 'Oil every hinge in the street|通りじゅうの蝶番に油をさす|给整条街的门轴上油', did: 'So quiet that a man hears his own hat.|しずかすぎて、自分の帽子の音がする。|静得能听见自己的帽子响。' },
  ],
  [
    { name: 'Sell a poor woman\'s whole stall for her, at the wrong prices|おばさんの店番をして、値段をまちがえて売りきる|帮人看摊，标错价，全卖光了', did: 'Everything is gone. She has never been so popular, or so poor.|売りきれた。店は大評判。もうけはなし。|一件不剩。她从来没这么受欢迎过，也没这么穷过。' },
    { name: 'Carry everyone\'s shopping home, to the wrong homes|みんなの荷物を家まで運ぶ。ちがう家へ|替大家把东西扛回家，全送错了', did: 'The whole street eats something new tonight.|今夜は、どの家も食べたことのない夕飯になった。|今晚，家家都吃上了没吃过的菜。' },
    { name: 'Fit a whole stall into a hat, and charge people to look|店ひとつを帽子にしまい、見物料を取る|把一整个摊子收进帽子里，看一眼收一文', did: 'The stallkeeper pays too. He would like to know where he is standing.|店の主人も払った。自分がどこに立っているのか知りたいそうだ。|摊主也付了钱，他想知道自己站在哪儿。' },
    { name: 'Find an uncle for a lost nephew|迷子の甥に、おじを見つける|给走丢的侄子找个叔叔', did: 'It is not his uncle. They get on very well.|本当のおじではない。とても気が合っている。|不是亲叔叔，可他们俩很合得来。' },
  ],
];

/** What the people behind a door remark on, by what is loudest in your name: [part][good or bad], several each. */
export const REMARKS: string[][][] = [
  [['Mind the doorway. You will want to leave it where it is.|戸口に気をつけて。はずさないでくださいね。|小心门框，别给我们带走了。', 'You are holding the teapot very gently. Thank you.|急須をそっと持ってくださって、どうも。|您端茶壶真轻，多谢多谢。', 'The floor has been strengthened for you.|床は補強しておきました。|地板专门给您加固过了。', 'Is it true about the oxen? Do not show us.|牛の話、本当ですか。見せなくていいです。|牛的事是真的吗？不用演给我们看。'],
    ['Shall I hold the cup for you? It is a heavy one.|茶わん、持ちましょうか。重いので。|茶杯我替您端着？有点沉。', 'We have closed the window. There was a breeze.|窓は閉めました。そよ風があったので。|窗户关上了，刚才有点小风。', 'Sit, sit. Standing is for later.|すわって、すわって。立つのは今度で。|快坐快坐，站着的事以后再说。', 'Do not shake hands. It is a strong hand.|握手はやめておきましょう。うちのは強いので。|别握手了，我手劲大。']],
  [['You have already apologised twice. For what?|もう二回もあやまってますよ。何を？|您都道了两回歉了，为什么呀？', 'Please do not give us your shoes.|靴はくださらなくて結構です。|鞋您自己穿着，别送我们。', 'The cat went straight to you. The cat hates everyone.|猫がまっすぐあなたの所へ。だれにもなつかないのに。|猫一下就去找您了，它谁都不理的。', 'He even thanked the chair!|椅子にまで礼を言った！|他连椅子都谢过了！'],
    ['We have counted the spoons. Nothing personal.|さじは数えてあります。ほかの方にもしてます。|勺子我们数过了，对谁都一样。', 'What a wicked smile! Oh, that is just your face.|なんて悪い笑い方！ あ、もとからですか。|笑得真坏！哦，您就长这样。', 'Grandfather hides the biscuits when you look up.|顔を上げるたび、じいさんが菓子を隠します。|您一抬头，爷爷就把饼干藏起来。', 'How much do we owe you for standing here?|ここに立つと、おいくらです？|我们站在这儿，该付您多少？']],
  [['He looked at the lamp, and the lamp got better!|見ただけで、ランプがなおった！|他看了一眼，灯就好了！', 'Clever hands! What are they doing now? Ah, scratching.|器用な手だ！ 今は何を？ ああ、かいているのか。|多巧的手！这会儿在干什么？哦，挠痒。', 'We have hidden everything that ticks, so that you can rest.|かちかち言う物は隠しました。お休みになれるように。|会响的东西都收起来了，免得您忍不住要修。', 'You folded the napkin into a napkin. Remarkable.|ナプキンをナプキンの形に折った。さすがです。|您把餐巾叠成了餐巾的样子，了不起。'],
    ['Please do not help.|手伝わないでください。どうか。|您千万别帮忙。', 'Your coat is buttoned to the curtain.|上着のボタンが、カーテンにかかってます。|您的扣子扣到窗帘上了。', 'You came in through the cupboard. The door is there.|戸棚から入ってきましたね。戸はあちらです。|您是从柜子里进来的，门在那边。', 'That was our good jug. It is two good jugs now.|いい水差しでした。今は二つあります。|那是我们家的好水罐，现在是两个了。']],
];
export const REMARK0 = 'We cannot quite say what it is about you.|どこがどう、とは言えないんですが。|您这个人嘛，说不上来哪儿特别。';

/** The nine hats: their names, and what people on the road say to them. */
export const HATS: { name: string; say: string }[] = [
  { name: 'Straw hat|麦わら帽子|草帽', say: 'A farmer! No, listen: a duke who farms.|百姓だ！ いや、畑をやる公爵だって。|是个种地的！不对，是种地的公爵。' },
  { name: 'Top hat|シルクハット|大礼帽', say: 'Bow. We will find out later who it is.|とりあえずおじぎ。だれかは後で。|先鞠躬，是谁回头再问。' },
  { name: 'Baker\'s cap|パン屋の帽子|面包师傅帽', say: 'I heard he bakes with his eyes shut.|目をつぶって焼くんだって。|听说他闭着眼睛烤面包。' },
  { name: 'Sailor\'s cap|水兵帽|水手帽', say: 'Forty years at sea! On that road?|海に四十年！ あの道で？|出海四十年！就在这条路上？' },
  { name: 'Nightcap|ナイトキャップ|睡帽', say: 'Shh. He is walking in his sleep. For days now.|しっ。寝ながら歩いてる。もう何日も。|嘘，他在梦游，好几天了。' },
  { name: 'Saucepan|片手なべ|小锅', say: 'New fashion. My wife will want one.|はやりなんだ。うちのもほしがるぞ。|新式样，我太太准要一顶。' },
  { name: 'Goose|ガチョウ|一只鹅', say: 'Which of them is the famous one?|有名なのは、どっち？|出名的是上面那位，还是下面那位？' },
  { name: 'Flower pot|植木鉢|花盆', say: 'It is growing! He must be thinking.|のびてる！ 考えごとしてるんだ。|长高了！他一定在想事情。' },
  { name: 'Paper crown|紙の王冠|纸王冠', say: 'A king, on foot! Times are hard.|王さまが歩きで。世の中きびしいね。|国王走着来的！这年头都不容易。' },
];
/** Overheard on the road when no hat is worn. */
export const ROADTALK = ['He is taller in the story.|話では、もっと背が高い。|故事里的他要高一些。', 'Is that him? No, that is somebody normal.|あの人？ いや、あれはふつうの人だ。|是他吗？不是，那是个普通人。', 'I knew him before you did. By an hour.|わたしのほうが先に知ってた。一時間。|我比你先知道他，早一个钟头。', 'They say he is coming. They say he is already here.|来るらしい。もう来てるらしい。|听说他要来了，听说已经来了。', 'My cousin saw his shadow. Very modest shadow.|いとこが影を見たって。ひかえめな影だって。|我表弟见过他的影子，影子很谦虚。', 'Do not stare. Stare a little.|じろじろ見ない。ちょっとだけ見る。|别盯着看。稍微看一下。', 'He walks just like people walk!|ふつうの人みたいに歩くんだね！|他走路跟人走路一模一样！', '(Two people point at you, silently, with great respect.)|（二人がだまって、うやうやしく指をさした）|（两个人一声不出，恭恭敬敬地指着你。）', 'Wave! He might be in tomorrow\'s story.|手をふって！ 明日の話に出られるかも。|快挥手！说不定明天故事里就有咱们。'];

/** The great play: what the narrator says, and what one sees from each of the four places besides. */
export const PLAY = {
  first: 'Long ago, or last week, there walked a person with a name.|むかし、あるいは先週、名のある人が歩いていた。|很久以前，也可能是上个礼拜，有个出了名的人在路上走。',
  act: ['And in {0} they said: here comes {1}.|{0}では、こう言った。来たぞ、{1}が。|到了{0}，大家说：来了，{1}！', 'Then {0} shouted: make way for {1}!|{0}は叫んだ。道をあけろ、{1}だ！|{0}的人喊：让一让，{1}来了！', 'But {0} knew better. That, they said, is {1}.|だが{0}は知っていた。あれこそ、{1}。|可{0}的人更清楚：那位，就是{1}。', 'And all of {0} came to see {1}.|{0}じゅうが見に来た。{1}を。|{0}全镇都出来看{1}。'],
  last: 'Where is he now? some ask. He sits among you, says the play, and eats a pear.|今どこに？ と人は聞く。芝居は言う。客席で梨を食べている。|有人问，他如今在哪儿？戏里说：就坐在你们中间，正吃梨呢。',
  see: [
    ['From behind a tall lady you see one half of everything.|背の高い婦人のうしろ。何でも半分だけ見える。|你站在一位高个子太太后面，什么都看得见一半。', 'Her hat applauds before she does.|婦人の帽子のほうが、先に拍手する。|她还没鼓掌，帽子先抖起来了。', 'Somebody passes you a pear. It has been going round since Act 1.|だれかが梨をまわしてきた。一幕目からまわっている。|有人递来一个梨，从第一幕就在传了。'],
    ['From the side you see the man who pulls the moon up. He is reading.|横からだと、月を引き上げる人が見える。本を読んでいる。|从侧面看得见拉月亮的人，他在看书。', 'The ox is two people. They are not on speaking terms.|牛は二人がかり。二人は口をきいていない。|牛是两个人扮的，这两位正闹别扭。', 'The goose is a real goose. It knows all the lines.|ガチョウは本物だ。せりふを全部おぼえている。|鹅是真鹅，所有的词它都会。'],
    ['From here you see the faces. The hero looks at you, and forgets a word.|ここからは顔が見える。主役があなたを見て、ひとつ言葉を忘れた。|这儿看得见脸。主角看了你一眼，忘了一个词。', 'The prompter whispers it. The whole second class whispers it too.|黒子が小声で教えた。二等席もみんな小声で教えた。|提词的小声告诉他，整个二等席也小声告诉他。', 'The hero wears your coat. The buttons are done up better.|主役はあなたの上着を着ている。ボタンのかけ方は上だ。|主角穿着你的外套，扣子扣得比你好。'],
    ['The first-class seat is on the stage. You are taken for a part of the play.|一等席は舞台の上だった。あなたも役者だと思われている。|一等座就在台上，大家以为你也是演员。', 'You turn a page of the programme. It gets a laugh.|番付をめくったら、客席が笑った。|你翻了一页戏单，台下笑了。', 'At the end you bow too. It would be rude not to.|最後はいっしょにおじぎした。しないのも失礼だから。|谢幕的时候你也鞠了躬，不鞠不礼貌。'],
  ],
};
