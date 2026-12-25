// All texts: English, Japanese, Chinese, each written for itself.
import type { T } from './kit';
import type { Place } from './rules';

export const say = (t: T, l: number, ...v: (string | number)[]): string => v.reduce<string>((s, x, i) => s.replace('{' + i + '}', String(x)), t[l]);

export const PLACE: Record<Place, T> = {
  porch: ['Porch', '縁がわ', '门廊'], bed: ['Vegetables', '野菜畑', '菜畦'], stone: ['Warm stone', 'ぬくい石', '晒热的石头'], foot: ['Wall foot', '塀のねもと', '墙根'], gap: ['Wall hole', '塀の穴', '墙洞'], green: ['Greenhouse', '温室', '温室'], shelf: ['Shelf', '花だな', '花架'], beam: ['Roof beam', '温室のはり', '温室的梁'], pool: ['Pond', '池のほとり', '池边'], leaf: ['Lotus leaf', 'はすの葉', '荷叶'], lotus: ['Lotus', 'はすの花', '荷花芯'], lantern: ['Lantern', '石どうろう', '石灯笼'], top: ['Lantern top', 'どうろうの上', '灯笼顶'], pear: ['Pear tree', '梨の木の下', '梨树下'], hollow: ['Tree hollow', '木のうろ', '树洞'], cat: ['The cat', '猫のとなり', '猫身边'], eaves: ['Eaves', '軒さき', '屋檐'], attic: ['Attic', '屋根うら', '阁楼'], clock: ['In the clock', '時計の中', '钟里面'], spring: ['Back of spring', 'ぜんまいのうら', '发条后面'], crack: ['Floor crack', '床のすきま', '地板缝'], hearth: ['Fireside', '炉ばた', '炉边'], key: ['In the lock', '鍵穴の中', '锁里面'], shed: ['Tool shed', '道具小屋', '工具棚'], hive: ['Hive door', '巣箱の口', '蜂箱口'], comb: ['Honeycomb', '巣のおく', '蜂巢深处'], ants: ['Ant road', 'ありの道', '蚂蚁路'], store: ['Ant pantry', 'ありの蔵', '蚂蚁粮仓'], pipe: ['Drain pipe', '排水管', '排水管'],
};

