// Every word of the game: English, Japanese, Chinese, each written for itself.
export type Line = [string, string, string];
export const WORDS: Record<string, Line> = {
  title: ['Feed It\nFirst', '太らせて\nから', '喂大了再打'],
  sub: ['Thin ones are not worth the trouble.', 'やせたのを倒しても、つまらない。', '瘦的，打了也不划算'],
  go: ['Set out', '山へ', '上山'], on: ['Go on', 'つづきから', '接着走'], map: ['The six roads', '六つの山道', '六条山路'], help: ['How to play', '遊び方', '怎么玩'], close: ['Close', 'とじる', '关上'],
  album: ['Album', '図鑑', '图鉴'], cups: ['Shelf', '棚', '杯架'], pack: ['Before you go', '出かける前に', '出门前'], start: ['Off we go', '出発', '出发'], locked: ['Walk the road before it first', '手前の道を抜けてから', '先走通前一条'],
  whichRice: ['Which rice ball?', 'どのおにぎり？', '带哪种饭团？'], whichCharm: ['One charm to take along', 'お守りをひとつ', '带一样护符'], noCharm: ['None', 'なし', '不带'], alone: ['No charm on this road', 'この道はお守りなし', '这条路不许带护符'],
  extra: ['The tea house packed {0} more for you', '茶屋が{0}つ多く持たせてくれた', '茶屋多给你包了 {0} 个'], hungryHow: ['Every rice ball to the beasts, none for you', 'おにぎりは全部けものに。自分は食べない', '饭团全喂兽，自己一口不吃'], hungry: ['Walked hungry', '腹ぺこで踏破', '饿着走完'],
  // The clearing
  feed: ['Feed', '食わす', '喂'], eat: ['Eat', '食べる', '吃'], hit: ['Hit', '打つ', '打'], roll: ['Roll', '転がる', '滚开'], next: ['Next', '先へ', '往前走'],
  hits: ['×{0}', '×{0}', '×{0}'], sure: ['Tap once more to begin', 'もう一度で、はじまり', '再点一下就开打'],
  c1: ['Hit it. {0} blows will do', '打ってみよう。{0}回で足りる', '打吧，{0} 槌就够'], c1b: ['It swells up, then jumps. Step aside', 'ふくらんだら、跳んでくる。よけて', '它一鼓肚子就要扑，走开'], c1c: ['One horn. The gate wants {0}', '角が一本。山門は{0}本ほしがる', '才一只角，山门要 {0} 只'],
  c2: ["It's too thin. Feed it", 'やせすぎだ。食わせろ', '太瘦了，喂喂它'], c2b: ['One more?', 'もう一個？', '再来一个？'], c2c: ['Rounder: more blows, more horns', '丸いほど、打つ回数も角も増える', '越胖越耐打，角也越多'], c2d: ['As fat as it gets', 'もう入らない', '吃不下了'],
  c3: ['Hurt? Eat one yourself', 'けがをしたら、自分で食べる', '受伤了，自己吃一个'],
  full: ["It's full. It gives up.", 'おなかいっぱい。降参。', '吃饱了，认输'], thin: ['It gives up.', '降参。', '认输'], recycle: ['One rice ball came back', 'おにぎりが一つ戻った', '吐还一个饭团'],
  nHog: ['It rolls twice', '二度ころがる', '它会连滚两次'], nBear: ['Slow, but one slap is two hearts', '遅い。でも一発で心ふたつ', '慢，可是一掌两颗心'], nThief: ['It comes from behind', '後ろから来る', '它从背后来'], nGoat: ['It runs in a straight line', 'まっすぐ走ってくる', '它直直地撞过来'], nKing: ['The big one. Double horns', '大将だ。角は倍', '大王，角加倍'],
  gTree: ['Let it run into a tree', '木にぶつけてやろう', '引它去撞树'], gLamp: ['Hit a lamp: it keeps away from the light', '灯籠を打つと、明かりをいやがる', '打亮石灯，它不敢靠近'], gBamboo: ['Bamboo throws it back', '竹は、はね返す', '竹子会把它弹回来'], gBridge: ['Narrow here', 'ここは狭い', '桥窄，当心'], gBrook: ['Water slows everybody', '水の中は、みんな遅い', '水里谁都走不快'], gMud: ['It slips on the mud', '泥で、よくすべる', '泥地上它会滑过头'], gSlope: ['Downhill is quicker', '下りは速い', '往下走快一些'], gHay: ['Hay stops it', 'わら山が止めてくれる', '稻草堆挡得住它'],
  // Tea house, gates
  tea: ['Tea house', '茶屋', '茶屋'], teaSub: ['Sit. Eat. Decide.', '座って、食べて、考えな。', '坐，吃，想'], teaGot: ['+{0} hearts, +{1} rice', '心 +{0}　おにぎり +{1}', '心 +{0}，饭团 +{1}'], buyOne: ['One charm, if you like', 'お守りをひとつ、どうだい', '护符可以买一样'], skip: ['Keep the horns', '角はとっておく', '角留着'], stillNeed: ['The gate still wants {0}', '山門まで、あと{0}本', '山门还差 {0} 只'], enough: ['Enough for the gate', '山門のぶんは足りている', '够过山门了'],
  toll: ['Halfway gate', '中の門', '山腰小门'], tollAsk: ['{0} here. They count for the top', 'ここで{0}本。上の門のぶんに入る', '先交 {0} 只，算在山门数里'], gate: ['The gate', '山門', '山门'], pass: ['Go through. Mind the step.', '通れ。段差に気をつけて。', '过去吧，当心台阶'], short: ['{0} short.', 'あと{0}本。', '还差 {0} 只'], left: ['{0} left over: yours', '余りの{0}本は、おまえのもの', '多出 {0} 只，归你'],
  down: ['You fell at clearing {0}', '{0}つ目の空き地で倒れた', '你在第 {0} 处倒下'], had: ['You had {0} rice balls left.', 'おにぎり、{0}個残ってた。', '你手里还有 {0} 个饭团'], more: ['Next time: {0} more rice', '次はおにぎりを{0}つ多く', '下次多带 {0} 个饭团'], moreMost: ['Next time: {0} more rice, that is all there is', '次も{0}つ多く。これで精いっぱい', '下次还是多带 {0} 个，再多没有了'],
  again: ['Again', 'もう一度', '再走一次'], toMap: ['The roads', '山道へ', '看山路'], unlockRice: ['New on the shelf: {0}', '棚に入った：{0}', '新到的：{0}'], unlockCharm: ['You may take a charm along now', 'これからは、お守りを持って出られる', '以后出门可以带一样护符'], unlockHungry: ['All six roads can now be walked hungry', '六つの道に「腹ぺこ」の印ができた', '六条路都能“饿着肚子走”了'],
  pause: ['A short rest', 'ひと休み', '歇一下'], resume: ['Go on', 'つづける', '继续'], quit: ['Down the mountain', '山をおりる', '下山'], quitNote: ['This walk ends here', 'この道のりは、ここまで', '这一趟就算结束'], keep: ['Save and leave', 'ここまでにする', '先记着，下次再走'],
  horns: ['Horns {0}', '角 {0}', '角 {0}'], buy: ['{0}', '{0}', '{0}'], poor: ['Not enough horns', '角が足りない', '角不够'], cupsSub: ['Twelve cups for the tea house. They are only pretty', '茶屋の湯のみ十二。きれいなだけ', '茶屋的十二只杯子，只为好看'], cupsAll: ['The shelf is full', '棚がいっぱい', '架子摆满了'],
  albumSub: ['{0} of 24', '24枚のうち{0}枚', '24 页，画了 {0} 页'], roadNo: ['{0} clearings, {1} horns', '空き地{0}　角{1}本', '{0} 处空地，要 {1} 只角'],
  // The top
  e1: ['“You fed them all. I have been counting.”', '「ぜんぶ、食わせてきたな。数えていたぞ」', '“一路都是你喂的，我数着呢。”'], e2: ['“Go on. Everybody rings it once.”', '「さあ。だれでも一度は撞くものだ」', '“去吧，人人都敲一下。”'], ring: ['Ring', '撞く', '敲钟'], e3: ['They heard it, and thought: dinner.', 'みんな、それを飯の合図だと思った。', '它们听见了，都以为开饭了。'], end: ['Back down', 'おりる', '下山去'],
};
export const ROADNAMES: Line[] = [['Cedar Slope', '杉の坂', '杉树坡'], ['Stone Steps', '石の段', '石阶路'], ['Bamboo Wood', '竹の林', '竹林'], ['Hanging Bridge', '吊り橋', '吊桥'], ['Fog Valley', '霧の谷', '雾谷'], ['The Top', '山のてっぺん', '山顶']];
export const BEASTNAMES: Record<string, Line> = { lump: ['Thumper', 'ドスン', '墩兽'], goat: ['Hopping goat', 'はねやぎ', '跳羊'], hog: ['Prickle hog', 'はりいのしし', '刺猪'], bear: ['Lazy bear', 'ぐうたら熊', '懒熊'], thief: ['Rice thief', '飯どろぼう', '偷饭猴'], king: ['The big one', '大将', '大王'] };
export const FATNAMES: Line[] = [['thin', 'やせ', '瘦'], ['round', 'ころ', '小胖'], ['rounder', 'まる', '中胖'], ['full', 'まんぷく', '大胖']];
export const RICENAMES: Record<string, [Line, Line]> = {
  plum: [['Plum', '梅', '梅子'], ['Two hearts when you eat it', '食べると心ふたつ', '自己吃，补两颗心']], salmon: [['Salmon', '鮭', '鲑鱼'], ['Four hearts when you eat it', '食べると心よっつ', '自己吃，补四颗心']],
  kelp: [['Kelp', '昆布', '昆布'], ['Whoever eats it gets slower', '食べたけものは、のろくなる', '吃了的兽动作慢']], chili: [['Chili', '唐辛子', '辣椒'], ['One more horn for each, but it hurries', 'ひとつごとに角一本。でも、せわしない', '每喂一个多一只角，可它更急']],
};
export const CHARMNAMES: Record<string, [Line, Line]> = {
  pestle: [['Stone pestle', '石のきね', '石杵'], ['Every blow is harder', '一打ちが重くなる', '每一槌更重']], gulp: [['Big gulp', '丸のみ', '一口顶两口'], ['The third rice ball is free', '三つめのおにぎりがいらない', '喂第三个不用饭团']],
  coat: [['Padded coat', '綿入れ', '厚棉袄'], ['Two more hearts', '心がふたつ増える', '多两颗心']], stuffed: [['Stuffed', '食べすぎ', '撑着了'], ['Fed beasts attack less often', '太ったけものが、あまり来ない', '胖兽扑得少']],
  clogs: [['Clogs', '下駄', '木屐'], ['Rolling keeps you safe longer', '転がるあいだ、長く無事', '翻滚更不容易挨打']], tea: [['Hot tea', '熱いお茶', '热茶'], ['Rice heals one more, tea houses three', 'おにぎりは心ひとつ多く、茶屋は三つ', '饭团多补一颗，茶屋回三颗']],
  lunch: [['Big lunch box', '大きな弁当箱', '大饭盒'], ['Two rice balls now, one more at each tea house', 'すぐに二つ、茶屋でも一つ多く', '马上多两个，每间茶屋再多一个']], back: [['Leftovers', '食べのこし', '回收'], ['A full one gives one rice ball back', '満腹のけものは一つ返す', '喂满的兽吐还一个']],
  abacus: [['Little abacus', '小さなそろばん', '小算盘'], ['Rounder and full: two more horns', '「まる」から上は角が二本多い', '中胖以上多两只角']], grind: [['Sharp teeth', '歯みがき', '磨牙'], ['Harder blows on rounder ones', '「まる」から上に強く打てる', '打中胖以上，槌更重']],
};
/** What the old monk says while he counts, two for each road. */
export const MONK: Line[] = [
  ["I don't count fast. I count right.", '数えるのは遅いが、まちがえん。', '我数得慢，可是不数错。'], ["That's a big one. What did you give it?", 'でかいな。何を食わせた？', '这只真大，你喂了它什么？'],
  ['This one still smells of plum.', 'これは、まだ梅のにおいがする。', '这只还有梅子味。'], ['Forty years, and nobody brings me thin ones.', '四十年、やせた角は見たことがない。', '四十年了，没人拿瘦角给我。'],
  ['Did the bear laugh? It always laughs.', '熊は笑ったか。あれは、いつも笑う。', '懒熊笑了没有？它每次都笑。'], ['You are limping. Did you eat enough?', '足をひいているな。ちゃんと食べたか。', '你走路一瘸一拐的，自己吃了没有？'],
  ['I used to ask for fifty. Nobody came.', '昔は五十本もらっていた。だれも来なくなった。', '从前我要五十只，后来就没人来了。'], ['The monkey came by. It says hello.', '猿が来たぞ。よろしくと言っていた。', '猴子来过了，向你问好。'],
  ['In this fog I count with my fingers.', 'この霧では、指で数えるしかない。', '雾这么大，我只能摸着数。'], ['Do not thank me. Thank the rice.', '礼なら、米に言え。', '别谢我，谢米。'],
  ['Few get this far with their hat on.', '笠をかぶったまま来た者は、少ない。', '走到这里还戴着斗笠的，不多。'], ['Sit. There is still tea in the pot.', '座れ。急須にまだ茶がある。', '坐吧，壶里还有茶。'],
];
export const HELP: [Line, string][] = [
  [['Beasts have horns. Thin ones drop one, fat ones a whole armful. Bring enough to the gate.', 'けものには角がある。やせたのは一本、太ったのは腕いっぱい。山門まで、足りるだけ持っていく。', '兽头上有角。瘦的掉一只，胖的掉一大把。走到山门，要带够。'], 'horn'],
  [['Before the first blow you may feed it, three times at most. Each one makes it rounder and tougher.', '打つ前なら、三つまで食わせられる。ひとつごとに丸く、しぶとくなる。', '开打以前可以喂，最多三个。每喂一个，它胖一圈，也更耐打。'], 'feed'],
  [['It swells up before it comes, and the ground shows where. Step out, or roll.', '来る前にふくらみ、地面に印が出る。そこから出るか、転がる。', '它动手前先鼓肚子，地上会亮出一块。走开，或者翻滚。'], 'tell'],
  [['Rice also heals you. What it eats, you cannot.', 'おにぎりは自分の薬でもある。食わせたぶん、自分は食べられない。', '饭团也是你的药。喂了它，自己就少一个。'], 'rice'],
  [['Every fourth clearing has a tea house: rest, rice, and one charm for horns.', '空き地四つごとに茶屋。休んで、おにぎりをもらい、角でお守りが買える。', '每走四处有一间茶屋：歇脚，拿饭团，还能用角换一样护符。'], 'tea'],
];
export const HELPKEYS: Line = ['Drag to walk, tap to hit, flick to roll. Keys: arrows, J hit, K roll, F feed, E eat. Gamepad: stick, X, A, Y, B.', 'なぞって歩く、軽く押して打つ、はじいて転がる。キー：矢印、Ｊ打つ、Ｋ転がる、Ｆ食わす、Ｅ食べる。パッド：スティック、Ｘ、Ａ、Ｙ、Ｂ。', '拖动走路，轻点打，快划翻滚。键盘：方向键，J 打，K 滚，F 喂，E 吃。手柄：摇杆，X、A、Y、B。'];
