// Every word of the game: English, Japanese, Chinese.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'en' | 'ja' | 'zh';
export interface T { en: string; ja: string; zh: string }
const t = (en: string, ja: string, zh: string): T => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l.startsWith('ja') ? 'ja' : l.startsWith('zh') ? 'zh' : 'en'; };

export const L = {
  title: t('Made to Spin', 'まわるための服', '转起来才好看'), blurb: t('Nobody will see it standing still.', '立っているところは、だれも見ない。', '没人会看它站着的样子。'),
  start: t('To the workroom', '仕立て部屋へ', '去裁缝间'), back: t('Back', 'もどる', '回去'), goOn: t('Next', 'つぎへ', '继续'),
  top: t('From the top', 'あたまから、もう一度', '从头走一遍'), again: t('Look again', 'もう一度見る', '再看一遍'), one: t('1 rehearsal left', 'けいこ、あと1回', '还能排练 1 次'), left: t('{n} rehearsals left', 'けいこ、あと{n}回', '还能排练 {n} 次'), none: t('No rehearsals left', 'けいこは、おしまい', '排练用完了'), change: t('Change something first', 'どこか変えてから', '先改一样再走'),
  perform: t('Perform', '本番', '正式演出'), lights: t('House lights down', '客席の灯り、おとします', '场灯暗'), dye: t('Choose the cloth', '柄をえらぶ', '挑花色'), evening: t('Evening {n}', '{n}日目の夜', '第 {n} 晚'), done: t('done', 'できた', '跳成了'),
  cloth: t('Cloth', '布', '布'), flare: t('Width', 'ひろさ', '裙摆'), length: t('Length', '長さ', '长短'), chain: t('Chains', 'くさり', '链子'),
  dances: t('Twelve dances', '十二の踊り', '十二支舞'), rail: t('The long rail', '長い衣装かけ', '长衣架'), shop: t('Patterns', '布の柄', '花色'), more: t('After the curtain', '幕のあと', '谢幕以后'), money: t('{n} coins', '{n} コイン', '{n} 枚'),
  passed: t('They clapped before she stopped.', 'とまる前に、もう拍手。', '还没停，掌声就来了。'), missed: t('We go again tomorrow.', 'あしたも、幕はあく。', '明晚还演。'), score: t('{n} points', '{n} 点', '{n} 分'), need: t('{n} are enough', '{n} 点で合格', '{n} 分就过'), fee: t('Fee', '出演料', '演出费'),
  hung: t('Hung on the rail', '衣装かけに、かけました', '挂上长衣架了'), next: t('The next dance', 'つぎの踊り', '下一支舞'), tomorrow: t('Tomorrow evening', 'あしたの夜', '明天晚上'), other: t('Another cloth', 'ほかの布でも', '换种布再做'),
  own: t('Make your own dance', '自分で振り付ける', '自己编'), three: t('One skirt, three dances', '一着で、三つの踊り', '一条裙子跳三支'), season: t('A dance for the season', '今の季節の踊り', '这一季的新舞'), ownSay: t('Pick the moves and what you want of them.', '動きと、ほしい形を決める。', '挑动作，定要什么样子。'), threeSay: t('One skirt has to do. The points are added up.', '服は一着だけ。点は足し算。', '只做一条，分数加在一起。'), seasonSay: t('A new one every three months.', '三か月ごとに、新しいもの。', '三个月换一支。'),
  can: t('{n} of 1560 skirts can do it', '1560着のうち、{n}着ができる', '1560 种里有 {n} 种做得到'), cannot: t('No skirt can do this. Widen a range.', 'できる服がない。幅をひろげて。', '没有裙子做得到，把范围放宽些。'), show: t('Put it on', '幕をあける', '开演'), add: t('Add', '足す', '加一个'), del: t('Take out', '外す', '拿掉'), best: t('best {x}', '最高 {x}', '最好 {x}'),
  buy: t('Buy', '買う', '买下'), owned: t('Yours', 'もっている', '有了'), dear: t('Needs {n} coins', '{n} コインいります', '要 {n} 枚'), only: t('A pattern is only for the eye.', '柄で点は変わらない。', '花色只管好看，不算分。'),
  pause: t('Rest', 'ひとやすみ', '歇一歇'), leave: t('Back to the dances', '踊りの一覧へ', '回到舞单'), on: t('Go on', 'つづける', '继续'), manual: t('How the cloth behaves', '布のくせ', '布的脾气'), view: t('Turn', 'まわす', '转着看'), last: t('Skirt {n}', '{n}着目', '第 {n} 条'), empty: t('An empty hook', '空いたフック', '空钩子'), spin: t('Spin it', 'まわしてみる', '转给我看'),
  drag: t('Make the skirt wider', 'すそを、ひろげる', '把裙摆放大'), press: t('Now let it turn', 'では、まわろう', '再转一次看看'), tapMove: t('Tap a move for the numbers', '動きをおすと、数字', '点一个动作看度数'), bar: t('Drag the bar to stop time', '下のバーで、時間をとめる', '拖下面的条，停在哪儿都行'), look: t('The yellow fan is what he wants', '黄色い扇が、ほしい形', '黄色扇形就是他要的样子'),
  end1: t('Twelve dances. The rail is not full, but nobody counts tonight.', '十二の踊り。衣装かけは、まだ空いている。でも今夜は、だれも数えない。', '十二支舞都跳完了。衣架还空着几个钩子，今晚没人去数。'), end2: t('The theatre is dark. One skirt is still turning a little.', '劇場は、もう暗い。一着だけ、まだ少しまわっている。', '剧院黑了，有一条裙子还在慢慢转。'), endBtn: t('Hang it up', 'かけておく', '挂起来'),
  rearHe: t('Mo, choreographer', '振付のモー', '编舞老莫'),
};
/** Names and verdicts of the five moves. */
export const MOVE: T[] = [t('Turn', 'まわる', '转'), t('Stop', 'とまる', '急停'), t('Leap', 'とぶ', '跳'), t('Kneel', 'ひざをつく', '跪'), t('Lift', 'もちあげる', '托举')];
export const WISH: T[] = [t('Turns {a} times a second, for {t} s. Open into the fan.', '一秒に{a}回、{t}秒。扇までひらく。', '每秒 {a} 圈，转 {t} 秒，张到扇形里'), t('Stops from {a} turns a second. The hem runs on.', '一秒{a}回から、とまる。すそは、まだまわる。', '每秒 {a} 圈时急停，裙摆接着绕腿'), t('Lands at {a} m a second. The skirt floats up.', '秒速{a}メートルでおりる。すそが、うかぶ。', '落下每秒 {a} 米，裙子飘到扇形里'), t('Kneels. The cloth lies round her on the floor.', 'ひざをつく。床に、布の輪。', '跪下，地上铺开一个圆'), t('Lifted. The hem stays above his face.', 'もちあげる。すそが、顔にかからない。', '托起来，裙边别盖住搭档的脸')];
export const UNIT = ['°', '°', '°', ' cm', ' cm'];
export const JUST = t('There. Don’t touch it.', 'それだ。もう、さわらないで。', '就是这个，别动了。'), NEAR = t('nearly', 'あと少し', '差一点点'), FAR = t('far off', 'まだ遠い', '差很多');
/** Too little and too much, per move. */
export const LESS: T[] = [t('It should open more', 'もっと、ひらきたい', '再张开些'), t('The hem should run on longer', 'すそが、もっとまわりたい', '裙摆要多绕一会儿'), t('It should float higher', 'もっと、うかびたい', '再飘高些'), t('The circle is too small', '輪が、小さい', '圆小了'), t('It could hang lower', 'もう少し長くていい', '可以再垂下来些')];
export const MORE: T[] = [t('It opens too far', 'ひらきすぎ', '张得太开'), t('It runs on too long', 'まわりすぎ', '绕得太久'), t('It floats too high', 'うかびすぎ', '飘得太高'), t('The circle is too large', '輪が、大きすぎる', '圆大了'), t('It hangs in his face', '顔に、かかる', '盖住搭档的脸了')];
export const NARROW = t('There isn’t enough skirt to open.', 'ひらくほど、布がない。', '裙摆不够，张不开。'), HEAVY = t('It’s still turning after she stopped.', 'とまったあとも、まだまわってる。', '人停了，裙子还在转。');
export const CLOTH: T[] = [t('Tulle', 'チュール', '纱'), t('Silk', 'シルク', '绸'), t('Cotton', '木綿', '棉'), t('Satin', 'サテン', '缎'), t('Wool', 'ウール', '呢'), t('Velvet', 'ベルベット', '绒')];
export const FLARE: T[] = [t('half', '半円', '半个圆'), t('¾ circle', '四分の三', '四分之三'), t('1 circle', '一円', '一个圆'), t('1½', '一円半', '一个半'), t('2 circles', '二円', '两个圆')];
export const CLOTH_SAY: T[] = [t('60 g. Floats, falls flat at once.', '60グラム。うかぶ。すぐ、しぼむ。', '60 克，飘得高，一停就塌'), t('90 g. Light and quick.', '90グラム。軽くて、はやい。', '90 克，又轻又快'), t('150 g. Honest in everything.', '150グラム。なんでも、ほどほど。', '150 克，样样都行一点'), t('220 g. Falls smoothly, turns on.', '220グラム。なめらかで、あとをひく。', '220 克，垂得顺，停了还绕'), t('320 g. Steady, hardly floats.', '320グラム。どっしり。うかばない。', '320 克，稳，不太飘'), t('420 g. Once it turns, it turns.', '420グラム。まわりだすと、とまらない。', '420 克，转起来就停不住')];
export const PATTERN: T[] = [t('Plain', '無地', '素色'), t('Pinstripe', 'ほそじま', '细条'), t('Small dots', '水玉', '小圆点'), t('Wheat', '麦の穂', '麦穗'), t('Old carpet', '古いじゅうたん', '旧地毯'), t('Rain', '雨', '雨'), t('Checks', 'チェック', '格子'), t('Vine', 'つる草', '藤'), t('Handwriting', '手書きの字', '手写的字'), t('Sundown', '夕日', '日落'), t('Fish scales', 'うろこ', '鱼鳞'), t('Gold thread', '金の糸', '金线')];

