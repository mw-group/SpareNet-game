// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Ware } from './nights';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
export interface Words {
  title: string; line: string; start: string; go: string; nights: string; sill: string; shop: string; more: string; help: string; close: string; pause: string; resume: string; again: string; out: string; next: string; retry: string; skip: string;
  bags: string; sluice: string; pair(v: string): string; water(h: string): string; takes(h: string): string; ago(h: number): string; hour(h: number): string; guess: string; hut: string; toward(v: string): string; homeIn(h: string): string; wrote(n: number): string;
  night(n: number): string; asks(a: number, b: number): string; rain(v: string, h: string): string; plan: string[]; folk: string[]; riders: string[]; talk: string[][];
  fast: string[]; slow: string[]; held: string[]; lost: string[]; calm: string[]; late: string; turned: string; lamp(v: string): string; gate: string; cut: string;
  hints: { drag: string; sent: string; lit: string; home: string; old: string }; list: [string, string, string][];
  won: string[]; fail: string[]; wasted(n: number): string; kept(a: number, b: number): string; lamps: [string, string, string, string]; empty: string; soon: string; practice: string; newGift: string; realLine: string; saidLine: string;
  wares: Record<Ware, [string, string]>; maxed: string; lack(n: number): string; shopLine: string; hire: [string, string][]; gifts: [string, string][]; sillLine: string; giftHow(a: number): string;
  otherLine: string; lockedLine: string; other: string; locked: string; otherNight(k: number): string; otherDone(n: number): string; best(n: number): string; closed: string; traits: Record<'gates' | 'bridge' | 'fog' | 'pair' | 'plain', string>; writeNow(s: number): string; writeGo: string; ended: [string, string]; helpLines: string[];
}
const L = (s: string): string[][] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()));
const half = (h: number): number => Math.round(h * 2) / 2;
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '昨天的水位', line: '消息骑着马来，水也在路上。', start: '点灯值夜', go: '接着值夜', nights: '夜历', sill: '窗台', shop: '铺子', more: '别的河', help: '怎么玩', close: '知道了', pause: '歇一歇', resume: '接着守', again: '再值一夜', out: '回夜历', next: '下一夜', retry: '从这里再试', skip: '跳过',
    bags: '堆沙包', sluice: '开闸淹田', pair: (v) => `堆完传话去${v}`, water: (h) => `水大约 ${h}后到`, takes: (h) => `派去堆好要 ${h}`, ago: (h) => (h < 0.25 ? '刚刚' : `${half(Math.max(0.5, h))} 小时前`), hour: (h) => (h < 0.1 ? '马上' : `${Math.round(h * 10) / 10} 小时`), guess: '推算', hut: '在山坡', toward: (v) => `去${v}`, homeIn: (h) => `${h}回来`, wrote: (n) => `排了 ${n} 趟`,
    night: (n) => `第 ${n} 夜`, asks: (a, b) => `${b} 个村，保住 ${a} 个`, rain: (v, h) => `雨报：水大约 ${h}后到${v}`, plan: ['照着消息做', '往前推一步'], folk: ['雪桥', '柳弯', '磨坊', '三户', '麦墩', '鸭塘', '石渡', '旧窑', '芦口', '长堤', '盐仓', '灯脚', '海门'], riders: ['老冯', '阿满', '青姐', '小驹'],
    talk: [['你说往哪，我走近路。', '马比我先闻到水。', '回来晚了，是人家留我喝茶。'], ['我一边跑一边想好怎么讲了。', '你要短的还是全的？', '隔壁村的事我也打听了！'], ['到了，做了，回来了。', '雾里别看，听。', '下一个。'], ['我能跑！近的都归我！', '马叫小豆，我也叫小驹。', '我没睡，我在想事情。']],
    fast: ['鸭子都上岸了，这段水要早到', '桥板底下已经在响，水会来得早', '狗一直朝上游叫，怕是要早'], slow: ['还能过河洗菜，水要晚些', '石头还露着，水来得慢', '蛙还在叫，不急'], held: ['水到了，沙包挡住了', '水过去了，灯还亮着', '挡住了，就湿了一只鞋'], lost: ['水先到了，人都在山上', '屋里进了水，人没事，在坡上', '我们看着水进门，大家都好'], calm: ['话送到了，在堆了', '他们动手了，我就回来了', '全村都出来搬沙子'], late: '我到的时候，水已经过去了', turned: '桥过不去了，我只好掉头', lamp: (v) => `${v}的灯亮了，堆好了`, gate: '闸开了，下游多了一个半小时', cut: '水快来了，桥不能走了',
    hints: { drag: '把骑手拖到最上游的村|左右键选雪桥，按回车派出|摇杆选雪桥，按 A 派出', sent: '他要跑一会儿，命令才到得了', lit: '灯亮了，这个村守住了', home: '他回来了，再派一趟', old: '这是几小时前的水，现在早往下走了' },
    list: L(`三村|老冯一个人，三个村。先去最上游。|你说往哪，我走近路。
      四村|标签上写着消息是几小时前的。水比标签走得远。|马比我先闻到水。
      五村|支流边的村会先捎话来：水要早到，还是晚到。|鸭子都上岸了。
      六村|一匹马跑不完。太远的早点放手。|回来晚了，是人家留我喝茶。
      麦田|有闸的村可以淹掉麦田，下游多一个半小时。|麦子明年还会长。
      双马|铺子里能再雇一个人。一个往上，一个往下。|你要短的还是全的？
      石桥|水到以前一个钟头桥就断。桥那边要先送。|桥是我爷爷修的，别怪它。
      三条支流|三处汇流，误差会一处处叠起来。|我听见三种水声。
      雾夜|雾里看不见灯，只能等骑手带话回来。|雾里别看，听。
      长堤|一道命令可以写“堆完再去下一村传话”。|下一个。
      急水|水几乎和马一样快。别等消息，先走。|到了，做了，回来了。
      入海口|十三个村。最后两村还有潮水倒灌，要早半小时。|天亮以前，海也会来。`) as [string, string, string][],
    won: ['天亮了，灯都还在', '水过去了，灯没灭', '一夜没睡，值得', '数一数灯，够了'], fail: ['水先到了，人都在山上', '差一点，水比纸上快', '房子湿了，人都好好的'], wasted: (n) => (n ? `白跑了 ${n} 趟` : '一趟也没白跑'), kept: (a, b) => `保住 ${a} 个，要 ${b} 个`, lamps: ['保够了', '没白跑', '没开闸', '多保一村'], empty: '白跑', soon: '差一点', practice: '这回只是试试，不给工钱', newGift: '窗台上多了一件谢礼', realLine: '真的水', saidLine: '你以为的水',
    wares: { riders: ['骑手', '多一个人跑'], horse: ['快马', '每村的路短一成'], dove: ['信鸽', '推算更接近真的水'], bags: ['好沙包', '堆得快一成'] }, maxed: '齐了', lack: (n) => `还差 ${n}`, shopLine: '没守住的夜也有工钱。', hire: [['老冯', '认得近路，走过的村更快'], ['阿满', '话多，回来多带一村的消息'], ['青姐', '雾夜跑得一样快'], ['小驹', '只去山坡两边各四个村']],
    gifts: L(`一罐腌萝卜|雪桥送的，雪底下埋过
      一把旧桨|柳弯送的，说水小了再还
      一扇小磨|磨坊送的，能磨胡椒
      三块门牌|三户送的，一家一块
      一把新麦|麦墩送的，还是青的
      木头鸭子|鸭塘送的，会浮
      一块圆石头|石渡送的，摸了四十年
      一只黑碗|旧窑送的，烧歪了一点
      一截竹篱|芦口送的，剩下的围鸡去了
      孩子画的骑手|长堤送的，马有五条腿
      一袋盐|盐仓送的，没有湿
      一盏小灯|灯脚送的，白天也点
      一只贝壳|海门送的，里面有潮声`) as [string, string][], sillLine: '一个村守住五次，就送来一件谢礼。', giftHow: (a) => `守住 ${a}/5`,
    otherLine: '每次都是新的河，连走三夜，从一位骑手起。工钱另算。', lockedLine: '头一分钟把命令全写好，然后只能看着。', other: '别的河', locked: '写死的命令', otherNight: (k) => `别的河，第 ${k} 夜`, otherDone: (n) => `三夜一共保住 ${n} 个村`, best: (n) => `最多 ${n} 村`, closed: '到了入海口，才有别的河', traits: { gates: '有闸，能淹田换时间。', bridge: '有桥，水到以前会断。', fog: '起雾了，看不见灯。', pair: '一道命令能送两村。', plain: '河很老实，水不老实。' }, writeNow: (s) => `写命令，还有 ${s} 秒`, writeGo: '写好了', ended: ['海也退了，十三盏灯', '四个人在山坡上睡着了，马站着。以后还会下雨，还有别的河。'],
    helpLines: ['水从上游一村一村往下走。村里堆好沙包，水来了就能守住。', '地图上写的都是几小时前的事。虚线是推算，不是真的水。', '把骑手拖到村子。他跑到了，村里才开工，他跑回来，才能再派。', '小鸭是捎来的早话：这一段水要早到，还是晚到。', '人不会有事。赶不上的村早点放手，去救来得及的。'],
  },
  ja: {
    title: 'きのうの水位', line: '届いた知らせは、もう何時間も前のこと。', start: '灯をともす', go: 'つづきの夜へ', nights: '夜ごよみ', sill: '窓辺', shop: '店', more: 'ほかの川', help: 'あそびかた', close: 'わかった', pause: 'ひと休み', resume: 'つづける', again: 'もう一晩', out: '夜ごよみへ', next: 'つぎの夜', retry: 'ここからやり直す', skip: 'とばす',
    bags: '土のうを積む', sluice: '水門をあける', pair: (v) => `積んだら${v}へも`, water: (h) => `水はあと約${h}`, takes: (h) => `積み終わるまで${h}`, ago: (h) => (h < 0.25 ? 'たった今' : `${half(Math.max(0.5, h))}時間前`), hour: (h) => (h < 0.1 ? 'すぐ' : `${Math.round(h * 10) / 10}時間`), guess: '見当', hut: '丘にいる', toward: (v) => `${v}へ`, homeIn: (h) => `戻り${h}`, wrote: (n) => `${n}通`,
    night: (n) => `第${n}夜`, asks: (a, b) => `${b}つの村のうち${a}つを守る`, rain: (v, h) => `雨の知らせ。水はあと約${h}で${v}へ`, plan: ['', ''], folk: ['雪橋', '柳の曲', '水車', '三戸', '麦の丘', '鴨池', '石の渡', '古窯', '葦口', '長堤', '塩倉', '灯の下', '海の門'], riders: ['馮じい', '満', '青', '小駒'],
    talk: [['行き先だけ言いな。道は知ってる。', '水のにおいは、馬のほうが先だ。', '遅れたのは、茶をすすめられてな。'], ['走りながら話す順番を考えてた。', '短いの？ それとも全部？', 'となり村のことも聞いてきたよ！'], ['着いた。済んだ。戻った。', '霧では見ない。聞くの。', '次。'], ['走れます！ 近いのは全部ぼくが！', '馬の名前はマメです。', '寝てません。考えごとです。']],
    fast: ['鴨がみんな岸に上がった。水は早い', '橋の下がもう鳴ってる。早く来るよ', '犬が川上にほえてる。早そうだ'], slow: ['まだ川で菜っ葉が洗える。遅いよ', '石がまだ出てる。水はのんびりだ', 'かえるが鳴いてる。急がないね'], held: ['水は来た。土のうが止めた', '水は過ぎた。灯はついたまま', '止まったよ。ぬれたのは靴だけ'], lost: ['水が先だった。みんな丘にいる', '家に水が入った。人は無事、丘の上', '水が戸口から入るのを見てた。みんな元気'], calm: ['伝えた。もう積んでる', '始めたのを見て帰ってきた', '村じゅうで砂を運んでる'], late: '着いた時には、水はもう過ぎていた', turned: '橋が渡れない。引き返した', lamp: (v) => `${v}に灯。積み終わった`, gate: '水門があいた。川下に一時間半', cut: '水が近い。橋はもう渡れない',
    hints: { drag: '騎手をいちばん上の村へ|左右で雪橋を選んで Enter|スティックで雪橋を選んで A', sent: '着くまで、命令も届かない', lit: '灯がついた。この村は守れた', home: '戻ってきた。もう一度出そう', old: 'これは何時間も前の水。今はもっと下にいる' },
    list: L(`三つの村|騎手はひとり、村は三つ。まずいちばん上へ。|行き先だけ言いな。道は知ってる。
      四つの村|札には何時間前の話かが書いてある。水は札より先にいる。|水のにおいは、馬のほうが先だ。
      五つの村|支流の村が先に知らせてくれる。早いか、遅いか。|鴨がみんな岸に上がったよ。
      六つの村|馬一頭では回りきれない。遠すぎる村は早めにあきらめる。|遅れたのは、茶をすすめられてな。
      麦畑|水門のある村は、畑を沈めて川下に一時間半を作れる。|麦は来年もはえるさ。
      二頭の馬|店でもうひとり雇える。ひとりは上、ひとりは下。|短いの？ それとも全部？
      石橋|水が来る一時間前に橋は落ちる。向こう岸を先に。|橋はじいさんが架けた。怒らないで。
      三つの支流|合流が三つ。ずれは重なっていく。|水の音が三つ聞こえる。
      霧の夜|霧で灯が見えない。騎手が戻るのを待つしかない。|霧では見ない。聞くの。
      長い堤|「積んだら次の村へも」と一枚に書ける。|次。
      急な水|水は馬とほとんど同じ速さ。知らせを待たずに出そう。|着いた。済んだ。戻った。
      河口|村は十三。終わりの二つは潮も来て、三十分早い。|夜明け前には、海も来る。`) as [string, string, string][],
    won: ['夜が明けた。灯は消えていない', '水は過ぎた。灯はそのまま', '寝ずの番も悪くない', '灯を数える。足りた'], fail: ['水が先だった。みんな丘にいる', 'もう少し。水は紙より速かった', '家はぬれた。人はみんな元気'], wasted: (n) => (n ? `むだ足 ${n}回` : 'むだ足は一度もなし'), kept: (a, b) => `守った村 ${a} / いる数 ${b}`, lamps: ['数が足りた', 'むだ足なし', '水門をあけず', 'ひと村多く'], empty: 'むだ足', soon: 'もう少し', practice: 'これは試し。手当は出ない', newGift: '窓辺にお礼がひとつふえた', realLine: '本当の水', saidLine: '思っていた水',
    wares: { riders: ['騎手', '走る人がふえる'], horse: ['速い馬', '村までの道が一割短い'], dove: ['伝書鳩', '見当が本当の水に近づく'], bags: ['よい土のう', '一割早く積める'] }, maxed: 'そろった', lack: (n) => `あと${n}`, shopLine: '守れなかった夜にも手当は出る。', hire: [['馮じい', '通った村へは近道'], ['満', 'となり村の話も持ち帰る'], ['青', '霧でも遅れない'], ['小駒', '丘から四つ先の村まで']],
    gifts: L(`たくあんの壺|雪橋から。雪の下で漬けた
      古い櫂|柳の曲から。水が引いたら返す約束
      小さな石うす|水車から。こしょうがひける
      三枚の表札|三戸から。一軒に一枚
      麦の束|麦の丘から。まだ青い
      木の鴨|鴨池から。ちゃんと浮く
      丸い石|石の渡から。四十年なでた石
      黒い茶わん|古窯から。少しゆがんだ
      竹垣のはし|葦口から。残りは鶏小屋へ
      子どもの絵|長堤から。馬の足が五本
      塩の袋|塩倉から。ぬれていない
      小さな灯|灯の下から。昼もともす
      貝がら|海の門から。潮の音がする`) as [string, string][], sillLine: '同じ村を五回守ると、お礼がひとつ届く。', giftHow: (a) => `守った ${a}/5`,
    otherLine: '毎回ちがう川を三晩つづけて。騎手ひとりから始め、手当は別勘定。', lockedLine: 'はじめの一分で命令を全部書く。あとは見ているだけ。', other: 'ほかの川', locked: '書ききり', otherNight: (k) => `ほかの川 ${k}晩目`, otherDone: (n) => `三晩で守った村は${n}`, best: (n) => `最多 ${n}`, closed: '河口まで行くと、ほかの川がひらく', traits: { gates: '水門がある。畑と時間を取りかえられる。', bridge: '橋がある。水の前に落ちる。', fog: '霧で灯が見えない。', pair: '命令一枚で二つの村へ。', plain: '川はおとなしい。水はちがう。' }, writeNow: (s) => `命令を書く あと${s}秒`, writeGo: '書けた', ended: ['海も引いて、灯が十三', '四人は丘で眠り、馬は立っている。雨はまた降る。川はほかにもある。'],
    helpLines: ['水は川上の村から順にくだる。土のうが間に合えば、その村は守れる。', '地図にあるのは何時間も前のこと。点線は見当で、本当の水ではない。', '騎手を村へ引っぱる。着いてから村が動き、戻ってからまた出せる。', '鴨のしるしは早い便り。水が早いか遅いかを教えてくれる。', '人はみな無事。間に合わない村はあきらめ、間に合う村へ。'],
  },
  en: {
    title: "Yesterday's River", line: 'Every report is hours old. The water is not waiting.', start: 'Light the lamp', go: 'Back to the night', nights: 'The nights', sill: 'Window sill', shop: 'Shop', more: 'Other rivers', help: 'How to play', close: 'Got it', pause: 'A short rest', resume: 'Keep watch', again: 'Same night again', out: 'All nights', next: 'Next night', retry: 'Try from here', skip: 'Skip',
    bags: 'Stack sandbags', sluice: 'Open the sluice', pair: (v) => `Bags, then on to ${v}`, water: (h) => `Water due in about ${h}`, takes: (h) => `Bags done in ${h}`, ago: (h) => (h < 0.25 ? 'just now' : `${half(Math.max(0.5, h))} h ago`), hour: (h) => (h < 0.1 ? 'no time' : `${Math.round(h * 10) / 10} h`), guess: 'my guess', hut: 'at the hut', toward: (v) => `to ${v}`, homeIn: (h) => `back in ${h}`, wrote: (n) => `${n} written`,
    night: (n) => `Night ${n}`, asks: (a, b) => `Save ${a} of ${b} villages`, rain: (v, h) => `Rain upstream. Water reaches ${v} in about ${h}`, plan: ['', ''], folk: ['Snowbridge', 'Willows', 'Mill', 'Doors', 'Barley', 'Duckpond', 'Ford', 'Old Kiln', 'Reeds', 'Longdyke', 'Saltings', 'Lampfoot', 'Seagate'], riders: ['Old Feng', 'Man', 'Qing', 'Colt'],
    talk: [["Name the place. I'll pick the road.", 'The horse smells water before I do.', 'Late, yes. They gave me tea.'], ['I worked out how to tell it on the way.', 'The short version or all of it?', 'I asked about the neighbours too!'], ['Got there. Did it. Back.', "In fog you don't look. You listen.", 'Next.'], ['I can ride! Give me all the near ones!', 'The horse is called Bean.', "I'm not asleep. I'm thinking."]],
    fast: ['The ducks are all ashore. It will be early', 'The bridge boards hum already. Early, I say', 'The dog barks upstream. It comes early'], slow: ['We still wash greens in the river. No hurry', 'The stones are still dry. It comes late', 'The frogs are singing. It takes its time'], held: ['The water came. The bags held', 'It went by, and the lamp is still lit', 'It held. One wet shoe, no more'], lost: ['The water came first. We are up the hill', 'Water in the house. Everyone is fine, uphill', 'We watched it walk in. All safe'], calm: ['Told them. They are stacking', 'I saw them start, so I came back', 'The whole village is carrying sand'], late: 'When I got there the water had gone by', turned: 'The bridge was closed. I had to turn', lamp: (v) => `A lamp at ${v}. The bags are up`, gate: 'The sluice is open: 1.5 h more downstream', cut: 'Water is near. The bridge is closed',
    hints: { drag: 'Drag the rider to the first village|Pick Snowbridge with the arrows, then Enter|Pick Snowbridge with the stick, then A', sent: 'The order only counts when he gets there', lit: 'A lamp. This village will hold', home: 'He is back. Send him out again', old: 'That water is hours old. By now it is further down' },
    list: L(`Three Villages|One rider, three villages. The first one upstream comes first.|Name the place. I'll pick the road.
      Four Villages|Each tag says how old the news is. The water is further than the tag.|The horse smells water before I do.
      Five Villages|Villages on a side stream send word ahead: early or late.|The ducks are all ashore.
      Six Villages|One horse cannot reach them all. Let the hopeless ones go early.|Late, yes. They gave me tea.
      Barley Fields|A village with a sluice can drown its field and buy 1.5 h downstream.|Barley grows again.
      Two Horses|The shop will hire a second rider. One goes up, one goes down.|The short version or all of it?
      Stone Bridge|The bridge closes an hour before the water. Serve the far side first.|My grandfather built it. Don't blame it.
      Three Streams|Three streams join, and every error adds to the next.|I can hear three kinds of water.
      Fog|No lamp can be seen. You only know what riders bring back.|In fog you don't look. You listen.
      Long Dyke|One order can say: stack bags, then carry this to the next village.|Next.
      Fast Water|The water is almost as fast as a horse. Leave before the news.|Got there. Did it. Back.
      The Mouth|Thirteen villages. The tide takes the last two half an hour early.|Before dawn the sea comes too.`) as [string, string, string][],
    won: ['Morning, and the lamps are still lit', 'The water has gone. The lamps have not', 'No sleep, and worth it', 'Count the lamps. Enough'], fail: ['The water won. Everyone is up the hill', 'Close. It was faster than the paper said', 'Wet floors, and nobody hurt'], wasted: (n) => (n ? `${n} ride${n > 1 ? 's' : ''} for nothing` : 'Not one ride for nothing'), kept: (a, b) => `${a} saved, ${b} needed`, lamps: ['Enough saved', 'No ride wasted', 'No sluice', 'One to spare'], empty: 'for nothing', soon: 'so close', practice: 'Only a try. No wage this time', newGift: 'A new present on the window sill', realLine: 'the real water', saidLine: 'what you believed',
    wares: { riders: ['Rider', 'One more on the road'], horse: ['Fast horse', 'Every road a tenth shorter'], dove: ['Pigeons', 'Your guess gets closer'], bags: ['Good bags', 'Stacked a tenth faster'] }, maxed: 'All there', lack: (n) => `${n} short`, shopLine: 'A lost night pays a little, too.', hire: [['Old Feng', 'Quicker where he has been'], ['Man', 'Brings news of the next village'], ['Qing', 'Fog does not slow her'], ['Colt', 'Goes four villages, no further']],
    gifts: L(`Pickled radish|From Snowbridge, buried in snow
      An old paddle|From Willows, on loan until summer
      A small millstone|From Mill, for pepper
      Three door plates|From Doors, one from each house
      A bunch of barley|From Barley, still green
      A wooden duck|From Duckpond. It floats
      A round stone|From Ford, held for forty years
      A black bowl|From Old Kiln, a little crooked
      A bit of fence|From Reeds. The hens got the rest
      A child's drawing|From Longdyke. Five legs on the horse
      A bag of salt|From Saltings, and dry
      A small lamp|From Lampfoot, lit by day as well
      A shell|From Seagate, with the tide in it`) as [string, string][], sillLine: 'Save a village five times and a present arrives.', giftHow: (a) => `saved ${a}/5`,
    otherLine: 'A new river each time, three nights in a row, from one rider up. Its wages stay there.', lockedLine: 'Write every order in the first minute. Then you can only watch.', other: 'Other rivers', locked: 'Sealed orders', otherNight: (k) => `Other river, night ${k}`, otherDone: (n) => `${n} villages saved in three nights`, best: (n) => `best ${n}`, closed: 'Reach the mouth first, then other rivers open', traits: { gates: 'There is a sluice: a field for some time.', bridge: 'There is a bridge. It closes before the water.', fog: 'Fog: no lamps to be seen.', pair: 'One order can serve two villages.', plain: 'A quiet river. The water is not.' }, writeNow: (s) => `Write your orders: ${s} s`, writeGo: 'All written', ended: ['The sea went back. Thirteen lamps', 'Four riders sleep on the hill, the horses stand. It will rain again, and there are other rivers.'],
    helpLines: ['The water walks down from village to village. Where the bags are up in time, it passes.', 'Everything on the map is hours old. The dotted line is a guess, not the water.', 'Drag a rider to a village. Work starts when he arrives; he is free when he is back.', 'A duck is word sent ahead: the water on this stretch will be early, or late.', 'Nobody gets hurt. Let the hopeless villages go and reach the ones you can.'],
  },
};
