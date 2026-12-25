// All texts: English, Japanese, Chinese, each written by itself.
export type Say = [string, string, string];
export const say = (s: Say, l: number, ...v: (string | number)[]): string => s[l].replace(/\{(\d)\}/g, (_m, i: string) => String(v[Number(i)]));

export const GARMENT: Say[] = [['The Coat', '外套', '外套'], ['The Apron Dress', 'エプロンドレス', '围裙裙'], ['The Rain Cape', '雨のケープ', '雨披'], ['The Shawl Coat', 'はおり', '披肩'], ['The Gown', '舞台衣装', '礼服'], ['The Work Coat', '作業着', '工装']];

/** Name, what they say when they come in, what the photograph shows when everything fits. */
export const OWNERS: [Say, Say, Say][][] = [
  [
    [['Adon', 'アトン', '阿敦'], ['A ship is warm. Winter waits for me on the quay.', '船に冬はない。冬は岸壁で待ってるんだ。', '船上没有冬天，冬天在码头上等我。'], ['On deck, coat open. The bag in his hand has a new patch.', '甲板で前をあけて。手には、つぎのあたった帆袋。', '他站在甲板上，外套敞着，手里是补好的帆袋。']],
    [['Sten', 'イシオ', '石生'], ['Night school ends at ten. The dogs start at nine.', '夜学は十時まで。犬は九時からほえる。', '夜校十点放学，狗九点就开始叫。'], ['Dark coat, dark road. Only his lamp is in the picture.', '黒い道に黒い外套。写っているのは灯りだけ。', '路黑，外套也黑，照片里最亮的是他的灯。']],
    [['Sten', 'イシオ', '石生'], ['Father would have worn it himself today.', '今日は、父さんが着たかっただろうな。', '今天这一身，本该父亲自己穿。'], ['He stands very straight. He kept the spare cloth in his pocket.', '背すじをのばして立っている。あまり布はポケットの中。', '他站得很直，剩的布叠好，放在口袋里。']],
    [['Nae', 'ナエ', '苗'], ['More snow than last year. More letters, too.', '雪は去年より多い。手紙も去年より多い。', '雪比去年高，信也比去年多。'], ['Snow to the knee, letters to the chin, and she is laughing.', '雪はひざまで、手紙はあごまで。それで笑ってる。', '雪到膝盖，信到下巴，她在笑。']],
    [['Nae', 'ナエ', '苗'], ['The island has one school, one bell and nine geese.', '島には学校がひとつ、鐘がひとつ、ガチョウが九羽。', '岛上有一所学校、一口钟、九只大鹅。'], ['She is running. The goose is just outside the picture.', '走っている。ガチョウは、写真のすぐ外。', '她在跑，大鹅就在照片外面。']],
    [['Kazune', 'カズネ', '和音'], ['I play better when it smells of rain.', '雨のにおいがすると、うまく弾けるの。', '闻到雨味，我琴拉得好些。'], ['Her bow arm is free, and Mother is counting along.', '弓を持つ手がよく動く。母さんが拍子をとっている。', '拉弓的手很自在，妈妈在旁边打拍子。']],
    [['Kazune', 'カズネ', '和音'], ['Clocks eat sleeves. This one has had two.', '時計は、そでを食べるの。もう二枚やられた。', '钟会吃袖子，这一座已经吃了两只。'], ['Bare elbows, a hundred little wheels, all of them turning.', 'ひじまで出して、百の歯車。ぜんぶ回っている。', '露着胳膊肘，一百个小轮子全在转。']],
    [['Young Adon', '小アトン', '小敦'], ['What was his ship called? Mine has no name yet.', 'ひいじいちゃんの船の名は？ ぼくの船、まだ名前がない。', '太爷爷的船叫什么？我的船还没有名字。'], ['The same quay, eighty years on. He named the ship Adon.', '八十年後の、同じ岸壁。船の名は「アトン」にした。', '还是那个码头，过了八十年。船名叫“阿敦号”。']],
  ],
  [
    [['Afra', 'アフラ', '阿芙'], ['The baker says I turn into a loaf by evening.', '親方が言うの、夕方にはわたしもパンになるって。', '师傅说我一天能把自己做成一只面包。'], ['Flour everywhere, and nobody can see it on the dress.', '粉だらけ。でも服を見ても分からない。', '到处是面粉，裙子上却看不出来。']],
    [['Afra', 'アフラ', '阿芙'], ['My own oven! It smokes. We are getting used to each other.', '自分の窯！ けむい。おたがい慣れている最中。', '自己的炉子！直冒烟，我们正在互相习惯。'], ['Soot on her nose, none on the dress, a queue at the door.', '鼻にすす。服は平気。店の前に行列。', '鼻子上有炭灰，裙子没事，门口排着队。']],
    [['Lis', 'リース', '丽丝'], ['Down in the ice house it is January all year.', '氷室の中は、一年じゅう一月。', '冰窖里一年到头都是一月。'], ['Her breath is a cloud. Her hands are warm.', '息は白い雲。手はあたたかい。', '哈出来的气是一朵云，手是暖的。']],
    [['Lis', 'リース', '丽丝'], ['In the south they ask me what ice tastes like.', '南の人に聞かれるの。氷ってどんな味、って。', '南边的人问我，冰是什么味道。'], ['Bare feet, a lemon in each hand. She has stopped counting coats.', 'はだしで、両手にレモン。上着の数はもう忘れた。', '光着脚，一手一只柠檬，早忘了有几件外套。']],
    [['Coco', 'ココ', '可可'], ['Forty sheep. I know them all. They do not know me.', '羊が四十頭。みんな覚えた。むこうは覚えてくれない。', '四十只羊我全认得，它们不认得我。'], ['Wind from the left, sheep from the right, Coco in the middle.', '左から風、右から羊、まんなかにココ。', '左边是风，右边是羊，可可在中间。']],
    [['Coco', 'ココ', '可可'], ['The best berries sit where the thorns are.', 'いちばんいい実は、とげの奥にあるんだ。', '最好的果子都长在刺里头。'], ['Not a scratch on her arms. The basket is another story.', '腕にはきず一つない。かごは、ぼろぼろ。', '胳膊上一道都没划到，篮子就难说了。']],
    [['Nemu', 'ネム', '阿眠'], ['I made forty bowls. One of them is round.', 'おわんを四十こ作った。まるいのは一つ。', '我做了四十只碗，有一只是圆的。'], ['Clay up to the elbow. That is exactly where the sleeve ends.', '土はひじまで。そでも、ちょうどそこまで。', '泥到胳膊肘，袖子刚好到那儿。']],
    [['Little Afra', '小さなアフラ', '小芙'], ['Same name over the shop. I only painted the letters again.', '店の名は昔のまま。字だけ書き直しました。', '店名还是原来的，招牌是我重写的。'], ['The first loaf of the day, held up high like a prize.', '今日の一本目を、賞品みたいに高くかかげて。', '她把当天第一只面包举得高高的，像领奖。']],
  ],
  [
    [['Old Heron', 'ツルじい', '老鹤'], ['Somebody must watch the light, and something must stop the wind.', '灯は人が見る。風は、何かが止めにゃならん。', '灯要人看，人也要件东西挡风。'], ['He is not looking at the camera. A ship is coming in.', 'カメラは見ていない。船が入ってくるから。', '他没看镜头，有船进港了。']],
    [['Shio', 'シオ', '阿汐'], ['He says the first winter up there is the loudest.', '上の冬は、一年目がいちばんうるさいって。', '师傅说，塔上的第一个冬天最吵。'], ['Two hundred steps, a red nose, and the lamp is lit.', '二百段のぼって、鼻はまっ赤。灯はついた。', '爬了二百级，鼻子通红，灯亮了。']],
    [['Long Per', 'のっぽのペル', '高个子佩尔'], ['Things stop at my knees. Please, not this one.', 'なんでもひざで終わるんだ。これだけは、たのむ。', '什么衣服到我膝盖就没了，这件别这样。'], ['For once a garment is longer than his story about the fish.', '服のほうが、釣りの自慢話より長いなんて初めて。', '头一回，衣服比他讲的那条鱼还长。']],
    [['Shio', 'シオ', '阿汐'], ['Birds do not mind the dark. They mind white.', '鳥がこわいのは暗さじゃない。白なの。', '鸟不怕黑的，怕白的。'], ['There are eleven owls in this picture. Shio found them all.', 'この写真にフクロウが十一羽。シオはぜんぶ見つけた。', '这张照片里有十一只猫头鹰，阿汐全找到了。']],
    [['Michiru', 'ミチル', '小满'], ['Mother walks. I ride. The hill is on my side.', '母さんは歩く。わたしは自転車。坂はわたしの味方。', '妈妈走路，我骑车，下坡向着我。'], ['Both feet off the pedals. The cape is flying, the wheel is safe.', '両足をはなして坂道。ケープは飛んで、車輪は無事。', '两只脚都离了踏板，雨披飞着，没卷进轮子。']],
    [['Michiru', 'ミチル', '小满'], ['Mushrooms are easy. Finding the way back is hard.', 'きのこは見つかる。帰り道が見つからない。', '蘑菇好找，回家的路不好找。'], ['A full basket and leaves in her hair. She was home by dark.', 'かごはいっぱい、髪には落ち葉。暗くなる前に帰れた。', '一篮子蘑菇，一头叶子，天黑以前到家了。']],
    [['Una', 'イチ', '阿一'], ['There are two of us. I am the one who was first.', 'わたしたち、二人いるの。先に生まれたほうです。', '我们是双胞胎，先出来的是我。'], ['One of them is in the picture. The other one held the camera.', '写っているのは一人。もう一人がカメラ係。', '照片里是一个，另一个在按快门。']],
    [['Dua', 'フタ', '阿二'], ['She wore it? Then change it until she cannot tell.', 'お姉ちゃんが着たの？ じゃ、分からないくらい変えて。', '姐姐穿过了？那我要改得她认不出来。'], ['Midnight, ten kilometres. Her sister knew it at once.', '真夜中に十キロ。お姉ちゃんは、ひと目で気づいた。', '半夜跑了十公里，姐姐一眼就认出来了。']],
  ],
  [
    [['Isui', 'イスイ', '依水'], ['Only for one day. But there will be a photograph.', 'たった一日だけ。でも写真をとるの。', '只披一天，可是要拍照。'], ['It rained the whole day. She says it was perfect.', '一日じゅう雨だった。最高だった、と言っている。', '下了一整天雨，她说再好不过了。']],
    [['Isui', 'イスイ', '依水'], ['She weighs as much as a cat and rules like a king.', '猫くらい軽いのに、王さまみたいにいばるの。', '她跟一只猫一样重，跟国王一样大。'], ['Two faces look out of one shawl. One is asleep.', '一枚のはおりから、顔が二つ。一つは寝ている。', '一件披肩里露出两张脸，一张睡着了。']],
    [['Asagao', 'アサガオ', '朝颜'], ['The band plays until the last bus. I dance until the first one.', '楽団は終バスまで。わたしは始発まで。', '乐队演到末班车，我跳到头班车。'], ['Everything is blurred except her shoes.', 'ぜんぶぶれている。くつだけ、はっきり。', '整张都是糊的，只有鞋子清楚。']],
    [['Asagao', 'アサガオ', '朝颜'], ['Mother says it rained on her day, too.', '母さんの日も、雨だったんですって。', '妈妈说，她那天也下雨。'], ['The same gate, the same rain, the same shawl.', '同じ門、同じ雨、同じはおり。', '同一扇门，同一场雨，同一件披肩。']],
    [['Asagao', 'アサガオ', '朝颜'], ['He sleeps only in this. We tried eleven blankets.', 'これじゃないと寝ないの。毛布は十一枚ためした。', '他只肯在这里头睡，毯子试过十一条了。'], ['Quiet at last. She does not dare to move.', 'やっと静か。こわくて動けない。', '总算安静了，她一动也不敢动。']],
    [['Kimura', 'キムラ', '木村'], ['I slept in it as a baby. Now it only has to reach my knees.', '赤ん坊のころ、これで寝てた。今はひざまであればいい。', '小时候我在里头睡觉，现在到膝盖就行。'], ['A tent, a lake, and tea that tastes of smoke.', 'テントと湖と、けむりの味のお茶。', '帐篷，湖水，茶里有烟味。']],
    [['Kimura', 'キムラ', '木村'], ['In a cinema the man at the back must not be seen.', '映画館では、いちばん後ろの男は見えちゃいけない。', '电影院里，最后面那个人不能让人看见。'], ['You can hardly find him. The film was wonderful.', 'どこにいるか分からない。映画はすばらしかった。', '几乎找不到他。那场电影好极了。']],
    [['Isui', 'イスイ', '依水'], ['So you came back to me. You look better than I do.', '帰ってきたのね。わたしより元気そう。', '又回到我这儿了。它比我还精神。'], ['A hundred candles. She asked for a hundred and one.', 'ろうそく百本。百一本たのんだのに、と言っている。', '一百根蜡烛，她要的是一百零一根。']],
  ],
  [
    [['Magi', 'マギク', '玛菊'], ['The last row must see me come in.', 'いちばん後ろの席からも、わたしが見えなくちゃ。', '最后一排也得看见我走进来。'], ['She has not sung a note yet, and they are standing.', 'まだ一声も歌っていないのに、みんな立っている。', '她还没开口，台下已经站起来了。']],
    [['Toby', 'トビー', '托比'], ['I am the piano. People look at me by mistake.', 'ぼくはピアノです。見られるのは、たいていまちがい。', '我是弹琴的，看我的人多半是看错了。'], ['Ten fingers, one candle, no wrong note until the end.', '指十本、ろうそく一本。最後までまちがいなし。', '十根手指，一根蜡烛，一个音也没错。']],
    [['Magi', 'マギク', '玛菊'], ['Ten years. I still know where the third board creaks.', '十年ぶり。三枚目の床板が鳴くのは、覚えてる。', '十年了，我还记得第三块地板会响。'], ['The old song. The front row is singing it with her.', '昔の歌。最前列もいっしょに歌っている。', '还是那首老歌，第一排跟着她唱。']],
    [['San', 'サン', '阿灿'], ['The theatre has no heating. It has applause.', '劇場に暖房はない。拍手はある。', '剧场没有暖气，掌声有。'], ['He played the king. The king did not shiver.', '王さまの役。王さまは、ふるえなかった。', '他演国王，国王一点没发抖。']],
    [['San', 'サン', '阿灿'], ['A prize. I practised looking surprised.', '賞をもらうんだ。おどろく顔、練習した。', '要去领奖，我练过怎么装惊讶。'], ['He forgot the speech and thanked the coat.', 'あいさつを忘れて、服にお礼を言った。', '他把词忘了，谢了谢身上的衣服。']],
    [['Remy', 'レミ', '雷米'], ['Look at my sleeves. No, please, do not look at my sleeves.', 'そでをよくごらん。いや、そでは見ないで。', '请看我的袖子。不，请别看我的袖子。'], ['Eleven doves came out. He had put in ten.', 'ハトが十一羽出た。入れたのは十羽なのに。', '飞出来十一只鸽子，他只放了十只。']],
    [['Mina', 'ミナ', '米娜'], ['Father hides things in sleeves. I need none.', '父さんはそでに物をかくす。わたしに、そではいらない。', '爸爸往袖子里藏东西，我不要袖子。'], ['Twenty metres up, one foot in front of the other.', '高さ二十メートル。片足ずつ、前へ。', '二十米高，一只脚放在另一只前面。']],
    [['Little Magi', '小マギク', '小玛'], ['My name is on the poster. Theirs are in the dress.', 'ポスターはわたしの名前。衣装の中には、みんなの名前。', '海报上写的是我，衣服上写的是她们。'], ['The third board creaked. She waved to it.', '三枚目の板が鳴いた。彼女は手をふった。', '第三块地板响了，她朝它挥了挥手。']],
  ],
  [
    [['Dashan', 'ダイサン', '郑大山'], ['A bridge does not know people. It knows ropes.', '橋は人を覚えん。綱を覚える。', '桥不认人，认绳子。'], ['The first pillar stands. His lunch is on top of it.', '最初の柱が立った。上に弁当がのっている。', '第一根桥墩立起来了，上头放着他的饭盒。']],
    [['Camellia', 'ツバキ', '山茶'], ['Father builds it. I draw what he will build next.', '父さんが造る。その次を、わたしが描く。', '爸爸造桥，我画他下一步造什么。'], ['Ink on her fingers, none on the plan.', '指にはインク。図面には一滴もなし。', '手指上全是墨，图纸上一滴没有。']],
    [['Camellia', 'ツバキ', '山茶'], ['The river is lower than my drawing. One of us is wrong.', '川が図面より低い。どちらかがまちがってる。', '河水比我画的低，我们俩有一个错了。'], ['Up to the knees in water. It was the river that was wrong.', 'ひざまで水の中。まちがっていたのは川のほう。', '水到膝盖。量下来，错的是河。']],
    [['Kitagawa', 'キタガワ', '北川'], ['Her gloves are too big for me. The coat is just right.', '師匠の手ぶくろは大きすぎる。服はぴったりだ。', '师傅的手套太大，衣服刚好。'], ['Ice on the rails, tea in the tin, nobody fell.', '手すりに氷、水とうにお茶。だれも落ちなかった。', '栏杆结了冰，壶里有热茶，谁也没摔。']],
    [['Kitagawa', 'キタガワ', '北川'], ['From the crane the whole town is a tray of buttons.', 'クレーンから見ると、町はボタンのお盆だ。', '从吊车上看，全城像一盘扣子。'], ['The last beam hangs in the air. He is humming.', '最後の鉄骨が空にある。鼻歌が聞こえそう。', '最后一根梁吊在半空，他哼着歌。']],
    [['Ogawa', 'オガワ', '小川'], ['Tar goes everywhere. I go where the tar goes.', 'タールはどこにでも付く。おれも、どこにでも行く。', '沥青沾得到处都是，我就到处去沾。'], ['Black road, black coat, and a white grin.', '黒い道、黒い服、白い歯。', '路是黑的，衣服是黑的，牙是白的。']],
    [['Ogawa', 'オガワ', '小川'], ['Up there the wind asks what you had for breakfast.', '上の風は、朝めしに何を食ったかまで聞いてくる。', '高处的风连你早饭吃了什么都要问。'], ['Above the fog. Only he and the birds have seen it.', '霧の上。見たのは、おれと鳥だけ。', '站在雾上面，这景色只有他和鸟见过。']],
    [['Haru', 'ハル', '阿春'], ['Grandmother says she drew this bridge. She says it very quietly.', 'おばあちゃんが、この橋を描いたんだって。小声で言うの。', '外婆说，这座桥是她画的，她说得很小声。'], ['Haru says it loudly, to everyone who crosses.', '橋を渡る人みんなに、ハルが大声で教えている。', '每个过桥的人，阿春都大声告诉一遍。']],
  ],
];