export interface DanceWords { name: T; ask: T[]; tip: T; who: 'wei' | 'qing' | 'luo' }
/** ask: at most two lines before the hands are free. */
export const DANCE: DanceWords[] = [
  { who: 'wei', name: t('Small Steps', 'はじまりの小さなステップ', '开场小步'), ask: [t('I don’t want a skirt. I want an umbrella.', 'スカートじゃない。ほしいのは、傘だ。', '我要的不是裙子，是一把伞。')], tip: t('A wider skirt has more cloth to open.', 'すそが広いほど、ひらく。', '裙摆越大，越张得开。') },
  { who: 'qing', name: t('Market Morning', '市場の朝', '集市的早晨'), ask: [t('She stops dead. The skirt may take its time.', '人は、ぴたりととまる。服は、ゆっくりでいい。', '人一下停住，裙子可以慢半拍。')], tip: t('Heavy cloth runs on round her legs. Tulle just stops.', '重い布は、足のまわりをまだまわる。チュールは、すぐとまる。', '布重，停了还绕着腿走。纱一停就没了。') },
  { who: 'luo', name: t('Thanks on One Knee', 'ひざをついて、ありがとう', '跪谢'), ask: [t('Pretty. Now kneel in it.', 'きれいだ。じゃ、それでひざをついて。', '好看。穿着它跪一下。')], tip: t('Long and wide makes the circle on the floor.', '長くて広いと、床に輪ができる。', '又长又宽，地上才有圆。') },
  { who: 'wei', name: t('All Three', 'ぜんぶ、ほしい', '三样都要'), ask: [t('Turn, stop, leap. I know they quarrel.', 'まわる、とまる、とぶ。けんかするのは、わかってる。', '转、停、跳。我知道它们打架。')], tip: t('Light cloth floats, heavy cloth runs on. Chains lie between.', '軽いとうかぶ。重いとまわる。くさりは、その間。', '轻的会飘，重的会绕，链子在中间。') },
  { who: 'luo', name: t('For Grandmother', 'おばあさんに', '给奶奶的舞'), ask: [t('She turns for one second. Will it be ready?', 'まわるのは一秒。間に合うか？', '她只转一秒，来得及张开吗？')], tip: t('In a short turn long skirts and chains come late.', '短い回転では、長い服とくさりは、おくれる。', '转得短，长裙和链子都来不及。') },
  { who: 'qing', name: t('Two Tempos', 'はやいのと、おそいの', '两种快慢'), ask: [t('Fast, then slow. Both must look meant.', 'はやく、つぎは、ゆっくり。どっちも、わざとに見えるように。', '先快后慢，两回都要像是故意的。')], tip: t('Width caps the fast turn. The slow one does not reach it.', '広さは、はやい回転の天井。ゆっくりだと、とどかない。', '裙摆大小管得住快的，管不住慢的。') },
  { who: 'wei', name: t('The One Who Is Lifted', 'もちあげられる人', '被托起来的人'), ask: [t('I’d love to see where I’m going.', '前が見えると、うれしいんだけど。', '能让我看见路就好了。')], tip: t('Short enough for his eyes, long enough to be a skirt.', '目にかからず、でもスカートに見える長さ。', '短到不挡眼睛，长到还是条裙子。') },
  { who: 'qing', name: t('Raindrops', '雨つぶ', '雨点'), ask: [t('Four moves. Velvet came today, if you dare.', '動きは四つ。ベルベットも、きょう届いた。', '四个动作。绒布今天到了，敢用就用。')], tip: t('Do the narrowest one first.', 'いちばんせまいところから。', '先顾范围最窄的那个。') },
  { who: 'luo', name: t('A Circle for Two', 'ふたりの円', '两个人的圆'), ask: [t('Four degrees off, and everybody sees it.', '四度ちがえば、だれでも気づく。', '差四度，谁都看得出来。')], tip: t('A fast, short turn leaves the hem little time to climb.', 'はやくて短い回転。すそが上がる時間は、少ししかない。', '转得快又转得短，裙边没多少时间升上去。') },
  { who: 'wei', name: t('Floating Downstairs', '階段を、ふわりと', '飘着下楼'), ask: [t('Down to her feet, and it still has to float.', '足もとまであって、それでも、うかんでほしい。', '要垂到脚背，还要飘。')], tip: t('Long and light, or long and wide.', '長くて軽いか、長くて広いか。', '长的要轻，不然就得宽。') },
  { who: 'luo', name: t('Harvest', 'とりいれの祭り', '收割节'), ask: [t('Wrap her legs when she stops. All the way round.', 'とまったら、足をくるんで。まる一周。', '停下来要把腿裹满，整整一圈。')], tip: t('A whole round takes a lot of weight, in the cloth or in the hem.', 'まる一周には、重さがいる。布か、くさりか。', '要绕满一圈，得很重，布重或者链子重。') },
  { who: 'wei', name: t('Curtain Call', 'カーテンコール', '谢幕'), ask: [t('Six moves. One skirt. Good night, all of you.', '動きは六つ。服は一着。みんな、おやすみ。', '六个动作，一条裙子。各位，晚安。')], tip: t('Of 1560 skirts, twelve can do it all.', '1560着のうち、ぜんぶできるのは12着。', '1560 种里，只有 12 种样样做到。') },
];
export const FIRST = t('This one is too narrow. Watch.', 'これは、せまい。見てて。', '这条太窄了，你看。'), HARDEST = t('Look after this one first.', 'まず、ここだけ見よう。', '先顾这一个。');
/** What the dancers say after a rehearsal. bad: when it is far off, good: when it goes well. */
export const SAID: Record<string, { bad: T[]; good: T[] }> = {
  wei: { bad: [t('It pulls to the left when I stop.', 'とまると、左に引っぱられる。', '一停，它就往左拽我。'), t('Can it have pockets?', 'ポケット、つけられる？', '能有口袋吗？'), t('It feels like someone else’s.', 'ひとの服みたい。', '像穿了别人的。')], good: [t('Oh. Oh, this one flies.', 'あ。あ、これ、とぶ。', '哎，这条会飞。'), t('I forgot I had it on.', '着てるのを、わすれてた。', '我都忘了身上有裙子。')] },
  qing: { bad: [t('I stopped. It did not notice.', 'わたしはとまったのに。気づいてない。', '我停了，它没发现。'), t('Is there a smaller one?', 'もう少し、小さいのは？', '有小一点的吗？'), t('My knees know it’s there.', 'ひざが、気にしてる。', '膝盖老是碰着它。')], good: [t('Did you see? Again!', '見た？ もう一回！', '看见没？再来一次！'), t('This one laughs with me.', '服が、いっしょに笑ってる。', '它跟着我一起笑。')] },
  luo: { bad: [t('I danced in worse. Once.', 'もっとひどいのも着たよ。一度だけ。', '更糟的也穿过，就一回。'), t('In my day we had curtains for this.', '昔は、カーテンで作ったものだけど。', '我们那会儿拿窗帘改的。'), t('It arrives after I do.', 'わたしより、おくれて来る。', '它比我到得晚。')], good: [t('Now that is a skirt.', 'これが、スカートってものよ。', '这才叫裙子。'), t('I could kneel all evening.', 'ひと晩中でも、ひざをつける。', '跪一晚上都行。')] },
  an: { bad: [t('I’d love to see where I’m going.', '前が見えると、うれしいんだけど。', '能让我看见路就好了。'), t('Velvet again? My arms remember the last one.', 'またベルベット？ 腕がおぼえてるよ。', '又是绒？我胳膊还记得上一条。')], good: [t('Lighter. Bless you.', 'かるい。ありがたい。', '轻多了，谢天谢地。'), t('I can see the lamps from here.', 'ここから、明かりが見える。', '这下看得见灯了。')] },
};
export const NAME: Record<string, T> = { wei: t('Wei', 'ウェイ', '阿苇'), qing: t('Qing', 'チン', '青和'), luo: t('Mrs. Luo', 'ロウさん', '罗姐'), an: t('An', 'アン', '小岸') };
/** After the performance, one per dance, so that no two evenings end alike. */
export const AFTER: T[] = [
  t('A child in row two opened an umbrella.', '二列目の子が、傘をひらいた。', '第二排有个孩子把伞撑开了。'), t('The baker went home humming the last bar.', 'パン屋さんが、さいごの節を口ずさんで帰った。', '面包店老板哼着最后一段回家了。'), t('Mrs. Luo stayed down a little longer than she had to.', 'ロウさんは、少し長めにひざをついていた。', '罗姐多跪了一小会儿，不是起不来。'), t('Mo said nothing. From him, that is applause.', 'モーは、だまっていた。あれで、ほめている。', '老莫一句话没说，这就算夸了。'),
  t('A grandmother in the balcony stood up first.', '二階席のおばあさんが、まっさきに立った。', '楼上一位奶奶头一个站起来。'), t('The drummer asked for the pattern, for his wife.', '太鼓の人が、型紙をほしいと言った。奥さんに。', '鼓手来讨纸样，说给太太做一条。'), t('An saw the way, and the lamps, and the exit.', 'アンには、道も、明かりも、出口も見えた。', '小岸看见了路，看见了灯，还看见了出口。'), t('It rained outside. Nobody left early.', '外は雨。だれも、早くは帰らなかった。', '外头在下雨，没有人先走。'),
  t('For a moment nobody knew who was who.', 'いっしゅん、どっちがどっちか、わからなかった。', '有一会儿，分不出谁是谁。'), t('The stairs creaked. The skirt did not.', '階段はきしんだ。服は、音もない。', '楼梯吱呀响，裙子没有声音。'), t('Dust from forty years of floor came up like flour.', '四十年ぶんの床のほこりが、粉みたいに舞った。', '地板上四十年的灰，扬起来像面粉。'), t('They called her back nine times.', '九回、呼びもどされた。', '谢了九次幕。'),
];
