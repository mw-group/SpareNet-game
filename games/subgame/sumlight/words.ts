// Every word the player reads, in English, Japanese and Chinese, each written for itself.
import type { Three } from './ask-kit';
import type { CharmId, WeaponId } from './dungeon';

export type Lang = 'en' | 'ja' | 'zh';
const AT: Record<Lang, 0 | 1 | 2> = { en: 0, ja: 1, zh: 2 };
let grade = 12;
/** The school year of the player: the youngest read words written for them. */
export function readAs(year: number): void { grade = year || 12; }
/** Japanese in kana with spaces up to year 3, short Chinese up to year 2; everybody else gets the usual words. */
const forYoung = (t: Three, lang: Lang): string | undefined => (lang === 'ja' && grade < 4 ? YOUNG.get(t)?.[0] : lang === 'zh' && grade < 3 ? YOUNG.get(t)?.[1] : undefined);
export const say = (t: Three, lang: Lang, ...a: (string | number)[]): string => a.reduce<string>((s, v, i) => s.replace(`{${i}}`, String(v).replace('-', '−')), forYoung(t, lang) ?? t[AT[lang]]);

export const T: Record<string, Three> = {
  title: ['Sumlight', '数あかり', '算灯'],
  subtitle: ['Every right answer lights the way', '答えがともる、塔のぼり', '算对一题，亮一盏灯'],
  start: ['New climb', 'はじめから', '重新开始'],
  goFresh: ['Start', 'はじめる', '开始'],
  change: ['Other questions', '学年をかえる', '换年级'],
  pickSchool: ['First your school', 'がっこうをえらぼう', '先选你的学校'],
  goOn: ['Go on', 'つづきから', '继续'],
  notebook: ['Notebook', 'ノート', '笔记本'],
  rank: ['Ranking', 'ランキング', '排行榜'],
  back: ['Back', 'もどる', '返回'],
  best: ['Best {0}', 'ベスト {0}', '最高分 {0}'],

  pickYear: ['Which questions would you like?', 'どの学年の問題にする？', '想做哪个年级的题？'],
  primary: ['Primary school', 'しょうがっこう', '小学'],
  lower: ['Lower secondary', '中学校', '初中'],
  upper: ['Upper secondary', '高校', '高中'],
  yearP: ['Primary {0}', '小{0}', '小{0}'],
  yearL: ['Lower {0}', '中{0}', '初{0}'],
  yearU: ['Upper {0}', '高{0}', '高{0}'],
  pickMode: ['How strong should the ink be?', '敵の強さは？', '敌人要多强？'],
  calm: ['Calm', 'のんびり', '轻松'],
  usual: ['Lively', 'ふつう', '普通'],
  brave: ['Fierce', 'てごわい', '困难'],
  calmLine: ['Slow foes, five hearts', '敵はゆっくり、ハート5つ', '敌人很慢，五颗心'],
  usualLine: ['A fair fight, four hearts', 'ほどよい相手、ハート4つ', '势均力敌，四颗心'],
  braveLine: ['Fast and strong. One fall ends the climb', '速くて強い。倒れたらそこで終わり', '又快又强，倒下就结束'],
  sameAsk: ['The questions are the same in all three.', '問題はどれを選んでも同じです。', '三种难度的题目都一样。'],

  floor0: ['The Warm Cellar', 'ぬくもりの地下室', '暖光地窖'],
  floor1: ['The Flooded Archive', '水びたしの書庫', '浸水书库'],
  floor2: ['The Garden of Dials', '日時計の庭', '日晷花园'],
  floor3: ['The Furnace', '大かまど', '大熔炉'],
  floor4: ['The Lamp Room', '灯の間', '灯室'],
  floorNo: ['Floor {0}', '{0} 階', '第 {0} 层'],
  boss0: ['The Big Drop', '大しずく', '大墨滴'],
  boss1: ['Old Rubber', '古けしゴム', '老橡皮'],
  boss2: ['The Compass Beetle', 'コンパス甲虫', '圆规甲虫'],
  boss3: ['The Divider', 'しきりの巨人', '分界巨人'],
  boss4: ['The Crossed-Out', 'バツの主', '叉叉之主'],

  use: ['Use', 'つかう', '使用'],
  dodge: ['Dodge', 'よける', '闪避'],
  move: ['Move', 'いどう', '移动'],
  hintMove: ['Tap the stone with the answer|Click the stone with the answer, or use the arrow keys|Walk to the stone with the answer: left stick', '答えの石をタップしよう|答えの石をクリック。矢印キーでも歩ける|左スティックで、答えの石まで歩こう', '点一下写着答案的石碑|点一下写着答案的石碑，也可以用方向键走|用左摇杆，走到答案的石碑前'],
  how: ['Tap a thing to walk there and use it. Drag to walk, tap the floor to dodge|Arrow keys or W A S D to walk, Space to use or dodge. Or click|Left stick to walk, A to use or dodge', 'ものをタップで使う。なぞって歩き、床をタップでよける|矢印キーか WASD で歩く。スペースで使う・よける|左スティックで歩く。A で使う・よける', '点东西就走过去使用；拖动走路，点空地闪避|方向键或 WASD 走路，空格使用或闪避，也可以用鼠标点|左摇杆走路，A 使用或闪避'],
  hintStone: ['Is this the answer? Tap to choose it|Is this the answer? Press Space|Is this the answer? Press A', 'これが答え？ タップでえらぶ|これが答え？ スペースキーでえらぶ|これが答え？ A でえらぶ', '这是答案吗？点一下就选它|这是答案吗？按空格选它|这是答案吗？按 A 选它'],
  hintUse: ['Tap when something glows|Space when something glows|A when something glows', '光るもののそばでタップ|光るもののそばでスペースキー|光るもののそばで A', '走到发光的东西旁边，点一下|走到发光的东西旁边，按空格|走到发光的东西旁边，按 A'],
  hintDodge: ['Tap anywhere to dodge|Space to dodge|A to dodge', 'タップでよける|スペースキーでよける|A でよける', '点一下就能闪避|按空格闪避|按 A 闪避'],
  hintFight: ['Your {0} strikes by itself when foes are near', '敵が近いと、{0}は自然に動く', '敌人靠近时，{0}会自己出手'],
  hintStill: ['Stand still and time stands still. Take your time', '立ちどまれば時間も止まる。ゆっくり考えて', '站着不动，时间也会停下，慢慢想'],
  askLock: ['Light the right stone', '正しい石に灯をともそう', '点亮正确的石碑'],
  askBridge: ['Step on the plank worth {0}', '{0} になる板をふもう', '踩上等于 {0} 的木板'],
  askLamps: ['Light the lamps from least to greatest', '小さいほうから、じゅんにともそう', '从小到大点亮这些灯'],
  askWeights: ['Which weights make {0} together?', 'あわせて {0} になるようにのせよう', '选几个砝码，凑成 {0}'],
  askBoss: ['The answer breaks its guard', '正しい答えで守りがくずれる', '答对就能破开它的防护'],
  askShield: ['Break the seal', '封を解こう', '解开封印'],
  askChest: ['A question for the lock', '錠の問い', '锁上的题'],
  nowChest: ['Only one of the three will open. Better prize, harder question', '開くのは三つのうち一つだけ。よい品ほど、問いはむずかしい', '三个箱子只能开一个，东西越好，题越难'],
  spring: ['The lamp oil warms you. One heart more', '灯の油がからだを温める。ハートがひとつふえた', '灯油的暖意传遍全身，多了一颗心'],
  full: ['Fully rested', 'すっかり元気', '体力已满'],
  asleep: ['The chest has fallen asleep. Try another one', '箱は眠ってしまった。ほかの箱へ', '箱子睡着了，试试别的吧'],
  waves: ['Clear', 'かたづいた', '清理完毕'],
  lit: ['The lamp is lit!', '灯がともった！', '灯亮了！'],
  opened: ['The way is open', '道がひらいた', '路开了'],
  toStairs: ['Up the stairs', '上の階へ', '上楼'],
  right: ['Right!', '正解！', '答对了！'],
  rightAgain: ['There you go!', 'できた！', '做出来了！'],
  almost: ['Not quite. Look:', 'おしい。見てみよう', '差一点，来看看'],
  gotIt: ['I see', 'わかった', '明白了'],
  close: ['Not now', 'やめておく', '先不做'],
  took: ['You have found:', '手に入れた', '得到了'],
  swap: ['Change tool', '道具をかえる', '换工具'],
  newTool: ['It stays in your bag. Change tools in the pause menu', 'かばんに入る。ひと休みの画面で持ちかえられる', '会放进背包，暂停时可以更换'],

  pause: ['A short rest', 'ひと休み', '休息一下'],
  resume: ['Go on', 'つづける', '继续'],
  quit: ['To the title', 'タイトルへ', '回到标题'],
  kept: ['Your climb is kept', 'ここまでの記録は残る', '进度会保存'],
  fell: ['Your light went out', '灯が消えた', '灯灭了'],
  fellLine: ['The great lamp of this floor calls you back', 'この階の大きな灯が呼びもどしてくれる', '这一层的大灯把你叫了回来'],
  again: ['Once more', 'もう一度', '再来一次'],
  over: ['The climb ends here', '塔のぼりはここまで', '这次攀登到此为止'],
  won: ['The lamp burns again', '灯がともった', '灯又亮了'],
  score: ['Score', 'スコア', '得分'],
  newBest: ['New best', '新記録', '新纪录'],
  solved: ['Right at once', '一度で正解', '一次答对'],
  learnt: ['Missed, then solved', 'まちがえて覚えた', '错过后学会'],
  time: ['Time', 'かかった時間', '用时'],
  nextYear: ['Next: {0}', 'つぎは {0}', '下一站：{0}'],

  bookLine: ['Right at once / slips', '一度で正解 / まちがい', '一次答对 / 出错'],
  bookEmpty: ['Not met yet', 'まだ出会っていない', '还没遇到过'],
  bookBack: ['This comes back soon', 'もうすぐまた出る', '很快会再出现'],
};

