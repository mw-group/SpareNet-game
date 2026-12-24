// Clothesline Yard: every word the player reads.
import type { Ctx } from '../../../engine/api/core';
import type { Good, Who } from './yard';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((t, v, i) => t.replace('#' + (i + 1), String(v)), l[lang]);

/** The title, one line of washing a row. */
export const TITLE: Record<Lang, string[]> = { en: ['CLOTHES', 'LINE', 'YARD'], ja: ['ものほし', '横丁'], zh: ['晾衣巷'] };
export const T = {
  under: w('Pull a line, and every sock\non it goes for a ride.', 'ひもを引けば、くつ下が\nみんなでひとまわり。', '绳子一拉，\n满绳的袜子都跟着转一圈。'),
  start: w('Hang them out', '干す', '晾出去'),
  lanes: w('The lanes', '横丁の地図', '二十条巷子'), stall: w('Corner stall', '角の店', '杂货摊'), today: w('Whose washing today?', 'きょうはだれの洗濯？', '今天谁家洗衣服'), slow: w('Slow washing', 'のんびり干す', '慢慢晾'), help: w('How it works', 'あそびかた', '怎么玩'),
  need: w('#1 to go', 'あと#1足', '还差 #1 双'), enough: w('Enough! Every pair counts now', 'そろった！まだまだいける', '够了，多收的都算'), pulls: w('pulls', '回', '拉'),
  pair: w('1 pair', '1足', '1 双'), pairs: w('#1 pairs', '#1足', '#1 双'), none: w('no pair', 'そろわない', '没有成双'), drip: w('drip', 'ぽたっ', '滴水'),
  first: w('Pull the line sideways', 'ひもを横に引いてみて', '左右拉一拉绳子'),
  first2: w('Same socks, one above the other: a pair!', '上と下でおそろいなら、一足！', '上下花色一样，就是一双'),
  first3: w('Two pairs at once pay four times', '二足いっぺんなら、四倍', '一下收两双，分数是四倍'),
  back: w('What leaves on one side comes back behind', 'はしから出た子は、うしろを通ってもどる', '拉出去的，从后面又转回来'),
  third: w('The middle line fits both ways', 'まん中のひもは、上とも下とも', '中间那条，上下都能配'),
  more: w('More pairs in one pull pay much more', '一回でたくさんそろうほど、うんと得', '一拉配得越多，越划算'),
  dew: w('Wet pegs drip first. Leave the pair, it falls next time', 'ぬれた洗濯ばさみは、まずぽたり。次の回でとれる', '湿夹子先滴水，下一拉才收'),
  wind: w('Every fifth pull the wind moves the marked line', '五回に一度、風がしるしのひもを動かす', '每五拉，风会吹动有箭头的绳'),
  gust: w('Wind after this pull', '次のあと、風がくる', '这一拉以后有风'),
  hanky: w('A white hanky goes with anything', '白いハンカチは、だれとでもそろう', '白手帕，配谁都行'),
  lock: w('Tap a line: its pairs stay for the next pull', 'ひもをタップ。その分は次までとっておく', '点一条绳，它的先不收，留到下一拉'),
  locked: w('Held. Now pull', 'おさえた。さあ引いて', '夹住了，拉吧'),
  twoway: w('Tap a sock: it changes places with the one behind', 'くつ下をタップ。うしろの子と入れかわる', '点一只，和它后面那只对调'),
  used: w('No more this time', 'きょうはもうおしまい', '这一回用完了'),
  won: w('All dry, all paired', 'かわいた、そろった', '都干了，都成双了'),
  lost: w('A few are still looking for their other half', 'まだ相手をさがしてる子がいるよ', '还有几只没找到伴儿'),
  again: w('Wash again', 'もう一回洗う', '再洗一盆'), next: w('Next lane', 'つぎの横丁', '下一条巷子'), map: w('Lanes', '地図', '巷子'), title: w('Title', 'タイトル', '标题'),
  got: w('Pairs', 'そろった数', '收了'), most: w('Best pull', '一番の一引き', '最大一拉'), points: w('Points a pull', '一回あたり', '平均每拉'), flower: w('Beautifully done', 'みごとな干しっぷり', '晒得漂亮'), forFlower: w('#1 points a pull for the flower', '花は、一回#1点から', '平均每拉 #1 分有花'), coins: w('+#1 pegs', '洗濯ばさみ +#1', '衣夹钱 +#1'), record: w('Best #1', '最高 #1', '最好 #1'),
  gift: w('#1 left you something', '#1からのおくりもの', '#1 递来一样东西'),
  paused: w('A breather', 'ひとやすみ', '歇一歇'), resume: w('Go on', 'つづける', '接着晾'), quit: w('Take it all down', 'とりこむ', '收了不晾'), done: w('That will do', 'このへんで', '今天就到这儿'), close: w('Close', 'とじる', '关上'), yes: w('Got it', 'わかった', '知道了'),
  buy: w('Take it', '買う', '买下'), have: w('yours', 'もってる', '有了'), poor: w('#1 short', 'あと#1', '还差 #1'),
  day: w('Everyone in the world hangs the same washing today. Try as often as you like.', '世界じゅうで同じ洗濯もの。なんどでもどうぞ。', '全世界今天晾的是同一盆，可以晾很多次。'),
  slowHow: w('No count, no goal', '回数も目標もなし', '不数拉数，也没有要求'),
  over: w('The whole yard is out in the sun', '横丁じゅうが、おひさまの下', '整条巷子都晒着太阳了'), overHow: w('Twenty flowers, a sill full of presents, and a new washing every day.', '花は二十、窓辺のおくりもの、そして毎日ちがう洗濯もの。', '还有二十朵花、一窗台的礼物，每天一盆新衣服。'),
  h1: w('Every line is a ring: the front goes right, the back goes left.', 'ひもは輪っか。前が右へいけば、うしろは左へ。', '每条绳是一个圈：前面往右，后面就往左。'), h2: w('Same sock above and below in front: a pair. New ones are hung up at once.', '前がわの上と下でおそろいなら一足。すぐ次が干される。', '前排上下一样就是一双，空夹子马上晾上新的。'), h3: w('1 pair 10, 2 pairs 40, 3 pairs 90. Wait for the big pull.', '1足10点、2足40点、3足90点。大きな一引きをねらおう。', '一双 10 分，两双 40，三双 90。攒一下大的。'),
  touch: w('Drag a line. Let go to pull it, bring it back to change your mind.', 'ひもを横にドラッグ。はなすと引いたことに。もどせばやり直し。', '按住绳子左右拖，松手算一拉，拖回原处不算。'), keys: w('Up, down: line. Left, right: pull. Space: let go. Backspace: back. 1, 2: helpers. Esc: pause', '上下：ひも　左右：引く　スペース：きめる　Backspace：もどす　1・2：道具　Esc：休む', '上下选绳，左右拉，空格松手，退格还原，1、2 用东西，Esc 暂停'), pad: w('Stick: line and pull. A: let go. B: back. X, Y: helpers. Start: pause', 'スティック：ひもと引く　A：きめる　B：もどす　X・Y：道具　Start：休む', '摇杆选绳和拉，A 松手，B 还原，X、Y 用东西，Start 暂停'),
};
export const GOOD: Record<Good, [Line, Line]> = {
  hanky: [w('White hanky', '白いハンカチ', '白手帕'), w('Now and then one is hung up. It goes with anything.', 'ときどき干される。だれとでもそろう。', '偶尔晾上一条，配什么都行')],
  basket: [w('Bright basket', 'あかるいかご', '亮篮子'), w('Shows what each line gets next.', 'それぞれのひもに、次に干すものが見える。', '每条绳接下来晾什么，看得见')],
  soap: [w('New soap', 'おろしたて石けん', '新肥皂'), w('Twice as many white hankies.', '白いハンカチが倍になる。', '白手帕多一倍')],
  lock: [w('Wooden clip', '木のクリップ', '木夹锁'), w('Three times a day, hold one line for the next pull.', '一日三回、ひも一本ぶんを次の回にとっておける。', '每回三次，一条绳先不收，攒到下一拉')],
  twoway: [w('Two-way peg', '両面ばさみ', '双面夹'), w('Three times a day, swap one with the sock behind it.', '一日三回、うしろの子と入れかえる。', '每回三次，和后面那只对调')],
};
export const LANE: Line[] = [
  w('By the well', '井戸ばた', '井边'), w('Behind the tofu shop', '豆腐屋のうら', '豆腐店后'), w('Where the cat sleeps', '猫のいる石段', '猫睡的台阶'), w('Umbrella mender', '傘なおし', '修伞铺'), w('Bathhouse chimney', '銭湯のえんとつ下', '澡堂烟囱下'),
  w('School wall', '学校の塀', '学堂围墙'), w('Over the noodle shop', 'そば屋の二階', '面馆二楼'), w('By the postbox', 'ポストのとなり', '邮筒旁'), w('Misty alley', '朝もや小路', '雾气弄'), w('The dye house', '染物屋', '染坊'),
  w('The tailor\'s', '仕立屋', '裁缝家'), w('The clockmaker\'s', '時計屋', '钟表匠家'), w('Third floor bridge', '三階のわたり', '三楼天桥'), w('Pigeon loft', 'はと小屋', '鸽子笼'), w('West window', '西日の小路', '西晒弄'),
  w('Rainbow steps', '虹の石段', '彩虹台阶'), w('Wind gap', '風の通り道', '风口'), w('Behind the studio', 'アトリエうら', '画室后'), w('The big washing day', '横丁大せんたく', '全巷大晒'), w('Everyone at the window', 'みんな窓から', '家家开窗'),
];
export const NAME: Record<Who, Line> = {
  tofu: w('Tofu lady', '豆腐屋のおばさん', '豆腐店大婶'), umbrella: w('Umbrella mender', '傘なおし', '修伞师傅'), bath: w('Bath keeper', '銭湯の番台さん', '澡堂掌柜'), noodle: w('Noodle cook', 'そば屋', '面馆老板'), dyer: w('Dyer girl', '染物屋の子', '染坊小姑娘'),
  clock: w('Clockmaker', '時計屋', '钟表匠'), pigeon: w('Pigeon keeper', 'はとのおじさん', '养鸽子的大叔'), painter: w('Painter', '絵かき', '画画的'), post: w('Letter carrier', '郵便屋さん', '送信的'), grandma: w('Granny upstairs', '三階のおばあちゃん', '三楼婆婆'),
};
/** Seeing you, a big pull, all done. */
export const TALK: Record<Who, [Line, Line, Line]> = {
  tofu: [w('Up early, are you? Good drying wind.', '早いね。いい風だよ。', '起得早啊，今天风好。'), w('Four at once! Do that again.', 'いっぺんに！もう一回やって。', '一下这么多！再来一次我看看。'), w('That blue one\'s my husband\'s.', 'その青いの、うちの人の。', '那只蓝的是我家那口子的。')],
  umbrella: [w('No umbrellas today. I checked.', '今日は傘いらず。たしかめた。', '今天用不着伞，我看过天了。'), w('Opens like a good umbrella, that.', 'いい傘みたいに、ぱっときたね。', '唰一下，跟开伞似的。'), w('Dry. I\'m almost out of work.', 'からからだ。商売あがったりだよ。', '都干透了，我快没生意了。')],
  bath: [w('Mind the steam, it gets into the wool.', '湯気に気をつけな。毛糸がしめる。', '当心热气，羊毛的爱返潮。'), w('Whole family out of the tub!', '一家そろって湯あがりだ！', '一家子一块儿出浴！'), w('Warm socks after a bath. Nothing better.', '風呂あがりのくつ下、これだね。', '洗完澡穿暖袜子，没有更好的了。')],
  noodle: [w('If it smells of broth, that\'s me.', 'だしのにおい？うちだね。', '有汤味儿？那是我家的。'), w('That\'s a big bowl!', '大盛りだ！', '这一碗够大！'), w('Come up. There\'s noodles left.', 'あがっておいで。そばが残ってる。', '上来吧，还有面。')],
  dyer: [w('I dyed that yellow. It was white.', 'あの黄色、わたしが染めたの。白だったのに。', '黄的是我染的，本来是白的。'), w('Look at all the colours go!', '色がいっぺんに飛んだ！', '好多颜色一起飞！'), w('My hands are purple.', '手がむらさき。', '我手都紫了。')],
  clock: [w('Always one missing. Always.', 'いつも片方だけ、ないんだ。', '总是少一只，永远少一只。'), w('Three clicks, and done. Exact.', 'カチカチカチ。ぴったり。', '咔咔咔，不多不少。'), w('Ah. It was on the back of the line.', 'ああ、うら側にいたのか。', '哦，原来转到后面去了。')],
  pigeon: [w('They only sit on the black and white ones.', 'はとは、白黒のにしかとまらない。', '鸽子只落在黑白的上面。'), w('Off they go, all together!', 'いっせいに飛んだ！', '一群都飞起来了！'), w('Clean. Now nobody look up.', 'きれいだ。だれも上を見るなよ。', '干净了。都别抬头。')],
  painter: [w('Don\'t move the red. It\'s perfect.', '赤は動かさないで。完ぺき。', '红的别动，正好。'), w('Oh, there goes my picture.', 'あっ、絵がいっちゃった。', '哎，我的画跑了。'), w('I\'ll paint it empty, then.', 'じゃあ、からっぽを描こう。', '那我就画空绳子吧。')],
  post: [w('Letters under the socks again?', '手紙がまた、くつ下の下？', '信又压在袜子底下了？'), w('Express delivery!', '速達だ！', '加急的！'), w('All delivered. Yours too.', 'ぜんぶ配達。きみの分も。', '都送到了，你的也在。')],
  grandma: [w('I knitted half of these.', 'この半分は、わたしが編んだの。', '这里一半是我织的。'), w('My, my. Young hands.', 'おやおや、若い手だこと。', '哎哟，年轻人的手就是快。'), w('Now each of them has somebody.', 'これで、みんなひとりじゃないね。', '这下谁都有伴儿了。')],
};
