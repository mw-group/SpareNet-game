// All words of the game, in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Fault, Land, Voice } from './rules';

export type Lang = 'en' | 'ja' | 'zh';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
/** A text may hold three: for a finger | for mouse and keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[0]; }
type T3 = [string, string, string];
export const at = (ctx: Ctx, t: T3): string => t[{ en: 0, ja: 1, zh: 2 }[langOf(ctx)]];

/** What each guest is called, what they ask, what they say when nothing happens for a while, and when it is right. */
export const GUESTS: Record<string, { name: T3; ask: T3; idle: T3; done: T3 }> = {
  hob: { name: ['Hob the shepherd', '羊飼い', '羊倌'], ask: ['I call once and one sheep comes. I need two.', '一回呼ぶと一匹だけ来る。二匹いるんだがなあ。', '喊一声只回来一只。我有两只呢。'], idle: ['Is that you, or is that the hill?', 'いまのは、あんたか。それとも山か。', '刚才是你，还是山？'], done: ["They're asleep now. Do it softer.", 'もう寝た。小さくやってくれ。', '都睡了，轻点儿拍。'] },
  steps: { name: ['Gran who counts steps', '段を数えるおばあさん', '数台阶的婆婆'], ask: ['One step, a short one, then the tall one. My feet know it.', '一段、低いのを一段、それから高いの。足がおぼえてる。', '一级，矮的一级，再一级高的。我的脚记得。'], idle: ['The tall one comes a little later, dear.', '高い段は、すこし遅れて来るんだよ。', '高的那级，要晚一点儿才到。'], done: ['There. I never even looked down.', 'ほら、下を見ずに上がれた。', '你看，我都没低头。'] },
  grinder: { name: ['The knife grinder', '研ぎ屋', '磨刀匠'], ask: ['Push, push, push. All the same, or the blade goes wavy.', 'しゅ、しゅ、しゅ。間がそろわないと刃が波うつ。', '一下，一下，再一下。不匀，刀口就成波浪了。'], idle: ['That grey stone sends the sound home again.', 'あの灰色の石は、音を来た道へ返すよ。', '那块灰石头，会让声音原路回来。'], done: ['Sharp enough to split a yawn.', 'あくびも二つに切れそうだ。', '这刀，哈欠都能切成两半。'] },
  ferry: { name: ['The ferryman', '渡し守', '摆渡人'], ask: ['Quick two, wait for the current, quick two.', 'ちょんちょん、流れを待って、ちょんちょん。', '快两下，等水推一推，再快两下。'], idle: ['Going out and coming back, you pass the same pole twice.', '行きと帰りで、同じ杭を二度通るもんだ。', '一去一回，同一根桩子要过两遍。'], done: ['Hop in. We are across already.', '乗りな。もう向こう岸だ。', '上船吧。哎，已经到了。'] },
  tofu: { name: ['The tofu seller', '豆腐屋', '卖豆腐的'], ask: ['Low, dry, low. Then every door knows it is me.', '低く、かわいた音、また低く。それでどの家も気づく。', '低的，脆的，低的。这么一响，家家都知道是我。'], idle: ['The dry one is the bamboo.', 'かわいた音は竹だよ。', '脆的那声，是竹筒。'], done: ['Sold out by the third door.', '三軒目で売り切れた。', '走到第三家就卖光了。'] },
  pupil: { name: ['A pupil, late', '遅刻しそうな子', '快迟到的小学生'], ask: ['Shoe, skip, skip, gate! That is how I run.', 'くつ、とん、とん、門！こうやって走るの。', '踩、蹦、蹦、到校门！我就这么跑。'], idle: ['The skips are close together.', 'とんとんは、すぐ続けて。', '那两下蹦，是挨着的。'], done: ['I was not late. The bell was early.', 'ぼくは遅れてない。鐘が早いんだ。', '不是我迟到，是钟早了。'] },
  bride: { name: ['The wedding party', 'お嫁入りの列', '接亲的'], ask: ['His side, her side, his side, her side. Nobody may push.', '婿さん、嫁さん、婿さん、嫁さん。押さないで。', '男家一声，女家一声，轮着来，谁也别抢。'], idle: ['Two voices, taking turns.', '二つの声が、かわりばんこ。', '两种声音，一替一声。'], done: ['Now everybody cries at the same time.', 'さあ、みんないっしょに泣いた。', '好了，这回大家一起哭。'] },
  limp: { name: ['Uncle Long-Short', '長短のおじさん', '跛脚伯'], ask: ['Long leg, short leg. I have walked this way for sixty years.', '長い足、短い足。六十年、この歩き方だ。', '一步长，一步短。我这么走了六十年。'], idle: ['Long, short, long. Do not tidy me up.', '長い、短い、長い。直さんでいい。', '长、短、长。别给我扶正了。'], done: ['Yes, that is me coming home.', 'そうそう、わしが帰ってくる音だ。', '对，这就是我回家的声音。'] },
  twins: { name: ['The twins', 'ふたご', '双胞胎'], ask: ['We say it together. Both of us. Together!', 'いっしょに言うの。ふたりで。いっしょに！', '我们一起说。两个人，一起！'], idle: ['Same moment. She is never first.', 'おなじとき。先なんてないよ。', '同一下！谁也不许先。'], done: ['That was me. No, that was me.', 'いまのわたし。ちがう、わたし。', '刚才是我。不对，是我。'] },
  rain: { name: ['The one racing the rain', '雨と競う人', '赶雨的人'], ask: ['Five drops on my hat, all alike, and I am under the roof.', '笠に五つ、同じ間で落ちたら、もう軒の下。', '帽子上落五滴，匀匀的，我就到屋檐下了。'], idle: ['One sound may walk two ways, if a stone splits it.', '音は、石で二手に分かれることもある。', '一道声音碰上分石，能走两条路。'], done: ['Dry as a biscuit.', 'からっからだよ。', '一点儿没湿。'] },
  watch: { name: ['The night watch', '夜回り', '打更人'], ask: ['Long, short, short, long. People sleep better when it is never late.', '長く、短く短く、長く。遅れなければ、みんなよく眠る。', '一长两短再一长。我不迟到，大家才睡得着。'], idle: ['My knees are done. Let the valley walk the round.', 'ひざがもうだめでね。谷に回ってもらおう。', '膝盖不行了，让山谷替我走这一圈。'], done: ['Hear that? Nobody woke. Perfect.', 'ほら、誰も起きない。上出来だ。', '听，谁也没醒。这就对了。'] },
  doctor: { name: ['The slow doctor', 'ゆっくり先生', '慢郎中'], ask: ['A calm heart. Four beats. Do not hurry it.', '落ちついた脈。四つ。急がせてはいけない。', '脉要稳。四下，别催它。'], idle: ['Sound wades slowly through a puddle.', '水たまりの中を、音はゆっくり歩く。', '声音过水洼，是蹚着走的。'], done: ['You are well. Come back never.', 'もう大丈夫。二度と来なくていい。', '没事了。以后别来了。'] },
  pond: { name: ['The pond keeper', '池の番人', '池塘主人'], ask: ['Six drops from one leaf. My frogs count along.', '一枚の葉から六滴。蛙がいっしょに数える。', '一片叶子滴六下，我的青蛙会跟着数。'], idle: ['One jar can ring on the way out and on the way in.', '壺ひとつで、行きにも帰りにも鳴る。', '一只罐子，去一声，回来还能一声。'], done: ['They got to six. Last time they stopped at four.', '六まで数えたぞ。前は四でやめたのに。', '数到六了，上回数到四就不数了。'] },
  boat: { name: ['The dragon boat crew', '竜舟の組', '龙舟队'], ask: ['Pull, pull, and call! Pull, pull, and call! Pull.', 'ひけ、ひけ、それっ。ひけ、ひけ、それっ。ひけ。', '划、嗨哟，划！划、嗨哟，划！一起来。'], idle: ['The call sits just before the third pull.', '掛け声は、三つ目のひけのすぐ前。', '那声吆喝，就在下一桨的前头。'], done: ['We won. The others are still tying their shoes.', '勝った。よその組はまだ帯をしめてる。', '赢了！别的船还在系腰带。'] },
  smith: { name: ['The smith and his boy', '鍛冶屋の親子', '铁匠父子'], ask: ['He strikes, I strike. He strikes, I strike. Never both.', 'おやじ、おれ、おやじ、おれ。ぶつかったら大変だ。', '爹一锤，我一锤，爹一锤，我一锤。千万别撞上。'], idle: ['Always three beats between us.', 'あいだは、いつも三つ。', '我们俩之间，总隔三拍。'], done: ['Look, a nail. A very good nail.', '見ろ、釘だ。いい釘だ。', '看，一根钉子。一根好钉子。'] },
  frogs: { name: ['The child who hears frogs', '蛙を聞く子', '听蛙的孩子'], ask: ['I lend you my frog. It hears, it thinks, then it says it all again.', '蛙を貸してあげる。聞いて、考えて、もう一回言うの。', '我的青蛙借你。它听见了，想一想，再重说一遍。'], idle: ['It thinks for four beats. I counted.', '考えるのは四拍。数えたもん。', '它要想四拍，我数过的。'], done: ['It likes you. You may keep it for now.', '気に入ったみたい。しばらく貸すね。', '它喜欢你。先放你这儿吧。'] },
  night: { name: ['The gatekeeper', '夜の門番', '守夜人'], ask: ['Bell, wait, drum, wait, bell, wait, drum. The waiting is the work.', '鈴、待つ、どん、待つ、鈴、待つ、どん。待つのが仕事だ。', '铃，等，咚，等，铃，等，咚。等，才是差事。'], idle: ['A long way needs a frog, or the voice gives out.', '遠い道には蛙がいる。でないと声が絶える。', '路远了要有只青蛙，不然声音走不到头。'], done: ['The gate may sleep. So may I.', '門も寝ていい。わしも寝る。', '门可以睡了，我也可以了。'] },
  sheep: { name: ['The one who counts sheep', '羊を数える人', '数羊的人'], ask: ['One. Two… Three…… Four……… and gone.', 'ひとつ。ふたつ…みっつ……よっつ………すう。', '一只。两只……三只…………四只……就睡着了。'], idle: ['Each one takes two beats longer than the last.', '一匹ごとに、間が二つずつのびる。', '每一只，都比前一只多等两拍。'], done: ['Zzz.', 'すう…。', '呼……'] },
  dancer: { name: ['The dancer', '踊り子', '舞娘'], ask: ['Down, up, up, and round. Down, up, up, and round.', '低く、軽く、軽く、くるり。もう一度、くるり。', '一沉，两轻，转过来。再一沉，两轻，转过去。'], idle: ['Three steps to a circle, two circles.', '三歩で一まわり。二まわり。', '三步一圈，一共两圈。'], done: ['Did you see? The hill turned, not I.', '見た？まわったのは山のほう。', '看见没有？转的是山，不是我。'] },
  teller: { name: ['The storyteller', '語り部', '说书人'], ask: ['Once, tap tap, there was a bell; a door; a bell. That is the whole story.', 'むかし、かたかた、鈴が鳴り、戸がしまり、鈴が鳴った。話はそれだけ。', '从前，哒哒，铃响了；门关了；铃又响了。故事就这么多。'], idle: ['Three voices. Low, dry, bright.', '声は三つ。低いの、かわいたの、明るいの。', '三种声音：低的，脆的，亮的。'], done: ['Listen. Nobody wants to go home.', 'ほら、だれも帰ろうとしない。', '你听，谁也不想回家。'] },
};
/** Somebody who only passes by. */
export const PASSER: { name: T3; ask: T3[]; idle: T3; done: T3 } = {
  name: ['Somebody passing by', '通りすがりの人', '过路人'],
  ask: [['I hum this when I walk. I never knew where it comes from.', '歩くとき、つい口ずさむ節でね。', '我走路老哼这个，也不知道哪儿听来的。'], ['Can a valley say this? I bet it can.', '谷にこれが言えるかな。言えると思うんだ。', '山谷会说这个吗？我猜会。'], ['It was in my head all morning. Take it.', '朝から頭をはなれない。もらってくれ。', '在我脑子里转了一早上，送你了。']],
  idle: ['No hurry. The road is long.', '急がないよ。道は長い。', '不急，路还长着呢。'],
  done: ['Now it is yours. My head is quiet.', 'これであんたのだ。頭が静かになった。', '现在归你了。我脑子里总算清静了。'],
};
export const FRIEND: { name: T3; ask: T3; idle: T3; done: T3 } = {
  name: ["A friend's valley", 'ともだちの谷', '朋友的谷'], ask: ['Somebody set this up. How would you do it?', 'だれかが並べた節。あなたなら、どう並べる？', '这是别人摆出来的。换你，怎么摆？'], idle: ['Your way need not be theirs.', '同じ並べ方でなくていい。', '不用和他摆得一样。'], done: ['The same words, by another road.', '同じことばを、べつの道で。', '一样的话，走的是另一条路。'],
};

