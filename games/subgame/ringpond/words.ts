// Ringpond: every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { FrogId, Page } from './ponds';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((t, v, i) => t.replace('#' + (i + 1), String(v)), l[lang]);

export const T = {
  title: w('Ringpond', 'わっかの池', '一圈一圈'),
  under: w('One ring does nothing. Two rings, and a flower opens.', 'ひとつでは、なにも起きない。\nふたつ出会うと、花がひらく。', '一圈没什么，\n两圈碰上，花就开了。'),
  start: w('Touch the water', '水にさわる', '碰碰水'),
  nod: w('It felt that. It needs one more ring', '気づいたみたい。もうひとつ', '它知道了，还差一圈'),
  again: w('Two rings must arrive together. Try the second hand when it dips', 'ふたつのわっかが、いっしょに着くように。手がしずんだら、そこを', '两圈要一起到。小手按下去的时候，跟着点那里'),
  first: w('Drag me to where our rings will meet', 'わっかが出会うところに、すわらせて', '把我拖到圈和圈会碰上的地方'),
  beat: w('Tap a frog: a little early? A little late?', 'かえるにさわると、すこし早く、すこしおそく', '点一下青蛙：早一点，还是晚一点？'),
  invite: w('Invite', 'まねく', '请来'),
  come: w('#1 dew', 'しずく #1', '#1 滴'),
  full: w('Every leaf is taken', '葉っぱは、もういっぱい', '荷叶都坐满了'),
  sign: w('The pond did it. Like the picture', '池が、絵のとおりになった', '池塘照画上的样子开了'),
  page: w('New in the album: #1', '図鑑に「#1」', '图册多了一页：#1'),
  follow: w('Follow the lily pads', '葉っぱの道をゆく', '踩着荷叶走'),
  whole: w('The whole pond, at once', '池じゅうが、いちどに', '满池一起开了'),
  ashore: w('Resting on the bank', '岸でひとやすみ', '在岸上歇着'),
  slow: w('Slow look', 'ゆっくり見る', '慢看'),
  slowHow: w('Hold the water for a slow look', '水を長くおさえると、ゆっくりになる', '长按水面，时间会慢下来'),
  fly: w('Along here their rings meet', 'このあたりで、わっかが出会う', '它们的圈会在这条线上碰到'),
  flyNone: w('The dragonfly waits for two frogs', 'とんぼは、かえるが二ひきになるのを待っている', '蜻蜓等着有两只青蛙'),
  note: w('Notebook', '楽譜帳', '记谱本'),
  noteHow: w('Keeps three ways to sit. Frogs you have not invited are left out.', 'すわり方を、三つまでのこせます。', '可以记下三种坐法，随时换回来。'),
  keep: w('Write down', '書きとめる', '记下'),
  take: w('Sit like this', 'こうすわる', '照这样坐'),
  empty: w('An empty page', 'まだ白いページ', '还是空白'),
  frogs: w('#1 frogs', 'かえる #1ひき', '#1 只青蛙'),
  album: w('Album', '図鑑', '图册'),
  albumHow: w('#1 of 20 ways to bloom', '咲き方 20のうち #1', '20 种开法，见过 #1 种'),
  unseen: w('Not seen yet', 'まだ見ていない', '还没见过'),
  paused: w('The pond waits', '池は待っています', '池塘等着你'),
  resume: w('Back to the water', '水辺にもどる', '回到水边'),
  help: w('How it works', 'あそびかた', '怎么玩'),
  home: w('Title', 'タイトル', '回到开头'),
  back: w('Back', 'もどる', '返回'),
  close: w('Close', 'とじる', '合上'),
  shut: w('Turn the three signs of the pond before it', '手前の池の、三つの札がひらいたら', '前一个池塘的三块木牌都翻过来，就能去'),
  yard: w('Pond behind the house', '家のうらの池', '屋后小池'),
  mill: w('Mill pond', '水車の池', '磨坊池'),
  temple: w('Temple lotus pond', 'お寺の蓮池', '寺院莲池'),
  mirror: w('Mirror lake on the mountain', '山の上の鏡の湖', '山顶镜湖'),
  moon: w('Moon pond', '月の池', '月亮池'),
  white: w('White pond', '白い池', '白池'),
  newYard: w('Tap the water. Rings run out.', '水にさわると、わっかがひろがる。', '点点水，圈就荡开了。'),
  newMill: w('Every eight beats the wheel pushes a straight wave. It counts as a ring.', '八拍ごとに、水車がまっすぐな波を送る。わっか一つぶん。', '每八拍，水车推来一道直的波，也算一圈。'),
  newTemple: w('Now a frog lets you choose its beat: tap it. The drifting leaf stops rings.', 'かえるにさわると、たたく拍をえらべる。流れる葉は、わっかを止める。', '现在点青蛙可以改它的拍子。漂过来的荷叶会挡住圈。'),
  newMirror: w('White lilies rest longer and count twice. In the cloud shadow three rings are needed.', '白い睡蓮は長くやすみ、二つぶん。雲のかげでは、わっかが三つ要る。', '白睡莲歇得久，一次当两朵。云影里的花要三圈才开。'),
  newMoon: w('The rings of the big old frogs reach the far shore. Three buds wander.', '大きなかえるのわっかは、むこう岸まで届く。つぼみが三つ、うろうろする。', '老牛蛙的圈能走到对岸。有三个花苞会自己挪地方。'),
  newWhite: w('Your own pond. Drag buds and frogs as you like; drop them on the bank to send them away.', 'じぶんの池。つぼみもかえるも好きな場所へ。岸に置くと帰ります。', '自己的池塘。花苞和青蛙随便放，拖到岸上就是请回去。'),
  code: w('Score', '譜', '谱'),
  codeHow: w('This is your pond in 32 letters. Copy it for a friend, or write a friend\'s here.', 'この池を、32文字で書いたもの。友だちに渡すか、友だちの譜をここに。', '这是你的池塘，写成 32 个字母。抄给朋友，或者把朋友的写进来。'),
  play: w('Play this score', 'この譜で鳴らす', '照这份谱来'),
  wrong: w('A letter is missing or wrong', 'どこか一文字ちがうようです', '好像有个字母不对'),
  bud: w('Bud', 'つぼみ', '花苞'),
  help1: w('Tap the water: a ring runs out. When two rings reach a bud at the same moment, it opens and gives dew. Three rings give more.', '水にさわると、わっかがひろがる。ふたつが同時につぼみに着くと、花がひらいて、しずくをくれる。三つなら、もっと。', '点水面，圈会荡开。两圈同时碰到花苞，花就开，给一滴露水。三圈一起到，给得更多。'),
  help2: w('Dew invites frogs. A frog taps the water every four beats, by itself. Drag it anywhere, whenever you like.', 'しずくでかえるをまねく。かえるは四拍ごとに、ひとりで水をたたく。いつでも、どこへでも動かせる。', '露水可以请青蛙。青蛙每四拍自己敲一次水，随时可以拖到别处。'),
  help3: w('Only the difference counts. As far from one frog as from the other: they meet. Half a beat late: that much closer.', 'だいじなのは、距離の差。どちらからも同じ遠さなら出会う。半拍おそいなら、そのぶん近くへ。', '只看差多少：离两边一样远就会碰上；晚半拍的那只，要坐近一点。'),
  help4: w('A bud that glows softly will open. Drag a frog to the bank and it rests. Turn the three wooden signs to find the next pond.', 'ほんのり色づいたつぼみは、もうすぐひらく。岸に置いたかえるは、やすむ。三つの札がひらけば、つぎの池へ。', '透着颜色的花苞等会儿就开。青蛙拖到岸上会歇着。三块木牌都翻过来，路就通到下一个池塘。'),
  keys: w('Arrows move the mark, Space touches the water or picks up a frog, Tab the next frog, 1 to 8 its beat, S slow look, Esc pause.', '矢印でしるしを動かし、スペースで水にさわる・かえるを持つ。Tabでつぎのかえる、1〜8で拍、Sでゆっくり、Escで一時停止。', '方向键移动记号，空格点水或拿起青蛙，Tab 换一只青蛙，1 到 8 改拍子，S 慢看，Esc 暂停。'),
  pad: w('Stick moves the mark, A touches the water or picks up a frog, X the next frog, shoulder buttons its beat, B slow look, Start pause.', 'スティックでしるしを動かし、Aで水にさわる・かえるを持つ。Xでつぎのかえる、LR で拍、Bでゆっくり、Startで一時停止。', '摇杆移动记号，A 点水或拿起青蛙，X 换一只青蛙，肩键改拍子，B 慢看，Start 暂停。'),
  touch: w('Tap the water, drag a frog, tap a frog. Hold the water to look slowly.', '水にタップ、かえるはドラッグ、かえるをタップで拍。水を長おしすると、ゆっくりになる。', '点水面，拖青蛙，点青蛙改拍子。按住水面不放，时间会慢下来。'),
} satisfies Record<string, Line>;

