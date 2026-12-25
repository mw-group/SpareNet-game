// All words of Hoop and Stick, each language written by itself.
import type { Ctx } from '../../../engine/api/core';
export type Lang = 'en' | 'ja' | 'zh'; export type Words = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l.startsWith('zh') ? 'zh' : l.startsWith('ja') ? 'ja' : 'en'; };
export const say = (x: Words, l: Lang, a?: string | number, b?: string | number): string => x[l].replace('#1', String(a)).replace('#2', String(b));

export const TITLE = w('Hoop and Stick', '輪まわし日和', '滚铁环');
/** Sixteen streets: name, the message to carry, what the one at the end says. */
export const STREET: { name: Words; msg: Words; end: Words }[] = [
  { name: w('Our own doorstep', 'うちのまえ', '家门口'), msg: w('Tell Aunt next door: I found her spoon.', 'となりのおばさんに。おさじ、うちにあったよって。', '跟隔壁婶婶说：勺子在我们家找到了。'), end: w('So it was the spoon that ran away!', 'おさじのほうが、家出してたのね。', '原来是勺子自己跑了！') },
  { name: w('Well Lane', '井戸ばた小路', '水井巷'), msg: w('Tell them at the well: soup\'s on.', '井戸のみんなに。「ごはんだよ」って。', '跟井边的人说：开饭了。'), end: w('Already? Then the bucket can wait.', 'もう？ じゃあ桶はあとまわし。', '这么快？那桶先放着。') },
  { name: w('The bean curd shop', '豆腐屋の坂', '豆腐坊'), msg: w('Two blocks, soft. And no, we have no change.', 'やわらかいのを二丁。小銭は、ないの。', '两块嫩的。零钱嘛，没有。'), end: w('Soft it is. Don\'t shake it like that hoop.', 'やわらかいのね。その輪みたいに揺らさないで。', '嫩的好。可别像你那环一样晃。') },
  { name: w('Past the school', '学校まえ', '学堂前'), msg: w('Tell the teacher the cat did eat it.', '先生に。宿題は、ほんとに猫が食べたって。', '跟先生说：作业真是猫吃的。'), end: w('I know. The cat told me yesterday.', '知ってます。きのう猫から聞きました。', '知道，猫昨天来说过了。') },
  { name: w('The threshing yard', '脱穀場', '晒谷场'), msg: w('It rains tonight. My knee says so.', '今夜は雨。ひざが言ってる。', '今晚有雨，我膝盖说的。'), end: w('Then we bring it all in. Good knee.', 'じゃあ全部しまおう。いいひざだ。', '那都收进来。好膝盖。') },
  { name: w('Up Street', 'のぼり通り', '上坡街'), msg: w('Ask Grandpa where he put his hat.', 'おじいちゃんに。帽子、どこに置いた？', '问爷爷：帽子搁哪儿了？'), end: w('On my head? Well, look at that.', '頭の上？ おや、ほんとだ。', '在头上？哟，还真是。') },
  { name: w('Down Street', 'くだり通り', '下坡街'), msg: w('Tell them the hill is steeper this way.', 'こっち向きのほうが急だよ、って伝えて。', '跟他们说：这个方向更陡。'), end: w('You came to tell us that? From up there?', 'それを言いに、あの上から？', '你从那上头跑下来就为说这个？') },
  { name: w('The dyer\'s bank', '染物屋の川べり', '染坊河沿'), msg: w('Blue. No, the other blue.', '青。ちがう、もうひとつの青。', '要蓝的。不对，是另外那个蓝。'), end: w('The other blue. I should have known.', 'もうひとつの青ね。だと思った。', '另外那个蓝。我就知道。') },
  { name: w('The hump bridge', 'たいこ橋', '桥面'), msg: w('Tell the ferryman he won the bet.', '渡しの船頭さんに。賭けはあんたの勝ち。', '跟摆渡的说：打赌他赢了。'), end: w('Ha! And which bet was it?', 'はは！ で、どの賭けだっけ？', '哈！是哪一回的赌来着？') },
  { name: w('The smithy', '鍛冶屋まえ', '铁匠铺'), msg: w('Tell the smith the hoop is still round.', '鍛冶屋さんに。輪はまだまるいよ。', '跟周伯说：环还是圆的。'), end: w('Round is all I ask of it.', 'まるけりゃ、それでいい。', '圆的就行，别的我不求。') },
  { name: w('The back hill', '裏山の道', '后山路'), msg: w('One goat is missing. It is laughing at us.', 'ヤギが一匹いない。どこかで笑ってる。', '少了一只羊，正在哪儿笑我们呢。'), end: w('It is here. And yes, it is laughing.', 'ここにいるよ。うん、笑ってる。', '在我这儿。对，是在笑。') },
  { name: w('The persimmon wood', '柿の林', '柿子林'), msg: w('Leave three on the tree for the birds.', '三つは、鳥に残しといて。', '树上留三个给鸟。'), end: w('Three? They sent word for five.', '三つ？ 鳥からは五つって聞いたけど。', '三个？鸟捎来的话是五个。') },
  { name: w('The railway station', '駅まえ', '车站'), msg: w('She comes with the four o\'clock train!', '四時の汽車で帰ってくるって！', '她坐四点那趟车回来！'), end: w('Four! And my flour hands! Run on, run on!', '四時！ 手が粉だらけ！ さあ行って行って！', '四点！我一手面粉！快跑快跑！') },
  { name: w('The market', '市場', '集市'), msg: w('Not the big fish. The one that looks sorry.', '大きい魚じゃなくて、すまなそうな顔のほう。', '不要大的那条，要看着过意不去的那条。'), end: w('He\'s been looking sorry since morning.', '朝からずっと、すまなそうにしてる。', '它从早上就这副样子了。') },
  { name: w('Under the town wall', '城壁の下', '城墙根'), msg: w('Tell the guard the door was open all night.', '門番さんに。門、ひと晩あいてたよ。', '跟守门的说：门开了一夜。'), end: w('I know. I like the air.', '知ってる。風がいいんだ。', '知道，我喜欢透透气。') },
  { name: w('Clock Tower Square', '時計台の広場', '钟楼广场'), msg: w('Tell her… what was it again?', 'みつに伝えて。ええと、なんだっけ。', '跟小满说……哎，要说什么来着？'), end: w('You ran sixteen streets and forgot? Come, sit. Tell me about the streets.', '十六の通りを走って、忘れたの？ いいよ、すわって。通りの話をして。', '跑了十六条街，忘了？来，坐下，讲讲一路上的事。') },
];
export const RING: Record<'bucket' | 'bike' | 'cart', { name: Words; what: Words }> = {
  bucket: { name: w('Bucket hoop', '桶のたが', '水桶箍'), what: w('The one you grew up with', 'いつもの輪', '从小玩到大的') },
  bike: { name: w('Bicycle rim', '自転車のリム', '车圈'), what: w('Quick, and jumpy on the joints', '速い。継ぎ目でよくはねる', '跑得快，碰到石缝爱颠') },
  cart: { name: w('Cart tyre', '荷車の鉄輪', '大车箍'), what: w('Slow to lean, slow to run', 'ゆっくり傾き、ゆっくり走る', '歪得慢，跑得也慢') },
};
export const TOOL: Record<'hook' | 'soft', { name: Words; what: Words }> = {
  hook: { name: w('Long hook', '長いかぎ棒', '长钩'), what: w('A little faster, answers sooner', '少し速く、手にすぐこたえる', '快一点，更跟手') },
  soft: { name: w('Soft hook', 'やわらかい先', '软钩头'), what: w('The joints shake it less', '継ぎ目の揺れが小さくなる', '过石缝颠得轻') },
};
/** Said when it falls, and by the smith in his shop. */
export const FELL = [w('Up you get, both of you.', 'ふたりとも、立って立って。', '来，你俩都起来。'), w('It only wanted a rest.', 'ちょっと休みたかっただけ。', '它就是想歇会儿。'), w('No harm done. It\'s iron.', 'だいじょうぶ、鉄だもの。', '没事，铁打的。'), w('Uphill\'s the scary part.', 'こわいのは、のぼり坂。', '上坡才吓人呢。')];
export const SMITH = [w('Listen to it. It tells you before it falls.', '音を聞け。倒れる前に言うから。', '听它的声，倒以前它会说。'), w('A crooked hoop still rolls. Yours isn\'t crooked.', '曲がった輪でも転がる。おまえのは、まっすぐだ。', '弯的环也能滚。你这个可不弯。'), w('Big ones forgive. Small ones teach.', '大きい輪は許してくれる。小さい輪は教えてくれる。', '大环让着你，小环教你。')];

