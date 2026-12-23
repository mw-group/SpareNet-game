// Small Weather, the words of the interface. What happens is in events.ts, the twelve weathers are in forms.ts.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const pick = (l: Line, lang: Lang): string => l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

/** Names for the cloud. They are chosen, not typed. */
export const NAMES: Line[] = [
  ['Dab', 'ぽつ', '点点'], ['Mumble', 'もごもご', '咕噜'], ['Crumb', 'パンくず', '面包屑'], ['Button', 'ボタン', '扣子'], ['Tuft', 'ふわ', '毛毛'], ['Dumpling', 'おだんご', '团子'],
  ['Pillow', 'まくら', '枕头'], ['Achoo', 'くしゅん', '阿嚏'], ['Teaspoon', '小さじ', '小勺'], ['Monday', '月曜日', '星期一'], ['Turnip', 'かぶ', '萝卜'], ['Later', 'あとで', '等会儿'],
];
export const PEOPLE: Record<string, Line> = {
  quill: ['Miss Quill', 'クイルさん', '奎尔小姐'], tam: ['Tam', 'タム', '塔姆'], rook: ['Auntie Rook', 'ルークおばさん', '鲁克大婶'], low: ['Captain Low', 'ロウ船長', '洛船长'], soot: ['Soot', 'スート', '煤球'],
};
export const FOOD: Record<string, Line> = {
  dew: ['Morning dew', '朝つゆ', '晨露'], tea: ['Tea steam', 'お茶の湯気', '茶的热气'], candle: ['Candle glow', 'ろうそくの火', '烛光'],
  ice: ['Icicles', 'つらら', '冰柱'], fizz: ['Fizzy bubbles', 'ソーダの泡', '汽水泡泡'], camomile: ['Camomile', 'カモミール', '洋甘菊'],
};
/** What each food does, in the words of Miss Quill. */
export const FOOD_NOTE: Record<string, Line> = {
  dew: ['makes it wetter', 'しっとりする', '更湿润'], tea: ['warm and wet', 'ほかほか、しっとり', '暖和，有点湿'], candle: ['warm and dry', 'ほかほか、からっと', '暖和又干爽'],
  ice: ['makes it colder', '冷たくなる', '更冷'], fizz: ['makes it wilder', '元気になる', '更闹腾'], camomile: ['calm and dry', '静かに、からっと', '安静又干爽'],
};
export const PLACES: Record<string, Line> = { meadow: ['The meadow', '草原', '草地'], harbour: ['The harbour', '港', '港口'], town: ['Over the roofs', '屋根の上', '屋顶上空'], hill: ['The mountain', '山の上', '山上'] };
export const PLACE_NOTE: Record<string, Line> = {
  meadow: ['sun, dew, feathers', '日ざし、つゆ、羽', '阳光、露水、羽毛'], harbour: ['gusts, spray, embers', '風、しぶき、火の粉', '阵风、水花、火星'],
  town: ['embers, sun, gusts', '火の粉、日ざし、風', '火星、阳光、阵风'], hill: ['frost, feathers, embers', '霜、羽、火の粉', '霜花、羽毛、火星'],
};
export const TUNE: Record<string, Line> = { lull: ['Lullaby', '子守歌', '摇篮曲'], march: ['March', '行進曲', '进行曲'], waltz: ['Waltz', 'ワルツ', '圆舞曲'] };
export const TUNE_NOTE: Record<string, Line> = { lull: ['makes it calmer', 'おだやかになる', '更安静'], march: ['makes it wilder', '元気になる', '更闹腾'], waltz: ['makes it glad', 'うれしくなる', '更开心'] };
export const CARE: Record<string, Line> = { food: ['Food', 'ごはん', '吃的'], walk: ['Walk', 'さんぽ', '散步'], music: ['Music', '音楽', '音乐'], stroke: ['Stroke', 'なでる', '摸摸'], alone: ['Let be', 'そっとする', '随它去'] };
export const KEEPS: Record<string, Line> = {
  kite: ['Tam\'s first kite', 'タムの最初の凧', '塔姆的第一只风筝'], peg: ['The wedding peg', '結婚式の洗濯ばさみ', '婚礼上的夹子'], button: ['Soot\'s best button', 'スートの一番のボタン', '煤球最好的扣子'],
  compass: ['The Captain\'s compass', '船長の羅針盤', '船长的罗盘'], glass: ['The honest barometer', '正直な晴雨計', '老实的晴雨表'],
};

