// Every word of the game in Japanese, English and Chinese.
import type { Ctx } from '../../../engine/api/core';
import type { Gear, Kind } from './rules';

export type Lang = 'ja' | 'en' | 'zh';
export type Words = Record<Lang, string>;
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });
export const TEXT = {
  title: w('Plus Minus Yard', 'プラスマイナス解体所', '正负拆车场'),
  tagline: w('Your gun breaks nothing. It decides what crashes into what.', '撃っても壊れない銃。決めるのは、なにとなにがぶつかるか。', '这把枪打不坏东西，它只决定谁撞上谁。'),
  start: w('Open the yard', '開場', '开工'), yards: w('Yards', '現場えらび', '选场子'), bench: w('Workbench', '作業台', '工作台'), book: w('Six-shot book', '六発の帳面', '六发册子'), night: w('Night shift', '夜勤', '夜班'),
  back: w('Back', 'もどる', '返回'), again: w('One more shift', 'もう一番', '再守一晚'), next: w('Next yard', 'つぎの現場', '下一场'), rank: w('Ranking', 'ランキング', '排行榜'),
  pause: w('Tea break', 'ひとやすみ', '歇口气'), resume: w('Back to work', '仕事にもどる', '接着干'), retry: w('Start over', 'はじめから', '重来'), leave: w('Leave the yard', '現場を出る', '离开场子'),
  car: w('Tap the car', '車をたたいて', '点那辆车'), dog: w('Now tap the dog', 'つぎは犬', '再点那只狗'),
  same: w('Same signs push apart', '同じ記号は、はじきあう', '同号会弹开'),
  skip: w('Hold on the ground to skip a sign', '地面を長おしで、記号をひとつ飛ばせる', '长按空地，换下一个号'),
  turnTip: w('Wrong sign next? Tap the muzzle to turn it', '記号が逆なら、銃口をたたいて裏返す', '号不对？点一下枪口就翻过来'),
  farTip: w('Farther and heavier hits harder', '遠いほど、重いほど、強くぶつかる', '越远越重，撞得越狠'),
  won: w('Gate shut. Good night.', '門、よし。おつかれさま。', '门关好了，收工。'), lost: w("They're off to town.", '町へ行っちまった。', '都跑镇上去了。'),
  clear: w('Yard cleared!', 'かたづいた！', '拆干净了！'), empty: w('Six shots, and something still stands.', '六発うって、まだ残ってる。', '六发打完，还有没拆的。'),
  yardNo: w('Yard {n}', '現場 {n}', '第 {n} 场'), page: w('Page {n}', '第 {n} 問', '第 {n} 题'), shots: w('Shots', '発数', '开枪'), hard: w('Hardest hit', '最強の一撃', '最狠一撞'), chain: w('Longest chain', '最長の連鎖', '最长连撞'), time: w('Time held', '守った時間', '守了多久'),
  starGate: w('Not one plate lost', '門板を一枚も失わない', '门板一格没少'), starHard: w('One hit of {n} points', '一撃で {n} 点', '一次撞出 {n} 分'), starShots: w('At most {n} shots', '{n} 発以内', '开枪不超过 {n} 发'),
  copper: w('Copper', '銅線', '铜线'), buy: w('Fit it', '取り付ける', '装上'), full: w('Fitted', '取り付けずみ', '装满了'), poor: w('Not enough copper', '銅線が足りない', '铜线不够'), from: w('From yard {n}', '現場 {n} から', '第 {n} 场起'), bought: w('Fitted!', '付いた！', '装好了！'),
  fewest: w('Fewest', '最少', '最少'), best: w('Best', '最高', '最好'), nightShut: w('The night shift opens after yard 15', '夜勤は、現場15のあとに開く', '夜班在第 15 场以后开放'), bookShut: w('The six-shot book opens after yard 3', '六発の帳面は、現場3のあとに開く', '六发册子在第 3 场以后开放'),
  choose: w('The ground changes. Which way?', '現場が変わる。どれにする？', '场子要变样了，选一样'),
  belt: w('Belt', 'ベルト', '传送带'), dark: w('Power cut', '停電', '停电'), bounce: w('Bouncy walls', 'はねる壁', '弹墙'), rich: w('Twice the scrap', 'くず鉄二倍', '废铁加倍'), towers: w('Magnet towers', '磁石の塔', '磁塔'),
  beltIs: w('Scrap drifts to the right', 'くず鉄が右へ流れる', '废铁一直往右走'), darkIs: w('Only signs shine', '光るのは記号だけ', '只有带号的发光'), bounceIs: w('Walls hurt what flies into them', '壁に飛ばすと痛い', '撞上墙也会受伤'), richIs: w('The crane is generous', 'クレーンが気前よく落とす', '吊车多放一倍'), towersIs: w('Scrap round a tower turns minus', '塔のそばのくず鉄は−になる', '塔边上的废铁都带负号'),
  goal: w('All 45 stars. The yard is yours.', '星45こ、ぜんぶ。この現場はきみのもの。', '45 颗星全齐，这场子归你了。'), newFace: w('Zero learnt a new face, and the gun got new paint!', 'ゼロに新しい顔。銃もぬり替えた！', '小零学会了新表情，枪也换了新漆！'),
  ending: w('Fifteen yards, quiet at last. Now the night shift is yours.', '十五の現場が、やっと静かになった。夜勤もまかせたよ。', '十五个场子都安静了，以后的夜班也交给你。'),
  keys: w('Mouse: click a thing    Keys: ← → choose, Space fire, S skip, F turn', 'マウス：ものをクリック　　キー：← → えらぶ、Space 撃つ、S 飛ばす、F 裏返す', '鼠标：点东西　　键盘：← → 选，空格开枪，S 跳号，F 翻号'),
  pad: w('Right stick aims, A or RT fires, X skips, Y turns', '右スティックでねらう、A か RT で撃つ、X 飛ばす、Y 裏返す', '右摇杆瞄准，A 或 RT 开枪，X 跳号，Y 翻号'),
  touch: w('Tap a thing to put a sign on it', 'ものをたたくと、記号がつく', '点哪样东西，就给它贴上记号'),
  record: w('A new record!', '新記録！', '新纪录！'),
} satisfies Record<string, Words>;
export const fill = (t: Words, lang: Lang, n: number | string): string => t[lang].replace('{n}', String(n));

