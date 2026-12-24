// All words, each language written for itself.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('Knock It Through', '壁をひとつ抜けば', '敲掉一堵墙'), tagline: l('Two coins to open a wall. Eight to regret it.', '壊すのは二文。もどすのは八文。', '敲开两文，砌回去八文。'),
  start: l('Hang out the sign', 'のれんを出す', '挂幌子'), back: l('Back', 'もどる', '返回'), go: l('Go on', 'つづける', '接着来'), yes: l('Yes', 'そうする', '好'), no: l('Not yet', 'まだ', '先等等'),
  again: l('Try this month again', 'この月、もういちど', '这个月再来一回'), before: l('Back one more month', 'まえの月へもどる', '退回上个月'), next: l('Turn the page', '帳面をめくる', '翻一页'),
  tapRoom: l('Tap a room for them', '部屋をえらんで', '点一间房给他'), swipe: l('Swipe through the wall', '壁を、すっとなぞって', '顺着墙划一下'), pickGuest: l('Tap a guest first', '先にお客さんをえらんで', '先点一拨客人'), fits: l('Bright frames are free for them', '明るい枠の部屋に、泊まれる', '亮框的房间，他们能住'), dash: l('Knock where the marks are', '印の壁を抜くと、つながる', '有记号的墙，敲开就够大'),
  big: l('Too big. I\'d hear myself think', '広すぎて、落ち着かんね', '太空了，睡不着'), small: l('Too small. Knock a wall?', 'せまいねえ。壁を抜く？', '住不下，敲堵墙？'), 'no-sea': l('We asked for a sea view', '海が見えないと', '说好要看海的'), 'no-stove': l('We asked for a stove', '暖炉がほしいんです', '要有暖炉的'), 'no-bath': l('We asked for the bath floor', 'お風呂のある階が', '要能泡澡的'),
  taken: l('# more nights', 'あと # 泊', '还住 # 晚'), shut: l('The mortar is still wet', '壁が、まだ乾かない', '灰浆还没干'), most: l('Six rooms is the most', '六間まで', '最多打通六间'), same: l('Already one suite', 'もう、つながってる', '已经通了'), poor: l('Not enough coins', '小銭が足りない', '铜板不够'), noWall: l('That one holds up the stairs', 'そこは階段の壁', '那是撑楼梯的墙'), sleeping: l('Somebody is staying there', 'お客さんがいます', '那边住着人呢'),
  put: l('Put the walls back', '壁をもどす', '把墙砌回去'), putText: l('# coins, and nobody can sleep there tonight.', '# 文。今夜は、そこに泊まれません。', '# 文，今晚那里不能住人。'), putOne: l('# coins, ready at once.', '# 文。すぐに泊まれます。', '# 文，马上能住。'),
  out: l('Lamps out', '火を落とす', '歇了'), waiting: l('Somebody at the door still fits. Lamps out anyway?', 'まだ泊まれる人がいます。火を落とす？', '门口还有住得下的客人，真的歇了？'), night: l('# rooms empty tonight', '今夜の空き、# 間', '今晚空 # 间'), left: l('# parties went elsewhere', '# 組、よそへ', '走了 # 拨'),
  day: l('Day #', '# 日', '第 # 天'), ledger: l('Ledger', '帳面', '账本'), need: l('Wanted: #', 'めあて #', '要 #'), tomorrow: l('Tomorrow', 'あした', '明天'), enough: l('The page turns', '帳面を、めくる', '翻一页'), short: l('# short', 'あと # 文', '还差 #'), failed: l('Not quite enough', 'すこし、足りない', '这个月没凑够'), fresh: l('The rooms go back to how they were on the first.', '部屋は、一日の朝にもどります。', '房间回到初一那天的样子。'), earned: l('This month: #', '今月 #', '这个月挣了 #'),
  book: l('Calendar', 'こよみ', '日历'), open: l('Open for the month', 'この月をひらく', '这个月开张'), goOn: l('On with day #', '# 日のつづき', '接着第 # 天'), shop: l('Improvements', '手入れ', '添置'), shelf: l('The shelf behind the counter', '帳場の棚', '柜台后面的架子'), cost: l('# coins', '# 文', '# 文'), have: l('Done', 'できました', '有了'), wrong: l('Not known yet', 'まだ分からない', '还不知道'), biggest: l('Up to # rooms', 'いちばん大きくて # 間', '最大要 # 间'),
  first: l('The old inn', '海べの宿', '海边的老店'), second: l('The inn on the hill', '山の上の宿', '山上的第二家'), own: l('A year of my own', 'じぶんの一年', '自己写一年'), newYear: l('Begin a new year', 'あたらしい年へ', '再开一年'), total: l('One year: #', '一年で #', '这一年 #'), bestYear: l('Best year: #', 'いちばんの年 #', '最好的一年 #'),
  full: l('No vacancy!', '満室御礼', '客满！'), fullText: l('More than 17500 in a year. The board goes up over the door.', '一年で 17500 をこえました。戸口に札を掛けます。', '一年过了 17500，门口挂上“客满”的木牌。'), notFull: l('17500 in a year hangs the board over the door.', '一年で 17500 なら、戸口に「満室御礼」。', '一年到 17500，门口就能挂“客满”。'),
  sign: l('Board on the ferry', '船の看板', '船头的招牌'), signText: l('How many rooms shall a party want tomorrow?', 'あした、何間のお客さんを呼ぶ？', '明天请一拨要几间的来？'), calc: l('Work out the goals', 'めあてを決める', '算出每月要多少'), ownText: l('Tap a month to change who comes.', '月をおすと、来る人がかわる。', '点一个月，换来的客人。'), kept: l('# of 3 good stays', 'いい部屋 # / 3 回', '住得满意 # / 3 回'), gift: l('They left something for you', '置きみやげです', '他们留下一样东西'),
  sigh: l('The sea, again... never mind.', 'また海か……まあ、いい。', '又是海……算了，住吧。'), hint: l('Small rooms are easy to join, dear to part.', '小さい部屋は、いつでもつなげる。', '小间随时能打通，大间拆回去可贵。'),
};
export const MONTH: { name: Line; say: Line }[] = [
  { name: l('January, snowed in', '一月 雪どめ', '一月 雪封路'), say: l('Give me one minute and one wall.', '一分と、壁一枚ください。', '稍等，我去弄掉一堵墙。') }, { name: l('February, exams', '二月 受験', '二月 赶考'), say: l('They all sleep alone. With their books.', 'みんな、ひとり部屋。本といっしょに。', '赶考的都一个人住，抱着书睡。') },
  { name: l('March, tea traders', '三月 茶商人', '三月 茶商'), say: l('The tea gets its own room. I don\'t ask.', 'お茶にも、ひと部屋だそうで。', '茶叶也要单独睡一间，我不问。') }, { name: l('April, blossom', '四月 花の季節', '四月 花季'), say: l('Four parties a day. Choose who stays.', '一日四組。ぜんぶは泊められない。', '一天四拨，挑着留就行。') },
  { name: l('May, weddings', '五月 嫁入り', '五月 迎亲'), say: l('Four rooms! Mind June, though. Rain comes alone.', '四間つづきで！ でも六月の雨は、ひとりで来ます。', '迎亲的要四间！可别忘了六月，躲雨的都是一个人。') }, { name: l('June, rain', '六月 梅雨', '六月 梅雨'), say: l('It was load-bearing. Emotionally.', '大事な壁でした。気持ちの上で。', '那堵墙很重要，主要是感情上。') },
  { name: l('July, bathing', '七月 海びらき', '七月 海水浴'), say: l('One room with the sea is enough for them all.', 'ひと部屋だけでも、海が見えれば。', '一大家子，有一间看得见海就行。') }, { name: l('August, festival', '八月 祭り', '八月 祭典'), say: l('The drummers want five and the bath.', '太鼓の一家は、五間とお風呂。', '打鼓的一家要五间，还要泡澡。') },
  { name: l('September, typhoon', '九月 台風', '九月 台风'), say: l('I can fix that. For eight.', 'もどせますよ。八文で。', '能砌回去，八文。') }, { name: l('October, red leaves', '十月 もみじ', '十月 红叶'), say: l('One, two, three, four. All at once.', '一間、二間、三間、四間。いちどに来ます。', '一间两间三间四间，全都要。') },
  { name: l('November, the players', '十一月 芝居の一座', '十一月 戏班'), say: l('Six rooms. If you hear screaming, it\'s act two.', '六間つづきで。悲鳴がしたら、二幕目です。', '戏班要六间。听见喊救命，那是第二折。') }, { name: l('December, year\'s end', '十二月 年の瀬', '十二月 年关'), say: l('Those who can\'t get home come here.', '帰れない人が、ここへ来ます。', '回不了家的人，都到这儿来。') },
];
export const THING: Record<string, { name: Line; text: Line }> = {
  lantern: { name: l('Lantern at the door', '門のちょうちん', '门口的灯笼'), text: l('Shows who comes tomorrow.', 'あしたの客が見える。', '看得见明天来谁。') }, calendar: { name: l('Longer calendar', '三月ごよみ', '三个月的日历'), text: l('Three months ahead, and the biggest party.', '三か月先と、いちばん大きな組まで。', '看到后面三个月，还写最大要几间。') }, mason: { name: l('Mason in the family', '左官の親せき', '会砌墙的亲家'), text: l('Puts back one wall at a time, dry at once.', '壁を一枚ずつ。すぐ乾く。', '能只砌一堵，当天就干。') },
  board: { name: l('Board on the ferry', '船の看板', '船头的招牌'), text: l('Once a month, choose a party for tomorrow.', '月にいちど、あしたの客を呼べる。', '每月一次，定明天来一拨几间的。') }, second: { name: l('Inn on the hill', '山の上の宿', '山上的第二家'), text: l('Three floors of eight, stairs in the middle.', '八間が三階。まんなかに階段。', '三层八间，中间一道楼梯。') },
};
/** Those who come back: their name, what they say at the door, what they leave behind. */
export const BACK: { name: Line; say: Line; gift: Line }[] = [
  { name: l('Old shipwright', '船大工のじいさん', '老船匠'), say: l('One room. By the stove, if you can.', '一間。暖炉のそばに。', '一间，要靠暖炉的。'), gift: l('A boat that never leaked', '水のもらない舟', '一条不漏水的船') }, { name: l('Shun, tea trader', '茶商の阿順', '茶商阿顺'), say: l('Three: me, the tea, the good tea.', '三間。わたしと、お茶と、いいお茶。', '三间：我、茶叶、好茶叶。'), gift: l('The good teapot', 'いい急須', '好茶壶') },
  { name: l('The painter', '絵かき', '画家'), say: l('Two rooms, and the sea. For the blue.', '二間、海つきで。青がいるんです。', '两间，要看海，我缺蓝色。'), gift: l('The sea, finished at last', 'やっと描けた海', '终于画完的海') }, { name: l('The twin grooms', '双子の花婿', '双胞胎新郎'), say: l('Four rooms. Please don\'t mix us up.', '四間で。まちがえないでくださいね。', '四间，千万别送错房。'), gift: l('One coat each', '上着を一枚ずつ', '一人一件外套') },
  { name: l('The drummers', '太鼓の一家', '鼓手一家'), say: l('Five, and the bath. We are loud when dry.', '五間と、お風呂。乾くとうるさいので。', '五间，能泡澡。我们干着的时候很吵。'), gift: l('The small drum', '小さい太鼓', '小鼓') }, { name: l('Head of the players', '一座の座長', '戏班班主'), say: l('Six rooms. We rehearse the falling.', '六間つづきで。倒れる稽古があるもので。', '六间连着的，我们要练摔跤。'), gift: l('The ghost\'s mask', '幽霊のお面', '演鬼的面具') },
  { name: l('Captain, afraid of the sea', '海がこわい船長', '怕海的船长'), say: l('One room. Not facing the... you know.', '一間。あれの見えないほうで。', '一间，别朝着……那个。'), gift: l('A compass, hardly used', 'あまり使わない羅針盤', '不大用的罗盘') }, { name: l('Old lady', 'おばあさん', '老太太'), say: l('Two rooms side by side. Leave the wall, if you like.', 'となりあう二間ね。壁は、そのままでもいいの。', '挨着的两间。墙，留着也好。'), gift: l('A letter to the inn', '宿への手紙', '写给客栈的信') },
];
export const LADY: { knocked: Line; stood: Line; gone: Line } = {
  knocked: l('She sat all night in the room made of two. “So this is how big it was,” she said. “You have a kind hammer.”', 'ふたつがひとつになった部屋に、朝まで座っていました。「こんなに広かったのね。やさしい金づちだこと。」', '她在打通的房里坐了一夜。“原来有这么大。”她说，“你的锤子心肠好。”'),
  stood: l('At midnight somebody knocked on the wall, softly, three times. She counted. In the next room stood the old shipwright.', '夜中に、壁がそっと鳴りました。三つ。かぞえていたのは、おばあさん。となりにいたのは、船大工のじいさんでした。', '半夜，有人轻轻叩了三下墙。她一下一下数着。隔壁站着的，是老船匠。'),
  gone: l('The old lady did not find two rooms this year. She says she will come again.', 'おばあさんの部屋は、見つかりませんでした。来年また来るそうです。', '老太太这年没住上。她说，明年再来。'),
};
