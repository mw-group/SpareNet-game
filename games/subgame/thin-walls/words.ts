// Every word of the game, in the order [English, Japanese, Chinese]. Each language is written for itself.
type W = [string, string, string];

export const WORDS: Record<string, W> = {
  title: ['Thin\nWalls', '壁のうすい家', '墙很薄'],
  sub: ['Everyone hears everyone.\nThe question is who enjoys it.', 'みんな、みんなの音を聞いて\n暮らしている。', '谁都听得见谁，\n就看谁爱听。'],
  go: ['Go in', '入る', '进门'], help: ['How to play', 'あそびかた', '怎么玩'], close: ['Close', 'とじる', '关上'], back: ['Front door', '玄関へもどる', '回大门'],
  menu: ['A moment', 'ひとやすみ', '歇一下'], resume: ['Go on', 'つづける', '接着来'],
  house1: ['The old house', '古い家', '老楼'], house2: ['The house with a court', '中庭のある家', '天井楼'], puzzles: ['Empty houses', '空き家の問題', '空楼题'],
  month: ['Month {0}', '{0}か月め', '第 {0} 月'], beans: ['Grudges', '苦情', '怨气'], of: ['{0} of {1}', '{0} / {1}', '{0} / {1}'],
  h0: ['Morning', 'あさ', '早'], h1: ['Day', 'ひる', '日'], h2: ['Evening', 'ばん', '晚'], h3: ['Night', 'よなか', '夜'],
  live: ['Let them live', '暮らしてもらう', '让他们过日子'], build: ['Build upward: {0}', '上に建てる　{0}', '往上盖一层：{0}'], next: ['Next month', '次の月へ', '下个月'],
  wait: ['Someone is still at the door', 'まだ玄関に人がいます', '门口还有人没住进来'],
  first: ['Drag someone into a room', '部屋へ、引っぱって入れる', '拖进一间房'], sun: ['Now tap the sun', 'おひさまを押してみて', '点一下太阳'],
  falls: ['Sound falls. Below hears it best.', '音は下へ落ちる。下の階がいちばん聞こえる。', '声音往下掉，楼下听得最清楚。'],
  window: ['Tap an hour to see who is loud then', '時間を押すと、その時の音が見える', '点一个时段，看那时候谁响'],
  swap: ['Drop someone on someone: they swap', '人の上に置くと、入れかわる', '放到别人身上，两人互换'],
  liking: ['Some people like a noise. Then it pays.', '人の音が好きな人もいる。家賃も上がる。', '有人就爱听别人的声音，房租也多。'],
  rugNew: ['Rugs: less noise for the floor below', 'じゅうたん。下の階への音が小さくなる', '地毯：传到楼下的声音小一点'], shelfNew: ['Shelves: less noise through that wall', '本棚。その壁ごしの音が小さくなる', '书架：隔着这面墙，声音小一点'],
  rugHow: ['Which room gets the rug? ({0})', 'どの部屋に敷く？（{0}）', '铺在哪一间？（{0}）'], shelfHow: ['Which wall gets the shelf? ({0})', 'どの壁に置く？（{0}）', '立在哪面墙？（{0}）'], own: ['have {0}', '手もち{0}', '还有 {0}'],
  sleeps: ['Asleep', 'ねる', '睡'], silent: ['Makes no sound', '音をたてない', '不出声'], bears: ['Awake, bears {0}', '起きていれば{0}まで平気', '醒着能忍 {0}'], likes: ['Likes', '好き', '爱听'],
  hears: ['{0}, {1}: {2}', '{1}、{0}　{2}', '{1}，{0}：{2}'], quietHere: ['Nothing bothers this one', '気になる音はない', '没有嫌吵的声音'],
  woken: ['woken', '起こされた', '被吵醒'], loud: ['too loud', 'うるさい', '太吵'], like: ['a pleasure', '聞いていたい', '爱听'], fine: ['all right', '平気', '还行'],
  wokenBy: ['Woken by: {0}', '{0}に起こされた', '被{0}吵醒'], loudBy: ['Too loud: {0}', '{0}がうるさい', '{0}太吵'], likeBy: ['Listening to: {0}', '{0}の音を聞いている', '隔着墙在听{0}'],
  passed: ['A quiet enough month', 'まあまあ静かな月', '还算安静的一个月'], failed: ["They'd like you to try again.", 'もうすこし、なんとかしてほしいそうです。', '大家希望你再想想办法。'],
  zero: ['Not one note under the door', '苦情の手紙、ゼロ', '门缝里一张字条也没有'], rent: ['Rent', '家賃', '房租'], movers: ['Moving {0}', '引っこし {0}人', '搬家 {0} 人'], moon: ['A moon in the ledger', '帳面に月のしるし', '账本盖上月亮印'],
  used: ['They are getting used to it: one bean more', 'みんな、すこし慣れてきた。豆ひとつぶん多く平気', '大家有点习惯了，上限多一颗豆'],
  treat: ['{0} hung up a picture', '{0}が絵を飾った', '{0}挂上了一幅画'], letter: ['A longer letter', 'すこし長い手紙', '一封长一点的信'],
  again: ['Move people round', '部屋を考えなおす', '再搬一搬'], save: ['{0} more and we can build. Same people, another month.', 'あと{0}で建てられる。同じ顔ぶれでもう一か月。', '再攒 {0} 就能盖楼。原班人马再住一个月。'],
  tip: ['Ask the porter', '門番に聞く', '问问看门人'], tipMove: ['{0} and {1} should swap, I think.', '{0}と{1}、入れかえたらどうだい。', '我看，{0}和{1}该换一换。'], tipTo: ['Try {0} in the empty room.', '{0}を空き部屋に移してごらん。', '把{0}搬到空着的那间试试。'], tipRug: ['A rug under {0} would help.', '{0}の部屋に、じゅうたんだね。', '{0}屋里该铺块地毯。'], tipShelf: ['A shelf beside {0} would help.', '{0}の横の壁に、本棚だね。', '{0}旁边那面墙，该立个书架。'], tipNone: ['One move won\'t do it. Try two.', '一人動かすだけじゃ無理だね。二人だ。', '只动一个不行，得动两个。'],
  undo: ['Back to last month', '先月にもどす', '退回上个月'], undoSure: ['Everything goes back to how last month began.', '先月のはじめに、まるごともどります。', '全部回到上个月开头的样子。'], yes: ['Go back', 'もどす', '退回去'], no: ['Stay', 'やめる', '算了'],
  solved: ['Nobody heard a thing they minded', 'だれも困っていない', '谁也没嫌吵'], most: ['Pleasures: {0}. Best: {1}', '好きな音 {0}　最高 {1}', '爱听的：{0}　最多：{1}'], notYet: ['Still {0}. It has to be none.', 'まだ{0}。ゼロにする。', '还有 {0} 点，要一点也没有。'], pz: ['No rugs, no shelves, no grudge at all', 'じゅうたんも本棚もなし。苦情ゼロに。', '不用地毯书架，一点怨气也不许有'],
  number: ['House number', '番地', '门牌号'], numberSub: ['The same number is the same house for everybody', '同じ番地なら、だれが見ても同じ家', '号码一样，谁来都是同一座楼'], openIt: ['Open', 'あける', '开门'],
  p_supper: ['After supper', '夕飯のあと', '晚饭以后'], p_early: ['Early', '朝はやく', '清早'], p_low: ['A low house', '低い家', '矮楼'], p_strings: ['Two instruments', '楽器がふたつ', '两把琴'], p_tall: ['Tall and narrow', '細長い家', '细高的楼'], p_light: ['The lighthouse', '灯台', '灯塔'], p_exam: ['Before the exam', '試験のまえ', '考试前夜'], p_moon: ['Full moon', '満月', '满月'],
  summer: ['Summer: windows open, neighbours hear more', '夏の夜。窓があいて、となりによく聞こえる', '夏夜：窗开着，隔壁听得更清楚'], snow: ['Snow: every sound is softer', '雪の月。どの音も小さくなる', '下雪：什么声音都轻一点'], kites: ['Kites: nobody home by day, all tell of it in the evening', 'たこ揚げの月。昼は留守、晩はみんなにぎやか', '放风筝：白天没人，晚上人人都更响'], newyear: ['New Year: nobody sleeps, evenings are louder', '年こしの月。だれもねない。晩はもっとにぎやか', '过年：谁也不睡，晚上更热闹'],
  court: ['Across the court you hear nearly everything', '中庭ごしは、ほとんどそのまま聞こえる', '隔着天井，几乎一点不减'],
  finale: ['Twenty people, one house', '二十人、ひとつ屋根の下', '二十个人，一座楼'], finaleSub: ['Listen. You arranged this.', '聞こえますか。あなたがならべた音です。', '听，这是你排出来的。'], open2: ['The house with a court is open now, and the empty houses too.', '中庭のある家と、空き家の問題が開きました。', '天井楼和空楼题都开门了。'],
};

