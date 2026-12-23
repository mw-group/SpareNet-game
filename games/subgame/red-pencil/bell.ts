// Case 1, the bell that did not ring: beginning, false sentences, solution and end.
import type { Case } from './types';
import { cards } from './bell-cards';
import { topics } from './bell-talk';

export const bell: Case = {
  id: 'bell',
  title: ['The Bell That Kept Quiet', '鳴らなかった鈴', '没有响的铃'],
  teaser: ['Fifteen dark minutes. A bell as big as a cooking pot is gone, and nobody heard it ring.', '暗闇の15分。鍋ほどもある鈴が消えた。だれも音を聞いていない。', '十五分钟的黑暗，一口锅那么大的铃不见了，却没有人听到铃声。'],
  start: 20 * 60 + 10,
  question: ['Who took the bell, and why did it not ring?', '鈴を持ち去ったのはだれか。なぜ鳴らなかったのか。', '是谁拿走了铃？它为什么没有响？'],
  intro: [
    ['', 'Ember House, an inn on Crow Pass. It has snowed for two days. The bus cannot go down, and nobody can come up.', 'からす峠の宿「残り火荘」。雪は二日ふりつづき、バスは下りられず、だれも上がってこられない。', '鸦岭上的旅馆“余火庄”。雪下了两天，巴士下不了山，也没有人上得来。'],
    ['', 'At 7:40 in the evening the power failed. When the first oil lamp was lit at 7:55, the brass snow bell in the hall was gone.', '午後7時40分、停電。7時55分に最初のランプがともったとき、広間の「雪鈴」が消えていた。', '晚上七点四十分，停电。七点五十五分点亮第一盏油灯时，大厅里的黄铜“雪铃”不见了。'],
    ['tomi', 'You. Room five. You wrote "proofreader" in my guest book. What does a proofreader do?', 'あんた、五号室の。宿帳に「校正」と書いたね。校正ってのは何をする人だい。', '你，五号房的。登记簿上写着“校对”。校对是干什么的？'],
    ['me', 'I read what others have written and look for the two sentences that cannot both be true.', '人の書いたものを読んで、両方は成り立たない二つの文を見つける仕事です。', '读别人写的东西，把不可能同时成立的两句话找出来。'],
    ['tomi', 'Good. Seven people under this roof tonight, not counting you. Seven stories. Read them.', 'ちょうどいい。今夜この屋根の下に、あんたのほかに七人。話も七つ。読んでおくれ。', '正好。今晚这屋檐底下，除了你有七个人，七套说法。你给我读一读。'],
    ['', 'You take out your notebook and the red pencil.', 'あなたは手帳と赤えんぴつを取り出した。', '你拿出笔记本和那支红铅笔。'],
  ],
  people: { hall: ['tomi'], hearth: ['ishimori', 'dobashi'], kitchen: ['genji'], library: ['nao'], upstairs: ['minase', 'taichi'] },
  rooms: { hall: [], hearth: [], kitchen: [], library: [], upstairs: [], yard: ['x_genji'] },
  cards,
  topics,
  clashes: [
    { id: 'x_dobashi', strikes: 's_dobashi', by: ['pudding'], gives: ['s_dobashi2'], talk: [
      ['me', 'You never left your seat, Mr. Dobashi. But your glove did. It went to the kitchen and ate a custard.', '席を立たなかったそうですね、土橋さん。でも手袋は立ちました。台所へ行って、プリンを食べています。', '土桥先生，您说没离开过座位。可是您的手套离开了，它去厨房吃了个布丁。'],
      ['dobashi*', 'Ah. Ladies and gentlemen, we have made an unscheduled stop.', 'あー……お客さまにお知らせします。ただいま、臨時停車いたしました。', '啊……各位乘客，本车刚刚临时停靠了一站。'],
      ['dobashi*', '7:44 to 7:55. In the kitchen, with one custard. I will pay for it. In potatoes, if I must.', '7時44分から55分まで。台所で、プリンと二人きりでした。お代は払います。芋の皮むきでも。', '七点四十四到五十五分，在厨房，跟一个布丁单独相处。钱我会付的，用削土豆抵也行。'],
      ['dobashi', 'But since we are being honest: the pot was bubbling all alone. No cook.', 'ですが正直ついでに申しますと、鍋がひとりでぐつぐついってました。源さんは、いませんでしたよ。', '不过既然说开了：那口锅自己在咕嘟，厨师可不在。']] },
    { id: 'x_genji', strikes: 's_genji', by: ['pot', 's_dobashi2'], gives: ['s_genji2'], talk: [
      ['me', 'A cook of twenty-nine years stirs his soup without a break. That soup was not stirred.', '二十九年の料理人が、休まずかきまぜていた。でもあの汁は、だれにもかきまぜられていません。', '一位二十九年的老厨师，一刻不停地搅着汤。可那锅汤，根本没有人搅过。'],
      ['genji*', '...Hrm.', '……ふん。', '……哼。'],
      ['genji*', 'There is a cat. Behind the wood pile. It eats when I come, and I come when nobody sees. The dark was convenient.', '猫がいるんだ。薪の裏に。おれが行くと食う。人に見られねえときに行く。暗いのは都合がよかった。', '有只猫，在柴堆后头。我去它才吃，没人看见的时候我才去。停电正合适。'],
      ['genji', '7:42 to 7:55. Behind me, by the bench, somebody was patting snow. Pat, pat, pat. I did not turn round. A man with a fish head in his hand does not call out.', '7時42分から55分まで。うしろの縁台のほうで、だれかが雪をたたいてた。ぺた、ぺた、とな。ふり向かなかった。魚の頭を持った男は、声なんぞかけねえ。', '七点四十二到五十五分。背后长凳那头有人在拍雪，啪、啪、啪。我没回头。手里攥着鱼头的人，是不会跟人打招呼的。'],
      ['genji', 'Yard door is open. Go and look. And you have seen no cat.', '裏の戸は開いてる。見てこい。猫は見なかったことにしろ。', '后院的门开着，自己去看。还有，你没见过什么猫。'],
      ['', 'You can go to the back yard now.', '裏庭へ出られるようになった。', '现在可以去后院了。']] },
    { id: 'x_ishi', strikes: 's_ishi', by: ['rubbing'], gives: ['s_ishi2'], talk: [
      ['me', 'You never touched it. Yet here are the letters from the inside of the bell, in your own pocket book.', '触れていないとおっしゃる。けれど、あなたの手帳に鈴の内側の文字があります。', '您说没碰过。可您的手册里，有铃内侧的字。'],
      ['ishimori*', 'Ah. How very... thorough of you.', 'これは……また、ずいぶんと丁寧なお仕事で。', '啊。阁下真是……细致入微。'],
      ['ishimori', 'Before dinner, then. For one minute. One must know what one is buying. There is a contract on the desk; the ink is older than my embarrassment.', 'では、夕食前に一分ほど。買う品は確かめませんと。証文は帳場にございます。わたくしの恥よりは、古いインクで。', '那么，晚饭前，仅一分钟。买东西总得验货。字据就在柜台上，墨迹可比鄙人的窘态要早。'],
      ['ishimori', 'The clapper is riveted in. One step with it and it wakes the valley. My trunk? Please, open it: shirts, and a vacant place for tomorrow.', '舌は鋲留めでした。一歩歩けば谷じゅうが目を覚まします。鞄？どうぞお開けを。シャツと、あすのための空きだけです。', '铃舌是铆死的，走一步就能吵醒整个山谷。箱子？请便。只有衬衫，和一块为明天留的空位。']] },
    { id: 'x_nao', strikes: 's_nao', by: ['s_note'], gives: ['s_nao2'], talk: [
      ['me', 'At 7:46 you felt a bare hook. At 7:46 Mr. Ishimori heard the bell. It cannot have been both.', '7時46分、あなたは空の鉤にさわった。同じ7時46分、石森さんは鈴の音を聞いた。両方は、ありえません。', '七点四十六分，你摸到的是空钩子。同样是七点四十六分，石森先生听见了铃声。这两件事不能都是真的。'],
      ['nao*', 'Oh no. I\'m so bad at this.', 'ああもう。わたし、こういうのほんとにだめで。', '完了。我真的不会撒谎。'],
      ['nao*', 'It was there! I bumped it, it went ting, and I held it till it was quiet. Then I sat with Mr. Ishimori. When the lamps came... there was a stool under the hook. All wet.', '鈴、ありました！ぶつかって、ちりんって鳴って、止まるまで押さえてました。それから石森さんのところに。明かりがついたら……鉤の下に踏み台があって。びしょびしょで。', '铃在的！我撞上了，叮的一声，我捂到它不响为止。后来我就坐到石森先生那边。等灯亮了……钩子下面有张凳子，湿漉漉的。'],
      ['nao*', 'I put it back in the library before anyone could see. Because I thought... no. I won\'t say what I thought.', 'だれかに見られる前に、書庫に戻しました。だって、もしかしてって……ううん。それは言いません。', '我趁没人看见，把它搬回了书房。因为我想……不，我想什么我不说。']] },
    { id: 'x_taichi', strikes: 's_taichi', by: ['mittens'], gives: ['s_taichi2'], talk: [
      ['me', 'Not outside, not one time. Then who has been wearing your mittens, Taichi? They are still dripping.', '一回も外に出てないんだね。じゃあ、太一くんの手袋はだれがはめたのかな。まだぽたぽたいってるよ。', '一次也没出去过。那么太一，是谁戴了你的手套呢？还在滴水哦。'],
      ['taichi*', '...', '……', '……'],
      ['taichi*', 'Okay, I was outside. But only to make a rabbit! In the dark. A normal rabbit.', 'わかった、外に出たよ。でも、うさぎを作っただけ！暗いときに。ふつうのうさぎ。', '好吧，我出去过。可我只是去堆兔子！黑着灯的时候。就是普通的兔子。'],
      ['taichi', 'Is it a lie if you only leave something out?', 'ちょっと言わないだけでも、うそになる？', '要是只是少说了一点点，也算撒谎吗？']] },
  ],
  sentence: ['{0} silenced the bell with {1} and hid it in {2}.', '{0}が、{1}鈴の音を消し、{2}に隠した。', '{0}用{1}让铃发不出声音，然后把它藏在了{2}。'],
  slots: [
    { ask: ['Who?', 'だれが？', '是谁？'], right: 'taichi', options: [
      { id: 'tomi', name: ['Tomi', 'とみ', '阿富'], no: ['Whoever it was climbed a stool. Tomi\'s knee climbs nothing.', '踏み台に上がった人だ。とみのひざでは無理だ。', '那个人踩过凳子。阿富的膝盖上不去。'] },
      { id: 'genji', name: ['Genji', '源治', '源治'], no: ['Genji was with the cat, and heard someone else at work behind him.', '源治は猫のところにいて、うしろで働く別のだれかの音を聞いている。', '源治在喂猫，还听见背后有另一个人在忙。'] },
      { id: 'nao', name: ['Nao', 'なお', '奈绪'], no: ['Nao hangs the bell without a stool, and from 7:47 she sat with Mr. Ishimori.', 'なおなら踏み台はいらない。それに7時47分からは石森と一緒だった。', '奈绪挂铃不用凳子，而且七点四十七分起她和石森在一起。'] },
      { id: 'ishimori', name: ['Mr. Ishimori', '石森', '石森'], no: ['The bell would have been his in the morning, and Nao sat beside him from 7:47.', '朝になれば鈴は彼のものだった。それに7時47分からは、なおがそばにいた。', '到了早上铃就是他的了，而且七点四十七分起奈绪就在他身边。'] },
      { id: 'minase', name: ['Ms. Minase', '水瀬', '水濑'], no: ['At one metre seventy she needs no stool to reach the hook.', '身長170センチの彼女に、踏み台はいらない。', '她一米七，够那个钩子不需要凳子。'] },
      { id: 'dobashi', name: ['Mr. Dobashi', '土橋', '土桥'], no: ['He is taller than the hook, and his hands were full of custard.', '鉤より背が高いし、両手はプリンでふさがっていた。', '他比钩子还高，而且手里正忙着吃布丁。'] },
      { id: 'taichi', name: ['Taichi', '太一', '太一'] }] },
    { ask: ['With what?', '何を使って？', '用什么？'], right: 'snow', options: [
      { id: 'towel', name: ['a towel', 'タオルを巻いて', '毛巾'], no: ['A towel leaves no puddle of ice-cold water.', 'タオルなら、氷のように冷たい水たまりは残らない。', '用毛巾的话，不会留下一摊冰冷的水。'] },
      { id: 'snow', name: ['a filling of snow', '雪をつめて', '塞满的雪'] },
      { id: 'clapper', name: ['pliers on the clapper', '舌をはずして', '拆铃舌的办法'], no: ['The clapper is riveted in. Mr. Ishimori has held it.', '舌は鋲留めだ。石森が手に取って確かめている。', '铃舌是铆死的，石森亲手验过。'] },
      { id: 'wax', name: ['candle wax', 'ろうを流して', '蜡'], no: ['Wax does not turn into a puddle of clear, cold water.', 'ろうは、澄んだ冷たい水たまりにはならない。', '蜡不会化成一摊又清又冷的水。'] }] },
    { ask: ['Hidden where?', 'どこに？', '藏在哪里？'], right: 'rabbit', options: [
      { id: 'chest', name: ['the rice chest', '米びつの中', '米箱里'], no: ['The rice is smooth and dated this morning.', '米は平らで、日付も今朝のままだ。', '米面平平整整，还是今早的日期。'] },
      { id: 'trunk', name: ['Mr. Ishimori\'s trunk', '石森の鞄の中', '石森的箱子里'], no: ['He opened it for you: shirts and an empty place.', '開けて見せてくれた。シャツと空きだけだった。', '他打开给你看过，只有衬衫和一块空位。'] },
      { id: 'cupboard', name: ['the lamp cupboard', 'ランプ戸棚の中', '灯柜里'], no: ['Tomi stood in front of it the whole time.', 'とみがずっとその前に立っていた。', '阿富一直站在它跟前。'] },
      { id: 'rabbit', name: ['the snow rabbit', '雪うさぎの中', '雪兔子里'] }] },
  ],
  must: ['stool', 'hollow', 'rabbit', 'photo'],
  finale: { from: 5, room: 'hall', pics: [['stand', 0, -110, 300], ['bell', 0, -14, 148]] },
  end: [
    ['me', 'It was packed with snow. A bell full of snow cannot ring. And in the yard sits a rabbit that was not there at 7:15, and that is far too fat.', '雪をつめたんです。雪でいっぱいの鈴は鳴りません。そして裏庭には、7時15分にはいなかった、やけに太ったうさぎがいる。', '里面塞满了雪。装满雪的铃是响不了的。而后院里有一只七点十五分还不在、胖得过分的兔子。'],
    ['taichi*', 'I only wanted to keep it till Mr. Ishimori goes home. If the bell is gone and it snows, who tells people where we are?', '石森さんが帰るまで、かくしておきたかっただけ。鈴がなくて雪がふったら、だれが「ここだよ」って言うの？', '我只是想藏到石森先生回家为止。铃没了，又下雪，谁来告诉大家“我们在这儿”呢？'],
    ['tomi*', '...With these hands. In the dark. And carried the stool, too.', '……この手でやったのかい。暗い中で、踏み台まで運んで。', '……就用这双手。摸着黑，还搬了凳子。'],
    ['tomi', 'Two hundred and seven. That mistake is mine, not Nao\'s. I should have asked you.', '二百七つ目。これはなおじゃない、あたしの失敗だ。おまえに聞くべきだった。', '第二百零七个错。这个不是奈绪的，是我的。我该先问问你。'],
    ['ishimori', 'I find I am in no hurry about nine o\'clock. The snow does not seem to be, either.', '九時の件、わたくしは急ぎません。雪のほうも、急いではいないようですし。', '九点的事，鄙人并不着急。看样子，雪也不着急。'],
    ['', 'The bell goes back on its hook. Drop by drop, it finds its voice again.', '鈴は鉤に戻された。ひとしずくごとに、声を取りもどしていく。', '铃重新挂回钩子上。一滴一滴地，它的声音慢慢回来了。'],
    ['', 'Only one thing does not leave you alone. Ms. Minase said "19:44 to 19:55". The light failed at 19:40. Nobody has asked her about the four minutes.', '一つだけ、気になることがある。水瀬は「19時44分から」と言った。停電は19時40分。その4分のことは、だれもたずねていない。', '只有一件事让你放不下。水濑说的是“19点44分到55分”，可停电是19点40分。那四分钟，没有人问过她。'],
  ],
};
