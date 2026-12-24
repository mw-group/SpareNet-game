// All words, each language written for itself.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('The Window Knocker', '窓たたきの朝', '敲窗人'), tagline: l('Wake two. They\'ll wake the rest.', 'ふたり起こせば、あとは街が起こす。', '叫醒两个，剩下的他们自己吵醒。'),
  start: l('Shoulder the pole', '竿をかつぐ', '扛上竿子'), go: l('Go on', 'つづける', '接着来'), next: l('Next street', 'つぎの通り', '下一条街'), again: l('Before dawn again', 'もういちど、夜明け前', '回到天亮前'), redo: l('Again', 'もう一回', '重来'), streets: l('All streets', '通りの一覧', '所有的街'),
  tap: l('Tap until the lamp comes on', '明かりがつくまで、こつこつ', '敲到灯亮为止'), up: l('He\'s up. Now they can\'t sleep', '一人起きると、隣も起きる', '他起来了，隔壁也别想睡'), hold: l('Hold to keep knocking', 'おしたままでも、たたける', '按住不放，也会一直敲'), fade: l('Stop, and they sink back', '手を止めると、また寝入る', '一停手，他又睡沉了'),
  arms: l('Arms are done. Listen now', '腕は終わり。あとは待つだけ', '手酸了，听他们的吧'), win: l('The whole street is up!', '街じゅう、起きた！', '一条街全醒了！'), one: l('One still snoring', 'まだ一人、いびき', '还有一位在打呼噜'), some: l('# still snoring', 'まだ # 人、いびき', '还有 # 位在打呼噜'), cried: l('You woke the baby', '赤ちゃん、起きちゃった', '把娃娃吵醒了'), empty: l('Nobody lives there', 'そこは空き家', '那是空屋'), baby: l('Not both sides at once', '両どなりは、だめ', '别两边一起吵'),
  few: l('Few enough for the whistle!', 'この少なさ、笛ものだ！', '敲得真省，哨子归你！'), used: l('# knocks', '# 回', '敲了 # 下'), whistleAt: l('Whistle: # or fewer', '笛は # 回まで', '# 下以内有哨子'), own: l('# woke by themselves', '# 人は、ひとりでに', '# 位是自己醒的'), start1: l('Try this window first', 'まず、この窓から', '先敲这扇试试'),
  newTip: l('A new pole head', '竿の先が、新しくなった', '竿头换新的了'), paid: l('# coins from your purse. The street paid the rest.', 'さいふから # 枚。足りないぶんは、町の人が。', '从你钱袋里出 # 枚，不够的街坊添上。'), paidAll: l('# coins from your purse.', 'さいふから # 枚。', '从你钱袋里出 # 枚。'),
  shop: l('The pole', '竿のかざり', '竿子'), pretty: l('For looks only. Nothing here makes you stronger.', 'かざるだけ。強くはならない。', '只是好看，不会变强。'), wearing: l('On', '使用中', '戴着'), wear: l('Wear', 'つける', '戴上'), ownTip: l('My own pole head', '自分でつくる竿の先', '自己画的竿头'), draw: l('Paint it', '描く', '画一画'), ownNote: l('After the last street', '二十番目の通りのあとで', '走完二十条街以后'), wipe: l('Wipe', '消す', '擦掉'), done: l('Done', 'できた', '好了'),
  early: l('Early round', '早出', '赶早'), earlyNote: l('Five new streets each day, the same for everybody. Fail one and go on from there.', '毎日あたらしい五つの通り。みんな同じ通り。しくじっても、そこからまた。', '每天五条新街，大家都一样。断在哪条，就从哪条再来。'), earlyDone: l('All five up before the sun', '五つとも、日の出まえに', '五条都赶在太阳前面'), today: l('Street # of 5', '五つのうち # つめ', '五条里的第 # 条'), knocks: l('# knocks today', 'きょうは # 回', '今天共敲 # 下'), days: l('Rounds finished: #', '走りきった日：#', '走完过 # 天'), wait: l('Looking up at the windows…', '窓を見上げている…', '正抬头看窗……'),
  mine: l('My street', '自分の通り', '自己排的街'), mineNote: l('Tap a window to change who sleeps there', '窓をおすと、住む人が変わる', '点一扇窗，换个人住'), depth: l('Deeper', 'もっと深く', '睡深一点'), size: l('Size', '大きさ', '大小'), mix: l('Shuffle', 'まぜる', '打乱'), tryIt: l('Shoulder the pole', '竿をかつぐ', '扛上竿子'), cannot: l('Nobody could wake this street in time. Take out a deep sleeper, or give the babies room.', 'この通りは、だれにも起こせない。寝ぼすけを減らすか、赤ちゃんのまわりを空けて。', '这条街谁也叫不醒。少放一位沉睡的，或者给娃娃留点地方。'), kind: l('Who', 'だれ', '住谁'),
  kSleeper: l('Sleeper', 'ふつうの人', '普通人'), kDeep: l('Deep sleeper', '寝ぼすけ', '睡得沉的'), kLoud: l('Loud one', '大声の人', '大嗓门'), kBaby: l('Baby', '赤ちゃん', '娃娃'), kEmpty: l('Empty', '空き家', '空屋'),
  end1: l('The tower has a new clock. Soon there will be a small one beside every bed.', '塔に、新しい時計がついた。じきに、だれの枕もとにも小さいのが置かれるそうだ。', '钟楼换了新的大钟。听说以后每个人的床头，都会有一只小的。'), end2: l('The next morning, the window knocker overslept.', 'つぎの朝、窓たたきは寝坊した。', '第二天早上，敲窗人睡过了头。'), end3: l('Knock, knock.', 'こつ、こつ。', '嗒，嗒。'), end4: l('"Nobody ever asks who wakes me." Now you know.', '「わたしを起こすのは誰かって？」　……この人たちだ。', '“从来没人问过，谁叫我起床。”现在知道了。'),
  last: l('Twenty streets are awake', '二十の通りが、起きた', '二十条街，全醒了'), whistles: l('Whistles: # of 20', '笛：20 のうち #', '哨子 # / 20'), listen: l('Lie still. Listen.', '寝たまま、聞いていて。', '躺着别动，听。'),
};