/** What was lost, in the order of the list: its name and what uncle wrote beside it. */
export const THING: [T, T][] = [
  [['Copper button', '銅のボタン', '铜扣'], ['From my good coat. The coat is gone too, but one thing at a time.', 'よそゆきの上着のボタン。上着もないが、まずはボタンから。', '好外套上的。外套也不见了，先找扣子。']],
  [['Carrot seeds', 'にんじんの種', '胡萝卜籽'], ['I planted the whole bag, paper and all. Nothing came up.', '袋ごと植えた。芽は出なかった。', '连纸袋一起种下去了，没发芽。']],
  [['The first pear', '初なりの梨', '头一只梨'], ['Too heavy for anyone small. I checked. I was small once.', '小さい子には重すぎる。わたしも昔、小さかったから知っている。', '小的谁也搬不动。我小时候试过。']],
  [['Glass marble', 'ビー玉', '玻璃珠'], ['It rolled through the wall. I went round. It was gone.', '塀をぬけて転がった。回りこんだら、もういなかった。', '它从墙里滚过去，我绕过去，它就没了。']],
  [["Cat's bell", '猫の鈴', '猫铃铛'], ['The cat is not a pillow. The cat disagrees.', '猫は枕ではない。猫の意見は違う。', '猫不是枕头。猫不同意这句话。']],
  [['Lantern wick', 'どうろうの芯', '灯芯'], ['For the lantern. Someone has to climb it. Not me, with this back.', 'どうろうの芯。だれかが登らないと。この腰では無理だ。', '给石灯笼的。总得有人爬上去，我这腰不行。']],
  [['Scissors', 'はさみ', '剪刀'], ["Put them up high so you couldn't reach. Now I can't.", '君に届かないよう高い所へ。今は私も届かない。', '放高了怕你够着，现在我也够不着。']],
  [['A letter', '手紙', '一封信'], ['Used it to steady the flower table. I never read the end.', '花台のがたつき止めに使った。終わりは読んでいない。', '拿去垫花台了。结尾一直没读。']],
  [['Wind bell', '風鈴', '风铃'], ['It rang all night, so I moved it. Now it rings where nobody hears.', '夜どおし鳴るので移した。今はだれも聞かない所で鳴る。', '夜里响个不停，我把它挪开了。现在响给没人听。']],
  [['Big marble', '大玉のビー玉', '弹珠王'], ['Champion of the lane, summer of the big rain. A squirrel took it.', '大雨の夏、横丁の一番。りすに取られた。', '下大雨那年夏天，巷子里数它第一。叫松鼠拿走了。']],
  [['Clock wheel', '時計の歯車', '小齿轮'], ['The clock has been on time twice a day ever since.', 'それから時計は、日に二度だけ合う。', '从那以后，钟一天准两次。']],
  [['Old picture', '古い写真', '旧照片'], ['You and me and the first pear tree. One of us has grown.', '君と私と、植えたばかりの梨。大きくなったのは一人だけ。', '你和我，还有刚种下的梨树。我们里头有一个长高了。']],
  [['Thimble', '指ぬき', '顶针'], ['Your aunt dropped it by the stove and swept for a week.', 'おばさんが炉ばたで落とし、一週間はいていた。', '你舅婆掉在炉子边，扫了一个星期地。']],
  [["Ants' treat", 'ありのおやつ', '蚂蚁的点心'], ['The seed they always carry past me. I would like to see one.', 'いつも目の前を運んでいく種。一度よく見たい。', '它们老从我脚边搬过去的那种籽，我想看看。']],
  [['Swallow feather', 'つばめの羽', '燕子毛'], ['Swallows lived on the beam. They left this and a mess.', 'はりにつばめがいた。残したのは羽と、ふん。', '梁上住过燕子，留下一根毛，还有别的。']],
  [['Morning dew', '朝つゆ', '一滴晨露'], ['The round one on the lotus. It is not lost. I just want it.', 'はすの葉の丸いやつ。なくしてはいない。ほしいだけだ。', '荷叶上最圆那颗。没丢，我就是想要。']],
  [['Seed rice', '種もみ', '一粒稻种'], ['The last of the old rice. The ants kept it better than I did.', '昔の米の最後のひと粒。私よりありのほうが大事にした。', '老品种最后一粒。蚂蚁比我收得好。']],
  [['Sealing wax', '封ろう', '一点封蜡'], ['I sealed the lock so nobody would open it. Nobody could.', 'だれも開けないよう鍵穴に詰めた。私も開けられない。', '拿它封了锁，谁也别想开。果然，谁也没开成。']],
  [['Lotus pollen', 'はすの花粉', '荷花粉'], ['For the good tea. Go in the morning, the flower shuts at noon.', 'いいお茶に入れる。花は昼に閉じるから朝のうちに。', '泡好茶用的。早上去，花中午就合上。']],
  [['Name plate', '名札', '名字牌'], ['The clockmaker scratched his name behind the spring. I bet him he had.', '時計屋はぜんまいの裏に名を彫るという。賭けている。', '修钟师傅说名字刻在发条后头。我跟他打过赌。']],
  [['Straw hat', '麦わら帽子', '草帽'], ['Hanging in the shed. The key is in the shed as well.', '小屋にかけてある。鍵も小屋の中だ。', '挂在棚里。钥匙也在棚里。']],
  [['Beeswax', 'みつろう', '蜂蜡'], ['One crumb by the hive door, for my squeaky chair.', '巣箱の口にひとかけら。椅子がきしむので。', '蜂箱口有一小块，抹我那把吱吱响的椅子。']],
  [['First honey', 'はじめての蜜', '头一滴蜜'], ['The bees moved in by themselves. Ask before you take.', '蜂は勝手に越してきた。もらう前に、ひとこと。', '蜜蜂自己搬来的。拿以前打个招呼。']],
  [['Paper boat', '紙の舟', '纸船'], ['It left without me.', '私を置いて出ていった。', '没等我就开走了。']],
];

