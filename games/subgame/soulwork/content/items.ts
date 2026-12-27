// What the things of the first three areas are called, what they do, and what one sees on them. Every text is [English, Japanese, Chinese], each written by itself.
// `use` is plain: how it wants to be played, and roughly how heavy it is. `text` never explains: it shows something and leaves the rest to the player.
// Numbers stand in gear.ts under the same ids. What must not be said aloud in the first area: docs/TRACES.md, for the others docs/FIELD.md and docs/PILLAR.md. Proof: check-words.mjs.
type Words = [en: string, ja: string, zh: string];
interface Item { name: Words; use?: Words; text: Words }

const items: Record<string, Item> = {
  // ───────── Arms ─────────
  sword: {
    name: ["Gate Clerk's Sword", '関役人の直剣', '关吏直剑'],
    use: ['Neither light nor heavy. Heavy blow: half a step back, then a thrust.', '軽くも重くもない。強攻撃は半歩退いてからの突き。', '不轻不重。重击会先退半步，再刺出去。'],
    text: [
      'Issued to every clerk at the Weighing Gate. The blade is marked off like a ruler.\nThe edge is as good as new. The marks are nearly worn away.',
      '量り関の役人に渡される剣。刀身に目盛りが刻んである。\n刃はほとんど減っていない。減っているのは目盛りのほうだ。',
      '验重口发给关吏的剑，剑身刻着一道道刻度。\n剑刃还很新，刻度快要磨平了。',
    ] },
  hook: {
    name: ['Cargo Hook', '荷鉤', '货钩'],
    use: ['Short and slow to start: carry a shield. Heavy blow: splits shields and shut doors, then hooks the foe in, or down.', '短く、出が遅い。空いた手に盾を。強攻撃は盾も閉じた戸も割り、鉤で引き寄せる。浮くものは引き下ろす。', '短，起手慢，另一只手最好拿着盾。重击劈得开盾和关着的门板，再把对方钩过来，飘着的钩下来。'],
    text: [
      'The hook draws a crate in, the blade cuts it loose.\nWhen someone grew too light and drifted off the ledge, the dockers hooked them back. In the early days they got there in time.',
      '鉤で吊り荷をたぐり寄せ、刃で縄を切る。\n軽くなりすぎた者が崖から流されると、荷役がこれで引き戻した。はじめのうちは、間に合っていた。',
      '钩子把吊着的货箱拉近，斧刃砍断捆绳。\n有人太轻，从崖边飘出去，吊货的就用它拽回来。起初都还来得及。',
    ] },
  pole: {
    name: ['Steelyard', '竿秤', '秤杆'],
    use: ['Long. Thrusts from behind a shield. The point bites best two steps off. Heavy blow: a full sweep, which walls will stop.', '長い。盾を構えたまま突ける。二歩離れて先端を当てると深い。強攻撃はぐるりと薙ぐが、壁に当たる。', '很长，举着盾也能刺。隔两步用尖扎最疼，贴近了只剩杆子。重击横扫一圈，会磕到墙。'],
    text: [
      'The iron beam of a scale, one end ground to a point.\nThe cord sits a finger off true. Everything weighs a little less. No one was told.',
      '秤から外した鉄の竿。片端だけ、あとから尖らせてある。\n吊り緒が指一本ずれていて、何を量っても少し軽い。誰も知らされていない。',
      '秤上拆下来的铁杆，有一头后来磨尖了。\n提绳偏了一指，称什么都轻一点。没有人说过。',
    ] },
  maul: {
    name: ['Weight Maul', '分銅槌', '砣锤'],
    use: ['Very heavy, slow to recover. The more weight you carry with you, the harder it breaks their footing.', 'とても重く、空振りの隙が大きい。重みを多く抱えているほど、相手の構えを深く崩す。', '非常重，挥空了很难收回来。你身上带的重量越多，它砸得越狠。'],
    text: [
      'A scale weight lashed to a wooden handle.\nThe bearers beat other people\'s lead flat with it. Flat, there is room for one more.',
      '木の柄に分銅をくくりつけた槌。\n鉛負いたちは、これで他人の鉛を平たく叩いた。薄ければ、もう一枚背負える。',
      '绑在木柄上的秤砣。\n背铅的人用它敲平别人的铅。敲薄了，还能再背一张。',
    ] },
  shears: {
    name: ['Parted Shears', '割り鋏', '剪绳刀'],
    use: ['One hand, light, short. Cuts any rope at a stroke. While you are light, strike straight out of a roll to cut through.', '片手で軽く、短い。どんな縄も一太刀。身が軽いとき、転がりざまに斬り抜ける。', '单手，又轻又短。什么绳子都一刀割断。身上轻的时候，滚完立刻出刀会穿过去。'],
    text: [
      'One half of a great pair of shears. The other half is not here.\nEvery tether along the cliff has a cut in it. Every cut stops halfway.',
      '大きな鋏の、片方の刃。もう片方は見当たらない。\n崖につながれた縄には、どれも切れ目がある。どれも、半分で止まっている。',
      '大剪子拆开的一半，另一半不在这里。\n崖边每根拴人的绳上都有刀口。每一道都只割了一半。',
    ] },

  // ───────── Shields ─────────
  lid: {
    name: ['Crate Lid', '荷箱の蓋', '箱盖'],
    use: ['Light. Raised at the last moment, it turns a blow aside.', '軽い。当たる寸前に構えると、攻撃を弾く。', '很轻。在快被打中的一刻举起来，可以弹开攻击。'],
    text: [
      'The lid of a crate, with a strap nailed to it.\nChalked on the inside: "One winter of missing someone. Seven pounds."',
      '荷箱の蓋に、革紐を打ちつけたもの。\n内側に白墨で荷の名がある。「ひと冬ぶんの恋しさ　八百匁」',
      '货箱的盖子，钉了一根皮带。\n里面用粉笔写着货名：“一个冬天的想念，七斤。”',
    ] },
  door: {
    name: ['Lead Door', '鉛の扉', '铅门'],
    use: ['Very heavy. Stops everything, turns nothing aside, and slows your step while it is up.', 'とても重い。すべてを受け止めるが、弾くことはできない。構えると足が遅くなる。', '非常重。什么都挡得住，但不能弹开，举着走得慢。'],
    text: [
      'The door of a lead cabinet, taken off with its hinges.\nThe keyhole is on the inside.',
      '鉛の戸棚から、蝶番ごと外した扉。\n鍵穴は、内側についている。',
      '从铅柜上连合页一起拆下来的门。\n锁眼在里面那一侧。',
    ] },

  // ───────── Clothes ─────────
  'rags-body': {
    name: ['Wrapping Cloth', '巻き布', '裹布'],
    use: ['Weighs next to nothing and stops nothing. You catch your breath sooner.', 'ほとんど重さがなく、守りにもならない。息がすぐに整いはじめる。', '几乎没有重量，也挡不住什么。停下来很快就能喘过气。'],
    text: [
      'The cloth you woke up in.\nThe knot is where you cannot reach. Someone took care over it.',
      '目が覚めたとき、体に巻かれていた布。\n結び目は手の届かないところにある。ていねいに結んである。',
      '醒来时裹在身上的布。\n结打在你够不着的地方，打得很仔细。',
    ] },
  'coat-head': {
    name: ["Traveller's Hat", '旅の帽子', '旅人的帽子'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Left at the gate by someone on the way in.\nThe brim is bent up at the front.',
      '都へ入る誰かが、関に置いていった帽子。\nつばの、前だけが反っている。',
      '进城的人留在关口的帽子。\n只有前面的帽檐翘着。',
    ] },
  'coat-body': {
    name: ["Traveller's Coat", '旅の外套', '旅人的外套'],
    use: ['Light. A small blow will not make you spill your drink.', '軽い。飲んでいる最中に軽く打たれても、こぼさない。', '比较轻。喝的时候挨一下小的，不会洒。'],
    text: [
      'All the pockets have been turned out, all but the innermost.\nThat one was sewn shut afterwards, badly. There is a button inside.',
      'ポケットはどれも裏返されている。いちばん内側のひとつを除いて。\nそこだけ、あとから縫い閉じてある。下手な針目だ。中に、ボタンがひとつ。',
      '口袋全都翻在外面，只有最里面那个没有。\n它是后来缝上的，针脚很笨。里面有一粒扣子。',
    ] },
  'coat-arms': {
    name: ["Traveller's Gloves", '旅の手袋', '旅人的手套'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Two gloves, both for the right hand.\nSomeone out there has two left ones.',
      '手袋が一組。どちらも右手用だ。\n左手用を二つ、持っていった人がいる。',
      '一双手套，两只都是右手的。\n有个人，拿走了两只左手的。',
    ] },
  'coat-legs': {
    name: ["Traveller's Boots", '旅の長靴', '旅人的靴子'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'The soles are worn through from the road, and patched, and worn through again.\nFrom the gate to the city door it is two hundred steps.',
      '底は歩いて抜け、つぎを当て、また抜けている。\n関から都の門までは、二百歩しかない。',
      '鞋底走穿了，补过，又走穿了。\n从关口到城门，只有两百步。',
    ] },
  'apron-head': {
    name: ["Weigher's Cap", '量り役の帽子', '验重吏的帽子'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'The flaps come down over both ears and tie under the chin.\nThere was a good deal to hear in the hall.',
      '両耳を覆う垂れがついていて、顎の下で結ぶ。\n広間では、いろいろと聞こえたからだ。',
      '两边有护耳，在下巴底下系紧。\n称重厅里，听得见的东西太多。',
    ] },
  'apron-body': {
    name: ["Weigher's Apron", '量り役の前掛け', '验重吏的皮围裙'],
    use: ['Of middling weight. Hooks find no hold on it.', 'ほどほどの重さ。鉤が引っかからない。', '不轻不重。钩子勾不住你。'],
    text: [
      'Thick oxhide, one board in front and one behind. A weight hangs at the breast on a cord.\nIt is the smallest of the set. The cord has been replaced more than once.',
      '厚い牛革が、前と後ろに一枚ずつ。胸に、分銅がひとつ下がっている。\nいちばん小さい分銅だ。紐は、何度も替えてある。',
      '厚牛皮，前后各一片。胸前用细绳挂着一个砝码。\n是最小的那一个。绳子换过不止一次。',
    ] },
  'apron-arms': {
    name: ["Weigher's Cuffs", '量り役の腕貫', '验重吏的袖套'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Long leather cuffs. They were lengthened once, then again, then a third time.\nThe last piece is not even the same leather.',
      '革の長い腕貫。一度継ぎ足し、二度継ぎ足し、三度目の継ぎがある。\n最後の革は、もう色が違う。',
      '长长的皮袖套，接长过一次，又接过两次。\n最后那一截，连皮子都不一样了。',
    ] },
  'apron-legs': {
    name: ["Weigher's Clogs", '量り役の木底靴', '验重吏的木底鞋'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Wooden soles with the size burnt into them, and beside it their weight, to the ounce.\nIt had to be taken off every reading.',
      '木の底に、大きさと、靴の重さが焼きつけてある。\n量るたびに、差し引くためだ。',
      '木头鞋底上烙着尺码，旁边烙着鞋的重量。\n每次称东西，都要把它减掉。',
    ] },
  'plate-head': {
    name: ['Lead Cap', '鉛張りの帽子', '铅皮盔'],
    use: ['Heavy.', '重い。', '很重。'],
    text: [
      'It bends the head forward, and the neck learns to stay that way.\nA flap guards the nape. The face is left bare: nobody looks there.',
      'かぶると、重みで首が前に傾く。やがて、そのまま戻らなくなる。\nうなじには垂れがある。顔はむき出しだ。そこを見る者はいない。',
      '戴上头就垂下去，日子久了，再也抬不起来。\n后颈有一片护着。脸露在外面，反正没有人往那里看。',
    ] },
  'plate-body': {
    name: ['Lead Coat', '鉛の衣', '铅板衣'],
    use: ['Very heavy. Small blows push you back but never stagger you. When you run, everyone hears it.', 'とても重い。小さな攻撃では、押されてもひるまない。走ると遠くまで音が響く。', '非常重。挨小招只会后退，不会被打断。跑起来，很远都听得见。'],
    text: [
      'Sheets of lead sewn edge to edge. Each one carries a name, and no name comes twice.\nThe sheet over the heart was left blank.',
      '鉛の板を縫い合わせた衣。一枚ごとに名前があり、同じ名は二つとない。\n胸の真ん中の一枚だけ、何も書かれていない。',
      '一片片铅缝成的衣服。每片上都有名字，没有一个重复。\n只有心口那一片是空着的。',
    ] },
  'plate-arms': {
    name: ['Lead Sleeves', '鉛の袖', '铅护臂'],
    use: ['Heavy.', '重い。', '很重。'],
    text: [
      'The elbows only bend one way: up, to take one more.',
      '肘は一方にしか曲がらない。もうひとつ、受け取るほうに。',
      '手肘只能往上弯，好再接过一份。',
    ] },
  'plate-legs': {
    name: ['Lead Greaves', '鉛の脛当て', '铅护腿'],
    use: ['Heavy.', '重い。', '很重。'],
    text: [
      'The knees are worn on the outside, from kneeling, and on the inside, from getting up again.',
      '膝の外側が擦り切れている。ひざまずいた跡だ。内側も擦り切れている。また立ち上がった跡だ。',
      '膝盖外面磨破了，是跪的。里面也磨破了，是又站起来的。',
    ] },

  'old-shoes': {
    name: ['Kept Shoes', '預けられた靴', '寄存的鞋'],
    use: ['No weight at all, and no protection. Foes hear you from only half as far. They still see you.', '重さがなく、守りにもならない。足音が敵に届く距離が半分になる。姿は見える。', '没有重量，也挡不住什么。脚步很轻，敌人要近一半才听得见，但还是看得见。'],
    text: [
      'The claim tag says twenty-six pairs. The first would fit in your palm.',
      '預かり札には二十六足とある。最初の一足は、手のひらに載る大きさだ。',
      '寄存牌上写着二十六双。第一双只有巴掌长。',
    ] },

  // ───────── Charms ─────────
  'empty-pan': {
    name: ['Empty Pan', '空の皿', '空秤盘'],
    use: ['While you carry no weight at all, a roll keeps you clear of blows a little longer.', '重みをひとつも抱えていないとき、転がって攻撃をかわせる間が少し延びる。', '身上一点重量都没带的时候，翻滚更不容易被打中。'],
    text: [
      'A brass pan the size of a palm. Two of its three cords are gone.\nHang it up empty and it sinks, by about the thickness of a hair.',
      '手のひらほどの真鍮の皿。三本の吊り緒のうち、二本は切れている。\n何も載せずに吊るすと、髪の毛一本ぶんだけ下がる。',
      '巴掌大的铜盘，三根吊绳断了两根。\n什么也不放，把它提起来，它会往下沉一根头发那么多。',
    ] },
  'luggage-tag': {
    name: ["Someone's Claim Tag", '誰かの預かり札', '别人的寄存牌'],
    use: ['If you fall again before reaching what you dropped, it is not lost. Works once, then the tag is gone.', '落とした重みを拾う前にまた倒れても、一度だけ失わずにすむ。使うと札は消える。', '掉在地上的重量还没捡回来又倒下时，那一堆不会丢。只管用一次，用完牌子就没了。'],
    text: [
      'A wooden tag with a number on both sides.\nGoods are returned to the tag, not to the person.',
      '表にも裏にも同じ番号を彫った木の札。\n品は札と引き換えに返す。人は問わない。',
      '一块木牌，正反两面刻着同一个号码。\n取东西认牌，不认人。',
    ] },
  'lead-tongue': {
    name: ['Lead Tongue', '鉛の舌', '铅舌头'],
    use: ['When the flask is empty, swallow weight you carry to heal. Each swallow costs twice the last, until you rest at a lamp.', '瓶が空でも、抱えた重みをのみこんで傷を癒やせる。のむたびに倍の重みが要る。灯で休めば、もとに戻る。', '瓶子空了还能再“喝”：吞下身上带的重量来疗伤。每吞一次，下一次贵一倍，到秤灯旁休息为止。'],
    text: [
      'A piece of lead shaped like a tongue, to be held in the mouth.\nBearers get one on their first day, so as not to say whose it is they carry.',
      '舌の形をした鉛。口に含んで使う。\n鉛負いは初日に渡される。誰のぶんを背負っているか、言わないように。',
      '一块舌头形状的铅，要含在嘴里。\n背铅的第一天上工就领一块，免得说出是替谁背的。',
    ] },

  // ───────── Used up, or put into something ─────────
  flask: {
    name: ['Dew Flask', '露の瓶', '露瓶'],
    use: ['Drink to heal. Filled again at every scale lamp.', '飲むと傷が癒える。秤灯で休むと、また満たされる。', '喝了疗伤。在秤灯旁休息，会重新装满。'],
    text: [
      'What gathers under a lamp by morning. Clear, and a little warm.\nThe flask is light. What is in it is not.',
      '朝までに、灯の下にたまるもの。透きとおって、少し温かい。\n瓶は軽い。中身は、軽くない。',
      '灯底下过一夜，会积下一点。清的，有些温。\n瓶子很轻。里面的不轻。',
    ] },
  'flask-more': {
    name: ['Length of Cord', '紐ひと切れ', '一截绳子'],
    use: ['For the Lamplighter, when she is there. She ties a knot in it round your flask: one more draught.', '灯ともしがいるときに渡す。瓶に結んでくれて、飲める回数が一回増える。', '掌灯的在的时候，交给她。她在瓶子上打一个结，就能多喝一口。'],
    text: [
      'Long enough for one knot.\nIt still keeps the bend of whatever it was tied round.',
      '結び目ひとつぶんの長さ。\n前に縛っていたものの形に、まだ曲がっている。',
      '只够打一个结。\n从前捆过什么，弯还留在上面。',
    ] },
  'flask-better': {
    name: ['Lump of Salt', '塩のかけら', '一块盐'],
    use: ['For the Lamplighter, when she is there. She puts it in your flask: every draught heals more.', '灯ともしがいるときに渡す。瓶に入れてくれて、ひと口で癒える傷が増える。', '掌灯的在的时候，交给她。她放进瓶子里，每一口都更管用。'],
    text: [
      'What is left when it has dried.\nThe scale has never counted it.',
      '乾いたあとに、残ったもの。\n秤にかけられたことは、一度もない。',
      '干了以后剩下的。\n没有一杆秤称过它。',
    ] },
  crumb: {
    name: ['Lead Scrap', '鉛くず', '碎铅'],
    use: ['Throw it: the sound draws a foe away, and it breaks hanging cords.', '投げると、音で敵の気をそらす。吊り縄を切ることもできる。', '扔出去，声音会引开敌人，也能砸断吊着的绳子。'],
    text: [
      'Trimmings from a lead sheet.\nThe floor under the cutting bench is always swept clean.',
      '鉛の板を切りそろえたときの、端。\n裁ち台のまわりの床は、いつもきれいに掃いてある。',
      '裁铅板剩下的边角。\n裁铅的台子底下，总有人扫得干干净净。',
    ] },
  rivet: {
    name: ['Scale Stud', '秤の鋲', '秤上的铜钉'],
    use: ['Set into a weapon, it makes the weapon stronger. It can be taken out again whole.', '武器に打ちこんで鍛える。外せば、そのまま戻ってくる。', '钉进武器，让它更厉害。以后拆下来，一颗也不会少。'],
    text: [
      'The studs along a steelyard mark the pounds.\nPull one out, and someone gets to keep a pound.',
      '竿秤に並んだ鋲は、百匁ごとの目印だ。\nひとつ抜けば、誰かの百匁が、誰かの手もとに残る。',
      '秤杆上的铜钉，一颗记一斤。\n抠掉一颗，就有人能留下一斤。',
    ] },

  // ───────── For the table ─────────
  leek: {
    name: ['Cliff Leek', '崖ねぎ', '崖葱'],
    use: ['Someone will know what to do with it.', '使い方を知っている人がいるはずだ。', '总有人知道怎么用。'],
    text: [
      'Grows on the shady side of the loading cliff.\nThe roots hardly hold. A light pull, and it comes along.',
      '荷揚げの崖の、日の当たらない側に生える。\n根が浅く、軽く引けば、ついてくる。',
      '长在吊货崖背阴的一面。\n根很浅，轻轻一拉，就跟你走。',
    ] },
  fish: {
    name: ['Impounded Fish', '差し押さえの干物', '扣下的鱼干'],
    use: ['Someone will know what to do with it.', '使い方を知っている人がいるはずだ。', '总有人知道怎么用。'],
    text: [
      'A dried fish with a slip of paper tied through the eye. Reason for seizure: "Too heavy."\nThere is a ribbon round the tail.',
      '目に紙札を通した干物。差し押さえの理由は「重すぎる」。\n尾には、飾り紐が結んである。',
      '鱼眼里穿着一张扣押单。理由：“过重。”\n鱼尾上系着一根彩绳。',
    ] },

  // ───────── Kept, only to read ─────────
  'slip-baker': {
    name: ["A Baker's Receipt", 'パン屋の預かり証', '面包师的收条'],
    text: [
      '"Received: grief for a wife. Eleven pounds, four ounces. The depositor reports sleeping well."\nAdded the next day: "Depositor came back. He wished to know what it was that he had left."',
      '「受領　亡き妻への思い　一貫三百匁。本人いわく、よく眠れるとのこと」\n翌日の書き足し。「本人再訪。何を預けたのか、教えてほしいという」',
      '“收到：对亡妻的思念，十一斤四两。本人说，夜里睡得很好。”\n第二天补了一行：“本人又来了，问自己交的是什么。”',
    ] },
  'slip-last': {
    name: ['Receipt, Sixth Visit', '預かり証　六度目', '第六次的收条'],
    text: [
      '"Received: all that was left. The needle did not move. Entered as nothing."\n"Issued: one stone, one length of cord."',
      '「受領　残りすべて。針は動かず。零として記す」\n「支給　石ひとつ、縄一本」',
      '“收到：剩下的全部。指针没有动，按零记。”\n“发给：石头一块，绳子一根。”',
    ] },
  'ankle-stone': {
    name: ['Ankle Stone', '足結びの石', '拴脚石'],
    text: [
      'A stone on a cord. The knot was tied from the outside, by someone kneeling down.\nA house number is scratched into it.',
      '縄のついた石。結び目は外側から、しゃがんだ誰かの手で結ばれている。\n家の番地が刻んである。',
      '系着绳子的石头。结是别人蹲下来，从外面打的。\n上面刻着门牌号。',
    ] },
  'bearer-terms': {
    name: ["A Bearer's Terms", '鉛負いの雇い書', '背铅的雇单'],
    text: [
      '"Carry for others, paid by the day. After thirty years, one share of your own."\nThe back is covered in tally marks. They run on past the edge of the paper.',
      '「代わり背負い、日払い。三十年つとめた者には、自分のぶんを一つ与える」\n裏には正の字がびっしり並ぶ。紙の端でも、終わっていない。',
      '“代人背负，按日结钱。背满三十年，给自己的一份。”\n背面画满了正字，画到纸边，还没有完。',
    ] },
  'weigher-rules': {
    name: ["Weigher's Rules, a Page", '量り役心得の一枚', '验重吏守则的一页'],
    text: [
      '"Four. Those you cannot reach must be weighed too."\n"Five. Do not ask what it is."',
      '「四。手の届かぬ者も、量ること」\n「五。それが何かを、訊かぬこと」',
      '“第四条：够不着的，也要称。”\n“第五条：不许问称的是什么。”',
    ] },
  'zero-sheet': {
    name: ['Zeroing Sheet', '零合わせの記録', '对零单'],
    text: [
      '"Before opening. On the pan: one, empty. Reading: nought." The same line, every day.\nBeside one, a word was added, then crossed out so hard that the paper tore.',
      '「開門の前。皿の上、空がひとつ。目盛り、零」。毎日、同じ一行。\n一行の脇に何か書き足され、消されている。紙が破れるほど強く。',
      '“开关之前。盘上：空的一个。读数：零。”天天都是这一行。\n有一行旁边添过一个词，又涂掉了，纸都涂破了。',
    ] },
  'bare-weight': {
    name: ['Unstamped Weight', '刻印のない分銅', '没有戳记的砝码'],
    text: [
      'Every weight at the gate is stamped. This one is not.\nIts edges have been worn round by a hand.',
      '関の分銅には、すべて刻印がある。これにはない。\n角が、手の中で丸くなっている。',
      '关口的砝码都打着戳记。这一个没有。\n棱角在手心里磨圆了。',
    ] },

  // ═════════ The second area, the Dropfields: docs/FIELD.md ═════════
  // ───────── Arms ─────────
  pendulum: {
    name: ['Pendulum', '振り子', '钟摆'],
    use: ['Heavy, and it keeps its own time. Strike on its beat and every blow lands harder. Hurry it, and it goes soft.', '重い。自分の拍子を持っている。それに合わせて振るほど重く、急ぐと軽くなる。', '很重，有自己的快慢。跟着它的拍子，一下比一下重；抢拍就轻了。'],
    text: [
      'From a tall clock, thrown out for running slow.\nIt only ran slow in the evenings.',
      '背の高い時計の振り子。遅れるので捨てられた。\n遅れるのは、夕方だけだった。',
      '一座立钟的摆。钟走得慢，被扔了。\n它只在傍晚走得慢。',
    ] },
  'minute-hand': {
    name: ['Minute Hand', '分針', '分针'],
    use: ['Both hands. Slow to start, and sweeps wide. Heavy blow: straight down from overhead. Hold to charge.', '両手で持つ。出は遅いが、横に広く届く。強攻撃は頭の上からまっすぐ。長押しで溜める。', '双手，起手慢，一扫一大片。重击举过头顶直劈下去，按住可以蓄力。'],
    text: [
      'Taken off a tall clock. Cloth is wound round the thick end.\nThe tip is rubbed bright. Someone used to push it back.',
      '背の高い時計から外した針。根元に布が巻いてある。\n針の先だけ、光っている。誰かがよく、戻していたらしい。',
      '从大座钟上拆下来的，根上缠着布。\n只有针尖磨得发亮。有人常常把它往回拨。',
    ] },
  'coat-stand': {
    name: ['Coat Stand', '外套掛け', '衣帽架'],
    use: ['Long, of middling weight. Heavy blow: catches a weapon between its hooks and wrenches it aside.', '長く、ほどほどの重さ。強攻撃で相手の得物を鉤に絡めとり、ねじり払う。', '很长，不轻不重。重击会用钩子卡住对方的兵器，拧到一边。'],
    text: [
      'Five hooks. On four of them the varnish is gone.\nAbove the fifth, somebody has painted a name.',
      '鉤は五つ。四つは塗りが剥げている。\n五つ目の上には、名前が書いてある。',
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
    name: ['Casement', '開き窓', '窗扇'],
    use: ['You can see through it. The first blow after a rest shatters the glass outward. The bare frame can only turn blows aside.', '構えたまま前が見える。休んだあと最初の一撃で硝子が外へ砕ける。枠だけになると、弾くことしかできない。', '举着也看得见前面。休息后头一次挨打，玻璃会向外碎开。剩下窗框，只能用来弹开。'],
    text: [
      'The pane is misted over, all but one round patch at the height of a forehead.',
      '硝子は曇っている。額の高さに、丸く、そこだけ澄んだところがある。',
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
    name: ['Sleeping Cuffs', '眠り輪', '睡觉用的腕带'],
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
      'Thick felt, open at the face.\nEven against a door frame it makes no sound.',
      '厚い毛氈。顔は出ている。\n鴨居にぶつけても、音がしない。',
      '厚毡子做的，脸露在外面。\n撞在门框上，也没有声音。',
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
      '白い手袋。棚をひと撫でするのに使う。\n埃のついていない物を、持っていく。',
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
    use: ['Foes come over to look at any weight you set down.', '下ろした重みを、敵が見に来る。', '你放下的重量，会引敌人过去看。'],
    text: [
      'One point of a brass star from the great beam. Whole, it was as wide as a cartwheel.',
      '大竿から落ちた真鍮の星の、先のひとかけら。もとは車輪ほどもあった。',
      '大梁上掉下来的铜星的一个尖。整颗有车轮那么大。',
    ] },
  doorbell: {
    name: ['Doorbell', '呼び鈴', '门铃'],
    use: ['Rings once, softly, when something hidden is close by.', '隠れているものが近くにいると、一度だけ小さく鳴る。', '附近有东西躲着的时候，会轻轻响一声。'],
    text: [
      'The button has been pressed hollow.\nThere was never a wire behind it.',
      'ボタンは、押されてくぼんでいる。\n裏の線は、はじめからつながっていない。',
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
      '"For when you are back." The cord round the lid has never been untied.\nThe year on the label has been corrected six times.',
      '「帰ってきたら」と札にある。蓋の紐は、一度もほどかれていない。\n年は、六回書き直してある。',
      '标签上写着：“等你回来再开。”盖上的绳子没有解开过。\n年份改了六次。',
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
      '「月曜。椅子、一脚。いつも同じ椅子に座るため」\n「火曜。夫、一名。椅子はどこかと訊いたため」',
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
      '「ランプが届きました。ひびもありません。こちらは、そう悪くありません」\n「あまり思い出さないこと。朝には、見回りが来ます」',
      '“你的灯到了，一点都没有裂。下面挺好的。”\n“不要太想我。他们早上会来查。”',
    ] },

  // ═════════ The third area, the Pillar: docs/PILLAR.md ═════════
  rule: {
    name: ['Long Rule', '長尺', '长尺'],
    use: ['Both hands, heavy. Wide sweeps, then a long thrust. Heavy blow: straight down. Hold to charge.', '両手で持つ。重い。横に広く薙ぎ、三手目は長い突き。強攻撃はまっすぐ振り下ろす。長押しで溜める。', '双手，很重。横着扫得宽，第三下刺得很远。重击举直了劈到地上，按住可以蓄力。'],
    text: [
      'An iron rule as tall as a man, marked along both edges.\nThe two sides do not agree.',
      '人の背丈ほどある鉄の物差し。両側の縁に、目盛りが刻んである。\n右と左が、合っていない。',
      '一人高的铁尺，两边都刻着刻度。\n两边对不上。',
    ] },
  plumb: {
    name: ['Plumb Bob', '下げ振り', '铅坠'],
    use: ['Light. Thrown on its line, it goes round shields. The less you carry, the farther it flies.', '軽い。糸の先で振り飛ばすと、盾を回りこむ。身が軽いほど、遠くまで届く。', '很轻。甩出去，绳子能绕过盾牌。身上越轻，甩得越远。'],
    text: [
      'A cone of lead on a line. It was kept in a locked drawer.\nThe label says: "Leads to arguments."',
      '円錐形の鉛に、糸がついている。鍵つきの引き出しにしまってあった。\n札には「争いのもと」とある。',
      '锥形的铅坠，拴着一根线，从前锁在抽屉里。\n标签上写着：“引起争论。”',
    ] },
  dial: {
    name: ['Dial Plate', '目盛り盤', '刻度盘'],
    use: ['Gives you a little longer to turn a blow aside. Held up and nothing more, it stops little.', '弾ける間が、少しだけ長い。ただ構えているだけでは、あまり防げない。', '弹开的时机宽一点。光是举着，挡不住几下。'],
    text: [
      'Brass. The nought has been filed off and cut again so often that the plate is thin there.',
      '真鍮の盤。零を削っては彫り直し、そこだけが薄くなっている。',
      '铜的。“零”磨掉了又刻，刻了又磨，那一块已经很薄。',
    ] },
  'robe-head': {
    name: ["Needle Reader's Cowl", '針見の頭巾', '看针人的兜帽'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Sewn a little crooked.\nWith it on, everything looks straight.',
      '少し曲げて縫ってある。\nかぶると、何もかもまっすぐに見える。',
      '缝得有一点歪。\n戴上以后，看什么都是正的。',
    ] },
  'robe-body': {
    name: ["Needle Reader's Robe", '針見の衣', '看针人的长袍'],
    use: ['Light. Setting weight down carries you one step back, at no cost in stamina.', '軽い。重みを下ろすと、そのまま一歩さがる。体力は使わない。', '很轻。放下重量的那一下，人会顺势退一步，不花体力。'],
    text: [
      'The back is shiny, and white with the chalk of one particular wall.\nThe needle cannot be seen from there.',
      '背中が光っている。いつも同じ壁の、白い粉がついている。\nその壁ぎわからは、針が見えない。',
      '后背磨得发亮，沾着同一面墙的白灰。\n坐在那面墙下，看不见针。',
    ] },
  'robe-arms': {
    name: ["Needle Reader's Cuffs", '針見の袖', '看针人的袖口'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'The right one is black with ink.\nInside it, in small writing: "True. True. True."',
      '右の袖は、墨で真っ黒だ。\n内側に、小さな字で「正しく零。正しく零」',
      '右边那只蹭满了墨。\n里面用小字写着：“正中。正中。正中。”',
    ] },
  'robe-legs': {
    name: ["Needle Reader's Shoes", '針見の靴', '看针人的鞋'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'One heel has been built up with cork, a layer at a time.',
      '片方の踵に、コルクが貼ってある。一枚ずつ、足していったものだ。',
      '有一只鞋跟垫了软木，是一层一层加上去的。',
    ] },
  'needle-reports': {
    name: ['Three Reports', '三枚の報告', '三张报告'],
    text: [
      '"This morning the needle stands a hair to one side." "Look again." The second sheet is the same.\nThe third: "This morning the needle stands true." "Good."',
      '「今朝、針が髪一本ぶん傾いております」「見なおせ」。二枚目も、同じ。\n三枚目。「今朝、針は正しく零」「よし」',
      '“今早，指针偏了一根头发。”批：“再看。”第二张也一样。\n第三张：“今早，指针正中。”批：“好。”',
    ] },
  'prop-orders': {
    name: ['Orders for the Night Shift', '夜番への申し送り', '给夜班的话'],
    text: [
      '"Use the shoulder. Hands get tired."\n"If it moves, tell no one. If it does not move, push."',
      '「肩を使うこと。手は疲れる」\n「動いたら、黙っていること。動かなければ、押すこと」',
      '“用肩膀，别用手。手会累。”\n“动了，不要说。没动，就接着顶。”',
    ] },
  'mason-bills': {
    name: ["A Mason's Bills", '石工の請求書', '石匠的账单'],
    text: [
      '"For cutting one nought." There are forty of them on the pin.\nFrom the second on, each has a line more: "And for removing one."',
      '「零彫り　一つ」が四十枚、綴じてある。\n二枚目からは、もう一行ある。「零削り　一つ」',
      '“刻零一个。”这样的账单钉了四十张。\n从第二张起，每张都多一行：“去零一个。”',
    ] },

  // ═════════ The fourth area, Morning Scale Street: docs/STREET.md ═════════
  'hand-scale': {
    name: ['Morning Weigher\'s Hand Scale', '取り立ての手秤', '收早秤的手秤'],
    use: ['Light and weak. Every blow that lands takes a little of the foe\'s weight and puts it on you. Mind how heavy you grow.', '軽くて弱い。当てるたびに相手の重みを少し取るが、そのぶん自分が重くなる。取りすぎないように。', '又轻又弱。每打中一下，从对方身上拿一点重量，加到你身上。当心越来越沉。'],
    text: [
      'For going from door to door.\nThe marks end at the weight of a sleeping cat. No house on this street ever owned up to more.',
      '戸口を回るための、小さな竿秤。\n目盛りは、眠った猫一匹ぶんまで。それより多いと言う家は、一軒もなかった。',
      '挨家挨户收早秤用的。\n刻度只到一只睡着的猫那么重。没有一家承认过比这更多。',
    ] },
  'smoothing-iron': {
    name: ['Lead Smoothing Iron', '鉛の火熨斗', '铅熨斗'],
    use: ['Short and heavy. Hot for a while after you rest at a lamp: strike then. Once cold it is only a lump of lead.', '短くて重い。灯で休んだあと、しばらく熱い。熱いうちに打つこと。冷めれば、ただの鉛。', '又短又沉。在灯旁歇过，会烫一阵子，趁热打才疼。凉了就是一块铅。'],
    text: [
      'For pressing a hem flat, until nothing shows.\nA button has left its ring on the underside.',
      '裾を平らに伸ばす道具。中に何か入っていても、わからなくなるまで。\n底に、ボタンの跡がひとつ、丸く残っている。',
      '用来熨衣摆，熨到看不出里面有东西。\n底面上，印着一颗扣子的圆痕。',
    ] },
  'lined-head': {
    name: ['Lined Cap', '綿入れの帽子', '夹层帽'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Something crackles in the lining. Paper.\nSlips from the morning scale, folded very small.',
      '裏地の中で、かさかさ鳴る。紙だ。\n朝の秤札が、小さく小さく畳んである。',
      '夹层里沙沙响。是纸。\n每天早上的秤条，叠得很小很小。',
    ] },
  'lined-body': {
    name: ['Lined Coat', '綿入れの上着', '夹衣'],
    use: ['Of middling weight. When you fall, a little of what you carry stays sewn in the hem.', 'ほどほどの重さ。倒れても、裾に縫いこんだぶんの重みは落とさずにすむ。', '不轻不重。倒下的时候，缝在衣摆里的那一点重量不会掉。'],
    text: [
      'Everyone on the street wears one, in summer too.\nThe hem has been unpicked and sewn up more often than the elbows.',
      'この通りの者は、夏でもこれを着る。\n肘よりも、裾のほうが、何度もほどいて縫いなおしてある。',
      '这条街上人人一件，夏天也穿。\n衣摆拆了又缝的次数，比手肘还多。',
    ] },
  'lined-arms': {
    name: ['Double Cuffs', '二重の袖口', '双层袖口'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'The left cuff is heavier than the right.\nYou learn to swing that arm a little less.',
      '左の袖口が、右より重い。\nそのうち、左の腕をあまり振らずに歩くようになる。',
      '左边的袖口比右边沉。\n穿久了，走路时左手就摆得少一点。',
    ] },
  'lined-legs': {
    name: ['Lined Trousers', '綿入れのズボン', '夹裤'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'The knees are patched three deep.\nYou have to kneel to get at what is under the floor.',
      '膝に、つぎが三枚重ねてある。\n床下のものは、膝をつかないと取れない。',
      '膝盖补了三层。\n地板底下的东西，要跪着才拿得到。',
    ] },
  'clothes-peg': {
    name: ['Clothes Peg', '洗濯ばさみ', '晾衣夹'],
    use: ['Keeps you on your feet at an edge: a blow will not send you over it.', '縁に立っていても、打たれて落ちることがなくなる。', '站在边沿上挨了打，也不会被打下去。'],
    text: [
      'Split once, and bound up with thread.\nIn pencil, very small: "Not too tight."',
      '一度割れて、糸で巻いてある。\n鉛筆で、とても小さく。「きつすぎないように」',
      '裂过一次，用线缠好了。\n上面有很小的铅笔字：“别夹太紧。”',
    ] },
  'slip-street': {
    name: ['Yesterday\'s Slips', 'きのうの秤札', '昨日的秤条'],
    text: [
      'One for every morning, and the same number on every one.\nThe last reads: "No weighing today."',
      '朝ごとに一枚。どれにも、同じ数が書いてある。\n最後の一枚。「本日は、量るに及ばず」',
      '一天一张，张张都是同一个数。\n最后一张写着：“今天不用称了。”',
    ] },
  'hem-notes': {
    name: ['How to Sew a Hem', '裾の縫い方', '衣摆的缝法'],
    text: [
      '"No more than an ounce or two at a time, or you will walk with a lean."\n"If anybody asks, you feel the cold."',
      '「一度に十匁まで。それより多いと、歩くとき傾く」\n「訊かれたら、寒がりだと言うこと」',
      '“一次不要超过一两，不然走路会偏。”\n“有人问，就说怕冷。”',
    ] },
  neighbours: {
    name: ['Paint Money', '戸の塗り代', '漆钱账'],
    text: [
      '"For the door of number nine. Every house gave. We are so glad for them."\nBelow, somebody has already worked out the next door.',
      '「九番の戸の塗り代。どの家も出した。ほんとうに、おめでたい」\nその下に、隣の戸のぶんも、もう見積もってある。',
      '“九号的门漆，家家都出了钱。真替他们高兴。”\n下面一行，隔壁那扇门的也已经算好了。',
    ] },

  // ═════════ The fifth area, the Cold Foundry: docs/FOUNDRY.md ═════════
  'lead-cutter': {
    name: ['Lead Cutter', '鉛断ち', '裁铅刀'],
    use: ['Both hands, very slow, one wide sweep after another. Heavy blow: the whole edge comes down flat across. Hold to charge.', '両手で持つ。とても遅いが、横に大きく薙ぐ。強攻撃は、刃をまるごと寝かせて上から押し切る。長押しで溜める。', '双手拿，很慢，横着扫一大片。重击整条刀刃宽宽地压下来，按住可以蓄力。'],
    text: [
      "The great blade of the cutting bench. Whatever stuck out, it took off.\nIt is blunt in one place only, about as wide as a dog's tail.",
      '裁ち台の大きな刃。はみだしたものは、みなこれで落とした。\n刃こぼれは一か所だけ。犬の尾ほどの幅だ。',
      '裁台上的整片刀，多出来的都归它切。\n刀刃只坏了一处，和一条狗尾巴一样宽。',
    ] },
  'kindling-axe': {
    name: ['Kindling Axe', '薪割り斧', '劈柴斧'],
    use: ['One hand, lighter than the cargo hook, but it pulls nobody in. Heavy blow: straight down, then a second push on its back.', '片手で持つ。荷鉤より軽いが、相手を引き寄せることはできない。強攻撃はまっすぐ振り下ろし、斧の背をもう一度押しこむ。', '一只手拿，比货钩轻，不会拉人。重击直直劈下，再在斧背上补一下。'],
    text: [
      'The back is wrapped in cloth, so as not to wake the house below.\nA line is cut in the handle: "Chair legs, this long."',
      '下の家を起こさないように、背に布が巻いてある。\n柄に線が一本。「椅子の脚は、この長さに」',
      '斧背上缠着布，好不吵醒底下那一家。\n柄上量过一道线：“椅子腿，劈到这么长。”',
    ] },
  ladle: {
    name: ['Long Ladle', '長柄の柄杓', '长柄勺'],
    use: ['Rather heavy. Heavy blow: pours out lead that slows whoever steps in it. One ladleful; fills again at a pool or a lamp.', 'やや重い。強攻撃で鉛をまき、踏んだ者を鈍らせる。一杯きりで、池か灯でまた満ちる。', '有点重。重击泼出一勺冷铅，谁踩谁慢。只有一勺，在池边或灯旁再满。'],
    text: [
      'Tilt it as you like, the lead inside lies level.\nA hand has left its shape in the handle.',
      'どう傾けても、中の鉛は水平のまま。\n柄に、握った手の形が残っている。',
      '怎么歪，勺里的铅面都是平的。\n柄上留着一只手握出来的形状。',
    ] },
  'casting-spike': {
    name: ['Sprue Spike', '湯口の釘', '浇口钉'],
    use: ['Thrown. Each one costs you a little weight and slows the foe. A foe holds five; more glance off. Fetch them once it is down.', '投げる。重みを少し使い、刺さった相手は遅くなる。一体に五本まで、あとは弾かれる。倒せば拾える。', '投出去用。每支花一点重量，钉中的变慢。一只最多钉五支，再投会弹开。打倒后捡得回来。'],
    text: [
      'What stays in the channel when a mould is full. It gets broken off and thrown back in the pool.\nSomebody ground this one to a point, and took a long time over it.',
      '鋳型が満ちたあと、注ぎ口に残る切れ端。折って、池に戻す決まりだ。\nこの一本は、誰かが尖らせてある。ずいぶん時間をかけて。',
      '铅灌满以后留在浇口里的一截，掰下来要扔回池子。\n这一支有人磨尖了。看得出，磨了很久。',
    ] },
  'half-mold': {
    name: ['Half a Mould', '片側の鋳型', '半只模子'],
    use: ['Keeps the print of the last blow it stopped. While it does, that same blow is far easier to stop.', '最後に防いだ一撃の形が残る。残っているあいだ、同じ技なら、ほとんど疲れずに防げる。', '印着最近挡过的那一招。同一招再来，挡得几乎不费力。换一招，就重新印过。'],
    text: [
      'For casting blocks. The other half is missing.\nThe inside is not quite square. Somebody has rounded one corner with a thumb.',
      '四角い鉛を鋳る型。もう片側はない。\n内側は、あまり四角くない。角がひとつ、親指でまるめてある。',
      '铸方铅用的，另一半不见了。\n里面不算太方。有一个角，被人拿拇指抹圆了。',
    ] },
  'caster-head': {
    name: ['Caster\'s Hood', '鋳方の頭巾', '铸工的兜帽'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Oilcloth, deep at the sides.\nYou see the mould in front of you. You do not see the shelves.',
      '油をひいた布。両脇が、深くかぶさる。\n目の前の鋳型は見える。棚は見えない。',
      '油布做的，两边垂得很深。\n看得见面前的模子，看不见架子。',
    ] },
  'caster-body': {
    name: ['Caster\'s Apron', '鋳方の前掛け', '铸工的围裙'],
    use: ['Of middling weight. Cold lead will not cling to you.', 'ほどほどの重さ。冷たい鉛が、身につかない。', '不轻不重。冷铅沾不到身上。'],
    text: [
      'Oiled so often that it stands up by itself.\nThere is a pocket on the inside, as large as the spout of a jug.',
      '何度も油をひいて、ひとりで立つほど固い。\n裏に、ポケットがひとつ。水差しの口が、ちょうど入る大きさだ。',
      '上过太多次油，自己就能立住。\n里侧缝了一个口袋，正好放得下一只壶嘴。',
    ] },
  'caster-arms': {
    name: ['Caster\'s Gloves', '鋳方の手袋', '铸工的手套'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'They reach to the elbow.\nOnly the right thumb has worn through.',
      '肘まである長い手袋。\n穴があいているのは、右の親指だけだ。',
      '长到手肘。\n只有右手的拇指磨穿了。',
    ] },
  'caster-legs': {
    name: ['Caster\'s Clogs', '鋳方の木底靴', '铸工的木底鞋'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Thick wooden soles, to stand clear of the lead.\nThe heels are worn round, from turning on one spot.',
      '鉛に浸からないよう、木の底を厚くしてある。\n同じ場所でふり返ってばかりいて、かかとが丸い。',
      '木底很厚，站在铅水里也不沾脚。\n总在同一个地方回头，鞋跟磨圆了。',
    ] },
  'gate-short': {
    name: ['Intake Book, a Page', '受け入れ帳の一枚', '收料账的一页'],
    text: [
      '"From the Weighing Gate: short again." The same line, every day.\nThe last one reads: "Never mind. Leave him be."',
      '「量り関より。また足りない」。毎日、同じ一行。\n最後の行。「もういい。あの人には訊くな」',
      '“验重口送来的，又少了。”天天都是这一句。\n最后一句：“算了，别问他了。”',
    ] },
  'square-order': {
    name: ['Three Orders', '三通の指図', '三封来信'],
    text: [
      '"Square ones." "Still not square." "Very good."\nThe first two are full of pin holes. The third was never put up.',
      '「四角いものを」「まだ四角くない」「たいへんよろしい」\nはじめの二通は、鋲の穴だらけだ。三通目は、一度も貼られていない。',
      '“要方的。”“还是不方。”“甚好。”\n前两封上全是钉眼。第三封没有往墙上钉过。',
    ] },
  seventeen: {
    name: ['Recasting Slip', '鋳直しの札', '重铸的单子'],
    text: [
      '"Jug. Cast again." Seventeen lines, each with its date. The spout is still a spout.\nUnder them, in another hand: "Keep it."',
      '「水差し、鋳直し」。日付をつけて、十七行。注ぎ口は、まだ注ぎ口のままだ。\nその下に、別の筆跡で。「とっておけ」',
      '“水壶，重铸。”一共十七行，行行有日子。壶嘴还是壶嘴。\n底下是另一个人的字：“留着吧。”',
    ] },

  // ═════════ The sixth area, the Low Pan: docs/LOWPAN.md ═════════
  'prop-post': {
    name: ['House Prop', '家の支え柱', '撑屋柱'],
    use: ['Very heavy. Heavy blow: stands it in the ground, a post that stops whatever charges. Go back and pull it out.', 'とても重い。強攻撃で地面に立て、突っこんでくる者を止める柱にする。抜きに戻ること。', '非常重。重击把它立在地上，挡得住冲过来的。要自己走回去拔。'],
    text: [
      'Notched at one end, where a beam used to rest.\nIn chalk: "Only until spring."',
      '片端に、梁を受けていた切り込みがある。\n白墨で一行。「春まで」',
      '一头有槽，从前架着一根梁。\n上面有粉笔字：“只撑到开春。”',
    ] },
  'paving-shield': {
    name: ['Paving Slab', '敷石の盾', '铺路石'],
    use: ['Heavy. Keep it raised and you crouch beneath it: no blow gets in from any side, but you cannot move.', '重い。構えつづけると下にうずくまる。どこから打たれても通さないが、動けない。', '很沉。一直举着就趴到底下，四面和头顶都打不进来，可是动不了。'],
    text: [
      'One side has been worn smooth by shoes.\nSo has the other.',
      '片面は、靴に踏まれて、つるつるになっている。\nもう片面も、つるつるだ。',
      '一面被鞋底磨得很光。\n另一面，也很光。',
    ] },
  'bearer-head': {
    name: ['Carrying Ring', '頭当て', '头垫'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'A ring of cloth, to set a load on.\nIt is pressed flat on one side only.',
      '荷を載せるための、輪にした布。\n片側だけが、ぺしゃんこだ。',
      '一圈布，顶东西用的。\n只有一边压扁了。',
    ] },
  'bearer-body': {
    name: ['Quilted Shoulders', '肩当てつきの綿入れ', '垫肩厚衣'],
    use: ['Rather heavy. The more weight you carry, the less a blow hurts.', 'やや重い。重みを抱えているほど、打たれたときの傷が浅い。', '有点重。身上带得越重，挨打越不疼。'],
    text: [
      'A tag is pinned to the lining. "Your turn."\nThe pin has rusted fast.',
      '裏地に、小さな札が留めてある。「次はあなた」\n留め針は、錆びて動かない。',
      '里子上别着一块小牌：“轮到你了。”\n别针已经锈住了。',
    ] },
  'bearer-arms': {
    name: ['Carrier\'s Mitts', '担ぎ手の手甲', '背负人的手套'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'The palms are whole. The backs are worn through.\nThey must have lain under something for years.',
      '手のひらは、傷んでいない。甲のほうが、すり切れている。\n長いあいだ、何かの下に敷かれていたらしい。',
      '手心是好的，手背磨穿了。\n像是在什么东西下面垫了很多年。',
    ] },
  'bearer-legs': {
    name: ['Carrier\'s Leggings', '担ぎ手の脚絆', '背负人的绑腿'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Bound tight from ankle to knee.\nThe knots are at the back, where somebody else had to tie them.',
      '足首から膝まで、固く巻いてある。\n結び目は後ろ。誰かに結んでもらわないと、できない場所だ。',
      '从脚踝缠到膝盖，缠得很紧。\n结打在后面，要别人帮忙才打得上。',
    ] },
  'carry-strap': {
    name: ['Carrying Strap', '背負い紐', '背带'],
    use: ['However hard you are pressed down, you can still walk and roll, though not far.', 'どれほど重みに潰されそうでも、歩けるし、転がれる。ただし、転がる幅は短い。', '压得再重，也还走得动，滚得动，只是滚不远。'],
    text: [
      'Broad across the shoulders, worn thin where the hands held it.\nThere is no buckle.',
      '肩に当たるところは広く、手で握るところは、すり減って細い。\n留め金は、ない。',
      '压在肩上的地方很宽，手抓的地方磨细了。\n没有扣子。',
    ] },
  turns: {
    name: ['An Agreement', '取り決め', '两个人的约定'],
    text: [
      '"Each of us one stretch, as far as the lamp."\nTally marks on the back, by two hands. After the first row, by one.',
      '「一人ひと区切りずつ。灯のところまで」\n裏に、二通りの筆で正の字。二列目からは、一通りだけ。',
      '“一人一段，背到灯那里换。”\n背面的正字有两种笔迹。从第二行起，只剩一种。',
    ] },
  'fifth-street': {
    name: ['Notice of Moving', '引っ越しのお知らせ', '搬家的告示'],
    text: [
      '"The Fifth Street opens tomorrow."\n"Residents of the Fourth are asked to leave by the window."',
      '「五番通り、明日より通行できます」\n「四番通りの皆さまは、窓からお出ましください」',
      '“第五条街，明日起通行。”\n“第四条街的各位，请从窗口出来。”',
    ] },
  'put-it-here': {
    name: ['Chalked Board', '白墨の板', '粉笔写的木板'],
    text: [
      '"Leave it with me."\nThe letters have been gone over so often that they are grooves by now.',
      '「ここに、置いていきな」\n何度もなぞられて、字が溝になっている。',
      '“先放我这儿。”\n字描过很多遍，木头上都描出了沟。',
    ] },
  'shoe-tag': {
    name: ['Claim Tag for Shoes', '靴の預かり札', '寄鞋的牌子'],
    text: [
      'A wooden tag with the same number on both sides. "Shoes. Twenty-six pairs."\nIt hangs on a thong of thick oxhide.',
      '表にも裏にも同じ番号を彫った木の札。「靴、二十六足」\n厚い牛革の紐がついている。',
      '一块木牌，正反两面同一个号码。“鞋，二十六双。”\n系牌子的，是一条厚牛皮。',
    ] },

  // ═════════ The seventh area, the High Pan: docs/HIGHPAN.md ═════════
  'push-board': {
    name: ['Morning Board', '朝の押し板', '早上的推板'],
    use: ['Heavy and wide. Hardly hurts, but shoves far. Against a wall, the foe stands dazed for a good while.', '重くて幅が広い。ほとんど傷つけないが、遠くまで押しやる。壁に当てれば、相手はしばらく動けない。', '又重又宽。几乎不疼，推得很远。推到墙上，对方要愣好一会儿。'],
    text: [
      'As wide as a door. The lower edge is bound in felt, so as not to wake anyone.\nThe grip has been wiped after every use.',
      '戸と同じ幅の板。誰も起こさないように、下の縁に毛氈が張ってある。\n握りは、使うたびに拭いてある。',
      '有一扇门那么宽。底边包着毡子，免得吵醒别人。\n把手每次用完都擦过。',
    ] },
  'rope-spool': {
    name: ['Spool of Rope', '綱の糸巻き', '一轴绳子'],
    use: ['Light. Heavy blow: throws a loop. Whatever it catches cannot get far for a while. A giant only slows.', '軽い。強攻撃で輪を投げる。かかった相手はしばらく遠くへ行けない。大物は、少し鈍るだけ。', '很轻。重击抛出一个圈，套住的几秒里走不远。大怪套不住，只慢一下。'],
    text: [
      'Two hundred yards, wound without one crossing.\nThe last arm\'s length has been tied and untied until it is soft.',
      '百尋あまり、一度も重ならずに巻いてある。\n端のひと尋だけ、結んではほどいたらしく、柔らかい。',
      '六十丈，绕得一圈不乱。\n只有绳头那一臂长，系了又解，都软了。',
    ] },
  'plain-head': {
    name: ['White Cap', '白い帽子', '白帽'],
    use: ['Weighs almost nothing.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'The strap goes under the chin and is pulled tight.\nIt is not there to keep the cap from falling off.',
      '顎の下で、紐をきつく締める。\n帽子が落ちないように、ではない。',
      '带子在下巴底下系紧。\n不是怕帽子掉下来。',
    ] },
  'plain-body': {
    name: ['White Day-Gown', '白い普段着', '白常服'],
    use: ['Weighs almost nothing. Carry no weight and stand still, and your breath comes back faster.', 'ほとんど重さがない。重みを何も持たずに立ち止まれば、息が早く整う。', '几乎没有重量。身上一点重量都不带，站着不动，力气回得更快。'],
    text: [
      'There were pockets. Someone has sewn them shut, with very small stitches.\nRound the waist, the cloth is worn by a rope.',
      'ポケットがあったらしい。とても細かい針目で、縫い閉じてある。\n腰のまわりだけ、綱に擦れている。',
      '本来有口袋，用很细的针脚缝死了。\n腰上一圈，是绳子磨的。',
    ] },
  'plain-arms': {
    name: ['White Gloves', '白い手袋', '白手套'],
    use: ['Weigh almost nothing.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'The fingertips are grey with dust.\nIt is the kind that gathers on top of cupboards.',
      '指先だけ、埃で灰色になっている。\n戸棚の上に積もる、あの埃だ。',
      '指尖沾着灰。\n是积在柜子顶上的那种灰。',
    ] },
  'plain-legs': {
    name: ['White Slippers', '白い上履き', '白软鞋'],
    use: ['Weigh almost nothing.', 'ほとんど重さがない。', '几乎没有重量。'],
    text: [
      'The soles are as good as new.\nThe toes are scuffed, on the upper side.',
      '底は、新品と変わらない。\n擦れているのは、つま先の、上の面だ。',
      '鞋底和新的一样。\n磨坏的是鞋尖，朝上的那一面。',
    ] },
  'loose-end': {
    name: ['Loose End', '綱の端', '绳头'],
    use: ['Roped, hooked or seized, you struggle free sooner.', '縛られても、鉤にかかっても、つかまれても、早く抜け出せる。', '被套住、钩住、抓住的时候，挣得更快。'],
    text: [
      'A hand\'s length of rope, frayed at one end.\nThe other end still has the shape of a knot in it.',
      '手のひらほどの綱。片端は、ほつれている。\nもう片端には、結び目の形が残っている。',
      '巴掌长的一截绳子，一头散开了。\n另一头，还留着打过结的形状。',
    ] },
  'house-rules': {
    name: ['House Rules', '住まいの心得', '住户须知'],
    text: [
      '"Put one thing down each morning. You need not say what."\n"Windows are to be kept shut. Good morning."',
      '「毎朝、ひとつ手放すこと。何かは、言わなくてよい」\n「窓は、閉めておくこと。おはようございます」',
      '“每天早上放下一样东西。不必说是什么。”\n“窗要关好。早上好。”',
    ] },
  'own-line': {
    name: ['The Morning List', '朝の名簿', '早上的单子'],
    text: [
      'Names, a page of them. The ink has run where a hand rested.\nThe last line is the same on every sheet. "Myself. Next week."',
      '名前が一枚ぶん。手を置いたところだけ、墨がにじんでいる。\n最後の行は、どの紙も同じ。「自分。来週」',
      '一整页名字。手按过的地方，墨洇开了。\n每一张的最后一行都一样。“我自己。下星期。”',
    ] },
  'recall-slip': {
    name: ['Receipt', '受取証', '收条'],
    text: [
      '"Received: all of it."\n"The bearer says he suddenly feels like telling a story."',
      '「受領。すべて」\n「本人いわく、急に、話がしたくなったとのこと」',
      '“收到：全部。”\n“本人说，忽然很想讲个故事。”',
    ] },

  // ═════════ The eighth area, the Chain: docs/CHAIN.md ═════════
  'rust-knife': {
    name: ['Rust Scraper', '錆落としの刃', '刮锈刀'],
    use: ['Short, wide and light. Keep at the same foe and each blow bites deeper, up to the fifth. Pause, and it starts over.', '短く、幅広で、軽い。同じ相手を続けて斬るほど、五度目まで深く入る。間を置くと、はじめから。', '又短又宽，很轻。接连砍同一个，一下比一下深，到第五下为止。停一停就从头来。'],
    text: [
      'It was twice as wide once. The rest has gone the same way as the rust.\nNo one asked where the iron went.',
      'もとは、倍の幅があった。残りは、錆といっしょに減っていった。\n鉄がどこへ行ったのか、誰も尋ねなかった。',
      '从前比现在宽一倍。少掉的，和锈一起刮没了。\n没有人问铁去了哪里。',
    ] },
  quilt: {
    name: ['Folded Quilt', '畳んだ布団', '叠起来的棉被'],
    use: ['For the left hand. Stops hammers and tremors, but no blade points. Held up, you make no noise, even on iron.', '左手に持つ。槌も揺れも受けとめるが、刃先は通す。構えていれば、鉄の上でも足音がしない。', '左手拿。挡得住砸和震，挡不住刀尖。举着走，踩在铁上也没有声音。'],
    text: [
      'Good for one more night. A ring has been pressed into the middle of it.\nThe corners are embroidered, each by a different hand.',
      'あとひと晩は、もちそうだ。真ん中に、輪の跡がついている。\n四隅に刺繍。どの隅も、違う人の針だ。',
      '大概还能垫一夜。中间压着一个圆印。\n四个角都绣了花，是四个人绣的。',
    ] },
  'ear-tube': {
    name: ['Listening Tube', '聞き筒', '听铁筒'],
    use: ['Stand still, and you hear what is behind the wall, and on which side.', '立ち止まると、壁の向こうに何かいるか、どちら側にいるかが聞こえる。', '站着不动，听得出墙后面有没有东西，在哪一边。'],
    text: [
      'One end is cold from the iron. The other is worn to the shape of an ear.\nIt was a left ear.',
      '片端は、鉄で冷えている。もう片端は、耳の形にすり減っている。\n左の耳だ。',
      '一头贴铁，冰凉。另一头磨成了耳朵的形状。\n是左耳。',
    ] },
  'night-notes': {
    name: ['Notes on the Ceiling', '天井の貼り紙', '贴在天花板上的纸条'],
    text: [
      '"To upstairs. It was quiet last night. I do not know who you are. Thank you."\n"Not at all. We are out of pillows. Tonight, a blanket."',
      '「上の方へ。ゆうべは静かでした。どなたか存じませんが、ありがとう」\n「いいえ。枕がなくなりました。今夜は、毛布です」',
      '“楼上的：昨晚没有响。不知道您是谁，谢谢。”\n“不客气。枕头用完了，今晚垫毯子。”',
    ] },
  'check-book': {
    name: ['Inspection Book', '点検簿', '检修簿'],
    text: [
      '"As before." One line a year, every line the same.\nThe last goes on a little. "As before. Somewhat thinner."',
      '「変わりなし」。年に一行、どの行も同じ。\n最後の行だけ、続きがある。「変わりなし。少し、細くなった」',
      '“照旧。”一年一行，行行一样。\n最后一行多了半句。“照旧。细了一点。”',
    ] },
  'escort-order': {
    name: ['Escort Order', '護送の書状', '押送的文书'],
    text: [
      '"One prisoner, one escort. Neither is to let go."\nWhere the names stood, a shoe has worn a hole.',
      '「囚人一名、付き添い一名。どちらも、手を離さぬこと」\n名前のところだけ、靴に擦れて穴があいている。',
      '“押送一名，随行一名。两人都不得松手。”\n写名字的地方，被鞋底磨穿了。',
    ] },
  'first-creak': {
    name: ['Page from a Diary', '日記の一枚', '一页日记'],
    text: [
      '"It never used to make a sound. Then one morning, once."\n"We all looked up."',
      '「前は、鳴らなかった。ある朝、一度だけ、鳴った」\n「みんなで、上を見た」',
      '“从前不响的。有一天早上，响了一声。”\n“我们都抬头看。”',
    ] },

  // ═════════ The ninth area, the Mud Bed: docs/MUD.md ═════════
  spade: {
    name: ['Spade', 'シャベル', '铲子'],
    use: ['Long, of middling weight. An ordinary foe finished off with it never comes back. One for each rest at a lamp.', '長くて、重さはほどほど。これでとどめを刺した並の敵は、二度と戻らない。灯で休むごとに一体まで。', '很长，不轻不重。最后一下用它打倒的小怪，再也不会回来。每在灯旁歇一次，只管一只。'],
    text: [
      'Somebody left it standing in the ground.\nThe grass has grown up round it, and not over it.',
      '誰かが、地面に立てたままにしていった。\n草は、まわりに伸びている。上には、かかっていない。',
      '有人把它插在地里，就没有回来拿。\n草围着它长，没有盖过它。',
    ] },
  'green-leaf': {
    name: ['A Green Leaf', '緑の葉', '一片绿叶'],
    use: ['Stand still, and nothing far off takes notice of you.', '立ち止まっていれば、遠くのものには気づかれない。', '站着不动，远处的就不会注意到你。'],
    text: [
      'One leaf. It has not wilted.\nIt weighs what a leaf weighs.',
      '葉が、一枚。しおれていない。\n葉の重さが、ちゃんとある。',
      '一片叶子，没有蔫。\n该有多重，就有多重。',
    ] },
  farewell: {
    name: ['Words for a Parting', '見送りの言葉', '送行的话'],
    text: [
      '"Lie down now. It has all been set down."\nBelow is a line for the name. It is empty.',
      '「横におなり。もう、ぜんぶ下ろしたから」\n下に、名前を書く欄がある。空いたままだ。',
      '“躺下吧，都放下了。”\n下面留着一格写名字，空着。',
    ] },

  // ═════════ The tenth area, the top of the Pillar and the Beam: docs/BEAM.md ═════════
  'last-report': {
    name: ['Two Reports', '二枚の報告', '两张报告'],
    text: [
      'One from the bottom of the heap, one from the top. "As before." "As before."\nThe hands are different. The words are not.',
      '山のいちばん下の一枚と、いちばん上の一枚。「変わりなし」「変わりなし」\n筆跡は違う。言葉は、同じだ。',
      '一张在最底下，一张在最上面。“照旧。”“照旧。”\n笔迹不同，字一样。',
    ] },
};
export default items;
