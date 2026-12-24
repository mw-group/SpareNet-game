// Forty-Eight Drawers: what the shop says. The things themselves speak in goods.ts.
import type { Ctx } from '../../../engine/api/core';
import type { Who } from './goods';
import type { Tool } from './shop';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((t, v, i) => t.replace('#' + (i + 1), String(v)), l[lang]);

export const TITLE: Record<Lang, string[]> = { en: ['Forty-', 'Eight', 'Draw', 'ers'], ja: ['四十八', 'の', 'ひき', 'だし'], zh: ['四', '十', '八', '个', '抽', '屉'] };
export const T = {
  under: w('Put everything wherever you like. Then remember where you like things.', 'どこにしまってもいい。\n自分のくせさえ、わすれなければ。', '爱放哪儿就放哪儿，只要你还记得自己的脾气。'),
  start: w('Open the shop', '店をあける', '开门'), book: w('Calendar', 'こよみ', '日历'), help: w('How it works', 'あそびかた', '怎么玩'), store: w('For the shop', '店のもの', '店里添点什么'), friend: w('A friend looks', 'ともだちの番', '让朋友来找'),
  plan: w('#1 customers  ·  #2 coins to make', 'お客 #1人  ·  めやす #2枚', '#1 位客人  ·  要收 #2 个铜板'),
  day: w('Day #1', '#1日目', '第 #1 天'), any: w('Any drawer will do. It\'s your shop', 'どのひきだしでもどうぞ。あなたの店です', '哪一格都行，店是你的'), take: w('Tap a new one again to take it back', '今日の品は、もういちど押すと取りだせる', '今天刚放的，再点一下能拿出来'), full: w('Something lives there already', 'そこは、もう先客がいる', '那格已经有东西了'),
  where: w('Where did you put it?', 'どこにしまったっけ？', '你放在哪儿了？'), lent: w('#1 borrowed: #2', '#1に貸し出し中：#2', '#1借走了#2'), back: w('Thank you! Where does it go?', 'ありがとう。これ、どこの？', '还给你，谢谢。放回哪格？'), no: w('Another time, then', 'また来るよ', '那我下回再来'), thanks: w('That\'s the one!', 'これこれ！', '就是它！'),
  count: w('Before we open: where does this one live?', '店をあける前に。これの場所は？', '开门前点一点，这个住在哪一格？'), skip: w('Open now', 'もう、店をあける', '直接开门'), knew: w('There it is', 'あった', '有了'), wasThere: w('It was over here', 'こっちだった', '原来在这儿'),
  labelHow: w('Save labels for the ones that make no sense', '理屈のつかないものに、貼っておこう', '标签留给讲不出道理的那几格'),
  good: w('A good day. You knew your own mind', 'いい一日。自分のことは、自分がよく知ってる', '今天不错，你挺懂你自己'), bad: w('You know tomorrow\'s first customer already', '明日のお客は、もうわかってる', '明早第一位是谁，你已经知道了'), clean: w('Not one wrong drawer', 'ひとつも、まちがえなかった', '一次都没开错'), wage: w('Wages', 'お給金', '工钱'), once: w('Found at once', '一回でみつけた', '一次就开对'), of: w('#1 of #2', '#2のうち #1', '#2 样里 #1 样'),
  next: w('Next day', 'つぎの日へ', '下一天'), again: w('Same day, once more', 'おなじ日を、もう一度', '这一天再开一次'), night: w('Tidy up', '夜のかたづけ', '晚上理一理'), title: w('Title', 'タイトル', '标题'), close: w('Close', 'とじる', '关上'), yes: w('All right', 'わかった', '知道了'),
  nightHow: w('Tap a drawer to look inside', 'ひきだしを押すと、中が見える', '点哪格就看哪格'), stick: w('Label it', '札をはる', '贴标签'), peel: w('Peel off', '札をはがす', '揭标签'), swap: w('Swap  #1', 'かえる  #1', '换位置  #1'), swapTo: w('With which one?', 'どれと、とりかえる？', '和哪一格换？'), empty: w('Nothing yet', 'まだ、からっぽ', '还空着'), labelsLeft: w('Labels left #1', 'のこりの札 #1', '标签还有 #1 张'), morning: w('Good night', 'おやすみ', '睡了'),
  paused: w('Back in a minute', 'すぐもどります', '马上回来'), resume: w('Go on', 'つづける', '接着开'), redo: w('Start the day again', 'この日を、はじめから', '今天从早上重来'),
  have: w('yours', 'もうある', '有了'), poor: w('#1 short', 'あと#1', '还差 #1'),
  friendHow: w('Ten things, no clock. Your friend looks, you say nothing.', '品は十こ、時間は気にしない。ともだちがさがして、あなたはだまって見てる。', '十样东西，不计时。朋友来找，你在旁边别说话。'), friendGot: w('#1 drawers opened for ten things', '十こ見つけるのに、#1回あけた', '找十样，一共开了 #1 次'), friendGood: w('You two think alike', 'ふたりは、似たものどうし', '你们俩想到一块儿去了'), friendBad: w('Nobody else thinks like you. Good.', 'だれにも読めない。それもいい', '谁都猜不透你，挺好'), best: w('Fewest so far #1', 'いちばん少なくて #1', '最少一次 #1'),
  move: w('Move house', 'ひっこし', '搬家'), moveHow: w('Empty drawers, day one. People ask in every way from the start. Your helpers come along.', 'ひきだしはからっぽ、一日目から。お客は、はじめからいろんな言い方をする。道具はもっていける。', '抽屉全空，从第一天来。客人一开始就什么说法都有，帮手都带着走。'), moveGo: w('Pack up', '荷づくりする', '收拾东西'), over: w('Forty-eight drawers, and every one is yours', '四十八、ぜんぶ、あなたのひきだし', '四十八格，格格都是你的'),
  h1: w('Every morning a few things arrive. Drag each one into any empty drawer and remember it.', '朝、品がとどく。あいているひきだしに、すきなようにしまっておぼえる。', '每天早上来几样货，拖进随便哪个空抽屉，记住它。'), h2: w('Customers say a name, a use, how it looks, or whose it always was.', 'お客は、名前・使いみち・見ため・だれのものだったかで、たずねてくる。', '客人有的说名字，有的说用处、样子，或者以前是谁用的。'), h3: w('First try 15 coins, second 12, then 6. Every wrong drawer burns the stick faster.', '一回目で15、二回目で12、あとは6。まちがえるたび、線香が早くへる。', '一次开对 15 个铜板，第二次 12，再多 6。开错一次，香就短一截。'), h4: w('Reach the day\'s sum and tomorrow brings more.', 'その日のぶんに届けば、あしたは品がふえる。', '收够当天的数，明天就来新货。'),
  touch: w('Tap or drag with a finger', '指で押す、ひっぱる', '点一点，拖一拖'), keys: w('Arrows choose, Space opens or puts away, Tab next thing, Esc pauses', '矢印：えらぶ　スペース：あける・しまう　Tab：つぎの品　Esc：休む', '方向键选格，空格开或放，Tab 换一样，Esc 暂停'), pad: w('Stick chooses, A opens or puts away, X next thing, Start pauses', 'スティック：えらぶ　A：あける・しまう　X：つぎの品　Start：休む', '摇杆选格，A 开或放，X 换一样，Start 暂停'),
};
export const NAME: Record<Who, Line> = { dock: w('The dockman', '港のじいさん', '码头阿伯'), tailor: w('The tailor', '仕立屋さん', '裁缝阿香'), twins: w('The twins', 'ふたご', '双胞胎'), teacher: w('The teacher', '先生', '教书先生'), landlord: w('The landlord', '大家さん', '房东'), flower: w('The flower girl', '花売りの子', '卖花姑娘'), cobbler: w('The cobbler', '靴なおし', '鞋匠'), post: w('The postman', '郵便屋さん', '邮差'), cook: w('Mr. Lin', '林さん', '老林'), keeper: w('The old keeper', '先代', '老掌柜') };
export const HELP: Record<Tool, [Line, Line]> = {
  label: [w('Three labels', '札を三枚', '三张标签'), w('Show what is inside', '中の品が、外からわかる', '贴上就看得见里头是什么')], wax: [w('A block of wax', 'すべりのロウ', '蜡块'), w('A wrong drawer costs less time', 'まちがえても、時間がへりにくい', '开错了少费点工夫')], label2: [w('Three more', 'もう三枚', '再三张标签'), w('Six labels in all', '札は、ぜんぶで六枚', '一共六张')],
  tea: [w('Barley tea', '麦茶', '一壶麦茶'), w('Customers wait three seconds longer', 'お客が三秒ながく待ってくれる', '客人多等三秒')], label3: [w('Four wooden tags', '木札を四枚', '四张木牌'), w('Ten labels in all', '札は、ぜんぶで十枚', '一共十张')], bell: [w('Bell at the door', '戸口のベル', '门口的铃'), w('Two coins more for every find', 'ひとつ見つけるたび、二枚おまけ', '每找到一样多两个铜板')],
};
export const DECOR: Line[] = [w('Awning', 'かざり布', '花布帘子'), w('Green lamp', 'みどりのランプ', '绿灯罩'), w('Shop sign', '看板', '抽屉招牌')];
export const TALE: Record<Who, [Line, Line, Line]> = {
  dock: [w('The tide brought me a hat today. Not mine.', '今日は、潮が帽子をはこんできた。わしのじゃない。', '今天潮水送来一顶帽子，不是我的。'), w('Nobody claimed the hat. It fits, though.', '帽子の持ち主は出てこん。ぴったりなんだがな。', '帽子没人来认，倒挺合头。'), w('A fellow greeted my hat. We had soup together.', '帽子にあいさつする男がいてな。いっしょに汁をすすったよ。', '有个人跟我的帽子打招呼，我俩一块喝了碗汤。')],
  tailor: [w('He ordered a coat with no pockets. Suspicious.', 'ポケットのない上着、ですって。あやしいわ。', '有人订一件没口袋的外套，可疑。'), w('He came back. His hands were cold.', 'その人、また来たの。手がつめたいって。', '他又来了，说手冷。'), w('I sewed two pockets. One has a note in it.', 'ポケット、ふたつつけたわ。片方に手紙を入れて。', '我给缝了两个口袋，一个里头有张条子。')],
  twins: [w('I am the older one. No, I am.', 'ぼくが兄だよ。ちがう、ぼく。', '我是哥哥。不对，我才是。'), w('Mum forgot too. She tied a ribbon on one. We swapped it.', '母さんもわすれたんだ。片方にリボンをつけたけど、とりかえっこした。', '妈妈也忘了，给一个系了带子，我们换过了。'), w('We take turns now. Today nobody is older.', 'いまは交代で兄をやる。今日はどっちも休み。', '现在轮流当。今天谁都不是哥哥。')],
  teacher: [w('I am writing a letter. It has been a short while. Nine years.', '手紙を書いていましてね。すこし前から。九年です。', '我在写一封信，写了一阵子了，九年。'), w('The first sentence is done. It is "Hello".', '書き出しは決まりました。「こんにちは」です。', '头一句定了，是“你好”。'), w('I posted it. Only the first sentence. She answered with one too.', '出しましたよ、一行だけ。返事も一行でした。', '寄出去了，就那一句。她也回了一句。')],
  landlord: [w('Dark again on the second floor.', '二階が、また真っ暗でね。', '二楼又黑了。'), w('It is the boy up there. He reads all night.', '二階のぼうずが、夜どおし本を読むんだ。', '是楼上那孩子，整夜看书。'), w('I bought him a better lamp. Tell nobody. The rent stays.', '明るいランプを買ってやった。ないしょだ。家賃はまけん。', '我给他买了盏好灯，别说出去。房租照收。')],
  flower: [w('Somebody buys one daisy every Friday.', '金曜ごとに、ひなぎくを一本だけ買う人がいるの。', '每星期五有人买一朵雏菊。'), w('I followed the daisy. It goes to the station.', 'ひなぎくのあとをつけたら、駅へ行ったわ。', '我跟着那朵雏菊走，去了车站。'), w('Friday I gave him two. She had come.', 'こないだの金曜は二本わたしたの。待ち人が来たから。', '上星期五我给了他两朵，那人到了。')],
  cobbler: [w('These boots have walked round the world. Only the left one.', 'この長靴は世界一周してる。左だけな。', '这双靴子走遍了全世界，只有左脚那只。'), w('The right one stayed at home with his mother.', '右は、おふくろさんと留守番だった。', '右脚那只在家陪他妈。'), w('I put them side by side. They creaked all night.', 'ならべてやったら、ひと晩じゅう、きゅうきゅうしゃべってた。', '我把两只摆一起，它们吱吱呀呀说了一夜。')],
  post: [w('A button came off. Again.', 'また、ボタンが取れました。', '扣子又掉了。'), w('I need the… round. With holes.', 'あの、丸くて、穴のあいた。', '就那个……圆的，有洞的。'), w('I sewed it myself! Look away.', '自分で縫いました！見ないで。', '这是我自己缝的！别看。')],
  cook: [w('My restaurant opens in spring. I need a table.', '春に店をひらく。あとは机だけだ。', '我春天开饭馆，就差一张桌子。'), w('I have a table now. Eat something. Honestly, now.', '机がそろった。食べてみて。正直にな。', '桌子有了。你吃一口，说实话。'), w('You came. Soup is on the house, the seat is by the window.', '来てくれたか。汁はおごりだ。席は窓ぎわ。', '你来了！汤我请，坐窗边。')],
  keeper: [w('I kept matches by the door. Your turn.', 'マッチは戸口のそばだった。次はおまえさんだ。', '我把火柴放门边，往后你说了算。'), w('No labels for forty years. Foolish, really.', '四十年、札なしでな。ばかだったよ。', '四十年没贴过标签，傻得很。'), w('The empty box. Do you still have it?', 'あの空き箱、まだあるかい？', '那个空盒子，还在吗？')],
};
