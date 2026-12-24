// Every word of the game: English, Japanese, Chinese, each written for itself.
import type { T } from './kit';

export const say = (text: T, lang: number, ...values: (string | number)[]): string => values.reduce<string>((s, v) => s.replace('#', String(v)), text[lang]);

export const HOUSES: T[] = [
  ['Bakery', 'パン屋', '面包店'], ['Post office', '郵便局', '邮局'], ['Bathhouse', '銭湯', '澡堂'],
  ['Station', '駅', '车站'], ['Market', '市場', '菜市场'], ['School', '学校', '学校'],
  ['Pier', '桟橋', '码头'], ['Clock tower', '時計台', '钟楼'], ['Water tower', '給水塔', '水塔'],
];
export const QUARTERS: T[] = [
  ['Bridge End', '橋のたもと', '桥头'], ['Old Street', '旧道', '老街'], ['Station', '駅前', '火车站'], ['Market', '市場', '菜市场'],
  ['School', '学校前', '学校'], ['Harbour', '港', '码头'], ['Hot Springs', '湯の町', '温泉街'], ['New Town', '新市街', '新城'], ['Blank sheet', '白紙', '白纸'],
];

export const W: Record<string, T> = {
  title: ['Fewer Roads,\nPlease', '道をへらす人', '越修越堵'],
  intro: ['The mayor keeps building roads. The traffic keeps getting worse. All you have is a road sign or two.', '町長は道を増やす。渋滞もふえる。あなたの手には、通行止めの札だけ。', '镇长一直修路，路一直更堵。你手里只有封路牌。'],
  start: ['Take the job', '引き受ける', '上任'], go: ['Go on', 'つづける', '接着管'], maps: ['All maps', '地図をえらぶ', '选一张图'], blank: ['Blank sheet', '白紙の地図', '白纸图'],
  how: ['How it works', 'しくみ', '怎么回事'],
  average: ['minutes home', '平均 何分', '平均几分钟'], minutes: ['# min', '#分', '#分'], lastYear: ['Last year #', '去年は #分', '去年 #分'], day: ['Day #', '#日目', '第#天'],
  try: ['Try it for a day', '一日ためす', '试一天'], faster: ['Hurry', '早送り', '快一点'],
  signs: ['signs', '札', '牌子'],
  first: ['Everyone takes the shortcut. Take it away: tap that road.', 'みんな近道を通る。その道にふれて、通行止めに。', '大家都抄那条近路。点一下，把它封上。'],
  firstKeys: ['Everyone takes the shortcut. Click that road, or choose it with the arrow keys and press Space.', 'みんな近道を通る。その道をクリック、または矢印キーでえらんでスペース。', '大家都抄那条近路。点一下那条路，或者用方向键选中，按空格封上。'],
  firstPad: ['Everyone takes the shortcut. Choose that road with the stick and press A.', 'みんな近道を通る。スティックでその道をえらんで、Aボタン。', '大家都抄那条近路。用摇杆选中那条路，按 A 封上。'],
  ready: ['The sign is up. Now see what a day brings.', '札が立った。さあ、一日ためしてみよう。', '牌子立好了。试一天看看。'],
  hold: ['Hold a road to see its minutes.', '道を長押しすると、何分かかるか見える。', '按住一条路，看它要走几分钟。'],
  narrow: ['Thin roads slow down with every car. Broad ones never do.', '細い道は車がふえると遅くなる。広い道は、いつでも同じ。', '细的路，车越多越慢。宽的路，再多车也一样。'],
  two: ['Two signs from here on. One alone may do nothing.', 'ここからは札が二枚。一枚だけでは変わらないことも。', '从这儿起有两块牌。只用一块，可能一点变化也没有。'],
  colours: ['Two crowds, two colours. The eye button shows who drives where.', '車は二組、色も二つ。目のボタンで、だれがどこを通るか見える。', '两拨车，两种颜色。按眼睛，看哪拨走哪儿。'],
  newPaper: ['New on your desk: yesterday’s paper. It lists what you have tried.', '机に届いた：昨日の新聞。ためした札が全部のっている。', '桌上多了一份昨天的报纸，试过的都登在上面。'],
  newChalk: ['New on your desk: chalk. Ring two roads first, think, then put up signs.', '机に届いた：チョーク。先に道を丸でかこんで、考えてから札を。', '桌上多了一截粉笔。先在路上画圈，想好了再封。'],
  newGlass: ['New on your desk: a telescope. Every road now shows its minutes.', '机に届いた：望遠鏡。どの道も、何分かかるか見えるように。', '桌上多了一架望远镜，每条路要几分钟都看得见了。'],
  three: ['Three crowds now, some of them head-on.', '車は三組。正面から来るのもいる。', '三拨车了，还有对着开的。'],
  noMore: ['No sign left. Tap a closed road to take one back.', '札はもうない。閉めた道にふれると、取りもどせる。', '牌子用完了。点一下封着的路，把牌子拿回来。'],
  stranded: ['And how do I get home?', 'それじゃ、どうやって帰るんだ？', '那我怎么回家？'],
  same: ['Not a minute saved. They all moved to the next shortcut.', '一分も変わらない。みんな、となりの近道へ移っただけ。', '一分钟也没省。大家都挪到旁边那条近路上去了。'],
  sameOne: ['One closed road changed nothing. Two might.', '一本では変わらない。二本なら、わからない。', '封一条没变化，封两条就不一定了。'],
  worse: ['Worse. That road was doing some good.', '遅くなった。あの道は役に立っていたらしい。', '更慢了。原来那条路是有用的。'],
  better: ['Quieter, but not enough. Move a sign?', '少し静か。でも足りない。札を動かす？', '静了一点，还不够。换个地方？'],
  noSign: ['Same signs as yesterday, same jam as yesterday.', '昨日と同じ札なら、昨日と同じ渋滞。', '牌子跟昨天一样，堵得也跟昨天一样。'],
  clue1: ['The road from # to #? I never take it.', '#と#の間の道？ あそこは通らんね。', '#到#那条？我从来不走。'],
  clue2: ['While you are at it: # to #. That one, too.', 'ついでに言うと、#と#の間も、いらん。', '顺便说一句，#到#那条也用不着。'],
  passed: ['# minutes sooner', '#分早い帰宅', '早到家 # 分钟'], why: ['Nobody knows why.', '理由は、だれも知らない。', '没人知道为什么。'],
  took: ['Day #', '#日目に解決', '第#天解决'], alone: ['Found by yourself', '自力で見つけた', '自己找到的'], told: ['With a word from the old driver', '古株のひとことで', '老司机提了一句'],
  before: ['Before', '前', '原来'], after: ['Now', '今', '现在'],
  next: ['Next map', '次の地図', '下一张'], again: ['Same map again', 'もう一度', '再走一遍'], look: ['Look at the roads', '道をながめる', '看看路'], back: ['Back', 'もどる', '返回'], resume: ['Go on', 'つづける', '继续'],
  reset: ['Start this map over', 'この地図をはじめから', '这张图重来'], toMaps: ['To all maps', '地図の一覧へ', '回到选图'], pause: ['A short break', 'ひとやすみ', '歇一会儿'],
  paperName: ['The Roundabout', '町かど新聞', '街角日报'], tried: ['Tried so far', 'ためした札', '试过的'], none: ['Nothing tried yet.', 'まだ何もためしていない。', '还没有试过。'], openAll: ['nothing closed', '札なし', '都没封'],
  drives: ['# → #   # cars', '#→# 車#台ぶん', '#→#　#份车'],
  equal: ['All ways they use take the same time. That is why nobody changes.', '使われている道は、どれも同じ分数。だから、だれも変えない。', '有人走的几条路一样久，所以没有人想换。'],
  oneWay: ['One way for all of them. No other is quicker.', '全員が同じ道。ほかの道は、もっと遅い。', '他们全走这一条，别的路都不更快。'],
  empty: ['unused', '通る車なし', '没人走'],
  nowCars: ['# cars · # min', '車# · #分', '#份车 · #分'], ifEmpty: ['empty: # min', '空いていれば #分', '空的时候 #分'], closed: ['closed', '通行止め', '封着'],
  done: ['# of 24 calm · # found by yourself', '24枚中 #枚が静か・自力 #枚', '24 张里管好 # 张，自己找到 # 张'],
  finished: ['Twenty-four quiet evenings', '二十四の静かな夕方', '二十四个安静的傍晚'],
  finishedText: ['You have built nothing. The town has never been so quick. The mayor has opened a bench in your honour.', 'あなたは何ひとつ建てなかった。町は今までで一番速い。町長は、あなたのためにベンチを開通させた。', '你什么也没建，全城却从来没有这样快过。镇长为你开通了一张长椅。'],
  paperMap: ['A blank sheet of map is waiting on your desk.', '机の上に、白紙の地図が一枚。', '桌上多了一张白纸地图。'],
  // The blank sheet.
  drawHint: ['Tap a house, then a neighbour: a road.', '家にふれて、となりの家にふれる。道ができる。', '点一座房子，再点旁边一座，就有一条路。'],
  carHint: ['Tap where they start, then where they go.', '出発する家、行き先の家の順にふれる。', '先点从哪儿出发，再点去哪儿。'],
  rubHint: ['Tap a road or a crowd to rub it out.', '消したい道や車の札にふれる。', '点一条路，或者一拨车，擦掉。'],
  lane: ['Narrow', '細い道', '窄路'], broad: ['Broad', '広い道', '宽路'], crowd: ['Cars', '車', '车'], rub: ['Rub out', '消す', '擦掉'], reckon: ['Work it out', '計算する', '算一算'],
  tapRoad: ['Tap a road again to change its minutes.', 'もう一度道にふれると、分数が変わる。', '再点一下路，换它的分钟数。'],
  tooFar: ['Only neighbours can be joined.', 'となり同士しか、つなげない。', '只能连相邻的两座。'], full: ['Three crowds are enough for one town.', '車は三組まで。', '一座镇子三拨车就够了。'],
  noWay: ['Somebody cannot get there. Draw another road.', 'たどり着けない車がある。道を足そう。', '有人到不了，再画一条路。'], noCars: ['A town without cars needs no signs. Add some.', '車のない町に札はいらない。車を足そう。', '没有车的镇子用不着牌子，放点车。'],
  honest: ['An honest town: closing any road only makes it slower.', '正直な町。どの道を閉めても遅くなるだけ。', '一座老实的镇子，封哪条都只会更慢。'],
  gain1: ['Close one road and everybody is # minutes quicker.', '一本閉めれば、みんなが#分早く着く。', '封掉一条，人人快 # 分钟。'],
  gain2: ['One closed road does nothing. Two make it # minutes quicker!', '一本では何も変わらない。二本なら #分早い！', '单封一条没有用，封两条就快 # 分钟！'],
  gain12: ['One sign saves # minutes, two signs #.', '札一枚で#分、二枚で#分早くなる。', '一块牌快 # 分钟，两块牌快 # 分钟。'],
  play: ['Play this map', 'この地図であそぶ', '玩这张图'], edit: ['Back to drawing', '描きなおす', '回去改'], clear: ['New sheet', '新しい紙', '换张白纸'],
  showIt: ['Show me where', 'どの道か見る', '看是哪几条'],
};

