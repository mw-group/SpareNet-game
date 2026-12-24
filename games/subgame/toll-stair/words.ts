// Everything that is said on the Toll Stair, in three languages, each written for itself.
import type { FoeId, Kind, SkillId } from './rules';

export interface Line { en: string; ja: string; zh: string }
export type Lang = keyof Line;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS = {
  title: l('The Toll Stair', '置いていく階段', '过路台阶'),
  sub: l('Every door takes one thing you know.\nWhat’s left gets heavier.', '扉ごとに、ひとつ置いていく。\n残ったものは、そのぶん重くなる。', '每扇门留下一样本领，\n剩下的替它使劲。'),
  down: l('Go down', 'おりる', '下楼'), on: l('Go on down', 'つづきをおりる', '接着下'), up: l('Go up', 'のぼる', '上楼'), upOn: l('Go on up', 'つづきをのぼる', '接着上'), seals: l('Seals', '印', '印'), lay: l('Lay a step', '段を敷く', '铺一级'), home: l('To the top', '階段の上へ', '回楼顶'), back: l('Back', 'もどる', '回去'),
  leave: l('Leave this', 'これを置く', '留下这样'), toLeft: l('To the left', '左へ', '给左边'), toRight: l('To the right', '右へ', '给右边'), shuffle: l('Shuffle once', 'ならべなおす', '重摆一次'), keepIt: l('Take it back', 'やめる', '拿回来'),
  rest: l('On the landing', 'おどり場', '歇脚'), resume: l('Go on', 'つづける', '接着走'), stop: l('Leave the stairs', '階段をはなれる', '先离开'), giveUp: l('Give up this trip', 'この回はやめる', '这趟不走了'), kept: l('This trip will wait for you.', 'つづきは、ここで待っています。', '这一趟会替你留着。'),
  hintTap: l('Tap what you know. Look before you let go.', 'できることを、ひとつえらぶ。はなす前に、結果が見える。', '点一样使出来。按着的时候，先看得到结果。'),
  hintTurn: l('Used ones stay face down until all are used.', '使ったものは、ぜんぶ使うまで裏のまま。', '用过的翻过去，全用完才翻回来。'),
  hintGuard: l('A heavier blow is coming. Arms will hold it.', 'つぎは重い。うで組みで受けよう。', '这一下重，用抱臂挡。'),
  hintDoor: l('Leave one here. Its weight goes to a neighbour.', 'ひとつ置いていく。重さは、となりへ。', '留下一样，份量给旁边的。'),
  hintSide: l('Who gets the weight?', '重さは、どっちへ？', '份量给哪一边？'),
  hintShell: l('A shell takes a bit off every hit.', '殻は、一打ごとに少しずつ減らす。', '有壳的，每一下都要扣一点。'),
  hintTake: l('Take one. The heaviest gives it some weight.', 'ひとつもらう。いちばん重いものから、重さを分ける。', '拿一样，最重的那样分份量给它。'),
  hintQuiet: l('Alone, it strikes with whatever it keeps off.', 'ひとつきりなら、防いだぶんだけ打ち返す。', '只剩它时，挡掉多少，就打回去多少。'),
  floor: l('Floor {n}', '{n}階め', '第 {n} 层'), next: l('Below: {n}', '下にいるのは：{n}', '下面是：{n}'), nextUp: l('Above: {n}', '上にいるのは：{n}', '上面是：{n}'), beats: l('hits {n}', '打つ手 {n}', '打 {n}'),
  lost: l('Your knees gave way.', 'ひざが、おれた。', '腿软了。'), again: l('Try this one once more', 'もう一度だけ', '这一仗重来一次'), againNote: l('Once a trip', '一回の旅に一度', '每趟一次'),
  half: l('Back at the top.\n{n} doors know you now.', 'また、いちばん上。\n{n}枚の扉が、あなたを知っている。', '又回到楼顶。\n有 {n} 扇门认得你了。'), halfNone: l('Back at the top.\nThe first door hardly saw you.', 'また、いちばん上。\nはじめの扉も、まだ知らない。', '又回到楼顶。\n第一扇门还没看清你。'),
  bottom: l('One hand full. One hand free.', '片手はふさがり、片手は空いている。', '一只手拿着，一只手空着。'), top: l('Up here again, hands full.', '両手いっぱいで、また上に。', '两手满满，又到楼顶。'), upHalf: l('The stairs turned you round\nat door {n}.', '{n}枚めの扉で、\n押しもどされた。', '走到第 {n} 扇门，\n又被请了下去。'),
  bells: l('bells', '鈴', '铜铃'), step: l('Step {n} of 8', '段 {n}／8', '台阶 {n}／8'), stepGives: l('Strength +1, one thing starts heavier', '体力 +1、ひとつが重く始まる', '体力 +1，一样本领起始更重'), stepTwo: l('and two new things to know', '新しくできること、ふたつ', '再认识两样新本领'), stepsFull: l('All eight steps are laid.', '八段、敷きおわった。', '八级都铺好了。'), learned: l('Now you know: {n}', 'おぼえた：{n}', '新认识：{n}'), poor: l('{n} more bells', 'あと鈴 {n}', '还差 {n} 个铃'),
  sealsHint: l('Reach the bottom with each thing once.', 'それぞれを最後のひとつにして、下まで。', '让每一样都做一回最后那一样。'), upShut: l('Going up opens when all steps are laid.', '八段敷くと、のぼれるようになる。', '八级铺满，就能上楼。'), clean: l('without a second try: {n}', 'やりなおしなし：{n}', '没重打走完：{n}'), found: l('Found at the bottom', '下で拾ったもの', '楼底捡到的'), sealGot: l('A seal for {n}', '{n}の印', '得了“{n}”的印'),
  strength: l('Strength', '体力', '体力'), leftHere: l('Left on the way', '置いてきたもの', '一路留下的'),
};
export type Word = keyof typeof WORDS;

