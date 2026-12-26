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
    use: ['Light and short. Heavy blow: drags the foe a step closer, and brings down what floats.', '軽くて短い。強攻撃で相手を一歩引き寄せ、浮いているものは引きずり下ろす。', '又轻又短。重击把对方拉近一步，飘着的会被拽下来。'],
    text: [
      'For swinging crates in off the crane.\nWhen someone grew too light and drifted off the ledge, the dockers hooked them back. In the early days they got there in time.',
      '吊り荷をたぐり寄せるための手鉤。\n軽くなりすぎた者が崖から流されると、荷役がこれで引き戻した。はじめのうちは、間に合っていた。',
      '用来把吊着的货箱拉到跟前。\n有人太轻，从崖边飘出去，吊货的就用它拽回来。起初都还来得及。',
    ] },
  pole: {
    name: ['Steelyard', '竿秤', '秤杆'],
    use: ['Long. Can thrust from behind a shield. Heavy blow: a full sweep, which walls will stop.', '長い。盾を構えたまま突ける。強攻撃でぐるりと薙ぐが、狭い所では壁に当たる。', '很长，举着盾也能刺。重击横扫一圈，窄的地方会磕到墙。'],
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
    use: ['One in each hand, so no shield. While you are light, strike straight out of a roll to cut through. Best from behind.', '両手に一本ずつ、盾は持てない。身が軽いとき、転がりざまに斬り抜ける。背後からの一撃が鋭い。', '一手一把，不能拿盾。身上轻的时候，滚完立刻出刀会穿过去。从背后最狠。'],
    text: [
      'Two short blades that used to be one pair of shears.\nEvery tether along the cliff has a cut in it. Every cut stops halfway.',
      '二本の短い刃。もとは一丁の大鋏だった。\n崖につながれた縄には、どれも切れ目がある。どれも、半分で止まっている。',
      '两把短刀，原来是一把大剪子。\n崖边每根拴人的绳上都有刀口。每一道都只割了一半。',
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
    use: ['Light. A small blow will not make you spill your drink.', '軽い。飲んでいる最中に軽く打たれても、こぼさない。', '比较轻。喝汤时挨一下小的，不会洒。'],
    text: [
      'All the pockets have been turned out, all but the innermost.\nThat one was sewn shut afterwards, badly. There is a button inside.',
      'ポケットはどれも裏返されている。いちばん内側のひとつを除いて。\nそこだけ、あとから縫い閉じてある。下手な針目だ。中に、釦がひとつ。',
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
    name: ["Weigher's Cap", '量り役の頭巾', '验重吏的帽子'],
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
      'Thick oxhide with a row of loops across the chest, one for each size of weight.\nThe loop for the smallest is worn right through.',
      '厚い牛革。胸に輪が並び、大きさごとに分銅を下げるようになっている。\nいちばん小さい分銅の輪だけが、擦り切れている。',
      '厚牛皮，胸口一排皮环，从大到小，每个挂一种砝码。\n挂最小砝码的那个环，已经磨断了。',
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
    name: ["Weigher's Clogs", '量り役の木靴', '验重吏的木鞋'],
    use: ['Of middling weight.', 'ほどほどの重さ。', '不轻不重。'],
    text: [
      'Wooden soles with the size burnt into them, and beside it their weight, to the ounce.\nIt had to be taken off every reading.',
      '木の底に大きさと、その重さが焼きつけてある。\n量るたびに、差し引くためだ。',
      '木头鞋底上烙着尺码，旁边烙着鞋的重量。\n每次称东西，都要把它减掉。',
    ] },
  'plate-head': {
    name: ['Lead Hood', '鉛の頭巾', '铅头罩'],
    use: ['Heavy.', '重い。', '很重。'],
    text: [
      'It bends the head forward, and the neck learns to stay that way.\nThe eyeholes are cut low, to see the next step.',
      'かぶると首が前に折れる。やがて、そのまま戻らなくなる。\n目の穴は低い。次の一段が見えるように。',
      '戴上头就垂下去，日子久了，再也抬不起来。\n眼孔开得很低，刚好看见下一级台阶。',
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
      'The slip lists twenty-six pairs. The first would fit in your palm.',
      '預かり証には二十六足とある。最初の一足は、手のひらに載る大きさだ。',
      '收条上记着二十六双。第一双只有巴掌长。',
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
    use: ['When the broth is gone you can still drink: you swallow some of the weight you carry, and it is spent.', '汁が尽きても飲む動作ができる。抱えた重みをひと塊のみこんで、傷を癒やす。のんだぶんは戻らない。', '汤喝完了还能再“喝”：吞下一份身上带的重量来疗伤。吞掉的就没有了。'],
    text: [
      'A piece of lead shaped like a tongue, to be held in the mouth.\nBearers get one on their first day, so as not to say whose it is they carry.',
      '舌の形をした鉛。口に含んで使う。\n鉛負いは初日に渡される。誰のぶんを背負っているか、言わないように。',
      '一块舌头形状的铅，要含在嘴里。\n背铅的第一天上工就领一块，免得说出是替谁背的。',
    ] },

  // ───────── Used up, or put into something ─────────
  flask: {
    name: ['Broth Flask', '汁の水筒', '汤壶'],
    use: ['Drink to heal. Filled again at every scale lamp.', '飲むと傷が癒える。秤灯で休むと、また満たされる。', '喝了疗伤。在秤灯旁休息，会重新装满。'],
    text: [
      'Hot broth. It was filled to the top before anyone asked where you came from.',
      '熱い汁。どこから来たのかと訊くより先に、なみなみと注いでくれた。',
      '热汤。还没有人问你从哪里来，就先给你盛满了。',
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
      '「開門の前。皿の上、空がひとつ。目盛り、零」毎日、同じ一行。\n一行の脇に何か書き足され、消されている。紙が破れるほど強く。',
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
    name: ['Casement', '開き窓', '窗扇'],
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
    use: ['Foes come over to look at any weight you lay down.', '下ろした重みを、敵が見に来る。', '你放下的重量，会引敌人过去看。'],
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
      '釦は、押されてくぼんでいる。\n裏の線は、はじめからつながっていない。',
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
      '「ランプが届きました。ひびもありません。こちらは、ちっとも悪くないです」\n「あまり思い出さないこと。朝には、見回りが来ます」',
      '“你的灯到了，一点都没有裂。下面挺好的。”\n“不要太想我。他们早上会来查。”',
    ] },

  // ═════════ The third area, the Pillar: docs/PILLAR.md ═════════
  rule: {
    name: ['Long Rule', '長尺', '长尺'],
    use: ['Heavy. It only goes straight: a very long thrust, a very long downward blow. At home on narrow stairs.', '重い。まっすぐにしか使えない。突きも振り下ろしも、とても長い。狭い階段でこそ活きる。', '很重，只走直线。刺得远，竖劈也远，不会横扫。窄楼梯上最好用。'],
    text: [
      'Marked along both edges.\nThe two sides do not agree.',
      '両側の縁に、目盛りが刻んである。\n右と左が、合っていない。',
      '两边都刻着刻度。\n两边对不上。',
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
    use: ['Light. Laying weight down carries you one step back, at no cost in stamina.', '軽い。重みを下ろすと、そのまま一歩さがる。体力は使わない。', '很轻。放下重量的那一下，人会顺势退一步，不花体力。'],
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
      '「今朝、針が髪一本ぶん傾いております」「見なおせ」二枚めも、同じ。\n三枚め。「今朝、針は正しく零」「よし」',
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
      '「零彫り　一つ」が四十枚、綴じてある。\n二枚めからは、もう一行ある。「零削り　一つ」',
      '“刻零一个。”这样的账单钉了四十张。\n从第二张起，每张都多一行：“去零一个。”',
    ] },
};
export default items;
