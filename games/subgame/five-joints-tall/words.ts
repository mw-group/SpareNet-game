// Every word in English, Japanese and Chinese, each written for itself.
import type { GearId } from './rules';
export type Line = [string, string, string];

export const WORDS: Record<string, Line> = {
  title: ['Five Joints\nTall', '竹馬五節', '五节高跷'], sub: ['How tall do you want to be?', 'どのくらい高くなりたい？', '你想要多高？'],
  go: ['Wade in', '川へ', '下水'], on: ['The river', '川をたどる', '看水路'], help: ['How to play', 'あそびかた', '怎么玩'], next: ['On', '次へ', '往前走'], close: ['Good', 'わかった', '知道了'],
  locked: ['The light does not reach there yet.', 'そこまでは、まだ行けない。', '还走不到那里。'], start: ['Step down', '水に入る', '出发'], town: ['Bamboo shop', '竹屋', '竹器铺'],
  waterNo: ['Water {0}', '{0}つめの水', '第 {0} 片水'], starts: ['You start {0} joints tall', '{0}節から出発', '{0} 节高出发'], flagFor: ['Flag: arrive with {0} joints', '旗：{0}節残して着く', '竹旗：到岸剩 {0} 节'], best: ['Best: {0} left', 'いちばん多く残せたのは{0}節', '最多剩过 {0} 节'],
  // On the water
  tWalk: ['Walk right', '右へ歩こう', '往右走'], tKick: ['A frog. Kick it', '蛙だ。けろう', '青蛙来了，踢它'], tStep: ['It puffs up, then leaps. Step aside', 'ふくらんだら跳んでくる。よけよう', '它一鼓腮就要扑，跨开'],
  tLess: ['One joint less. Frogs like short people', '一節縮んだ。蛙は低い人が好き', '矮了一节。青蛙专咬矮的'], tCane: ['Bamboo! Kick it off and carry it', '竹だ！けって持っていこう', '有竹子！踢下来背走'], tAdd: ['On a stone you can add the joint', '石の上なら、つなげる', '站上石头，可以接一节'],
  tTake: ['Too low for you. Take some off', 'つかえる。何節かはずそう', '过不去，拆矮一点'], tDeep: ['Deep water. Grow to {0} joints', '深い。{0}節まで伸ばそう', '前面水深，要 {0} 节'],
  add: ['Add', 'つなぐ', '接一节'], take: ['Take off', 'はずす', '拆一节'], kick: ['Kick', 'ける', '踢'], step: ['Step', 'よける', '跨开'],
  shorter: ['Shorter!', 'ひとつ縮んだ！', '矮了一截'], shorter2: ['Two at once!', 'いっぺんに二節！', '一口两节'], taller: ['{0} joints', '{0}節', '{0} 节'],
  low: ['{0} joints at most in there', 'ここは{0}節まで', '里面最多 {0} 节'], shoal: ['Too deep. The long way round the shoal', '深すぎる。浅瀬を遠まわり', '太深，绕浅滩走，天又晚了些'], wait: ['It will not let you pass', '通してくれない', '它不让路'],
  full: ['Your back is full', '背中はいっぱい', '背满了'], weak: ['Hardly a scratch', 'びくともしない', '几乎没用'], hard: ['Its shell is hard. Come taller', '甲羅がかたい。高くなってから', '壳太硬，站高些再踢'], high: ['It flies too high for you', '高くて、とどきにくい', '它飞得高，矮了够不着'],
  cry: ['Hear it? Step when the heron comes', '鳴き声だ。来たらよけて', '白鹭叫了，飞来就跨开'], herons: ['Herons pick at tall people', 'サギは高い人をつつく', '白鹭专啄高的'], turtles: ['It pulls in its head, then slides. Step over it', '首をひっこめたら滑ってくる。またごう', '一缩头就冲过来，跨过它'], gnats: ['Below three joints you hardly reach it', '三節ないと、とどきにくい', '不到三节，踢不太着'], crocs: ['The old crocodile. It dislikes tall people', '年寄りワニ。高い人はにがて', '老鳄鱼，怕高个子'], frogs: ['Frogs go for short people', '蛙は低い人をねらう', '青蛙专咬矮的'],
  sunLow: ['The sun is almost down', '日が沈みそう', '太阳快落了'], sit: ['Sit down in the water, breathe, build again.', '水の中で一息。さあ、つなぎ直し。', '在水里坐一会儿，再接起来'],
  // Ends
  home: ['{0} joints left. They\'re yours.', '残り{0}節。きみのもの。', '还剩 {0} 节，都是你的'], flag: ['A flag for you', '旗をもらった', '插上一面竹旗'], flagNo: ['The flag wants {0}', '旗には{0}節いる', '差一点，竹旗要 {0} 节'], bank: ['{0} joints at home', '家にある竹：{0}節', '家里有 {0} 节'],
  lostJoints: ['Nothing left to stand on', '立つ竹がなくなった', '脚下一节也没有了'], lostSun: ['The sun went down', '日が沈んだ', '太阳落下去了'], worst: ['This stretch cost {0} joints', 'この区間で{0}節なくした', '这一段丢了 {0} 节'], more: ['Next time: a spare joint and more sun', '次は竹が一節多く、日も長い', '下次多带一节，太阳也多等一会儿'], more2: ['Next time: two spare joints, more sun', '次は竹が二節多く、日も長い', '下次多带两节，太阳也多等一会儿'],
  again: ['Again', 'もういちど', '再走一次'], toMap: ['The river', '川の地図', '看水路'], nextWater: ['Next water', '次の水へ', '下一片水'],
  gift: ['The lighthouse keeper sent a bundle of light bamboo. Being tall slows you less.', '灯台守から軽い竹がひと束とどいた。高くても、のろくなりにくい。', '灯塔的人送来一捆轻竹，高了也没那么慢'],
  // Shop
  shopSub: ['Joints you brought home', '持ち帰った竹で払う', '用带回来的竹节换'], price: ['{0}', '{0}', '{0}'], poor: ['Not enough bamboo', '竹がたりない', '竹节不够'], have: ['Have it', 'もう持っている', '已经有了'], allGone: ['The shelves are empty. Thank you.', '棚はからっぽ。毎度どうも。', '架子空了，多谢照顾'],
  // Pause
  pause: ['A short rest', 'ひと休み', '歇一下'], resume: ['Go on', 'つづける', '继续'], quit: ['Back to the river map', '川の地図へもどる', '回水路图'], quitNote: ['This crossing starts over', 'この水は、はじめから', '这一片要从头走'],
  // End
  p1: ['The box is dry. Every bottle is whole.', '箱はぬれていない。びんも割れていない。', '药箱没湿，一瓶也没碎。'], p2: ['The lamp is lit.', '灯がともった。', '灯亮了'], p3: ['That night the town walked on stilts, and so did everybody else.', 'その晩、町じゅうが竹馬に乗った。ほかのみんなも乗った。', '那天晚上，全镇的人都踩着高跷，别的也都来了。'], light: ['Light it', '灯をともす', '点灯'], homeGo: ['Home', '帰る', '回家'],
  // The night after
  night: ['Long night', '長い夜', '长夜'], nightSub: ['Water without an end. Every stone brings the moon up a little.', 'どこまでも続く水。石に着くたび、月が少しのぼる。', '走不完的水，每到一块石头，月亮升一点'], nightBest: ['Farthest: {0} stretches', 'いちばん遠く：{0}区間', '最远走过 {0} 段'], nightGot: ['{0} stretches', '{0}区間', '走了 {0} 段'], nightNew: ['Farther than ever', 'これまででいちばん遠い', '比哪次都远'],
  soon: ['Next', '次', '前面'], after: ['Then', 'その次', '再前面'], atLeast: ['{0} or more', '{0}節から', '至少 {0} 节'], atMost: ['{0} at most', '{0}節まで', '最多 {0} 节'],
};

