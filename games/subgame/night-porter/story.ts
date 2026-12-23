// Seven Keys Till Dawn, the longer texts: the house book with its rules and guests, what the old porter wrote for every
// hour, what the seven things tell, and the ends.
//
// The Hotel Alderhorn closes for good tomorrow. In its best winter, long ago, seven parties left in one sleigh by night
// and never came down into the valley. Matthias, the porter, went on lighting the lamps for them for thirty years,
// because nobody had checked out. Now he is gone too, and somebody has to do the last night.

import type { Line } from './words';

/** The rules for what may happen, the right answer first. The first number is the hour from which the rule stands in the book. */
export interface Rule { from: number; rule: Line; ask: Line; answers: [Line, Line, Line]; after: Line }
export const RULES: Record<string, Rule> = {
  knock: { from: 2,
    rule: ['If somebody knocks from inside an empty room, knock back twice. Do not open, do not ask.', '空き部屋の中からノックが聞こえたら、二度ノックを返すこと。開けない。尋ねない。', '空房间里传出敲门声时，回敲两下。不要开门，不要问话。'],
    ask: ['Three polite knocks. The room has been empty for thirty years.', '丁寧なノックが三回。三十年、誰も泊まっていない部屋だ。', '礼貌的三下敲门声。这间房已经空了三十年。'],
    answers: [['Knock back twice', '二度ノックを返す', '回敲两下'], ['Open the door', 'ドアを開ける', '打开门'], ['Ask who is there', '「どなたですか」と尋ねる', '问一声“是谁”']],
    after: ['Silence. Then, inside, somebody sits down on the bed, content.', '静けさ。それから中で、誰かが安心したようにベッドに腰を下ろした。', '一片安静。然后，里面有人安心地在床边坐下了。'] },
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
  name: { from: 6,
    rule: ['If a fresh name stands in the register, read it aloud once and close the book. Never write anything under it.', '宿帳に新しい名前があったら、一度だけ声に出して読み、帳面を閉じること。その下には何も書かない。', '登记簿上若出现新写的名字，念出声一遍，然后合上。绝不要在下面写字。'],
    ask: ['The ink is still wet: seven names in seven hands, and below them an empty line.', 'インクがまだ乾いていない。七人の筆跡で七つの名前。その下に、空いた行がひとつ。', '墨迹还没干：七种笔迹，七个名字，下面空着一行。'],
    answers: [['Read the names aloud and close the book', '名前を読みあげて、閉じる', '念出名字，合上簿子'], ['Strike them out', '線を引いて消す', '把名字划掉'], ['Sign on the empty line', '空いた行に署名する', '在空行上签名']],
    after: ['At every name a door closes softly somewhere above. Seven doors.', '名前をひとつ読むたび、上の階でドアがそっと閉まった。七つのドア。', '每念一个名字，楼上就有一扇门轻轻关上。一共七扇。'] },
};

/** How the house should be. */
export const ORDER: Line[] = [
  ['Guest rooms: door shut, lamp out, bed made, wardrobe shut, chair at the wall, mirror facing the window, picture straight, window shut.', '客室：ドアは閉、あかりは消、ベッドはととのえ、たんすは閉、椅子は壁ぎわ、鏡は窓に向け、絵はまっすぐ、窓は閉。', '客房：门关好，台灯熄灭，床铺整齐，衣柜关好，椅子靠墙，镜子朝窗，画挂正，窗关好。'],
  ['Corridors: all wall lamps lit, nothing in the way. The armchairs look into the house.', '廊下：壁のあかりはすべて点灯。通り道に物を置かない。肘掛け椅子は宿の中を向ける。', '走廊：壁灯全亮，路上不放东西。扶手椅朝着屋里。'],
  ['Lobby: front door bolted, clock going, lamp lit, trunk beside the door.', 'ロビー：玄関にかんぬき、時計は動き、あかりは点灯、トランクは玄関のわき。', '大厅：大门插好门闩，座钟在走，落地灯亮着，行李箱放在门边。'],
  ['Lounge: fire burning, lamp lit, radio silent, both armchairs facing the fire, nothing on the sofa.', '談話室：暖炉に火、あかりは点灯、ラジオは消、肘掛け椅子は二脚とも暖炉へ向け、ソファには何も置かない。', '休息室：炉火燃着，落地灯亮着，收音机关掉，两把扶手椅都朝着炉火，沙发上不放东西。'],
  ['Dining room: candles out, piano closed. Porter’s room, cloakroom, linen room: door shut, lamp out.', '食堂：ろうそくは消し、ピアノは閉じる。番人の部屋、クローク、リネン室：ドアは閉、あかりは消。', '餐厅：蜡烛熄灭，琴盖合上。门房、衣帽间、布草间：门关好，灯熄灭。'],
];

