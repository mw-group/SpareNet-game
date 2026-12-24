// Every word the player reads: English|Japanese|Chinese.

/** One line in the player's language, with {0}, {1} filled in. */
export const say = (line: string, lang: number, ...v: (string | number)[]): string => v.reduce<string>((s, q, i) => s.split('{' + i + '}').join(String(q)), line.split('|')[lang]);

export const W: Record<string, string> = {
  title: 'Everyone\nChips In|村の\nたすけあい|全村\n互助会',
  intro: 'Every house puts in a little. Whoever has bad luck takes some out. You hold the box.|みんなが少しずつ入れる。困った家が受け取る。箱を預かるのは、あなた。|每家放一点，谁倒霉谁拿。箱子归你管。',
  start: 'Open the box|箱をあける|打开箱子', goOn: 'Go on|つづきへ|接着管', villages: 'Three villages|三つの村|三座村',
  go: 'On to the next season|次の季節へ|过这一季', next: 'Go on|つぎへ|往下', pay: 'Count out {0}|{0}枚、数えて渡す|数出 {0} 枚', payAll: 'Pay out {0}|{0}枚、渡していく|付出 {0} 枚',
  year: 'Year {0}, {1}|{0}年め・{1}|第{0}年 {1}', coins: '{0}|{0}枚|{0} 枚',
  takes: 'Taking in {0}|あつまる {0}枚|收上来 {0}', digs: '{0} would dig deep|奥をさがす家 {0}|{0} 家要翻里面的口袋', digsNone: 'Everybody can spare it|みんな、無理なく出せる|家家都拿得出',
  cover: 'Ask: {0}|たのむ {0}|托邻村 {0}', covered: 'Asked: {0}|たのんだ {0}|托了 {0}', noBoat: 'No boat in winter|冬は船がない|冬天没有船',
  s1: 'Six houses round a box. Everybody puts in ten.|箱をかこむ六軒。みんなが十枚ずつ入れる。|六户人家，一只木箱，每家放十枚。',
  s2: 'Set what each share pays. Summer is easy, spring is not. And somebody is at the door: one house a season may join.|ひと口いくらにするか、決めよう。夏は出しやすく、春はきびしい。戸口には、入りたい人も来ている。|定好每份收多少。夏天宽松，春天就紧了。门口还有人想入会，一季收一家。',
  s3: 'The old man looks at the sky. A frown is not a promise. For a few coins the next village carries part of it.|空を見る老人がいる。しぶい顔でも、かならず来るとはかぎらない。少し払えば、となり村が持ってくれる。|看天的老人来了。他皱眉，不一定真来。花一点钱，邻村替你们担一部分。',
  s4: 'In winter the village meets: what shall the spare money be?|冬は寄り合い。余ったお金を、何にしよう？|冬天村里开会：余下的钱，变成什么好？',
  s5: 'Spring. The barrels are nearly empty. Seven is a kind number now.|春。かめの底が見えている。七枚なら、みんな助かる。|春天，粮缸快见底了。这时候收七枚，大家都松口气。',
  rich: 'Good harvest this year.|今年は豊作。|今年收成好。', poor: 'A thin harvest this year.|今年は不作。|今年收成薄。', even: 'An ordinary harvest this year.|今年の実りは、ふつう。|今年收成平平。',
  autumn: 'Autumn: people can spare two more.|秋は、あと二枚出せる家が多い。|秋天，多收两枚大家也肯。',
  pockets: 'Two more in autumn, two less in spring. Then I can stay.|秋に二枚多く、春に二枚少なく。それなら続けられる。|秋天多收我两枚，春天少收两枚，我就待得住。',
  notWant: 'It is not that I do not want to. The barrel is empty. Two more in autumn, two less in spring: can we do that?|出したくないんじゃない。かめが空なんだ。秋に二枚多く、春に二枚少なく。どうかな。|不是不想放，是缸里没有了。秋天你多收我两枚，春天少收两枚，行不行？',
  clerk: 'Make two heaps. One for one cow at a time. One for the day when all come at once. Is the second one enough for {0}?|山を二つに分けてごらん。ひとつは、牛が一頭のとき。もうひとつは、みんないっぺんに来た日。二つめで、{0}に足りる？|把钱分成两堆：一堆给一家一家的事，一堆给一起来的那一天。第二堆，够{0}一次吗？',
  clerkName: 'Clerk from next door|となり村の会計|邻村的会计', oldName: 'The old man|空を見る老人|看天的老人',
  one: 'One cow at a time is easy. A flood is every cow.|牛が一頭なら平気。大水は、牛ぜんぶ。|一头牛一头牛地来，不怕。发水是所有的牛一起来。',
  dig1: 'Two houses are digging in their pockets.|ふところの奥をさがしている家がある。|有人在翻里面的口袋。',
  sky0: 'The river is up. {0} on it, all on the same day.|川があふれた。{0}が、同じ日にいっぺんに。|河水上来了，{0}在同一天要钱。', sky1: 'Early frost. {0} on the slope, all in the same night.|早霜がおりた。坂の{0}が、同じ夜にいっぺんに。|早霜下来了，坡上{0}同一夜遭了霜。', sky2: 'A great wind from the sea. {0}, all at once.|海から大風。{0}がいっぺんに。|海上起了大风，{0}一起要钱。', sky12: 'Frost on the slope and wind from the sea, together, as always here. {0} at once.|坂の霜と海の風が、この村ではいつもいっしょに来る。{0}がいっぺんに。|坡上的霜和海边的风，在这座村总是一起来。{0}一起要钱。',
  houses: '{0} houses|{0}軒|{0}户', neighbours: 'Next door carries {0} of it.|うち{0}枚は、となり村が持つ。|邻村替你们担了 {0}。', alone: 'Nobody else carries any of it.|となり村には、たのんでいない。|这回没有托邻村。', wall: 'It would have been twice as much without what you built.|つくっておいたもののおかげで、半分ですんだ。|幸好修过，少了一半。',
  passed: 'He frowned, and nothing came. It can be so.|しぶい顔だったけれど、来なかった。そういうこともある。|他皱了眉，什么也没来。也有这样的时候。',
  full: 'Paid in full. Everyone slept.|みんなに渡せた。よく眠れた夜。|都付清了，全村睡得好。', quiet: 'Nobody needed anything. Listen how quiet.|だれも困らなかった。しずかな季節。|这一季谁家都没事，真安静。',
  short: 'The box is empty. {0} coins are still missing.|箱が空になった。あと{0}枚たりない。|箱子空了，还差 {0} 枚。',
  leftPrice: '{0} left. The pocket had no more in it.|{0}が出ていった。ふところに、もう何もなかった。|{0}搬走了，口袋里实在掏不出来了。', leftEmpty: '{0} moved away. Nobody shouted.|{0}が引っこした。だれも大声は出さなかった。|{0}搬走了，没有人吵。', leftFull: '{0} left: "Whom is all that money for?"|{0}が出ていった。「このお金、だれのため？」|{0}走了：“钱是给谁攒的？”', more: ' and {0} more|と、ほか{0}軒|和另外 {0} 家',
  joined: '{0} joins. "{1}"|{0}が入った。「{1}」|{0}入会了。“{1}”', back: 'Perhaps they will look in again in spring.|春になったら、また顔を見せるかもしれない。|到了春天，也许会回来看看。',
  meeting: 'What shall the spare money be?|余ったお金を、何にしよう？|余下的钱，变成什么好？', keep: 'Leave it in the box|箱に残しておく|先留在箱子里', leaves: 'Then {0} stay in the box, {1} for each share.|箱に残るのは{0}枚。ひと口あたり{1}枚。|盖完箱子里剩 {0}，每份摊到 {1}。', thin: 'That is thin for a flood.|いっぺんに来たら、心もとない。|万一一起来，有点薄。', okay: 'That is a good cushion.|これなら安心。|够垫底了。', built: 'It stands.|できた。|盖好了。', cannot: 'The box has {0}. It is not enough for anything yet.|箱には{0}枚。まだ何もつくれない。|箱子里有 {0}，还盖不了什么。',
  line: 'Below the line: one cow at a time. Above it: all at once.|線の下は、一頭ずつの分。上は、いっぺんに来た日の分。|线下面够一家一家的事，线上面才是给一起来的那天。',
  paused: 'The box is shut for a moment|箱のふたを、ちょっと閉めて|箱子先合上', resume: 'Go on|つづける|接着来', quit: 'To the villages|村えらびへ|回三座村', home: 'To the title|タイトルへ|回标题', again: 'Seven years again|もう七年|再来七年', restart: 'Start this village anew|この村をはじめから|这座村从头来',
  shares: '{0} shares|{0}口|{0}份', nobody: 'Nobody this season|今回は見送る|这一季先不收', sure: 'Tap again to begin anew.|もう一度ふれると、はじめから。|再按一次，就从头来。',
  end: 'Seven years|七年がたって|七年过去了', lamps: '{0} lamps|あかり {0}|{0} 盏灯', kept: 'Never once short|一度も足りなくならなかった|一次也没有失约', brokenN: 'Short in {0} seasons|足りなかった季節 {0}|有 {0} 季没付够', bySky: '{0} of them when it came all at once|うち{0}回は、いっぺんに来た日|其中 {0} 回是一起来的那天', byCount: '{0} by the counting|うち{0}回は、集め方|其中 {0} 回是算盘没打好', gone: '{0} left over the price|払いきれずに出た家 {0}|{0} 户因为交不起走了', helped: 'Helped {0} times|たすけた回数 {0}|一共帮了 {0} 回',
  goal1: 'Never short|いつも渡せた|从不失约', goal2: 'All four built|四つともできた|四样都盖好', goal3: '22 lamps|あかり22|二十二盏灯', map: 'The children drew the whole village.|子どもたちが、村をぜんぶ描いた。|孩子们画了一张全村图。', noMap: 'With a school the children would have drawn a picture here.|学校があれば、ここに子どもたちの絵がかざられた。|要是有学堂，这里会挂一张孩子们画的图。',
  best: 'Best: {0}|いちばん：{0}|最好的一回：{0}', locked: 'After {0}|{0}のあとで|先走完{0}', allDone: 'Three villages, three pictures. Perhaps ask at home how your own insurance works.|三つの村、三まいの絵。うちの保険はどうなっているか、家で聞いてみよう。|三座村，三张图都有了。回头问问自己家的保险是怎么算的。',
  covHint: 'The next village carries two thirds for at most eight shares.|となり村は、八口まで、三分の二を持ってくれる。|邻村最多替八份人担三分之二。', twin: 'Slope and sea stand under one sky here.|この村では、坂と海の空はひとつ。|这座村的坡和海是同一片天。',
};
export const SEASON = ['spring|春|春', 'summer|夏|夏', 'autumn|秋|秋', 'winter|冬|冬'];
export const ZONE = ['River|川べり|河边', 'Slope|坂の上|坡上', 'Sea|海べ|海边'];
export const LOOKS = ['Ordinary.|ふつうだ。|平平常常。', 'Look at that cloud yourself.|あの雲は、自分で見な。|你自己看那云。', 'I am sleeping in my shoes tonight.|今夜は靴をはいて寝る。|我今晚不脱鞋睡。'];
export const VILLAGE = ['Willow Bend|柳のまがり|柳湾', 'Salt Corner|塩のかど|盐角', 'Two Slopes|二つ坂|两坡'];
export const RULE = ['Most people live by the river.|川べりに住む人が多い。|大多数人住在河边。', 'In winter no boat gets through to the next village.|冬は、となり村の船が来られない。|冬天邻村的船过不来，那一季不能托。', 'Frost on the slope and wind from the sea always come together.|坂の霜と海の大風が、いつもいっしょに来る。|坡上的早霜和海边的大风总是一起来。'];
export const THING = ['Dyke|堤|河堤', 'Smoke fires|いぶし火|烟火堆', 'Wind trees|防風林|防风林', 'Well|井戸|井', 'Dispensary|薬屋|药铺', 'Bridge|橋|桥', 'School|学校|学堂'];
export const USE = ['Floods cost half.|大水のとき、半分ですむ。|发大水时，每份少付一半。', 'Frost costs half.|早霜のとき、半分ですむ。|下早霜时，每份少付一半。', 'Great wind costs half.|大風のとき、半分ですむ。|刮大风时，每份少付一半。', 'Small bad luck comes less often.|小さな困りごとが、へる。|各家的小事会少一些。', 'Small bad luck comes even less often.|小さな困りごとが、もっとへる。|各家的小事再少一些。', 'Asking the next village costs three instead of five.|となり村へのたのみ賃が、五枚から三枚に。|托邻村每份从五枚降到三枚。', 'The children learn to draw. Nothing else. That is enough.|子どもが絵をならう。それだけ。それで十分。|孩子们学会画画。没有别的用，也够了。'];
export const ANIMAL = ['cow|牛|牛', 'goat|ヤギ|山羊', 'duck|アヒル|鸭子', 'cat|ネコ|猫', 'dog|犬|狗', 'hen|ニワトリ|母鸡', 'donkey|ロバ|驴', 'pig|ブタ|猪'];

