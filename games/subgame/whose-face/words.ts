// All texts, each language written for itself.
import type { Ctx } from '../../../engine/api/core';

export type T3 = readonly [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): 0 | 1 | 2 => { const l = ctx.platform.lang; return l.startsWith('ja') ? 1 : l.startsWith('zh') ? 2 : 0; };
export const say = (ctx: Ctx, t: T3, n: number | string = ''): string => t[langOf(ctx)].replace('{n}', String(n));

export const W: Record<string, T3> = {
  title: ['Whose Face Today', 'きょうは誰の顔', '今天戴谁的脸'],
  blurb: ['Four clans hold four grudges.\nPut on the right face and let them settle it.', '牛は烏を、烏は猿を、猿は獺を、獺は牛を恨んでいる。\nさて、誰になろう。', '四家结着一圈仇。\n你是谁，看你戴哪张脸。'],
  start: ['Up the hill', '山をのぼる', '上山'], go: ['Go on', 'つづける', '接着走'], help: ['How to play', 'あそびかた', '玩法'], sets: ['Settings', '設定', '设置'], music: ['Hill sounds', '山の音', '山里的声音'], on: ['On', 'あり', '开'], off: ['Off', 'なし', '关'], reset: ['Start over', 'はじめから', '从头来过'], yes: ['Yes', 'はい', '好'], no: ['No', 'やめる', '不了'], ok: ['Good', 'よし', '好'],
  cross: ['The crossroads', '辻', '路口'], off2: ['Set off', '出発', '上路'], table: ['Long table', '長い食卓', '长桌'], pickTwo: ['Take two faces', '顔を二つえらぶ', '挑两张脸带上'], pickOne: ['Take one face', '顔を一つえらぶ', '只带一张脸'], noFace: ['No face yet. There is a stick.', '顔はまだない。棒がある。', '还没有脸，手里有根棍。'],
  carve: ['Carving', '彫り', '雕工'], carveIs: ['Friends hit harder', '仲間の力が 強くなる', '同伴更有力'], lacquer: ['Lacquer', '漆', '漆'], lacquerIs: ['Sticks later, friends are quicker', '面は長もち、仲間は早わざ', '脸粘得慢 同伴出手快'], legs: ['Legs', '足腰', '腿脚'], legsIs: ['More breath, longer stride', 'たおれにくく、足も速い', '更经打，走得快'], full: ['As good as it gets', 'これで十分', '到顶了'],
  hates: ['holds a grudge against', 'が恨む相手', '恨'], ring: ['Who hates whom', '誰が誰を恨む', '谁恨谁'], locked: ['Not yet', 'まだ', '还没到'], badge: ['Walk {n} home together', '{n} 人そろって帰る', '带满 {n} 人回家'],
  first: ['Face one', 'ひとつめの顔', '第一张'], second: ['Face two', 'ふたつめの顔', '第二张'], doit: ['Do it', 'それっ', '动手'], rest: ['A short rest', 'ひと休み', '歇一会儿'], back: ['Go on', 'つづける', '继续'], leave: ['Back to the crossroads', '辻へもどる', '回路口'],
  tMove: ['Drag on the left to walk.', '左がわをなぞると歩く。', '左边拖动，就能走路。'], tMoveK: ['Arrow keys walk. C swings the stick.', '矢印キーで歩く。Cで棒をふる。', '方向键走路，C 挥棍子。'], tMoveP: ['The stick walks. A swings.', 'スティックで歩く。Aでふる。', '摇杆走路，A 挥棍子。'],
  tHit: ['Bare-faced, everyone is after you. Knock the ox mask off!', '素顔だと、みんなが追ってくる。牛の面をたたき落とそう！', '露着真脸，谁都追你。把牛的面具敲下来！'], tGot: ['An ox face. Put it on.', '牛の顔だ。かぶってみよう。', '一张牛脸。戴上试试。'], family: ['They think you\'re family.', '仲間だと思われている。', '他们当你是自家人。'], tWalk: ['Walk near the crows. Your oxen will see to it.', '烏に近づこう。あとは牛がやってくれる。', '往鸦那边走，剩下的牛会办。'], tAct: ['As an ox, you stamp and they charge.', '牛の顔なら、足をふみ鳴らすと突っこむ。', '戴着牛脸一跺脚，它们就冲。'],
  tSwap: ['Two faces now. The ones you leave stay behind.', '顔が二つ。ぬいだ顔の仲間は、その場に残る。', '有两张脸了。换了脸，原来的同伴就留下。'], tStuck: ['Take it off before it sticks.', 'くっつく前に、はずして。', '再不摘，就摘不下来了。'], stuck: ['It stuck! Six seconds.', 'くっついた！　六秒がまん。', '粘住了！得等六秒。'], tFlip: ['Change faces just before the blow and it hits air.', 'なぐられる直前に顔を替えると、空ぶりする。', '他出手前一刻换脸，那一下就打空。'], miss: ['Family? He stops in mid-swing.', '身内？　こぶしが止まった。', '自家人？他愣住了。'], come: ['Somebody at the edge has heard about you.', '端のほうから、うわさを聞いてやって来た。', '场边有人听说你了。'],
  open: ['The gate is open.', '門があいた。', '栅门开了。'], tBull: ['He won\'t touch an ox. Wear the crow and let him run into the posts.', '牛には手を出さない。烏の顔で、柱にぶつけよう。', '他不打牛。戴上鸦脸，引他去撞柱子。'], tTwo: ['Watch which face is in front, then wear the one it hates.', '前を向いた顔をよく見て、その顔が恨む顔をかぶろう。', '看清她哪张脸朝前，再戴它恨的那张。'], tFlood: ['Make them ram the sluice three times.', '水門に三回ぶつけさせよう。', '引他们撞木闸，撞三下就放水。'], tFog: ['In the fog only faces show.', '霧の中では、顔だけが見える。', '雾里只看得见脸。'], tElder: ['An elder. Wear that face and do your part right beside it.', '長老だ。同じ顔をかぶり、そばで合図しよう。', '是位长辈。戴上同族的脸，到它跟前动一下手。'], stolen: ['Hey! That was my face!', 'あっ、わたしの顔！', '哎！那是我的脸！'], got: ['Got it back.', 'とり返した。', '拿回来了。'],
  own: ['That one was mine. The real one.', 'それは、ほんとの顔だよ。', '那张……是我自己的脸。'], crowd: ['They came up the hill for you. With nothing on your face.', 'みんな登ってきたね。何もかぶっていない、きみのために。', '他们上山来找你。你脸上什么也没有。'], polite: ['I was polite to all four. So no one kept a place for me.', '四つの家に、よい顔をした。だから、どこにも席がない。', '四家我都给过好脸色，结果哪家都没给我留座。'], may: ['Yours fits me well. May I?', 'あなたのは、よく合いそうだ。借りても？', '你这张合适我。借来戴戴？'],
  won: ['{n} came home with you.', '{n} 人といっしょに帰ってきた。', '{n} 个人跟你一起回来了。'], alone: ['You came home alone.', 'ひとりで帰ってきた。', '你一个人回来了。'], down: ['You wake at the crossroads. {n} pinecones left.', '辻で目がさめた。松ぼっくり {n} 個。', '在路口醒了。松果还剩 {n} 个。'], cones: ['Pinecones +{n}', '松ぼっくり +{n}', '松果 +{n}'], fullTeam: ['Nobody was left behind.', '誰も置いてこなかった。', '一个都没落下。'], newFace: ['A new face', '新しい顔', '新的脸'], onward: ['To the crossroads', '辻へ', '去路口'], again: ['Once more', 'もう一度', '再走一遍'], time: ['{n} s', '{n} 秒', '{n} 秒'], best: ['Best {n} s', '最短 {n} 秒', '最快 {n} 秒'],
  seats: ['{n} of 96 at the table', '食卓に {n} / 96 人', '长桌坐了 {n} / 96 人'], empty: ['An empty seat. Someone up the hill still wears a mask.', '空いた席。山の上で、まだ面をかぶっている人がいる。', '空着的座位。山上还有人戴着面具。'], stories: ['Who started it?', 'はじめたのは誰？', '到底谁先惹的谁'], elderNo: ['An elder up the hill knows this part.', 'この先は、山の長老が知っている。', '这一段，要问山上的长辈。'],
  plain: ['As it is', 'いつもの恨み', '原来的仇'], rev: ['Grudges reversed', 'あべこべの恨み', '反着恨'], one: ['One face over the hill', '顔ひとつで山ごえ', '一张脸过山'], modes: ['After the feast', 'ごちそうのあと', '吃过饭以后'],
  end1: ['That year everyone was wearing someone else\'s face.', 'あの年は、みんなが誰かの顔をかぶっていた。', '那年，大家戴的都是别人的脸。'], end2: ['So nobody ever did find out who started it. The soup is getting cold.', 'だから、はじめたのが誰かは、わからずじまい。汁がさめるよ。', '所以到底谁先惹的谁，谁也说不清了。汤要凉了。'], end3: ['There is a chair for the one without a face, too.', '顔のない人の席も、ひとつある。', '没有脸的人，也有一把椅子。'],
  me1: ['Don\'t look at me. I\'m an ox.', '見ないで。いま牛だから。', '别看我，我现在是牛。'], me2: ['How long have you two been angry? …You don\'t know either.', 'いつから怒ってるの？……ふたりとも忘れたんだ。', '你们俩吵多久了？……你们也不记得啦。'], me3: ['My own face is the one everybody chases. That\'s not fair.', 'ほんとの顔のときだけ、みんな追いかけてくる。', '偏偏我自己这张脸，谁见了都追。'],
};
export const CLAN: Record<string, T3> = { ox: ['Ox', '牛', '牛'], crow: ['Crow', '烏', '鸦'], ape: ['Monkey', '猿', '猴'], otter: ['Otter', '獺', '獭'], oxape: ['Half ox, half monkey', '牛と猿の半面', '半牛半猴'], crowotter: ['Half crow, half otter', '烏と獺の半面', '半鸦半獭'] };
export const DOES: Record<string, T3> = {
  ox: ['Stamp: your friends charge.', '足ぶみ：仲間がいっせいに突っこむ。', '跺脚：同伴一齐往前冲。'], crow: ['Caw: your friends dive at the farthest one.', 'ひと鳴き：仲間がいちばん遠い相手へ飛ぶ。', '叫一声：同伴扑向最远的那个。'], ape: ['Throw fruit: everyone goes for whoever it hits.', '果物を投げる：当たった相手をみんなでねらう。', '扔果子：砸中谁，大家就打谁。'], otter: ['Splash: whoever is near slips.', '水かけ：近くの相手がすべる。', '泼水：身边的人站不稳。'], oxape: ['Twice the friends, twice the chasers. Sticks twice as fast.', '仲間も追っ手も二倍。くっつくのも二倍はやい。', '同伴多一家，追兵也多一家，粘得也快一倍。'], crowotter: ['Twice the friends, twice the chasers. Sticks twice as fast.', '仲間も追っ手も二倍。くっつくのも二倍はやい。', '同伴多一家，追兵也多一家，粘得也快一倍。'],
};
export const PLACE: readonly T3[] = [['Mouth of the Pass', '峠口の草はら', '山口草坡'], ['Threshing Floor', 'もみ干し場', '晒谷台'], ['Orchard', '果樹の林', '果子林'], ['Crooked-Neck Bridge', '首かしげ橋', '歪脖桥'], ['Stone Pool', '石の淵', '石潭'], ['Three-Way Market', '三つまた市', '三岔集'], ['Nest Cliff', '鳥の巣がけ', '鸟窝崖'], ['The Stage', '芝居小屋', '戏台'], ['Flush Ditch', '水ぬき溝', '冲水沟'], ['Four Families\' Graves', '四家の墓', '四家坟'], ['Fog Top', '霧のいただき', '雾顶'], ['Someone Without a Face', '顔のない人', '没有脸的人']];
export const HELP: readonly T3[] = [
  ['Ox hates crow, crow hates monkey, monkey hates otter, otter hates ox.', '牛は烏を、烏は猿を、猿は獺を、獺は牛を恨んでいる。', '牛恨鸦，鸦恨猴，猴恨獭，獭恨牛。'],
  ['Wear a face and that clan walks with you. Lead them close to whoever they hate, or whoever is after you.', '顔をかぶると、その一族がついてくる。恨む相手や、追ってくる相手のそばへ連れていこう。', '戴上哪家的脸，哪家就跟着你。带他们走近仇家，或者走近追你的人。'],
  ['Stand still for two seconds and your friends sit down.', '二秒立ちどまると、仲間はすわってしまう。', '你站着两秒不动，同伴就坐下了。'],
  ['A face worn too long sticks for six seconds. Your own face lets it fade, but then everybody chases you, and only your stick is left.', '長くかぶると、六秒くっつく。素顔でいれば薄れるが、みんなに追われ、たよりは棒だけ。', '一张脸戴太久，会粘住六秒。露出真脸能缓一缓，可这时谁都追你，只有手里的棍子靠得住。'],
  ['Knock off a mask and a villager goes home. Friends who walk to the end bring twice the pinecones.', '面を落とせば村人にもどる。最後までいっしょに歩いた仲間は、松ぼっくりを倍くれる。', '面具打落，他就变回村民。跟你走到底的同伴，松果给双份。'],
  ['Keys: arrows, Z and X for faces, C to act. Pad: stick, X, B, A.', 'キー：矢印、ZとXで顔、Cで動作。パッド：スティック、X、B、A。', '键盘：方向键，Z、X 换脸，C 动手。手柄：摇杆，X、B、A。'],
];
export const STORY: Record<string, T3> = {
  crow: ['Crow: We never stole the grain. We were asked to watch it, and we watched it all the way home.', '烏の長老：盗んだんじゃない。見ていてくれと言われたから、家まで見とどけただけだ。', '鸦长辈：谷子不是偷的。人家叫我们看着，我们就一路看着，看到家了。'], otter: ['Otter: The water was muddy before the oxen came. We only said so afterwards.', '獺の長老：水は、牛が来るまえから濁っていた。そう言ったのは、あとになってからだが。', '獭长辈：牛来以前，水就是浑的。这话我们是后来才说的。'],
  ape: ['Monkey: The nest fell by itself. We climbed up to put it back. Nobody looks good halfway up a tree.', '猿の長老：巣はひとりでに落ちた。もどそうと登ったんだ。木の途中にいるやつは、みんな悪者に見える。', '猴长辈：窝是自己掉的，我们爬上去放回来。爬到一半的人，怎么看都像贼。'], ox: ['Ox: I remember a great deal of shouting. I shouted too. I have been meaning to ask what about.', '牛の長老：ひどい言い合いだった。わしも叫んだ。何のことだったか、聞こうと思ってそのままだ。', '牛长辈：我记得吵得很凶，我也跟着吼。一直想问问，吼的是什么事。'],
};
const F = (s: string): [T3, T3][] => s.trim().split('\n').map((l) => { const p = l.split('|').map((x) => x.trim()); return [[p[0], p[1], p[2]], [p[3], p[4], p[5]]]; });
/** Ninety-six people, eight from every stretch: name and one sentence. */
export const FOLK: readonly [T3, T3][] = F(`
Tofu seller|豆腐屋|卖豆腐的|I had tofu on my back the whole time.|ずっと豆腐をしょったままだった。|背上那板豆腐，一直没放下。
Carter|馬方|赶车的|Has anyone seen my cart?|荷車を見なかったかい。|谁看见我的车了？
Schoolteacher|寺子屋の先生|教书的|I shall not mention this in class.|教室では言わないでおこう。|这事课上就不讲了。
Goose girl|がちょう番の娘|放鹅的姑娘|The geese knew me all along.|がちょうは、わかっていたみたい。|鹅早就认出我了。
Roof mender|屋根ふき|修屋顶的|I sat on a roof as a crow. It leaks.|烏のまま屋根にいた。雨もりするよ。|当鸦那阵子我蹲在房顶上，那儿漏雨。
Old Pan|パンじいさん|老潘|My back is better. Odd.|腰がよくなった。ふしぎだ。|腰倒好了，怪事。
Egg woman|卵売り|卖鸡蛋的|Not one broken. Count them.|ひとつも割れてないよ。数えてごらん。|一个没破，你数数。
Letter carrier|飛脚|送信的|I am three weeks late, then.|じゃあ、三週間の遅れだ。|那我迟了三个礼拜。
Miller|粉ひき|磨面的|I smell of ox. It suits me.|牛くさい。似合ってるだろ。|一身牛味，还挺合适。
Broom maker|ほうき職人|扎扫帚的|I swept the whole hill with my tail.|しっぽで山じゅう掃いた。|我拿尾巴把山扫了一遍。
Rice farmer|米農家|种稻的|Who was chasing the crows? I was the crow.|烏を追ったのは誰だ。烏はおれだ。|谁在赶鸦？鸦是我。
His wife|そのおかみさん|他媳妇|I was the one chasing him.|追いかけたのは、わたし。|赶他的是我。
Bell ringer|鐘つき|敲钟的|What time is it, please?|いま、何どきだい。|劳驾，几点了？
Grandson Bo|孫のボー|孙子阿波|Can I keep the wings?|つばさ、もらっていい？|翅膀能给我吗？
Sieve mender|ざる直し|补筛子的|Everything runs through my hands.|なんでも手からこぼれる。|什么东西到我手里都漏。
Night watchman|夜回り|打更的|I slept. Do not write that down.|寝てた。書かないでくれ。|我睡着了，别记下来。
Pear grower|梨づくり|种梨的|I threw my own pears.|投げたのは、うちの梨だった。|扔出去的都是我自家的梨。
Ladder maker|はしご職人|做梯子的|As a monkey I never needed one.|猿のときは、いらなかったなあ。|当猴的时候，根本用不着梯子。
Beekeeper|養蜂家|养蜂的|The bees were very polite.|蜂は、とても礼儀正しかった。|蜜蜂倒很客气。
Twin one|ふたごの姉|双胞胎大的|My sister was a crow. I was a monkey.|妹は烏で、わたしは猿。|我妹是鸦，我是猴。
Twin two|ふたごの妹|双胞胎小的|She pulled my nest apart.|巣をこわしたの、お姉ちゃん。|我的窝是她掏的。
Jam cook|ジャム屋|熬果酱的|All this fruit on the ground!|落ちた実が、こんなに！|地上这么多果子！
Woodcutter|木こり|砍柴的|I have apologised to the trees.|木にあやまってきた。|我跟树道过歉了。
Shy boy|はにかみ屋の子|怕生的孩子|It was easier with a mask.|お面のほうが、楽だった。|戴着面具反而不怕。
Bridge keeper|橋守|看桥的|Three posts. Who is paying?|柱が三本。誰が払う？|三根柱子，算谁的？
Big Ma|大男のマー|大块头老马|Sorry about the bridge.|橋は、すまなかった。|桥的事，对不住。
Umbrella seller|傘売り|卖伞的|It looks like rain. Two coins.|降りそうだよ。二文。|要下雨了，两个钱一把。
Angler|釣り人|钓鱼的|Shh.|しーっ。|嘘。
Porter|荷かつぎ|挑夫|I carried an ox. As an ox.|牛をかついだ。牛の姿で。|我扛了头牛，我自己也是牛。
Bride's aunt|花嫁のおば|新娘的姑姑|The wedding is tomorrow. It was tomorrow.|祝言は明日。いや、明日だった。|明天办喜事。不对，是上个月的明天。
Rope maker|縄ない|搓绳的|I tied myself up. Twice.|自分をしばった。二度も。|我把自己捆住过，两回。
Toll clerk|関守|收过桥钱的|You owe for four hooves.|ひづめ四つぶん、いただきます。|四只蹄子，收四份。
Bath keeper|湯屋の主人|开澡堂的|The water is free tonight.|今夜の湯は、ただだ。|今晚洗澡不要钱。
Laundry woman|洗濯女|洗衣裳的|I washed it all in otter hands.|獺の手で、ぜんぶ洗ったよ。|用獭爪子也洗完了。
Ferryman|渡し守|摆渡的|I swam. I sold the boat.|泳いだよ。舟は売った。|我游过来的，船卖了。
Pebble boy|小石集めの子|捡石子的孩子|This one looks like you.|これ、きみに似てる。|这颗像你。
Reed cutter|葦刈り|割苇子的|My feet are still wet.|まだ足がぬれている。|脚到现在还是湿的。
Fish cook|魚の料理人|烧鱼的|I ate it raw. Tell no one.|生で食べた。内緒だよ。|生吃的，别往外说。
Widow Shen|沈ばあさん|沈婆婆|Come in, you are all wet.|お入り、ずぶぬれだよ。|进屋来，看你湿的。
Flute player|笛ふき|吹笛子的|Water in the flute. Better, somehow.|笛に水が入った。前よりいい音だ。|笛子进了水，反倒好听了。
Cloth seller|反物屋|卖布的|Four families, one bolt. Peace offer.|四つの家に一反。仲直りの品だ。|四家一匹布，当是和气钱。
Bun seller|饅頭屋|卖包子的|They are cold, but they are buns.|冷めたけど、饅頭だよ。|凉了，可还是包子。
Fortune teller|占い師|算命的|I did not see that coming.|これは読めなかった。|这个真没算出来。
Barber|床屋|剃头的|Fur is a different trade.|毛皮は、また別の商売でね。|剃毛是另一门手艺。
Knife grinder|とぎ屋|磨刀的|I sharpened my claws. Habit.|爪をといでしまった。くせで。|顺手把爪子也磨了，习惯。
Juggler|曲芸師|耍把戏的|Seven fruits! You missed it.|果物を七つも！　見てなかった？|七个果子一起抛！你没看见？
Debt collector|借金取り|讨债的|Everybody owes everybody. I give up.|みんながみんなに借りてる。やめた。|人人都欠人人的，不讨了。
Lost uncle|迷子のおじ|走丢的叔叔|I went for salt in spring.|春に塩を買いに出てね。|我是开春出来买盐的。
Egg thief|卵どろぼう|偷蛋的|They were my own eggs, it turned out.|自分の卵だったとはね。|结果偷的是自己的蛋。
Cliff climber|崖のぼり|爬崖采药的|Down is harder on two legs.|二本足だと、下りがこわい。|两条腿下山更难。
Choir master|合唱の先生|教唱歌的|They can all caw in tune now.|みんな、烏の声なら合うようになった。|他们现在叫得可齐了。
Alto|低い声の人|唱低音的|Caw. Excuse me. Hello.|カア。失礼。こんにちは。|嘎。对不起，你好。
Soprano|高い声の人|唱高音的|I flew up to that note.|あの音まで、飛んでいった。|那个音我是飞上去的。
Nest builder|かご編み|编筐的|A nest is a basket that stays.|巣は、動かないかごさ。|窝就是不走的筐。
Grandmother Wu|ウーばあさん|吴奶奶|I led them well, did I not?|よく率いたろう？|我领得不赖吧？
Kite boy|凧あげの子|放风筝的孩子|Nobody held my string.|糸を持つ人がいなかった。|没人牵我的线。
Stage hand|道具方|搬道具的|Which side is the front?|どっちが正面だ？|哪边算正面？
Costume maker|衣装係|做戏服的|Those masks were mine to begin with.|あの面は、もとはうちの衣装でね。|那些面具，本来就是我做的。
Lead actor|主役|唱主角的|I was in character.|役に入っていただけだ。|我那是入戏。
Understudy|代役|替补的|Finally.|やっと出番だ。|总算轮到我了。
Two-Faced Lady|両面の女|双面婆|I made up with myself.|自分と仲直りしたよ。|我跟自己和好了。
Drummer|太鼓打ち|打鼓的|I followed the ox. Good beat.|牛についていった。いい拍子だった。|我跟着牛走的，步子稳。
Ticket seller|木戸番|卖戏票的|No refunds.|払いもどしは、なし。|票不退。
Prompter|せりふ付け|提词的|The next line is yours.|次のせりふは、きみだ。|下一句该你说。
Ditch digger|溝ほり|挖沟的|It works! The sluice works!|動くぞ！　水門が動く！|能用！闸能用！
Mud wader|泥はこび|挑泥的|I found both my shoes.|くつが両方あった。|两只鞋都找着了。
Duck farmer|あひる飼い|养鸭的|The ducks followed an otter. Me.|あひるが獺についてきた。わたしだ。|鸭子跟着一只獭走，那獭是我。
Well digger|井戸ほり|打井的|I know where the water is muddy.|水が濁るわけを知ってる。|水为什么浑，我知道。
Old Lan|蘭じいさん|老兰|I wet the floor for ten seconds. Ha.|十秒は床をぬらせたぞ。はは。|我泼的水十秒不干，哈。
Gatekeeper|水門番|看闸的|Three knocks. Good manners.|三回たたく。礼儀だね。|敲三下，有规矩。
Lotus picker|蓮とり|采莲的|Mind the leaves.|葉っぱに気をつけて。|小心叶子。
Sleepy cousin|ねむいいとこ|贪睡的表弟|Is it over? I shall sit down.|終わった？　すわるね。|完了？那我坐会儿。
Grave sweeper|墓守|扫墓的|They lie side by side here, you know.|ここでは、みんな並んで眠ってる。|他们在这儿是挨着躺的。
Stone cutter|石工|刻碑的|All four stones are the same stone.|四つとも、同じ石なんだ。|四块碑，是同一块石头。
Candle maker|ろうそく屋|做蜡烛的|One for each. And one more.|ひとつずつ。それと、もうひとつ。|一家一支，再多一支。
Genealogist|家系しらべ|修家谱的|They are cousins. All of them.|みんな、いとこ同士だ。|全是表亲，一个不落。
Flower seller|花売り|卖花的|Red for the ox, as always.|牛には、いつも赤。|牛家的，照旧用红的。
Quiet man|無口な男|不说话的人|…|……|……
Quiet man's dog|無口な男の犬|他的狗|Woof.|ワン。|汪。
Monkey elder's son|猿の長老の息子|猴长辈的儿子|He is proud. He will not say it.|おやじは喜んでるよ。言わないけど。|他高兴着呢，就是不说。
Fog guide|霧の案内人|雾里带路的|I also was lost.|じつは、わたしも迷っていた。|其实我也迷路了。
Lamp lighter|灯ともし|点灯的|I lit it so that you could see nothing.|何も見えないように、つけておいた。|点了灯，还是什么都看不见。
Cloud painter|雲の絵かき|画云的|I have finished. Look. White.|描けたよ。ほら、白だ。|画完了。看，白的。
Echo woman|こだまの女|喊山的|Hello? …It was you.|おーい。……きみだったのか。|喂——……原来是你。
Tall man|のっぽ|高个子|I saw your face over the fog.|霧の上に、きみの顔が見えた。|我从雾上头看见你的脸了。
Short man|ちび|矮个子|I saw your shoes.|おれは、くつを見た。|我看见你的鞋了。
Shepherdess|羊飼い|放羊的|Ninety-nine. One of you was a sheep.|九十九匹。だれか一匹、羊だったね。|九十九只。你们当中有一个是羊。
Oldest ox|いちばん古い牛|最老的牛|What were we shouting about?|何を言い合っていたんだっけ。|咱们当时在吼什么来着？
Mask carver|面打ち|雕面具的|I carved them so we could dance.|おどるために彫ったんだ。|我雕它们，是为了跳舞用的。
Innkeeper|宿屋のおかみ|开客店的|One table. No more corners.|食卓はひとつ。もう隅っこはなし。|就一张桌子，谁也别坐角落。
Soup cook|汁の番人|烧汤的|Stop thanking me and eat.|礼はいいから、おあがり。|别谢了，吃。
Peacemaker|仲直り役|劝架的|My work here is done. By a child.|仕事が終わった。子どもの手で。|活儿干完了，是个孩子干的。
Singer|歌うたい|唱曲的|I know a song with four verses.|四番まである歌を知ってる。|我会一首四段的歌。
Fifth verse|五番の人|唱第五段的|There is a fifth.|五番もあるよ。|还有第五段呢。
Nobody|だれでもない人|没有脸的人|Is this chair taken?|この席、あいてますか。|这把椅子，有人坐吗？
Your mother|お母さん|妈妈|There you are. I would know that face anywhere.|いたいた。その顔なら、どこにいたってわかる。|可算回来了。这张脸，到哪儿我都认得。
`);
