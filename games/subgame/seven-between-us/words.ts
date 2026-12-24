// Every word of the game in three languages.
import type { Ctx } from '../../../engine/api/core';
import type { Gear, Kind, Odd } from './rules';

export type Lang = 'en' | 'ja' | 'zh';
export type Words = Record<Lang, string>;
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });
export const fill = (t: Words, lang: Lang, ...values: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_, i: string) => String(values[Number(i)]));

export const TEXT = {
  title: w('SEVEN BETWEEN US', '弾はぜんぶで七つ', '一共只有七颗'),
  tagline: w('One street, seven corks. Miss, and he has your ammo.', '通りにある弾は七つだけ。はずせば、だれかの弾になる。', '整条街只有七颗子弹，你打空的那颗，会被别人捡去打你。'),
  start: w('Hats on', '帽子をかぶる', '戴好帽子'), go: w('Go', '行く', '出发'), next: w('Next town', '次の町へ', '去下一个镇'), again: w('This street again', 'この通りをもう一度', '这条街再来'), once: w('Again', 'もう一度', '再来一次'),
  map: w('Towns', '町', '镇子'), shop: w('Shop', '店', '铺子'), wall: w('Hat wall', '帽子のかべ', '帽子墙'), fair: w('Hat day', '帽子の市', '赶集日'), rank: w('Ranking', '順位', '排行榜'), back: w('Back', 'もどる', '返回'), on: w('Carry on', 'つづける', '继续'), leave: w('Leave town', '町を出る', '离开这个镇'), sound: w('Rest', 'ひとやすみ', '歇一下'),
  street: w('Street {0} of 3', '{0}本目の通り', '第 {0} 条街'), left: w('{0} to come', 'あと{0}人', '还有 {0} 人'), buy: w('Buy {0}', '買う {0}', '买 {0}'), full: w('All bought', '買いきった', '买齐了'), wear: w('Wear it', 'かぶる', '戴上'), worn: w('On your head', 'かぶっている', '戴着呢'), off: w('Take off', 'はずす', '脱下'), put: w('Put on', 'つける', '用上'), level: w('Step {0} of {1}', '{0}/{1}段', '第 {0}/{1} 级'), later: w('More goods after town {0}', '町{0}のあとに、品物がふえる', '打完第 {0} 个镇，会有新货'),
  won: w('Good day to you all.', 'みなさん、ごきげんよう。', '各位，慢走。'), lost: w('Bareheaded!', '帽子ゼロ！', '帽子没了！'), lostTip: w('Your buttons are safe. The hats come back full.', 'ボタンはそのまま。帽子は全部もどる。', '纽扣都留着，帽子重新戴满。'), oneHat: w('One hat found again', '帽子が一つもどった', '捡回一顶帽子'),
  hats: w('Hats knocked off', '落とした帽子', '打掉的帽子'), streets: w('Three streets', '通り三本', '三条街'), town: w('The town', '町', '整个镇'), sum: w('Buttons', 'ボタン', '纽扣'), clean: w('No hat lost: the donkey is impressed', '帽子を一つも落とさなかった。ロバも感心', '一顶没掉，连驴都佩服'), notClean: w('Lose no hat, and the donkey gives a badge', '帽子を一つも落とさなければ、ロバの記章', '一顶不掉，能拿驴徽章'),
  best: w('Best {0}', '最高 {0}', '最好 {0}'), record: w('A new best!', '新記録！', '新纪录！'), fairTip: w('They keep coming. New rule every 40 hats.', '人が次々に来る。40こごとに決まりが変わる。', '人一直来，每打掉 40 顶换一条规矩。'), oddTip: w('Win it once for 100 buttons.', '一度勝てばボタン100こ。', '赢一次给 100 颗纽扣。'), shut: w('Opens when the mayor has no hats left', '町長の帽子がなくなったら開く', '赢了镇长以后开'), need: w('{0}/50', '{0}/50', '{0}/50'), wallTip: w('Knock off 50 of a kind and it is yours to wear.', '同じ帽子を50こ落とすと、かぶれる。', '同一种帽子打掉 50 顶，就能戴。'),
  first: w('Get there first', '先に拾おう', '抢先捡到'),
  popTouch: w('Tap the red button: a shot at the nearest one', '赤いボタンで、近い人を撃つ', '点红色按钮，打最近的人'), popKeys: w('Point with the mouse and click', 'マウスでねらって、クリック', '用鼠标指着他，点一下'), popPad: w('RT shoots at the nearest one', 'RTで、近い人を撃つ', '按 RT，打最近的人'),
  hold: w('Hold the red button and drag to aim', '赤いボタンをおしたまま動かすと、ねらえる', '按住红色按钮拖动，可以自己瞄'),
  brim: w('His brim is up. Roll!', 'つばが上がった。ころがれ！', '帽檐翘了，滚！'), rollTouch: w('Blue button', '青いボタン', '蓝色按钮'), rollKeys: w('Space', 'スペース', '空格'), rollPad: w('A', 'A', 'A'),
  two: w("He can't shoot what you're holding", '持っていれば、撃たれない', '攥在你手里，他就没得打'), donkey: w('Pockets full too long: the donkey tells on you. Shoot!', '持ちすぎだと、ロバに言いつけられる。撃とう！', '攥太久了，驴要告状，快打！'), full7: w('Hands full. Shoot one first', '手がいっぱい。まず一つ撃とう', '拿满了，先打一颗'),
  rain: w('Rain: corks roll twice as far', '雨。弾が倍ころがる', '下雨了，塞子滚得远一倍'), train: w('When the bell rings, off the rails', 'かねが鳴ったら、線路からはなれて', '铃响了就离开铁轨'), night: w('In the dark you see only the red', '暗がりでは、赤だけが見える', '暗处只看得见红点'), noon: w('Noon again', 'また昼に', '又是正午'), catchHint: w('Roll into a cork that flies at you: caught!', '飛んでくる弾に、ころがってぶつかれば、とれる', '塞子飞来时朝它滚，就能接住'),
  keys: w('WASD walk · mouse aims, click shoots · Space rolls', 'WASDで歩く・マウスでねらい、クリックで撃つ・スペースでころがる', 'WASD 走 · 鼠标瞄准，点击打 · 空格滚'), pad: w('Stick walks · right stick aims · RT shoots · A rolls', '左で歩く・右でねらう・RTで撃つ・Aでころがる', '左摇杆走 · 右摇杆瞄 · RT 打 · A 滚'), touch: w('Left thumb walks, right thumb shoots and rolls', '左の親指で歩き、右の親指で撃つ、ころがる', '左手走路，右手打和滚'),
  end1: w('The mayor puts on his last hat, takes it off again, and bows.', '町長はさいごの帽子をかぶりなおし、ぬいで、おじぎをした。', '镇长把最后一顶帽子戴好，又摘下来，鞠了一躬。'), end2: w('"The hatter needs an apprentice who can count."', '「帽子屋は、数えられる弟子をさがしておる。」', '“帽匠正缺一个会数数的徒弟。”'), end3: w('Hat day and four odd streets are open now.', '帽子の市と、四つのかわった通りが開いた。', '赶集日和四条特别街开了。'),
};

