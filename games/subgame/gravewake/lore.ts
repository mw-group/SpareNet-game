// Gravewake, the names and the past: who is called what, what each thing one picks up tells, what people say.
// Nothing is said outright. Nobody gives a task: people talk about their own trouble, and the things remember.
// Chinese, Japanese and English are each written by themselves, not translated word for word.
// The whole story is in docs/souls-story/STORY.md.

import type { State } from './gear';

export type Lang = 'zh' | 'ja' | 'en';
type Line = Record<Lang, string>;
const L = (zh: string, ja: string, en: string): Line => ({ zh, ja, en });

export const NAMES: Record<string, Line> = {
  // The houses' own
  husk: L('枯客', '枯れ客', 'Husk'), collector: L('收账人', '取り立て人', 'Collector'), elder: L('借寿翁', '寿借りの翁', 'Borrowed Elder'),
  broker: L('掮客', '仲買人', 'Broker of Years'), creditor: L('大债主', '大債主', 'Great Creditor'), scale: L('讨债的秤', '取り立ての秤', 'The Scales That Collect'), infant: L('千岁婴', '千歳の嬰児', 'The Thousand-Year Infant'),
  sprout: L('新芽', '新芽', 'Sprout'), spore: L('孢子囊', '胞子嚢', 'Spore Sac'), gardener: L('修枝人', '剪定人', 'Pruner'),
  sample: L('七号样本', '七番標本', 'Sample Seven'), pollinator: L('授粉者', '授粉者', 'Pollinator'), rider: L('嫁接骑手', '接ぎ木の騎手', 'The Grafted Rider'), rootmother: L('根母', '根の母', 'The Root Mother'),
  servant: L('无面仆', '顔なしの従者', 'Faceless Servant'), draft: L('废稿', '書き損じ', 'Discarded Draft'), mirror: L('持镜人', '鏡持ち', 'Mirror Bearer'),
  tutor: L('家庭教师', '家庭教師', 'The Tutor'), heir36: L('第三十六代', '三十六代目', 'The Thirty-Sixth'), heir39: L('第三十九代', '三十九代目', 'The Thirty-Ninth'), first: L('初代', '初代', 'The First'),
  walker: L('梦游者', '夢に歩く者', 'Sleepwalker'), iced: L('半融者', '半ば融けた者', 'Half-Thawed'), giant: L('冻住的巨人', '凍った巨人', 'Frozen Giant'),
  watch: L('值夜人', '夜番', 'Night Watch'), early: L('早醒者', '早く覚めた者', 'Woken Early'), dreamgiant: L('梦魇巨人', '悪夢の巨人', 'The Dreaming Giant'), under: L('冰下之物', '氷の下のもの', 'The Thing Under the Ice'),
  kneeler: L('长跪者', '跪く者', 'Kneeler'), floater: L('离地者', '浮く者', 'Unmoored'), halfidol: L('半身像', '半身の像', 'Half Idol'),
  warden: L('香火守', '香守り', 'Incense Warden'), fallen: L('坠落者', '墜ちた者', 'The Fallen'), hands: L('千手塔', '千手の塔', 'The Tower of Hands'), seat: L('空座', '空の座', 'The Empty Seat'),
  shell: L('空壳', '抜け殻', 'Empty Shell'), noise: L('杂音', '雑音', 'Noise'), stitched: L('拼合体', '継ぎ合わせ', 'Stitched One'),
  proofreader: L('校对员', '校正者', 'Proofreader'), admin: L('管理员', '管理者', 'Administrator'), tracker: L('追踪者', '追跡者', 'The Tracker'), echo: L('回声', 'こだま', 'Echo'),
  tollman: L('收桥钱的', '橋銭取り', 'The Toll Man'), wellfish: L('井里的鱼', '井戸の魚', 'The Fish in the Well'), crowking: L('鸦王', '鴉の王', 'The Crow King'),
  king: L('不死君王', '不死の君主', 'The Undying King'),
  // People
  keeper: L('老守墓人', '老いた墓守', 'The old keeper'), mason: L('碑匠', '碑彫り', 'The mason'), numbers: L('认得编号的人', '番号を読む人', 'The one who reads numbers'),
  child: L('老孩子', '老いた子ども', 'The old child'), tender: L('园丁', '庭師', 'The gardener'), heir38: L('第三十八代', '三十八代目', 'The Thirty-Eighth'),
  watchman: L('守夜人', '夜を守る人', 'The watchman'), monk: L('还俗的修士', '還俗した修道士', 'The monk who came down'), seeker: L('找身体的人', '体を探す人', 'The one looking for a body'),
  // Places
  yard: L('墓园', '墓地', 'The Graveyard'), market: L('不夜集', '不夜の市', 'The Market That Never Sleeps'), manor: L('同面庄', '同じ顔の館', 'The Manor of One Face'),
  garden: L('疯长园', '伸びすぎた園', 'The Overgrown Garden'), ice: L('冰眠城', '氷に眠る都', 'The City Asleep in Ice'), temple: L('云上寺', '雲上の寺', 'The Temple Above the Clouds'),
  tower: L('云端塔', '雲の塔', 'The Tower in the Clouds'), bridge: L('断桥', '断たれた橋', 'The Broken Bridge'), hall: L('门后', '門の向こう', 'Behind the Gate'),
  catacombs: L('地下墓穴', '地下の墓所', 'The Catacombs'), sewer: L('下水道', '下水道', 'The Drains'), forest: L('嫁接林', '接ぎ木の森', 'The Grafted Wood'), archive: L('档案库', '書庫', 'The Archive'),
  grave0: L('墓园 · 自己的坟', '墓地 · 自分の墓', 'Graveyard · your own grave'), grave1: L('不夜集 · 秤院旁', '不夜の市 · 秤の庭の脇', 'Market · beside the yard of the scales'),
  grave2: L('不夜集 · 上宅', '不夜の市 · 上の家', 'Market · the upper houses'), grave3: L('不夜集 · 沟口', '不夜の市 · 溝の口', 'Market · the drain mouth'),
  grave4: L('不夜集 · 当铺后院', '不夜の市 · 質屋の裏庭', 'Market · the pawn yard'), grave5: L('地下墓穴 · 入口', '地下の墓所 · 入口', 'Catacombs · the way in'),
  grave6: L('冰眠城 · 井底', '氷に眠る都 · 井戸の底', 'Ice city · the foot of the well'), grave7: L('冰眠城 · 湖边', '氷に眠る都 · 湖のほとり', 'Ice city · by the lake'),
  grave8: L('同面庄 · 前院', '同じ顔の館 · 前庭', 'Manor · the court'), grave9: L('同面庄 · 少主房', '同じ顔の館 · 若君の間', 'Manor · the heir\'s room'),
  grave10: L('同面庄 · 正厅前', '同じ顔の館 · 広間の前', 'Manor · before the hall'), grave11: L('嫁接林 · 林东', '接ぎ木の森 · 東の端', 'Grafted wood · the east edge'),
  grave12: L('疯长园 · 花房', '伸びすぎた園 · 花の家', 'Garden · the flower house'), grave13: L('疯长园 · 根坑上', '伸びすぎた園 · 根の穴の上', 'Garden · above the root pit'),
  grave14: L('云上寺 · 山门', '雲上の寺 · 山門', 'Temple · the mountain gate'), grave15: L('云上寺 · 回廊', '雲上の寺 · 回廊', 'Temple · the cloister'),
  grave16: L('云端塔 · 顶层', '雲の塔 · 最上階', 'Tower · the top floor'), grave17: L('档案库 · 入口', '書庫 · 入口', 'Archive · the way in'),
};

