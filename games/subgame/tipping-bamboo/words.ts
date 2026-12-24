// Everything that is said, in three languages, each written on its own.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('The Bamboo Tips Over', 'ししおどしの庭', '竹筒一歪'),
  tagline: l('It fills. It tips. It starts again.', 'たまって、かたむいて、また、はじまる。', '接满，一歪，又从头接起。'),
  start: l('Into the garden', '庭へ', '进园子'),
  T: l('Straight', 'まっすぐ', '直筒'), L: l('Swing', 'ゆりかご', '摆筒'), H: l('Stone', '分け石', '分水石'), B: l('Bowl', '石鉢', '石钵'),
  tT: l('Full, it tips everything down.', 'いっぱいになると、ぜんぶ下へ。', '接满就歪，一次全倒给下面。'),
  tL: l('Left, then right, then left.', '左へ、右へ、かわりばんこ。', '一回左，一回右，轮着倒。'),
  tH: l('Halves the pour. The odd spoon goes left.', '半分ずつ。余りの一杯は、左へ。', '一半左一半右，多出来的一勺归左边。'),
  tB: l('It only listens and rings.', '水を受けて、鳴るだけ。', '接住水，响一声。'),
  spoons: l('#', '#杯', '#勺'),
  wish: l('every # s', '#秒に一度', '#秒一回'),
  hurry: l('Hold to hurry', '長押しでいそぐ', '按住，水快些'),
  next: l('To the next ring', '次の音まで', '到下一声'),
  undo: l('Undo', '戻す', '退一步'), remove: l('Take out', '外す', '拆下'),
  early: l('A little early', 'すこし、早い', '早了一点'), late: l('A little late', 'すこし、遅い', '晚了一点'),
  much: l('Too much at once', '一度に、多すぎる', '一回多了点'), less: l('Not quite enough', 'もうすこし、ほしい', '一回少了点'),
  uneven: l('It keeps no even time', '間が、そろわない', '响得不匀'), spare: l('One bowl too many', '鉢が、ひとつ多い', '多了一只钵'),
  sound: l('That\'s the sound', 'この音', '就是这个声音'),
  onward: l('Next corner', '次の角へ', '下一角'), garden: l('Back to the garden', '庭に戻る', '回园子'), stay: l('Listen a while', 'もうすこし聞く', '再听一会儿'),
  full: l('Six pieces are all there is', '部品は六つまで', '最多六节'),
  first: l('Pick a size, then tap the ring under the pipe', '大きさを選んで、竹の下の輪にふれる', '选好勺数，点竹管下面的圈'),
  firstB: l('Now a bowl below it', '次は、下に石鉢を', '下面再放一只石钵'),
  firstC: l('Four spoons, then tip. Now wait and listen', '四杯たまったら、かたむく。あとは、聞くだけ', '四勺，满了就歪。等着听就好'),
  hint: l('A hint', 'ヒント', '提示'), hintText: l('Moss draws one more piece in the sand.', '苔さんが、砂にもうひとつ描いてくれる。', '阿苔在沙上多画一节。'),
  hintMore: l('Draw one more', 'もうひとつ', '再画一节'), hintAll: l('That is the whole drawing.', 'これで全部。', '画完了，就这些。'), shut: l('Close', '閉じる', '好'),
  goods: l('For moss', '苔とひきかえ', '拿青苔换'), moss: l('Moss #', '苔 #', '青苔 #'), perMin: l('# a minute', '一分に #', '一分钟 #'),
  change: l('#', '#', '#'), on: l('On', 'つける', '用上'), off: l('Off', 'はずす', '收起'), used: l('In use', '使用中', '用着'), yours: l('Yours', '手に入れた', '有了'),
  back: l('The moss grew while you were out', '留守のあいだに、苔がのびた', '你不在，青苔长了'),
  tea: l('Tea room', '茶室', '茶室'), free: l('Free garden', '自由の庭', '自由园子'), day: l('Today\'s wish', '今日の札', '今日一牌'),
  summer: l('Summer', '夏', '夏天'), maple: l('Autumn', '秋', '秋天'), snow: l('Winter', '冬', '冬天'), night: l('Night', '夜', '晚上'), noon: l('Daylight', '昼', '白天'),
  together: l('All together, every twelve minutes', '十二分にいちど、みんなで', '十二分钟一回，都到齐'),
  stone: l('Behind the stone at the source: "the one sound where all are there."', '源の石の裏に「みながそろう、ひとつの音」。', '源头那块石头背后写着：“都到齐的那一声。”'),
  gathered: l('All twenty-four. Thirty-eight bowls.', '二十四、ぜんぶ。鉢は三十八。', '二十四角都到了，三十八只钵。'),
  dayDone: l('Boards kept: #', '集めた札 #', '收下的木牌 #'), dayAgain: l('A new board hangs here tomorrow.', '明日は、新しい札がかかる。', '明天会挂上新的木牌。'),
  freeNote: l('Two pipes. No wishes. Whatever you like to hear.', '竹は二本。願いはなし。好きな音を。', '两股水，没有愿望，你想听什么就接什么。'),
  freeOne: l('No wishes here. Whatever you like to hear.', '願いはなし。好きな音を。', '这里没有愿望，你想听什么就接什么。'),
  pipe1: l('First pipe', '一本目', '第一根竹管'), pipe2: l('Second pipe', '二本目', '第二根竹管'),
  locked: l('Finish an open corner first', '先に、あいている角を', '先接好开着的那几角'),
  plans: l('Plans', '図面', '图纸'), dayWish: l('The board changes every day. The way it hangs, it can be done.', '札は毎日かわる。かかっているなら、かならずできる。', '木牌每天换。挂出来的，都接得出。'),
  plan: l('Drawing #', '図 #', '图纸 #'), keep: l('Keep this one', 'これを残す', '记下现在的'), put: l('Lay it out', 'これに替える', '换成这张'), blank: l('Empty', '空き', '空着'),
  note: l('Tone', '音', '音'), pad: l('Moss pad', '苔しき', '垫青苔'),
  average: l('# a min', '毎分#', '每分#'), photo: l('Photo', '写真', '拍一张'),
  leave: l('Clear all', '全部外す', '全拆掉'), sure: l('Take everything apart?', '全部、外しますか。', '全拆掉吗？'), yes: l('Take apart', '外す', '拆掉'), no: l('Leave it', 'やめる', '不拆'),
};

