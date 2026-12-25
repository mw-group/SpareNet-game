// The ten hills, leg by leg, as written in prompts-100/courses-0709.md. Positions are metres from the start: x to
// the east, y to the north. The ground is built around these numbers by world.ts; the map is painted from the
// same ground, so the two always agree (only the marsh is wrong on purpose, and says so).
import type { Line } from './ui';

/** What the short way crosses, in order: G grass, S open wood, D thicket. The number is metres. */
export interface Leg {
  kind: string; x: number; y: number; name: Line;
  ground: [string, number][]; climb: number; drift: number;
  /** The long thing to follow: its kind, metres along it, metres of the last bit (0 metres = the short way is the safe way). */
  rail: string; road: number; last: number;
  /** Share of the short way that has something to follow, per cent. */
  hold: number;
  /** What stands where the long way is left, and what looks like the flag's place but is not. */
  from: string; like: string;
  /** The small thing hidden near the flag. */
  find: Line;
}
export interface Course {
  id: string; name: Line; about: Line; legs: Leg[];
  /** Net time of a barefoot run divided by the standard time. */
  ease: number;
  /** How far a flag can be seen, metres; how far anything can. */
  flag: number; far: number;
  hour: 'dawn' | 'morning' | 'noon' | 'gold' | 'fog' | 'grey' | 'rain' | 'dusk' | 'night';
  /** Share of open wood outside the legs, of thickets, and how bumpy the ground is in metres. */
  wood: number; thick: number; rough: number;
  /** Things strewn over the hill. */
  strew: string[]; gap: number;
}

/** `kind x y | en | ja | zh | ground | climb drift | rail road last | hold | from | like | find en | ja | zh` */
function leg(s: string): Leg {
  const p = s.split('|').map(q => q.trim()), a = p[0].split(' '), c = p[5].split(' '), r = p[6].split(' ');
  return {
    kind: a[0], x: +a[1], y: +a[2], name: [p[1], p[2], p[3]],
    ground: p[4].split(' ').map(q => [q[0], +q.slice(1)] as [string, number]), climb: +c[0], drift: +c[1],
    rail: r[0], road: +(r[1] ?? 0), last: +(r[2] ?? 0), hold: +p[7], from: p[8] === '-' ? '' : p[8], like: p[9] === '-' ? '' : p[9],
    find: [p[10], p[11], p[12]],
  };
}
const legs = (s: string) => s.trim().split('\n').map(leg);

