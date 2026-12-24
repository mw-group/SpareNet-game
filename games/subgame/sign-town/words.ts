// Every word of the game, in English, Japanese and Chinese, each written for itself.
import type { Item } from './town';
export type T3 = [string, string, string];
/** Fills {0}, {1} … into the text of the player's language. */
export const say = (ctx: { platform: { lang: string } }, t: T3, ...v: (string | number)[]): string => t[ctx.platform.lang === 'zh' ? 2 : ctx.platform.lang === 'ja' ? 1 : 0].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

export const W: Record<string, T3> = {
  title: ['A Town That\nReads Signs', '立て札どおりの町', '照牌子办事的镇'],
  blurb: ['They will do exactly what the sign says.\nThat is the problem.', '書いてあるとおりにする人たち。\n困ったことに。', '牌子怎么写，他们就怎么做。\n麻烦就在这儿。'],
  start: ['Morning', '朝にする', '天亮'], go: ['Go on', 'つづける', '接着办'], list: ['Town business', '町の用事', '镇上的事'], yard: ['My own town', 'わたしの町', '自己的镇'], shop: ['Shop', 'お店', '铺子'], sets: ['Settings', '設定', '设置'], help: ['How to play', '遊び方', '怎么玩'],
  morning: ['Morning', '朝にする', '天亮'], on: ['Go on', 'つづける', '接着走'], halt: ['Stop', '止める', '停'], again: ['From morning', '朝から', '回到早上'], fast: ['Fast', '早送り', '快放'], ask: ['Ask the mayor', '町長にきく', '请教镇长'], down: ['Take down', 'はずす', '收牌子'], clear: ['Take all down', 'ぜんぶはずす', '全部收回'], ok: ['OK', 'わかった', '好'], no: ['No', 'やめる', '不了'], yes: ['Yes', 'はい', '对'], close: ['Close', '閉じる', '关上'], back: ['Back', 'もどる', '回去'], next: ['Next', 'つぎへ', '下一件'], change: ['Change signs', '札を直す', '改牌子'], pause: ['A short break', 'ひとやすみ', '歇一会儿'], toList: ['Other business', 'ほかの用事', '去办别的事'], toTitle: ['Title page', 'タイトルへ', '回标题'],
  music: ['Sound', '音', '声音'], onn: ['on', 'あり', '开'], off: ['off', 'なし', '关'], reset: ['Start all over', '最初からにする', '从头开始'],
  first: ['Drag the sign to where he walks.', 'あの人の通り道に、札を立ててみて。', '把牌子拖到他要走的路上。'], firstGo: ['Now press “Morning”.', '「朝にする」を押してみて。', '好，按“天亮”。'], firstFar: ['He never comes by there. Try the corner he passes.', 'そこは通らないみたい。通る角に立ててみて。', '他不从那儿过。立在他会拐过的那个角上。'], firstLook: ['Nobody turns into the school street.', '学校の通りには、だれも曲がらない。', '学堂那条街，一次也没人拐进去。'],
  look: ['You may also just press “Morning” and watch.', '何も立てずに朝にして、ながめてもいい。', '也可以什么都不放，先天亮看一天。'], place: ['Tap the road to put it there.', '道をタップして立てる。', '点一下路，就立在那儿。'], fixed: ['The mayor put this one up. It stays.', 'これは町長の札。動かせない。', '这块是镇长立的，搬不动。'], where: ['Signs stand on the road.', '札は道の上だけ。', '牌子只能立在路上。'],
  k0: ['New: “Empty hands”. Only people who carry nothing obey it.', '新しい札「手ぶらの人」。何も持っていない人だけが従う。', '新牌子“空手的”：只有没拿东西的人照做。'], 'k%': ['New: “Take turns”. One goes straight, the next one turns.', '新しい札「かわりばんこ」。一人目はまっすぐ、二人目は曲がる。', '新牌子“轮着来”：头一个直走，下一个拐弯。'], kx: ['New: “Carrying …”. Only people with that thing obey it.', '新しい札「○○を持つ人」。それを持つ人だけが従う。', '新牌子“拿着某样东西的”：只有拿着它的人照做。'],
  all: ['Everyone', 'みんな', '人人'], empty: ['Empty hands', '手ぶらの人', '空手的'], turns: ['Take turns', 'かわりばんこ', '轮着来'], with: ['Carrying {0}', '{0}を持つ人', '拿{0}的'],
  short: ['{0} got {1} of {2}. Nobody did anything wrong.', '{0}には{2}のうち{1}。まちがえた人はいません。', '{0}要 {2} 份，到了 {1} 份。谁也没做错。'], done: ['Every lamp is lit.', 'あかりが全部ついた。', '灯都亮了。'], evening: ['Evening', '日が暮れて', '天黑了'],
  few: ['Signs', '札の数', '用了几块'], many: ['Delivered', '届いた数', '送到几份'], plain: ['Without “Take turns”', '「かわりばんこ」なし', '没用“轮着来”'], best: ['best {0}', '最高 {0}', '最好 {0}'], record: ['New best', '新記録', '新纪录'], coins: ['+{0} coins', '銅貨 +{0}', '铜板 +{0}'],
  askWalk: ['Watch with me where it goes wrong.', 'どこで道をまちがえるか、いっしょに見よう。', '一起看看，是在哪儿走岔的。'], askThere: ['Here. This one should go that way.', 'ここだ。この人は、あちらへ行くといい。', '就是这儿。他该往那边。'], askGood: ['Leave it like this. The lamps will be lit.', 'このままでいい。あかりはつく。', '就这样，天黑灯会亮的。'], askNone: ['I have no idea about this one. Watch the first person who goes wrong.', 'これは私にもわからん。最初に道をまちがえる人を見なさい。', '这件我也没办法。看谁头一个走岔吧。'],
  late: ['{0} is still waiting for the first time today.', '{0}が、今日はじめて待たされている。', '{0}今天头一次没等到东西。'], apart: ['From here on the day is another one.', 'ここから、きのうとちがう日になる。', '从这儿起，跟昨天不一样了。'],
  shopGot: ['Yours', '持っている', '有了'], shopYard: ['for my own town', 'わたしの町で使う', '自己的镇里用'], shopLook: ['Colours', '色を変える', '换颜色'], shopNo: ['Not enough coins yet.', '銅貨がまだ足りない。', '铜板还不够。'], use: ['In use', '使用中', '用着'], pick: ['Use', '使う', '换上'], tools: ['Tools', '道具', '工具'], unlock: ['Opens after the third business', '三つ目の用事のあとで', '办完第三件事以后开'], hard: ['Even the mayor failed', '町長もできなかった', '镇长也没办成'],
  foot: ['Tap somebody: only their footprints stay.', 'だれかをタップすると、その人の足あとだけが残る。', '点一个人：只留下他的脚印。'],
  tHouse: ['Houses', '家', '房子'], tSrc: ['Stalls', '店', '出货'], tDst: ['Doors', '戸口', '门口'], tFolk: ['People', '人', '人'], tSign: ['Signs', '札', '牌子'],
  yard1: ['An empty town. Put houses, stalls, doors and people wherever you like. Nothing has to be done.', 'からっぽの町。家も店も戸口も人も、好きなところへ。用事は何もない。', '一块空地。房子、摊子、门口、人，随便放。什么事都不用办。'], yardFolk: ['People who can move in: {0}. Each finished business sends somebody.', '引っ越して来られる人：{0}人。用事が片づくと、だれかが来る。', '能搬来的人：{0} 位。每办成一件事就来一位。'], none: ['Nobody left to move in. Finish more town business.', 'もう来られる人がいない。町の用事を片づけよう。', '没有人可搬了。再去办几件镇上的事。'], need: ['A day', '一日に', '一天要'], turn: ['Faces', '向き', '脸朝'], away: ['Remove', 'かたづける', '拿走'], same: ['There is no room here.', 'ここには置けない。', '这儿放不下。'],
  give: ['Set a task for a friend', '友だちに用事を出す', '出一件事给朋友'], giveNo: ['Light every lamp once in your own town. Then your task can be sent.', 'まず自分の町で、あかりを全部つけてみて。そうしたら送れる。', '先在自己的镇里让灯全亮一次，这件事才送得出去。'], giveYes: ['It can be done: you did it with {0} signs. Copy these letters:', 'できることは確かめた。札は{0}枚。この文字を送って：', '能办成，你用了 {0} 块牌子。把这串字发给朋友：'], read: ['A friend’s task', '友だちの用事', '朋友出的事'], bad: ['That is not a town.', '町の文字ではないみたい。', '这不是一座镇子的字。'], visit: ['A friend’s task', '友だちの用事', '朋友出的事'], size: ['Bigger ground', '広い土地', '大地皮'], sizeAsk: ['A new, empty and bigger ground? The old one is cleared.', '広い土地に作り直す？ いまの町は片づけられる。', '换成更大的空地？现在的镇子会清掉。'], sizeAsk2: ['Back to the small ground? The town is cleared.', '小さい土地にもどす？ いまの町は片づけられる。', '换回小地皮？现在的镇子会清掉。'], invite: ['Invite somebody', 'だれかを招く', '再请一位'],
  toEnd: ['{0} of 20 people, {1} of 5 doors lit', '住人 {0}／20人、あかりのついた戸口 {1}／5', '住着 {0}/20 人，亮灯的门 {1}/5'],
  end1: ['Twenty people live in your town, and every lamp is lit. The mayor stood and watched the whole evening.', 'あなたの町に二十人が暮らし、あかりが全部ついた。町長は一晩じゅう立って見ていた。', '你的镇上住着二十个人，灯全亮了。镇长站着看了一整晚。'], end2: ['“I have written many signs,” said the mayor. “Nobody ever wrote one for me.”', '「札はたくさん書いたが」と町長。「私あての札は、だれも書いてくれなかった。」', '镇长说：“我写了一辈子牌子，从来没有人给我写过一块。”'], end3: ['So you wrote one. It says: “Mayor → home”. He read it, nodded, and went.', 'そこで一枚書いた。「町長 → 家へ」。町長は読んで、うなずいて、帰っていった。', '你就写了一块：“镇长 → 回家”。他看了，点点头，回去了。'], end4: ['The hat hangs on your door now. The town goes on.', '帽子は今、あなたの戸口にかかっている。町はつづく。', '帽子现在挂在你门上。镇子照常过日子。'],
  hint13: ['All thirteen are done. Two are left that the mayor never managed, and your own town.', '十三の用事がぜんぶ片づいた。残りは町長ができなかった二つと、わたしの町。', '十三件都办成了。还有两件镇长没办成的，和你自己的镇。'], photo: ['Photo', '写真', '拍照'],
};
export const ITEMN: Record<Item, T3> = { B: ['bread', 'パン', '面包'], M: ['milk', '牛乳', '牛奶'], E: ['eggs', '卵', '鸡蛋'], L: ['a letter', '手紙', '信'], P: ['a parcel', '小包', '包裹'], T: ['cloth', '布', '布'], F: ['flowers', '花', '花'], C: ['coal', '炭', '炭'], W: ['water', '水', '水'], K: ['a child', '子ども', '孩子'], O: ['lamp oil', '灯油', '灯油'] };

