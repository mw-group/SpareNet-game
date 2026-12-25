// Every word the player sees: English, Japanese, Chinese, each written for its own readers.
import type { Thing, Ware } from './rules';
export type Words = [string, string, string];

export const WORDS: Record<string, Words> = {
  title: ['Round Again', 'ひとまわり村', '再绕一圈'],
  sub: ['Every lap, you add one more thing to trip over.', '一周ごとに、つまずくものがひとつ増える。', '每绕一圈，路上就多一样自己放的东西。'],
  go: ['Morning round', '朝の配達', '出门送奶'], on: ['Morning round', '朝の配達', '出门送奶'],
  help: ['How to play', '遊び方', '玩法'], close: ['Close', 'とじる', '关上'], next: ['Next village', '次の村へ', '去下一个村'], again: ['Round again', 'もうひとまわり', '再绕一圈'], toMap: ['Villages', '村をえらぶ', '选村子'], goOn: ['Carry on', 'つづける', '继续'],
  start: ['Set off', '出発', '出发'], resume: ['Carry on, lap {0}', '{0}周目からつづける', '从第 {0} 圈接着跑'],
  laps: ['{0} laps', '{0}周', '{0} 圈'], need: ['{0} bottles', '{0}本', '{0} 瓶'], lap: ['Lap {0}/{1}', '{0}/{1}周', '第 {0}/{1} 圈'], lapE: ['Lap {0}', '{0}周目', '第 {0} 圈'],
  lastLap: ['Last lap', 'さいごの一周', '最后一圈'],
  pick: ['Pick one. Put it anywhere.', 'ひとつ選んで、好きな場所へ。', '选一样，随便放哪儿。'], spot: ['Now tap a white ring on the road.', '道の白い輪をタップ。', '点路上的一个白圈。'], spotK: ['Choose a place on the road.', '道の上の場所を選ぶ。', '在路上选一个位置。'],
  stays: ["It stays. You'll meet it every lap.", '置いたら動かせない。毎周会うよ。', '放下就不动了，每圈都会碰见。'], run: ['Round again', 'もう一周', '再绕一圈'], back: ['Another', '選び直す', '换一样'],
  swap: ['The road is full. The new thing replaces an old one.', '道がいっぱい。古いものと入れ替わる。', '路满了，新的会换掉旧的。'],
  gap: ['{0} s to catch your breath', '前後の間は {0} 秒', '和旁边那样隔 {0} 秒'], tight: ['Only {0} s between them!', '間はたった {0} 秒！', '中间只有 {0} 秒！'], tripped: ['You tripped here before', 'ここで前に転んだ', '你在这儿绊倒过'], calm: ['Plenty of room here', 'まわりは空いている', '前后都空着'],
  tJump: ['Tap the right side to jump', '右側をタップしてジャンプ', '点右边，跳过去'], tSlide: ['Tap the left side to slide', '左側をタップしてすべる', '点左边，滑过去'], tFar: ['Jump, then tap again in the air', 'ジャンプして、空中でもう一度', '跳起来，在空中再点一下'],
  kJump: ['Press Space to jump', 'スペースでジャンプ', '按空格，跳过去'], kSlide: ['Press the down arrow to slide', '下矢印ですべる', '按下箭头，滑过去'], kFar: ['Space, then Space again in the air', 'スペース、空中でもう一度スペース', '按空格，在空中再按一次'],
  pJump: ['Press A to jump', 'A でジャンプ', '按 A，跳过去'], pSlide: ['Press B to slide', 'B ですべる', '按 B，滑过去'], pFar: ['A, then A again in the air', 'A、空中でもう一度 A', '按 A，在空中再按一次'],
  tMilk: ['Red roofs take milk by themselves', '赤い屋根には自動で牛乳を届ける', '红屋顶会自动收牛奶'], tStride: ['Clean passes add beads to your scarf. More beads, more milk.', 'うまく越えると首の玉が増え、牛乳も増える。', '过得干净，围巾就长一颗珠子，收的奶更多。'],
  stride: ['Stride', '歩調', '脚步'], trip: ['You put that there.', '置いたのは、あなた。', '是你自己放的。'], tripV: ['That one was already here.', 'それは前からあった。', '这个是本来就有的。'],
  enough: ['Enough milk for everyone', '全員ぶん、くばり終えた', '家家都有奶了'], short: ['Some doorsteps are still empty.', 'まだ空の戸口がある。', '还有几家门口是空的。'],
  got: ['{0} of {1} bottles', '{0} / {1}本', '{0} / {1} 瓶'], got2: ['{0} bottles', '{0}本', '{0} 瓶'], marks: ['+{0} stamps', 'スタンプ +{0}', '小章 +{0}'], toSilver: ['Silver cap at {0}', '銀のふたは {0}本', '银瓶盖要 {0} 瓶'], toGold: ['Gold cap at {0}', '金のふたは {0}本', '金瓶盖要 {0} 瓶'], bestLap: ['Best lap {0}', '一周の最高 {0}', '最多的一圈 {0}'],
  silver: ['Silver cap', '銀のふた', '银瓶盖'], gold: ['Gold cap', '金のふた', '金瓶盖'],
  shop: ['Shop', '店', '铺子'], shopSub: ['Stamps: one for every seven bottles', '牛乳七本で、スタンプひとつ', '每送七瓶奶，得一个小章'], poor: ['{0} more stamps', 'あとスタンプ {0}', '还差 {0} 个小章'], bought: ['Yours', '購入ずみ', '已买'], later: ['After the one before', 'ひとつ前のあとで', '先买前一件'],
  album: ['Album', 'アルバム', '相册'], albumNo: ['Finish a village and your road is kept here.', '村を終えると、その道がここに残る。', '跑完一个村子，你造的路就留在这里。'],
  endless: ['The endless round', 'おわらない輪', '不停的圆'], endSub: ['It starts empty and never ends. Aunt Per hands everybody the same things today.', '空の道からはじまり、終わりはない。今日は全員に同じものが渡される。', '从一条空路开始，没有尽头。今天人人拿到的东西都一样。'], endBest: ['Best: lap {0}, {1} bottles', '最高 {0}周、{1}本', '最好：{0} 圈，{1} 瓶'], endOver: ['You got round {0} times', '{0}周、まわった', '一共绕了 {0} 圈'], endLock: ['Opens after the twelfth village', '十二番目の村のあとで開く', '过了第十二村就开放'],
  locked: ['Finish the village before it first', 'ひとつ前の村を先に', '先过前一个村子'], pause: ['A short rest', 'ひとやすみ', '歇一会儿'], quit: ['Leave the village', '村を出る', '离开村子'], restart: ['Start the day over', '朝からやり直す', '从早上重来'],
  e1: ['Twelve villages, and every doorstep has its milk.', '十二の村、すべての戸口に牛乳が届いた。', '十二个村子，家家门口都有奶了。'], e2: ['I count seven geese and three windmills. All mine.', 'ガチョウ七羽に風車が三つ。ぜんぶ、わたしが置いた。', '七只鹅，三架风车，全是我自己放的。'], e3: ['There is one more road, dear. Quite empty. It only wants a few things.', 'もうひとつ道があるの。まだ空っぽ。少し足せばいいだけよ。', '还有一条路呢，空空的，就差添点东西。'], fin: ['The end. The round goes on.', 'おしまい。道はまだつづく。', '完。路还在转。'],
  n1: ["I don't go back. I go round.", '戻らないよ。まわってるの。', '我不走回头路，我绕圈。'], n2: ['Who puts a windmill in a road? Right. Me.', '道に風車を置いたの、だれ？……わたしか。', '谁把风车放在路上的？哦，我。'], n3: ['My shoes are awake now.', 'やっと足が起きてきた。', '脚刚睡醒。'],
  a0: ['The road looks bare just there, dear.', 'あのへん、ちょっとさびしくない？', '你看那儿，是不是有点空？'], a1: ['I only hand things over. I never say it is wise.', '渡すのがわたしの役。いい考えかどうかは別。', '我只管递，可没说是好主意。'], a2: ['Geese are lovely. Take the geese.', 'ガチョウはかわいいよ。ガチョウになさい。', '鹅多好呀，就要鹅吧。'], a3: ['Something before the milk boxes, perhaps?', '牛乳箱の手前に、何かどう？', '奶箱前头，要不要添点什么？'], a4: ['An empty stretch is also something.', '空いているところも、大事よ。', '空着的地方，也是一样东西。'], a5: ['You run faster every lap. I notice.', '一周ごとに速くなるね。見てるよ。', '你一圈比一圈快，我看着呢。'],
  keys: ['Jump: right half of the screen, Space, A\nSlide: left half, down arrow, B\nChoose: tap, or arrows and Enter\nPause: Esc', 'ジャンプ：画面の右半分、スペース、A\nすべる：画面の左半分、下矢印、B\n選ぶ：タップ、または矢印と Enter\n一時停止：Esc', '跳：点右半边、空格、手柄 A\n滑：点左半边、下箭头、手柄 B\n选东西：点，或方向键加回车\n暂停：Esc'],
};

