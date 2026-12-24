// All texts, each language written by itself. {n} and {m} are filled in.
import type { Way, Wish } from './rules';
import type { Lang } from './stage';

export type Line = [en: string, ja: string, zh: string];
const l = (en: string, ja: string, zh: string): Line => [en, ja, zh];
export const say = (t: Line, lang: Lang, n: string | number = '', m: string | number = ''): string => t[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2].replace(/\{n\}/g, String(n)).replace(/\{m\}/g, String(m));

export const WORDS = {
  title: l('THE OPEN\nSHUFFLE', '手の内あかして\nシャッフル', '当面洗牌'), sub: l('All cards face up. One shuffle.\nMake it what they asked for.', 'ぜんぶ表むき。切るのは一回。\nそれで、ご注文どおり。', '牌全摊开，只洗一次，\n要什么来什么。'),
  play: l('Open the stall', '店をひらく', '出摊'), goOn: l('Go on', 'つづきから', '接着摆'), streets: l('Streets', '通り', '街'), teacher: l('Teacher', '師匠', '师父'), riddles: l('Riddles', '難問', '难题'),
  front: l('Front pile first', '前の山から', '前一叠先落'), back: l('Back pile first', '後ろの山から', '后一叠先落'), shuffle: l('Shuffle', '切る', '洗'), soon: l('Then', '次に来る', '接下来'), next: l('Next wish', '次の注文', '下一句'), left: l('{n} left', 'あと{n}回', '还洗 {n} 次'), guest: l('Guest {n} of {m}', '{m}人中 {n}人目', '客人 {n}/{m}'), need: l('needs {n}', '{n}点ほしい', '要 {n} 分'),
  t1: l('Drag the cut. Put the biggest card in the middle.', '切る場所を動かして、まん中をいちばん大きく', '拖一拖切口，让中间那张最大'), t1b: l('That’s it. Now shuffle.', 'それ！ 切ってみよう', '就是这样，洗吧'), t2: l('Those three went to the back. New wish. You may also let the other pile fall first.', '見せた三枚は後ろへ。どちらの山から落とすかも、えらべる', '看过的三张回到最后。还可以换一叠先落'), t3: l('The two small cards come to the front next. Plan on them.', '小さい二枚が、次の先頭になる。覚えておこう', '右边两张，下一回就排到最前头'), t4: l('Two stars for the big wish, one for the small. The next wish is already there.', '大きい注文は星二つ、小さいのは一つ。次の注文も、もう見えている', '大的一句两颗星，小的一颗。下一句也写在旁边了'), tWay: l('New: {n}. Once for every guest.', '新しい手：{n}。お客ひとりに一回', '新手法：{n}。每位客人用一次'), dots: l('A dot marks a cut that is worth three stars now.', '点のある所で切れば、いま星三つ', '有小点的切口，眼前就能得三颗星'),
  none: l('Nothing they asked for.', 'ご注文とは、ちがった', '一句都没对上'), some: l('+{n}', '+{n}', '+{n}'), happy: l('{n} is happy.', '{n}、ご満足', '{n}满意了'), sad: l('A lamp goes out.', '灯りがひとつ消えた', '灭了一盏灯'),
  markIs: l('The guest leaves you a mark. Which one?', 'お客が印をひとつ置いていった。どれにする？', '客人留下一个记号，挑一个'), markOn: l('Now tap the card it goes on.', '印をつける札をえらぶ', '点一张牌，做上去'), markYes: l('Mark this one', 'この札に印', '做在这张上'), marked: l('That card already has a mark.', 'その札には、もう印がある', '这张已经有记号了'),
  won: l('Street done', '通り、ひとつ', '这条街走完了'), wonIs: l('{n} guests, {m} lamps still lit.', 'お客{n}人、灯りは{m}つ残った', '{n} 位客人，还亮着 {m} 盏灯'), gold: l('All three lamps: a golden sign.', '灯りは三つとも。看板が金になった', '三盏全亮，牌子描金了'), lost: l('Lights out', '店じまい', '灯全灭了'), lostIs: l('Same street, same guests. This time a card already has a mark.', 'おなじ通り、おなじお客。今度は、印のついた札を持っていく', '还是这条街，这几位客人。这回带一张做好记号的牌'), hard: l('Hardest tonight: {n}.', '今夜の難敵：{n}', '今晚最难伺候的：{n}'),
  again: l('Once more', 'もう一度', '再来一次'), onward: l('Next street', '次の通りへ', '下一条街'), home: l('Streets', '通りをえらぶ', '看看别的街'), learn: l('Learn: {n}', '習う：{n}', '跟师父学：{n}'), pause: l('Short break', 'ひと休み', '歇一下'), resume: l('Go on', 'つづける', '接着摆'), restart: l('Street from the start', 'この通りを、はじめから', '从街口重来'), leave: l('Pack up', '店をたたむ', '收摊'),
  begin: l('Light the lamps', '灯りをつける', '点灯开张'), tonight: l('Tonight’s guests', '今夜のお客', '今晚的客人'),
  price: l('{n} coins', '{n}枚', '{n} 枚'), have: l('Learnt', '習った', '学会了'), use: l('Lay it out', '敷く', '铺上'), used: l('On the table', '敷いている', '铺着'), few: l('Not enough coins yet.', '銭が、まだ足りない', '铜钱还不够'), notYet: l('First finish street {n}.', '先に、{n}つめの通りを', '先走完第 {n} 条街'), teacherIs: l('“Never look at the three. Look at the fourth.”', '「三枚を見るな。四枚目を見ろ」', '“别看那三张，看第四张。”'), cloths: l('Tablecloths', '敷き布', '桌布'),
  riddlesIs: l('Shuffle the row until the front looks like this. Nothing goes to the back here.', '先頭がこの並びになるように切る。見せた札は、後ろへ行かない', '洗到最前头正好是这几张。这里看过的牌不搬到后面'), want: l('Wanted', 'お題', '要这样'), times: l('{n} shuffles', 'あと{n}回', '还洗 {n} 次'), solved: l('Exactly.', 'ぴたり', '一张不差'), unsolved: l('Not yet. Look again.', 'まだちがう。もう一度', '还不对，再看看'), nextR: l('Next riddle', '次の難問', '下一道'), undo: l('Start over', 'やりなおす', '重新摆'),
  end: l('NOTHING\nUP THE SLEEVE', '袖には\nなにもなし', '袖子里\n什么也没有'), after: l('Twelve riddles are waiting at the teacher’s stall.', '師匠の店に、難問が十二。', '师父那儿还有十二道难题等着你。'), sign: l('“No hiding here”: the rival’s own sign. Yours now.', '「隠しごと、なし」。向かいの同業者の看板を、もらった。', '“不用藏”：同行把他的招牌送给你了。'),
};
export type Word = keyof typeof WORDS;