/** Name of the business, what the mayor writes on the board, who lives behind each door. */
export const JOBN: { name: T3; note: T3; doors: T3[] }[] = [
  { name: ['Bread for the school', '学校へパンを', '面包送到学堂'], note: ['Pip carries bread all day. He just never turns off.', 'まっすぐさんは一日じゅうパンを運ぶ。曲がらないだけだ。', '阿直整天都拿着面包，就是从来不拐弯。'], doors: [['The school', '学校', '学堂']] },
  { name: ['Father and son', '親子のかまど', '父子俩的炉子'], note: ['Two walkers, one stove. One sign will do.', '歩くのは二人、かまどは一つ。札は一枚で足りる。', '两个人，一个炉子。一块牌子就够。'], doors: [['The school', '学校', '学堂']] },
  { name: ['Milk and bread', '牛乳とパン', '牛奶和面包'], note: ['Whoever has delivered comes back with empty hands. Think of them, too.', '届けた人は手ぶらで帰る。その人たちのことも考えて。', '送完的人空着手回来，也要替他们想想。'], doors: [['The baker’s aunt', 'パン屋のおば', '面包师的姑妈'], ['The night nurse', '夜勤の看護師', '夜班护士']] },
  { name: ['One man, two doors', '一人で二軒', '一个人送两家'], note: ['Two houses, one Pip. He would have to go here once and there once.', '家は二軒、まっすぐさんは一人。一度はこちら、次はあちら。', '两家人，一个阿直。得这边一趟，那边一趟。'], doors: [['The clockmaker', '時計屋', '修钟的'], ['Grandmother', 'おばあさん', '老奶奶']] },
  { name: ['Both want bread', 'どちらもパン', '两家都要面包'], note: ['Everybody who passes is counted. Also those with nothing in their hands.', '通る人はみんな数えられる。手ぶらの人もだ。', '走过去的人个个都算数，空手的也算。'], doors: [['The painter', '絵かき', '画画的'], ['The fire brigade', '消防団', '救火队']] },
  { name: ['The sign I began', '町長の一枚目', '镇长先立了一块'], note: ['I have put up the first one myself. Something is missing.', '一枚目は私が立てた。何か足りない。', '头一块我已经立好了，还差点什么。'], doors: [['The upper school', '上の学校', '上学堂'], ['The lower school', '下の学校', '下学堂']] },
  { name: ['Letters and parcels', '手紙と小包', '信和包裹'], note: ['A letter is not a parcel. The new sign can tell them apart.', '手紙は小包ではない。新しい札は見分けられる。', '信不是包裹。新牌子分得清。'], doors: [['The widow', '奥さん', '等信的太太'], ['The sailor', '船乗り', '老水手'], ['The post office', '郵便局', '邮局']] },
  { name: ['Three breakfasts', '三つの朝ごはん', '三样早饭'], note: ['Three things from three corners. I was surprised myself: one sign.', '三つの角から三つの品。私もおどろいた、札は一枚だ。', '三样货，三个角来。我自己也吓一跳：只要一块。'], doors: [['The hotel', '宿屋', '客栈'], ['The café', '喫茶店', '茶馆'], ['The hospital', '病院', '医院']] },
  { name: ['Market day', '市の日', '集市日'], note: ['Five people in one street. Being slow is also a mistake.', '一つの通りに五人。おそいのも、まちがいのうち。', '五个人挤一条街。慢，也是一种错。'], doors: [['The upper stall', '上の屋台', '上边的摊子'], ['The tailor', '仕立屋', '裁缝'], ['The lower stall', '下の屋台', '下边的摊子'], ['The chapel', '礼拝堂', '小教堂']] },
  { name: ['Coal in the snow', '雪の日の炭', '雪天的炭'], note: ['Those alleys have no other end. Who goes in comes out the same way.', 'あの路地は行き止まり。入った人は同じ道から出てくる。', '那几条是死路，进去的人会原路出来。'], doors: [['The north-west house', '北西の家', '西北那家'], ['The north-east house', '北東の家', '东北那家'], ['The south-west house', '南西の家', '西南那家'], ['The south-east house', '南東の家', '东南那家']] },
  { name: ['One well, three houses', '井戸ひとつ、家三軒', '三家分一口井'], note: ['Full buckets one way, empty hands another. Then share.', '水を持つ人はこちら、手ぶらはあちら。それから分ける。', '拿水的走一边，空手的走一边，然后再分。'], doors: [['The laundry', '洗濯屋', '洗衣铺'], ['The bath', '風呂屋', '澡堂'], ['The gardener', '庭師', '种花的']] },
  { name: ['One oven, three houses', 'かまどひとつ、家三軒', '一炉分三家'], note: ['Two houses are near, one is far. All of them count to five.', '近い家が二軒、遠い家が一軒。どこも五つまで数えて待つ。', '两家近，一家远，可是都要数到五。'], doors: [['The twins', 'ふたご', '双胞胎'], ['The piano teacher', 'ピアノの先生', '教琴的老师'], ['The ferryman', '渡し守', '摆渡的']] },
  { name: ['School is over', '下校の時間', '学校放学'], note: ['One gate, four corners. The children know the way. The grown-ups do not.', '門は一つ、角は四つ。子どもは道を知っている。大人が知らない。', '一个门，四个角。孩子都认得路，是大人不认得。'], doors: [['Family North-West', '北西の一家', '西北角那家'], ['Family North-East', '北東の一家', '东北角那家'], ['Family South-West', '南西の一家', '西南角那家'], ['Family South-East', '南東の一家', '东南角那家']] },
  { name: ['Lamp oil', '灯油の路地', '灯油进巷子'], note: ['I tried this for eleven years. Please do not hurry.', '十一年やってみた。急がなくていい。', '这件我试了十一年。你别着急。'], doors: [['The left lantern', '左の街灯', '左边的路灯'], ['The right lantern', '右の街灯', '右边的路灯'], ['The side gate', '横の門', '侧门']] },
  { name: ['Flowers for the bride', '花嫁に花を', '送新娘的花'], note: ['My own wedding. The flowers came four days later.', '私の結婚式だ。花は四日おくれて来た。', '那是我自己的婚礼。花晚了四天才到。'], doors: [['The church', '教会', '教堂'], ['The bride', '花嫁', '新娘'], ['The bridegroom', '花婿', '新郎'], ['The cook', '料理番', '掌勺的']] },
];
/** What the mayor says in the evening. */
export const MAYOR: T3[] = [
  ['In my day we had one sign. It said STOP. Terrible year.', '昔は札が一枚だけでね。「止まれ」だ。ひどい年だった。', '从前全镇就一块牌子，写着“停”。那一年真难熬。'],
  ['I could tell them myself, but then they’d want it in writing.', '口で言ってもいいが、書いてくれと言われるんだ。', '我也可以亲口说，可他们会让我写下来。'],
  ['The goose does not read. We have agreed not to discuss it.', 'ガチョウは字を読まない。その話はしない約束だ。', '鹅不识字。这事我们说好了不提。'],
  ['Polite, punctual, and completely in the wrong street.', '礼儀正しく、時間どおり、そして通りがまるでちがう。', '有礼貌，守时间，就是整条街都走错了。'],
  ['A sign is never wrong. It is only somewhere else.', '札はまちがえない。立っている場所がちがうだけだ。', '牌子没有错的，只有立错地方的。'],
  ['They walked very well today. I would not change the walking.', '今日はみんなよく歩いた。歩き方は直さなくていい。', '大家今天走得都很好。走路这部分不用改。'],
];
export const PIP: Record<string, T3> = {
  left: ['The sign said left. I went left. It was a lovely day.', '左と書いてあったので、左へ。いい一日でした。', '牌子说往左，我就往左。今天过得真好。'],
  nine: ['Is this the ninth time around? I wasn’t told to count.', '九周目ですか？　数えろとは書いてなかったので。', '第九圈了？牌子没叫我数呀。'],
  none: ['No sign here. How brave of you.', 'ここには札がない。大胆ですね。', '这儿没牌子？您胆子真大。'],
  wait: ['There is somebody in front of me. It does not say what to do then.', '前に人がいます。そのときどうするかは、書いてありません。', '前面有人。这种时候怎么办，牌子上没写。'],
};