export const COURSES: Course[] = [
  {
    id: 'goose', name: ['Goose Pond', 'がちょう池', '鹅塘'], about: ['A small pond and the grass around it. Almost flat.', '小さな池と、まわりの草地。ほとんど平ら。', '一口小水塘，一圈草地，几乎是平的。'],
    ease: 0.47, flag: 22, far: 260, hour: 'morning', wood: 0.16, thick: 0.02, rough: 2, strew: ['lonetree', 'boulder', 'stump'], gap: 62,
    legs: legs(`
corner 75 -130 | Fence corner | 垣根の角 | 篱笆角 | G155 | 0 0 | fence 205 0 | 100 | willow | fencecorner | a mitten on the fence post | 垣根のくいに、かた方の手ぶくろ | 篱笆桩上套着一只手套
well -104 -114 | The well | 井戸 | 水井 | S110 G80 | 2 0 | path 270 30 | 75 | sign | stump | a frog living in the bucket | おけの中に住むカエル | 住在水桶里的青蛙
gap -104 46 | Gap in the wall | 石がきの切れ目 | 石墙缺口 | G160 | 0 0 | wall 0 0 | 80 | - | gap | a goose egg, still warm | まだあたたかい、がちょうの卵 | 一只还热着的鹅蛋
bell 95 63 | The cow bell | 牛の鈴 | 牛铃 | G160 S50 | 4 3 | road 295 20 | 70 | sign | - | a bench with two names on it | 名前がふたつ彫られたベンチ | 刻着两个名字的长椅`),
  },
  {
    id: 'orchard', name: ['Old Orchard', '古いりんご園', '旧果园'], about: ['Rows of trees. The rows are a ruler.', '木が列になっている。列は、ものさし。', '一排一排的果树，树行就是尺子。'],
    ease: 0.52, flag: 22, far: 260, hour: 'dawn', wood: 0.3, thick: 0.03, rough: 2.5, strew: ['appletree', 'crate', 'stump', 'lonetree'], gap: 56,
    legs: legs(`
gate 180 0 | East gate | 東の門 | 果园东门 | G125 S65 | 2 0 | fence 285 0 | 80 | sign | gate | a key under a flat stone | 平たい石の下の鍵 | 压在石头底下的钥匙
peartree 105 -207 | The old pear tree | 古い梨の木 | 老梨树 | G225 | 3 0 | row 270 15 | 75 | - | appletree | a heart cut in the bark, dated 1961 | 幹に彫ったハートと「1961」 | 树皮上刻着一颗心和“1961”
hives -88 -258 | The beehives | はちの巣箱 | 蜂箱 | G120 S90 | 0 4 | bank 305 25 | 65 | sign | crate | a saucer of sugar water | 砂糖水の小皿 | 一小碟糖水
cistern -109 -19 | The cistern | ため池 | 蓄水池 | G215 S35 | 8 6 | ditch 380 0 | 80 | - | - | a paper boat, three days old | 三日前の紙の舟 | 一只三天前的纸船
shed 47 -109 | The apple shed | りんご小屋 | 苹果棚 | G185 | 3 0 | road 195 35 | 50 | sign | hut | one red apple left for you | きみに残した赤いりんご | 留给你的一个红苹果`),
  },
  {
    id: 'birch', name: ['Birch Slope', 'しらかば坂', '白桦坡'], about: ['White trunks all look the same distance away. Read the brown lines.', '白い幹は、どれも同じ遠さに見える。茶色の線を読もう。', '白树干分不出远近。看棕色的线。'],
    ease: 0.55, flag: 22, far: 240, hour: 'noon', wood: 0.55, thick: 0.04, rough: 5, strew: ['boulder', 'stump', 'lonetree', 'fallen'], gap: 58,
    legs: legs(`
boulder 191 110 | Boulder at the foot | ふもとの大岩 | 坡脚的巨石 | S120 G110 | 0 8 | path 335 20 | 70 | sign | lowstone | a snail race, still going on | まだ続いている、かたつむりの競走 | 一场还没比完的蜗牛赛跑
bank 191 -150 | The high bank | 山腹の土手 | 山腰土坎 | S180 G90 | 5 11 | bank 390 30 | 60 | - | bank | a fox’s front door | きつねの家の玄関 | 狐狸家的大门
three -49 -150 | Three trees in line | ならんだ三本の木 | 三棵孤树 | S95 G155 | 18 6 | path 365 30 | 60 | - | two | a swing somebody tied for a child | だれかが子どもに結んだブランコ | 有人给孩子拴的秋千
gully -118 38 | Mouth of the gully | くぼみの口 | 凹沟口 | S160 G50 | 2 6 | stream 300 25 | 60 | - | gully | nine smooth stones in a row | ならべてある九つの丸い石 | 排成一行的九颗圆石子
ruin 133 -29 | The ruined hut | こわれた小屋 | 小屋废墟 | S155 G115 | 14 5 | road 395 40 | 50 | sign | - | a stove with a bird’s nest in it | 鳥が巣をつくったストーブ | 炉子里有个鸟窝`),
  },
  {
    id: 'quarry', name: ['The Quarry', '石切り場', '采石场'], about: ['Black lines are cliffs. Go round, or find the gap.', '黒い線はがけ。まわるか、切れ目をさがすか。', '黑线是崖。绕过去，或者找缺口。'],
    ease: 0.59, flag: 22, far: 260, hour: 'gold', wood: 0.3, thick: 0.05, rough: 5, strew: ['cairn', 'boulder', 'pit', 'crate'], gap: 56,
    legs: legs(`
railhead 208 -120 | End of the old rails | 古い線路のはし | 旧轨道头 | G215 S35 | 2 0 | rail 345 0 | 75 | - | - | a wagon full of rain and tadpoles | 雨水とおたまじゃくしのトロッコ | 装满雨水和蝌蚪的矿车
pole 208 140 | Flagpole on the upper edge | 上のがけの旗ざお | 上层崖边的旗杆 | G145 D30 S90 | 22 5 | path 440 20 | 60 | sign | pole | a lunch box from another century | 前の世紀の弁当箱 | 上个世纪的饭盒
pit -88 88 | The deep pit | 深い穴 | 北坑 | G315 | 3 0 | road 370 30 | 60 | sign | pit | a fern that has never seen the sun | 日をあびたことのないシダ | 从没晒过太阳的蕨
tower -88 -132 | The water tower | 給水塔 | 水塔 | S165 G65 | 0 6 | road 370 15 | 50 | - | - | a chalk tally: 412 days | チョークのしるし、412日ぶん | 粉笔划的记号，412 天
cairn 127 48 | The biggest stone heap | いちばん大きな石の山 | 最大的碎石堆 | G195 D40 S55 | 6 6 | path 490 25 | 45 | - | cairn | a hammer with a mended handle | 柄をなおした金づち | 修过柄的锤子
hut 162 245 | The work hut | 作業小屋 | 工棚 | G205 | 4 0 | road 230 30 | 40 | sign | - | a calendar stopped at a Friday | 金曜日で止まったカレンダー | 停在星期五的日历`),
  },
  {
    id: 'streams', name: ['Two Streams', 'ふたつの小川', '双溪'], about: ['Find the big thing first, then walk from it to the small one.', '先に大きなもの。そこから小さなものへ。', '先找大的，再从它走去小的。'],
    ease: 0.62, flag: 22, far: 240, hour: 'morning', wood: 0.48, thick: 0.07, rough: 6, strew: ['boulder', 'lonetree', 'cairn', 'fallen', 'stump'], gap: 58,
    legs: legs(`
bridge -89 -244 | The wooden bridge | 木の橋 | 木桥 | G155 S115 | 0 14 | stream 435 0 | 80 | - | log | a bottle with a letter, unopened | 手紙の入ったびん、まだ開いていない | 装着信的瓶子，没拆过
lonetree 226 -189 | The lone oak | 一本だけの樫 | 孤树 | S115 D95 S115 | 4 0 | path 575 40 | 45 | sign | lonetree | an owl asleep, one eye open | 片目をあけてねむるフクロウ | 睁一只眼睡觉的猫头鹰
cairn 130 74 | The stone heap | 石の山 | 石堆 | S140 G155 | 16 5 | path 440 30 | 45 | - | cairn | a stone painted like a ladybird | てんとう虫に塗られた石 | 画成瓢虫的石头
gully -129 -76 | The gully | くぼみ | 凹沟 | S210 G100 | 4 11 | path 430 35 | 40 | - | gully | a rope ladder going nowhere | どこへも行かない縄ばしご | 哪儿也不通的绳梯
bend 96 -206 | The sandy bend | 砂のある曲がり | 有沙滩的溪弯 | S130 G135 | 0 3 | stream 0 0 | 50 | - | - | otter footprints, two sizes | カワウソの足あと、大と小 | 水獭的脚印，一大一小
cabin 216 2 | The cabin | 小屋 | 小屋 | G145 D20 S85 | 5 0 | path 375 25 | 40 | sign | - | firewood stacked as a smile | 笑った顔に積まれたまき | 码成笑脸的柴火`),
  },
  {
    id: 'mist', name: ['Fog Valley', '霧の谷', '雾谷'], about: ['You can see fifteen metres. Compass, and count your steps.', '見えるのは十五メートル。コンパスと、歩数で。', '只看得见十五米。靠指北针和数步子。'],
    ease: 0.64, flag: 15, far: 30, hour: 'fog', wood: 0.42, thick: 0.04, rough: 5, strew: ['boulder', 'stump', 'lonetree', 'fallen', 'cairn'], gap: 50,
    legs: legs(`
gap -140 242 | Wall at the valley mouth | 谷口の石がき | 谷口石墙 | G290 | 2 0 | road 380 0 | 75 | - | - | a lantern somebody keeps filled | だれかが油をたすランタン | 一直有人添油的灯笼
fallen -290 -17 | The fallen tree | たおれた大木 | 倒下的大树 | G180 S135 | 4 0 | wall 425 30 | 50 | sign | fallen | a village of mushrooms | きのこの村 | 一个蘑菇村
fold 29 -134 | The old sheepfold | 古い羊の囲い | 旧羊圈 | S205 G155 | 10 11 | path 520 35 | 40 | gate | - | one tuft of wool, very soft | とてもやわらかい、ひとふさの羊毛 | 一撮很软的羊毛
spring 29 126 | The spring | 泉 | 泉眼 | S180 G85 | 0 6 | stream 425 0 | 55 | - | puddle | a tin cup on a chain | くさりのついたブリキのコップ | 拴着链子的铁皮杯
marker -271 126 | The boundary stone | 境の石 | 界碑 | S310 | 5 4 | path 465 40 | 30 | sign | marker | two countries that no longer exist | もうない、ふたつの国の名 | 两个已经没有的国名
bridge -175 -137 | Bridge at the valley’s end | 谷の終わりの橋 | 谷尾木桥 | G195 S100 | 2 0 | road 410 20 | 35 | - | - | a fishing rod, line still in the water | 糸をたらしたままの釣りざお | 线还垂在水里的鱼竿`),
  },
  {
    id: 'stones', name: ['The Stones', '石の原', '石阵'], about: ['Dozens of stones, nearly alike. The distances between them are not.', '似た石が何十もある。でも、石と石の間はちがう。', '几十块差不多的石头，但它们之间的距离不一样。'],
    ease: 0.67, flag: 22, far: 260, hour: 'grey', wood: 0.14, thick: 0.03, rough: 5, strew: ['boulder', 'twins', 'lowstone', 'spike', 'boulder', 'flatstone'], gap: 44,
    legs: legs(`
spike 212 212 | The single spike | 一本だけのとがり石 | 单独的尖石 | G305 | 4 0 | path 345 35 | 50 | sign | leanspike | a coin older than the wall | 石がきより古い一枚の硬貨 | 比石墙还老的一枚硬币
twins -67 237 | The twins with grass | 草のある双子石 | 中间长草的双胞石 | G250 S35 | 3 0 | wall 320 45 | 40 | - | twins | a lizard doing push-ups | 腕立てをするトカゲ | 做俯卧撑的蜥蜴
circle -4 -118 | The stone circle | 石の輪 | 石圈 | G380 | 6 0 | path 455 40 | 35 | spike | halfcircle | a ring of tiny white flowers | 小さな白い花の輪 | 一圈小白花
flatstone 314 -90 | Flat stone in the hollow | くぼ地の平石 | 洼地里的平石 | G190 S145 | 0 9 | bank 465 30 | 40 | - | - | a chess game carved in the top | 上に彫られたチェスの盤 | 石面上刻的一局棋
holestone 341 209 | The stone with a hole | 穴のあいた石 | 带洞的石头 | G310 | 8 4 | path 340 50 | 35 | well | boulder | the sun, exactly in the hole | ちょうど穴の中にある太陽 | 太阳正好在洞里
wallcross 115 79 | Where the walls cross | 石がきの交わる所 | 石墙交叉 | G245 S20 | 2 0 | wall 0 0 | 40 | - | wallend | a glove with four fingers | 指が四本の手ぶくろ | 只有四根手指的手套
hut 136 -160 | The shepherd’s hut | 羊飼いの小屋 | 牧人小屋 | G190 S60 | 0 5 | path 325 30 | 20 | - | - | a whistle that still works | まだ鳴る笛 | 一只还能吹响的哨子`),
  },
  {
    id: 'marsh', name: ['Marsh Edge', '沼のほとり', '沼泽边'], about: ['This map was drawn in spring. Three things have changed.', 'この地図は春に描いた。三か所、変わっている。', '此图画于春天。有三处已经变了。'],
    ease: 0.70, flag: 22, far: 220, hour: 'rain', wood: 0.4, thick: 0.06, rough: 2.5, strew: ['stump', 'boulder', 'lonetree', 'puddle', 'willow'], gap: 54,
    legs: legs(`
boardwalk -315 56 | Head of the boardwalk | 木道のはじまり | 木栈道头 | G255 S80 | 2 0 | road 440 20 | 60 | sign | - | boots, left by someone brave | 勇気ある人が置いていった長ぐつ | 某个勇敢的人留下的雨靴
mound -408 -292 | The mound in the reeds | あしの中の土まんじゅう | 芦苇里的土墩 | G180 D70 S125 | 0 0 | path 555 35 | 35 | - | - | a heron that does not care | 気にしないサギ | 一只满不在乎的鹭
boat -108 -292 | The old boat | 古い舟 | 旧船 | G210 S105 | 0 0 | board 425 25 | 45 | - | - | the boat’s name: Never Again | 舟の名前は「もうこりごり」 | 船名叫“再也不了”
willow -108 48 | The smallest willow | いちばん小さい柳 | 最矮的柳树 | S270 G80 | 3 0 | dam 535 40 | 30 | sign | willow | a kite, still waiting for wind | 風を待っているたこ | 还在等风的风筝
sluice -427 20 | The sluice gate | 水門 | 水闸 | S160 D15 G160 | 4 0 | dam 565 0 | 35 | - | - | the high water of 1953, marked | 1953年の水の高さのしるし | 1953 年的水位线
lookout -234 -210 | The old hunter’s seat | 古い見はり台 | 旧猎人台 | S225 G90 | 6 0 | path 435 45 | 15 | sign | lookout | a book left open at page 88 | 88ページで開いたままの本 | 翻在第 88 页的书
pump 36 -137 | The pump house | ポンプ小屋 | 泵房 | G250 S40 | 2 0 | road 355 30 | 10 | - | - | a cat who runs the place | ここを仕切っているネコ | 管着这里的一只猫`),
  },
  {
    id: 'ridge', name: ['Behind the Mountain', '山のうら', '大山背'], about: ['Two hills and the saddle between them. Over, or round?', 'ふたつの山と、あいだの鞍部。越えるか、まわるか。', '两座山，中间一个鞍部。翻过去，还是绕过去？'],
    ease: 0.73, flag: 22, far: 320, hour: 'gold', wood: 0.5, thick: 0.05, rough: 7, strew: ['boulder', 'fallen', 'cairn', 'lonetree', 'stump', 'pit'], gap: 60,
    legs: legs(`
fork 116 319 | The fork in the road | ふもとの分かれ道 | 山脚的岔路 | G305 S45 | 4 0 | road 440 25 | 55 | sign | - | a stone that says: left, probably | 「たぶん左」と書かれた石 | 写着“大概往左”的石头
cairn 346 -8 | Stones on the saddle | 鞍部の石の山 | 鞍部石堆 | S200 G220 | 38 10 | path 630 20 | 40 | - | cairn | wind you can lean on | よりかかれる風 | 能靠上去的风
boulder 7 -131 | Boulder on the dark side | 日かげの大岩 | 背阴面的巨石 | S250 G125 | 6 22 | path 515 35 | 20 | spring | boulder | the last patch of snow | さいごに残った雪 | 最后一小片雪
gully -26 247 | The west gully | 西のくぼみ | 西沟 | S230 G170 | 0 9 | path 545 30 | 35 | - | bridge | a badger’s bathroom | アナグマのトイレ | 獾的厕所
cabin 309 306 | The hut halfway up | 山腹の小屋 | 半山小屋 | S185 G170 | 44 7 | road 515 40 | 30 | sign | - | soup, if you knock | ノックすれば、スープ | 敲敲门，有汤
summit 174 16 | The summit stone | 頂上の石 | 山顶标石 | G335 | 30 0 | ridge 0 0 | 25 | - | summit | your own house, very small | とても小さな、自分の家 | 你自己的家，小小的
gate -116 -61 | The mountain gate | 山の門 | 山门 | S180 G135 | 0 11 | path 500 20 | 10 | - | - | a walking stick, free to borrow | 借りていい杖 | 随便借的拐杖`),
  },
  {
    id: 'night', name: ['The Night Race', '夜のレース', '夜场'], about: ['Three hills you have run by day. Your lamp reaches twelve metres.', '昼に走った三つの山。ライトがとどくのは十二メートル。', '白天跑过的三座山拼在一起。头灯照十二米。'],
    ease: 0.73, flag: 12, far: 26, hour: 'night', wood: 0.4, thick: 0.03, rough: 5, strew: ['boulder', 'lonetree', 'stump', 'cairn', 'fallen', 'twins'], gap: 50,
    legs: legs(`
well -260 150 | The goose well | がちょうの井戸 | 鹅塘水井 | G285 S25 | 2 0 | road 380 30 | 45 | sign | - | forty geese, all asleep but one | 一羽だけ起きている、四十羽のがちょう | 四十只鹅，睡着三十九只
peartree -230 489 | The seventh row | 七列めの木 | 果园第七行 | G345 | 4 0 | fence 400 35 | 40 | - | appletree | pears that shine in the lamp | ライトに光る梨 | 灯光下发亮的梨
bank 150 489 | The birch bank | しらかばの土手 | 白桦坡土坎 | S245 G150 | 8 16 | path 580 30 | 25 | - | bank | moths, dancing in your light | ライトの中でおどる蛾 | 在你灯里跳舞的蛾子
bridge 150 169 | Bridge over the stream | 小川の橋 | 溪上的桥 | S190 G140 | 0 8 | path 510 0 | 35 | - | - | the moon, in the water | 水の中の月 | 水里的月亮
gully -188 46 | The gully by feel | 足でさがすくぼみ | 凹沟 | S270 G100 | 6 11 | path 525 35 | 15 | - | gully | glow-worms spelling nothing | 何の字でもない、ツチボタル | 一群没拼成字的萤火虫
twins -332 354 | The twins at night | 夜の双子石 | 双胞石 | G350 | 10 5 | wall 390 45 | 20 | - | twins | warmth, still in the stone | 石に残っているぬくもり | 石头里还留着的热
railhead -37 406 | The old rails | 古い線路 | 旧轨道 | G240 S70 | 4 0 | road 405 30 | 15 | - | - | a lamp waving back, far away | 遠くでふりかえすライト | 远处朝你晃的一盏灯
bell -85 130 | The bell at home | 帰りの鈴 | 终点的牛铃 | G240 S55 | 3 0 | road 380 15 | 5 | - | - | everybody. They waited. | みんな。待っていてくれた。 | 所有人。他们都等着。`),
  },
];