/** When something does not fit, the photograph is taken all the same. By measure: too little, too much. */
export const OFF: [Say, Say][] = [
  [['Too short. It became the famous jacket year.', '短すぎた。今では「短い年」と呼ばれている。', '太短了，家里人管那年叫“短褂年”。'], ['Too long. Every step was a small speech.', '長すぎた。一歩ごとに、すそが何か言う。', '太长了，走一步，下摆就要说一句。']],
  [['Short sleeves. The hands got a suntan.', 'そでが短い。手だけ日に焼けた。', '袖子短了，手腕晒黑了一圈。'], ['Long sleeves, rolled up twice, and still laughing.', 'そでが長い。二回まくって、笑っている。', '袖子长了，卷了两道，还是笑着。']],
  [['Too pale. Every spot has its own story now.', 'うすい色。しみの一つ一つに話がある。', '颜色浅了，每一块污渍都有来历。'], ['Too dark. The face shines all the brighter.', '色がこい。そのぶん、顔が明るい。', '颜色深了，脸倒显得更亮。']],
  [['Too thin. Two jumpers underneath, both visible.', 'うすい。下にセーター二枚、どちらも見えている。', '太薄了，里头两件毛衣都露着。'], ['Too warm. The hat came off, then the scarf.', '暑い。まず帽子、つぎにマフラーをぬいだ。', '太热了，先摘帽子，再摘围巾。']],
  [['No cloth left over. A handkerchief did the job.', '布が残らなかった。ハンカチで間に合わせた。', '没有剩布，拿手帕凑合了。'], ['No cloth left over. A handkerchief did the job.', '布が残らなかった。ハンカチで間に合わせた。', '没有剩布，拿手帕凑合了。']],
];
/** Said on the third evening by the family, about the year where it went wrong. */
export const REGRET: Say = ['The family says it was {0}, {1}. That was the cut too many.', '家族が言うには、{0}年の{1}の時。あの一手が多かったって。', '家里人说，是{0}年{1}那会儿，多动了一手。'];