export const T = {
  under: w('It wants to fall over. Run with it.', 'ほうっておけば倒れる。だから走る。', '它老想倒，你就陪它跑。'), begin: w('Out the door', 'いってきます', '出门喽'), streets: w('Streets', '通り', '街'), smithy: w('The smith', '鍛冶屋', '周伯'), help: w('How it rolls', 'ころがしかた', '怎么滚'),
  lean: w('Drag left to lean it left. It goes where it leans', '左へなぞると左へかたむく。かたむいたほうへ曲がる', '往左拖，环往左歪。往哪边歪就往哪边拐'), leanK: w('Left and Right lean it. It goes where it leans', '←→でかたむける。かたむいたほうへ曲がる', '左右键带它歪。往哪边歪就往哪边拐'), left: w('Lean it left to go left', '左へたおすと、左へまがる', '往左歪，就往左拐'), right: w('Lean it right to go right', '右へたおすと、右へまがる', '往右歪，就往右拐'), hold: w('Now catch it: pull the other way', 'はい、ささえて。反対へ、すこし', '好，反着带一点，扶住'),
  joint: w('Paving joints tip it to the lower side', '石の継ぎ目で、低いほうへかたむく', '石板缝会把它往低的那边颠'), hill: w('Uphill it slows down and wobbles. Light hands', 'のぼりは遅くなって、ふらつく。手はかるく', '上坡会慢，慢了就晃，手要轻'), down: w('Downhill it runs by itself', 'くだりは勝手に速くなる', '下坡它自己会快'),
  got: w('Message delivered!', '伝言、とどけたよ！', '话带到啦！'), lost: w('It got dizzy', '輪が目をまわした', '环转晕了'), again: w('Pick it up', '輪を起こす', '扶起来'), next: w('Next street', 'つぎの通り', '下一条街'), list: w('All streets', '通りの一覧', '所有的街'), once: w('Not one fall: a little ring for the chime', '一度もたおれず。風鈴に、小さな輪をひとつ', '一次没倒，风铃上多一枚小铜环'), quick: w('Faster than the sign', '立て札より速い', '比牌子上快'), sign: w('sign #1', '札 #1', '牌子 #1'), falls: w('#1 falls', '#1回たおれた', '倒了 #1 次'), half: w('half', '半分', '一半'),
  paused: w('A breather', 'ひと休み', '歇口气'), resume: w('Run on', 'つづきを走る', '接着跑'), redo: w('This street again', 'この通りをもう一度', '这条街重来'), title: w('To the front door', 'はじめの画面へ', '回标题'), close: w('Close', '閉じる', '关上'), buy: w('Buy', '買う', '买'), have: w('Yours', 'もってる', '有了'), use: w('Take this one', 'これにする', '用这只'), used: w('In your hand', 'つかっている', '正在用'), more: w('#1 more', 'あと #1', '还差 #1'), steady: w('Steady hand', '手ぶれをおさえる', '稳手'), turn: w('Hook the other way round', 'かぎ棒を逆にする', '钩子反过来'), on: w('on', 'オン', '开'), off: w('off', 'オフ', '关'),
  long: w('The long way', '長い道', '长路'), longWhat: w('All sixteen streets in one go, three falls', '十六の通りをひと息に。三回まで', '十六条街连着跑，能倒三次'), flag: w('Your flag now stands at: #1', '旗を立てたところ：#1', '小旗插到了：#1'), best: w('Best: #1', 'これまで：#1', '最远：#1'), all: w('You ran all of it. The clock strikes for you.', 'ぜんぶ走った。時計台の鐘は、きみのため。', '全跑下来了，钟是给你敲的。'), time: w('Sky', '空', '天色'), skies: w('Day|Sunset|Rain', '昼|夕やけ|雨', '白天|傍晚|下雨'),
  how: w('A hoop turns to the side it leans to. Lean it into the bend, then pull the other way to catch it. Fast hoops stand well, slow ones wobble. Over a third of the way down it falls: three falls are fine, the fourth ends the run.', '輪は、かたむいたほうへ曲がります。カーブに入るまえにたおして、出るまえに反対へ引いてささえる。速い輪はよく立ち、遅い輪はふらつきます。たおれていいのは三回まで。', '环往哪边歪就往哪边拐。进弯前带歪它，出弯前反着带一下扶住。跑得快立得稳，慢了就晃。一条街能倒三次，第四次就停。'),
  touch: w('Thumb: drag left and right anywhere', '指でどこでも左右になぞる', '拇指按住哪里都行，左右拖'), keys: w('Left, Right: pull · Esc: pause', '←→：引く・Esc：ひと休み', '左右键带环 · Esc 停'), pad: w('Stick: pull · Start: pause', 'スティック：引く・Start：ひと休み', '摇杆带环 · Start 停'),
};