export interface Words {
  title: string; blurb: string; tapStone: string; enter: string; goOn: string; settings: string; help: string; helpLines: string[];
  clap: string; again: string; back: string; ask: string; gate: string; pause: string; resume: string; music: string; on: string; off: string; leave: string;
  path: string; pathSub: (n: number) => string; lands: Record<Land, string>; landsHead: string; opensAt: (n: number) => string; clock: string; passer: string; passerDone: string; hear: string;
  pieces: Record<string, { name: string; what: string }>; buy: string; have: (n: number) => string; notYet: (n: number) => string; poor: string; lent: (n: number) => string;
  voices: Record<Voice, string>; fault: (f: Fault) => string; askCost: string; right: string;
  reward: (n: number) => string; used: (n: number, least: number) => string; best: string; ways: (n: number) => string; oneWay: string; next: string; stay: string;
  tip: { drag: string; far: string; back: string; turn: string; hold: string; out: string }; faint: string; full: string;
  name: string; nameHead: string; nameText: string; nameNone: string; nameIn: string; nameBad: string; nameHint: string; close: string;
  clockHead: string; clockText: string; hour: (h: number) => string; choose: string; listen: string; edit: string; clear: string; day: string; dayNone: string; stop: string; twelve: string;
  allDone: string; allText: string; reset: string;
}
const ZH: Words = {
  title: '一声谷', blurb: '拍一下手，剩下的让山谷去说。', tapStone: '点一下那块石头。', enter: '走进山谷', goOn: '回到山谷', settings: '设置', help: '玩法',
  helpLines: ['拍一下手，声音往四个方向走出去，一格八分之一秒。碰到罐子、竹筒、铜铃，它们就响。放得远，就响得晚。', '来客会哼一段节奏。把东西拖到格子里，拍手听听，和他哼的一样就成了。没有时间限制，也不会输。', '声音每走四格、每碰一样东西都会轻一点，轻到没了就停下。', '长按一格，只听经过那里的声音。', '键盘：方向键移动，空格拿起和放下，C 拍手，X 转方向，Z 收回，H 再听一遍。手柄：摇杆，A 拿放，X 拍手，B 收回，Y 转方向。'],
  clap: '拍手', again: '再听一遍', back: '全收回', ask: '问路', gate: '谷口', pause: '歇一会儿', resume: '接着摆', music: '风声', on: '开', off: '关', leave: '回谷口',
  path: '谷口小路', pathSub: (n) => `${n} 串脚印`, lands: { plain: '平谷', brook: '溪谷', rocks: '石林', bamboo: '竹谷', moon: '月谷', shore: '海口' }, landsHead: '随便摆的空谷', opensAt: (n) => `${n} 位后`, clock: '十二个整点', passer: '过路人', passerDone: '过路人走了', hear: '听谷名',
  pieces: {
    D: { name: '陶罐', what: '声音经过，“咚”一声，接着往前走。' }, B: { name: '竹筒', what: '声音经过，“嗒”一声，接着往前走。' }, L: { name: '铜铃', what: '声音经过，“叮”一声，接着往前走。' }, R: { name: '回石', what: '让声音掉头，原路走回去。' },
    '/': { name: '斜石', what: '让声音拐一个直角。点它换方向。' }, S: { name: '分石', what: '一声变两路：一路往前，一路往右拐。更费力气。' }, w: { name: '水洼', what: '声音蹚着走，过这一格要三拍。' }, F: { name: '青蛙', what: '听见后停四拍，用最响的声音往前重喊。' }, M: { name: '苔藓', what: '声音到这儿就没了。用来去掉多余的。' },
  }, buy: '换一个', have: (n) => `有 ${n} 个`, notYet: (n) => `第 ${n} 位来客之后才有`, poor: '石子不够', lent: (n) => `来客先垫给你 ${n} 颗石子`,
  voices: { D: '咚', B: '嗒', L: '叮' },
  fault: (f) => f.kind === 'silent' ? '一声也没有。先拍一下，让声音碰到点什么。' : f.kind === 'missing' ? `第 ${f.n} 声还少一个“${ZH.voices[f.v]}”。` : f.kind === 'early' ? `第 ${f.n} 声早了 ${f.by} 格。放远些，就晚些。` : f.kind === 'late' ? `第 ${f.n} 声晚了 ${f.by} 格。放近些，就早些。` : f.kind === 'voice' ? `第 ${f.n} 声的时候对，声音该是“${ZH.voices[f.v]}”。` : `多了一声“${ZH.voices[f.v]}”，是第 ${f.n} 声。`,
  askCost: '付 10 颗石子，让他说说哪里不对', right: '你摆的已经对了，拍一下手。',
  reward: (n) => `石子 +${n}`, used: (n, l) => `用了 ${n} 件。谷里的记录是 ${l} 件`, best: '新记录，换成你的名字了！', ways: (n) => `你的第 ${n} 种摆法`, oneWay: '只用了一个方向', next: '看看下一位', stay: '留下来听听',
  tip: { drag: '把陶罐拖到拍手石旁边的格子里。|把陶罐拖到拍手石旁边的格子里。|用摇杆选格子，A 放下。', far: '放远一格，就晚一点儿。拍手听听。', back: '点一下灰色的回石，看看它做什么。', turn: '点一下斜石，它就换个方向。', hold: '按住一格不放，只听经过那里的声音。', out: '拖到外面就收回来了。' }, faint: '声音走到这儿，没气了。', full: '袋子里没有了',
  name: '谷名', nameHead: '这条谷的名字', nameText: '把这二十个字母念给朋友，他就能听到这段节奏，用自己的办法摆出来。', nameNone: '要有 1 到 11 声才起得了名字。', nameIn: '把朋友给的谷名写在这里', nameBad: '没有这样的谷，对一对字母。', nameHint: '例：ABCDE-FGHJK-LMNPQ-RSTUV', close: '好',
  clockHead: '十二个整点', clockText: '每到整点，那条谷自己拍一下手。', hour: (h) => `${h} 点`, choose: '挑一块空谷', listen: '听一听', edit: '去摆', clear: '清空', day: '听一整天', dayNone: '先给一个整点摆条谷。', stop: '停下', twelve: '十二个整点都有声音了。这就是一天。',
  allDone: '二十位都走进来了', allText: '山谷会说话了。往后每到整点，它自己会拍一下手。', reset: '从头开始',
};
const JA: Words = {
  title: 'ひと打ちの谷', blurb: '手をひとつ打つ。あとは谷が話してくれる。', tapStone: '石をたたいてみて。', enter: '谷へ入る', goOn: '谷へもどる', settings: '設定', help: '遊び方',
  helpLines: ['手を打つと、音が四方へ歩きだします。ひとマス八分の一秒。壺や竹や鈴に当たると鳴ります。遠くに置けば、遅く鳴ります。', 'お客さんが節を口ずさみます。ものをマスに置き、手を打ってみて、同じ節になればできあがり。時間制限も負けもありません。', '音は四マス歩くたび、何かに当たるたびに小さくなり、消えると止まります。', 'マスを長く押すと、そこを通った音だけが聞こえます。', 'キー：矢印で移動、スペースで持つ・置く、Cで打つ、Xで向き、Zでしまう、Hでもう一度。パッド：スティック、Aで持つ・置く、Xで打つ、Bでしまう、Yで向き。'],
  clap: '打つ', again: 'もう一度', back: '全部しまう', ask: '道をきく', gate: '谷の口', pause: 'ひと休み', resume: 'つづける', music: '風の音', on: 'オン', off: 'オフ', leave: '谷の口へ',
  path: '谷の口の小道', pathSub: (n) => `足あと ${n}`, lands: { plain: '平らな谷', brook: '小川の谷', rocks: '石の林', bamboo: '竹の谷', moon: '月の谷', shore: '海の口' }, landsHead: '好きに並べる谷', opensAt: (n) => `${n}人のあと`, clock: '十二の正時', passer: '通りすがり', passerDone: 'もう行った', hear: '谷の名をきく',
  pieces: {
    D: { name: '壺', what: '音が通ると「とん」。音はそのまま進む。' }, B: { name: '竹筒', what: '音が通ると「かっ」。音はそのまま進む。' }, L: { name: '鈴', what: '音が通ると「ちん」。音はそのまま進む。' }, R: { name: '返し石', what: '音をくるりと返し、来た道をもどらせる。' },
    '/': { name: '斜め石', what: '音を直角に曲げる。たたくと向きが変わる。' }, S: { name: '分かれ石', what: '音がまっすぐと右の二手になる。力は余計にいる。' }, w: { name: '水たまり', what: '音がゆっくり歩く。このマスだけ三拍。' }, F: { name: '蛙', what: '聞いてから四拍休み、いちばん大きな声で言いなおす。' }, M: { name: '苔', what: '音はここでおしまい。余った音を消すのに。' },
  }, buy: 'ひとつ替える', have: (n) => `${n}こ`, notYet: (n) => `${n}人目のお客さんから`, poor: '小石が足りない', lent: (n) => `お客さんが小石を${n}こ貸してくれた`,
  voices: { D: 'とん', B: 'かっ', L: 'ちん' },
  fault: (f) => f.kind === 'silent' ? 'なにも鳴らない。音の通り道に置いてみよう。' : f.kind === 'missing' ? `${f.n}つ目の「${JA.voices[f.v]}」がまだない。` : f.kind === 'early' ? `${f.n}つ目が${f.by}マス早い。遠くに置けば、遅くなる。` : f.kind === 'late' ? `${f.n}つ目が${f.by}マス遅い。近くに置けば、早くなる。` : f.kind === 'voice' ? `${f.n}つ目は、間は合ってる。声は「${JA.voices[f.v]}」。` : `「${JA.voices[f.v]}」がひとつ多い。${f.n}つ目だ。`,
  askCost: '小石10こで、どこがちがうか教えてくれる', right: 'もう合ってるよ。手を打ってごらん。',
  reward: (n) => `小石 +${n}`, used: (n, l) => `使ったのは${n}こ。谷の記録は${l}こ`, best: '新記録！あなたの名前になりました', ways: (n) => `あなたの${n}とおり目`, oneWay: '一方向だけでできた', next: '次の人を見る', stay: 'ここで聞いている',
  tip: { drag: '壺を、打ち石の近くのマスへ運んでみて。|壺を、打ち石の近くのマスへドラッグ。|スティックでマスを選び、Aで置く。', far: '遠くに置くと、すこし遅くなる。打ってみて。', back: '灰色の返し石をたたくと、なにをする石かわかるよ。', turn: '斜め石は、たたくと向きが変わる。', hold: 'マスを押したままにすると、そこを通る音だけ聞こえる。', out: '外へ運べば、しまえる。' }, faint: 'ここで息がきれた。', full: 'もう袋にない',
  name: '谷の名', nameHead: 'この谷の名', nameText: 'この二十文字を友だちに伝えると、同じ節を聞いて、その人のやり方で並べられます。', nameNone: '名がつくのは、音が1つから11までの谷です。', nameIn: '友だちにもらった谷の名', nameBad: 'そんな谷はないみたい。文字をたしかめて。', nameHint: '例：ABCDE-FGHJK-LMNPQ-RSTUV', close: 'よし',
  clockHead: '十二の正時', clockText: '正時になると、その谷がひとりで手を打つ。', hour: (h) => `${h}時`, choose: '谷を選ぶ', listen: '聞く', edit: '並べる', clear: '空にする', day: '一日を聞く', dayNone: 'まず、どこかの正時に谷を。', stop: 'とめる', twelve: '十二の正時がぜんぶ鳴る。これで一日。',
  allDone: '二十人が谷に入りました', allText: '谷が話せるようになった。これからは正時ごとに、ひとりで手を打つ。', reset: '最初から',
};
const EN: Words = {
  title: 'One Clap Valley', blurb: 'Clap once. Let the valley say the rest.', tapStone: 'Tap the stone.', enter: 'Into the valley', goOn: 'Back to the valley', settings: 'Settings', help: 'How to play',
  helpLines: ['Clap, and the sound walks off in four directions, an eighth of a second for each square. Jars, bamboo and bells ring as it passes. Farther is later.', 'A guest hums a rhythm. Drag things onto the squares, clap and listen. When it sounds the same, it is done. No clock, no losing.', 'Every four squares and every thing it meets make the sound a little fainter, until it is gone.', 'Hold a square to hear only the sounds that came past it.', 'Keys: arrows move, Space takes and sets, C claps, X turns, Z takes back, H hums again. Gamepad: stick, A takes and sets, X claps, B takes back, Y turns.'],
  clap: 'Clap', again: 'Hum again', back: 'Clear all', ask: 'Ask the way', gate: 'Gate', pause: 'A short rest', resume: 'Go on', music: 'Wind', on: 'On', off: 'Off', leave: 'To the gate',
  path: 'The path at the gate', pathSub: (n) => (n === 1 ? '1 trail of footprints' : `${n} trails of footprints`), lands: { plain: 'Plain', brook: 'Brook', rocks: 'Rocks', bamboo: 'Bamboo', moon: 'Moon', shore: 'Shore' }, landsHead: 'Empty valleys to play in', opensAt: (n) => `after ${n}`, clock: 'Twelve hours', passer: 'Passer-by', passerDone: 'Walked on', hear: 'Valley name',
  pieces: {
    D: { name: 'Jar', what: 'Rings low as the sound passes. The sound walks on.' }, B: { name: 'Bamboo', what: 'Knocks dry as the sound passes. The sound walks on.' }, L: { name: 'Bell', what: 'Rings bright as the sound passes. The sound walks on.' }, R: { name: 'Back stone', what: 'Sends the sound back the way it came.' },
    '/': { name: 'Slant stone', what: 'Turns the sound a corner. Tap it to turn it.' }, S: { name: 'Fork stone', what: 'One sound goes on, one turns right. Costs extra breath.' }, w: { name: 'Puddle', what: 'The sound wades: three beats for this square.' }, F: { name: 'Frog', what: 'Hears it, waits four beats, says it again at full voice.' }, M: { name: 'Moss', what: 'The sound ends here. Good for what is too much.' },
  }, buy: 'Trade for one', have: (n) => `You have ${n}`, notYet: (n) => `From guest ${n} on`, poor: 'Not enough pebbles', lent: (n) => `Your guest lends you ${n} pebbles`,
  voices: { D: 'low', B: 'dry', L: 'bright' },
  fault: (f) => f.kind === 'silent' ? 'Not a sound. Put something in its way.' : f.kind === 'missing' ? `Sound ${f.n} is missing, a ${EN.voices[f.v]} one.` : f.kind === 'early' ? `Sound ${f.n} is ${f.by} early. Farther is later.` : f.kind === 'late' ? `Sound ${f.n} is ${f.by} late. Nearer is sooner.` : f.kind === 'voice' ? `Sound ${f.n} is on time, but it should be ${EN.voices[f.v]}.` : `One ${EN.voices[f.v]} sound too many: number ${f.n}.`,
  askCost: 'For 10 pebbles your guest tells you what is off', right: 'It is right already. Clap.',
  reward: (n) => `+${n} pebbles`, used: (n, l) => `${n} things used. The valley's record is ${l}`, best: 'A new record, in your name!', ways: (n) => `Your way number ${n}`, oneWay: 'With one direction only', next: 'See who is next', stay: 'Stay and listen',
  tip: { drag: 'Drag the jar to a square near the clapping stone.|Drag the jar to a square near the clapping stone.|Choose a square with the stick, set it down with A.', far: 'One square farther is a little later. Clap and hear.', back: 'Tap the grey back stone to see what it does.', turn: 'Tap a slant stone to turn it.', hold: 'Hold a square to hear only what came past it.', out: 'Drag a thing outside to take it back.' }, faint: 'It ran out of breath here.', full: 'None left in the bag',
  name: 'Name', nameHead: 'The name of this valley', nameText: 'Read these twenty letters to a friend. They will hear this rhythm and can set it up their own way.', nameNone: 'A valley needs 1 to 11 sounds to have a name.', nameIn: "Write a friend's valley name", nameBad: 'No such valley. Check the letters.', nameHint: 'like ABCDE-FGHJK-LMNPQ-RSTUV', close: 'Good',
  clockHead: 'Twelve hours', clockText: 'On the hour, that valley claps by itself.', hour: (h) => `${h} o'clock`, choose: 'Choose a valley', listen: 'Listen', edit: 'Set it up', clear: 'Empty it', day: 'Hear the whole day', dayNone: 'Give one of the hours a valley first.', stop: 'Stop', twelve: 'All twelve hours have a sound. That is a day.',
  allDone: 'All twenty have come in', allText: 'The valley can talk now. From here on it claps by itself on the hour.', reset: 'Start over',
};
export const TEXT: Record<Lang, Words> = { en: EN, ja: JA, zh: ZH };
export const words = (ctx: Ctx): Words => TEXT[langOf(ctx)];
