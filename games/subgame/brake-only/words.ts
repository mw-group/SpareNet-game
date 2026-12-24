// All words of the game in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Item } from './days';
import type { Kind } from './lift';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
/** A text may hold three: for a finger | for mouse and keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }
export interface Words {
  title: string[]; line: string; start: string; go: string; panel: string; help: string; close: string; pause: string; resume: string; restart: string; home: string; music: string; on: string; off: string;
  bGo: string; bStop: string; bWater: string; bDoor: string; bAgain: string;
  day: (n: number) => string; names: string[]; intro: string[]; goal: (n: number, s: number) => string;
  tGo: string; tStop: string; tDoor: string; tBoth: string; tWater: string; tWater2: string; still: string; tSoft: string; tHelp: string; tHalf: string; tBlind: string;
  won: string; lost: string; again: string; next: string; came: (n: number, q: number) => string; marks: string[]; water: (n: number, par: number) => string; dry: (n: number) => string; tips: (n: number) => string; left: (n: number) => string; win: string[]; lose: string[]; buyNow: string;
  shop: string; items: Record<Item, [string, string]>; full: string; poor: string; shut: string;
  long: string; longLine: string; longEnd: string; served: (n: number) => string; record: string; bestIs: (n: number) => string; gone: (n: number) => string;
  riddle: string; riddleLine: string; stops: (n: number) => string; least: (n: number) => string; solved: string; stuck: string; best: string;
  photo: string; photoLine: string; rides: (n: number) => string; people: Record<Kind, [string, string]>; opened: string; endTitle: string; endLine: string; helpLines: string[];
}
const ZH: Words = {
  title: ['只有刹车', '的电梯'], line: '没有马达，只有轻的人、重的人和一根绳。', start: '开张', go: '接着开', panel: '楼层按钮', help: '怎么玩', close: '知道了', pause: '歇一会儿', resume: '接着开', restart: '今天重来', home: '回到首页', music: '音乐', on: '开', off: '关',
  bGo: '按住松刹车', bStop: '松手就刹住', bWater: '加水', bDoor: '开门', bAgain: '重来',
  day: (n) => `第 ${n} 天`, names: ['开张', '雨天', '搬家', '六层楼', '下班', '送牛奶', '八层楼', '气球店', '体检日', '猫也要坐', '十层楼', '屋顶的烟花'],
  intro: ['重的那边往下，轻的那边往上。', '不够重？给高的那边加水。', '钢琴老师一百八，坐上来能省一桶水。', '六层楼，中途停一停也划算。', '大家都从一楼回家，另一边要先放空。', '有牛奶的时候，别开太快再刹。', '八层楼。看清两边谁重。', '拿气球的人，会让这一边变轻。', '今天不报体重，看指针往哪边歪。', '猫不肯和狗坐同一边。', '十层楼跑得快，刹车要早一点。', '都要上屋顶。下来拿汽水的人，正好拉他们。'], goal: (n, s) => `${s} 秒里送到 ${n} 位`,
  tGo: '按住大按钮，松开刹车|按住空格，松开刹车|按住 A，松开刹车', tStop: '到了就松手，电梯会刹住', tDoor: '点“开门”，两边一起开|按 E 开门，两边一起开|按 Y 开门，两边一起开', tBoth: '一趟，两边都送到了', tWater: '按住“加水”，高的那边会变重|按住 W 加水，高的那边会变重|按住 X 加水，高的那边会变重', tWater2: '水够了，松开刹车就走', still: '两边差不多重，动不了', tSoft: '刹得太急，牛奶洒了', tHelp: '钢琴老师先坐好了，等你用他', tHalf: '停偏了一点，正在慢慢对齐', tBlind: '指针歪向重的那边',
  won: '都到家了', lost: '剩下的走楼梯了', again: '再开一天', next: '明天', came: (n, q) => `送到 ${n} 位，要 ${q} 位`, marks: ['送够了', '没人走楼梯', '省水'], water: (n, par) => `用了 ${n} 桶水（${par} 桶以内）`, dry: (n) => `${n} 位没用水就到了`, tips: (n) => `小费 +${n}`, left: (n) => `${n} 位走了楼梯`,
  win: ['您几楼？正好，您太正好了。', '嗯。今天没听见有人抱怨。', '这趟不用水！'], lose: ['别动，您一动我就得重算。', '水声小一点，楼下在睡觉。', '先看两边谁重，再松刹车。'], buyNow: '小费够买新东西了',
  shop: '工具间', items: { pipe: ['粗水管', '水来得更快'], seat: ['座位', '每边多坐一位'], brake: ['好刹车', '停得更短'], door: ['快门', '上下客更快'] }, full: '最好了', poor: '小费还不够', shut: '先开完前一天',
  long: '不打烊', longLine: '走掉六位就关门', longEnd: '关门了', served: (n) => `送了 ${n} 位`, record: '这是最多的一次', bestIs: (n) => `最多 ${n} 位`, gone: (n) => `走了 ${n} / 6`,
  riddle: '旱天', riddleLine: '一滴水也没有，只有人的重量。慢慢想。', stops: (n) => `停了 ${n} 次`, least: (n) => `最少 ${n} 次`, solved: '一滴水都没用', stuck: '两边一样重，走不了了。再来一次？', best: '停得最少',
  photo: '楼里的合影', photoLine: '坐满五次，就和你熟了', rides: (n) => `坐过 ${n} 次`, people: { student: ['学生', '三个人挤一挤，正好一百五。'], lady: ['邻居阿姨', '我没提东西，是真的。'], man: ['邻居叔叔', '电梯没停过，是我停过。'], baker: ['面包师', '我下楼，面包上楼。'], grandpa: ['老爷爷', '以前这儿只有楼梯。'], piano: ['钢琴老师', '升半层？那就是半个音。'], milk: ['牛奶工', '慢一点，它还没睡醒。'], balloon: ['气球店员', '别放我手，我会上去。'], traveler: ['旅客', '箱子里？石头，朋友送的。'], cat: ['楼梯', '（它终于自己按了门。）'], dog: ['豆包', '汪。（一楼到了。）'], landlady: ['房东太太', '我没胖，是包重。'] }, opened: '新开了', endTitle: '烟花看完了', endLine: '十二天，一栋楼的人都认得你了。“不打烊”和“旱天”开了，在楼层按钮的下面。',
  helpLines: ['两个轿厢挂在一根绳上。重的往下，轻的往上。', '按住大按钮就走，松手就刹住。走得越快，停得越远。', '停稳了再开门。到了的人下，等着的人上。', '高的那边可以加水变重。低的那边一停下，水就放光。', '人头上的数字是要去的楼层，脚下是多重。'],
};
const JA: Words = {
  title: ['ブレーキだけの', 'エレベーター'], line: '動かすのは、乗ってる人の重さ。止めるのは、あなた。', start: '営業開始', go: 'つづける', panel: '階のボタン', help: 'あそびかた', close: 'わかった', pause: 'ひと休み', resume: 'つづける', restart: '今日をやり直す', home: '表紙へ', music: '音楽', on: 'あり', off: 'なし',
  bGo: '押すと動く', bStop: 'はなすと止まる', bWater: '水を足す', bDoor: 'ドア', bAgain: 'やり直す',
  day: (n) => `${n}日目`, names: ['営業開始', '雨の日', '引っ越し', '六階建て', '帰り道', '牛乳の日', '八階建て', '風船屋さん', '健康診断', '猫も乗りたい', '十階建て', '屋上の花火'],
  intro: ['重いほうが下がり、軽いほうが上がります。', '重さが足りないときは、上のかごに水。', 'ピアノの先生は180キロ。水が一杯ぶん浮きます。', '六階建て。途中で止まるのも得です。', 'みんな一階から帰ってきます。片方は空けておこう。', '牛乳があるときは、速いまま止めないで。', '八階建て。どちらが重いか、よく見て。', '風船を持った人が乗ると、軽くなります。', '今日は体重が見えません。針の向きを見て。', '猫は犬と同じかごに乗りません。', '十階建ては速い。ブレーキは早めに。', 'みんな屋上へ。飲み物を取りに下りる人が、引き上げてくれます。'], goal: (n, s) => `${s}秒で${n}人`,
  tGo: '大きいボタンを押すと、ブレーキがはなれる|スペースを押すと、ブレーキがはなれる|Aを押すと、ブレーキがはなれる', tStop: '着いたら、はなす。それで止まる', tDoor: '「ドア」で両方ひらく|Eで両方のドアがひらく|Yで両方のドアがひらく', tBoth: '一回で、両方とも着いた', tWater: '「水を足す」を押すと、上のかごが重くなる|Wを押すと、上のかごに水が入る|Xを押すと、上のかごに水が入る', tWater2: '重くなった。ブレーキをはなそう', still: 'ほとんど同じ重さ。動かない', tSoft: '急に止めて、牛乳がこぼれた', tHelp: 'ピアノの先生が先に乗ってくれました', tHalf: '少しずれた。ゆっくり合わせ中', tBlind: '針は、重いほうへ傾く',
  won: 'みんな着いた', lost: '残りは階段で帰った', again: 'もう一日', next: '次の日', came: (n, q) => `${n}人着いた（目標${q}人）`, marks: ['足りた', '階段はゼロ', '水を節約'], water: (n, par) => `水 ${n}杯（${par}杯まで）`, dry: (n) => `水なしで着いた人 ${n}人`, tips: (n) => `心づけ +${n}`, left: (n) => `階段で行った人 ${n}人`,
  win: ['何階ですか。……ちょうどいい。ほんとに。', 'ふうん。今日は苦情がなかったわ。', '今の、水なし！'], lose: ['動かないで。計算が狂います。', '水、静かにね。下で寝てるから。', '先に重いほうを見て、それからはなす。'], buyNow: '心づけで何か買えます',
  shop: '道具部屋', items: { pipe: ['太い管', '水が速く入る'], seat: ['座席', '一人多く乗れる'], brake: ['ブレーキ', '短く止まる'], door: ['速いドア', '乗り降りが速い'] }, full: '一級品', poor: '心づけが足りない', shut: '前の日を先に',
  long: '年中無休', longLine: '六人が階段へ行ったら、閉店', longEnd: '閉店しました', served: (n) => `${n}人`, record: 'いままででいちばん', bestIs: (n) => `最高 ${n}人`, gone: (n) => `階段へ ${n} / 6`,
  riddle: '日照りの日', riddleLine: '水は一滴もなし。人の重さだけで、ゆっくり考えて。', stops: (n) => `止まった数 ${n}`, least: (n) => `最少 ${n}`, solved: '一滴も使わなかった', stuck: '同じ重さで、もう動かない。やり直す？', best: '最少で解けた',
  photo: 'みんなの写真', photoLine: '五回乗ると、顔なじみ', rides: (n) => `${n}回`, people: { student: ['学生', '三人で百五十キロ、ちょうどでしょ。'], lady: ['おとなりさん', '荷物はないの。ほんとよ。'], man: ['ご近所さん', '止まったのは、私の時計のほう。'], baker: ['パン屋', '私は下へ、パンは上へ。'], grandpa: ['おじいさん', '昔はここ、階段しかなくてな。'], piano: ['ピアノの先生', '半階ずれた？ じゃあ半音ね。'], milk: ['牛乳屋', 'そっとね。まだ寝てるから。'], balloon: ['風船屋', '手をはなすと、上がっちゃう。'], traveler: ['旅の人', '中身？ 石です。もらったので。'], cat: ['かいだん', '（とうとう自分でドアを押した。）'], dog: ['まめ', 'ワン。（一階です。）'], landlady: ['大家さん', '太ってないわよ。荷物が重いの。'] }, opened: 'ひらきました', endTitle: '花火が終わった', endLine: '十二日で、建物じゅうの人があなたを覚えました。「年中無休」と「日照りの日」がひらいています。階のボタンの下へどうぞ。',
  helpLines: ['二つのかごは、一本の綱の両はし。重いほうが下がります。', '大きいボタンを押すと動き、はなすと止まります。速いほど、止まるまでが長い。', '止まってからドアを。着いた人が降りて、待っていた人が乗ります。', '上のかごには水を足せます。下のかごは、止まると水が抜けます。', '数字の札は行き先の階。足もとの数は体重です。'],
};
const EN: Words = {
  title: ['Brake', 'Only'], line: 'No motor. Heavy goes down, light goes up, and you decide when to stop.', start: 'Open up', go: 'Carry on', panel: 'Floor buttons', help: 'How to play', close: 'Got it', pause: 'Short break', resume: 'Carry on', restart: 'Start today over', home: 'Main page', music: 'Music', on: 'on', off: 'off',
  bGo: 'Hold to run', bStop: 'Let go to stop', bWater: 'Water', bDoor: 'Doors', bAgain: 'Restart',
  day: (n) => `Day ${n}`, names: ['Opening day', 'Rain', 'Moving in', 'Six floors', 'Home time', 'Milk round', 'Eight floors', 'Balloons', 'Check-up day', 'The cat rides too', 'Ten floors', 'Rooftop fireworks'],
  intro: ['The heavy car sinks, the light one rises.', 'Not heavy enough? Pour water into the higher car.', 'The piano teacher weighs 180. That saves you water.', 'Six floors. A stop on the way can pay off.', 'Everybody comes home from the first floor.', 'Milk on board? Slow down before you brake.', 'Eight floors. Check which side is heavier.', 'Somebody with balloons makes a car lighter.', 'No weights today. Watch the needle.', 'The cat will not share a car with a dog.', 'Ten floors run fast. Brake early.', 'All want the roof. Those coming down for soda will pull them up.'], goal: (n, s) => `${n} people in ${s} seconds`,
  tGo: 'Hold the big button to let the brake go|Hold Space to let the brake go|Hold A to let the brake go', tStop: 'Let go when you are there. The brake bites', tDoor: 'Tap Doors. Both cars open|Press E. Both cars open|Press Y. Both cars open', tBoth: 'One run, two people home', tWater: 'Hold Water. The higher car gets heavier|Hold W. The higher car gets heavier|Hold X. The higher car gets heavier', tWater2: 'Heavy enough. Let the brake go', still: 'Both sides weigh about the same', tSoft: 'Too sudden. The milk went over', tHelp: 'The piano teacher is seated and waiting for you', tHalf: 'A bit off. Lining up slowly', tBlind: 'The needle leans to the heavy side',
  won: "Everybody's home", lost: 'The rest took the stairs', again: 'One more day', next: 'Tomorrow', came: (n, q) => `${n} got there, ${q} needed`, marks: ['Enough', 'No stairs', 'Little water'], water: (n, par) => `${n} buckets (${par} or fewer)`, dry: (n) => `${n} rode without water`, tips: (n) => `Tips +${n}`, left: (n) => (n === 1 ? '1 took the stairs' : `${n} took the stairs`),
  win: ["Which floor? Oh, perfect. You're perfect.", 'Hm. No complaints today.', 'No water that time!'], lose: ["Please don't move. I'd have to add it all up again.", 'Quieter with that water. People are asleep.', 'First see who is heavier. Then let go.'], buyNow: 'Your tips will buy something',
  shop: 'Tool room', items: { pipe: ['Wider pipe', 'Faster water'], seat: ['Seat', 'One more in each'], brake: ['Brake', 'Stops shorter'], door: ['Quick doors', 'Faster boarding'] }, full: 'Best there is', poor: 'Not enough tips yet', shut: 'Finish the day before',
  long: 'Never closed', longLine: 'Six on the stairs and we close', longEnd: 'Closed after all', served: (n) => `${n} people`, record: 'Your most so far', bestIs: (n) => `Best: ${n}`, gone: (n) => `Stairs ${n} / 6`,
  riddle: 'Dry days', riddleLine: 'Not a drop of water, only what people weigh. Take your time.', stops: (n) => `Stops: ${n}`, least: (n) => `Fewest: ${n}`, solved: 'Not a drop used', stuck: 'Same weight on both sides. Start over?', best: 'Fewest stops',
  photo: 'House photo', photoLine: 'Five rides and you are friends', rides: (n) => (n === 1 ? '1 ride' : `${n} rides`), people: { student: ['Students', 'Three of us make one-fifty. Handy, right?'], lady: ['Neighbour', "I'm not carrying anything. Honest."], man: ['Neighbour', 'The lift never stopped. My watch did.'], baker: ['Baker', 'I go down, the bread goes up.'], grandpa: ['Grandpa', 'It used to be all stairs here.'], piano: ['Piano teacher', "Half a floor off? That's a semitone."], milk: ['Milkman', 'Gently. It is still asleep.'], balloon: ['Balloon seller', 'Let go of me and up I go.'], traveler: ['Traveller', 'In the case? Rocks. A present.'], cat: ['Stairs', '(She pressed the door button herself.)'], dog: ['Bean', 'Woof. (First floor.)'], landlady: ['Landlady', "I'm not heavy. It's the bag."] }, opened: 'Now open', endTitle: 'The fireworks are over', endLine: 'Twelve days, and the whole house knows you. "Never closed" and "Dry days" are open now, below the floor buttons.',
  helpLines: ['Two cars hang on one cable. The heavy one sinks, the light one rises.', 'Hold the big button to run, let go to brake. The faster you go, the longer it takes to stop.', 'Open the doors once it stands. People get out, others get in.', 'You can pour water into the higher car. The lower one empties at every stop.', 'The number people carry is their floor. The one at their feet is their weight.'],
};
export const TEXT: Record<Lang, Words> = { zh: ZH, ja: JA, en: EN };