export const NAMES: Record<FrogId, Line> = {
  bean: w('Bean', 'まめ', '豆'), ripple: w('Ripple', 'さざ', '小满'), hush: w('Hush', 'しず', '阿静'), plump: w('Plump', 'もち', '胖墩'), twice: w('Twice', 'ふたつ', '两声'), dew: w('Dew', 'つゆ', '露'), moss: w('Moss', 'こけ', '苔'),
  late: w('Late', 'おくれ', '慢半拍'), bell: w('Bell', 'すず', '铃铛'), hill: w('Hill', 'とおやま', '远山'), parasol: w('Parasol', 'からかさ', '纸伞'), monk: w('Monk', 'おしょう', '和尚'), drum: w('Old Drum', 'ふるだいこ', '老鼓'), moon: w('Moon', 'つき', '月'),
};
/** What a frog is like, where it is not like the others. */
export const WAYS: Partial<Record<FrogId, Line>> = {
  twice: w('Taps twice, half a beat apart', '半拍あけて、二回たたく', '隔半拍，连敲两下'),
  late: w('Its ring walks slowly', 'わっかが、ゆっくり歩く', '它的圈走得慢'),
  monk: w('Every eight beats, but counts as two', '八拍に一回。でも二つぶん', '八拍才敲一次，一圈当两圈'),
  parasol: w('Rings on one side only. Tap again to turn', 'わっかは片がわだけ。もう一度さわると向きが変わる', '圈只走半边，再点一下转个方向'),
  drum: w('Its ring goes to the far shore', 'わっかが、むこう岸まで届く', '圈能走到对岸'),
  moon: w('Its ring goes to the far shore', 'わっかが、むこう岸まで届く', '圈能走到对岸'),
};
export const TALK: Record<FrogId, Line[]> = {
  bean: [w('Plip. Was that me?', 'ぽちゃ。いまの、ぼく？', '嗒。刚才是我吗？'), w('I like it by the reeds.', 'あしのそばが、すき。', '我喜欢靠着芦苇。'), w('Together this time!', 'こんどは、いっしょに！', '这次一起！')],
  late: [w('…Oh, now?', '…あ、いま？', '……啊，是现在？'), w('Late is also a place.', 'おそいのも、いい場所だよ。', '晚一点，也是个好位置。'), w('See? It waited for me.', 'ほら、待っててくれた。', '看，它等我了。')],
  drum: [w('Room, please. I go far.', 'すこしあけて。わしのは遠くまでいく。', '让开些，我这一圈走得远。'), w('One. Is enough.', 'ひとつ。それで、じゅうぶん。', '一下，够了。'), w('Listen to the other shore.', 'むこう岸を、きいてごらん。', '你听对岸。')],
  ripple: [w('Round and round it goes.', 'まるく、まるく。', '一圈，又一圈。'), w('Yours was rounder.', 'きみのほうが、まるかった。', '你那圈比我圆。')],
  hush: [w('Listen first.', 'まず、きいて。', '先听一听。'), w('…', '…', '……')],
  plump: [w('Is there cake after this?', 'おわったら、おだんごある？', '敲完有点心吗？'), w('The leaf holds. Good leaf.', 'この葉っぱ、しっかりしてる。', '这片荷叶真结实。')],
  twice: [w('Tap, tap!', 'ぽん、ぽん！', '嗒、嗒！'), w('One is lonely.', 'ひとつじゃ、さみしいでしょ。', '只敲一下多冷清。')],
  dew: [w('I was a drop this morning.', '朝は、しずくだったの。', '我早上还是一滴水。'), w('Cold, clear, mine.', 'つめたくて、すきとおって、すき。', '凉凉的，真清楚。')],
  moss: [w('I have sat here for years.', 'ずっと、ここにいる。', '我坐在这儿好多年了。'), w('A flower grew on me once.', 'いちど、せなかに花が咲いた。', '我背上开过一朵花。')],
  bell: [w('Did I ring too high?', '高すぎたかな？', '我的声音太尖了吗？'), w('Ting!', 'ちりん！', '叮！')],
  hill: [w('From far away it looks small.', '遠くから見ると、小さいものさ。', '远远看去，都很小。'), w('Snow is coming, not today.', '雪がくるよ。今日じゃないけど。', '要下雪了，不过不是今天。')],
  parasol: [w('It is not raining. I like it anyway.', '雨じゃないけど、さしていたいの。', '没下雨，我就爱撑着。'), w('This side only, please.', 'こっちがわだけ、ね。', '只管这一边。')],
  monk: [w('Wait. Wait. Now.', 'まて。まて。いま。', '等。再等。好。'), w('Half as often, twice as much.', '半分の数で、倍のおもさ。', '少敲一半，多一倍。')],
  moon: [w('Good evening, small one.', 'こんばんは、小さいひと。', '晚上好，小不点。'), w('I came down to hear this.', 'これを聴きに、おりてきた。', '我是下来听这个的。')],
};
export const PICTURES_OF: Record<Page, Line> = {
  hand: w('Open one by hand', '手で、ひとつ', '手点开一朵'), two: w('Two in one beat', '一拍に、ふたつ', '一拍开两朵'), nohand: w('Every bud once, without a hand', '手をつかわず、ぜんぶ一度ずつ', '不用手，每朵都开过'),
  three: w('Three rings on one bud', 'ひとつの花に、わっか三つ', '一朵同时接三圈'), wheel: w('Catch the wave of the wheel', '水車の波を、うけとめる', '接住水车的波'), beat3: w('Three in one beat', '一拍に、みっつ', '一拍开三朵'),
  pair: w('Three flowers, two frogs', '二ひきで、花みっつ', '两只青蛙开三朵'), trio: w('Five flowers, three frogs', '三びきで、花いつつ', '只用三只青蛙开五朵'), round: w('The whole pond within four beats', '四拍のうちに、池ぜんぶ', '四拍里全都开过'),
  neat: w('Four beats, no ring in vain', '四拍、むだなわっかなし', '四拍没有一圈落空'), slowmeets: w('The slow ring arrives in time', 'おそいわっかが、間にあう', '慢圈赶上了'), four: w('Four rings on one bud', 'ひとつの花に、わっか四つ', '一朵同时接四圈'),
  beat5: w('Five in one beat', '一拍に、いつつ', '一拍开五朵'), cloud: w('A flower in the shadow of the cloud', '雲のかげで、ひとつ', '云影里开一朵'), lilies: w('Three white lilies in one beat', '白い睡蓮みっつ、おなじ拍', '三朵睡莲同一拍开'),
  mirror: w('Six flowers, frogs like in a mirror', '鏡のようにすわって、花むっつ', '左右对称，开六朵'), five: w('Five rings on one bud', 'ひとつの花に、わっか五つ', '一朵同时接五圈'), shore: w('Open a flower on the far shore', 'むこう岸の花を、ひらく', '开对岸的花'),
  beat10: w('Ten in one beat', '一拍に、とお', '一拍开十朵'), fullbeat: w('The whole pond in one beat', '一拍に、池ぜんぶ', '满池同一拍开'),
};
