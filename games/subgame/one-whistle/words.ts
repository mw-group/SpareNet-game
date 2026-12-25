// Every text of the game, written for each language by itself.
import type { Line } from './ui';

export const T = {
  title: ['Two Dogs, One Whistle', '笛ひとつ、犬ふたつ', '一哨两犬'], under: ['Both dogs hear everything. That is the trouble.', '二匹とも、ぜんぶ聞こえてる。そこが、こまる。', '两只狗都听得见。麻烦就在这儿。'],
  start: ['Send the dogs', '犬を出す', '放狗'], go: ['On with the summer', '夏のつづき', '接着过夏天'], how: ['How it works', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], ok: ['All right', 'わかった', '知道了'],
  together: ['Together', 'まわれ', '合'], apart: ['Apart', 'ひらけ', '开'], down: ['Down', 'ふせ', '趴下'], up: ['Up', '立て', '起来'], walk: ['Walk up', 'よれ', '走近'], both: ['Both up', '二匹とも', '都起来'],
  h1: ['Push the lever up: both dogs run round behind the sheep.', 'レバーを上へ。二匹が、羊のうしろへまわる。', '把杆往上推，两只狗绕到羊的后面。'], h1k: ['Hold ↑ until both dogs are behind the sheep.', '↑を押して、二匹を羊のうしろへ。', '按住 ↑，让两只狗绕到羊的后面。'],
  h2: ['Now tap “Walk up”. The dogs come closer, and the sheep walk.', '「よれ」をタップ。犬がよって、羊が歩きだす。', '点“走近”。狗走近，羊就走。'], good: ['Good. Wait until they are behind.', 'いいよ。うしろに着くまで、待って。', '好，等它们绕到后面。'], walking: ['There they go. Do not touch anything.', 'ほら、歩きだした。なにもさわらないで。', '走起来了，什么都别动。'], h3c: ['Through! Now the left dog up again.', 'くぐった！　左の犬を、また立たせて。', '过了！让左狗起来吧。'], h2k: ['Hold Space: they walk up, and the sheep walk.', 'スペースを押しているあいだ、犬がよる。羊が歩く。', '按住空格：狗走近，羊就走。'], h2p: ['Hold A: they walk up, and the sheep walk.', 'Aを押しているあいだ、犬がよる。羊が歩く。', '按住 A：狗走近，羊就走。'],
  h3: ['One dog down, and the flock turns.', '片方ふせると、群れが曲がる。', '一只趴下，羊就拐弯。'], h3b: ['The gate is on the left. Left dog down, the right one pushes.', '門は左。左の犬をふせて、右の犬で押す。', '门在左边。左狗趴下，让右狗去赶。'], h4: ['Too close. Give them room and they gather.', '近すぎ。はなれれば、また集まる。', '太近了。退一退，它们自己会聚。'], h5: ['Good. Into the pen, and do not hurry them.', 'よし。囲いまで、せかさずに。', '好，进圈吧，别催它们。'],
  time: ['Time', '時間', '时间'], whistles: ['Whistles', '笛', '哨声'], quiet: ['Longest calm', '静かだった時間', '最长的安静'], sec: ['{0} s', '{0}秒', '{0} 秒'], times: ['{0}', '{0}回', '{0} 声'], least: ['Fewest', '最少', '最少'], limit: ['Limit {0} s', '制限{0}秒', '限时 {0} 秒'],
  won: ['All in, in time!', '時間内に、ぜんぶ！', '全进了，没超时！'], late: ['Late, but nobody is lost.', 'おそいけど、みんないる。', '晚了些，一只没少。'], out: ['They have stopped to eat. So have you.', '羊は草を食べはじめた。きみも、ひとやすみ。', '羊吃起草来了。你也歇会儿。'],
  day: ['Weekday', 'ふだんの日', '平日'], race: ['Race day', '試合の日', '比赛日'], again: ['Again', 'もう一度', '再来'], map: ['The farm', '牧場へ', '回牧场'], next: ['Next: {0}', 'つぎ：{0}', '下一场：{0}'], farm: ['One summer', 'ひと夏', '一个夏天'], locked: ['Finish the one before in time.', '前の場所を、時間内に。', '先把前一场按时赶完。'],
  practice: ['Practise with the dogs', '犬と、れんしゅう', '跟狗练一练'], level: ['{0} of 14', '{0}／14', '{0}／14 级'], trust: ['The flock holds together better.', '群れが、まとまりやすくなる。', '羊更信得过狗，聚得更快。'], trust3: ['The grass shows where they will go.', '草が、羊の行き先を教える。', '草会告诉你羊要往哪儿走。'], trust7: ['The grass shows two seconds ahead.', '草が、二秒先まで教える。', '草能看出两秒以后。'], poor: ['Not enough tickets.', '券がたりない。', '奖票不够。'],
  dogs: ['Who comes along?', 'だれをつれていく？', '带谁去？'], leftDog: ['Left dog', '左の犬', '左狗'], rightDog: ['Right dog', '右の犬', '右狗'], judge: ['The judge would like:', '審判のおねがい：', '评判的小心愿：'], done: ['The judge is happy.', '審判、にっこり。', '评判满意了。'],
  weekly: ['This week\'s meadow', '今週の草地', '本周的草地'], weekSay: ['“Gran moved the gates. She does that every week. The same for everyone, she says.”', '「ばあちゃんが門を動かした。毎週だ。だれにでも同じ、だって」', '“奶奶又把门挪了，每个星期都挪，她说对谁都一样。”'],
  paused: ['Whistle in the pocket', '笛をポケットに', '哨子揣兜里'], resume: ['Go on', 'つづける', '接着赶'], restart: ['Start this field again', 'この場所を、はじめから', '这块场地重来'], track: ['The faint line is how they went last time.', 'うすい線は、前に羊が通ったあと。', '淡淡的线是上次羊走过的路。'], medalFew: ['Few whistles', '笛すくなめ', '少吹哨'], more: ['Go on', 'つぎへ', '接着'],
  rules: ['Through the gates in order, then into the pen. Every change makes the sheep look up. Fewer whistles, calmer sheep.', '門を順にくぐって、囲いへ。命令を変えるたび、羊は顔をあげる。笛がすくないほど、羊は落ちつく。', '按次序过门，再进圈。每改一次口令，羊就抬一次头；哨吹得越少，羊越安心。'],
  keysT: ['Left thumb: lever. Right thumb: dogs down or up, and walk up.', '左の親指でレバー。右の親指で、ふせ・立て・よれ。', '左手推杆，右手点狗趴下、起来和走近。'], keysK: ['↑ ↓ lever   J, L dogs down or up   K both up   Space walk up   hold R again   Esc pause', '↑↓ レバー　J・L ふせ／立て　K 二匹とも　スペース よれ　R長押し はじめから　Esc 休む', '↑ ↓ 推杆　J、L 趴下或起来　K 都起来　空格 走近　按住 R 重来　Esc 暂停'], keysP: ['Stick lever   LB, RB dogs   B both up   hold A walk up   hold Y again   X pause', 'スティック レバー　LB・RB 犬　B 二匹とも　A よれ　Y長押し はじめから　X 休む', '摇杆推杆　LB、RB 趴下或起来　B 都起来　按住 A 走近　按住 Y 重来　X 暂停'],
  hold: ['Hold', '長押し', '按住'], hush: ['Applause! Nobody hears a whistle now.', '拍手！　いまは笛が聞こえない。', '鼓掌呢！这会儿听不见哨子。'], clap: ['Applause! The sheep look up.', '拍手！　羊が顔をあげる。', '有人鼓掌，羊都抬头了。'], windy: ['The wind: one dog hears sooner than the other.', '風。片方の犬は、早く聞こえる。', '有风，一只狗听见得早，一只晚。'],
} satisfies Record<string, Line>;

