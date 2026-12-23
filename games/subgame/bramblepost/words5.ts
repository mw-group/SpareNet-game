// Bramblepost, the words of the last land, the Heart of the Brambles, and the end. Only text; land, rules and order stand elsewhere.
//
// How it goes:
//   1  The road and the hall; the finds tell what Jorun has done in ten years.
//   2  jorun-1: she sorts and hardly looks up. jorun-2: she sees the fifth letter, unopened, and will not open it: the name on it is
//      Odila's. She asks for the horn; in this hall it is heard as far as the hill.
//   3  The horn wakes the oldest bramble. It has grown out of this one letter and will not give it up: the Unopened.
//   4  The fight only opens the way. Then Odila stands in the door, and HOME5 is played (several people speak, so it is not a TALK key).
//      At the line marked in HOME5 the brambles open into roses, first one, then all, in every land.
//   5  Afterwards both sort. The answers come in (ANSWERS5), one for everybody who got a letter and has said thanks.
//   6  jorun-road, when the player leaves by the door: the last words of the game. Then end5.
//
// Which key when: jorun-1, jorun-2 (the second talk; both may follow at once), jorun-wait until the horn is blown,
// after HOME5 jorun-after and odila5-after, jorun-road once all answers are read or the player leaves.

import type { Line } from './words';

export const TALK5: Record<string, Line[]> = {
  'jorun-1': [
    ['(She does not look up.) Put it down there. On the left what has arrived, on the right what is still missing. The right side is a little fuller.', '（顔も上げずに）そこに置いて。左が届いたもの、右がまだのもの。右のほうが、ちょっと多いけど。', '（她头也不抬。）放那儿吧。左边是送到的，右边是还没送到的。右边稍微满一点。'],
    ['(Now she does look up.) You have a bag. There has been nobody here with a bag for ten years.', '（やっと顔を上げる。）かばん。……かばんを持った人が来たのは、十年ぶり。', '（这下她抬头了。）你背着邮包。这儿十年没来过背邮包的人了。'],
    ['I wrote a letter then, too. To my mother. One line. No answer came, so I went on sorting. Somebody has to.', '私も一通書いたの。母に。たった一行。返事が来なかったから、仕分けを続けた。誰かがやらないとね。', '当年我也写过一封信，给我妈。就一行。没有回音，我就接着分。总得有人分。'],
  ],
  'jorun-2': [
    ['That is my writing. (She turns the letter over.) The wax is whole.', '私の字だ。（手紙を裏返す。）封蝋が、割れてない。', '这是我的字。（她把信翻过来。）封蜡还是完整的。'],
    ['She never opened it. (It is quiet for a long time.) Then she never said no.', '開けてないんだ。（長い沈黙。）……じゃあ、断られたわけじゃ、なかったんだ。', '她没拆。（很久没有声音。）那她也就没说过“不来”。'],
    ['No, do not give it to me. A letter is opened by the one whose name is on it. I have no other rule left. Blow your horn. From here it is heard as far as the hill.', 'ううん、私に渡さないで。手紙は、宛名の人が開けるもの。残ってる決まりは、それだけ。ラッパを吹いて。ここからなら、丘まで聞こえるから。', '别，别给我。信要由收信人自己拆。我就剩这一条规矩了。吹号吧。在这座大厅里吹，山坡那边都听得见。'],
  ],
  'jorun-wait': [['Knock loudly, I wrote once. Well: blow loudly.', '「強くノックして」って、前に書いたっけ。じゃあ、強く吹いて。', '我以前写过：敲门用力点。那现在，吹响点。']],
  'jorun-after': [['She sorts by colour. By colour! (She says it the way other people hum.)', 'あの人、色で仕分けるの。色でよ！（鼻歌みたいな言い方だ。）', '她按颜色分信。按颜色！（她说这话的口气，像在哼歌。）']],
  'odila5-after': [
    ['She has a system. I have found four mistakes in it and said nothing. (She lays a letter in another pigeonhole.) Five.', 'あの子なりのやり方があるんだよ。間違いを四つ見つけたけど、黙ってる。（手紙を一通、別の棚へ移す。）五つだ。', '她有她的一套。我找出四个错，没吭声。（她把一封信挪到另一格。）五个。'],
  ],
  'jorun-road': [
    ['I have done up my bag. It is lighter than I remembered. Which way are you going?', 'かばんを背負ってみたの。思ってたより軽かった。あなたは、どっちへ行くの？', '我把邮包背上了，比我记得的要轻。你往哪边走？'],
    ['Good. Then I will take the other one.', 'わかった。じゃあ、私は反対側を回る。', '好。那我走另一边。'],
  ],
};

