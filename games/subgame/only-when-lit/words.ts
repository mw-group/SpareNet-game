// All words of the game in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Item, SeaKind } from './nights';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
/** A text may hold three: for a finger | for mouse and keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }
export interface Words {
  title: string; line: string; start: string; go: string; wall: string; help: string; close: string; pause: string; resume: string; restart: string; home: string; music: string; hand: string; left: string; right: string; on: string; off: string;
  night: (n: number) => string; names: string[]; mai: string[]; quota: (n: number, all: number) => string;
  tipHold: string; tipEdge: string; tipHorn: string; tipShy: string; tipNone: string; tipGull: string; tipMoon: string;
  won: string; allIn: string; lost: string; came: (n: number, all: number) => string; oil: (n: number) => string; score: (n: number) => string; best: string; again: string; next: string; shells: string[]; can: string;
  winMai: string[]; loseMai: string[]; rock: string[]; items: Record<Item, [string, string]>; full: string; shut: string; poor: string;
  long: string; longShut: string; longLine: string; seas: Record<SeaKind, [string, string]>; week: string; boats: (n: number) => string; none: string; longEnd: string; record: string; bestIs: (n: number) => string;
  endTitle: string; endLine: string; wallTitle: string; helpLines: string[];
}
const ZH: Words = {
  title: '照到才动', line: '船要光。睡着的石头不要。', start: '点灯', go: '接着守夜', wall: '码头', help: '怎么玩', close: '知道了', pause: '歇一会儿', resume: '接着照', restart: '这一夜重来', home: '回到首页', music: '音乐', hand: '雾笛', left: '在左边', right: '在右边', on: '开', off: '关',
  night: (n) => `第 ${n} 夜`, names: ['第一盏灯', '睡着的石头', '两个方向', '挨着睡', '雾笛', '小艇们', '潮水往左', '镜子浮标', '会走的石头', '满月', '大船', '最长的夜'],
  mai: ['照着他，他才敢划。', '那块石头在睡觉。用光的边上照船。', '渡轮慢，一艘算两艘。', '照一下，走开，再回来。', '雾笛给你了，快醒的那只能再睡一会儿。', '三只小艇，一束光照得全。', '没照到的船，会被潮水带走一点。', '照镜子，对面也亮一小束。', '紫的那只怕羞，盯着它看，它就沉下去。', '今晚月亮帮你照一条路。', '大船要照很久，分几次照也行。', '前面学的，今晚都用得上。'],
  quota: (n, all) => `来 ${all} 艘，要送到 ${n} 艘`,
  tipHold: '按住海面，光就转过去|按住鼠标左键，光就转过去|推左摇杆，光就转过去', tipEdge: '用光的边上照船，别照着石头', tipHorn: '光照着石头时，按雾笛|光照着石头时，点雾笛或按空格|光照着石头时，按 A', tipShy: '紫石头挡路，一直照着它', tipNone: '光里没有要醒的石头', tipGull: '海鸥那边，一束光能照两艘', tipMoon: '月光里的船，自己会走',
  won: '天亮了', allIn: '天亮了，都到了', lost: '有几艘先回去了', came: (n, all) => `到了 ${n} / ${all} 艘`, oil: (n) => `灯油 +${n}`, score: (n) => `${n} 分`, best: '新高', again: '再点一次', next: '下一夜', shells: ['够数', '全到', '没吵醒谁'], can: '灯油够换一样东西了',
  winMai: ['照人，别照石头。做得对。', '急什么，光又不会跑。', '我年轻时候也吵醒过，三只。'], loseMai: ['还差几艘。先送快到的那艘。', '石头眼睛睁一半，就先走开。', '两艘挨得近，一起照。'], rock: ['……五分钟……', '谁开的灯。', '白天的你看起来矮一点。'],
  items: { turn: ['转盘', '光转得更快'], wick: ['灯芯', '船更快到'], horn: ['雾笛', '每夜多吹一次'] }, full: '最好了', shut: '先守好前一夜', poor: '灯油还不够',
  long: '长夜', longShut: '守完十二夜，长夜就开', longLine: '没有天亮。大家用同一盏灯，走掉五艘就结束。', seas: { plain: ['平常的海', '一束光'], narrow: ['窄光', '光只有平时的三分之二宽'], double: ['双头灯', '前后各一束，细一点'], snow: ['雪夜', '光外面几乎看不见'], moon: ['满月', '月亮也照着一条路'] }, week: '本周', boats: (n) => `${n} 艘`, none: '还没去过', longEnd: '五艘等不及，回去了', record: '这是最多的一次', bestIs: (n) => `最多 ${n} 艘`,
  endTitle: '最长的夜，守完了', endLine: '十二夜的船都认得这盏灯了。墙上的画，拿齐三只贝壳就上色。长夜也开了。', wallTitle: '码头的墙',
  helpLines: ['船和石头一样，照到才动。', '船照满时间就进港，头上的圈是还差多少。', '石头连着照两秒多会醒，醒了去顶船。看它的眼睛，睁一半就先照别处。', '没照着时，石头会慢慢再睡熟。', '送够数，天亮就到下一夜。灯油能换更好的灯。'],
};
const JA: Words = {
  title: '照らすと動く', line: '船には光を。寝ている岩には、そっと闇を。', start: '灯をつける', go: 'つづきの夜へ', wall: '波止場', help: 'あそびかた', close: 'わかった', pause: 'ひとやすみ', resume: 'つづける', restart: 'この夜をやり直す', home: '表紙へ', music: '音楽', hand: '霧笛', left: '左', right: '右', on: 'あり', off: 'なし',
  night: (n) => `${n}日目の夜`, names: ['はじめの灯', '寝ている岩', 'ふたつの方角', 'となりで寝てる', '霧笛', '小舟たち', '潮は左へ', '鏡のブイ', '歩く岩', '満月', '大きな船', 'いちばん長い夜'],
  mai: ['照らしてあげないと、こわくて漕げないんだよ。', 'あの岩は寝てる。光のはしで船だけ照らしな。', '渡し船はのんびり屋。一そうで二そう分さ。', '少し照らして、よそへ行って、また戻る。', '霧笛をあげるよ。起きそうな子を寝かしつけな。', '小舟が三つ。一本の光でみんな照らせるよ。', '暗いところの船は、潮に流されるからね。', '鏡を照らしてごらん。向こう側も明るくなる。', '紫のは照れ屋でね。じっと見ると沈むよ。', '今夜は月も手伝ってくれるよ。', '大きな船は長くかかる。何度かに分けていいんだよ。', 'これまでのこと、今夜はぜんぶ使うよ。'],
  quota: (n, all) => `${all}そう来る。${n}そう届けて`,
  tipHold: '海を押さえると、光がそちらへ|左ボタンを押さえると、光がそちらへ|左スティックの向きへ、光が回る', tipEdge: '光のはしで船だけ。岩は照らさない', tipHorn: '岩に光が当たっているときに霧笛|岩を照らしながら、霧笛かスペース|岩を照らしながら、Aボタン', tipShy: '紫の岩がじゃま。じっと照らして', tipNone: '光の中に、起きそうな岩はいない', tipGull: 'カモメのほうなら、二そう一度に照らせる', tipMoon: '月明かりの船は、ひとりで進む',
  won: '夜が明けた', allIn: '夜明け。みんな着いた', lost: '何そうか、引き返した', came: (n, all) => `着いた船 ${n} / ${all}`, oil: (n) => `灯油 +${n}`, score: (n) => `${n}点`, best: '自己最高', again: 'もう一度つける', next: '次の夜', shells: ['足りた', 'みんな着いた', '起こさなかった'], can: '灯油で何か替えられるよ',
  winMai: ['照らすのは人。石じゃないよ。よくできた。', 'あわてなさんな。光は逃げないよ。', '若いころ、私も起こしたよ。三匹ね。'], loseMai: ['もう少しだったね。着きそうな船を先に。', '目が半分あいたら、よそを照らしな。', '近い二そうは、いっしょに照らせるよ。'], rock: ['……あと五分……', 'だれだ、つけたの。', '昼間のきみ、ちょっと小さいね。'],
  items: { turn: ['回り台', '光が速く回る'], wick: ['灯芯', '船が早く着く'], horn: ['霧笛', '一晩に吹ける数'] }, full: '一級品', shut: '前の夜を先に', poor: '灯油が足りない',
  long: '長い夜', longShut: '十二の夜を越えると、ひらく', longLine: '夜は明けません。灯はだれでも同じ。五そう帰ったら、おしまい。', seas: { plain: ['いつもの海', '光は一本'], narrow: ['細い光', '幅は三分の二'], double: ['両向きの灯', '前とうしろに細い光'], snow: ['雪の夜', '光の外はほとんど見えない'], moon: ['満月', '月も一本照らす'] }, week: '今週', boats: (n) => `${n}そう`, none: 'まだ', longEnd: '五そう、待ちきれずに帰った', record: 'いままででいちばん', bestIs: (n) => `最高 ${n}そう`,
  endTitle: '長い夜を、越えた', endLine: 'どの船も、この灯を覚えました。貝が三つそろうと、壁の絵に色がつきます。「長い夜」もひらきました。', wallTitle: '波止場の壁',
  helpLines: ['船も岩も、光があたると動きます。', '決まった時間だけ照らすと、船は港に着きます。頭の上の輪があと少しのしるし。', '岩は二秒ほど照らすと起きて、船を押し返します。目が半分あいたら、よそへ。', '暗くしておけば、岩はまた眠ります。', '必要な数が着けば次の夜へ。灯油で灯台をよくできます。'],
};
const EN: Words = {
  title: 'Only When Lit', line: 'Boats need your light. Sleeping rocks do not.', start: 'Light up', go: 'Next watch', wall: 'The quay', help: 'How to play', close: 'Got it', pause: 'Taking a break', resume: 'Back to the light', restart: 'Start this night over', home: 'Main page', music: 'Music', hand: 'Foghorn', left: 'left', right: 'right', on: 'on', off: 'off',
  night: (n) => `Night ${n}`, names: ['First light', 'A sleeping rock', 'Two ways to look', 'Side by side', 'The foghorn', 'Three little boats', 'Tide to the left', 'Mirror buoys', 'The rock that walks', 'Full moon', 'The big one', 'The longest night'],
  mai: ["They won't row in the dark. Shine on them.", "That rock's asleep. Catch the boat with the edge.", 'The ferry is slow, but she counts for two.', 'Shine a little, look away, come back.', 'Take the foghorn. It sends a drowsy one back to sleep.', 'Three little ones. One beam covers them all.', 'Leave a boat in the dark and the tide takes it.', 'Shine on a mirror and the far side lights up too.', "The purple one's shy. Stare, and it sinks.", 'The moon is lending a hand tonight.', 'The big one takes ages. Do it in pieces.', 'Everything you know, all in one night.'],
  quota: (n, all) => `${all} on their way. Bring in ${n}`,
  tipHold: 'Hold anywhere and the light turns there|Hold the mouse button and the light turns there|Point the left stick and the light follows', tipEdge: 'Use the edge of the light. Let the rock sleep', tipHorn: 'With the light on a rock, tap the horn|With the light on a rock, use the horn or Space|With the light on a rock, press A', tipShy: 'Purple rock in the way? Keep the light on it', tipNone: 'No drowsy rock in the light', tipGull: 'By the gull, one beam reaches two boats', tipMoon: 'Boats in the moonlight row by themselves',
  won: 'Dawn', allIn: "Dawn, and they're all in", lost: 'A few turned back', came: (n, all) => `${n} of ${all} came in`, oil: (n) => `Oil +${n}`, score: (n) => `${n} points`, best: 'New best', again: 'Light it again', next: 'Next night', shells: ['Enough', 'Everyone', 'No one woken'], can: 'You have oil for something new',
  winMai: ['Light the people, not the stones. Just so.', "No rush. The light's not going anywhere.", 'I woke some too, when I was young. Three.'], loseMai: ['So close. Finish the nearest boat first.', 'Eyes half open? Look somewhere else.', 'Two boats close together? One beam.'], rock: ['...five minutes...', 'Who put that on.', 'You look shorter in daylight.'],
  items: { turn: ['Turntable', 'Turns faster'], wick: ['Wick', 'Faster boats'], horn: ['Foghorn', '+1 call a night'] }, full: 'Best there is', shut: 'Finish the night before', poor: 'Not enough oil yet',
  long: 'The long night', longShut: 'Opens after the twelfth night', longLine: 'No dawn here. Everyone gets the same lamp. Five boats lost and it ends.', seas: { plain: ['Open sea', 'One beam'], narrow: ['Thin light', 'Two thirds as wide'], double: ['Both ways', 'A thin beam front and back'], snow: ['Snow', 'Hardly a thing to see outside the light'], moon: ['Full moon', 'The moon lights a path too'] }, week: 'This week', boats: (n) => `${n} boats`, none: 'Not tried yet', longEnd: 'Five boats gave up waiting', record: 'Your most so far', bestIs: (n) => `Best: ${n}`,
  endTitle: 'You kept the longest night', endLine: 'Every boat knows this light now. Collect all three shells and a painting gets its colours. The long night is open too.', wallTitle: 'The quay wall',
  helpLines: ['Boats and rocks are alike: they move only when lit.', 'Give a boat enough light and it reaches port. The ring above it shows how much is left.', 'Light a rock for two seconds and it wakes and shoves a boat. When its eyes are half open, look elsewhere.', 'In the dark a rock drifts back to sleep.', 'Bring in enough boats to reach the next night. Oil buys a better lamp.'],
};
export const TEXT: Record<Lang, Words> = { zh: ZH, ja: JA, en: EN };
