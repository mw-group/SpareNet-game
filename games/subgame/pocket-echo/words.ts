// Every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { Look } from './art';
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...v: (string | number)[]): string => v.reduce<string>((s, x, i) => s.split(`{${i}}`).join(String(x)), l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2]);

export const SOUND: Line[] = [['Yo', 'よー', '哟'], ['Hey', 'へい', '嘿'], ['Woo', 'うー', '呜'], ['Roo', 'るー', '噜'], ['Kok', 'こっ', '咯'], ['Mee', 'みー', '咪']];
export const T = {
  title: ['Pocket Echo', 'こだまを育てる', '养一只回声'], under: ['It only knows what you shouted lately.', '覚えているのは、最近きみが呼んだ声だけ。', '它只记得你最近喊过的。'],
  start: ['Go to the valley', '谷へ', '进山谷'], map: ['The valley', '谷の灯', '山谷的灯'], how: ['How to play', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], paused: ['The valley holds its breath', '谷も、ひと休み', '山谷也歇一口气'], resume: ['Go on', 'つづける', '继续'], quit: ['To the valley', '谷の地図へ', '回山谷'], toTitle: ['To the title', 'タイトルへ', '回标题'],
  night: ['Night {0}', '{0}夜め', '第 {0} 夜'], shout: ['Shout', '呼ぶ', '喊'], light: ['Light the lamp', '灯をともす', '点灯'], sleep: ['Sleep', 'ねかせる', '睡一觉'], undo: ['Undo', 'ひとつ前', '退一步'], used: ['Shouts {0}', '呼んだ {0}', '喊了 {0} 句'], par: ['3 stars: {0}', '星3つ：{0}', '三星 {0} 句'], think: ['The valley counts…', '谷が数えている…', '山谷在数……'],
  tTap: ['Tap the stones in this order', 'この順に石をおして', '按这个次序点石头'], tShout: ['Now shout it', 'さあ、呼んで', '喊出去'], tLight: ['Light the lamp: it sings', '灯をともすと、うたう', '点灯，它就唱'], tLine: ['It follows the thickest line.', 'いちばん太い線をたどるよ', '它总是走最粗的那条线'], tTired: ['A used line gets tired: 3 thinner.', '通った線はつかれて、3つ細くなる', '走过的线会累，细 3 点'], tFade: ['Lines you leave out of a shout thin by 1.', '呼ばなかった線は、1つ細くなる', '没喊到的线，每句细 1 点'], tTwo: ['Two guests, one habit. Both songs must work.', 'お客がふたり、くせはひとつ。どちらの歌も', '两位客人，一身习惯，两首都要唱对'], tHear: ['Tap a guest to hear their song tried.', 'お客をおすと、ためしにうたう', '点客人，先听它唱一遍'], tKept: ['Yesterday\'s habit is still in it.', 'きのうのくせが、まだ残っている', '昨天的习惯还留在它身上'], tFog: ['Fog. You cannot see the lines, but you can listen.', '霧で線が見えない。でも、聞ける', '起雾了，看不见线，只能听'], tNew: ['A new sound: {0}', 'あたらしい声「{0}」', '新的声音：{0}'], tLung: ['It grew: {0} sounds in one breath', '大きくなった。ひと息で{0}つ', '它长大了，一口气能喊 {0} 声'],
  tie: ['Two lines, same size. It can\'t choose.', '同じ太さで、えらべない', '两条一样粗，它选不出来'], end0: ['No line leads on from here.', 'ここから先の線がない', '从这儿没有线可走了'], wrong: ['At {0} it turned to {1}, not {2}.', '「{0}」で、{2}じゃなく{1}へ行った', '在“{0}”那里拐去了{1}，该去{2}'], ok: ['That song is right.', 'この歌は、だいじょうぶ', '这首对了'],
  home: ['Someone found the way home.', 'ひとり、帰れた。', '又有一个人回家了。'], home2: ['Two of them found the way home.', 'ふたりとも、帰れた。', '两个人都回家了。'], next: ['Next night', 'つぎの夜', '下一夜'], again: ['Once more', 'もう一度', '再来一次'], better: ['One shout fewer would be a star more.', 'ひと声へらせば、星がふえる', '少喊一句，多一颗星'], full: ['Nobody needs fewer.', 'これより少ない声はない', '再少也没有了'],
  tools: ['The pass box', '峠の箱', '山口的木箱'], have: ['Stars {0}', '星 {0}', '星星 {0}'], take: ['Take', 'もらう', '换'], owned: ['yours', 'ある', '有了'], toolNew: ['New: {0}. {1}', '「{0}」：{1}', '新添{0}：{1}'], more: ['more to come', 'つづく', '后面还有'],
  hintRing: ['Both songs leave from {0}. Decide who goes first.', 'どちらの歌も「{0}」から出ていく。先をどちらにするか', '两首歌都从“{0}”出去，先想好谁在前'], hintGive: ['The wind brings a line: {0}', '風が、ひとこえ運んできた：{0}', '山风带来一句：{0}'], ask: ['Ask the wind (one star)', '風にきく（星ひとつ）', '问山风（只剩一颗星）'],
  farPick: ['Whose song goes to the far slope? It remembers your last shout only.', '向かいの山にはどちらの歌を？　覚えるのは最後のひと声だけ', '把谁的歌交给对面山坡？它只记得你最后喊的一句'], pebPick: ['Which line shall the pebble hold? It will not thin tonight.', '小石でおさえる線は？　今夜は細くならない', '小石子压哪条线？今晚它不会变细'], clapPick: ['Which line shall the clap break?', '手をたたいて、どの線を切る？', '拍手断掉哪条线？'], cancel: ['Never mind', 'やめる', '算了'], noLine: ['No lines yet', 'まだ線がない', '还没有线'],
  teaAsk: ['Warm tea: keep tonight\'s lines as they are?', 'あたたかいお茶で、今夜の線をそのまま残す？', '喝杯热茶，让今晚的线不变细？'], yes: ['Keep', '残す', '留着'], no: ['Let them thin', '細くなるにまかせる', '随它淡下去'], name: ['What will you call it?', 'なまえは？', '给它起个名字'], named: ['{0} sings', '{0}がうたう', '{0}唱歌'],
  book: ['Songbook', '歌の本', '歌本'], bookHow: ['It sings the beginning. You sing the rest.', 'はじめだけうたうよ。つづきは、きみ。', '它开个头，你接下去。'], page: ['Page {0} of 40', '{0}／40ページ', '第 {0} 页，共 40 页'], pageOk: ['Yes! Into the book.', 'そう！　本に書いた。', '对了！写进歌本。'], pageNo: ['It would have sung {0}.', '{0}、とうたうところ。', '它会唱{0}。'], own: ['Make a song', '歌をつくる', '自己出题'], ownHow: ['Write one song or two. The valley counts how few shouts can do it.', '歌をひとつかふたつ。何声でできるか、谷が数える。', '编一首或两首，山谷替你数最少几句。'], ownFew: ['{0} shouts can do it', '{0}声でできる', '最少 {0} 句'], ownNone: ['Four shouts are not enough', '4声でも足りない', '四句也教不会'], ownPlay: ['Teach it', '教える', '去教'], first: ['Song {0}', '歌{0}', '第 {0} 首'],
  how1: ['When you shout two sounds after each other, a line grows between them: 3 thicker. All lines you left out thin by 1.', '続けて呼んだふたつの声のあいだに、線がのびます。3つ太く。呼ばなかった線は、1つ細く。', '挨着喊的两声之间会长出一条线，粗 3 点。没喊到的线都细 1 点。'], how2: ['To sing, it starts at the first sound and always takes the thickest line. A line it has walked is 3 thinner until the song is over.', 'うたうときは、最初の声から、いつもいちばん太い線へ。通った線は、その歌が終わるまで3つ細くなります。', '唱歌时，它从第一声出发，总走最粗的线。走过的线在这首歌里细 3 点。'], how3: ['If two lines are equally thick it stops and wonders.', '同じ太さの線がふたつあると、迷って止まります。', '两条线一样粗，它就愣住。'], how4: ['Habits stay overnight, a little thinner. Nothing is ever lost: undo as often as you like. Fewer shouts, more stars.', 'くせは少し細くなって次の夜へ。何度もどしてもだいじょうぶ。少ない声ほど、星がふえます。', '习惯会留到第二天，稍微淡一点。随便退回，喊得少星星多。'],
  keysK: ['1 to 6 choose sounds, Enter shouts, Space listens, L lights the lamp, Backspace takes back, Z undoes.', '1から6で声、Enterで呼ぶ、スペースで聞く、Lで灯、Backspaceで消す、Zでもどす。', '1 到 6 选声音，回车喊，空格听，L 点灯，退格删一声，Z 退一步。'], keysP: ['Left stick and A choose, X shouts, B listens, Y lights the lamp, LB takes back, RB undoes.', '左スティックとAでえらぶ、Xで呼ぶ、Bで聞く、Yで灯、LBで消す、RBでもどす。', '左摇杆和 A 选，X 喊，B 听，Y 点灯，LB 删一声，RB 退一步。'], keysT: ['Tap a filled place to take the last sound back.', 'ならんだ声をおすと、最後のひとつが消えます。', '点排好的声音，去掉最后一声。'],
  first1: ['This time, it called first.', 'こんどは、むこうから呼んだ。', '这一次，是它先喊的。'], endA: ['The last two have gone. The valley is full of lights.', 'さいごのふたりも帰った。谷は灯でいっぱい。', '最后两个人也走了，山谷里全是灯。'], endB: ['You sit down beside {0}. You do not shout anything.', 'きみは{0}のとなりにすわる。なにも呼ばない。', '你在{0}旁边坐下，什么也没喊。'], endC: ['“{0}!”', '「{0}！」', '“{0}！”'], it: ['the echo', 'こだま', '回声'],
} satisfies Record<string, Line>;
export const NAMES: Line[] = [['Momo', 'もも', '毛毛'], ['Dot', 'てん', '点点'], ['Hum', 'はも', '哼哼'], ['Puck', 'ぽっけ', '兜兜'], ['Yoyo', 'よよ', '哟哟'], ['Fig', 'まり', '团子']];

