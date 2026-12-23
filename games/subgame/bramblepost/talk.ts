// Bramblepost, what people say. Every key is one meeting, every line one page of it. says() in world.ts chooses the key.

import type { Line } from './words';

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
};