interface Thing { name: Line; text: Line; end?: Line }
const T = (name: Line, text: Line, end?: Line): Thing => ({ name, text, end });

const THINGS: Record<string, Thing> = {
  spade: T(L('掘墓铲', '墓掘りの鋤', "Gravedigger's Spade"), L(
    '守墓人用旧了的铲子，铲口磨得发亮。\n\n六个家族都把用完的试验品送到这里，按废料算钱。守墓人收了钱，还是一个一个埋好，立了碑。碑上没有名字，只有编号。',
    '墓守が使い古した鋤。刃先だけが光っている。\n\n六つの家はどこも、使い終えた被験体をここへ送り、廃棄物として金を払った。墓守は金を受け取り、それでも一人ずつ埋めて碑を立てた。碑に名はなく、番号だけがある。',
    'A spade worn bright at the edge by the keepers.\n\nAll six houses sent their used test subjects here and paid for them as waste. The keepers took the money and buried each one properly all the same. The stones carry no names, only numbers.')),
  ledger: T(L('账刀', '帳簿の刃', 'Ledger Blade'), L(
    '裁账页用的薄刀，很快。\n\n不夜集的账上只有一种货：别人的日子。第一笔买卖里，卖主是个父亲，要的是药钱，卖了十年。那一页至今没有被裁掉。',
    '帳簿の頁を切る薄い刃。速い。\n\n不夜の市の帳簿にある品はひとつだけ、他人の日々だ。最初の取引で売り手は父親、欲しかったのは薬代、売ったのは十年。その頁はいまも切り取られていない。',
    'A thin knife for cutting ledger pages. It is quick.\n\nThe market keeps one kind of goods on its books: other people\'s days. In the first bargain the seller was a father, the price was medicine, and he sold ten years. That page was never cut out.')),
  glaive: T(L('修枝长刀', '剪定の長刀', 'Pruning Glaive'), L(
    '够得很远的长柄刀，本来是修剪人用的。\n\n改生族相信身体只是枝条，哪一段老了就剪掉，接上新的。后来没有人说得清，哪一段才是原来的自己。',
    '遠くまで届く長柄の刃。もとは人を剪定するためのもの。\n\n改生の家は体を枝だと考えた。古びた所は切り、新しいものを接ぐ。やがて、どこが元の自分なのか誰にも言えなくなった。',
    'A long-hafted blade with a far reach, made for pruning people.\n\nThe grafting house held that a body is only branches: cut what has aged, graft on something new. In time nobody could say which part had been themselves.')),
  sabre: T(L('家传佩刀', '家伝の佩刀', 'House Sabre'), L(
    '同面庄每一代家主佩的刀，其实一直是同一把。\n\n传名族不求自己不死，只求下一代和自己一模一样。孩子从会走路起就戴面具，学父亲怎么笑。三十九代人，用的是一张脸。',
    '同じ顔の館の当主が代々佩いた刀。じつはずっと同じ一振りだ。\n\n名を伝える家は自分の不死を求めなかった。次の代が自分と寸分違わぬことだけを求めた。子は歩けるようになると面をつけ、父の笑い方を習う。三十九代が、ひとつの顔を使った。',
    'The sabre worn by every master of the manor. It was always the same one.\n\nThe house of the name did not ask to live for ever, only that the next one be exactly themselves. A child wore the mask from its first steps and learned how father smiles. Thirty-nine generations have used one face.')),
  pick: T(L('冰镐', '氷の鶴嘴', 'Ice Pick'), L(
    '凿冰用的重镐，很慢，很沉。\n\n长眠族把自己冻起来，等一个更好的时代再醒。镐是留给外面的人用的：到了那一天，请把我们凿出来。外面没有人了。',
    '氷を穿つ重い鶴嘴。遅く、重い。\n\n長く眠る家は自分たちを凍らせ、もっと良い時代を待った。鶴嘴は外の者のために残された。その日が来たら、掘り出してくれ、と。外にはもう誰もいない。',
    'A heavy pick for breaking ice. Slow, and it weighs.\n\nThe sleeping house froze itself to wait for a better age. The pick was left for those outside: when the day comes, dig us out. There is nobody outside any more.')),
  mace: T(L('香炉锤', '香炉の槌', 'Censer Mace'), L(
    '挂在长链上的铜香炉，里面的灰早就凉了。\n\n求神族认为人差的只是一口气：断食、不眠、不想，一直做下去就成了神。做到最后的人确实什么都不想了。',
    '長い鎖に下がる銅の香炉。中の灰はとうに冷えている。\n\n神を求めた家は、人に足りないのは一息だけだと考えた。断食し、眠らず、思わない。続ければ神になると。最後まで続けた者は、たしかに何も思わなくなった。',
    'A brass censer on a long chain. The ash inside went cold long ago.\n\nThe house that sought the gods held that a person lacks only one breath: fast, wake, think nothing, and go on until you are a god. Those who went on to the end did indeed think nothing.')),
  wire: T(L('线刃', '線の刃', 'Wire Blade'), L(
    '一根绷紧的线，轻得几乎没有分量。\n\n上传族把心思一页一页抄出身体。抄完以后，塔里的那个说自己是本人，地上的那个也说自己是本人。两边都没有说谎。',
    '張りつめた一本の線。重さがほとんどない。\n\n写しの家は心を一頁ずつ体の外へ写した。写し終えると、塔の中の者は自分が本人だと言い、地上の者も自分が本人だと言った。どちらも嘘ではなかった。',
    'One taut wire, almost without weight.\n\nThe copying house wrote the mind out of the body page by page. When it was done, the one in the tower said it was the person, and so did the one on the ground. Neither was lying.')),

  shroud: T(L('裹尸布', '経帷子', 'Burial Shroud'), L(
    '醒来的时候身上裹着的布，洗过很多次。\n\n有人每次都把你重新洗净、裹好、埋下去。布角绣着编号，针脚一次比一次抖。',
    '目覚めたとき体に巻かれていた布。何度も洗われている。\n\n誰かが毎回あなたを洗い、包み、埋め直している。布の角に番号が縫ってあり、その針目は回を追うごとに震えている。',
    'The cloth you woke in, washed many times.\n\nSomebody washes you, wraps you and buries you again each time. The number is stitched in a corner, and the stitches shake a little more with every burial.')),
  coat: T(L('收账人的外套', '取り立て人の外套', "Collector's Coat"), L(
    '内袋很多的厚外套。每个袋子装一个人欠下的日子。\n\n夺寿族从不抢。他们只是借钱给走投无路的人，利息用日子算。',
    '内ポケットの多い厚い外套。ポケットひとつに、一人が借りた日々が入る。\n\n寿を奪う家は奪ったことがない。行き場のない者に金を貸し、利子を日々で数えただけだ。',
    'A thick coat with many inner pockets, one for the days each person owes.\n\nThe house of years never robbed anyone. It lent money to people with nowhere left to turn, and counted the interest in days.')),
  bark: T(L('树皮甲', '樹皮の鎧', 'Bark Armour'), L(
    '从人身上长出来又剥下的树皮，还带着一点体温。\n\n花房里的第一批样本是签了字的园丁。后来的样本没有人问过。',
    '人の体から生え、剥がされた樹皮。まだ少し体温がある。\n\n花の家の最初の標本は、署名した庭師たちだった。その後の標本には誰も尋ねなかった。',
    'Bark that grew out of a person and was peeled off, still faintly warm.\n\nThe first samples in the greenhouse were gardeners who signed for it. Nobody asked the later ones.')),
  livery: T(L('仆人的制服', '従者の仕着せ', "Servant's Livery"), L(
    '同面庄仆人的制服，领口有一圈磨痕，是面具的系带留下的。\n\n没学像的孩子不能当继承人，就摘了名字，留下来伺候学像了的那个。',
    '同じ顔の館の従者の仕着せ。襟に面の紐の擦れ跡がある。\n\n似ることのできなかった子は跡継ぎになれず、名を外され、似ることのできた子に仕えた。',
    'Livery of the manor, worn through at the collar where the cord of a mask ran.\n\nA child who never learned the likeness could not inherit. It gave up its name and stayed to serve the one who had.')),
  fur: T(L('守夜的皮袄', '夜番の毛皮', "Watcher's Fur"), L(
    '很重，很暖。\n\n总得有人醒着看炉子。说好了轮流，每人守十年。第一班的人到期去叫第二班，舱门冻死了。',
    '重く、暖かい。\n\n誰かが起きて炉を見ていなければならない。十年ずつの交代と決めてあった。最初の番の者が期限に次の番を起こしに行くと、棺の蓋は凍りついていた。',
    'Heavy and warm.\n\nSomebody has to stay awake and mind the furnace. They agreed on turns of ten years. When the first watch went to wake the second, the lid had frozen shut.')),
  robe: T(L('朝山的袍子', '巡礼の衣', "Pilgrim's Robe"), L(
    '膝盖的地方补了又补。\n\n上山的人很多，下山的只有一个。问他山上有什么，他说：有很多人跪着，没有人知道在朝谁跪。',
    '膝のところが何度も継いである。\n\n山へ上る者は多く、下りた者は一人だけだ。上に何があるかと問われて、彼は答えた。大勢が跪いている。誰に向かってかは、誰も知らない。',
    'Patched at the knees, and patched again.\n\nMany went up the mountain and only one came down. Asked what is up there, he said: many people kneeling, and none of them knows to whom.')),
  casing: T(L('壳', '殻', 'Casing'), L(
    '抄完之后剩下的身体，塔里叫它壳，按件回收。很硬，也很重。\n\n壳还会走路，还认得回家的路。家里人不知道该不该开门。',
    '写し終えたあとに残る体を、塔では殻と呼び、個数で回収した。硬く、重い。\n\n殻はまだ歩き、家への道も覚えている。家の者は戸を開けてよいのか分からなかった。',
    'What is left of a body once it has been copied out. The tower calls it casing and collects it by the piece. Hard, and heavy.\n\nA casing still walks and still knows the way home. The family did not know whether to open the door.')),

  'ring-breath': T(L('长气戒', '長息の指輪', 'Ring of Long Breath'), L('气更长。\n\n集市的脚夫戴的。背着别人的日子走路，要比别人多喘一口气。', '息が長くなる。\n\n市の荷運びがはめていたもの。他人の日々を背負って歩くには、人より一息多く要る。', 'More breath.\n\nWorn by the porters of the market. To carry other people\'s days one needs one breath more than they do.')),
  'ring-stone': T(L('石心戒', '石の心の指輪', 'Stone Heart Ring'), L('命更厚。\n\n冻得最久的人手上的。他是自己走进冰里的，走之前把戒指给了女儿，女儿又给他戴了回去。', '命が厚くなる。\n\nいちばん長く凍っていた者の指にあった。彼は自分で氷へ入り、その前に指輪を娘に渡した。娘はそれを彼の指に戻した。', 'More life.\n\nFrom the hand of the one frozen longest. He walked into the ice himself and gave the ring to his daughter first. She put it back on his finger.')),
  'ring-moth': T(L('蛾戒', '蛾の指輪', 'Moth Ring'), L('得到的墓土更多。\n\n蛾子总往坟上的灯飞。守墓人说，它们是来还东西的。', '得られる墓の土が増える。\n\n蛾は墓の灯りへ飛ぶ。墓守は言う。あれは返しに来ているのだ、と。', 'More grave soil from the fallen.\n\nMoths fly to the lamps on the graves. The keepers say they come to give something back.')),
  'ring-scale': T(L('秤星戒', '秤の目の指輪', 'Ring of the Beam'), L('弹刀更容易让对方失去平衡。\n\n千岁婴的。它活了一千年，一天也没有长大：买来的日子只能用来不死，不能用来活。', '弾いたとき、相手が体勢を崩しやすくなる。\n\n千歳の嬰児のもの。千年生きて、一日も育たなかった。買った日々は死なないことにしか使えず、生きることには使えない。', 'A deflect unbalances the other more often.\n\nThe Infant\'s. It lived a thousand years and did not grow by a day: bought days can only be spent on not dying, never on living.')),
  'ring-root': T(L('根须戒', '根の指輪', 'Root Ring'), L('多带一瓶药。\n\n根母的。她是第一个自愿的，想给生病的孩子换一副不会坏的身体。孩子现在是园子的一部分。', '薬を一つ多く持てる。\n\n根の母のもの。最初に自ら名乗り出た人で、病気の子に壊れない体を与えたかった。子はいま園の一部になっている。', 'One more flask.\n\nThe Root Mother\'s. She was the first to volunteer: she wanted a body that would not fail for her sick child. The child is part of the garden now.')),
  'ring-mask': T(L('面具戒', '面の指輪', 'Mask Ring'), L('弹刀的时机更宽。\n\n初代的。面具底下没有脸。第二代的面具是照着他的面具做的，不是照着他。', '弾きの間合いが広くなる。\n\n初代のもの。面の下に顔はなかった。二代目の面は彼の面を写したもので、彼を写したものではない。', 'A wider moment for the deflect.\n\nThe First\'s. There was no face under the mask. The second mask was made after his mask, not after him.')),
  'ring-bell': T(L('醒钟戒', '目覚めの鐘の指輪', 'Ring of the Waking Bell'), L('药回得更多。\n\n冰下之物的。城里所有人做的是同一个梦，梦太重，沉到了冰底下，长出了形状。', '薬の効きが増す。\n\n氷の下のもののもの。都の者は皆同じ夢を見ていた。夢は重すぎて氷の底へ沈み、形を持った。', 'A flask restores more.\n\nFrom the Thing Under the Ice. Everybody in the city dreamed one dream. It grew too heavy, sank under the ice, and took a shape.')),
  'ring-seat': T(L('空座戒', '空の座の指輪', 'Ring of the Empty Seat'), L('趁对方失衡的那一刀更重。\n\n空座的。寺里的人终于把神请来了。神坐下，看了看他们，什么也没说。', '崩れた相手への一太刀が重くなる。\n\n空の座のもの。寺の者たちはついに神を招いた。神は座り、彼らを見て、何も言わなかった。', 'The cut into an opening is heavier.\n\nFrom the Empty Seat. The temple did call a god down at last. It sat, looked at them, and said nothing.')),
  'ring-echo': T(L('回声戒', 'こだまの指輪', 'Echo Ring'), L('翻滚时躲得开的时间更长。\n\n回声的。塔里第一个被抄出去的人，后来又被抄了一千次，为了备份。一千个人同时说话，听起来像回声。', '回避で避けられる時間が延びる。\n\nこだまのもの。塔で最初に写された人は、その後、控えのために千回写された。千人が同時に話すと、こだまのように聞こえる。', 'A longer safe moment in the roll.\n\nEcho\'s. The first one copied out in the tower was copied a thousand times more, for safety. A thousand of one person speaking at once sounds like an echo.')),

  'core-debt': T(L('秤砣', '秤の錘', 'The Weight'), L(
    '不夜集的核心。称第一笔买卖用的砣。\n\n带回墓园，在自己的坟前把它埋掉。',
    '不夜の市の核。最初の取引を量った錘。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。',
    'The core of the market: the weight of the first bargain.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('砣埋进了土里。\n\n集市所有的账都是照它称的。没有了砣，欠下的日子一下子都到了期。远处的灯一盏一盏灭了。', '錘は土に埋まった。\n\n市のすべての帳簿はこれで量られていた。錘がなくなり、借りられた日々はいっせいに期限を迎えた。遠くの灯りがひとつずつ消えていく。', 'The weight went into the earth.\n\nEvery account in the market was weighed against it. Without it all the borrowed days fell due at once. Far off, the lamps went out one by one.')),
  'core-graft': T(L('母种', '母の種', 'The Mother Seed'), L('疯长园的核心。所有嫁接用的都是它的枝。\n\n带回墓园，在自己的坟前把它埋掉。', '伸びすぎた園の核。すべての接ぎ木はこの枝から取られた。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。', 'The core of the garden: every graft was cut from it.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('种子埋进了土里。\n\n它第一次被种在该种的地方。园子里，接上去的枝一段一段枯了，露出底下的人。他们终于可以老了。', '種は土に埋まった。\n\n初めて、あるべき場所に植えられた。園では接いだ枝が一節ずつ枯れ、下にいた人が現れた。彼らはやっと老いることができる。', 'The seed went into the earth.\n\nFor the first time it was planted where a seed belongs. In the garden the grafts withered joint by joint and showed the people beneath. They may grow old at last.')),
  'core-name': T(L('初代面具', '初代の面', 'The First Mask'), L('同面庄的核心。每一张面具都是照它做的。\n\n带回墓园，在自己的坟前把它埋掉。', '同じ顔の館の核。すべての面はこれを写して作られた。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。', 'The core of the manor: every mask was made after it.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('面具埋进了土里。\n\n庄子里的人摘下面具，互相看了很久。谁也不认识谁。有一个人先笑了，笑得和谁都不像。', '面は土に埋まった。\n\n館の者たちは面を外し、長いあいだ互いを見た。誰も誰のことも知らなかった。一人が先に笑った。誰にも似ていない笑い方だった。', 'The mask went into the earth.\n\nIn the manor they took their masks off and looked at each other for a long time. Nobody knew anybody. One of them laughed first, and it was like nobody else\'s laugh.')),
  'core-sleep': T(L('醒钟', '目覚めの鐘', 'The Waking Bell'), L('冰眠城的核心。说好了，更好的时代来了就敲它。从来没有响过。\n\n带回墓园，在自己的坟前把它埋掉。', '氷に眠る都の核。もっと良い時代が来たら鳴らす約束だった。一度も鳴っていない。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。', 'The core of the ice city. It was to be rung when the better age had come. It never rang.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('埋下去之前，你敲了它一下。\n\n脚底下很深的地方，冰裂了。没有更好的时代，只有现在。他们醒了。', '埋める前に、あなたは一度だけ鐘を鳴らした。\n\n足の下のずっと深い所で氷が割れた。もっと良い時代などなく、今があるだけだ。彼らは目を覚ました。', 'Before you buried it you rang it once.\n\nFar below your feet the ice cracked. There is no better age, only now. They woke.')),
  'core-ascend': T(L('神位', '神の座', 'The Seat'), L('云上寺的核心。给神留的位子。\n\n带回墓园，在自己的坟前把它埋掉。', '雲上の寺の核。神のために空けておいた座。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。', 'The core of the temple: the seat kept free for a god.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('位子埋进了土里。\n\n山上跪着的人没有了朝的方向。有人站起来揉了揉膝盖，说：我饿了。', '座は土に埋まった。\n\n山で跪いていた者たちは向かう先を失った。一人が立ち上がって膝をさすり、言った。腹が減った。', 'The seat went into the earth.\n\nOn the mountain the kneeling ones had nothing left to kneel towards. One stood up, rubbed his knees and said: I am hungry.')),
  'core-upload': T(L('原始盘', '原本の盤', 'The First Disc'), L('云端塔的核心。第一个被抄出去的人的原稿。\n\n带回墓园，在自己的坟前把它埋掉。', '雲の塔の核。最初に写された人の原本。\n\n墓地へ持ち帰り、自分の墓の前で土に返すこと。', 'The core of the tower: the original of the first one who was copied out.\n\nCarry it back to the graveyard and give it to the earth by your own grave.'),
    L('盘埋进了土里。\n\n塔里一千个声音停了。只剩一个，很小，问：现在是哪一年？没有人回答，它好像松了一口气。', '盤は土に埋まった。\n\n塔の千の声が止んだ。ひとつだけ残った小さな声が尋ねた。いまは何年だ。答える者はなく、声はほっとしたようだった。', 'The disc went into the earth.\n\nIn the tower a thousand voices stopped. One was left, a small one, and it asked: what year is it? Nobody answered, and it seemed relieved.')),

  'tag-debt': T(L('编号牌 · 当铺', '番号札 · 質屋', 'Number Tag · pawn yard'), L('薄铁片，打着一串数字，和你手臂上的一样。\n\n背面刻着：抵押物，寿数不详，利息照收。\n\n拿给认得编号的人看看。', '薄い鉄の札。打たれた数字は、あなたの腕のものと同じだ。\n\n裏に刻んである。担保、寿命不明、利子は通常どおり。\n\n番号を読む人に見せるとよい。', 'A thin iron tag. The number punched in it is the one on your arm.\n\nOn the back: collateral, span unknown, interest as usual.\n\nShow it to the one who reads numbers.')),
  'tag-graft': T(L('编号牌 · 苗圃', '番号札 · 苗床', 'Number Tag · nursery'), L('挂在花盆上的铁片，还是你的编号。\n\n背面：接了七次，七次都自己长回了原样。无用。', '植木鉢に下がっていた鉄の札。やはりあなたの番号だ。\n\n裏に。七度接いだ。七度とも元の形に戻った。役に立たず。', 'An iron tag from a flower pot. Your number again.\n\nOn the back: grafted seven times, grew back as it was seven times. Useless.')),
  'tag-name': T(L('编号牌 · 育婴室', '番号札 · 子供部屋', 'Number Tag · nursery room'), L('系在小床栏杆上的铁片，你的编号。\n\n背面：戴面具三年，摘下来仍是自己的脸。退回。', '小さな寝台の柵に結ばれた鉄の札。あなたの番号。\n\n裏に。三年面をつけさせた。外すと自分の顔のままだった。返品。', 'An iron tag tied to the rail of a cot. Your number.\n\nOn the back: wore the mask three years, took it off and still had its own face. Returned.')),
  'tag-sleep': T(L('编号牌 · 试冻间', '番号札 · 試し凍りの間', 'Number Tag · trial room'), L('冻在冰里的铁片，你的编号。\n\n背面：冻了四十年，解冻后问的第一句话是今天几号。不合格，他应该问现在是什么时代。', '氷に閉じ込められた鉄の札。あなたの番号。\n\n裏に。四十年凍らせた。融かして最初に尋ねたのは今日の日付。不合格。尋ねるべきは時代である。', 'An iron tag frozen into the ice. Your number.\n\nOn the back: frozen forty years; first thing asked on thawing was the date. Failed. He should have asked what age it was.')),
  'tag-ascend': T(L('编号牌 · 回廊', '番号札 · 回廊', 'Number Tag · cloister'), L('压在蒲团底下的铁片，你的编号。\n\n背面：断食百日，不眠百日。问他看见了什么，他说看见了家。逐下山。', '座布団の下にあった鉄の札。あなたの番号。\n\n裏に。断食百日、不眠百日。何が見えたかと問うと、家が見えたと答えた。山から下ろす。', 'An iron tag under a prayer mat. Your number.\n\nOn the back: a hundred days without food, a hundred without sleep. Asked what he saw, he said home. Sent down.')),
  'tag-upload': T(L('编号牌 · 第三层', '番号札 · 三階', 'Number Tag · third floor'), L('插在机柜上的铁片，你的编号。\n\n背面：抄写九次，每次抄出来的都不肯承认自己是抄的。原件销毁未果。', '機械の棚に差してあった鉄の札。あなたの番号。\n\n裏に。九度写した。写しはどれも自分が写しだと認めなかった。原本の破棄に失敗。', 'An iron tag slotted into a rack. Your number.\n\nOn the back: copied nine times; no copy would admit to being one. Destruction of the original failed.')),

  'shard-1': T(L('药瓶碎片', '薬瓶のかけら', 'Flask Shard'), L('不属于任何一家的东西身上掉下来的。多带一瓶药。\n\n世界坏了以后，有些东西只是自己长歪了，和不死没有关系。', 'どの家のものでもないものが落とした。薬を一つ多く持てる。\n\n世界が壊れたあと、不死とは関わりなく、ただ歪んで育ったものもいる。', 'Fallen from something that belonged to no house. One more flask.\n\nAfter the world broke, some things simply grew crooked. It had nothing to do with deathlessness.')),
};
THINGS['shard-2'] = THINGS['shard-1']; THINGS['shard-3'] = THINGS['shard-1'];

export function text(lang: Lang, id: string): { name: string; text: string; end?: string } {
  const t = THINGS[id];
  return t ? { name: t.name[lang], text: t.text[lang], end: t.end?.[lang] } : { name: id, text: '' };
}

// What people say. Each talks about their own trouble; taken together they point the way.
// first: the first meeting. again: later. mid: once the small head of their region lies. done: once its founder lies.
const TALK: Record<string, Record<string, Line[]>> = {
  keeper: {
    first: [L('你醒了。坟留不住人了，也不是你一个。', '起きたか。墓はもう人を留めておけん。お前だけじゃない。', 'You are awake. The graves hold nobody any more, and you are not the only one.'),
      L('往有灯的地方走吧，那里的人最怕黑。', '灯りのあるほうへ行け。あそこの連中がいちばん闇を怖がる。', 'Walk towards the lamps. The people there fear the dark most.')],
    again: [L('六家各有一样放不下的东西。放不下，所以谁也死不了。', '六つの家にはそれぞれ、手放せないものがある。手放せんから、誰も死ねん。', 'Each of the six houses has one thing it cannot let go of. That is why nobody can die.'),
      L('我只会埋东西。你要是带回来什么，就埋在你自己的坟前。', 'わしにできるのは埋めることだけだ。何か持ち帰ったら、お前の墓の前に埋めろ。', 'Burying is all I know. If you bring something back, bury it by your own grave.')],
    died: [L('又回来了。没事，我再埋一次就是。你那块碑，我每次都重刻。', 'また戻ったか。かまわん、もう一度埋めるだけだ。お前の碑は毎回彫り直しておる。', 'Back again. Never mind, I shall bury you once more. Your stone I cut anew every time.')],
    some: [L('土松了一点。我听得出来。', '土が少しやわらいだ。わしには分かる。', 'The earth is a little looser. I can hear it.'),
      L('埋你的时候我总是埋得很认真。大概就是因为这个，你丢得比别人慢。', 'お前を埋めるときは、いつも丁寧に埋めた。たぶんそのせいで、お前は人より失うのが遅い。', 'I always buried you with care. Perhaps that is why you lose yourself more slowly than the others.')],
    all: [L('六样都入土了。南边那道门，是他给自己留的。', '六つとも土に入った。南のあの門は、あの方が自分のために残したものだ。', 'All six are in the earth. The gate to the south is the one he kept for himself.'),
      L('他是唯一做成了的人。我们当年收钱埋人，埋的就是他试剩下的。去吧。', '成し遂げたのはあの方だけだ。わしらが金を取って埋めたのは、あの方の試し残りだ。行け。', 'He is the only one for whom it worked. What we took money to bury was what his trials left over. Go.')],
  },
  mason: {
    first: [L('碑我刻，刀我也磨。都是石头上的活。', '碑も彫るし、刃も研ぐ。どちらも石の仕事だ。', 'I cut stones and I whet blades. Both are work on stone.'),
      L('给我墓土。死人身上落下来的，比什么都磨得快。', '墓の土をくれ。死人から落ちたものは、何よりよく研げる。', 'Give me grave soil. What falls from the dead whets better than anything.')],
    again: [L('你的编号我刻过太多次了，闭着眼都能刻。哪天让我刻个名字吧。', 'お前の番号は彫りすぎた。目をつぶっても彫れる。いつか名前を彫らせてくれ。', 'I have cut your number so often I could do it blind. Let me cut a name one day.')],
  },
  numbers: {
    0: [L('手臂给我看看。……六家的戳都在上面。我只在一个人身上见过这个。', '腕を見せてくれ。……六つの家の印が全部ある。これを見たのは一人だけだ。', 'Show me your arm. ... The marks of all six houses. I have seen that on one person only.'),
      L('每家都有一间试东西的屋子。屋里应该还留着你的牌子。找到了拿来，我念给你听。', 'どの家にも試しの部屋がある。そこにお前の札が残っているはずだ。見つけたら持ってこい。読んでやる。', 'Every house has a room where it tried things out. Your tag should still be there. Bring what you find and I shall read it to you.')],
    1: [L('一块。上面写着“无用”。你对他们来说没有一次是有用的，这是好话。', '一枚。「役に立たず」とある。お前は連中にとって一度も役に立たなかった。褒め言葉だ。', 'One. It says "useless". You were never once of use to them. I mean that kindly.')],
    3: [L('三块了。接不上，戴不住，冻不改。你身上有个东西，他们怎么也拿不走。', '三枚。接げず、被らず、凍っても変わらず。お前の中には、連中がどうしても取れなかったものがある。', 'Three now. Would not graft, would not wear the mask, would not change in the ice. There is something in you they could never take.')],
    6: [L('六块齐了。六家各做对了一小半，凑在你身上，互相抵掉了。所以你死得成，又回得来。', '六枚そろった。六つの家はそれぞれ少しだけ正しく、それがお前の中で打ち消し合った。だから死ねるし、戻れる。', 'All six. Each house got a small part right, and in you the parts cancel each other. So you can die, and you can come back.'),
      L('他要的本来是这个。你是他的草稿。他照着你把自己做成了，然后把你当废纸扔了。', 'あの方が欲しかったのは本来これだ。お前は下書きだった。お前を手本に自分を仕上げ、お前を反故として捨てた。', 'This is what he was after. You are his draft. He made himself after you and threw you away like waste paper.'),
      L('有了这六块牌子，到了最后你可以选一条别人选不了的路：躺回去，这一次不再醒。', 'この六枚があれば、最後に、他の者には選べぬ道を選べる。横になり、今度こそ目覚めぬ道だ。', 'With these six you may, at the very end, take a way open to nobody else: lie down again, and this time not wake.')],
  },
  child: {
    first: [L('别看我这样，我今年九岁。爹把我的六十年卖了，换了一间铺子。', 'こう見えて九つだよ。父ちゃんがおれの六十年を売って、店を一軒買ったんだ。', 'Do not go by my looks. I am nine. Father sold sixty of my years and bought a shop.'),
      L('东边有坡上去。背秤的那个在上面，伸手的时候别挡，躲。', '東に上り坂がある。秤を背負ったやつは上だ。手を伸ばしてきたら受けるな、よけろ。', 'There is a ramp to the east. The one with the scales is up there. When he reaches for you, do not block. Be elsewhere.')],
    again: [L('西边庄子里也有个孩子，戴着面具，不肯学他爹笑。我们隔着墙说过话。', '西の館にも子どもがいる。面をつけて、父ちゃんの笑い方を習うのを嫌がってる。塀ごしに話したことがある。', 'There is a child in the manor to the west too, in a mask, who will not learn father\'s smile. We have talked through the wall.')],
    mid: [L('秤没了？那北边的门就开了。里面那个比我还小，也比谁都老。', '秤がいなくなった？ じゃあ北の戸は開いてる。中にいるのはおれより小さくて、誰より年寄りだ。', 'The scales are gone? Then the door to the north is open. The one inside is smaller than me, and older than anybody.')],
    done: [L('我的日子回来了一些。你看，我掉了一颗牙。九岁是该掉牙的。', '日々が少し戻ってきた。ほら、歯が一本抜けた。九つなら抜ける頃だ。', 'Some of my days came back. Look, I lost a tooth. At nine one should.')],
  },
  tender: {
    first: [L('小心脚下，它们刚睡着。……对，我在跟草说话。它们以前是我同事。', '足もとに気をつけて。やっと眠ったところなんだ。……そう、草に話している。前は同僚だった。', 'Mind where you step, they have only just gone to sleep. ... Yes, I am talking to the plants. They used to work with me.'),
      L('倒下的新芽要补一刀，不然它自己会再长起来。', '倒れた新芽にはもう一太刀。でないと、ひとりでにまた伸びる。', 'Cut a fallen sprout once more, or it grows back by itself.')],
    again: [L('花房后面有个坑，根一直扎到地底下很冷的地方。底下有人敲过，我没敢应。', '花の家の裏に穴がある。根は地の底の、ひどく冷たい所まで伸びている。下から叩く音がした。返事はできなかった。', 'Behind the greenhouse there is a pit. The roots go down to somewhere very cold. Somebody knocked from below. I did not dare answer.')],
    mid: [L('骑手原来是两个人，一对兄弟。哥哥腿坏了，弟弟说：接在我身上吧。', '騎手はもとは二人、兄弟だった。兄の脚が駄目になり、弟が言った。おれに接げばいい。', 'The rider was two people once, brothers. The elder\'s legs failed, and the younger said: graft him onto me.')],
    done: [L('她躺下了？她的孩子就在她脚边那棵树里。她一直是抱着的。', '彼女は横になったか。あの人の子は、足もとのあの木の中にいる。ずっと抱いていたんだ。', 'She lies? Her child is in the tree at her feet. She was holding it all this time.')],
  },
  heir38: {
    first: [L('我是第三十八代。我把面具摘了，所以他们另立了第三十九代。', '私は三十八代目だ。面を外した。それで彼らは三十九代目を立てた。', 'I am the thirty-eighth. I took the mask off, so they made a thirty-ninth.'),
      L('他是我儿子。他出剑的样子，是我教的，不是那张脸教的。', 'あれは私の息子だ。あの剣の出し方は私が教えた。あの顔が教えたのではない。', 'He is my son. The way he draws was taught by me, not by that face.')],
    again: [L('墙那边集市上有个孩子，老得像我祖父。我儿子从前常隔着墙和他说话。', '塀の向こうの市に、祖父のように老いた子がいる。息子は昔よく塀ごしに話していた。', 'Beyond the wall, in the market, there is a child as old as my grandfather. My son used to talk to him through it.')],
    mid: [L('……谢谢。他倒下的时候，面具掉了吗？我想知道他长得像不像他母亲。', '……ありがとう。倒れたとき、面は落ちたか。あの子が母親に似ていたか、知りたいのだ。', '... Thank you. When he fell, did the mask come off? I should like to know whether he looked like his mother.')],
    done: [L('初代没有脸。我们三十九代人，学的是一张面具。我现在去照照镜子。', '初代に顔はなかった。われら三十九代が習ったのは一枚の面だ。これから鏡を見てくる。', 'The First had no face. Thirty-nine of us learned a mask. I am going to look into a mirror now.')],
  },
  watchman: {
    first: [L('小声点。走路别跑，别在他们旁边挥刀。他们睡着的时候不咬人。', '静かに。走るな、そばで刃を振るな。眠っているあいだは噛まない。', 'Quietly. Do not run, do not swing a blade beside them. Asleep they do not bite.'),
      L('我守了十年，该换班了。去叫第二班，舱门冻死了。这是第几个十年，我没数。', '十年守って、交代のはずだった。次の番を起こしに行ったら、蓋が凍りついていた。いまが何度目の十年かは数えていない。', 'I kept watch ten years and was due relief. I went to wake the second watch and the lid had frozen. I have not counted which ten years this is.')],
    again: [L('东头的屋子顶上垂下来很多根。有时候上面有人说话，在跟草说。', '東の端の部屋には、天井から根がたくさん垂れている。ときどき上で誰かが話している。草に向かって。', 'In the room at the east end roots hang from the ceiling. Sometimes somebody talks up there, to the plants.')],
    mid: [L('巨人不动了？他是做梦做得最深的一个。西边再往下是湖，湖底下的东西是所有人的梦。', '巨人が動かなくなった？ あれはいちばん深く夢を見ていた。西のさらに下は湖だ。湖の底のものは、皆の夢だ。', 'The giant is still? He dreamed deepest of all. Further down to the west is the lake. What lies under it is everybody\'s dream.')],
    done: [L('钟在你手上？……敲一下吧。我等了这么久，就想听它响一次。', '鐘はお前の手にあるのか。……一度鳴らしてくれ。ずっと待っていた。一度でいいから聞きたい。', 'You have the bell? ... Ring it once. I have waited so long only to hear it.')],
  },
  monk: {
    first: [L('我是从上面下来的。跪了三十年，有一天膝盖疼，就站起来了。就这么简单。', '私は上から下りてきた者だ。三十年跪き、ある日膝が痛んで立ち上がった。それだけのことだ。', 'I came down from up there. I knelt thirty years, and one day my knees hurt, so I stood up. It was as simple as that.'),
      L('跪着的人，你惊动一个，旁边的全都会起来。', '跪いている者は、一人を驚かせれば、周りが皆立ち上がる。', 'The kneeling ones: startle one, and all around it rise.')],
    again: [L('回廊尽头有座桥，通到那座塔。桥断了。有个收桥钱的还守在断口上，不知道在收谁的钱。', '回廊の先に橋があり、あの塔へ続いている。橋は断たれた。断ち口にはまだ橋銭取りがいる。誰から取るつもりなのか。', 'At the end of the cloister a bridge runs to that tower. It is broken. A toll man still stands at the break, collecting from nobody knows whom.')],
    mid: [L('那些手，每一只都是一个想第一个摸到神的人。', 'あの手は、一本一本が、誰より先に神に触れようとした者だ。', 'Those hands: each one is somebody who wanted to be the first to touch a god.')],
    done: [L('神来过，坐了一下，走了。我们守着那个位子，守了好几百年。……山下有饭吗？', '神は来て、少し座り、去った。われらはその座を何百年も守った。……山の下に飯はあるか。', 'A god did come, sat a while, and left. We guarded that seat for centuries. ... Is there food down below?')],
  },
  seeker: {
    first: [L('请问，你见过一具壳吗？左手少一根手指。那是我的。', 'すみません、殻を見ませんでしたか。左手の指が一本ない。あれは私のです。', 'Excuse me, have you seen a casing? One finger missing on the left hand. It is mine.'),
      L('我是抄出来的那个。塔里说我才是本人。可是记得回家的路的，是它。', '私は写されたほうです。塔では私が本人だと言う。でも家への道を覚えているのは、あれのほうだ。', 'I am the one that was copied out. The tower says I am the person. But the one that remembers the way home is that one.')],
    again: [L('塔有六层，楼梯在外面，一层西一层东。发光打人的那些，躲在墙后面等它们打完。', '塔は六階。階段は外で、西、東と交互にある。光を撃ってくるやつは、壁の陰で撃ち終わるのを待つといい。', 'The tower has six floors. The stairs are outside, west and east by turns. The ones that throw light: wait behind a wall until they have thrown.')],
    mid: [L('追踪者是专门抓跑掉的壳的。它不在了，也许我的那具走得远一点了。', '追跡者は逃げた殻を捕まえる係でした。あれがいなくなったなら、私の殻は少し遠くまで行けたかもしれない。', 'The Tracker was there to catch casings that ran. With it gone, perhaps mine has got a little further.')],
    done: [L('我找到它了。它坐在我家门口。我们两个都不敢敲门，就一起坐着。这样也行。', '見つけました。うちの戸口に座っていた。二人とも戸を叩けず、並んで座っています。これでもいい。', 'I found it. It was sitting at my own door. Neither of us dares knock, so we sit there together. That will do.')],
  },
  gateOpen: { first: [L('墓园南边的地面亮了。那道一直关着的门开了。', '墓地の南の地面が明るくなった。ずっと閉じていた門が開いた。', 'The ground at the south of the graveyard has lit up. The gate that was always shut stands open.')] },
  kingLast: {
    first: [L('……原来是你。我的草稿。', '……お前だったか。私の下書き。', '... So it is you. My draft.'),
      L('我做成了。从那以后没有一天是新的。把我放下吧，我放不下自己。', '私は成し遂げた。それから新しい日は一日もなかった。私を下ろしてくれ。自分では下ろせない。', 'I succeeded. Not one day since has been new. Put me down. I cannot put myself down.'),
      L('死在我手里攥着。怎么处置，由你。', '死は私の手の中にある。どうするかは、お前が決めろ。', 'Death is in my hand. What becomes of it is for you to say.')],
  },
};
const MID: Record<string, [string, string]> = { child: ['scale', 'infant'], tender: ['rider', 'rootmother'], heir38: ['heir39', 'first'], watchman: ['dreamgiant', 'under'], monk: ['hands', 'seat'], seeker: ['tracker', 'echo'] };

/** What somebody says now, given how far things have gone. */
export function lines(lang: Lang, key: string, s: State): string[] {
  const t = TALK[key], met = s.talk[key] ?? 0;
  let part = met === 0 ? 'first' : 'again';
  if (key === 'keeper') part = s.burnt.length === 6 ? 'all' : met === 0 ? 'first' : s.burnt.length > 0 && met % 2 === 0 ? 'some' : s.deaths > 0 && met % 2 === 1 ? 'died' : 'again';
  else if (key === 'numbers') { const n = s.have.filter((i) => i.startsWith('tag-')).length; part = n >= 6 ? '6' : n >= 3 ? '3' : n >= 1 ? '1' : '0'; }
  else if (MID[key] && met > 0) part = s.laid.includes(MID[key][1]) ? 'done' : s.laid.includes(MID[key][0]) ? 'mid' : 'again';
  return (t[part] ?? t.first).map((l) => l[lang]);
}

const ENDINGS: Record<string, Line> = {
  give: L(
    '你掰开他的手，把死还给了所有人。\n\n君王第一个老了，在你面前老成了一把灰。集市的灯灭了，园子黄了，冰化了，山上的人下来找饭吃。\n\n守墓人给你刻了最后一块碑。这一次他问了你的名字。你想了很久，想起来了。',
    'あなたは彼の手を開き、死をすべての者に返した。\n\n君主が最初に老い、あなたの前でひと握りの灰になった。市の灯りは消え、園は枯れ、氷は融け、山の者は飯を求めて下りてきた。\n\n墓守はあなたに最後の碑を彫った。今度は名前を尋ねた。あなたは長く考え、思い出した。',
    'You opened his hand and gave death back to everyone.\n\nThe king aged first, down to a handful of ash before you. The market lamps went out, the garden yellowed, the ice melted, and the people of the mountain came down looking for food.\n\nThe keeper cut one last stone for you. This time he asked your name. You thought for a long time, and it came back.'),
  take: L(
    '你从他手里把死接了过来，自己攥住了。\n\n位子还是温的。六家的人抬起头，认出了一张新的、和从前一模一样的脸。\n\n墓园里，守墓人把你的碑一块一块收了起来。他没有说话。从今天起，没有一天是新的。',
    'あなたは彼の手から死を受け取り、自分で握った。\n\n座はまだ温かい。六つの家の者たちは顔を上げ、新しい、以前と寸分違わぬ顔を認めた。\n\n墓地で、墓守はあなたの碑をひとつずつ片づけた。何も言わなかった。今日から、新しい日は一日もない。',
    'You took death out of his hand and closed your own around it.\n\nThe seat was still warm. The six houses raised their heads and knew a new face, the same as the old.\n\nIn the graveyard the keeper took your stones away one by one. He said nothing. From today not one day will be new.'),
  lie: L(
    '你没有碰他的手。你把六块编号牌摆在他面前，一块一块念给他听。\n\n念完，你走回墓园，躺进自己的坟里。守墓人照老样子把你埋好。这一次他埋得很慢。\n\n你没有再醒。后来的事是别人的了：那只手是自己松开的。',
    'あなたは彼の手に触れなかった。六枚の番号札を彼の前に並べ、一枚ずつ読んで聞かせた。\n\n読み終えると墓地へ戻り、自分の墓に横たわった。墓守はいつものようにあなたを埋めた。今度はとてもゆっくりと。\n\nあなたは二度と目覚めなかった。その先は他の者たちの話だ。あの手は、ひとりでに開いた。',
    'You did not touch his hand. You laid the six number tags before him and read them out to him, one by one.\n\nThen you walked back to the graveyard and lay down in your own grave. The keeper buried you as he always had. This time he took a long while over it.\n\nYou did not wake again. What came after belongs to others: the hand opened by itself.'),
};
export const ending = (lang: Lang, which: string): string => ENDINGS[which][lang];
