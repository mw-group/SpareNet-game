// Every text of the game, in Chinese, Japanese and English, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'zh' | 'ja' | 'en';
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l === 'zh' || l === 'ja' ? l : 'en'; };
/** `finger|keys|gamepad`: the part for the device in hand. */
export const pick = (ctx: Ctx, s: string): string => { const p = s.split('|'); return p.length < 3 ? s : ctx.input.device === 'pad' ? p[2] : ctx.input.device === 'keys' ? p[1] : p[0]; };
export interface Words {
  title: string; line: string; start: string; go: string; list: string; shop: string; notes: string; fresh: string; help: string; close: string; pause: string; resume: string; again: string; out: string; next: string; picnics: [string, string][];
  cut: string; road: string; pen: string; dry: string; mint: string; mintBack: string; bridge: string; lamp: string; slow: string; noDrops: string; full: string; rain: string; wind: string; move: string; queen: string; rush: string; last: string; few: string; leaf: string;
  won: string[]; lost: string; left(n: number): string; took(n: number): string; fed(n: number): string; bell: string; caps(n: number): string; mapReal: string; mapMine: string; here: string; hereCut: string; trick: string;
  goods: [string, string][]; maxed: string; lack(n: number): string; have: string; locked: string;
  tricks: [string, string][]; notesLine: string; freshLine: string; freshGo: string; freshNew: string; lasted(t: string): string; best(t: string): string; record: string; type: string;
  boy: string[]; boyLost: string; granny: string[]; ant: string[]; helpLines: string[];
}
const L = (s: string): [string, string][] => s.trim().split('\n').map((l) => l.split('|').map((q) => q.trim()) as [string, string]);
export const TEXT: Record<Lang, Words> = {
  zh: {
    title: '别让蚂蚁记住路', line: '蛋糕只有一块，路可以有很多条，画一条给它们走。', start: '铺布', go: '接着守', list: '野餐本', shop: '野餐篮', notes: '姥姥的本子', fresh: '每张新布', help: '怎么玩', close: '知道了', pause: '歇一会儿', resume: '接着守', again: '再铺一次', out: '回野餐本', next: '下一次野餐',
    picnics: L(`格子布|蚂蚁扛着面包屑回家，会留下气味，后面的跟着走。用湿布擦断它。
      树荫|多了一瓶糖水。画一条线到果核碗，蚂蚁会当成真路。
      石子路|红的走得快，只走全场最浓的路。石头上留不住气味。
      两棵橡树|树根把路逼成三道门。薄荷叶铺在门口，谁也不走。
      两个洞|左边右边各有一个洞，两条路会自己接到一起。
      西瓜|大肚蚁一次搬三块，走得慢。西瓜汁自己就是一条路。
      小溪边|两座落叶桥，只有一座是搭着的。点一下就换一边。
      旧木板|木板下面看不见。戴围巾的记性好，路没了还照着走。
      起风了|风把气味慢慢吹歪。旗子指着风去的方向。
      飞的来了|有翅膀的会落在气味最浓的地方，在碗边点一个浓的骗它。
      洒水器|每四十秒洒半边，真路假路都冲掉。
      生日|三块小蛋糕，分开放着。保住一块也算守住。
      黄昏|天暗了，只看得见灯笼照到的气味。灯笼能拖着走。
      石板缝|过两分钟，蚂蚁会搬家，洞口换到右上角。
      最后一次野餐|蚁后要出门。她走过的地方，全队都信。她爱走你画的线。`),
    cut: '拖过去，擦断它', road: '它们又踩出一条路了', pen: '画到果核碗', dry: '布干了，点一下水杯', mint: '薄荷：点一块地方，谁也不肯走', mintBack: '薄荷叶还没长回来', bridge: '点落叶桥，换一边搭', lamp: '拖着灯笼，照亮要看的地方', slow: '忙不过来就点蜗牛，慢一会儿', noDrops: '糖水不够，等它慢慢回来', full: '这碗满了，歇二十秒', rain: '洒水了', wind: '风换方向了', move: '蚂蚁搬家了，看右上角', queen: '蚁后出门了', rush: '最后一分钟，全洞出动', last: '再守二十秒', few: '只剩十块了', leaf: '落叶的地方，上次最该接一下',
    won: ['还有蛋糕，开饭', '守住了，切蛋糕', '蚂蚁也吃得很饱'], lost: '只剩盘子了', left: (n) => `剩 ${n} 块`, took: (n) => `搬走 ${n} 块`, fed: (n) => `骗到碗里 ${n} 只次`, bell: '没用湿布的铃铛', caps: (n) => `瓶盖 ${n} 枚`, mapReal: '它们踩出来的', mapMine: '你画的', here: '在这里接一下就好了', hereCut: '在这里擦断就好了', trick: '本子上多了一页',
    goods: L(`大布|擦得更宽
      大杯|一杯水擦得更久
      糖水|多十二滴，回得也快
      薄荷|多铺一片
      果核碗|每碗多喂五只`), maxed: '买齐了', lack: (n) => `还差 ${n} 枚`, have: '瓶盖', locked: '守住十五次野餐以后就有',
    tricks: L(`碰碰头|第一次把路擦断
      排队吃果核|十秒里有五只走进碗
      一碗见底|一只碗喂满
      兜圈子|让一只蚂蚁在你画的线上走半分钟
      迎面走来|两队从两边走进同一只碗
      快也没用|骗到一只红的急脚蚁
      大肚能容|骗到一只大肚蚁
      降落点|长翅膀的落在你点的地方
      记性再好|骗到一只戴围巾的
      蚁后散步|让蚁后自己走进碗边的草丛
      干布|一次湿布也没用，守住了
      几乎整块|剩五十五块以上`), notesLine: '骗法十二种，做到就画一页。', freshLine: '场地每次重排，蚂蚁一波比一波多，直到蛋糕没了。同一个词，就是同一张布。', freshGo: '铺这张', freshNew: '换一张', lasted: (t) => `守了 ${t}`, best: (t) => `最久 ${t}`, record: '这是守得最久的一次', type: '点字母改成朋友给你的词',
    boy: ['别慌，它们认得的是味道，不是我。', '左边那队，跟我来。对，就是你们。', '上当了，上当了，都别笑。'], boyLost: '盘子不算蛋糕！', granny: ['吵什么，我睡着呢。', '糖水别滴我鞋上。', '留一块给它们吧，走这么远。'], ant: ['这回一定是这条。', '大家跟紧。我也不知道去哪。', '果核也很好。'],
    helpLines: ['空手的蚂蚁跟着气味走，扛着面包屑的一边回家一边留下气味。走的越多，路越浓。', '湿布擦掉气味，湿的地方几秒里留不下新的。布干了就点水杯。', '糖水笔画假路，画到果核碗。吃饱的蚂蚁回洞歇四十秒。', '薄荷铺在地上，二十秒里谁也不走。蜗牛让时间慢下来。', '时间到了，蛋糕还剩一块就算守住。'],
  },
  ja: {
    title: 'アリの道を消せ', line: '消すだけじゃ足りない。うその道で、ぞろぞろ連れていこう。', start: 'シートを広げる', go: 'つづきを守る', list: 'ピクニック帳', shop: 'バスケット', notes: 'ばあちゃんの手帳', fresh: 'あたらしいシート', help: 'あそびかた', close: 'わかった', pause: 'ひとやすみ', resume: 'つづける', again: 'もう一度広げる', out: '帳面へもどる', next: 'つぎのピクニック',
    picnics: L(`格子のシート|くずを運ぶアリは匂いを残し、あとのアリがたどる。ぬれ布巾で道を切ろう。
      木かげ|砂糖水が加わった。たねの器まで線を引けば、本物の道だと思いこむ。
      小石の道|赤いアリは速く、いちばん濃い道だけを通る。石の上に匂いは残らない。
      二本のカシ|根っこのせいで門は三つ。門にミントを置けば、だれも通らない。
      ふたつの巣|左にも右にも巣がある。二本の道は勝手につながる。
      スイカ|大きなおなかのアリは一度に三つ運ぶ。スイカの汁もひとつの道になる。
      小川のそば|葉っぱの橋はふたつ、かかっているのは片方だけ。タップで入れかえ。
      古い板|板の下は見えない。えりまきのアリは、道が消えてもおぼえている。
      風の日|風が匂いを少しずつ流す。旗のなびくほうへ流れる。
      羽のあるやつ|羽アリはいちばん濃い所におりる。器のそばに濃い点を打とう。
      スプリンクラー|四十秒ごとに半分をぬらす。本物の道も、うその道も流れる。
      誕生日|小さなケーキが三つ。ひとつ残れば守りきり。
      夕暮れ|暗くて、ちょうちんの光の中しか匂いが見えない。ちょうちんは動かせる。
      石畳のすきま|二分たつと、アリが引っこす。巣は右上へ。
      さいごのピクニック|女王が出てくる。通ったあとを全員が信じる。あなたの線が好き。`),
    cut: 'なぞって道を切ろう', road: 'また道ができてきた', pen: 'たねの器まで線を引こう', dry: '布巾がかわいた。コップをタップ', mint: 'ミントを置いた所は、だれも通らない', mintBack: 'ミントはまだ生えそろわない', bridge: '葉っぱの橋をタップして入れかえ', lamp: 'ちょうちんを引っぱって照らそう', slow: '手がたりない時は、かたつむり', noDrops: '砂糖水がたりない。少し待とう', full: 'この器は満員。二十秒おやすみ', rain: '水がまかれた', wind: '風向きが変わった', move: 'アリが引っこした。右上を見て', queen: '女王が出てきた', rush: 'さいごの一分。巣じゅうが出る', last: 'あと二十秒', few: 'あと十こしかない', leaf: '落ち葉の所が、前回の分かれ目',
    won: ['ケーキが残った。いただきます', '守りきった。切り分けよう', 'アリもおなかいっぱい'], lost: 'お皿だけになった', left: (n) => `残り ${n}こ`, took: (n) => `運ばれた ${n}こ`, fed: (n) => `器にさそった ${n}ぴき`, bell: '布巾なしの鈴', caps: (n) => `王冠 ${n}こ`, mapReal: 'アリがつけた道', mapMine: 'あなたの線', here: 'ここをつなげばよかった', hereCut: 'ここを切ればよかった', trick: '手帳に一ページふえた',
    goods: L(`大きい布巾|ふく幅が広がる
      大きいコップ|一杯で長くふける
      砂糖水|十二滴ふえ、もどるのも速い
      ミント|一枚多く置ける
      たねの器|ひとつに五ひき多く入る`), maxed: 'そろった', lack: (n) => `あと${n}こ`, have: '王冠', locked: '十五回守りきると開く',
    tricks: L(`おでこをこつん|はじめて道を切った
      たねの行列|十秒で五ひきが器へ
      底が見えた|器ひとつを満員にした
      ぐるぐる|あなたの線の上を半分間歩かせた
      ごあいさつ|両側からひとつの器へ二列
      急いでも同じ|赤いアリをだました
      おなかは正直|大きなアリをだました
      着地点|羽アリがあなたの点におりた
      おぼえていても|えりまきのアリをだました
      女王のさんぽ|女王が自分から草むらへ
      かわいた布巾|一度もふかずに守りきった
      ほとんどまるごと|五十五こ以上残した`), notesLine: 'だまし方は十二とおり。できたら一ページ。', freshLine: 'シートは毎回ならべかえ。アリは波のたびにふえ、ケーキがなくなるまで続く。同じことばなら同じシート。', freshGo: 'これを広げる', freshNew: 'べつの一枚', lasted: (t) => `${t} 守った`, best: (t) => `最長 ${t}`, record: 'いちばん長く守れた', type: '文字をタップして、友だちのことばに',
    boy: ['あわてるな。あいつらが知ってるのは匂いだけだ。', '左の列、ついてこい。そう、お前たちだ。', 'かかった、かかった。笑うなよ。'], boyLost: 'お皿はケーキに入らない！', granny: ['なんだい、寝てるんだよ。', '靴に砂糖水をこぼさないでおくれ。', 'ひとつやりな。遠くから来たんだから。'], ant: ['今度こそ、この道だ。', '離れるな。行き先は私も知らん。', 'たねも、悪くない。'],
    helpLines: ['手ぶらのアリは匂いをたどり、くずを持ったアリは匂いを残しながら帰る。通るほど道は濃くなる。', 'ぬれ布巾で匂いが消え、ぬれた所には数秒つかない。かわいたらコップをタップ。', '砂糖水でうその道を引き、たねの器へ。食べたアリは四十秒おやすみ。', 'ミントを置くと二十秒だれも通らない。かたつむりで時間がゆっくりに。', '時間までケーキがひとつでも残れば守りきり。'],
  },
  en: {
    title: 'Crumb Line', line: 'They trust the trail more than their eyes. So draw them a better one.', start: 'Spread the blanket', go: 'Back to guarding', list: 'Picnic book', shop: 'The basket', notes: "Granny's notes", fresh: 'A new blanket', help: 'How to play', close: 'Got it', pause: 'A little rest', resume: 'Carry on', again: 'Lay it out again', out: 'Picnic book', next: 'Next picnic',
    picnics: L(`Checked blanket|An ant with a crumb leaves a smell all the way home, and the others follow it. Cut the trail with the wet cloth.
      In the shade|Now you have syrup. Draw a line to the bowl of pips and they take it for the real road.
      Pebbles|The red ones are quick and only walk the strongest trail. Stones hold no smell.
      Two oaks|Roots leave three gates. Put mint in a gate and nobody walks there.
      Two holes|One nest on each side. Two trails join up by themselves.
      Watermelon|Big bellies carry three crumbs and walk slowly. The juice is a trail of its own.
      By the stream|Two leaf bridges, only one is down. Tap to swap them.
      Old boards|You can't see under the boards. The ones with scarves remember a trail that is gone.
      A windy day|Wind pushes the smell sideways. The flag shows where to.
      Wings|The winged ones land where it smells strongest. Make that spot next to a bowl.
      Sprinkler|Every forty seconds half the blanket is washed, true trails and false ones.
      Birthday|Three small cakes, far apart. One left is enough.
      Dusk|You only see the smell inside the lantern light. Lanterns can be dragged.
      Paving cracks|After two minutes the ants move house, to the top right corner.
      The last picnic|The queen comes out. Everyone believes where she walks. She likes your lines.`),
    cut: 'Drag across it to cut the trail', road: 'They have made a road again', pen: 'Draw a line to the bowl of pips', dry: 'The cloth is dry. Tap the glass', mint: 'Tap a spot for mint. Nobody walks on it', mintBack: 'The mint has not grown back yet', bridge: 'Tap a leaf bridge to swap them', lamp: 'Drag a lantern to where you want to see', slow: 'Too much at once? Tap the snail', noDrops: 'Not enough syrup. It comes back slowly', full: 'That bowl is full for twenty seconds', rain: 'The sprinkler is on', wind: 'The wind has turned', move: 'The ants moved house. Look top right', queen: 'The queen is out', rush: 'Last minute. Everybody comes', last: 'Twenty more seconds', few: 'Only ten crumbs left', leaf: 'The leaf marks where it went wrong last time',
    won: ['Cake left. Time to eat', 'You kept it. Slice it up', 'Even the ants are full'], lost: 'Nothing left but the plate', left: (n) => `${n} crumbs left`, took: (n) => `${n} carried off`, fed: (n) => `${n} led to a bowl`, bell: 'The bell for no cloth', caps: (n) => `${n} bottle caps`, mapReal: 'Their trails', mapMine: 'Your lines', here: 'One short line here would have done it', hereCut: 'One wipe here would have done it', trick: 'A new page in the notes',
    goods: L(`Bigger cloth|Wipes a wider strip
      Bigger glass|Wipes longer on one dip
      More syrup|Twelve more drops, back sooner
      More mint|One more patch
      Deeper bowls|Each feeds five more`), maxed: 'All there', lack: (n) => `${n} more needed`, have: 'Caps', locked: 'Opens after all fifteen picnics',
    tricks: L(`Bumped heads|Cut a trail for the first time
      Queueing for pips|Five into a bowl within ten seconds
      Bottom of the bowl|Fill one bowl
      Round and round|Keep one ant on your lines for half a minute
      How do you do|Two lines into one bowl from both sides
      Speed won't help|Fool a quick red one
      Room for more|Fool a big belly
      Landing spot|A winged one lands on your dot
      Good memory, too|Fool one with a scarf
      The queen's walk|The queen walks into the grass by herself
      Dry cloth|Win without wiping once
      Nearly whole|Keep fifty-five or more`), notesLine: 'Twelve ways to fool an ant. Each one gets a page.', freshLine: 'A new layout every time and more ants with every wave, until the cake is gone. The same word is always the same blanket.', freshGo: 'Spread this one', freshNew: 'Another one', lasted: (t) => `Guarded for ${t}`, best: (t) => `Longest ${t}`, record: 'The longest so far', type: "Tap letters to enter a friend's word",
    boy: ['Steady. They know the smell, not us.', 'You on the left, follow me. Yes, you.', 'They fell for it. Nobody laugh.'], boyLost: 'A plate is not cake!', granny: ["What's all that? I'm asleep.", 'Mind my shoes with that syrup.', 'Leave them one. They walked a long way.'], ant: ["This time it's definitely this one.", "Stay close. I don't know where either.", 'Pips are good too.'],
    helpLines: ['Ants with empty hands follow the smell. Ants with a crumb leave it on the way home. The more walk, the stronger it gets.', 'The wet cloth takes the smell off, and wet ground holds none for a few seconds. Dry cloth? Tap the glass.', 'Draw false trails with syrup, up to a bowl of pips. A fed ant rests for forty seconds.', 'Nobody walks on mint for twenty seconds. The snail slows everything down.', 'If one crumb of cake is left when time is up, you kept it.'],
  },
};