export const WEAPON_NAMES: Record<WeaponId, [Three, Three]> = {
  pointer: [['Pointer', '指し棒', '教鞭'], ['Slim and quick', '細くて速い', '细长轻快']],
  ruler: [['Long Ruler', '長ものさし', '长尺'], ['Reaches far', '遠くまでとどく', '够得很远']],
  chalk: [['Bright Chalk', '光るチョーク', '亮粉笔'], ['Flies at foes from afar', '離れた敵へ飛んでいく', '从远处飞向敌人']],
  square: [['Set Square', '三角定規', '三角板'], ['Flies out and comes back', '飛んでいって、もどってくる', '飞出去再飞回来']],
  fan: [['Protractor Fan', '分度器のおうぎ', '量角扇'], ['Sweeps wide and pushes back', '広くなぎはらい、押しもどす', '大范围横扫，把敌人推开']],
  compass: [['Great Compasses', '大コンパス', '大圆规'], ['Draws a full circle round you', 'まわりにぐるりと円をえがく', '绕身画出一个整圆']],
  abacus: [['Abacus', 'そろばん', '算盘'], ['Three beads that find their foe', '三つの珠が敵を追う', '三颗算珠追着敌人飞']],
  nib: [['The Master’s Nib', '師匠のペン', '师父的笔'], ['A line of light through all of them', '光の線がすべてをつらぬく', '一笔光线，贯穿所有敌人']],
};
export const CHARM_NAMES: Record<CharmId, [Three, Three]> = {
  heart: [['Heart Lamp', 'ハートの灯', '心灯'], ['One heart more', 'ハートがひとつふえる', '多一颗心']],
  boots: [['Light Boots', '羽の長靴', '轻羽靴'], ['You walk faster', '足が速くなる', '走得更快']],
  cloak: [['Ink Cloak', '墨のマント', '墨斗篷'], ['Dodge again sooner', 'すぐにまたよけられる', '更快再次闪避']],
  lens: [['Clear Lens', 'すんだレンズ', '清明镜'], ['One wrong answer disappears', 'まちがいの答えがひとつ消える', '每题去掉一个错误答案']],
  oil: [['Lamp Oil', '灯の油', '灯油瓶'], ['Every cleared room heals a little', '部屋をぬけるたび少し回復', '每过一个房间恢复一点']],
};