/** The scene in the hall after the fight. Who speaks ('' is the teller), then the line in three languages. */
export const HOME5: [who: 'odila' | 'jorun' | '', en: string, ja: string, zh: string][] = [
  ['', '(In the door stands Odila, with snow on her hat and sand in her shoes.)', '（戸口にオディラが立っている。帽子に雪、靴には砂。）', '（奥蒂拉站在门口，帽子上有雪，鞋子里有沙。）'],
  ['odila', 'I set out the evening after you did. On foot. My knees had a good deal to say about it.', 'あんたが発った次の晩に、私も出たのさ。歩いてね。膝がさんざん文句を言ってたよ。', '你走的第二天晚上，我就上路了。走来的。一路上膝盖的话可不少。'],
  ['odila', 'Give it to me. Quickly, before I think about it.', 'それをおくれ。早く。考えだす前に。', '把信给我。快，趁我还没多想。'],
  ['', '(She breaks the seal. Her hands know how. They have done it a thousand times, for other people.)', '（封蝋を割る。手つきは慣れたものだ。人の手紙でなら、何千回もやってきた。）', '（她掰开封蜡。手很熟练，这事她替别人做过上千回了。）'],
  ['odila', '“I cannot carry all this alone. Come.”', '「一人では運びきれません。来てください」', '“这么多，我一个人背不动。你来吧。”'],
  ['odila', 'Is that all? For ten years I have been afraid of a whole page.', 'これだけかい？十年間、びっしり一枚分、怖がってたのに。', '就这一句？我怕了十年，还以为是满满一页。'],
  ['jorun', 'I wanted to catch the evening post.', '夕方の便に、間に合わせたくて。', '我当时想赶上晚班邮件。'],
  ['odila', 'Well. Here I am.', 'まあ、ほら。来たよ。', '好了。我来了。'],
  ['jorun', 'You are late.', '……遅いよ。', '你来晚了。'],
  // Here the first bud opens over the desk; the rest follows it, faster and faster.
  ['odila', 'Everything is late here. (She takes off her coat and looks at the shelves.) So. Where do we begin?', 'ここじゃ何もかも遅れてるのさ。（外套を脱いで、棚を見渡す。）さて。どこから始める？', '这儿什么都晚。（她脱下外套，看了看那些架子。）好了，从哪儿开始？'],
];