export const NAMES: Record<SkillId, Line> = {
  punch: l('Jab', '直突き', '直拳'), sweep: l('Sweep', 'なぎ', '横扫'), tap: l('Patter', '連打', '连点'), hammer: l('Hammer', '大槌', '重锤'), arms: l('Arms', 'うで組み', '抱臂'), gate: l('Iron gate', '鉄の門', '铁门'), breath: l('Breath', '深呼吸', '深呼吸'), borrow: l('Borrow', '受け流し', '借力'), ash: l('Ash', '灰', '泼灰'), ember: l('Ember', 'とろ火', '慢火'),
  hook: l('Barb', '返し針', '倒钩'), horn: l('Horn', '角笛', '号角'), shade: l('Shadow', '影ふみ', '踩影'), sleeve: l('Sleeve', '水そで', '水袖'), echo: l('Echo', 'こだま', '回声拳'), crack: l('Crack', '殻割り', '碎壳'), curl: l('Curl up', 'まるまる', '蜷身'), tea: l('Cold tea', '冷めた茶', '冷茶'), rain: l('Rain', '雨だれ', '雨点'), sulk: l('Sulk', 'すねる', '赌气'),
};
export const TEXTS: Record<SkillId, Line> = {
  punch: l('Hits the one in front.', 'いちばん前を打つ。', '打最前面的。'), sweep: l('Hits everyone.', '全員を打つ。', '打全体。'), tap: l('Three quick hits on the one in front.', 'いちばん前を三回打つ。', '打最前面的，分三下。'), hammer: l('Heavy, but it costs you a little.', '重い一撃。自分も少しへる。', '很重，自己也扣一点。'), arms: l('Holds off this turn’s blows.', 'この回の打撃を受けとめる。', '挡住这回合的打。'), gate: l('Holds, and whoever strikes gets hurt.', '受けとめ、打ってきた相手を痛める。', '挡住，谁动手谁挨一下。'), breath: l('Gives strength back.', '体力がもどる。', '恢复体力。'), borrow: l('Holds and hits back.', '受けとめて、打ち返す。', '一边挡，一边打。'), ash: l('Everyone strikes weaker this turn.', 'この回、相手の打撃が弱まる。', '这回合大家都打得轻。'), ember: l('Burns the one in front every turn, and adds up.', 'いちばん前を毎回こがす。重なる。', '最前面的每回合烧着，可以叠。'),
  hook: l('Hits, and gives a little back.', '打って、少しもどる。', '打一下，恢复一点。'), horn: l('Holds. The next thing counts 1.6 times.', '受けとめる。つぎのひとつが 1.6 倍。', '挡一点，下一样按 1.6 倍算。'), shade: l('Hits, and weakens this turn’s blows.', '打って、相手の打撃を弱める。', '打一下，对手也打得轻些。'), sleeve: l('Holds a little and hits everyone.', '少し受けとめ、全員を打つ。', '挡一点，打全体。'), echo: l('Repeats most of the last hit.', 'さっきの一打を、八割くりかえす。', '把上一下再打出八成。'), crack: l('Hits, and breaks every shell.', '打って、殻をぜんぶ割る。', '打一下，壳全碎掉。'), curl: l('Holds a lot, gives a little back.', 'しっかり受けとめ、少しもどる。', '挡很多，恢复一点。'), tea: l('Gives strength back, weakens blows.', '体力がもどり、打撃も弱まる。', '恢复一些，对手打得轻些。'), rain: l('Hits everyone twice.', '全員を二回打つ。', '打全体，分两下。'), sulk: l('The weaker you are, the harder it hits.', '体力が少ないほど、重い。', '体力越少，打得越重。'),
};
export const FOES: Record<FoeId, Line> = {
  sill: l('The Sill-Keeper', '敷居の番', '看门槛的'), rings: l('Two Door Rings', '二つの輪っか', '两只门环'), stool: l('The Grinder’s Stool', '研ぎ屋の腰かけ', '磨刀匠的凳子'), cranes: l('Three Paper Cranes', '三羽の折り鶴', '三只纸鹤'), letterbox: l('The Tin Letterbox', 'ブリキの郵便受け', '铁皮信箱'), counter: l('The Coin-Counting Shadow', '銭をかぞえる影', '数钱的影子'), slippers: l('A Room of Slippers', 'スリッパの群れ', '一屋子拖鞋'), pole: l('The Washing Pole', '物干しざお', '晒衣竿'), boiler: l('The Old Boiler', '古いボイラー', '老锅炉'), twins: l('The Twin Porters', '双子の門番', '双胞胎门卫'),
  clock: l('The Clock That Won’t Stop', '止まらない時計', '不肯停的钟'), umbrellas: l('A Wall of Umbrellas', '壁いちめんの傘', '满墙的伞'), mill: l('The Millstone', '石うす', '石磨'), abacus: l('The Clerk’s Abacus', '帳場のそろばん', '账房的算盘'), chair: l('The Wicker Chair', '籐の椅子', '藤椅'), drums: l('Two Stone Drums', '一対の石太鼓', '一对石鼓'), lamp: l('The Night Lamp', '夜番のあかり', '守夜的灯'), hall: l('The Corridor Clock', '廊下の柱時計', '长廊的挂钟'), you: l('Yourself, at the Bottom', '階段の下の自分', '楼梯底的自己'),
};
/** Nine doors, nine tempers; the first line when you come, the second when you have left something. */
export const DOORS: [Line, Line][] = [
  [l('One thing, please. Any one.', 'おひとつ、どうぞ。どれでも。', '留一样，哪样都行。'), l('Next.', 'はい、次のかた。', '下一位。')],
  [l('Not the coat. Something you can do.', '上着じゃなくて。できることを。', '外套不要，要你会的。'), l('Thank you. It’s still warm.', 'どうも。まだ、あったかい。', '多谢，还是热的。')],
  [l('Oh, good. I was getting bored.', 'ああ、よかった。ひまだったんです。', '来了啊，我正闷着。'), l('I’ll try it on tonight.', '今夜、ためしてみます。', '今晚我自己试试。')],
  [l('Quietly. The slippers are asleep.', 'お静かに。みんな寝たところです。', '轻点，它们刚睡下。'), l('Mind the step.', '足もとに気をつけて。', '当心脚下。')],
  [l('You again? No? You all look alike from here.', 'また、あなた？　ちがう？　ここからだと、みんな同じで。', '又是你？不是？从这儿看都一个样。'), l('That’s half the stairs.', 'これで半分。まあまあ。', '走了一半，还行。')],
  [l('Take your time. I have nothing else.', 'ごゆっくり。ほかに、することもないので。', '慢慢想，我也没别的事。'), l('That was a good one.', 'いいのを、置きましたね。', '这一样，挺好的。')],
  [l('You’re holding that one very tightly.', 'それ、ずいぶん強くにぎってますね。', '那一样，你攥得真紧。'), l('There. Your fingers will thank you.', 'ほら。指が、らくになった。', '好了，手指松快了吧。')],
  [l('I still have the one you left last time.', '前に置いていったの、まだありますよ。', '你上回留的，还在我这儿。'), l('I’ll put it next to the other.', 'となりに、ならべておきます。', '我把它放在旁边。')],
  [l('It’s only heavy because it’s yours.', '重いのは、あなたのだからです。', '重，是因为它是你的。'), l('One left. Go on.', 'のこり、ひとつ。どうぞ。', '就剩一样了，去吧。')],
];
export const DOORS_UP: Line = l('Going up? Then take one along.', 'のぼるんですか。じゃ、ひとつ持って。', '往上走？那带一样吧。');
export const YOU: [Line, Line, Line] = [l('Oh. You brought that one.', 'ああ、それを持ってきたんだ。', '哦，你带的是这一样。'), l('I thought you’d come with more.', 'もっと持ってくると思ってた。', '我还以为你会带很多。'), l('Go on, pick it up. You’ve a hand free.', 'ほら、拾って。手、空いてるでしょ。', '捡吧，你有一只手空着。')];
/** What lies at the bottom, by what kind of thing was left at last. */
export const FINDS: Record<Kind, Line> = {
  hit: l('An alarm clock nobody has wound. You were always in such a hurry.', 'ねじを巻いていない目ざまし時計。あのころは、いつも急いでいた。', '一只没有上弦的闹钟。那时候，你总是急。'), guard: l('A key. To which door, you have no idea. You kept it anyway.', '鍵。どの扉のかは、わからない。それでも、とっておいた。', '一把钥匙，不知是哪扇门的。你还是收着了。'), mend: l('A little box with a milk tooth in it. It still fits in your palm.', '乳歯のはいった小箱。まだ、手のひらにおさまる。', '一只装乳牙的小盒子，还是正好放在手心里。'), less: l('Half a red crayon. The other half is still on a wall somewhere.', '半分の赤いクレヨン。あとの半分は、どこかの壁に残っている。', '半截红蜡笔。另外半截，还留在哪面墙上。'), slow: l('A postcard, not finished. “Dear”, it says, and then supper was ready.', '書きかけの葉書。「あのね」まで書いて、ごはんに呼ばれた。', '一张没写完的明信片。写到“你好吗”，家里就喊吃饭了。'),
};
export const say = (line: Line, lang: Lang, n: string | number = ''): string => line[lang].replace(/\{n\}/, String(n));
