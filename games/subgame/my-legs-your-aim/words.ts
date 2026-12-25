// Every text of the game: English, Japanese, Chinese, each written for itself. {n} and {m} are filled in.
import type { Kind, Mend } from './rules';

export type Line = [en: string, ja: string, zh: string];

export const WORDS = {
  title: ['My Legs,\nYour Aim', '足はわたし、\n腕はきみ', '我走路，\n你瞄准'],
  sub: ['You walk. I point your gun. You point mine.', '歩くのは自分。ねらうのは、となりの帽子の銃。', '腿是自己的，枪在对方手里。'],
  peg: ['Play with Peg', 'ペグと遊ぶ', '和木桩一起玩'], two: ['Two of us', 'ふたりで遊ぶ', '两个人玩'], map: ['The house', '建物', '老楼'], shop: ['The hatter', '帽子屋', '帽子铺'], ready: ['Ready', 'いいよ', '好了'], again: ['Again', 'もう一回', '再来'], next: ['Next room', 'つぎの部屋', '下一间'], play: ['Go in', 'はいる', '进去'], goOn: ['Go on', 'つづける', '接着打'],
  room: ['Room {n}', '{n}番の部屋', '第 {n} 间'], wave: ['{n} of {m}', '{n}／{m}', '第 {n} 波，共 {m} 波'], rest: ['Breathe. Hearts are full again.', 'ひと息。ハートは満タン。', '喘口气，心补满了。'],
  pause: ['Everybody holds still', 'ちょっと休み', '都歇一下'], back: ['Back to it', 'もどる', '接着来'], over: ['This room from the start', 'この部屋を最初から', '这间从头来'], leave: ['Leave the room', '部屋を出る', '出去'], keep: ['The wave is kept.', 'いまの波から続けられます。', '打到第几波，替你记着。'],
  won: ['Both still standing.\nMostly.', 'ふたりとも立ってる。\nだいたい。', '都还站着，\n差不多吧'], lost: ['Everybody sat down.', 'みんな、すわっちゃった。', '大家都坐下了'], clean: ['Never sat down', '一度もすわらず', '都站着'], cleanHow: ['Nobody sits down once', 'だれも一度もすわらない', '整间谁都不坐下'], more: ['Next time: {n} more hearts, fewer guests.', 'つぎはハート+{n}、相手も少なめ。', '下回每人多 {n} 颗心，来的也少些。'], tryAgain: ['Same room, same hats.', '同じ部屋、同じ帽子で。', '还是这间，帽子还是这两顶。'], replay: ['That again, please', 'いまの、もう一度', '刚才那下，再看一遍'], hits: ['Together: {n}', '同時に：{n}回', '同时打中 {n} 回'],
  need: ['After room {n}', '{n}番のあと', '过了第 {n} 间'], buy: ['Fit it', 'つける', '装上'], wear: ['Wear', 'かぶる', '戴上'], worn: ['On the head', 'かぶっている', '戴着'], hats: ['Only for looks', '見た目だけ', '只是好看'], plain: ['The old cap', 'いつもの帽子', '原来那顶'], forWho: ['For whom?', 'だれに？', '给谁戴？'], who0: ['Tangy', 'ミカン', '橘子'], who1: ['Bean', 'マメ', '青豆'], who2: ['Peg', 'ペグ', '木桩'],
  with: ['Rooms together {n}, helped up {m}', 'いっしょに{n}部屋、助け起こし{m}回', '一起过了 {n} 间，互相扶了 {m} 次'], own: ['Own guns', '自分の銃', '枪归自己'], cross: ['Crossed guns', 'たがいちがい', '枪归对方'], ownSaid: ['Just for fun: you aim the gun on your own hat. No badges.', 'おあそび。自分の帽子の銃を自分でねらいます。章はなし。', '随便玩：自己头上的枪自己瞄，不给章。'],
  you: ['You', 'あなた', '你'], yours: ['You turn this gun', 'この銃を、あなたが動かす', '这把枪归你转'],
  how1: ['WASD walk\nMouse aims, press to shoot', 'WASDで歩く\nマウスでねらい、押して撃つ', 'WASD 走\n鼠标瞄，按住打'], how1b: ['or F, G turn, Space shoots', 'F・Gで回し、スペースで撃つ', '也可以 F、G 转，空格打'], howTouch: ['Drag anywhere to walk\nTap a guest: {n} gun goes after it', 'どこでもドラッグで歩く\n相手をタップすると、銃が追う', '拖哪里都能走\n点谁，枪就追着谁打'], howPad: ['Left stick walks\nRight stick aims, RB shoots', '左スティックで歩く\n右でねらい、RBで撃つ', '左摇杆走\n右摇杆瞄，RB 打'], how2: ['Arrows walk\n, and . turn, Enter shoots', '矢印で歩く\n「,」「.」で回し、Enterで撃つ', '方向键走\n逗号句号转，回车打'],
  twoTouch: ['For two people: a keyboard or two gamepads', 'ふたりで遊ぶには、キーボードかゲームパッド二つ', '两个人玩，要一个键盘或者两个手柄'],
  end1: ['The wardrobe on the top floor opens.\nEverything inside is washed and folded.', '最上階のたんすが開く。\n中は、洗ってたたんだ服ばかり。', '顶楼的衣柜打开了。\n里面是洗好叠好的衣服。'], end2: ['And two new hats, with the guns facing their owners.', 'それから新しい帽子がふたつ。銃は、かぶる人が自分で動かせる。', '还有两顶新帽子，枪归自己管。'], end3: ['Each went their own way, three steps. Then they changed back.', 'ふたりは別々に三歩あるいて、もとの帽子にもどした。', '两个人戴上，各走各的。走了三步，又换了回来。'], end4: ['The new hats hang in the house: a switch on the map.', '新しい帽子は、地図のスイッチで使えます。', '新帽子挂在老楼里，地图上可以换。'],
} satisfies Record<string, Line>;
export type Word = keyof typeof WORDS;
export function say(l: Line | readonly string[], lang: 'en' | 'ja' | 'zh', n: string | number = '', m: string | number = ''): string { return l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2].replace('{n}', String(n)).replace('{m}', String(m)); }

