// The Lost-Property Tower: what the people say, and what they do for the hero. Each language is written for
// itself; they tell the same thing in their own way.
//
// The letters, the lords of the zones and the endings stand in letters.ts. The story, for whoever goes on writing it:
// The tower is made of everything that was ever lost and never fetched. Its king, Gloam, is the oldest lost thing of
// all: a doll in a velvet coat that old King Aldous left on a stair when he was a boy and was ashamed to look for.
// Princess Linnet was not stolen. She heard her father call the doll's name in his sleep and went up to find it.
// Gloam shut the door behind her, because whoever is found goes away again. She sends letters folded into birds.
// From the second zone on Gloam sends letters too: hers bear the footprint of a small bird, his the print of a button.
// His advice is friendly and wrong. Whoever finds the five buttons of the coat and remembers the name can end it
// in another way than with the sword alone. The way there: the librarian (floor 16) reads what the big book says about
// the doll, the toymaker (floor 10) knows who sewed it; with all five buttons the old king on floor 1 says the name.
// Whoever helps the hero does it only after the lord of that zone is beaten, so nobody has to come back to win.

import type { Game } from './rules';
import type { Page } from './letters';
import type { Line } from './words';

/** What somebody says now. What follows from it happens in `after`, once. */
export function talk(who: string, g: Game): { pages: Page[]; after?: () => void } {
  const { s } = g, said = s.told[who] ?? 0, beat = !!s.told.stand;
  const once = (n: number): void => { s.told[who] = n; };
  if (who === 'king') {
    if (!said) return {
      pages: [
        { who: 'king', text: ['You are from the lost-property office? Then you are the right one. I do not need a hero. I need somebody who is good at finding.', '忘れもの係のかたですね。ああ、よかった。勇者ではなく、さがすのが上手な人に来てほしかったのです。', '您是失物招领处的？那就对了。我不要什么英雄，我要一个会找东西的人。'] },
        { who: 'king', text: ['My daughter Linnet went in three nights ago. This tower grows out of all that people have lost and never fetched. And its lord does not give anything back.', '娘のリネットが、三日前の夜にここへ入ったきりです。この塔は、なくされて、だれも取りに来なかった物でできている。塔の主は、一度手にした物を返しません。', '小女琳奈三天前的夜里进去了。这座塔，是大家丢了又没人来领的东西一件件堆起来的。塔主拿到手的，从来不还。'] },
        { who: 'king', text: ['Take this key. It is all I have left of the front door. And... if you should see an old... no. Forgive me. Only my daughter.', 'この鍵を。入口のもので、残っているのはこれだけです。それと、もし古い……いや、なんでもない。娘を、頼みます。', '这把钥匙给您，大门上就剩这一把了。还有，要是您看见一个旧的……不，没什么。只要小女平安就好。'] },
      ],
      after: () => { once(1); g.gift(); },
    };
    if (s.buttons >= 5) return s.told.name ? { pages: [{ who: 'king', text: ['Buttons. There. It gets easier each time. Please be quick, before I lose my courage again.', 'ボタン。ほら、言うたびに楽になる。どうか急いで。わたしが、またおじけづく前に。', '扣扣。你听，多叫几次就不难了。请快一点，趁我还没有又害怕起来。'] }] } : {
      pages: [
        { who: 'king', text: ['Five buttons. Dark red horn, four holes. My grandmother cut them. So you know. How long have you known?', '五つのボタン。赤い角に、穴が四つ。祖母がけずったものです。では、もうご存じなのですね。いつから？', '五颗扣子。暗红的牛角，四个孔，是我祖母磨的。那么您都知道了。什么时候知道的？'] },
        { who: 'king', text: ['I was six. They called me in to tea, and I put him down on the stair, just for a moment. Afterwards I was told that a prince is too old for dolls. I did not go back. I was ashamed to look, and later I was ashamed that I had not looked.', '六つのときです。お茶に呼ばれて、階段に置いたのです。ほんの、ちょっとのつもりで。そのあと、王子に人形はもう似合わないと言われました。取りに行かなかった。さがすのが恥ずかしかった。あとになると、さがさなかったことが、恥ずかしかった。', '那年我六岁。大人叫我去喝茶，我就把它放在楼梯上，只想放一小会儿。后来有人说，王子这么大了，不该再玩布娃娃。我没有回去拿。先是不好意思去找，后来是因为没去找而羞愧。'] },
        { who: 'king', text: ['His name is Buttons. There, I have said it. Sixty years, and it is still the right size for my mouth. Tell him. Please tell him I know the stair.', '名前は、ボタン。ああ、言えた。六十年たっても、ちゃんと口になじむものですね。あの子に伝えてください。どの階段か、わたしはおぼえている、と。', '它叫扣扣。好了，我说出来了。六十年了，这个名字念起来还是这么顺口。请您告诉它，是哪一级楼梯，我一直记得。'] },
      ],
      after: () => { s.told.name = 1; },
    };
    if (beat && said < 2) return { pages: [{ who: 'king', text: ['The coat stand? It had a small coat on it, you say, of blue velvet? No. No, I would not know whose. Children have so many coats.', 'コート掛けに、小さな青いビロードの上着が？ いや……だれのものか、わかりません。子どもは、上着をたくさん持つものですから。', '衣帽架上有一件蓝丝绒的小外套？不……我不知道是谁的。小孩子嘛，外套总是很多。'] }], after: () => once(2) };
    return { pages: [{ who: 'king', text: beat ? ['I was a boy once in this house, before it was a tower. The stairs were lower then.', 'ここがまだ塔でなく、ただの家だったころ、わたしは子どもでした。階段も、もっと低かった。', '这里还不是塔、只是一所房子的时候，我也是个孩子。那时的楼梯没这么高。'] : ['She has her mother\'s courage and my handwriting. You will know her letters.', '度胸は母親ゆずり、字はわたしゆずり。手紙を見れば、すぐわかります。', '她的胆子像她母亲，字像我。她的信，您一看就认得。'] }] };
  }
  if (who === 'cook') {
    if (beat && said < 2) return {
      pages: [
        { who: 'bram', text: ['My coat! And look, here, sewn into the collar: B-r-a-m. Bram! It was on my back all those years, and I never turned round.', 'おれの上着だ！ ほら、えりの裏に縫ってある。ブ、ラ、ム。ブラムだ！ ずっと背中にあったのに、一度もふり返らなかったんだなあ。', '我的外套！你看，领子里头缝着呢：布、拉、姆。布拉姆！名字一直背在背上，我竟然从来没回头看过。'] },
        { who: 'bram', text: ['A man with a name can cook again. Sit down. It is only soup, but it is my soup.', '名前があれば、また料理ができる。すわりな。ただのスープだが、おれのスープだ。', '有了名字，就又能做菜了。坐。只是一碗汤，不过是我的汤。'] },
      ],
      after: () => { once(2); s.hp += 200; s.keys[0]++; },
    };
    if (said === 2) return { pages: [{ who: 'bram', text: ['Come back when you are hungry. No, wait: come back when you have her with you. I will lay for three.', '腹がへったらまた来な。いや、姫さまを連れてきな。三人分、用意しとくから。', '饿了再来。不，等你把公主带回来再来，我摆三副碗筷。'] }] };
    return {
      pages: said ? [{ who: 'cook', text: ['I am sure it is a short name. One could call it across a kitchen.', '短い名前なのは確かなんだ。厨房のはしから呼べるくらいの。', '肯定是个短名字，在厨房那头喊一声，这头就能听见的那种。'] }] : [
        { who: 'cook', text: ['Have you seen my, my... It is long, one stirs with it. Ah, here, in my hand. Then I have lost something else.', 'なあ、あれを見なかったか。ほら、長くて、まぜるやつ。ああ、手に持ってた。じゃあ、なくしたのは別の物だな。', '你看见我的那个了吗？长长的，搅东西用的。啊，在手里呢。那我丢的是别的东西。'] },
        { who: 'cook', text: ['My name! That is it. It went with my coat. The old coat stand upstairs took it off me, and since then nobody has called me for dinner.', '名前だ！ そうだ、名前だよ。上着といっしょに、上のコート掛けに取られちまった。それからは、だれも飯に呼んでくれない。', '是名字！对，我的名字。跟外套一起，被楼上的老衣帽架收走了。从那以后，再没人喊我吃饭。'] },
      ],
      after: () => once(1),
    };
  }
  if (who === 'hobb') {
    if (s.told.bear && said < 2) return {
      pages: [
        { who: 'hobb', text: ['The bear is home? With whom? ...With a lady of eighty, and she knew it at once. Ha! That is the way with good seams, they hold.', 'くまが帰った？ だれのところへ？ ……八十のおばあさんで、ひと目でわかったって。はは！ いい縫い目ってのは、もつもんだ。', '大熊回家了？回到谁那儿？……一位八十岁的老太太，一眼就认出来了。哈！好针脚就是这样，牢靠着呢。'] },
        { who: 'hobb', text: ['Give me your shield. I line it with felt, the way I would line a cradle.', '盾を貸しな。内側にフェルトを張ってやる。ゆりかごに張るのと、おんなじやり方でな。', '把盾牌给我。我在里面衬一层毛毡，跟衬摇篮的法子一样。'] },
      ],
      after: () => { once(2); s.def += 5; },
    };
    if (said === 2) return { pages: [{ who: 'hobb', text: s.buttons ? ['That button in your pocket: red horn, four holes. My mother sewed that kind on a doll once, for a boy in the big house. Five of them, down a blue coat.', 'ポケットのそのボタン、赤い角で、穴が四つ。うちのおふくろが、お屋敷の坊やの人形に縫いつけたのが、それだよ。青い上着に、五つ。', '你口袋里那颗扣子，红牛角，四个孔。我妈从前给大宅子里一个男孩的布娃娃缝过这种，蓝外套上，一共五颗。'] : ['If you see a wall with a crack in it, lean on it. Children hide things in there. So do towers.', 'ひびの入った壁を見たら、もたれてみな。子どもはああいうところに物をかくす。塔も、おんなじだ。', '看见有裂缝的墙，就靠上去试试。小孩子爱往里头藏东西，塔也一样。'] }] };
    return { pages: said ? [{ who: 'hobb', text: ['Mind the tops, they strike before one can say good day.', 'こまに気をつけな。あいさつも終わらないうちに、ぶつかってくる。', '当心陀螺，招呼还没打完，它就撞上来了。'] }] : [
      { who: 'hobb', text: ['Hobb, toymaker. I came up to fetch one doll\'s arm, eleven years ago. Then a horse needed a leg. And so on.', 'おもちゃ職人のホブだ。人形の腕を一本取りに上がってきたのが、十一年前。それから馬の脚がいるって話になって、まあ、ずるずるとな。', '我是做玩具的霍布。十一年前上来拿一条娃娃胳膊，后来有匹马缺条腿，就这么一件接一件。'] },
      { who: 'hobb', text: ['Toys do not go bad, you know. They only wait too long. The big bear up there is the worst case. If it ever goes home, come and tell me.', 'おもちゃは、悪くなりゃしない。待ちすぎるだけさ。上の大ぐまが、いちばん重い。あいつがうちへ帰れたら、教えに来てくれ。', '玩具不会变坏的，只是等得太久。上面那只大熊最严重。要是哪天它回家了，来告诉我一声。'] },
    ], after: () => once(1) };
  }
  if (who === 'odile') {
    if (s.told.index && said < 2) return {
      pages: [
        { who: 'odile', text: ['It let you see the first page? Read it to me, these are the wrong spectacles. All three of them.', '一ページ目を見せてもらえたの？ 読んでちょうだい。このめがねじゃ、だめなの。三つとも。', '它让你看第一页了？念给我听，我这副眼镜不对。三副都不对。'] },
        { who: 'odile', text: ['"Number one. A doll in a blue coat. Left on the seventh stair, at ten past four. Name:" and then a blot. Somebody has cried on it. "Five buttons, scattered." Whoever brings those together ought to show them to the one who lost them.', '「第一号。青い上着の人形。七段目の階段に置き忘れ。四時十分。名前は」……ここに、しみ。だれかが泣いたのね。「ボタン五つ、ちりぢり」。全部そろったら、なくした本人に見せてあげるといいわ。', '“第一号。穿蓝外套的布娃娃。四点十分，遗忘在第七级楼梯。名字：”后面是一团墨渍，有人在上面哭过。“扣子五颗，散落各处。”谁要是凑齐了，就该拿去给弄丢它的那个人看看。'] },
        { who: 'odile', text: ['For your trouble. I kept it as a bookmark, but it is still quite good to drink.', 'お礼に、これを。しおり代わりにしていたけれど、まだちゃんと飲めるわ。', '辛苦你了，这个给你。我一直拿它当书签，不过还能喝。'] },
      ],
      after: () => { once(2); s.hp += 600; },
    };
    if (said === 2) return { pages: [{ who: 'odile', text: ['The seventh stair, dear. In the old house. Who grew up in the old house?', '七段目よ。古いお屋敷の。あのお屋敷で育ったのは、だれだったかしら。', '第七级楼梯，孩子。是那所老房子的。谁是在那所老房子里长大的呢？'] }] };
    return { pages: said ? [{ who: 'odile', text: ['Quills go straight through a shield, half of it at least. I always say: read the small print under the monster.', '羽根ペンは盾をつきぬけるの。少なくとも半分はね。いつも言うでしょう、魔物の下の小さな数字を読みなさいって。', '羽毛笔能穿过盾牌，至少穿过一半。我常说，要看怪物脚下的小字。'] }] : [
      { who: 'odile', text: ['Odile, librarian. These books were lent and never brought back. I used to be cross about it. Now I live among them, and I must say, people had good taste.', '司書のオディールよ。ここの本は、貸したきり、返ってこなかったもの。むかしは腹を立てたけれど、いっしょに暮らしてみると、みなさん、いい趣味ね。', '我是图书管理员奥迪尔。这些书都是借出去没还的。从前我很生气，现在跟它们住在一起，不得不说，大家的眼光真不错。'] },
      { who: 'odile', text: ['Everything that was ever lost stands in one great book, in order. The Index keeps it shut. I would give a good deal for a look at the very first line.', 'なくした物はすべて、順番に、一冊の大きな本に書いてあるの。それを「大目録」が閉じたまま、はなさない。いちばん最初の一行、見てみたいものだわ。', '所有丢过的东西，都按顺序记在一本大书里。可是“总目录”把它关得紧紧的。最前面那一行，我真想看一眼。'] },
    ], after: () => once(1) };
  }
  if (who === 'tock') {
    if (s.told.clock && said < 2) return {
      pages: [
        { who: 'tock', text: ['Do you hear that? Tick. And then, wait for it... tock. That is me! I had only ever been half of it.', '聞こえる？ チク。それから、ほら……タク。それ、わたしの名前！ ずっと、半分だけだったの。', '听见了吗？嘀。然后，等一下……嗒。那就是我！以前我一直只有半边。'] },
        { who: 'tock', text: ['Hold out your sword. A clock-mender\'s file takes off what is too much, and nothing else.', '剣を出して。時計屋のやすりは、よけいなところだけを、けずるんだから。', '把剑伸过来。修钟的锉刀只锉掉多余的，别的一点不碰。'] },
      ],
      after: () => { once(2); s.atk += 8; },
    };
    if (said === 2) return { pages: [{ who: 'tock', text: ['Twelve minutes past already. Isn\'t it exciting?', 'もう四時十二分だよ。わくわくするね！', '已经四点十二分了，真让人激动！'] }] };
    return { pages: said ? [{ who: 'tock', text: ['The metronomes hit twice, always twice. They cannot help it.', 'メトロノームは、いつも二回たたく。そういう性分なの。', '节拍器总要打两下，每次都是，它们改不了。'] }] : [
      { who: 'tock', text: ['Tock, clock-mender. I have mended every clock on these floors, and not one of them goes. It is very bad for business.', '時計直しのタクよ。このへんの時計はぜんぶ直したのに、ひとつも動かないの。商売あがったり。', '我是修钟的阿嗒。这几层的钟我全都修好了，可是没有一座肯走。生意都没法做了。'] },
      { who: 'tock', text: ['They are not broken, they are sulking. The big one told them to wait for somebody. Do have a word with it. Loudly, I should think.', 'こわれてるんじゃなくて、すねてるの。大時計に「あの子を待て」って言われてね。ちょっと話をつけてきて。たぶん、大きな声で。', '它们不是坏了，是在赌气。那座大钟叫它们等一个人。你去跟它说说吧，恐怕得大声点。'] },
    ], after: () => once(1) };
  }
  if (who === 'linnet') return {
    pages: s.told.name ? [
      { who: 'linnet', text: ['Buttons. So that was the word. I had heard "mutton" and did not like to ask.', 'ボタン。そう、それだったの。わたし、「ブタさん」だと思ってて、聞くに聞けなかったんだ。', '扣扣。原来是这个词。我一直听成“狗狗”，还不好意思问。'] },
      { who: 'linnet', text: ['Come, small one. There is somebody on the stairs. I can hear him puffing from here.', 'おいで、おちびさん。だれか、階段を上ってくるよ。はあはあ言ってるのが、ここまで聞こえる。', '来吧，小不点。楼梯上有人来了，在这儿都能听见他喘气。'] },
    ] : [
      { who: 'linnet', text: ['You really counted all the way up here. I am Linnet. Thank you for coming. No, truly. I had begun to talk to the furniture.', 'ほんとうに、ここまで数えながら来てくれたんだ。リネットです。来てくれて、ありがとう。いや、ほんとに。もう家具と話しはじめてたから。', '你真的一路算着上来了。我是琳奈，谢谢你来。真的，我都开始跟家具说话了。'] },
      { who: 'linnet', text: ['And he is so small. Look. All that cloak, and he is so small. Let us take him along. Somebody should.', 'それに、この人、こんなに小さい。見て。あんな大きなマントの中で、こんなに。連れていこう。だれかが、そうしなきゃ。', '你看，他这么小。那么大一件斗篷，里面这么小。我们带上他吧，总该有人带他走。'] },
    ],
    after: () => once(1),
  };
  return { pages: [] };
}