/** The guests of rooms 1 to 7: name, what the book says, the thing they lost, what one feels when it is back, and what they say at the desk. */
export interface Guest { name: Line; who: Line; thing: Line; found: Line; home: Line; desk: Line }
export const GUESTS: Guest[] = [
  { name: ['Professor Emil Haas', 'エミール・ハース教授', '埃米尔·哈斯教授'], who: ['Counts the stars from his balcony every night and writes them down. Reads until his eyes hurt.', '毎晩バルコニーで星を数えて書きとめる。目が痛くなるまで本を読む。', '每晚在阳台上数星星并记下来，看书看到眼睛疼。'],
    thing: ['Round spectacles', '丸い眼鏡', '圆框眼镜'], found: ['The lenses are very strong. Somebody has scratched a tiny star into the frame.', '度の強いレンズ。つるに小さな星がひとつ刻んである。', '镜片度数很深，镜腿上刻着一颗小小的星。'],
    home: ['On the bedside table lies a notebook. The last line reads: “4,711. Without my glasses, all of them at once.”', '枕元の手帳の最後の行。「4711個。眼鏡がないと、すべての星がひとつに見える」', '床头有一本笔记，最后一行写着：“四千七百一十一颗。没有眼镜，它们全都连成了一片。”'],
    desk: ['“It was too cloudy that night. I had wanted to finish counting.”', '「あの夜は曇っていてね。最後まで数えたかったのだが」', '“那天晚上云太厚了。我本想把它们数完的。”'] },
  { name: ['Adela Corvin', 'アデラ・コルヴィン', '阿黛拉·科文'], who: ['Opera singer. Wears long evening gloves even at breakfast. Never sings in the house, only hums.', 'オペラ歌手。朝食でも長い手袋をはめている。宿では歌わず、口ずさむだけ。', '歌剧演员。连早餐时都戴着长手套。在店里从不唱歌，只轻声哼。'],
    thing: ['A long satin glove', '長いサテンの手袋', '一只缎面长手套'], found: ['It still smells faintly of roses. The fingertips are worn from applause.', 'かすかに薔薇の香り。指先は、拍手ですり切れている。', '还留着淡淡的玫瑰香，指尖因为鼓掌磨薄了。'],
    home: ['Behind the wall somebody hums a melody and, for the first time, sings the last note.', '壁の向こうで誰かが口ずさみ、はじめて最後の一音まで歌いきった。', '墙那边有人哼着曲子，第一次把最后一个音唱了出来。'],
    desk: ['“One hand is cold all the time. On the stage one does not notice.”', '「片方の手がずっと冷たいの。舞台の上では気づかないものね」', '“有一只手一直是冷的。站在舞台上的时候倒不觉得。”'] },
  { name: ['Mr and Mrs Lund', 'ルンド夫妻', '伦德夫妇'], who: ['On their honeymoon. Ski all day, fall a great deal, laugh about it. Asked for a second pillow.', '新婚旅行中。一日じゅうスキーをし、よく転び、よく笑う。枕をもうひとつご所望。', '正在度蜜月。整天滑雪，摔了很多跤，笑个不停。多要了一个枕头。'],
    thing: ['A small framed photograph', '小さな写真立て', '一个小相框'], found: ['Two people in front of a mountain, blurred with laughter. On the back: “Day one.”', '山を背にした二人。笑いすぎてぶれている。裏には「一日目」。', '两个人站在山前，笑得都拍糊了。背面写着：“第一天。”'],
    home: ['The bed creaks as if two people sat down on it at the same time.', '二人が同時に腰かけたように、ベッドがきしんだ。', '床吱呀一声，好像有两个人同时坐了下来。'],
    desk: ['“We only had nine days. They were good days, all nine.”', '「九日間だけでした。九日とも、いい日でした」', '“我们只有九天。那九天，每一天都很好。”'] },
  { name: ['Master Timo Brandt, with his aunt', 'ティモ・ブラント坊ちゃんと叔母様', '蒂莫·布兰特小少爷和姑妈'], who: ['Nine years old. Plays in the corridors although it is forbidden. Will be an engine driver.', '九歳。禁じられているのに廊下で遊ぶ。将来は機関士。', '九岁。明明不许，还是在走廊里玩。长大要当火车司机。'],
    thing: ['A tin locomotive', 'ブリキの機関車', '铁皮小火车头'], found: ['One wheel is missing. Somebody has replaced it with a coat button.', '車輪がひとつなく、代わりに上着のボタンがついている。', '少了一个轮子，有人用大衣纽扣补上了。'],
    home: ['Small feet run across the room and stop just before the bed.', '小さな足音が部屋を走り、ベッドの手前で止まった。', '一串小小的脚步声跑过房间，在床前停住了。'],
    desk: ['“Are we going by train now? Auntie said we would go by train.”', '「もう汽車に乗るの？ 叔母さまが、汽車だって言ってたよ」', '“现在坐火车走吗？姑妈说过要坐火车的。”'] },
  { name: ['Mr Osk', 'オスク氏', '奥斯克先生'], who: ['Inspects the clocks of the state railway. Complained that ours is eleven seconds slow. It was.', '国鉄の時計検査官。当館の時計が十一秒遅れていると苦情。そのとおりだった。', '国家铁路的时钟检查员。投诉本店的座钟慢了十一秒。确实慢了。'],
    thing: ['A silver pocket watch', '銀の懐中時計', '银怀表'], found: ['It has stopped at 5:52. It is warm, as if it had just been in a pocket.', '5時52分で止まっている。今までポケットにあったように温かい。', '停在五点五十二分。还是温的，像刚从口袋里拿出来。'],
    home: ['The watch begins to tick. Down in the lobby the tall clock answers, exactly in time.', '懐中時計が動きだした。階下の大時計が、ぴたりと同じ拍で応える。', '怀表重新走了起来。楼下的座钟应和着，分秒不差。'],
    desk: ['“You are punctual. I shall mention it in my report.”', '「時間どおりですな。報告書に書いておきましょう」', '“您很准时。我会写进报告里。”'] },
  { name: ['Ines Varga', 'イネス・ヴァルガ', '伊内斯·瓦尔加'], who: ['Composer. Plays the piano in the dining room when she thinks nobody hears. Cannot find an ending.', '作曲家。誰も聞いていないと思うと食堂のピアノを弾く。結びが見つからない。', '作曲家。以为没人听见的时候，会弹餐厅里的钢琴。一直找不到结尾。'],
    thing: ['Sheets of music with a ribbon', 'リボンで結んだ楽譜', '用丝带系着的乐谱'], found: ['“For seven voices”. The last page is empty.', '「七つの声のために」。最後のページは白紙だ。', '标题是“为七个声部而作”。最后一页是空白的。'],
    home: ['You look back from the door. The last page is no longer empty.', 'ドアからふり返る。最後のページは、もう白紙ではなかった。', '你在门口回头看。最后一页已经不再是空白了。'],
    desk: ['“It should end quietly, I think. As if somebody turned down a lamp.”', '「静かに終わるのがいいと思うの。誰かがあかりを落とすように」', '“我想，它应该安静地结束，就像有人把灯调暗。”'] },
  { name: ['Anton Weil', 'アントン・ヴァイル', '安东·魏尔'], who: ['Has packed every evening and stayed every morning. His trunk is always beside the front door.', '毎晩荷造りをし、毎朝もう一泊する。トランクはいつも玄関のわき。', '每天晚上收拾行李，每天早上又决定多住一晚。他的行李箱总放在大门边。'],
    thing: ['A railway ticket in a wallet', '革入れの切符', '皮夹里的一张车票'], found: ['One way, to the sea. Never punched.', '海行きの片道切符。鋏は入っていない。', '去海边的单程票，从没检过。'],
    home: ['Somewhere a latch clicks shut, like a suitcase that is packed at last.', 'どこかで留め金がかちりと鳴った。ようやく荷造りの済んだ鞄のように。', '不知哪里，搭扣咔嗒一响，像一只终于收拾好的箱子。'],
    desk: ['“I never was good at leaving. Would you hold the door for me?”', '「去るのが、どうも苦手でね。ドアを押さえていてもらえますか」', '“我一向不擅长离开。能替我扶一下门吗？”'] },
];

