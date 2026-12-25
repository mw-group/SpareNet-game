// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Task } from './run';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
type Pair = [string, string];
export interface Words {
  title: string; line: string; start: string; go: string; calls: string; train: string; wall: string; more: string; snow: string; help: string; close: string; pause: string; resume: string; again: string; out: string; map: string; closed: string; done: string;
  cols: string[]; rows: string[]; at(i: number, j: number): string; call(n: number): string; snowCall(n: number): string; list: Pair[]; who: number[];
  seat: string[]; seatHead: string; roll: string; sue: string; draw: string; drawYard: string; not: string; bends(n: number): string; narrow(w: string): string; legend: [string, string, string]; limit(s: number): string; free: string; saltLeft(n: number): string; straight: string;
  hints: Record<'both' | 'head' | 'tail' | 'swing' | 'back' | 'yard' | 'yardTail' | 'yardLamp' | 'stuck' | 'fold' | 'past' | 'calls' | 'late' | 'fog' | 'ice' | 'band' | 'bride' | 'salt' | 'stop' | 'lampHead', string>; say: [string, string, string]; swings(a: number, b: number): string; salted(a: number, b: number): string;
  won: string[]; late: string[]; scratch: string; words: string[]; time(a: number, b: number): string; secs(n: number): string; hits(n: number): string; clean: string; gold(p: number): string; framed: string; lesson: string; tight(w: string): string;
  skills: Pair[]; points(n: number): string; trainLine: string; trainFull: string; wallLine(n: number): string; empty: string; how: string; tasks: Record<Task, Pair>; lit(n: number): string; moreLine: string; snowLine: string; swapEnd: string; all: string; end: Pair; helpLines: string[];
}
const L = (s: string): Pair[] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()) as Pair);
/** Who speaks before each call: 0 Aman, 1 the old man, 2 the lamp boy, 3 the desk. */
const WHO = [3, 3, 1, 1, 0, 3, 2, 1, 3, 0, 1, 0];
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '车尾也有方向盘', line: '一辆车，两把方向盘，后面那位看不见前面。', start: '出车', go: '接着出车', calls: '十二次出车', train: '训练课', wall: '车库的墙', more: '街坊的托付', snow: '雪天', help: '怎么开', close: '知道了', pause: '靠边停一下', resume: '接着开', again: '再出一趟', out: '回消防站', map: '重画路线', closed: '十二次出车都办完以后，街坊才来敲门。', done: '办好了',
    cols: ['甲', '乙', '丙', '丁', '戊'], rows: ['一', '二', '三', '四', '五', '六'], at: (i, j) => `${'甲乙丙丁戊'[i]}街和${'一二三四五六'[j]}街的路口`, call: (n) => `第 ${n} 次`, snowCall: (n) => `雪天 · 第 ${n} 次`, who: WHO,
    list: L(`面包房冒烟|面包烤过头了。直直往北，三条街。
集市日|三街摆满了摊子，缆车还停在半空。你们自己看图。
学堂的树|孩子爬得上去，下不来。拐弯要把屁股先甩出去。
戏院|大吊灯卡住了。门在后院，得倒着进去，我来带路。
水塔|后面还在吗？这回是条死胡同，墙离得近。
年夜|三条街一起封了，别问我为什么。烟囱还在冒。
山上的疗养院|全城最远的一趟。我带了饼干，两份。
染坊后院|刚摆正又要甩。慢一点，墙不会让。
猫在钟楼|猫。对，又是那只。
码头仓库|大路封了？那就走小路，说不定还快些。
大雾|前面看不清？我从来就看不见前面。数街角。
修路|就剩最窄那条了。练了这么久，不就为这个。`),
    seat: ['两把都自己来', '小灯坐车尾', '小灯开车头'], seatHead: '谁坐哪儿', roll: '出发', sue: '苏姐来画', draw: '点路口，把路线连到旗子', drawYard: '连到旗子旁的路口，最后倒进院子', not: '路线还没连到旗子', bends: (n) => (n ? `${n} 个拐弯` : '一条直路'), narrow: (w) => `最窄 ${w} 米`, legend: ['随便过', '车尾要甩', '很窄'], limit: (s) => `${s} 秒内赶到`, free: '不赶时间', saltLeft: (n) => (n ? `还有 ${n} 条横街没走到` : '六条横街都走到了'), straight: '从站里一路倒着过去',
    hints: { both: '左手推杆往前开，右手管车尾|WASD 开车头，← → 管车尾|左摇杆转向，RT 走，右摇杆管车尾', head: '推杆往前开，往后倒|W 走，S 倒，A D 转向|左摇杆转向，RT 走，LT 倒', tail: '小灯在开。你只管车尾往哪边|小灯在开。← → 管车尾|小灯在开。右摇杆管车尾', swing: '车尾先往外甩，过了墙角再收', back: '卡住了，退一把再来', yard: '往后倒：车头松手，用车尾对准院子', yardTail: '小灯在倒车，用车尾对准院子', yardLamp: '往后倒就行，小灯看得见院子', stuck: '往回退一点', fold: '折得太弯了，退一把', past: '开过头了，往后倒，退到旗子旁边', calls: '叫小灯：外甩、摆正、跟住|叫小灯：1 外甩，2 摆正，3 跟住|叫小灯：X 外甩，A 摆正，B 跟住', late: '水桶队先顶着，慢慢来', fog: '只看得见二十五米，数着街角走', ice: '全程倒着走，车尾带路', band: '跟在队伍后面，车尾左右甩起来', bride: '新娘在车上，一下也不能蹭', salt: '每条横街都要走到', stop: '停在旗子旁边', lampHead: '他开得稳，拐弯靠你' }, say: ['外甩', '摆正', '跟住'], swings: (a, b) => `甩尾 ${a} / ${b}`, salted: (a, b) => `撒盐 ${a} / ${b}`,
    won: ['到了，一下没蹭', '到了，赶在前面', '梯子升起来了', '后面那位，干得好', '铃还没凉，人已经到了'], late: ['水桶队先到了', '事办完了，晚了一点', '他们用水桶顶住了'], scratch: '蹭到了，新娘请你们再来一次', words: ['刚才那个弯，是你拐的。', '我只看得见去过的地方。', '三十年了，我知道每家的后窗。', '我要拐了！三、二，你已经甩了？', '那面墙，今天看着特别近。', '苏姐说，下次铃响之前可以喝口茶。', '后面还在吗？在。那就好。'], secs: (n) => `${n} 秒`, time: (a, b) => `${a} 秒，限 ${b} 秒`, hits: (n) => `蹭了 ${n} 下`, clean: '一下没蹭', gold: (p) => `两条轮印叠了 ${p}%`, framed: '裱起来了，挂在车库墙上', lesson: '得到一堂训练课', tight: (w) => `苏姐：这一趟最窄的街角 ${w} 米。`,
    skills: [['车尾打角', '轮子能打得更斜，窄街角过得松一点'], ['倒车', '往后倒得更快，进院子省几秒'], ['过弯', '拐弯不用减那么多速度']], points: (n) => (n ? `还有 ${n} 堂没用` : '每次准时到，多一堂课'), trainLine: '练过的随时能退掉改选', trainFull: '练满了', wallLine: (n) => `轮印叠到七成就裱起来　${n} / 12`, empty: '还没有轮印', how: '白色是车头，红色是车尾，金色是叠在一起的地方',
    tasks: { bride: ['接一位新娘', '车身一下也不能蹭。慢慢开，没人催。'], stage: ['送大布景', '布景太宽，只能走 9 米以上的街。'], salt: ['下雪撒盐', '六条横街，每条都要走到。街边有雪，窄一点。'], ice: ['倒着送冰', '冰块要朝前放，所以从站里一路倒过去。'], swap: ['换个位置', '小灯开车头，你坐车尾，走这一趟。'], band: ['跟着游行', '跟在队伍后面，路上甩十下尾巴给大家看。'] }, lit: (n) => `点亮 ${n} / 30`, moreLine: '一处一件，做好了，那个路口的灯就亮。', snowLine: '同样十二次，街边有雪堆，每条街窄一点，丁街不通。', swapEnd: '坐过后面，才知道前面有多难为人。', all: '三十盏都亮了。石爷爷把三十年的徽章别在你们俩身上，一人一半。', end: ['十二次铃都接了', '石爷爷说，三十年来头一回，他觉得自己看见了前面。街坊们在门外排着队，有事想托你们。'],
    helpLines: ['车头加拖尾十六米。前面一把方向盘，车尾也有一把。', '往右推车尾的方向盘，车尾就往车的右边去。', '过窄街角：车尾先往外甩，车头过了墙角，再收回来。', '碰到墙不会坏，车会停住。往回退一点，再来。', '倒车时车头可以松手，它会自己跟着车尾。', '地上的红点是车头的路，白点是车尾的路。'],
  },
  ja: {
    title: 'うしろにもハンドル', line: 'まえの人は運転する。うしろの人は、信じる。', start: '出動', go: 'つづきへ', calls: '十二回の出動', train: '訓練', wall: '車庫の壁', more: 'ご近所の頼みごと', snow: '雪の日', help: '運転のしかた', close: 'わかった', pause: 'ちょっと停車', resume: 'つづける', again: 'もう一度出る', out: '消防署へもどる', map: '道を引きなおす', closed: '十二回の出動が終わると、ご近所が戸をたたきます。', done: '済',
    cols: ['イ', 'ロ', 'ハ', 'ニ', 'ホ'], rows: ['一', '二', '三', '四', '五', '六'], at: (i, j) => `${'イロハニホ'[i]}通りと${'一二三四五六'[j]}番通りの角`, call: (n) => `${n}回目`, snowCall: (n) => `雪の日・${n}回目`, who: WHO,
    list: L(`パン屋の煙|焼きすぎですって。北へまっすぐ、通り三つぶん。
市の日|三番通りは屋台でいっぱい。ロープウェイも宙づり。地図を見て。
学校の木|のぼれたけど、おりられん。曲がるときは、まず尻を外へ振る。
芝居小屋|シャンデリアが引っかかった。裏庭へはバックだ。わしが案内する。
水の塔|うしろ、まだいる？ こんどは袋小路。塀が近いよ。
おおみそか|通りが三つも通行止め。理由は聞かないで。
山の療養所|町でいちばん遠いところ。ビスケット、ふたり分持ちました。
染物屋の裏|まっすぐにしたら、すぐまた振る。ゆっくり。塀はどかんぞ。
時計台の猫|猫です。はい、またあの子。
波止場の倉庫|大通りが通れない？ なら裏道。そのほうが早いかも。
濃い霧|前が見えん？ わしはいつも見えん。角をかぞえろ。
工事中|残ったのは、いちばん細い道だけ。このために練習したんでしょ。`),
    seat: ['ふたつとも自分で', '灯くんがうしろ', '灯くんがまえ'], seatHead: 'だれがどこに', roll: '出発', sue: 'スーさんに頼む', draw: '角を押して、旗まで道をつなごう', drawYard: '旗のそばの角までつなぐ。最後はバックで庭へ', not: 'まだ旗までつながっていません', bends: (n) => (n ? `曲がり角 ${n}` : 'まっすぐ'), narrow: (w) => `最小 ${w}m`, legend: ['らくに通れる', 'うしろを振る', 'とても細い'], limit: (s) => `${s}秒以内に到着`, free: '急がなくていい', saltLeft: (n) => (n ? `あと${n}本、横の通りが残っている` : '六本ぜんぶ通ります'), straight: '署からずっとバックで行く',
    hints: { both: '左手で前へ、右手でうしろの車輪|WASDでまえ、← → でうしろ|左スティックで向き、RTで前へ、右スティックでうしろ', head: '押し上げて前へ、下げてバック|Wで前へ、Sでバック、A Dで向き|左スティックで向き、RTで前へ、LTでバック', tail: '運転は灯くん。うしろの向きだけ動かそう|運転は灯くん。← → でうしろ|運転は灯くん。右スティックでうしろ', swing: 'うしろは、まず外へ。角をすぎたら戻す', back: 'つかえた。下がってやりなおし', yard: 'バック。まえは手を放し、うしろで庭をねらう', yardTail: '灯くんがバック中。うしろで庭をねらおう', yardLamp: 'バックするだけ。庭は灯くんが見ている', stuck: '少し下がろう', fold: '折れすぎ。下がってやりなおし', past: '旗を通りすぎた。バックで戻ろう', calls: '灯くんに声を：外へ、まっすぐ、ついて|灯くんに声を：1 外へ、2 まっすぐ、3 ついて|灯くんに声を：X 外へ、A まっすぐ、B ついて', late: 'バケツ隊がもたせてる。ゆっくりで', fog: '見えるのは25mだけ。角をかぞえて', ice: 'ずっとバック。うしろが道案内', band: '行列のあとについて、うしろを左右に振ろう', bride: '花嫁が乗っている。かすりもしないで', salt: '横の通りをぜんぶ走ろう', stop: '旗のそばで止まろう', lampHead: '運転は安定。角はあなたしだい' }, say: ['外へ', 'まっすぐ', 'ついて'], swings: (a, b) => `ふりふり ${a} / ${b}`, salted: (a, b) => `塩まき ${a} / ${b}`,
    won: ['到着。かすりもせず', '到着。間に合った', 'はしごが上がった', 'うしろの人、おみごと', 'ベルが鳴りやむ前に着いた'], late: ['バケツ隊が先だった', '用は済んだ。少しおそかった', 'バケツでもたせてくれた'], scratch: 'こすった。花嫁さんが「もう一度」と', words: ['今の角、曲げたのはあなただよ。', 'わしに見えるのは、通ったあとだけだ。', '三十年だ。どこの家も裏窓で覚えとる。', '曲がるよ！ 三、二……もう振ってる？', '今日はあの塀、やけに近かったな。', 'つぎのベルまで、お茶にしていいって。', 'うしろ、まだいる？ いる。ならよし。'], secs: (n) => `${n}秒`, time: (a, b) => `${a}秒（${b}秒まで）`, hits: (n) => `${n}回こすった`, clean: 'かすりもせず', gold: (p) => `わだちの重なり ${p}%`, framed: '額に入れて、車庫の壁へ', lesson: '訓練をひとつ受けられます', tight: (w) => `スーさん「いちばん細い角は${w}mです」`,
    skills: [['うしろの切れ角', '車輪がもっと切れて、細い角に余裕ができる'], ['バック', '下がるのが速くなり、庭入れが早い'], ['コーナー', '曲がるとき、あまり落とさなくてすむ']], points: (n) => (n ? `残り ${n} 回` : '間に合うたびに、訓練がひとつ'), trainLine: 'いつでも取り消して選びなおせます', trainFull: 'きわめた', wallLine: (n) => `七割かさなれば額に入る　${n} / 12`, empty: 'まだわだちがない', how: '白はまえ、赤はうしろ、金は重なったところ',
    tasks: { bride: ['花嫁を送る', 'かすりもしないで。急がなくていい。'], stage: ['大きな書き割り', '幅があるので、9m以上の通りだけ。'], salt: ['雪に塩まき', '横の通り六本をぜんぶ。雪で少し細い。'], ice: ['氷をバックで', '氷は前向きに積む。だから署からずっとバック。'], swap: ['席をかわる', '灯くんがまえ、あなたはうしろ。'], band: ['行列のあとから', '行列について行き、うしろを十回振って見せる。'] }, lit: (n) => `明かり ${n} / 30`, moreLine: 'ひとつ終えると、その角に明かりがともる。', snowLine: '同じ十二回。雪で道が少し細く、ニ通りは通れない。', swapEnd: 'うしろに座ると、まえの苦労がわかる。', all: '三十の明かりがともった。石じいさんは三十年の記章を半分ずつ、ふたりの胸につけた。', end: ['十二回、ぜんぶ走りきった', '石じいさんは言った。三十年ではじめて、前が見えた気がすると。戸の外には、頼みごとのあるご近所が並んでいる。'],
    helpLines: ['あわせて十六メートル。まえにもうしろにもハンドルがある。', 'うしろのハンドルを右へ押すと、うしろは車の右へ行く。', '細い角では、うしろをまず外へ。まえが角をすぎたら戻す。', '塀に当たってもこわれない。止まるだけ。下がってやりなおそう。', 'バックのときは、まえは手を放していい。うしろについていく。', '赤い点はまえの道、白い点はうしろの道。'],
  },
  en: {
    title: 'Steer the Tail', line: 'It takes two to turn this corner, and one of you is facing backwards.', start: 'Roll out', go: 'Carry on', calls: 'The twelve calls', train: 'Training', wall: 'Garage wall', more: 'The neighbours', snow: 'Snow days', help: 'How to drive', close: 'Got it', pause: 'Pulled over', resume: 'Drive on', again: 'Roll again', out: 'Back to the station', map: 'New route', closed: 'The neighbours come knocking after the twelfth call.', done: 'Done',
    cols: ['A', 'B', 'C', 'D', 'E'], rows: ['1', '2', '3', '4', '5', '6'], at: (i, j) => `corner of ${'ABCDE'[i]} Street and ${['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth'][j]}`, call: (n) => `Call ${n}`, snowCall: (n) => `Snow, call ${n}`, who: WHO,
    list: L(`Smoke at the bakery|Somebody forgot the rolls. Straight north, three blocks.
Market day|Third's full of stalls and the cable car's stuck. Have a look at the map.
The school tree|The kid got up. Down's another matter. Swing your tail out first.
The theatre|Chandelier's jammed. The door's in the yard, so we back in. I'll lead.
The water tower|Still with me back there? It's a dead end this time. Close walls.
New Year's Eve|Three streets shut at once. Don't ask.
Up at the sanatorium|The longest run in town. I packed biscuits. For two.
Behind the dye works|Straighten up and swing again. Easy. The wall won't move.
Cat on the clock tower|It's the cat. Yes. That cat.
The dock sheds|Main road's shut? Back streets, then. Might even be quicker.
Thick fog|Can't see ahead? I never can. Count the corners.
Road works|Only the narrowest street is left. This is what we trained for.`),
    seat: ['I take both wheels', 'Lenny on the tail', 'Lenny up front'], seatHead: 'Who sits where', roll: 'Go', sue: 'Ask Sue', draw: 'Tap crossings to draw a route to the flag', drawYard: 'Reach the flag, then back into the yard', not: 'The route does not reach the flag yet', bends: (n) => (n ? `${n} turn${n > 1 ? 's' : ''}` : 'Straight on'), narrow: (w) => `Narrowest ${w} m`, legend: ['Easy', 'Swing the tail', 'Very tight'], limit: (s) => `Be there in ${s} s`, free: 'No hurry', saltLeft: (n) => (n ? `${n} cross street${n > 1 ? 's' : ''} still missing` : 'All six cross streets'), straight: 'Backwards all the way from the station',
    hints: { both: 'Left thumb drives, right thumb swings the tail|WASD drives, ← → swings the tail|Left stick steers, RT goes, right stick is the tail', head: 'Push up to go, down to back up|W goes, S backs up, A D steer|Left stick steers, RT goes, LT backs up', tail: 'Lenny drives. You only swing the tail|Lenny drives. ← → swings the tail|Lenny drives. Right stick is the tail', swing: 'Tail swings out first. Past the wall, bring it back', back: 'Stuck. Back up and try again', yard: 'Back up: let go in front, aim with the tail', yardTail: 'Lenny is backing up. Aim with the tail', yardLamp: 'Just back up. Lenny can see the yard', stuck: 'Back off a little', fold: 'Folded too far. Back up', past: 'Past the flag. Back up to it', calls: 'Call to Lenny: out, straight, follow|Call to Lenny: 1 out, 2 straight, 3 follow|Call to Lenny: X out, A straight, B follow', late: 'The bucket line is holding. Take your time', fog: 'You can see 25 metres. Count the corners', ice: 'Backwards all the way. The tail leads', band: 'Stay behind the parade and swing that tail', bride: 'Bride on board. Not one scratch', salt: 'Every cross street needs salt', stop: 'Stop by the flag', lampHead: 'He drives steady. The corners are yours' }, say: ['Out', 'Straight', 'Follow'], swings: (a, b) => `Swings ${a} / ${b}`, salted: (a, b) => `Salted ${a} / ${b}`,
    won: ['There, and not a scratch', 'There, and in time', 'Up goes the ladder', 'Nicely done back there', 'The bell is still warm'], late: ['The bucket line beat us to it', 'All sorted, a little late', 'The buckets held out'], scratch: 'A scratch. The bride asks for another go', words: ['That last corner? That was you.', "All I ever see is where we've been.", 'Thirty years. I know this town by its back windows.', "Turning! Three, two... you've gone already?", 'That wall looked awfully close today.', "Sue says there's time for tea before the next bell.", 'Still back there? Good.'], secs: (n) => `${n} seconds`, time: (a, b) => `${a} s of ${b}`, hits: (n) => `Touched ${n} time${n > 1 ? 's' : ''}`, clean: 'Not a scratch', gold: (p) => `Tracks matched ${p}%`, framed: 'Framed, up on the garage wall', lesson: 'You earned a lesson', tight: (w) => `Sue: "The tightest corner this time is ${w} metres."`,
    skills: [['Tail angle', 'The rear wheels turn further. Tight corners get easier'], ['Backing up', 'Reverse goes faster, yards take less time'], ['Cornering', 'You lose less speed in a bend']], points: (n) => (n ? `${n} lesson${n > 1 ? 's' : ''} to spend` : 'One lesson for every call in time'), trainLine: 'You can take a lesson back any time', trainFull: 'Mastered', wallLine: (n) => `Match 70% of the tracks to frame them   ${n} / 12`, empty: 'No tracks yet', how: 'White is the front, red the tail, gold where they match',
    tasks: { bride: ['Fetch a bride', 'Not one scratch. Nobody is in a hurry.'], stage: ['Stage scenery', 'It is wide: only streets of 9 metres or more.'], salt: ['Salt the snow', 'All six cross streets. Snow makes them narrower.'], ice: ['Ice, backwards', 'The ice has to face front, so you reverse all the way.'], swap: ['Trade places', 'Lenny drives, you take the tail.'], band: ['Behind the parade', 'Follow the band and swing the tail ten times.'] }, lit: (n) => `Lit ${n} / 30`, moreLine: 'One wish at every corner. Do it and the lamp comes on.', snowLine: 'The same twelve calls, streets a little narrower, D Street closed.', swapEnd: 'Sit in the back once and you will forgive the front.', all: 'All thirty lamps are lit. The old man pins his thirty-year badge on both of you, half each.', end: ['Twelve bells, twelve answers', 'The old man says that for the first time in thirty years he felt he could see ahead. Outside the door the neighbours are queueing with things to ask.'],
    helpLines: ['Sixteen metres of engine. One wheel in front, one wheel at the back.', 'Push the tail wheel right and the tail goes to the right of the engine.', 'Tight corner: tail out first, then bring it back once the front is past.', 'A wall does no harm, it only stops you. Back up a little and try again.', 'Backing up, the front can let go. It follows the tail by itself.', 'Red dots are the way for the front, white dots for the tail.'],
  },
};
