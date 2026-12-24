// Every word of the game: English, Japanese, Chinese, each written on its own.
import type { Aid, Kind } from './rules';
type Line = [string, string, string];

export const WORDS: Record<string, Line> = {
  title: ['Rob East,\nMend West', '東の壁で\n西をふさぐ', '拆东墙\n补西墙'], sub: ['Not one brick more. Just the same bricks, somewhere else.', 'れんがは増えない。置き場所が変わるだけ。', '一块砖也不会多，只能换个地方。'],
  go: ['Man the wall', '壁を守る', '上城墙'], on: ['The map', '地図をひらく', '看地图'], help: ['How to play', 'あそびかた', '怎么玩'], close: ['All right', 'わかった', '知道了'],
  dark: ['Nightfall', '日が暮れる', '天黑'], come: ['Come on, then', 'さあ、来い', '来吧'], undo: ['Take it back', 'やっぱり戻す', '放回去'],
  need: ['{0} carts to get there, {1} left', '{0}台いる。残りは{1}台', '要 {0} 车，只剩 {1} 车'], none: ['No bricks here', 'ここには、れんががない', '这段没有砖了'], pick: ['Now tap where it goes', '次は、置きたい場所をおして', '再点一下要放的那一段'], empty: ['Nothing to take back', '戻すものがない', '没有可以放回去的'],
  // First town, step by step
  t1: ['They always ram the lowest piece. Drag a layer onto it.', 'いちばん低い壁にぶつかってくる。となりから一段、引っぱってきて。', '他们专撞最矮的一段。从旁边拖一层过来。'],
  t2: ['They look before they walk! Whatever you do by day, they see.', 'あいつらは、見てから来る。昼に動かすと、ぜんぶ見られるよ。', '他们先看，再走！白天怎么搬，他们都看得见。'],
  t2b: ['Now one piece is far too low for tonight\'s cart. Take it back.', '低すぎて、夜の一台では足りない。いちど戻そう。', '这下矮得太多，夜里一车补不上。先放回去。'],
  t4b: ['The arrows are fixed. Mend with the carts of the night!', '矢印はもう動かない。夜の荷車でふさいで！', '箭头钉住了，用夜里的车去补！'],
  t3: ['Then let them look. Now press Nightfall.', 'じゃあ、見せておこう。「日が暮れる」をおして。', '那就让他们看。按“天黑”。'],
  t4: ['Now they can\'t change their minds. One cart: drag a layer over!', 'もう行き先は変えられない。一台ぶん、引っぱってきて！', '现在他们改不了主意了。还有一车，快拖一层过去！'],
  t5: ['High enough. Let them come!', '高さは足りた。来てもらおう！', '够高了，让他们来吧！'],
  t6: ['Too many are coming. A lower piece by day would lure them elsewhere.', '人数が多すぎる。昼のうちに低い所を作れば、そっちへ行くよ。', '来的人太多。白天留一段更矮的，他们就会改去那里。'],
  held: ['The wall held. All of it.', '壁は、もった。全部。', '整面墙都守住了'], held1: ['The wall held', '壁は、もった', '守住了'], lost: ['They left a receipt', '借用書を置いていった', '他们留了一张借条'], lostSub: ['All ten sacks are gone. You borrowed nothing, but they will pay it back.', '麦は十袋ともなくなった。そのうち返すと書いてある。', '十袋粮都没了。上面写着：以后一定还。'],
  took: ['{0} sacks gone', '{0}袋、持っていかれた', '被扛走 {0} 袋'], safe: ['Not one sack gone', '一袋もとられなかった', '一袋也没丢'], left: ['{0} of 10 sacks left', '10袋のうち{0}袋が残った', '十袋粮剩下 {0} 袋'], gain: ['{0} more for the town', '町のたくわえに{0}袋', '多攒下 {0} 袋'],
  s3: ['Whole', '無傷', '整城'], s2: ['Steady', '堅い', '稳城'], s1: ['Standing', '残った', '守住'],
  night: ['Night {0} of {1}', '{1}夜のうち、{0}夜目', '第 {0} 夜，共 {1} 夜'], dawn: ['Good morning', 'おはよう', '天亮了'], again: ['Again', 'もういちど', '再来一次'], next: ['Next town', '次の町', '下一座城'], toMap: ['The map', '地図へ', '看地图'], pause: ['A short rest', 'ひと休み', '歇一下'], resume: ['Go on', 'つづける', '继续'], quit: ['Back to the map', '地図へもどる', '回地图'],
  rewind: ['Back to a morning', '前の朝へもどる', '回到前面的早晨'], rewindSub: ['A town replayed in parts can only be Steady, not Whole.', '戻ってやり直した町は「堅い」まで。「無傷」にはならない。', '退回去守的，最多得“稳城”，不算“整城”。'], morning: ['Morning {0}', '{0}日目の朝', '第 {0} 天早晨'],
  locked: ['Keep the towns before it first', '手前の町を守ってから', '先守住前面的城'], rules: ['{0} nights, {1} bricks', '{0}夜、れんが{1}段', '{0} 夜，{1} 层砖'], best: ['Best: {0} sacks left', 'いちばん残せたのは{0}袋', '最好剩下 {0} 袋'], start: ['Keep this town', 'この町を守る', '守这座城'], alone: ['No helper', '手伝いなし', '不带帮手'],
  town: ['Town store', '町のくら', '城里的仓'], store: ['{0} sacks', '{0}袋', '{0} 袋'], aids: ['Helpers', '手伝い', '帮手'], flags: ['Gate flags', '門の旗', '城门的旗'], slips: ['Receipts', '借用書', '借条'], take: ['Take along', '連れていく', '带上'], taken: ['Comes along', '同行中', '带着呢'], poor: ['{0} sacks short', 'あと{0}袋', '还差 {0} 袋'], flagSub: ['One more flag: {0} sacks', '旗をもう一本：{0}袋', '再插一面旗：{0} 袋'], allFlags: ['Twelve flags. The gate is full.', '旗は十二本。もう立てる所がない。', '十二面，城门插满了'], noSlips: ['No receipts. Nobody has ever carried a sack out of your towns.', '借用書はない。まだ一袋も持ち出されていない。', '一张也没有，还没人从你这里扛走过粮。'],
  nameless: ['Towns without a name', '名のない町', '没有名字的城'], nameSub: ['Same number, same town. Give it to a friend.', '同じ番号なら、同じ町。友だちに教えてもいい。', '号码一样，城就一样。可以告诉朋友。'], shuffle: ['Another', '別の町', '换一座'], streak: ['In a row: {0}   Longest: {1}', '連続{0}　最長{1}', '连守 {0} 座　最长 {1} 座'], number: ['No. {0}', '{0}番', '{0} 号'],
  aidWhere: ['Tap the piece for it', 'どの壁に使う？', '点一下要用的那一段'], aidDay: ['Only by day', '昼のうちだけ', '只有白天能用'], aidNight: ['Only after dark', '日が暮れてから', '天黑以后才能用'], aidOut: ['Used up here', 'この町では、もう使った', '这座城用完了'], lampWhere: ['Tap a piece next to where they are going', '行き先の、となりの壁をおして', '点他们要去的那段旁边的一段'], lampNo: ['Nobody is heading next to that', 'となりへ向かう隊がいない', '旁边没有人要来'], soupDone: ['Two of them stay for soup', '二人、鍋の前に残った', '两个人留下喝汤了'], shiftDone: ['Two more carts', '荷車が二台ふえた', '多了两车'], masonDone: ['Two extra. Don\'t ask where from.', '二つ余分に。出どころは聞くな。', '多两层，别问哪儿来的。'],
  e1: ['One morning all the campfires outside were out.', 'ある朝、外のたき火がみんな消えていた。', '有天早上，城外的营火全灭了。'], e2: ['The captain of the bulls came to the gate, with every receipt and twice as many sacks.', '牛の隊長が門に来た。借用書を全部と、倍の麦を持って。', '牛队长来到城门口，带着所有的借条，还有两倍的粮。'], e3: ['So the wall was moved once more. This time it became a table.', 'それで壁を、もう一度だけ動かした。今度は、長い机に。', '于是把墙又搬了一回，这次搭成一张长桌。'], e4: ['Not one brick more. It was just long enough.', 'れんがは増えていない。ちょうど、みんな座れた。', '一块砖也没多，刚好坐得下所有人。'], e5: ['Beyond the pond there are towns nobody has named yet.', '池の向こうには、まだ名のない町がある。', '水塘那边，还有一些没有名字的城。'], fin: ['Sit down', '席につく', '坐下'],
  keys: ['Keyboard: left and right choose a piece, Space picks up a layer and arrows carry it, Enter is nightfall, Z takes back, Tab shows the visitors.\nGamepad: stick, A picks up, X is nightfall, B rests; push down for the buttons.', 'キーボード：左右で壁をえらぶ。スペースで一段持ち、左右ではこぶ。Enterで日が暮れる。Zで戻す。Tabで敵を見る。\nパッド：スティックでえらぶ。Aで持つ、Xで日が暮れる、Bで休む。下で、ボタンへ。', '键盘：左右选一段，空格拿起一层，再按左右搬走；Enter 天黑，Z 放回去，Tab 看敌人。\n手柄：摇杆选，A 拿起，X 天黑，B 歇一下，往下推到按钮。'],
};
export const KINDNAMES: Record<Kind, Line> = { bull: ['Bulls', '牛の隊', '牛队'], snail: ['Snails', 'かたつむりの隊', '懒队'], mouse: ['Mice', 'ねずみの隊', '鼠队'], duck: ['Ducklings', 'あひるの子', '跟屁虫'], fox: ['Foxes', 'きつねの隊', '绕队'] };
export const KINDRULES: Record<Kind, Line> = {
  bull: ['ram the lowest piece in the whole town', '町でいちばん低い壁にぶつかる', '专撞全城最矮的一段'], snail: ['only look at the three pieces before their camp, and take the lowest', '目の前の三つしか見ない。その中で低い所へ', '只看营地门口三段，挑最矮的'], mouse: ['dig at the highest piece: there must be something behind it', 'いちばん高い壁をほる。奥に何かあると思ってる', '专挖最高的一段，以为后面有宝贝'],
  duck: ['go wherever most of the others go', 'ほかの隊が多く行く所へ、ついていく', '哪边人多，就跟到哪边'], fox: ['walk round and take the lowest of the three pieces on the far side', '反対側へ回って、そこの三つで低い所へ', '绕到营地对面，在那边三段里挑最矮的'],
};
export const TOWNNAMES: Line[] = [['Little Wheat', '小麦の村', '小麦村'], ['Stone Bridge', '石橋', '石桥'], ['Threshing Floor', '干し場', '晒谷场'], ['Mulberry Yard', '桑畑', '桑园'], ['Salt Well', '塩の井戸', '盐井'], ['Twin Towers', 'ふたつの塔', '双塔'], ['Sheepfold', '羊の囲い', '羊圈'], ['The Ferry', '渡し場', '渡口'], ['Dye Works', '染め場', '染坊'], ['Red Willow', '赤い柳', '红柳'], ['Potters\' Field', '陶器の町', '陶场'], ['Camel Bell', 'らくだの鈴', '驼铃'], ['Grape Trellis', 'ぶどう棚', '葡萄架'], ['Copper Market', '銅の市', '铜市'], ['Wind Gap', '風の口', '风口'], ['White Tower', '白い塔', '白塔'], ['Old Canal', '古い水路', '古渠'], ['Crescent Pool', '三日月の池', '弯月潭'], ['Gate Town', '関の町', '关城'], ['The Capital', '都', '都城']];
/** What the child says when one comes to a town. */
export const HELLO: Line[] = [
  ['Bulls. Three of them. They like it low.', '牛が三頭。低い壁が好きなんだ。', '来了三头牛，他们喜欢矮墙。'], ['When two bands pick the same piece, they add up.', '二つの隊が同じ所へ来たら、人数は足し算だよ。', '两队撞同一段，人数要加起来。'], ['Snails! They never walk further than they must.', 'かたつむりだ。遠くへは絶対に行かないよ。', '懒队来了，他们只看门口三段。'], ['Bulls by the pond, snails at the gate.', '牛と、かたつむり。だまし方は別々に。', '牛和蜗牛都来，要用两种办法骗。'],
  ['Mice dig where it is highest. The tower helps you.', 'ねずみは高い所をほる。塔のそばは、一人ぶん楽だよ。', '鼠队专挖最高的。哨楼旁边能少挡一个人。'], ['One low, one high. Both must hold.', '低い所と高い所、両方もたせてね。', '最矮和最高的，两段都得够。'], ['Ducklings follow the biggest crowd.', 'あひるの子は、多いほうについていく。', '跟屁虫哪边人多跟哪边。'], ['One snail can lead three ducklings away.', 'かたつむり一匹で、あひるを三羽つれていけるよ。', '用一个人，就能带走三个跟屁虫。'],
  ['Everybody on one piece. Then the whole town carries bricks for it.', 'みんなが一か所に来る。町じゅうで、そこへはこぼう。', '全撞在一段上，那就全城给它搬砖。'], ['Foxes come from the other side.', 'きつねは、反対側から来る。', '绕队从背面来。'], ['The wall is lopsided here. Never mind who did it.', 'ここの壁は、はじめからでこぼこ。だれのせいかは聞かないで。', '这里的墙一开始就高高低低，别问是谁弄的。'], ['Somebody in front, somebody behind.', '前にも、うしろにも。', '前面有人，后面也有人。'],
  ['A high wall with snails at the door.', '高い壁の前に、かたつむり。', '高墙的门口，偏偏站着懒队。'], ['Four low pieces. Which one do they get?', '低い所が四つ。どれを残そうか。', '四段矮的，留哪一段给他们？'], ['Six nights. Think of the last one too.', '六夜あるよ。最後の夜のことも考えて。', '一共六夜，要想着最后那夜。'], ['Twelve pieces, and a big tower.', '壁は十二。大きな塔がある。', '十二段墙，还有一座大哨楼。'],
  ['Take a breath. The canal is kind.', 'ひと息つこう。水路の町はやさしいよ。', '喘口气，这座城好守。'], ['Three towers. Let the bulls come to them.', '塔が三つ。牛を、そこへ呼ぼう。', '三座哨楼，把牛引到楼下来。'], ['High for four nights, even for two.', '四夜は高く、二夜は平らに。', '前四夜要高，后两夜要匀。'], ['On the last night they all come. So do we.', '最後の夜は、みんな来る。こっちも、みんないる。', '最后一夜他们全来，我们也全在。'],
];
export const NONAME: Line = ['Nobody has written this one down.', 'この町は、まだだれも書いていない。', '这座城还没有人写下来过。'];
export const AIDNAMES: Record<Aid, [Line, Line]> = {
  shift: [['Dun of the night shift', '夜番のトン', '夜班阿敦'], ['Two more carts in one night. Twice a town', 'ひと晩だけ荷車を二台ふやす。町ごとに二回', '这一夜多两车，每城两次']], paint: [['Sand the painter', '絵かきの砂', '画匠小砂'], ['Painted bricks: one piece looks two higher. Every night', 'れんがの絵をかけて、二段高く見せる。毎晩一回', '画上假砖，看着高两层，每夜一次']], rags: [['Granny Old-Clothes', '古着のばあさん', '旧衣婆婆'], ['Rags: one piece looks two lower. Twice a town', 'ぼろ布をかけて、二段低く見せる。町ごとに二回', '披上破布，看着矮两层，每城两次']],
  soup: [['Ironhead the cook', '鍋の鉄頭', '汤锅铁头'], ['Two of the biggest band stay for soup. Once', 'いちばん多い隊の二人を鍋で引きとめる。一回', '请最大的一队喝汤，少来两人，一次']], lamp: [['Hota with the lantern', '提灯のホタ', '提灯的阿萤'], ['After dark, leads one band one piece aside. Once', '夜、一隊をとなりの壁へつれていく。一回', '天黑后把一队引到隔壁一段，一次']], mason: [['Old Lou the mason', 'れんが屋のロウ', '砖匠老楼'], ['Two more layers from the start', 'はじめから、れんがが二段多い', '开头就多两层砖']],
};
/** What the captains say: arriving, held off, carrying something away. */
export const TALK: Record<Kind, [Line, Line, Line]> = {
  bull: [['Low wall. We like low wall.', '低い壁。低いの、好き。', '矮墙好，我们喜欢矮的。'], ['It was low a minute ago!', 'さっきまで低かったのに！', '刚才还是矮的！'], ['Heavy sacks. Good sacks.', '重い袋。いい袋。', '袋子重，是好袋子。']],
  snail: [['Is it far? Then no.', '遠い？ じゃあ、やめる。', '远吗？远就不去了。'], ['We came all this way. Three steps.', 'はるばる来たのに。三歩も。', '我们可是走了三步才来的。'], ['Carry it slowly, it\'s not a race.', 'ゆっくり運ぼう。急ぐ旅じゃない。', '慢慢扛，又不赶路。']],
  mouse: [['Nobody builds that high for nothing.', 'あの高さ、何かあるね。', '堆那么高，里面一定有东西。'], ['Bricks. Behind the bricks, more bricks.', 'れんがの奥に、れんが。', '砖后面，还是砖。'], ['Wheat! I said so.', '麦だ！ ほらね。', '是麦子！我说吧。']],
  duck: [['Where is everybody going?', 'みんな、どこ行くの？', '大家去哪儿呀？'], ['They sat down, so we sat down.', 'みんな座ったから、座った。', '他们坐下，我们也坐下。'], ['Everyone took one!', 'みんな持ってたから！', '大家都拿了嘛！']],
  fox: [['The front door is for guests.', '表の門は、お客さん用。', '前门是给客人走的。'], ['You looked behind you. Rude.', 'うしろを見るなんて、ずるい。', '你居然会回头看，真没礼貌。'], ['Nobody ever checks the back.', '裏口は、だれも見てない。', '后面从来没人看着。']],
};
/** The receipts, three from every captain. */
export const SLIPS: Record<Kind, [Line, Line, Line]> = {
  bull: [['Borrowed: wheat. How many: yes.', '借りたもの：麦。数：たくさん。', '借：麦子。几袋：有。'], ['We bumped the wall. Sorry, wall.', '壁にぶつかった。壁、ごめん。', '撞到墙了，跟墙说声对不起。'], ['Will bring back. Bulls remember.', 'かならず返す。牛は忘れない。', '一定还，牛记性好。']],
  snail: [['Will return this soon. Our soon.', 'すぐ返します。わたしたちの「すぐ」で。', '很快就还，按我们的快。'], ['The gate was near. Nice gate.', '門が近くて助かった。いい門だ。', '门很近，真是好门。'], ['Arrived home. It is next year.', '家に着いた。年が明けていた。', '到家了，已经是明年了。']],
  mouse: [['One sack, for research.', '一袋。研究のため。', '一袋，拿去研究。'], ['Hole filled in behind us. You\'re welcome.', '穴はうめておきました。お礼はいりません。', '洞已经填好了，不用谢。'], ['If there was no treasure, why was it so tall?', '宝がないなら、なぜあんなに高いの？', '没有宝贝，干吗堆那么高？']],
  duck: [['We owe you what they owe you.', 'みんなと同じだけ、借りました。', '他们欠多少，我们就欠多少。'], ['Signed: us too.', '署名：わたしたちも。', '签名：我们也是。'], ['We followed the sack home.', '袋についていったら、家でした。', '跟着袋子走，就到家了。']],
  fox: [['Please leave the back light on.', '裏の明かりは、つけておいて。', '麻烦后面给留盏灯。'], ['This is not a theft. It is a detour.', '盗みではない。寄り道だ。', '这不叫偷，叫绕路。'], ['You kept the front beautifully.', '表の守りは、見事でした。', '你们前面守得真好。']],
};
export const HELP: [Line, string][] = [
  [['The town has only so many bricks. Drag a layer to another piece; every piece it passes costs one cart. Or tap one piece, then the other.', 'れんがの数は決まっている。一段引っぱって、別の壁へ。ひとつとなりへ動かすごとに、荷車を一台使う。壁を順におしてもいい。', '砖就这么多。拖一层到别的地方，每过一段花一车。先点一段、再点另一段也行。'], 'move'],
  [['By day they watch your wall, and their arrows follow what you do. After nightfall the arrows are fixed, and you still have a cart or two.', '昼のあいだ、敵は壁を見ている。動かすたびに矢印が変わる。日が暮れると矢印は止まり、そこから荷車があと少し使える。', '白天他们看着你的墙，箭头跟着变。天黑以后箭头钉住，你还有一两车可以补。'], 'dusk'],
  [['A piece holds as many as it has layers. A tower helps its own piece and both neighbours. Each one too many carries off a sack.', '壁は、段の数だけ敵を止める。塔は、立っている壁と両どなりを助ける。あふれた人数だけ、麦の袋を持っていかれる。', '几层墙挡几个人。哨楼帮自己这段和左右两段。多出来几个人，就扛走几袋粮。'], 'count'],
  [['Bulls: the lowest piece. Mice: the highest.\nSnails: the lowest of three by their camp.', '牛は、いちばん低い壁。ねずみは、いちばん高い壁。\nかたつむりは、目の前の三つで低い壁。', '牛队撞最矮的，鼠队挖最高的。\n懒队在门口三段里挑最矮的。'], 'who1'],
  [['Foxes: like snails, but on the far side.\nDucklings: wherever most of the others go.', 'きつねは、反対側の三つで低い壁。\nあひるの子は、人の多いほうへ。', '绕队在对面三段里挑最矮的。\n跟屁虫去人最多的那一段。'], 'who2'],
  [['When two pieces are the same, they take the nearer one. Tap a camp to hear its habits, tap a night above to see who comes later.', '同じ高さなら、近いほうへ行く。野営をおすと、くせがわかる。上の夜をおすと、先の夜の敵が見える。', '一样高时去近的那段。点营地看他的脾气，点上面的夜看以后谁会来。'], 'look'],
];
