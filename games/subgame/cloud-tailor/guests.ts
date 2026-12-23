// The Tailor Above the Clouds, the twelve guests: where they are going, what they wish for, and how one can tell.
// Every wish can be read from the guest's own words; `hint` says it plainly. Texts are English, Japanese, Chinese.
import { dye, garment, main, PATTERNS, seen, worn, type Choice, type Look, type T } from './wardrobe';

export interface Wish {
  /** The guest's words, on the slip of paper. */
  note: T;
  /** Said plainly when asked. */
  hint: T;
  /** Said the moment it comes true. */
  glad: T;
  test: (l: Look) => boolean;
}
export interface Guest {
  id: string; name: T; at: string; place: T;
  own: Look;
  talk: readonly T[];
  wishes: readonly [Wish, Wish, Wish];
  /** Said at the place, with one, two or three wishes met. */
  there: readonly [T, T, T];
  /** The card that comes back with the parcel. */
  card: T;
  gift: readonly string[];
}

// ───────── Ways to look at an outfit ─────────
const c = (id: string, stuff: Choice['stuff'], pattern: Choice['pattern'], a: string, b = 'cream', trim: Choice['trim'] = 'none'): Choice => ({ id, stuff, pattern, a, b, trim });
/** What covers the legs: a dress or a bottom. */
const lower = (l: Look) => garment((l.dress ?? l.bottom)!.id);
const grounds = (l: Look) => main(l).map((v) => dye(v.a));
const anyMain = (l: Look, f: (v: Choice) => boolean) => main(l).some(f);
const allMain = (l: Look, f: (v: Choice) => boolean) => main(l).every(f);
const motif = (id: string) => !!PATTERNS.find((p) => p.id === id)?.tile;
const flutters = (l: Look) => !!l.neck || l.outer?.id === 'o-shawl' || l.outer?.id === 'o-cape' || worn(l).some((v) => v.trim === 'fringe');