/** The letter of the first owner to the last, one for each garment. */
export const LETTER: Say[] = [
  ['To whoever has it now. There is a boat stitched under the lining. It is not a good boat, I am a sailor, not a tailor. But it floats. Adon', '今これを着ている人へ。裏地の下に船をぬっておいた。へたな船だ。おれは船乗りで、仕立屋じゃない。でも、ちゃんと浮く。アトン', '给现在穿着它的人：里子底下缝了一只船。缝得不好，我是跑船的，不是裁缝。可它不沉。阿敦'],
  ['Shake it out before you wash it. There is flour in the seams from 1926, and it may still rise. Afra', '洗う前に、よくふってね。ぬい目に1926年の粉が入っています。まだふくらむかも。アフラ', '洗以前先抖一抖。缝里有1926年的面粉，说不定还会发。阿芙'],
  ['If the wind gets through, turn your back to it. If it still gets through, sing. That is all I know after forty years. Heron', '風が通るなら、背を向けなさい。それでも通るなら、歌いなさい。四十年で分かったのは、それだけだ。ツル', '风钻进来，就背过身去。还钻进来，就唱歌。看了四十年灯，我就懂这么多。老鹤'],
  ['I wrote this at twenty and I am reading it at a hundred. Dear old me: it rained, and we danced anyway. Isui', '二十歳で書いて、百歳で読んでいます。わたしへ。雨だったけど、ちゃんと踊りましたよ。イスイ', '二十岁写的，一百岁读。亲爱的我：那天下雨，我们还是跳了舞。依水'],
  ['The third board creaks. Do not have it mended. It is how the house says hello. Magi', '三枚目の床板は鳴きます。直さないで。劇場のあいさつなんです。マギク', '第三块地板会响，别叫人修。那是剧场在打招呼。玛菊'],
  ['I put my lunch tin into the first pillar. If the bridge ever hums at noon, that is why. Dashan', '最初の柱に、弁当箱を入れてある。昼に橋が鳴ったら、そのせいだ。ダイサン', '第一根桥墩里有我的饭盒。哪天中午桥嗡嗡响，就是它。郑大山'],
];