export const SIZE: T[] = [['Tall', '大', '大'], ['Hand', 'てのひら', '掌'], ['Knuckle', 'ゆびのふし', '节'], ['Grain', 'こめつぶ', '粒']];
export const HIGH: T[] = [['1.6 m', '1.6 m', '1.6 米'], ['16 cm', '16 cm', '16 厘米'], ['2 cm', '2 cm', '2 厘米'], ['4 mm', '4 mm', '4 毫米']];
/** The laws, told once for each size. */
export const LAW: T[] = [
  ['Lifts a sack of rice. Fits through no hole.', '米袋を持ちあげる。穴はどこも通れない。', '拎得起一袋米，哪个洞都钻不进。'],
  ['Slips through walls. Climbs. Sinks in water, and a high fall hurts.', '塀をくぐり、よじ登る。水には沈み、高い所から落ちると痛い。', '钻得过墙，爬得上去。在水里会沉，从高处跳会疼。'],
  ['Falls like a leaf and stands on water. But goes cold in two minutes.', '木の葉のように落ち、水の上に立つ。でも二分で冷えきる。', '落下来像树叶，站得住水面。可是两分钟就冷透。'],
  ['Walks into locks and flowers. One drop holds you fast. Cold in fifty seconds.', '鍵穴にも花にも入れる。しずく一つでくっつく。五十秒で冷えきる。', '锁里、花里都进得去。一颗水珠就粘住你。五十秒就冷透。'],
];

/** Why it does not work like this, said from what is true for that size. */
export const WHY: Record<string, T> = {
  narrow: ['You are too wide for this. Look into the dew and come back smaller.', 'ここは体が入らない。露をのぞいて、小さくなってから。', '身子塞不进去。照一照露水，小一点再来。'],
  sink: ['At this size, water lets you through.', 'この大きさだと、水は通してしまう。', '这个大小，水托不住你。'],
  heavy: ['It bends under you. Somebody lighter could climb here.', '体の重みでたわむ。もっと軽ければ登れる。', '一踩就弯，轻一点的才爬得上去。'],
  reach: ['No foothold, and your arms are too short.', '足がかりがない。手も届かない。', '没处落脚，手也够不着。'],
  dew: ['Wet grass all the way. For a grain of rice, every drop is a room of glue.', 'ずっと露の草むら。米つぶには、しずく一つが のりの部屋。', '一路都是湿草。对一粒米来说，每颗水珠都是一屋子胶。'],
  slip: ['The boards have gaps too wide for such short legs.', '板のすきまが広すぎる。この足では渡れない。', '木板中间的缝太宽，这么短的腿跨不过去。'],
  far: ['Too far for such short legs. You would be cold long before.', 'この足では遠すぎる。着く前に冷えきってしまう。', '腿太短，这段太远，没到就冷透了。'],
  leaf: ['From here a fall would hurt at this size. Something to hold the air would help.', 'この大きさで落ちたら痛い。空気をつかむ物があれば。', '这个大小跳下去会疼。要是有样东西兜住风就好了。'],
  latch: ['The greenhouse door is latched from the inside.', '温室の戸は、内がわに掛け金。', '温室的门从里面闩着。'],
  plank: ['A step of water too wide. There was a plank in the vegetable bed.', '水が広くてまたげない。野菜畑に板があったはず。', '水面太宽，跨不过去。菜畦里好像有块木板。'],
  ladder: ['The attic hatch is shut. The rope ladder hangs inside.', '屋根うらの戸は閉まっている。なわばしごは中に。', '阁楼的盖板关着，绳梯在里面。'],
  door: ['The shed is locked, and the key is in the shed. Perhaps from inside the lock?', '小屋には鍵。その鍵は小屋の中。鍵穴の中からなら？', '棚子锁着，钥匙也在棚里。从锁里面开呢？'],
  drain: ['The pipe is full of water. The big red tap by the pond would empty it.', '管は水でいっぱい。池のほとりの赤い栓をひねれば。', '管子里全是水。池边有个红色的大阀门。'],
  heavyT: ['It will not move. Small arms lift many times their own weight, but that is still not much.', 'びくともしない。小さい体は自分の何十倍も持てる。それでも、たかが知れている。', '推不动。小的能举自己的几十倍，可加起来还是没多重。'],
  tinyT: ['Something glints in there. Your fingers are too thick for it.', '何か光っている。でも指が太くて届かない。', '里面有东西在亮，手指太粗，掏不出来。'],
  tapdry: ['The tap will not turn without its handle. That should be in the shed.', '取っ手がないと回らない。小屋にあるはず。', '阀门没有把手，拧不动。把手应该在工具棚里。'],
};

