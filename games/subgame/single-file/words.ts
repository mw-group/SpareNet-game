// Everything that is said in Single File, in three languages, each written for itself.
import type { Act, AllyId, Id } from './rules';

export interface Line { en: string; ja: string; zh: string }
export type Lang = keyof Line;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS = {
  title: l('Single File', '一列でまいります', '排成一列上山'),
  sub: l('The monsters are in the queue too. Mind who stands behind you.', '妖怪も同じ列に並んでいる。うしろに立つのは、だれ？', '妖怪也在排队。看好你后面站的是谁。'),
  start: l('Up we go', '山へ', '上山'), on: l('Go on', 'つづき', '接着走'), map: l('The mountain', '山の道', '山路图'), clouds: l('Road over the clouds', '雲の上の道', '云上的路'), school: l('Moves', '手ぐせ', '手法'),
  go: l('Go', '進む', '走'), back: l('Step back', '一手もどす', '退一步'), again: l('Line up again', '並びなおす', '再排一次'), next: l('Next climb', '次の坂へ', '下一段坡'), resume: l('Back in line', '列にもどる', '回到队里'), rest: l('A short rest', 'ひと休み', '歇一下'), home: l('Home', 'はじめへ', '回标题'),
  ready: l('Off we go', '出発', '出发'), atFirst: l('As at first', 'はじめの並び', '原来的排法'), pickHint: l('Tap someone to put them in line. Tap again to take them out.', '人をタップで列に入れる。もう一度タップで外す。', '点一个人，让他进队；再点一下，请他出来。'), full: l('Every place needs somebody.', '空いた場所に人を入れて。', '空位要站满人。'),
  hintFront: l('Whoever is in front acts, then goes to the back.', '先頭の人が動いて、いちばんうしろへ。', '队头的人动手，然后去队尾。'),
  hintDrag: l('The stone will hit her. Drag someone one place over.', '石がこの子を打つよ。となりへ引っぱると、入れかわる。', '石头要打她了。往旁边拖一格，两个人就换位置。'),
  hintGood: l('Stone hits stone. That is the whole trick.', '石が石を打つ。それがこの山のコツ。', '石头打石头，窍门就在这里。'),
  hintTired: l('They just moved. Let them stand a turn.', 'いま動いた人は、一回おやすみ。', '刚换过的，歇一回再换。'),
  hintHerb: l('Medicine goes to whoever is next. Monsters too.', '薬は次の人へ。妖怪でも、おかまいなし。', '药给后面那一位，妖怪也照给。'),
  hintLook: l('Hold someone to see whom they will hit.', '長く押すと、その人がだれを打つかわかる。', '按住一个人，看他会打到谁。'),
  hintArm: l('Once more to swap. Move away to let go.', 'もう一度おすと入れかわる。動くとやめる。', '再按一下就换，移开就不换。'),
  after: l('Behind', 'うしろ', '后面'), last: l('Last', '最後', '队尾'), first: l('At first', 'もとの手', '本来的'), pickStop: l('Climb', '坂', '坡'), whoFirst: l('Tap whoever goes first.', '一番に入る人をタップ。', '点一个人，让他先走。'), listen: l('Tap to go on', 'タップで先へ', '点一下继续'),
  newcomer: l('New: ', 'はじめまして：', '新来的：'), whenFront: l('When in front: ', '先頭に来たら：', '轮到他时：'),
  won: l('The rest gave up and went home.', 'ほかのみなさんは、お帰りになりました。', '他们等不及，下山了。'), lost: l('Everyone is sitting down. Try another order.', 'みんな座りこんだ。順番を変えてみよう。', '大家都坐下了。换个次序再走。'), stuck: l('It got dark before anybody gave way.', 'だれもゆずらないまま、日が暮れた。', '谁也不让谁，天都黑了。'),
  flagPass: l('Got through', '通りぬけた', '过去了'), flagWhole: l('Nobody sat down', 'だれも座らなかった', '没人坐下'), flagOthers: l('With two others', '二人入れかえた', '换两个人'), flagGold: l('Within {n} turns, no step back', '{n}回以内、もどさず', '{n} 回合内，没退步'), flagFewer: l('One fewer', 'ひとり少なく', '少带一个'),
  turns: l('Turn', '回', '回合'), coins: l('coins', '文', '路钱'), learn: l('Learn: {n}', '習う：{n}文', '学：{n} 钱'), later: l('After climb {n}', '{n}番目の坂のあと', '过第 {n} 段坡以后'), poor: l('Not enough coins yet.', '路銀が足りない。', '路钱还不够。'), using: l('In use', '使用中', '在用'), use: l('Use', '使う', '用这套'),
  schoolHint: l('New moves are not stronger. They reach elsewhere.', '新しい手は強いとはかぎらない。とどく場所がちがう。', '新手法不一定更重，是打的位置不一样。'),
  few: l('One fewer', 'ひとり少なく', '少带一个'), fewHint: l('One place stays empty.', 'ひとり分、空けておく。', '留一个位置空着。'),
  wave: l('Group {n}', '{n}組目', '第 {n} 批'), farthest: l('Farthest: group {n}', 'いちばん遠く：{n}組目', '最远：第 {n} 批'), five: l('Choose five.', '五人えらんで。', '选五个人。'), cloudEnd: l('We got past {n} groups.', '{n}組をやりすごした。', '一共走过了 {n} 批。'), cloudsShut: l('Open after the last climb', '最後の坂のあとで', '走完最后一段坡再来'),
  gate: l('The gate is open. Who goes first?', '門があいた。だれが一番に入る？', '门开了。让谁走第一个？'), lit: l('The lamp is lit. {name} was first.', '灯がともった。一番のりは{name}。', '灯亮了。第一个到的是{name}。'), ends: l('Endings: {n} of 9', '終わり方：{n}／9', '尾声：{n}／9'),
  gateAgain: l('The gate', '山の門', '山门'),
};
export type Word = keyof typeof WORDS;