export const TOWN_NAMES: Words[] = [
  w('Button', 'ボタンの町', '纽扣镇'), w('Thimble', 'ゆびぬきの町', '顶针镇'), w('Loaf', 'パンの町', '面包镇'), w('Hatblock', '帽子型の町', '帽模镇'), w('Spur', '拍車の町', '马刺镇'), w('Threeways', '三つまたの町', '三岔镇'), w('Pockets', 'からポケットの町', '空口袋镇'),
  w('Mirror', '鏡の町', '镜子镇'), w('Parasol', '日がさの町', '遮阳镇'), w('Twobang', '二ちょうの町', '双响镇'), w('Lantern', '夜店の町', '夜市镇'), w('Railway', '線路の町', '铁轨镇'), w('Drizzle', '雨の町', '雨镇'), w('Hat Town', '帽子の町', '帽子镇'),
];
export const TOWN_TIPS: Words[] = [
  w('Seven corks lie about. Whoever picks one up can shoot.', '弾が七つ落ちている。拾った人が撃てる。', '地上七颗塞子，谁捡到谁能打。'), w('A cork in your hand is a cork nobody shoots at you.', '手の中の弾は、だれにも撃たれない弾。', '攥在手里的塞子，没人能拿来打你。'), w('Bakers wear two hats. The first shot only says hello.', 'パン屋は帽子を二つかぶる。一発目はごあいさつ。', '胖子戴两顶，第一枪只是打招呼。'),
  w('The hatter wears six and kicks them in your way.', '帽子屋は六つかぶり、けってたてにする。', '帽匠戴六顶，掉了还踢过来挡路。'), w('Quick hands. Listen for the spurs.', '早撃ちがいる。拍車の音に耳をすまそう。', '快手举枪快，听马刺声。'), w('Three sorts at once. Look who has a cork.', '三とおりの人が来る。弾を持つ人を見よう。', '三种人一起来，先看谁手里有塞子。'), w('Pickpockets never shoot. They keep three corks.', 'すりは撃たない。三つもかかえてにげる。', '扒手不打人，只揣着三颗跑。'),
  w('The twins throw corks to each other. Reach in between.', 'ふたごは弾を投げあう。間に手をのばそう。', '双胞胎互相扔塞子，半路可以截。'), w('Her parasol stops corks. She folds it to shoot.', '日がさは弾をはじく。撃つときだけ、とじる。', '阳伞挡塞子，她要打的时候才收起来。'), w('They wait for two corks, then shoot twice.', '二つそろうと、つづけて二発撃つ。', '双枪客捡满两颗，连打两枪。'), w('Evening. Corks roll under the stalls and out again.', '夕暮れ。弾は屋台の下にころがり、また出てくる。', '傍晚。塞子滚进摊子底下，过会儿又出来。'),
  w('The little train takes corks along and brings them back.', '小さな汽車が弾をさらい、また運んでくる。', '小火车把塞子带走，再从另一头送回来。'), w('Wet ground. Everything rolls far.', '地面がぬれて、よくころがる。', '地是湿的，什么都滚得远。'), w('The mayor: ten hats, and he hides corks in them.', '町長は帽子が十。弾をかくしている。', '镇长戴十顶帽子，里面还藏塞子。'),
];
export const KINDS: Record<Kind, Words> = {
  folk: w('Neighbour', '町の人', '镇民'), stout: w('Baker', 'パン屋', '胖子'), quick: w('Quick hand', '早撃ち', '快手'), thief: w('Pickpocket', 'すり', '扒手'), parasol: w('Parasol lady', '日がさの婦人', '阳伞夫人'), twogun: w('Two-gun', '二ちょう拳銃', '双枪客'), hatter: w('The hatter', '帽子屋', '帽匠'), twin: w('Twin sister', 'ふたご', '双胞胎'), mayor: w('The mayor', '町長', '镇长'),
};
export const PARTS_TEXT: Record<keyof Gear, { name: Words; tip: Words }> = {
  band: { name: w('Firm hat band', 'じょうぶな帽子ひも', '结实帽带'), tip: w('One more hat on your head.', '帽子が一つふえる。', '头上多叠一顶帽子。') }, shoes: { name: w('Good shoes', 'いいくつ', '好鞋'), tip: w('You walk faster.', '足が速くなり、先に拾える。', '走得快，抢得到更远的塞子。') }, roll: { name: w('Long roll', '長いころがり', '远滚'), tip: w('Roll farther, and again sooner.', '遠くへ、何度もころがれる。', '滚得更远，歇得更短。') },
  pocket: { name: w('Big pocket', '大きなポケット', '大口袋'), tip: w('Hold one more cork.', '弾をもう一つ持てる。', '多拿一颗，街上就更安静。') }, ricochet: { name: w('Bouncy cork', 'はねる弾', '弹墙'), tip: w('Corks bounce once more.', '弾がかべに、もう一度はねる。', '塞子多弹一次墙。') },
};
export const ODDS: Record<Odd, Words> = { three: w('Only three corks', '弾は三つだけ', '只有三颗'), five: w('Only five corks', '弾は五つだけ', '只有五颗'), quick: w('Quick hands only', '早撃ちばかり', '全是快手'), catch: w('Hands off: roll to pick up', '拾えるのは、ころがったときだけ', '只有滚着才能捡') };
export const RULE_TEXT: Words[] = [TEXT.noon, TEXT.rain, TEXT.train, TEXT.night];

