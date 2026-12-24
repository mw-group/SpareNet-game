// Every sentence, in English, Japanese and Chinese, each written for itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 0 | 1 | 2;
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' ? 1 : l === 'zh' ? 2 : 0; };
export const say = (l: Line, lang: Lang, ...x: (string | number)[]): string => l[lang].replace(/\{(\d)\}/g, (_, i: string) => String(x[+i] ?? ''));

export const T = {
  title: ['Turn Only What Matters', 'めくるのは、どれ', '只翻要紧的'], under: ['Everyone shows you half. Ask about the half that could go wrong.', 'みんな、半分だけ見せている。あぶないほうを、きこう。', '人人只露一半，问会出事的那一半。'],
  start: ['Hang up the sign', '札をかける', '挂牌子'], how: ['How to play', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], night: ['Night {0}', '第{0}夜', '第 {0} 晚'], open: ['Open', 'あける', '开门'], inn: ['The inn', '宿', '旅馆'],
  paused: ['The queue stands still', '列は、とまっている', '队伍先站着'], resume: ['Go on', 'つづける', '继续'], quit: ['Back to the inn', '宿にもどる', '回旅馆'],
  h0: ['Hold down a covered picture to ask him', '布をおさえたままにして、きいてみる', '按住蒙着布的那块，问他'], h1: ['Nothing left to ask? Open the door', 'もう、きくことがなければ、とびらを', '没有要问的了，就开门'], h2: ['The sign has changed', '札が、かわった', '牌子换了'],
  huh: ['Would it have mattered?', 'それ、関係あります？', '这跟规矩有关系吗？'], lucky: ['You didn’t ask. You got lucky.', 'きかなかったね。運がよかった。', '你没问，运气好。'], tea: ['Tea until the sign changes', '札がかわるまで、お茶を', '喝杯茶，等牌子换'], leave: ['Three frowns. They all go home', 'むっとした客が三人。みんな帰った', '皱了三回眉，客人全走了'],
  clean: ['Not one question wasted.', 'むだな質問、ゼロ。', '一句也没多问。'], passed: ['Everybody is in bed', 'みんな、ふとんに入った', '都睡下了'], again: ['Another lot', 'つぎの客たち', '再来一批'], next: ['Next night', 'つぎの夜', '下一晚'], frownless: ['Nobody frowned', 'だれも、むっとしなかった', '没有人皱眉'], sure: ['Every one judged right', 'ひとりも、見まちがえなし', '一位也没看错'],
  room: ['Open this room for {0}?', '{0}枚で、この部屋をあける？', '花 {0} 枚开这间？'], yes: ['Open it', 'あける', '开'], poor: ['{0} coins short', 'あと{0}枚', '还差 {0} 枚'], newguest: ['Somebody new will be in the queue', 'あたらしい客が、ならぶようになる', '从此多一种客人来排队'], pick: ['Tap a dark window to open that room', '暗い窓をおすと、その部屋があけられる', '点一扇黑窗，开那间房'],
  daily: ['Today’s sign', 'きょうの札', '今天的牌子'], dailyL: ['The same queue for everybody today. Asked too much: {0}', 'きょうは、だれにもおなじ列。むだな質問 {0}', '今天谁来都是这队客人。多问了 {0} 句'], dailyN: ['The same queue for everybody today', 'きょうは、だれにもおなじ列', '今天谁来都是这队客人'], write: ['Write a sign', '札を書く', '你来写牌子'], writeL: ['Tap a picture to change it', '絵をおすと、かわる', '点图换一样'], hang: ['Hang it up', 'かける', '挂上去'], nights: ['Any night again', 'すきな夜を、もういちど', '回到哪一晚'], same: ['That says the same thing twice', 'おなじことを、二度言っている', '这不是说了两遍一样的吗'],
  end: ['The sign and the pen are yours', '札と筆は、あなたのもの', '牌子和笔，都给你了'], end1: ['“You let them in for the right reasons. I counted.”', '「合ってたし、理由も合ってた。数えてたよ。」', '“人放对了，理由也对。我数着呢。”'], end2: ['Outside, somebody new is standing in the queue, with a hat, and a cloak.', '外の列に、あたらしい人がいる。帽子をかぶって、マントにくるまって。', '门外又站了一位新来的，戴着帽子，裹着斗篷。'],
  how1: ['The landlady hangs up a rule. Every guest shows you only a part. A cloth hides the rest.', 'おかみが、決まりを一まいかける。客が見せるのは、いちぶだけ。のこりは布の下。', '老板娘挂一条规矩。每位客人只露一部分，剩下的蒙着布。'],
  how2: ['Try both in your head: he has it, he has it not. If he keeps the rule either way, leave him alone. If not, ask.', '頭のなかで、両方ためす。あるとき、ないとき。どちらでも決まりどおりなら、きかない。ちがうなら、きく。', '在心里两种都试一遍：有，没有。怎么都不犯规就别问，有一种会犯规就得问。'],
  how3: ['A needless question makes a frown. Three frowns, or one wrong guest inside, and another lot comes.', 'いらない質問をすると、むっとされる。三回むっとされるか、まずい客をひとり入れたら、やりなおし。', '问了不该问的，他会皱眉。皱三回，或者放进去一位犯规的，就得再来一批。'],
  keysK: ['Arrows: choose　Space, held: ask　X: “no need”　Enter: open the door　Esc: pause', '矢印：えらぶ　スペース長おし：きく　X：「いらない」　Enter：とびら　Esc：とめる', '方向键：选　按住空格：问　X：记“不用问”　回车：开门　Esc：停'], keysP: ['Stick: choose　A, held: ask　X: “no need”　Y: open the door', 'スティック：えらぶ　A長おし：きく　X：「いらない」　Y：とびら', '摇杆：选　按住 A：问　X：记“不用问”　Y：开门'], keysT: ['Hold a cloth: ask　Tap a guest: “no need”', '布を長おし：きく　客をおす：「いらない」', '按住布：问　点客人：记“不用问”'],
} satisfies Record<string, Line>;