/** The twelve things, in the order of their prices. */
export const TOOLS: { id: string; price: number; pic: string; yard?: boolean; name: T3; does: T3 }[] = [
  { id: 'foot', price: 14, pic: 'foot', name: ['Footprint powder', '足あとの粉', '脚印粉'], does: ['Tap somebody and see their whole day.', '人をタップすると、一日の道が見える。', '点一个人，看他一天走过的路。'] },
  { id: 'dial', price: 20, pic: 'dial', name: ['Sundial', '日時計', '日晷'], does: ['Wind the day back to any moment.', '一日のどの時へもまきもどせる。', '倒回一天里的任何一刻。'] },
  { id: 'ghost', price: 24, pic: 'ghost', name: ['Yesterday’s shadow', 'きのうの影', '昨天的影子'], does: ['After a change, faintly shows how they walked before.', '札を直したあと、前の歩き方がうすく見える。', '改了牌子，淡淡显出改之前大家的走法。'] },
  { id: 'greet', price: 28, pic: 'p-6-2110', yard: true, name: ['One who greets', 'あいさつする人', '爱打招呼的人'], does: ['Stops two steps with everybody they meet.', '人に会うたび、二歩ぶん立ち止まる。', '每遇见一个人都停两步。'] },
  { id: 'bell', price: 34, pic: 'ring', name: ['Doorbell', '戸口のベル', '门铃'], does: ['Stops the day when a door first waits in vain.', '戸口がはじめて待たされたとき、一日を止める。', '哪扇门头一次没等到东西，就停在那一刻。'] },
  { id: 'left', price: 38, pic: 'p-11-1110', yard: true, name: ['One who goes backwards', 'さかさまの人', '倒着来的人'], does: ['Turns left at walls instead of right.', '壁では右でなく、左へ曲がる。', '撞了墙不往右，往左转。'] },
  { id: 'num', price: 44, pic: 'num', name: ['Small number', '小さな数字', '小数字'], does: ['“Take turns” shows whose turn is next: 1 straight, 2 turn.', '「かわりばんこ」に次の番が出る。1は直進、2は曲がる。', '“轮着来”上写着下一个轮到谁：1 直走，2 拐弯。'] },
  { id: 'pond', price: 50, pic: 'tile-bridge', yard: true, name: ['Pond and bridge', '池と橋', '池塘和桥'], does: ['Only one at a time on the bridge; the other goes back.', '橋は一人ずつ。会ったら片方が引き返す。', '桥上一次只过一个，碰见了就有一个掉头。'] },
  { id: 'draft', price: 56, pic: 'draft', name: ['Second draft', '二冊目の下書き', '第二本草稿'], does: ['Keep two ways for one business and compare.', '一つの用事に、立て方を二通り残せる。', '同一件事存两种摆法，来回比较。'] },
  { id: 'goose', price: 60, pic: 'goose-10', yard: true, name: ['Goose', 'ガチョウ', '鹅'], does: ['Reads nothing. Everybody makes way.', '字は読まない。みんなが道をゆずる。', '谁的牌子都不看，谁都得让它。'] },
  { id: 'land', price: 66, pic: 'tile-land', yard: true, name: ['New ground', '新しい土地', '新地皮'], does: ['Your own town grows from 7×9 to 9×12.', 'わたしの町が、7×9から9×12へ。', '自己的镇从 7×9 变成 9×12。'] },
  { id: 'hat', price: 72, pic: 'hat-7-2000', yard: true, name: ['The mayor’s hat', '町長の帽子', '镇长的帽子'], does: ['Whoever is near the one who wears it walks the same way.', 'かぶった人の近くでは、みんな同じ向きへ歩く。', '谁戴着它，走近他的人都跟他一个方向。'] },
];
export const TASTES: { id: string; kind: 'roof' | 'tree' | 'lamp'; price: number; name: T3 }[] = [
  { id: 'r0', kind: 'roof', price: 0, name: ['Brick roofs', 'れんがの屋根', '砖红屋顶'] }, { id: 'r1', kind: 'roof', price: 10, name: ['Sweet roofs', 'お菓子の屋根', '糖果屋顶'] }, { id: 'r2', kind: 'roof', price: 12, name: ['Market roofs', '市場の屋根', '集市屋顶'] }, { id: 'r3', kind: 'roof', price: 15, name: ['Harbour roofs', '港の屋根', '港口屋顶'] },
  { id: 't0', kind: 'tree', price: 0, name: ['Green trees', 'みどりの木', '绿树'] }, { id: 't1', kind: 'tree', price: 5, name: ['Cherry trees', '桜の木', '樱花树'] }, { id: 't2', kind: 'tree', price: 8, name: ['Autumn trees', '秋の木', '秋天的树'] },
  { id: 'l0', kind: 'lamp', price: 0, name: ['Yellow lamps', '黄色のあかり', '黄灯'] }, { id: 'l1', kind: 'lamp', price: 6, name: ['Blue lamps', '青いあかり', '蓝灯'] }, { id: 'l2', kind: 'lamp', price: 6, name: ['Pink lamps', '桃色のあかり', '粉灯'] },
];
export const INVITE = 40;

