// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
type Three = [string, string, string];
export interface Words {
  title: string; line: string; start: string; go: string; races: string; help: string; close: string; back: string; pause: string; resume: string; again: string; out: string; next: string;
  names: string[]; about: string[]; dogs: Three[]; km(n: number): string; from(c: string, h: number): string; hours(n: string): string; left(n: string): string; over: string; best(s: string): string; prize(n: number): string; closed: string;
  team(n: number): string; pick: string; needLead: string; needEight: string; leads: string; asks: string; night: string; pair: string; nap: string; kit: Three; kitLine: Three; buy: string; full: string; poor: string; gear: string; depart: string; carry: string;
  snow: [string, string, string, string]; stop: string; camp: string; woods: string; soup: string; paw(n: string): string; pawed: string; lead(n: string): string; wont(n: string): string; makeLead: string; sleep: string; leave: string; wake: string; nap2(h: number, c: string): string; sits(n: string): string;
  hints: Record<'stop' | 'soup' | 'lead' | 'dial' | 'sleep' | 'fox' | 'tired' | 'soft' | 'hard' | 'last' | 'woods' | 'look' | 'dark' | 'refuse' | 'late', string>; states: [string, string, string, string]; called: string[]; foxNo: string;
  won: string[]; late: string[]; time(a: string, b: string): string; earn(n: number): string; strip: string; worst(c: string): string; novaWon: string; novaIs(a: string): string; newLead(n: string): string; end: [string, string];
  nova: string[]; dunan: string[]; aye: string[]; intro: string[]; who: Three; more: string; week: string; weekLine: string; own: string; ownLine: string; school: string; schoolLine: string; ownKm: string; ownStart: string; ownSky: string; skies: string[]; stripes(n: number): string; ledBy(n: number): string; closedMore: string; ours: string; hers: string; yours: string; free: string; helpLines: string[]; saved: string; drop: string;
}
const D = (s: string): Three[] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()) as Three);
const zh: Words = {
  title: '歇也是赶路', line: '它们永远不会先说累，所以要你来说。', start: '松开刹车', go: '接着跑', races: '八场比赛', help: '怎么跑', close: '知道了', back: '返回', pause: '停一停', resume: '接着跑', again: '重跑这一场', out: '回到名单', next: '下一场',
  names: ['河口', '松林', '冰湖', '雾湾', '双城', '白河', '白夜', '长夜'],
  about: ['短短一段河岸。跑一段，停一次，换一只狗领头。', '林子里不能一直是灰耳领头。它回程比去程累。', '一整面冰，雪总是硬的。敢不敢一口气多跑一会儿？', '傍晚出发，好雪就在前面。后半夜起暖雾，雪会变软。', '清早就在化雪。先走还是先睡，自己看天气带。', '二十小时以后变冷。留着力气，好雪在后头。', '两个白天都热。白天睡，夜里跑。', '两天两夜，前面学的全用上。'],
  dogs: D(`灰耳|什么都见过，不爱叫|走吧
小满|有一只耳朵立不起来|我听见了，两只都听见了
墨|晚八点到早八点最有劲|天黑了才好
大豆|弟弟不在，它总回头找|二豆呢？
二豆|哥哥不在，它总回头找|大豆呢？
阿雪|最小的一只，最后一个累|我还行
钉子|尾巴短，摇起来整个身子都在摇|快，快
白袜|躺下就着|叫我的时候轻一点
老船长|十一岁，领头一点不费劲|不急，路又不会跑
火石|力气最大，不会省|让我来
米粒|跑一天还想玩|那边有雪堆！
风铃|叫声最高|嗷呜`),
  km: (n) => `${n} 公里`, from: (c, h) => `${c} 出发，限 ${h} 小时`, hours: (n) => `${n} 小时`, left: (n) => `还有 ${n} 小时`, over: '过了限时', best: (s) => `最好 ${s} 小时`, prize: (n) => `奖金 ${n}`, closed: '前一场赶上了才开',
  team: (n) => `挑八只狗　${n}/8`, pick: '点一只狗，带上或留下', needLead: '至少带两只肯领头的', needEight: '还不满八只', leads: '肯领头', asks: '不爱领头', night: '夜里更省力', pair: '兄弟要一起带', nap: '躺下就着', kit: ['轻雪橇', '脚套', '干草'], kitLine: ['货轻一成，跑得快', '每小时少累一点', '睡得更香'], buy: '换', full: '到顶了', poor: '奖金不够', gear: '换装备', depart: '出发', carry: '接着昨晚的营地',
  snow: ['雪硬', '雪还行', '雪发软', '雪烂了'], stop: '扎营', camp: '营地', woods: '林子里背风，睡得更好', soup: '喂汤', paw: (n) => `${n}的脚里结了冰，点它`, pawed: '好了，不硌脚了', lead: (n) => `换${n}领头`, wont: (n) => `${n}不肯领头，低头看着雪`, makeLead: '领头', sleep: '睡吧', leave: '不睡，走', wake: '叫起来', nap2: (h, c) => `睡 ${h} 小时，${c} 起来`, sits: (n) => `${n}坐下了。大家歇满四个钟头再走`,
  hints: { stop: '灰耳回头了，该停了。点“扎营”', soup: '一只一只喂汤：手指从它们身上划过去', lead: '领头的最累。把一只有劲的拖到最前面', dial: '拖白色的一段：睡几个钟头', sleep: '第二、三、四个钟头恢复得最快', fox: '有只狗在看狐狸，点它叫一声', tired: '绳子松了，它是真的累了', soft: '下午雪软，这会儿睡最划算', hard: '雪冻硬了，跑得又快又省力', last: '最后二十公里，能冲就冲', woods: '前面有片林子，睡那儿更香', look: '带子越高，雪越硬', dark: '天黑了，雪在变硬', refuse: '这只不肯领头。脖子上有亮圈的才肯', late: '过了限时也能到，奖金一半' },
  states: ['精神好', '有点累', '很累', '快坐下了'], called: ['来了来了', '没看，没看', '那是只狐狸', '跟上了'], foxNo: '它没在看狐狸，是累了',
  won: ['到了，尾巴还在摇', '到了，它们还想跑', '赶上了，汤是热的', '到了，灯还亮着', '赶上了，一个都没坐下'], late: ['到了，就是天又亮了', '到了，汤凉了一点', '到了，大家先睡'], time: (a, b) => `${a} 小时，限 ${b}`, earn: (n) => `奖金 +${n}`, strip: '黑色在跑，白色在睡，高的地方雪硬', worst: (c) => `诺娃圈了 ${c} 那一段：雪最软，还在跑`, novaWon: '比诺娃早到，她把带子送给你', novaIs: (a) => `诺娃当年 ${a} 小时`, newLead: (n) => `${n}第一次领头跑到终点`, end: ['长夜跑完了', '诺娃看了很久那条带子，说：睡得真好。'],
  nova: ['快的人都会跑，赢的人会睡。', '你看的是表，要看耳朵。', '四个钟头。我说四个就四个。', '领头的不说累，它只回头。', '下午的雪是用来睡的。', '林子里睡一个钟头，顶外头一个多。', '别等它们坐下。', '今天你比我当年会睡。'], dunan: ['你又停了？那我先走，天亮见。', '……你什么时候跑到我前面的？', '我的狗也想在你那儿睡。', '前面雪软，我可不停。', '早啊。你睡得不错。'], aye: ['爪子，一只一只来。', '三十二只脚，都好。你呢？', '汤在锅里，狗的那锅更香。'],
  intro: ['先跑一段。灰耳回头看你，就停。', '带两只肯领头的。一只累了换另一只。', '湖上的雪白天也硬，别歇太多。', '趁傍晚多跑一点，起雾的时候睡。', '化雪天急不得。夜里才是路。', '头一天省着点，第二天夜里雪好。', '白天太阳照着，它们睡得更香。', '两天两夜。别背时刻表，看它们。'], who: ['诺娃', '杜南', '阿叶'],
  more: '别的路', week: '本周的路', weekLine: '天气每周一换，只和自己上次比', own: '自己的路', ownLine: '公里、钟点、天气都由你定', school: '训练道', schoolLine: '四十公里，不限时，让不爱领头的试一次', ownKm: '公里', ownStart: '出发', ownSky: '天气', skies: ['平常', '化雪', '寒潮', '白天热'], stripes: (n) => `诺娃的带子 ${n}/8`, ledBy: (n) => `领过头的狗 ${n}/12`, closedMore: '跑完长夜以后开', ours: '你', hers: '诺娃', yours: '上次', free: '不限时',
  helpLines: ['狗自己会跑，路只有一条。你决定什么时候停。', '底下的带子是雪：高的地方硬，跑得快又省力；低的地方软。', '每只狗底下有一条精神。低于一大半，全队就慢下来。', '领头的最累。扎营的时候把另一只拖到最前面。', '睡第二、三、四个钟头恢复最快。白天和林子里睡得更香。', '有狗看狐狸就点它。真累了，点它也没用，该停了。'], saved: '有一场跑到一半', drop: '不要了',
};
const ja: Words = {
  title: '休むのも、走るうち', line: '犬は自分から止まらない。止めるのが、あなたの仕事。', start: 'ブレーキをはなす', go: 'つづきを走る', races: '八つのレース', help: '走り方', close: 'わかった', back: 'もどる', pause: 'ひとやすみ', resume: 'つづける', again: 'はじめから走る', out: '一覧へもどる', next: 'つぎのレース',
  names: ['河口', '松の森', '氷の湖', '霧の入り江', 'ふたつの町', '白い川', '白夜', '長い夜'],
  about: ['川ぞいの短い道。ひと走りして、一度休んで、先頭をかえる。', '灰耳ひとりに先頭はまかせられない。帰りのほうがこたえる。', '一面の氷。雪はずっとかたい。どこまで続けて走れるか。', '夕方に出る。いい雪は目の前。夜ふけに暖かい霧がくる。', '朝から雪どけ。先に走るか、先に寝るか。', '二十時間たつと冷えこむ。力はあとに残しておく。', '昼は二日とも暑い。昼に寝て、夜に走る。', '二日二晩。おぼえたことを、ぜんぶ使う。'],
  dogs: D(`灰耳|なんでも見てきた。あまり吠えない|行こうか
こみち|片耳だけ立たない|聞こえてる。両方で
墨|夜八時から朝八時がいちばん元気|暗くなってからが本番
大豆|弟がいないと、ふり返ってばかり|小豆は？
小豆|兄がいないと、ふり返ってばかり|大豆は？
ゆき|いちばん小さくて、最後まで疲れない|まだいける
くぎ|しっぽが短いので、体ごとふる|はやく、はやく
くつした|横になったら、もう寝ている|起こすなら、そっと
船長|十一歳。先頭がまるで苦にならない|道は逃げないよ
火打|力はいちばん、かげんは知らない|まかせて
米つぶ|一日走っても、まだ遊びたい|あそこに雪の山！
風鈴|いちばん高い声で鳴く|わおーん`),
  km: (n) => `${n} km`, from: (c, h) => `${c} 出発、${h}時間以内`, hours: (n) => `${n}時間`, left: (n) => `のこり ${n}時間`, over: '時間はすぎた', best: (s) => `最高 ${s}時間`, prize: (n) => `賞金 ${n}`, closed: 'ひとつ前に間に合うと開く',
  team: (n) => `八ぴき選ぶ　${n}/8`, pick: '犬をタップして、連れていくか決める', needLead: '先頭をやれる犬を二ひき以上', needEight: 'まだ八ぴきいない', leads: '先頭になれる', asks: '先頭は苦手', night: '夜は疲れにくい', pair: '兄弟いっしょがいい', nap: 'すぐ寝る', kit: ['軽いそり', '犬のくつ', '干し草'], kitLine: ['荷が一割軽くなる', '一時間の疲れがへる', 'よく眠れる'], buy: '買う', full: 'ここまで', poor: '賞金がたりない', gear: '道具', depart: '出発', carry: 'ゆうべの野営から',
  snow: ['雪がかたい', '雪はまずまず', '雪がゆるい', '雪がべちゃべちゃ'], stop: '野営', camp: '野営地', woods: '森は風がこない。よく眠れる', soup: 'スープ', paw: (n) => `${n}の足に氷。タップして取る`, pawed: '取れた。もう痛くない', lead: (n) => `先頭は${n}`, wont: (n) => `${n}は先頭をいやがって、雪を見ている`, makeLead: '先頭へ', sleep: 'おやすみ', leave: '寝ないで出る', wake: '起こす', nap2: (h, c) => `${h}時間寝て、${c}に起きる`, sits: (n) => `${n}が座った。みんなで四時間休む`,
  hints: { stop: '灰耳がふり返った。「野営」で休もう', soup: '指でなぞって、みんなにスープを', lead: '先頭がいちばん疲れる。元気な犬を前へ引っぱる', dial: '白いところを引いて、寝る時間を決める', sleep: '二、三、四時間目がいちばん回復する', fox: 'きつねを見ている犬がいる。タップで呼ぶ', tired: '綱がゆるい。ほんとうに疲れている', soft: '午後は雪がゆるむ。寝るなら今', hard: '雪がしまった。速くて、楽に走れる', last: 'あと二十キロ。行けるなら一気に', woods: 'この先に森。そこならよく眠れる', look: '帯が高いほど、雪はかたい', dark: '日が落ちた。雪がしまってくる', refuse: 'この犬は先頭がいや。光る輪の犬を選ぶ', late: '時間をすぎても着けばいい。賞金は半分' },
  states: ['元気', 'すこし疲れた', 'かなり疲れた', 'もう座りそう'], called: ['はいはい', '見てない、見てない', 'あれ、きつねだった', '追いついた'], foxNo: 'きつねじゃない。疲れている',
  won: ['着いた。まだしっぽを振ってる', '着いた。まだ走りたそう', '間に合った。スープが熱い', '着いた。灯りがついている', '間に合った。だれも座らなかった'], late: ['着いた。もう朝だけど', '着いた。スープはぬるい', '着いた。まず寝よう'], time: (a, b) => `${a}時間（${b}以内）`, earn: (n) => `賞金 +${n}`, strip: '黒は走り、白は眠り。高いところは雪がかたい', worst: (c) => `ノヴァのしるしは${c}ごろ。いちばんゆるい雪で走っていた`, novaWon: 'ノヴァより早い。帯をくれた', novaIs: (a) => `ノヴァは ${a}時間`, newLead: (n) => `${n}がはじめて先頭でゴール`, end: ['長い夜を走りきった', 'ノヴァは帯をながめて言った。いい寝かただ。'],
  nova: ['速い人は走るのがうまい。勝つ人は、寝るのがうまい。', '時計じゃなくて、耳を見な。', '四時間。わたしが四時間と言ったら四時間。', '先頭は疲れたと言わない。ふり返るだけ。', '午後の雪は、寝るためにある。', '森の一時間は、外の一時間より長い。', '座るまで待つんじゃないよ。', '今日のあんたは、昔のわたしより寝かたがうまい。'], dunan: ['また休むのか。じゃ、朝に会おう。', '……いつ抜いた？', 'うちの犬も、そっちで寝たがってる。', 'この先はゆるいが、おれは止まらん。', 'おはよう。よく寝たな。'], aye: ['はい、足。ひとりずつね。', '三十二本、ぜんぶ元気。あなたは？', 'スープあるよ。犬のほうがいいにおいだけど。'],
  intro: ['まず走ってみな。灰耳がふり返ったら止める。', '先頭になれる犬を二ひき。疲れたらかわる。', '湖の雪は昼もかたい。休みすぎないこと。', '夕方のうちにかせいで、霧のあいだに寝る。', '雪どけの日はあせらない。夜が道になる。', '一日目は楽に。二日目の夜がいい雪だ。', '日なたの犬は、よく眠るよ。', '二日二晩だ。時刻表じゃなく、犬を見な。'], who: ['ノヴァ', 'ドゥナン', '葉さん'],
  more: 'ほかの道', week: '今週の道', weekLine: '天気は週がわり。くらべるのは前の自分だけ', own: '自分の道', ownLine: '距離も時刻も天気も、自分で決める', school: '練習の道', schoolLine: '四十キロ、時間は気にせず。先頭が苦手な犬の番', ownKm: '距離', ownStart: '出発', ownSky: '天気', skies: ['ふつう', '雪どけ', '寒波', '昼は暑い'], stripes: (n) => `ノヴァの帯 ${n}/8`, ledBy: (n) => `先頭で走った犬 ${n}/12`, closedMore: '長い夜を走りきると開く', ours: 'あなた', hers: 'ノヴァ', yours: '前回', free: '時間制限なし',
  helpLines: ['犬は自分で走る。道は一本。いつ止めるかを決める。', '下の帯が雪のようす。高いとかたくて速く、低いとゆるくて疲れる。', '犬の足もとの線が元気。半分をわると、みんなおそくなる。', '先頭がいちばん疲れる。野営でべつの犬を前へ引っぱる。', '二、三、四時間目がよく回復する。昼と森の中はもっとよく眠れる。', 'きつねを見ている犬はタップで呼ぶ。疲れているなら、休む時間。'], saved: 'とちゅうのレースがある', drop: 'やめる',
};
const en: Words = {
  title: 'Rest Is Racing', line: "They will never tell you they're tired. Knowing is your half of the job.", start: 'Let them go', go: 'Back on the trail', races: 'Eight races', help: 'How to run', close: 'Got it', back: 'Back', pause: 'Stopped', resume: 'Go on', again: 'Start this race again', out: 'Back to the list', next: 'Next race',
  names: ['River Mouth', 'The Pines', 'Ice Lake', 'Fog Bay', 'Two Towns', 'White River', 'White Nights', 'The Long Night'],
  about: ['A short run along the bank. Go, stop once, change the leader.', "Ash can't lead all the way. The road home is the hard half.", 'One sheet of ice, firm all day. How long do you dare to keep going?', 'You leave at dusk with good snow ahead. Warm fog comes later.', 'It thaws from dawn. Go first or sleep first? Read the strip.', 'After twenty hours the cold comes. Save something for it.', 'Two hot days. Sleep in the sun, run in the dark.', 'Two days and two nights. Everything you have learned.'],
  dogs: D(`Ash|has seen it all and says little|Off we go
Patch|has one ear that won't stand up|I heard you. With both
Ink|is strongest from eight at night to eight in the morning|Better once it's dark
Bean|keeps looking back when his brother stays home|Where's Pod?
Pod|keeps looking back when his brother stays home|Where's Bean?
Snow|is the smallest and the last to tire|I'm all right
Nail|has a tail so short that all of him wags|Quick, quick
Socks|is asleep as soon as he lies down|Wake me gently
Captain|is eleven, and leading costs him nothing|The trail won't run off
Flint|is the strongest and never saves any of it|Let me
Crumb|runs all day and still wants to play|A snowbank!
Chime|has the highest voice of all|Awoo`),
  km: (n) => `${n} km`, from: (c, h) => `Leaves ${c}, ${h} hours to do it`, hours: (n) => `${n} hours`, left: (n) => `${n} hours left`, over: 'Past the time', best: (s) => `best ${s} h`, prize: (n) => `prize ${n}`, closed: 'Opens when you make the one before in time',
  team: (n) => `Choose eight   ${n}/8`, pick: 'Tap a dog to take it or leave it at home', needLead: 'Take at least two that will lead', needEight: 'Not eight yet', leads: 'will lead', asks: "won't lead", night: 'fresher at night', pair: 'brothers go together', nap: 'sleeps at once', kit: ['Light sled', 'Booties', 'Straw'], kitLine: ['a tenth less to pull', 'every hour tires less', 'deeper sleep'], buy: 'Buy', full: 'All done', poor: 'Not enough prize money', gear: 'Gear', depart: 'Leave', carry: "From last night's camp",
  snow: ['Hard snow', 'Fair snow', 'Soft snow', 'Slush'], stop: 'Camp', camp: 'Camp', woods: 'No wind in the woods. They sleep better here', soup: 'Soup', paw: (n) => `${n} has ice in a paw. Tap it out`, pawed: 'Out. That feels better', lead: (n) => `${n} leads now`, wont: (n) => `${n} won't lead and studies the snow`, makeLead: 'Lead', sleep: 'Sleep', leave: 'No sleep, go', wake: 'Wake them', nap2: (h, c) => `Sleep ${h} h, up at ${c}`, sits: (n) => `${n} sat down. Four hours of rest for everybody`,
  hints: { stop: 'Ash looked back. Time to stop: tap Camp', soup: 'Soup for all: slide a finger across them', lead: 'Leading tires most. Drag a fresh dog to the front', dial: 'Drag the white part: how long to sleep', sleep: 'The second, third and fourth hour give the most', fox: 'One of them is watching a fox. Tap to call it', tired: 'Slack line. This one is truly tired', soft: 'Soft snow all afternoon. Sleep through it', hard: 'The snow has set. Fast and easy now', last: 'Twenty kilometres. Go for it if you can', woods: 'Woods ahead. They would sleep better there', look: 'The higher the strip, the harder the snow', dark: 'Night. The snow is setting', refuse: "This one won't lead. Choose one with a bright ring", late: 'You can still arrive. Half the prize' },
  states: ['fresh', 'a little tired', 'very tired', 'about to sit'], called: ['Coming, coming', "Wasn't looking", 'That was a fox', 'Back in line'], foxNo: 'No fox. This one is tired',
  won: ['In, and tails still wagging', 'In, and they want more', 'In time. The soup is hot', 'In, and the lamps are lit', 'In time, and nobody sat down'], late: ["In. It's just morning again", 'In. The soup went cold', 'In. Sleep first'], time: (a, b) => `${a} h of ${b}`, earn: (n) => `Prize +${n}`, strip: 'Dark is running, white is sleep. High means hard snow', worst: (c) => `Nova circled ${c}: the softest snow, and you were running`, novaWon: 'Earlier than Nova. The strip is yours', novaIs: (a) => `Nova took ${a} h`, newLead: (n) => `${n} led a team home for the first time`, end: ['The Long Night is done', 'Nova looked at your strip for a long time. "Beautifully slept."'],
  nova: ['Fast folk know how to run. The ones who win know how to sleep.', 'Stop looking at your watch. Look at their ears.', "Four hours. When I say four, it's four.", 'A leader never says it is tired. It looks back.', 'Afternoon snow is for sleeping.', 'An hour in the woods is worth more than an hour outside.', "Don't wait until they sit.", 'You sleep better than I ever did.'], dunan: ['Stopping again? See you at sunrise, then.', '...When did you get past me?', 'My lot would rather camp with you.', "Soft ahead. I'm not stopping, though.", 'Morning. You slept well.'], aye: ['Paws, please. One at a time.', 'Thirty-two feet, all fine. And yours?', "There's soup. The dogs' pot smells better."],
  intro: ['Just run. When Ash looks back, stop.', 'Take two that will lead, and change them.', "The lake stays firm all day. Don't rest too much.", 'Make ground at dusk and sleep through the fog.', "Never hurry a thaw. The night is your road.", 'Go easy on day one. The second night is the good one.', 'Dogs sleep best in the sun.', "Two days, two nights. Don't learn a timetable. Watch them."], who: ['Nova', 'Dunan', 'Aye'],
  more: 'Other trails', week: "This week's trail", weekLine: 'New weather every Monday. Only your own last time counts', own: 'Your own trail', ownLine: 'You choose length, hour and weather', school: 'Training trail', schoolLine: 'Forty kilometres, no clock. For dogs that never lead', ownKm: 'Length', ownStart: 'Leaves', ownSky: 'Weather', skies: ['Usual', 'Thaw', 'Cold snap', 'Hot days'], stripes: (n) => `Nova's strips ${n}/8`, ledBy: (n) => `Dogs that have led ${n}/12`, closedMore: 'Opens after The Long Night', ours: 'You', hers: 'Nova', yours: 'Last', free: 'no clock',
  helpLines: ['The dogs run by themselves on one trail. You decide when to stop.', 'The strip below is the snow. High is hard: fast and easy. Low is soft.', 'The line under a dog is its strength. Below half, all get slower.', 'Leading tires most. In camp, drag another dog to the front.', 'Hours two, three and four give the most. Sun and woods help.', 'Tap a dog that watches a fox. If it is truly tired, it is time to stop.'], saved: 'A race is still under way', drop: 'Drop it',
};
export const TEXT: Record<Lang, Words> = { zh, ja, en };