/** What is told between the floors: a few lines, always to be skipped with one tap. */
export const STORY: Three[][] = [
  [
    ['On the hill stood a lamp that burned on right answers. It lit every road at night.', '丘の上に、正しい答えで燃える灯がありました。夜の道は、どこもその光で明るかったのです。', '山丘上有一盏灯，靠正确的答案燃烧，夜里照亮每一条路。'],
    ['Last night it went out. Ink has crept up the tower and swallowed the numbers.', 'ゆうべ、その灯が消えました。墨が塔をはいのぼり、数をのみこんだのです。', '昨夜灯灭了。墨水爬上塔楼，把数字都吞了下去。'],
    ['The master is away. You are the apprentice, and you have the small lantern.', '師匠は留守。弟子のあなたの手には、小さなランタンがひとつ。', '师父不在家。你是徒弟，手里有一盏小提灯。'],
  ],
  [
    ['The Big Drop leaves a crumpled page. It is one of yours, from your first year here.', '大しずくが、くしゃくしゃの紙を落としました。弟子入りした年の、あなたのものです。', '大墨滴留下一张皱巴巴的纸，是你刚拜师那年写的。'],
    ['There is a red cross on it. You remember being ashamed and throwing it away.', '赤いバツがついています。はずかしくて捨てたのを、思い出しました。', '上面有个红叉。你想起来了，当时觉得丢脸，就把它扔了。'],
  ],
  [
    ['More pages float in the archive. Some are from pupils long before you.', '書庫には、もっとたくさんの紙がうかんでいました。ずっと昔の弟子のものもあります。', '书库里漂着更多的纸，有些是很久以前的徒弟写的。'],
    ['One is from the master. It is crossed out as well.', '一枚は師匠のもの。そこにもバツがありました。', '有一张是师父的，上面也有红叉。'],
  ],
  [
    ['The ink is not wicked. It is made of everything that was crossed out and thrown away.', '墨は、わるものではありませんでした。バツをつけて捨てられたものが、集まってできたのです。', '墨水并不坏。它是被划掉、被扔掉的东西聚起来的。'],
    ['It only wants to be worked out once more.', 'もう一度、解いてほしいだけなのです。', '它只是想被人再算一遍。'],
  ],
  [
    ['Above the furnace there is only the lamp room. Something tall is waiting in the dark.', 'かまどの上には、もう灯の間しかありません。暗がりに、背の高いものが待っています。', '熔炉上面只剩灯室。黑暗中，有个高高的影子在等着。'],
    ['It holds all the pages. You can see your own among them.', 'すべての紙をかかえています。あなたの紙も見えました。', '它抱着所有的纸，你看见了自己的那几张。'],
  ],
  [
    ['You work out the last line together. The red crosses fade, and the lamp catches fire.', 'さいごの一行を、いっしょに解きました。赤いバツがうすれ、灯に火がつきます。', '你和它一起算完最后一行。红叉慢慢变淡，灯亮了起来。'],
    ['The master comes home and finds a new shelf in the tower, full of crossed-out pages.', '帰ってきた師匠は、塔に新しい棚を見つけました。バツのついた紙が、ぎっしり並んでいます。', '师父回来，发现塔里多了一个架子，摆满了打过叉的纸。'],
    ['“Keep them,” says the master. “That is where the light comes from.”', '「とっておきなさい」と師匠は言いました。「光は、そこから生まれるのだから」', '“留着吧，”师父说，“光就是从那里来的。”'],
  ],
];