/** Who can move into one's own town, with a habit. The first is Pip. */
export const FOLK: { name: T3; does: T3 }[] = [
  { name: ['Pip', 'まっすぐさん', '阿直'], does: ['Has never once looked back.', '一度もふり返ったことがない。', '从来没有回过头。'] },
  { name: ['Mina', 'ミナ', '米娜'], does: ['Thanks every sign she reads.', '読んだ札にお礼を言う。', '每读一块牌子都说谢谢。'] },
  { name: ['Otto', 'オット', '奥托'], does: ['Carries empty hands as if they were heavy.', '手ぶらでも、重そうに歩く。', '空着手也走得像扛了东西。'] },
  { name: ['Rosa', 'ローザ', '罗莎'], does: ['Counts lamps. Always arrives at six.', 'あかりを数える。いつも六になる。', '爱数灯，数来数去总是六盏。'] },
  { name: ['Old Ben', 'ベンじいさん', '老本'], does: ['Remembers when this corner was a different corner.', 'この角が別の角だったころを覚えている。', '记得这个拐角从前是另一个拐角。'] },
  { name: ['Nuri', 'ヌリ', '努里'], does: ['Smells the bread first, then takes it.', 'まずパンの匂いをかいで、それから持つ。', '先闻一闻面包，再拿。'] },
  { name: ['Goldie', 'きんちゃん', '小金'], does: ['Greets houses.', '家にもあいさつする。', '见了房子也打招呼。'] },
  { name: ['Vera', 'ヴェラ', '薇拉'], does: ['Walks in the exact middle of the road.', '道のちょうど真ん中を歩く。', '走路一定走在路正中间。'] },
  { name: ['Mister Hay', '麦わらさん', '草帽先生'], does: ['Lifts his hat to the evening.', '夕方に帽子をとって一礼する。', '天一黑就脱帽致意。'] },
  { name: ['Lin', 'リン', '小林'], does: ['Reads the back of the sign as well.', '札の裏も読む。', '牌子背面也要看一看。'] },
  { name: ['The postman', '郵便屋さん', '邮差'], does: ['Says he is off duty. Delivers anyway.', '休みだと言いながら届ける。', '说今天休息，照样送。'] },
  { name: ['Contrary Carla', 'さかさのカルラ', '倒倒'], does: ['Puts her left shoe on the right.', '左の靴を右足にはく。', '左脚的鞋穿在右脚上。'] },
  { name: ['Sam', 'サム', '阿山'], does: ['Practises turning at home.', '家でも曲がる練習をしている。', '在家里也练习拐弯。'] },
  { name: ['The cook', '料理番', '掌勺的'], does: ['Tastes the milk on the way. Just a little.', '途中で牛乳の味見をする。ほんの少し。', '半路上尝一口牛奶，只尝一点点。'] },
  { name: ['Jun', 'ジュン', '阿俊'], does: ['Hums a march with only two notes.', '二つの音だけの行進曲を口ずさむ。', '哼一支只有两个音的进行曲。'] },
  { name: ['Fern', 'ファーン', '小蕨'], does: ['Apologises to walls.', '壁にぶつかるとあやまる。', '撞了墙会跟墙道歉。'] },
  { name: ['The night nurse', '夜勤の看護師', '夜班护士'], does: ['Has never seen this town at noon.', 'この町の昼を見たことがない。', '从没见过这镇子的中午。'] },
  { name: ['Baker Bo', 'パン屋のボー', '面包师阿宝'], does: ['Knows every loaf by name.', 'パンのひとつひとつに名前がある。', '每个面包他都取了名字。'] },
  { name: ['The bride', '花嫁', '新娘'], does: ['Still waiting for the flowers. In a good mood.', 'まだ花を待っている。ごきげんで。', '还在等花，心情很好。'] },
  { name: ['The night watchman', '夜回りさん', '打更的'], does: ['Sleeps while walking. Obeys all the same.', '歩きながら眠る。それでも札には従う。', '走着路睡觉，牌子照样照办。'] },
];
export const GOOSE: T3 = ['The goose. It does not read.', 'ガチョウ。字は読まない。', '鹅。不识字。'];