/** The diary, one line a night; it tells where the cloud is heading. */
export const DIARY: Record<string, Line[]> = {
  warm: [['* is as warm as a loaf of bread tonight.', '今夜の*は、焼きたてのパンみたいにあたたかい。', '今晚的*像刚出炉的面包一样暖。'], ['The butter melts when * looks at it.', '*が見ると、バターがとける。', '*看黄油一眼，黄油就化了。'], ['* smells of summer, and slightly of toast.', '*は夏のにおいがする。少し、トーストのにおいも。', '*身上有夏天的味道，还有一点点烤面包味。']],
  cold: [['Its rim was cold tonight. * says it likes that.', '今夜は、ふちが冷たい。*は、それが好きらしい。', '今晚它的边缘是凉的。*说它喜欢这样。'], ['* breathed on the window: ice flowers.', '*が窓に息をかけた。氷の花がさいた。', '*对着窗子呵了口气，开出了冰花。'], ['I put on a second pair of socks. * did not understand why.', 'くつ下を二枚重ねた。*は、わけがわからないようだ。', '我多穿了一双袜子。*不明白为什么。']],
  wet: [['* drips. I have run out of bowls.', '*がしずくをたらす。もう、どんぶりがない。', '*滴滴答答的，家里的碗已经不够用了。'], ['Snails have come to see *. They look at it with respect.', 'カタツムリが*に会いにきた。尊敬のまなざしだ。', '蜗牛们来看*，目光里满是敬意。'], ['Everything in the room is a little curly today. That is *.', '部屋じゅうのものが、少しくるんとしている。*のせいだ。', '屋里的东西今天都有点卷。是*弄的。']],
  dry: [['* rustles when one touches it, like paper.', 'さわると、*は紙みたいに、かさかさ鳴る。', '碰一碰*，会像纸一样沙沙响。'], ['* is so light and dry today that the light goes through.', '今日の*は軽くて、かわいていて、光がすける。', '今天的*又轻又干，连光都透得过来。'], ['The washing dries when * goes by.', '*が通ると、洗濯ものがかわく。', '*从旁边经过，衣服就干了。']],
  wild: [['Something rumbled in the cupboard. It was *, practising.', '戸だなの中が、ごろごろいった。練習中の*だった。', '柜子里轰隆了一声。是*在练习。'], ['My hair stands on end when * laughs.', '*が笑うと、髪の毛がさか立つ。', '*一笑，我的头发就竖起来。'], ['* has been round the lamp a hundred times. The lamp is dizzy.', '*はランプのまわりを百回まわった。ランプが目をまわしている。', '*绕着灯转了一百圈，把灯都转晕了。']],
  calm: [['* lay over the table all evening like a cloth.', '*はひと晩じゅう、テーブルクロスみたいに机の上にいた。', '*整个晚上都像桌布一样铺在桌上。'], ['It is so quiet that one can hear * think.', '静かで、*の考えごとが聞こえそうだ。', '安静得能听见*在想事情。'], ['A moth sat down on *. Neither of the two moved for an hour.', '*にガがとまった。一時間、どちらも動かなかった。', '一只飞蛾落在*身上。整整一个钟头，谁也没动。']],
  bond: [['* waits for me at the door now. It says it just happened to be there.', '*がドアで待っているようになった。たまたまですよ、という顔で。', '*现在会在门口等我，它说只是碰巧在那儿。'], ['* held on to my sleeve until it was asleep.', '*は眠るまで、そでをつかんでいた。', '*抓着我的袖子，一直到睡着。'], ['* has the shape of my pillow tonight.', '今夜の*は、わたしの枕のかたちをしている。', '今晚的*，是我枕头的形状。']],
  own: [['* had something to do today. It did not say what.', '*は用事があったらしい。何かは、言わない。', '*今天有事要忙，没说是什么事。'], ['I found * looking at the horizon. I went out again on tiptoe.', '*が地平線を見ていた。つま先立ちで、部屋を出た。', '我看见*在望着地平线，就踮着脚又退了出去。'], ['* has moved to the top of the wardrobe. It has a view there.', '*は洋服だんすの上へ引っこした。ながめがいいそうだ。', '*搬到衣柜顶上去了，说那儿风景好。']],
  joy: [['* hums. It has no idea of melody, and a very great deal of feeling.', '*が鼻歌をうたう。メロディーはないが、気持ちはたっぷりだ。', '*在哼歌。没什么调子，感情倒很充沛。'], ['* laughed in its sleep. It drizzled a little.', '*が寝ながら笑った。少し、こぬか雨。', '*在梦里笑了，下了一点毛毛雨。'], ['* danced with the broom today. The broom led.', '*が、ほうきと踊った。リードしたのは、ほうき。', '*今天和扫帚跳舞，是扫帚领的舞。']],
  even: [['* is a cloud. More cannot be said tonight.', '*は雲だ。今夜、言えるのは、そこまで。', '*是一朵云。今晚能说的就这么多。'], ['* was a bit of everything today.', '今日の*は、なんでも少しずつだった。', '*今天什么都有一点。'], ['Weather in the room: pleasant.', '部屋の天気、よし。', '屋里的天气：宜人。']],
  hungry: [['* is so thin that one can read through it. Food tomorrow!', '*がうすくて、本が読めるほど、すけている。あしたは、ごはん。', '*薄得能透过去看书。明天得喂它吃的！'], ['A stomach is rumbling. It is not mine.', 'おなかが鳴っている。わたしのではない。', '有谁的肚子在叫，不是我的。']],
};