export const DEED: T[] = [['Lift the latch', '掛け金をあげる', '抬起门闩'], ['Take the leaf', '葉をもらう', '摘下叶伞'], ['Take the plank across', '板をわたす', '把木板搭过去'], ['Let the ladder down', 'なわばしごを下ろす', '放下绳梯'], ['Push the pins up', 'ピンを押しあげる', '把锁芯顶上去'], ['Turn the tap', '栓をひねる', '拧开阀门']];
export const DONE: T[] = [
  ['Click. The greenhouse door stands open for the tall one.', 'かちり。これで大きい君も温室へ入れる。', '咔嗒。现在大的也能进温室了。'],
  ['A leaf umbrella! With it the air slows even the hand-high one.', '葉っぱの傘！ てのひらの君も、空気がゆっくり下ろしてくれる。', '一把叶伞！有了它，一掌高的也能慢慢落下来。'],
  ['The plank lies across. Dry feet to the stone lantern.', '板がかかった。ぬれずに石どうろうへ。', '木板搭好了，去石灯笼不用湿脚。'],
  ['The ladder hangs down to the porch. Up and down as you like.', 'なわばしごが縁がわまで届いた。上がるのも下りるのも自由。', '绳梯垂到门廊了，随便上下。'],
  ['Three pins up, and the whole door swings. From inside, at four millimetres.', 'ピンが三本上がり、戸がひらいた。中から、四ミリの力で。', '三根锁芯都顶上去，整扇门开了。从里面，靠四毫米的力气。'],
  ['It gurgles and gurgles. The pipe is empty now.', 'ごぼごぼ、ごぼごぼ。管がからになった。', '咕噜咕噜，管子空了。'],
];