export const FIELDS: { name: Line; say: Line; wish: Line }[] = [
  { name: ['Our back yard', 'うちの裏庭', '自家后院'], say: ['“Right, push up and they go left. No! Up is behind. Up is behind. Sorry, sheep. And mind the sheets, they hate the sheets.”', '「上に押すと左へ。ちがう！　うしろだ、上はうしろ。ごめん、羊。あと、シーツに気をつけて。羊がこわがるから」', '“往上推，它们就往左。不对！是往后，往上是往后。对不起啊，羊。还有，当心晾着的床单，它们怕那个。”'], wish: ['Walk up no more than three times.', '「よれ」は、三回まで。', '“走近”最多三次。'] },
  { name: ['The first gate', 'はじめての門', '第一道门'], say: ['“The gate is not in the middle. Grandad was not either, says Gran. One dog lies down, the other one pushes.”', '「門がまん中にないんだ。じいちゃんもそうだった、ってばあちゃんが言う。片方がふせて、もう片方が押す」', '“门不在正中间。奶奶说爷爷这人也从来不在正中间。一只趴下，另一只去赶。”'], wish: ['Never let the right dog lie down.', '右の犬は、ふせさせない。', '右狗一次也不趴下。'] },
  { name: ['The slope', 'さか', '斜坡'], say: ['“Everything rolls to the left here. Sheep, balls, me.”', '「ここは、なんでも左へころがる。羊も、ボールも、ぼくも」', '“这儿什么都往左边溜，羊、球，还有我。”'], wish: ['Twelve whistles, no more.', '笛は、十二回まで。', '哨子不超过十二声。'] },
  { name: ['Two gates', 'ふたつの門', '两道门'], say: ['“Left, then right. Stop them first, then turn. I know that now. I did not know it this morning.”', '「左、それから右。止めてから、曲がる。いまは知ってる。けさは知らなかった」', '“先左后右，先停下再拐弯。我现在懂了，今天早上还不懂。”'], wish: ['Take the two gates the other way round.', '門を、逆の順でくぐる。', '两道门倒着次序过。'] },
  { name: ['The river meadow', 'かわら', '河滩'], say: ['“That one with the black face is Seven. She has opinions.”', '「顔の黒いのが七番。意見のある羊なんだ」', '“黑脸那只叫七号，她很有主见。”'], wish: ['No dog in the puddle.', '犬を、水たまりに入れない。', '狗不进水洼。'] },
  { name: ['Stone walls', '石垣の原', '石墙地'], say: ['“Three black faces today. If they lag, wait. Gran does this with one eyebrow. I counted my whistles yesterday. Sixty-one.”', '「きょうは黒い顔が三つ。おくれたら、待つ。ばあちゃんは眉毛ひとつでやるんだ。ぼくはきのう笛を数えたら、六十一回」', '“今天有三只黑脸，掉队了就等等。我奶奶挑一下眉毛就行。我昨天数了数，吹了六十一声。”'], wish: ['The last one in must not be a black face.', '最後に入るのが、黒い顔でないこと。', '最后进圈的不是黑脸。'] },
  { name: ['The big field', 'ひろい原', '大场'], say: ['“It is a long way out. The dogs look like two beans. They still hear you, both of them, always both.”', '「遠いよ。犬が豆つぶみたい。それでも聞こえてる。二匹とも。いつだって二匹とも」', '“真远啊，狗小得像两粒豆子。可它们还是听得见，两只都听得见，每回都是两只。”'], wish: ['Keep them walking, never a stop.', 'とちゅうで、いちども止めない。', '羊一路不停步。'] },
  { name: ['The windy gap', '風のとおり道', '风口'], say: ['“The wind takes the whistle along. The dog on the right gets it first today.”', '「風が笛をはこんでく。きょうは、右の犬に先にとどく」', '“风把哨声捎走了，今天是右边的狗先听见。”'], wish: ['Nobody more than five steps from the flock.', 'だれも、群れから五歩はなれない。', '没有一只羊离群五步以上。'] },
  { name: ['The county trial', '郡の大会', '郡赛'], say: ['“There were two whistles. I lost one. A sheep has it. I think that one, she looks smug. Oh, and people clap here.”', '「笛は二つあったの。一つなくした。たぶんあの羊、得意そうな顔してる。あ、ここは拍手があるから」', '“哨子本来有两把，我丢了一把，叫羊叼走了。大概是那只，你看它得意的。对了，这儿有人鼓掌。”'], wish: ['No more than 24 whistles.', '笛は、二十四回まで。', '吹哨不超过 24 声。'] },
  { name: ['The final', '決勝', '总决赛'], say: ['“Twelve sheep, three gates. After the second one it all runs down to the left. Gran is watching. She has both eyebrows up.”', '「羊が十二、門が三つ。二つめのあとは、左へくだってる。ばあちゃんが見てる。眉毛が、両方あがってる」', '“十二只羊，三道门，过了第二道就往左下溜。奶奶在看着呢，两条眉毛都挑起来了。”'], wish: ['A black face goes in last.', '最後に入るのは、黒い顔。', '最后进圈的是一只黑脸。'] },
];
export const DOG: { name: Line; what: Line }[] = [
  { name: ['Inky', 'すみ', '墨墨'], what: ['Does what it is told. No more, no less.', '言われたとおり。多くも少なくもない。', '照吩咐做，不多不少。'] }, { name: ['Rice', 'ごはん', '米饭'], what: ['A third faster. Good far away, wild up close.', '三割はやい。遠くはとくい、近くはあらい。', '跑得快三成，远处好用，近处毛躁。'] },
  { name: ['Button', 'ボタン', '扣子'], what: ['Goes one step closer. Black faces listen.', '一歩よけいによる。黒い顔も、うごく。', '能再走近一步，黑脸也听它的。'] }, { name: ['The Old Postman', '老配達', '老邮差'], what: ['Slow. But even lying down, sheep mind him.', 'おそい。でも、ふせていても羊は気にする。', '慢，可它趴着羊也怕。'] },
];
/** The announcer, while it runs. */
export const CALLS: Line[] = [
  ['“{0} sheep, two dogs, one person. The sheep are favourites.”', '「羊{0}、犬二、人ひとり。本命は羊です」', '“{0} 只羊，两只狗，一个人。大家都看好羊。”'], ['“And number seven has stopped to think.”', '「おっと七番、考えこみました」', '“七号羊停下来想事情了。”'], ['“Listen to that. Nothing at all. Lovely whistling.”', '「お聞きください。無音です。みごとな笛です」', '“请听，一点声音也没有。吹得真好。”'],
  ['“Through the gate, as if it had been their idea.”', '「門をくぐりました。自分で決めた、という顔です」', '“过门了，看它们那样子，像是自己想过来的。”'], ['“A flock is one animal with many legs. Not just now, though.”', '「群れは、足のたくさんある一匹の動物です。いまは、ちがいますが」', '“一群羊就是一只长了好多脚的动物。这会儿不算。”'], ['“The dogs are lying down. One envies them.”', '「犬、ふせました。うらやましいですね」', '“狗趴下了，真叫人羡慕。”'],
];
/** What the black faces say. */
export const NO: Line[] = [['“No.”', '「やだ」', '“不。”'], ['“I was going there anyway.”', '「もともと行くつもりだった」', '“我本来就要去那边。”'], ['“The other dog asked nicely.”', '「あっちの犬は、れいぎ正しかった」', '“另一只狗比较有礼貌。”'], ['“In a minute.”', '「あとで」', '“等会儿。”'], ['“The grass is better here.”', '「草は、こっちがうまい」', '“这边的草好吃。”']];
export const AFTER: [good: Line[], late: Line[]] = [
  [['“They looked at me. Both dogs. As if I had done something.”', '「二匹とも、ぼくを見たよ。なにかしたみたいな顔で」', '“两只狗都看着我，好像我干了什么似的。”'], ['“Gran says: not bad. That is the best word she has.”', '「ばあちゃんが『わるくない』って。いちばんのほめ言葉だよ」', '“奶奶说‘还行’，这是她最好的话了。”'], ['“I held my breath the whole way. Is that why it was so quiet?”', '「ずっと息を止めてた。だから静かだったのかな」', '“我一路都憋着气，难怪这么安静。”'], ['“Seven went in as if she owned the pen.”', '「七番、じぶんの家みたいに入っていったね」', '“七号进圈的样子，像是回自己家。”']],
  [['“Nobody was in a hurry. Least of all them.”', '「だれも急いでなかった。羊は、とくに」', '“谁也没着急，尤其是羊。”'], ['“Next time we stop first and turn then. I say “we”.”', '「つぎは、止めてから曲がろう。『いっしょに』ね」', '“下回咱们先停再拐。我说的是咱们啊。”'], ['“Leave them alone when they scatter. They like each other more than they like us.”', '「ちったら、ほっとく。ぼくらより、羊どうしのほうが好きなんだ」', '“散了就别追。比起咱们，它们更喜欢彼此。”']],
];
export const END: [who: string, text: Line][] = [
  ['gran', ['“Good dogs. Both of you, for once the same.”', '「いい子だ。二匹とも、はじめておなじくらい」', '“好狗。两只都是，难得一样好。”']],
  ['ge', ['“Gran, about the second whistle. I have to tell you something.”', '「ばあちゃん、二つめの笛のことだけど。言わなきゃいけないことがあって」', '“奶奶，第二把哨子的事，我得跟您说。”']],
  ['gran', ['“There never was a second one. When I was sixteen I lost mine, and then I said there had been two.”', '「二つめなんて、なかったんだよ。わたしも十六のときになくしてね。それで、二つあったって言ったのさ」', '“从来就没有第二把。我十六岁那年也丢过一把，就跟人说本来有两把。”']],
  ['seven', ['“…”', '「……」', '“……”']],
  ['ge', ['“Seven! What have you got in your mouth?”', '「七番！　口に、なにくわえてるの？」', '“七号！你嘴里叼的是什么？”']],
  ['gran', ['“Well. Now there are two. The blue ribbon is yours, the old whistle, too.”', '「おや。これで、二つになった。青いリボンも、古い笛も、おまえのだよ」', '“这下真有两把了。蓝带归你，这把旧哨子也归你。”']],
];