export const WORDS: Record<string, Line> = {
  title: ['Small Weather', 'ちいさな天気', '小小的天气'],
  subtitle: ['Raise a cloud. Thirty days.', '雲をひとつ、三十日。', '把一朵云，养三十天'],
  start: ['A cloud comes in', '雲が、入ってくる', '有朵云进来了'], again: ['Raise another cloud', 'もうひとつ、育てる', '再养一朵云'], resume: ['Go on', 'つづきから', '继续'],
  restart: ['Begin with a new cloud', '新しい雲ではじめる', '换一朵云重新开始'], book: ['Book of weathers', '天気の本', '天气之书'],
  sure: ['Let this cloud go?', 'この雲を、手ばなしますか', '要和这朵云告别吗？'], sureText: ['# will find another window.', '#は、べつの窓を見つけるでしょう。', '#会找到另一扇窗的。'],
  yes: ['Yes', 'はい', '好'], no: ['No, stay', 'いいえ', '不，留下'], ok: ['All right', 'わかった', '好的'], next: ['Next', 'つぎへ', '下一步'],
  day: ['Day #', '#日め', '第 # 天'], left: ['# days left', 'あと#日', '还有 # 天'], left1: ['one day left', 'あと一日', '还有一天'], left0: ['the last day', '最後の日', '最后一天'], dark: ['Night', '夜', '夜里'], daytime: ['Daytime', '昼', '白天'], evening: ['Evening', '夕方', '傍晚'],
  nameAsk: ['What is it called?', '名前は', '叫它什么？'], others: ['Other names', 'ほかの名前', '换一批'],
  askDay: ['What shall we do today?', '今日は何をしよう', '今天做点什么？'], askEve: ['And in the evening?', '夕方は、どうしよう', '傍晚呢？'],
  whichFood: ['What is there to eat?', '何を食べようか', '吃点什么？'], whichPlace: ['Where to?', 'どこへ行こう', '去哪儿？'], whichTune: ['Which tune?', 'どの曲にしよう', '放哪一首？'], back: ['Back', 'もどる', '返回'],
  fav: ['its favourite', '大好物', '它最爱吃的'],
  walkHelp: ['Pull * with your finger. It eats whatever it touches.', '指で*をひっぱろう。さわったものは、なんでも食べる。', '用手指带着*飞，碰到什么它就吃什么。'],
  walkKeys: ['Lead * with the mouse, the arrows or the stick. It eats whatever it touches.', 'マウスか矢印かスティックで、*をみちびこう。さわったものは、なんでも食べる。', '按住鼠标，或用方向键、摇杆，带着*飞。碰到什么它就吃什么。'],
  musicHelp: ['Tap when a note reaches the comb.', '音がくしにとどいたら、タップ。', '音符碰到梳齿时，点一下。'],
  strokeHelp: ['Stroke * slowly to and fro.', '*を、ゆっくり、なでてあげよう。', '慢慢地来回摸摸*。'],
  strokeKeys: ['Stroke * to and fro with the mouse, or press left and right.', 'マウスで、ゆっくりなでよう。左右の矢印でも、なでられる。', '按住鼠标来回摸摸*，也可以按左右方向键。'],
  granted: ['Just what it wanted', 'それが、ほしかった', '正合它的心意'], loved: ['Its favourite!', '大好物だ', '是它最爱吃的！'],
  wetter: ['wetter', 'しっとり', '更湿'], drier: ['drier', 'からっと', '更干'], warmer: ['warmer', 'あたたかく', '更暖'], colder: ['colder', 'ひんやり', '更冷'], wilder: ['wilder', '元気に', '更闹'], calmer: ['calmer', 'おだやかに', '更静'],
  cold: ['cold', '冷', '冷'], warm: ['warm', '温', '暖'], dry: ['dry', 'かわき', '干'], wet: ['wet', 'しめり', '湿'], calm: ['calm', '静か', '静'], wild: ['wild', '元気', '闹'],
  diary: ['Diary', '日記', '日记'], night: ['Good night', 'おやすみ', '晚安'],
  gone: ['The window is open.', '窓は開いている。', '窗子开着。'], goodbye: ['Morning of the thirty-first day. * looks round once more.', '三十一日めの朝。*は、もう一度ふりかえった。', '第三十一天的早晨。*又回头看了一眼。'],
  became: ['* has become:', '*は、この天気になった', '*长成了：'],
  newPage: ['A new page in the book of weathers: # of 12', '天気の本に、新しいページ。十二のうち#', '天气之书多了一页：12 页里的第 # 页'], oldPage: ['You have met this weather before. It greets you.', 'まえにも会った天気だ。あいさつしてくれた。', '你见过这种天气，它向你打了个招呼。'],
  toBook: ['Look at the book', '本を見る', '翻翻那本书'], bookHint: ['Every weather comes from how it was treated.', 'どの天気になるかは、育て方しだい。', '长成哪种天气，全看你怎么养。'],
  raised: ['met # times', '#回会った', '见过 # 次'], once: ['met once', '一回会った', '见过一次'], shelf: ['Keepsakes', '思い出の棚', '纪念品'], allBook: ['The book is full. Miss Quill has closed it, and opened the window.', '本がいっぱいになった。クイルさんは本をとじて、窓を開けた。', '书写满了。奎尔小姐合上书，打开了窗。'],
  menu: ['Pause', 'ひとやすみ', '歇一会儿'], help: ['How it goes', '遊びかた', '怎么玩'], toTitle: ['To the title', 'タイトルへ', '回到标题'], saved: ['Everything is saved after each step.', 'ひとつ終わるごとに、保存されます。', '每做完一步都会自动保存。'],
  help1: ['Twice a day you do something for your cloud. All of it changes the cloud: warm or cold, wet or dry, wild or calm.', '一日に二回、雲の世話をします。何をしても、雲は変わります。あたたかく、冷たく、しっとり、からっと、元気に、おだやかに。', '每天为你的云做两件事。每一件都会改变它：变暖或变冷，变湿或变干，变闹或变静。'],
  help2: ['The bubble beside it shows what it would like today. Nobody has to obey, but it is glad.', 'そばの吹き出しは、今日してほしいこと。したがわなくてもいいけれど、かなえると喜びます。', '旁边的气泡是它今天想要的。不照办也行，照办了它会很高兴。'],
  help3: ['You may stroke and poke it at any time, that is free. There is no hurry, and no wrong weather.', 'いつでも、なでたり、つついたりできます。いそがなくていいし、悪い天気もありません。', '随时可以摸摸它、戳戳它，不算次数。不用着急，也没有哪种天气是不好的。'],
  welcomeBack: ['* was asleep. It has not missed you at all. (It has.)', '*は寝ていた。ぜんぜん、さみしくなかったそうだ。（さみしかった）', '*刚才在睡觉。它一点也没想你。（其实想了）'],
  postcard: ['A postcard from the last cloud:', 'まえの雲から、絵はがき', '上一朵云寄来的明信片：'], postText: ['"The view is good. Eat properly. #"', '「ながめは最高。ちゃんと食べてね。#」', '“这儿风景很好。你要好好吃饭。#”'],
};

