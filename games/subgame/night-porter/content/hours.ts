// Seven Keys Till Dawn, the eight hours of the night, kept on the platform and not in the game: what the old porter wrote,
// how many things go wrong, what else happens and the rules for it, the right answer first. An hour comes when the bell
// has ended the one before. In the last one the guests stand at the desk. The parts are explained in story.ts.

import type { Hour } from '../story';

const hours: Hour[] = [
  {
    letter: ['To whoever does the last night:\nThe house closes tomorrow. Put it in order as always, five things are on the list. Then ring the bell on the desk.\nEvery hour, walk the rounds. If something is not as it was, put it right.\n\nMatthias, night porter', '最後の夜を勤める方へ\n宿は明日で閉じます。いつものようにととのえてください。仕事は五つ。済んだら受付のベルを。\nそのあとは一時間ごとに見回りを。いつもと違うところがあれば、直してください。\n\n夜番　マティアス', '致值最后一夜的人：\n旅馆明天就关门了。请照老样子收拾好，清单上有五件事，做完后按一下柜台上的铃。\n之后每个钟点巡一遍。哪里和原来不一样，就把它恢复原样。\n\n守夜人　马蒂亚斯'],
    wrongs: 0, asks: [],
    // The first hour is always the same; it shows how the house should be.
    start: [
      ['fire', 'off', ['Light the fire in the lounge', '談話室の暖炉に火を入れる', '点燃休息室的炉火']],
      ['bolt', 'open', ['Bolt the front door', '玄関にかんぬきをかける', '插好大门的门闩']],
      ['candle2', 'on', ['Put out the candle in the dining room', '食堂のろうそくを消す', '吹灭餐厅里的蜡烛']],
      ['nightlamp3', 'on', ['Put out the lamp in room 3', '3号室のあかりを消す', '关掉3号房的台灯']],
      ['seat5', 'door', ['Straighten the chair in room 5', '5号室の椅子をもどす', '把5号房的椅子放回原位']],
    ],
  },
  {
    letter: ['Eleven o’clock. Now walk through all three floors.\nThe house book says how everything should be. If you find something that belongs to a guest, bring it to the right bedside.', '十一時。三つの階をすべて見て回ってください。\nいつもの姿は帳面に。お客様の忘れ物を見つけたら、その方の枕元へ。', '十一点。把三层楼都走一遍。\n平时的样子写在手册里。若捡到客人的东西，请送到那位客人的床头。'],
    wrongs: 4, asks: [],
  },
  {
    letter: ['Midnight. You ask who lives here, when nobody lives here.\nThey left by sleigh on a night like this one. The sleigh did not arrive. But none of them has checked out.', '真夜中。誰もいないのに誰がいるのか、とお思いでしょう。\nこんな夜、皆さんはそりで発ちました。そりは着きませんでした。けれど、どなたもまだ退房していないのです。', '午夜。你会问：明明没有人住，是谁在这里？\n他们在这样一个夜里乘雪橇离开。雪橇没有到。可是，谁也没有退房。'],
    wrongs: 3, asks: ['knock'],
    rules: {
      knock: { from: 2,
        rule: ['If somebody knocks from inside an empty room, knock back twice. Do not open, do not ask.', '空き部屋の中からノックが聞こえたら、二度ノックを返すこと。開けない。尋ねない。', '空房间里传出敲门声时，回敲两下。不要开门，不要问话。'],
        ask: ['Three polite knocks. The room has been empty for thirty years.', '丁寧なノックが三回。三十年、誰も泊まっていない部屋だ。', '礼貌的三下敲门声。这间房已经空了三十年。'],
        answers: [['Knock back twice', '二度ノックを返す', '回敲两下'], ['Open the door', 'ドアを開ける', '打开门'], ['Ask who is there', '「どなたですか」と尋ねる', '问一声“是谁”']],
        after: ['Silence. Then, inside, somebody sits down on the bed, content.', '静けさ。それから中で、誰かが安心したようにベッドに腰を下ろした。', '一片安静。然后，里面有人安心地在床边坐下了。'] },
    },
  },
  {
    letter: ['One o’clock. They do no harm. They are only polite and a little lost.\nBe polite too. That is the whole secret of this profession.', '一時。あの方々は悪さをしません。礼儀正しく、少し迷っているだけです。\nこちらも礼儀正しく。この仕事の秘訣は、それだけです。', '一点。他们不会害人，只是彬彬有礼，又有些迷路。\n你也以礼相待就好。这一行的诀窍，不过如此。'],
    wrongs: 3, asks: ['shoes', 'phone'],
    rules: {
      shoes: { from: 3,
        rule: ['Shoes before a door want polishing. Polish them and put them back where they stood.', 'ドアの前の靴は、磨いてほしいというしるし。磨いて元の場所へもどすこと。', '放在门口的鞋是要擦的。擦亮之后，放回原处。'],
        ask: ['A pair of black shoes, neatly side by side. The soles are wet with snow.', '黒い靴が一足、きちんと揃えてある。靴底が雪で濡れている。', '一双黑皮鞋，整整齐齐。鞋底沾着湿雪。'],
        answers: [['Polish them and put them back', '磨いて元の場所へもどす', '擦亮后放回原处'], ['Take them to the cloakroom', 'クロークへ持っていく', '拿到衣帽间去'], ['Put them into the room', '部屋の中へ入れる', '放进房间里']],
        after: ['When you look round once more, they are gone.', 'もう一度ふり返ると、靴はもうなかった。', '再回头看时，鞋已经不见了。'] },
      phone: { from: 3,
        rule: ['Answer the telephone with the name of the house, nothing more. Never say your own.', '電話には宿の名前だけで答えること。自分の名前は決して言わない。', '接电话只报旅馆的名字，别的不说。绝不要说自己的名字。'],
        ask: ['The line was cut off in autumn. It rings.', '電話線は秋に切られたはずだ。それでも鳴っている。', '电话线秋天就剪断了。可它在响。'],
        answers: [['“Hotel Alderhorn.”', '「ホテル・アルダーホルンです」', '“奥德霍恩旅馆。”'], ['Say your name', '自分の名前を言う', '报上自己的名字'], ['Leave it ringing', '鳴らしておく', '让它一直响']],
        after: ['Wind, very far off. A voice says: “Good. Then the light is still on.” The line is dead.', '遠い風の音。「よかった。まだ、あかりがついているのですね」。それきり、何も聞こえない。', '很远的风声。有人说：“那就好，灯还亮着。”之后再没有声音。'] },
    },
  },
  {
    letter: ['Two o’clock. From now on you may meet somebody.\nThe first time, I dropped my lamp. The guest picked it up for me.', '二時。ここからは、どなたかに会うかもしれません。\n私ははじめての夜、あかりを落としました。お客様が拾ってくださいました。', '两点。从现在起，你也许会遇见谁。\n我第一次遇见时，灯都掉了。是客人替我捡起来的。'],
    wrongs: 3, asks: ['guest', 'ball'],
    rules: {
      guest: { from: 4,
        rule: ['If you meet a guest at night, lower your lamp and step aside. Do not light the face, do not speak first.', '夜中にお客様と会ったら、あかりを下げて道をあけること。顔を照らさない。先に話しかけない。', '夜里遇到客人，把灯放低，让到一边。不要照脸，不要先开口。'],
        ask: ['Somebody stands at the end of the corridor and looks at the wall, as if waiting for a sleigh.', '廊下の端に誰かが立ち、壁を見つめている。まるで、そりを待つように。', '走廊尽头站着一个人，望着墙壁，像在等雪橇。'],
        answers: [['Lower the lamp and step aside', 'あかりを下げて道をあける', '放低灯，让到一边'], ['Raise the lamp', 'あかりを高くかかげる', '把灯举高照过去'], ['Say good evening', '「こんばんは」と声をかける', '说一声“晚上好”']],
        after: ['The guest turns, slowly, and goes his way.', 'お客様はゆっくり向きを変え、歩きだした。', '客人慢慢转过身，走了过来。'] },
      ball: { from: 4,
        rule: ['The ball is Master Timo’s. Roll it back along the corridor. He only wants to play a little.', 'ボールはティモ坊ちゃんのもの。廊下の先へ転がして返すこと。少し遊びたいだけなのだ。', '皮球是蒂莫小少爷的。沿着走廊滚回去就好，他只是想玩一会儿。'],
        ask: ['A rubber ball lies in the middle of the corridor. It is still turning.', '廊下の真ん中にゴムのボール。まだ、くるくる回っている。', '走廊正中有一个皮球，还在慢慢转。'],
        answers: [['Roll it back', '転がして返す', '把它滚回去'], ['Put it away', 'しまっておく', '把它收起来'], ['Leave it lying', 'そのままにする', '放着不管']],
        after: ['It rolls into the dark. Somewhere there a child laughs, softly, once.', 'ボールは闇の中へ転がっていった。どこかで子どもが一度だけ、小さく笑った。', '皮球滚进黑暗里。不知哪里，有个孩子轻轻笑了一声。'] },
    },
  },
  {
    letter: ['Three o’clock, the hour when one counts the doors.\nThere are seven rooms. Seven. If you count eight, do not go in to see who has moved in.', '三時。ドアの数を数えたくなる時刻です。\n客室は七つ。七つです。もし八つあっても、誰が越してきたのか見に入ってはいけません。', '三点，是会让人数门的钟点。\n客房有七间，七间。要是数出八间，别进去看是谁搬来了。'],
    wrongs: 3, asks: ['blank', 'laid', 'guest'],
    rules: {
      blank: { from: 5,
        rule: ['There are seven rooms. A door without a number is not ours: hang the sign with the closed eye on it and go on.', '客室は七つ。番号のないドアは、うちのものではない。閉じた目の札をかけて、立ち去ること。', '本店只有七间客房。没有门牌的门不是我们的：挂上闭眼的牌子，然后走开。'],
        ask: ['Yesterday there was only wallpaper here. The handle is warm.', '昨日まで、ここは壁紙だけだった。取っ手が温かい。', '昨天这里还只是墙纸。门把手是温的。'],
        answers: [['Hang up the sign', '札をかける', '挂上牌子'], ['Open it', '開けてみる', '打开看看'], ['Knock', 'ノックする', '敲敲门']],
        after: ['You go on and do not turn round. When you do, there is only wallpaper.', 'ふり返らずに歩く。そしてふり返ると、壁紙だけがあった。', '你没有回头，往前走。等到回头时，那里只有墙纸。'] },
      laid: { from: 5,
        rule: ['A place laid for one stays laid. Draw back the chair a little and leave the room to whoever is coming.', 'ひとり分の食器は、そのままにすること。椅子を少し引いて、来る人のために席をあけておく。', '桌上若摆好一人份的餐具，不要收走。把椅子拉开一点，留给要来的人。'],
        ask: ['Plate, napkin, glass. Nobody has cooked here since autumn, but it smells of soup.', '皿、ナプキン、グラス。秋から誰も料理をしていないのに、スープの香りがする。', '盘子、餐巾、玻璃杯。秋天以后没人在这里做过饭，却闻得到汤的香气。'],
        answers: [['Draw back the chair and leave it', '椅子を引いて、そのままにする', '拉开椅子，就这样留着'], ['Clear the table', '食器を片づける', '把餐具收走'], ['Sit down', '席に座る', '自己坐下']],
        after: ['Behind you a spoon touches a plate, very lightly.', '背後で、スプーンが皿にそっと触れる音がした。', '身后，勺子轻轻碰了一下盘子。'] },
    },
  },
  {
    letter: ['Four o’clock. For thirty years I kept their lamps burning and did not have the heart to say it to them.\nPerhaps you have. At five they come down to the desk.', '四時。三十年、あかりを絶やさずにきました。けれど、あの一言を言う勇気がありませんでした。\nあなたなら言えるかもしれません。五時に、皆さんが受付へ下りてきます。', '四点。三十年来我一直替他们点着灯，却始终不忍心说出那句话。\n也许你可以。五点钟，他们会下楼来到柜台。'],
    wrongs: 3, asks: ['name', 'guest', 'knock'],
    rules: {
      name: { from: 6,
        rule: ['If a fresh name stands in the register, read it aloud once and close the book. Never write anything under it.', '宿帳に新しい名前があったら、一度だけ声に出して読み、帳面を閉じること。その下には何も書かない。', '登记簿上若出现新写的名字，念出声一遍，然后合上。绝不要在下面写字。'],
        ask: ['The ink is still wet: seven names in seven hands, and below them an empty line.', 'インクがまだ乾いていない。七人の筆跡で七つの名前。その下に、空いた行がひとつ。', '墨迹还没干：七种笔迹，七个名字，下面空着一行。'],
        answers: [['Read the names aloud and close the book', '名前を読みあげて、閉じる', '念出名字，合上簿子'], ['Strike them out', '線を引いて消す', '把名字划掉'], ['Sign on the empty line', '空いた行に署名する', '在空行上签名']],
        after: ['At every name a door closes softly somewhere above. Seven doors.', '名前をひとつ読むたび、上の階でドアがそっと閉まった。七つのドア。', '每念一个名字，楼上就有一扇门轻轻关上。一共七扇。'] },
    },
  },
  {
    letter: ['Five o’clock. They are all there.\nEverybody gets his own key once more, to hand it back. That is how one checks out.\nTheir names are not on their coats. But you have carried their things all night.', '五時。皆さん、お揃いです。\nもう一度、それぞれの鍵を手渡して、返していただく。それが退房です。\n上着に名前は書いてありません。けれどあなたは一晩じゅう、皆さんの品を運んできました。', '五点。他们都来了。\n把各自的钥匙再交给他们一次，由他们还回来，这就算退房。\n外套上没有写名字。不过这一夜，你一直替他们送还东西。'],
    wrongs: 0, asks: [],
    desk: [
      ['“It was too cloudy that night. I had wanted to finish counting.”', '「あの夜は曇っていてね。最後まで数えたかったのだが」', '“那天晚上云太厚了。我本想把它们数完的。”'],
      ['“One hand is cold all the time. On the stage one does not notice.”', '「片方の手がずっと冷たいの。舞台の上では気づかないものね」', '“有一只手一直是冷的。站在舞台上的时候倒不觉得。”'],
      ['“We only had nine days. They were good days, all nine.”', '「九日間だけでした。九日とも、いい日でした」', '“我们只有九天。那九天，每一天都很好。”'],
      ['“Are we going by train now? Auntie said we would go by train.”', '「もう汽車に乗るの？ 叔母さまが、汽車だって言ってたよ」', '“现在坐火车走吗？姑妈说过要坐火车的。”'],
      ['“You are punctual. I shall mention it in my report.”', '「時間どおりですな。報告書に書いておきましょう」', '“您很准时。我会写进报告里。”'],
      ['“It should end quietly, I think. As if somebody turned down a lamp.”', '「静かに終わるのがいいと思うの。誰かがあかりを落とすように」', '“我想，它应该安静地结束，就像有人把灯调暗。”'],
      ['“I never was good at leaving. Would you hold the door for me?”', '「去るのが、どうも苦手でね。ドアを押さえていてもらえますか」', '“我一向不擅长离开。能替我扶一下门吗？”'],
    ],
    ends: {
      dawn: ['One after the other they lay their keys on the desk. Seven hooks, seven keys. Outside a sleigh bell rings, or it is only the ice.\nThe last one is an old man in a moss green coat. He looks at your lamp, then at you. “Thank you, colleague,” says Matthias, and holds the door for them all.\nAt six the sun rises. There are no footprints in the snow.', 'ひとり、またひとりと、受付に鍵を置いていく。七つの鉤に、七つの鍵。外でそりの鈴が鳴った。氷の音だったのかもしれない。\n最後に、苔色の上着の老人。あなたのあかりを見て、あなたを見る。「ありがとう、同僚よ」。マティアスはそう言って、皆のためにドアを押さえた。\n六時、日が昇る。雪の上に、足跡はなかった。', '他们一个接一个，把钥匙放在柜台上。七个挂钩，七把钥匙。门外响起雪橇的铃声，也许只是冰在响。\n最后一位，是穿苔绿色制服的老人。他看看你的灯，又看看你。“谢谢你，同行。”马蒂亚斯说着，替大家扶住了门。\n六点，太阳升起。雪地上没有一个脚印。'],
      stay: ['Some of them nod and go out into the grey morning. The others look at their keys, look at you, and climb the stairs again without a word. Nobody is angry.\nThe house will not be closed after all, the owner writes. Somebody keeps lighting the lamps.\nNext winter they will need a night porter.', '何人かはうなずき、灰色の朝へ出ていった。残りの方々は鍵を見て、あなたを見て、黙ってまた階段を上っていく。怒っている人はいない。\n宿は閉めないことになった、と持ち主から手紙が来た。誰かが、あかりをともしつづけているらしい。\n次の冬も、夜番がひとり要る。', '有几位点点头，走进灰蒙蒙的清晨。其余的人看看钥匙，看看你，又默默走上楼去。没有人生气。\n店主来信说，旅馆不关了，因为总有人把灯点着。\n明年冬天，还需要一位守夜人。'],
    },
  },
];
export default hours;

/** Every hour is asked for by itself, so nobody holds the next one before the bell. */
export const batch = 1;
/** An hour takes at least the walk to the bell and the dark after it. */
export const limits = { seconds: 2 };