/** Each sign as the landlady writes it, and what happens when the wrong one gets in. The nineteenth of the list belongs to the second half of night eighteen. */
export const SIGNS: [Line, Line][] = [
  [['If you shed, wear a hat', '毛がぬける方は、帽子を', '会掉毛的，要戴帽子'], ['Hair. So much hair.', '毛。毛だらけ。', '毛，全是毛。']],
  [['With a child, stay downstairs', 'お子さまづれは、一階へ', '带孩子的，要住一楼'], ['Small feet above everybody, until four.', '頭の上で、小さな足音。四時まで。', '楼上小脚丫跑到四点。']],
  [['Up all night? Soft shoes', '夜ねむらない方は、やわらかい靴を', '夜里不睡的，要穿软鞋'], ['Clop. Clop. Clop. Good morning.', 'コツ。コツ。コツ。おはよう。', '咯噔，咯噔，咯噔。天亮了。']],
  [['If you breathe fire, take the stone chair', '火をふく方は、石のいすへ', '会喷火的，要坐石头椅子'], ['That was the good chair.', 'いいほうの、いすだったのに。', '那是把好椅子。']],
  [['Red badge? Circle on the back', '名札が赤い方は、うらに丸', '名牌是红的，背面要画圈'], ['No circle. She will not say why it is bad.', '丸がない。なぜまずいかは、言わない。', '没画圈。她不肯说为什么不行。']],
  [['Even number? Bring an umbrella', '番号が偶数の方は、かさを', '号码是双数的，要带伞'], ['It rained. Only on room 14.', '雨がふった。14号室にだけ。', '下雨了，只下在 14 号房。']],
  [['Only those who fly may sleep in the attic', '屋根裏は、飛べる方だけ', '只有会飞的，才能住顶楼'], ['The attic has no stairs. It has a hole now.', '屋根裏に階段はない。いまは穴がある。', '顶楼没有楼梯，现在有个洞。']],
  [['Only those who have paid get a key', 'かぎは、払った方だけ', '只有付过钱的，才能拿钥匙'], ['The key is gone. So is the towel.', 'かぎがない。タオルもない。', '钥匙没了，毛巾也没了。']],
  [['Porridge only for those without teeth', 'おかゆは、歯のない方だけ', '只有没牙的，才能喝粥'], ['He ate the spoon.', 'さじまで、食べられた。', '他把勺子也吃了。']],
  [['Only if your shadow points left, sit left', '左の席は、影が左むきの方だけ', '只有影子朝左的，才能坐左边'], ['Two shadows are fighting for the cushion.', '影がふたつ、座ぶとんを取りあっている。', '两个影子在抢一个垫子。']],
  [['Carrying a shell? You get a tub, not a room', 'からをせおった方には、部屋でなく、たらいを', '背着壳的不用给房间，要给一盆水'], ['He is in his room. Inside the room.', '部屋のなかで、また部屋に入っている。', '他进了房间，又在房间里进了房间。']],
  [['Socks on, unless your feet are washed', '足をあらった方のほかは、くつしたを', '除非洗过脚，不然要穿袜子'], ['Footprints. On the ceiling as well.', '足あと。天井にも。', '脚印，天花板上也有。']],
  [['Take a number, unless you know the cook', '料理番の知りあいのほかは、番号札を', '除非认识厨子，不然要排队'], ['“And who are you?” said the cook.', '「どちらさん？」と料理番。', '厨子问：“你谁啊？”']],
  [['A tail, please, unless born in the rain', '雨の日生まれのほかは、しっぽを', '除非是雨天生的，不然要有尾巴'], ['No tail. The coat hook is offended.', 'しっぽがない。かぎざおが、すねている。', '没有尾巴，衣钩很失望。']],
  [['Not wet and electric at once', 'ぬれていて、びりびりする方は、おことわり', '不能又湿又带电'], ['Everybody’s hair stands up. Even the wig’s.', 'みんなの髪が立った。かつらまで。', '所有人的头发都站起来了，假发也是。']],
  [['No singing next door to somebody', 'となりに住んで、しかも歌う方は、おことわり', '不能又会唱又住隔壁'], ['Verse eleven.', '十一番の歌詞に入った。', '唱到第十一段了。']],
  [['Sugar or salt. Not both', 'さとうと塩、両方はだめ', '不能又拿糖又拿盐'], ['Someone has mixed the jars. Breakfast is brave.', 'つぼが、まざった。朝ごはんは、勇気がいる。', '罐子混了，早饭要有勇气。']],
  [['Not a key and an umbrella', 'かぎと、かさ、両方はだめ', '不能又拿钥匙又拿伞'], ['He has locked the umbrella in.', 'かさを、閉じこめてしまった。', '他把伞锁屋里了。']],
  [['Only a cat that has been greeted sleeps on the desk', '帳場で寝ていいのは、あいさつずみの猫だけ', '只有打过招呼的猫，才能睡柜台'], ['Nobody greeted it. It is sleeping on the bill.', 'あいさつ、まだ。請求書の上で寝ている。', '没人跟它打招呼，它睡在账单上。']],
  [['Snorers have the single rooms, and only snorers', 'ひとり部屋はいびきの方、いびきの方はひとり部屋', '住单间的就是打呼噜的，打呼噜的就住单间'], ['Six people are awake. One is not.', '六人が起きている。ひとりは寝ている。', '六位醒着，一位睡得很香。']],
  [['Horns have bells, bells have horns', '角があれば鈴、鈴があれば角', '有角的就戴铃，戴铃的就有角'], ['Something came round the corner without a sound.', '音もなく、角をまがってきた。', '拐角过来一位，一点声音也没有。']],
  [['Ticket taken means stamped, stamped means ticket taken', '切符をわたした方には判、判のある方は切符ずみ', '收了票的就盖了章，盖了章的就收了票'], ['He stamped himself. Everywhere.', '自分で判をおした。ぜんしんに。', '他自己盖的章，盖了一身。']],
  [['Sign in, unless you are see-through', 'すきとおっている方のほかは、記帳を', '除非是透明的，不然要登记'], ['One too many at breakfast. Nobody will say who.', '朝ごはんに、ひとり多い。だれも言わない。', '早饭多了一位，谁也不肯说是谁。']],
  [['Big and heavy? The back door', '大きくて重い方は、裏口へ', '又大又重的，要走后门'], ['The front door is wider now.', '表のとびらが、ひろくなった。', '前门变宽了。']],
  [['Striped and hopping in on one leg? Turn round once', 'しま模様で片足とびの方は、ひとまわり', '又穿条纹又单脚跳来的，先转一圈'], ['He did not turn. The clock did.', 'まわらなかった。かわりに時計がまわった。', '他没转，钟转了一圈。']],
  [['Afraid of the dark and alone? Take a lamp', '暗いのがこわくて、ひとりの方には、あかりを', '又怕黑又一个人来的，给一盏灯'], ['He is asleep. In your bed. Under you.', 'もう寝ている。あなたのふとんで。あなたの下で。', '他睡着了，在你床上，在你下面。']],
  [['Knives or bows go to the desk', '刀か弓をお持ちの方は、帳場へあずける', '带刀的或者带弓的，存柜台'], ['Nobody is hurt. The melon is in slices.', 'けがはない。すいかは、うす切り。', '没人受伤，西瓜成了片。']],
  [['Losing hair or scales? Take a small broom', '毛かうろこの落ちる方に、小ぼうきを', '掉毛的或者掉鳞的，领一把小扫帚'], ['The soup glitters.', 'みそしるが、きらきらしている。', '汤里亮晶晶的。']],
  [['Wood or water in your name? Take a button', '名前に木か水のつく方に、ボタンを', '名字里有“木”的或者有“水”的，领一颗纽扣'], ['No button. A door fell off, far away.', 'ボタンがない。遠くで、とびらがはずれた。', '没领纽扣，远处有扇门掉了。']],
  [['Old and won’t admit it? Take the ramp', 'お年なのに、みとめない方は、坂道へ', '又老又不肯承认的，走斜坡'], ['“I am resting. On the third step. Since Monday.”', '「三段めで休んでいるだけだ。月曜から」', '“我就歇一会儿。”从星期一歇到现在。']],
  [['Wet? Wipe your feet. From the mud? Wipe your feet', 'ぬれた方は足をふく。どろから来た方も足をふく', '湿的要擦脚；泥里来的也要擦脚'], ['There is a pond in the corridor. It has a frog.', 'ろうかに池。かえるもいる。', '走廊里有了个池塘，还有青蛙。']],
  [['Climbing walls? Sign here. Walking through them? Sign here', '壁をのぼる方は署名。壁をぬける方も署名', '会爬墙的要签名；会穿墙的也要签名'], ['Half of him is in room nine.', '半分だけ、九号室にいる。', '他有一半在九号房。']],
  [['Three heads: three breakfasts. No supper: three breakfasts', '頭が三つなら朝食三つ。夕食ぬきも朝食三つ', '三个头的要三份早饭；没吃晚饭的也要三份早饭'], ['Two of the heads are singing about eggs.', '頭ふたつが、たまごの歌をうたっている。', '有两个头在唱鸡蛋歌。']],
  [['If you shed, wear a hat', '毛がぬける方は、帽子を', '会掉毛的，要戴帽子'], ['The broom has handed in its notice.', 'ほうきが、辞表を出した。', '扫帚递了辞呈。']],
  [['Hot spring? Wash your hair. Washed hair? A towel', '温泉に入る方は髪をあらう。髪をあらう方は手ぬぐいを', '泡温泉的要洗头；洗头的要戴毛巾'], ['Drip. Drip. It has reached the piano.', 'ぽた。ぽた。ピアノまで来た。', '滴答，滴答，滴到钢琴了。']],
  [['Drinks? With a snack. Snacks? With clean hands', 'お酒には、つまみを。つまみの方は、手をあらう', '喝酒的要吃点心；吃点心的要洗手'], ['There is a hand in sauce on every door.', 'どの戸にも、たれのついた手のあと。', '每扇门上一个酱手印。']],
  [['Leaving? Give back the key. Key back? Draw a hand in the book', 'お発ちの方はかぎを返す。返した方は、帳面に手の絵を', '退房的要交钥匙；交钥匙的要在本子上画一只手'], ['He drew a foot.', '足をかいた。', '他画了一只脚。']],
  [['Lost something or found something? The desk', 'なくした方も、ひろった方も、帳場へ', '弄丢东西的或者捡到东西的，来柜台'], ['He found the desk.', '帳場をひろってしまった。', '他把柜台捡走了。']],
  [['Three nights: cheaper. Birthday: cheaper', '三泊の方は割引。お誕生日の方も割引', '住三晚的有折扣；生日的也有折扣'], ['She paid in full. She is telling everybody.', '定価で払った。みんなに言いふらしている。', '她付了全价，正在告诉每一个人。']],
  [['Regulars have their own slippers, and only regulars', '常連さんには自分のスリッパ、自分のスリッパがあれば常連さん', '常客就有自己的拖鞋，有自己拖鞋的就是常客'], ['Those are your slippers.', 'それ、あなたのスリッパ。', '那是你的拖鞋。']],
  [['Porters must read people. Who reads people must be the boss', '門番は人を見る。人を見る者は、あるじになる', '当门童的要会看人；会看人的要当老板'], ['Somebody has sold the inn. To the cat.', 'だれかが宿を売った。猫に。', '有人把旅馆卖了，卖给了猫。']],
];
/** What the landlady, the cat that is no cat and the bookkeeper say between the nights. */
export const TALK: { who: 'host' | 'g.3' | 'g.2'; line: Line }[] = [
  { who: 'host', line: ['The one with the bare head. Look at him twice.', '帽子のない人。二回、見るといいよ。', '光着头的那位，多看一眼。'] }, { who: 'g.3', line: ['I am not a cat. Next question.', '猫ではない。つぎの質問。', '我不是猫。下一题。'] }, { who: 'host', line: ['Even numbers bring umbrellas. Don’t ask. Well, ask them. Don’t ask me.', '偶数はかさ。きかないで。いや、客にはきいて。わたしにはきかないで。', '双数带伞。别问。不对，问客人，别问我。'] }, { who: 'g.2', line: ['“Yes.” “No.” “It depends which of us you asked.”', '「はい」「いいえ」「だれにきいたかによる」', '“是。”“不是。”“看你问的是哪一个。”'] },
  { who: 'host', line: ['“Only” turns the arrow round. I learnt that with a hole in the roof.', '「だけ」は、矢印が逆。屋根に穴があいて、おぼえた。', '“只有”两个字，箭头就反过来。屋顶破了我才学会的。'] }, { who: 'g.3', line: ['The rule is for cats. Therefore, good evening.', '猫の決まりだろう。では、こんばんは。', '那是管猫的规矩，所以，晚上好。'] }, { who: 'g.2', line: ['If one of us is hungry, all of us order.', 'ひとりがすいたら、三人で頼む。', '一个饿了，三个一起点。'] }, { who: 'host', line: ['You let in the right ones for the wrong reason. I counted.', '合ってたけど、理由がちがう。数えてたよ。', '人是放对了，理由不对。我数着呢。'] },
  { who: 'g.3', line: ['Checking my tail proves nothing about my hat.', 'しっぽを見ても、帽子のことはわからんよ。', '看了我的尾巴，也不知道我的帽子。'] }, { who: 'host', line: ['I had a rule about rules. I lost it.', '札についての札もあったんだけど、なくした。', '我原来还有一条管规矩的规矩，弄丢了。'] }, { who: 'g.2', line: ['We agreed once. It was a Tuesday.', '意見が合ったことが一度ある。火曜だった。', '我们意见一致过一次，那天是星期二。'] }, { who: 'host', line: ['Three things on one guest? Begin with the one that ends it.', '三つある客は、一度で片づくほうから。', '一位客人三样事，先问一句就能了结的那样。'] },
];
/** For signs of one's own: what can be put on them. */
export const NAMES: Record<string, Line> = {
  fur: ['sheds', '毛がぬける', '掉毛'], hat: ['hat', '帽子', '戴帽子'], umbrella: ['umbrella', 'かさ', '带伞'], fire: ['breathes fire', '火をふく', '喷火'], key: ['key', 'かぎ', '拿钥匙'], wings: ['can fly', '飛べる', '会飞'], shell: ['shell', 'から', '背着壳'], socks: ['socks', 'くつした', '穿袜子'], tail: ['tail', 'しっぽ', '有尾巴'], wet: ['wet', 'ぬれている', '湿的'], spark: ['electric', 'びりびり', '带电'], sing: ['sings', '歌う', '会唱'],
  horn: ['horns', '角', '有角'], bell: ['bell', '鈴', '戴铃'], snore: ['snores', 'いびき', '打呼噜'], ticket: ['ticket', '切符', '有票'], clear: ['see-through', 'すきとおる', '透明'], big: ['big', '大きい', '大个子'], stripe: ['striped', 'しま模様', '穿条纹'], hop: ['hops', '片足とび', '单脚跳'], dark: ['fears the dark', '暗いのがこわい', '怕黑'], lamp: ['lamp', 'あかり', '拿灯'], broom: ['broom', 'ほうき', '拿扫帚'], button: ['button', 'ボタン', '有纽扣'], old: ['old', 'お年', '上年纪'], mud: ['muddy', 'どろ', '一身泥'], three: ['three heads', '頭が三つ', '三个头'], birthday: ['birthday', '誕生日', '过生日'], slippers: ['slippers', 'スリッパ', '有拖鞋'], snack: ['snack', 'つまみ', '吃点心'],
};
export const FORM: Record<string, Line> = {
  if: ['{0}: must have {1}', '「{0}」なら、「{1}」', '“{0}”的，就要“{1}”'], only: ['Only “{0}” may have “{1}”', '「{1}」は、「{0}」だけ', '只有“{0}”的，才能“{1}”'], unless: ['“{1}”, unless “{0}”', '「{0}」のほかは、「{1}」', '除非“{0}”，不然要“{1}”'], nand: ['Not “{0}” and “{1}” at once', '「{0}」と「{1}」、両方はだめ', '不能又“{0}”又“{1}”'], iff: ['“{0}” means “{1}”, and back', '「{0}」なら「{1}」、「{1}」なら「{0}」', '“{0}”的就“{1}”，“{1}”的就“{0}”'],
  and: ['“{0}” and “{1}”: must have “{2}”', '「{0}」で「{1}」なら、「{2}」', '又“{0}”又“{1}”的，要“{2}”'], or: ['“{0}” or “{1}”: must have “{2}”', '「{0}」か「{1}」なら、「{2}」', '“{0}”或者“{1}”的，要“{2}”'], both: ['“{0}”: “{2}”. “{1}”: “{2}”', '「{0}」なら「{2}」。「{1}」も「{2}」', '“{0}”要“{2}”；“{1}”也要“{2}”'], chain: ['“{0}”: “{1}”. “{1}”: “{2}”', '「{0}」なら「{1}」。「{1}」なら「{2}」', '“{0}”要“{1}”；“{1}”要“{2}”'],
};