export const CRAFT: Say[] = [['Shorten', 'すそを裁つ', '裁短'], ['Shorten twice', '大きく裁つ', '裁短两段'], ['Trim sleeves', 'そでを裁つ', '剪短袖子'], ['Longer cuffs', 'そでをつぐ', '接长袖口'], ['Add a hem', 'すそをつぐ', '接下摆'], ['Dye darker', '染める', '染深一层'], ['Add lining', '裏をつける', '拼里子'], ['Take lining out', '裏をはずす', '拆里子']];
export const MEASURE: Say[] = [['Length', '長さ', '长短'], ['Sleeves', 'そで', '袖子'], ['Colour', '色', '颜色'], ['Warmth', '暖かさ', '厚薄'], ['Cloth left', '残り布', '剩布']];
export const END: Say[] = [['It cannot get any shorter.', 'これ以上は短くできない。', '不能再短了。'], ['It cannot get any longer.', 'これ以上は長くできない。', '不能再长了。'], ['The sleeves are as short as sleeves can be.', 'そでは、これより短くならない。', '袖子不能再短了。'], ['The sleeves already reach the fingers.', 'そでは、もう指まである。', '袖子已经到手指了。'], ['', '', ''], ['It is black already.', 'もう真っ黒です。', '已经黑透了。'], ['There is no lining left inside.', 'もう裏地がない。', '里头已经没有里子了。'], ['It could stand up by itself.', 'これ以上厚いと、服が立ってしまう。', '再厚，它自己就能站着了。']];