export const NAMES: Record<Id, Line> = {
  carrier: l('Pole Dan', '段さん', '阿担'), lamp: l('Glow', 'ほたる', '小荧'), herb: l('Granny Balm', '薬ばあ', '药婆'), archer: l('North', 'ホクト', '北北'), umbrella: l('The Umbrella', '傘の客', '伞客'), drum: l('Dom', 'ドン', '鼓手咚'), monkey: l('Monkey', 'サル', '猴子'), wall: l('Uncle Wall', '壁おじ', '墙叔'),
  stone: l('Stone', '石ころ', '石头'), tit: l('Tit', '山がら', '山雀'), vine: l('Vine Granny', 'つるばば', '藤婆'), mist: l('Mist Child', '霧わらし', '雾童'), mud: l('Mud Ox', '泥牛', '泥牛'), fish: l('Wooden Fish', '木魚どん', '木鱼精'), shade: l('The Shadow', '影の客', '影子客'), snow: l('Snow Lady', '雪むすめ', '雪娘'), snake: l('Two-Head', '二つ首', '双头蛇'), echo: l('Echo Stone', 'ひびき石', '响石'), gate: l('Gate Boy', '門わらし', '山门童'), pine: l('Old Pine', '老い松', '老松'), badger: l('Three-Eye', '三つ目だぬき', '三眼狸'), lord: l('The Mountain Lord', '山のぬし', '山主'),
};
export const PLACES: Line[] = [
  l('Foot of the mountain', 'ふもとの立て札', '山脚牌子'), l('Sparrow Bend', '小鳥の曲がり', '雀子弯'), l('Vine Bridge', 'つる橋', '藤桥'), l('In the Morning Mist', '朝霧の中', '晨雾里'), l('Under the Old Pine', '老い松の下', '老松树下'),
  l('Mud Hollow', '泥だまり', '泥塘'), l('Wooden Fish Rock', '木魚岩', '木鱼石'), l('The Cold Side', '日かげの坂', '背阴坡'), l('Snake Ridge', '蛇の背', '蛇脊'), l('Three-Eye’s Tea Stand', '三つ目の茶店', '三眼狸的茶摊'),
  l('Mouth of the Wind', '風の口', '风口'), l('Rubble Slope', 'がれ場', '碎石坡'), l('The Broken Wall', 'くずれ塀', '断墙'), l('The Last Long Climb', '最後の長い坂', '最后的长坡'), l('The Gate', '山の門', '山门'),
];
/** What they say when they join. */
export const JOIN: Record<AllyId, Line> = {
  carrier: l('I hit whoever’s behind me. Nothing personal.', 'うしろの人を打つだけです。うらみはないです。', '我只打后面那个，不看是谁。'), lamp: l('My light starts at the second one. Sorry, first one.', '光がとどくのは二人目から。一人目さん、ごめん。', '我的灯照第二个起，第一个对不住了。'),
  herb: l('Medicine is for the next in line.', '薬は、次の人にやるもんだ。', '药给下一位，谁来都一样。'), archer: l('I only see the very last one.', '見えるのは、いちばんうしろだけ。', '我眼里只有最后一个。'),
  umbrella: l('You look tired. The back of the queue is lovely.', 'お疲れでしょう。うしろは、いいですよ。', '您累了吧，后面风景好，请。'), drum: l('Next one goes twice!', '次の人、二回どうぞ！', '下一位，做两遍！'), monkey: l('Third one! It is always the third one!', '三人目！　いつも三人目！', '第三个！总是第三个！'), wall: l('I stand. Others get tired.', '立っている。疲れるのは、向こうだ。', '我站着，累的是他们。'),
};
/** What they say when they hit one of ours. */
export const OOPS: Record<AllyId, Line> = {
  carrier: l('Is that you? Oh.', 'あなたでしたか。あちゃあ。', '后面是您啊？哎呀。'), lamp: l('Too bright? Sorry!', 'まぶしかった？　ごめん！', '晃着你了？对不起！'), herb: l('I gave it to a monster. It feels wonderful.', '妖怪に飲ませちまった。元気になったよ。', '喂给妖怪了，它精神得很。'), archer: l('You were last. I did say.', '最後だったから。言ったよね。', '你站最后，我说过的。'),
  umbrella: l('Not you! Well. After them, then.', 'あなたじゃない！　まあ、うしろへ。', '不是请您……算了，也请。'), drum: l('Wrong next one!', '次の人、ちがう！', '不是这个下一位！'), monkey: l('Third! Rules are rules!', '三人目！　きまりだもん！', '你是第三个，规矩嘛！'), wall: l('You leaned on me.', '寄りかかったのは、そっちだ。', '是你靠过来的。'),
};
/** What a monster says when it hits another monster. */
export const BONK: Line[] = [l('Hey! Same side!', 'おい！　味方だぞ！', '喂！自己人！'), l('Who was that?!', 'だれだ、今の！', '谁打我？！'), l('You did that on purpose.', 'わざとだろう。', '你故意的吧。'), l('Watch the queue!', '列を見ろ、列を！', '看着点队！')];
/** What a monster says when it has had enough. */
export const LEAVE: Line[] = [l('I’ll come tomorrow.', '明日にする。', '明天再来。'), l('Too slow. I’m going.', '進まん。帰る。', '太慢了，不排了。'), l('My feet hurt.', '足がいたい。', '脚疼。'), l('Not worth it.', 'わりに合わん。', '不值当。')];
export const LORD: Line[] = [l('Three hundred years I have been second.', '三百年、ずっと二番目だ。', '三百年了，我总是第二个。'), l('No pushing. I push.', '押すな。押すのはわしだ。', '别挤，只有我能挤。'), l('…After you, then.', '……では、お先にどうぞ。', '……那，你们先请。')];
/** The last line of the story, by who went first. */
export const ENDS: Record<AllyId | 'lord', Line> = {
  carrier: l('Dan put down the pole. Nobody was behind him to hit.', '段さんは、はじめて棒をおろした。うしろには、だれも打つ人がいない。', '阿担头一回放下扁担。后面没有谁要打了。'), lamp: l('Her small light went into the big one, and nobody could tell them apart.', '小さな灯は大きな灯にまざって、もう見分けがつかない。', '小小的火放进大灯里，再也分不出哪一点是她的。'), herb: l('“Who is next?” she asked. Everyone took one step back.', '「次はだれだい」。みんな、一歩さがった。', '她问：“下一位？”大家一齐退了一步。'), archer: l('From up here even the last one could be seen quite clearly.', 'ここからは、いちばんうしろの人の顔まで、よく見えた。', '从这里往下看，最后那个人的脸也清清楚楚。'),
  umbrella: l('He held the umbrella over the lamp. It had begun to snow.', '傘は、灯の上にさしかけられた。雪がふりはじめていた。', '他把伞撑在灯上面。雪下起来了。'), drum: l('He drummed once. The mountain drummed back, twice.', 'ひとつ打つと、山がふたつ、打ちかえした。', '他敲了一下，山回了两下。'), monkey: l('Monkey was first and had no idea what to do about it.', '一番になったサルは、どうしていいかわからなかった。', '猴子得了第一，不知道拿它怎么办。'), wall: l('He stood beside the lamp, on the side the wind came from.', '壁おじは、灯の風上に立った。', '墙叔站到灯的旁边，风来的那一面。'),
  lord: l('He went in slowly. Behind him the whole queue was quiet, and then it cheered.', 'ぬしは、ゆっくり入っていった。列はしばらく静かで、それから、わっとわいた。', '他慢慢走进去。后面整条队静了一会儿，然后一起叫起好来。'),
};

