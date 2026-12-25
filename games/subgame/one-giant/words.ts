// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
export interface Part { name: string; elder: string; hello: string; bye: string }
export interface Words {
  title: string; line: string; start: string; go: string; road: string; help: string; close: string; pause: string; resume: string; again: string; home: string;
  bowls: string; uncover: string; none: string; lead: string; mats: string[]; take(m: string): string; bring(m: string): string; spare(m: string): string; rest: string; stand: string;
  day(n: number): string; tieMine: string; tieTheirs: string; nobody: string; theyLead(who: string): string; ran: string; carry: string; first: string; second: string; stone: string; snow: string; last: string; lastTheirs: string; worth(a: number, b: number): string; worthHow: string; blocked: string;
  won: string[]; lost: string[]; fewer: string; more: string; richer: string; poorer: string; even: string; dear(n: number, mine: number, his: number): string; waste(n: number): string; tight: string; left(n: number): string; seal: string; sealNo(n: number): string; grain(n: number): string; from(n: number): string; practice: string; next: string;
  buyBowl: string; buyBowlNow(n: number): string; buyPage(n: number): string; pages: string[]; brief: string[]; have: string; allPages: string; account: string; noPage: string; habit(n: number): string; habitRow: string[]; trend: string[];
  year: string; yearNow(n: number): string; yearBest(n: number): string; yearLocked: string; duo: string; duoPick: string; handTo: string[]; ready: string; cover: string; duoBid: string[]; duoWin: string[]; stroll: string; walkAll: string; mine: string; theirs: string; helpLines: string[]; parts: Part[]; giant: string[]; man: string[];
}
const P = (s: string): Part[] => s.trim().split('\n').map((l) => { const [name, elder, hello, bye] = l.split('|').map((q) => q.trim()); return { name, elder, hello, bye }; });
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '只有一个巨人', line: '两个村子，一个巨人。想叫他帮忙，先问问自己舍得几碗饭。', start: '去叫巨人', go: '接着叫', road: '山谷大路', help: '怎么玩', close: '知道了', pause: '先歇歇', resume: '接着来', again: '这一季重来', home: '回到开头',
    bowls: '把碗拖上桌|左右键：端出几碗饭|摇杆左右：端出几碗饭', uncover: '揭开', none: '今天不出', lead: '你家带路。把他拖到亮的地方|你家带路。左右键选地方，空格出发|你家带路。摇杆选地方，按 A 出发', mats: ['木头', '红泥', '石头'], take: (m) => `去背${m}`, bring: (m) => `把${m}送回家`, spare: (m) => `${m}够了，送去也只能堆着`, rest: '走到这儿停下', stand: '原地不动',
    day: (n) => `第 ${n} 天`, tieMine: '一样多！昨天没带路的先，归我们', tieTheirs: '一样多！昨天没带路的先，归他们', nobody: '谁家都没做饭，他自己逛逛', theyLead: (who) => `${who}带路`, ran: '我花的饭，全跑到对面去了。\n明天他们就有钱了。', carry: '背上了。送回我们院子，就修好一样。', first: '那儿有树。带他过去！', second: '两家要的一模一样。谁都得抢。', stone: '石头重，背着它一天只能走两格。', snow: '下雪了。他想早点回家，每天多走一格。', last: '最后一样，就在他背上！', lastTheirs: '再让一次，他们就修完了！', worth: (a, b) => `值 ${a}～${b} 碗`, worthHow: '黄条是小满猜的：今天大约值几碗。\n越往后翻账本，猜得越准。', blocked: '',
    won: ['修好了，走上去看看', '成了！全村都来踩一踩', '是我们先修完的', '听，他们在上面跳呢'], lost: ['这回让给他们，饭还在', '差一点。那天要是多一碗……', '他们先修好了，我们去看看也行', '山还在，巨人也还在'], fewer: '入冬了，我们差的比他们少', more: '入冬了，我们差的比他们多', richer: '入冬了，差得一样多，我们饭多', poorer: '入冬了，差得一样多，他们饭多', even: '入冬了，谁也没赢谁', dear: (n, a, b) => `最贵的一天：第 ${n} 天，你出 ${a} 碗，他们出 ${b} 碗`, waste: (n) => `赢的时候多出了 ${n} 碗`, tight: '一碗也没多出', left: (n) => `家里还剩 ${n} 碗`, seal: '省饭章', sealNo: (n) => `剩到 ${n} 碗，就有省饭章`, grain: (n) => `谷子 +${n}`, from: (n) => `从第 ${n} 天早上再走一次`, practice: '这是练习，不给谷子', next: '下一处',
    buyBowl: '添两只饭碗', buyBowlNow: (n) => `开头有 ${n} 碗`, buyPage: (n) => `修账本第 ${n} 页`, pages: ['猜得准一些', '猜得更准', '猜得很准', '记下村长每天多出还是少出', '写明今天比昨天贵还是便宜'], brief: ['猜得准些', '猜得更准', '猜得很准', '村长的习惯', '涨还是跌'], have: '都有了', allPages: '账本修好了', account: '老账本', noPage: '账本还是破的。攒谷子，在大路上修。', habit: (n) => `他最近 ${n} 天，比该出的`, habitRow: ['多出', '少出', '正好'], trend: ['今天比昨天贵', '今天比昨天便宜', '和昨天差不多'],
    year: '又一年', yearNow: (n) => `连着第 ${n} 年`, yearBest: (n) => `最长连过 ${n} 年`, yearLocked: '修好十二处以后', duo: '两个人玩', duoPick: '挑一处，两家一样多的饭', handTo: ['交给左边的村子。\n右边的先别看', '交给右边的村子。\n左边的先别看'], ready: '我来了', cover: '盖上', duoBid: ['左村出饭，右边的别看', '右村出饭，左边的别看'], duoWin: ['左边的村子修好了', '右边的村子修好了'], stroll: '走一遍大路', walkAll: '十二处，从头走到尾。', mine: '我们', theirs: '他们',
    helpLines: ['每天早上，两家各自暗中端出几碗饭，再一起揭开。', '多的一家今天带路，它的饭全归对面。少的一家一碗不花。', '一样多：昨天没带路的一家先。都不出：巨人自己逛。', '他一天走三格，背石头走两格，下雪以后都多一格。', '带路的一家还缺什么，他就背什么。送进谁的院子，就给谁用。', '先修完就赢。到入冬没修完，差得少的赢；差得一样，饭多的赢。'],
    parts: P(`田埂 | 老柏 | 早……我再睡一会儿。| 你们起得真早。小桥归你们先走。
      两棵树 | 阿左阿右 | 今天我管！不对，今天我管！| 都怪你。——明明怪你。
      红泥坡 | 红姨 | 泥是好泥。看见泥，我就忍不住。| 窑借我用用，陶碗分你一半。
      采石场 | 老岩 | 石头上了背，我就不撒手。| 撒手了。这口井，水甜。
      一人一样 | 渔婆 | 我修我的船坞，你修你的缸。| 缸修好了，给我腌两条鱼。
      桥 | 桥头小贩 | 昨天亏了，今天就补回来！| 桥上人多，我摆摊去。
      水渠 | 青叔 | 饭要留着。十二碗以下，我睡不着。| 水到了。先浇你们家的。
      远处的树 | 守林人 | 他站在我那棵树下，最像样。| 风车转起来，林子里也听得见。
      钟楼 | 敲钟人 | 逢五的日子，我要大声敲。| 这口钟，让你敲第一下。
      别人的山 | 山主人 | 石头是我家门口的，先归我。| 屋子结实。下雨我来躲躲。
      大仓 | 女粮商 | 你花多少，我都记着。加一碗。| 仓满了。这笔账，我服。
      冬天以前 | 奶奶 | 我帮这边，饭也是我教你煮的。| 说好了，这门归你扫。`),
    giant: ['饭。', '重。好吃。走。', '两边都香。', '睡。', '雪。回家。'], man: ['三碗。不，两碗半……两碗！', '他往哪边走，我就往哪边高兴。', '这一天不要了，送你们。', '奶奶说，我出四碗的时候眉毛会动。'],
  },
  ja: {
    title: '巨人はひとり', line: 'たのみたい村はふたつ、巨人はひとり。今日のごはん、何杯だす？', start: '巨人をよぶ', go: 'またよびに行く', road: '谷の大きな道', help: 'あそびかた', close: 'わかった', pause: 'ひとやすみ', resume: 'つづける', again: 'この季節をやり直す', home: 'はじめに戻る',
    bowls: 'お椀をテーブルへ|左右キーで、出すお椀の数|スティック左右で、出すお椀の数', uncover: 'せーの', none: '今日は出さない', lead: 'うちの番。光る場所へ巨人を引っぱろう|うちの番。左右キーで選んで、スペース|うちの番。スティックで選んで、A', mats: ['木', '赤土', '石'], take: (m) => `${m}を取りに行く`, bring: (m) => `${m}を家へ運ぶ`, spare: (m) => `${m}はもう足りてる。積んでおくだけ`, rest: 'ここで止まる', stand: '動かない',
    day: (n) => `${n} 日目`, tieMine: '同じ数！ 昨日休んだほう、うちが先', tieTheirs: '同じ数！ 昨日休んだほう、むこうが先', nobody: 'どちらもごはんなし。ひとりでぶらぶら', theyLead: (who) => `${who}が連れていく`, ran: '使ったごはん、ぜんぶむこうへ行っちゃった。\n明日はむこうがお金持ちだ。', carry: 'かついだ。うちの庭まで運べば、ひとつ直る。', first: '木がある。連れていこう！', second: 'ほしいものは、どっちの村も同じ。取り合いだ。', stone: '石は重い。かつぐと一日に二ますだけ。', snow: '雪だ。早く帰りたいから、一ます多く歩くよ。', last: '最後のひとつが、背中にある！', lastTheirs: '次をゆずったら、むこうが完成する！', worth: (a, b) => `${a}〜${b} 杯かな`, worthHow: '黄色い帯は小満の見当。今日の値うちは何杯か。\n帳面を直すほど、当たるようになる。', blocked: '',
    won: ['できた。渡ってみよう', 'やった、みんなで踏みに行こう', 'うちが先に直した', 'ほら、上でおどってる'], lost: ['今回はゆずろう。ごはんは残ってる', 'おしい。あの日、もう一杯あれば', 'むこうが先か。見に行ってみよう', '山も巨人も、逃げないよ'], fewer: '冬がきた。残りはうちのほうが少ない', more: '冬がきた。残りはうちのほうが多い', richer: '冬がきた。残りは同じ、ごはんはうちが多い', poorer: '冬がきた。残りは同じ、ごはんはむこうが多い', even: '冬がきた。引き分け', dear: (n, a, b) => `いちばん高い日：${n} 日目。うち ${a} 杯、むこう ${b} 杯`, waste: (n) => `勝った日に出しすぎた分は ${n} 杯`, tight: '出しすぎは一杯もなし', left: (n) => `家に残ったのは ${n} 杯`, seal: '節約の判こ', sealNo: (n) => `${n} 杯残せば、節約の判こ`, grain: (n) => `もみ +${n}`, from: (n) => `${n} 日目の朝からもう一度`, practice: 'これは練習。もみは出ない', next: '次の場所',
    buyBowl: 'お椀をふたつ足す', buyBowlNow: (n) => `はじめに ${n} 杯`, buyPage: (n) => `帳面の ${n} 枚目を直す`, pages: ['見当が少し当たる', '見当がもっと当たる', '見当がかなり当たる', '長老が多めか少なめかを記す', '昨日より高い日か安い日かを記す'], brief: ['見当が当たる', 'もっと当たる', 'かなり当たる', '長老のくせ', '高い日と安い日'], have: 'ぜんぶある', allPages: '帳面は元どおり', account: '古い帳面', noPage: '帳面はまだぼろぼろ。もみをためて、大きな道で直そう。', habit: (n) => `ここ ${n} 日、本当の値うちより`, habitRow: ['多め', '少なめ', 'ぴったり'], trend: ['昨日より高い日', '昨日より安い日', '昨日と同じくらい'],
    year: 'もう一年', yearNow: (n) => `つづけて ${n} 年目`, yearBest: (n) => `いちばん長くて ${n} 年`, yearLocked: '十二か所を直したら', duo: 'ふたりで', duoPick: '場所を選ぶ。ごはんは同じ数から', handTo: ['左の村へわたしてね。\n右の村は見ないで', '右の村へわたしてね。\n左の村は見ないで'], ready: 'きたよ', cover: 'かくす', duoBid: ['左の村の番。右の村は見ないで', '右の村の番。左の村は見ないで'], duoWin: ['左の村が直した', '右の村が直した'], stroll: '大きな道を歩く', walkAll: '十二か所、はしからはしまで。', mine: 'うち', theirs: 'むこう',
    helpLines: ['毎朝、ふたつの村がこっそりお椀を出し、いっしょに見せる。', '多い村が今日の道案内。出したごはんは全部むこうの村へ。少ない村は損なし。', '同じ数なら、昨日休んだ村が先。どちらも出さないと巨人はぶらぶら。', '巨人は一日三ます、石をかつぐと二ます。雪がふったら一ます多い。', '連れていく村に足りないものを、巨人はかつぐ。入った庭の村のものになる。', '先に直しきれば勝ち。冬がきたら、残りの少ない村、同じならごはんの多い村。'],
    parts: P(`あぜ道 | 柏じい | おはよう……もう少し寝る。| 早起きだな。橋は先に渡っていい。
      二本の木 | 左平と右平 | 今日はおれ！ ちがう、おれ！| おまえのせいだ。そっちのせいだ。
      赤土の坂 | 紅おばさん | いい土だね。土を見ると、がまんできない。| 窯を貸しておくれ。茶わんは半分こ。
      石切り場 | 岩さん | 石をかついだら、はなさない。| はなしたよ。井戸の水、うまいな。
      それぞれの分 | 魚ばあ | わたしは舟小屋、あんたはかめ。| かめができたら、魚を二匹つけておくれ。
      橋 | 橋の物売り | 昨日の損は、今日とりもどす！| 橋は人が多い。店を出してくるよ。
      水路 | 青さん | 十二杯を切ると、眠れないんだ。| 水がきた。まず、おたくの田んぼへ。
      遠くの木 | 森番 | あの木の下に立つのが、いちばん似合う。| 風車の音、森まで聞こえるよ。
      鐘の塔 | 鐘つき | 五のつく日は、大きく鳴らすよ。| はじめのひとつは、きみがつきな。
      よその山 | 山のぬし | 石はうちの前だ。まず石だ。| じょうぶな小屋だ。雨の日は寄らせてもらう。
      大きな蔵 | 米屋のおかみ | あんたの出した数に、一杯足すだけさ。| 蔵がいっぱい。この勘定、まいったよ。
      冬がくる前 | おばあちゃん | こっちの味方だけど、ごはんを教えたのは私だよ。| 約束どおり、門のそうじはあんたの番。`),
    giant: ['ごはん。', '重い。うまい。行く。', 'どっちも、いいにおい。', 'ねる。', '雪。帰る。'], man: ['三杯。いや、二杯半……二杯！', 'あの人が行くほうが、うれしいほう。', '今日はいいや、あげる。', '四杯のとき、まゆが動くんだって。'],
  },
  en: {
    title: 'One Giant Between Us', line: "Two villages, one giant, and every bowl you spend ends up in your neighbour's pot.", start: 'Call the giant', go: 'Call him again', road: 'The valley road', help: 'How to play', close: 'Got it', pause: 'A short rest', resume: 'Carry on', again: 'Start this season over', home: 'Title page',
    bowls: 'Drag bowls to the table|Left and right: how many bowls|Stick left and right: how many bowls', uncover: 'Reveal', none: 'Skip today', lead: 'You lead. Drag him to a lit place|You lead. Pick a place with the arrows, then Space|You lead. Pick a place with the stick, then A', mats: ['wood', 'clay', 'stone'], take: (m) => `Go and fetch ${m}`, bring: (m) => `Bring the ${m} home`, spare: (m) => `Enough ${m}. It would only pile up`, rest: 'Walk here and stop', stand: 'Stay where he is',
    day: (n) => `Day ${n}`, tieMine: 'A tie! We sat out yesterday, so we lead', tieTheirs: 'A tie! They sat out yesterday, so they lead', nobody: 'No rice from anyone. He strolls by himself', theyLead: (who) => `${who} leads him`, ran: 'All my rice ran over to their side.\nTomorrow they will be rich.', carry: "He's got it. Into our yard, and one job is done.", first: "There's a tree. Lead him to it!", second: 'Both villages want the same thing. Race for it.', stone: 'Stone is heavy: two places a day at most.', snow: 'Snow! He wants to get home and walks one place further.', last: 'The last piece is on his back!', lastTheirs: 'Give way once more and they are done!', worth: (a, b) => `Worth ${a}–${b}`, worthHow: "The yellow bar is Mina's guess at what today is worth.\nMend the account book and it gets better.", blocked: '',
    won: ['It stands. Go and walk on it', 'Done! The whole village is stamping on it', 'We finished first', 'Listen, they are dancing up there'], lost: ['Theirs this time. We kept the rice', 'So close. One more bowl that day...', 'They built it first. Let us go and look', 'The hill stays, and so does the giant'], fewer: 'Winter is here. We lack less than they do', more: 'Winter is here. We lack more than they do', richer: 'Winter is here. Even, but our pot is fuller', poorer: 'Winter is here. Even, but their pot is fuller', even: 'Winter is here. Nobody won', dear: (n, a, b) => `Dearest day: ${n}. You put out ${a}, they put out ${b}`, waste: (n) => `Bowls too many on days you won: ${n}`, tight: 'Not one bowl too many', left: (n) => `Bowls left at home: ${n}`, seal: 'Thrift seal', sealNo: (n) => `Keep ${n} bowls for the thrift seal`, grain: (n) => `Grain +${n}`, from: (n) => `Try again from day ${n}`, practice: 'Practice only, no grain', next: 'Next place',
    buyBowl: 'Two more bowls', buyBowlNow: (n) => `Starts with ${n}`, buyPage: (n) => `Mend page ${n}`, pages: ['Better guesses', 'Even better guesses', 'Very good guesses', 'Notes when the elder pays too much or too little', 'Tells if today is dearer than yesterday'], brief: ['Better guesses', 'Closer guesses', 'Closest guesses', "Elder's habits", 'Price trend'], have: 'All yours', allPages: 'The book is whole', account: 'Old account book', noPage: 'The book is still in shreds. Save grain and mend it on the valley road.', habit: (n) => `Last ${n} days, against the true price`, habitRow: ['over', 'under', 'even'], trend: ['Dearer than yesterday', 'Cheaper than yesterday', 'Much like yesterday'],
    year: 'One more year', yearNow: (n) => `Year ${n} in a row`, yearBest: (n) => `Longest run: ${n}`, yearLocked: 'After all twelve', duo: 'Two players', duoPick: 'Pick a place. Both start with the same rice', handTo: ['Pass it to the left village.\nRight, look away', 'Pass it to the right village.\nLeft, look away'], ready: "I'm here", cover: 'Cover it', duoBid: ['Left village bids. Right, look away', 'Right village bids. Left, look away'], duoWin: ['The left village built it', 'The right village built it'], stroll: 'Walk the road', walkAll: 'All twelve, from one end to the other.', mine: 'Ours', theirs: 'Theirs',
    helpLines: ['Each morning both villages put out bowls in secret, then reveal together.', 'More bowls lead him today, and all of them go to the other side. Fewer bowls cost nothing.', 'A tie goes to the side that did not lead yesterday. No bowls at all: he strolls.', 'He walks three places a day, two with a stone, and one more once it snows.', 'He takes up what the leading side still lacks. Whose yard he enters may use it.', 'Finish first to win. When winter comes, the side lacking less wins, then the fuller pot.'],
    parts: P(`Field path | Old Cyp | Morning... five more minutes. | Early birds. You may cross first.
      Two trees | Lefty and Righty | My turn today! No, mine! | Your fault. No, clearly yours.
      Red slope | Aunt Rusa | Good clay, that. I can't help myself. | Lend me the kiln and half the cups are yours.
      The quarry | Old Crag | Once the stone's on his back, I don't let go. | I let go. Sweet water in that well.
      Each their own | Granny Finn | I mend my boathouse, you mend your jars. | Good jars. Pickle me two fish.
      The bridge | Tollgate Tom | Lost yesterday, so I'll win it back today! | Busy bridge. I'm setting up my stall.
      The canal | Uncle Teal | Under twelve bowls I can't sleep. | Here comes the water. Your field first.
      Far trees | The Ranger | He looks best under that tree of mine. | I can hear your mill from the wood.
      Bell tower | The Bellman | On every fifth day I ring it loud. | The first ring is yours.
      Someone's hill | The Hillwife | That stone is on my doorstep. Stone first. | Solid hut. I'll shelter there when it rains.
      The granary | Madam Rice | I note what you spend, and add one. | A full barn. I can't argue with that sum.
      Before winter | Grandma | I'm on their side now, but I taught you that rice. | A deal's a deal. You sweep the gate.`),
    giant: ['Rice.', 'Heavy. Tasty. Going.', 'Both sides smell good.', 'Sleep.', 'Snow. Home.'], man: ['Three bowls. No, two and a half. Two!', "Whichever way he walks, that's the good way.", "Keep today. We'll take tomorrow.", 'My eyebrow moves when it is four, says Grandma.'],
  },
};
