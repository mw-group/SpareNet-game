// Case 2, the footprints from the storehouse: beginning, false sentences, solution and end.
import type { Case } from './types';
import { cards } from './fuse-cards';
import { topics } from './fuse-talk';

export const fuse: Case = {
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
  cards,
  topics,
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