export const GUESTS: readonly Guest[] = [
  {
    id: 'linnet', name: ['Linnet', 'リネット', '莉奈特'], at: 'at-ridge', place: ['The wind station on the ridge', '尾根の風の観測所', '山脊上的测风站'],
    own: { dress: c('d-shirt', 'linen', 'plain', 'grey'), shoes: c('s-strap', 'cotton', 'plain', 'walnut') },
    talk: [
      ['Oh. You are not Veshka. The sign still says Veshka.', 'あれ、ヴェシュカさんじゃない。看板はまだヴェシュカさんなのに。', '咦，你不是薇什卡。招牌上还写着薇什卡呢。'],
      ['Never mind. Tomorrow I start at the wind station. I read the instruments, up on the ridge, all by myself, and it freezes there even in May.', 'まあいいか。あした、風の観測所で働きはじめるんです。尾根の上でひとり、計器を読む仕事。五月でも凍るんですって。', '算了。我明天去测风站上班，一个人在山脊上看仪器。听说那里五月还结冰。'],
      ['Twice a day I climb the mast. Forty rungs. In this dress I would be a flag.', '日に二回、柱にのぼります。はしご四十段。このワンピースじゃ、わたしが旗になっちゃう。', '一天要爬两次杆子，四十级。穿这条裙子上去，我自己就成了旗子。'],
      ['And the people in the valley look up through a telescope to see whether I am still there. Make it easy for them.', 'それと、ふもとの人が望遠鏡で「まだいるかな」って見てくれるそうなので、見つけやすくしてあげて。', '还有，山谷里的人会用望远镜看我还在不在。让他们好找一点吧。'],
    ],
    wishes: [
      { note: ['It freezes there even in May.', '五月でも凍るんですって。', '那里五月还结冰。'], hint: ['Something to put over, and wool somewhere: top, bottom or over.', 'はおるものがほしいな。それと、どこかにウールを。', '要有一件外搭，上衣、下装或外搭里再有一件羊毛的。'], glad: ['Warm! I can feel my ears again.', 'あったかい！ 耳がもどってきた。', '好暖和！耳朵又回来了。'], test: (l) => !!l.outer && anyMain(l, (v) => v.stuff === 'wool') },
      { note: ['Forty rungs, twice a day.', 'はしご四十段、日に二回。', '四十级梯子，一天两次。'], hint: ['Trousers, please. I want to climb, not to flap.', 'パンツがいいです。はためかずに、のぼりたい。', '给我裤子吧。我是去爬的，不是去飘的。'], glad: ['Look, I can lift my knee up to here.', 'ほら、ひざがここまで上がる。', '你看，膝盖能抬到这儿。'], test: (l) => !!lower(l).trousers },
      { note: ['They look for me with a telescope.', '望遠鏡でさがしてくれるんです。', '他们用望远镜找我。'], hint: ['Red or orange, on something big. You see that even in fog.', '大きいところに赤かオレンジを。霧の中でも見えるから。', '大件的衣服用红色或橙色，雾里也看得见。'], glad: ['Nobody will lose me in this!', 'これなら迷子になりませんね！', '穿这个，谁也弄不丢我！'], test: (l) => grounds(l).some((d) => d.of === 'red' || d.of === 'orange') },
    ],
    there: [
      ['It is colder than I thought. But I am here!', '思ったより寒い。でも、来ちゃいました！', '比我想的还冷。不过，我来啦！'],
      ['The mast sings in the wind. I think we will get along.', '柱が風で歌ってる。仲よくなれそうです。', '杆子在风里唱歌。我们应该处得来。'],
      ['Down there somebody is waving a bed sheet. They found me at once!', '下でだれかがシーツをふってる。もう見つかっちゃった！', '山下有人在挥床单。他们一眼就找到我了！'],
    ],
    card: ['Wind 9, clouds from the west, tea excellent. I drew the clouds for you while it was calm: weave them into something. L.', '風力九、雲は西から、お茶は最高。なぎの間に雲を写したので、布にしてください。 L', '风力九级，云从西边来，茶很好喝。没风的时候我把云画了下来，你织进布里吧。莉'],
    gift: ['cloud', 'o-shawl'],
  },
  {
    id: 'baltasar', name: ['Baltasar', 'バルタザール', '巴尔塔萨'], at: 'at-orchard', place: ['A wedding in the orchard', '果樹園の結婚式', '果园里的婚礼'],
    own: { top: c('t-sweater', 'wool', 'check', 'walnut', 'moss'), bottom: c('b-slim', 'wool', 'plain', 'walnut'), shoes: c('s-lace', 'cotton', 'plain', 'coal') },
    talk: [
      ['The basket creaked. It has never creaked with Veshka\'s other guests, I am told.', 'かごが、きしんだよ。ほかのお客のときは、きしまないそうだね。', '篮子嘎吱响了。听说别的客人来，它从来不响。'],
      ['My daughter is getting married on Saturday, among my own apple trees. I want to look like the father of the bride, not like the man who brings the crates.', '土曜に娘が結婚するんだ。うちのりんごの木の下でね。木箱を運ぶ人じゃなく、花嫁の父に見えたい。', '我女儿星期六结婚，就在我自己的苹果树下。我要像新娘的父亲，别像搬箱子的。'],
      ['Last time I wore a big pattern, an aunt tried to sit down on me. I am round enough for a sofa as it is.', 'この前、大きな柄を着たら、おばさんがわたしに座ろうとした。ただでさえ、ソファみたいな体だから。', '上次我穿了件大花的，有位阿姨差点坐到我身上。我这身材本来就像沙发。'],
      ['And I have to dance. She made me promise. In wool I melt after the first waltz.', 'それに、踊らないと。約束させられてね。ウールだと一曲目でとけてしまう。', '我还得跳舞，她逼我答应的。穿羊毛的话，第一支华尔兹我就化了。'],
    ],
    wishes: [
      { note: ['The father of the bride, not the man with the crates.', '木箱の人じゃなく、花嫁の父。', '是新娘的父亲，不是搬箱子的。'], hint: ['A bow at the neck. Then everybody knows it is a feast.', '首もとにリボンタイを。それでお祝いだとわかる。', '脖子上来个大蝴蝶结，谁都知道今天是喜事。'], glad: ['Ha! Now I look like a present myself.', 'はは！ わたしが贈り物みたいだ。', '哈！我自己都像份礼物了。'], test: (l) => l.neck?.id === 'n-bow' },
      { note: ['An aunt tried to sit down on me.', 'おばさんがわたしに座ろうとした。', '有位阿姨差点坐到我身上。'], hint: ['Plain cloth, or thin quiet stripes. On everything big.', '大きいところは無地か、細いしまで。', '大件的都用素色，或者安静的细条纹。'], glad: ['Calm as a pond. Nobody will sit on this.', '池みたいに静かだ。もうだれも座らない。', '安安静静的，像池塘。没人会坐上来了。'], test: (l) => allMain(l, (v) => v.pattern === 'plain' || v.pattern === 'pinstripe' || v.pattern === 'herringbone') },
      { note: ['In wool I melt after the first waltz.', 'ウールだと一曲目でとける。', '穿羊毛，第一支舞就化了。'], hint: ['Cotton, linen, silk: whatever lets the air in. No wool, no velvet.', '綿か麻か絹、風が通るのを。ウールとベルベットはなしで。', '棉、麻、丝，透气就行。别用羊毛，也别用丝绒。'], glad: ['I can breathe! One, two, three, one, two, three …', '息ができる！ いち、に、さん、いち、に、さん……', '能喘气了！一二三，一二三……'], test: (l) => allMain(l, (v) => v.stuff !== 'wool' && v.stuff !== 'velvet') },
    ],
    there: [
      ['She laughed when she saw me. The good kind of laugh.', '娘が、わたしを見て笑ったよ。いいほうの笑いだ。', '她一看见我就笑了，是好的那种笑。'],
      ['Four dances! And the aunt sat on a chair.', '四曲も踊った！ おばさんは椅子に座ってくれたよ。', '跳了四支舞！那位阿姨这回坐的是椅子。'],
      ['She said: Papa, you are the only tree here that wears a bow. Then we both had to look at the blossoms for a while.', '「パパ、リボンをした木はパパだけね」だって。それからふたりとも、しばらく花を見ていたよ。', '她说：“爸爸，这里只有你这棵树系着蝴蝶结。”然后我们俩都看了好一会儿苹果花。'],
    ],
    card: ['Dear tailor, she kept one branch, I kept the bow. Here are the blossoms, pressed, and a bolt of silk from the tablecloth that was left over. B.', '仕立屋さん、娘は枝を一本、わたしはリボンをとっておくよ。押し花と、テーブルクロスのあまりの絹を送ります。 B', '亲爱的裁缝：她留了一根花枝，我留了蝴蝶结。寄上压好的花，还有桌布剩下的一匹丝绸。巴'],
    gift: ['flower', 'silk', 'h-felt'],
  },
  {
    id: 'imara', name: ['Imara', 'イマラ', '伊玛拉'], at: 'at-concert', place: ['Her last concert', '最後の演奏会', '她的告别音乐会'],
    own: { top: c('t-shirt', 'cotton', 'plain', 'cream'), bottom: c('b-pleat', 'cotton', 'plain', 'grey'), shoes: c('s-lace', 'cotton', 'plain', 'walnut') },
    talk: [
      ['Fifty-one years I have stood with my back to people. On Friday I do it for the last time.', '五十一年、お客さまに背中を向けて立ってきました。金曜が最後です。', '我背对着观众站了五十一年。星期五是最后一次。'],
      ['A conductor should be one long line. When the hem ends at the knee, the eye stops there, and so does the music.', '指揮者は、一本の長い線であるべきなの。すそがひざで終わると、目もそこで止まる。音楽もね。', '指挥应该是一条长长的线。裙摆停在膝盖，眼睛就停在那儿，音乐也停在那儿。'],
      ['Deep colours, please. The stage is loud enough by itself.', '深い色にしてくださいな。舞台は、それだけでじゅうぶんにぎやかですから。', '颜色要深。舞台本身已经够热闹了。'],
      ['Only … Veshka used to say: leave them one small light to remember. I never understood where she meant to put it.', 'ただ……ヴェシュカはよく言っていました。「思い出すための小さな光をひとつ残しなさい」。どこに置くのか、わからずじまい。', '不过……薇什卡总说：给他们留一点小小的光，好记住你。我一直没弄懂那光该放在哪儿。'],
    ],
    wishes: [
      { note: ['One long line.', '一本の長い線。', '一条长长的线。'], hint: ['Down to the ankles: a long skirt, wide trousers or a long dress.', 'くるぶしまで。長いスカートか、ワイドパンツか、長いドレス。', '要到脚踝：长裙、阔腿裤或者长礼服。'], glad: ['Yes. Now the eye can travel.', 'ええ。目が旅をできますね。', '对。眼睛可以一路走下去了。'], test: (l) => lower(l).long === 4 },
      { note: ['The stage is loud enough by itself.', '舞台はそれだけでにぎやか。', '舞台本身已经够热闹了。'], hint: ['Dark ground on everything big: ink, plum, lake, walnut, charcoal.', '大きいところはみな深い色で。藍、すもも、みずうみ、くるみ、炭。', '大件都用深底色：墨蓝、李子紫、湖蓝、胡桃棕、炭黑。'], glad: ['There. Silence, before the first note.', 'そう。最初の音の前の、静けさ。', '就是这样。第一个音之前的安静。'], test: (l) => grounds(l).every((d) => d.dark) },
      { note: ['One small light to remember.', '思い出すための小さな光。', '一点小小的光，好记住我。'], hint: ['Silk catches the lamps. One piece of it is enough.', '絹は灯りを受けます。ひとつでじゅうぶん。', '丝绸会接住灯光。有一件就够了。'], glad: ['Oh. When I lift my hand, it answers.', 'まあ。手を上げると、光がこたえる。', '啊。我一抬手，它就应一声。'], test: (l) => worn(l).some((v) => v.stuff === 'silk') },
    ],
    there: [
      ['They stood up. I heard the chairs.', 'みなさん、立ってくれました。椅子の音でわかるの。', '他们站起来了。我听见了椅子的声音。'],
      ['For once I turned round before the end. So many faces, all these years.', '終わる前に、はじめてふり向いたの。こんなにたくさんの顔が、ずっとそこに。', '这一次，我在结束之前转过身去。这么多张脸，这么多年。'],
      ['Now I know where the light belongs. It was never on the dress. But the dress showed them where to look.', '光をどこに置くのか、わかりました。服の上ではなかったのね。でも、服が教えてくれた。', '我知道那光该放在哪儿了。从来不在衣服上，不过衣服告诉了他们该往哪儿看。'],
    ],
    card: ['I sleep until nine now. The curtain of the old hall was going to be thrown away; velvet like that is not made any more. Give it something to do. Imara', 'いまは九時まで寝ています。古いホールの幕が捨てられるところでした。もう作られていないベルベットです。仕事をあげてください。 イマラ', '我现在每天睡到九点。老音乐厅的幕布差点被扔掉，这样的丝绒已经没人织了。给它找点事做吧。伊玛拉'],
    gift: ['velvet', 'd-gown', 't-ruffle'],
  },
  {
    id: 'teo', name: ['Teo', 'テオ', '特奥'], at: 'at-hill', place: ['The harvest dance on the hill', '丘の収穫おどり', '山坡上的丰收舞会'],
    own: { top: c('t-shirt', 'linen', 'plain', 'white'), bottom: c('b-wide', 'cotton', 'plain', 'coal'), shoes: c('s-lace', 'cotton', 'plain', 'coal') },
    talk: [
      ['Ta-da! Two years ago a cart went over my leg. This is the new one. It has better manners than the old one.', 'じゃーん！ 二年前、荷車に足をひかれてさ。これが新しいほう。前のより行儀がいいんだ。', '当当！两年前一辆大车压了我的腿。这是新的一条，比原来那条还有礼貌。'],
      ['Everybody always gives me long trousers. Very kind of them. But I polished it for an hour!', 'みんな、長いズボンばっかりくれるんだよ。親切にね。でもさ、一時間もみがいたんだぜ！', '大家老是送我长裤，好意我懂。可是我擦了它一个小时！'],
      ['On the hill they dance until the lanterns are empty. Dress me like the fields down there, just before the harvest.', '丘の上では、ちょうちんの油が切れるまで踊るんだ。刈りいれ前の畑みたいな服にしてよ。', '山坡上要一直跳到灯笼没油。把我打扮成收割前的田野吧。'],
      ['And when I turn, something should come round a moment after me. My grandmother says that is the difference between turning and dancing.', 'それと、くるっと回ったとき、ちょっと遅れてついてくるものがほしい。回るのと踊るのの違いはそこだって、ばあちゃんが。', '还有，我转圈的时候，得有样东西慢我半拍跟过来。我奶奶说，这就是转圈和跳舞的区别。'],
    ],
    wishes: [
      { note: ['I polished it for an hour!', '一時間もみがいたんだぜ！', '我擦了它一个小时！'], hint: ['Let people see the leg! Nothing longer than the knee, and no tall boots.', '足を見せたいんだ！ ひざまでの丈で、ロングブーツはなし。', '让大家看见这条腿！长度到膝盖为止，也别穿长靴。'], glad: ['There it is! Shining like a trumpet.', '見えた！ ラッパみたいに光ってる。', '露出来了！亮得像把小号。'], test: (l) => lower(l).long === 2 && !(l.shoes && garment(l.shoes.id).high) },
      { note: ['Like the fields before the harvest.', '刈りいれ前の畑みたいに。', '像收割前的田野。'], hint: ['Honey, apricot, walnut, moss: two of them on the big pieces.', 'はちみつ、あんず、くるみ、苔。大きいところに、その中から二色。', '蜂蜜黄、杏色、胡桃棕、苔绿，大件上要有其中两种。'], glad: ['I smell bread.', 'パンのにおいがする。', '我闻到面包味了。'], test: (l) => new Set(main(l).flatMap((v) => (v.pattern === 'plain' ? [v.a] : [v.a, v.b])).filter((v) => ['gold', 'apricot', 'walnut', 'moss'].includes(v))).size >= 2 },
      { note: ['Something that comes round a moment after me.', 'ちょっと遅れてついてくるもの。', '慢我半拍跟过来的东西。'], hint: ['A scarf, a bow, a shawl: anything that flies.', 'マフラーでもリボンでもショールでも、ひらひらするものなら。', '围巾、蝴蝶结、披肩，能飘起来的都行。'], glad: ['Wait … wait … there it comes! Ha!', '待って……待って……来た！ ははっ！', '等等……等等……跟上来了！哈哈！'], test: flutters },
    ],
    there: [
      ['I danced with a baker, a goat and my grandmother.', 'パン屋と、ヤギと、ばあちゃんと踊った。', '我跟面包师、一头山羊和我奶奶都跳了。'],
      ['A little boy asked whether he can have one too. I said: only if you polish it.', 'ちびっこが「ぼくもほしい」って。「みがくならな」って言っといた。', '有个小男孩问，他能不能也要一条。我说：肯擦就行。'],
      ['Grandmother looked at me for a long time. Then she said: Now you are dancing.', 'ばあちゃんが長いこと見てて、それから言ったんだ。「それが、踊るってことだよ」', '奶奶看了我很久，然后说：“这才叫跳舞。”'],
    ],
    card: ['The lanterns lasted till four. Grandmother sends her old breeches. She says they have turned enough and want to dance. T.', 'ちょうちんは四時までもった。ばあちゃんが古いニッカーをくれるって。「もう回るのはあきた、踊りたい」ってさ。 T', '灯笼一直亮到四点。奶奶把她的旧灯笼裤寄给你，她说它转够了，想跳舞。特'],
    gift: ['b-knicker', 'fringe', 'diamond'],
  },
  {
    id: 'halla', name: ['Halla', 'ハッラ', '哈拉'], at: 'at-beach', place: ['Her first day at the beach', 'はじめての海水浴場', '第一次去海滩'],
    own: { top: c('t-roll', 'wool', 'plain', 'grey'), bottom: c('b-slim', 'wool', 'plain', 'coal'), outer: c('o-coat', 'wool', 'plain', 'grey'), shoes: c('s-boots', 'cotton', 'plain', 'coal') },
    talk: [
      ['Thirty years captain of the ferry. I know every wave of this sea. From above.', '連絡船の船長を三十年。この海の波なら、ひとつ残らず知ってるよ。上からね。', '我当了三十年渡船船长。这片海的每一道浪我都认识，从上面认识的。'],
      ['Today I am going to lie on the beach. I have never done it. How do people do that? Do they have a schedule?', 'きょうは浜で寝ころぶ。やったことがないんだ。みんな、どうやってるんだい？ 時刻表はあるのかい？', '今天我要去海滩上躺着。从来没躺过。大家是怎么躺的？有时刻表吗？'],
      ['The uniform was grey. Grey, white, black, navy. I had it washed, folded it, and gave it back. Never again.', '制服は灰色だった。灰、白、黒、紺。洗って、たたんで、返してきた。もうたくさん。', '制服是灰的。灰、白、黑、藏青。我洗干净，叠好，还了。再也不穿那些颜色。'],
      ['It is hot down there, and I burn like toast. My nose above all.', '下は暑いし、あたしはパンみたいに焼けるんだよ。とくに鼻がね。', '下面可热了，我一晒就跟吐司似的，尤其是鼻子。'],
    ],
    wishes: [
      { note: ['It is hot down there.', '下は暑いよ。', '下面可热了。'], hint: ['Cotton or linen, and nothing over it. I want to feel the air.', '綿か麻で、はおるものはなし。風を感じたいんだ。', '棉布或亚麻，外面什么也别披。我要吹吹风。'], glad: ['So that is what wind is like without a coat.', 'コートなしの風って、こんななんだね。', '原来不穿大衣的时候，风是这样的。'], test: (l) => !l.outer && allMain(l, (v) => v.stuff === 'cotton' || v.stuff === 'linen') },
      { note: ['My nose above all.', 'とくに鼻がね。', '尤其是鼻子。'], hint: ['A hat with a brim as wide as a deck.', '甲板くらいつばの広い帽子を。', '来一顶帽檐像甲板那么宽的帽子。'], glad: ['Under here it is evening already.', 'この下は、もう夕方だ。', '帽子底下已经是傍晚了。'], test: (l) => !!l.hat && !!garment(l.hat.id).brim },
      { note: ['Grey, white, black, navy. Never again.', '灰、白、黒、紺。もうたくさん。', '灰、白、黑、藏青，再也不穿。'], hint: ['Colour! And a pattern as well, while we are at it.', '色だよ！ ついでに柄もつけておくれ。', '要颜色！顺便再来点花样。'], glad: ['If my crew could see me! No: I hope they do.', '乗組員が見たら！ いや、見てほしいね。', '要是船员们看见我！不，我就想让他们看见。'], test: (l) => grounds(l).every((d) => !['grey', 'white', 'black'].includes(d.of) && d.id !== 'ink') && anyMain(l, (v) => v.pattern !== 'plain') },
    ],
    there: [
      ['I lay down at ten o\'clock sharp. At ten past ten I had sand everywhere.', '十時ちょうどに寝ころんだ。十時十分には、体じゅう砂だらけだ。', '十点整准时躺下。十点十分，浑身都是沙子。'],
      ['The ferry went by and blew its horn. Three times. That is against the rules!', '連絡船が通って、汽笛を鳴らした。三回も。規則違反だよ！', '渡船开过去，鸣了三声笛。这可违反规定！'],
      ['I went in up to the chin. Thirty years, and it turns out the sea is warm.', 'あごまで入ったよ。三十年たって、やっとわかった。海はあったかい。', '我一直走到水没过下巴。三十年了，原来海是暖的。'],
    ],
    card: ['Went swimming with some little fish. No schedule whatsoever. Drew them for you. Also you may have my idea of a skirt: three decks! Halla', '小魚たちと泳いだ。時刻表なんかない。写生したから送るよ。スカートの案もひとつ。三階建て！ ハッラ', '跟一群小鱼一块儿游了泳，完全没有时刻表。画下来寄给你。再送你一个裙子的主意：三层甲板！哈拉'],
    gift: ['fish', 'b-tier', 'waves'],
  },
  {
    id: 'wen', name: ['Wen', 'ウェン', '阿文'], at: 'at-glasshouse', place: ['His sister\'s glasshouse', '妹の温室', '妹妹的温室'],
    own: { top: c('t-roll', 'cotton', 'plain', 'grey'), bottom: c('b-slim', 'cotton', 'plain', 'grey'), shoes: c('s-lace', 'cotton', 'plain', 'grey') },
    talk: [
      ['Good morning. Eleven steps from the basket to your door. The third one creaks. I see nothing, but I hear quite a lot.', 'おはようございます。かごから戸口まで十一歩。三歩めがきしみますね。目は見えませんが、耳はなかなかです。', '早上好。从篮子到门口十一步，第三步会响。我看不见，不过听得挺多。'],
      ['When other people choose clothes, they look at them. I shake hands with them. Three different handshakes would be nice.', 'みなさんは服を見て選ぶ。わたしは握手して選びます。三種類の握手ができるとうれしいな。', '别人挑衣服用看的，我是跟它们握手。最好能有三种不一样的握法。'],
      ['Only not at my neck. I listen with my neck, if you know what I mean.', 'ただ、首にはなにもつけないで。首で聞いているようなものなので。', '不过脖子那儿别放东西。我好像是用脖子在听的，你明白吧。'],
      ['My sister grows lemons under glass. She says I always come dressed as rain. Once I would like to come as the weather she is waiting for.', '妹が温室でレモンを育てています。「兄さんはいつも雨の格好ね」と言われるので、一度くらい、妹が待っている天気で行きたい。', '我妹妹在温室里种柠檬。她说我每次都穿得像下雨天。这回我想穿成她盼着的那种天气。'],
    ],
    wishes: [
      { note: ['Three different handshakes.', '三種類の握手。', '三种不一样的握法。'], hint: ['Three different stuffs on me, to touch. Shoes and hat count as well.', 'さわって違う布を三種類。くつや帽子も数に入ります。', '身上要有三种不同的料子，摸得出来。鞋和帽子也算。'], glad: ['Smooth … rough … and this one hums. Delighted to meet you all.', 'すべすべ……ざらざら……これはうなってる。みなさん、はじめまして。', '滑的……糙的……这个还嗡嗡响。各位，幸会。'], test: (l) => new Set(worn(l).map((v) => v.stuff)).size >= 3 },
      { note: ['I listen with my neck.', '首で聞いているんです。', '我是用脖子在听的。'], hint: ['No scarf, no bow, no high collar, no shawl.', 'マフラーもリボンも高いえりもショールも、なしで。', '不要围巾、蝴蝶结、高领，也不要披肩。'], glad: ['Thank you. Now I can hear the clouds go by.', 'ありがとう。雲の通る音が聞こえます。', '谢谢。我能听见云走过去了。'], test: (l) => !l.neck && !(l.top && garment(l.top.id).collar) && l.outer?.id !== 'o-shawl' && l.outer?.id !== 'o-cape' },
      { note: ['The weather she is waiting for.', '妹が待っている天気。', '她盼着的那种天气。'], hint: ['Sun! Honey or apricot on something big. You will have to tell me when it is there.', 'お日さまです！ 大きいところに、はちみつ色かあんず色を。のせたら教えてください。', '太阳！大件上用蜂蜜黄或者杏色。用上了你得告诉我一声。'], glad: ['It is there? Yes. My hands are warmer on this side.', 'ありますか？ ああ、こちら側の手があたたかい。', '用上了？对，这一边的手是暖的。'], test: (l) => grounds(l).some((d) => d.of === 'yellow' || d.of === 'orange') },
    ],
    there: [
      ['She put a lemon into my hand and said nothing. So it was all right.', '妹は黙ってレモンをわたしの手にのせました。合格ですね。', '她往我手里放了个柠檬，什么也没说。那就是行了。'],
      ['Seven kinds of leaves today. One of them is furry like your velvet.', 'きょうは葉が七種類。ひとつは、あなたのベルベットみたいに毛がはえていました。', '今天摸了七种叶子，有一种毛茸茸的，像你的丝绒。'],
      ['She laughed out loud at the door. She said: Finally. Come in, sun.', '戸口で声をあげて笑ってくれました。「やっと来た。お入り、お日さま」って。', '她在门口就笑出了声，说：“总算来了。进来吧，太阳。”'],
    ],
    card: ['These leaves are drawn with my finger in the wet soil, then she traced them. She says they are quite right. I say: of course. Wen', '湿った土に指で描いた葉っぱです。妹がなぞってくれました。「ちゃんと合ってる」と言うので「もちろん」と。 ウェン', '这些叶子是我用手指画在湿土上的，再由妹妹描下来。她说画得很准。我说：当然。阿文'],
    gift: ['leaf', 'd-robe'],
  },
  {
    id: 'oskar', name: ['Oskar', 'オスカル', '奥斯卡'], at: 'at-market', place: ['A tiny stage at the night market', '夜市の小さな舞台', '夜市的小舞台'],
    own: { top: c('t-sweater', 'wool', 'plain', 'walnut'), bottom: c('b-wide', 'cotton', 'plain', 'walnut'), shoes: c('s-lace', 'cotton', 'plain', 'walnut') },
    talk: [
      ['Um. Hello. Is it … am I disturbing you? I can come back. In a year or so.', 'あの、こんにちは。その、おじゃまでしたら、出なおします。一年後とかに。', '那个，你好。我……打扰了吗？我可以改天再来。明年也行。'],
      ['I wrote a poem. They let anybody read at the night market. Tonight anybody is me.', '詩を書いたんです。夜市では、だれでも朗読していいそうで。今夜の「だれでも」は、ぼくです。', '我写了一首诗。夜市上谁都可以上台念。今晚这个“谁”就是我。'],
      ['The paper has to be somewhere close. If I hold it the whole time, it gets wet.', '紙は、すぐ近くに入れておかないと。ずっと持ってると、汗でぬれるので。', '那张纸得放在手边。一直捏着，会被汗弄湿。'],
      ['Could you make me brave? Only in one spot. If everything is brave, I will not come out from behind the curtain. And I need something to hide under, just in case.', '勇敢にしてもらえますか？ 一か所だけ。全部が勇敢だと、幕のうしろから出られないので。あと、もしものとき、かくれるものも。', '能让我勇敢一点吗？就一处。要是到处都勇敢，我会躲在幕布后面不出来的。另外得有个东西能让我躲一躲，以防万一。'],
    ],
    wishes: [
      { note: ['The paper has to be close.', '紙はすぐ近くに。', '那张纸得放在手边。'], hint: ['Something with pockets: slim trousers, a waistcoat or the long cardigan.', 'ポケットのある服を。細身のパンツか、ベストか、ロングカーディガン。', '要有口袋：修身长裤、马甲或者长开衫。'], glad: ['It fits exactly! The poem, I mean.', 'ぴったり入った！ あ、詩がです。', '正好装得下！我是说那首诗。'], test: (l) => worn(l).some((v) => garment(v.id).pockets) },
      { note: ['Brave. Only in one spot.', '勇敢に。一か所だけ。', '勇敢一点，就一处。'], hint: ['One piece in a bright colour, one only: coral, honey, apricot or rose. The rest quiet.', '明るい色はひとつだけ。さんごか、はちみつか、あんずか、ばら色。あとは静かに。', '只要一件亮的：珊瑚红、蜂蜜黄、杏色或玫瑰粉，其余的都安静些。'], glad: ['There. If I get stuck, I will look at that.', 'これだ。つまったら、ここを見ます。', '就是它。要是卡住了，我就看看这儿。'], test: (l) => worn(l).filter((v) => dye(v.a).bright).length === 1 },
      { note: ['Something to hide under, just in case.', 'もしものとき、かくれるもの。', '能躲一躲的东西，以防万一。'], hint: ['A hat with a brim, or a scarf up to the nose.', 'つばのある帽子か、鼻まで上がるマフラー。', '有檐的帽子，或者能拉到鼻子的围巾。'], glad: ['I am gone. … Still gone. … All right, here I am again.', 'いません。……まだいません。……はい、もどりました。', '我不见了。……还是不见。……好了，我又回来了。'], test: (l) => l.neck?.id === 'n-scarf' || (!!l.hat && !!garment(l.hat.id).brim) },
    ],
    there: [
      ['I read it! Very fast. I think it was over before anyone noticed.', '読みました！ すごい速さで。だれも気づかないうちに終わったかも。', '我念了！念得飞快，可能谁都没发现就念完了。'],
      ['Somebody shouted: Again! I thought they meant: go away. But they meant again.', '「もう一回！」って声がして。「帰れ」かと思ったら、ほんとにもう一回でした。', '有人喊“再来一遍！”我以为是叫我走开。结果真的是再来一遍。'],
      ['I did not hide once. I only knew that I could. Is that how it works for everybody?', '一度もかくれませんでした。かくれられるって、わかってただけ。みんな、そうなんですか？', '我一次也没躲。只是知道自己随时能躲。大家都是这样的吗？'],
    ],
    card: ['Enclosed: the poem (do not read it aloud!), and the sky over the stage, as I remember it. There were more stars than people. Oskar', '同封：詩（声に出して読まないで！）と、舞台の上の空、おぼえているかぎり。人より星のほうが多かった。 オスカル', '随信附上那首诗（千万别念出声！），还有舞台上空的星星，凭记忆画的。星星比人多。奥斯卡'],
    gift: ['star', 'stitch', 'herringbone'],
  },
  {
    id: 'suzu', name: ['Suzu', 'すず', '铃婆婆'], at: 'at-tram', place: ['The old tram stop by the school', '学校前の電停', '学校门口的老电车站'],
    own: { dress: c('d-shirt', 'linen', 'plain', 'grey'), outer: c('o-cardigan', 'wool', 'plain', 'grey'), shoes: c('s-lace', 'cotton', 'plain', 'coal') },
    talk: [
      ['At this same stop, sixty-four years ago, Haru and I said: see you tomorrow. Then her family moved in the night.', '六十四年前、この電停で、はるちゃんと「またあした」って言って別れたの。その晩、はるちゃんは引っ越してしまった。', '六十四年前，就在这个车站，我和小春说了声“明天见”。那天夜里，她家就搬走了。'],
      ['Last week a letter came. Tomorrow at three, she writes. Just like that.', '先週、手紙が来たのよ。「あした三時に」って。それだけ。', '上星期来了一封信，说“明天三点”。就这么一句。'],
      ['How is she to know me? I had plaits then. What I still have is a photograph: dots on my dress, and a ribbon.', 'どうやってわたしだとわかるかしら。あのころは、おさげだった。残っているのは写真だけ。水玉の服に、リボン。', '她怎么认得出我呢？我那时候梳着辫子。现在只剩一张照片：波点的衣服，还有缎带。'],
      ['The photograph has no colour. But I know it was blue. We both had blue, from the same bolt.', '写真に色はないけれど、青だったの。ふたりとも、おなじ反物の青。', '照片没有颜色，可我记得是蓝的。我们俩都是蓝的，同一匹布裁的。'],
    ],
    wishes: [
      { note: ['Dots, as in the photograph.', '写真の、水玉。', '照片上的波点。'], hint: ['Dots on the dress, or on the top or the skirt.', 'ワンピースか、上着かスカートに水玉を。', '裙子、上衣或下装，有一件是波点就好。'], glad: ['There she is. The girl from the photograph.', 'まあ、いたわ。写真のあの子。', '哎呀，她在这儿呢。照片里的那个小姑娘。'], test: (l) => anyMain(l, (v) => v.pattern === 'dots') },
      { note: ['We both had blue.', 'ふたりとも、青。', '我们俩都是蓝的。'], hint: ['Blue as the ground, on something big: sky, ink or lake.', '大きいところの地の色を青に。空色か、藍か、みずうみ。', '大件的底色用蓝：天蓝、墨蓝或湖蓝。'], glad: ['Yes. That blue. It smells of chalk.', 'そう、この青。チョークのにおいがするわ。', '对，就是这种蓝。有粉笔的味道。'], test: (l) => grounds(l).some((d) => d.of === 'blue') },
      { note: ['And a ribbon.', 'それから、リボン。', '还有缎带。'], hint: ['A bow at the neck, or a ribbon along the hem.', '首もとのリボンか、すそのリボン。', '脖子上系个蝴蝶结，或者下摆镶一道缎带。'], glad: ['I used to pull it open with my teeth. Do not tell anyone.', 'むかしは歯でほどいたのよ。ないしょね。', '我以前是用牙咬开的。别告诉别人。'], test: (l) => l.neck?.id === 'n-bow' || worn(l).some((v) => v.trim === 'ribbon') },
    ],
    there: [
      ['She walked past me. Then she stopped.', 'はるちゃんは、一度通りすぎて、それから立ちどまったの。', '她从我身边走过去了。然后，停住了。'],
      ['She said: You are late. I said: So are you.', '「遅かったわね」って言うから、「あなたもよ」って。', '她说：“你来晚了。”我说：“你也是。”'],
      ['She came round the corner. In blue, with dots. We had not said a word about it.', '角をまがって来たはるちゃんも、青い水玉だったの。なんにも相談していないのに。', '她从街角转过来，也穿着蓝底波点。我们可一句都没商量过。'],
    ],
    card: ['We went to the sea and missed the last tram on purpose. The beret is from Haru: she says you will know what to do with it. Suzu & Haru', '海へ行って、終電にわざと乗りおくれました。ベレー帽は、はるちゃんから。使い道はわかるはず、ですって。 すず・はる', '我们去看了海，故意没赶末班车。贝雷帽是小春送的，她说你知道该拿它怎么办。铃、春'],
    gift: ['wave', 'h-beret', 'd-tier'],
  },
  {
    id: 'kofi', name: ['Kofi', 'コフィ', '科菲'], at: 'at-moon', place: ['Night watch at the moon house', '月の観測所の夜番', '观月台的夜班'],
    own: { top: c('t-shirt', 'cotton', 'check', 'coral', 'white'), bottom: c('b-slim', 'denim', 'plain', 'sky'), shoes: c('s-boots', 'cotton', 'plain', 'gold') },
    talk: [
      ['Good evening. For me it is evening. I get up when you close.', 'こんばんは。わたしには、これが夜明けでしてね。お店がしまるころ起きるんです。', '晚上好。对我来说现在是晚上。你们打烊的时候，我刚起床。'],
      ['I count owls. Someone has to. They sit round the moon house, and when they see me, they leave, and I have to start again.', 'フクロウを数えています。だれかがやらないと。観測所のまわりにとまっていて、わたしを見ると飛んでいく。すると最初から数えなおし。', '我数猫头鹰，总得有人数。它们停在观月台四周，一看见我就飞走，我又得从头数。'],
      ['When they do not see me, they hear me. This shirt says "swish". An owl hears "swish" from two hills away.', '見えなくても、聞こえてしまう。このシャツは「しゃっ」と鳴る。フクロウには丘ふたつ先から聞こえるんです。', '看不见我，也听得见我。这件衬衫会“唰”地响。隔两座山头，猫头鹰都听得见这一声“唰”。'],
      ['It is a lonely job, people say. But there is the sky. I should like to wear a little of it. For company.', 'さびしい仕事だと言われます。でも、空がある。それを少し着ていたいな。話し相手に。', '人家说这活儿孤单。可是有天空啊。我想穿一点在身上，做个伴。'],
    ],
    wishes: [
      { note: ['When they see me, they leave.', '見られると、飛んでいく。', '一看见我就飞走。'], hint: ['Dark as the night, everything big. No bright colour at all.', '大きいところは、みな夜のように暗く。', '大件的底色都要像夜晚一样深。'], glad: ['Where am I? Very good. I cannot find myself either.', 'わたしはどこかな？ よろしい、自分でも見つからない。', '我在哪儿？很好，连我自己都找不着。'], test: (l) => grounds(l).every((d) => d.dark) },
      { note: ['This shirt says "swish".', 'このシャツは「しゃっ」と鳴る。', '这件衬衫会“唰”地响。'], hint: ['Wool and velvet make no sound. Only those two, on everything big.', '音がしないのはウールとベルベット。大きいところは、そのふたつだけで。', '羊毛和丝绒不出声。大件只用这两种。'], glad: ['Listen. … Exactly. Nothing.', 'ほら。……そう、なにも聞こえない。', '你听。……没错，什么都没有。'], test: (l) => allMain(l, (v) => v.stuff === 'wool' || v.stuff === 'velvet') },
      { note: ['A little of the sky, for company.', '空を少し、話し相手に。', '一点天空，做个伴。'], hint: ['Stars. Somewhere. Even if only I know about them.', '星を、どこかに。わたしだけが知っていればいい。', '星星，放在哪儿都行。只有我自己知道也好。'], glad: ['Good evening, everybody.', 'みなさん、こんばんは。', '各位，晚上好。'], test: (l) => worn(l).some((v) => v.pattern === 'star') },
    ],
    there: [
      ['Eleven owls before the first one coughed.', '一羽めがせきをするまでに、十一羽。', '数到十一只，才有一只咳嗽了一声。'],
      ['Twenty-six. A record. They are used to me now, I think.', '二十六羽。新記録です。もうなれてくれたようだ。', '二十六只，新纪录。我想它们已经习惯我了。'],
      ['All thirty-one. The last one sat on my shoulder. I did not write that down. Nobody would believe it.', '三十一羽、全部です。最後の一羽は、わたしの肩にとまっていました。記録には書いていません。だれも信じないから。', '三十一只，一只不少。最后一只停在我肩膀上。我没写进记录，写了也没人信。'],
    ],
    card: ['The swallows left today; the owls did not even turn their heads. I drew them as they went. The cape is for whoever is cold next. Kofi', 'きょう、つばめが発ちました。フクロウは見向きもしない。飛んでいく姿を写しました。ケープは、つぎに寒い人へ。 コフィ', '燕子今天飞走了，猫头鹰连头都没回。我照着它们飞走的样子画了下来。斗篷留给下一位怕冷的人。科菲'],
    gift: ['bird', 'o-cape'],
  },
  {
    id: 'ren', name: ['Ren', 'レン', '小莲'], at: 'at-kites', place: ['The kite festival', '凧まつり', '风筝节'],
    own: { top: c('t-shirt', 'cotton', 'plain', 'coal'), bottom: c('b-slim', 'cotton', 'plain', 'coal'), shoes: c('s-lace', 'cotton', 'plain', 'coal') },
    talk: [
      ['I am a kite-maker. My kites are magnificent. Me, I look like the stick they hang on.', '凧職人です。凧はすばらしいんですよ。わたしは、凧をぶらさげる棒みたいですけど。', '我是做风筝的。我的风筝漂亮极了。我嘛，就像挂风筝的那根棍子。'],
      ['Tomorrow there are three hundred of them in the sky, and one of me on the ground. This year I want to be the three hundred and first.', 'あしたは空に三百枚、地面にわたしがひとり。今年は、わたしが三百一枚めになりたい。', '明天天上有三百只，地上有一个我。今年我要当第三百零一只。'],
      ['A good kite is made of scraps. If two of them match, it was boring to sew.', 'いい凧は、はぎれでできてるんです。そろいの柄があったら、縫っていて退屈だった証拠。', '好风筝都是碎布拼的。要是有两块一样，说明缝的时候很无聊。'],
      ['And a tail! Without a tail it only falls down.', 'それと、しっぽ！ しっぽがないと落ちるだけ。', '还得有尾巴！没尾巴的风筝只会往下掉。'],
    ],
    wishes: [
      { note: ['If two of them match, it was boring.', 'そろいの柄は、退屈の証拠。', '有两块一样，就太无聊了。'], hint: ['Three pieces, each in a different pattern. Shoes and hat may help.', '柄の違うものを三つ。くつや帽子を使ってもいいですよ。', '三件东西，三种不同的花纹。鞋和帽子也可以算。'], glad: ['Yes! They are arguing with each other. Wonderful.', 'いい！ 柄どうしがけんかしてる。最高です。', '好！它们吵起来了。太棒了。'], test: (l) => new Set(worn(l).map((v) => v.pattern).filter((p) => p !== 'plain')).size >= 3 },
      { note: ['And a tail!', 'それと、しっぽ！', '还得有尾巴！'], hint: ['Scarf, bow, shawl, cape or fringe. Something for the wind.', 'マフラー、リボン、ショール、ケープ、フリンジ。風のためのなにかを。', '围巾、蝴蝶结、披肩、斗篷或者流苏，给风一点东西玩。'], glad: ['Hold me! No, do not hold me.', 'つかまえて！ いや、つかまえないで。', '拉住我！不，别拉住我。'], test: flutters },
      { note: ['Me, I look like the stick.', 'わたしは棒みたい。', '我就像那根棍子。'], hint: ['No dark ground anywhere big. A kite wants light behind it.', '大きいところに暗い地色はなし。凧は光を背負うものだから。', '大件不要深底色。风筝背后要有光。'], glad: ['I weigh nothing. Look, I weigh nothing at all.', '重さがなくなった。ほら、ぜんぜんない。', '我没有重量了。你看，一点都没有。'], test: (l) => grounds(l).every((d) => !d.dark && d.of !== 'grey') },
    ],
    there: [
      ['A child asked whose string I am on. Best day of the year.', '「だれの糸につながってるの？」って子どもに聞かれました。今年いちばんの日。', '有个孩子问，我的线在谁手里。今年最开心的一天。'],
      ['Second prize! Between a dragon and a flying teapot.', '二等賞！ 龍と空飛ぶやかんの間でした。', '二等奖！排在一条龙和一只会飞的茶壶中间。'],
      ['They hung the ribbon on me and not on the kite. I have not taken it off since. I am writing this in the bath.', 'リボンは凧じゃなく、わたしにかけてくれました。それからはずしてません。いま、お風呂で書いてます。', '奖带没挂在风筝上，挂在了我身上。我到现在都没摘，这会儿正在浴缸里写信呢。'],
    ],
    card: ['Sewing instructions for a suit that is trousers AND shirt AND ready. You are welcome. Ren, no. 301', 'ズボンでシャツで、それで完成、というつなぎの型紙です。どうぞどうぞ。 三百一番 レン', '附上一种衣服的裁法：又是裤子又是上衣，穿上就齐活。不用谢。第三百零一号，小莲'],
    gift: ['d-overall'],
  },
  {
    id: 'priya', name: ['Priya', 'プリヤ', '普莉娅'], at: 'at-airship', place: ['The first flight of her airship', '飛行船の初飛行', '她的飞艇首航'],
    own: { dress: c('d-swing', 'cotton', 'plain', 'rose'), shoes: c('s-strap', 'cotton', 'plain', 'cream') },
    talk: [
      ['Four years, two hundred drawings, one engine. Tomorrow she flies. My aunt sent me THIS to wear. I love my aunt.', '四年、図面二百枚、エンジン一基。あした飛びます。おばが着なさいって送ってきたのが、これ。おばのことは大好きです。', '四年，两百张图纸，一台发动机。明天它就要飞了。这身是我姑妈寄来让我穿的。我很爱我姑妈。'],
      ['Ten minutes before the start I will be lying under the engine. I always am. In a skirt that is an event of its own.', '出発の十分前には、エンジンの下にもぐってます。いつもそう。スカートだと、それだけで見せものです。', '起飞前十分钟，我一定躺在发动机底下。每次都这样。穿裙子躺进去，那就是另一场表演了。'],
      ['Where I lie there is oil. It finds every light colour. It is like love.', '寝ころぶところには油がある。明るい色を見つけては、くっつくんです。恋みたいに。', '我躺的地方有油。只要是浅色，它准能找上门，就跟爱情似的。'],
      ['And then comes the photograph for the newspaper. In the last one they took me for the plumber. There should be something golden, so they know who built her.', 'そのあと新聞の写真。前回は配管工とまちがわれました。だれが造ったかわかるように、金色をどこかに。', '然后报社要来拍照。上次他们把我当成了修水管的。得有点金色，好让人知道是谁造的。'],
    ],
    wishes: [
      { note: ['I will be lying under the engine.', 'エンジンの下にもぐってます。', '我一定躺在发动机底下。'], hint: ['Trousers. Or that overall of yours, if it exists yet.', 'パンツで。つなぎがあるなら、それでも。', '要裤子。要是有连体工装，那也行。'], glad: ['I can do a somersault in this. I will not. But I can.', '前まわりもできる。しませんけど、できます。', '穿着这个能翻跟头。我不翻，但是能翻。'], test: (l) => !!lower(l).trousers },
      { note: ['It finds every light colour.', '明るい色を見つけては、くっつく。', '只要是浅色，它准能找上门。'], hint: ['Dark below: trousers or overall in ink, plum, lake, walnut or charcoal.', '下は暗い色で。藍、すもも、みずうみ、くるみ、炭。', '下半身要深色：墨蓝、李子紫、湖蓝、胡桃棕或炭黑。'], glad: ['Let it come, the oil.', '油め、いつでも来い。', '油啊，尽管来吧。'], test: (l) => !!dye((l.dress ?? l.bottom)!.a).dark },
      { note: ['So they know who built her.', 'だれが造ったか、わかるように。', '好让人知道是谁造的。'], hint: ['Honey gold, anywhere: a hat, a scarf, a pattern, a trimming.', 'はちみつの金色を、どこでも。帽子でも、マフラーでも、柄でも、ふちかざりでも。', '蜂蜜一样的金色，放哪儿都行：帽子、围巾、花纹、花边。'], glad: ['Chief engineer. That is what it says. I can read it.', '「機関長」って書いてある。わたしには読めます。', '“总工程师”。上面就是这么写的，我看得懂。'], test: (l) => worn(l).some((v) => v.a === 'gold' || (v.b === 'gold' && (v.pattern !== 'plain' || v.trim !== 'none'))) },
    ],
    there: [
      ['She flies. Excuse me. I have something in my eye. Oil.', '飛んでる。すみません、目になにか。油です。', '它飞起来了。不好意思，我眼睛里进东西了。是油。'],
      ['Eleven minutes, one loose screw, no plumber.', '十一分間、ゆるんだねじ一本、配管工ゼロ。', '飞了十一分钟，松了一颗螺丝，没人把我当修水管的。'],
      ['The newspaper wrote my name under the picture. My aunt has bought forty copies. She now says the trousers were her idea.', '写真の下に名前がのりました。おばは四十部買って、パンツは自分の案だと言ってます。', '报纸在照片下面印了我的名字。姑妈买了四十份，现在她说穿裤子是她的主意。'],
    ],
    card: ['Tomorrow I fly over your cloud. Somebody asked me for a lift up to you, an old lady with sharp eyes and a very small suitcase. Put the kettle on. Priya', 'あした、そちらの雲の上を飛びます。乗せてほしいという人がいて。目のするどいおばあさんで、荷物は小さなかばんひとつ。お湯をわかしておいて。 プリヤ', '明天我会从你的云上飞过。有人要搭我的船去你那儿，是一位眼睛很尖的老太太，只带了一只很小的箱子。把水烧上吧。普莉娅'],
    gift: [],
  },
  {
    id: 'veshka', name: ['Veshka', 'ヴェシュカ', '薇什卡'], at: 'bg-shop', place: ['Home', 'わが家', '家'],
    own: { top: c('t-roll', 'wool', 'plain', 'grey'), bottom: c('b-straight', 'wool', 'plain', 'grey'), outer: c('o-coat', 'wool', 'plain', 'grey'), hat: c('h-felt', 'wool', 'plain', 'grey'), shoes: c('s-lace', 'cotton', 'plain', 'coal') },
    talk: [
      ['The third step still creaks. Good. So you have not repaired everything.', '三段めは、まだきしむね。よろしい。なんでも直したわけじゃないんだ。', '第三级台阶还在响。好，说明你没把什么都修了。'],
      ['I went away because I could only make grey things any more. Plain and grey, coat after coat. A tailor who sees no colours should make room.', '灰色しか作れなくなって、出ていったのさ。無地の灰色のコートを、くる日もくる日も。色の見えない仕立屋は、場所をあけるもんだ。', '我走，是因为我只做得出灰衣服了。素的，灰的，一件接一件。看不见颜色的裁缝，该把位子让出来。'],
      ['Then, down there, I began to meet them. A girl in the wind. A man with a bow. An old sailor with fish all over her. I asked: who made that?', 'それが下で、出会いはじめてね。風の中のむすめ。リボンの男。体じゅう魚だらけの老船長。「だれが作った？」って聞いたよ。', '后来在下面，我一个一个遇见了他们。风里的姑娘，系蝴蝶结的男人，满身是鱼的老船长。我问：这是谁做的？'],
      ['Make me something out of what they sent you. And I have walked enough. I shall not be needing the coat.', 'あの人たちがよこした布で、わたしになにか作っとくれ。もうじゅうぶん歩いた。コートはいらないよ。', '用他们寄给你的布，给我做一身吧。路我也走够了，大衣用不着了。'],
    ],
    wishes: [
      { note: ['Plain and grey, coat after coat.', '無地の灰色、くる日もくる日も。', '素的，灰的，一件接一件。'], hint: ['No grey, and no plain cloth, on anything big.', '大きいところに灰色も無地も使わないこと。', '大件不要灰色，也不要素色。'], glad: ['So that is what it looks like, when somebody dares.', '思いきると、こうなるんだね。', '原来有人敢下手，做出来是这样的。'], test: (l) => allMain(l, (v) => v.pattern !== 'plain' && v.a !== 'grey') },
      { note: ['Out of what they sent you.', 'あの人たちがよこした布で。', '用他们寄给你的布。'], hint: ['Two of the patterns your guests drew: clouds, blossoms, fish, leaves, stars, waves, swallows.', 'お客の絵柄をふたつ。雲、花、小魚、葉、星、波、つばめ。', '客人们画的花样，用上两种：云、花、小鱼、枝叶、星星、海浪、燕子。'], glad: ['I know this one. And this one. Oh, and that is you, all of it.', 'これは知ってる。これも。ああ、そしてこれはぜんぶ、おまえさんだ。', '这个我认得，这个也认得。啊，合在一起，就是你。'], test: (l) => new Set(worn(l).map((v) => v.pattern).filter(motif)).size >= 2 },
      { note: ['I have walked enough.', 'もうじゅうぶん歩いた。', '路我也走够了。'], hint: ['No coat, no cape, no hat, no boots. Clothes for staying.', 'コートもケープも帽子もブーツもなし。とどまる人の服を。', '不要大衣、斗篷、帽子，也不要靴子。要留下来的人穿的衣服。'], glad: ['You have understood. Where is my old chair?', 'わかってるじゃないか。わたしの椅子はどこだい？', '你懂了。我那把旧椅子呢？'], test: (l) => !l.hat && l.outer?.id !== 'o-coat' && l.outer?.id !== 'o-cape' && l.shoes?.id !== 's-boots' && l.shoes?.id !== 's-tall' },
    ],
    there: [
      ['Not bad. I would have put the seam elsewhere. But not bad.', '悪くないね。わたしなら縫い目は別のところにするけど。悪くない。', '不坏。换了我，缝线会放在别处。不过，不坏。'],
      ['I came to look, and now I want to stay. That is what a dress can do.', '見に来ただけなのに、いたくなった。服には、そういう力がある。', '我只是来看看，现在却想留下了。衣服就有这个本事。'],
      ['The sign stays as it is. We only write your name beside it. In colour.', '看板はそのままでいい。となりにおまえさんの名前を書こう。色つきでね。', '招牌不用换，在旁边写上你的名字就行。用彩色的写。'],
    ],
    card: ['The kettle is on. Whoever wants to come, comes. And in between we sew just for fun. V. and you', 'お湯はわいてる。来たい人が来ればいい。あいた時間は、楽しみのために縫おう。 Vとおまえさん', '水烧好了，想来的人就来吧。没人来的时候，我们就做着玩。薇什卡和你'],
    gift: [],
  },
];

/** How many wishes an outfit meets; an outfit must be complete first. */
export const complete = (l: Look): boolean => !!(l.dress || (l.top && l.bottom)) && !!l.shoes;
export function met(g: Guest, l: Look): boolean[] {
  const s = seen(l);
  return g.wishes.map((w) => complete(l) && w.test(s));
}