export const QIQI: Words[] = [
  w('Two for me, one for him, and four having a rest.', 'わたしが二つ、あの人が一つ、四つはお休み中。', '我两颗，他一颗，还有四颗在歇着。'), w('I came to make hats. I seem to be collecting them.', '帽子を作りに来たのに、集めてばかり。', '我是来学做帽子的，怎么净在收帽子。'), w("Please don't pick that up. Oh, you did.", 'それ、拾わないで。あ、拾った。', '那颗别捡。唉，捡了。'), w('Six, seven. All here.', '六つ、七つ。そろってる。', '六颗，七颗。都在。'),
];
export const MAYOR: Words[] = [w('Ten hats, young lady. One for every promise.', '帽子は十。約束の数だけ、かぶっておる。', '十顶帽子，小姑娘，答应过几件事就戴几顶。'), w('Has anyone seen the other two corks? No? Good.', '残りの二つを見た者は？ いない？ けっこう。', '有谁看见另外两颗塞子了？没有？很好。'), w('You count well. That worries me.', '数えるのがうまいな。困ったものだ。', '你数得很清楚，这可不太好办。')];
export const HATTER: Words[] = [w('Mind the felt!', 'フェルトに気をつけて！', '小心毛毡！'), w('That one took me a week.', 'それ、一週間かかったんだ。', '那顶我做了一个星期。'), w("Fine. You're hired.", 'わかった。採用だ。', '行，录用你了。')];