/** The answers, addressed to Jorun: each can be read at the shelf ARRIVED when its writer has said thanks (orlo, ansgar, tenant, postman: when they have their letter). */
export const ANSWERS5: Record<string, Line> = {
  tobit: ['“It turns. There is bread. Tobit.”', '「回ってる。パンもある。トビト」', '“转起来了。有面包。托比特。”'],
  runa: ['“Two hundred and fourteen sheep in the sky. One of them is only pretending. Runa.”', '「空の羊は二百十四匹。一匹は、羊のふりをしてるだけ。ルーナ」', '“天上的羊共二百一十四只。其中一只是装的。露娜。”'],
  maren: ['“The light is burning. Tonight too. Maren.”', '「灯はともっています。今夜も。マーレン」', '“灯亮着。今晚也亮着。玛伦。”'],
  ansgar: ['“Visited somebody, as advised. It was loud. I am going again on Sunday. Ansgar.”', '「助言どおり、人を訪ねた。騒がしかった。日曜にまた行く。アンスガー」', '“遵照建议，去看了别人。很吵。星期天再去。安斯加。”'],
  berthe: ['“You have a glove of ours. He says there is no hurry. He says so every day. Berthe.”', '「うちの連中の手袋、あんたが持ってるだろう。急がないと本人は言ってる。毎日言ってる。ベルテ」', '“我们有只手套在你那儿。他说不着急。他每天都说。贝尔特。”'],
  orlo: ['“The candle has burnt down. I have bought two new ones. Orlo.”', '「ろうそくは燃え尽きたよ。新しいのを二本買った。オルロ」', '“蜡烛点完了。我又买了两支。奥洛。”'],
  ebba: ['“Arrived. Table moved. She has not noticed. Ebba.”', '「着いたよ。食卓は動かした。あの子は気づいてない。エッバ」', '“到了。桌子挪了。她没发现。艾芭。”'],
  nils: ['“I can write now! This is my fourth letter. Pepper has eaten the others. Nils.”', '「ぼく、字が書けるよ！これは四通目。ほかはペッパーが食べちゃった。ニルス」', '“我会写字啦！这是第四封，前面几封被胡椒吃了。尼尔斯。”'],
  femke: ['“Your stamp has been paid. No arguing. Femke.”', '「あなたの切手代、払っておきました。文句は受けつけません。フェムケ」', '“你欠的那张邮票，我付了。不许争。芬可。”'],
  joost: ['“Good morning. Joost.”', '「おはよう。ヨースト」', '“早上好。约斯特。”'],
  mirre: ['“The cat on number fifty-two is the captain. I asked. Mirre.”', '「五十二番の猫は、船長だったよ。聞いてみたの。ミレ」', '“第五十二号瓶子上的猫是船长。我问过了。米蕾。”'],
  tenant: ['(The wet print of a claw. Stamped, dated, correct in every way.)', '（ぬれたはさみの跡。切手も日付印も、何ひとつ不備がない。）', '（一个湿漉漉的钳子印。邮票、日戳，样样合格。）'],
  halvar: ['“The 10:15 left at 10:15. I thought you ought to know. Halvar.”', '「10 時 15 分発は、10 時 15 分に発車しました。お知らせまで。ハルヴァル」', '“10 点 15 分的车，10 点 15 分开了。特此告知。哈尔瓦。”'],
  signe: ['“Bread enclosed. Real bread. Signe.” (In the envelope there are crumbs and the marks of a small beak.)', '「パンを同封します。本物のパンよ。シグネ」（封筒には、パンくずと小さなくちばしの跡だけ。）', '“随信附上面包。真正的面包。西格妮。”（信封里只有面包屑，还有小鸟嘴的印子。）'],
  tove: ['“The postman has melted. He is coming back in October. Tove.”', '「郵便屋さん、とけちゃった。十月に戻ってきます。トーヴェ」', '“邮差化了。他十月回来。托薇。”'],
};

export const WORDS5: Record<string, Line> = {
  'goal5-hall': ['Follow the letters on the ground to the great hall', '地面の手紙をたどって大広間へ', '沿着地上的信，走到大厅'],
  'goal5-roots': ['Two more roots hold the gate: one comes from the west, one from the east. Break their hearts', '門を縛る根はあと二本。西と東の心臓を砕く', '大门还被两条根缠着，一条来自西边，一条来自东边。去打碎它们的心脏'],
  'goal5-root': ['One last root holds the gate: break its heart', '門を縛る根は残り一本。その心臓を砕く', '大门只剩最后一条根，去打碎它的心脏'],
  'goal5-jorun': ['Speak with the one who sorts', '仕分けている人と話す', '去和分信的人说话'],
  'goal5-horn': ['Blow the horn in the middle of the hall', '大広間の真ん中でラッパを吹く', '在大厅中央吹响邮号'],
  'goal5-fight': ['Break the hold of the oldest bramble', 'いちばん古いいばらをほどく', '挣开最老的荆棘'],
  'goal5-answers': ['Read the answers on the shelf by the door', '戸口の棚に届いた返事を読む', '看看门边架子上的回信'],
  'goal5-road': ['Speak with Jorun before you set out', '旅立つ前にヨルンと話す', '出发之前和约伦说句话'],
  unopened: ['The Unopened', '未開封', '未拆之信'], unopenedSeal: ['The seal gives way', '封がゆるんだ', '封蜡松动了'], unopenedDone: ['It lets go', 'いばらが手を離した', '它松手了'],
  bloom5: ['The brambles are in bloom', 'いばらが花をつけた', '荆棘开花了'],
  answer5: ['An answer from #', '#からの返事', '#的回信'], answers5: ['Answers: # of 15', '返事 # / 15', '回信 # / 15'],
  'box5-edge': ['Edge of the red land', '赤い土地の端', '红色土地的边缘'], 'box5-grove': ['Paper grove', '紙の木立', '纸树林'], 'box5-front': ['Before the great hall', '大広間の前', '大厅门前'], 'box5-hall': ['Great Sorting Hall', '大仕分け所', '大分拣厅'],
  end5: ['The post goes out', '郵便が出る', '邮件出发了'],
  endText5: ['There are still a great many letters. But there are two bags now, and a lamp in the window that burns for everybody who comes home late.', '手紙はまだたくさん残っている。でも、かばんは二つになった。窓の灯は、遅く帰る誰のためにもともっている。', '信还有很多很多。但现在有两个邮包了。窗口的灯一直亮着，留给每一个晚归的人。'],
  jorun: ['Jorun', 'ヨルン', '约伦'],
};