export const NAMES: Record<string, W> = {
  porter: ['The porter', '門番さん', '看门的老先生'], girl: ['Piano girl', 'ピアノの子', '练琴的小姑娘'], nurse: ['Night nurse', '夜勤の看護師', '夜班护士'], baker: ['The baker', 'パン屋さん', '面包师'], parrot: ['Parrot lady', 'オウムの奥さん', '养鹦鹉的太太'],
  brush: ['The calligrapher', '書道の先生', '写毛笔字的人'], twins: ['The twins', 'ふたご一家', '双胞胎一家'], fixer: ['Radio mender', 'ラジオ直し', '修收音机的人'], sailor: ['Old sailor', '元船乗り', '退役船员'], tapper: ['Tap dancer', 'タップの人', '学踢踏舞的人'],
  couple: ['The newlyweds', '新婚さん', '新来的小两口'], student: ['Exam student', '受験生', '备考的学生'], joiner: ['The joiner', '大工さん', '木匠'], baby: ['Baby and mother', '赤ちゃんと母', '宝宝和妈妈'], voice: ['Voice actor', '声優さん', '配音演员'],
  cricket: ['Cricket keeper', 'コオロギの人', '养蟋蟀的先生'], cello: ['The cellist', 'チェロの人', '大提琴手'], runner: ['Morning runner', '朝走る人', '清早跑步的人'], lady: ['Lady of noise', '静けさ嫌いの人', '怕静的老太太'], silent: ['The nameless one', '名のらない人', '不说名字的房客'],
};
export const KINDS: Record<string, W> = {
  radio: ['radio', 'ラジオ', '收音机'], piano: ['strings and keys', 'ピアノや弦', '琴声'], steps: ['footsteps', '足音', '脚步'], knead: ['kneading', '生地をこねる音', '揉面'], bird: ['birds', '鳥', '鸟叫'], laugh: ['laughter', '笑い声', '笑声'], page: ['pages', 'ページの音', '翻书'], snore: ['snoring', 'いびき', '鼾声'], hammer: ['hammering', 'かなづち', '敲打'], cry: ['crying', '泣き声', '哭声'], talk: ['talking', '話し声', '说话'], cricket: ['crickets', '虫の声', '虫鸣'],
};
/** What each says at the door. */
export const HELLO: Record<string, W> = {
  porter: ['In my day the walls were thinner.', '昔の壁は、もっと薄かった。', '我那时候，墙还要薄。'], girl: ['I only play until bedtime. Mostly scales.', 'ねる時間までしか弾きません。だいたい音階です。', '我只弹到睡觉前，多半是音阶。'], nurse: ['Good night. Yes, I know what time it is.', 'おやすみなさい。ええ、朝なのは知ってます。', '晚安。对，我知道现在是早上。'],
  baker: ['Dough gets up at four. So do I.', '生地は四時に起きる。わたしもです。', '面团四点起床，我也是。'], parrot: ['He only says good morning. At six. Loudly.', 'おはようしか言わないの。朝の六時に、大声でね。', '它只会说早上好，六点整，喊着说。'], brush: ['One line a day. It needs a quiet hand.', '一日に一本の線。手が静かでないと。', '一天只写一笔，手要静。'],
  twins: ['We are two! We count as one!', 'ふたりです！　でも一軒ぶんです！', '我们是两个！算一家！'], fixer: ['At night the far stations come in.', '夜は遠くの局が入るんです。', '夜里才收得到远处的台。'], sailor: ['I sleep best with a radio going. Reminds me of the bridge.', 'ラジオが鳴ってるとよく眠れる。船の上みたいでな。', '开着收音机我睡得香，像在船上。'],
  tapper: ['Seven steps. I have learnt four.', 'ステップは七つ。四つ覚えました。', '一共七步，我学会了四步。'], couple: ['We laugh at everything just now.', '今は何を見ても笑っちゃって。', '我们俩最近看什么都想笑。'], student: ['The exam is in spring. It is always in spring.', '試験は春です。いつだって春なんです。', '春天考试。年年都是春天。'],
  joiner: ['A chair takes four days. Three of them are hammering.', '椅子は四日。うち三日はかなづちだ。', '一把椅子四天，三天在敲。'], baby: ['She has a lovely voice. You will see.', 'いい声してるんですよ。そのうちわかります。', '她嗓子很好，过几天你就知道了。'], voice: ['Today I am a dragon. Tomorrow a teapot.', '今日は竜の役。あしたは急須です。', '今天我演龙，明天演茶壶。'],
  cricket: ['There are nine of them. They take turns.', '九匹います。順番に鳴きます。', '一共九只，它们轮着叫。'], cello: ['It is bigger than me. It also pays rent.', 'わたしより大きいんです。家賃も払ってます。', '它比我还大，它也交房租。'], runner: ['I am out before the sun, back before the bread.', '日の出まえに出て、パンのまえに戻ります。', '太阳没出来我就出门，面包没出炉我就回来。'],
  lady: ['Quiet is for libraries.', '静かなのは図書館だけでいいの。', '安静是图书馆的事。'], silent: ['...', '……', '……'],
};
/** What the three say the month before they change. */
export const WARN: Record<string, W> = {
  girl: ['Next month a bigger piano comes. A real one!', '来月、大きいピアノが来るの。本物！', '下个月大琴就到了，真的那种！'], parrot: ['He has been listening to the cello. I am so sorry.', 'チェロをじっと聞いてるの。ごめんなさいね。', '它最近老盯着大提琴听，真对不起。'], baby: ['She slept through! Once. I think it will last.', '朝まで寝たんです！　一回だけ。でも続きそう。', '她睡了整夜！就一次，不过我看能成。'],
};
/** A longer letter, when a month has gone wrong twice. */
export const LETTER: Record<string, W> = {
  porter: ['I sat up forty years so that others could sleep. Now I would like my turn.', '四十年、人が眠れるように起きていました。今度はわたしの番だと思うのです。', '我守了四十年夜，好让别人睡。现在想轮到我睡一睡。'], girl: ['When it is loud I lose count, and then I start again from the beginning. Every time.', 'うるさいと数をまちがえて、はじめから弾きなおしです。毎回です。', '一吵我就数错拍子，数错就得从头弹，每次都是。'],
  nurse: ['Last night somebody held my hand until four. I told her to sleep. I would like to be good at it too.', 'ゆうべは四時まで手を握っていました。眠ってねと言いました。わたしも上手になりたいです。', '昨晚有位病人拉着我的手到四点，我劝她睡。我也想学会睡觉。'], baker: ['If I do not sleep in the evening, I put in the salt twice. You ate that bread.', '晩に眠れないと、塩を二回入れます。あなたもあのパンを食べましたよ。', '晚上没睡好，我会放两次盐。那天的面包你也吃了。'],
  parrot: ['He repeats what he hears at night. Please. I beg you.', '夜に聞いた音を、昼にまねするんです。お願いします。', '他夜里听见什么，白天就学什么。求你了。'], brush: ['A line cannot be corrected. Yesterday there was a thump, and now it is a fish.', '線は直せません。きのうドンと鳴って、線が魚になりました。', '一笔写下去改不了。昨天咚的一声，那一横变成了一条鱼。'],
  twins: ['We made a tent against the noise. It was nice. But we would like the bed.', '音よけのテントを作りました。楽しかったです。でもベッドがいいです。', '我们搭了帐篷挡声音，挺好玩的，可是还是想睡床。'], fixer: ['I wake at noon anyway. Between six and noon I am nobody. Leave me that.', '昼には起きます。それまでは、だれでもない時間がほしいのです。', '反正中午我就醒。早上那几个钟头，请让我谁也不是。'],
  sailor: ['At sea a sudden bang means get up. My legs still get up. Every time.', '海ではドンといえば起きろです。足がまだ勝手に起きます。', '在海上，一声响就是叫人起来。我的腿到现在还自己起来。'], tapper: ['I dance on tired feet, and then I am louder. You see how this goes.', '寝不足だと足が重くて、もっと音が大きくなります。わかりますよね。', '没睡好脚就重，脚重声音更大，你看这怎么好。'],
  couple: ['We had our first quarrel. It was about who should knock on the ceiling.', '初めてけんかしました。どっちが天井をつつくかで。', '我们第一次吵架了，吵的是谁去敲天花板。'], student: ['I have read this page eleven times. It is about silence.', 'このページを十一回読みました。静けさについての話です。', '这一页我读了十一遍，讲的是安静。'],
  joiner: ['I know, I know. Me of all people. But I only do it in daylight.', 'わかってます。おまえが言うなでしょう。でも昼しかやりません。', '我知道，轮不到我来说。可我只在白天敲。'], baby: ['She slept at last. I had just sat down. Then came the noise.', 'やっと寝て、やっと座ったところでした。そこへ、あの音です。', '她总算睡了，我刚坐下，声音就来了。'],
  voice: ['I recorded a love scene. There is a hammer in it now.', '愛の場面を録りました。かなづちが入っています。', '我录了一段情话，里面现在有把锤子。'], cricket: ['When it is loud in the morning they stop singing for days. So do I.', '朝うるさいと、虫が何日も鳴きません。わたしもです。', '早上一吵，它们几天不叫。我也几天不说话。'],
  cello: ['I play low so that I trouble nobody. I hoped somebody would notice.', 'だれのじゃまにもならないよう、低く弾いています。気づいてほしかった。', '我拉得低，就是怕打扰人，还盼着有人注意到。'], runner: ['I ran an extra hour, only to be tired enough. It did not work.', '疲れれば眠れると思って、一時間よけいに走りました。だめでした。', '我多跑了一小时，想累了总能睡着，没用。'],
  lady: ['I said noise. I did not say that noise.', 'にぎやかがいいとは言いました。あの音とは言ってません。', '我是说要热闹，没说要那种热闹。'], silent: ['Too loud. Thank you.', '大きいです。どうも。', '太响。谢谢。'],
};
export const HELP: { pic: string; w: W }[] = [
  { pic: 'k-piano', w: ['Drag people into rooms. On a full house they swap.', '人を部屋へ引っぱって入れます。人の上に置くと入れかわります。', '把人拖进房间，放到别人身上就互换。'] },
  { pic: 'arc-bad', w: ['Sound goes through walls: best to the room below, less to the sides and up, hardly to the corners.', '音は壁を通ります。真下にいちばん、横と上はすこし、ななめはほとんど届きません。', '声音会穿墙：正楼下最响，隔壁和楼上轻一些，斜对角几乎听不见。'] },
  { pic: 'i-moon', w: ['A sleeper minds every sound. Awake, everybody bears a little.', '眠っている人は、どんな音でも起きます。起きていれば、すこしは平気。', '睡着的人什么都嫌吵，醒着的人能忍一点。'] },
  { pic: 'flower', w: ['Everybody has sounds they like. Two of them a day make them happy, and pay more rent.', 'だれにも好きな音があります。二種類聞こえるとごきげんで、家賃も上がります。', '每个人都有爱听的声音，一天听到两种就高兴，房租也多。'] },
  { pic: 'bean', w: ['Tap the sun to live a month. Few enough beans, and the next one arrives.', 'おひさまで一か月。豆の数がおさまれば、次の人が来ます。', '点太阳过一个月。豆子不超过格子，就会来新房客。'] },
];