export const STREETS: Line[] = [
  l('Bread Lane', 'パン屋横丁', '面包巷'), l('Dyers\' Row', '染物屋通り', '染坊街'), l('Behind the Fish Market', '魚市場のうら', '鱼市后'), l('Coopers\' Alley', '桶屋小路', '桶匠弄'), l('Auntie\'s House', 'おばさんの家', '胖婶家'),
  l('Cradle Lane', 'ゆりかご横丁', '摇篮巷'), l('Coachmen\'s Yard', '馬車屋の庭', '车夫院'), l('The Half-Pulled Street', '半分こわれた通り', '拆了一半的街'), l('Musicians\' Lane', '楽師横丁', '乐师巷'), l('The Quay', '船着き場', '码头'),
  l('The Empty Inn', 'からっぽの宿', '空了的客栈'), l('Twins\' Street', 'ふたご通り', '双胞胎街'), l('Night-Shift House', '夜勤の寮', '夜班宿舍'), l('Early Market', '朝市', '早市'), l('The Draughty House', 'すきま風の家', '漏风的楼'),
  l('Stage Door', '芝居小屋のうら', '剧团后门'), l('Miners\' House', '鉱夫の長屋', '矿工楼'), l('Nurses\' Street', '乳母の通り', '奶娘街'), l('Under the Old Wall', '古い城壁の下', '老城墙下'), l('Clock Tower Square', '時計塔の広場', '钟楼广场'),
];
/** One thing to know, said before the first knock. */
export const HINTS: Line[] = [
  l('Wake the middle ones first', '真ん中から起こすと早い', '先叫醒中间的'), l('Light sleepers are a good start too', '眠りの浅い人からも、いい', '先敲睡得浅的也行'), l('Trumpet flowers: a loud one lives there', 'らっぱの花の窓は、大声の人', '窗台有喇叭花的，是大嗓门'), l('Thick curtains? Wake his neighbours', '厚いカーテンの人は、まわりから', '厚窗帘的别硬敲，敲他四周'), l('The loud one first', 'まずは大声の人から', '先叫醒嗓门大的'),
  l('A wind chime: a baby. One side may be noisy', '風鈴の窓は赤ちゃん。うるさいのは片側だけ', '挂风铃的是娃娃，只能吵一边'), l('Point the trumpets at the curtains', 'らっぱを、カーテンに向けて', '让喇叭对着厚窗帘'), l('Noise does not cross an empty house', '空き家は、音を通さない', '空屋那边，声音过不去'), l('Loud on one side, baby on the other', '大声の人と赤ちゃんは、別々に', '吵的和怕吵的，分两头'), l('Start at both ends', '両はしから始める', '两头一起开工'),
  l('Find the gaps the noise can take', '音の通るすきまをさがす', '找声音过得去的缝'), l('Leave the corners for last', '角は、最後に', '角上的，最后收尾'), l('Noise climbs stairs as well', '音は上にも下にも行く', '声音也会上楼'), l('The bell is early here', 'ここの鐘は、気が早い', '这里的钟特别急'), l('Every piece needs its own first one', 'かたまりごとに、最初の一人を', '每一小块，都得有人起头'),
  l('Look for the way, then knock', '道すじを見てから、たたく', '先看好路，再敲'), l('Two deep ones side by side', '寝ぼすけが、となりどうし', '有两位睡得沉的挨着'), l('Three corners must sleep on', '三つの角は、起こさない', '三个角都惹不得'), l('Three parts, one morning', '三つのかたまりを、ひとつに', '三块要连成一片'), l('Everybody is here', 'みんな、ここにいる', '这里什么人都有'),
];