/** What can be had for stars: id, price, name, what it does. */
export const TOOLS: [id: string, price: number, name: Line, does: Line][] = [
  ['draft', 5, ['Draft stone', '下書き石', '草稿石'], ['See what a shout will do before you shout.', '呼ぶ前に、線がどう変わるか見える。', '喊之前先看线会变成多粗。']],
  ['whisper', 7, ['Whisper', 'ないしょ声', '悄悄话'], ['Only 1 thicker, and nothing else thins.', '1つだけ太く。ほかは細くならない。', '只粗 1 点，别的线不变细。']],
  ['pebble', 7, ['Pebble', '小石', '小石子'], ['Once a night: one line does not thin.', '一夜に一度、一本の線が細くならない。', '每夜一次，压住一条线不变细。']],
  ['twice', 7, ['Twice', 'ふたこえ', '双响'], ['Once a night: the same shout twice for one.', '一夜に一度、同じ声を二度で一声ぶん。', '每夜一次，一句当两遍，只算一句。']],
  ['clap', 6, ['Clap', '手びょうし', '拍手'], ['Breaks one line. Counts as a shout.', '線を一本切る。一声ぶん。', '断掉一条线，算一句。']],
  ['tea', 6, ['Warm tea', 'あったかいお茶', '热茶'], ['Lines may stay thick overnight.', '夜のあいだ、線を細くしない。', '过夜可以不变细。']],
  ['mirror', 6, ['There and back', '行って帰って', '倒着喊'], ['A shout grows both ways, 2 each.', '行きも帰りも、2つずつ太く。', '来回两条线同时粗 2 点。']],
  ['far', 5, ['Far slope', '向かいの山', '对山'], ['Once a night: one song goes to a second echo.', '一夜に一度、歌ひとつを向こうのこだまに。', '每夜一次，把一首歌交给对面的回声。']],
  ['night', 5, ['Night lamp', '夜のあかり', '夜灯'], ['In fog you see the three thickest lines.', '霧の夜も、太い線が3本見える。', '雾夜里看得见最粗的三条线。']],
  ['tag', 6, ['Name tag', 'なふだ', '名牌'], ['Give it a name, and open the songbook.', '名前をつける。歌の本もひらく。', '给它起名字，打开歌本。']],
];