/** What Matthias, the old porter, left written for every hour. */
export const HOURLY: Line[] = [
  ['To whoever does the last night:\nThe house closes tomorrow. Put it in order as always, five things are on the list. Then ring the bell on the desk.\nEvery hour, walk the rounds. If something is not as it was, put it right.\n\nMatthias, night porter', '最後の夜を勤める方へ\n宿は明日で閉じます。いつものようにととのえてください。仕事は五つ。済んだら受付のベルを。\nそのあとは一時間ごとに見回りを。いつもと違うところがあれば、直してください。\n\n夜番　マティアス', '致值最后一夜的人：\n旅馆明天就关门了。请照老样子收拾好，清单上有五件事，做完后按一下柜台上的铃。\n之后每个钟点巡一遍。哪里和原来不一样，就把它恢复原样。\n\n守夜人　马蒂亚斯'],
  ['Eleven o’clock. Now walk through all three floors.\nThe house book says how everything should be. If you find something that belongs to a guest, bring it to the right bedside.', '十一時。三つの階をすべて見て回ってください。\nいつもの姿は帳面に。お客様の忘れ物を見つけたら、その方の枕元へ。', '十一点。把三层楼都走一遍。\n平时的样子写在手册里。若捡到客人的东西，请送到那位客人的床头。'],
  ['Midnight. You ask who lives here, when nobody lives here.\nThey left by sleigh on a night like this one. The sleigh did not arrive. But none of them has checked out.', '真夜中。誰もいないのに誰がいるのか、とお思いでしょう。\nこんな夜、皆さんはそりで発ちました。そりは着きませんでした。けれど、どなたもまだ退房していないのです。', '午夜。你会问：明明没有人住，是谁在这里？\n他们在这样一个夜里乘雪橇离开。雪橇没有到。可是，谁也没有退房。'],
  ['One o’clock. They do no harm. They are only polite and a little lost.\nBe polite too. That is the whole secret of this profession.', '一時。あの方々は悪さをしません。礼儀正しく、少し迷っているだけです。\nこちらも礼儀正しく。この仕事の秘訣は、それだけです。', '一点。他们不会害人，只是彬彬有礼，又有些迷路。\n你也以礼相待就好。这一行的诀窍，不过如此。'],
  ['Two o’clock. From now on you may meet somebody.\nThe first time, I dropped my lamp. The guest picked it up for me.', '二時。ここからは、どなたかに会うかもしれません。\n私ははじめての夜、あかりを落としました。お客様が拾ってくださいました。', '两点。从现在起，你也许会遇见谁。\n我第一次遇见时，灯都掉了。是客人替我捡起来的。'],
  ['Three o’clock, the hour when one counts the doors.\nThere are seven rooms. Seven. If you count eight, do not go in to see who has moved in.', '三時。ドアの数を数えたくなる時刻です。\n客室は七つ。七つです。もし八つあっても、誰が越してきたのか見に入ってはいけません。', '三点，是会让人数门的钟点。\n客房有七间，七间。要是数出八间，别进去看是谁搬来了。'],
  ['Four o’clock. For thirty years I kept their lamps burning and did not have the heart to say it to them.\nPerhaps you have. At five they come down to the desk.', '四時。三十年、あかりを絶やさずにきました。けれど、あの一言を言う勇気がありませんでした。\nあなたなら言えるかもしれません。五時に、皆さんが受付へ下りてきます。', '四点。三十年来我一直替他们点着灯，却始终不忍心说出那句话。\n也许你可以。五点钟，他们会下楼来到柜台。'],
  ['Five o’clock. They are all there.\nEverybody gets his own key once more, to hand it back. That is how one checks out.\nTheir names are not on their coats. But you have carried their things all night.', '五時。皆さん、お揃いです。\nもう一度、それぞれの鍵を手渡して、返していただく。それが退房です。\n上着に名前は書いてありません。けれどあなたは一晩じゅう、皆さんの品を運んできました。', '五点。他们都来了。\n把各自的钥匙再交给他们一次，由他们还回来，这就算退房。\n外套上没有写名字。不过这一夜，你一直替他们送还东西。'],
];