export const WATERNAMES: Line[] = [['Reed Mouth', '葦の口', '芦苇口'], ['Low Bridge', '低い橋', '矮桥'], ['Heron Bank', '鷺の洲', '白鹭洲'], ['Gnat Hollow', '蚊のくぼ', '蚊子坑'], ['Turtle Road', '亀の道', '龟背路'], ['Broken Bridge', '折れ橋', '断桥'], ['Deep Fen', '深い沼', '深水荡'], ['Willow Curtain', '柳のすだれ', '柳帘'], ['Heron Flock', '鷺の群れ', '鹭群'], ['Night Mushrooms', '夜光る茸', '夜光菇'], ['Old Croc Pool', '老いワニの淵', '老鳄潭'], ['Lighthouse Dyke', '灯台の堤', '灯塔堤']];
/** The board on the first stone of every water. */
export const BOARDS: Line[] = [
  ['To the lighthouse: twelve waters. Keep the box dry.', '灯台まで、水が十二。箱をぬらさないで。', '去灯塔，十二片水。药箱别弄湿。'], ['Low bridge. Tall people, sorry.', '低い橋。背の高い方、ごめんなさい。', '桥矮，高个子对不起了。'],
  ["The herons think you're a fish on sticks.", 'サギの目には、棒に乗った魚。', '在白鹭眼里，你是一条踩着棍子的鱼。'], ['The gnats here have had no supper.', 'ここの蚊は、晩ごはんがまだです。', '这里的蚊子还没吃晚饭。'],
  ['Turtles have right of way. They always had.', '亀が優先です。昔からです。', '乌龟先走，一向如此。'], ['Bridge out since the spring flood.', '春の大水から、橋は休みです。', '春天发大水以后，桥就歇着了。'],
  ['Deep. The last one who measured is still wet.', '深いです。測った人は、まだぬれています。', '水很深，量水的人到现在还没干。'], ['Mind the willow. It is ticklish.', '柳に注意。くすぐったがりです。', '小心柳树，它怕痒。'],
  ['No fishing. The herons have complained.', '釣り禁止。サギから苦情が出ました。', '禁止钓鱼，白鹭有意见。'], ['Lights out after dark. The mushrooms did not listen.', '夜は消灯。茸だけが聞きません。', '天黑熄灯，只有蘑菇不听。'],
  ['Do not feed the crocodile your legs.', 'ワニに足をあげないで。', '请不要拿腿喂鳄鱼。'], ['Almost there. Walk as if you were tired of it.', 'もうすぐ。慣れた顔で歩くこと。', '快到了，走得像天天来一样。'],
];
export const GEARNAMES: Record<GearId, [Line, Line]> = {
  soles: [['Soft soles', 'やわらかい底', '软鞋底'], ['Stepping aside keeps you safe a little longer', 'よけるあいだ、少し長く無事', '跨开时，多一会儿碰不着']],
  light: [['Light bamboo', '軽い竹', '轻竹'], ['Being tall slows you less', '高くても、のろくなりにくい', '高了也没那么慢']],
  rings: [['Copper rings', '銅の輪', '铜箍'], ['Every kick is harder', 'けりが重くなる', '每一脚更重']],
  basket: [['Back basket', '背負いかご', '背篓'], ['Carry two more joints', '竹をあと二節背負える', '多背两节']],
};
export const BEASTNAMES: Line[] = [['Frog', '蛙', '青蛙'], ['Heron', 'サギ', '白鹭'], ['Turtle', '亀', '乌龟'], ['Gnat', '大蚊', '大蚊子'], ['Crocodile', 'ワニ', '老鳄']];
export const HELP: [Line, string][] = [
  [['The joints under your feet are all you have: how tall you are is how much you can take. A bite breaks the lowest one.', '足の下の竹がすべて。背の高さが、そのまま残りの力。かまれると、いちばん下の一節が折れる。', '脚下几节竹子就是全部家当，多高就能挨几下。被咬一口，最下面一节就断。'], 'tall'],
  [['Tall: heavy kicks, frogs leave you alone, but slow, and herons take two joints at a time.', '高いと、けりは重く、蛙も寄ってこない。でものろくて、サギに二節つつかれる。', '高了：踢得重，青蛙不来；可是慢，白鹭一口啄掉两节。'], 'high'],
  [['Short: quick, herons do not care, but frogs keep coming and the kicks are light.', '低いと、すばやく、サギも気にしない。でも蛙がどんどん来て、けりは軽い。', '矮了：灵活，白鹭不理；可是青蛙来得勤，踢得也轻。'], 'low'],
  [['Every animal shows it first. Watch the mark on the water, then step aside, then kick.', 'どの動物も、先にしぐさを見せる。水の上の印を見て、よけて、それからける。', '动物扑过来以前都有动作。看水上的记号，跨开，再踢。'], 'mark'],
  [['On a stone, nobody bites. Look what comes next, then add joints for deep water or take them off for a low roof.', '石の上では、だれもかまない。先を見て、深ければつなぎ、頭がつかえるならはずす。', '石头上很安全。看好前面：水深就接，头顶矮就拆，拆下的背着走。'], 'stone'],
  [['The setting sun is your clock. What you still have on the other shore is yours to spend.', '沈む日が時計。向こう岸に着いたとき残った竹は、ぜんぶ自分のもの。', '太阳落山就是时间。走到对岸，剩下的竹节都归你，可以换东西。'], 'sun'],
];
export const HELPKEYS: Line = ['Keys: A D or arrows walk, J kicks, K steps aside. On a stone, W or up adds, S or down takes off.\nPad: left stick, X kicks, A steps, up and down on a stone.', 'キー：A D か矢印で歩く、J でける、K でよける。石の上では W か上でつなぎ、S か下ではずす。\nパッド：左スティック、X でける、A でよける、石の上で上下。', '键盘：A D 或方向键走，J 踢，K 跨开；石头上 W 或上键接，S 或下键拆。\n手柄：左摇杆走，X 踢，A 跨开，石头上推上推下。'];