export const HELP: T3[] = [
  ['People walk straight on. At a wall they turn right.\nThey take things at a stall and leave them at the door that wants them.', '人はまっすぐ歩き、壁では右へ曲がる。\n店で品物を取り、ほしがる戸口に置いていく。', '人只会一直往前走，撞墙就往右拐。\n经过摊子就拿一份，走到要它的门口就放下。'],
  ['A sign says who and which way. Drag it onto the road.\nTap a sign to change it. Drag it off to take it down.', '札には「だれが」「どちらへ」。道の上へ引っぱって立てる。\nタップで書きかえ、外へ出せばはずせる。', '牌子写两件事：谁，往哪边。拖到路上立好。\n点牌子可以改，拖出镇外就收回。'],
  ['“Take turns”: the first goes straight, the second turns,\nthe third goes straight again. Everybody counts.', '「かわりばんこ」：一人目はまっすぐ、二人目は曲がり、\n三人目はまたまっすぐ。通った人はみんな数える。', '“轮着来”：头一个直走，第二个拐弯，第三个又直走。\n走过去的人个个都算。'],
  ['Press “Morning” and watch the day.\nWhen every door has its number by evening, all lamps are lit.', '「朝にする」で一日が始まる。\n日暮れまでに数がそろえば、あかりが全部つく。', '按“天亮”，看他们过一天。\n天黑时每扇门的数都够了，灯就全亮。'],
];
