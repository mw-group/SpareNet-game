// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Ware } from './hills';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
type Pair = [string, string];
export interface Words {
  title: string[]; line: string; start: string; go: string; hills: string; shop: string; fire: string; more: string; help: string; close: string; pause: string; resume: string; again: string; out: string; next: string; ask: string; dusk: string; rest: string; closed: string;
  hill(n: number): string; goal(a: number, b: number, s: number): string; steps(n: number): string; team: Pair[]; talk: string[][]; list: Pair[];
  hints: Record<'first' | 'twice' | 'down' | 'heavy' | 'whistle' | 'column' | 'pole' | 'hut' | 'legs' | 'draw', string>; sun(n: number): string; load: string;
  no: Record<'none' | 'snow' | 'lost' | 'team' | 'ridge' | 'way' | 'ice' | 'pole' | 'nopole' | 'out' | 'slid' | 'full', string>; breaks: string; breaksLost: string; back: string; blow(n: number): string; falls: string; tip: string; noTip: string;
  won: string[]; dark: string[]; hurt: string; kept(a: number, b: number): string; stayed: string; clean: string; lamps: [string, string, string]; endLine: Pair; people: Pair[]; family: string[]; bench(n: number): string;
  wares: Record<Ware, Pair>; hire: Pair[]; maxed: string; lack(n: number): string; shopLine: string; snow: Pair; one: Pair; vs(a: number, b: number): string; same: string; count(a: number, b: number): string; helpLines: string[];
}
const L = (s: string): Pair[] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()) as Pair);
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: ['轻一点', '山在听'], line: '你走的每一步，山都记着。', start: '上山', go: '接着上山', hills: '十五面山', shop: '备东西', fire: '火边的长凳', more: '下雪的日子', help: '怎么玩', close: '知道了', pause: '歇口气', resume: '接着走', again: '同一面山', out: '回山脚', next: '下一面山', ask: '问问老人', dusk: '点灯过夜', rest: '放下，让他歇着', closed: '过了山顶小屋才开',
    hill: (n) => `第 ${n} 面`, goal: (a, b, s) => `困住 ${b} 人，背下 ${a} 人，天黑前 ${s} 步`, steps: (n) => `${n}`, team: [['春杉', '每面山的第一步不减'], ['大奎', '背着人也只减 2'], ['小满', '雾里多看见一格'], ['阿原', '哨声能过岩脊'], ['七婶', '硬地上两格算一步']],
    talk: [['先别走，先看。', '这条不要了，让它下来。', '脚印越少越好，人越多越好。'], ['你轻得像一袋面。', '我不说话了，山嫌我吵。', '下山吃两碗。'], ['我看见了，往左一格。', '数字小的，绕着走。', '他在挥手呢。'], ['听我这一声。', '山那边也听得见。', '嘘，等一会儿。'], ['硬地好走，我不客气了。', '年轻时我天天走这儿。', '背紧，咱们回家。']],
    list: L(`羊圈后面|踩一格，那格就减 2。减到零，雪就滑了。
      信差的脚印|背着人更重，每格减 3。去路不一定是回路。
      三棵杉|直走走不通。吹一声哨，让没人的那一条先滑下来。
      旧缆车|铁柱旁边是硬地。撑杆能给一格多撑 5。
      午后的太阳|每过 20 步，晒着的右半边减 1。
      窄沟|两边是岩壁，能放的列不多，省着用。
      四顶帐篷|同一列里上下住着两家。先救谁？
      起雾|三格以外的数字看不见，记住自己的脚印。
      新雪|处处都薄。宽雪板派得上用场了。
      双峰|中间的岩脊走不过去。天黑时可以留下一个人，由队员陪着过夜。
      冰瀑边|冰怎么踩都不减，可是背着人过不去。
      天黑得早|最高两排有风，走一步算两步。
      观测站|半山有间小站，可以先把人放下歇着。
      回声谷|哨声会撞回来，对面那格也减 2。
      山顶小屋|屋里三个人，自己也能走三步。点他，再点旁边。`),
    hints: { first: '点孩子那一格|方向键移到孩子那里，按回车|摇杆移到孩子那里，按 A', twice: '再点一次就走|再按回车就走|再按 A 就走', down: '点山脚，背他下来|移到山脚，按两下回车|移到山脚，按两下 A', heavy: '背着人，每格减 3', whistle: '先按下面的哨子|按 1 拿起哨子|按 X 拿起哨子', column: '点一格数字是 3 的雪，再点一次吹|移到数字是 3 的雪，按两下回车|移到数字是 3 的雪，按两下 A', pole: '点队员身边的一格，多撑 5', hut: '这里可以把人放下', legs: '他自己还能走，点旁边一格', draw: '点队员，再点要去的地方' }, sun: (n) => `再走 ${n} 步，右半边减 1`, load: '背着人',
    no: { none: '哨子吹完了', snow: '哨子要对着雪吹', lost: '他还在这一列，不能吹', team: '队员站在这一列里', ridge: '岩脊那边听不见', way: '走不过去', ice: '背着人过不了冰', pole: '撑杆只够得到队员身边', nopole: '撑杆用完了', out: '他摔累了，在山脚歇着', slid: '雪已经动了，收不回来', full: '他背上已经有人了' }, breaks: '走到这里雪会滑', breaksLost: '会滑，他还在这一列', back: '背着他回来，这条路撑不住', blow: (n) => `吹完还剩 ${n}`, falls: '这一条会整个滑下来，再点一次', tip: '老人说：这一列可以不要了', noTip: '老人说：这面山，不吹哨也行',
    won: ['都下来了，火还旺着', '山没说话，人都回来了', '数一数，一个不少', '今晚的汤要多放水'], dark: ['天黑了，明早再上', '差几步，山还在那儿', '灯都亮了，明早换条路'], hurt: '他腿伤了，要躺一个冬天', kept: (a, b) => `背下 ${a} 人，要 ${b} 人`, stayed: '留下的那位，有队员陪着，天亮一起走下来', clean: '没有一位队员摔下来，谢礼多三成', lamps: ['人数够了', '一个没留', '哨子有剩'], endLine: ['五十九个人，都在火边', '山顶的灯灭了，山脚的灯亮着。明天还会下雪。'],
    people: L(`一只羊铃|我没哭，是雪。
      一封没送到的信|地址是对的，路没了。
      一包姜|老了，也还想看看雪。
      蓝颜料|雪不是白的，你细看。
      红颜料|他画雪，我画你们。
      一颗螺丝|缆车还能修。
      一枚旧邮票|这回换你们把我送到。
      一根拐杖|山不高，是我慢。
      一片羽毛|那只鸟我看了三年。
      一颗纽扣|那边还有人在唱歌。
      半块茶砖|太阳一晒，雪就变心。
      一张收据|挂号的，请签字。
      一小幅水彩|沟里的光最好看。
      一把扳手|我喊得太响了，对不起。
      一卷画布|帐篷是我扎的，扎错地方了。
      一盒炭笔|我说了别扎在上下两层。
      一个雪球|它没化，你看。
      一碗热豆|我煮的，还热着。
      一只哨子|雾里我一直在数自己的步子。
      一本气象簿|能见度：看见你们。
      三封信|两封是给队长的。
      一只手套|另一只在山上。
      一把钳子|新雪好看，不好站。
      一张速写|画的是七婶的背。
      一双草鞋|年轻人，你走路真轻。
      一条围巾|我织的，织长了。
      一个空邮包|信都送完了，人差点没到。
      一副望远镜|山那边也有一座山。
      一块糖|只剩一块了，给你。
      一张云图|明天晴。
      一段钢索|双峰那边从前也有缆车。
      冰的颜色|冰里有一种绿，没人画出来过。
      一支秃笔|他站着不走，非要调那个绿。
      一副冰爪|早知道就穿上了。
      一颗冰珠|它在我手里就没了。
      一壶酒|别告诉我儿子。
      一支温度计|零下十一度，记下了。
      一根鸟的骨头|轻得能吹响。
      一张明信片|风把字吹歪了。
      一只风筝|风太大，放不起来。
      一把旧伞|伞是我自己要带的。
      一卷纸带|机器还在响，你听。
      一本点名册|全到了。
      一瓶雪水|六十年前的雪，也是这个味道。
      一盏矿灯|半山那间站是我盖的。
      一个信筒|下回我走平路。
      一只木羊|它也要一起。
      一张唱片|我唱一句，山唱两句。
      一枝松枝|回声比我记得的慢。
      一个铃铛|我摇一下，那边也响。
      一双护膝|喊一声，两边都疼。
      一张合影|回来的声音像另一个人。
      一只羊|它听见自己叫，吓坏了。
      一把木勺|小屋的汤是我煮的。
      一床毯子|三个人盖一床，够了。
      一颗星星贴纸|屋顶上看得见它。
      一本日志|最后一行：有人敲门。
      一只鸟哨|下山别走太快，听一听。
      一把小屋的钥匙|门没锁，给后来的人留着。`), family: ['一对画家终于肯画同一张纸了。', '四顶帐篷的人凑了一桌饭。', '观测站的人把火边当成了站。', '山顶小屋的三口人，坐回一张凳子上。'], bench: (n) => `${n} / 59 人`,
    wares: { whistle: ['哨子', '每面山多吹一次'], pole: ['撑杆', '给一格多撑 5'], team: ['队员', '多一位队员'], board: ['宽雪板', '整座山多撑一点'] }, hire: [['阿原', '哨声能过岩脊'], ['七婶', '硬地上两格算一步']], maxed: '齐了', lack: (n) => `还差 ${n}`, shopLine: '没背够也有谢礼。', snow: ['下雪的日子', '每次一面新山，保证救得齐。看你走几步，再和最少的步数比一比。'], one: ['只许放一次', '整面山只有一次哨子，没有撑杆。这一声，吹在哪儿？'], vs: (a, b) => `你走了 ${a} 步，程序找到的是 ${b} 步`, same: '一样少，或者更少', count: (a, b) => `救齐 ${a} 面，追平 ${b} 面`,
    helpLines: ['数字是这格雪还能承受多少。空手走上去减 2，背着人减 3。', '减到零，从这格到山脚的整条雪就滑下来。踩塌它的队员送回山脚，今天不再出动。', '滑过的地方是硬地，怎么踩都不会塌。', '哨子隔着老远减 3。吹下一条没人的雪，再走它留下的路。', '白的都能走，淡黄的背着人会塌，杏色的谁踩都塌。', '雪没动以前，每一步都能收回。'],
  },
  ja: {
    title: ['しずかに', '山が聞いている'], line: '雪を怖がるだけじゃ、道はできない。', start: '山へ', go: 'つづきから', hills: '十五の斜面', shop: '支度', fire: '焚き火の長椅子', more: '雪の日', help: 'あそびかた', close: 'わかった', pause: 'ひと息', resume: 'つづける', again: '同じ山へ', out: 'ふもとへ', next: 'つぎの山', ask: '老人に聞く', dusk: '灯をともして泊まる', rest: 'ここで休ませる', closed: '山頂の小屋を越えるとひらく',
    hill: (n) => `${n}の山`, goal: (a, b, s) => `雪の中に${b}人。${a}人を${s}歩で`, steps: (n) => `${n}`, team: [['春杉', '最初の一歩は雪が減らない'], ['大奎', '背負っても2しか減らない'], ['小満', '霧の中で一ますよけい見える'], ['阿原', '笛が岩の向こうまで届く'], ['七おばさん', '岩の上は二ますで一歩']],
    talk: [['まだ歩くな。まず見ろ。', 'この筋はあきらめる。落とそう。', '足あとは少なく、連れ帰る人は多く。'], ['粉袋より軽いぞ。', '黙るよ。山がうるさいってさ。', '下りたら二杯食う。'], ['見えた。ひとつ左。', '小さい数はよけて。', '手をふってる。'], ['この一声を聞いて。', '向こうの山にも届く。', 'しっ、少し待って。'], ['岩なら速いよ、遠慮なく。', '若いころは毎日ここを通った。', 'しっかりつかまって。帰るよ。']],
    list: L(`羊小屋のうら|一歩ふむと、そのますが2減る。0で雪がすべる。
      足あと|人を背負うと3減る。行きと帰りは別の道でいい。
      三本の杉|まっすぐは行けない。笛で、だれもいない筋を先に落とそう。
      古いリフト|鉄柱のそばは岩。支え棒は一ますに5足せる。
      午後の日ざし|20歩ごとに、日の当たる右半分が1減る。
      せまい沢|両側は岩。落とせる筋は少ない。
      四つのテント|同じ筋の上と下に人がいる。どちらが先？
      霧|三ますより先の数字は見えない。足あとを覚えて。
      新雪|どこも薄い。幅広の板の出番だ。
      双子の峰|まん中の尾根は越えられない。日暮れにひとりだけ、隊員と泊まれる。
      氷の滝|氷は減らない。でも背負っては渡れない。
      早い日暮れ|上の二段は風。一歩が二歩ぶん。
      観測所|中ほどの小屋で、人をいったん休ませられる。
      こだまの谷|笛がはね返り、反対側も2減る。
      山頂の小屋|小屋の三人は自分で三歩歩ける。押して、となりを押す。`),
    hints: { first: '子どものますを押す|矢印で子どもへ、Enter|スティックで子どもへ、A', twice: 'もう一度押すと歩く|もう一度 Enter で歩く|もう一度 A で歩く', down: 'ふもとを押して連れて帰ろう|ふもとへ動かして Enter を二回|ふもとへ動かして A を二回', heavy: '背負うと一ます3減る', whistle: '下の笛を押す|1で笛を持つ|Xで笛を持つ', column: '3の雪を押し、もう一度押して吹く|3の雪へ動かして Enter を二回|3の雪へ動かして A を二回', pole: '隊員のとなりを押すと、5足せる', hut: 'ここで人を下ろせる', legs: '自分で歩ける。となりを押す', draw: '隊員を押して、行き先を押す' }, sun: (n) => `あと${n}歩で右半分が1減る`, load: '背負っている',
    no: { none: '笛はもう吹けない', snow: '笛は雪に向けて', lost: 'この筋にまだ人がいる', team: 'この筋に隊員がいる', ridge: '尾根の向こうには届かない', way: 'そこへは行けない', ice: '背負って氷は渡れない', pole: '支え棒は隊員のとなりまで', nopole: '支え棒はもうない', out: '落ちてふもとで休んでいる', slid: '雪は動いた。もう戻せない', full: 'もうひとり背負っている' }, breaks: 'ここで雪がすべる', breaksLost: 'すべる。まだ人がいる筋だ', back: '背負って戻るには、この道は薄い', blow: (n) => `吹くと残り${n}`, falls: 'この筋がまるごと落ちる。もう一度押す', tip: '老人「この筋は、もういらんな」', noTip: '老人「この山は笛なしでも行ける」',
    won: ['みんな下りた。火はまだ暖かい', '山はだまったまま、みんな帰った', '数えて、ひとりも欠けていない', '今夜の汁は水を足そう'], dark: ['日が暮れた。明日の朝に', 'あと数歩。山は逃げない', '灯がついた。明日は別の道で'], hurt: '足をいためた。ひと冬は寝ていないと', kept: (a, b) => `連れ帰った人 ${a} / いる数 ${b}`, stayed: '残ったひとりは隊員と夜を越し、朝いっしょに下りてきた', clean: '隊員はだれも落ちず、お礼は三割増し', lamps: ['人数が足りた', 'ひとりも残さず', '笛が残った'], endLine: ['五十九人が焚き火のそばに', '山頂の灯は消え、ふもとの灯がついた。明日も雪が降る。'],
    people: L(`羊の鈴|泣いてない。雪だよ。
      届かなかった手紙|宛先は合ってた。道が消えた。
      しょうが一包み|年をとっても雪は見たい。
      青い絵の具|雪は白くないよ、よく見て。
      赤い絵の具|彼は雪を、私はあなたたちを描く。
      ねじ一本|リフトはまだ直せる。
      古い切手|今日はぼくが届けられた。
      杖|山は高くない。わしが遅い。
      羽根一枚|あの鳥を三年見てきたの。
      ボタン|あっちで誰か歌ってた。
      茶のかたまり|日が当たると、雪は心変わりする。
      受け取りの紙|書留です。サインを。
      小さな水彩|沢の光がいちばんいい。
      スパナ|大声を出して、すまなかった。
      画布|テントを張ったのはぼく。場所がまずかった。
      木炭の箱|上と下に張るなって言ったのに。
      雪玉|ほら、とけてない。
      温かい豆|わしが煮た。まだ温かい。
      笛|霧の中で、自分の歩数を数えてた。
      気象の帳面|見通し、あなたたちが見えた。
      手紙三通|二通は隊長あて。
      手袋の片方|もう片方は山の上。
      ペンチ|新雪はきれいだが、立ちにくい。
      速写|七おばさんの背中です。
      わらじ|若いの、足が静かだな。
      襟巻き|編みすぎて長いの。
      からの郵便かばん|手紙は全部届いた。ぼくが最後。
      双眼鏡|山の向こうも山だった。
      あめ玉|最後の一個。あげる。
      雲の図|明日は晴れ。
      鋼の綱|双子の峰にも昔リフトがあった。
      氷の色|まだ誰も描いていない緑がある。
      ちびた筆|あの人、緑を作るまで動かないの。
      氷用の爪|はいておけばよかった。
      氷のつぶ|手の中でなくなった。
      酒の小瓶|息子には内緒だ。
      温度計|氷点下十一度。記録した。
      鳥の骨|吹けば鳴るほど軽い。
      絵はがき|風で字が曲がった。
      凧|風が強すぎて上がらない。
      古い傘|傘は自分で持ってきた。
      記録紙|機械はまだ動いてる。ほら。
      出席簿|全員います。
      雪どけ水|六十年前の雪も、この味だ。
      坑内灯|あの小屋はおれが建てた。
      手紙の筒|次は平らな道にする。
      木の羊|この子も一緒。
      レコード|ひとつ歌うと、山がふたつ返す。
      松の枝|こだまは昔より遅いね。
      鈴|鳴らすと、あっちも鳴る。
      ひざ当て|叫ぶと両方いたい。
      集合写真|返ってくる声が他人みたい。
      羊|自分の声におどろいてた。
      木のおたま|小屋の汁はわしの味だ。
      毛布|三人で一枚、それで足りた。
      星のシール|屋根から見えるんだ。
      日誌|最後の行は「戸をたたく音」。
      鳥笛|ゆっくり下りて。聞こえるから。
      小屋のかぎ|戸は開けてある。つぎの人に。`), family: ['絵かきのふたりが、一枚の紙に描きはじめた。', '四つのテントで、ひとつの鍋をかこんだ。', '観測所のみんなは、焚き火を観測所にした。', '山頂の小屋の三人が、ひとつの椅子にもどった。'], bench: (n) => `${n} / 59人`,
    wares: { whistle: ['笛', 'ひと山でもう一回吹ける'], pole: ['支え棒', '一ますに5足す'], team: ['隊員', 'ひとりふえる'], board: ['幅広の板', '山ぜんたいが少し長く持つ'] }, hire: [['阿原', '笛が岩の向こうまで'], ['七おばさん', '岩の上は二ますで一歩']], maxed: 'そろった', lack: (n) => `あと${n}`, shopLine: '足りなかった日にもお礼は届く。', snow: ['雪の日', '毎回あたらしい山。全員助かる道がかならずある。いちばん短い歩数とくらべよう。'], one: ['笛は一度だけ', '笛は一回、支え棒はなし。その一声をどこで吹く？'], vs: (a, b) => `あなたは${a}歩、見つけた最短は${b}歩`, same: '最短と同じか、それより短い', count: (a, b) => `全員救助 ${a}　最短 ${b}`,
    helpLines: ['数字は、雪があとどれだけ持つか。ひとりなら2、背負うと3減る。', '0になると、そこからふもとまで一筋がすべる。落ちた隊員はその日もう出られない。', 'すべったあとは岩。何度ふんでも平気。', '笛は遠くから3減らす。だれもいない筋を落として、その道を歩こう。', '白は安全、うす黄は背負うと落ち、あんず色はだれでも落ちる。', '雪が動くまでは、一歩ずつ戻せる。'],
  },
  en: {
    title: ['Hush,', 'the Mountain'], line: 'Sometimes the safest thing is to bring it down.', start: 'Go up', go: 'Go on', hills: 'Fifteen slopes', shop: 'Get ready', fire: 'By the fire', more: 'Snow days', help: 'How to play', close: 'Got it', pause: 'Catch your breath', resume: 'Go on', again: 'Same mountain', out: 'Down to the foot', next: 'Next slope', ask: 'Ask the old man', dusk: 'Light a lamp, stay', rest: 'Let them rest here', closed: 'Opens after the summit hut',
    hill: (n) => `Slope ${n}`, goal: (a, b, s) => `${b} in the snow. Bring ${a} down in ${s} steps`, steps: (n) => `${n}`, team: [['Chunshan', 'The first step weighs nothing'], ['Dakui', 'Carries at a cost of 2 only'], ['Xiaoman', 'Sees one square more in fog'], ['Ayuan', 'Whistles across the ridge'], ['Aunt Qi', 'Two squares of rock for one step']],
    talk: [["Don't walk yet. Look.", 'We give this one up. Let it come.', 'Fewer footprints. More people.'], ['You weigh less than a sack of flour.', "I'll hush. The mountain thinks I'm loud.", "Two bowls when we're down."], ['I see it. One to the left.', 'Go round the small numbers.', 'Someone is waving.'], ['Listen to this one.', 'They hear it over there too.', 'Sh. Give it a moment.'], ["Rock is quick. I won't be shy.", 'I came this way every day once.', 'Hold tight. Home we go.']],
    list: L(`The Sheepfold|Each step takes 2 from a square. At zero the snow slides.
      Old Tracks|Carrying someone takes 3. You need not come back the way you went.
      Three Pines|Straight up won't work. Whistle, and let an empty strip fall first.
      The Old Lift|Beside the pylons it is rock. A prop adds 5 to one square.
      Afternoon Sun|Every 20 steps the sunny right half loses 1.
      Narrow Gully|Rock on both sides. Few strips to spare.
      Four Tents|Two tents in one line, one above the other. Who comes first?
      Fog|Numbers more than three squares away are hidden. Remember your tracks.
      New Snow|Thin everywhere. Wide boards will help now.
      Twin Peaks|No way over the middle ridge. One person may stay the night with a helper.
      The Ice Fall|Ice never wears, but nobody can be carried over it.
      Early Dark|Wind on the top two rows: a step counts as two.
      The Station|Halfway up is a hut where you can set someone down.
      Echo Valley|The whistle comes back: the square opposite loses 2.
      Summit Hut|The three inside can walk three steps. Tap one, then a square beside.`),
    hints: { first: "Tap the child's square|Move to the child, press Enter|Move to the child, press A", twice: 'Tap again to walk|Enter again to walk|A again to walk', down: 'Tap the foot of the hill to carry them down|Move to the foot, Enter twice|Move to the foot, A twice', heavy: 'Carrying takes 3 from each square', whistle: 'Pick up the whistle below|Press 1 for the whistle|Press X for the whistle', column: 'Tap snow marked 3, tap again to blow|Move to snow marked 3, Enter twice|Move to snow marked 3, A twice', pole: 'Tap a square beside a helper: 5 more', hut: 'You can set them down here', legs: 'They can walk. Tap a square beside', draw: 'Tap a helper, then where to go' }, sun: (n) => `In ${n} steps the right half loses 1`, load: 'carrying',
    no: { none: 'No breath left for the whistle', snow: 'Whistle at snow', lost: 'Someone is still in this strip', team: 'A helper stands in this strip', ridge: "They can't hear it over the ridge", way: 'No way there', ice: 'Not over ice with someone on your back', pole: 'The prop only reaches beside a helper', nopole: 'No props left', out: 'Resting at the foot after the slide', slid: 'The snow has moved. No taking that back', full: 'Already carrying someone' }, breaks: 'The snow will slide here', breaksLost: 'It will slide, and someone is in this strip', back: 'Too thin to carry them back this way', blow: (n) => `${n} left after the whistle`, falls: 'This whole strip will fall. Tap again', tip: '"You can do without this strip," he says', noTip: '"No whistle needed here," he says',
    won: ["Everyone is down. The fire's still warm", 'The mountain said nothing. All are home', 'Count them again. Nobody missing', 'More water in the soup tonight'], dark: ['Dark now. We go again at first light', 'A few steps short. The mountain stays', 'Lamps are lit. Another way tomorrow'], hurt: 'A hurt leg. That means a winter in bed', kept: (a, b) => `${a} brought down, ${b} needed`, stayed: 'The last one waited with a helper and walked down at dawn', clean: 'No helper fell: a third more thanks', lamps: ['Enough', 'Nobody left', 'Whistle spare'], endLine: ['Fifty-nine people by the fire', 'The lamp on the summit is out, the lamps below are lit. More snow tomorrow.'],
    people: L(`A sheep bell|That's snow, not crying.
      A late letter|Right address. The road was gone.
      Some ginger|Old, but I still like snow.
      Blue paint|Snow isn't white. Look closely.
      Red paint|He paints snow. I paint you.
      A screw|The lift can still be mended.
      An old stamp|This time I was the parcel.
      A walking stick|The hill's not high. I'm slow.
      A feather|I watched that bird for three years.
      A button|Someone was singing over there.
      Half a brick of tea|A little sun and snow changes its mind.
      A receipt|Registered. Sign here, please.
      A small watercolour|The best light is in the gully.
      A spanner|I shouted too loud. Sorry.
      A roll of canvas|I pitched the tent. Wrong place.
      Some charcoal|I told him not above each other.
      A snowball|Look, it hasn't melted.
      A bowl of beans|I made them. Still warm.
      A whistle|I counted my own steps in the fog.
      A weather book|Visibility: you.
      Three letters|Two are for your captain.
      One mitten|The other is still up there.
      Pliers|New snow is pretty. Not to stand on.
      A sketch|That's Aunt Qi's back.
      Straw shoes|You walk softly, young one.
      A scarf|I knitted too much of it.
      An empty mailbag|All delivered. Me last.
      Field glasses|Behind the mountain is a mountain.
      A sweet|The last one. For you.
      A cloud chart|Clear tomorrow.
      A length of cable|Twin Peaks had a lift once.
      The colour of ice|There's a green in it nobody has painted.
      A worn brush|He wouldn't leave before he'd mixed it.
      Ice spikes|I should have worn them.
      A bead of ice|It vanished in my hand.
      A flask|Not a word to my son.
      A thermometer|Eleven below. Noted.
      A bird bone|So light it whistles.
      A postcard|The wind bent the writing.
      A kite|Too much wind to fly it.
      An old umbrella|The umbrella was my own idea.
      Recorder tape|The machine still runs. Listen.
      A class list|All present.
      Melted snow|It tasted like this sixty years ago.
      A miner's lamp|I built that hut halfway up.
      A mail tube|Next time I take the flat road.
      A wooden sheep|She's coming too.
      A record|I sing once. The hill sings twice.
      A pine twig|The echo is slower than I remember.
      A small bell|I ring here, it rings there.
      Knee pads|Shout, and it hurts on both sides.
      A group photo|My voice came back as someone else.
      A sheep|She heard herself and got a fright.
      A wooden spoon|The soup up there was mine.
      A blanket|One for three. It was enough.
      A star sticker|You can see it from the roof.
      A log book|Last line: somebody knocked.
      A bird call|Go down slowly. Listen.
      The key of the hut|It's not locked. For whoever comes next.`), family: ['The two painters finally share one sheet of paper.', 'Four tents, one pot of supper.', 'The station crew calls the fire their station.', 'The three from the summit hut share one bench again.'], bench: (n) => `${n} of 59`,
    wares: { whistle: ['Whistle', 'One more call on each slope'], pole: ['Prop', 'Adds 5 to one square'], team: ['Helper', 'One more on the team'], board: ['Wide boards', 'All the snow holds a little longer'] }, hire: [['Ayuan', 'Whistles across the ridge'], ['Aunt Qi', 'Two squares of rock, one step']], maxed: 'All there', lack: (n) => `${n} short`, shopLine: 'A short day earns some thanks too.', snow: ['Snow days', 'A new slope each time, and everyone can be saved. Compare your steps with the fewest found.'], one: ['One whistle', 'One call for the whole slope, and no props. Where will you use it?'], vs: (a, b) => `You took ${a} steps, the fewest found is ${b}`, same: 'As few as that, or fewer', count: (a, b) => `all saved ${a}, fewest steps ${b}`,
    helpLines: ['The number is what the snow can still bear. A step takes 2, or 3 with someone on your back.', 'At zero the strip slides, down to the foot. The helper who broke it is done for the day.', 'Where snow has slid it is rock, and rock always holds.', 'A whistle takes 3 from far away. Bring down an empty strip, then walk the way it leaves.', 'White is safe. Yellow breaks when you carry. Apricot breaks under anyone.', 'Until the snow moves, every step can be taken back.'],
  },
};