export const W: Record<string, Say> = {
  title: ['The Coat\nThat Stayed', '八十年の\n外套', '一件外套\n八十年'],
  intro: ['One coat, eight owners, eighty years', '一着を、八人で、八十年', '一件衣服，八个主人'],
  start: ['Open the workshop', '仕事場をあける', '开门做活'],
  first: ['He is too warm. There is a lining inside.', '暑いみたい。裏地がついているよ。', '他嫌热，里面有一层里子。'],
  drag: ['Pull the hem or a cuff, or use the tools below.', 'すそやそでを引っぱるか、下の道具で。', '拉下摆、拉袖口，或者用下面的工具。'],
  give: ['Snip the thread', '糸を切る', '剪断线头'], good: ['Everything fits. Snip the thread!', 'ぴったり。糸を切ろう！', '都合身了，剪断线头吧！'],
  hands: ['Three pieces of work for each owner, no more.', '一人につき、手を入れるのは三回まで。', '每个人最多动三次手。'],
  short: ['That needs {0} pieces of cloth. There are {1}.', '布が{0}枚いる。今は{1}枚。', '要{0}块布，现在有{1}块。'],
  undo: ['Undo', 'もどす', '拆掉重来'], cloth: ['Cloth', '布', '布'], after: ['After that', 'そのあと', '往后'],
  year: ['{0}, {1}', '{0}年 {1}', '{0}年 {1}'], next: ['Turn the page', 'ページをめくる', '翻到下一页'],
  book: ['The album', 'アルバム', '相册'], back: ['Back to this year', 'この年にもどる', '回到这一年'], close: ['Close', 'とじる', '合上'],
  fits: ['{0} of 8 fit', '八人のうち{0}人にぴったり', '八个人里{0}个合身'], all: ['It fitted all eight.', '八人とも、ぴったり。', '八个人都合身。'],
  end: ['It still has room for one more.', 'まだ、もうひとり着られそう。', '它还能再传一个人。'], letter: ['Letter', '手紙', '一封信'], keep: ['Save', '画像に', '存成图'],
  shelf: ['The rail', '衣装かけ', '衣架'], shop: ['Haberdashery', '手芸店', '针线铺'], locked: ['First finish: {0}', '先に仕上げよう：{0}', '先做完：{0}'], onward: ['Next garment', 'つぎの一着', '下一件衣服'], again: ['Try a year again', 'どこかの年へもどる', '翻回去再改'],
  menu: ['A cup of tea', 'ひと休み', '喝口茶'], on: ['Back to work', '仕事にもどる', '接着做'], safe: ['Everything is kept, stitch by stitch.', '一針ごとに、のこしてあります。', '每一针都记着，随时能走。'], fresh: ['Begin this garment anew', 'この一着をはじめから', '这件从头做'],
  paper: ['Pattern', '型紙', '纸样'], paperText: ['Try the work for the next owner, too. It does not count.', 'つぎの人の分もためせます。本番には残りません。', '把下一位也先试着改一遍，不算数。'], trying: ['On paper: {0}', '型紙の上：{0}', '纸上试：{0}'], fold: ['Fold it up', 'たたむ', '收起纸样'],
  folder: ['Family folder', '家系の紙ばさみ', '家谱夹'], folderText: ['Shows four owners ahead instead of two.', '二人先までのところ、四人先まで見えます。', '后面四位都看得见，不只两位。'],
  motifs: ['Embroidery', 'ししゅう', '绣花'], buttons: ['Buttons', 'ボタン', '扣子'], threads: ['Thread', '糸', '缝线'], tools: ['Tools', '道具', '工具'], trims: ['Trimmings', 'かざり', '装饰'],
  stays: ['What you add stays on for everybody after.', 'つけたかざりは、あとの人にもずっと残ります。', '添上去的，后面每个人都带着。'], buy: ['Buy', '買う', '买下'], poor: ['{0} short', 'あと{0}', '还差{0}'], none: ['Nothing yet. The shop is on the rail page.', 'まだ何もありません。手芸店は衣装かけのページに。', '还没有。针线铺在衣架那一页。'],
  own: ['Your family', 'わが家', '自己家'], ownText: ['Write eight names. The years do the rest.', '八人の名前を書いて。あとは年月がしてくれる。', '写八个名字，剩下的交给年月。'], from: ['First year', 'はじめの年', '第一年'], begin: ['Begin', 'はじめる', '开始'], ownHi: ['{0} tries it on and says nothing. The mirror says a lot.', '{0}は着てみて、だまっている。鏡がよくしゃべる。', '{0}穿上，没说话，镜子说了不少。'], ownEnd: ['{0}, {1}. A good year for this coat.', '{1}年、{0}。この服にとって、いい年。', '{1}年，{0}。这件衣服的好年头。'],
  look: ['Look ahead: {0} will need this too.', '先を見て。{0}も、これを着る。', '往后看一眼：{0}也要穿它。'],
};
