// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Kind, Rule, Why } from './town';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
export type Who = 'aliang' | 'ling' | 'hui';
export interface Words {
  title: string; line: string; start: string; go: string; map: string; shop: string; doors: string; road: string; help: string; close: string; pause: string; resume: string; again: string; out: string; next: string; undo: string;
  houses: Record<Kind, string>; sun: string; day(a: number, b: number): string; night(n: number): string; tonight: string; edge: string; take: string; hands: string; goal: string;
  stands(n: number): string; earns(n: number): string; returns(n: number): string; ready(n: number): string; makes: string; perDay(n: number): string;
  why: Record<Why, string>; noHands: string; drag: string; build: string; flag: string; flagLow: string; flagHit: string; flagMiss: string; gone(n: number): string; three: string; sea: string; fair: string; lastDays(n: number): string; idle: string; enough: string;
  places: [string, string, Who, string][];
  won: string; lost: string; toGo(a: number, b: number): string; flags(a: number, b: number): string; swallowed(n: number): string; late: string; early: string; seals: [string, string, string]; coins: string; newDoor: string;
  wares: Record<'bricks' | 'fame' | 'rope', [string, string]>; maxed: string; lack(n: number): string; shopLine: string; doorsLine: string; doorList: [string, string][]; doorHow: [string, string, string];
  roadLine: string; choose: string; best(n: number): string; stage(n: number): string; rules: Record<Rule, [string, string]>; roadEnd(n: number): string; roadNew: string; record: string; locked: string; backGo: string; backNames: string[]; soils: Record<string, string>; plain: string; ended: [string, string];
  helpLines: string[]; asks(d: number, g: number): string;
}
const L = (s: string): string[][] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()));
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '沙丘在身后', line: '沙来一步，镇子就搬一步，一直搬到看见海。', start: '上路', go: '接着搬', map: '一路的地图', shop: '行装', doors: '十二块门牌', road: '回程', help: '怎么玩', close: '知道了', pause: '歇一歇', resume: '接着搬', again: '再搬一次', out: '回地图', next: '往前走', undo: '退一步',
    houses: { tent: '帐篷', well: '水井', palm: '枣林', kiln: '砖窑', market: '集市', tower: '望塔' }, sun: '太阳下山', day: (a, b) => `第 ${a} 天 / 共 ${b} 天`, night: (n) => `还有 ${n} 天`, tonight: '今晚就没', edge: '沙边', take: '拆', hands: '人手', goal: '路费',
    stands: (n) => `还能站 ${n} 天`, earns: (n) => `还能赚 ${n}`, returns: (n) => `拆回 ${n} 块砖`, ready: (n) => `再等 ${n} 天`, makes: '每天 3 块砖', perDay: (n) => `今天赚 ${n}`,
    why: { far: '这里还盖不到', full: '这格有房子了', sea: '那是海', roof: '下面有旧屋顶，盖不了', pit: '坑里只能盖砖窑', bricks: '砖不够', hands: '今天的人手用完了', twin: '同样的房子不能挨着' }, noHands: '没有人手拆了', drag: '把最后一排拖回砖堆|选中最后一排，按退格拆掉|选中最后一排，按 X 拆掉', build: '从右边拖一栋到空地|按数字选房子，空格盖|肩键选房子，按 A 盖', flag: '沙旗：今晚一半可能多走一步', flagLow: '沙旗：今晚四分之一可能多走一步', flagHit: '沙多走了一步', flagMiss: '沙旗竖了，沙没多走', gone: (n) => `沙吞掉 ${n} 栋`, three: '明晚沙就来，可是一天只拆得了两栋', sea: '东边是海了，没有新地', fair: '驼队今天来，集市多赚一半', lastDays: (n) => `还剩 ${n} 天，新盖的要来不及赚了`, idle: '点太阳，过一天', enough: '路费够了，走到最后一天就能上路',
    places: L(`盐壳滩|三顶帐篷都在沙边，人手只有两份。|aliang|这块砖盖过四次房了，它比我会盖。
      旧水道|第二排有旧渠，水井盖在上面当天就能用。|hui|我说可能，是可能！
      枣林谷|绿的是肥土，枣树在那里少等一天。|ling|枣子熟了再叫我。没熟，别叫。
      窑坑|两个坑里只能盖砖窑。砖窑不赚钱，出砖。|aliang|拆早了心疼，拆晚了连心疼的东西都没有。
      风口|沙两天就走一步，房子最多站八天。|hui|昨晚它踩到我的凳子了。
      大集|第 10 天和第 20 天驼队来，集市多赚一半。|ling|我只问一句：今天有集吗？
      塔影|能盖望塔了。一栋要三个人，要大半的砖。|aliang|门朝东开，省得回头。
      埋城|地里露出旧城的屋顶，那几格不能盖。|hui|底下也有人住过。我敲了，没人应。
      白沙坡|地最干净，风最多。留一个闲着的人。|hui|今天没有旗。我看了三遍。
      看得见海|最后四天，东边就是海，没有新地了。|ling|海那边的人也用砖吗？`) as [string, string, Who, string][],
    won: '装好了，走吧', lost: '钱不够过路，砖还在', toGo: (a, b) => `赚了 ${a}，路费 ${b}`, flags: (a, b) => (a ? `沙旗竖了 ${a} 次，中了 ${b} 次` : '一次沙旗也没竖'), swallowed: (n) => (n ? `被沙吞掉 ${n} 栋` : '一栋也没被吞'), late: '拆晚了', early: '拆早了', seals: ['路费够了', '一栋没丢', '只用三种'], coins: '钱币', newDoor: '多了一块门牌',
    wares: { bricks: ['多带的砖', '开局多六块'], fame: ['好名声', '每栋多赚百分之八'], rope: ['粗绳', '拆房拿回更多的砖'] }, maxed: '买齐了', lack: (n) => `还差 ${n} 枚`, shopLine: '买了的东西，到哪里都带着。', doorsLine: '一路搬到海边的人家，在这里有自己的门。', doorList: L(`磨刀的老安|门口还是那块磨石
      四姐妹|四把椅子，三把有靠背
      修钟的|钟都停在上路那天
      养鸽子的|鸽子比他先到
      说书的|讲的还是那座沙丘
      双胞胎|一人半扇门
      卖盐的|不卖了，海里有
      老校长|黑板是一扇旧门
      做鼓的|天黑以后不敲
      种枣的|带来一棵，活了
      阿梁家|这回门朝西开
      小灰|旗杆拿来晾衣服`) as [string, string][], doorHow: ['在一处地方一栋也不丢', '在望塔被吞的前一晚拆下来', '回程走过三处'],
    roadLine: '沙丘换到东边，这回往西走。每处都不一样，每三处加一条镇规，走到路费不够为止。', choose: '带一条镇规上路', best: (n) => `最远 ${n} 处`, stage: (n) => `回程第 ${n} 处`, rules: { edge: ['沙边三倍', '沙边的收入是三倍，拆只还六成'], crew: ['多一份人', '每天多一份人手，沙旗也多一成'], mixed: ['不许成双', '同样的房子不能挨着，挨着的不同房子各多赚 1'], early: ['快枣贵砖', '枣林只等两天，集市和望塔贵六块砖'], loaded: ['满车上路', '开局多二十四块砖，拆房少还一点'], banner: ['天天有旗', '天天竖沙旗，只有四分之一会多走'] }, roadEnd: (n) => `走过 ${n} 处`, roadNew: '新的回程', record: '这是走得最远的一次', locked: '到了海边就能往回走', backGo: '往回走', backNames: ['倒着的影子', '借来的井', '没有名字的坡', '两棵树', '风的后门', '干河口', '石头排队', '旧营火', '长草的墙', '半座桥'], soils: { canal: '第二排有旧渠，水井不用等。', fat: '绿的是肥土，枣树少等一天。', pit: '坑里只能盖砖窑。', roofs: '露出旧屋顶的地方不能盖。', fair: '第 8 天和第 16 天驼队来。' }, plain: '地很干净，随便盖。', ended: ['听见水了', '砖洗一洗，还能盖。'],
    helpLines: ['镇子只有四列地。最西边那列叫沙边，赚两倍；第二列赚一点四倍。', '沙丘隔几天往东走一步，沙边上还站着的房子就没了，一块砖也不剩。', '拆一栋用一份人手，能拿回大半的砖。盖房用的人手写在牌子上。', '竖起沙旗的那一晚，沙可能多走一步。拆还是赌，你来定。', '走到最后一天，赚够路费就能上路。当天做错了可以退。'], asks: (d, g) => `${d} 天里赚够 ${g}`,
  },
  ja: {
    title: '砂丘が追ってくる', line: '町ごと引っ越し、海が見えるまで。', start: '出発', go: 'つづきから', map: '道の地図', shop: '荷じたく', doors: '十二の表札', road: '帰り道', help: 'あそびかた', close: 'わかった', pause: 'ひと休み', resume: 'つづける', again: 'もう一度、引っ越し', out: '地図へ', next: '先へ進む', undo: 'ひとつ戻す',
    houses: { tent: 'テント', well: '井戸', palm: 'ナツメ林', kiln: 'レンガ窯', market: '市場', tower: '望楼' }, sun: '日を暮れさせる', day: (a, b) => `${a}日目 / ${b}日`, night: (n) => `あと${n}日`, tonight: '今夜消える', edge: '砂ぎわ', take: 'こわす', hands: '人手', goal: '路銀',
    stands: (n) => `あと${n}日立つ`, earns: (n) => `あと${n}かせぐ`, returns: (n) => `レンガ${n}こ戻る`, ready: (n) => `あと${n}日で完成`, makes: '毎日レンガ3こ', perDay: (n) => `今日 ${n}`,
    why: { far: 'まだ届かない土地', full: 'もう家がある', sea: 'そこは海', roof: '下に古い屋根がある', pit: '穴にはレンガ窯だけ', bricks: 'レンガがたりない', hands: '今日の人手はもうない', twin: '同じ家は並べられない' }, noHands: 'こわす人手がない', drag: 'いちばん後ろの家をレンガに戻そう|いちばん後ろの家を選んで Backspace|いちばん後ろの家を選んで X', build: '右から空き地へ引っぱって建てよう|数字で選んでスペースで建てる|肩ボタンで選んで A で建てる', flag: '砂の旗。今夜は半々で一歩多い', flagLow: '砂の旗。今夜は四分の一で一歩多い', flagHit: '砂が一歩多く来た', flagMiss: '旗は立ったが、砂は来なかった', gone: (n) => `砂に${n}軒のまれた`, three: '砂は明日の夜。こわせるのは一日二軒だけ', sea: '東は海。新しい土地はもうない', fair: '今日は隊商の日。市場は五割増し', lastDays: (n) => `のこり${n}日。建ててももう間に合わない`, idle: '太陽を押して一日進める', enough: '路銀はたまった。最後の日に出発だ',
    places: L(`塩の浜|テント三つが砂ぎわに。人手は二人だけ。|aliang|このレンガ、もう四軒目だ。おれより慣れてる。
      古い水路|二段目は昔の水路。井戸はその日から使える。|hui|かもって言ったよ、かもって！
      ナツメ谷|緑の所は肥えた土。ナツメが一日早い。|ling|実ったら呼んで。まだなら呼ばないで。
      窯の穴|二つの穴にはレンガ窯だけ。お金でなくレンガが出る。|aliang|早いと惜しい。遅いと、惜しむ物もない。
      風の口|砂は二日で一歩。家は長くて八日。|hui|ゆうべ、ぼくの椅子を踏んでった。
      大市|10日目と20日目に隊商が来て、市場は五割増し。|ling|ひとつだけ。今日、市は立つの？
      塔の影|望楼が建てられる。人手は三人、レンガも山ほど。|aliang|戸は東向き。ふり返らずにすむ。
      埋もれた町|古い屋根がのぞく所には建てられない。|hui|下にも人がいたんだ。たたいたけど、返事なし。
      白い砂の坂|土地はきれい、風はいちばん多い。一人は空けておこう。|hui|今日は旗なし。三回見た。
      海が見える|最後の四日、東はもう海。新しい土地はない。|ling|海の人もレンガを使うのかい。`) as [string, string, Who, string][],
    won: '荷づくり完了。行こう', lost: '路銀が足りない。レンガはある', toGo: (a, b) => `かせぎ ${a} / 路銀 ${b}`, flags: (a, b) => (a ? `旗は${a}回、当たりは${b}回` : '旗は一度も立たなかった'), swallowed: (n) => (n ? `砂にのまれた家 ${n}軒` : '一軒ものまれなかった'), late: '遅すぎた', early: '早すぎた', seals: ['路銀が足りた', '一軒もなくさず', '三種類だけで'], coins: '硬貨', newDoor: '表札がひとつふえた',
    wares: { bricks: ['レンガの予備', 'はじめに六こ多い'], fame: ['いい評判', 'かせぎが八分ふえる'], rope: ['太い綱', 'こわした時に多く戻る'] }, maxed: 'そろった', lack: (n) => `あと${n}枚`, shopLine: '買った物は、どこへ行っても持っていける。', doorsLine: '海まで来た家には、自分の戸口がある。', doorList: L(`研ぎ屋の安さん|戸口には同じ砥石
      四人姉妹|椅子は四つ、背もたれは三つ
      時計直し|どれも出発の日で止まっている
      鳩飼い|鳩のほうが先に着いた
      語り部|話はやっぱりあの砂丘
      ふたご|戸を半分ずつ
      塩売り|やめた。海にある
      老校長|黒板は古い戸板
      太鼓作り|日が暮れたらたたかない
      ナツメ作り|一本持ってきて、根づいた
      アーリャンの家|今度の戸は西向き
      シャオホイ|旗竿は物干しになった`) as [string, string][], doorHow: ['ひとつの土地で一軒もなくさない', 'のまれる前の夜に望楼をこわす', '帰り道を三か所歩く'],
    roadLine: '砂丘は東へまわり、今度は西へ。土地は毎回ちがい、三か所ごとに町のきまりがふえる。路銀が足りなくなるまで歩く。', choose: '町のきまりをひとつ持っていく', best: (n) => `最長 ${n}か所`, stage: (n) => `帰り道 ${n}か所目`, rules: { edge: ['砂ぎわ三倍', '砂ぎわのかせぎは三倍、こわすと六割しか戻らない'], crew: ['人手ひとり', '人手が一人多く、旗も一割ふえる'], mixed: ['同じ家は離して', '同じ家は並べない。ちがう隣ひとつにつき 1 多くかせぐ'], early: ['早いナツメ', 'ナツメは二日、市場と望楼はレンガ六こ高い'], loaded: ['荷馬車いっぱい', 'レンガ二十四こ多く、戻りは少しへる'], banner: ['毎日が旗', '旗は毎日立つが、当たりは四分の一'] }, roadEnd: (n) => `${n}か所歩いた`, roadNew: '新しい帰り道', record: 'いちばん遠くまで来た', locked: '海に着いたら帰り道が開く', backGo: '帰り道へ', backNames: ['さかさの影', '借りた井戸', '名のない坂', '二本の木', '風の裏口', '涸れた河口', '並ぶ石', '古いたき火', '草の壁', '半分の橋'], soils: { canal: '二段目は水路。井戸は待たない。', fat: '緑は肥えた土。ナツメが一日早い。', pit: '穴にはレンガ窯だけ。', roofs: '古い屋根の所には建てられない。', fair: '8日目と16日目に隊商が来る。' }, plain: 'きれいな土地。どこでも建つ。', ended: ['水の音がする', 'レンガは洗えば、また使える。'],
    helpLines: ['町の土地は四列だけ。西のはしが「砂ぎわ」で、かせぎは二倍。二列目は一・四倍。', '砂丘は何日かごとに東へ一歩。砂ぎわに残った家は、レンガ一つ残さず消える。', '一軒こわすのに人手ひとり。レンガは大部分戻る。建てる人手は札に書いてある。', '砂の旗が立った夜は、一歩多く来るかもしれない。こわすか、賭けるか。', '最後の日までに路銀がたまれば先へ進める。その日のうちなら戻せる。'], asks: (d, g) => `${d}日で ${g} かせぐ`,
  },
  en: {
    title: 'The Dune Behind Us', line: 'Take down the last house, build the first one, and roll the whole town to the sea.', start: 'Set out', go: 'Carry on', map: 'Map of the road', shop: 'Packing', doors: 'Twelve doors', road: 'The road back', help: 'How to play', close: 'Got it', pause: 'A short rest', resume: 'Carry on', again: 'Move again', out: 'To the map', next: 'On we go', undo: 'Take back',
    houses: { tent: 'Tent', well: 'Well', palm: 'Date grove', kiln: 'Brick kiln', market: 'Market', tower: 'Tower' }, sun: 'Let the sun set', day: (a, b) => `Day ${a} of ${b}`, night: (n) => `${n} days`, tonight: 'tonight', edge: 'Edge', take: 'Take down', hands: 'Hands', goal: 'Toll',
    stands: (n) => `Stands ${n} more day${n === 1 ? '' : 's'}`, earns: (n) => `Can still earn ${n}`, returns: (n) => `Gives back ${n} bricks`, ready: (n) => `Ready in ${n} day${n === 1 ? '' : 's'}`, makes: '3 bricks a day', perDay: (n) => `Today ${n}`,
    why: { far: 'Out of reach for now', full: 'There is a house here', sea: 'That is the sea', roof: 'An old roof is under here', pit: 'Only a kiln fits the pit', bricks: 'Not enough bricks', hands: 'No hands left today', twin: 'Two alike cannot be neighbours' }, noHands: 'No hands left to take it down', drag: 'Drag the last house back to bricks|Pick the last house, Backspace takes it down|Pick the last house, X takes it down', build: 'Drag a house from the right to free ground|Number keys pick, Space builds|Shoulder buttons pick, A builds', flag: 'Sand flag: it may take two steps tonight', flagLow: 'Sand flag: one in four for an extra step', flagHit: 'The dune took an extra step', flagMiss: 'The flag was up, the dune was not', gone: (n) => `The sand took ${n}`, three: 'The sand comes tomorrow night, and two hands take down two', sea: 'East is the sea now. No new ground', fair: 'The caravan is here. Markets earn half more', lastDays: (n) => `${n} days left. New houses will hardly pay`, idle: 'Tap the sun to end the day', enough: 'The toll is in. You leave on the last day',
    places: L(`Salt Flats|Three tents stand on the edge, and you have two hands a day.|aliang|This brick's on its fourth house. It knows more than I do.
      Old Canal|The second row is an old canal. Wells there work the same day.|hui|I said maybe. Maybe!
      Date Valley|Green ground is rich. Dates are ready a day sooner.|ling|Call me when they're ripe. Not before.
      Kiln Pits|Only kilns fit the two pits. They make bricks, not money.|aliang|Too soon hurts. Too late leaves nothing to hurt over.
      The Windgap|The sand steps every two days. Eight days is the longest life.|hui|It stepped on my stool last night.
      Great Market|The caravan comes on day 10 and 20. Markets earn half more.|ling|One question. Is there a market today?
      Tower Shade|Towers now. Three hands, and most of your bricks.|aliang|Door to the east. Saves looking back.
      Buried Town|Old roofs stick out of the ground. No building there.|hui|People lived down there. I knocked. Nobody.
      White Slope|The cleanest ground and the most wind. Keep one hand free.|hui|No flag today. I looked three times.
      Sight of the Sea|For the last four days, east is the sea. No new ground.|ling|Do sea folk use bricks?`) as [string, string, Who, string][],
    won: 'All packed. On we go', lost: 'Short of toll, not of bricks', toGo: (a, b) => `Earned ${a}, toll ${b}`, flags: (a, b) => (a ? `Flag up ${a} times, right ${b} times` : 'The flag never went up'), swallowed: (n) => (n ? `${n} lost to the sand` : 'Nothing lost to the sand'), late: 'Too late', early: 'Too soon', seals: ['Toll paid', 'None lost', 'Three kinds only'], coins: 'Coins', newDoor: 'A new door by the sea',
    wares: { bricks: ['Spare bricks', 'Start with six more'], fame: ['A good name', 'Everything earns 8% more'], rope: ['Thick rope', 'Taking down returns more bricks'] }, maxed: 'All there', lack: (n) => `${n} more needed`, shopLine: 'Whatever you buy goes along to every place.', doorsLine: 'Every family that made it to the sea has a door here.', doorList: L(`An the grinder|The same grindstone by the door
      Four sisters|Four chairs, three with backs
      The clock mender|All stopped on the day we left
      The pigeon man|The pigeons were here first
      The storyteller|Still telling the one about the dune
      The twins|Half a door each
      The salt seller|Retired. The sea has plenty
      The old teacher|His blackboard is a door
      The drum maker|Never plays after dark
      The date grower|Brought one tree. It took
      Aliang's place|This time the door faces west
      Xiao Hui|The flagpole dries the laundry`) as [string, string][], doorHow: ['Lose no house in one place', 'Take down a tower on its last night', 'Walk three places of the road back'],
    roadLine: 'The dune moves to the east and you walk west. Every place is new, every third adds a town rule, and it goes on until a toll is too much.', choose: 'Take one town rule along', best: (n) => `Farthest ${n}`, stage: (n) => `Road back, place ${n}`, rules: { edge: ['Triple edge', 'The edge pays three times, taking down returns only 60%'], crew: ['One more hand', 'One more hand a day, a tenth more flags'], mixed: ['No twins', 'Two alike cannot be neighbours. Each different neighbour adds 1'], early: ['Quick dates', 'Dates need two days, markets and towers cost six more'], loaded: ['Full cart', 'Start with 24 more bricks, taking down returns a little less'], banner: ['Flag every day', 'The flag is always up, one in four comes true'] }, roadEnd: (n) => `${n} places walked`, roadNew: 'A new road back', record: 'The farthest so far', locked: 'Opens when you reach the sea', backGo: 'Walk back', backNames: ['Backward Shade', 'Borrowed Well', 'Slope Without a Name', 'Two Trees', "Wind's Back Door", 'Dry Mouth', 'Stones in Line', 'Old Campfire', 'Grass Wall', 'Half a Bridge'], soils: { canal: 'Wells on the canal row work at once.', fat: 'Dates on green ground are a day sooner.', pit: 'Only kilns fit the pits.', roofs: 'No building on old roofs.', fair: 'The caravan comes on day 8 and 16.' }, plain: 'Clean ground. Build where you like.', ended: ['You can hear water', 'Rinse the bricks. They still build.'],
    helpLines: ['The town has four columns. The west one is the edge and pays double; the second pays 1.4 times.', 'Every few days the dune steps east. Houses still on the edge are gone, bricks and all.', 'Taking one down needs one hand and returns most of its bricks. The cards show how many hands building takes.', 'On a night with the sand flag, the dune may take an extra step. Take down or bet, you decide.', 'Earn the toll by the last day and you move on. Until sunset you can take things back.'], asks: (d, g) => `Earn ${g} in ${d} days`,
  },
};