/** The mayor at the ribbon of each quarter, and when it has been calmed. */
export const MAYOR: { open: T; pass: T }[] = [
  { open: ['A new road! I cut that ribbon this morning.', '新しい道だ！ けさ、テープを切ったばかりだぞ。', '新路！我今天早上才剪的彩。'], pass: ['You closed my road, and it got quicker? The clock must be broken.', '私の道を閉めたら速くなった？ 時計がこわれたな。', '封了我的路，反而快了？一定是钟坏了。'] },
  { open: ['If one bridge is slow, two bridges are... why are you shaking your head?', '橋が一本で遅いなら、二本あれば……なぜ首を振る？', '一座桥慢，那两座桥就……你摇头干什么？'], pass: ['Hm. Then let us call the sign a new kind of road.', 'ふむ。では、札も新しい種類の道ということに。', '嗯。那就说牌子也是一种新路吧。'] },
  { open: ['Trains, buses, and now a road for everyone who dislikes both!', '電車、バス、そして両方きらいな人のための道！', '有火车，有公交，再给两样都不爱坐的人修条路！'], pass: ['My mother was home in time for supper. She asked who did it. I said I did.', '母が夕食に間に合った。だれのおかげか聞かれて、私だと言っておいた。', '我母亲赶上晚饭了。她问是谁的功劳，我说是我。'] },
  { open: ['Two roads this time. Twice the ribbon!', '今度は二本。テープも二倍だ！', '这次两条！彩带也是两倍！'], pass: ['Two signs. Twice the... no, I have nothing.', '札が二枚。二倍の……いや、何も出てこない。', '两块牌子，两倍的……算了，我想不出来。'] },
  { open: ['The children asked for a playground. I heard “road”.', '子どもたちの頼みは遊び場。私には「道」と聞こえた。', '孩子们想要操场，我听成了“马路”。'], pass: ['The children are playing on it. Leave them.', '子どもがそこで遊んでいる。そのままにしておこう。', '孩子们在那条路上玩呢，由他们去。'] },
  { open: ['From the harbour to everywhere, by way of everywhere!', '港からどこへでも、どこを通っても！', '从码头通到哪儿都行，经过哪儿都行！'], pass: ['The fishermen thank me. I took off my hat and said nothing.', '漁師たちに礼を言われた。帽子をとって、黙っておいた。', '渔夫们来谢我，我摘下帽子，什么也没说。'] },
  { open: ['People come here to rest. I gave them something to do.', 'ここへは休みに来る。だから、することを作ってやった。', '大家来这儿歇着，我给他们找了点事做。'], pass: ['It is so quiet that I can hear the water. I had forgotten we have water.', '静かで、湯の音がする。湯の町だったな、そういえば。', '静得听见水声。我都忘了这儿是温泉。'] },
  { open: ['All new! Eleven roads, and room for a twelfth.', 'すべて新品！ 道が十一本、十二本目の場所もある。', '全是新的！十一条路，还留了第十二条的地方。'], pass: ['Fine. I will open something else. A bench.', 'わかった。別のものを開通させよう。ベンチだ。', '好吧，我去开通点别的。一张长椅。'] },
];