/** What the two traders say above their goods. */
export const TRADERS: Record<'moth' | 'lantern', Line[]> = {
  moth: [
    ['Welcome, dear. I nibble a little at everything I sell, but only at the edges. It costs more each time, because each time I grow fonder of it.', 'いらっしゃい。売り物はみんな、はしっこを少しかじってあるよ。買うたびに高くなるのはね、だんだん惜しくなるからさ。', '来啦，乖孩子。我卖的东西都啃过一点点，只啃了边儿。每买一次就贵一点，因为我越来越舍不得嘛。'],
    ['Back again? Good boots, good customer.', 'また来たね。いい靴をはいた、いいお客だ。', '又来啦？靴子好，客人也好。'],
  ],
  lantern: [
    ['Every monster you send home leaves a spark behind. Bring me sparks, and I shall shine on whatever is best in you.', '魔物が帰っていくと、灯がひとつ残る。わしに灯をくれれば、おまえさんのよいところを照らしてやろう。', '每送一个怪物回家，就会留下一点灯火。把灯火给我，我就照亮你身上最好的地方。'],
    ['I stood at a harbour once. Nobody loses a street lamp, I used to think.', '昔は港に立っておった。街灯をなくす者などおるまいと、思っておったがなあ。', '我从前站在码头上。那时还想，谁会把路灯给丢了呢。'],
  ],
};
