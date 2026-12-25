// The Red Pencil, the three cases in the order in which they are read: people, findings, questions, false sentences, ends.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files. A case is handed out when the one before
// it is solved. check-cases.mjs proves every case. A new case is one more block here and one more name in the list at the end.
import type { Card, Case, Topic } from '../types';

// Case 1, the bell that did not ring: everything that can stand in the notebook.

const bellCards: Card[] = [
  // ── findings ──
  { id: 'stand', kind: 'find', room: 'hall', x: 185, y: -70, size: 190, name: ['The empty stand', '空っぽの鈴かけ', '空空的铃架'],
    text: ['The hook hangs higher than most people can comfortably reach. On the floor beneath it: a little puddle of clear, cold water. The ceiling is dry.', '鉤はかなり高いところにある。その真下の床に、小さな水たまり。澄んだ冷たい水だ。天井はぬれていない。', '挂钩相当高。正下方的地板上有一小摊水，又清又冷。天花板是干的。'],
    look: [['', 'The stand is empty. Your sleeve gets wet: there is a small puddle right under the hook, ice cold. You look up. The ceiling is dry.', '鈴かけは空だ。袖がぬれた。鉤の真下に小さな水たまりがある。氷のように冷たい。見上げても、天井は乾いている。', '铃架空了。你的袖口湿了：挂钩正下方有一小摊水，冰冷冰冷。你抬头看，天花板是干的。']] },
  { id: 'pot', kind: 'find', room: 'kitchen', x: -210, y: 22, size: 150, name: ['The burnt soup', 'こげた汁', '烧糊的汤'],
    text: ['The bottom of the soup pot is burnt black. Nobody stirred it for ten minutes at least.', '汁の鍋は底がまっ黒にこげている。少なくとも10分は、だれもかきまぜていない。', '汤锅底烧得漆黑，至少有十分钟没有人搅过。'],
    look: [['', 'A thick smell. You push the ladle down and feel a crust. Soup only does that when it is left alone for ten minutes or more.', 'きつい匂い。おたまを入れると、底に固いものが当たる。10分以上ほうっておかないと、こうはならない。', '一股糊味。勺子伸下去，碰到一层硬壳。要放着不管十分钟以上，汤才会变成这样。']] },
  { id: 'pudding', kind: 'find', room: 'kitchen', x: 200, y: -38, size: 125, name: ['An empty custard cup', '空のプリンの器', '空了的布丁杯'],
    text: ['Six custards were made for breakfast. One cup is licked clean, still cold from the shelf. Beside it lies a white driving glove.', '朝食用のプリンが六つ。一つだけ、きれいになめてある。器はまだ冷たい。横に白い運転手袋が片方。', '早餐用的布丁共六个，有一个被吃得干干净净，杯子还是凉的。旁边落着一只白色的驾驶手套。'],
    look: [['', 'Six cups in a row, one of them licked clean and still cold. Next to it somebody has left a white cotton glove, the kind worn at a steering wheel.', '器が六つならんでいる。一つはきれいに空で、まだ冷たい。となりに白い木綿の手袋。ハンドルを握る人のものだ。', '一排六个杯子，其中一个舔得干干净净，还凉着。旁边落了一只白棉手套，是握方向盘的人戴的那种。']] },
  { id: 'chest', kind: 'find', room: 'kitchen', x: 250, y: -260, size: 150, name: ['The rice chest', '米びつ', '米箱'],
    text: ['The rice chest is full to the brim and smoothed flat with a board. The date on the lid is this morning\'s. Nothing has been pushed into it.', '米びつは口まで米が入り、板で平らにならしてある。ふたの日付は今朝。何かを押しこんだ跡はない。', '米箱装得满满的，用木板刮得平平整整，箱盖上是今早的日期。没有塞过东西的痕迹。'],
    look: [['', 'Big enough for a bell. But the rice is smooth as a lake, and there is a date chalked on the lid: this morning.', '鈴が入る大きさだ。けれど米の表面は湖のように平らで、ふたには今朝の日付がチョークで書いてある。', '放得下一只铃。可是米面平得像湖水，箱盖上用粉笔写着今天早上的日期。']] },
  { id: 'mittens', kind: 'find', room: 'hearth', x: -255, y: 60, size: 110, name: ['Small wet mittens', 'ぬれた小さな手袋', '湿透的小手套'],
    text: ['Taichi\'s mittens on the drying rack, soaking wet. They were outside in the snow a short while ago. They smell of brass.', '干し棚に太一の手袋。ぐっしょりぬれている。ついさっきまで外の雪の中にあったのだ。真鍮の匂いがする。', '烘架上挂着太一的手套，湿透了，不久前还在外面的雪里。闻起来有黄铜味。'],
    look: [['', 'Among the big socks hang two small mittens with a T sewn on. They still drip. You sniff at them: wool, snow, and something like old coins.', '大きな靴下にまじって、「太」と縫いとりのある小さな手袋が二つ。まだ水がたれている。毛糸と、雪と、古い小銭のような匂い。', '一堆大袜子中间挂着两只小手套，绣着一个“太”字，还在滴水。你闻了闻：毛线、雪，还有一点旧硬币的味道。']] },
  { id: 'rubbing', kind: 'find', room: 'hearth', x: 270, y: 20, size: 115, name: ['A pencil rubbing', '鈴の拓本', '铅笔拓片'],
    text: ['A page in Mr. Ishimori\'s pocket book: a rubbing of the letters on the INSIDE of the bell. One must reach in with the whole hand to take it.', '石森さんの手帳に、鈴の「内側」の文字を写した拓本。手をすっぽり入れなければ取れない。', '石森先生的手册里有一页拓片，拓的是铃“内侧”的字。要把整只手伸进去才拓得下来。'],
    look: [['', 'A pocket book lies open next to the cushion. Pencil shading, and in it, in reverse, old letters running round in a ring. That is the inside of the bell.', '座布団のわきに手帳が開いている。えんぴつの影の中に、輪になった古い文字。鈴の内側だ。', '坐垫旁摊着一本手册。铅笔的阴影里浮出一圈旧字，绕成一个环。那是铃的内侧。']] },
  { id: 'stool', kind: 'find', room: 'library', x: 225, y: -240, size: 150, name: ['The library stool', '書庫の踏み台', '书房的踏脚凳'],
    text: ['The stool\'s four feet have left wet rings on a dry floor. Someone who could not reach high enough has used it, somewhere wet, just now.', '踏み台の四本の足が、乾いた床に丸いぬれ跡をつけている。背の届かないだれかが、ついさっき、ぬれた場所で使ったのだ。', '凳子的四只脚在干地板上印出四个湿圈。有个够不着高处的人，刚才在有水的地方用过它。'],
    look: [['', 'You move the stool aside. Under it, four wet rings. The rest of the floor is dry. Someone who needed to reach high had this stool, and not here.', '踏み台をどかすと、ぬれた丸が四つ。ほかの床は乾いている。背の届かないだれかが、ここではない場所で使ったのだ。', '你把凳子挪开，下面是四个湿圈，别处的地板都是干的。有个够不着的人用过它，而且不是在这儿用的。']] },
  { id: 'contract', kind: 'find', room: 'hall', x: -285, y: 20, size: 100, need: ['x_ishi'], name: ['The contract', '売り渡しの証文', '转让字据'],
    text: ['"The bell goes to Mr. S. Ishimori tomorrow at nine." Signed by Tomi Kasai. It has lain on the desk since the afternoon, open for all to read.', '「鈴は明朝九時、石森清一郎氏に渡す」。葛西とみの署名。昼すぎから帳場に、だれでも読めるように置いてあった。', '“铃于明早九点交予石森清一郎先生。”署名葛西富。这张纸从下午起就摊在柜台上，谁都看得到。'],
    look: [['', 'A sheet under the paperweight. Tomorrow at nine the bell would have belonged to Mr. Ishimori. In one corner a drop of cocoa has dried.', '文鎮の下の一枚。あすの朝九時、鈴は石森さんのものになるはずだった。すみに、ココアのしみが乾いている。', '镇纸下压着一张纸。明早九点，铃就归石森先生了。纸角有一滴干了的可可。']] },
  { id: 'hollow', kind: 'find', room: 'yard', x: -240, y: -130, size: 150, name: ['A hollow in the snow', '雪のくぼみ', '雪里的坑'],
    text: ['On the low bench by the side door someone has dug out snow with both hands, about a potful.', '脇戸のそばの低い縁台から、だれかが両手で雪をすくい取っている。鍋一杯ほど。', '侧门边的矮长凳上，有人用双手挖走了一大捧雪，大约一锅。'],
    look: [['', 'The snow on the bench is smooth, except for one place: scooped out, handful by handful. You could fill a pot with what is missing.', '縁台の雪はなめらかだ。一か所だけ、ひとすくいずつ削られている。なくなった分で鍋がいっぱいになる。', '长凳上的雪很平整，只有一处被一捧一捧挖走了。少掉的雪能装满一口锅。']] },
  { id: 'rabbit', kind: 'find', room: 'yard', x: 170, y: -120, size: 200, name: ['The snow rabbit', '雪うさぎ', '雪兔子'],
    text: ['A snow rabbit, unusually fat, about as big as a cooking pot. Red berries for eyes. It looks at the side door.', '雪うさぎ。やけに太っていて、鍋ほどの大きさがある。目は赤い実。脇戸のほうを見ている。', '一只雪兔子，胖得出奇，有一口锅那么大。眼睛是红果子，正望着侧门。'],
    look: [['', 'Someone has made a snow rabbit, with leaves for ears. It is a very fat rabbit. You decide not to ask it anything yet.', '葉っぱの耳をつけた雪うさぎ。ずいぶん太っている。今はまだ、何もきかないでおく。', '有人堆了一只雪兔子，用叶子当耳朵。真是一只很胖的兔子。你决定暂时先不问它。']] },
  // ── handed over in a talk ──
  { id: 'photo', kind: 'find', name: ['Photograph, 19:15', '19時15分の写真', '19点15分的照片'],
    text: ['The yard from above, 19:15, taken by Ms. Minase. The bench, smooth snow, the wood pile. No rabbit anywhere.', '水瀬さんが19時15分に上から撮った裏庭。縁台、なめらかな雪、薪の山。うさぎはどこにもいない。', '水濑小姐19点15分从楼上拍的后院。长凳、平整的雪、柴堆。哪儿都没有兔子。'] },
  // ── sentences ──
  { id: 's_tomi', kind: 'say', who: 'tomi', name: ['The last look', '最後に見たとき', '最后一眼'],
    text: ['"7:40, the light failed. I was at the desk, the bell on its hook. I went to the library and filled lamps. 7:55 I came back. Hook, no bell."', '「7時40分に停電。あたしは帳場、鈴は鉤の上。書庫へ行ってランプに油をさした。7時55分に戻ったら、鉤だけだった」', '“七点四十分停电，我在柜台，铃在钩子上。我去书房给油灯灌油。七点五十五分回来，只剩钩子。”'] },
  { id: 's_knee', kind: 'say', who: 'tomi', name: ['The knee', 'ひざの具合', '膝盖'],
    text: ['"My knee has not climbed anything higher than a doorstep since spring. Nao hangs the bell and changes the bulbs. She needs no stool."', '「春からこのひざは、敷居より高いものに上がっちゃいない。鈴をかけるのも電球もなおの仕事。あの子は踏み台もいらない」', '“开春以来，我这膝盖没上过比门槛更高的东西。挂铃、换灯泡都是奈绪的事，她连凳子都用不着。”'] },
  { id: 's_cupboard', kind: 'say', who: 'tomi', name: ['The lamp cupboard', 'ランプ戸棚', '灯柜'],
    text: ['"The lamp cupboard? I stood in front of it with a match from 7:41 to 7:55 and emptied it myself. Nine lamps. Now it holds nine rings of dust."', '「ランプ戸棚？7時41分から55分まで、マッチを片手にその前にいた。九つ全部あたしが出したよ。今は埃の輪が九つあるだけさ」', '“灯柜？七点四十一分到五十五分，我划着火柴就站在它跟前，九盏灯是我亲手拿出来的。现在里头只剩九个灰圈。”'] },
  { id: 's_dobashi', kind: 'say', who: 'dobashi', name: ['By the hearth', '囲炉裏ばたで', '火炉边'],
    text: ['"All through the dark I sat right here by the hearth. Did not leave my seat once. Company rule: remain seated until the vehicle has stopped."', '「暗いあいだ、ずっとこの囲炉裏ばたです。一度も席を立っておりません。停車するまでお立ちにならないでください、ってね」', '“停电那会儿我一直坐在火炉边，一次也没离开座位。公司规定嘛：车辆停稳前请勿起立。”'] },
  { id: 's_dobashi2', kind: 'say', who: 'dobashi', name: ['In the kitchen', '台所で', '在厨房'],
    text: ['"7:44 to 7:55 I was in the kitchen, with one custard. The pot was bubbling all alone. No cook, no ladle moving."', '「7時44分から55分まで台所におりました。プリン一つと。鍋がひとりでぐつぐついってましたよ。源さんはいなかった」', '“七点四十四到五十五分我在厨房，跟一个布丁在一起。锅自己在那儿咕嘟，没有厨师，也没人搅。”'] },
  { id: 's_genji', kind: 'say', who: 'genji', name: ['At the pot', '鍋の前', '锅前'],
    text: ['"Dark or not, soup is soup. I stood at that pot and stirred from the first minute to the last. Never put the ladle down."', '「暗かろうが汁は汁だ。はじめからしまいまで、鍋の前でかきまぜてた。おたまは一度も置いてねえ」', '“黑不黑，汤总是汤。我从头到尾站在锅前搅着，勺子一次没放下过。”'] },
  { id: 's_genji2', kind: 'say', who: 'genji', name: ['At the wood pile', '薪のところで', '柴堆边'],
    text: ['"7:42 to 7:55 I was at the wood pile, feeding the cat. Behind me, over by the bench, somebody was patting snow. Pat, pat, pat. I did not turn round."', '「7時42分から55分まで、薪のとこで猫に飯をやってた。うしろの縁台のほうで、だれかが雪をたたいてた。ぺた、ぺた、とな。ふり向かなかったがな」', '“七点四十二到五十五分，我在柴堆那边喂猫。背后长凳那头有人在拍雪，啪、啪、啪。我没回头。”'] },
  { id: 's_nao', kind: 'say', who: 'nao', name: ['The bare hook', '空の鉤', '空钩子'],
    text: ['"I came down at 7:46, along the wall, feeling my way with my hand. The bell was already gone then! I felt just the hook."', '「7時46分に下りてきて、壁をさわりながら歩いて……そのとき鈴はもうなかったです！鉤だけ、さわりました」', '“我七点四十六分下楼，摸着墙走……那时候铃已经不在了！我只摸到钩子。”'] },
  { id: 's_nao2', kind: 'say', who: 'nao', name: ['What really happened', 'ほんとうは', '其实是这样'],
    text: ['"At 7:46 the bell was there, I bumped it. From 7:47 I sat with Mr. Ishimori. When the lamps came there was a stool under the hook, all wet. I carried it back to the library."', '「7時46分、鈴はありました。ぶつかったんです。47分からは石森さんと一緒でした。明かりがついたら鉤の下に踏み台が、びしょびしょで。わたしが書庫に戻しました」', '“七点四十六分铃还在，我撞到了。四十七分起我和石森先生在一起。灯亮以后，钩子下面有张湿漉漉的凳子，是我搬回书房的。”'] },
  { id: 's_note', kind: 'say', who: 'ishimori', name: ['One soft note', 'かすかな音', '一声轻响'],
    text: ['"At 7:46 by my repeating watch, the bell gave one soft note, as if a sleeve had brushed it. It was on its hook then, beyond all doubt."', '「わたくしの時打ち時計で7時46分、鈴がひとつ、かすかに鳴りました。袖でも触れたように。その時、鈴は確かに鉤にございました」', '“按鄙人的报时怀表，七点四十六分，铃轻轻响了一声，像是被衣袖拂到。那时它千真万确还挂在钩上。”'] },
  { id: 's_ishi', kind: 'say', who: 'ishimori', name: ['From this cushion only', '座布団から', '只在垫子上'],
    text: ['"I have admired the bell from this cushion only. I have not laid a finger on it, my dear proofreader. One does not."', '「この座布団から拝見しただけでございます。指一本触れてはおりません。そういうことは、いたさぬものです」', '“鄙人只是坐在这垫子上远远欣赏，一根手指也没碰过。那样做未免失礼。”'] },
  { id: 's_ishi2', kind: 'say', who: 'ishimori', name: ['A loud bell', 'よく鳴る鈴', '很响的铃'],
    text: ['"I held it before dinner. The clapper is riveted in; one step with it and it wakes the valley. My trunk? Please, open it: shirts, and a vacant place for tomorrow."', '「夕食前に手に取りました。舌は鋲留め、一歩歩けば谷じゅうが目を覚まします。鞄？どうぞお開けを。シャツと、あすのための空きだけです」', '“晚饭前鄙人捧过它。铃舌是铆死的，走一步就能吵醒整个山谷。箱子？请便。只有衬衫，和一块为明天留的空位。”'] },
  { id: 's_minase', kind: 'say', who: 'minase', name: ['Her log', '記録', '记录'],
    text: ['"19:44 to 19:55, my room. Changing film. Darkness is useful for that."', '「19時44分から55分、自室。フィルム交換。暗いほうが都合がいい」', '“19点44分到55分，自己房间。换胶卷。黑一点正好。”'] },
  { id: 's_taichi', kind: 'say', who: 'taichi', name: ['In bed', 'ふとんの中', '在被窝里'],
    text: ['"I was in bed since half past seven. And I didn\'t go outside today, not even one time. Grandma said no."', '「7時半からふとんにいたよ。それに、きょうは一回も外に出てない。ばあちゃんがだめって言ったから」', '“我七点半就在被窝里了。而且我今天一次也没有出去过，奶奶说不行。”'] },
  { id: 's_taichi2', kind: 'say', who: 'taichi', name: ['Only a rabbit', 'うさぎだけ', '只是兔子'],
    text: ['"Okay, I was outside. But only to make a rabbit. In the dark. A normal rabbit!"', '「わかった、外に出たよ。でも、うさぎを作っただけ。暗いときに。ふつうのうさぎだよ！」', '“好吧，我出去过。可我只是去堆兔子，黑着灯的时候。就是普通的兔子！”'] },
];