export const HELP: [Words, string][] = [
  [['The village has one road, and it is a circle. Nico runs by herself. Orange things: jump. Blue things: slide.', '村の道はひとつ、まるい輪。ニコは自分で走る。オレンジはジャンプ、青はすべる。', '村里只有一条圆圆的路，尼可自己往前跑。橙色的要跳，蓝色的要滑。'], 'run'],
  [['After every lap, Aunt Per offers a few things. Put one on the road. It stays, and you will run past it on every lap to come.', '一周ごとに、ペルおばさんが何か差し出す。ひとつを道に置く。置いたら、毎周そこを通る。', '每跑完一圈，珀姨递来几样东西，选一样放在路上。放下就不动了，以后每圈都要经过。'], 'put'],
  [['A clean pass adds beads to your scarf. Each bead means a tenth more milk at the red roofs. So put things to jump before the milk, not after.', 'うまく越えると首の玉が増える。玉ひとつで、赤い屋根に届く牛乳が一割増える。だから越えるものは、牛乳の手前に。', '过得干净，围巾就长珠子。每颗珠子让红屋顶多收一成牛奶。所以要跳的东西，放在奶箱前面才好。'], 'beads'],
  [['Trip, and you lose a button and your beads. Leave some road empty: every lap is a little faster than the last.', 'つまずくと、ボタンひとつと首の玉をなくす。少し空き地を残そう。道は一周ごとに速くなる。', '绊倒会掉一颗纽扣，珠子也没了。留几格空地吧，每一圈都比上一圈快一点。'], 'trip'],
];

