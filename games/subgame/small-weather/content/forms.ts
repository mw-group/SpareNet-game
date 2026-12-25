// Small Weather: the twelve weathers a cloud can become. Each language is written for itself.
// The platform keeps this (docs/内容迁移说明.md); it is not in the game's files.
import type { Form } from '../forms';
import type { FormId } from '../rules';

const forms: Record<FormId, Form> = {
  fair: {
    name: ['Sheep Cloud', 'ひつじ雲', '绵羊云'],
    hint: ['A bit of everything, too much of nothing.', 'なんでも、ほどほどに。', '什么都来一点，什么都不过头。'],
    end: ['It hung over the town all day and did nothing at all. Everybody said what a lovely day it was.', '一日じゅう町の上にいて、なんにもしなかった。みんなが「いい天気だね」と言った。', '它在镇子上空待了一整天，什么也没做。人人都说：今天天气真好。'],
    page: ['Comes when somebody has hung out blankets. Counts the real sheep, too, and gets a different number every time.', 'だれかが毛布を干すと、やってくる。下にいる本物の羊も数えるが、毎回ちがう数になる。', '有人晒被子的时候它就来。它也数地上真正的羊，每次数出来都不一样。'],
  },
  rain: {
    name: ['Garden Rain', 'こぬか雨', '毛毛雨'],
    hint: ['Drink much, and take your time.', 'たくさん飲んで、ゆっくりと。', '多喝水，慢慢来。'],
    end: ['It asked at every garden first. Then it rained, so softly that nobody took in a chair.', '庭ごとに、降ってもいいかと聞いてまわった。それから、だれも椅子をしまわないほど、そっと降った。', '它先一家一家院子问过去，然后才下起来，轻得没有人去收椅子。'],
    page: ['Falls between two and four, when the school is out of the way. Radishes think the world of it.', '学校のじゃまにならない二時から四時のあいだに降る。はつか大根に、たいそう慕われている。', '专挑两点到四点下，不耽误孩子上学。小萝卜们非常崇拜它。'],
  },
  thunder: {
    name: ['Summer Thunder', '夏の雷', '夏天的雷'],
    hint: ['Hot, wet and in high spirits.', '熱くて、ぬれてて、元気いっぱい。', '又热，又湿，又闹腾。'],
    end: ['It practised behind the mountain first, so that nobody would be frightened. You could hear it say sorry between the bangs.', 'だれもこわがらないように、まず山のむこうで練習した。どかんの合間に「ごめんね」と聞こえた。', '它怕吓着人，先躲到山后面去练习。轰隆声的间隙里，听得见它在说对不起。'],
    page: ['Very loud, very kind. Always lets one count to five between flash and bang, so that everyone has time to hold somebody\'s hand.', '声は大きく、心はやさしい。光ってから鳴るまで、かならず五つ数えさせてくれる。だれかの手をにぎれるように。', '嗓门很大，心肠很好。闪电过后，总留出数五下的工夫，好让大家去拉住谁的手。'],
  },
  snow: {
    name: ['First Snow', '綿雪', '棉花雪'],
    hint: ['Cold and well watered, and never in a hurry.', '冷たくて、水気があって、あわてない。', '要冷，要有水分，还要不慌不忙。'],
    end: ['In the evening the town went quiet. In the morning there was one long line of footprints: Tam had wanted to be the first.', '夕方、町がしんとした。朝には、長い足あとが一すじ。タムが、一番のりをしたかったのだ。', '傍晚，镇子静了下来。早上，雪地里有长长的一行脚印：塔姆想当第一个。'],
    page: ['Lies down on everything alike: the mayor\'s hat, the bin, the cat, if it keeps still.', '町長の帽子にも、ごみ箱にも、わけへだてなく積もる。じっとしていれば、猫にも。', '镇长的帽子也好，垃圾桶也好，它一视同仁，全都盖上。猫要是不动，也算在内。'],
  },
  fog: {
    name: ['Morning Fog', '朝霧', '晨雾'],
    hint: ['Quiet, and mostly left to itself.', '静かに、たいていはひとりで。', '安安静静，多半一个人待着。'],
    end: ['It did not go up at all. It went down into the lanes, and the whole town talked in a low voice until ten.', '空へはのぼらなかった。路地へおりていって、町じゅうが十時まで小声で話した。', '它没有往上飞，倒是钻进了巷子里。整个镇子直到十点，说话都是小声的。'],
    page: ['Likes to be asked nothing. Those who have something to hide, or somebody to meet, are fond of it.', '何も聞かれないのが好き。かくしごとのある人と、待ちあわせのある人に好かれている。', '最喜欢别人什么也不问。有心事的人、有约会的人，都喜欢它。'],
  },
  wind: {
    name: ['West Wind', '西風', '西风'],
    hint: ['Bubbles, marches, dry air. And the door open.', '泡と、行進曲と、かわいた空気。', '气泡、进行曲，还有干爽的空气。'],
    end: ['You had hardly opened the window when it was gone, and with it eleven hats. It brought back twelve.', '窓を開けたとたんに、もういなかった。帽子が十一こ、いっしょに消えた。もどってきたのは、十二こ。', '窗子刚打开，它就不见了，一起不见的还有十一顶帽子。后来还回来十二顶。'],
    page: ['Reads newspapers by turning the pages before others have finished. Knows how everything begins.', '人が読みおわるまえに、新聞をめくる。だから、どんな話も始まりだけ知っている。', '它看报纸，总是别人还没看完就翻页。所以每件事它都只知道开头。'],
  },
  glow: {
    name: ['Evening Glow', '夕焼け', '晚霞'],
    hint: ['Candles, embers and slow songs.', 'ろうそくと、残り火と、ゆっくりした歌。', '蜡烛、火星，还有慢悠悠的歌。'],
    end: ['It waited until the shops had closed. Then it lit up from below, and along the whole quay people forgot their fish.', '店が閉まるのを待っていた。それから下から色がともって、波止場じゅうの人が、魚のことを忘れた。', '它等到店铺都打了烊，才从下往上亮起来。码头上的人看得把鱼都忘了。'],
    page: ['Never lasts longer than a pot of tea. Has been asked to stay, often. Says that is just the point.', 'お茶がさめるより、長くはいない。もっといて、とよく言われる。それが、いいんじゃないか、と答える。', '停留的时间不会比一壶茶更长。常有人请它多留一会儿，它说：好就好在这儿。'],
  },
  hail: {
    name: ['Hail with Sun', 'きつね雹', '太阳冰雹'],
    hint: ['Cold, and allowed to be cheeky.', '冷たくて、ちょっとなまいき。', '要冷，还得由着它调皮。'],
    end: ['It bounced. On the roofs, in the buckets, off Captain Low. After four minutes it was over and the sun came out as if nothing had been.', 'はねた。屋根で、バケツで、ロウ船長の頭で。四分でおしまい。何ごともなかったように、日がさした。', '它蹦得到处都是：屋顶上，水桶里，洛船长头上。四分钟以后停了，太阳出来，好像什么事也没有。'],
    page: ['Rough outside, round inside. The children keep its biggest stones in the ice box and never tell their mothers what they are.', '外はごつごつ、中はまんまる。子どもたちは大きな粒を氷室にしまって、母親にはないしょにしている。', '外面疙疙瘩瘩，里面圆圆的。孩子们把最大的冰雹藏进冰柜，从不告诉妈妈那是什么。'],
  },
  frost: {
    name: ['Diamond Dust', 'ダイヤモンドダスト', '钻石尘'],
    hint: ['Icicles, thin mountain air, a calm hand.', 'つららと、山のうすい空気と、しずかな手。', '冰柱、山上稀薄的空气，还有一双安静的手。'],
    end: ['Hardly anybody saw it. It was very early and very cold, and the whole air rang and glittered. Miss Quill saw it. She put down her pencil.', '見た人は、ほとんどいない。とても早く、とても寒い朝、空気がまるごと、きらきら鳴っていた。クイルさんは見ていた。鉛筆を置いて。', '几乎没有人看见。那时天很早，也很冷，整片空气都在闪，都在轻轻地响。奎尔小姐看见了。她放下了铅笔。'],
    page: ['The smallest weather there is. Fits on a sleeve. One has to get up early and expect nothing.', 'いちばん小さな天気。袖の上におさまる。早起きをして、何も期待しないこと。', '世上最小的天气，一只袖子就放得下。要看它，得早起，还得什么都不指望。'],
  },
  storm: {
    name: ['Little Storm', 'ちび台風', '小台风'],
    hint: ['Wet, wild, and nobody\'s but its own.', 'ぬれて、あばれて、だれのものでもない。', '又湿又野，只听自己的。'],
    end: ['It did not look round. It went out over the sea, turning. A week later came a postcard with nothing on it but a perfect circle.', 'ふりかえらなかった。くるくる回りながら、海へ出ていった。一週間あと、絵はがきが来た。まんまるが、ひとつだけ描いてあった。', '它没有回头，一路打着转，往海上去了。一个星期以后，寄来一张明信片，上面只画着一个很圆的圆圈。'],
    page: ['Has the quietest place of all weathers in its middle. Says anyone may visit who gets that far.', 'どの天気よりも静かな場所を、まんなかに持っている。そこまで来られる人なら、だれでも歓迎だそうだ。', '所有天气里最安静的地方，就在它的正中央。它说，谁能走到那儿，谁就可以来做客。'],
  },
  rainbow: {
    name: ['Rainbow Bringer', '虹はこび', '送彩虹的云'],
    hint: ['Warm tea, much love, and something to dance to.', 'あたたかいお茶と、たっぷりの愛情と、おどれる曲。', '热茶、很多的爱，还有能跳舞的曲子。'],
    end: ['First it rained, then the sun came, and it could not decide which of the two it liked better. So it kept both.', 'まず雨が降って、それから日がさして、どちらが好きか決められなかった。だから、両方にした。', '先是下雨，然后出太阳。它决定不了更喜欢哪一个，就两个都要了。'],
    page: ['Miss Quill has drawn it once in forty years, on the back of a shopping list. The list is in the museum.', 'クイルさんが四十年で一度だけ、買い物メモの裏に描いた。そのメモは、いま博物館にある。', '四十年里奎尔小姐只画过一次，画在购物单背面。那张购物单如今收在博物馆里。'],
  },
  stars: {
    name: ['Starry Night', '星月夜', '星夜'],
    hint: ['Dry and calm; loved, and left in peace.', 'かわいて、静かで。愛されて、そっとしておかれて。', '干爽，安静。有人爱它，也有人懂得不去打扰它。'],
    end: ['It grew thinner and thinner until one could look right through it. It had moved out of the way, so that everybody could see.', 'だんだんうすくなって、とうとう、むこうが見えた。みんなに見えるように、場所をゆずったのだ。', '它越来越薄，薄得能一直看到后面去。它让开了，好让大家都看得见。'],
    page: ['The only cloud that is there when it is not. Good for wishes, and for walking home slowly.', 'いないときに、そこにいる、ただひとつの雲。願いごとに向いている。ゆっくり歩いて帰るのにも。', '只有它，不在的时候才在。适合许愿，也适合慢慢走回家。'],
  },
};
export default forms;