export interface Corner { name: Line; wish: Line }
const c = (name: Line, wish: Line): Corner => ({ name: name, wish: wish });
export const CORNERS: Corner[] = [
  c(l('The gate', '門口', '门口'), l('One steady sound, so I know somebody is home.', '誰かいるとわかる、ひとつの音を。', '来个稳稳的声音，让我知道家里有人。')),
  c(l('The steps', '石段', '台阶'), l('Left foot, right foot. I climb slowly now.', '右足、左足。近ごろ、ゆっくり上るので。', '左脚一声，右脚一声。我现在上得慢。')),
  c(l('The basin', '手水鉢', '洗手的地方'), l('Two small ones together, like clapping hands.', '手をたたくように、小さくふたつ。', '小小的两声一起，像拍手。')),
  c(l('Under the plum', '梅の下', '梅树下'), l('One pours a little more. They are not twins.', '片方が、すこし多め。双子ではないので。', '一只多一点，一只少一点，又不是双胞胎。')),
  c(l('The well', '井戸ばた', '井边'), l('Sixteen seconds. That\'s how long I can lie still.', '十六秒。じっとしていられるのは、そのくらい。', '十六秒，我最多能躺这么久不翻身。')),
  c(l('Bamboo fence', '竹垣', '竹篱'), l('Don, don, and the little drum in between.', 'ドン、ドン。あいだに小さいのを、かわるがわる。', '咚、咚，中间换着来两只小鼓。')),
  c(l('Stone bridge', '石橋', '石桥'), l('Nine. There is no nine in the shed. Good luck.', '九。物置に九の筒はないよ。がんばって。', '要九勺。棚子里没有九勺的筒，你看着办。')),
  c(l('Across the bridge', '橋の向こう', '桥那头'), l('Three bowls from one pour, all different.', 'ひとすじの水で三つ。みんな違う音で。', '一处水，三只钵，个个不一样。')),
  c(l('The tea bush', '茶の木', '茶树'), l('One is quick. One takes its time over the leaves.', 'ひとつは早く、ひとつはお茶を蒸らすくらい。', '一只快，一只慢得够闷一壶茶。')),
  c(l('Frog pond', '蛙の池', '蛙池'), l('A frog every three seconds. The big one every twelve.', '三秒ごとに小さい蛙。十二秒に、親分。', '小蛙三秒叫一声，大的那只十二秒。')),
  c(l('Under the pine', '松の下', '松下'), l('Give me the low one. I still get the low ones.', '低いのがいい。低いのなら、まだ聞こえる。', '给我那只最低的，低的我还听得见。')),
  c(l('The pavilion', '東屋', '亭子'), l('Four of us used to sit here.', '昔は四人で、ここに座った。', '从前我们四个人坐在这里。')),
  c(l('Open ground', '空き地', '空地'), l('Ten, please. It will look wrong until it is right.', '十で。まちがいに見えて、それで合ってる。', '十勺。看着像错的时候，就对了。')),
  c(l('The orchids', '蘭', '兰花'), l('Orchids drink one drop at a time.', '蘭は、一滴ずつ飲む。', '兰花一口一口地喝。')),
  c(l('By the fall', '滝のそば', '瀑布边'), l('Slower. Slower. There.', 'もっと、ゆっくり。……そこ。', '再慢点，再慢点，好。')),
  c(l('Moss court', '苔庭', '苔庭'), l('Three drums. The biggest is allowed to be late.', '太鼓が三つ。いちばん大きいのは、遅れていい。', '三面鼓，最大的那面可以晚点来。')),
  c(l('Moon gate', '月の門', '月门'), l('Something for the ears, something for the knees, something for the bench.', '耳にひとつ、ひざにひとつ、長椅子にひとつ。', '一声给耳朵，一声给膝盖，一声给长椅。')),
  c(l('Dry garden', '枯山水', '枯山水'), l('Two of them so slow that I forget them.', '忘れたころに鳴るのを、ふたつ。', '要两只慢到我都忘了的。')),
  c(l('The eaves', '軒下', '屋檐'), l('Like rain after the rain has stopped.', '雨があがった、そのあとの雨みたいに。', '像雨停了以后，屋檐还在下。')),
  c(l('Long corridor', '長い廊下', '长廊'), l('One of me walking, four of them following.', '私がひとり歩く。うしろから、四人。', '我一个人走，后面跟着四个。')),
  c(l('Maple hollow', 'もみじ谷', '红叶谷'), l('Start from the biggest. Everything else falls from it.', 'いちばん大きいのから。あとは、そこから散る。', '先看最大的那只，别的都从它那里落下来。')),
  c(l('Snow window', '雪見窓', '雪见窗'), l('Forty-eight seconds. By then the oven is warm.', '四十八秒。そのころには、窯があたたまる。', '四十八秒，那时候炉子就热了。')),
  c(l('Behind the hill', '裏山', '后山'), l('I want to wait so long that I stop waiting.', '待っていることを、忘れるくらい待ちたい。', '我想等很久，久到忘了在等。')),
  c(l('The source', '源', '源头'), l('Two minutes. The longest breath in the garden.', '二分。この庭で、いちばん長い息。', '两分钟，整座园子最长的一口气。')),
];