export const GUEST: Record<Kind, [name: Line, what: Line]> = {
  w: [['Slipper', 'スリッパ', '拖鞋'], ['Slow. Comes for whoever is nearer.', 'のろい。近い方を追いかける。', '走得慢，谁近追谁。']],
  f: [['Marble', 'ビー玉', '弹珠'], ['Quick, one hit is enough.', '速い。一発で止まる。', '跑得快，一下就倒。']],
  s: [['Lid', 'なべのふた', '锅盖'], ['It stares at one of you, the one on its badge. Only the patch behind is soft.', 'しるしの人だけを見ている。効くのは、うしろのつぎはぎだけ。', '只盯着一个人，盖上画的就是谁。只有背后的补丁打得动。']],
  p: [['Pair of socks', 'くつ下', '一双袜子'], ['Orange for the orange hat’s gun, green for the green one. Hit both at once.', 'オレンジはオレンジ帽の銃、緑は緑帽の銃で。ふたつ同時に。', '橘的归橘帽子的枪，绿的归绿帽子的枪，要一起打中。']],
  v: [['Vase', '花びん', '花瓶'], ['Keeps away and throws paper.', '遠くから、紙くずを投げる。', '站得远远的，扔纸团。']],
  k: [['Big wardrobe', '大きなたんす', '大衣柜'], ['Thirty hits. It is not in a hurry.', '三十発。急いではいない。', '要打三十下。它不着急。']],
};
export const MEND: Record<Mend | 'box', [name: Line, what: Line]> = {
  nails: [['Hobnails', 'くつの鋲', '鞋钉'], ['Everybody walks faster, and winds faster.', 'ふたりとも足が速く、ばねも早く巻ける。', '两个人都走得快，弦也上得快。']], spring: [['Quick spring', '早いばね', '快簧'], ['Less time between two shots.', '続けて撃つ間が、みじかくなる。', '两发之间隔得短。']], thick: [['Thick felt', '厚いフェルト', '厚帽子'], ['One heart more for each.', 'ハートがひとつずつ増える。', '每人多一颗心。']], cork: [['Fat cork', '太いコルク', '粗木塞'], ['One hit counts one and a half.', '一発が、一発半になる。', '一发顶一发半。']], box: [['Big spring box', '大きなばね箱', '大弦盒'], ['Holds seven shots. A present, after room 12.', '七発ためられる。12番のあとの贈りもの。', '能存七发。过第 12 间送的。']],
};
export const HAT: Record<string, Line> = { top: ['Top hat', 'シルクハット', '礼帽'], steam: ['Steamer lid', 'せいろのふた', '蒸笼盖'], nest: ['Bird’s nest', '鳥の巣', '鸟窝'], lamp: ['Lampshade', 'ランプのかさ', '灯罩'], wool: ['Granny’s bobble hat', 'おばあちゃんの毛糸帽', '奶奶的毛线帽'] };