export const ENDS: Record<string, Line> = {
  dawn: ['One after the other they lay their keys on the desk. Seven hooks, seven keys. Outside a sleigh bell rings, or it is only the ice.\nThe last one is an old man in a moss green coat. He looks at your lamp, then at you. “Thank you, colleague,” says Matthias, and holds the door for them all.\nAt six the sun rises. There are no footprints in the snow.', 'ひとり、またひとりと、受付に鍵を置いていく。七つの鉤に、七つの鍵。外でそりの鈴が鳴った。氷の音だったのかもしれない。\n最後に、苔色の上着の老人。あなたのあかりを見て、あなたを見る。「ありがとう、同僚よ」。マティアスはそう言って、皆のためにドアを押さえた。\n六時、日が昇る。雪の上に、足跡はなかった。', '他们一个接一个，把钥匙放在柜台上。七个挂钩，七把钥匙。门外响起雪橇的铃声，也许只是冰在响。\n最后一位，是穿苔绿色制服的老人。他看看你的灯，又看看你。“谢谢你，同行。”马蒂亚斯说着，替大家扶住了门。\n六点，太阳升起。雪地上没有一个脚印。'],
  stay: ['Some of them nod and go out into the grey morning. The others look at their keys, look at you, and climb the stairs again without a word. Nobody is angry.\nThe house will not be closed after all, the owner writes. Somebody keeps lighting the lamps.\nNext winter they will need a night porter.', '何人かはうなずき、灰色の朝へ出ていった。残りの方々は鍵を見て、あなたを見て、黙ってまた階段を上っていく。怒っている人はいない。\n宿は閉めないことになった、と持ち主から手紙が来た。誰かが、あかりをともしつづけているらしい。\n次の冬も、夜番がひとり要る。', '有几位点点头，走进灰蒙蒙的清晨。其余的人看看钥匙，看看你，又默默走上楼去。没有人生气。\n店主来信说，旅馆不关了，因为总有人把灯点着。\n明年冬天，还需要一位守夜人。'],
  eight: ['The lamp goes out, quite gently. When it burns again, you stand before a door on which there is a number after all: 8.\nThe key fits. The bed is made, your slippers stand beside it, and on the table lies the register, open at the empty line.\nIt is a good room. You sign.', 'あかりが、そっと消えた。もう一度ともったとき、あなたはドアの前にいた。番号がある。8。\n鍵が合った。ベッドはととのい、あなたの上ばきが揃えてある。机の上には宿帳。空いた行が、開かれている。\nいい部屋だ。あなたは署名する。', '灯轻轻地熄了。再亮起来时，你站在一扇门前。那扇门上有号码：8。\n钥匙正好合适。床已铺好，床边摆着你的拖鞋，桌上摊着登记簿，翻在空着的那一行。\n是个好房间。你签下了名字。'],
  down: ['The snow is deep, but the road leads down. Behind you nobody calls.\nAt the last bend you turn round. All the windows are dark. Then one lights up, on the top floor, and stays lit.\nThey wait. They are good at that.', '雪は深いが、道は下っている。誰も呼びとめない。\n最後の曲がり角でふり返る。窓はみな暗い。やがて最上階にひとつ、あかりがともり、消えずにいた。\n待っているのだ。待つことには、慣れている。', '雪很深，但路是往下的。身后没有人喊你。\n在最后一个弯道，你回过头。所有的窗都是黑的。然后，顶楼亮起了一盏，一直亮着。\n他们在等。他们很会等。'],
};
