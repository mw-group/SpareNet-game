// What the things of the first area are called, what they do, and what one sees on them. Every text is [English, Japanese, Chinese], each written by itself.
// `use` is plain: how it wants to be played, and roughly how heavy it is. `text` never explains: it shows something and leaves the rest to the player.
// Numbers stand in gear.ts under the same ids. What must not be said aloud in the first area: docs/TRACES.md. Proof: check-words.mjs.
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
    use: ['Light and short. Heavy blow: drags the foe a step closer, and brings down what floats.', '軽くて短い。強攻撃で相手を一歩引き寄せ、浮いているものは引き落とす。', '又轻又短。重击把对方拉近一步，飘着的会被拽下来。'],
    text: [
      'For swinging crates in off the crane.\nWhen someone grew too light and drifted off the ledge, the dockers hooked them back. In the early days they were quick enough.',
      '吊り荷をたぐり寄せるための手鉤。\n軽くなりすぎた者が崖から流されると、荷役がこれで引き戻した。はじめのうちは、間に合っていた。',
      '用来把吊着的货箱拉到跟前。\n有人太轻，从崖边飘出去，吊货的就用它拽回来。起初都还来得及。',
    ] },
  pole: {
    name: ['Steelyard', '竿秤', '秤杆'],
    use: ['Long. Can thrust from behind a shield. Heavy blow: a full sweep, which walls will stop.', '長い。盾を構えたまま突ける。強攻撃でぐるりと薙ぐが、狭い所では壁に当たる。', '很长，举着盾也能刺。重击横扫一圈，窄的地方会磕到墙。'],
    text: [
      'The iron beam of a scale, one end ground to a point.\nThe cord sits a finger off true, so everything weighs a little less than it should. Whoever used it all those years never said a word.',
      '秤から外した鉄の竿。片端だけ、あとから尖らせてある。\n吊り緒が指一本ずれていて、何を量っても少し軽く出る。長年使っていた者は、誰にも言わなかった。',
      '秤上拆下来的铁杆，有一头后来磨尖了。\n提绳偏了一指，称什么都会轻一点。用了它一辈子的人，从来没有说过。',
    ] },
  maul: {
    name: ['Weight Maul', '分銅槌', '砣锤'],
    use: ['Very heavy, slow to recover. The more weight you carry with you, the harder it breaks their footing.', 'とても重く、空振りの隙が大きい。重さを多く抱えているほど、相手の構えを深く崩す。', '非常重，挥空了很难收回来。你身上带的重量越多，它砸得越狠。'],
    text: [
      "A scale weight lashed to a wooden handle.\nThe bearers beat other people's lead flat with it. Flat sheets take up less room, and there is always one more to carry.",
      '木の柄に分銅をくくりつけた槌。\n鉛負いたちは、これで他人の鉛を平たく叩いた。薄くすれば、もう一枚背負える。',
      '绑在木柄上的秤砣。\n背铅的人用它把别人的铅敲平。敲薄了，就还能再背一张。',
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
      '荷箱の蓋に、革紐を打ちつけたもの。\n内側に白墨で荷の名がある。「ひと冬ぶんの恋しさ　七斤」',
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
    use: ['Weighs next to nothing and stops nothing. You catch your breath sooner.', 'ほとんど重さがなく、身を守りもしない。息の戻りはじめが早い。', '几乎没有重量，也挡不住什么。停下来很快就能喘过气。'],
    text: [
      'The cloth you woke up in. Whatever colour it once was, it is not that now.\nYou did not wrap it yourself. The knot is where you cannot reach, and someone took care over it.',
      '目が覚めたとき、体に巻かれていた布。もとの色はもうわからない。\n自分で巻いたのではない。結び目は手の届かないところにあり、ていねいに結んである。',
      '醒来时裹在身上的布，旧得看不出原来的颜色。\n不是你自己裹的。结打在你够不着的地方，打得很仔细。',
    ] },
  'coat-head': {
    name: ["Traveller's Hat", '旅の帽子', '旅人的帽子'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Left at the gate by someone on the way in.\nThe brim is bent up at the front, as if they had stood a long time looking at the city.',
      '都へ入る誰かが、関に置いていった帽子。\nつばの前だけが反っている。長いあいだ、都を見上げていたらしい。',
      '进城的人留在关口的帽子。\n前面的帽檐翘着，像是抬头看了很久那座城。',
    ] },
  'coat-body': {
    name: ["Traveller's Coat", '旅の外套', '旅人的外套'],
    use: ['Light. A small blow will not make you spill your drink.', '軽い。飲んでいる最中に軽く打たれても、こぼさない。', '比较轻。喝汤时挨一下小的，不会洒。'],
    text: [
      'All the pockets have been turned out, all but the innermost.\nThat one was sewn shut afterwards, by a hand that was not used to sewing. There is a button inside.',
      '隠しはどれも裏返されている。いちばん内側のひとつを除いて。\nそこだけ、あとから縫い閉じてある。針に慣れない手だ。中に、釦がひとつ。',
      '口袋全都翻在外面，只有最里面那个没有。\n它是后来缝上的，针脚很笨。里面有一粒扣子。',
    ] },
  'coat-arms': {
    name: ["Traveller's Gloves", '旅の手袋', '旅人的手套'],
    use: ['Light.', '軽い。', '很轻。'],
    text: [
      'Two gloves, both for the right hand.\nSomeone out there has two left ones.',
      '手袋が一組。どちらも右手用だ。\n左手を二つ持っている人が、どこかにいる。',
      '一双手套，两只都是右手的。\n有个人拿着两只左手的走了。',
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
      'The elbows only bend one way: up, to take one more.\nPutting something down was not foreseen.',
      '肘は一方にしか曲がらない。もうひとつ受け取るほうにだけ。\n下ろすことは、考えられていない。',
      '手肘只能往上弯，好再接过一份。\n做它的人没有想过，要怎么放下来。',
    ] },
  'plate-legs': {
    name: ['Lead Greaves', '鉛の脛当て', '铅护腿'],
    use: ['Heavy.', '重い。', '很重。'],
    text: [
      'The knees are worn on the outside, from kneeling, and on the inside, from getting up again.',
      '膝は外側が減っている。ついたからだ。内側も減っている。また立ったからだ。',
      '膝盖外面磨破了，是跪的。里面也磨破了，是又站起来的。',
    ] },

  'old-shoes': {
    name: ['Deposited Shoes', '預けられた靴', '寄存的鞋'],
    use: ['No weight at all, and no protection. Foes hear you from only half as far. They still see you.', '重さがなく、守りにもならない。足音が敵に届く距離が半分になる。姿は見える。', '没有重量，也挡不住什么。脚步很轻，敌人要近一半才听得见，但还是看得见。'],
    text: [
      'On the ticket: "One pair of shoes. Eleventh deposit. Collected: never."\nThe size has been crossed out ten times, each time for one a little larger.',
      '札に「靴、一足。預かり、十一度目。受け取り、なし」とある。\n寸法が十回、書き直されている。そのたびに、少しずつ大きい。',
      '单子上写着：“鞋一双。第十一次寄存。取走：没有。”\n尺码划掉过十次，每次都改大一点。',
    ] },

  // ───────── Charms ─────────
  'empty-pan': {
    name: ['Empty Pan', '空の皿', '空秤盘'],
    use: ['While you carry no weight at all, blows pass you by a little longer in a roll.', '重さをひとつも抱えていないとき、転がる間に打たれにくくなる。', '身上一点重量都没带的时候，翻滚更不容易被打中。'],
    text: [
      'A brass pan the size of a palm. Two of its three cords are gone.\nHang it up empty and it sinks, by about the thickness of a hair.',
      '手のひらほどの真鍮の皿。三本の吊り緒のうち、二本は切れている。\n何も載せずに吊るすと、髪の毛一本ぶんだけ、下がる。',
      '巴掌大的铜盘，三根吊绳断了两根。\n什么也不放，把它提起来，它会往下沉一根头发那么多。',
    ] },
  'luggage-tag': {
    name: ["Someone's Claim Tag", '誰かの預かり札', '别人的寄存牌'],
    use: ['If you fall again before reaching what you dropped, it is not lost. Works once, then the tag is gone.', '落とした重さを拾う前にまた倒れても、一度だけ失わずにすむ。使うと札は消える。', '掉在地上的重量还没捡回来又倒下时，那一堆不会丢。只管用一次，用完牌子就没了。'],
    text: [
      'A wooden tag with a number on both sides.\nGoods are returned to the tag, not to the person. Hardly any tag was ever brought back.',
      '表にも裏にも同じ番号を彫った木の札。\n品は札と引き換えに返す。人は問わない。持ってきた者は、ほとんどいない。',
      '一块木牌，正反两面刻着同一个号码。\n取东西认牌不认人。牌子几乎没有人拿来过。',
    ] },
  'lead-tongue': {
    name: ['Lead Tongue', '鉛の舌', '铅舌头'],
    use: ['When the broth is gone you can still drink: you swallow some of the weight you carry, and it is spent.', '汁が尽きても飲む動作ができる。抱えた重さをひと塊のみこんで癒やす。のんだぶんは戻らない。', '汤喝完了还能再“喝”：吞下一份身上带的重量来疗伤。吞掉的就没有了。'],
    text: [
      'A piece of lead shaped like a tongue, to be held in the mouth.\nBearers were given one on their first day, so that they would not say whose it was they carried.',
      '舌の形をした鉛。口に含んで使う。\n鉛負いは初日にこれを渡された。誰のぶんを背負っているか、言わないように。',
      '一块舌头形状的铅，要含在嘴里。\n背铅的人第一天上工就领一块，免得说出是在替谁背。',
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
      'Trimmings from a lead sheet.\nWhoever swept them up supposed that so little would never be missed.',
      '鉛の板を切りそろえたときの、端。\n掃き集めた者は、これくらいなら誰も気づくまいと思っていた。',
      '裁铅板剩下的边角。\n扫起来的人想，这么一点，不会有人发现少了。',
    ] },
  rivet: {
    name: ['Scale Stud', '秤の鋲', '秤上的铜钉'],
    use: ['Set into a weapon, it makes the weapon stronger. It can be taken out again whole.', '武器に打ちこんで鍛える。外せば、そのまま戻ってくる。', '钉进武器，让它更厉害。以后拆下来，一颗也不会少。'],
    text: [
      'The studs along a steelyard mark the pounds.\nPull one out, and someone gets to keep a pound.',
      '竿秤に並んだ鋲は、一斤ごとの目印だ。\nひとつ抜けば、誰かの一斤が、誰かの手もとに残る。',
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
      'A dried fish with a slip of paper tied through the eye. Reason for seizure: "Too heavy."\nIt weighs nothing to speak of. It must have been a gift.',
      '目に紙札を通した干物。差し押さえの理由は「重すぎる」。\n持ってみると、ろくに重さはない。誰かへの土産だったのだろう。',
      '鱼眼里穿着一张扣押单。理由：“过重。”\n拿在手里并不重。大概是要带给谁的。',
    ] },

  // ───────── Kept, only to read ─────────
  'slip-baker': {
    name: ["A Baker's Receipt", 'パン屋の預かり証', '面包师的收条'],
    text: [
      '"Received: grief for a wife. Eleven pounds, four ounces. The depositor reports sleeping well."\nAdded the next day: "Depositor came back. He wished to know what it was that he had left."',
      '「受領　亡き妻への思い　十一斤四両。本人いわく、よく眠れるとのこと」\n翌日の書き足し。「本人再訪。何を預けたのか、教えてほしいという」',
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
      'A stone on a cord. The knot was tied from the outside, by someone kneeling down.\nA house number is scratched into it, in case of a strong wind.',
      '縄のついた石。結び目は外側から、しゃがんだ誰かの手で結ばれている。\n家の番地が刻んである。風の強い日のために。',
      '系着绳子的石头。结是别人蹲下来，从外面打的。\n上面刻着门牌号，怕哪天风大。',
    ] },
  'bearer-terms': {
    name: ["A Bearer's Terms", '鉛負いの雇い書', '背铅的雇单'],
    text: [
      '"Carry for others, paid by the day. After thirty years, one share of your own."\nThe back is covered in tally marks. They run past the edge of the paper, onto something else.',
      '「代わり背負い、日払い。三十年つとめた者には、自分のぶんを一つ与える」\n裏には正の字がびっしり並ぶ。紙の端でも終わらず、その先は別の何かに続いている。',
      '“代人背负，按日结钱。背满三十年，给自己的一份。”\n背面画满了正字，到纸边还没有完，接着画到别的什么上面去了。',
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
      '"Before opening. On the pan: one, empty. Reading: nought." The same line, day after day, to the foot of the page.\nBeside one of them a word was added, then crossed out so hard that the paper tore.',
      '「開門の前。皿の上、空がひとつ。目盛り、零」同じ行が、毎日、紙の下まで続く。\n一行の脇に何か書き足され、消されている。紙が破れるほど強く。',
      '“开关之前。盘上：空的一个。读数：零。”同样的一行，一天一天，写到纸底。\n有一行旁边添过一个词，又涂掉了，涂得太用力，纸都破了。',
    ] },
  'bare-weight': {
    name: ['Unstamped Weight', '刻印のない分銅', '没有戳记的砝码'],
    text: [
      'Every weight at the gate is stamped. This one is not.\nThe edges are round, as things get when they are kept in a pocket for a very long time and held now and then.',
      '関の分銅には、すべて刻印がある。これにはない。\n角が丸い。ずっと懐に入れて、ときどき握っていたものの丸さだ。',
      '关口的砝码都打着戳记。这一个没有。\n棱角都圆了，像是在怀里放了很多很多年，时不时握一握。',
    ] },
};
export default items;