/** The first words in a room: 0 Tangy, 1 the other one. With Peg, and between the two people. */
export const WITH_PEG: [who: 0 | 1, text: Line][] = [
  [1, ['Leg, leg, leg, leg.', '足、足、足、足。', '腿，腿，腿，腿。']], [0, ['Wait, that’s my gun? Who’s got my gun?', 'え、それわたしの銃？だれが持ってるの？', '咦，那是我的枪？谁拿着我的枪？']], [1, ['Wet shirts. Do not hug.', 'ぬれたシャツ。だっこ禁止。', '衬衫是湿的，不要抱。']], [1, ['It looks at me. You go behind. I am good at being looked at.', 'こっちを見てる。うしろへどうぞ。見られるのは得意。', '它盯着我，你绕后面。我很会被盯着。']], [0, ['Who left the stove on? And who gave it feet?', 'だれ、火をつけっぱなし。だれ、足をつけたの。', '谁没关火？谁给它们装的脚？']],
  [1, ['One sock each. I count. I count to one.', 'ひとり片方ずつ。数えるよ。一まで。', '一人一只。我来数，我只会数到一。']], [0, ['Nice view. Something round is coming.', 'いいながめ。まるいのが来るけど。', '风景不错。有圆的东西过来了。']], [1, ['It throws paper. I am paper’s uncle.', '紙を投げてくる。わたしは紙のおじさん。', '它扔纸。论辈分，我是纸的叔叔。']], [0, ['Hot in here. Keep walking, it’s cooler.', '暑い。歩いてた方が、すずしいよ。', '好热。走起来还凉快点。']], [1, ['Big cousin.', '大きいいとこ。', '是我大表哥。']],
  [0, ['Forty-two marbles. I used to own forty-two marbles.', 'ビー玉が四十二個。昔、四十二個もってた。', '四十二颗弹珠。我小时候正好丢了四十二颗。']], [1, ['Tick. Leg. Tock. Leg.', 'チク。足。タク。足。', '嘀，腿。嗒，腿。']], [0, ['If they line up, I’m walking home.', '一列にならんだら、わたし帰るから。', '它们要是排成一排，我就回家。']], [1, ['I was a tree in a play once. I was good.', '劇で木の役をした。うまかった。', '我演过一棵树，演得很好。']], [0, ['Don’t touch the glass. Don’t let it touch you.', 'ガラスにさわらない。さわらせない。', '别碰玻璃，也别叫玻璃碰你。']],
  [1, ['Dark. Good. Nobody sees me miss.', '暗い。よかった。外しても見えない。', '真黑。好，打歪了没人看见。']], [0, ['Who needs fourteen lids?', 'ふたが十四枚もいる家って、なに？', '谁家用得着十四个锅盖？']], [1, ['Round and round. I have no neck, so I am fine.', 'ぐるぐる。首がないから平気。', '转啊转。我没有脖子，不晕。']], [0, ['One floor left. My feet are writing a letter.', 'あと一階。足が、文句の手紙を書いてる。', '还剩一层。我的脚在写投诉信。']], [1, ['Two cousins. Good hat, by the way.', 'いとこがふたり。ところで、いい帽子。', '两个表哥。对了，帽子不错。']],
];
export const PAIR: [who: 0 | 1, text: Line][] = [
  [1, ['Your right hand moves THEIR gun. It’s not me saying this, it’s the hats.', '右手で動くのは、相手の銃。わたしじゃなくて、帽子がそう言ってる。', '你右手转的是我的枪。不是我说的，帽子上写着。']], [0, ['I was aiming fine. You were walking wrong.', 'ねらいは合ってた。歩き方が悪い。', '我瞄得没错，是你走错了。']], [1, ['Keep walking. I’m nearly out of clicks.', '歩いて。もう弾がない。', '接着走，快没弦了。']], [0, ['Bring it round! Round! The other round!', 'まわして！そっちじゃない！', '引过来！不是那边！']], [1, ['You stir, I’ll serve.', 'まぜるのはきみ。よそうのはわたし。', '你来搅，我来盛。']],
  [1, ['On three. One. Why did you shoot on one?', '三で撃つ。いち。なんで一で撃つの。', '数到三一起打。一。你怎么一就打了？']], [0, ['Don’t look down. Don’t look at me either.', '下は見ない。こっちも見ない。', '别往下看，也别看我。']], [1, ['It threw paper at me. It was blank. That hurts.', '紙を投げられた。白紙だった。傷つく。', '它拿纸扔我。纸上一个字都没有，伤人。']], [0, ['Pipe on the left, you on the right, me in the middle.', '左に管、右にきみ、まん中にわたし。', '左边是管子，右边是你，中间是我。']], [1, ['We could ask it nicely to go back.', 'もどってくださいって、頼んでみる？', '要不，客气点请它回去？']],
  [0, ['Marbles! Lift your feet!', 'ビー玉だ！足あげて！', '弹珠！抬脚！']], [1, ['It’s ten past socks.', 'くつ下すぎ、十分。', '现在是袜子过十分。']], [0, ['You take the ones that stare at me.', 'わたしを見てるやつ、よろしく。', '盯着我的那些，归你了。']], [1, ['We hit it together. Don’t say anything. Enjoy it.', 'いま、同時だった。しずかに。味わおう。', '刚才是同时。别说话，享受一下。']], [0, ['If you break something, it was already broken.', '割れたら、もとから割れてたってことで。', '要是打碎了，就说本来就是碎的。']],
  [1, ['You sat down four times. I counted while standing.', '四回すわったね。立ったまま数えてた。', '你坐下四次。我站着数的。']], [0, ['Left. No, my left. No, your my left.', '左。わたしの左。いや、きみから見たわたしの左。', '左边。我的左边。不对，你看我的左边。']], [1, ['Apart for the lids. Together for the socks. Simple, unless both.', 'ふたは別々に。くつ下はいっしょに。両方来たら、知らない。', '锅盖要分开，袜子要一起。一起来的话，再说。']], [0, ['I know what you’re going to do before you do it. It’s wrong.', 'つぎの動きは、もうわかる。それ、まちがい。', '你要干什么我都猜得到。猜到了，也是错的。']], [1, ['Last room. Lead on, legs.', '最後の部屋。足、たのんだ。', '最后一间了。腿，走吧。']],
];
/** Said in the middle of it, short. */
export const BARK: Record<string, Line[]> = {
  both: [['Together!', '同時！', '同时！'], ['Both of us!', 'ふたりで！', '一起的！'], ['One!', 'せーの！', '齐了！']], me: [['It stares at me!', 'こっちを見てる！', '它盯着我！']], you: [['It stares at you. Turn it round!', 'きみを見てる。まわして！', '它盯着你，引它转过来！']], dry: [['Walk! No clicks left!', '歩いて！弾がない！', '走起来！没弦了！']], down: [['Come and stand by me!', 'となりに来て！', '来我旁边站一会儿！']], up: [['Up you get.', 'はい、立って。', '起来。'], ['Three seconds. Thank you.', '三秒。どうも。', '三秒。多谢。']],
};
export const TIPS = {
  walk: ['Walk about: your own hat winds as you go.', '歩くと、自分の帽子のばねが巻ける。', '走起来，自己帽子上的枪才上弦。'], aim: ['Your aim moves the gun on the green hat. {n}', 'あなたが動かすのは、緑の帽子の銃。', '你瞄的，是绿帽子上那把枪。'], shoot: ['Now shoot a slipper with it.', 'その銃で、スリッパを撃とう。', '用那把枪打一只拖鞋。'], help: ['Stand beside for three seconds.', 'となりに三秒立つと、起きる。', '到旁边站三秒，就扶起来了。'], lost: ['You can still aim while you sit.', 'すわっていても、ねらえる。', '坐下了也还能瞄。'],
} satisfies Record<string, Line>;