// Case 1, the bell that did not ring: what can be asked, and what everybody answers.

const bellTopics: Topic[] = [
  // ── Tomi: short, dry, counts everything ──
  { id: 't1_night', who: 'tomi', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_tomi'], says: [
    ['tomi', '7:40, the light failed. I was at the desk, the bell on its hook. I went to the library and filled lamps.', '7時40分に停電。あたしは帳場、鈴は鉤の上。書庫へ行ってランプに油をさした。', '七点四十分停电。我在柜台，铃在钩子上。我去书房给油灯灌油。'],
    ['tomi', '7:55 I came back with the first lamp. Hook. No bell. I have looked at that hook for fifty years; I know what it looks like with a bell.', '7時55分に一つ目を持って戻った。鉤だけだった。五十年見てきた鉤だ。鈴のあるなしくらい、わかる。', '七点五十五分，我端着第一盏灯回来，只剩钩子。那钩子我看了五十年，有铃没铃我分得清。']] },
  { id: 't1_bell', who: 'tomi', ask: ['What is a snow bell?', '「雪鈴」とは', '“雪铃”是什么'], says: [
    ['tomi', 'When snow hides the road, somebody rings it at the door. People out there walk toward the sound. That is all it does.', '雪で道が消えたら、戸口で鳴らす。外の人は音のほうへ歩く。それだけの道具だよ。', '雪把路盖住的时候，就在门口摇它。外头的人朝着声音走。它就干这一件事。'],
    ['tomi', 'It has brought in forty-three people. The last ones, twenty-nine years ago. Now there are telephones.', '四十三人、連れてきた。最後は二十九年前。今は電話があるからね。', '它领回来过四十三个人。最后一次是二十九年前。现在有电话了。']] },
  { id: 't1_who', who: 'tomi', need: ['stand'], ask: ['The hook is high', '鉤が高いですね', '钩子真高'], gives: ['s_knee'], says: [
    ['tomi', 'My husband was a tall man. He hung it for himself.', 'うちの人は背が高かった。自分に合わせて掛けたのさ。', '我那口子个子高，照着自己的身量钉的。'],
    ['tomi', 'My knee has not climbed anything higher than a doorstep since spring. Nao hangs the bell and changes the bulbs. She needs no stool.', '春からこのひざは、敷居より高いものに上がっちゃいない。鈴をかけるのも電球もなおの仕事。あの子は踏み台もいらない。', '开春以来，我这膝盖没上过比门槛更高的东西。挂铃、换灯泡都是奈绪的事，她连凳子都用不着。']] },
  { id: 't1_cup', who: 'tomi', need: ['t1_night'], ask: ['Could it be in the lamp cupboard?', 'ランプ戸棚の中では？', '会不会在灯柜里？'], gives: ['s_cupboard'], says: [
    ['tomi', 'I stood in front of it with a match from 7:41 to 7:55 and emptied it myself. Nine lamps. Now it holds nine rings of dust.', '7時41分から55分まで、マッチを片手にその前にいたよ。九つ全部あたしが出した。今は埃の輪が九つあるだけさ。', '七点四十一分到五十五分，我划着火柴就站在它跟前，九盏灯是我亲手拿出来的。现在里头只剩九个灰圈。']] },
  { id: 't1_sell', who: 'tomi', need: ['contract'], ask: ['You were going to sell it', '売るつもりだったんですね', '您本来要卖掉它'], says: [
    ['tomi*', 'The roof wants doing. A roof keeps out more snow than a bell does.', '屋根を直さなきゃならない。雪をよけるなら、鈴より屋根だ。', '屋顶该修了。要挡雪，屋顶比铃管用。'],
    ['tomi', 'I told nobody. I only left the paper on the desk, where anyone can count the zeros.', 'だれにも言っちゃいないよ。帳場に置いといただけさ。ゼロの数くらい、だれでも数えられる。', '我谁也没告诉。只是把纸放在柜台上，有几个零谁都数得出来。']] },
  // ── Genji: gruff, everything is food ──
  { id: 'g1_night', who: 'genji', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_genji'], says: [
    ['genji', 'What about them? Twenty-nine years I have stood at this stove. Dark or not, soup is soup.', 'それがどうした。このかまどの前に二十九年だ。暗かろうが汁は汁だ。', '那又怎么样？我在这口灶前站了二十九年。黑不黑，汤总是汤。'],
    ['genji', 'I stirred from the first minute to the last. Never put the ladle down. Write that in your little book.', 'はじめからしまいまでかきまぜてた。おたまは一度も置いてねえ。その手帳に書いとけ。', '我从头搅到尾，勺子一次没放下过。写进你那小本子里去。']] },
  { id: 'g1_bell', who: 'genji', ask: ['The snow bell', '雪鈴のこと', '说说雪铃'], says: [
    ['genji', 'Loud thing. You move it, it shouts. Like a lid on a boiling pot.', 'やかましいやつだ。動かしゃ騒ぐ。煮立った鍋のふたみてえなもんだ。', '吵死人的东西。一动就叫，跟滚锅上的盖子似的。'],
    ['genji', '...It has a good voice, though. In a storm. Don\'t write that down.', '……まあ、声はいい。吹雪の晩はな。そこは書くな。', '……不过声音是好的。在暴风雪里。这句别写。']] },
  { id: 'g1_pudding', who: 'genji', need: ['pudding'], ask: ['A custard is missing', 'プリンが一つ足りません', '少了一个布丁'], says: [
    ['genji', 'Six for breakfast. Five now. If I find him, he peels potatoes until the thaw.', '朝の分が六つ。今は五つ。見つけたら雪どけまで芋の皮むきだ。', '早饭六个，现在五个。让我逮着，罚他削土豆削到化雪。'],
    ['genji', 'It was not the boy. The boy asks first, and then he asks again.', '坊主じゃねえぞ。あいつは先に聞く。で、もう一回聞く。', '不是那小子。那小子会先问一声，问完再问一遍。']] },
  { id: 'g1_cat', who: 'genji', need: ['x_genji'], ask: ['The cat', '猫のこと', '那只猫'], says: [
    ['genji*', 'Grey one. Half an ear gone. Came with the first snow. The old lady says no animals.', '灰色のやつだ。耳が半分ねえ。初雪の日に来た。おかみは生き物はだめだと言うからな。', '灰的，缺半只耳朵，下头场雪那天来的。老板娘说不许养活物。'],
    ['genji', 'It gets the fish heads. Nobody wants the fish heads. So it is not feeding. It is tidying up.', '食わせてんのは魚の頭だ。だれも食わねえところだ。だから餌じゃねえ。片づけだ。', '给它的是鱼头，鱼头没人要。所以这不叫喂，叫收拾。']] },
  // ── Dobashi: speaks like his own bus announcements ──
  { id: 'd1_night', who: 'dobashi', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_dobashi'], says: [
    ['dobashi', 'Good evening, and thank you for travelling with us! All through the dark I sat right here by the hearth.', 'ご乗車ありがとうございます！暗いあいだは、ずっとこの囲炉裏ばたですよ。', '晚上好，感谢您的乘坐！停电那会儿我一直坐在这火炉边。'],
    ['dobashi', 'Did not leave my seat once. Company rule: remain seated until the vehicle has stopped.', '一度も席を立っておりません。停車するまでお立ちにならないでください、ってね。', '一次也没离开座位。公司规定嘛：车辆停稳前请勿起立。']] },
  { id: 'd1_bus', who: 'dobashi', ask: ['Your bus', 'バスのこと', '您的巴士'], says: [
    ['dobashi', 'Number 4, asleep under a metre of snow. Twenty-two seats, one good heater, and me.', '4号車は雪の下でおやすみ中です。座席二十二、よく効くヒーター一つ、それにわたし。', '四号车，在一米深的雪底下睡觉呢。二十二个座位，一台好暖气，外加一个我。'],
    ['dobashi', 'Next stop: spring. Please have your tickets ready.', '次は、春。春でございます。乗車券のご用意をお願いします。', '下一站，春天。请各位准备好车票。']] },
  { id: 'd1_child', who: 'dobashi', need: ['mittens'], ask: ['Those mittens over there', 'あそこの手袋', '那边的手套'], says: [
    ['dobashi', 'Not mine. I would get two fingers in, if they were polite fingers.', 'わたしのではないですね。お行儀のいい指なら、二本くらいは入りますが。', '不是我的。我顶多塞进去两根手指头，还得是客气的手指头。'],
    ['dobashi', 'There is only one passenger on child fare in this house.', 'この宿で小児運賃のお客さまは、お一人だけですよ。', '这屋里买儿童票的乘客，可只有一位。']] },
  { id: 'd1_rail', who: 'dobashi', need: ['x_dobashi'], ask: ['How tall are you?', '背が高いですね', '您个子真高'], says: [
    ['dobashi', 'One metre eighty-four. I bow to every luggage rack in this prefecture. Stools? I have never had the pleasure.', '1メートル84。県内の網棚には全部おじぎしてます。踏み台？お世話になったことがありませんねえ。', '一米八四。全县的行李架我都鞠过躬。凳子？从来没那个福气用上。']] },
  // ── Nao: fast, corrects herself, cannot lie ──
  { id: 'n1_night', who: 'nao', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_nao'], says: [
    ['nao', 'I was upstairs with the bedding, no wait, first the hot-water bottles, then the bedding, and then, dark!', '二階でおふとんを、あ、ちがう、先に湯たんぽで、それからおふとんで、そしたら、まっ暗で！', '我在楼上铺被子，啊不对，先是汤婆子，然后被子，然后，啪，全黑了！'],
    ['nao', 'I came down at 7:46, along the wall, feeling with my hand. The bell was already gone then! I felt just the hook. ...That\'s all. Really.', '7時46分に下りてきて、壁をさわりながら歩いて……鈴はもうなかったです！鉤だけ、さわりました。……それだけです。ほんとに。', '我七点四十六分下楼，摸着墙走……那时候铃已经不在了！我只摸到钩子。……就这些。真的。']] },
  { id: 'n1_house', who: 'nao', ask: ['Working at the inn', '宿の仕事', '在旅馆干活'], says: [
    ['nao', 'I\'m saving up for university. For the second year. Mrs. Kasai counts my mistakes. She\'s at two hundred and six!', '浪人中なんです。えっと、二年目です。おかみさん、わたしの失敗を数えてるんですよ。今、二百六！', '我在准备重考大学。呃，第二年了。老板娘在数我犯的错，已经二百零六个了！'],
    ['nao', 'But she counts out loud, so I think that means she likes me?', 'でも声に出して数えてくれるから、気に入られてるんだと思います。たぶん。', '不过她是数出声来的，我觉得这说明她喜欢我？大概吧。']] },
  { id: 'n1_stool', who: 'nao', need: ['stool'], ask: ['This stool is wet', '踏み台がぬれています', '这凳子是湿的'], says: [
    ['nao*', 'Is it? Oh. Oh, it is. Maybe the, um, the floor sweats?', 'え、そうですか？あ。ほんとだ。床が、その、汗をかいたとか？', '是吗？啊，真的。可能是地板，那个，出汗了？'],
    ['', 'She does not look at the stool. She looks at the ceiling, where the bedrooms are.', '踏み台は見ない。天井を、二階の寝室のほうを見ている。', '她没有看凳子。她看着天花板，看着楼上卧室的方向。']] },
  { id: 'n1_taichi', who: 'nao', need: ['x_nao'], ask: ['Whom are you shielding?', 'だれをかばっているんですか', '你在护着谁？'], says: [
    ['nao*', 'Nobody! I mean, I don\'t know anything, I only thought something, and thinking isn\'t knowing. Is it?', 'だれも！っていうか、知らないんです。ちょっと思っただけで。思うのと知ってるのは、ちがいますよね？', '没有谁！我是说，我什么都不知道，只是觉得。觉得又不等于知道，对吧？'],
    ['nao', 'Please be nice when you find out. That\'s all I\'ll say. That\'s already too much, isn\'t it?', 'わかっても、やさしくしてあげてください。それだけです。……もう言いすぎですよね？', '等你弄明白了，请温柔一点。我只说这么多。……已经说太多了是吧？']] },
  // ── Ishimori: ornate, never answers straight ──
  { id: 'i1_night', who: 'ishimori', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_note'], says: [
    ['ishimori', 'I remained on this cushion with my watch. It is a repeater: one presses, and it strikes the time. A gentleman is never lost in the dark.', 'この座布団に、時計とともにおりました。押せば時を打つ時打ち時計でしてね。闇の中でも迷いません。', '鄙人一直坐在这垫子上，与怀表作伴。这是报时表，一按便敲出时刻。黑暗之中，也不至于茫然。'],
    ['ishimori', 'At 7:46 the bell gave one soft note, as if a sleeve had brushed it. It was on its hook then, beyond all doubt.', '7時46分、鈴がひとつ、かすかに鳴りました。袖でも触れたように。その時、鈴は確かに鉤にございました。', '七点四十六分，铃轻轻响了一声，像是被衣袖拂到。那时它千真万确还挂在钩上。'],
    ['ishimori', 'After that, not a sound. That is what troubles me.', 'そのあとは、何も。それが、どうにも腑に落ちません。', '此后再无声息。令鄙人不安的，正是这一点。']] },
  { id: 'i1_bell', who: 'ishimori', ask: ['Your interest in the bell', '鈴へのご関心', '您对铃的兴趣'], gives: ['s_ishi'], says: [
    ['ishimori', 'I deal in things that have outlived their use. The bell is a very fine one.', '役目を終えた品を扱う商売でございます。あの鈴は、まことによい品で。', '鄙人经营的，是用处已尽之物。那只铃，着实是件佳品。'],
    ['ishimori', 'But I have admired it from this cushion only. I have not laid a finger on it, my dear proofreader. One does not.', 'ですが、この座布団から拝見しただけでございます。指一本触れてはおりません。そういうことは、いたさぬものです。', '不过鄙人只是坐在这垫子上远远欣赏，一根手指也没碰过。那样做未免失礼。']] },
  { id: 'i1_price', who: 'ishimori', need: ['contract'], ask: ['The contract', '証文について', '关于那张字据'], says: [
    ['ishimori', 'Quite so. Tomorrow at nine it would have been mine by right. You will agree that a man does not steal his own breakfast the night before.', 'さよう。あすの九時には、正当にわたくしのものでした。あすの朝食を今夜のうちに盗む者は、おりますまい。', '正是。明早九点，它便名正言顺归鄙人所有。总不会有人在前一晚去偷自己的早餐吧。']] },
  { id: 'i1_nao', who: 'ishimori', need: ['x_nao'], ask: ['Was Nao with you?', 'なおさんと一緒でしたか', '奈绪和您在一起吗？'], says: [
    ['ishimori', 'From 7:47, yes. She apologised to me for the dark, three times, and then to the cushion.', '7時47分から、ええ。暗くてすみませんと三度わたくしに謝り、それから座布団にも。', '七点四十七分起，是的。她为停电向鄙人道了三次歉，然后又向坐垫道了一次。']] },
  // ── Minase: like a log book ──
  { id: 'm1_night', who: 'minase', ask: ['The fifteen minutes', '暗かった15分のこと', '那十五分钟'], gives: ['s_minase'], says: [
    ['minase', '19:44 to 19:55, my room. Changing film. Darkness is useful for that.', '19時44分から55分、自室。フィルム交換。暗いほうが都合がいい。', '19点44分到55分，自己房间。换胶卷。黑一点正好。'],
    ['me', 'You are very exact.', 'ずいぶん正確ですね。', '您记得真精确。'],
    ['minase', 'I write down every time. Light does not wait to be remembered.', '時刻は全部書く。光は、思い出すまで待ってくれない。', '每个时刻我都记下来。光不会等人慢慢回忆。']] },
  { id: 'm1_job', who: 'minase', ask: ['What do you photograph?', '何を撮っているんですか', '您拍什么？'], says: [
    ['minase', 'Windows with a light in them. From outside. From far away.', '明かりのついた窓。外から。遠くから。', '亮着灯的窗户。从外面拍。从很远的地方拍。'],
    ['minase', 'Forty-one so far. I am looking for one in particular.', 'いま四十一枚。探しているのは、一枚だけ。', '目前四十一张。我要找的只有一张。']] },
  { id: 'm1_yard', who: 'minase', need: ['rabbit'], ask: ['Your window faces the yard', '窓から裏庭が見えますね', '您的窗正对后院'], gives: ['photo'], says: [
    ['minase', 'Correct. Last frame before dinner. 19:15, snow falling, yard.', 'そう。夕食前の最後の一枚。19時15分、雪、裏庭。', '对。晚饭前最后一张，19点15分，下着雪的后院。'],
    ['minase', 'Here. Bench, wood pile, snow. You are looking for something that is not in it.', 'どうぞ。縁台、薪、雪。あなたが探しているのは、写っていないものでしょう。', '给你。长凳、柴堆、雪。你要找的，是照片上没有的东西吧。']] },
  { id: 'm1_tall', who: 'minase', need: ['stool'], ask: ['Do you use a stool for photographs?', '撮影に踏み台は使いますか', '拍照会用踏脚凳吗？'], says: [
    ['minase', 'I am one metre seventy. And I have a tripod. No.', '身長170。三脚がある。使わない。', '我身高一米七，还有三脚架。不用。']] },
  // ── Taichi: asks back ──
  { id: 'c1_night', who: 'taichi', ask: ['Where were you in the dark?', '暗いとき、どこにいた？', '停电时你在哪儿？'], gives: ['s_taichi'], says: [
    ['taichi', 'In bed! Since half past seven. And I didn\'t go outside today, not even one time. Grandma said no.', 'ふとん！7時半から。それに、きょうは一回も外に出てない。ばあちゃんがだめって言ったから。', '在被窝里！七点半就在了。而且我今天一次也没有出去过，奶奶说不行。'],
    ['taichi', 'Do proofreaders go to prison if they get something wrong?', 'ねえ、校正の人って、まちがえたら牢屋に入るの？', '校对的人要是弄错了，会坐牢吗？']] },
  { id: 'c1_bell', who: 'taichi', ask: ['Do you like the bell?', '鈴はすき？', '你喜欢那只铃吗？'], says: [
    ['taichi', 'Grandpa rang it. He stood outside the whole night and people came out of the snow. Real people!', 'じいちゃんが鳴らしたんだよ。ひと晩じゅう外に立ってて、そしたら雪の中から人が出てきたんだって。本物の人が！', '爷爷摇过它。他在外面站了一整夜，然后就有人从雪里走出来了。是真的人！'],
    ['taichi', 'If somebody takes it away and then it snows, how do people know where we are?', 'もしだれかが持ってっちゃって、雪がふったら、みんなどうやってここがわかるの？', '要是有人把它拿走了，又下起雪来，大家怎么知道我们在这儿呢？']] },
  { id: 'c1_snow', who: 'taichi', need: ['x_genji'], ask: ['It is quiet when it snows', '雪がふると静かだね', '下雪的时候真安静'], says: [
    ['taichi', 'Super quiet! Snow eats noise. We learned it at school. It has holes and the noise falls into the holes.', 'すっごく静か！雪は音を食べるんだよ。学校でならった。穴がいっぱいあって、音がそこに落ちるんだって。', '超级安静！雪会吃掉声音。学校里教的。雪里有好多小洞，声音就掉进洞里去了。'],
    ['taichi', '...Why are you writing that down?', '……なんでそれ、書いてるの？', '……你为什么要把这个写下来？']] },
  { id: 'c1_rabbit', who: 'taichi', need: ['x_taichi', 'photo'], ask: ['At 7:15 there was no rabbit', '7時15分に、うさぎはいなかった', '七点十五分还没有兔子'], says: [
    ['taichi*', 'He is new. He came in the dark.', '新しく来た子なんだ。暗いときにね。', '它是新来的。黑着的时候来的。'],
    ['taichi*', 'You mustn\'t pat him! He is... he is full.', 'なでちゃだめだよ！あの子は……おなかいっぱいなんだから。', '你不能拍它！它……它吃得很饱。']] },
];

