// Lie of the Land: every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { House, Stamp, Tool, Who } from './land';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((t, v, i) => t.replace('#' + (i + 1), String(v)), l[lang]);

/** The title, one row of blocks a line. */
export const TITLE: Record<Lang, string[]> = { en: ['LIE OF', 'THE LAND'], ja: ['山と水の', 'ならべかた'], zh: ['一寸高低'] };
export const T = {
  under: w('Lay the hills. The rain will draw the river.', '山をならべたら、川は雨がかいてくれる。', '你只管铺高低，河让雨去画。'),
  start: w('Lay the first tile', '一枚目をおく', '铺第一块'),
  goOn: w('To the village', '村へ', '去村里'),
  today: w('Today\'s clay', 'きょうの土', '今天的土'), free: w('Just laying', '気ままにならべる', '随便铺'), book: w('Notebook', '手帳', '本子'), help: w('How it works', 'あそびかた', '怎么玩'),
  shop: w('Shed', '納屋', '工棚'), village: w('Village', '村', '村子'),
  wants: w('Wants #1', 'ほしいのは #1', '要 #1 分'), left: w('#1 left', 'のこり #1', '还有 #1 块'), next: w('next', 'つぎ', '接着来'),
  step: w('Neighbours may differ by one step only', 'となりとの差は、一段まで', '挨着的地最多差一寸'),
  steep: w('One step at most', '差は一段まで', '差一寸才站得住'),
  hold: w('Hold an empty spot to see what fits', '空きマスを長おしで、置ける高さがわかる', '按住空格，看这里能放几寸'),
  range: w('Fits #1 to #2', '#1から#2まで', '能放 #1 到 #2 寸'), exact: w('Only #1 fits', '#1だけ', '只能放 #1 寸'), never: w('Nothing fits here any more', 'ここにはもう置けない', '这里再也填不上了'),
  drag: w('Drag it to the bright spot', '光るところへ、ひっぱって', '拖到亮着的地方'),
  stuck: w('None of these fits. Tap one to throw it away', 'どれも置けない。ひとつ捨てよう', '都放不下了，点一块丢掉'),
  shovel: w('Cut one step off, or build one up', '一段けずるか、一段もるか', '削掉一寸，或者垫高一寸'), noShovel: w('The shovel has done its two jobs', 'スコップは二回まで', '铁锹这局用完两次了'),
  rain: w('Let it rain', '雨よ、ふれ', '下雨吧'), early: w('Everything is laid', 'ぜんぶ置けた', '都铺满了'),
  river: w('River', '川', '河'), lake: w('Lake', '池', '湖'), spring: w('Springs', '泉', '泉'), hole: w('Gaps', '空き', '空格'), both: w('River and lake', '川と池', '有河又有湖'), houses: w('Houses', '家', '房子'),
  build: w('Now the water is there. Where do they go?', '水が見えたら、どこに建てる？', '水流好了，房子盖在哪里？'), built: w('That is the village', 'これでよし', '就盖这里'), tap: w('Tap a spot. The numbers are its points', '数字が点。すきなところへ', '点一个地方，数字是得几分'),
  won: w('The water likes it here', '水も気に入ったみたい', '水也喜欢这地方'), dry: w('A bit dry this time. Half pay', 'すこし水がたりない。手間賃は半分', '这回水少了点，工钱一半'),
  of: w('#1 of #2', '#1 / #2', '#1 / #2'), pay: w('Pay +#1', '手間賃 +#1', '工钱 +#1'), less: w('Next time #1 will do', 'つぎは #1 でいいって', '下回 #1 分就行'),
  again: w('Another plot', 'もう一区画', '再铺一块'), onward: w('Next order', 'つぎの注文', '下一份'), back: w('Back', 'もどる', '返回'), close: w('Close', 'とじる', '合上'),
  look: w('Look at one step', '一手だけ見る', '看一步'), lookHow: w('Here you could still have laid a #1', 'ここに #1 を置けたときがあった', '这里本来放得下一块 #1 寸'),
  flower: w('Ten more than asked: a flower', '十点おおいと、花まる', '比要求多十分，画一朵花'),
  buy: w('Take it home  #1', 'もらう  #1', '买下  #1'), have: w('Yours', 'もっている', '已经有了'), poor: w('#1 more', 'あと #1', '还差 #1'), coins: w('Pay so far', 'たまった手間賃', '攒下的工钱'),
  stamps: w('Stamps #1 of 24', 'はんこ 24のうち #1', '24 个章，盖了 #1 个'), lands: w('Your lands', 'つくった土地', '铺过的地'), stamped: w('New stamp: #1', 'あたらしいはんこ「#1」', '盖了新章：#1'), none: w('Not yet', 'まだ', '还没有'),
  best: w('Best #1', 'いちばん #1', '最好 #1 分'), day: w('The same clay for everyone, on every day', 'だれにも、おなじ土がおなじ順に', '所有人都是同一副土、同一个次序'), dayHow: w('No tools, but all five houses', '道具はなし、家は五つとも', '不带工具，五座房子都有'),
  freeHow: w('Any height, no points. Tap a piece on the land to take it back', '高さは自由、点はなし。置いた土は、さわると取れる', '高度随便选，不算分。点地上的土可以拿回来'), wipe: w('Clear', 'かたづける', '清空'),
  paused: w('Hands off the clay', 'ひと休み', '先歇歇手'), resume: w('Carry on', 'つづける', '接着铺'), leave: w('Leave this plot', 'この区画をやめる', '不铺这块了'), title: w('Title', 'はじめの画面', '回到开头'),
  over: w('Every order is done', '注文はぜんぶ、おしまい', '二十份都做完了'), overHow: w('The village stays. There is new clay every day.', '村はこのまま。土は毎日あたらしい。', '村子一直在，土每天都是新的。'),
  h1: w('Neighbouring tiles may differ by one step. Watch the grooves on their sides.', 'となりあう土の差は、一段まで。横のみぞの数が、高さ。', '挨着的两块最多差一寸。侧面有几道沟，就是几寸。'),
  h2: w('After the last tile it rains. Water always runs to the lowest neighbour. The longest river gives 3 a tile.', 'ぜんぶ置くと雨。水はいちばん低いとなりへ流れる。いちばん長い川は、一マス3点。', '铺完就下雨，水往最低的邻居流。最长的河，每格 3 分。'),
  h3: w('Low ground with higher ground all round becomes a lake, 4 a tile. A peak of 4 or 5 is a spring, 3.', 'まわりがぜんぶ高いくぼ地は池、一マス4点。まわりより高い4と5は泉、3点。', '四面都更高的洼地变成湖，每格 4 分。比四周都高的 4、5 寸是泉，3 分。'),
  h4: w('Every gap costs 2. Houses are built after the rain, when you can see the water.', '空きマスは2点へる。家は雨のあと、水を見てから建てる。', '每个空格扣 2 分。房子等雨停了，看着水再盖。'),
  touch: w('Drag a tile, or tap a tile and then a spot. Hold an empty spot to see what fits.', '土をひっぱる。または土、場所の順にさわる。空きマスは長おし。', '拖土到格子上，或者先点土再点格子。按住空格看能放几寸。'),
  keys: w('Arrows: spot. 1 to 4: tile. Space: lay. Backspace: take back. X: throw away. Q: shovel. Esc: pause.', '矢印で場所、1〜4で土、スペースで置く、Backspaceで戻す、Xで捨てる、Qでスコップ、Escで休む。', '方向键选格子，1 到 4 选土，空格放下，退格收回，X 丢掉，Q 用铁锹，Esc 暂停。'),
  pad: w('Stick: spot. Shoulders: tile. A: lay. B: take back. X: throw away. Y: shovel. Start: pause.', 'スティックで場所、LRで土、Aで置く、Bで戻す、Xで捨てる、Yでスコップ、Startで休む。', '摇杆选格子，肩键换土，A 放下，B 收回，X 丢掉，Y 用铁锹，Start 暂停。'),
};
export const NAME: Record<Who, Line> = {
  tea: w('Tea granny', 'お茶ばあさん', '茶婆'), goose: w('Dong and the goose', 'がちょうの冬坊', '放鹅的阿冬'), fruit: w('Orchard twins', '果樹園のきょうだい', '果农兄妹'), fisher: w('Old Feng', '釣りの馮さん', '钓鱼的老冯'), boat: w('The ferrywoman', '船のおかみ', '船娘'),
  miller: w('The miller', '粉ひき', '磨坊主'), quarry: w('Big Shi', '石切りの大石', '采石的大个子'), inn: w('The innkeepers', '宿屋のふうふ', '开客栈的夫妻'), lotus: w('The lotus grower', '蓮をそだてる人', '养莲的人'), map: w('The map maker', '地図の先生', '画地图的先生'),
};
/** What they say before, when it worked, and when it stayed dry. */
export const TALK: Record<Who, [Line, Line, Line]> = {
  tea: [w('A stream by my door, that\'s all.', '戸口に小川がひとつ。それでいいの。', '门口有条小溪就够了。'), w('Listen. That\'s the kettle being filled.', 'ほら、やかんに水が入る音。', '你听，这水声像在灌茶壶。'), w('Too flat, dear. Water gets lost.', '平らすぎると、水がまよっちゃうよ。', '太平了，水要迷路的。')],
  goose: [w('She wants a spring. High ground, please.', 'こいつが泉がいいって。高いとこ、たのむ。', '它想要口泉。山高一点吧。'), w('Look, she\'s in it already!', 'もう、はいってるよ！', '你看，它已经下去了！'), w('She put one foot in and came back.', '片足つけて、もどってきた。', '它伸了一只脚，又回来了。')],
  fruit: [w('Flat ground for trees, and water near.', '木には平らな土地。水も近くにね。', '种树要平地，水别太远。'), w('I counted the apples. He ate two.', 'りんごをかぞえたら、弟が二つ食べてた。', '我数过果子了，他偷吃了两个。'), w('We carried buckets again.', 'きょうも、バケツではこんだ。', '今天又是一桶一桶提的。')],
  fisher: [w('Leave the middle low. Trust me.', 'まん中は低く。だまされたと思って。', '中间留低一点，听我的。'), w('Shh. It\'s filling.', 'しーっ。たまってきた。', '嘘，水满上来了。'), w('No lake, no fish, no lunch.', '池がなけりゃ、昼めしもない。', '没湖就没鱼，没鱼就没午饭。')],
  boat: [w('That rock stays. Go round it.', 'あの岩は動かないよ。よけて流しな。', '那石头搬不动，绕着走。'), w('Deep enough. Hop on.', 'この深さなら行ける。乗んな。', '水够深，上船吧。'), w('I scraped the bottom twice.', '底を二回こすったよ。', '船底刮了两回。')],
  miller: [w('My wheel likes a crowd of water.', '水車は、にぎやかな水がすきでね。', '我那水车，就爱热闹的水。'), w('Flour everywhere. Wonderful.', 'そこらじゅう粉だらけ。最高だ。', '到处都是面粉，太好了。'), w('It turned once, then sat down.', '一回まわって、すわりこんだよ。', '转了一圈，坐下了。')],
  quarry: [w('Two big stones. I like them there.', '大石がふたつ。そこがいいんだ。', '两块大石头，我就喜欢放那儿。'), w('Mountains with good manners.', '行儀のいい山だな。', '这山长得有规矩。'), w('Hm. I\'ve seen wetter stones.', 'うむ。石のほうがぬれてるぞ。', '嗯，石头都比这湿。')],
  inn: [w('The old wall stays. Guests ask about it.', 'あの石垣は残して。お客がよく聞くの。', '那道老墙留着，客人老问起。'), w('Every window has a river now.', 'どの窓からも、川が見える。', '现在每扇窗都看得见河。'), w('A quiet view. Very quiet.', '静かなながめ。静かすぎるね。', '景色很安静，太安静了。')],
  lotus: [w('I pay well for lakes. Low and closed.', '池ならはずむよ。低く、かこって。', '要湖，低低的，围起来，多给分。'), w('Tomorrow there will be leaves.', 'あしたには、葉がでるよ。', '明天就会长叶子了。'), w('Lotus cannot climb, you know.', '蓮は、山にはのぼれないの。', '莲花可不会爬山。')],
  map: [w('A river and a lake, please. I add five.', '川と池と、両方ほしい。五点たすよ。', '要一条河，也要一片湖，多给五分。'), w('Rivers are never straight. Good.', '川はまっすぐじゃない。それがいい。', '河哪有直的，弯得好。'), w('One step. That\'s all it takes.', 'たった一段で、こうも変わるか。', '就差一寸，走的就是另一条路。')],
};
export const GOOD: Record<House | Tool, [Line, Line]> = {
  tray: [w('Wide tray', '広い盆', '宽托盘'), w('Four tiles to choose from instead of three.', 'えらべる土が、三枚から四枚に。', '翻开的土从三块变四块。')],
  orchard: [w('Orchard', '果樹園', '果园'), w('2 for every neighbour of the same height. Best on flat ground.', '同じ高さのとなり、ひとつで2点。平らな土地に。', '每块和它一样高的邻居 2 分，喜欢平地。')],
  shovel: [w('Shovel', 'スコップ', '铁锹'), w('Twice a plot: a tile in your hand one step lower or higher.', '一区画で二回、手もとの土を一段低く、または高く。', '每局两次，把手里的土削掉或垫高一寸。')],
  wheel: [w('Water mill', '水車小屋', '水车'), w('1 for every 3 of water that pass. Best at the mouth.', '流れる水3につき1点。川の終わりに。', '流过的水每 3 份 1 分，喜欢河的下游。')],
  ferry: [w('Ferry', '渡し舟', '渡口'), w('On the river. 2 for every higher bank beside it.', '川の上に。両わきの高い岸、ひとつで2点。', '盖在河上，旁边每块更高的岸 2 分。')],
  inn: [w('Inn', '宿屋', '客栈'), w('2 for every different height next to it.', 'まわりの高さの種類、ひとつで2点。', '四邻有几种高度，每种 2 分。')],
  lookout: [w('Lookout', '見はり台', '瞭望台'), w('1 for every lower tile it sees in four directions.', '四方に見える、自分より低い土地ひとつで1点。', '往四个方向看，每块比它低的地 1 分。')],
};
export const STAMP: Record<Stamp, Line> = {
  river6: w('River of 6', '六マスの川', '六格的河'), river8: w('River of 8', '八マスの川', '八格的河'), river10: w('River of 10', '十マスの川', '十格的河'), river12: w('River of 12', '十二マスの川', '十二格的河'),
  lake: w('A lake', '池ができた', '一片湖'), lakes: w('Two lakes', '池がふたつ', '两片湖'), wide: w('Room for a boat', '舟がうかぶ池', '能划船的湖'), spring: w('A spring', '泉', '一眼泉'), springs: w('Two springs', '泉がふたつ', '两眼泉'), three: w('Three springs', '泉がみっつ', '三眼泉'),
  full: w('No gap at all', '空きマスなし', '一格不空'), two: w('Two rivers', '川がふたつ', '两条河'), middle: w('Through the middle', 'まん中を通る', '从正中穿过'), orchard: w('Round the orchard', '果樹園をめぐる', '绕着果园走'), intoLake: w('River into lake', '池にそそぐ川', '河流进湖里'), oneMouth: w('One way out', '出口はひとつ', '从同一格出去'),
  stairs: w('Water stairs', '水の階段', '一级一级下'), across: w('Side to side', 'はしからはしへ', '从这头到那头'), meet: w('Where two meet', 'ふたつの出会い', '两条碰头'), great: w('The big water', '大きな水', '大水'), straight: w('Straight on', 'まっすぐ', '笔直一段'), snake: w('The snake', 'くねくね', '弯弯绕绕'), terrace: w('Wide meadow', '広い野原', '一大片平地'), village: w('A whole village', '村がそろった', '五座房子都好'),
};
