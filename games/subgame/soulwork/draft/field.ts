// Draft, not read by the game: words of the second area, the Dropfields. Every text is [English, Japanese, Chinese], each written by itself.
// What it is all about: docs/FIELD.md. Same shape and same rules as content/items.ts and content/places.ts. Proof: check-words.mjs draft.
type Words = [en: string, ja: string, zh: string];

export const items: Record<string, { name: Words; use?: Words; text: Words }> = {
  // ───────── Arms ─────────
  pendulum: {
    name: ['Pendulum', '振り子', '钟摆'],
    use: ['Heavy, and it keeps its own time. Strike on its beat and every blow lands harder. Hurry it, and it goes soft.', '重い。自分の拍子を持っている。それに合わせて振るほど重く、急ぐと軽くなる。', '很重，有自己的快慢。跟着它的拍子，一下比一下重；抢拍就轻了。'],
    text: [
      'From a tall clock, thrown out for running slow.\nIt only ran slow in the evenings.',
      '背の高い時計の振り子。遅れるので捨てられた。\n遅れるのは、夕方だけだった。',
      '一座立钟的摆。钟走得慢，被扔了。\n它只在傍晚走得慢。',
    ] },
  'coat-stand': {
    name: ['Coat Stand', '外套掛け', '衣帽架'],
    use: ['Long, of middling weight. Heavy blow: catches a weapon between its hooks and wrenches it aside.', '長く、ほどほどの重さ。強攻撃で相手の得物を鉤に絡めとり、ねじり払う。', '很长，不轻不重。重击会用钩子卡住对方的兵器，拧到一边。'],
    text: [
      'Five hooks. On four of them the varnish is gone.\nAbove the fifth, somebody has painted a name.',
      '鉤は五つ。四つは塗りが剥げている。\n五つめの上には、名前が書いてある。',
      '五个钩子，四个磨得没有漆了。\n第五个上面写着名字。',
    ] },

  // ───────── The left hand ─────────
  umbrella: {
    name: ['Umbrella', '雨傘', '雨伞'],
    use: ['Very light. Open, it stops small blows from the front and from above. While you are light, it lets you down slowly.', 'とても軽い。開けば正面と頭上の軽い攻撃を防ぐ。身が軽いときは、ゆっくり降りられる。', '非常轻。撑开能挡正面和头顶的小招。身上轻的时候，可以撑着它慢慢落下。'],
    text: [
      'It never rains above the clouds. The cloth has never been wet.\nThe tip is worn down from walks.',
      '雲の上に雨は降らない。布は一度も濡れていない。\n石突きは、散歩で短くなっている。',
      '云上面不下雨，伞布从来没有湿过。\n伞尖倒是磨短了，天天拿着散步。',
    ] },
  casement: {
    name: ['Casement', '窓', '窗扇'],
    use: ['You can see through it. The first blow after a rest shatters the glass outward. The bare frame can only turn blows aside.', '構えたまま前が見える。休んだあと最初の一撃で硝子が外へ砕ける。枠だけになると、弾くことしかできない。', '举着也看得见前面。休息后头一次挨打，玻璃会向外碎开。剩下窗框，只能用来弹开。'],
    text: [
      'The pane is misted over, all but one round patch at the height of a forehead.',
      '硝子は曇っている。額の高さに、丸く曇っていないところがある。',
      '玻璃上蒙着一层雾，只有额头那么高的地方，圆圆的一块是清楚的。',
    ] },

  // ───────── Clothes: put over the edge at night ─────────
  'gown-head': {
    name: ['Nightcap', '寝帽子', '睡帽'],
    use: ['Next to no weight.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'There is a cord at the tip, for tying it to the bedpost.',
      '先に紐がついている。寝台の柱に、結んでおくためだ。',
      '帽尖上有一根细绳，是用来系在床柱上的。',
    ] },
  'gown-body': {
    name: ['Nightgown', '寝間着', '睡袍'],
    use: ['Next to no weight. Falling from a height hurts you far less.', 'ほとんど重さがない。高い所から落ちても、あまり傷つかない。', '几乎没有重量。从高处掉下来，伤得轻很多。'],
    text: [
      'Loops are sewn all round the hem, for the ropes.\nNone of them is torn.',
      '裾に、縄を通す輪がぐるりと縫いつけてある。\n破れた輪は、ひとつもない。',
      '下摆缝着一圈绳扣，是拴人用的。\n没有一个是扯断的。',
    ] },
  'gown-arms': {
    name: ['Sleeping Cuffs', '眠り帯', '睡觉用的腕带'],
    use: ['Next to no weight.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'Soft cuffs that keep a sleeper from drifting to the ceiling.\nOne is let out to the last hole. There is room in it for two hands.',
      '眠っている間に、天井へ浮かないための柔らかい輪。\n片方はいちばん外の穴で留めてある。手が、二つ入る。',
      '软软的腕带，免得睡着了飘到天花板上。\n有一只放到了最后一个扣眼，伸得进两只手。',
    ] },
  'gown-legs': {
    name: ['Slippers', '室内履き', '拖鞋'],
    use: ['Next to no weight.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'The soles are like new. The toes are scuffed.',
      '底は新品のようだ。つま先だけが、擦れている。',
      '鞋底还是新的，只有鞋尖磨毛了。',
    ] },

  // ───────── Clothes: those who carry things to the edge ─────────
  'mover-head': {
    name: ["Mover's Hood", '運び手の頭巾', '搬运工的头套'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Felt, with holes for the eyes and none for the mouth.',
      '毛氈の頭巾。目の穴はある。口の穴はない。',
      '毡子做的头套，留了眼睛的洞，没有留嘴的。',
    ] },
  'mover-body': {
    name: ["Mover's Coat", '運び手の上着', '搬运工的棉衣'],
    use: ['Of middling weight. Things that are thrown, or that fall on you, do little harm.', 'ほどほどの重さ。投げられた物や、落ちてきた物では、あまり傷つかない。', '不轻不重。扔过来的、掉下来的东西，伤不了你多少。'],
    text: [
      'Thickly padded, so that nothing gets scratched on the way to the edge.',
      '厚い綿入れ。縁まで運ぶあいだに、傷をつけないためだ。',
      '絮得很厚，搬到边上去的路上，不会磕坏东西。',
    ] },
  'mover-arms': {
    name: ["Mover's Gloves", '運び手の手袋', '搬运工的手套'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'White gloves, for running along the shelves.\nThey take whatever has no dust on it.',
      '白い手袋。棚をひと撫でするのに使う。\n埃のついていない物を、持ってゆく。',
      '白手套，用来在架子上抹一把。\n哪一件上没有灰，就搬走哪一件。',
    ] },
  'mover-legs': {
    name: ["Mover's Overshoes", '運び手の履き物', '搬运工的鞋套'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Felt soles, a finger thick. They come before the house is awake.',
      '底は指一本ぶんの毛氈。家の者が起きる前に、来る。',
      '鞋底是一指厚的毡子。他们来的时候，家里人还没有醒。',
    ] },

  // ───────── Charms ─────────
  'beam-star': {
    name: ['Beam Star', '竿の星', '秤星'],
    use: ['Weight you lay down draws foes over to look.', '下ろした重さに、敵が引き寄せられて見に行く。', '你放下的重量，会引敌人过去看。'],
    text: [
      'One point of a brass star from the great beam. Whole, it was as wide as a cartwheel.',
      '大竿から落ちた真鍮の星の、先のひとかけら。もとは車輪ほどもある。',
      '大梁上掉下来的铜星的一个尖。整颗有车轮那么大。',
    ] },
  doorbell: {
    name: ['Doorbell', '呼び鈴', '门铃'],
    use: ['Rings once, softly, when something hidden is close by.', '隠れているものが近くにいると、一度だけ小さく鳴る。', '附近有东西躲着的时候，会轻轻响一声。'],
    text: [
      'The button has been pressed hollow.\nThere was never a wire behind it.',
      '釦は、押されてくぼんでいる。\n裏に、線はつながれていない。',
      '按钮被按得凹下去了。\n后面从来没有接过线。',
    ] },
  thimble: {
    name: ['Thimble', '指ぬき', '顶针'],
    use: ['Turn a blow aside, and your next cut goes deeper.', '攻撃を弾いた直後の一太刀が、深く入る。', '弹开对方以后，紧跟着的那一刀更深。'],
    text: [
      'A strip of paper is folded inside, to make it fit a smaller finger.',
      '内側に、折った紙が挟んである。もっと細い指に合わせるためだ。',
      '里面垫着一条折好的纸，好让更细的手指也戴得住。',
    ] },

  // ───────── Used up ─────────
  pillow: {
    name: ['Feather Pillow', '羽根枕', '羽毛枕'],
    use: ['Drop it, then drop onto it: no harm done. Some things will run to catch it.', '先に落とし、その上へ飛び降りれば傷つかない。受けとめに走ってくるものもいる。', '先扔下去，再跳在上面，不会受伤。有的东西会跑过来接它。'],
    text: [
      'Washed so often that the flowers on the cover are gone.\nThe fingers still find them.',
      '洗いすぎて、覆いの花模様はもう見えない。\n指でなぞれば、まだわかる。',
      '枕套洗了太多次，绣的花已经看不出来。\n摸得出来。',
    ] },
  'house-keys': {
    name: ['Nineteen House Keys', '十九本の家の鍵', '十九把家门钥匙'],
    use: ['One of them must fit something.', 'どれか一本は、どこかに合うはずだ。', '总有一把，开得了哪里。'],
    text: [
      'All on one ring, each with a different scrap of ribbon.\nThe doors are all here.',
      'ひとつの輪に通してある。目印の端切れは、どれも違う。\n扉は、みんなここにある。',
      '串在一个圈上，每把系的布条都不一样。\n门都在这里。',
    ] },

  // ───────── For the table ─────────
  jam: {
    name: ['Plum Jam', 'すもものジャム', '李子酱'],
    use: ['Someone will know what to do with it.', '使い方を知っている人がいるはずだ。', '总有人知道怎么用。'],
    text: [
      '"For when you are back." The seal has not been broken.\nThe year on the label has been corrected six times.',
      '「帰ってきたら」と札にある。封は切られていない。\n年は、六回書き直してある。',
      '标签上写着：“等你回来再开。”封口没有动过。\n年份改了六次。',
    ] },
  tomato: {
    name: ['Windowsill Tomato', '窓辺のトマト', '窗台上的番茄'],
    use: ['Someone will know what to do with it.', '使い方を知っている人がいるはずだ。', '总有人知道怎么用。'],
    text: [
      'The pot broke when it landed. The plant has not noticed.',
      '落ちて、鉢は割れた。苗のほうは、気づいていない。',
      '花盆摔碎了。番茄没有发觉。',
    ] },

  // ───────── Kept, only to read ─────────
  'list-monday': {
    name: ["A Mover's List", '運び手の控え', '搬运工的单子'],
    text: [
      '"Monday. One chair. He always sits in the same one."\n"Tuesday. One husband. He asked where the chair was."',
      '「月曜。椅子、一脚。いつも同じのに座るため」\n「火曜。夫、一名。椅子はどこかと訊いたため」',
      '“星期一。椅子一把。他总是坐同一把。”\n“星期二。丈夫一名。他问椅子去哪了。”',
    ] },
  'slip-returned': {
    name: ['Return Slip', '返品票', '退回单'],
    text: [
      '"Tried on the pan before opening. The needle moved. Sent back down."\nIt is a printed form. Only the date is written in.',
      '「開門の前、皿に載せる。針、動く。下へ返す」\n刷り物の札だ。手で書いてあるのは、日付だけ。',
      '“开关之前上盘试过。指针动了。退回下面。”\n单子是印好的，只有日期是手写的。',
    ] },
  'notch-board': {
    name: ['Notched Board', '刻みのある板', '刻着道道的木板'],
    text: [
      'Four hundred and some notches, in neat rows.\nBelow them someone began again from one, with a different knife.',
      '四百あまりの刻みが、きれいに並ぶ。\nその下でまた、一から始まっている。別の小刀だ。',
      '四百多道刻痕，排得整整齐齐。\n下面又从一开始刻，换了一把刀。',
    ] },
  'letter-up': {
    name: ['A Letter, Not Sent', '出されなかった手紙', '没有寄出的信'],
    text: [
      '"Your lamp arrived. Not even cracked. It is quite all right down here."\n"Do not think of me too much. They check in the mornings."',
      '「ランプが届きました。ひびもありません。こちらは、ちっとも悪くないです」\n「あまり思い出さないこと。朝には、見回りが来ます」',
      '“你的灯到了，一点都没有裂。下面挺好的。”\n“不要太想我。他们早上会来查。”',
    ] },
};

