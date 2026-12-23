// Case 3, the twelfth guest: beginning, false sentences, solution and end.
import type { Case } from './types';
import { cards } from './page-cards';
import { topics } from './page-talk';

export const page: Case = {
  id: 'page',
  title: ['The Twelfth Guest', '十二人目の客', '第十二位客人'],
  teaser: ['Eleven tickets, twelve breakfasts. And one page has been cut out of the old guest book, very gently.', '切符は十一枚、朝食は十二人分。古い宿帳から、一枚だけがそっと切り取られていた。', '十一张车票，十二份早饭。旧登记簿里有一页，被人轻轻地裁走了。'],
  start: 5 * 60,
  question: ['Who took out the page, for whose sake, and where is it now?', 'だれが、だれのためにページを切り取ったのか。今どこにあるのか。', '是谁、为了谁裁下了那一页？它现在在哪里？'],
  intro: [
    ['', 'Five in the morning. It is still dark outside, and it has begun to snow again, softly.', '朝の5時。外はまだ暗く、また雪がふりはじめている。静かに。', '清晨五点。外面还黑着，雪又轻轻地下起来了。'],
    ['minase', 'At 04:30 Mrs. Kasai opened the glass door for me. The winter of twenty-nine years ago. The night I came here is missing.', '4時30分、葛西さんがガラス戸を開けてくれた。二十九年前の冬。わたしが来た夜だけが、ない。', '4点30分，葛西太太替我打开了玻璃柜。二十九年前的冬天。唯独我来的那一夜，不见了。'],
    ['tomi', 'One leaf out of forty-eight. I see it as well as you do.', '四十八枚のうちの一枚だ。あたしにも見えてるよ。', '四十八页里少了一页。我也看得见。'],
    ['', 'It is the first time that she does not ask you for help.', 'あなたに「読んでおくれ」と言わないのは、これが初めてだ。', '这是第一次，她没有开口请你帮忙。'],
    ['me', 'My pencil is short by now. But it will do for one more page.', 'えんぴつはだいぶ短くなりました。でも、あと一枚分はあります。', '铅笔已经很短了。不过再写一页，还够。'],
  ],
  people: { hall: ['tomi'], hearth: ['ishimori', 'dobashi'], kitchen: ['genji'], library: ['minase', 'nao'], upstairs: ['taichi'] },
  rooms: { hall: [], hearth: [], kitchen: [], library: [], upstairs: [] },
  // The bell hangs in its place again.
  props: [['hall', 'stand', 45, -90, 150], ['hall', 'bell', 45, -42, 74]],
  cards,
  topics,
  clashes: [
    { id: 'x3_dobashi', strikes: 's3_dobashi', by: ['crew'], gives: ['s3_dobashi2'], talk: [
      ['me', 'You joined in spring. But this picture was taken in January, and the conductor in it bows to the luggage rack.', '入社は春だと。でもこの写真は一月で、車掌さんは網棚におじぎをしています。', '您说春天才入职。可这张照片是一月拍的，上面的售票员正在给行李架鞠躬。'],
      ['dobashi*', 'Ah. Final stop. Please make sure you have left nothing behind. ...I have, for twenty-nine years.', 'ああ……終点です。お忘れ物のございませんよう。……わたしは二十九年、忘れ物をしたままで。', '啊……终点站到了，请带好随身物品。……我倒是有件东西，落下了二十九年。'],
      ['dobashi*', 'I was the conductor. Nineteen years old. It was my job to walk in front with the lantern, and I lost the road.', '車掌はわたしです。十九でした。カンテラを持って先頭を歩くのが仕事で、その道を、見失ったんです。', '售票员就是我，那年十九岁。提着灯走在最前面本是我的活，可我把路走丢了。'],
      ['dobashi', 'I had punched eleven tickets. But twelve people reached the inn. The twelfth came out of the snow in cook\'s whites, lifted the little girl onto his back and walked where I should have walked.', 'はさみを入れた切符は十一枚。なのに、宿に着いたのは十二人。十二人目は雪の中から白い料理着で現れて、女の子をおぶって、わたしの歩くはずだった所を歩いてくれました。', '我剪了十一张票，到旅馆的却有十二个人。第十二个穿着白色厨师服从雪里走出来，背起小女孩，走在了本该由我走的位置上。']] },
    { id: 'x3_nao', strikes: 's3_nao', by: ['study'], gives: ['s3_nao2'], talk: [
      ['me', '"3:10, light in the library," with three question marks. Do stones write in their sleep, Nao?', '「3:10 書庫に明かり」、はてなが三つ。ぐっすり寝ている人が、ノートをつけるかな。', '“3:10 书房有灯光”，后面三个问号。奈绪，石头睡着了还会写字吗？'],
      ['nao*', 'I knew it. I knew I\'d leave something lying around. Two hundred and nine.', 'やっぱり。ぜったい何か置き忘れてると思った。二百九です。', '我就知道，我肯定会落下点什么。第二百零九个。'],
      ['nao*', 'I was on the stairs, you can see the library door from there. A lamp, and the sewing basket, and somebody who only came up to my shoulder. That\'s Mrs. Kasai or Taichi, and I don\'t want it to be either!', '階段にいたんです。書庫の戸が見えるので。ランプと、裁縫箱と、わたしの肩までの人。それだと、おかみさんか太一くんで……どっちもいやなんです！', '我在楼梯上，那儿看得见书房的门。一盏灯，一个针线篮，一个只到我肩膀的人。那就只能是老板娘或者太一，可我不希望是他们俩任何一个！'],
      ['nao', 'And then nobody until half past four. I would have heard. I was very awake because of no. 5.', 'そのあと4時半まで、だれも来ませんでした。来たらわかります。五番のおかげで、すごく目がさえてたので。', '之后到四点半，再没有人来过。来了我会听见的，第五题让我清醒得很。']] },
    { id: 'x3_genji', strikes: 's3_genji', by: ['edge', 'cold', 's3_minase'], gives: ['s3_genji2'], talk: [
      ['me', 'Torn with bare hands, at two, and burnt? The edge is as straight as a ruler. The stove is cold. And at two Ms. Minase sat in front of that book.', '2時に素手で破って、燃やした？切り口は定規のようにまっすぐで、かまどは冷えきっています。それに2時なら、水瀬さんがあの本の前にいました。', '两点钟，徒手撕下来，烧了？裁口直得像尺子，炉灶是冷的，而且两点钟的时候，水濑小姐就坐在那本书前面。'],
      ['genji*', 'You could have let it be. It was a good enough soup.', 'ほっときゃいいものを。あれで十分、食える汁だったろうが。', '你就不能放过去吗？这碗汤，凑合也能喝了。'],
      ['genji*', 'I am number twelve. I had a restaurant and lost it, and I walked up the pass so that nobody would see me. Then I heard a child crying. One cannot very well vanish with a child on one\'s back.', '十二人目は、おれだ。店をつぶして、だれにも見られたくなくて峠を上がった。そしたら子どもの泣き声がした。子どもをおぶったまま、消えるわけにもいかねえだろう。', '第十二个就是我。馆子开垮了，我不想见人，就往山上走。然后听见有孩子在哭。背上背着个孩子，人总不能就这么没了吧。'],
      ['genji*', 'What I was stands on that page. I do not want the girl to read it. But I did not take it. If somebody must have done it, let it be me.', 'あのページには、おれが何だったかが書いてある。あの子に読まれたくはねえ。だが、取ったのはおれじゃねえ。だれかのせいにするなら、おれにしとけ。', '我从前是个什么人，那一页上写着，我不想让那孩子读到。可页子不是我拿的。要是非得有个人认，就算在我头上。']] },
    { id: 'x3_tomi', strikes: 's3_tomi', by: ['ledger', 's3_dobashi2'], gives: ['s3_tomi2'], talk: [
      ['me', 'You counted eleven guests in at the door. Twelve of them had breakfast.', '戸口で数えたのは十一人。でも、朝ごはんを食べたのは十二人です。', '您在门口数进来十一个人。可吃早饭的，有十二个。'],
      ['tomi*', '...I have never in my life counted wrong.', '……あたしは生まれてこのかた、数えまちがえたことがない。', '……我这辈子，从来没有数错过。'],
      ['me', 'No. That is why I noticed.', 'ええ。だから、気づいたんです。', '是的。所以我才注意到了。'],
      ['tomi*', 'Twelve. The twelfth did not come with the bus. He ate two bowls and then washed up for everybody. He asked me never to say what he had been running from. I gave my word.', '十二人だよ。十二人目はバスの客じゃない。飯を二杯食って、それから全員分の皿を洗った。何から逃げてきたか、だれにも言わないでくれと頼まれてね。約束したのさ。', '十二个。第十二个不是坐巴士来的。他吃了两碗饭，然后把所有人的碗都洗了。他求我永远别说出他在逃避什么。我答应了。']] },
    { id: 'x3_taichi', strikes: 's3_taichi', by: ['bed', 's3_nao2'], gives: ['s3_taichi2'], talk: [
      ['me', 'You both slept the whole night, side by side. But one of you did it without touching the bed, Taichi.', '二人とも、ひと晩じゅうならんで寝てたんだよね。でも片方のふとんは、だれも寝てないみたいだよ、太一くん。', '你们俩整晚并排睡着。可是太一，其中一个人的被铺，好像没有人躺过呢。'],
      ['taichi*', 'Is it still a lie if it\'s for somebody?', 'だれかのためでも、うそは、うそ？', '要是为了别人，撒谎也还是撒谎吗？'],
      ['taichi*', 'I woke up when the clock went dong three times, and her bed was empty. I didn\'t get up. I waited. I counted to sixty, sixty times.', '時計が三つ鳴って目がさめたら、からっぽだった。起きないで待ってた。六十まで数えるのを、六十回やった。', '钟敲三下的时候我醒了，她的被铺是空的。我没有起来，我等着。我从一数到六十，数了六十遍。'],
      ['taichi*', 'She came back when it was four. Her hands smelled of thread and old paper. She thought I was asleep, and she said sorry to me. Why to me?', '四つ鳴ったら帰ってきた。手が糸と古い紙のにおいだった。ぼくが寝てると思って、「ごめんよ」って言ったんだ。なんで、ぼくに？', '敲四下的时候她回来了，手上有线和旧纸的味道。她以为我睡着了，对我说了声对不起。为什么是对我说呢？']] },
  ],
  sentence: ['{0} cut out the page for the sake of {1}, and now it is in {2}.', '{0}は{1}のためにページを切り取り、それは今、{2}にある。', '{0}为了{1}裁下那一页，如今它就藏在{2}。'],
  slots: [
    { ask: ['Who?', 'だれが？', '是谁？'], right: 'tomi', options: [
      { id: 'tomi', name: ['Tomi', 'とみ', '阿富'] },
      { id: 'genji', name: ['Genji', '源治', '源治'], no: ['Nao saw somebody who came up to her shoulder. Genji fills a door.', 'なおが見たのは、肩までの背の人だ。源治なら戸口がふさがる。', '奈绪看到的人只到她肩膀。源治一个人就能堵住门。'] },
      { id: 'nao', name: ['Nao', 'なお', '奈绪'], no: ['She sat on the stairs and noted the light of somebody else.', '階段にいて、ほかの人の明かりを書きとめている。', '她坐在楼梯上，记下的是别人的灯光。'] },
      { id: 'ishimori', name: ['Mr. Ishimori', '石森', '石森'], no: ['Too tall for the person with the sewing basket.', '裁縫箱の人にしては、背が高すぎる。', '对那个挎针线篮的人来说，他太高了。'] },
      { id: 'minase', name: ['Ms. Minase', '水瀬', '水濑'], no: ['Too tall. And she wants the page read aloud.', '背が高すぎる。それに、彼女は声に出して読みたがっている。', '她太高了，而且她想让人把那一页念出来。'] },
      { id: 'dobashi', name: ['Mr. Dobashi', '土橋', '土桥'], no: ['One metre eighty-four does not come up to anybody\'s shoulder.', '1メートル84が、だれかの肩までということはない。', '一米八四的人，不会只到谁的肩膀。'] },
      { id: 'taichi', name: ['Taichi', '太一', '太一'], no: ['The book was sewn with neat double knots. His come undone by themselves.', '本は小さな二重結びで綴じてある。太一の結び目は、ひとりでにほどける。', '书是用精细的双结重新装订的。他打的结自己就会散。'] }] },
    { ask: ['For whom?', 'だれのために？', '为了谁？'], right: 'genji', options: [
      { id: 'minase', name: ['Ms. Minase', '水瀬', '水濑'], no: ['She wants to read that page. Hiding it does her no good.', '読みたがっている本人だ。かくしても、ためにはならない。', '她正想读那一页，藏起来对她没有好处。'] },
      { id: 'dobashi', name: ['Mr. Dobashi', '土橋', '土桥'], no: ['His secret hangs framed on the wall. The page would not hide it.', '彼の秘密は額に入って壁にある。ページをかくしても仕方がない。', '他的秘密镶在框里挂在墙上，藏起那页也没用。'] },
      { id: 'taichi', name: ['Taichi', '太一', '太一'], no: ['He was not born yet, twenty-nine years ago.', '二十九年前、まだ生まれていない。', '二十九年前，他还没有出生。'] },
      { id: 'genji', name: ['Genji', '源治', '源治'] }] },
    { ask: ['Where is it?', '今どこに？', '在哪里？'], right: 'newbook', options: [
      { id: 'stove', name: ['the ashes of the stove', 'かまどの灰の中', '炉灶的灰里'], no: ['No paper has burnt there tonight.', '今夜、あそこで紙は燃えていない。', '今晚那里没有烧过纸。'] },
      { id: 'basket', name: ['the sewing basket', '裁縫箱の中', '针线篮里'], no: ['You have taken out everything, down to the last button.', 'ボタン一つまで、全部出して見た。', '你已经把东西全拿出来看过，连纽扣也没放过。'] },
      { id: 'knives', name: ['Genji\'s knife roll', '源治の包丁の巻き布', '源治的刀卷里'], no: ['Seven knives, a whetstone, nothing else.', '包丁七本と砥石。ほかには何もない。', '七把刀，一块磨刀石，没有别的。'] },
      { id: 'bell', name: ['the snow bell', '雪鈴の中', '雪铃里'], no: ['Mr. Ishimori has just looked inside.', '石森が、さっき中をのぞいたばかりだ。', '石森先生刚刚看过里面。'] },
      { id: 'newbook', name: ['this year\'s guest book', '今年の宿帳', '今年的登记簿里'] }] },
  ],
  must: ['newbook', 's3_count', 'basket', 's3_knives'],
  end: [
    ['me', 'Whoever hates a page burns it. Somebody took this one out with a ruler, and sewed it in again where guests are safe: in this year\'s book. The forty-ninth leaf, Mrs. Kasai.', 'ページが憎い人は、燃やします。この人は定規を当てて切り、客が守られる場所に綴じ直した。今年の宿帳です。四十九枚目ですね、葛西さん。', '恨一页纸的人会烧掉它。而这个人用尺子比着裁下来，又把它缝进了客人最安全的地方：今年的登记簿。第四十九页，葛西太太。'],
    ['tomi*', 'I gave a man my word. And then the girl came and asked. I could not break the one, and I could not lie to the other. So I moved the page. That is not lying. That is... bookkeeping.', '男に約束した。そこへ、あの子が来て、たずねた。約束は破れない。あの子にうそもつけない。だから、ページを動かした。うそじゃない。……帳簿の整理さ。', '我答应过一个男人。后来那女孩来了，来问我。我不能毁约，也不能对她撒谎。所以我把那一页挪了个地方。这不叫撒谎，这叫……整理账目。'],
    ['', 'Nobody says anything. Then the kitchen door opens, and Genji stands there in his white jacket, with onions on his hands.', 'だれも何も言わない。やがて台所の戸が開いて、白い料理着の源治が立っていた。手に玉ねぎのにおいをさせて。', '谁也没有说话。然后厨房的门开了，源治穿着白色的厨师服站在那里，手上带着洋葱味。'],
    ['genji*', 'Read it, then. It says: "Genji, no address, no money, nothing to declare. Can cook."', '読めよ。こう書いてある。「源治。住所なし、金なし、申し上げることなし。飯は作れる」。', '念吧。上面写着：“源治。没住址，没钱，没什么可说的。会做饭。”'],
    ['minase*', 'There is another line under it. In my mother\'s hand. "This man carried my daughter. Whatever he has lost, it was not himself."', 'その下に、もう一行ある。母の字だ。「この方が娘をおぶってくださいました。何をなくされたにせよ、ご自分は、なくしておられません」。', '下面还有一行，是我母亲的字：“是这位先生背来了我的女儿。无论他失去了什么，他都没有失去他自己。”'],
    ['', 'In twenty-nine years nobody had told him about the second line.', '二行目のことを、二十九年、だれも彼に話していなかった。', '二十九年来，没有人告诉过他还有第二行。'],
    ['minase', 'I counted the lights. I did not fall asleep.', '明かり、数えました。眠りませんでした。', '灯，我数了。我没有睡着。'],
    ['genji*', '...Nine. There were nine.', '……九つ。九つ、あったな。', '……九盏。是九盏。'],
    ['ishimori', 'Mrs. Kasai, regrettably I must withdraw from our contract. I should like to pay for the roof instead. As a deposit, for forty winters in the Pine room.', '葛西さま、あいにくですが、証文はお返しいたします。代わりに屋根の代金を、わたくしに。松の間、四十年分の冬の手つけとして。', '葛西太太，十分遗憾，鄙人要退掉那张字据。屋顶的钱倒想由鄙人来付，权当松间四十个冬天的定金。'],
    ['taichi', 'Quiet! There\'s somebody out there. A horn. Somebody is lost in the snow!', 'しーっ！外にだれかいる。クラクションだ。雪で迷ってるんだよ！', '嘘！外面有人，是喇叭声。有人在雪里迷路了！'],
    ['dobashi', 'The snowplough! They cannot see the turning. Lamps, please, in every window! And this time I will go in front.', '除雪車です！曲がり角が見えないんだ。みなさん、窓という窓にランプを！今度こそ、わたしが先頭を歩きます。', '是除雪车！他们看不见弯道。各位，请在每扇窗里点上灯！这一次，由我走在最前面。'],
    ['tomi', 'Nao. The bell. You are the only one who reaches it.', 'なお、鈴を。届くのは、あんただけだ。', '奈绪，把铃拿来。只有你够得着。'],
    ['', 'It rings until it is light. Here, here, here. At ten past seven a yellow lamp turns the corner of the pass.', '夜が明けるまで、鈴は鳴った。ここ、ここ、ここ。7時10分、峠の角を、黄色い明かりが曲がってくる。', '铃一直响到天亮。在这里，在这里，在这里。七点十分，一盏黄色的灯转过了山口的弯。'],
    ['', 'In the guest book, under the date of today, Mrs. Kasai writes: "Forty-six." Then she looks at you, takes the red pencil out of your hand, and strikes out nothing at all.', '宿帳のきょうの日付の下に、とみは「四十六人」と書いた。それからあなたを見て、赤えんぴつを手から取り、どこにも線を引かなかった。', '阿富在登记簿今天的日期下写道：“四十六人。”然后她看看你，从你手里拿过那支红铅笔，一个字也没有划掉。'],
  ],
};