export const THINGNAMES: Record<Thing, [Words, Words, Words]> = {
  wall: [['Stone wall', '石がき', '石栏'], ['Jump, 1 bead', 'ジャンプ・玉1', '跳，珠子 +1'], ['Jump over it. One more bead on your scarf.', 'ジャンプで越える。玉がひとつ増える。', '跳过去，多一颗珠子。']],
  line: [['Washing line', '物干し', '晾衣绳'], ['Slide, 1 bead', 'すべる・玉1', '滑，珠子 +1'], ['Slide under it. One more bead on your scarf.', '下をすべる。玉がひとつ増える。', '从下面滑过去，多一颗珠子。']],
  crate: [['Milk box', '牛乳箱', '奶箱'], ['3 bottles', '3本', '收 3 瓶'], ['Takes three bottles, more with every bead.', '三本届く。玉が多いほど増える。', '收三瓶，珠子越多收得越多。']],
  tea: [['Tea stall', 'お茶屋', '茶亭'], ['One button back', 'ボタンをひとつ', '补一颗纽扣'], ['Gives back a button, but a third of your beads slip off.', 'ボタンがひとつ戻る。玉は三分の一なくなる。', '补一颗纽扣，珠子少三分之一。']],
  puddle: [['Wide puddle', '大きな水たまり', '宽水坑'], ['Jump · 2 beads', 'ジャンプ・玉2', '跳，珠子 +2'], ['Wide: be in the air right over the middle. Two beads.', '広いので、真ん中で空中にいること。玉ふたつ。', '比较宽，跳到最高时要正好在中间。两颗珠子。']],
  flower: [['Flower bed', '花だん', '花圃'], ['Next to it: half more', 'となりは五割増し', '旁边多收一半'], ['The places before and after it take half as much again.', '前後のとなりの牛乳が五割増える。', '前后两格都多收一半。']],
  school: [['School', '学校', '学校'], ['2 bottles, 5 at 8 beads', '2本、玉8で5本', '2 瓶，8 珠收 5'], ['Takes two bottles, or five when you wear eight beads.', '二本届く。玉が八つあれば五本。', '收两瓶；带着八颗珠子经过，收五瓶。']],
  dog: [['Dog kennel', '犬小屋', '狗窝'], ['Jump · 2 beads', 'ジャンプ・玉2', '跳，珠子 +2'], ['Jump the sleeping dog. It runs along for four places, and so do you, faster.', '寝ている犬を越える。四マスのあいだ追いかけてきて、少し速くなる。', '跳过睡着的狗。它会陪跑四格，这一段跑得更快。']],
  mill: [['Windmill', '風車', '风车'], ['Turns · 3 beads', '毎周変わる・玉3', '轮流，珠子 +3'], ['Odd laps: jump the low sail. Even laps: slide under the high one. Three beads.', '奇数の周はジャンプ、偶数の周はすべる。玉みっつ。', '单数圈跳，双数圈滑。三颗珠子。']],
  bakery: [['Bakery', 'パン屋', '面包房'], ['Even laps: 9 bottles', '偶数の周に9本', '双数圈收 9 瓶'], ['Open on even laps only: nine bottles, or fifteen with ten beads.', '偶数の周だけ開く。九本、玉が十なら十五本。', '双数圈才开门，收九瓶；带着十颗珠子收十五瓶。']],
  spring: [['Spring lid', 'バネのふた', '弹簧井盖'], ['Skips two places', '二マス飛びこす', '跳过后面两格'], ['Throws you over the next two places, whatever stands there.', '次の二マスを、何があっても飛びこえる。', '把你弹过后面两格，好的坏的都跳过。']],
  geese: [['Geese', 'ガチョウ', '鹅群'], ['Two taps · 4 beads', '二段・玉4', '跳两下，珠子 +4'], ['Jump, and jump again in the air. Four beads.', 'ジャンプして、空中でもう一度。玉よっつ。', '跳起来，在空中再跳一下。四颗珠子。']],
  clock: [['Clock tower', '時計台', '钟楼'], ['No trips: boxes grow', '無傷で箱が育つ', '不受伤，奶箱变大'], ['End a lap with all your buttons and every milk place takes half a bottle more from then on.', 'ボタンが全部そろったまま一周すると、以後どの箱も半本ずつ増える。', '跑完一圈时纽扣是满的，以后每个收奶的地方都多收半瓶。']],
  barn: [['Barn', '脱穀場', '晒谷场'], ['Half your beads', '玉の数の半分', '收珠子数的一半'], ['Takes half a bottle for each bead you wear.', '首の玉ひとつにつき、半本。', '每颗珠子收半瓶。']],
};
export const VILLAGENAMES: Words[] = [['Round Hill', 'まるい丘', '圆丘'], ['Apple Slope', 'りんご坂', '苹果坡'], ['By the Well', '井戸ばた', '井边'], ['The Schoolyard', '学校まえ', '磨坊'], ['Barking', 'わんわん村', '犬吠'], ['Windgap', '風の口', '风口'], ['Breadham', 'パンの村', '面包'], ['The Steps', '石段', '台阶'], ['Goose Pond', 'ガチョウ池', '池塘'], ['Bell Village', '鐘の村', '钟声'], ['Harvest', '秋のみのり', '秋收'], ['The Great Round', '大きな輪', '大圆']];
export const WARENAMES: Record<Ware, [Words, Words]> = {
  shoes: [['Soft shoes', 'やわらかい靴', '软底鞋'], ['A little early or late still counts', '早くても遅くても、少し許される', '跳早跳晚都多让一点']], button4: [['Fourth button', '四つめのボタン', '第四颗纽扣'], ['Four trips a day', '一日に四回まで', '一天能绊四次']],
  drawer4: [['Another drawer', '引き出しを追加', '多一只抽屉'], ['Four things to pick from', '四つの中から選べる', '每圈从四样里选']], pads: [['Knee pads', 'ひざあて', '护膝'], ['Trip and keep half your beads', '転んでも玉が半分残る', '绊倒了珠子还剩一半']],
  spikes: [['Hobnail shoes', '鋲つきの靴', '钉底鞋'], ['Timing is easier still', 'さらに少し許される', '早晚再多让一点']], button5: [['Fifth button', '五つめのボタン', '第五颗纽扣'], ['Five trips a day', '一日に五回まで', '一天能绊五次']],
  drawer5: [['Bigger drawers', '大きな引き出し', '更大的抽屉'], ['Five things to pick from', '五つの中から選べる', '每圈从五样里选']], boots: [['Old boots', '古い長靴', '旧靴子'], ['A higher jump, edges forgiven', '高く跳べて、かすっても平気', '跳得更高，擦到边也不算']],
};