/** The same words for children who cannot read many characters yet: Japanese in kana (years 1 to 3), short Chinese (years 1 and 2). */
const YOUNG = new Map<Three, [string?, string?]>();
const young = <K extends string>(from: Record<K, Three>, to: Partial<Record<K, [string?, string?]>>): void => { for (const k of Object.keys(to) as K[]) YOUNG.set(from[k], to[k]!); };
young(T, {
  subtitle: ['こたえが ともる、とうのぼり'], change: ['がくねんを かえる'], pickYear: ['なんねんせいの もんだい？', '你几年级？'],
  pickMode: ['てきの つよさは？', '敌人多强？'], calmLine: ['てきは ゆっくり、ハート5つ', '敌人慢，五颗心'], usualLine: ['ちょうど いい あいて、ハート4つ', '四颗心'], braveLine: ['はやくて つよい。たおれたら おしまい', '敌人快，倒下就结束'],
  sameAsk: ['もんだいは どれも おなじだよ。', '题目都一样。'],
  floor0: ['ぬくもりの ちかしつ', '暖暖的地下室'], floor1: ['みずびたしの としょしつ', '进水的书房'], floor2: ['ひどけいの にわ', '太阳钟花园'], floor3: ['おおきな かまど', '大火炉'], floor4: ['ランプの へや', '灯的房间'],
  floorNo: ['{0} かい'], boss0: ['おおしずく', '大墨点'], boss1: ['ふるい けしゴム'], boss2: ['コンパスむし', '圆规虫'], boss3: ['しきりの きょじん', '大石人'], boss4: ['バツの おうさま', '叉叉大王'],
  hintMove: ['こたえの いしを タップしよう|こたえの いしを クリックしよう|ひだりスティックで、こたえの いしまで あるこう', '点一下答案|点一下答案|推左摇杆，走到答案那里'],
  how: ['タップで つかう。なぞって あるく。ゆかを タップで よける|やじるしキーで あるく。スペースキーで つかう・よける|ひだりスティックで あるく。A で つかう・よける', '点东西就用，拖着走路，点地上躲开|方向键走路，空格用东西、躲开|左摇杆走路，A 用东西、躲开'],
  hintStone: ['これが こたえ？ タップで えらぼう|これが こたえ？ スペースキーで えらぼう|これが こたえ？ A で えらぼう', '是它吗？点一下|是它吗？按空格|是它吗？按 A'],
  hintUse: ['ひかったら タップ|ひかったら スペースキー|ひかったら A', '发光了，点一下|发光了，按空格|发光了，按 A'],
  hintDodge: ['タップで よける|スペースキーで よける|A で よける', '点一下，躲开|按空格，躲开|按 A，躲开'],
  hintFight: ['てきが ちかいと、{0}が ひとりでに うごくよ', '走近敌人，会自己打'], hintStill: ['とまると じかんも とまる。ゆっくり かんがえよう', '站住，慢慢想'],
  askLock: ['ただしい いしを ともそう'], askBridge: ['{0} に なる いたを ふもう', '踩等于 {0} 的木板'], askLamps: ['ちいさい ほうから ともそう', '从小到大点灯'], askWeights: ['あわせて {0} に しよう', '凑成 {0}'],
  askBoss: ['ただしい こたえで よわくなるよ', '答对它就变弱'], askShield: ['まもりを こわそう', '答对就打开'], askChest: ['かぎの もんだい', '开箱子的题'],
  nowChest: ['あけられるのは ひとつだけ。★が おおいほど むずかしいよ', '只能开一个箱子'], spring: ['ランプの あぶらで ぽかぽか。ハートが ひとつ ふえた', '多了一颗心'], full: ['すっかり げんき', '心满了'],
  asleep: ['はこは ねてしまった。ほかの はこへ', '箱子睡着了，换一个'], waves: ['やったね', '打完了'], lit: ['あかりが ついた！'], opened: ['みちが ひらいた'], toStairs: ['うえの かいへ'], right: ['せいかい！'],
  almost: ['おしい。みてみよう'], close: ['やめておく', '不做了'], took: ['てに いれた'], swap: ['どうぐを かえる'], newTool: ['かばんに はいるよ。「ひとやすみ」で かえられる', '暂停时可以换'],
  pause: ['ひとやすみ'], kept: ['ここまでの きろくは のこるよ', '会记住你走到哪'], fell: ['あかりが きえた'], fellLine: ['おおきな ランプが よびもどして くれるよ', '大灯带你回来了'], again: ['もういちど'], over: ['きょうは ここまで', '今天到这里'],
  won: ['ランプが ともった'], newBest: ['しんきろく'], solved: ['せいかい', '答对'], learnt: ['おぼえた', '学会'], time: ['じかん'],
  bookLine: ['いちどで せいかい / まちがい', '答对 / 答错'], bookEmpty: ['まだ であって いない', '还没遇到'], bookBack: ['もうすぐ また でるよ', '还会再来'],
});
const both = <K extends string>(from: Record<K, [Three, Three]>, to: Record<K, [string, string, string?]>): void => { for (const k of Object.keys(to) as K[]) { YOUNG.set(from[k][0], [to[k][0]]); YOUNG.set(from[k][1], [to[k][1], to[k][2]]); } };
both(WEAPON_NAMES, {
  pointer: ['さしぼう', 'ほそくて はやい', '打得快'], ruler: ['ながい ものさし', 'とおくまで とどく', '打得远'], chalk: ['ひかる チョーク', 'とおくの てきへ とんでいく', '会飞出去'], square: ['さんかくじょうぎ', 'とんでいって、もどってくる', '飞出去再回来'],
  fan: ['ぶんどきの おうぎ', 'ひろく はらって おしもどす', '一扫一大片'], compass: ['おおきな コンパス', 'まわりに ぐるりと まるを かく', '转一圈'], abacus: ['そろばん', '3つの たまが てきを おいかける', '珠子会追敌人'], nib: ['せんせいの ペン', 'ひかりの せんが ぜんぶ つらぬく', '一道光打一排'],
});
both(CHARM_NAMES, {
  heart: ['ハートの ランプ', 'ハートが ひとつ ふえる'], boots: ['はねの ながぐつ', 'あしが はやくなる'], cloak: ['すみの マント', 'すぐに また よけられる', '躲得更勤'], lens: ['すんだ レンズ', 'まちがいが ひとつ きえる', '去掉一个错的'], oil: ['ランプの あぶら', 'へやを ぬけると すこし げんきに なる', '过一间，加一点心'],
});
const TALES: [string, string?][][] = [
  [['おかの うえに、ただしい こたえで ひかる ランプが ありました。', '山上有一盏灯，答对题，它就会亮。'], ['きのうの よる、ランプが きえました。すみが かずを のみこんだのです。', '昨天夜里，灯灭了。墨水把数字吃掉了。'], ['せんせいは おでかけ。あなたの てには、ちいさな あかりが ひとつ。', '师父不在家。你有一盏小灯，去点亮它吧。']],
  [['おおしずくが、くしゃくしゃの かみを おとしました。むかし あなたが かいた かみです。', '大墨点留下一张纸，是你以前写的。'], ['あかい バツが ついています。はずかしくて すてた かみでした。', '上面有个红叉。那时你不好意思，把它扔了。']],
  [['としょしつには、もっと たくさんの かみが うかんでいました。', '书房里漂着好多纸。'], ['せんせいの かみも あります。そこにも バツが ありました。', '也有师父写的，上面也有红叉。']],
  [['すみは、わるものでは ありません。バツを つけて すてられた かみから うまれたのです。', '墨水不坏。它是从扔掉的纸里来的。'], ['もういちど、といて ほしいだけ なのです。', '它只想让人再算一次。']],
  [['のこるは ランプの へやだけ。くらい なかで、だれかが まっています。', '只剩灯的房间了。黑黑的，有谁在等你。'], ['かみを ぜんぶ かかえています。あなたの かみも みえました。', '它抱着所有的纸，也有你的。']],
  [['さいごの もんだいを、いっしょに ときました。バツが きえて、ランプが ともります。', '你和它一起算完最后一题。红叉不见了，灯亮了。'], ['かえってきた せんせいは、あたらしい たなを みつけました。バツの かみが いっぱいです。', '师父回来，看见架子上放满了有红叉的纸。'], ['「とっておきなさい。ひかりは、そこから うまれるんだよ」', '“留着吧，”师父说，“光就是从那里来的。”']],
];
STORY.forEach((part, i) => part.forEach((line, k) => YOUNG.set(line, TALES[i][k])));
