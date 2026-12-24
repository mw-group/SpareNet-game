// Every sentence, in English, Japanese and Chinese, each written for itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 0 | 1 | 2;
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' ? 1 : l === 'zh' ? 2 : 0; };
export const say = (l: Line, lang: Lang, ...x: (string | number)[]): string => l[lang].replace(/\{(\d)\}/g, (_, i: string) => String(x[+i] ?? ''));

export const T = {
  title: ['Slower, Slower', 'だんだんゆっくり', '越拍越慢'], under: ['Pat, pat. Then a little later, pat.', 'とん、とん。すこしあけて、とん。', '拍，拍。再等一小会儿，拍。'],
  start: ['Close the door softly', 'そっとドアをしめる', '轻轻关上门'], how: ['How to play', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], quilt: ['The quilt', 'パッチワーク', '那条被子'], free: ['No morning tonight', '今夜は朝がこない', '今晚不天亮'],
  night: ['Night {0}', '第{0}夜', '第 {0} 夜'], enter: ['Go to her', 'そばへ行く', '到她身边去'], sew: ['Sew it on', 'ぬいつける', '缝上去'], again: ['Once more', 'もういちど', '再哄一次'], next: ['Next night', 'つぎの夜', '下一夜'], leave: ['Leave the room', '部屋を出る', '先出去'],
  paused: ['Shh', 'しーっ', '嘘'], resume: ['Go on', 'つづける', '继续'], ringOn: ['Ring of light: on', '光の輪：あり', '呼吸光圈：开'], ringOff: ['Ring of light: off', '光の輪：なし', '呼吸光圈：关'],
  h0: ['Pat along with her back', '背中にあわせて、とん', '跟着她的背，轻轻拍'], h1: ['Good. She feels you. Now a little later', 'その調子。こんどは、すこしおそく', '她认出你了。再晚一点点拍'], h2: ['Open fingers: you may wait longer', 'ゆびがひらいたら、もっと待てる', '手指张开了，就能等得更久'],
  slow: ['Too long a wait. The fist is shut', '間があきすぎた。手がぎゅっ', '等得太久，拳头攥紧了'], near: ['That was the limit', 'いまのが、ぎりぎり', '刚好到她的边上'], fast: ['Too soon. It woke her a bit', 'はやい。ちょっと目がさめた', '太急了，她醒了一点'], left: ['She missed your hand', '手がなくて、さがしてた', '她在找你的手'], calm: ['Steady for a few beats', 'しばらく、おなじ間で', '先照原样稳几下'],
  noise: ['Keep to her back, not to the noise', '音じゃなくて、背中にあわせる', '看她的背，别跟那个声音'], hic: ['Hic! Follow her new breath', 'ひっく。いまの息にあわせて', '打嗝了，照她现在的快慢来'], wheel: ['With the wheels', '車輪といっしょ', '搭上轮声了'], swap: ['Other hand. Same beat', '手をかえても、おなじ間で', '换手，拍子别变'],
  deep: ['Nearly. Just like that', 'もうすこし。そのまま', '快了，就这样'], out: ['Now, your hand. Slowly.', 'さあ、手を。そっと。', '好，把手抽出来，慢慢地。'], outT: ['Press and hold: the hand slips out', 'おさえていると、手がそっとぬける', '按住，手就慢慢抽出来'],
  wake: ['Hello again.', 'あ、起きた。', '又见面了。'], wakeLine: ['She would like to play. It is half past two.', 'あそびたいそうです。二時半です。', '她想玩。现在是两点半。'], dawn: ['She fell asleep. So did the moon.', '寝た。月も、もう寝た。', '她睡了，月亮也下班了。'], dawnLine: ['And you are due at work.', 'そして、あなたは出勤です。', '而你，该去上班了。'], asleep: ['Asleep', 'ねた', '睡着了'],
  patches: ['{0} patches of cloth', 'はぎれ {0}まい', '布头 {0} 块'], early: ['Dawn was still far off', '夜明けは、まだ先', '离天亮还早'], need: ['A square takes {0}', '一ますに{0}まい', '一格要 {0} 块'], tassel: ['Tassels', 'ふさ', '流苏'], photo: ['Keep a picture', '絵にのこす', '存成一张图'], saved: ['Kept', 'のこした', '存好了'],
  place: ['Where', 'どこで', '在哪儿'], end0: ['Your beat', 'あなたの間', '你的快慢'], end1: ['Down to', 'ここまで', '慢到'], perMin: ['{0} a minute', '一分に{0}', '一分钟 {0} 下'], freeLine: ['No dawn, no fright. After ten minutes the light goes out by itself.', '朝も、びっくりもなし。十分たつと、ひとりでに暗くなる。', '没有天亮，也不会惊。十分钟后自己变暗。'], good: ['Good night.', 'おやすみ。', '晚安。'],
  how1: ['Her breath follows your hand. Tap when her back is lowest, then a little later each time.', '息は、あなたの手についてくる。背中がいちばん低いときに、とん。すこしずつ、おそく。', '她的呼吸会跟着你的手。背落到最低时拍一下，再一点一点晚下去。'],
  how2: ['The fist shows how much she can bear. Shut: change nothing. Open: a long wait is fine.', '手を見れば、どこまで待てるかわかる。グーなら、そのまま。パーなら、ぐっと待っていい。', '拳头告诉你她受得住多少。攥着就别变，张开了，就能放心多等一会儿。'],
  how3: ['Even pats open the fingers. A shock shuts them.', 'おなじ間でたたくと、ゆびがひらく。びっくりすると、とじる。', '稳稳地拍，手指一根根松开。一惊，又全攥上。'],
  how4: ['At the slowest beat, six calm pats in a row, and she sleeps. The window is your clock.', 'いちばんゆっくりの間で、つづけて六つ。それで眠る。時計は、窓の外。', '到了最慢的拍子，连拍六下，她就睡了。窗外的天色就是钟。'],
  keysT: ['Tap anywhere, any finger', 'どこをたたいてもいい', '点屏幕哪儿都行，换哪根手指都行'], keysK: ['Space, or either Ctrl key: pat　Esc: stop', 'スペースか左右のCtrl：とん　Esc：とめる', '空格或左右 Ctrl：拍　Esc：停'], keysP: ['A, LT or RT: pat　Start: stop', 'A・LT・RT：とん　Start：とめる', 'A、LT、RT：拍　Start：停'],
  endT: ['The new house is quiet', '新しい家が、しずかになった', '新家安静下来了'], endL: ['{0} gave the last pat. So {0} turned out the light.', 'さいごのひとつは、{0}。だから明かりも、{0}が消した。', '最后一下是{0}拍的，所以灯也由{0}来关。'], endM: ['Twenty nights, one blanket. She will not remember any of it. You will.', '二十の夜と、一まいのふとん。この子は、なにもおぼえていない。あなたは、おぼえている。', '二十个夜晚，一条被子。她一点也不会记得。你会。'],
} satisfies Record<string, Line>;

