// Bramblepost, what people say. Every key is one meeting, every line one page of it. says() in world.ts chooses the key.

import type { Line } from './words';
import { FINDS2 } from './words2';
import { FINDS3, TALK3 } from './words3';
import { FINDS4, TALK4 } from './words4';
import { FINDS5, TALK5 } from './words5';

export const TALK: Record<string, Line[]> = {
  'odila-1': [
    ['So you are the new courier. You are late. Well, so is everything here. The last post went out ten years ago.', 'あんたが新しい配達人かい。遅かったね。まあ、ここじゃ何もかも遅れてる。最後の便が出たのは十年前さ。', '你就是新来的邮差？来晚了。不过这儿什么都晚：最后一班邮件，是十年前送的。'],
    ['Four letters have been lying in my drawer. For Tobit at the mill, for Runa with the sheep, for Maren at the lighthouse, for Ansgar out on the island.', '引き出しに手紙が四通眠ってる。粉ひきのトビト、羊飼いのルーナ、灯台のマーレン、島のアンスガー宛てだ。', '我抽屉里躺着四封信：给磨坊的托比特、牧羊的露娜、灯塔的玛伦，还有岛上的安斯加。'],
    ['Where a letter is not delivered, brambles grow. Nobody believes me. Then look out of the window, I say.', '手紙が届かないところには、いばらが生える。誰も信じやしない。だったら窓の外を見なって話さ。', '信没送到的地方就会长荆棘。没人信我。那就看看窗外吧。'],
    ['Take the letter opener, the big one. And fetch the post horn, it hangs on top of the old tower. A courier has to be heard.', 'その大きなペーパーナイフを持っておいき。それから古い塔のてっぺんに掛かってる郵便ラッパを取っておいで。配達人は聞こえなきゃいけない。', '带上那把大拆信刀。再去老塔顶上取邮号，它挂在那儿。邮差来了，得让人听见。'],
  ],
  'odila-2': [
    ['The horn hangs on top of the tower, up on the crag. Climb where the rock is bare, and get your breath back on every ledge.', 'ラッパは岩山の塔のてっぺんだ。岩肌を登って、平らなところで必ず息を整えるんだよ。', '邮号在岩山的塔顶。沿着光秃的岩壁爬，每到一个平台就喘口气。'],
    ['Down is quicker: jump, and once more in the air. The mail kite holds.', '帰りは早いよ。跳んで、空中でもう一度。郵便凧がちゃんと支えてくれる。', '下来就快了：跳起来，在空中再跳一次。邮政风筝靠得住。'],
  ],
  'odila-3': [
    ['There it is! I had forgotten how it shines. Blow it at whatever sleeps, and at whatever stands in your way.', 'それだよ！こんなに光るのを忘れてた。眠ってるものにも、道をふさぐものにも、吹いてやりな。', '就是它！我都忘了它有多亮。对着沉睡的东西吹，对着挡路的东西也吹。'],
    ['East of the crag stands the old sorting house, with three bells. When all three ring together, the hall opens. One of our tools is still in there.', '岩山の東に古い仕分け所があって、鐘が三つある。三つが一緒に鳴れば広間が開く。うちの道具がまだ中にあるんだ。', '岩山东边是旧分拣所，有三口钟。三口钟一起响，大厅就会开。里面还留着我们的一件工具。'],
  ],
  'odila-4': [
    ['With that knife and the horn you are a match for the wall in the north. It has closed the pass for ten years. Stand before it and blow.', 'その刃とラッパがあれば、北の壁にも負けやしない。十年も峠をふさいでる。前に立って、吹いておやり。', '有了这把刀和邮号，北边那道墙也拦不住你了。它堵了山口十年。站到它面前，吹响它。'],
  ],
  'odila-5': [
    ['The pass is open. I heard the horn all the way up here.', '峠が開いたね。ラッパの音はここまで聞こえたよ。', '山口开了。号声一直传到我这儿。'],
    ['There was a fifth letter. I read the name on it and put it back into the drawer. I did that, nobody else.', '本当は五通目があった。宛名を見て、引き出しに戻した。やったのは私だ。ほかの誰でもない。', '其实还有第五封信。我看了收信人的名字，又把它放回了抽屉。是我干的，不是别人。'],
    ['Deliver the others first. Then I will tell you whose it is. I need a little longer.', '先にほかの手紙を届けておくれ。そうしたら誰宛てか話す。もう少しだけ時間がいるんだ。', '先把别的信送到吧。到时候我告诉你那是给谁的。我还需要一点时间。'],
  ],
  'tobit-early': [['A post bag! Are you real? Odila up on the hill will want to see you first.', '郵便かばんだ！本物か？まず丘の上のオディラに会っておいで。', '邮包！你是真的吗？先去山坡上见见奥蒂拉吧。']],
  'tobit-letter': [
    ['For me? From my brother. “Does the mill still turn? When it turns, I will come and bake with you.”', '俺に？弟からだ。「風車はまだ回ってるか。回ってるなら、一緒にパンを焼きに帰る」', '给我的？是我弟弟写的：“磨坊还转吗？只要还转，我就回来和你一起烤面包。”'],
    ['It has stood still for years. The brambles on the hill to the east eat the wind. In the middle of them beats a heart.', 'もう何年も止まったままだ。東の丘のいばらが風を食ってる。その真ん中で心臓みたいなものが脈打ってるんだ。', '都停了好些年了。东边山丘上的荆棘把风都吃了，中间有颗心在跳。'],
    ['Its guards first, then the heart. Would you? I would like to write back without lying.', '先に見張り、それから心臓だ。頼めるか？嘘のない返事を書きたいんだ。', '先打守卫，再砍那颗心。你愿意吗？我想回一封不说谎的信。'],
  ],
  'tobit-ask': [['The hill to the east, just above the lake. As long as the heart beats there, not a breath of wind comes to me.', '東の丘、湖のすぐ上だ。あの心臓が動いてるうちは、風ひとつ来やしない。', '东边的山丘，就在湖上面。那颗心还在跳，我这儿就一丝风也没有。']],
  'tobit-thanks': [
    ['Do you hear that? It creaks! It turns! That is the finest noise in the world.', '聞こえるか？きしんでる！回ってる！世界一いい音だ。', '听见了吗？在吱呀响！转起来了！这是世上最好听的声音。'],
    ['Take these stamps. One I keep, for the letter to my brother.', 'この切手を持っていけ。一枚だけ残す。弟への返事の分だ。', '这些邮票你拿着。我留一张，给弟弟回信用。'],
  ],
  'tobit-after': [['My brother is coming in spring. I have already set out his apron.', '弟は春に帰ってくる。あいつの前掛けはもう出してある。', '弟弟春天就回来。他的围裙我已经拿出来了。']],
  'runa-early': [['Come closer, my eyes are bad. A courier? Then go to Odila on the hill first, child.', 'もっと近くへ。目が悪くてね。配達人かい？ならまず丘のオディラのところへお行き。', '走近点，我眼睛不好。邮差？那先去山坡上找奥蒂拉吧，孩子。']],
  'runa-letter': [
    ['Read it to me, will you? “Grandmother, I am learning the names of the stars. When I come home, you must show me the sheep of the sky.”', '読んでくれるかい？「おばあちゃん、星の名前を習っています。帰ったら空の羊を教えてね」', '念给我听好吗？“奶奶，我在学星星的名字。等我回家，你要指给我看天上的羊。”'],
    ['She was six. Now she is sixteen, and thinks I never answered.', 'あの子は六つだった。今は十六。私が返事をしなかったと思ってるだろうね。', '那时她六岁，现在十六了，还以为我从没回过信。'],
    ['The wood in the north has swallowed my pasture. If you break its heart, I can sit outside at night again and look up.', '北の森が牧場をのみ込んだ。あの心臓を断ってくれたら、また夜に外へ出て空を見られるよ。', '北边的林子把我的草场吞了。要是你能打碎它的心，我夜里又能坐在外面看天了。'],
  ],
  'runa-ask': [['North of here, where the trees stand close together. A big old stump guards it. Get behind him, he turns slowly.', 'ここから北、木が込み合ってるところだ。大きな古い切り株が番をしてる。後ろへ回りな。あれは振り向くのが遅い。', '从这儿往北，树最密的地方。一个老大的树桩守着。绕到它背后，它转身慢。']],
  'runa-thanks': [
    ['The pasture smells of clover again. Tonight I will count the sheep of the sky and write down every one of them for her.', '牧場がまたクローバーの匂いだ。今夜は空の羊を数えて、全部あの子に書いてやるよ。', '草场又有三叶草的香味了。今晚我要数天上的羊，一只一只写给她。'],
    ['Here, stamps. An old woman saves them up, one never knows.', 'ほら、切手だ。年寄りは取っておくものさ。いつか要るかもしれないからね。', '给，邮票。老太婆就爱攒着，说不定哪天用得上。'],
  ],
  'runa-after': [['Come by at night. From here one sees the whole flock.', '夜においで。ここからは群れが全部見えるよ。', '夜里来坐坐。从这儿能看到一整群呢。']],
  'maren-early': [['Post? Here? Odila must have found a brave one. Go and see her, then come back.', '郵便？ここに？オディラは勇敢な人を見つけたのね。まず会ってきて。それから戻って。', '邮件？送到这儿？奥蒂拉找到个胆大的。先去见她，再回来。']],
  'maren-letter': [
    ['From the harbour office. “The ship Constance arrives in the night of the new moon. Please keep the light burning.”', '港の事務所からだわ。「コンスタンス号、新月の夜に入港。灯をともしておかれたし」', '港务处来的：“康斯坦丝号新月之夜进港，请务必点亮灯塔。”'],
    ['Ten years ago. I had let the lamp rest that night. She turned back. I saw her go and never knew why.', '十年前の話ね。あの夜、灯を休ませていたの。船は引き返した。見送ったのに、理由がわからなかった。', '是十年前的事了。那晚我让灯歇着。船掉头走了，我看着它离开，一直不知道为什么。'],
    ['The brambles on the south shore creep up to my oil store. Break their heart, and the lamp burns every night from now on.', '南の浜のいばらが油の倉まで伸びてきてるの。あの心臓を断ってくれたら、これからは毎晩灯をともすわ。', '南边海滩的荆棘爬到我的油库了。打碎它们的心，从今往后我每晚都点灯。'],
  ],
  'maren-ask': [['Along the shore to the west, where the sand turns violet. You see it from the gallery.', '浜を西へ、砂が紫になっているところ。灯台の上からも見えるわ。', '沿着海滩往西，沙子发紫的地方。从灯塔上就看得见。']],
  'maren-thanks': [
    ['The lamp is lit. Perhaps nobody comes. But whoever comes will find the way.', '灯をともしたわ。誰も来ないかもしれない。でも来る人は、もう迷わない。', '灯点上了。也许没人会来。但只要有人来，就不会迷路。'],
    ['The stamps are for you. I will be writing to the harbour myself.', '切手はあなたに。港への手紙は、自分で書くわ。', '邮票给你。写给港口的信，我自己来写。'],
  ],
  'maren-after': [['Last night something blinked back, far out. I am quite sure.', 'ゆうべ、沖で何かが光を返したの。きっとそうよ。', '昨晚远处有什么回闪了一下。我很确定。']],
  'ansgar-early': [['Nobody swims out here by accident. If you carry no post yet, ask Odila.', '偶然ここまで泳いでくる者はいない。まだ手紙がないなら、オディラに聞け。', '没人会碰巧游到这儿来。你要是还没领信，就去问奥蒂拉。']],
  'ansgar-letter': [
    ['Hm. My own handwriting. I wrote to myself then, “open in ten years”. And exactly ten years it took.', 'ふむ。私の字だ。あのとき自分宛てに書いた。「十年後に開けよ」。ちょうど十年かかったわけだ。', '嗯，是我自己的字。当年我写给自己的：“十年后打开”。还真是正好十年。'],
    ['“If you are still alone on the island: that is long enough. Go and visit somebody.” What a know-all I was.', '「まだ島に一人でいるなら、もう十分だ。誰かに会いに行け」。偉そうな若造だったな。', '“如果你还一个人在岛上：够久了，去看看别人吧。”我那时候可真爱教训人。'],
    ['I know the bells of the sorting house, I cast them. Horn or blade, both wake them. Begin with the one that is hardest to reach.', '仕分け所の鐘は私が鋳た。ラッパでも刃でも目を覚ます。一番行きにくい鐘から始めるといい。', '分拣所的钟是我铸的。吹号、用刀敲都能唤醒。从最难够到的那口开始。'],
  ],
  'ansgar-ask': [['Three bells, forty seconds. First the one on the high plinth, then the others. Or stand in the middle of the court and turn round with the horn.', '鐘は三つ、時間は四十秒。まず高い台の鐘、それから残りだ。中庭の真ん中でラッパを吹きながら回る手もある。', '三口钟，四十秒。先敲高台上那口，再去敲另外两口。或者站在院子中间，转着圈吹号。']],
  'ansgar-after': [['I heard all three. The left one is tuned a little low. Tomorrow I shall row over and see Tobit.', '三つとも聞こえた。左のが少し低いな。明日は舟でトビトに会いに行くとしよう。', '三口我都听见了。左边那口音低了点。明天我划船去看看托比特。']],
  hanne: [['Stamps? I take them. Paper is worth more than iron here. Let me see that blade.', '切手かい？もらうよ。ここじゃ鉄より紙のほうが値打ちがある。どれ、刃を見せてごらん。', '邮票？我收。这儿纸比铁值钱。来，让我看看你的刀。']],
  pim: [
    ['Are you a real courier? Then you can catch the paper birds! They are letters that did not want to wait any longer.', '本物の配達人？じゃあ紙の鳥をつかまえられるね！待ちきれなくなった手紙なんだよ。', '你是真的邮差吗？那你能抓住纸鸟！它们是等不及了的信。'],
    ['They fly away twice, and then they are tired. I counted twelve.', '二回逃げたら、もう疲れちゃうの。数えたら十二羽いたよ。', '它们会飞走两次，然后就累了。我数过，一共十二只。'],
  ],
  'odila-6': [
    ['All four. I counted along at the window. Now I have no excuse left.', '四通とも届いたね。窓から数えてたよ。これでもう、言い訳はなくなった。', '四封都送到了。我在窗边一封封数着。这下我没借口了。'],
    ['Here is the fifth. The name on it is mine. My daughter wrote it. Jorun, the last courier.', 'これが五通目だ。宛名は私。書いたのは娘のヨルン、最後の配達人さ。', '这是第五封。收信人是我，写信的是我女儿约伦，最后一位邮差。'],
    ['I never opened it. I was afraid of what stands in it, and every year I was a little more afraid.', '開けられなかった。何が書いてあるか怖くてね。一年たつごとに、もっと怖くなった。', '我一直没拆。怕里面写的话，一年比一年更怕。'],
    ['Take it with you. She went north. If you find her, you will know what to do with it.', '持っていっておくれ。あの子は北へ行った。見つけたら、どうすればいいか、あんたにはわかるさ。', '你带上它吧。她往北去了。找到她的时候，你会知道该怎么做。'],
  ],
  'odila-7': [['Still here? Go north. I will keep the lamp in the window lit, this time for two.', 'まだいたのかい。北へお行き。窓の灯はともしておくよ。今度は二人分ね。', '还在这儿？往北走吧。窗口的灯我会一直点着，这回是给两个人点的。']],
  // ───────── Slatemoor ─────────
  'berthe-1': [
    ['A courier. The last one stood just where you stand, ten years ago. Then the fog came in behind her.', '配達人か。前の人もちょうどそこに立ってた。十年前だ。そのあと、後ろから霧が来た。', '邮差啊。上一位也站在你这个位置，十年前的事了。后来雾就从她身后漫过来了。'],
    ['Jorun was her name. She carried our letters up the winding tower, above the fog, so that they would stay dry. The bag is still up there.', 'ヨルンといった。手紙が濡れないように、霧より高い巻き上げ塔の上へ運んだんだ。かばんは今もそこにある。', '她叫约伦。怕信受潮，她把我们的信背上了卷扬塔，那儿比雾还高。邮包到现在还在上面。'],
    ['The way there leads through the bog, and in this fog nobody finds it. Ask Orlo, east of here. He used to keep the lamps.', '塔への道は沼を通る。この霧じゃ誰にも見つけられない。東のオルロに聞きな。昔、灯の番をしてた。', '去塔的路要穿过沼泽，这么大的雾谁也找不着。去问东边的奥洛，以前灯都归他管。'],
  ],
  'berthe-2': [['The bag lies at the very top of the winding tower. The lamps show the way there, and Orlo knows the lamps.', 'かばんは巻き上げ塔のいちばん上だ。灯が道を教えてくれる。灯のことならオルロだよ。', '邮包就在卷扬塔最顶上。灯会给你指路，灯的事问奥洛。']],
  'berthe-letter': [
    ['From the night shift. “We got out through the north gallery, all eleven. Do not wait at the shaft, Berthe. Go home.”', '夜番の連中からだ。「北の坑道から出られた。十一人全員だ。ベルテ、縦坑で待つな。家へ帰れ」', '是夜班那帮人写的：“我们从北边的坑道出来了，十一个人全在。贝尔特，别守在井口了，回家吧。”'],
    ['All eleven. For ten years I thought the water had taken them. Give me a moment.', '十一人全員。十年間、水にのまれたと思ってた。ちょっと待ってくれ。', '十一个，全在。十年了，我一直以为他们被水吞了。让我缓一缓。'],
    ['Then the pit may be drained at last. The pump house stands north-west. The west sluice wakes the pump, the east one feeds it, the middle one lets go.', 'それなら、もう水を抜いていい。北西に揚水場がある。西の水門でポンプが起き、東で水が入り、真ん中で流れ出す。', '那矿坑终于可以放水了。水泵房在西北边。西闸叫醒水泵，东闸给它喂水，中间那道放水。'],
    ['Jorun went down to look for my men. The clasp of her kite must still lie at the mouth of the mine. With it one gets over the gorge.', 'ヨルンはうちの連中を捜しに下りていった。凧の留め金が、まだ坑道の入口にあるはずだ。あれがあれば峡谷を越えられる。', '约伦下去找过我的人。她风筝上的扣环应该还在矿洞口。有了它，就能飞过峡谷。'],
  ],
  'berthe-pump': [['West wakes it, east feeds it, the middle lets go. In any other order they all fall shut. That was my idea, sorry.', '西で起こして、東で入れて、真ん中で流す。順番が違うと全部閉じる。考えたのは私だ。悪いね。', '西闸叫醒，东闸喂水，中间放水。顺序错了就全部落下。这主意是我出的，抱歉。']],
  'berthe-ask': [['My men set up the slates on the crag in the east, one for every year below ground. Brambles sit between them now. Break their heart, and I will go up and add the next one.', '東の岩山の石板は、うちの連中が立てた。地下で働いた一年に一枚ずつ。今はいばらが居座ってる。心臓を断ってくれたら、次の一枚を立てに行く。', '东边岩山上的石板是我的人立的，在地下干一年就立一块。现在荆棘占了那儿。你打碎它的心，我就上去再立一块。']],
  'berthe-thanks': [
    ['One can see the crag from my door again. They stand quite straight. I had told them so: a slate stands when one means it.', '戸口からまた岩山が見える。まっすぐ立ってるだろう。言ったとおりだ。本気で立てた石は倒れない。', '从我家门口又能望见那座岩山了，石板立得笔直。我早说过：用心立的石头不会倒。'],
    ['Here. And if your blade is blunt, come by. I have sharpened drills for thirty years.', '取っておきな。刃が鈍ったら寄っていけ。三十年、削岩の刃を研いできたんだ。', '拿着。刀要是钝了就来找我，我磨了三十年的钻头。'],
  ],
  'berthe-after': [['I wrote to all eleven. Eleven stamps! That is what I call a good reason to be poor.', '十一人みんなに書いたよ。切手が十一枚だ！貧乏するなら、こういう理由がいい。', '我给十一个人都写了信。十一张邮票！为这个穷一点，值。']],
  'orlo-1': [
    ['Quiet. Do you hear how the bog breathes? Since the lamps went out it has been breathing fog.', '静かに。沼の息が聞こえるかい。灯が消えてから、霧を吐くようになった。', '嘘，听见沼泽在呼吸了吗？自从灯灭了，它呼出来的就是雾。'],
    ['The lamp behind my hut still burns. Take a flame from it, carry it to the next lamp and light that. Five of them, all the way to the tower.', '小屋の裏の灯だけは燃えてる。そこから火をもらって、次の灯へ運んでともすんだ。塔まで五つある。', '我屋后那盏灯还亮着。从它那儿取火，带到下一盏灯点上。一共五盏，一直通到塔下。'],
    ['A carried flame does not live long. Water puts it out, and every blow takes a piece of it. I used to run. My knees no longer do.', '持ち運ぶ火は長くはもたない。水に入れば消えるし、打たれれば縮む。昔は走ったものさ。もう膝が言うことを聞かない。', '拿在手里的火撑不久。碰到水就灭，挨一下就短一截。以前我都是跑着点的，现在膝盖不听话了。'],
  ],
  'orlo-2': [
    ['From every lamp that burns you may take a new flame. So you never have to begin from the beginning.', '燃えてる灯なら、どれからでも火をもらえる。最初からやり直すことはないよ。', '只要是亮着的灯，都能重新取火，不用每次从头来。'],
    ['And the lanterns that float about by themselves, those are not mine. What they throw can be struck back.', 'それから、勝手に漂ってる灯籠は私のじゃない。投げてくる光は打ち返せるよ。', '还有，那些自己飘来飘去的灯笼可不是我的。它们扔过来的光，可以打回去。'],
  ],
  'orlo-3': [['I can see the tower from my chair. The tower! From my chair! Go on up, the bag must be right at the top.', '椅子に座ったまま塔が見える。塔がだよ！さあ登っておいで。かばんはてっぺんにあるはずだ。', '我坐在椅子上就能看见塔。塔啊！坐着就能看见！快上去吧，邮包应该就在最顶上。']],
  'orlo-letter': [
    ['From Jorun. “Dear Orlo, every night you light the lamps for others. Who lights one for you?”', 'ヨルンからだ。「オルロさん、毎晩みんなのために灯をともしていますね。あなたの灯は、誰がともすのでしょう」', '是约伦写的：“亲爱的奥洛，你每晚都替别人点灯。那谁来替你点一盏呢？”'],
    ['There is a candle in the envelope. A quite small one. She must have written this up there, before she went on north.', '封筒に小さなろうそくが入ってる。北へ向かう前に、塔の上で書いたんだね。', '信封里有一支蜡烛，小小的。这一定是她往北走之前，在塔上写的。'],
    ['I will not burn it. Or yes, I will. That is what she meant.', 'これは燃やさずに取っておこう。いや、やっぱりともそう。そういうつもりでくれたんだ。', '我舍不得点它。不，还是点吧。她就是这个意思。'],
  ],
  'orlo-after': [['Tonight the little candle stood in my window. Three people waved from the path. Three!', 'ゆうべ、窓辺に小さなろうそくを置いたんだ。道から三人が手を振ってくれた。三人もだよ！', '昨晚我把小蜡烛放在窗前，路上有三个人朝我挥手。三个呢！']],
  'ebba-early': [['Mind your feet, this is all bog. Post? There has not been any since Jorun. Berthe in the village knows more about it.', '足元に気をつけて、このあたりは全部沼だよ。郵便？ヨルンが来なくなってから一通もない。村のベルテが詳しいよ。', '小心脚下，这一片都是沼泽。信？约伦走了以后就没来过。村里的贝尔特知道得多些。']],
  'ebba-letter': [
    ['From my sister on the coast! “Twice a day the sea comes in at my door and goes out again. It is not so bad. It sweeps the floor.”', '海辺の妹からだ！「一日に二回、海が戸口から入ってきて、また出ていきます。悪くないわよ。床を掃いてくれるもの」', '是海边的妹妹写的！“海水每天从我家门口进来两回，又退出去。其实不坏，顺便把地扫了。”'],
    ['“Send me peat, the wood here never dries.” For ten years she has sat there in the cold and thought I was cross with her.', '「泥炭を送って。こっちの薪は乾かないの」だって。十年も寒い部屋で、姉さんは怒ってるって思ってたんだ。', '“给我寄点泥炭吧，这儿的柴总也晾不干。”十年了，她在那儿挨冻，还以为我在生她的气。'],
    ['The best peat lies on the island in the bog, and right there a heart is beating. If you break it, I start digging the same day.', 'いちばんいい泥炭は沼の中の島にある。でもそこで心臓が脈打ってる。断ってくれたら、その日のうちに掘るよ。', '最好的泥炭在沼泽中间的小岛上，偏偏那儿有颗心在跳。你把它打碎，我当天就去挖。'],
  ],
  'ebba-ask': [['The island lies west of here. A narrow path leads to it from the third lamp. Two of those lanterns keep watch.', '島はここから西だよ。三つ目の灯から細い道が続いてる。灯籠が二つ、見張ってる。', '小岛在西边，第三盏灯那儿有条窄路过去。有两只灯笼怪守着。']],
  'ebba-thanks': [
    ['Smell that? Fresh peat. No, you need not say that it smells good. It smells of my sister’s warm kitchen.', 'この匂いわかる？掘りたての泥炭だよ。いい匂いって言わなくていいって。私には妹の暖かい台所の匂いなんだ。', '闻到了吗？刚挖的泥炭。不用勉强说好闻。在我鼻子里，这是妹妹家暖和的厨房。'],
    ['These are for you. If you ever get to the coast: her name is Femke, and she mends nets.', 'これ、受け取って。いつか海辺に行ったら、妹はフェムケ。網を直してるよ。', '这些给你。要是哪天你到了海边，她叫芬可，补渔网的。'],
  ],
  'ebba-after': [['Six sacks are packed. On the seventh I am sitting myself. I am going along.', '六袋詰めたよ。七袋目には私が座ってる。一緒に行くんだ。', '装好六袋了。第七袋上坐着我自己，我也跟着去。']],
  'nils-early': [['Shh, Pepper is asleep standing up. Are you the post? Berthe says the post is all up in the tower.', 'しーっ、ペッパーが立ったまま寝てる。郵便の人？手紙はぜんぶ塔の上だって、ベルテが言ってた。', '嘘，胡椒站着睡着了。你是邮差吗？贝尔特说信全在塔上呢。']],
  'nils-letter': [
    ['“To Nils, for the day on which he can read.” That is me! I can read! I have been able to for ages!', '「ニルスへ。字が読めるようになった日に」。ぼくだ！読めるよ！もうずっと前から読めるんだ！', '“给尼尔斯，等他识字那天再看。”是我！我识字！早就识字了！'],
    ['“Always follow the goat with the bent ear. She finds the way home, even when you do not. Your grandfather.”', '「耳の曲がった山羊についていけ。おまえが迷っても、あいつは家を見つける。じいちゃんより」', '“跟着弯耳朵的山羊走。你迷了路，它也认得家。爷爷。”'],
    ['Pepper has a bent ear! But she stopped going home by the quarry. There is a heart on the upper terrace, she is afraid of it. So am I, a bit.', 'ペッパーの耳、曲がってる！でも採石場の道は通らなくなったんだ。上の段に心臓があって、怖がってる。ぼくも、ちょっとだけ。', '胡椒的耳朵就是弯的！可它不肯再走采石坑那条路了。上层平台有颗心，它怕。我也有一点点怕。'],
  ],
  'nils-ask': [['Down into the quarry and right along the upper terrace, all the way round. The stone crab there only looks forward. Pepper found that out.', '採石場へ下りて、上の段をぐるっと回った先だよ。石の蟹は前しか見てない。ペッパーが見つけたんだ。', '下到采石坑，沿着上层平台一直绕过去。那只石蟹只会看前面，是胡椒发现的。']],
  'nils-thanks': [
    ['She went home by herself! And I just walked behind her. That is the best way to walk, says Grandfather. Well, he wrote it.', 'ペッパーが自分で帰ったんだ！ぼくは後ろを歩いただけ。それがいちばんいい歩き方だって、じいちゃんが言ってた。書いてた、だね。', '它自己走回家了！我就跟在后面。爷爷说，这样走路最好。嗯，是写的，不是说的。'],
    ['I have saved up stamps. You can have them, I have nobody to write to. Yet!', '切手、ためてたんだ。あげる。書く相手がいないから。まだ、ね！', '我攒了些邮票，都给你。我没人可写信。现在还没有！'],
  ],
  'nils-after': [['I am teaching Pepper to read. She has eaten the A and the B.', 'ペッパーに字を教えてるんだ。もう「あ」と「い」を食べちゃった。', '我在教胡椒认字。“一”和“二”已经被它吃掉了。']],
  pepper: [['Mehhh. (Pepper sniffs at the post bag and decides against it.)', 'めえええ。（ペッパーは郵便かばんの匂いをかいで、やめておくことにした。）', '咩——（胡椒闻了闻邮包，决定还是不吃了。）']],
};
// The other lands, and what can be read there: one page each.
Object.assign(TALK, TALK3, TALK4, TALK5);
for (const finds of [FINDS2, FINDS3, FINDS4, FINDS5]) for (const [id, line] of Object.entries(finds)) TALK[id] = [line];
