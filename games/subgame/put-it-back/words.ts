// All words, each language written for itself.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('The Burglar Who Gave Back', '返しにきた泥棒', '还东西的小偷'), tagline: l('Walk in loaded. Run out light.', 'ずっしり入って、ふわりと出る。', '进门背一袋，出门一身轻。'),
  start: l('Climb in', 'おじゃまします', '翻窗'), streets: l('Thirty houses', '三十軒', '三十家'), skills: l('Handiwork', '手わざ', '手艺'), row: l('Five in a night', '一夜に五軒', '一夜五家'), back: l('Back', 'もどる', '返回'),
  again: l('Once more', 'もう一度', '再来一次'), next: l('Next house', 'となりの家', '下一家'), rest: l('Behind the curtain', 'カーテンのかげ', '躲在帘子后面'), go: l('Go on', 'つづける', '继续'), restart: l('Back to the window', '窓からもう一度', '回到窗外'), leave: l('Go home', '帰る', '回去'),
  // In the house
  mark: l('Put it where the pale mark is', 'うすい跡のところへ', '放到有印子的地方'), heavy: l('Too heavy to jump. Take the ladder', 'まだ荷が重い。はしごで', '袋子太沉，走梯子'), light: l('Light enough for the cupboard now', 'もう戸棚からのぼれる', '够轻了，踩柜子能上去'), still: l('Not a step', '動かないで', '别动'), out: l('All done. Out the back door!', 'ぜんぶ返した。裏口へ！', '都还了，从后门走！'), roof: l('All done. Down the washing line!', 'ぜんぶ返した。物干しづなで下へ！', '都还了，顺着晾衣绳下去！'), swap: l('Heavy things first?', '重いものから？', '先放重的？'),
  plan: l('No hurry yet. The clock starts when you climb in', 'まだ急がなくていい。入ったら時計が動く', '不用急，进了屋才开始算时间'), pick: l('Tap a thing to put it on top', 'さわった物が、いちばん上に', '点一件，它就到最上面'),
  put: l('Put', '置く', '放下'), take: l('Take', '拾う', '拿起'), hoist: l('Hoist', 'つり上げ', '吊上去'), jump: l('Jump', 'とぶ', '跳'), change: l('Next', 'つぎ', '换'),
  keys: l('← →  walk     E  put     Q  next thing     Space  jump', '← → 歩く　E 置く　Q つぎの物　Space とぶ', '← → 走　E 放　Q 换一件　空格 跳'), pads: l('Stick  walk     X  put     B  next thing     A  jump', 'スティック 歩く　X 置く　B つぎの物　A とぶ', '摇杆 走　X 放　B 换一件　A 跳'),
  // How it ends
  home: l('They slept right through', 'みんな、ぐっすり', '一家人睡到天亮'), dawn: l('The rooster beat you', 'にわとりの勝ち', '鸡先叫了'), seen: l('Seen moving', '動いたのを見られた', '动的时候被看见了'), broken: l('Something broke', 'なにか割れた', '有东西摔碎了'),
  dark: l('Still dark', 'まだ夜', '天还黑着'), quiet: l('Nobody turned over', 'だれも寝返りなし', '没人翻身'), neat: l('First time right', '一度でぴたり', '一次放对'), left: l('# s to spare', '残り#秒', '还剩 # 秒'), best: l('Best #', '最高 #', '最好 #'), secs: l('# s', '#秒', '# 秒'),
  cost: l('Learn · #', 'おぼえる・#', '学会 · #'), known: l('Learned', 'おぼえた', '已经会了'), locked: l('After house #', '#軒目のあとで', '还完第 # 家以后'), one: l('House #', '#軒目', '第 # 家'), night: l('Night #', '第#夜', '第 # 夜'), nights: l('One bag, five houses, no second try in between', 'ふくろひとつで五軒。とちゅうのやり直しはなし', '一只口袋跑五家，中间不能重来'),
  asitwas: l('Take it all again', 'ぜんぶ運び出す', '照原样拿走'), asnote: l('Go in empty, come out with everything. Just for the photograph', 'からっぽで入って、ぜんぶ背負って出る。記念写真のために', '空着进去，全背出来，只为拍一张搬家照'), photo: l('Everything but the house', '家だけ残して', '只剩房子没搬'), save: l('Keep the photo', '写真を残す', '留下照片'), stamps: l('Stamps', 'はんこ', '印章'), kg: l('# kg', '#キロ', '# 公斤'),
  end: l('The storeroom is empty. The last thing in it was yours.', '倉はからになった。さいごのひとつは、自分のものだった。', '仓库空了。最后剩下的那一件，是你自己的。'),
};
export const STREET: Line[] = [l('Bread Lane', 'パン横丁', '面包巷'), l('Riverside', '川っぷち', '河沿'), l('Clock Street', '時計通り', '钟表街'), l('Lift Road', '昇降機通り', '电梯路'), l('The Big House', 'お屋敷', '大宅')];
export const SKILL: Record<string, { name: Line; text: Line }> = {
  soles: { name: l('Soft soles', 'やわらかい靴底', '软底鞋'), text: l('Steps are a fifth quieter.', '足音が二割しずかに。', '脚步声少两成。') }, rope: { name: l('A length of rope', 'ひと巻きの縄', '绳子'), text: l('At the foot of a ladder, send one thing up ahead of you.', 'はしごの下で、ひとつ先に上へ。', '在梯子下面，把一件先吊上楼。') },
  cotton: { name: l('Cotton bag', '綿のふくろ', '棉布袋'), text: l('Whatever is in the bag keeps quiet.', 'ふくろの中のものは、鳴らない。', '袋里的东西不会响。') }, strap: { name: l('Shoulder strap', '肩ひも', '肩带'), text: l('The load feels a tenth lighter.', '荷が一割かるくなる。', '东西觉得轻一成。') },
  knees: { name: l('Knee pads', '膝あて', '护膝'), text: l('Landings are a third softer.', '着地の音が三割しずかに。', '落地声少三成。') }, gloves: { name: l('Good gloves', 'すべらない手袋', '滑手套'), text: l('Up and down ladders a third faster.', 'はしごが三割はやい。', '梯子上下快三成。') },
  memory: { name: l('A good memory', 'よい物おぼえ', '好记性'), text: l('Change things in the bag without stopping.', '止まらずに、中身を入れかえる。', '边走边换口袋里的次序。') }, tiptoe: { name: l('Tiptoeing', 'しのび足', '踮脚功'), text: l('Tiptoe two fifths faster.', 'しのび足が四割はやい。', '踮着脚走，快四成。') },
  shadow: { name: l('Hand rabbit', '影ぼうしのうさぎ', '手影'), text: l('Once in every house, whoever notices you looks at a rabbit on the wall instead.', '一軒に一度、気づいた相手が壁のうさぎに見とれる。', '每家一次：谁发现了你，就先去看墙上的兔子。') }, still: { name: l("The master's step", '師匠の一歩', '师傅的步子'), text: l('After standing still, the first second makes no sound.', '止まったあと、はじめの一秒は音がしない。', '站定以后，头一秒没有声音。') },
};
/** Who lives there, and what the master wrote on the back of one of the things. */
export const HOUSE: { name: Line; note: Line }[] = [
  { name: l('Wool Granny', '毛糸のおばあさん', '毛线奶奶'), note: l('Forty years, one kettle. Sorry about the lid.', '四十年ぶりのやかん。ふたは、ごめんなさい。', '四十年了，水壶还您。盖子的事，对不住。') },
  { name: l('The baker', 'パン屋', '面包师'), note: l('His scale was honest. Mine never was.', 'あの秤は正直だった。わたしのは違った。', '他的秤准。我心里那杆不准。') },
  { name: l('The twins', 'ふたご', '双胞胎'), note: l('Took one trumpet. Both of them cried.', 'ラッパはひとつ。泣いたのはふたり。', '只拿了一把小号，哭的是两个。') },
  { name: l('The cobbler', '靴屋', '修鞋匠'), note: l('What use is one boot? I just liked it.', '片方だけの靴。ただ気に入ったのだ。', '单只靴子有什么用？就是看着喜欢。') },
  { name: l('The house with the dog', '犬のいる家', '有狗的一家'), note: l('The dog looked at me. I still dream of it.', '犬がこっちを見ていた。いまも夢に出る。', '那条狗看着我，到现在还梦见。') },
  { name: l('Two chess friends', '将棋仲間', '棋友'), note: l('They went on playing with buttons.', 'ふたりはボタンで続きを指していた。', '后来他们拿纽扣接着下。') },
  { name: l('The boatman', '船頭', '船工'), note: l('Without the wheel he stayed ashore a year.', '舵がなくて、一年、岸にいたそうだ。', '没了舵，他在岸上待了一年。') },
  { name: l('The lighthouse couple', '灯台の夫婦', '灯塔夫妇'), note: l('From up there I could see my own house. It was dark.', '上からわが家が見えた。明かりはなかった。', '从那上面能看见我家，黑着灯。') },
  { name: l('The fishmonger', '魚屋', '卖鱼的'), note: l('The lucky cat brought me none.', '招き猫は、わたしを招かなかった。', '招财猫没招到我头上。') },
  { name: l('The ferry office', '渡し場の番小屋', '渡口值班房'), note: l('I missed the ferry because of this clock.', 'この時計のせいで、船に乗りそこねた。', '就为拿这只钟，误了船。') },
  { name: l('The sign painter', '看板描き', '画招牌的'), note: l('He had just written OPEN. It was still wet.', '「営業中」と書いたばかりで、まだ乾いていなかった。', '他刚写好“营业中”，漆还没干。') },
  { name: l('The laundry', '洗濯屋', '洗衣房'), note: l('Took this in spring. Went off spring after that.', '春に盗った。それから春が苦手になった。', '春天拿的。后来就不爱过春天。') },
  { name: l('The clockmaker', '時計職人', '钟表匠'), note: l('It rang in my bag all the way home.', '帰り道、ずっとふくろの中で鳴っていた。', '回家一路上，它在袋子里响个没完。') },
  { name: l('The bird keeper', '鳥飼い', '养鸟人'), note: l('It never sang for me.', 'うちでは一度も鳴かなかった。', '在我这儿，它一声也没唱过。') },
  { name: l('The school', '小学校', '小学'), note: l('I never went. I wanted to see what was in there.', '通ったことがない。中を見てみたかった。', '我没上过学，就想看看里头有什么。') },
  { name: l('The wind-bell shop', '風鈴屋', '风铃铺'), note: l('Hung it in a cellar. No wind down there.', '地下にかけた。風は来なかった。', '挂在地窖里，那儿没有风。') },
  { name: l('The skating teacher', 'スケートの先生', '滑冰教练'), note: l('Worth nothing. They were laughing, so I took it.', '値打ちなし。笑い声がうらやましかった。', '不值钱。他们一家在笑，我就拿了。') },
  { name: l('The theatre', '芝居小屋', '戏院'), note: l('Paper crown. I wore it once, alone.', '紙の王冠。ひとりで一度だけ、かぶった。', '纸做的王冠。一个人的时候戴过一回。') },
  { name: l('Flats, ground floor', 'アパートの一階', '公寓一楼'), note: l('The fish outlived three of my locks.', '金魚は、うちの錠前より長生きだった。', '这条鱼，比我换过的三把锁都活得久。') },
  { name: l('Flats, third floor', 'アパートの三階', '公寓三楼'), note: l('The pickles were very good. I ate them all.', '漬物はうまかった。ぜんぶ食べた。', '泡菜很好吃，我都吃了。') },
  { name: l('The quarrelling neighbours', 'けんか中のとなり同士', '吵架的邻居'), note: l('They have blamed each other ever since. It was me.', 'ふたりは今も疑いあっている。わたしなのに。', '他们互相怀疑到今天。其实是我。') },
  { name: l('The snorer', 'いびきの人', '打鼾的人'), note: l('Took her ear plugs. The worst thing I ever did.', '奥さんの耳栓を盗った。いちばんの悪事だ。', '拿走了他太太的耳塞。这是我干过最坏的事。') },
  { name: l('The night nurse', '夜勤の看護師', '夜班护士'), note: l('She bandaged my hand and never asked.', '手当てをしてくれた。何もきかずに。', '她给我包过手，什么也没问。') },
  { name: l('Under the roof', '屋根うらの四軒', '屋顶住户'), note: l('The kite was a boy’s. He would be fifty now.', '凧は男の子のだった。もう五十になるはずだ。', '风筝是个男孩的。他现在也该五十了。') },
  { name: l("The gatekeeper's lodge", 'お屋敷の門番', '大宅门房'), note: l('He gave me one bowl too many. I took it all the same.', '飯を大盛りにしてくれた。それでも盗った。', '他多给了我一碗饭，我还是拿了。') },
  { name: l('The great kitchen', 'お屋敷の台所', '大宅厨房'), note: l('A hundred plates, and they counted.', '皿は百枚。ちゃんと数えていた。', '一百只盘子，她们数过。') },
  { name: l('The library', 'お屋敷の書斎', '大宅书房'), note: l('Read them all, in the end. That one is good.', 'けっきょく全部読んだ。二冊目がいい。', '到底都读完了。第二函写得好。') },
  { name: l('The gallery', 'お屋敷の画廊', '大宅画廊'), note: l('Carried it home, and had no wall for it.', '持ち帰ったら、かける壁がなかった。', '扛回家才发现，没有墙挂得下。') },
  { name: l('The storeroom', '倉', '仓库'), note: l('This one I meant to return myself.', 'これは自分で返すつもりだった。', '这一件，本来想自己去还。') },
  { name: l("The master's own house", '師匠の家', '师傅的家'), note: l('The little cloth tiger was in your cradle. That was the one time I took too much.', '布の虎は、おまえの揺りかごにあった。盗りすぎたのは、あの一度だけだ。', '小布老虎是从你摇篮里拿的。只有那一回，我拿得太多了。') },
];
/** What the boy says to himself. */
export const ARI: Line[] = [l('Stealing takes nerve. Returning takes stairs.', '盗むのは度胸、返すのは足腰。', '偷要胆子，还要腿脚。'), l('Good dog. No, you never saw me.', 'よしよし。会ったことは内緒ね。', '乖。没见过我，记住了？'), l('I am a coat stand. I have always been a coat stand.', 'わたしは帽子かけ。むかしから帽子かけ。', '我是衣帽架，一直都是衣帽架。'), l('Lighter by one kettle.', 'やかん一個ぶん、かるい。', '轻了一把水壶。')];