export const wishText = (w: Wish): Line => {
  const v = w.replace(/\D/g, ''); if (w.startsWith('sum>')) return l(`${v} or more`, `合わせて${v}以上`, `加起来至少 ${v}`); if (w.startsWith('sum<')) return l(`${v} or less`, `合わせて${v}以下`, `加起来最多 ${v}`); if (w.startsWith('sum')) return l(`Exactly ${v}`, `ちょうど${v}`, `加起来正好 ${v}`);
  const s = (['lantern', 'wave', 'leaf', 'moon'] as const)[+w.slice(-1)], j = ['灯', '波', '葉', '月'][+w.slice(-1)], z = ['灯笼', '水波', '叶子', '月亮'][+w.slice(-1)];
  if (w.startsWith('head')) return l(`A ${s} first`, `先頭は${j}`, `头一张是${z}`); if (w.startsWith('tail')) return l(`A ${s} last`, `おしまいは${j}`, `末一张是${z}`); if (w.startsWith('two')) return l(`Two ${s === 'leaf' ? 'leaves' : s + 's'}`, `${j}を二枚`, `至少两张${z}`);
  return ({ peak: l('Biggest in the middle', 'まん中が最大', '中间那张最大'), dip: l('Smallest in the middle', 'まん中が最小', '中间那张最小'), up: l('Going up', 'だんだん大きく', '从小到大'), down: l('Going down', 'だんだん小さく', '从大到小'), run: l('Three in a run', '数がとなりどうし', '三个数挨着'), pair: l('Two the same number', 'おなじ数が二枚', '有两张一样大'), three: l('Three kinds', '絵柄は三種類', '三种花样'), flush: l('All one kind', '絵柄をそろえて', '三张同花') } as Record<string, Line>)[w];
};
export const WAY_WORDS: Record<Way, { name: Line; text: Line }> = {
  riffle: { name: l('Riffle', '一枚ずつ', '交错'), text: l('One from each pile in turn.', '二つの山から、一枚ずつ交互に。', '两叠牌一张隔一张。') }, cut: { name: l('Cut only', '切るだけ', '只切'), text: l('The whole front pile goes behind the rest.', '前の山を、まるごと後ろへ。', '前一叠整个搬到后面，不交错。') },
  pair: { name: l('By twos', '二枚ずつ', '两张一落'), text: l('Two from each pile in turn.', '二つの山から、二枚ずつ交互に。', '两叠牌两张两张地落。') }, tuck: { name: l('Tuck one', '一枚まわす', '藏一张'), text: l('The first card goes to the very back, then you riffle.', '先頭の一枚を最後へまわしてから、一枚ずつ。', '先把最前一张放到最后，再交错。') },
};
export const MARK_WORDS: Record<string, { name: Line; text: Line }> = {
  glow: { name: l('Shine', '光', '亮'), text: l('First or second when the big wish comes true: one star more.', '大きい注文のとき、一枚目か二枚目にいれば、星もう一つ。', '大的那句做到时，它在第一、第二张，多一颗星。') }, any: { name: l('Any', '万', '万'), text: l('Counts as any kind, and as one more if you like.', 'どの絵柄にもなる。数も、ひとつ上にできる。', '花样随便算，点数也可以多算一。') }, end: { name: l('Anchor', '底', '底'), text: l('Third when the big wish comes true: two stars more.', '大きい注文のとき、三枚目にいれば、星もう二つ。', '大的那句做到时，它在第三张，多两颗星。') },
};
export const STREET_NAMES: Line[] = [l('Bridge End', '橋のたもと', '桥头'), l('Noodle Lane', 'めん屋横丁', '面馆巷'), l('Under the Washing', '物干しの下', '晾衣绳下'), l('Clock Tower Foot', '時計台のふもと', '钟楼脚'), l('Second-hand Street', '古道具通り', '旧货街'), l('Before the Stage', '芝居小屋の前', '戏台前'), l('Pigeon Slope', '鳩の坂', '鸽子坡'), l('Lantern Eve', '灯まつり 前の晩', '灯会头一夜'), l('Lantern Night', '灯まつり 二日め', '灯会第二夜'), l('Across the Street', '向かいの同業者', '对街的同行')];
export interface Voice { name: Line; hello: Line; glad: Line; sad: Line }
const v = (name: Line, hello: Line, glad: Line, sad: Line): Voice => ({ name: name, hello: hello, glad: glad, sad: sad });
export const VOICES: Voice[] = [
  v(l('Candy girl', 'あめ売りの子', '卖糖的小孩'), l('The big one in the middle! Like a sandwich!', 'いちばん大きいの、まん中！ サンドイッチみたいに！', '大的在中间！像夹心饼！'), l('I saw how you did it. I still don’t get it.', '見てたのに、わかんない！', '我全看见了，还是不懂。'), l('Aw. I liked my idea.', 'ちぇ。いい考えだったのに。', '唉，我那主意多好啊。')),
  v(l('Umbrella lady', '傘の人', '撑伞的姑娘'), l('It isn’t raining. I just like the pink.', '雨じゃないの。このピンクが好きなだけ。', '没下雨，我就是喜欢这粉色。'), l('Lovely. Keep the umbrella, I have six.', 'すてき。傘、あげる。六本あるから。', '真好看。伞送你，我有六把。'), l('Never mind. It’s a nice evening anyway.', 'いいの。いい夜だから。', '没事，今晚反正挺舒服。')),
  v(l('Noodle cook', 'めん屋の主人', '开面馆的'), l('Two of a kind, like a double helping.', 'おなじのを二枚。大盛りみたいにな。', '来两张一样的，双份才香。'), l('Come by later. Bowl’s on me.', 'あとで寄れ。一杯おごる。', '回头来店里，这碗我请。'), l('Hm. Needs salt.', 'ふむ。塩が足りん。', '嗯，差点盐。')),
  v(l('Bookkeeper', '帰り道の会計係', '下班的会计'), l('Not about right. Right.', 'だいたい、じゃなくて。ぴったりで。', '不要差不多，要正好。'), l('It adds up. You have no idea how nice that is.', '合った……。これがどんなにうれしいか。', '对上了。您不知道这多舒服。'), l('Off by one. Story of my day.', '一つちがい。今日はずっと、これです。', '又差一个，今天一天都这样。')),
  v(l('Stair twins', '階段の双子', '爬楼梯的双胞胎'), l('Up! No, down! No, up!', 'のぼる！ おりる！ やっぱりのぼる！', '往上！往下！还是往上！'), l('Again! Again! We’ll carry your table!', 'もう一回！ 机、運んであげる！', '再来再来！我们帮你抬桌子！'), l('We tripped.', 'つまずいた。', '绊了一跤。')),
  v(l('Florist', '花屋', '花匠'), l('One kind looks better in twos.', '花は、おなじのが二本あると、いいんです。', '同样的花，插两枝才好看。'), l('That’s a bouquet, that is.', 'もう、花束ですね。', '这就是一束花嘛。'), l('A little bare on the left.', '左が、少しさみしい。', '左边有点空。')),
  v(l('Stage manager', '一座の座長', '戏班班主'), l('Build it up. Small, bigger, curtain!', '小さく、大きく、そして幕！', '由小到大，然后，落幕！'), l('Bravo! Free seats, front row!', 'お見事！ いちばん前の席を、どうぞ！', '好！头排的座，白送！'), l('We’ll cut that scene.', 'その場面は、カットだな。', '这场戏，删了。')),
  v(l('Clock mender', '時計なおしのじいさん', '修钟的哑叔'), l('(He holds up his fingers. Eleven of them, somehow.)', '（指で十一と示す。どうやって？）', '（他伸手比了个十一，也不知怎么比的）'), l('(He winds up his thumb.)', '（親指を、きりきり巻いてみせる）', '（他把大拇指上了上弦）'), l('(He taps his watch. Twice.)', '（時計を、二回たたく）', '（他敲了敲表，两下）')),
  v(l('Rag-and-bone man', '古道具屋', '收旧货的'), l('Small stuff. The small stuff sells.', '小さいのがいい。小さいのが売れる。', '要小的，小东西好卖。'), l('I’ll take the lot!', 'ぜんぶ、もらった！', '这一堆我全要了！'), l('Seen better in the river.', '川で拾ったほうが、ましだ。', '河里捞的都比这强。')),
  v(l('Fortune-teller’s pupil', '占い師の弟子', '算命先生的徒弟'), l('Neighbours in a row. The stars insist.', '数がならぶ、と星が言うので。', '三个数要挨着，星星说的。'), l('It was foretold! Well. Now it is.', '占いどおり！ ……いま占いました。', '早算到了！……刚算到的。'), l('I may have held the chart upside down.', '星図、さかさまだったかも。', '我可能把星图拿倒了。')),
  v(l('Pigeon keeper', '鳩を飼う人', '养鸽子的'), l('Birds of a feather, please.', 'おなじ羽の鳥を、そろえて。', '同一种羽毛的，凑一窝。'), l('He cooed! He never coos!', '鳴いた！ めったに鳴かないのに！', '它叫了！它从来不叫的！'), l('He looked away.', 'そっぽを向いた。', '它把头扭过去了。')),
  v(l('The rival', '向かいの同業者', '对街的同行'), l('I hide mine up my sleeve. You’re showing off.', 'こっちは袖に隠してるんだ。あてつけか。', '我藏袖子里，你倒好，全摊开。'), l('Do that again. Slower. I’m asking as a professional.', 'もう一回。ゆっくり。仕事の参考に。', '再来一次，慢点。我是内行，学学。'), l('Ha. So you do sweat.', 'はは。汗、かくんだな。', '哈，你也会冒汗嘛。')),
];
export const ENDING: [who: number, line: Line][] = [[11, l('Fine. I’ll take the sign down.', 'わかったよ、看板は下ろす。', '行，招牌我摘了。')], [12, l('Your hands got quiet. Good.', '手が静かになったな。よし。', '手静下来了，好。')], [12, l('Sit. The noodles are getting cold.', 'すわれ。めんが、のびる。', '坐下，面要坨了。')]];
export const CLOTH_NAMES: Line[] = [l('Plum squares', '梅の市松', '梅子格'), l('Pond', '池のさざ波', '池水'), l('Blue crosses', '藍の十字', '蓝十字'), l('Roof tiles', '瓦', '瓦片'), l('Late sky', '夜ふけ', '夜深')];