// Case 1, the bell that did not ring: beginning, false sentences, solution and end.

const bell: Case = {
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
  cards: bellCards,
  topics: bellTopics,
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

// Case 2, the footprints from the storehouse: everything that can stand in the notebook.

const fuseCards: Card[] = [
  // ── findings ──
  { id: 'steps', kind: 'find', room: 'yard', x: 130, y: -160, size: 230, name: ['One line of footprints', '一すじの足あと', '一行脚印'],
    text: ['Long strides of a grown person in the inn\'s straw boots, FROM the storehouse TO the house. Beside every second step three small holes, close together. Until Genji and Dobashi went over at 11:20, no footprints led the other way.', '宿のわらぐつをはいた大人の、広い歩幅。蔵「から」母屋「へ」。二歩ごとに、小さな穴が三つかたまっている。11時20分に源治と土橋が行くまで、逆向きの足あとはなかった。', '一个成年人穿着旅馆的草靴，步子很大，“从”仓库“往”主屋走。每隔两步，旁边就有三个挨在一起的小洞。十一点二十分源治和土桥过去之前，没有反方向的脚印。'],
    look: [['', 'Genji\'s and Dobashi\'s fresh tracks keep politely to the side. Besides them one single line crosses the snow. Whoever made it came out of the storehouse and walked to the house. But nobody seems ever to have gone in.', '源治と土橋の新しい足あとは、行儀よく端を通っている。それとは別に、一すじだけ。だれかが蔵から出て、母屋へ歩いてきた。けれど、入っていった跡がどこにもない。', '源治和土桥的新脚印规规矩矩地靠着边。除此以外，雪地上只有一行脚印。有人从仓库出来，走到了主屋。可是到处都找不到走进去的脚印。'],
      ['', 'Beside every second step there are three little holes in the snow, close together like the marks of a bird that has only one leg.', '二歩ごとに、小さな穴が三つ。一本足の鳥がついてきたみたいだ。', '每隔两步，雪里就有三个小洞挤在一起，像跟着一只独脚的鸟。']] },
  { id: 'lock', kind: 'find', room: 'yard', x: -10, y: 22, size: 80, name: ['The key in the lock', '錠前の鍵', '锁里的钥匙'],
    text: ['The storehouse key sticks in the door, frozen fast. It must have been out here in the cold for hours.', '蔵の鍵が戸にささったまま、凍りついている。何時間も前から、この寒さの中にあったのだ。', '仓库的钥匙还插在门上，冻得死死的。它在这冷风里一定待了好几个小时。'],
    look: [['', 'The key does not turn. It does not come out either. Ice has grown around it. That takes hours.', '鍵は回らない。抜けもしない。まわりに氷が育っている。何時間もかかることだ。', '钥匙转不动，也拔不出来，周围结了一圈冰。这得好几个小时。']] },
  { id: 'box', kind: 'find', room: 'store', x: 130, y: -20, size: 170, name: ['The fuse box', 'ヒューズの箱', '保险丝盒'],
    text: ['The place of the main fuse is empty. It was not burnt: it was screwed out neatly by hand, and the inn went dark that same moment, at 7:40.', '主ヒューズの場所が空だ。焼けたのではない。手できちんと回して抜いてある。その瞬間、7時40分に、宿は暗くなった。', '主保险丝的位置是空的。不是烧断的，而是被人用手整整齐齐拧下来的。就在那一刻，七点四十分，旅馆黑了。'],
    look: [['', 'An old porcelain fuse box. Three fuses, and one empty place with a clean thread. So it was not the storm. Somebody stood here at 7:40 and turned the light off.', '古い陶器のヒューズ箱。三つはある。一つだけ空で、ねじ山はきれいだ。嵐のせいではなかった。7時40分、だれかがここに立って、明かりを消したのだ。', '老式的瓷保险丝盒。三个都在，只有一个空着，螺纹干干净净。所以不是暴风雪。七点四十分，有人站在这里，把灯关掉了。']] },
  { id: 'tag', kind: 'find', room: 'store', x: -170, y: -110, size: 130, name: ['A price tag', '値ぶみの札', '估价标签'],
    text: ['A new tag on an old chest: "Around 1890. Lovely. S.I." In violet ink, as Mr. Ishimori uses it. He has been in the storehouse.', '古い箪笥に新しい札。「明治中ごろ。佳品。石森」。石森さんの紫のインク。蔵に入ったことがあるのだ。', '旧柜子上挂着一张新标签：“一八九〇年前后，佳品。石森”。是石森先生那种紫墨水。他进过这间仓库。'],
    look: [['', 'A little tag hangs from the old chest, the string still white. Violet ink, a hand full of loops. You have seen it on a contract today.', '古い箪笥に小さな札。ひもはまだ白い。紫のインク、くるくると飾った字。きょう、証文で見た字だ。', '旧柜子上挂着一张小标签，绳子还是白的。紫色墨水，带花的字。今天你在一张字据上见过。']] },
  { id: 'log', kind: 'find', room: 'kitchen', x: 55, y: -28, size: 120, name: ['The weather log', '天気の帳面', '天气记录本'],
    text: ['Genji\'s handwriting: "7:30, radio weather. Snow has just stopped. Clear sky, 41 cm. Not a flake since." The last three words were added at eleven.', '源治の字。「7時30分、ラジオの天気。いま雪がやんだ。晴れ、41センチ。その後ひとひらもなし」。最後のことばは11時に書き足してある。', '源治的字：“七点三十分，电台天气。雪刚停，天晴，积雪四十一厘米。此后一片也没下。”最后一句是十一点补上的。'],
    look: [['', 'Next to the radio lies a greasy little book. For every evening one line: the weather, in pencil. Tonight there are two.', 'ラジオの横に、油じみた小さな帳面。毎晩一行、えんぴつで天気が書いてある。今夜は二行だ。', '收音机旁放着一本油乎乎的小本子。每晚一行，用铅笔记天气。今晚有两行。']] },
  { id: 'busdoor', kind: 'find', room: 'hall', x: 205, y: 60, size: 170, name: ['The bus outside', '外のバス', '外面的巴士'],
    text: ['Through the front window: the bus door is frozen shut behind a curtain of icicles, the snow on the step is a metre deep and untouched. Nobody has been in there for two days.', '表の窓から見えるバス。戸はつららの幕の奥で凍りつき、踏み段の雪は1メートル、だれも踏んでいない。二日間、だれも乗っていない。', '透过前窗看到的巴士：车门冻在一排冰柱后面，踏板上的雪有一米深，没人踩过。两天来没有人上过车。'],
    look: [['', 'You wipe the window with your sleeve. There sleeps the bus, white up to the headlights, icicles down to the door handle. Very beautiful, and quite impossible to open.', '袖で窓をふく。ヘッドライトまで雪に埋まって、バスが眠っている。つららが取っ手まで下がって、きれいだ。そして、どう見ても開かない。', '你用袖子擦擦窗。巴士睡在那里，雪一直埋到车灯，冰柱垂到门把手。非常美，也绝对打不开。']] },
  { id: 'chores', kind: 'find', room: 'upstairs', x: -165, y: 110, size: 85, name: ['Nao\'s list', 'なおの用事メモ', '奈绪的清单'],
    text: ['Hot-water bottles, with times: "Pine 7:34, ok. Crane 7:36, NOBODY THERE, knocked 3x, left it at the door (don\'t tell!!)". The Crane room is Ms. Minase\'s.', '湯たんぽ配りのメモ。「松の間 7:34 ○。鶴の間 7:36 だれもいない、ノック3回、戸の前に置いた（ないしょ！！）」。鶴の間は水瀬さんの部屋だ。', '送汤婆子的记录：“松间 7:34 ○。鹤间 7:36 没人，敲了三下，放门口了（别说出去！！）”。鹤间是水濑小姐的房间。'],
    look: [['', 'A list is pinned to the wall by the stairs. Round, hasty letters, many crossings-out. The two exclamation marks are pressed right through the paper.', '階段わきの壁に、メモがとめてある。丸くてあわてた字、消したあとがたくさん。二つの「！」は紙をつき破りそうだ。', '楼梯旁的墙上钉着一张清单。圆圆的、匆忙的字，涂改很多。那两个感叹号差点戳破了纸。']] },
  { id: 'oldphoto', kind: 'find', room: 'upstairs', x: 0, y: 32, size: 95, need: ['x2_minase'], name: ['The old photograph', '古い写真', '旧照片'],
    text: ['A creased picture of this inn in the snow, nine lamps in nine windows. On the back, in a child\'s letters: "The night of the lamps. He was humming."', '折り目のついた、雪の中のこの宿。九つの窓に九つのランプ。裏に子どもの字で、「ランプの夜。あの人はうたっていた」。', '一张有折痕的照片：雪中的这家旅馆，九扇窗，九盏灯。背面是孩子的字：“点灯的夜晚。那个人在哼歌。”'],
    look: [['', 'She has left the door open for you. On the sill stands one old picture, soft as cloth from being carried about. This house. Nine windows. Nine lamps.', '戸は、あなたのために開けてあった。窓辺に古い写真が一枚。持ち歩かれて、布のように柔らかい。この宿だ。九つの窓に、九つの明かり。', '她为你留着门。窗台上立着一张旧照片，被带在身边太久，软得像布。就是这座房子，九扇窗，九盏灯。']] },
  // ── sentences ──
  { id: 's2_desk', kind: 'say', who: 'tomi', name: ['Eleven times "regrettably"', '「あいにく」十一回', '十一次“遗憾”'],
    text: ['"From 7:15 to 7:38 Mr. Ishimori sat across my desk and beat down the price. He said \'regrettably\' eleven times. Neither of us got up."', '「7時15分から38分まで、石森さんは帳場の向かいで値切ってた。『あいにく』を十一回。どっちも一度も立っちゃいない」', '“七点十五分到三十八分，石森先生坐在柜台对面砍价，说了十一次‘遗憾’。我们俩谁也没起过身。”'] },
  { id: 's2_song', kind: 'say', who: 'tomi', name: ['Somebody singing', '風呂場の歌', '浴室里的歌声'],
    text: ['"From ten past seven until the light went, somebody sang bus stops in the bath. All fourteen, there and back. There is only one man who does that."', '「7時10分から停電まで、風呂場でだれかがバス停をうたってた。十四か所、行きも帰りも。そんな男は一人しかいないよ」', '“从七点十分到停电，浴室里一直有人在唱巴士站名。十四站，去一遍回一遍。会干这种事的男人只有一个。”'] },
  { id: 's2_oil', kind: 'say', who: 'tomi', name: ['What lamp oil costs', 'ランプ油の値段', '灯油的价钱'],
    text: ['"Save money with lamps? One evening of oil for nine lamps costs as much as six days of electricity. I have counted."', '「ランプで節約だって？九つともせば、一晩の油で電気六日分だ。勘定したよ」', '“点油灯省钱？九盏灯烧一晚的油，抵六天的电费。我算过。”'] },
  { id: 's2_genji', kind: 'say', who: 'genji', name: ['The key on its hook', '鍵は鉤に', '钥匙在钩上'],
    text: ['"The storehouse key? Hung on its hook by the back door all evening. I had it in view like a pan of hot oil."', '「蔵の鍵か。ひと晩じゅう裏口の鉤にかかってた。揚げ鍋みてえに、目を離さなかったぞ」', '“仓库钥匙？整个晚上都挂在后门的钩子上。我像盯油锅一样盯着它。”'] },
  { id: 's2_genji2', kind: 'say', who: 'genji', name: ['The open back door', '開いていた裏口', '开着的后门'],
    text: ['"At 7:42, when I went to the cat, the hook was empty and the back door stood open a hand\'s breadth. Somebody had just come in."', '「7時42分、猫のとこへ出たとき、鉤は空で、裏口が手のひら一つ分開いてた。だれかが入ってきたばかりだったんだ」', '“七点四十二分我去喂猫，钩子是空的，后门开着一掌宽。有人刚刚进来过。”'] },
  { id: 's2_stove', kind: 'say', who: 'genji', name: ['Nao at the stove', 'かまどのそばのなお', '灶边的奈绪'],
    text: ['"From 7:15 to 7:33 Nao stood here with me and filled hot-water bottles. Spilled four times. The half-past weather came on, I wrote it down over her puddles."', '「7時15分から33分まで、なおがここで湯たんぽに湯を入れてた。四回こぼした。その水たまりの上で、30分の天気を書いた」', '“七点十五到三十三分，奈绪就在我旁边灌汤婆子，洒了四回。半点的天气预报，我是踩着她的水洼记下来的。”'] },
  { id: 's2_dinner', kind: 'say', who: 'genji', name: ['Eight plates', '八枚の皿', '八个盘子'],
    text: ['"Dinner was at half past six. Eight plates went out, eight people ate, eight plates came back. All of you were there until seven."', '「晩飯は6時半だ。皿を八枚出して、八人食って、八枚戻った。7時まで全員いた」', '“六点半开饭。端出去八个盘子，八个人吃，收回来八个盘子。七点以前你们一个不少。”'] },
  { id: 's2_dobashi', kind: 'say', who: 'dobashi', name: ['In the bus', 'バスの中に', '在巴士里'],
    text: ['"From seven until the lights went out I sat in my bus, heater on, cap on. A driver does not leave his vehicle alone."', '「7時から停電まで、バスの運転席におりました。ヒーターをつけて、帽子もかぶって。運転手は車を一人にしないものです」', '“从七点到停电，我一直坐在我的巴士里，开着暖气，戴着帽子。司机不能让车子孤零零的。”'] },
  { id: 's2_dobashi2', kind: 'say', who: 'dobashi', name: ['The last announcement', '最後の車内放送', '最后一次报站'],
    text: ['"I was in the bath from 7:10 to 7:40, practising. In spring the line will be closed. I want to say all fourteen stops properly, one last time."', '「7時10分から40分まで、風呂場で練習してました。春でこの路線は廃止なんです。最後の一回は、十四か所ちゃんと言いたくて」', '“七点十分到四十分，我在浴室练习。开春这条线就停运了。最后那一趟，我想把十四个站好好报完。”'] },
  { id: 's2_ishi', kind: 'say', who: 'ishimori', name: ['Never been there', '足を踏み入れたことは', '从未去过'],
    text: ['"The storehouse? I have never set foot in it. I should not even know in which direction to regret it."', '「蔵、でございますか。足を踏み入れたことはございません。どちらの方角かも存じませんので」', '“仓库？鄙人从未踏足。就连在哪个方向，也无从知晓。”'] },
  { id: 's2_ishi2', kind: 'say', who: 'ishimori', name: ['At three in the afternoon', '午後三時の蔵', '下午三点'],
    text: ['"I was there at three this afternoon. All four fuses were in place. Ms. Minase was photographing the lamps on the shelf and asked me what the porcelain box was for. I told her."', '「きょうの三時に入りました。ヒューズは四つともございました。水瀬さんが棚のランプを撮っておられ、あの陶器の箱は何かとお尋ねで。お教えしました」', '“鄙人今日下午三点去过。四个保险丝都在。水濑小姐正在拍架上的灯，问那只瓷盒是做什么的。鄙人便告诉了她。”'] },
  { id: 's2_nao', kind: 'say', who: 'nao', name: ['Handed over in person', '手わたしで', '亲手交给她'],
    text: ['"Ms. Minase? She was in her room at 7:36! I put the hot-water bottle right into her hands. That\'s the rule, into the hands."', '「水瀬さんなら、7時36分に部屋にいました！湯たんぽ、ちゃんと手わたししました。手わたしが、きまりなので」', '“水濑小姐？七点三十六分她在房间里！汤婆子我是亲手交到她手上的。规矩就是要亲手交。”'] },
  { id: 's2_nao2', kind: 'say', who: 'nao', name: ['An empty room', 'からの部屋', '空房间'],
    text: ['"At 7:36 the Crane room was dark and empty, and her three-legged thing was gone from the corner. I left the bottle at the door."', '「7時36分、鶴の間はまっ暗で、だれもいませんでした。すみっこの三本足のあれも、なかったです。湯たんぽは戸の前に置いて……」', '“七点三十六分，鹤间黑着，没有人，墙角那个三条腿的东西也不见了。汤婆子我放在门口了。”'] },
  { id: 's2_minase', kind: 'say', who: 'minase', name: ['Frame 24', '24枚目', '第24张'],
    text: ['"19:20 to 19:40, at the window of my room. Falling snow against the lamp. Last frame at 19:36: large flakes."', '「19時20分から40分、自室の窓辺。明かりごしに降る雪。最後の一枚は19時36分、大きな雪片」', '“19点20分到40分，在自己房间窗边。逆着灯光拍落雪。最后一张19点36分，雪片很大。”'] },
  { id: 's2_minase2', kind: 'say', who: 'minase', name: ['Outside', '外にいた', '在外面'],
    text: ['"I was not in my room. I was outside, looking at windows. I know nothing of any sale, and the bell does not interest me. More I will not say yet."', '「部屋にはいなかった。外で、窓を見ていた。売る売らないの話は何も知らない。鈴にも興味はない。これ以上は、まだ言えない」', '“我不在房间。我在外面看窗户。买卖的事我一概不知，对铃也没兴趣。更多的，现在还不能说。”'] },
  { id: 's2_taichi', kind: 'say', who: 'taichi', name: ['When the snow stopped', '雪がやんだとき', '雪停的时候'],
    text: ['"I was at the window. The snow stopped exactly when the clock went dong for half past seven. And later there was a little light inside the storehouse!"', '「窓から見てたんだ。時計が7時半のボーンって鳴ったとき、ぴたって雪がやんだ。そのあと、蔵の中にちっちゃい明かりが見えたよ！」', '“我在窗边看着呢。钟敲七点半‘当’的那一下，雪正好停了。后来，仓库里面还有一点小小的亮光！”'] },
  { id: 's2_taichi2', kind: 'say', who: 'taichi', name: ['A surprise', 'びっくりした', '吓了一跳'],
    text: ['"I didn\'t know it would go dark! Nobody helped me with the bell. It got dark, and then I thought: now!"', '「暗くなるなんて知らなかったよ！鈴のことは、だれも手つだってない。暗くなって、それで『いまだ！』って思ったの」', '“我又不知道会停电！铃的事没有人帮我。突然黑了，我才想：就是现在！”'] },
];

// Case 2, the footprints from the storehouse: what can be asked, and what everybody answers.

const fuseTopics: Topic[] = [
  // ── Tomi ──
  { id: 't2_dark', who: 'tomi', ask: ['Before the light failed', '停電の前のこと', '停电之前'], gives: ['s2_desk'], says: [
    ['tomi', 'From 7:15 to 7:38 Mr. Ishimori sat across my desk and beat down the price. He said "regrettably" eleven times.', '7時15分から38分まで、石森さんが帳場の向かいで値切ってた。「あいにく」を十一回。', '七点十五分到三十八分，石森先生坐在柜台对面砍价，说了十一次“遗憾”。'],
    ['tomi', 'Neither of us got up. A person who gets up has lost.', 'どっちも一度も立っちゃいない。先に立ったほうの負けだからね。', '我们俩谁也没起过身。谁先站起来谁就输了。']] },
  { id: 't2_valley', who: 'tomi', ask: ['So it was not the storm?', '嵐のせいではないと？', '不是暴风雪造成的？'], says: [
    ['tomi', 'At eleven the clouds went. You can see down to the village. Every window lit, sixty-two of them. Only we are dark.', '11時に雲が切れた。ふもとの村が見える。窓の明かりが六十二。暗いのはうちだけだ。', '十一点云散了，能看到山下的村子。六十二扇窗全亮着，只有我们是黑的。'],
    ['tomi', 'So nobody took the light from the pass. Somebody took it from me.', '峠の明かりが消えたんじゃない。だれかが、うちの明かりを消したのさ。', '所以不是山上没电，是有人拿走了我家的电。']] },
  { id: 't2_bath', who: 'tomi', need: ['t2_dark'], ask: ['Did you hear anything?', '何か聞こえましたか', '您听到什么了吗？'], gives: ['s2_song'], says: [
    ['tomi', 'The bath is behind the desk. From ten past seven until the light went, somebody sang bus stops in there. All fourteen, there and back.', '帳場の裏が風呂場だ。7時10分から停電まで、だれかがバス停をうたってた。十四か所、行きも帰りも。', '浴室就在柜台后面。从七点十分到停电，一直有人在里头唱巴士站名。十四站，去一遍回一遍。'],
    ['tomi', 'There is only one man who does that. He was flat on "Temple Gate".', 'そんな男は一人しかいないよ。「山門前」で音がはずれてた。', '会干这种事的男人只有一个。“山门前”那站他唱走了音。']] },
  { id: 't2_oil', who: 'tomi', need: ['box'], ask: ['Lamps instead of electricity', '電気よりランプのほうが安い？', '油灯比用电省钱？'], gives: ['s2_oil'], says: [
    ['tomi', 'You think I did it to save money? One evening of oil for nine lamps costs as much as six days of electricity. I have counted.', 'あたしが節約でやったとでも？九つともせば、一晩の油で電気六日分だ。勘定したよ。', '你以为是我为了省钱？九盏灯烧一晚的油，抵六天的电费。我算过。']] },
  { id: 't2_nine', who: 'tomi', need: ['x2_minase'], ask: ['The nine lamps', '九つのランプ', '九盏灯'], says: [
    ['tomi*', 'All nine have been lit twice. Tonight, and twenty-nine years ago.', '九つ全部ともしたのは二度だけ。今夜と、二十九年前だ。', '九盏全点亮，一共只有两回。今晚，还有二十九年前。'],
    ['tomi', 'That time a bus was stuck below the pass. My husband rang, and I put a lamp in every window. They came up through the snow in a line, holding a rope.', 'あのときはバスが峠の下で動けなくなった。うちの人が鈴を鳴らして、あたしは窓という窓にランプを置いた。みんな一本の綱につかまって、雪の中を上がってきたよ。', '那回一辆巴士困在岭下。我那口子摇铃，我在每扇窗里放一盏灯。他们抓着一根绳子，排成一行从雪里走上来。']] },
  // ── Genji ──
  { id: 'g2_key', who: 'genji', ask: ['The storehouse key', '蔵の鍵', '仓库的钥匙'], gives: ['s2_genji'], says: [
    ['genji', 'Hung on its hook by the back door all evening. I had it in view like a pan of hot oil.', 'ひと晩じゅう裏口の鉤にかかってた。揚げ鍋みてえに、目を離さなかったぞ。', '整个晚上都挂在后门的钩子上。我像盯油锅一样盯着它。'],
    ['', 'He says it rather loudly, for a man standing one step away.', 'すぐ目の前にいる人にしては、声が大きい。', '他就站在一步开外，嗓门却大得出奇。']] },
  { id: 'g2_time', who: 'genji', ask: ['Between seven and 7:40', '7時から停電まで', '七点到停电'], gives: ['s2_stove'], says: [
    ['genji', 'Washing up. From 7:15 to 7:33 Nao stood here with me and filled hot-water bottles. Spilled four times.', '洗い物だ。7時15分から33分まで、なおがここで湯たんぽに湯を入れてた。四回こぼした。', '洗碗。七点十五到三十三分，奈绪就在我旁边灌汤婆子，洒了四回。'],
    ['genji', 'The half-past weather came on, I wrote it down over her puddles. It is in the book.', 'その水たまりの上で、30分の天気を書いた。帳面にある。', '半点的天气预报，我是踩着她的水洼记下来的。本子上有。']] },
  { id: 'g2_dinner', who: 'genji', ask: ['Was everybody at dinner?', '夕食は全員いましたか', '晚饭大家都在吗？'], gives: ['s2_dinner'], says: [
    ['genji', 'Half past six. Eight plates went out, eight people ate, eight plates came back. All of you were there until seven.', '6時半だ。皿を八枚出して、八人食って、八枚戻った。7時まで全員いた。', '六点半。端出去八个盘子，八个人吃，收回来八个盘子。七点以前你们一个不少。'],
    ['genji', 'One plate had the carrots left on it. I know whose.', '一枚だけ、にんじんが残ってた。だれのかは知ってる。', '有一个盘子剩了胡萝卜。是谁的，我心里有数。']] },
  { id: 'g2_song', who: 'genji', need: ['oldphoto'], ask: ['Does anybody here hum?', 'ここで鼻歌をうたう人は？', '这里有谁爱哼歌？'], says: [
    ['genji*', '...Who wants to know?', '……だれが知りたがってる。', '……谁想知道？'],
    ['genji', 'Kettles hum. Drains hum. Ask the kettle.', 'やかんは鳴る。排水口も鳴る。やかんに聞け。', '水壶会哼，下水道会哼。你去问水壶。']] },
  // ── Dobashi, peeling potatoes ──
  { id: 'd2_night', who: 'dobashi', ask: ['Between seven and 7:40', '7時から停電まで', '七点到停电'], gives: ['s2_dobashi'], says: [
    ['dobashi', 'From seven until the lights went out I sat in my bus, heater on, cap on.', '7時から停電まで、バスの運転席におりました。ヒーターをつけて、帽子もかぶって。', '从七点到停电，我一直坐在我的巴士里，开着暖气，戴着帽子。'],
    ['dobashi', 'A driver does not leave his vehicle alone. It gets lonely, you know. Mind the bucket, please.', '運転手は車を一人にしないものです。さびしがりますからね。足もとのバケツにご注意ください。', '司机不能让车子孤零零的，它会寂寞的。请当心脚下的桶。']] },
  { id: 'd2_potato', who: 'dobashi', ask: ['Potatoes, Mr. Dobashi?', 'お芋ですか、土橋さん', '在削土豆啊'], says: [
    ['dobashi', 'Forty-one down, and Mr. Genji says we are not even at the first stop.', '四十一個むきました。源さんに言わせると、まだ始発も出てないそうです。', '削了四十一个。源师傅说，连始发站都还没开出去呢。'],
    ['dobashi', 'It was a very good custard. I regret nothing. I regret a little.', 'でも、いいプリンでした。悔いはありません。……少しあります。', '那真是个好布丁。我不后悔。……有一点后悔。']] },
  { id: 'd2_line', who: 'dobashi', need: ['x2_dobashi'], ask: ['The line will be closed?', '路線がなくなるんですか', '这条线要停运？'], says: [
    ['dobashi*', 'On the last of March. Twenty-nine years ago I began on this line as a conductor boy, and in spring I shall turn the sign to "Out of service" myself.', '三月いっぱいで。二十九年前、車掌の見習いで乗ったのがこの路線です。春には、自分の手で「回送」の札にします。', '到三月底。二十九年前，我就是在这条线上当见习售票员的。开春以后，我要亲手把牌子翻成“停止载客”。'],
    ['dobashi', 'Please do not tell the others yet. They would all be nice to me, and then I could not hold my face.', 'みなさんには、まだ内緒で。やさしくされると、顔がもたないので。', '先别告诉大家。他们一对我好，我这张脸就绷不住了。']] },
  { id: 'd2_store', who: 'dobashi', need: ['box'], ask: ['Who opened the storehouse?', '蔵を開けたのは？', '仓库是谁打开的？'], says: [
    ['dobashi', 'Mr. Genji and I, at twenty past eleven, well to the side, so as not to spoil the tracks. Until then nothing led there, on my cap. The door was not locked. The key was simply stuck in it.', '源さんとわたしで、11時20分に。足あとを踏まないよう、ずっと端を通りました。それまで行きの跡は一つもなし、帽子にかけて。戸に錠はかかってなくて、鍵がささったままでした。', '是源师傅和我，十一点二十分，远远靠着边走的，免得踩坏脚印。在那以前，一个走过去的脚印都没有，我拿帽子担保。门没锁，钥匙就插在上面。'],
    ['dobashi', 'Nobody inside. We looked behind every barrel. I may have shouted a little.', '中にはだれも。樽のうしろも全部見ました。少し叫んだかもしれません。', '里面没人。每只桶后面都看过了。我可能稍微叫了几声。']] },
  // ── Ishimori ──
  { id: 'i2_store', who: 'ishimori', ask: ['Do you know the storehouse?', '蔵をご存じですか', '您知道仓库吗？'], gives: ['s2_ishi'], says: [
    ['ishimori', 'The storehouse? I have never set foot in it. I should not even know in which direction to regret it.', '蔵、でございますか。足を踏み入れたことはございません。どちらの方角かも存じませんので。', '仓库？鄙人从未踏足。就连在哪个方向，也无从知晓。']] },
  { id: 'i2_cane', who: 'ishimori', need: ['steps'], ask: ['Do you walk with a stick?', '杖はお使いですか', '您用手杖吗？'], says: [
    ['ishimori', 'In snow, always. One stick, one ferrule, one hole. I am a man of simple punctuation.', '雪の日は必ず。杖は一本、石突きも一つ、穴も一つ。わたくしの句読点は簡素でして。', '下雪天必用。一根手杖，一个杖尖，一个洞。鄙人的标点一向简洁。'],
    ['ishimori', 'Three holes, you say? That would be a stick with company.', '穴が三つ？それはまた、お連れの多い杖でございますな。', '三个洞？那可真是一根热闹的手杖。']] },
  { id: 'i2_bell', who: 'ishimori', ask: ['And the bell?', '鈴のほうは', '那只铃呢？'], says: [
    ['ishimori', 'I find myself listening for it. It is most unprofessional. One should not like a thing before one owns it.', 'つい、鳴るのを待っておりまして。商売人としては失格です。手に入れる前に好きになっては、いけません。', '鄙人竟在等它响。实在有失行规。东西到手之前，是不该喜欢上的。']] },
  // ── Nao ──
  { id: 'n2_round', who: 'nao', ask: ['Your round with the bottles', '湯たんぽを配ったとき', '送汤婆子的时候'], gives: ['s2_nao'], says: [
    ['nao', 'Pine room first, then Crane, no wait, yes, Crane. Ms. Minase was in her room at 7:36! I put the bottle right into her hands.', '松の間、それから鶴の間、あ、ちがう、いや合ってる、鶴です。水瀬さん、7時36分に部屋にいました！ちゃんと手わたししました。', '先是松间，再是鹤间，啊不对，对的，鹤间。水濑小姐七点三十六分在房间里！我亲手交到她手上的。'],
    ['nao', 'That\'s the rule. Into the hands. Mrs. Kasai is very strict about the hands.', '手わたしが、きまりなので。おかみさん、そこはすっごくきびしいんです。', '规矩就是要亲手交。老板娘在这一点上特别严。']] },
  { id: 'n2_count', who: 'nao', ask: ['How many mistakes by now?', '失敗はいくつになった？', '现在第几个错了？'], says: [
    ['nao', 'Still two hundred and six! Because two hundred and seven is hers. She wrote it down with her own name. I nearly cried.', 'まだ二百六です！二百七はおかみさんのだから。自分の名前で書いてくれて。わたし、泣きそうで。', '还是二百零六！因为第二百零七个是她的。她写上了自己的名字，我差点哭出来。']] },
  { id: 'n2_boots', who: 'nao', need: ['steps'], ask: ['The straw boots', 'わらぐつのこと', '草靴'], says: [
    ['nao', 'By the back door, one pair, one size, for everybody. They fit Mr. Dobashi and they fit me. I mean, they don\'t fit either of us.', '裏口に一足だけです。みんなで使うやつ。土橋さんにもわたしにも合います。っていうか、どっちにも合いません。', '后门就一双，一个尺码，大家共用。土桥先生能穿，我也能穿。我是说，谁穿都不合脚。'],
    ['nao', 'Taichi can\'t walk in them at all. He stands in them like in two buckets.', '太一くんは、ぜんぜん歩けないです。バケツに立ってるみたいになっちゃう。', '太一穿着根本走不了路，像站在两只水桶里。']] },
  // ── Minase ──
  { id: 'm2_time', who: 'minase', ask: ['The four minutes', '空白の4分', '那四分钟'], gives: ['s2_minase'], says: [
    ['me', 'You said "19:44 to 19:55". The light failed at 19:40.', '「19時44分から」とおっしゃいました。停電は19時40分です。', '您说的是“19点44分到55分”。停电是19点40分。'],
    ['minase', 'You noticed. Then add this. 19:20 to 19:40, at the window of my room. Falling snow against the lamp. Last frame at 19:36: large flakes.', '気づいたか。では追加。19時20分から40分、自室の窓辺。明かりごしに降る雪。最後の一枚は19時36分、大きな雪片。', '你注意到了。那就补上。19点20分到40分，在自己房间窗边，逆着灯光拍落雪。最后一张19点36分，雪片很大。'],
    ['minase', 'After that I looked for my torch.', 'そのあとは、懐中電灯を探していた。', '之后在找手电筒。']] },
  { id: 'm2_books', who: 'minase', ask: ['What are you reading here?', '何を読んでいるんですか', '您在这儿看什么？'], says: [
    ['minase', 'Guest books. Forty years of them. People write the date and the weather. Almost nobody writes why they came.', '宿帳。四十年分。みんな日付と天気は書く。なぜ来たかは、ほとんどだれも書かない。', '登记簿，四十年的。人人都写日期和天气，几乎没人写自己为什么来。'],
    ['minase', 'The one I want is behind glass. Mrs. Kasai has the key.', '読みたい一冊は、ガラス戸の中。鍵はおかみさんが持っている。', '我想看的那本锁在玻璃柜里。钥匙在老板娘手上。']] },
  { id: 'm2_legs', who: 'minase', need: ['steps'], ask: ['May I see your tripod?', '三脚を見せてもらえますか', '能看看您的三脚架吗？'], says: [
    ['minase', 'Three legs. When it is folded, the three points stand close together. I use it as a walking stick.', '脚は三本。たたむと、先が三つ寄る。歩くときは杖にする。', '三条腿。收起来的时候，三个尖并在一起。走路时我拿它当手杖。'],
    ['minase', '...You have already seen the holes.', '……穴は、もう見たのだろう。', '……那些洞，你已经看到了吧。']] },
  { id: 'm2_sale', who: 'minase', need: ['x2_minase'], ask: ['Whom were you looking for?', 'だれを探しているんですか', '您在找谁？'], says: [
    ['minase*', 'Somebody whose face I never saw. It was dark, and I was five. I know his back, and one tune.', '顔は見ていない。暗かったし、わたしは五歳だった。知っているのは背中と、ひとつの節だけ。', '一个我没看到脸的人。那时天黑，我五岁。我只记得他的背，和一段曲子。'],
    ['minase', 'You cannot photograph a tune.', '節は、写真に写らない。', '曲子是拍不下来的。']] },
  // ── Taichi, who should be asleep ──
  { id: 'c2_awake', who: 'taichi', ask: ['Should you not be asleep?', 'もう寝る時間では？', '你不是该睡了吗？'], says: [
    ['taichi', 'I am asleep. I\'m just doing it with my eyes open. Is that allowed?', '寝てるよ。目をあけて寝てるだけ。それって、いいの？', '我睡着呢，只是睁着眼睛睡。这样可以吗？'],
    ['taichi', 'Is it true that somebody came out of the storehouse who never went in? Like a ghost? Or like a chick?', '入ってないのに、蔵から出てきた人がいるってほんと？おばけ？それとも、ひよこみたいに？', '听说有人没进仓库却从里面走出来了，真的吗？是鬼吗？还是像小鸡那样？']] },
  { id: 'c2_snow', who: 'taichi', ask: ['What did you see from here?', 'ここから何が見えた？', '你从这儿看到了什么？'], gives: ['s2_taichi'], says: [
    ['taichi', 'I was at the window. The snow stopped exactly when the clock went dong for half past seven. Like somebody turned it off!', '窓から見てたんだ。時計が7時半のボーンって鳴ったとき、ぴたって雪がやんだ。スイッチ切ったみたいに！', '我在窗边看着呢。钟敲七点半“当”的那一下，雪正好停了，像有人关了开关！'],
    ['taichi', 'And later there was a little light inside the storehouse. I told Nao, but she said I was dreaming.', 'そのあと、蔵の中にちっちゃい明かりが見えたの。なおちゃんに言ったら、夢だって言われた。', '后来仓库里面还有一点小小的亮光。我告诉奈绪，她说我在做梦。']] },
  { id: 'c2_plan', who: 'taichi', need: ['box'], ask: ['Did you know it would go dark?', '暗くなるって知ってた？', '你事先知道会停电吗？'], gives: ['s2_taichi2'], says: [
    ['taichi', 'No! Nobody helped me with the bell. It got dark, and then I thought: now!', 'ううん！鈴のことは、だれも手つだってない。暗くなって、それで「いまだ！」って思ったの。', '不知道！铃的事没有人帮我。突然黑了，我才想：就是现在！'],
    ['taichi', 'Is it worse if you didn\'t plan it, or better?', '計画してないほうが、悪いの？いいの？', '没有计划好的，是更坏还是更好？']] },
];

// Case 2, the footprints from the storehouse: beginning, false sentences, solution and end.

const fuse: Case = {
  id: 'fuse',
  title: ['Out of the Storehouse', '蔵から出てきた足あと', '从仓库走出来的脚印'],
  teaser: ['It was not the storm. Somebody put the light out, and left footprints that only ever come out.', '停電は嵐のせいではなかった。残っていたのは、出てくるだけの足あと。', '停电不是暴风雪造成的。雪地上留下的脚印，只有出来，没有进去。'],
  start: 23 * 60 + 30,
  question: ['Who put out the light, and why?', '明かりを消したのはだれか。なぜ消したのか。', '是谁熄了灯？为什么？'],
  intro: [
    ['', 'Half past eleven. The bell hangs in its place again, and nobody has gone to bed.', '11時半。鈴はもとの場所に戻ったのに、だれも寝ようとしない。', '十一点半。铃挂回了原处，却没有一个人去睡。'],
    ['dobashi', 'Attention please! Mr. Genji and I have been to the storehouse. The main fuse is gone. Not burnt. Gone!', 'お知らせいたします！源さんと蔵を見てきました。主ヒューズがありません。焼けたんじゃない。ないんです！', '请注意！我和源师傅去过仓库了。主保险丝不见了。不是烧了，是没了！'],
    ['genji', 'And one line of footprints in the snow. From the storehouse to the house. None going there.', '雪の上に足あとが一すじだ。蔵から母屋へ。行きの跡は、ねえ。', '雪上有一行脚印，从仓库到主屋。去的脚印，没有。'],
    ['tomi', 'So somebody turned my light off. Proofreader. Is your pencil still long enough?', 'つまり、だれかがうちの明かりを消した。校正さん。えんぴつは、まだ残ってるかい。', '就是说，有人关了我家的灯。校对的，你那支铅笔还够长吗？'],
    ['me', 'It will do. Somebody owes me four minutes, anyway.', '足ります。それに、4分ばかり貸しがありますから。', '够用。再说，还有人欠我四分钟呢。'],
  ],
  people: { hall: ['tomi'], hearth: ['ishimori'], kitchen: ['genji', 'dobashi'], library: ['minase'], upstairs: ['nao', 'taichi'] },
  rooms: { hall: [], hearth: [], kitchen: [], library: [], upstairs: [], yard: [], store: ['steps'] },
  // The bell hangs in its place again.
  props: [['hall', 'stand', 45, -90, 150], ['hall', 'bell', 45, -42, 74]],
  cards: fuseCards,
  topics: fuseTopics,
  clashes: [
    { id: 'x2_dobashi', strikes: 's2_dobashi', by: ['busdoor', 's2_song'], gives: ['s2_dobashi2'], talk: [
      ['me', 'The door of your bus is frozen shut, Mr. Dobashi, and the snow on the step is as smooth as cream.', '土橋さん、バスの戸は凍りついています。踏み段の雪も、生クリームみたいになめらかでした。', '土桥先生，您的车门冻死了，踏板上的雪像奶油一样平整。'],
      ['dobashi*', '...This service terminates here. All change, please.', '……当車はここまでとなります。どなたさまも、お乗りかえください。', '……本车到此为止，请全体乘客换乘。'],
      ['dobashi*', 'I was in the bath. From 7:10 until the dark. Practising. They are closing the line in spring, and I want to say all fourteen stops properly, one last time.', '風呂場です。7時10分から、暗くなるまで。練習してました。春でこの路線は廃止で、最後の一回は、十四か所ちゃんと言いたいんです。', '我在浴室，从七点十分到停电，在练习。开春这条线就停运了，最后那一趟，我想把十四个站好好报完。'],
      ['dobashi', 'It is easier to say one was in one\'s bus than to say one was saying goodbye to it.', 'バスに乗ってたと言うほうが、バスにお別れしてたと言うより、楽でして。', '说自己在车上，总比说自己在跟车告别要容易些。']] },
    { id: 'x2_genji', strikes: 's2_genji', by: ['lock'], gives: ['s2_genji2'], talk: [
      ['me', 'You watched the key all evening. But it is frozen into the storehouse door, and has been for hours.', 'ひと晩じゅう鍵を見ていたそうですね。でも鍵は、何時間も前から蔵の戸で凍っています。', '您说整晚都盯着钥匙。可它冻在仓库门上，已经好几个小时了。'],
      ['genji*', 'Hrm. You are like a fishbone.', 'ふん。おまえさん、魚の小骨みてえだな。', '哼。你就跟鱼刺似的。'],
      ['genji', 'At 7:42, when I went to the... when I went out, the hook was empty and the back door stood open a hand\'s breadth. Somebody had just come in.', '7時42分、猫の……いや、外へ出たとき、鉤は空で、裏口が手のひら一つ分開いてた。だれかが入ってきたばかりだったんだ。', '七点四十二分，我去喂……我出去的时候，钩子是空的，后门开着一掌宽。有人刚刚进来过。'],
      ['genji*', 'If I had said that, the old lady would have asked what I was doing out there. She must not know about the fish heads.', 'それを言やあ、おかみに「外で何してた」と聞かれる。魚の頭のことは、知られちゃならねえ。', '我要是说出来，老板娘准问我在外头干什么。鱼头的事不能让她知道。']] },
    { id: 'x2_ishi', strikes: 's2_ishi', by: ['tag'], gives: ['s2_ishi2'], talk: [
      ['me', 'You do not know where the storehouse is. But a chest in there wears your tag, in violet ink.', '蔵の方角もご存じない。けれど、中の箪笥にあなたの札が下がっています。紫のインクで。', '您连仓库在哪个方向都不知道。可里面有个柜子，挂着您的标签，紫墨水的。'],
      ['ishimori*', 'Regrettably. ...That makes twelve, I believe.', 'あいにく……これで十二回目でございますな。', '遗憾……这大概是第十二次了。'],
      ['ishimori', 'It was at three this afternoon. All four fuses were in place, I admired the porcelain. Ms. Minase was there too, photographing the lamps on the shelf. She asked me what the box was for.', 'きょうの三時でございました。ヒューズは四つとも。よい陶器でしたので見とれまして。水瀬さんが棚のランプを撮っておられ、あの箱は何かとお尋ねに。', '是今日下午三点。四个保险丝都在，那瓷器颇为耐看。水濑小姐也在，正拍架上的灯。她问那只盒子是做什么的。'],
      ['ishimori', 'I told her: one turn of the hand, and this house is back in the year in which it was happiest. I was thinking of furniture.', '申し上げました。ひとひねりで、この宿はいちばん幸せだった年に戻ります、と。家具のことを考えておりましたもので。', '鄙人说：只要拧一下，这座房子就会回到它最幸福的那一年。当时想的是家具。']] },
    { id: 'x2_nao', strikes: 's2_nao', by: ['chores', 's2_minase2'], gives: ['s2_nao2'], talk: [
      ['me', '"Crane 7:36, nobody there, knocked three times, left it at the door. Don\'t tell." Two exclamation marks, Nao.', '「鶴の間 7時36分、だれもいない、ノック3回、戸の前に置いた、ないしょ」。びっくりマークが二つ、だよ。', '“鹤间，七点三十六分，没人，敲了三下，放门口了，别说出去。”还有两个感叹号呢，奈绪。'],
      ['nao*', 'Aaah, the list! I forgot the list! That\'s two hundred and eight, isn\'t it?', 'ああっ、メモ！メモ忘れてた！これで二百八ですよね？', '啊啊，清单！我忘了清单！这就是第二百零八个了吧？'],
      ['nao*', 'It\'s supposed to go into the hands. But the room was dark, nobody there, and that three-legged thing was gone from the corner too. So I put it at the door. And then I said the wrong thing so it would be the right thing.', '手わたしがきまりなのに。でも部屋はまっ暗で、だれもいなくて、すみっこの三本足のあれもなくて。だから戸の前に。で、ちゃんとしたことにしたくて、うそを。', '规矩是要亲手交的。可房间黑着，没人，墙角那个三条腿的东西也不见了，我就放在门口。然后为了显得规矩都照办了，我就撒了谎。']] },
    { id: 'x2_minase', strikes: 's2_minase', by: ['log', 's2_taichi', 'chores', 's2_nao2'], gives: ['s2_minase2'], talk: [
      ['me', 'Frame 24, 19:36, large flakes. At 19:36 there was no snow falling, Ms. Minase. It stopped at half past seven.', '24枚目、19時36分、大きな雪片。水瀬さん、19時36分に雪は降っていません。7時半にやんでいます。', '第24张，19点36分，雪片很大。水濑小姐，19点36分根本没有下雪。七点半就停了。'],
      ['minase*', '...I write down every time. That one I wrote down wrong on purpose. It is the only one.', '……時刻は全部書く。あれだけは、わざとまちがえて書いた。一つだけ。', '……每个时刻我都记。只有那一个，是我故意写错的。就那一个。'],
      ['minase', 'I was not in my room. I was outside, looking at windows. I know nothing of any sale, and the bell does not interest me.', '部屋にはいなかった。外で、窓を見ていた。売る売らないの話は知らない。鈴にも興味はない。', '我不在房间。我在外面看窗户。买卖的事我一概不知，对铃也没兴趣。'],
      ['minase', 'More I will not say yet. My door upstairs is open. Look at the window sill.', 'これ以上は、まだ言えない。二階の部屋は開けてある。窓辺を見て。', '更多的，现在还不能说。楼上我的房门开着，你去看看窗台。']] },
  ],
  sentence: ['{0} crossed the yard {1} and later took out the fuse {2}.', '{0}は、{1}蔵へ渡り、{2}ヒューズを抜いた。', '{0}{1}走进仓库，{2}取下了保险丝。'],
  slots: [
    { ask: ['Who?', 'だれが？', '是谁？'], right: 'minase', options: [
      { id: 'tomi', name: ['Tomi', 'とみ', '阿富'], no: ['She sat at the desk with Mr. Ishimori until 7:38, and neither got up.', '7時38分まで石森と帳場にいて、一度も立っていない。', '她和石森在柜台坐到七点三十八分，谁也没起身。'] },
      { id: 'genji', name: ['Genji', '源治', '源治'], no: ['At half past seven he stood at the stove with Nao and wrote down the weather.', '7時半には、なおとかまどの前で天気を書いていた。', '七点半他和奈绪在灶边，正在记天气。'] },
      { id: 'nao', name: ['Nao', 'なお', '奈绪'], no: ['Until 7:33 she was filling hot-water bottles beside Genji.', '7時33分まで、源治のそばで湯たんぽに湯を入れていた。', '七点三十三分以前，她一直在源治旁边灌汤婆子。'] },
      { id: 'ishimori', name: ['Mr. Ishimori', '石森', '石森'], no: ['He sat across from Tomi until 7:38. And his stick makes one hole, not three.', '7時38分までとみの向かいにいた。それに、彼の杖の穴は一つだ。', '他在阿富对面坐到七点三十八分。而且他的手杖只留一个洞。'] },
      { id: 'minase', name: ['Ms. Minase', '水瀬', '水濑'] },
      { id: 'dobashi', name: ['Mr. Dobashi', '土橋', '土桥'], no: ['He was singing in the bath. Tomi heard every stop.', '風呂場でうたっていた。とみが全部の停留所を聞いている。', '他在浴室唱歌，每一站阿富都听见了。'] },
      { id: 'taichi', name: ['Taichi', '太一', '太一'], no: ['Those are the long strides of a grown person.', '足あとは、大人の広い歩幅だ。', '那是成年人的大步子。'] }] },
    { ask: ['When?', 'いつ？', '什么时候？'], right: 'falling', options: [
      { id: 'three', name: ['at three in the afternoon', '午後3時に', '在下午三点'], no: ['Everybody sat at dinner from half past six until seven.', '6時半から7時まで、全員が夕食の席にいた。', '六点半到七点，所有人都在吃晚饭。'] },
      { id: 'falling', name: ['before 7:30, while it still snowed', '7時半より前、雪のふるうちに', '在七点半以前、雪还在下时'] },
      { id: 'clear', name: ['after 7:30, under a clear sky', '7時半すぎ、雪がやんでから', '在七点半以后、雪停之后'], no: ['Then there would be footprints leading to the storehouse, too.', 'それなら、蔵へ向かう足あとも残っているはずだ。', '那样的话，也会留下走向仓库的脚印。'] },
      { id: 'dark', name: ['after 7:40, in the dark', '7時40分すぎ、暗闇の中を', '在七点四十分以后、摸着黑'], no: ['Whoever took the fuse stood in the storehouse at 7:40.', 'ヒューズを抜いた人は、7時40分には蔵の中にいた。', '取下保险丝的人，七点四十分就站在仓库里。'] }] },
    { ask: ['Why?', 'なぜ？', '为什么？'], right: 'lamps', options: [
      { id: 'bell', name: ['to steal the bell', '鈴を盗むために', '为了偷铃'], no: ['Taichi took the bell, and nobody had planned it with him.', '鈴を取ったのは太一だ。だれとも相談していない。', '铃是太一拿的，没有人跟他商量过。'] },
      { id: 'sale', name: ['to scare the buyer away', '買い手を追いはらうために', '为了吓走买主'], no: ['She knew nothing of any sale.', '売り買いの話は、何も知らなかった。', '她对买卖的事一无所知。'] },
      { id: 'thrift', name: ['to save electricity', '電気代を節約するために', '为了省电费'], no: ['The oil for one evening costs as much as six days of electricity.', '一晩の油は、電気六日分の値段だ。', '一晚的灯油抵得上六天的电费。'] },
      { id: 'lamps', name: ['to see the nine lamps lit again', '九つのランプをもう一度見るために', '为了再看一次九盏灯亮起'] }] },
  ],
  must: ['steps', 'box', 's2_oil', 'oldphoto'],
  end: [
    ['me', 'There are no footprints leading there, because the snow covered them. You went across before half past seven. You waited in there until 7:40. And you wanted nothing but to see this house in the light of its lamps.', '行きの足あとがないのは、雪が消したからです。7時半より前に渡り、蔵の中で待って、7時40分に回した。欲しかったのは、ランプの明かりに照らされたこの宿だけ。', '没有走向仓库的脚印，是因为雪把它盖住了。您在七点半以前过去，在里面等到七点四十分。您想要的，只是看一眼这座房子亮起灯来的样子。'],
    ['minase*', 'Yes.', 'そう。', '是的。'],
    ['minase*', 'I was five. Our bus was stuck in the snow. My mother held the rope, and a man carried me on his back. I saw nine lights, and he was humming. I have photographed forty-one inns since.', '五歳だった。バスが雪で動けなくなった。母は綱を握って、わたしは知らない男の人の背中にいた。九つの明かりが見えて、その人はうたっていた。それから四十一の宿を撮った。', '那年我五岁，巴士困在雪里。母亲抓着绳子，一个男人背着我。我看见九盏灯，他在哼歌。从那以后，我拍了四十一家旅馆。'],
    ['minase', 'I thought: if the lamps are lit again, perhaps he hums again. At 19:58 I stood on the stairs. And somebody hummed.', 'もう一度ランプがともれば、もう一度うたうかもしれないと思った。19時58分、階段に立っていた。だれかが、うたった。', '我想，要是灯再亮起来，也许他会再哼一次。19点58分，我站在楼梯上。真的有人在哼。'],
    ['', 'She takes the fuse out of a film can and lays it on the desk. It is very quiet in the hall. In the kitchen a ladle falls to the floor.', '水瀬はフィルムの缶からヒューズを取り出し、帳場に置いた。広間は静まりかえっている。台所で、おたまの落ちる音がした。', '她从胶卷盒里取出保险丝，放在柜台上。大厅里非常安静。厨房里，有把勺子掉在了地上。'],
    ['minase', 'He must have written his name that night. May I see the guest book of that winter, Mrs. Kasai?', 'あの夜、名前を書いたはず。葛西さん、その冬の宿帳を見せてもらえますか。', '那天晚上他一定写过名字。葛西太太，能让我看看那年冬天的登记簿吗？'],
    ['tomi*', '...In the morning. It is late, and old paper does not like lamplight.', '……朝になったらね。もう遅い。古い紙はランプがきらいだ。', '……天亮再说。太晚了，旧纸怕灯火。'],
    ['', 'It is the first time today that she has not counted anything.', '何も数えなかったのは、きょう初めてだった。', '这是今天头一次，她什么也没有数。'],
  ],
};

// Case 3, the twelfth guest: everything that can stand in the notebook.

const pageCards: Card[] = [
  // ── findings ──
  { id: 'edge', kind: 'find', room: 'library', x: -110, y: 0, size: 165, name: ['The cut edge', '切り口', '裁口'],
    text: ['The old guest book. One leaf is missing, cut out along a ruler with a very sharp blade. Then the book was sewn up again: new red thread, small double knots, very neat work.', '古い宿帳。一枚だけ、定規を当てて鋭い刃で切り取ってある。そのあと綴じ直してあり、赤い糸は新しい。小さな二重結びで、とても丁寧な仕事だ。', '旧登记簿。少了一页，是用尺子比着、拿很锋利的刀裁下来的。之后又重新装订过：新的红线，小小的双结，手艺非常精细。'],
    look: [['', 'The winter of twenty-nine years ago. January the ninth, January the tenth, and then the twelfth. Between them stands an edge as straight as a sunbeam.', '二十九年前の冬。一月九日、十日、その次は十二日。あいだに、光の筋のようにまっすぐな切り口がある。', '二十九年前的冬天。一月九日，一月十日，接着就是十二日。中间立着一道裁口，直得像一束光。'],
      ['', 'You have seen torn pages. Torn pages are angry. This one was taken out by somebody who was sorry.', '破られたページなら何度も見た。破れ目は怒っている。これは、すまないと思いながら切った跡だ。', '你见过被撕掉的书页，撕口总是气冲冲的。这一页，却是一个心怀歉意的人裁下来的。']] },
  { id: 'study', kind: 'find', room: 'library', x: 275, y: 96, size: 95, name: ['Nao\'s exercise book', 'なおのノート', '奈绪的练习本'],
    text: ['"3:00 integral no. 4, wrong again. 3:10 light in the library??? 3:25 no. 5, right!!! 4:30 Mrs. K. calls." Nao\'s writing, from tonight.', '「3:00 積分の四番、またまちがい。3:10 書庫に明かり？？？ 3:25 五番、正解！！！ 4:30 おかみさんの声」。今夜の、なおの字。', '“3:00 积分第四题，又错了。3:10 书房有灯光？？？ 3:25 第五题，对了！！！ 4:30 老板娘在喊。”是奈绪的字，今晚写的。'],
    look: [['', 'An exercise book full of curves and eraser dust. Nao notes the time next to every problem, as if she were running a race against it.', '曲線と消しくずだらけのノート。なおは問題ごとに時刻を書く。まるで時間と競走しているみたいに。', '一本画满曲线、满是橡皮屑的练习本。奈绪在每道题旁都记下时刻，像在跟时间赛跑。']] },
  { id: 'cold', kind: 'find', room: 'kitchen', x: -215, y: -125, size: 200, name: ['The cold stove', '冷えたかまど', '冷掉的炉灶'],
    text: ['The kitchen stove has been cold since eleven. In it lies white wood ash under a skin of ice dust. No paper has burnt here tonight.', '台所のかまどは11時から火が落ちている。中は白い薪の灰だけで、うっすら霜がついている。今夜、紙を燃やした跡はない。', '厨房的炉灶从十一点起就熄着。里面只有白色的木柴灰，蒙着一层薄霜。今晚没有烧过纸。'],
    look: [['', 'You put your hand in. Cold as a cellar. The ash is white and even, with a little frost on it. Burnt paper leaves black leaves. There are none.', '手を入れてみる。穴ぐらのように冷たい。灰は白く平らで、霜まで降りている。紙を燃やせば黒い薄片が残る。それがない。', '你把手伸进去，冷得像地窖。灰又白又平，还结了点霜。烧过纸会留下黑色的薄片，这里一片也没有。']] },
  { id: 'ledger', kind: 'find', room: 'kitchen', x: 245, y: -32, size: 120, name: ['The kitchen ledger', '台所の帳簿', '厨房的账本'],
    text: ['Twenty-nine years old. "11 January, breakfast: rice, soup, eggs for TWELVE guests. Eggs now gone." In Tomi\'s handwriting.', '二十九年前のもの。「一月十一日、朝食。飯、汁、玉子、客十二人分。玉子なくなる」。とみの字だ。', '二十九年前的账本。“一月十一日，早饭：米饭、汤、鸡蛋，客人十二份。鸡蛋用完。”是阿富的字。'],
    look: [['', 'On the top shelf stand the kitchen ledgers, one for each year. She has counted everything in this house. Eggs too.', 'いちばん上の棚に、台所の帳簿が年ごとに並んでいる。この家のものは全部、数えてある。玉子まで。', '最上层的架子上，厨房账本一年一册排着。这屋里的一切她都数过，连鸡蛋也不例外。']] },
  { id: 'wages', kind: 'find', room: 'kitchen', x: 115, y: -36, size: 105, need: ['ledger'], name: ['The first wage', '最初の給金', '第一笔工钱'],
    text: ['In the wage book of the same winter: "Genji, cook. First day: 12 January." The day after the blizzard. No address, no former place.', '同じ冬の給金帳。「源治、料理。初日、一月十二日」。吹雪の明けた、次の日だ。住所も、前の勤め先も空白。', '同一个冬天的工钱簿：“源治，厨师。首日：一月十二日。”正是暴风雪停后的第二天。住址和从前的工作都空着。'],
    look: [['', 'Behind the ledger another book has slipped down. Wages. There is only one new name that winter.', '帳簿のうしろに、もう一冊落ちこんでいた。給金帳だ。その冬、新しい名前は一つしかない。', '账本后面还滑落着一本，是工钱簿。那年冬天只添了一个新名字。']] },
  { id: 'crew', kind: 'find', room: 'hearth', x: -235, y: 220, size: 120, name: ['The bus in the snow', '雪の中のバス', '雪中的巴士'],
    text: ['A framed photograph, dated 11 January, twenty-nine years ago: the stuck bus, dug out. Beside it a very young conductor, far too tall for his uniform, with a grin one knows.', '額に入った写真。日付は二十九年前の一月十一日。掘り出されたバスの横に、とても若い車掌。制服がつんつるてんで、見おぼえのある笑い方をしている。', '镶在框里的照片，日期是二十九年前的一月十一日：刚挖出来的巴士，旁边站着一个非常年轻的售票员，制服短了一大截，那笑容很眼熟。'],
    look: [['', 'It has always hung there, between the umbrella rules and a calendar. Nobody looks at a picture that has always hung there.', 'ずっとそこに掛かっていたのだろう。暦と、火の用心の札のあいだ。ずっとあるものは、だれも見ない。', '它大概一直挂在那里，夹在日历和防火告示之间。一直挂着的东西，是没有人会去看的。']] },
  { id: 'bed', kind: 'find', room: 'upstairs', x: 235, y: -60, size: 190, name: ['The bed not slept in', '乱れていない床', '没睡过的被铺'],
    text: ['Two beds side by side in the family room. Taichi\'s looks like a battlefield. Tomi\'s is smooth as a letter, the hot-water bottle still in its tied-up bag. Nobody has lain in it tonight.', '家族の部屋に床が二つ。太一のは戦のあとのよう。とみのは封筒のように平らで、湯たんぽは袋の口をしばったまま。今夜、だれも寝ていない。', '家人房间里并排两床被铺。太一的像打过仗。阿富的平整得像信封，汤婆子还扎在布袋里。今晚没有人在上面躺过。'],
    look: [['', 'Two beds. One has been fought in. The other has not been touched since Nao made it.', '床が二つ。片方では戦があったらしい。もう片方は、なおが敷いたときのままだ。', '两床被铺。一床像刚打过一仗，另一床从奈绪铺好以后就没有动过。']] },
  { id: 'basket', kind: 'find', room: 'upstairs', x: -195, y: -10, size: 110, name: ['The sewing basket', '裁縫箱', '针线篮'],
    text: ['The house\'s sewing basket: a steel ruler, red book thread, a small blade with paper dust on it. You take everything out, down to the last button. The page is not in it.', '家の裁縫箱。鋼の定規、赤い綴じ糸、紙の粉がついた小刀。ボタン一つまで全部出してみた。ページは、入っていない。', '家里的针线篮：一把钢尺、红色的装订线、一把沾着纸屑的小刀。你把东西全拿了出来，连最后一颗纽扣也没放过。那一页不在里面。'],
    look: [['', 'It stands on the corridor table, where everybody can reach it. On top lies the red thread. You take out one thing after another.', '廊下の台の上、だれの手でも届くところにある。いちばん上に赤い糸。一つずつ取り出してみる。', '它就放在走廊的小桌上，谁都拿得到。最上面是那卷红线。你一样一样地往外拿。']] },
  { id: 'newbook', kind: 'find', room: 'hall', x: -285, y: 25, size: 130, name: ['This year\'s guest book', '今年の宿帳', '今年的登记簿'],
    text: ['It lies on the desk where everybody signs. The cover does not quite close any more, and one of its red knots is brighter than the others.', '帳場にある、みんなが名前を書く一冊。表紙が前ほどぴたりと閉じない。赤い結び目が一つだけ、ほかより明るい。', '放在柜台上、人人都要签名的那一本。封面不像原先那样合得拢，有一个红色线结比别的更鲜亮。'],
    look: [['', 'You signed it two days ago. "Room five. Proofreader." The cover springs up a little under your hand. It did not do that two days ago.', 'おととい、あなたも書いた。「五号室、校正」。手をはなすと表紙が少し浮く。おとといは浮かなかった。', '前天你也在上面签过名：“五号房，校对。”一松手，封面微微翘了起来。前天它可不会这样。']] },
  // ── sentences ──
  { id: 's3_tomi', kind: 'say', who: 'tomi', name: ['Eleven guests', '客は十一人', '十一位客人'],
    text: ['"The night of the lamps? Eleven guests. The whole bus and not one more. I counted them in at the door."', '「ランプの夜かい。客は十一人。バスの分だけ、あとはいない。戸口であたしが数えたんだ」', '“点灯的那一夜？十一位客人，就是那一车人，一个也不多。是我站在门口数进来的。”'] },
  { id: 's3_tomi2', kind: 'say', who: 'tomi', name: ['Twelve', '十二人', '十二个人'],
    text: ['"Twelve. The twelfth did not come with the bus. He asked me never to say what he had been running from. I gave my word, and I have kept it for twenty-nine years."', '「十二人だよ。十二人目はバスの客じゃない。何から逃げてきたか、だれにも言わないでくれと頼まれた。約束した。二十九年、守ってる」', '“十二个。第十二个不是坐巴士来的。他求我永远别说出他在逃避什么。我答应了，守了二十九年。”'] },
  { id: 's3_dobashi', kind: 'say', who: 'dobashi', name: ['Before my time', 'わたしの入る前', '我入职之前'],
    text: ['"The bus in the blizzard? Before my time, I\'m afraid. I joined the line that spring, when everything had melted."', '「吹雪のバスですか。あいにく、わたしの入る前でして。入社はその年の春、雪がすっかり解けてからです」', '“暴风雪里的那辆巴士？可惜，那是我入职之前的事。我是那年春天雪化光了才来的。”'] },
  { id: 's3_dobashi2', kind: 'say', who: 'dobashi', name: ['Eleven tickets', '切符は十一枚', '十一张车票'],
    text: ['"I was the conductor. I had punched eleven tickets, and twelve people reached the inn. The twelfth came out of the snow in cook\'s whites, lifted the little girl onto his back and walked in front."', '「車掌はわたしでした。はさみを入れた切符は十一枚。宿に着いたのは十二人。十二人目は雪の中から、白い料理着で現れて、女の子をおぶって先頭を歩いたんです」', '“售票员就是我。我剪了十一张票，到旅馆的却有十二个人。第十二个穿着白色厨师服，从雪里走出来，把小女孩背到背上，走在最前面。”'] },
  { id: 's3_nao', kind: 'say', who: 'nao', name: ['Slept like a stone', 'ぐっすり寝てました', '睡得像石头'],
    text: ['"Me? I slept like a stone! From midnight until Mrs. Kasai called at half past four. I didn\'t see anything, I didn\'t hear anything."', '「わたしですか？ぐっすりでした！12時から、4時半におかみさんに呼ばれるまで。何も見てないし、何も聞いてないです」', '“我？我睡得像石头一样！从十二点一直睡到四点半老板娘喊人。什么都没看见，什么都没听见。”'] },
  { id: 's3_nao2', kind: 'say', who: 'nao', name: ['The light at 3:10', '3時10分の明かり', '三点十分的灯光'],
    text: ['"I was on the stairs with my integrals. At 3:10 somebody went into the library with a lamp and the sewing basket. Up to my shoulder, not more. That\'s Mrs. Kasai or Taichi, and I don\'t want it to be either. Nobody else went in until half past four."', '「階段で積分をやってました。3時10分、だれかがランプと裁縫箱を持って書庫に入ったんです。背はわたしの肩まで。それだと、おかみさんか太一くんで……どっちもいやです。4時半まで、ほかにはだれも」', '“我在楼梯上做积分。三点十分，有人提着灯、挎着针线篮进了书房。个子只到我肩膀。那就只能是老板娘或者太一，可我不希望是他们俩任何一个。到四点半为止，再没有别人进去过。”'] },
  { id: 's3_genji', kind: 'say', who: 'genji', name: ['The confession', '源治の白状', '源治的自白'],
    text: ['"It was me. At two o\'clock I tore the page out, with these hands, and burnt it in the stove. That is all. Close your book."', '「おれだ。2時に、この手でびりっと破って、かまどで燃やした。それだけだ。もう手帳をしまえ」', '“是我干的。两点钟，我用这双手把那页撕下来，塞进炉灶烧了。就这么回事。合上你的本子吧。”'] },
  { id: 's3_genji2', kind: 'say', who: 'genji', name: ['Number twelve', '十二人目', '第十二个'],
    text: ['"I am number twelve. I had a restaurant, and I lost it, and I walked up the pass so as not to be seen. My name is on that page, and what I was. I did not take it. But if somebody must have done it, let it be me."', '「十二人目は、おれだ。店をつぶして、人に見られたくなくて峠を上がった。あのページには、おれの名と、おれが何だったかが書いてある。取ったのはおれじゃねえ。だが、だれかのせいにするなら、おれにしとけ」', '“第十二个就是我。我开过馆子，开垮了，不想见人，就往山上走。那一页上有我的名字，还有我从前是个什么人。页子不是我拿的。可要是非得有个人认，就算在我头上。”'] },
  { id: 's3_knives', kind: 'say', who: 'genji', name: ['The knife roll', '包丁の巻き布', '刀卷'],
    text: ['"My knife roll? There. Seven knives and a whetstone, nothing else. The old one says \'Seagull House\'. That was mine."', '「包丁の巻き布か。ほれ。包丁七本に砥石、ほかには何もねえ。古い一本に『かもめ亭』とある。おれの店だった」', '“刀卷？喏。七把刀，一块磨刀石，没别的。旧的那把刻着‘海鸥亭’，那曾经是我的店。”'] },
  { id: 's3_ishi', kind: 'say', who: 'ishimori', name: ['Counted at ten', '夜十時の勘定', '晚上十点数过'],
    text: ['"At ten last night Mrs. Kasai let me leaf through the old guest books. I count leaves; it is a habit of the trade. That winter\'s was complete."', '「ゆうべ十時、古い宿帳を拝見いたしました。紙の数を数えるのは商売の癖でして。あの冬の一冊は、一枚も欠けておりませんでした」', '“昨晚十点，葛西太太准鄙人翻看旧登记簿。数页数是这一行的毛病。那年冬天的一册，一页不缺。”'] },
  { id: 's3_bell', kind: 'say', who: 'ishimori', name: ['Inside the bell', '鈴の中', '铃的里面'],
    text: ['"I looked into the bell a quarter of an hour ago. To say good morning. Inside there was nothing but its own old letters."', '「十五分ほど前、鈴の中をのぞきました。朝のごあいさつに。中には、もとからの古い文字のほか、何もございません」', '“一刻钟前鄙人看过铃的里面，算是道声早安。除了它自己的旧字，空无一物。”'] },
  { id: 's3_count', kind: 'say', who: 'ishimori', name: ['Forty-nine leaves', '四十九枚', '四十九页'],
    text: ['"The paper maker binds forty-eight leaves, never more. This year\'s guest book has forty-nine. One of them seems to have arrived rather late."', '「この紙屋の帳面は、必ず四十八枚。今年の宿帳は、四十九枚ございます。一枚だけ、遅れてお着きになったようで」', '“这家纸铺的册子向来是四十八页，从不多订。今年的登记簿却有四十九页。其中一位，似乎来得晚了些。”'] },
  { id: 's3_minase', kind: 'say', who: 'minase', name: ['Until three o\'clock', '3時まで', '直到三点'],
    text: ['"01:00 to 03:00, library, in front of the glass door. I looked at the back of that book for two hours. It was whole, all its red knots faded alike. I want that page read aloud, not hidden."', '「1時から3時、書庫、ガラス戸の前。あの一冊の背を二時間見ていた。無事だった。赤い結び目は全部、同じように色あせていた。わたしは、あのページを声に出して読みたい。かくしたいんじゃない」', '“1点到3点，书房，玻璃柜前。我对着那本书的书脊看了两个小时。它完好无损，红线结全都一样褪了色。我想让人把那一页念出来，不是藏起来。”'] },
  { id: 's3_taichi', kind: 'say', who: 'taichi', name: ['All night in bed', 'ずっとふとんの中', '整夜都在床上'],
    text: ['"Grandma was asleep next to me the whole night. I know because I was there the whole night, too. We both didn\'t get up at all."', '「ばあちゃんは、ひと晩じゅうとなりで寝てたよ。ぼくもずっといたから知ってる。二人とも、一回も起きてない」', '“奶奶整个晚上都睡在我旁边。我也整晚都在，所以我知道。我们俩一次都没起来过。”'] },
  { id: 's3_taichi2', kind: 'say', who: 'taichi', name: ['The empty bed', 'からっぽのふとん', '空空的被铺'],
    text: ['"When the clock went dong three times I woke up, and Grandma\'s bed was empty. I didn\'t get up. I waited. She came back when it was four, and her hands smelled of thread and old paper."', '「時計が三つ鳴って目がさめたら、ばあちゃんのふとん、からっぽだった。ぼくは起きないで待ってた。四つ鳴ったら帰ってきて、手が糸と古い紙のにおいだった」', '“钟敲了三下，我醒了，奶奶的被铺是空的。我没有起来，一直等着。敲四下的时候她回来了，手上有线和旧纸的味道。”'] },
  { id: 's3_bow', kind: 'say', who: 'taichi', name: ['Knots', 'ちょうちょ結び', '打结'],
    text: ['"I can\'t do knots. Mine come undone when I look at them. Nao ties my shoes, or Grandma does, with the double one."', '「むすぶの、にがて。ぼくのは見てるだけでほどける。くつひもは、なおちゃんか、ばあちゃんがやってくれる。ばあちゃんのは二重のやつ」', '“我不会打结，我打的结看一眼就散了。鞋带是奈绪帮我系，要不就是奶奶，奶奶打的是双结。”'] },
];

// Case 3, the twelfth guest: what can be asked, and what everybody answers.

const pageTopics: Topic[] = [
  // ── Tomi ──
  { id: 't3_lamps', who: 'tomi', ask: ['The night of the lamps', 'ランプの夜のこと', '点灯的那一夜'], gives: ['s3_tomi'], says: [
    ['tomi', 'Eleven guests. The whole bus and not one more. I counted them in at the door.', '客は十一人。バスの分だけ、あとはいない。戸口であたしが数えたんだ。', '十一位客人，就是那一车人，一个也不多。是我站在门口数进来的。'],
    ['', 'She says the number a little too quickly. With her, numbers usually take their time.', '数を言うのが、少しだけ早い。この人の数は、いつもはもっとゆっくり出てくる。', '这个数字她说得快了一点。平时从她嘴里出来的数字，总是不慌不忙的。']] },
  { id: 't3_night', who: 'tomi', ask: ['Where were you tonight?', '今夜はどちらに？', '今晚您在哪儿？'], says: [
    ['tomi', 'Ask me something that can be answered with a number.', '数で答えられることを聞いとくれ。', '问点能用数字回答的吧。'],
    ['me', 'How many hours did you sleep?', '何時間、眠りましたか。', '您睡了几个小时？'],
    ['tomi', '...At my age one stops counting that.', '……この年になると、そいつは数えなくなるね。', '……到我这个年纪，这个就不数了。']] },
  { id: 't3_key', who: 'tomi', ask: ['The key to the glass door', 'ガラス戸の鍵', '玻璃柜的钥匙'], says: [
    ['tomi', 'On the nail behind the clock. Has been for fifty years. The whole house knows, and since yesterday I dare say every guest.', '時計の裏の釘だ。五十年そこにある。家の者はみんな知ってる。きのうからは、客もみんな知ってるだろうさ。', '挂在钟后面的钉子上，五十年都在那儿。家里人都知道。从昨天起，恐怕每位客人也都知道了。']] },
  { id: 't3_husband', who: 'tomi', need: ['x3_tomi'], ask: ['Your husband rang the bell', 'ご主人が鈴を鳴らしたんですね', '是您丈夫摇的铃'], says: [
    ['tomi*', 'Four hours, outside the door. I told him to change hands. He said the people out there were walking on the sound, and one does not change a floor under people\'s feet.', '四時間、戸の外でね。手を替えろと言ったのさ。そしたら、みんなは音の上を歩いてるんだ、足もとの床を替えられるか、って。', '在门外摇了四个小时。我叫他换换手。他说外头的人正踩着这声音走呢，哪有把人家脚底下的地板换掉的。'],
    ['tomi', 'He was not a man of many words. That was the longest sentence I ever got.', '口数の少ない人だった。あれがいちばん長い台詞だったよ。', '他是个话少的人。那是我从他嘴里听到的最长的一句话。']] },
  // ── Genji ──
  { id: 'g3_page', who: 'genji', ask: ['Do you know about the missing page?', 'なくなったページのことを', '那一页不见了，您知道吗？'], gives: ['s3_genji'], says: [
    ['genji', 'It was me.', 'おれだ。', '是我干的。'],
    ['me', 'I had not finished asking.', 'まだ聞きおわっていません。', '我还没有问完呢。'],
    ['genji', 'At two o\'clock I tore it out, with these hands, and burnt it in the stove. That is all. Close your book.', '2時に、この手でびりっと破って、かまどで燃やした。それだけだ。もう手帳をしまえ。', '两点钟，我用这双手把它撕下来，塞进炉灶烧了。就这么回事。合上你的本子吧。']] },
  { id: 'g3_breakfast', who: 'genji', ask: ['Is there breakfast?', '朝ごはんは？', '有早饭吗？'], says: [
    ['genji', 'Five in the morning is not breakfast. It is a mistake with an egg in it.', '朝の5時は朝飯じゃねえ。玉子の入った手ちがいだ。', '早上五点吃的不叫早饭，叫加了鸡蛋的差错。'],
    ['genji', '...Sit down. You have not eaten since the soup.', '……座れ。あの汁から何も食ってねえだろう。', '……坐下。你从那碗汤以后就没吃过东西。']] },
  { id: 'g3_knives', who: 'genji', need: ['x3_genji'], ask: ['May I look into your knife roll?', '包丁の巻き布を見ても？', '能看看您的刀卷吗？'], gives: ['s3_knives'], says: [
    ['genji', 'There. Seven knives and a whetstone, nothing else. The old one says "Seagull House". That was mine.', 'ほれ。包丁七本に砥石、ほかには何もねえ。古い一本に「かもめ亭」とある。おれの店だった。', '喏。七把刀，一块磨刀石，没别的。旧的那把刻着“海鸥亭”，那曾经是我的店。'],
    ['genji*', 'I came up here with one knife. The other six are from her. One every fifth New Year. She never said what for.', 'ここへ来たときは一本だった。あとの六本は、おかみがくれた。五年に一本、正月に。何の礼かは、一度も言わねえ。', '我上山来的时候只有一把。另外六把是老板娘给的，每隔五年，过年时给一把。为了什么，她从来没说过。']] },
  { id: 'g3_tune', who: 'genji', need: ['x3_genji'], ask: ['What do you hum when you cook?', '料理のとき、何をうたうんですか', '您做菜时哼的是什么？'], says: [
    ['genji*', 'I don\'t hum. ...It is what one hums to a child so that it does not fall asleep in the cold.', 'うたわねえ。……ありゃあ、寒いところで子どもを寝かせねえための節だ。', '我不哼歌。……那是在冷天里哼给孩子听，不让孩子睡着的调子。']] },
  // ── Dobashi ──
  { id: 'd3_bus', who: 'dobashi', ask: ['The bus in the blizzard', '吹雪のバスのこと', '暴风雪里的巴士'], gives: ['s3_dobashi'], says: [
    ['dobashi', 'Before my time, I\'m afraid. I joined the line that spring, when everything had melted.', 'あいにく、わたしの入る前でして。入社はその年の春、雪がすっかり解けてからです。', '可惜，那是我入职之前的事。我是那年春天雪化光了才来的。'],
    ['dobashi', 'Next question, please. Move right down inside.', 'つぎのご質問をどうぞ。中ほどまでお進みください。', '下一个问题，请。请往里走。']] },
  { id: 'd3_sleep', who: 'dobashi', ask: ['Did you hear anything tonight?', '夜中に何か聞きましたか', '夜里听到什么了吗？'], says: [
    ['dobashi', 'Only myself. Mr. Ishimori kindly kept a list. I am told I snored from one to half past four, with a transfer at three.', '自分のいびきだけです。石森さんがご親切に記録を。1時から4時半まで、途中3時に乗りかえがあったそうで。', '只听到我自己。石森先生好心做了记录：据说我从一点打呼噜打到四点半，三点还换乘了一次。']] },
  { id: 'd3_girl', who: 'dobashi', need: ['x3_dobashi'], ask: ['Does Ms. Minase know?', '水瀬さんは知っていますか', '水濑小姐知道吗？'], says: [
    ['dobashi*', 'That I am the boy who lost the road? No. She thanked me for the potatoes yesterday, and I nearly announced it.', '道を見失った車掌がわたしだと？いいえ。きのう、お芋のお礼を言われて、あやうく放送するところでした。', '知道我就是当年那个迷了路的小伙子？不知道。昨天她还为土豆谢我，我差一点就报站了。'],
    ['dobashi', 'She was so small. Her mittens were on a string round her neck, and she asked me whether snow gets tired.', 'こんなに小さくてね。ひものついた手袋を首にかけて、「雪はつかれないの」って聞くんです。', '她那时那么小，手套用绳子挂在脖子上，问我：雪会不会累？']] },
  // ── Ishimori ──
  { id: 'i3_books', who: 'ishimori', ask: ['The old guest books', '古い宿帳のこと', '那些旧登记簿'], gives: ['s3_ishi'], says: [
    ['ishimori', 'At ten last night Mrs. Kasai let me leaf through them. I count leaves; it is a habit of the trade. That winter\'s was complete.', 'ゆうべ十時、拝見いたしました。紙の数を数えるのは商売の癖でして。あの冬の一冊は、一枚も欠けておりませんでした。', '昨晚十点，葛西太太准鄙人翻看。数页数是这一行的毛病。那年冬天的一册，一页不缺。'],
    ['ishimori', 'I count, I do not read. Reading other people\'s names is a different trade, and a less honest one.', '数えるだけで、読みはいたしません。人さまの名を読むのは別の商売、しかも、あまり上品ではないほうの。', '鄙人只数，不读。读别人的名字是另一门行当，而且不那么体面。']] },
  { id: 'i3_bell', who: 'ishimori', ask: ['Have you seen the bell this morning?', '今朝、鈴を見ましたか', '今早您看过铃吗？'], gives: ['s3_bell'], says: [
    ['ishimori', 'A quarter of an hour ago. To say good morning. Inside there was nothing but its own old letters.', '十五分ほど前に。朝のごあいさつです。中には、もとからの古い文字のほか、何もございません。', '一刻钟前。算是道声早安。里面除了它自己的旧字，空无一物。'],
    ['me', 'What do the letters say?', '何と書いてあるんですか。', '那些字写的是什么？'],
    ['ishimori*', '"Here." Only that, all the way round. "Here, here, here." I have dealt in antiques for forty years, and I had to sit down.', '「ここ」と。それだけが、ぐるりと。「ここ、ここ、ここ」。この道四十年ですが、思わず座りこみました。', '“在这里”。只有这几个字，绕了整整一圈。“在这里，在这里，在这里”。鄙人干这行四十年，竟不由得坐了下来。']] },
  { id: 'i3_count', who: 'ishimori', need: ['newbook'], ask: ['Would you count these leaves?', 'この紙も数えてもらえますか', '能请您数数这本吗？'], gives: ['s3_count'], says: [
    ['ishimori', 'With pleasure. ...Forty-seven, forty-eight. And forty-nine.', '喜んで。……四十七、四十八。そして、四十九。', '乐意之至。……四十七，四十八。还有，四十九。'],
    ['ishimori', 'This paper maker binds forty-eight leaves, never more. One of them seems to have arrived rather late.', 'この紙屋の帳面は、必ず四十八枚。一枚だけ、遅れてお着きになったようで。', '这家纸铺的册子向来是四十八页，从不多订。其中一位，似乎来得晚了些。']] },
  { id: 'i3_sale', who: 'ishimori', ask: ['Nine o\'clock is close', 'もうすぐ九時ですね', '快九点了'], says: [
    ['ishimori', 'I have wound my watch very slowly this morning. It does not seem to help.', '今朝は、時計のねじをたいそうゆっくり巻きました。効き目はないようで。', '今早鄙人上表弦上得格外慢，看来并没有用。']] },
  // ── Nao ──
  { id: 'n3_night', who: 'nao', ask: ['Did you notice anything?', '何か気づいた？', '你注意到什么了吗？'], gives: ['s3_nao'], says: [
    ['nao', 'Me? I slept like a stone! From midnight until Mrs. Kasai called at half past four.', 'わたしですか？ぐっすりでした！12時から、4時半におかみさんに呼ばれるまで。', '我？我睡得像石头一样！从十二点一直睡到四点半老板娘喊人。'],
    ['nao', 'I didn\'t see anything, I didn\'t hear anything. No light. I mean, what light? Nobody said light.', '何も見てないし、何も聞いてないです。明かりなんて。え、明かりって何ですか？だれも言ってませんよね。', '什么都没看见，什么都没听见。什么灯光啊。我是说，哪来的灯光？没人提过灯光吧。'],
    ['', 'There is eraser dust on her sleeve.', '袖に、消しくずがついている。', '她的袖子上沾着橡皮屑。']] },
  { id: 'n3_exam', who: 'nao', need: ['study'], ask: ['Integrals at three in the morning', '夜中の3時に積分', '凌晨三点做积分'], says: [
    ['nao', 'It\'s the only time nobody needs hot water! And no. 5 was right, on the first try, I checked it four times.', 'お湯をたのまれないの、その時間だけなんです！それに五番、一発で合ってたんですよ。四回たしかめました。', '只有那个时候没人找我要热水！而且第五题我一次就做对了，我检查了四遍。'],
    ['nao', 'Mrs. Kasai says she only counts mistakes because somebody has to count the rest, too. I don\'t know what she means.', 'おかみさんが言うんです。失敗を数えるのは、残りも数えるためだって。どういう意味なんだろう。', '老板娘说，她数我的错，是因为剩下的那些也得有人数。我不明白是什么意思。']] },
  // ── Minase ──
  { id: 'm3_night', who: 'minase', ask: ['Your night', '今夜の記録', '您的这一夜'], gives: ['s3_minase'], says: [
    ['minase', '01:00 to 03:00, library, in front of the glass door. I looked at the back of that book for two hours.', '1時から3時、書庫、ガラス戸の前。あの一冊の背を、二時間見ていた。', '1点到3点，书房，玻璃柜前。我对着那本书的书脊看了两个小时。'],
    ['minase', 'It was whole. All its red knots faded alike. Then I went to bed. That was a mistake.', '無事だった。赤い結び目は全部、同じように色あせていた。それから寝た。失敗だった。', '它完好无损，红线结全都一样褪了色。然后我去睡了。那是个错误。'],
    ['minase', 'I want that page read aloud. Not hidden.', 'あのページを、声に出して読みたい。かくしたいんじゃない。', '我想让人把那一页念出来，不是藏起来。']] },
  { id: 'm3_man', who: 'minase', ask: ['The man who carried you', 'おぶってくれた人', '背您的那个人'], says: [
    ['minase', 'His coat was white. I thought he was made of snow. He smelled of onions.', '白い服だった。雪でできている人だと思った。玉ねぎのにおいがした。', '他穿着白衣服，我以为他是雪做的。他身上有洋葱味。'],
    ['minase', 'He said: do not sleep, count the lights. I counted nine. I have been counting ever since.', '「寝るな、明かりを数えろ」と言われた。九つ数えた。それからずっと、数えている。', '他说：别睡，数灯。我数到了九。从那以后，我一直在数。']] },
  { id: 'm3_if', who: 'minase', need: ['x3_tomi'], ask: ['And if he does not want to be found?', '見つかりたくない人だったら？', '如果他不想被找到呢？'], says: [
    ['minase*', '...Then I would like him to know that the girl did not fall asleep. That is all. He need not turn round.', '……それなら、あの子は眠らなかったと、それだけ伝えたい。ふり向かなくていい。', '……那我只想让他知道，那个女孩没有睡着。就这些。他不用回头。']] },
  // ── Taichi ──
  { id: 'c3_night', who: 'taichi', ask: ['Did you sleep well?', 'よく眠れた？', '睡得好吗？'], gives: ['s3_taichi'], says: [
    ['taichi', 'Grandma was asleep next to me the whole night. I was there the whole night, too. We both didn\'t get up at all.', 'ばあちゃんは、ひと晩じゅうとなりで寝てたよ。ぼくもずっといた。二人とも、一回も起きてない。', '奶奶整个晚上都睡在我旁边。我也整晚都在。我们俩一次都没起来过。'],
    ['me', 'I only asked whether you slept well.', 'よく眠れたか、聞いただけだよ。', '我只是问你睡得好不好呀。'],
    ['taichi', 'Oh. Yes. Did you?', 'あ。うん。……そっちは？', '哦，好。……你呢？']] },
  { id: 'c3_shoes', who: 'taichi', ask: ['Your shoelace is open', 'くつひも、ほどけてるよ', '你鞋带松了'], gives: ['s3_bow'], says: [
    ['taichi', 'I can\'t do knots. Mine come undone when I look at them. Nao ties my shoes, or Grandma does, with the double one.', 'むすぶの、にがて。ぼくのは見てるだけでほどける。なおちゃんか、ばあちゃんがやってくれる。ばあちゃんのは二重のやつ。', '我不会打结，我打的结看一眼就散了。奈绪帮我系，要不就是奶奶，奶奶打的是双结。'],
    ['taichi', 'Can you be a proofreader if you can\'t tie your shoes?', 'くつひもむすべなくても、校正になれる？', '不会系鞋带也能当校对吗？']] },
  { id: 'c3_hide', who: 'taichi', need: ['x3_taichi'], ask: ['Is it bad to hide something?', 'かくすのって悪いこと？', '藏东西是坏事吗？'], says: [
    ['taichi', 'I hid the bell so that it could stay. Maybe she hid the page so that somebody can stay.', 'ぼくは、鈴がここにいられるようにかくしたんだ。ばあちゃんも、だれかがここにいられるように、かくしたのかも。', '我把铃藏起来，是想让它留下。也许奶奶把那一页藏起来，是想让某个人留下。'],
    ['', 'You write that down. It is not a clue. You just do not want to lose it.', 'あなたはそれを書きとめる。手がかりではない。ただ、なくしたくなかった。', '你把这句话记了下来。它不是线索，你只是不想把它弄丢。']] },
];

// Case 3, the twelfth guest: beginning, false sentences, solution and end.

const page: Case = {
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
  cards: pageCards,
  topics: pageTopics,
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

const cases: Case[] = [bell, fuse, page];
export default cases;

/** What the title shows of a case before it is open. */
export const index = cases.map((c) => ({ id: c.id, title: c.title, teaser: c.teaser }));
/** One hundred for each red pencil left, three at most. A night can be put down before its last sentence and taken up again. */
export const limits = { score: 300, seconds: 5, rank: 'sum' };
export const batch = 1;