/** One driver for each map, when he is home early. */
export const DRIVERS: T[] = [
  ['My ice arrived as ice today. It’s my driving, you know.', '今日は、氷が氷のまま着いた。運転がうまいんでね。', '今天的冰，到的时候还是冰。那是我开得好。'],
  ['I was early for school. My son hid behind a tree.', '学校に早く着いたら、息子が木のかげに隠れた。', '接孩子去早了，他躲到树后面去了。'],
  ['Signs? I never read signs. I just drive better on Tuesdays.', '札？ 読んだことないな。火曜は調子がいいんだ。', '牌子？我从来不看。我星期二开得特别好。'],
  ['Thirty years, one road. The others come and go.', '三十年、道は一本。まわりが来たり、去ったりだ。', '三十年，一条路，他们来来去去。'],
  ['The cello didn’t hit its head once.', 'チェロが一度も頭をぶつけなかった。', '大提琴一路上一次头也没碰着。'],
  ['I had time to park properly. I didn’t know how.', 'きちんと停める時間があった。停め方を知らなかった。', '有时间好好停车了，才发现我不会。'],
  ['The soup is still warm. I drove with one hand on the lid.', 'スープがまだ温かい。片手でふたを押さえて来たのに。', '汤还是热的，我一只手按着锅盖开来的。'],
  ['Forty letters, forty letterboxes, and the sun still up.', '手紙が四十通、郵便受けも四十。まだ日が高い。', '四十封信，四十个信箱，太阳还没下山。'],
  ['I sang the whole song. Usually I only get to sing it nine times.', '歌を一曲うたい終えた。いつもは九回うたうのに。', '到家刚好唱完一首。平时要唱九遍。'],
  ['Everybody drove as well as I do today. It’s about time.', '今日はみんな、私くらい上手だった。やっとね。', '今天人人都开得跟我一样好，也该学会了。'],
  ['The melons rolled left, the melons rolled right. That was all.', 'スイカが左にころり、右にころり。それだけだった。', '西瓜往左滚一下，往右滚一下，就到了。'],
  ['Home before the dog had chewed the second shoe.', '犬が二つ目の靴をかじる前に帰れた。', '狗还没咬第二只鞋，我就到家了。'],
  ['I have found a secret way. Please tell no one. Everybody is on it.', '秘密の道を見つけた。だれにも内緒。みんな通ってるけど。', '我找到一条秘密的路，别告诉别人。不过大家都在上面。'],
  ['Did I miss a road? I feel as if I missed a road.', '道を一本、通りそこねた？ そんな気がする。', '我是不是漏走了一条路？总觉得少了点什么。'],
  ['The cake has all three floors!', 'ケーキが三段とも無事だ！', '蛋糕三层都在！'],
  ['I put the horn away. It is in the glove box, with the map.', 'クラクションはしまった。地図といっしょに、箱の中だ。', '喇叭用不上了，跟地图一起收进抽屉里。'],
  ['Eleven minutes of silence. I heard myself think. It was mostly about lunch.', '十一分の静けさ。自分の考えが聞こえた。ほぼ昼めしのことだった。', '安静了十一分钟，听见自己在想事，想的都是午饭。'],
  ['The fish was so fresh it waved.', '魚がいきいきして、手を振ってきた。', '鱼新鲜得还跟我打招呼呢。'],
  ['We stood three hours building that road. Closed it in one minute. Good work, all of it.', 'あの道は三時間立ちっぱなしで作った。閉めるのは一分。どっちも良い仕事だ。', '那条路我们站着修了好久，封它只用一分钟。两样都是好活儿。'],
  ['By my reckoning this is impossible. I have checked it twice.', '計算では、ありえない。二度たしかめた。', '照我算，这不可能。我验算了两遍。'],
  ['I told the fellow in front to go faster. He heard me!', '前の車に、もっと速くと言ったら、通じたよ！', '我叫前面那位开快点，他听见了！'],
  ['The balloons are all still here. Even the giraffe.', '風船がぜんぶ残ってる。キリンまで。', '气球一个没跑，连长颈鹿那个都在。'],
  ['I drive the way I was taught: where the others are not.', '教わったとおりに走るだけ。人のいない方へ。', '我照师父教的开：别人不去哪儿，我去哪儿。'],
  ['I drove home myself today. Nobody waved. Everybody was already home.', '今日は自分で運転して帰った。だれも手を振らない。みんな、もう家にいた。', '今天我自己开车回家，没有人挥手。大家早都到家了。'],
];

export const HOW: T[] = [
  ['Every car takes the road that is quickest for itself. That sounds clever.', 'どの車も、自分に一番速い道をえらぶ。かしこそうに聞こえる。', '每辆车都挑对自己最快的路，听着很聪明。'],
  ['But a shortcut can lead two crowds onto the same narrow road. Then everyone is slow, and nobody gains by changing alone.', 'でも近道は、二組の車を同じ細い道に集めてしまう。全員が遅いのに、一人だけ変えても得をしない。', '可是一条近路会把两拨车引到同一条窄路上。大家都慢，单独一个人换路又占不到便宜。'],
  ['Take the shortcut away, and they spread out. This is no trick of the game: it has happened in real cities.', '近道をなくすと、車は散らばる。ゲームの作り話ではない。本物の町でも起きたこと。', '拿掉近路，车就散开了。这不是游戏编的，真的城市里也有过。'],
];