/** What it did when it was left alone. */
export const SOLO: Line[][] = [
  [['* slept, and snored a very fine drizzle.', '*は眠って、とても細かい霧雨のいびきをかいた。', '*睡着了，打的呼噜是极细的毛毛雨。'], ['* did nothing, very thoroughly.', '*は、念入りに、なにもしなかった。', '*非常认真地什么也没做。'], ['* lay in the sun and thought about elephants.', '*は日なたで、象のことを考えていた。', '*躺在太阳里，想着大象的事。']],
  [['* went out for a look and came back by itself.', '*は、ちょっと見にいって、自分で帰ってきた。', '*出去看了看，自己回来了。'], ['* has been to the chimneys. They are old friends now.', '*はえんとつたちに会ってきた。もう、なじみらしい。', '*去找烟囱们玩了，它们已经是老朋友了。'], ['* sat on the weather vane and turned it the other way.', '*は風見鶏にすわって、逆むきに回してきた。', '*坐到风向标上，把它转到了另一边。']],
  [['* counted the beams of the ceiling. There are seven. Now there are.', '*は天井のはりを数えた。七本。いまは、七本。', '*数了数天花板的梁，有七根。现在是七根了。'], ['* practised looking dangerous.', '*は、こわい顔の練習をしていた。', '*在练习怎么显得很可怕。'], ['* read your book from above. It has questions.', '*は上から、あなたの本を読んだ。質問があるそうだ。', '*从上面读了你的书，它有几个问题。']],
];