const t = (e: string, j: string, z: string): T => [e, j, z];
export const W: Record<string, T> = {
  title: t('Four Sizes of Me', '四つの大きさ', '四种大小'), intro: t('One small garden. Four sizes of you. The same rules for all of them.', '小さな庭がひとつ。大きさの違う君が四人。きまりは、みんな同じ。', '一座小园子，四种大小的你，道理都一样。'),
  start: t('Go in', '庭へ', '进园子'), on: t('Go on', 'つづきへ', '接着找'), found: t('{0} of 24 found', '24のうち{0}こ', '找到 {0} / 24'),
  dew: t('Look into the dew', '露をのぞく', '照一照露水'), how: t('How tall now?', 'どの大きさに？', '这回要多大？'), list: t('List', 'リスト', '单子'), plan: t('Garden', '庭', '园子图'), menu: t('Pause', 'ひと休み', '歇一会儿'), close: t('Back', 'もどる', '回去'), leave: t('To the title', 'タイトルへ', '回到封面'),
  fall: t('Too small to fall hard. Go on, jump.', '小さいから、落ちても痛くない。跳んでごらん。', '这么小，摔不疼的，跳吧。'), cold: t('Small things cool fast. Find something warm.', '小さいと、すぐ冷える。温かいところへ。', '小东西冷得快，找个暖和的地方。'), late: t('Breath goes slowly. Still time to turn round.', '息がゆっくりになってきた。今なら引き返せる。', '呼吸慢下来了，现在回头还来得及。'),
  first: t('That flowerpot on the porch hides something. Touch it.', '縁がわの植木鉢の下に何かある。ふれてみて。', '门廊那只花盆底下压着什么。点它。'), firstdew: t('Now look into the dish of dew.', 'こんどは、露の皿をのぞいてみよう。', '再去照一照那盘露水。'), firstgo: t('Touch a way below to walk there.', '下の行き先にふれると歩きだす。', '点下面的路牌，就走过去。'),
  liftit: t('Drag it upward.', '上へ引きあげて。', '往上拎。'), left: t('Drag it to the left.', '左へ引いて。', '往左拉。'), right: t('Drag it to the right.', '右へ引いて。', '往右拉。'), down: t('Drag it down.', '下へ引いて。', '往下拉。'),
  got: t('{0}! One line off the list.', '{0}！ リストに線を一本。', '{0}！单子上划掉一行。'), seeds: t('Three seeds make one warm flower: warmth and a dish of dew.', '種が三つで、あたたかい花ひとつ。ぬくもりと露の皿になる。', '三粒种子种一丛暖花：又是暖处，又是一盘露水。'), plant: t('Plant a warm flower', 'あたたかい花を植える', '种一丛暖花'), planted: t('It opens at once. Warm in the middle, with dew to look into.', 'すぐに咲いた。まん中が温かく、露もたまっている。', '马上就开了。花芯是暖的，还有一汪露水。'), fewseeds: t('A bed for a warm flower. It takes three seeds, one from each thing found.', 'あたたかい花の床。種が三ついる。見つけるたびに一つ。', '这里能种暖花，要三粒种子，找到一件得一粒。'),
  jumpit: t('Tap to jump.', 'タップでジャンプ。', '点一下就跳。'), lanes: t('Tap left or right to climb round things.', '左右にふれて、よけながら登る。', '点左边或右边，绕开东西爬。'), steer: t('Move left or right while you fall.', '落ちながら左右へ動ける。', '往下落时可以左右飘。'), stuck: t('The drop holds you. Tap to wriggle out.', 'しずくにつかまった。何度もふれて抜けだそう。', '水珠粘住你了，多点几下挣出来。'), ridewind: t('Jump into the wind. It carries a grain.', '風に跳びのろう。米つぶなら運んでくれる。', '迎着风跳，风带得动一粒米。'),
  turn: t('Turn back', '引き返す', '往回走'), catdone: t('The cat woke for a moment, carried you to the porch, and slept on.', '猫がちょっと目をさまし、縁がわまでくわえて運び、また寝た。', '猫醒了一下，把你叼回门廊，又睡了。'), keptall: t('Everything found stays found.', '見つけた物は、そのまま。', '找到的东西都还在。'),
  learn2: t('A drop hangs in the hollow. In it stands somebody two centimetres tall.', 'うろにしずくが下がっている。中に、背たけ二センチのだれかがいる。', '树洞里挂着一滴露，里面站着个两厘米高的人。'), learn3: t('One dewdrop in the web, and inside it somebody no bigger than a grain of rice.', 'くもの巣に露がひとつ。中のだれかは、米つぶほど。', '蛛网上一颗露，里面那个人只有一粒米高。'), learned: t('New size: {0}', '新しい大きさ：{0}', '学会了新的大小：{0}'), good: t('Good', 'わかった', '知道了'), atdish: t('You can take this size at every dish of dew.', 'どの露の皿でも、この大きさになれる。', '以后在每只露水盘都能变成这样。'),
  think: t('Think harder', 'もっと考える', '再想想'), where: t('{0}, size: {1}', '{0}で、大きさは「{1}」', '在{0}，大小：{1}'), look: t('Stuck? Uncle wrote more on the list.', '迷ったら、おじさんのリストを。', '想不出来就看看单子，舅公写了话。'), seedn: t('Seeds {0}', '種 {0}', '花种 {0}'),
  noway: t('At this size there is no way you know.', 'この大きさで行ける道を、まだ知らない。', '这个大小，还不认识去那儿的路。'), herenow: t('You are here.', 'いま、ここ。', '你就在这儿。'), planhint: t('Touch a place you know to walk there.', '知っている場所にふれると、そこまで歩く。', '点去过的地方，就一路走过去。'),
  letter1: t('Dear one, my back is in the hospital and the rest of me went along. Please watch the garden for a month.', '腰が入院することになり、残りの私もついていく。ひと月、庭をたのむ。', '我的腰要去住院，剩下的我也只好跟着去。园子拜托你看一个月。'), letter2: t('Here is a list of twenty-four things I lost. They never left the garden. Some fell where only a grain of rice would fit.', '私がなくした物、二十四。みんな庭のどこかにある。米つぶしか入れない所に落ちたのもある。', '单子上是我弄丢的二十四件东西，都没出过园子。有几件掉在只有一粒米进得去的地方。'), letter3: t('The dew in my dishes is a little odd. Do not stare at it. Or do.', '皿の露は、少し変わっている。のぞきこまないこと。いや、のぞいてもいい。', '盘子里的露水有点怪，别老盯着看。算了，看吧。'),
  end1: t('Uncle sat down, counted to twenty-four, and ate the pear.', 'おじさんは腰をおろし、二十四まで数えて、梨を食べた。', '舅公坐下来，数到二十四，把梨吃了。'), end2: t('“You have been in places I only heard of,” he said. “What is it like behind the spring?”', '「私が話でしか知らない所へ行ってきたな。ぜんまいの裏は、どんなだった？」', '他说：“你去过的地方，我都只是听说。发条后面是什么样？”'), end3: t('You showed him with two fingers how big you had been. He believed every millimetre.', 'どのくらいの大きさだったか、指で見せた。おじさんは一ミリも疑わなかった。', '你用两根手指比了比当时有多大。他一毫米都没怀疑。'),
  again: t('Walk it once more, by your own rule', '自分できめて、もう一度', '自己定个规矩，再走一遍'), ch1: t('Without the leaf umbrella', '葉っぱの傘なしで', '全程不用叶伞'), ch2: t('Flowers planted, never carried by the cat', '花を植えて、一度も猫に運ばれない', '种好暖花，一次都不让猫叼'), ch1on: t('Your rule: no leaf umbrella', 'きまり：葉っぱの傘は使わない', '规矩：不用叶伞'), ch2on: t('Your rule: the cat sleeps through', 'きまり：猫をおこさない', '规矩：不吵醒猫'), chdone: t('Kept your own rule to the end.', '自分のきまりを守りとおした。', '自己定的规矩，守到了最后。'), chlost: t('The cat had to get up. You can still find everything.', '猫をおこしてしまった。でも、さがすのは続けられる。', '还是把猫吵醒了。东西照样可以找完。'), stay: t('Sit on the porch', '縁がわにすわる', '在门廊坐坐'), noleaf: t('Not this time. That is your own rule.', '今回は使わない。自分できめたことだ。', '这回不用它，是你自己定的。'),
  s0: t('Snail: “You were tall this morning.”', 'かたつむり「今朝は大きかったのに。」', '蜗牛：“你早上还挺高的。”'), s1: t('Snail: “I carry my house. You carry your size.”', 'かたつむり「わたしは家を、あなたは大きさを持ち歩くのね。」', '蜗牛：“我背着房子走，你背着大小走。”'), s2: t('Snail: “The drop by the gate? I live next to it.”', 'かたつむり「門のしずく？ あれ、お隣さん。」', '蜗牛：“门边那颗水珠？我的邻居。”'),
  a0: t('Ants: “You are not bread.”', 'あり「パンじゃないな。」', '蚂蚁：“你不是面包。”'), a1: t('Ants: “Put it down. It is not bread.”', 'あり「おろせ。パンじゃない。」', '蚂蚁：“放下，不是面包。”'), a2: t('Ants: “We carried it anyway.”', 'あり「でも、運んだ。」', '蚂蚁：“可我们还是搬了。”'),
};
