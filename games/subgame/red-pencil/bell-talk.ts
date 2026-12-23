// Case 1, the bell that did not ring: what can be asked, and what everybody answers.
import type { Topic } from './types';

export const topics: Topic[] = [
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