type Guest = [name: Line, look: Look];
const g = (en: string, ja: string, zh: string, a: string, b: string, w: string): Guest => [[en, ja, zh], [a, b, w]];
/** Who comes, and what the first of them says. */
export const GUESTS: { who: Guest[]; line: Line }[] = [
  { who: [g('Carpenter', '大工', '木匠', '#e07a4a', '#3f8fd0', 'round beard')], line: ['I measured the whole way here. Not the way back.', '来た道はぜんぶ測った。帰り道は、忘れた。', '来的路我都量过，就忘了量回去的。'] },
  { who: [g('Shepherd child', '羊をさがす子', '找羊的孩子', '#5fb0c0', '#c06a3a', 'curls small')], line: ['My sheep are all called Yo. It saves time.', 'うちの羊、みんな「よー」っていうの。らくだから。', '我家的羊都叫哟，省事。'] },
  { who: [g('Umbrella seller', 'かさ売り', '卖伞人', '#c0567a', '#ffd24a', 'cone')], line: ['Ten umbrellas, and I am wet.', 'かさは十本。わたしは、ずぶぬれ。', '十把伞在身上，人还是湿的。'] },
  { who: [g('Surveyor', '測量の人', '量地的人', '#4fa88a', '#ffc75a', 'tall glasses')], line: ['According to my map there is no valley here.', '地図によれば、ここに谷はない。', '照我的地图，这儿没有山谷。'] },
  { who: [g('Older twin', '双子の兄', '双胞胎哥哥', '#5a7fd0', '#3a3560', 'curls small')], line: ['If you see somebody like me, that is not me.', 'ぼくそっくりの子がいたら、それはぼくじゃない。', '要是看见个跟我一样的，那不是我。'] },
  { who: [g('Younger twin', '双子の弟', '双胞胎弟弟', '#5fd0a0', '#3a3560', 'curls small')], line: ['He is lost. I only followed him.', 'まいごは兄ちゃん。ぼくは、ついてきただけ。', '迷路的是他，我只是跟着他。'] },
  { who: [g('Herb woman', '薬草とり', '采药人', '#7a9a4a', '#5fd0c0', 'hood'), g('Donkey', 'ろば', '驴', '', '', 'donkey')], line: ['She knows the way. She will not say.', 'この子は道を知ってる。言わないだけ。', '它认得路，就是不肯说。'] },
  { who: [g('Postman', '郵便屋', '邮差', '#3f8fd0', '#e05a5a', 'round moustache'), g('Dog', '犬', '狗', '#c08a5a', '', 'dog')], line: ['The address says “where the voice comes back”.', '宛名は「声が返ってくるところ」。', '地址写着：喊了会有人应的地方。'] },
  { who: [g('Flute player', '笛ふき', '吹笛的', '#d0a04a', '#5a3a7a', 'brim'), g('Listener', '聞く人', '听笛的', '#8a6ad0', '#c06a3a', 'bun')], line: ['I lost the path at the difficult part.', 'むずかしいところで、道を見うしなって。', '吹到最难那段，一抬头路没了。'] },
  { who: [g('Stone counter', '石をかぞえる兄', '数石头的哥哥', '#8f9fc0', '#e07a4a', 'round'), g('His brother', 'その弟', '他弟弟', '#c08f9f', '#4fa88a', 'round small')], line: ['Four hundred and six. Or was it seven?', '四百六つ。いや、七つだったか。', '四百零六块。还是零七？'] },
  { who: [g('Beekeeper', '養蜂家', '养蜂人', '#ffc75a', '#fff1cf', 'veil'), g('Apprentice', '弟子', '徒弟', '#e08a3a', '#3a3560', 'curls small')], line: ['The bees went home hours ago.', '蜂はとっくに帰ったよ。', '蜜蜂早就回家了。'] },
  { who: [g('Painter', '山をえがく人', '画山的', '#e05a5a', '#3a3560', 'brim scarf'), g('Model', 'モデル', '模特', '#5fd0c0', '#ffd24a', 'bun flower')], line: ['Hold still, I said. So she did, until dark.', '動かないでと言ったら、暗くなるまで動かなかった。', '我说别动，她就一直站到天黑。'] },
  { who: [g('New teacher', '新しい先生', '新老师', '#6f8fc0', '#5a3a5a', 'bun glasses'), g('Pupil', '生徒', '学生', '#ff9f7a', '#ffd24a', 'cone small')], line: ['Today was about finding north.', '今日の授業は、北のさがしかた。', '今天的课，讲怎么找北。'] },
  { who: [g('Man with a door', '戸をしょった人', '背门的人', '#a8643a', '#5fb0c0', 'round tan'), g('Landlord', '大家', '房东', '#7a5ab0', '#2f2a50', 'tall moustache')], line: ['I have the door. He has the house.', 'わたしが戸を、大家さんが家を。', '门在我背上，房子在他那儿。'] },
  { who: [g('Blacksmith', 'かじ屋', '打铁的', '#5a5a80', '#e07a4a', 'round beard tan'), g('Coal boy', '炭はこび', '送炭的', '#4a4470', '#8f9fc0', 'round small dark')], line: ['No fire, no hammer. I do not like this kind of dark.', '火もない、槌もない。こういう暗さは苦手だ。', '没火又没锤，这种黑我不习惯。'] },
  { who: [g('One at the fork', 'わかれ道の人', '三岔口的人', '#4fb4a0', '#ffd24a', 'brim'), g('The other', 'もうひとり', '另一个人', '#ffb04a', '#4f6ad0', 'brim')], line: ['After you. — No, after you.', 'お先にどうぞ。いえ、そちらこそ。', '您先走。不不，您先走。'] },
  { who: [g('Goose', 'がちょう', '问路的鹅', '', '', 'goose'), g('Goose owner', '飼い主', '鹅主人', '#c0567a', '#5fd0c0', 'hood')], line: ['Honk.', 'があ。', '嘎。'] },
  { who: [g('Night railwayman', '夜汽車の車掌', '夜班火车工', '#3a5a9a', '#2a3560', 'round moustache'), g('Passenger', '乗客', '乘客', '#e08aa0', '#8a4a3a', 'tall')], line: ['The train is on time. We are not.', '列車は定刻です。おくれているのは、わたしたち。', '火车没晚点，晚点的是我们。'] },
  { who: [g('Bridge mender', '橋なおし', '修桥的', '#e0a04a', '#5a7fd0', 'round tan'), g('Bridge walker', '橋をわたる人', '过桥的', '#8fd06a', '#e05a5a', 'cone')], line: ['It holds. I just forgot which side I live on.', '橋は大丈夫。どっち側に住んでたかな。', '桥修好了，可我家在哪一头来着？'] },
  { who: [g('Mother', '柿とりの母', '摘柿子的母亲', '#ff8f4a', '#5a3a5a', 'bun'), g('Daughter', '娘', '女儿', '#ffc08a', '#5a3a5a', 'bun small')], line: ['One more, she said. Forty persimmons ago.', '「もうひとつだけ」って。柿四十こ前に。', '她说再摘一个，那是四十个柿子以前。'] },
  { who: [g('Man with toothache', '歯がいたい人', '牙疼的人', '#6fa0c0', '#fff1cf', 'hood shut'), g('Dentist', '歯医者', '牙医', '#fff1e6', '#5fd0c0', 'round glasses')], line: ['Mmf. Mm. Mmmf.', 'むぐ。むう。', '唔唔。唔。'] },
  { who: [g('Bride', '花嫁', '新娘', '#ffffff', '#fff1f6', 'veil flower'), g('Bridesmaid', 'つきそい', '伴娘', '#ff9fb0', '#8a4a3a', 'bun flower')], line: ['They cannot start without me. I hope.', '花嫁がいなきゃ始まらない。たぶん。', '没有我他们开不了席。大概吧。'] },
  { who: [g('Wind measurer', '風をはかる人', '测风的', '#8fb0d0', '#4a5594', 'tall glasses'), g('Kite flyer', '凧あげの子', '放风筝的', '#ff6f61', '#ffd24a', 'cone small')], line: ['The kite knows where home is. We held on.', '家は凧が知ってる。糸をにぎってただけ。', '风筝认得家，我们抓着线就来了。'] },
  { who: [g('Street singer', '流しの歌い手', '卖唱的', '#a85ad0', '#ffc75a', 'brim scarf'), g('His wife', 'その妻', '他老伴', '#5ad0b0', '#e05a5a', 'bun scarf')], line: ['We know nine hundred songs, and not this one.', '歌なら九百。でも、この歌は知らない。', '我们会九百首，偏偏不会这首。'] },
  { who: [g('The silent one', '話さない人', '不说话的人', '#4a5a7a', '#2f3a60', 'hood'), g('His brother', 'その弟', '他弟弟', '#7a9ad0', '#c06a3a', 'curls small')], line: ['… (He taps the stone three times.)', '……（石を三つ、たたく。）', '……（他在石头上敲了三下。）'] },
  { who: [g('Old captain', '引退した船長', '退休的船长', '#2f5a8a', '#fff1cf', 'round beard tan'), g('First mate', '副長', '大副', '#5a7fa0', '#e05a5a', 'round moustache tan')], line: ['At sea nothing answers. I like it here.', '海は返事をしない。ここはいい。', '海上喊什么都没人应。这儿好。'] },
  { who: [g('Key seeker', '鍵をさがす人', '找钥匙的', '#d06a9a', '#3a3560', 'curls glasses'), g('Locksmith', '錠前屋', '锁匠', '#8a8a5a', '#c08a4a', 'round beard')], line: ['It is in the pocket of the other coat.', 'もう一枚の上着のポケットだ。', '钥匙在另一件外套口袋里。'] },
  { who: [g('Dog walker', '犬の散歩の人', '遛狗的', '#5fc07a', '#ff9f7a', 'cone'), g('Dog', '犬', '狗', '#fff1dc', '', 'dog')], line: ['This is not my dog, by the way.', 'ちなみに、うちの犬じゃない。', '说一句，这不是我的狗。'] },
  { who: [g('Star gazer', '星を見るおじいさん', '看星星的爷爷', '#4a4a9a', '#8f9fe0', 'cone beard'), g('Grandchild', '孫', '孙女', '#ffb0c0', '#5a3a7a', 'bun small')], line: ['We looked up all evening. Nobody looked at the path.', 'ずっと空を見てた。だれも道を見てなかった。', '一晚上都在看天，谁也没看路。'] },
  { who: [g('You, long ago', 'むかしのきみ', '从前的你', '#ffc75a', '#e05a5a', 'curls small scarf'), g('The one looking for you', 'きみをさがす人', '找你的人', '#8a6ad0', '#5a3a5a', 'bun scarf')], line: ['I shouted, and something answered. So I was not afraid.', '呼んだら、返事があった。だから、こわくなかった。', '我喊了一声，有谁应了我。所以我没害怕。'] },
];