export const YARD_NAMES: Words[] = [
  w('Front Gate', '正門', '门口'), w('Barrel Hill', 'ドラム缶の山', '油桶山'), w('Old Bus Stop', '古いバス停', '旧公交站'), w('Crane Yard', 'クレーンの下', '吊车下'), w('Press Hall', 'プレス場', '压车间'),
  w('Tyre Slope', 'タイヤ坂', '轮胎坡'), w('Battery Row', 'バッテリー棚', '电瓶架'), w('Rat Hole', 'ネズミ穴', '老鼠洞'), w('Magnet Tower', '磁石の塔', '磁塔'), w('The Dock', '船着き場', '码头'),
  w('The Belt', 'ベルト場', '传送带'), w('Twin Towers', 'ふたつの塔', '双塔'), w('Loading Bay', '積み込み口', '装货口'), w('Power Cut', '停電の夜', '停电'), w('Power Plant', '古い発電所', '老电厂'),
];
/** What a yard has to teach, said while the lamps come on. */
export const YARD_TIPS: Words[] = [
  w('Far and heavy. That is the whole trade.', '遠くて、重い。この仕事はそれだけだ。', '远一点，重一点，这行就这点本事。'),
  w('Barrels are good for one bang. The engines are far off, and better.', 'ドラム缶は一回きり。遠いエンジンのほうが強い。', '油桶只能用一次。发动机远一点，可是更狠。'),
  w('Too hard to break? Same sign on both, and off it goes.', '壊せない？　同じ記号をつけて、はじき飛ばせ。', '拆不动？贴两个同号，把它弹出去。'),
  w('The dozer minds only what falls from above. Save the cars.', 'ブルドーザーは上から落とせ。車はとっておけ。', '推土块只怕天上掉下来的，车先留着。'),
  w('Wait till it opens its mouth. Then feed it iron.', '口を開けるまで待て。それから鉄を食わせろ。', '等它张嘴，再把铁块送进去。'),
  w('No sign sticks to rubber. Throw something at it.', 'ゴムには記号がつかない。ものをぶつけろ。', '橡胶人贴不上号，拿东西撞它。'),
  w('These wear a plus from birth. One minus is enough.', '生まれつきプラスのやつだ。マイナス一発でいい。', '这种天生带正号，一枪负的就够了。'),
  w('The rats steal our signs. Rude.', 'ネズミに記号を取られる。失礼な。', '老鼠会把记号偷走，真没礼貌。'),
  w('Round the tower all scrap is minus. One plus, and it comes running.', '塔のまわりのくず鉄は、みんな−。＋一発で飛んでくる。', '塔边上的废铁都是负号，贴一个正号，全过来了。'),
  w('Two hooks, two signs. Give it the car, it swings it for you.', 'フックは＋と−。車をやれば、振り回してくれる。', '两个钩子一正一负。把车给它，它替你抡。'),
  w('Everything drifts. Wait for the piece you want.', 'ぜんぶ流れていく。ほしいものが来るまで待て。', '东西一直在走，等你要的那一件过来。'),
  w('Between two towers there is a line where nothing moves.', '塔と塔のあいだに、なにも動かない線がある。', '两座塔中间，有一条线上什么都不动。'),
  w('Little iron here. Knock the load off the truck.', '鉄が少ない。トラックの荷を落とせ。', '这儿铁少，先把翻斗车的货撞下来。'),
  w('The lamps go out soon. Remember what lies where.', 'もうすぐ明かりが消える。場所をおぼえておけ。', '灯快灭了，记住东西在哪儿。'),
  w('Watch the needle. When it is full, plus is minus.', '針を見ろ。いっぱいになると、＋と−が入れかわる。', '看着指针，走到头，正负就换过来。'),
];
export const KINDS: Partial<Record<Kind, Words>> = {
  dog: w('Plier Dog', 'ペンチ犬', '钳子狗'), drum: w('Drum Man', 'ドラム缶男', '铁皮桶人'), dozer: w('Dozer', 'ブルドーザー', '推土块'), rubber: w('Tyre Boy', 'ゴム男', '橡胶人'), plusbot: w('Ever-Plus', 'いつもプラス', '常正机'), rat: w('Wire Rat', '電気ネズミ', '偷电鼠'), tower: w('Magnet Tower', '磁石の塔', '磁塔'), truck: w('Tipper', 'ダンプ', '翻斗车'), press: w('The Press', 'プレス', '压车机'), crane: w('Twin Hook', '双頭クレーン', '双头吊'), coil: w('The Plant', '発電所', '老电厂'),
};
export const PART_NAMES: Record<keyof Gear, Words> = { coil: w('Coil', 'コイル', '线圈'), load: w('Loader', '装填機', '上弹'), hold: w('Long life', '長もち', '长效'), plates: w('Gate plates', '門板', '门板'), again: w('Same again', 'もう一回', '连号'), earth: w('Earth wire', 'アース', '地线'), chain: w('Pair shot', '二枚抜き', '串联') };
export const PART_TEXTS: Record<keyof Gear, Words> = {
  coil: w('Signs pull 20% harder. Faster, and sooner in the way of something.', '引く力が20%アップ。速いぶん、途中でぶつかりやすい。', '吸力多两成。飞得更快，也更容易半路撞上。'),
  load: w('The gun is ready 0.05 s sooner.', '次の一発が0.05秒はやくなる。', '每一枪快 0.05 秒。'),
  hold: w('A sign lasts two seconds longer.', '記号が2秒ながくもつ。', '记号多留 2 秒。'),
  plates: w('One more plate on the gate.', '門板が一枚ふえる。', '大门多一块板。'),
  again: w('A turn of the muzzle comes back every 6 seconds.', '6秒ごとに、裏返しが一回もどる。', '翻号每 6 秒补回一次。'),
  earth: w('New button: a marked thing lets go all its force. Plus throws away, minus sweeps together.', '新しいボタン：記号の力を一気に放す。＋は飛ばし、−は集める。', '新按钮：带号的东西把力一次放完，正号推开，负号拉拢。'),
  chain: w('One shot marks two neighbours. They do not push each other.', '一発で、となりあう二つに記号。おたがいは、はじかない。', '一枪贴两个挨着的，它们自己不互相推。'),
};
/** Zero talks after a great crash, A-Man between two waves. */
export const ZERO_SAYS: Words[] = [
  w('I am never plus about minus.', '次はマイナス。気分はプラスだよ。', '下一发是负的，我的心情是正的。'), w('Eleven points! Ten would have done.', '十一点！十点でよかったのに。', '十一分！其实十分就够了。'), w('I counted that twice. It was that good.', 'いまの、二回数えたよ。', '刚才那下我数了两遍。'),
  w('So many at once. I ran out of fingers.', 'いっぺんに来た。指が足りない。', '一次这么多，我手指头不够用了。'), w('My sum says: ouch.', '計算結果。「いたい」。', '算出来了，答案是“疼”。'), w("That was somebody's first car.", 'だれかの、はじめての車だったのに。', '那可是谁家的第一辆车啊。'),
];
export const AMAN_SAYS: Words[] = [
  w("Don't chase it. Bring it something.", '追うな。ぶつけてやれ。', '别追它，拿东西去迎它。'), w('Thirty years, and the gate still sticks.', '三十年たっても、この門は固い。', '三十年了，这门还是不好关。'), w('First look at what hangs. Then at who walks.', 'まず吊りものを見ろ。それから歩くやつだ。', '先看吊着什么，再看谁在走。'), w('A quiet yard is a clean yard.', '静かな現場は、いい現場だ。', '场子安静，才算干净。'),
];