export const WHO: Line[] = [['Mum', 'ママ', '妈妈'], ['Dad', 'パパ', '爸爸'], ['The man in the next seat', 'となりの席の人', '邻座的人'], ['Big brother', 'お兄ちゃん', '哥哥'], ['Auntie', 'おばさん', '姑姑'], ['Everybody', 'みんな', '全家']];
export const PLACE: Line[] = [['At home', 'うち', '家里'], ['Night train', '夜行列車', '夜里的火车'], ["Brother's room", 'お兄ちゃんの部屋', '哥哥的房间'], ['In the tent', 'テントの中', '帐篷里'], ['The new house', '新しい家', '新家']];
/** What is new, and what the one who sits there says. */
export const NIGHT: [news: Line, line: Line][] = [
  [['She follows your hand', '手についてくる', '她会跟着你'], ['Shh. Listen. She is following me.', 'しっ。ほら、ついてくる。', '嘘，你听，她在跟着我。']],
  [['Watch her fist', '手を見る', '看她的拳头'], ['There goes a finger. One down, four to go.', 'ゆびが一本ひらいた。あと四本。', '松开一根了，还有四根。']],
  [['The window gets light', '窓が、しらんでくる', '窗户会亮'], ['Is that the sky? Already?', 'あれ、空？ もう？', '那是天亮了？这么快？']],
  [['Someone walks upstairs, fast', '上の階を、だれかがはや足で', '楼上有人走路，很快'], ['I AM whispering.', '小声だってば。', '我已经很小声了。']],
  [['The dog scratches at the door', '犬がドアをひっかく', '狗挠门'], ['She blinked. Nobody move. Dog, nobody.', 'まばたきした。動くなよ。犬もだ。', '她眨眼了，谁都别动。狗也别动。']],
  [['A phone hums in a pocket', 'ポケットで電話がふるえる', '电话在口袋里震'], ['I think my arm went to sleep first.', '先に寝たのは、おれの腕だ。', '先睡着的是我的胳膊。']],
  [['The wheels slow down too. Ride along', '車輪もゆっくりになる。のっかって', '轮声也在慢下来，搭着它'], ["I sell doorbells. I'm sorry about that.", '呼び鈴を売ってます。すみません、こんなときに。', '我是卖门铃的，真不好意思。']],
  [['A bridge is coming', '鉄橋をわたる', '过桥'], ['Is this right? It feels right. Is it?', '合ってます？ 合ってる気がする。合ってます？', '这样对吗？好像对。对吧？']],
  [['Through the tunnel', 'トンネルに入る', '过山洞'], ['Is she looking at me? I cannot see. I am smiling anyway.', 'こっち見てます？ 暗くて。いちおう、笑ってます。', '她在看我吗？太黑了。反正我先笑着。']],
  [['Slowing into the station', '駅に、とまるまで', '进站'], ['My stop was two stops ago.', '降りる駅、ふたつ前でした。', '我两站前就该下车了。']],
  [['Hiccups, three of them', 'しゃっくり、三回', '打嗝，三次'], ["I'm not tired. I'm nine.", 'ねむくない。もう九さいだし。', '我不困，我都九岁了。']],
  [['The piano next door', 'となりのピアノ', '隔壁练琴'], ["She likes my ear. It's a good ear.", 'ぼくの耳がすきなんだ。いい耳だから。', '她喜欢我的耳朵，我耳朵好。']],
  [['Fireworks, only the sound', '花火。音だけ', '烟花，只有声音'], ['If I stop, does she know it was me?', 'やめたら、ぼくだったって、わかるかな。', '我要是停了，她知道刚才是我吗？']],
  [['Rain on the tent', 'テントに雨', '帐篷上的雨'], ['Everything is dry except the two of us.', 'ぬれてないのは荷物だけ。', '东西都没湿，湿的是咱俩。']],
  [['Too quiet: calm comes fast, fright comes hard', 'しずかすぎる。ひらくのも、びっくりも大きい', '太静了：松得快，惊得也重'], ['The rain stopped. Now I can hear my own socks.', '雨がやんだ。じぶんのくつ下の音まで聞こえる。', '雨停了，我连自己袜子的声音都听得见。']],
  [['Frogs, asking and answering', 'カエルの、かけあい', '青蛙一问一答'], ['Left says yes. Right says no. All night.', '左は「うん」、右は「ううん」。朝までやる気だ。', '左边说是，右边说不是，能吵一夜。']],
  [['The lantern is out. Only outlines', '明かりが切れた。かげだけ', '手电没电，只剩轮廓'], ['Batteries. I packed four spoons and no batteries.', '電池。スプーンは四本入れたのに。', '电池。勺子我倒是带了四把。']],
  [['Two pairs of hands, five pats each', 'ふたりで、五つずつ', '两个人，一人五下'], ['You go. No, you. Together, then.', 'どうぞ。いや、そっちが。じゃあ、かわりばんこ。', '你来。你来吧。那就轮着来。']],
  [['Four hands, and packing tape', '四本の手と、ガムテープ', '四只手，还有胶带声'], ['Who is taping boxes at this hour? Ah. Me.', 'こんな時間にガムテープなんて、だれ。あ、わたしか。', '谁大半夜封箱子？哦，是我。']],
  [['Six hands. The beat must not break', '六本の手。間をきらさない', '六只手，拍子不能断'], ['First night here. Everyone is on one mattress.', '新しい家の、はじめての夜。みんな一まいのふとんの上。', '新家第一夜，全家挤在一张床垫上。']],
];