export const places: Record<string, { name?: Words; text?: Words }> = {
  'rest-porch': { name: ['The West Porch', '西の軒先', '西门檐下'] },
  'rest-table': { name: ['The Laid Table', '支度のできた食卓', '摆好的桌子'] },

  'foe-shutin': { name: ['The Shut-In', '戸棚ごもり', '关着门的'] },
  'foe-catcher': { name: ['The Catcher', '抱きとめ', '接人的'] },
  'foe-rummager': { name: ['The Rummager', 'かきまわし', '翻东西的'] },
  'foe-household': { name: ['The Household', '一つ屋根', '一家子'] },

  // ───────── Boards that fell from above: polite, unreasonable ─────────
  'board-cup': { text: ['Residents are asked not to keep the same cup for more than a year.', '同じ湯呑みを、一年を越えてお使いにならぬよう', '同一只杯子，请不要用满一年。'] },
  'board-missing': { text: ['If someone is missing, kindly do not ask twice.', 'お姿の見えない方について、二度はお尋ねにならぬよう', '有人不见了，请不要问第二遍。'] },
  'board-morning': { text: ['Good morning. Please be as you were yesterday, or less.', 'おはようございます。昨日と同じか、それより軽く', '早上好。请和昨天一样，或者更轻。'] },
  // ───────── Written by those who live here ─────────
  'board-shadow': { text: ['When it gets dark over you, step aside.', '頭の上が暗くなったら、よけること', '头顶忽然暗了，就让一让。'] },
  'board-planks': { text: ['Holds a person, or his things. Not both.', '人か、荷物か。どちらかなら持つ', '托得住人，也托得住行李。不能一起。'] },
  'board-ours': { text: ['Occupied. We are only waiting for the walls.', '住んでいます。あとは壁だけです', '有人住。只差墙了。'] },

  // ───────── Looked at ─────────
  'look-chairs': { text: ['Chairs, all over the plain. Every one has been tipped back to look up.', '野いちめんの椅子。どれも、空を見上げる角度に傾けてある。', '满地的椅子。每一把都向后斜着，好抬头看。'] },
  'look-mat': { text: ['A doormat. No door, no wall. It is worn all the same.', '玄関の敷物。扉も壁もない。それでも、擦り切れている。', '一块门垫。没有门，也没有墙。它还是磨破了。'] },
  'look-marks': { text: ['Pencil marks climb the door frame, a little higher every year.\nThey go on past the top, onto a wall that is not here.', '戸口の柱に、背丈のしるし。年ごとに、少しずつ高い。\n上まで来て、その先の壁に続いている。壁は、ここにはない。', '门框上一道道量身高的铅笔印，一年一道。\n画到顶了，又接着画到墙上。墙不在这里。'] },
  'look-table5': { text: ['A table with five legs. None of them was added later.', '脚の五本ある机。あとから足した脚は、ない。', '一张五条腿的桌子。没有一条是后来加的。'] },
  'look-clocks': { text: ['Nine clocks, all ticking. No two agree, and nobody has set them right.', '時計が九つ。みな動いている。ひとつも合っていないし、合わせた跡もない。', '九座钟都在走，没有两座一样。也没有人去拨。'] },
  'look-plot': { text: ['A plot, fenced off, with a spade standing in it.\nThe ground has never been broken.', '囲いをした一画に、鋤が立ててある。\n土は、一度も掘られていない。', '围好的一块地，插着一把铲子。\n土从来没有动过。'] },
  'look-rope': { text: ['The rope goes all the way up to the city. The knot is down here.\nThere are fresh finger marks on it.', '縄は、上の都まで続いている。結び目は、こちらにある。\n新しい指の跡がついている。', '绳子一直通到上面的城。结打在这一头。\n上面有新的手指印。'] },
  'look-wardrobe': { text: ['A wardrobe, empty. The handle has been taken off the front and put on the inside.', '空の衣装戸棚。取っ手が表から外され、内側に付けてある。', '一只空衣柜。把手从外面拆下来，装到里面去了。'] },
  'look-mattress': { text: ['Mattresses, eight deep, just where the shadows fall.\nOnly the top one is clean.', '敷き布団が八枚、影の落ちる所に重ねてある。\nいちばん上の一枚だけ、汚れていない。', '床垫铺了八层，正好在影子落下来的地方。\n只有最上面那一层是干净的。'] },
  'look-wanted': { text: ['"Lost: a small blue cup, chipped, with a bird on it."\nLower down: "Lost: a cup." Lower still: "Lost."', '「探しています。青い小さな湯呑み。縁に欠け、鳥の絵」\n下に「探しています。湯呑み」。さらに下に「探しています」', '“寻物：蓝色小杯子，缺一个口，画着一只鸟。”\n下面一行：“寻物：杯子。”再下面：“寻物。”'] },
  'look-names': { text: ['Names on the door, each in a different hand.\nThey all have the same surname.', '戸口に名前が並ぶ。筆跡は、どれも違う。\n名字は、みな同じだ。', '门上写着一排名字，笔迹个个不同。\n姓都一样。'] },
  'look-seat': { text: ['The table is laid. One chair has been pulled out a little.', '食卓の支度ができている。椅子がひとつ、少しだけ引いてある。', '桌子摆好了。有一把椅子，往外拉开了一点。'] },
  'look-path': { text: ['A path, one person wide. It goes round things, and is straight everywhere else.', '人ひとりぶんの細道。物をよけるほかは、まっすぐ続く。', '一条小路，只有一个人宽。遇到东西就绕，别的地方都是直的。'] },
  'look-bolt': { text: ['The bolt is on this side. It has been wrapped in cloth.', '閂は、こちら側にある。布が巻いてある。', '插销在这一边，上面裹着布。'] },
};