/** The people: a name, and what they say when they wake. */
export const FOLK: { name: Line; say: Line[] }[] = [
  { name: l('Baker Moll', 'パン屋のモル', '面包师小莫'), say: [l('Flour in my toothpaste again.', '歯みがきに、また小麦粉。', '牙膏里又有面粉。'), l('The bread! The bread!', 'パンが！　パンが！', '面包！我的面包！')] },
  { name: l('Trumpeter Fitz', 'らっぱのフィッツ', '号手小菲'), say: [l('Only one song. A long one.', '一曲だけ。長いやつを。', '就吹一首，长的。'), l('They love it. They\'re shouting.', '大うけだ。みんな叫んでる。', '他们喜欢，都喊起来了。')] },
  { name: l('Cook Barnaby', 'コックのバーナビー', '厨子老巴'), say: [l('The fish was awake before me.', '魚のほうが、先に起きてた。', '鱼比我先醒。'), l('Who wants breakfast? Too late.', '朝めし、いる？　もう食べた。', '谁吃早饭？晚了，吃完了。')] },
  { name: l('Goose girl Tilly', 'がちょう番のティリ', '养鹅的蒂丽'), say: [l('No, YOU started it!', 'そっちが先でしょ！', '明明是你先动嘴的！'), l('He pays no rent, you know.', 'この子、家賃はらってないのよ。', '它可从来不交房租。')] },
  { name: l('Clerk Ned', '書記のネッド', '抄写员阿内'), say: [l('One sock. Every morning, one sock.', '片方だけ。毎朝、片方だけ。', '一只。每天早上都只有一只。'), l('It was on my foot.', 'はいてた。', '原来穿在脚上。')] },
  { name: l('Mr Grumble', 'こごと屋のグラムさん', '爱骂人的古先生'), say: [l('I shall write a letter!', '投書してやる！', '我要写信投诉！'), l('Quiet! I\'m shouting!', '静かに！　いま怒鳴ってるんだ！', '安静！没看见我在喊吗！')] },
  { name: l('Miss Odette', 'オデットさん', '奥黛小姐'), say: [l('Dance first, shoes later.', '先におどって、靴はあと。', '先跳舞，后穿鞋。'), l('It skips. So do I.', '針がとぶ。わたしもはねる。', '唱片会跳，我也会。')] },
  { name: l('Barber Pim', '床屋のピム', '剃头匠皮姆'), say: [l('Half a face will do.', '顔は半分でいい。', '刮半边脸就够了。'), l('Do not make me laugh now.', 'いま笑わせないで。', '现在别逗我笑。')] },
  { name: l('Old Ferdinand', 'フェルじいさん', '费老头'), say: [l('Five more minutes.', 'あと五分。', '再五分钟。'), l('Is it Sunday? It feels like Sunday.', '日曜だろ？　日曜の気がする。', '今天是礼拜天吧？感觉像。'), l('I was awake. I was resting my face.', '起きてたよ。顔を休めてただけだ。', '我醒着呢，我在让脸歇会儿。')] },
  { name: l('Auntie Bertha', 'ベルタおばさん', '胖婶'), say: [l('UP! UP! I\'m up, so YOU\'RE up!', '起きた！　みんな起きる！', '起来了！谁也别睡了！'), l('I am whispering.', 'これでも小声だよ。', '我这已经是小声了。'), l('Who took my good pan?', 'いいほうの鍋、だれだい！', '谁拿了我那口好锅？')] },
];
/** The window knocker, on the title and between the streets. */
export const TALK: Line[] = [l('I\'m paid to be annoying.', 'うるさくするのが、仕事でして。', '我就是靠讨人嫌吃饭的。'), l('Nobody ever asks who wakes me.', 'わたしを起こすのは誰かって？　さあねえ。', '从来没人问过，谁叫我起床。'), l('Left one first. Trust me.', '左から。まあ、見てて。', '先敲左边那扇，信我。')];
export const TIPS: Line[] = [l('Bare pole', 'ただの竿', '光竹竿'), l('Rag head', '布の頭', '布包头'), l('Cork', 'コルク', '软木塞'), l('Brass', '真ちゅう', '黄铜头'), l('Little bell', '小さな鈴', '小铜铃')];
export const TIPNOTES: Line[] = [l('', '', ''), l('Each knock counts for more. And the street has bought tin pans: awake people are louder now.', '一回ぶんが、大きくなる。町にはほうろうの鍋が来て、起きた人も前よりうるさい。', '一下顶得更多。街上添了搪瓷盆，醒来的人也更吵了。'), l('Each knock counts for more. And the street has bought buckets.', '一回ぶんが、また大きく。町にはブリキのバケツが来た。', '一下顶得更多。街上又添了铁皮桶。'), l('Each knock counts for more. And there is a gramophone now.', '一回ぶんが、また大きく。町に蓄音機が来た。', '一下顶得更多。街上有了留声机。'), l('Each knock counts double. And somebody keeps geese.', '一回で、二回ぶん。町でがちょうを飼いはじめた。', '一下顶两下。街上还养了鹅。')];
