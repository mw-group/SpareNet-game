// Answer Isle: the story, person by person. Each person's scenes come in this order; `need` says when. Every line stands in
// English, Japanese and Chinese, each written for its own ear. A line belongs to the scene's person unless `by` names another;
// `by: ''` is what one sees, not what somebody says. One idea to a line: they are read on a phone.
// Kept by the platform and not in the game's files.
import type { Who } from '../data';
import type { Line, Story } from '../scenes';
import type { T3 } from '../words';

const l = (en: string, ja: string, zh: string, by?: Who | ''): Line => (by === undefined ? { en, ja, zh } : { by, en, ja, zh });

const t = (en: string, ja: string, zh: string): T3 => ({ en, ja, zh });

const story: Story = {
  scenes: [
    // ───────── Oto, who never left ─────────
    { id: 'oto1', who: 'oto', need: {}, lines: [
      l('So you are the new pier keeper. The town sent a letter. It did not send a pier.', 'あんたが新しい桟橋番かい。役場から手紙は来たよ。桟橋は来なかったけどね。', '你就是新来的码头看守？镇上寄了封信来，没寄码头来。'),
      l('The sea brings planks when the water drops. Pick up five and it will hold a person.', '潮が引くと板が流れつく。五枚も拾えば、人ひとりは乗れるさ。', '退潮的时候海会送木板来。捡五块，就撑得住一个人了。'),
      l('Before anyone mends anything here, I look at their hands. Yours will do.', '直すと言う人の手を、まず見ることにしてる。うん、悪くない手だ。', '谁说要在这儿修东西，我先看手。你这双，还行。'),
    ] },
    { id: 'oto2', who: 'oto', need: { built: ['pier'] }, gift: { coins: 20 }, lines: [
      l('It stands. Crooked, but so do I.', '立ったね。曲がってるけど、あたしだって曲がってる。', '立住了。是歪了点，我也歪。'),
      l('The four beds by the path are yours. Put in radishes, they forgive everything.', '道ばたの畑を四つ使いな。まずは大根がいい。何をしても許してくれる。', '路边那四块地归你。先种小萝卜，它什么都肯原谅。'),
      l('And if you leave them for a week, they wait. Plants here have nothing else to do.', '一週間ほっといても待ってるよ。ここの野菜はひまだからね。', '丢下一个星期也没事，它们会等。这儿的菜，反正闲着。'),
    ] },
    { id: 'oto3', who: 'oto', need: { day: 4, heart: 3 }, gift: { radish: 2 }, lines: [
      l('You heard it last evening. The ferry whistles when it passes.', 'ゆうべ聞いたろう。船が通るときの汽笛。', '昨晚你听见了吧，渡轮路过时那声汽笛。'),
      l('It is a question. "Is anyone there?" There used to be a bell on the hill, and it said yes.', 'あれは問いかけなんだよ。「だれかいるか」。丘に鐘があったころは、「いるよ」と返した。', '那是在问话。“有人在吗？”从前山上有口钟，会替我们答一声“在”。'),
      l('No answer, no landing. That is the ferry\'s oldest rule.', '返事のない島には着けない。船のいちばん古い決まりさ。', '没有回应，就不靠岸。这是渡轮最老的规矩。'),
      l('...Your soup is getting cold.', '……汁がさめるよ。', '……汤要凉了。'),
    ] },
    { id: 'oto4', who: 'oto', need: { day: 10, heart: 8 }, gift: { coins: 60 }, lines: [
      l('Twenty-two years ago there was a fog. You could not see your own knees.', '二十二年前、ひどい霧の晩があった。自分のひざも見えないくらいの。', '二十二年前有一夜大雾，低头连自己的膝盖都看不见。'),
      l('I rang from dusk. My arms, then my back, then only the rope and I hanging on it.', '日暮れから鳴らしたよ。腕で、背中で、しまいには綱にぶらさがって。', '我从天黑开始敲。先用胳膊，再用腰，最后整个人挂在绳子上。'),
      l('Near midnight the beam broke. The bell rolled down the hill, and then it was very quiet.', '真夜中まえに梁が折れた。鐘は丘をころがり落ちて、それきり、しんとした。', '快到半夜，横梁断了。钟滚下山去，然后就什么声音都没有了。'),
      l('The ferry whistled three times. I shouted. A person is not a bell.', '船は三べん鳴らした。あたしはどなったよ。でも、人は鐘じゃない。', '渡轮鸣了三次笛。我拼命喊。可人到底不是钟。'),
    ] },
    { id: 'oto5', who: 'oto', need: { day: 18, heart: 14, told: ['pell4'] }, answers: true, lines: [
      l('So it was lying in the mud. All this time I looked past that stone every morning.', '泥の中にいたのかい。毎朝あの丸い石をながめてたのに。', '原来它就躺在泥里。我每天早上都看着那块圆石头，看了这么多年。'),
      l('My daughter was on the ferry that night. She had written that she was coming home.', 'あの晩の船に、娘が乗ってたんだよ。帰ってくると手紙をよこしてね。', '那天晚上，我女儿就在船上。她写信说要回家来。'),
      l('The boat turned round. She thought I had let it be silent. We were both too proud to ask.', '船は引き返した。娘は、わざと鳴らさなかったと思ったのさ。二人とも、聞けない性分でね。', '船掉头走了。她以为是我故意不敲。我们两个都倔，谁也没开口问。'),
      l('Tonight I will stand on the hill and shout again. Somebody should be practising.', '今夜はまた丘でどなってみるよ。だれかが稽古しとかないとね。', '今晚我再上山喊一回。总得有人先练练。'),
    ] },
    { id: 'bell', who: 'oto', need: { day: 23, built: ['frame'], told: ['lune4', 'bibi4', 'maro4', 'teo4'] }, lines: [
      l('Fog. Of course it is fog.', '霧かい。そりゃあ、霧だろうさ。', '起雾了。当然得是雾。'),
      l('Everyone climbed the hill without being called. Ines holds the frame with both hands, though it does not need holding.', 'よびもしないのに、みんなが丘にのぼってきた。イネスは、ささえなくても立つ枠を両手でささえている。', '没人招呼，大家却都上了山。伊内丝两只手扶着钟架，其实它根本不用扶。', ''),
      l('My arms are old. Teo, take the rope below my hands. And you, keeper, above.', '腕はもう年だ。テオ、あたしの手の下をにぎりな。桟橋番さん、あんたは上を。', '我胳膊老了。提欧，你抓我手下面。看码头的，你抓上面。'),
      l('Wait for it. A bell never speaks first.', 'まだだよ。鐘は自分から話しかけたりしない。', '等着。钟从来不先开口。'),
    ] },
    { id: 'oto7', who: 'oto', need: { told: ['bell'] }, gift: { coins: 200 }, lines: [
      l('My daughter has slept until ten. In my house nobody sleeps until ten.', '娘ときたら、十時まで寝てたよ。うちで十時まで寝た人なんていないのに。', '我女儿睡到了十点。我家从来没人睡到十点。'),
      l('I did not wake her. I sat there and listened to it.', '起こさなかった。そばにすわって、寝息を聞いてた。', '我没叫她。就坐在旁边，听她睡觉。'),
      l('The town writes that the island stays on the timetable. They ask who did the repairs. I wrote: the tide.', '役場から、島は時刻表に残ると手紙が来た。だれが直したかと聞くから、潮だと書いといたよ。', '镇上来信，说小岛留在时刻表上了。还问是谁修的。我回信写：潮水。'),
    ] },

    // ───────── Maro, captain of the ferry ─────────
    { id: 'maro1', who: 'maro', need: { built: ['pier'] }, gift: { rope: 2 }, lines: [
      l('Ahoy. I may land here by daylight, if someone waves. You waved. I saw it, I wrote it down.', 'やあ。昼間なら、手をふる人がいれば着けていいことになってる。きみはふった。ちゃんと日誌に書いたよ。', '喂！白天只要有人招手，我就能靠岸。你招了手。我看见了，也写进日志了。'),
      l('In the evening it is different. In the evening the rule wants an answer from the shore.', '夕方はそうはいかない。夕方は、岸からの返事がいる決まりだ。', '晚上就不一样了。晚上按规矩，得岸上有回应才行。'),
      l('Here, some rope. A pier without rope is only a long table.', '綱をあげよう。綱のない桟橋なんて、ただの長い机だからね。', '给你些绳子。没有绳子的码头，不过是张长桌子。'),
    ] },
    { id: 'maro2', who: 'maro', need: { day: 5, heart: 3 }, gift: { coins: 40 }, lines: [
      l('The town gave me a form. "Answer from the shore: yes, no." Every evening one tick.', '役場の用紙があってね。「岸からの返事 あり・なし」。毎晩ひとつ丸をつける。', '镇上给了我一张表。“岸上回应：有／无”。每晚打一个勾。'),
      l('Eight thousand times no. When the book is full, they will strike the island off.', '「なし」が八千回だ。この帳面がいっぱいになったら、島は時刻表から消える。', '打了八千个“无”。等这个本子写满，小岛就要从时刻表上划掉了。'),
      l('It has twenty-odd pages left. I have started to write very small.', 'のこり二十何ページか。このごろは、うんと小さな字で書いてるよ。', '还剩二十来页。最近我字写得特别小。'),
    ] },
    { id: 'maro3', who: 'maro', need: { day: 12, heart: 8, told: ['oto4'] }, gift: { coins: 60 }, lines: [
      l('Oto told you about the fog. She did not tell you who was at the wheel.', 'オトさんから霧の晩の話を聞いたね。だれが舵を取ってたかは、言わなかったろう。', '阿音婆跟你讲了那场雾。她没说，当时是谁掌的舵。'),
      l('I was the mate. The old captain said: no answer, we turn. And I turned.', 'わたしだよ。まだ航海士だった。船長が「返事がない、戻るぞ」と言って、わたしは舵を切った。', '是我，那时候我还是大副。老船长说：没有回应，掉头。我就掉了头。'),
      l('Nobody has asked me to whistle since. The rule only says I must listen.', '決まりにあるのは「耳をすませ」だけでね。汽笛を鳴らせとは、だれにも言われてない。', '后来没有谁要我再鸣笛。规矩上只写着：要听。'),
    ] },
    { id: 'maro4', who: 'maro', need: { day: 20, told: ['oto5'] }, lines: [
      l('There is a woman who takes the last crossing every Friday. She does not get off anywhere.', '毎週金曜、最後の便に乗る女の人がいる。どこにも降りない。', '有位女士，每个星期五都坐末班船。哪站也不下。'),
      l('She stands on this side of the deck until the island has gone by.', '島が見えなくなるまで、こちら側の甲板に立ってるんだ。', '她就站在靠岛这一侧的甲板上，一直站到看不见岛为止。'),
      l('I am not allowed to tell you her name. No rule forbids me to say that she has Teo\'s ears.', '名前は規則で言えない。ただ、テオと同じ耳をしてる。それを言うなという規則はない。', '规定不准我说乘客的名字。没规定不准我说：她的耳朵跟提欧一模一样。'),
    ] },

    // ───────── Bibi, who buys and sells ─────────
    { id: 'bibi1', who: 'bibi', need: { built: ['pier'] }, gift: { glass: 2 }, lines: [
      l('A customer! Do not run away, I have rowed for two hours and I have opinions.', 'お客さんだ！ 逃げないで。二時間こいできたんだから、しゃべらせてよ。', '有客人！别跑，我划了两个小时的船，攒了一肚子话。'),
      l('I buy what you grow, catch or trip over. I sell planks and stones to people who hate walking.', '育てたもの、釣ったもの、けつまずいたもの、なんでも買うよ。歩くのがきらいな人には板と石を売る。', '你种的、钓的、走路绊到的，我都收。懒得走路的人，我还卖木板和石头。'),
      l('Sea glass is on the house. First one is always free. That is how I get you.', 'シーグラスはおまけ。さいしょはタダ。そうやって常連をつくるの。', '海玻璃送你。头一回总是免费的，老主顾就是这么来的。'),
    ] },
    { id: 'bibi2', who: 'bibi', need: { day: 6, heart: 4, bag: { crab: 2 } }, gift: { rope: 4, coins: 50 }, lines: [
      l('Two crabs! My cook in the harbour cries when he sees island crabs. From joy. I think.', 'カニ二匹！ 港の料理人はね、島のカニを見ると泣くの。うれしくて。たぶん。', '两只螃蟹！港口那个厨子一见岛上的螃蟹就哭。高兴的。应该是。'),
      l('Do you know what sells worst? Bells. Everybody wants to be called, nobody wants to answer.', 'いちばん売れないもの、知ってる？ 鐘。呼ばれたい人ばっかりで、返事したい人がいないのよ。', '你知道什么最难卖吗？钟。人人都想被人叫，没人想应声。'),
    ] },
    { id: 'bibi3', who: 'bibi', need: { day: 12, heart: 8 }, gift: { coins: 60 }, lines: [
      l('My lucky plate? Found it when I was seven, on this very beach. Real bronze.', 'このお守りの板？ 七つのとき、この浜で拾ったの。本物の青銅よ。', '我这块幸运牌？七岁那年就在这片沙滩上捡的，真青铜。'),
      l('There is writing on it, but the end is broken off. "I ask nothing, I..." I what?', '字があるんだけど、うしろが欠けてるの。「問わず、ただ……」。ただ、何よ？', '上面有字，可惜后半截断了。“我不发问，我只……”只什么呀？'),
      l('I have made up forty endings. "I ask nothing, I give discount." Terrible for business.', '続きを四十は考えたわ。「問わず、ただ値引く」。商売あがったり。', '我给它编了四十个结尾。“我不发问，我只打折。”生意都要做垮了。'),
    ] },
    { id: 'bibi4', who: 'bibi', need: { day: 18, heart: 11, built: ['raised'] }, answers: true, lines: [
      l('They say the bell from the mud has a gap in its rim. As wide as my thumb. As wide as my plate.', '泥から上げた鐘、ふちが欠けてるんだって。親指くらい。あたしの板と同じくらい。', '听说泥里拖出来的那口钟，边上缺了一块。拇指那么宽。跟我这块牌子一样宽。'),
      l('Look at the bell. "...answer." I ask nothing, I answer.', '鐘のほうに続きがあった。「こたえる」。問わず、ただこたえる。', '你看钟上。“……回答。”我不发问，我只回答。'),
      l('Take it. No, no price. Do not look at me like that, I will change my mind.', '持ってって。お代はいい。そんな顔で見ないで、気が変わるから。', '拿去。不要钱。别那样看我，再看我要反悔了。'),
    ] },

    // ───────── Teo, nine years old ─────────
    { id: 'teo1', who: 'teo', need: { day: 2 }, gift: { stone: 2 }, lines: [
      l('I am Teo. I am here for four seasons because Mama has to think.', 'ぼくテオ。季節四つぶん、ここにいるの。お母さんが考えごとするから。', '我叫提欧。我要在这儿住四个季节，因为妈妈要想事情。'),
      l('I count things. This island has 41 steps on the hill, 3 cats that are the same cat, and you.', 'ぼく、数えるのが仕事なんだ。丘の道が41歩、おんなじ猫が3びき、それから、きみ。', '我专门数东西。上山要走41步，有3只猫，其实是同一只，还有你。'),
      l('Grandma counted me too. She said one, and then nothing for a long time.', 'おばあちゃんもぼくを数えた。「ひとり」って。それから、ずっとだまってた。', '奶奶也数了我。她说“一个”，然后好久没说话。'),
    ] },
    { id: 'teo2', who: 'teo', need: { day: 4, heart: 2, told: ['oto3'], bag: { wood: 1 } }, gift: { coins: 20 }, answers: true, lines: [
      l('The ship asks if someone is there, and nobody says yes? That is rude!', '船が「だれかいる？」って聞いてるのに、だれも返事しないの？ しつれいだよ！', '船问有没有人，居然没人回答？太没礼貌了！'),
      l('Give me that wood. I have Grandma\'s big pot. She thinks it is in the kitchen.', 'その木、ちょうだい。おばあちゃんの大なべがあるんだ。台所にあると思ってるけど。', '把那根木头给我。我有奶奶的大锅，她还以为锅在厨房。'),
      l('Tonight I answer. It is only a pot. But it is a yes.', '今夜はぼくが返事する。なべだけど、ちゃんと「いるよ」だもん。', '今晚我来回答。虽然只是口锅，可它也是在说“在”。'),
    ] },
    { id: 'teo3', who: 'teo', need: { day: 9, heart: 6 }, gift: { glass: 3 }, lines: [
      l('I asked Grandma why Mama never comes. She peeled an entire potato in one piece.', 'お母さんはどうして来ないのって、おばあちゃんに聞いた。じゃがいもの皮が、一本につながったままむけてた。', '我问奶奶，妈妈为什么从来不来。奶奶把一整个土豆的皮削成了一长条，没断。'),
      l('That is what she does when the answer is long.', '返事が長くなるとき、ああなるんだ。', '答案太长的时候，她就会这样。'),
      l('I will ask Mama as well. Then I have two halves.', 'お母さんにも聞くよ。そしたら、半分ずつそろうから。', '我也要去问妈妈。这样就有两半了。'),
    ] },
    { id: 'teo4', who: 'teo', need: { day: 15, heart: 11, told: ['teo3'] }, gift: { rope: 3 }, lines: [
      l('I wrote to Mama. I wrote that the pier is good, and the food is good, and there is a bed free.', 'お母さんに手紙を書いた。桟橋はしっかりしてる、ごはんはおいしい、ふとんもひとつあいてるって。', '我给妈妈写信了。我写码头很结实，饭很好吃，还空着一张床。'),
      l('And I plaited a rope. It is for something heavy. I do not know what yet.', 'それから綱を編んだよ。なにか重いもの用。なにかは、まだわかんない。', '我还编了条绳子，要拿来吊很重的东西。是什么，我还不知道。'),
      l('Forty-one knots. One for each step up the hill.', '結び目は41。丘の道とおなじ。', '打了四十一个结，跟上山的步数一样多。'),
    ] },
    { id: 'teo5', who: 'teo', need: { told: ['bell'] }, gift: { strawberry: 3 }, lines: [
      l('Mama and Grandma talked until the lamp was empty. I counted, but I fell asleep at 600.', 'お母さんとおばあちゃん、ランプの油がなくなるまで話してたよ。数えてたけど、600でねちゃった。', '妈妈和奶奶一直说到灯油烧完。我在旁边数数，数到600就睡着了。'),
      l('I have the two halves now. They are the same story. They only started at different ends.', '半分がふたつそろった。おんなじ話だったよ。はじまりの場所がちがうだけで。', '两半都凑齐了。其实是同一个故事，只是一个从这头讲，一个从那头讲。'),
    ] },

    // ───────── Ines, who does not finish things ─────────
    { id: 'ines1', who: 'ines', need: { day: 3 }, gift: { wood: 3 }, lines: [
      l('I am only looking at the shed. I am not staying. I brought tools because I always bring tools.', '小屋を見にきただけ。泊まらない。道具は、いつも持ってるってだけ。', '我只是来看看这间棚子，不住下。带了工具，是因为我走哪儿都带工具。'),
      l('My father built half of this island. I am Ines. I have built a great many halves.', 'この島の半分は父が建てた。わたしはイネス。半分まで作ったものなら、たくさんある。', '这岛有一半是我父亲盖的。我叫伊内丝。我做过的东西，都只做了一半。'),
      l('Take the planks. They were going to be a cupboard.', '板、持っていって。戸棚になるはずだったの。', '这些木板你拿去吧。它们本来要当柜子的。'),
    ] },
    { id: 'ines2', who: 'ines', need: { day: 6, heart: 4, built: ['guest'] }, gift: { coins: 40, wood: 3 }, lines: [
      l('You put the very last tile on the guest house. I watched. I could not breathe.', '宿の屋根、最後の一枚までのせたでしょう。見てたら、息が止まった。', '客房的屋顶，你把最后一片瓦也盖上了。我在下面看着，气都不敢喘。'),
      l('As long as a thing is not finished, it cannot fail.', '終わらせなければ、こわれようがないから。', '东西只要没做完，就不会坏。'),
      l('My father finished everything. He said the beam on the hill would hold a hundred years.', '父はなんでも仕上げる人だった。丘の梁は百年もつ、と言ってた。', '我父亲什么都做得完。他说山上那根横梁能撑一百年。'),
    ] },
    { id: 'ines3', who: 'ines', need: { day: 11, heart: 8, built: ['benches'] }, gift: { coins: 80 }, answers: true, lines: [
      l('I sat on your bench. It creaks. You left it like that, and it is still a bench.', 'あなたの作ったベンチにすわった。きしむのね。それでも、ちゃんとベンチだった。', '我坐了你做的长椅。吱吱响。你就那么放着，可它照样是把长椅。'),
      l('So I put the fourth leg on a chair. It took me twenty years and then four minutes.', 'だから、いすに四本目の足をつけた。二十年と、四分かかった。', '所以我给一把椅子装上了第四条腿。花了二十年，又四分钟。'),
      l('Tonight when the ferry asks, I will hit the shed with my mallet. Do not tell anyone it is me.', '今夜、船が鳴いたら、小屋を木づちでたたくから。わたしだって言わないで。', '今晚船再问，我就拿木槌敲棚子。别告诉别人是我。'),
    ] },
    { id: 'ines4', who: 'ines', need: { day: 18, heart: 11, built: ['raised'], told: ['rui4'] }, lines: [
      l('Look inside the bell. There is a hook, and nothing on it.', '鐘の中を見て。かぎがあって、なにも下がってない。', '你看钟里面。有个钩子，上面什么都没挂。'),
      l('Now look at my mallet. Father gave it to me the week after the fog. It never sat right in the hand.', 'それから、この木づち。霧の晩の次の週に、父がくれたの。どうも手になじまないと思ってた。', '再看我这把槌子。那场雾之后一个星期，父亲给我的。我一直觉得它不趁手。'),
      l('He gave me the clapper, and he could not say so. All right. I will build the frame. All of it.', '父は鐘の舌だと言えずに、わたしによこしたのね。わかった。枠を作る。最後まで。', '他把钟舌给了我，却没说出口。好吧。钟架我来做。整个做完。'),
    ] },

    // ───────── Rui, who cooks ─────────
    { id: 'rui1', who: 'rui', need: { day: 4, built: ['stall'] }, gift: { coins: 30 }, lines: [
      l('A stall with a view, no customers, and wind from three sides. Perfect. I will take it.', '眺めよし、客なし、風は三方から。最高だ。この店、借りるよ。', '风景好，没客人，三面漏风。完美。这个摊子我要了。'),
      l('Rui. I had a restaurant with forty tables. I never once saw anybody eat.', 'ルイだ。四十卓の店をやってたけど、客が食べる顔を見たことは一度もない。', '我叫阿瑞。以前开过四十张桌子的馆子，一次也没见过客人吃饭的样子。'),
      l('Sell your things here, I pay better than the lady with the boat. She knows. She is furious.', '売り物はここへ持ってきな。船の姐さんより高く買う。本人も知ってて、怒ってる。', '东西拿到这儿来卖，我出价比船上那位大姐高。她知道，正生气呢。'),
    ] },
    { id: 'rui2', who: 'rui', need: { day: 7, heart: 4, bag: { clam: 3 } }, gift: { coins: 90 }, lines: [
      l('Three clams, water, a leek. Sit. No, there. I want to see your face.', '貝三つ、水、ねぎ。すわって。いや、そっち。顔が見えるほうに。', '三个蛤蜊，清水，一根葱。坐。不对，坐那边。我要看得见你的脸。'),
      l('You eat, and there is a moment when you stop thinking.', '食べているうちに、ふと、考えごとが止まった。', '你喝着喝着，有那么一会儿，什么也不想了。', ''),
      l('There! That! Forty tables, and I missed it every night.', 'それだ！ その顔だよ。四十卓あって、毎晩それを見のがしてた。', '就是这个！就是这一下！四十张桌子，我每天晚上都错过了。'),
    ] },
    { id: 'rui3', who: 'rui', need: { day: 13, heart: 8 }, gift: { coins: 60, tomato: 2 }, answers: true, lines: [
      l('My chopping board? Older than me. Grandmother left this island with one suitcase and that board.', 'このまな板？ わたしより年上だよ。ばあちゃんが島を出るとき、かばんひとつと、これだけ持ってた。', '这块砧板？比我岁数还大。我外婆离开这岛的时候，就带了一个箱子和它。'),
      l('The onion never slides on it. It smells of hill when it rains.', '玉ねぎがすべらない。雨の日は、なぜか丘のにおいがする。', '切洋葱从来不打滑。一下雨，它就有股山上的味道。'),
      l('I heard a pot last evening. And a shed. Fine. I own nine ladles.', 'ゆうべ、なべの音がしたな。小屋の音も。よし。うちには、おたまが九本ある。', '昨晚我听见有人敲锅，还有人敲棚子。行啊，我有九把勺子。'),
    ] },
    { id: 'rui4', who: 'rui', need: { day: 18, built: ['raised'] }, lines: [
      l('Ines came to eat. She did not eat. She stroked my chopping board.', 'イネスが食べにきて、食べなかった。ずっと、まな板をなでてた。', '伊内丝来吃饭，一口没动，一直在摸我的砧板。'),
      l('She says it is the middle of a beam. She knows her father\'s plane when she feels it.', '梁の真ん中だと言うんだ。父のかんなの跡は、さわればわかるって。', '她说这是一根横梁的中段。她父亲刨过的木头，她一摸就知道。'),
      l('Grandmother heard it break. She must have gone up in the dark and picked it out of the grass.', 'ばあちゃんは、折れる音を聞いたんだな。それで暗い中をのぼって、草の中から拾った。', '外婆一定是听见它断了，摸黑上山，从草里把它捡了回来。'),
      l('Take it. I can cut onions on anything. A bell cannot hang on anything.', '持っていきな。玉ねぎはどこでも切れる。鐘は、どこにでもは下がれない。', '拿去吧。洋葱在哪儿都能切，钟可不是在哪儿都能挂。'),
    ] },

    // ───────── Pell, who measures the tide ─────────
    { id: 'pell1', who: 'pell', need: { day: 5, built: ['guest'] }, gift: { coins: 30 }, lines: [
      l('Please do not step there. There. Or there. I am measuring.', 'そこ、ふまないでください。そこも。あ、そこも。測ってますので。', '请别踩那儿。那儿也别踩。还有那儿。我在测量。'),
      l('Pell, tides. I have predicted the low water of this island for six years. Always wrong.', 'ペルです。潮の研究を。この島の干潮を六年予測して、六年はずしています。', '我叫佩尔，研究潮汐。这座岛的低潮时间，我预测了六年，错了六年。'),
      l('By exactly eleven minutes. If I were wrong by different amounts I could sleep.', '毎回、きっかり十一分。ばらばらにはずれるなら、まだ眠れるんですが。', '每次都正好差十一分钟。要是错得参差不齐，我还能睡得着。'),
    ] },
    { id: 'pell2', who: 'pell', need: { day: 8, heart: 3, low: true }, gift: { clam: 2, coins: 30 }, lines: [
      l('Low water. Come and look. For one hour the sea forgets that this belongs to it.', '干潮です。見てください。一時間だけ、海がここを自分のものだと忘れるんです。', '低潮了，快来看。有那么一个小时，海忘了这儿是它的地方。'),
      l('Everything it has taken lies here quite openly. People never look. They think it is mud.', 'さらっていったものが、みんな、かくさずに置いてある。だれも見ませんけどね。泥だと思って。', '它拿走的东西，全都大大方方摆在这儿。人们从来不看，以为只是泥。'),
    ] },
    { id: 'pell3', who: 'pell', need: { day: 13, heart: 7, told: ['oto4'] }, gift: { coins: 80 }, answers: true, lines: [
      l('I have it! My tables begin with the island\'s own old records. All in one hand. Signed "O".', 'わかりました！ わたしの表は、島の古い記録がもとなんです。ずっと同じ人の字で、署名は「オ」。', '我明白了！我的潮汐表，是从岛上的老记录推算来的。同一个人的笔迹，署名是个“音”字。'),
      l('She rang the bell at each low water, then wrote it down. Eleven minutes: the way up the hill.', '干潮を見てから丘にのぼって、鐘を鳴らして、それから書いた。十一分は、丘をのぼる時間だったんです。', '她看见低潮，先上山敲钟，然后才记时间。那十一分钟，是上山的路。'),
      l('Six years I corrected the sea, and it was an old woman walking.', '六年間、海を直そうとしていました。歩いていたのは、オトさんだったのに。', '六年来我一直在修正大海，原来是一位老太太在走路。'),
      l('I would like to answer tonight. I have a whistle. It is calibrated.', '今夜はわたしも返事をします。笛がありますから。調整ずみの。', '今晚我也想回答。我有个哨子。校准过的。'),
    ] },
    { id: 'pell4', who: 'pell', need: { day: 17, heart: 9, low: true, built: ['bridge'] }, lines: [
      l('Lowest water of the year, and this time to the minute! Now look at that round stone.', '一年でいちばんの大潮です。しかも時間ぴったり！ あの丸い石を見てください。', '全年最低的潮位，这次一分钟都没差！你看那块圆石头。'),
      l('Barnacles do not grow in a ring. Unless there is a rim underneath.', 'フジツボは、輪になっては生えません。下に、ふちがあるのでなければ。', '藤壶不会长成一圈，除非底下有一道边。'),
      l('It is not a stone. It has been lying there for twenty-two years with its mouth in the mud.', '石じゃない。二十二年、泥に口をふさがれて、ここにいたんです。', '那不是石头。它的嘴埋在泥里，在这儿躺了二十二年。'),
      l('Rope and planks, and we can roll it up when the water helps us.', '綱と板があれば、潮の力を借りて引き上げられます。', '有绳子和木板，再借一把潮水的力，就能把它拉上来。'),
    ] },

    // ───────── Lune, who tunes pianos ─────────
    { id: 'lune1', who: 'lune', need: { day: 8, built: ['guest'] }, gift: { coins: 30 }, lines: [
      l('Would you say that again on this side? The other ear has retired.', 'もう一度、こっちがわで言ってくれる？ 反対の耳は引退したの。', '能到这边再说一遍吗？那边的耳朵已经退休了。'),
      l('Lune. I tuned pianos for thirty years. Then one morning the high notes had moved out.', 'ルネ。ピアノの調律を三十年。ある朝起きたら、高い音がみんな引っ越してた。', '我叫鲁内，调了三十年钢琴。有天早上醒来，高音全都搬走了。'),
      l('They said: go somewhere quiet. I wanted to hit them. It was quiet enough.', '「静かなところへ行きなさい」って言われてね。もう十分、静かだっていうのに。', '他们劝我找个安静的地方。我真想揍他们。我这儿还不够安静吗。'),
    ] },
    { id: 'lune2', who: 'lune', need: { day: 11, heart: 3 }, gift: { coins: 40, glass: 2 }, lines: [
      l('Put your hand on the pier rail when the ferry whistles. There. In the wood.', '船が鳴いたら、桟橋の手すりにさわってみて。ほら、木の中。', '渡轮鸣笛的时候，把手放在码头的栏杆上。感觉到了吗？在木头里。'),
      l('I hear it with my wrist. Two notes, the second one higher. That is how one asks.', '手首で聞こえるの。音はふたつ、あとのほうが高い。たずねるときの言い方よ。', '我是用手腕听见的。两个音，后一个高一点。人问话，就是这个调子。'),
      l('A question like that wants one low note back. I have been carrying it about all day.', 'ああ聞かれたら、返すのは低い音ひとつ。きょう一日、ずっとその音を持ち歩いてる。', '这样的问话，得回它一个低音，一个就够。我揣着这个音走了一整天。'),
    ] },
    { id: 'lune3', who: 'lune', need: { day: 16, heart: 7, built: ['lamps'] }, gift: { coins: 80 }, answers: true, lines: [
      l('A pot, a shed, ladles, a whistle. It is a terrible orchestra. None of them is in tune.', 'なべに、小屋に、おたまに、笛。ひどい楽団ね。ひとつも合ってない。', '锅、棚子、勺子、哨子。这乐队太糟了，没一个在调上。'),
      l('I have not laughed like that since my ear left.', 'こんなに笑ったの、耳が引退してからはじめて。', '自从耳朵退休以后，我还没这么笑过。'),
      l('Tonight I sing the low note underneath. If I am wrong, you must tell me on the left.', '今夜は下で低い音を歌うわ。はずれてたら、左がわから教えて。', '今晚我在底下唱那个低音。要是跑调了，记得到左边来告诉我。'),
    ] },
    { id: 'lune4', who: 'lune', need: { day: 20, heart: 9, built: ['frame'] }, lines: [
      l('Do not strike it yet. Let me lean my forehead on it.', 'まだ鳴らさないで。おでこを当てさせて。', '先别敲。让我把额头贴上去。'),
      l('She closes her eyes, taps the rim once with a fingernail, and stands there for a long time.', 'ルネは目をとじ、つめの先でふちを一度たたいて、長いことそのまま立っていた。', '她闭上眼，用指甲在钟沿上轻轻弹了一下，站了很久。', ''),
      l('It has the note. The very same. All these years in the mud it had it, and nobody asked.', 'この音よ。わたしが持ち歩いてたのと同じ。泥の中でずっと持ってたのに、だれも聞かなかったのね。', '它有那个音，一模一样。这些年它在泥里一直留着，只是没人问过它。'),
      l('There is nothing to tune. Wait for the fog, and tell Oto.', '直すところはない。あとは霧を待って、オトさんにつたえて。', '没有什么要调的。等雾来，去告诉阿音婆吧。'),
    ] },
  ],
  /** What people say when there is nothing special. The last one of each is for rain, snow and fog. */
  chat: {
    oto: [t('Sit down for a moment. The sea does not run away.', 'すこしすわりな。海はにげないよ。', '坐一会儿吧。海又不会跑。'), t('Your radishes look at me when I pass.', 'あんたの大根、通るたびにこっちを見てるよ。', '我路过的时候，你那些萝卜都在看我。'), t('I counted the planks of the pier. I do that instead of sheep.', '桟橋の板を数えたよ。羊のかわりさ。', '我数了数码头的木板。别人数羊，我数这个。'), t('Good weather for soup.', '汁ものによい天気だ。', '这种天气，适合喝汤。')],
    maro: [t('Eleven minutes on the water, and nobody asks me anything. I like my work.', '海の上に十一分。だれもなにも聞いてこない。いい仕事だよ。', '在海上十一分钟，没人问我任何事。我喜欢这份工作。'), t('She pulls a little to the left today. The boat. Not my wife.', '今日はすこし左にまがる。船の話だよ。女房じゃない。', '今天有点往左偏。我说的是船，不是我太太。'), t('From out there your island looks like a loaf of bread.', '沖から見ると、この島はパンみたいだ。', '从海上看，这座岛像一块面包。'), t('In this weather I steer by the smell of soup.', 'こんな日は、汁のにおいをたよりに舵をとる。', '这种天气，我靠汤的香味认路。')],
    bibi: [t('If it is broken, it is old. If it is very broken, it is antique!', 'こわれてたら中古。ひどくこわれてたら、骨とう品！', '坏了的叫旧货。坏得厉害的，叫古董！'), t('I sold a chair today and bought it back. I missed it.', '今日いすを売って、買いもどしちゃった。さみしくて。', '我今天卖了把椅子，又买回来了。想它。'), t('Show me what you have. No, slowly. I enjoy this part.', '見せて見せて。あ、ゆっくりね。ここが楽しいんだから。', '给我看看你有什么。慢点儿，我最喜欢这一步。'), t('Rain is free water. Do you want to buy some?', '雨はただの水。ねえ、買わない？', '雨是免费的水。你要买点吗？')],
    teo: [t('I found a crab with one big hand. He won.', '片手だけ大きいカニがいたよ。負けた。', '我碰到一只大钳子螃蟹。它赢了。'), t('Can you walk the path without stepping on a shadow? I can.', '影をふまないで道を歩ける？ ぼくはできる。', '你能不踩到影子走完这条路吗？我能。'), t('Running on the pier is not allowed. So I walk very fast.', '桟橋は走っちゃだめなんだ。だから、すごく速く歩いてる。', '码头上不准跑。所以我走得特别快。'), t('This puddle is deeper than yesterday. I checked.', 'この水たまり、きのうより深い。たしかめた。', '这个水坑比昨天深。我试过了。')],
    ines: [t('That nail is not crooked. It is thinking.', 'そのくぎは曲がってるんじゃない。考えてるの。', '那根钉子没歪。它在想事情。'), t('Do you hear the pier? It creaks in a different place every day.', '桟橋の音、聞こえる？ 毎日ちがうところがきしむの。', '你听码头，每天吱呀响的地方都不一样。'), t('I will finish it tomorrow. I even wrote it down.', '明日しあげるつもり。ちゃんと書いておいた。', '明天就做完。我都记下来了。'), t('Wet wood is honest. It shows every mistake.', 'ぬれた木は正直ね。失敗がぜんぶ見える。', '湿木头很老实，哪里做错了都看得见。')],
    rui: [t('Smell that. No, not with your nose. With your stomach.', 'においをかいで。鼻じゃなくて、おなかで。', '闻闻看。别用鼻子，用肚子闻。'), t('A gull stole a dumpling. I am a little proud.', 'カモメに団子をとられた。ちょっと、うれしい。', '海鸥偷了我一个丸子。我有点得意。'), t('Salt from here, water from here. Only the cook is from somewhere else.', '塩もここ、水もここ。よそから来たのは料理人だけだ。', '盐是这儿的，水是这儿的，只有厨子是外来的。'), t('Come under the roof. Soup counts as an umbrella.', '屋根の下へおいで。汁も、かさのうちさ。', '到棚子底下来。热汤也算一把伞。')],
    pell: [t('The tide is moving nicely today. I am almost relaxed.', '今日の潮はきれいに動いています。めずらしく、くつろいでいます。', '今天的潮水走得很漂亮。我几乎放松下来了。'), t('I have numbered the puddles. That one is forty.', '水たまりに番号をつけました。あれは四十番です。', '我给水坑编了号。那个是四十号。'), t('A snail needs one whole tide to cross this stone. Did you know?', 'この石をわたるのに、貝は潮ひとつぶんかかるんですよ。', '你知道吗，螺要花一整个潮汐才能爬过这块石头。'), t('Do not worry about my notebook. It is waterproof. I am not.', '手帳のご心配はいりません。防水です。わたしはちがいますが。', '请别担心我的笔记本，它防水。我不防。')],
    lune: [t('Stand on my left. Good. Now the sea is louder than you.', '左がわに立って。そう。これで海のほうが、あなたより大きい。', '站我左边。好。现在海的声音比你大了。'), t('Your steps are in three-four time. Did you know?', 'あなたの足音、三拍子なのよ。知ってた？', '你走路是三拍子的，你知道吗？'), t('I used to dislike gulls. They are only flat, not mean.', '昔はカモメがきらいだった。音が低めなだけで、わるい子じゃないの。', '我以前不喜欢海鸥。它们只是音偏低，不是坏。'), t('Everything is softer today. I like that.', '今日はなにもかも、音がやわらかい。好きよ。', '今天什么声音都软软的。我喜欢。')],
  },
  thanks: {
    oto: t('Hm. Good. Take this, and do not argue.', 'ふん、いいね。とっときな。文句は聞かないよ。', '嗯，不错。拿着，别跟我推。'), maro: t('That goes into the log, under "good things".', '日誌の「よかったこと」に書いておくよ。', '这得写进日志，记在“好事”那一页。'), bibi: t('Oh! I would have paid double. Do not tell me I said that.', 'わあ！ 倍でも買ったのに。いまのは聞かなかったことにして。', '哇！出双倍我都买。刚才那句当没听见。'), teo: t('For me? All of it?', 'ぼくに？ ぜんぶ？', '给我的？全部？'),
    ines: t('Exactly what I needed. I think. Yes.', 'ちょうどほしかったもの。たぶん。うん、そう。', '正是我要的。大概。嗯，没错。'), rui: t('Look at that! Tonight nobody goes to bed hungry.', 'いいのが来た！ 今夜はだれもひもじくないぞ。', '瞧瞧这个！今晚谁也不会饿着睡。'), pell: t('Thank you. I shall enter it as a very good sample.', 'ありがとうございます。とてもよい標本、と記録します。', '谢谢。我会记成“非常好的样本”。'), lune: t('It even sounds fresh.', '音まで新鮮だわ。', '连声音都是新鲜的。'),
  },
  /** The evening in the fog, when the bell answers. */
  finale: [
    t('The bell says one word, and the whole island says it too.', '鐘がひとこと。それを、島じゅうがくりかえす。', '钟说了一个字，整座岛都跟着说了一遍。'),
    t('Out in the fog a light turns round. It does not turn away.', '霧の沖で、明かりがひとつ、むきをかえる。遠ざからない。', '雾里有一盏灯转了方向。它没有转身离开。'),
    t('The ferry comes in at night, for the first time in twenty-two years. Somebody is standing at the bow.', '二十二年ぶりに、夜の船が着く。へさきに、だれか立っている。', '二十二年来第一次，渡轮在夜里靠岸。船头站着一个人。'),
    t('Oto lets go of the rope. "You are late," she says. "I know," says her daughter.', 'オトが綱をはなす。「おそかったね」。「うん」と、娘が言う。', '阿音婆松开绳子。“你来晚了。”她说。“我知道。”女儿说。'),
  ],
};
export default story;