export const GOOD: Record<string, { name: Line; text: Line }> = {
  sand: { name: l('Sand tray', '砂の盤', '沙盘'), text: l('Draws the last eight rings of every bowl.', '鉢ごとに、さいごの八回を点で描く。', '每只钵最近八回响声，画成点子。') },
  pad: { name: l('Moss pad', '苔しき', '青苔垫'), text: l('Tap a bowl to lay it in: it sounds an octave lower.', '鉢にふれて敷くと、一オクターブ低く鳴る。', '点一只钵铺上，声音低八度。') },
  book: { name: l('Water ledger', '水の帳面', '水账'), text: l('Writes the spoons a minute beside every run.', '水の道ごとに、一分に何杯かを書く。', '每条水路旁写着一分钟几勺。') },
  koi: { name: l('Carp', '錦鯉', '锦鲤'), text: l('Two of them. They turn when the slowest bowl rings.', '二匹。いちばん遅い鉢が鳴ると、向きを変える。', '两条，听见最慢的那只钵就转身。') },
  plan: { name: l('Drawings', '図面', '图纸'), text: l('Keeps three layouts for every corner.', '角ごとに、三つの組み方を残せる。', '每一角记下三种接法，随时换回来。') },
  lamp: { name: l('Stone lantern', '石灯籠', '石灯笼'), text: l('The garden gets an evening, with crickets.', '庭に夜が来る。虫の声も。', '园子有了晚上，还有虫叫。') },
  notes: { name: l('Nine singing stones', '九つの鳴り石', '九块鸣石'), text: l('Tap a bowl to choose its tone.', '鉢にふれると、音を選べる。', '点一只钵，给它选一个音。') },
  maple: { name: l('Maples', 'もみじ', '红叶'), text: l('Autumn.', '秋が来る。', '秋天。') },
  pipe: { name: l('Second pipe', '二本目の竹', '第二根竹管'), text: l('More water for the free garden.', '自由の庭に、水をもうひとすじ。', '自由园子里多一股水。') },
  snow: { name: l('Snow', '雪', '雪'), text: l('Winter. The water is softer, the bamboo brighter.', '冬。水は静かに、竹は高く鳴る。', '冬天，水声小了，竹声脆了。') },
  chairs: { name: l('Two chairs', '椅子ふたつ', '两把椅子'), text: l('Those who wrote the wishes come and sit.', '札を書いた人たちが、座りに来る。', '写愿望的客人会来坐坐。') },
  tea: { name: l('Tea room', '茶室', '茶室'), text: l('The whole garden from inside, through paper doors.', '障子ごしに、庭ぜんぶを。', '坐在里面，隔着纸门听全园。') },
};
/** Moss, who looks after the garden. */
export const KEEPER: Line[] = [
  l('Don\'t hurry it. It can\'t hear you.', '急かしても、水は聞いてないよ。', '催它没用，它听不见。'),
  l('Three and three and three is nine. The pot was only for eight.', '三と三と三で九。筒は八なんだがね。', '三勺三勺又三勺，九。筒子可只有八。'),
  l('I sweep on Tuesdays. The rest is the water.', '掃くのは火曜だけ。あとは水がやる。', '我礼拜二扫一回，别的都是水干的。'),
  l('Look at the slowest bowl first. What stands before it?', 'いちばん遅い鉢から見るといい。その前に、何がある。', '先看最慢的那只钵，想想它前面是什么。'),
  l('Spoons over seconds. Added up, always one. Nothing gets lost.', '杯を秒で割って、足すといつも一。水はなくならない。', '勺数除以秒数，加起来总是一，水丢不了。'),
  l('A swing makes both sides twice as slow.', 'ゆりかごは、両方を倍ゆっくりにする。', '摆一下，两边都慢一倍。'),
];
/** The baker who cannot sleep, the child with the drum, the old gardener. */
export const GUESTS: Line[][] = [
  [l('I missed the bread today. I was asleep.', '今日は寝坊して、パンがないんだ。', '今天没有面包，我睡过头了。'), l('Slower. Slower. There.', 'もっと、ゆっくり。……そこ。', '再慢点，再慢点，好。'), l('I counted to eleven. Then it was morning.', '十一まで数えた。そしたら、朝だった。', '我数到十一，然后天就亮了。')],
  [l('The big one waits. I can\'t do that yet.', '大きいのは、待てるんだ。ぼくは、まだ無理。', '大的那只会等，我还不会。'), l('My teacher says: listen to the hole in the middle.', '先生が言ってた。あいだの、何もないところを聞けって。', '老师说，要听中间没有声音的地方。'), l('Did you hear? Those two came down together!', '聞いた？ 今の、ふたつ一緒だった！', '听见没？那两只一起落的！')],
  [l('I feel it in the bench.', '長椅子に、ひびくんだ。', '坐在椅子上，屁股能觉出来。'), l('Is it raining, or is it yours?', '雨かい、それとも、あんたのかい。', '是下雨，还是你接的？'), l('We planted that pine when it was as long as my arm.', 'あの松は、腕の長さのころに植えた。', '那棵松是我种的，那会儿才一条胳膊长。')],
];