/** Forty households: name, what they say on joining, animal. The first six live here from the start. */
export const PEOPLE: [string, string, number][] = [
  ['Aman|アマン|阿满', 'She fell in the ditch again. She likes the ditch.|また溝に落ちた。あの子、溝が好きなんだ。|它又掉沟里了，它喜欢那条沟。', 0],
  ['Tilda|チルダ|缇达', 'I mend pots. Also the ones I mended.|なべを直すよ。直したなべも、また直す。|我补锅，补过的锅我还接着补。', 3],
  ['Oren|オレン|奥伦', 'I blow the horn when boats come. And when they do not.|船が来たらホラを吹く。来なくても吹く。|船来了我吹螺号，不来我也吹。', 4],
  ['Suze|スーゼ|苏泽', 'I have one goat. Shall I tell you about her?|ヤギが一頭いるの。その話、していい？|我有一只山羊，要不要听我讲讲它？', 1],
  ['Brann|ブラン|布兰', 'I count the ducks at night. They count me too.|夜にアヒルを数える。向こうもこっちを数えている。|我夜里数鸭子，鸭子也数我。', 2],
  ['Marit|マリト|玛丽', 'I bake too much. It is not a mistake.|パンはいつも焼きすぎる。まちがいじゃないよ。|我面包总是烤多，不是烤错了。', 5],
  ['Juko|ジュコ|柚子', 'My roof and I are the same age.|屋根とわたしは同い年。|我跟我家屋顶同岁。', 3], ['Pell|ペル|佩尔', 'I carve spoons. Mostly by accident.|スプーンを彫る。たいてい、たまたま。|我刻勺子，多半是刻着刻着就成了。', 6],
  ['Hanne|ハンネ|汉娜', 'I know every knot. Untying is another matter.|結び方はぜんぶ知ってる。ほどくのは別の話。|绳结我全会打，解开另说。', 1], ['Old Bo|ボーじい|老波', 'I was here before the river.|川より前からここにいる。|我来得比这条河还早。', 4],
  ['Ilse|イルゼ|伊尔', 'My bees do not need insurance. I do.|ハチは心配ない。心配なのはわたし。|蜜蜂不用人担心，要担心的是我。', 7], ['Taro|タロ|太郎', 'I am learning to swim, at the shallow end.|泳ぎをならってる。あさいほうで。|我在学游泳，在浅的那头。', 2],
  ['Greta|グレタ|葛丽', 'I sing to the bread. It rises to get away.|パンに歌ってやると、逃げようとしてふくらむの。|我对着面团唱歌，它一急就发起来了。', 5], ['Finn|フィン|芬恩', 'I bring back other people\'s boats.|人の船を、見つけて返す係。|别人漂走的船，都是我找回来的。', 4],
  ['Noor|ヌール|努尔', 'I sew. If it has two edges, I will join them.|ふちが二つあれば、ぬってつなぐ。|只要有两条边，我就给它缝上。', 3], ['Wim|ウィム|阿维', 'I am here for the soup.|スープがあると聞いて。|我是冲着那锅汤来的。', 7],
  ['Asa|アサ|阿纱', 'My donkey ate a hat. I will say whose later.|うちのロバが帽子を食べた。だれのかは、あとで。|我家驴吃了一顶帽子，谁的，回头再说。', 6], ['Rufus|ルーファス|鲁夫', 'I ring the bell. Sometimes twice, for joy.|鐘をつく。うれしい日は二回。|我敲钟的，高兴了敲两下。', 4],
  ['Lotte|ロッテ|洛蒂', 'I am nine. My mother is at the market.|わたし九つ。お母さんは市場。|我九岁，妈妈赶集去了。', 2], ['Kaspar|カスパル|卡帕', 'I never lose at cards, because I do not play.|カードで負けたことはない。やらないから。|我打牌从没输过，因为我不打。', 3],
  ['Mei|メイ|阿梅', 'I dry plums. The plums do not mind.|梅を干してる。梅は気にしてない。|我晒梅子，梅子没意见。', 5], ['Tobias|トビアス|托比', 'I once saw a whale. It looked away.|一度クジラを見た。目をそらされた。|我见过一回鲸鱼，它把脸转过去了。', 1],
  ['Yrsa|イルサ|雨莎', 'I knit the same sock every winter.|毎年、同じ靴下を編んでる。|我年年冬天织同一只袜子。', 1], ['Dov|ドヴ|阿多', 'My clock is right about the evening.|うちの時計は、夕方だけ合ってる。|我家的钟，傍晚那会儿是准的。', 6],
  ['Clara|クララ|克拉', 'I teach the hens to queue.|ニワトリに、ならび方を教えてる。|我在教母鸡排队。', 5], ['Henk|ヘンク|亨克', 'I build walls. Low ones, so we can talk.|塀をつくる。話ができる高さで。|我砌墙，砌矮的，好隔着说话。', 7],
  ['Sora|ソラ|小空', 'I keep a list of clouds.|雲の名簿をつけてる。|我给云记着一本名册。', 3], ['Bea|ベア|贝雅', 'I have twins. Each says it was the other.|ふたごなの。どっちも、もうひとりのせいにする。|我家是双胞胎，闯了祸都说是另一个。', 2],
  ['Ivo|イヴォ|伊沃', 'I fish. The fish are winning.|魚をとってる。いまのところ、魚の勝ち。|我打鱼，目前鱼占上风。', 3], ['Runa|ルナ|露娜', 'I walk at night so the path stays awake.|夜の道を歩く。道がさびしくないように。|我夜里出来走走，免得小路犯困。', 4],
  ['Matz|マッツ|马茨', 'I bought a door. The house comes next year.|戸を買った。家は来年。|我先买了扇门，房子明年再说。', 7], ['Ola|オラ|奥拉', 'I will bring chairs. I have only chairs.|いすを持ってくる。いすしかないんだ。|我带椅子来，我家只有椅子。', 0],
  ['Petra|ペトラ|佩拉', 'I grow turnips the size of turnips.|カブを育ててる。カブくらいの大きさの。|我种萝卜，种出来有萝卜那么大。', 7], ['Emil|エミール|艾米', 'I write letters for people. They improve.|手紙の代筆をする。人がらまで良くなる。|我替人写信，写着写着人都变好了。', 3],
  ['Nana|ナナ|娜娜', 'I have paid in all my life. Once more is nothing.|ずっと入れてきた。もう一回くらい、なんでもない。|我放了一辈子钱了，不差这一回。', 5], ['Gus|ガス|阿古', 'My cow thinks she is a dog. We do not correct her.|うちの牛は自分を犬だと思ってる。直さないでいる。|我家牛觉得自己是狗，我们没说破。', 0],
  ['Leni|レニ|蕾妮', 'I paint the boats blue so that they match.|船は青くぬる。海とおそろいに。|我把船都刷成蓝的，好跟海配一套。', 2], ['Arvo|アルヴォ|阿沃', 'I say little. That was it.|口数は少ない。以上。|我话少，说完了。', 4],
  ['Zosia|ゾーシャ|左霞', 'I left the last village because of the hills. Is that a hill?|前の村は坂が多くてね。……あれ、坂？|我是嫌上一座村坡多才搬的。那边那个，是坡吗？', 6], ['Jon|ヨン|阿勇', 'I can lift a stove. Nobody has asked yet.|ストーブを持ち上げられる。まだたのまれたことはない。|我搬得动炉子，还没有人叫我搬过。', 1],
];
/** Small bad luck of one house: {0} the name, {1} the animal. The first is told once, in the first season. */
export const MISHAP = [
  '{0}\'s cow has fallen into the ditch.|{0}の牛が、溝に落ちた。|{0}家的牛掉进沟里了。', '{0}\'s chimney has come down, quite gently.|{0}の家の煙突が、ゆっくりたおれた。|{0}家的烟囱慢慢地倒了。', '{0}\'s big pot has sprung a leak.|{0}の大なべに穴があいた。|{0}家的大锅漏了。', '{0}\'s {1} ate a neighbour\'s straw hat.|{0}の{1}が、となりの麦わら帽を食べた。|{0}家的{1}把邻居的草帽吃了。',
  '{0} twisted an ankle dancing alone.|{0}がひとりで踊っていて、足をくじいた。|{0}一个人跳舞，扭了脚。', '{0}\'s door will not open. From either side.|{0}の家の戸があかない。どちら側からも。|{0}家的门打不开了，里外都打不开。', '{0} lifted a pumpkin and is still bent over.|{0}が、かぼちゃを持って腰をいためた。|{0}搬南瓜闪了腰。', 'The boat of {0} went out without {0}.|{0}の船が、{0}をのせずに出ていった。|{0}的船自己出海了，没带上{0}。',
  '{0}\'s {1} has walked off. It left tracks in the shape of a question.|{0}の{1}が出ていった。足あとが、はてなの形。|{0}家的{1}走丢了，脚印弯得像个问号。', '{0}\'s roof lets in the stars.|{0}の家の屋根から、星が見える。|{0}家的屋顶，躺着看得见星星。', '{0}\'s stove smokes the wrong way.|{0}のストーブの煙が、部屋のほうへ出る。|{0}家炉子的烟全往屋里跑。', '{0} has a cold that sneezes for two.|{0}が、二人ぶんのくしゃみをする風邪をひいた。|{0}着凉了，一个人打两个人的喷嚏。',
  '{0}\'s fence blew into the soup.|{0}の柵が、スープの中へ飛んできた。|{0}家的篱笆倒进了汤锅。', '{0}\'s flour got wet and is now a statue.|{0}の小麦粉がぬれて、置物になった。|{0}家的面粉受了潮，成了一尊像。', '{0}\'s cart lost a wheel. The wheel arrived first.|{0}の荷車の輪がはずれ、輪だけ先に着いた。|{0}的车掉了个轮子，轮子先到家了。', '{0}\'s bed gave way during a good dream.|{0}の寝台が、いい夢のとちゅうでこわれた。|{0}正做着好梦，床塌了。',
  '{0}\'s {1} is up a tree. Nobody knows how.|{0}の{1}が木の上にいる。どうやって登ったのか、だれも知らない。|{0}家的{1}上了树，谁也不知道怎么上去的。', '{0} dropped the only pair of glasses in the well.|{0}が、たった一つのめがねを井戸に落とした。|{0}把唯一的眼镜掉进井里了。', '{0}\'s window was opened by a cabbage.|{0}の家の窓に、キャベツが飛びこんだ。|一颗白菜砸开了{0}家的窗。', '{0} has a tooth that will not wait.|{0}の歯が、もう待てないと言っている。|{0}的牙疼，等不得了。',
  'Mice have moved in with {0}. They brought relatives.|{0}の家にネズミが引っこしてきた。親せきもつれて。|老鼠搬进了{0}家，还带了亲戚。', '{0}\'s stairs are one step short.|{0}の家の階段が、一段たりなくなった。|{0}家的楼梯少了一级。', '{0}\'s nets have caught the pier.|{0}の網が、桟橋をつかまえた。|{0}的渔网把栈桥给网住了。', '{0}\'s {1} has had five little ones. Good luck costs too.|{0}の{1}に、子が五ひき生まれた。いいことにも、お金はいる。|{0}家的{1}一下生了五只，好事也要花钱。',
];
