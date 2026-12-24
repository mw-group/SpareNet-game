// Every word in English, Japanese and Chinese, each written for itself.
import type { Aid, Shop, Who } from './rules';
export type Line = [string, string, string];

export const WORDS: Record<string, Line> = {
  title: ["Won't You Stay\nfor Tea", 'まあ、お茶でも', '请先喝杯茶'], sub: ['Nobody here can fight. Everybody here can pour tea.', '戦える人はいない。お茶ならいれられる。', '这里没人会打仗，倒是人人会泡茶'],
  go: ['Open up', '店をあける', '开门'], on: ['The mountain', '山道へ', '看山路'], help: ['How to play', 'あそびかた', '怎么玩'], start: ['Let them in', 'お迎えする', '开门迎客'], close: ['Good', 'わかった', '知道了'],
  // While they march
  tSpot: ['Tap the empty place', '空いた場所をえらぶ', '点一下空地'], tTea: ['Open a tea stand', '茶店をひらく', '开一家茶摊'], tStart: ['Ready. Let them in', '支度はできた。お迎えしよう', '好了，请他们进来'], tQueue: ['Three sit, six wait. The queue is the wall', '三人すわって六人待つ。行列が壁になる', '三个坐，六个等，队伍就是墙'],
  tCoin: ['They pay. Open another further on', 'お代が入った。先のほうにもう一軒', '有钱了，往前再开一家'], tSame: ['One tea is enough for most people', 'お茶は一人一杯でじゅうぶんらしい', '同一种店，他们只去一次'], tNext: ['Tea first. Then they need something else', 'お茶のあとは、別の用事ができる', '喝完茶，就要找茅房'], tWant: ['He was just looking for one. He will sit twice as long', 'ちょうど行きたかったって。倍はすわってる', '他正想来呢，会多坐一倍的工夫'],
  tBow: ['The bow: pick a spot on the road. All stop', 'おじぎ：道のどこかをえらぶと、みんな止まる', '鞠躬：点路上一处，大家都停'], tAsk: ['Ask the last in line to the next shop', '列のうしろの人を、次の店へ案内', '请队尾那位去下一家'], tRunner: ['Runners never queue. Give them many seats', '飛脚は並ばない。席を多めに', '传令兵不排队，要多备座位'], tFat: ['One plate will not do for him', 'この人は一皿じゃ足りない', '胖兵吃一盘不够'], tOld: ['Old soldiers sit twice as long', '古参の兵は、倍すわる', '老兵一坐就是双倍'], tMud: ['Muddy road. They will want a bath', 'ぬかるみだ。風呂に入りたくなる', '泥路，走过来就想洗澡'],
  tAimBow: ['Where?', 'どこで？', '在哪里鞠？'], poor: ['{0} coins short', 'あと{0}文たりない', '还差 {0} 文'], noQueue: ['Nobody is waiting there', '待っている人がいない', '那里没人排队'], noNext: ['No shop further on yet', 'この先に店がない', '前面还没有店'], soon: ['In {0} seconds', 'あと{0}秒', '再等 {0} 秒'],
  storm: ['The snow is close', '雪が近い', '雪快来了'], snow: ['Snow. The pass is closed.', '雪だ。峠はもう通れない。', '下雪了，山口关了'], night: ['Is there a bed for tonight?', '今夜、泊まるところはありますか。', '今晚有地方住吗？'],
  bow: ['Bow', 'おじぎ', '鞠躬'], ask: ['This way', 'ご案内', '请去下家'], seats: ['Two seats', '席をふたつ', '加两座'], shut: ['Close', 'たたむ', '关掉'], over: ['Over the pass', '峠を越えた', '过山口'], shutting: ['Closing', '店じまい中', '正在收'],
  // Ends
  won: ['{0} stay the winter', '{0}人が冬を越す', '留下 {0} 人过冬'], wonSub: ['{0} went over. {1} were allowed', '越えたのは{0}人（{1}人まで）', '过去 {0} 人，最多可以 {1} 人'], lost: ['Too many went over', '越えた人が多すぎた', '过去的人太多了'], lostSub: ['{0} went over, {1} too many', '越えたのは{0}人。{1}人多い', '过去 {0} 人，多了 {1} 人'], leak: ['Most walked past place {0}: {1}', 'いちばん素通りされたのは{0}番目（{1}人）', '第 {0} 处走过去的最多，{1} 人'], least: ['They say {0} was managed once', '村の記録は{0}人', '村里人说，最少只过去 {0} 人'], mine: ['Your fewest: {0}', '自分の記録：{0}人', '自己最少：{0} 人'], record: ['Fewer than anybody', '村の記録を抜いた', '比村里传说的还少'],
  again: ['Again', 'もういちど', '再来一次'], next: ['Next road', '次の道', '下一条路'], toMap: ['The mountain', '山道へ', '看山路'], stayed: ['stayed', 'も残った', '也留下了'], wish: ['People here are thirsting for: {0}', 'ここを通る人は「{0}」が気になってる', '走到这里的人，正想着{0}呢'],
  // Map
  road: ['Road {0}', '{0}本目の道', '第 {0} 条路'], coming: ['{0} coming', '{0}人が来る', '来 {0} 人'], limit: ['{0} may pass', '越えていいのは{0}人まで', '最多过去 {0} 人'], locked: ['Hold the road before it first', '手前の道を守ってから', '先守住前面的路'], mud: ['mud before place {0}', '{0}番目の手前にぬかるみ', '第 {0} 处前面是泥路'],
  aids: ['Helpers', '手伝い', '帮手'], aidsSub: ['Rent from winter guests: {0}', '冬の客の宿代：{0}', '过冬的人付的房钱：{0}'], hire: ['Ask', 'たのむ', '请来'], take: ['Take along', '連れていく', '带上'], taken: ['Coming along', '同行中', '带着呢'], none: ['Alone', 'ひとりで', '不带人'], rentPoor: ['{0} more guests needed', 'あと{0}人、泊まれば', '再多留 {0} 人就够了'],
  winter: ['Winter room', '冬の部屋', '冬天的屋里'], winterSub: ['{0} of 14 are here', '14人のうち{0}人', '十四个人里来了 {0} 个'], nobody: ['Nobody yet. Kept soldiers with a red mark sit here.', 'まだだれもいない。赤い印の人を引きとめると、ここへ来る。', '还没有人。头上有红点的兵留住了，就会坐在这里。'], both: ['Both ways', '両側から', '两边都来'], bothSub: ['An army from each side. The same tea', '両側から軍がくる。お茶は同じ', '两边都有人来，茶是一样的茶'],
  // Pause
  pause: ['One moment', 'ちょっと一服', '歇口气'], resume: ['Go on', 'つづける', '继续'], quit: ['Back to the mountain', '山道へもどる', '回山路图'],
  // End
  e1: ['Three hundred came. The war sent a letter to ask where everybody was.', '三百人が来た。戦のほうから「みんなどこだ」と手紙がきた。', '来了三百人。打仗的地方写信来问，人都到哪里去了。'], e2: ['The landlady wrote back: they are having tea.', 'おかみさんは返事を書いた。「お茶を飲んでおります」', '老板娘回信说：正在喝茶。'], e3: ['In spring they went home the way they had come. Some of them stayed for one more cup.', '春になって、みんな来た道を帰った。もう一杯だけ、と残った人もいる。', '到了春天，他们从来的路回家去了。也有几个说，再喝一杯就走。'], e4: ['Now there is an army on the other side of the mountain, too.', 'こんどは、山の向こうからも軍がくるらしい。', '听说山那边，也有一支军队要过来。'], fin: ['Put the kettle on', 'お湯をわかす', '再烧一壶水'],
};
export const SHOPNAMES: Record<Shop, Line> = { tea: ['Tea stand', '茶店', '茶摊'], loo: ['Outhouse', 'かわや', '茅房'], dango: ['Dumplings', '団子屋', '团子铺'], stage: ['Stage', '芝居小屋', '戏台'], bath: ['Bath house', '風呂屋', '澡堂'], inn: ['Inn', '宿屋', '客栈'] };
export const ROADNAMES: Line[] = [['Bamboo Mouth', '竹の口', '竹林口'], ['Little Bridge', '小橋', '小桥'], ['Persimmon Slope', '柿の坂', '柿子坡'], ['By the Water Wheel', '水車のそば', '水车旁'], ['Old Stage', '古い舞台', '老戏台'], ['Rice Barns', '米蔵の前', '米仓前'], ['Mud Pond', 'どろの池', '泥塘'], ['Three Pines', '三本松', '三棵松'], ['Halfway', '山の中ほど', '半山'], ['Hot Spring Village', '湯の村', '温泉村'], ['Under the Falls', '滝の下', '瀑布下'], ['Fog Valley', '霧の谷', '雾谷'], ['Shrine Slope', '鳥居坂', '鸟居坡'], ['Snow Ridge Pass', '雪嶺の峠', '雪岭关']];
export const BOTHNAMES: Line[] = [['Two Queues', 'ふたつの列', '两条队'], ['Shared Benches', '相席', '拼个座'], ['Same Bath', '同じ湯', '同一池水'], ['One Winter', 'ひとつの冬', '一个冬天']];
export const WHONAMES: Record<Who, Line> = { man: ['Soldier', '兵', '小兵'], runner: ['Runner', '飛脚', '传令兵'], fat: ['Big eater', '大食い', '胖兵'], old: ['Old soldier', '古参', '老兵'] };
export const AIDNAMES: Record<Aid, [Line, Line]> = {
  teller: [['Storyteller', '噺家', '说书先生'], ['Plays run ten seconds longer', '芝居が十秒のびる', '戏多演十秒']], lamps: [['Lantern child', '提灯の子', '挂灯笼的孩子'], ['Lanterns to look at: they walk slower', '提灯に見とれて、足がおそくなる', '两边挂灯笼，人走得慢']], stools: [['Stool carrier', '床几はこび', '搬凳子的大叔'], ['Two more seats at tea. More seats, faster feet', '茶店に席がふたつ増える。席を増やすと、客は早く立つよ', '茶摊多两座。凳子多了，人走得也快']],
  manners: [['Teacher of manners', '作法の先生', '礼仪老师'], ['Her bow holds twice as long', 'おじぎが倍のびる', '鞠一次躬，停双倍久']], umbrella: [['Umbrella lady', '傘のおばあさん', '借伞的婆婆'], ['Two more wait outside every shop', 'どの店も、あと二人多く待てる', '每家店外多站两人']], pawn: [['Pawnbroker', '質屋', '当铺掌柜'], ['25 more coins to begin with', 'はじめの銭が二十五文多い', '开头多二十五文']],
};
/** What the landlady says at the beginning of a road. */
export const HELLO: Line[] = [
  ["You look tired. You don't? You will.", 'お疲れでしょう。まだ？じきですよ。', '累了吧？还不累？马上就累了。'], ['After you. No, after you.', 'お先にどうぞ。いえ、そちらこそ。', '您先请。不，您先请。'], ["The war will keep. The dumplings won't.", '戦は待ちます。団子は待ちません。', '仗可以等，团子凉了不好吃。'], ['A letter? It can have a seat, too.', 'お手紙？お手紙もどうぞ、おかけに。', '有急信？信也坐一坐吧。'],
  ['Tonight we play a tree. In three acts.', '今夜の演目は「木」。三幕です。', '今晚演一棵树，一共三幕。'], ['He said one plate. I know that look.', '一皿だけとおっしゃいますが、その目はね。', '他说只要一盘，我看不像。'], ['Mind the mud. Or do not, the water is hot.', '足もとに気をつけて。いえ、お湯はわいてます。', '小心泥。不小心也行，水烧好了。'], ['No hurry, grandfather. No hurry at all.', 'ごゆっくり。ほんとうに、ごゆっくり。', '老人家不急，一点也不急。'],
  ['Halfway is a good place to stop.', '道なかばは、休みどきです。', '走到一半，正好歇脚。'], ['The bath asked after you.', 'お湯が、まだかと言ってますよ。', '那池热水在问，人怎么还没来。'], ['You cannot hear the war from here. Lovely, isn\'t it.', 'ここだと戦の音がきこえません。いい滝です。', '在这儿听不见打仗的声音，水声真好。'], ['In this fog? You had better sit.', 'この霧ですもの。すわったほうが安全です。', '这么大的雾，还是坐着稳当。'],
  ['Pray first. Then tea. Then we shall see.', 'まずお参り。それからお茶。あとはそのあとで。', '先拜一拜，再喝茶，后面的事后面说。'], ['Three hundred? I shall need the big kettle.', '三百人？大きいほうのやかんを出しましょう。', '三百人？那得用大壶。'],
];
export const PASSED: Line[] = [['Already had one, thank you', 'もういただきました', '刚喝过，多谢'], ['Very kind. I just did', 'さっき寄りました', '刚去过了']];
export const FULL: Line[] = [['Another time, then', 'では、またの機会に', '那改天吧'], ['Busy here!', 'にぎわってますな', '人真多']];
export const RUNNER: Line[] = [['I really must run. Is that seat free?', '急ぎますので。……そこ、空いてます？', '我真的赶时间。那个位子有人吗？'], ['What was the message again?', 'ええと、伝言は何だったか。', '我要传什么话来着？'], ["If there's no line, it isn't stopping", '並ばなければ、休んだうちに入らない', '不排队，就不算停下来']];
/** Fourteen people with a name, one for each road; heard in the winter room. */
export const GUESTLINES: [Line, Line][] = [
  [['Koji, who counts', '数える小次', '数数的小次'], ['He counted every bamboo on the way and lost count at the tea stand. He has started again.', '道の竹をぜんぶ数えていたが、茶店でわからなくなった。いま、はじめから数え直している。', '他一路数竹子，到茶摊数乱了，现在从头再数。']],
  [['Tama, afraid of bridges', '橋がこわい多摩', '怕桥的阿多'], ['Crossed it with closed eyes, holding a stranger\'s sleeve. They still share a blanket.', '目をつぶり、知らない人の袖をつかんで渡った。いまも同じ毛布で寝ている。', '闭着眼，拉着别人的袖子过的桥。那两个人现在还盖一条毯子。']],
  [['Jin, with the persimmons', '柿の仁', '揣柿子的阿仁'], ['Has eleven persimmons in his coat for his mother. He asks every morning if they still look fresh.', '母さんへの柿を十一個、ふところに入れている。毎朝「まだ大丈夫かな」ときく。', '怀里揣着给娘的十一个柿子，每天早上都问，看着还新鲜吧？']],
  [['Hayate, the fast one', '早足の疾風', '跑得最快的阿疾'], ['Carried a letter that said: please hurry. He read it in the spring.', '運んでいた手紙は「急がれたし」。読んだのは春になってから。', '他送的那封信写着“请速来”，他到春天才拆开看。']],
  [['Sen, who plays the tree', '木の役の千', '演树的阿千'], ['Was asked to stand still on the stage for one evening. Now nobody else may be the tree.', '一晩だけ舞台に立っていてと頼まれた。いまでは木の役をだれにもゆずらない。', '有天晚上请他上台站一会儿，现在谁也别想跟他抢那棵树。']],
  [['Daikichi, still hungry', 'まだ食べる大吉', '还饿的大吉'], ['Learned to make dumplings to be nearer to them. Of every ten, seven arrive.', '団子のそばにいたくて、作り方をならった。十個のうち、七個は出てくる。', '为了离团子近一点，学会了做团子。每做十个，端出来七个。']],
  [['Goro, clean since Tuesday', '火曜から清潔な五郎', '爱干净的五郎'], ['Had one bath and has walked around every puddle since then. It takes him an hour to the well.', '一度風呂に入ってから、水たまりをぜんぶよける。井戸まで一時間かかる。', '洗过一次澡，从此见水坑就绕，去井边要走一个时辰。']],
  [['Old Tokubei', '徳兵衛じいさん', '老德兵卫'], ['Has marched to eleven wars and arrived at none. He says the secret is good shoes and no hurry.', '十一回出陣して、一度も着いたことがない。こつは、いい草鞋と、急がないこと。', '出征十一次，一次也没走到。他说诀窍是鞋要好，人别急。']],
  [['Rin, who draws', '絵をかく倫', '画画的阿伦'], ['Was to draw a map of the enemy. He drew the landlady\'s cat from all four sides.', '敵の地図をかく役目だった。かいたのは、おかみさんの猫、前後左右。', '本来派他画敌人的地图，他画了老板娘的猫，前后左右各一张。']],
  [['Yohei in the bath', '湯の中の与平', '泡着的与平'], ['Went in on the first evening. We bring him his supper there.', '最初の晩に入ったきり。夕飯は湯まで運んでいる。', '头一天晚上进去就没出来，晚饭给他端到池边。']],
  [['Kiku, who hums', '鼻歌の菊', '哼歌的阿菊'], ['Forgot the marching song and made up a slower one. The whole house walks to it now.', '行軍の歌を忘れて、もっとゆっくりな歌を作った。いまは家じゅうがその歌で歩く。', '忘了行军的歌，自己编了一首慢的，现在全屋的人都照它走路。']],
  [['Mosuke in the fog', '霧の茂助', '雾里的茂助'], ['Said "good evening" to a pine for some time. They have become close.', '松の木に「こんばんは」と長いこと話しかけていた。いまは仲がいい。', '在雾里对着一棵松树说了半天“晚上好”，现在他们很要好。']],
  [['Heita, who rang twice', '二度鳴らした平太', '摇了两次铃的平太'], ['Wished to be home soon, then rang again: but after the soup.', '早く帰れますようにと願い、もう一度鳴らした。「汁を飲んでから」。', '先许愿快点回家，又摇了一次铃：等喝完汤。']],
  [['The captain', '隊長', '队长'], ['Came in to fetch his men. "One cup," he said, and took off his shoes.', '部下を連れもどしに来た。「一杯だけ」と言って、草鞋をぬいだ。', '他进来叫大家归队，说只喝一杯，然后把鞋脱了。']],
];
export const HELP: [Line, string][] = [
  [['An army wants to cross the pass. Open shops at the empty places and they will stop. When the snow falls, the pass closes.', '軍が峠を越えようとしている。空いた場所に店をひらけば足が止まる。雪がふれば、峠は閉まる。', '军队要翻山口。在空地上开店，他们就会停下来。雪一下，山口就关了。'], 'spot'],
  [['Every shop makes them long for the next one: tea, outhouse, stage, dumplings, tea. Who longs for it sits twice as long.', 'どの店も次の店に行きたくさせる。お茶、かわや、芝居、団子、またお茶。行きたかった人は倍すわる。', '每家店都让人想去下一家：茶、茅房、戏台、团子，再喝茶。正想去的人坐双倍久。'], 'chain'],
  [['Mud makes them want a bath, a bath makes them sleepy, and after a night at the inn they are hungry.', 'ぬかるみを通ると風呂、風呂のあとは宿屋、宿で寝ると腹がへる。', '走过泥路想洗澡，洗完澡犯困，在客栈睡醒了就饿。'], 'mud'],
  [['A queue holds twice as many as there are seats. More seats bring coins faster, but people leave faster, too.', '列に並ぶのは席の倍まで。席を増やすと銭は早く入るが、客が立つのも早い。', '排队的人最多是座位的两倍。座位多，钱来得快，人走得也快。'], 'queue'],
  [['The landlady can bow. Everybody at that spot stops, too, and so do those behind. The last seconds at the pass are a good time.', 'おかみさんがおじぎをすると、そこにいる人も、うしろの人も止まる。最後の数秒、峠の前がよく効く。', '老板娘鞠躬，那一处的人都停，后面的也停。最后几秒在山口前最管用。'], 'bow'],
  [['Soldiers with a red mark have a name. Keep them and hear their story in the winter room.', '赤い印の兵には名前がある。引きとめると、冬の部屋で話がきける。', '头上有红点的兵是有名字的，留住了，冬天就能听他的故事。'], 'guest'],
];
export const HELPKEYS: Line = ['Keyboard: arrows choose a place, Enter opens the choice, B bows there, N sends the last in line on, F is faster.\nGamepad: stick, A to choose, X bows, Y sends on.', 'キーボード：矢印で場所、Enterで店をえらぶ。Bでそこでおじぎ、Nで列のうしろをご案内、Fで早送り。\nパッド：スティックで場所、Aでえらぶ、Xおじぎ、Yご案内。', '键盘：方向键选地方，Enter 选店，B 在那里鞠躬，N 请队尾去下一家，F 加快。\n手柄：摇杆选地方，A 选店，X 鞠躬，Y 请去下家。'];