/** Signs and finds: one box each. The remark before each says where it should stand. */
export const FINDS5: Record<string, Line> = {
  // Over or beside the gate of the hall.
  'read5-gate': ['GREAT SORTING HALL. OPEN DAILY. PLEASE RING. (A bramble has grown through the bell and holds its tongue.)', '「大仕分け所。年中無休。ご用の方は鐘を」。（いばらが鐘の中まで伸びて、舌をつかんでいる。）', '“大分拣厅。每日开放。请摇铃。”（荆棘长进了铃铛里，紧紧抓着铃舌。）'],
  // Three shelves in a row, the third by far the longest: three spots or one.
  'read5-shelves': ['The shelves have labels. A short one: TOO LATE. A shorter one: MUCH TOO LATE. And one along the whole wall: NOT YET TOO LATE.', '棚には札がある。短い棚に「手遅れ」。もっと短い棚に「完全に手遅れ」。壁いっぱいの棚に「まだ間に合う」。', '架子上都有标签。一个短架子：“晚了。”一个更短的：“太晚了。”还有一个占满整面墙：“还来得及。”'],
  // Behind the last shelf.
  'read5-bed': ['A bed of empty post bags. Over it hangs a drawing: a house on a hill, a lamp in the window.', '空の郵便かばんを重ねた寝床。上に絵が掛かっている。丘の上の家と、窓の灯。', '一张用空邮包铺成的床。上方挂着一幅画：山坡上的房子，窗口亮着灯。'],
  // The desk.
  'read5-calendar': ['Ten calendars, one behind the other. In each the same day has a ring round it: “Mother’s birthday. Write?” And next to it: “First wait for the answer.”', '暦が十年分、重ねてある。どの年も同じ日に丸。「母の誕生日。手紙を書く？」。その横に「返事が来てから」。', '十本日历叠在一起。每本都圈着同一天：“妈妈生日。写信？”旁边写着：“先等回信。”'],
  // A pigeonhole of its own.
  'read5-glove': ['A pigeonhole with a single glove in it, left hand. On the label: “Somebody will be missing it.”', '棚の一マスに、手袋が片方だけ。左手だ。札には「困ってる人がいるはず」。', '一个格子里只放着一只手套，左手的。标签上写着：“总有人在找它。”'],
  // The pigeonhole next to it.
  'read5-stamp': ['An envelope with one stamp in it. “Toll house. Owed. ON THE WAY BACK.” The last words are underlined three times.', '切手が一枚入った封筒。「関所へ。借りの分。帰り道に」。最後の言葉には、線が三本引いてある。', '一个信封，里面有一张邮票。“还给海关。欠的。回去的路上还。”最后几个字下面画了三道线。'],
  // Under the chute.
  'read5-chute': ['Letters fall out of the pipe. Somebody has laid a pillow underneath.', '管から手紙が落ちてくる。その下に、誰かが枕を置いている。', '信从管子里掉下来。有人在下面垫了个枕头。'],
  // A young paper tree by the road.
  'read5-sapling': ['A very young paper tree. There is nothing on its leaves yet.', 'まだ若い紙の木。葉には、まだ何も書かれていない。', '一棵很小的纸树。叶子上还什么都没写。'],
};

// To be seen, without words (models that are there):
// - From the edge of the land to the hall single letters lie on the road, first one, then three, then drifts.
// - At Jorun's desk two stools; on the second one letters, stacked up to the height of a person who sits.
// - After HOME5 the second stool is free, and the lamp stands between the two.
// - After HOME5 roses on the giant brambles of all lands, also where a heart still beat.