const ORDINAL = ['', '1st', '2nd', '3rd', '4th'];
/** An act in words, put together out of what it does. */
export function told(a: Act, lang: Lang): string {
  const out: string[] = [], sign = (n: number): string => n > 0 ? '+' + n : '−' + -n, by = new Map<number, number[]>();
  for (const [p, hp] of a.hits) by.set(hp, [...by.get(hp) ?? [], p]);
  const where = (ps: number[]): string => {
    const near = ps.filter((p) => p > 0), far = ps.filter((p) => p < 0);
    const parts = lang === 'en' ? [...near.length ? [near.map((p) => ORDINAL[p]).join(', ') + ' behind'] : [], ...far.map((p) => p === -1 ? 'the last' : 'last but one')] : lang === 'ja' ? [...near.length ? ['うしろ' + near.join('・') + '番目'] : [], ...far.map((p) => p === -1 ? '最後の人' : '最後から2番目')] : [...near.length ? ['后面第 ' + near.join('、') + ' 位'] : [], ...far.map((p) => p === -1 ? '队尾' : '倒数第 2 位')];
    return parts.join(lang === 'en' ? ' and ' : lang === 'ja' ? 'と' : '和');
  };
  for (const [hp, ps] of by) out.push(`${where(ps)} ${sign(hp)}`);
  if (a.twice) out.push(lang === 'en' ? `${where(a.twice)} acts twice` : lang === 'ja' ? `${where(a.twice)}は次に2回動く` : `${where(a.twice)}下次做两回`);
  if (a.send) out.push(lang === 'en' ? a.send.length > 1 ? 'sent to the back, then the next 2nd too' : 'and sent to the back' : lang === 'ja' ? a.send.length > 1 ? '列の最後へ。次の2番目も' : '列の最後へ' : a.send.length > 1 ? '请到队尾，再请新的第 2 位' : '请到队尾');
  if (a.self) out.push(lang === 'en' ? `self ${sign(a.self)}` : lang === 'ja' ? `自分 ${sign(a.self)}` : `自己 ${sign(a.self)}`);
  return out.join(lang === 'en' ? '; ' : '、');
}
export const say = (line: Line, lang: Lang, n: string | number = ''): string => line[lang].replace(/\{n(ame)?\}/, String(n));
