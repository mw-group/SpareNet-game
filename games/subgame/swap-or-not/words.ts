// Swap or Not, every word in English, Japanese and Chinese.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [string, string, string];
export const pick = (l: Line, lang: Lang): string => l[lang === 'ja' ? 1 : lang === 'zh' ? 2 : 0];

export const WORDS: Record<string, Line> = {
  title: ['Swap\nor Not', 'かえる？\nかえない？', '换，\n还是不换'],
  subtitle: ['One button. The socks will not wait.', 'ボタン一つ。くつ下は待ってくれない。', '只有一个键，袜子可不等人'],
  start: ['Start the dryer', '乾燥機をまわす', '开烘干机'],
  goOn: ['Today\'s load', '今日の荷物へ', '今天这批货'],
  calendar: ['Calendar', 'カレンダー', '日历'],
  help: ['How it works', 'あそびかた', '怎么玩'],
  back: ['Back', 'もどる', '返回'], ok: ['OK', 'わかった', '知道了'], next: ['Next day', 'つぎの日へ', '下一天'], again: ['Same load again', '同じ荷でもう一回', '同一批再来'],
  pause: ['Machine stopped', 'ちょっと停止', '机器先停'], resume: ['Go on', 'つづける', '继续'], restart: ['From this morning', '朝からやりなおす', '从早上重来'], leave: ['To the calendar', 'カレンダーへ', '回日历'],
  tap: ['Tap to swap left and right', 'タップで左右をいれかえ', '按一下，左右对换'],
  tapKeys: ['Space swaps left and right', 'スペースで左右をいれかえ', '按空格，左右对换'],
  two: ['Two at once!', 'いっぺんに二足！', '一下两双！'],
  creak: ['That drawer is creaking', '引き出しがきしんでる', '抽屉吱吱响了'],
  broke: ['Socks on the floor', 'くつ下が床に…', '袜子掉了一地'],
  double: ['Now each counts two', 'ここから一足が二足分', '从现在起，一双算两件'],
  passed: ['Folded and done', 'たたみおわり', '都叠好了'],
  short: ['# short', 'あと#足', '还差 # 件'],
  still: ['They are still in the drawer', '昨日のが引き出しに残ってるよ', '昨天的还在抽屉里'],
  emptied: ['I emptied the drawers for you', '引き出しは空けておいたよ', '抽屉我先替你清空了'],
  look: ['Look at the second pair', '二つ目の組を見て', '看右边第二对'],
  same: ['The same socks, the same order', '同じくつ下が、同じ順番で来る', '同样的袜子，同样的次序'],
  pity: ['You should have swapped here', 'ここは、かえるところだった', '这一下该换的'],
  pityNot: ['You should have left these alone', 'ここは、そのままでよかった', '这一下不该换的'],
  pityAt: ['Pair #', '#組目', '第 # 对'],
  clean: ['Not one swap to regret', 'くやしい一手は、なし', '没有一下可惜的'],
  day: ['Day #', '#日目', '第 # 天'],
  order: ['# pairs wanted today', '今日は#足', '今天要交 # 件'],
  shelf: ['# on the shelf already', '棚にもう#足', '架子上已有 # 件'],
  folded: ['Folded today: #', '今日たたんだ数 #', '今天叠了 # 件'],
  run: ['Longest run: #', 'いちばん長い連続 #', '最长连着 # 下'],
  kept: ['On the shelf: #', '棚にのこる数 #', '架子上留 # 件'],
  record: ['Best run\n#', '最長連続\n#', '最长连着\n# 下'],
  gold: ['Enough without the shelf: a gold day!', '棚にたよらず達成。金の日！', '没靠架子就够了，金格子！'],
  was: ['Your best: #', 'これまでの最高 #', '以前最多 # 件'],
  howGold: ['Gold: enough that day without the shelf', '金の日＝棚の分なしで足りた日', '金格子：没靠架子就够的那天'],
  go: ['Start', 'はじめる', '开机'],
  help1: ['Each pair drops one sock left, one right. One press swaps them. Another press swaps back.', 'くつ下は左右に一つずつ落ちる。押すと左右がいれかわる。もう一度押すともどる。', '一对袜子，左边落一只，右边落一只。按一下左右对换，再按一下换回来。'],
  help2: ['A sock that lands on its twin gets rolled up. The one underneath is on top again.', '同じ柄の上に落ちると、くるっと一足。下にあったくつ下が、また一番上になる。', '落在一样的上面，就卷成一双。压在底下的那只又到了最上面。'],
  help3: ['Roll something with every pair and it becomes a run. From the third on, each counts two.', '続けて丸めると連続になる。三つ目からは、一足が二足分。', '接连几对都卷到，就是连着卷。从第三下起，一双算两件。'],
  help4: ['A drawer holds eight. One more and five fall out, and three pairs go by unused.', '引き出しは八段まで。あふれると五つ落ちて、つぎの三組もむだになる。', '抽屉只有八层。再多就塌，掉出五只，后面三对也白白过去。'],
  help5: ['What is left over stays in the drawers until tomorrow. Bury the right ones today.', 'のこったくつ下は、明日の朝もそのまま。何をのこすかも、うでのうち。', '剩下的单只留到明天早上。今天埋得好，明天一开门就能连着卷。'],
  close: ['Close the shop', '店じまい', '关店'],
};
export const SEASON: Line[] = [['Autumn', '秋', '秋天'], ['Winter', '冬', '冬天'], ['Spring change', '衣がえ', '换季']];
/** The woman of the shop. */
export const KEEPER: Line[] = [
  ['Swap or not. That is the whole job.', 'かえるか、かえないか。仕事はそれだけ。', '换，还是不换，这活儿就这么点事。'],
  ['Look at the third pair, not the first.', '一つ目じゃなくて、三つ目を見て。', '别看第一对，看第三对。'],
  ['Thirty years. I still get one wrong before lunch.', '三十年やっても、昼までに一回はまちがう。', '干了三十年，中午之前还是会错一次。'],
];
export const DAY: Line[] = [
  ['Monday', '月曜日', '星期一'], ['Tuesday', '火曜日', '星期二'], ['A rainy day', '雨の日', '下雨天'], ['After sports day', '運動会のあと', '运动会以后'], ['Hot spring inn', '温泉旅館', '温泉旅馆'], ['Kindergarten', 'ようちえん', '幼儿园'], ['The theatre', '劇団', '剧团'],
  ['Wardrobe day', 'たんすの整理', '收拾衣柜'], ['Climbing club', '山登りの会', '登山队'], ['The twins\' house', 'ふたごの家', '双胞胎的家'], ['The choir', '合唱団', '合唱团'], ['Big clean-up', '大そうじ', '大扫除'], ['The circus', 'サーカス', '马戏团'], ['The last day', '最後の日', '最后一天'],
];
/** Who brings the load: a line for autumn, one for later. */
export const GUEST: [Line, Line][] = [
  [['Only three kinds. An easy Monday.', '三種類だけ。やさしい月曜日です。', '只有三种，星期一轻松点。'], ['Me again. More kinds this time.', 'また来ました。今度は種類が多めです。', '又是我，这回种类多些。']],
  [['Four kinds. The green ones have toes.', '四種類あります。みどりは指つき。', '四种，绿的那种有脚趾头。'], ['I counted them. I lost count.', '数えたんです。途中でわからなくなりました。', '我数过的，数着数着就乱了。']],
  [['Wet boots, wet socks, all of us.', '長ぐつの中まで、みんなびしょぬれ。', '雨鞋里全进了水，一个都没逃掉。'], ['The site is mud again.', '現場がまた、どろだらけで。', '工地又成泥潭了。']],
  [['We came second. The socks came last.', '二位でした。くつ下はビリです。', '我们得了第二，袜子是最后一名。'], ['Practice every day. Sorry about the smell.', '毎日練習なんで、においはごめんなさい。', '天天训练，味道嘛，对不住了。']],
  [['Forty guests, eighty feet, one of me.', 'お客さま四十人、足は八十本、わたしは一人。', '四十位客人，八十只脚，就我一个人。'], ['The bath is full tonight as well.', '今夜もお風呂は満員です。', '今晚澡堂又满了。']],
  [['Nobody knows whose is whose.', 'どれがだれのか、だれも知りません。', '哪只是谁的，没有一个孩子知道。'], ['One of them wore two on one foot.', '片足に二枚はいてた子がいました。', '有个孩子一只脚上套了两只。']],
  [['The king needs his by seven.', '王さまの分は、七時までにおねがいします。', '国王的那双，七点以前要。'], ['Tonight the ghost wears socks.', '今夜のゆうれいは、くつ下をはきます。', '今晚演鬼的那位也要穿袜子。']],
  [['I found these behind the wardrobe.', 'たんすのうらから出てきました。', '都是从衣柜后面翻出来的。'], ['There is always one more behind it.', 'うらには、いつももう一つあるんです。', '后面总还有一只。']],
  [['Two pairs each. The summit is cold.', '一人二足ずつ。てっぺんは寒いので。', '每人穿两双，山顶上冷。'], ['We got lost. The socks did not.', '道にまよいました。くつ下は無事です。', '我们迷了路，袜子倒没丢。']],
  [['We never wear the same. She copies me.', 'おそろいはいや。あの子がまねするの。', '我们才不穿一样的，是她学我。'], ['This one is mine. No, that one.', 'こっちがわたしの。ううん、あっち。', '这只是我的。不对，那只。']],
  [['Six kinds, one for each voice.', '六種類です。声の数だけあります。', '六种，一个声部一种。'], ['Please fold them in tune.', '音をはずさずにたたんでくださいね。', '叠的时候，请别走调。']],
  [['I started with one drawer.', '引き出し一つのつもりだったのよ。', '我本来只想收拾一个抽屉。'], ['Now I have done the neighbour\'s too.', 'おとなりの分まで、かたづけちゃった。', '这回连邻居家的也收拾了。']],
  [['Six colours. We lost the seventh.', '六色あります。七色目はなくしました。', '一共六种，第七种丢了。'], ['The strongman wears the ones with lace.', 'レースのは、力持ちのです。', '带蕾丝边的是大力士的。']],
  [['The last load. Take your time. No, do not.', '最後の荷物です。ごゆっくり。いや、いそいで。', '最后一批了，慢慢来。不，还是快点。'], ['One of mine has been alone for years.', '一つだけ、何年も相手がいないんだ。', '我有一只，单了好多年了。']],
];
export const CIRCUS: Line = ['You folded those faster than he runs.', 'あの人が走るより速かったですよ。', '你叠得比他跑得还快。'];
export const TIP: Line[] = [
  ['Same on same: that is a pair.', '同じ柄に重なれば、一足。', '两只一样的碰到，就卷成一双。'],
  ['Yesterday\'s single socks are waiting for their twins.', '昨日の片方が、相手を待っている。', '昨天剩下的单只，正等着它们的伴。'],
  ['Rolling with every pair pays double from the third.', '続けて丸めると、三つ目から二足分。', '连着卷，从第三下起一双算两件。'],
  ['Two the same in one pair: nothing to decide.', '左右が同じ組は、まよわなくていい。', '一对里两只一样，就不用选。'],
  ['Bury one on purpose, then wait for its twin.', 'わざとうめて、相手を待つ手もある。', '可以先埋一只，等它的伴来。'],
  ['Five kinds now. The dryer slows down a little.', '五種類になる。そのかわり少しゆっくり。', '五种了，机器先慢一点。'],
  ['Which drawer has room? Put the odd ones there.', 'すいている方へ、はんぱを落とす。', '哪边空，单只就放哪边。'],
  ['Above the red line, save the drawer first.', '赤い線をこえたら、まず減らす。', '过了红线，先把抽屉救下来。'],
  ['Almost one pair a second. Decide one ahead.', 'ほぼ一秒に一組。一つ先を決めておく。', '快到一秒一对了，提前想好下一对。'],
  ['Better to break a run than to bury two.', '二つうめるくらいなら、連続を切る。', '宁可断了连着卷，也别压住两只。'],
  ['Six kinds from today.', '今日から六種類。', '从今天起，六种袜子。'],
  ['What do you want on top tomorrow morning?', '明日の朝、一番上にほしいのはどれ？', '明天早上，你想让谁在最上面？'],
  ['The third pair matters more than this one.', '目の前より、三つ目の組が大事。', '第三对比眼前这一对要紧。'],
  ['The fastest day. You know everything already.', '一番速い日。もう全部知っているはず。', '最快的一天，该会的你都会了。'],
];
export const ENDING: Line[][] = [
  [['The drum stands still.', 'ドラムが止まった。', '滚筒停了。'], ['Everyone has warm feet tonight.', '今夜はみんな、足があたたかい。', '今晚，大家的脚都是暖的。'], ['Winter socks come in tomorrow.', '明日からは、冬のくつ下。', '从明天起，来的是冬天的袜子。']],
  [['Snow on the roof, steam in the shop.', '屋根に雪、店の中は湯気。', '屋顶积着雪，店里全是热气。'], ['Not a single cold toe in town.', '町じゅう、つめたい足は一つもない。', '全镇没有一个冻着的脚趾头。'], ['Good night, dryer.', 'おやすみ、乾燥機。', '晚安，烘干机。']],
  [['Thick ones away, thin ones out.', '厚いのをしまって、うすいのを出す。', '厚的收起来，薄的拿出来。'], ['Every sock has found its twin.', 'どのくつ下にも、相手が見つかった。', '每一只袜子都找到了伴。'], ['Well. Every sock but one.', 'まあ、一つをのぞいて。', '嗯，只差一只。']],
];
