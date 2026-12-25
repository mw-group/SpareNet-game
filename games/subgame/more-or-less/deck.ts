// The words to draw. One line for each: English | Japanese | Chinese, further accepted ways to say it after a slash.
// Japanese is written the way its blanks are counted (kana); the others are what an input method may turn it into.
// Everybody can draw them, nobody is hurt or embarrassed by them. The number of a word is its place in the list: new ones go to the end of their part.

import type { Tongue } from './words';

const EASY = `
cat|ねこ/猫|猫/小猫
dog|いぬ/犬|狗/小狗
fish|さかな/魚|鱼
bird|とり/鳥|鸟/小鸟
rabbit/bunny|うさぎ/兎|兔子/兔
snake|へび/蛇|蛇
snail|かたつむり|蜗牛
butterfly|ちょうちょ/ちょう/蝶|蝴蝶
spider|くも/蜘蛛|蜘蛛
elephant|ぞう/象|大象/象
giraffe|きりん|长颈鹿
turtle/tortoise|かめ/亀|乌龟
frog|かえる/蛙|青蛙
pig|ぶた/豚|猪/小猪
bee|はち/みつばち/蜂|蜜蜂
whale|くじら/鯨|鲸鱼/鲸
octopus|たこ/蛸|章鱼
duck|あひる/かも|鸭子
sun|たいよう/おひさま/太陽|太阳
moon|つき/月|月亮
star|ほし/星|星星/星
cloud|くも/雲|云/云朵
rain|あめ/雨|雨/下雨
rainbow|にじ/虹|彩虹
snowman|ゆきだるま/雪だるま|雪人
tree|き/木|树/大树
flower|はな/花|花/花朵
mushroom|きのこ|蘑菇
cactus|サボテン|仙人掌
mountain|やま/山|山/高山
house/home|いえ/家|房子/家
door|ドア/とびら|门
window|まど/窓|窗户/窗
bed|ベッド|床
chair|いす/椅子|椅子
table|テーブル/つくえ/机|桌子
key|かぎ/鍵|钥匙
umbrella|かさ/傘|雨伞/伞
glasses/spectacles|めがね/眼鏡|眼镜
hat|ぼうし/帽子|帽子
shoe/shoes|くつ/靴|鞋子/鞋
sock/socks|くつした/靴下|袜子
clock|とけい/時計|时钟/钟/钟表
book|ほん/本|书
pencil|えんぴつ/鉛筆|铅笔
scissors|はさみ|剪刀
balloon|ふうせん/風船|气球
ball|ボール|球/皮球
car|くるま/車/じどうしゃ/自動車|汽车/车/小汽车
bus|バス|公交车/巴士/公共汽车
bicycle/bike|じてんしゃ/自転車|自行车/单车
boat/ship|ふね/船|船/小船
airplane/plane/aeroplane|ひこうき/飛行機|飞机
rocket|ロケット|火箭
apple|りんご|苹果
banana|バナナ|香蕉
strawberry|いちご/苺|草莓
watermelon|すいか/西瓜|西瓜
grapes/grape|ぶどう|葡萄
carrot|にんじん/人参|胡萝卜
egg|たまご/卵/玉子|鸡蛋/蛋
bread|パン|面包
cake|ケーキ|蛋糕
ice cream/icecream|アイスクリーム/アイス|冰淇淋/冰激凌
pizza|ピザ|披萨/比萨
hand|て/手|手
eye|め/目|眼睛
nose|はな/鼻|鼻子
tooth/teeth|は/歯|牙齿/牙
heart|ハート|爱心/心
cup/mug|コップ/カップ|杯子
spoon|スプーン/さじ|勺子
candle|ろうそく/キャンドル|蜡烛
bone|ほね/骨|骨头
ghost|おばけ/ゆうれい/幽霊|幽灵/鬼
`;
const MIDDLE = `
penguin|ペンギン|企鹅
hedgehog|ハリネズミ|刺猬
crocodile/alligator|わに/鰐|鳄鱼
crab|かに/蟹|螃蟹
jellyfish|くらげ/海月|水母
owl|ふくろう/梟|猫头鹰
bat|こうもり|蝙蝠
squirrel|りす|松鼠
kangaroo|カンガルー|袋鼠
camel|らくだ|骆驼
dinosaur|きょうりゅう/恐竜|恐龙
dragon|りゅう/ドラゴン/竜/龍|龙
mermaid|にんぎょ/人魚|美人鱼
robot|ロボット|机器人
pirate|かいぞく/海賊|海盗
king|おうさま/王様/王|国王
witch|まじょ/魔女|女巫/巫婆
clown|ピエロ|小丑
astronaut|うちゅうひこうし/宇宙飛行士|宇航员/航天员
cook/chef|コック/りょうりにん/シェフ|厨师
firefighter/fireman|しょうぼうし/消防士|消防员
lighthouse|とうだい/灯台|灯塔
windmill|ふうしゃ/風車|风车
castle|おしろ/しろ/城|城堡
bridge|はし/橋|桥
tent|テント|帐篷
island|しま/島|岛/小岛
volcano|かざん/火山|火山
waterfall|たき/滝|瀑布
desert|さばく/砂漠|沙漠
beach|ビーチ/すなはま/砂浜/はまべ/浜辺|沙滩/海滩
train|でんしゃ/電車/きしゃ/汽車|火车
helicopter|ヘリコプター/ヘリ|直升机
submarine|せんすいかん/潜水艦|潜水艇
tractor|トラクター|拖拉机
fire engine/fire truck|しょうぼうしゃ/消防車|消防车
hot air balloon|ききゅう/気球|热气球
skateboard|スケートボード/スケボー|滑板
sled/sledge/sleigh|そり|雪橇
swing|ブランコ|秋千
slide|すべりだい/滑り台|滑梯
kite|たこ/凧|风筝
drum/drums|たいこ/太鼓/ドラム|鼓
guitar|ギター|吉他
piano|ピアノ|钢琴
trumpet|トランペット/ラッパ|小号/喇叭
camera|カメラ|照相机/相机
telephone/phone|でんわ/電話|电话
television/tv|テレビ|电视/电视机
washing machine|せんたくき/洗濯機|洗衣机
refrigerator/fridge|れいぞうこ/冷蔵庫|冰箱
vacuum cleaner/hoover|そうじき/掃除機|吸尘器
teapot|きゅうす/ティーポット|茶壶
frying pan/pan|フライパン|平底锅/煎锅
toothbrush|はブラシ/歯ブラシ|牙刷
mirror|かがみ/鏡|镜子
ladder|はしご/梯子|梯子
hammer|ハンマー/かなづち/トンカチ|锤子
magnet|じしゃく/磁石|磁铁
bucket|バケツ|水桶/桶
backpack/rucksack|リュックサック/リュック|背包/书包
envelope/letter|ふうとう/封筒/てがみ/手紙|信封/信
crown|おうかん/王冠|皇冠/王冠
ring|ゆびわ/指輪|戒指
necktie/tie|ネクタイ|领带
gloves/glove|てぶくろ/手袋|手套
scarf|マフラー|围巾
trousers/pants|ズボン/パンツ|裤子
sandwich|サンドイッチ|三明治
hamburger/burger|ハンバーガー|汉堡/汉堡包
sushi|すし/おすし/寿司|寿司
dumpling/dumplings|ぎょうざ/餃子|饺子
noodles/ramen|ラーメン/めん/麺|面条/拉面
popcorn|ポップコーン|爆米花
lollipop|ペロペロキャンディ/あめ/飴|棒棒糖
donut/doughnut|ドーナツ|甜甜圈
pineapple|パイナップル|菠萝/凤梨
pumpkin|かぼちゃ/南瓜|南瓜
corn|とうもろこし|玉米
cherry/cherries|さくらんぼ|樱桃
lemon|レモン|柠檬
onion|たまねぎ/玉ねぎ/玉葱|洋葱
aquarium/fish tank|すいそう/水槽|鱼缸/水族箱
scarecrow|かかし|稻草人
bow|リボン|蝴蝶结
flag|はた/旗|旗子/国旗/旗
lamp|でんきスタンド/ランプ|台灯/灯
nest|とりのす/鳥の巣/す/巣|鸟窝/鸟巢
feather|はね/羽/羽根|羽毛
footprint/footprints|あしあと/足跡|脚印
lightning|かみなり/いなずま/雷/稲妻|闪电
planet|わくせい/惑星|行星/星球
treasure/treasure chest|たからばこ/宝箱/たから/宝|宝箱/宝藏
map|ちず/地図|地图
dice/die|さいころ/サイコロ|骰子
puzzle/jigsaw|パズル|拼图
`;
const HARD = `
hide and seek|かくれんぼ|捉迷藏
sleepwalking/sleepwalker|ねぼけ/寝ぼけ|梦游
birthday|たんじょうび/誕生日|生日
wedding|けっこんしき/結婚式|婚礼/结婚
vacation/holiday|なつやすみ/夏休み|假期/暑假
picnic|ピクニック|野餐
camping|キャンプ|露营/野营
fishing|つり/釣り/魚釣り|钓鱼
swimming|すいえい/水泳/およぐ/泳ぐ|游泳
skiing|スキー|滑雪
yoga|ヨガ|瑜伽
tug of war|つなひき/綱引き|拔河
juggling|おてだま/ジャグリング/お手玉|杂耍/抛球
magic trick/magic|てじな/手品/マジック|魔术/变魔术
haircut|さんぱつ/散髪|理发/剪头发
sneeze/sneezing|くしゃみ|打喷嚏/喷嚏
hiccup/hiccups|しゃっくり|打嗝
yawn/yawning|あくび|打哈欠/哈欠
snoring/snore|いびき|打呼噜/呼噜
dream|ゆめ/夢|梦/做梦
nightmare|あくむ/悪夢|噩梦
secret|ひみつ/秘密|秘密
echo|こだま/やまびこ|回声
shadow|かげ/影|影子
wind|かぜ/風|风/刮风
earthquake|じしん/地震|地震
spring|はる/春|春天
winter|ふゆ/冬|冬天
night|よる/夜|夜晚/晚上
breakfast|あさごはん/朝ごはん/朝食|早餐/早饭
traffic jam|じゅうたい/渋滞|堵车
elevator/lift|エレベーター|电梯
escalator|エスカレーター|扶梯/自动扶梯
roller coaster/rollercoaster|ジェットコースター|过山车
ferris wheel|かんらんしゃ/観覧車|摩天轮
merry-go-round/carousel|メリーゴーランド|旋转木马
labyrinth/maze|めいろ/迷路|迷宫
time machine|タイムマシン|时光机/时间机器
ufo/flying saucer|ユーフォー/UFO|飞碟/不明飞行物
alien|うちゅうじん/宇宙人|外星人
vampire|きゅうけつき/吸血鬼|吸血鬼
invisible man|とうめいにんげん/透明人間|隐形人/透明人
superhero|スーパーヒーロー/ヒーロー|超级英雄
detective|たんてい/探偵|侦探
thief/burglar|どろぼう/泥棒|小偷
twins|ふたご/双子|双胞胎
grandmother/grandma|おばあさん/おばあちゃん|奶奶/外婆/姥姥
baby|あかちゃん/赤ちゃん|婴儿/宝宝
dentist|はいしゃ/歯医者|牙医
orchestra|オーケストラ|交响乐团/乐队/管弦乐团
karaoke|カラオケ|卡拉OK
homework|しゅくだい/宿題|作业/家庭作业
exam/test|しけん/テスト/試験|考试
library|としょかん/図書館|图书馆
hospital|びょういん/病院|医院
museum|びじゅつかん/美術館/はくぶつかん/博物館|博物馆/美术馆
zoo|どうぶつえん/動物園|动物园
hot spring|おんせん/温泉|温泉
snowball fight|ゆきがっせん/雪合戦|打雪仗
sandcastle/sand castle|すなのしろ/砂の城|沙堡/沙雕城堡
message in a bottle|ボトルメール|漂流瓶
shooting star/falling star|ながれぼし/流れ星|流星
solar eclipse/eclipse|にっしょく/日食|日食
north pole|ほっきょく/北極|北极
fountain|ふんすい/噴水|喷泉
fossil|かせき/化石|化石
recycling|リサイクル|回收/垃圾分类
password|パスワード|密码
wifi/wi-fi|ワイファイ/WiFi|无线网/无线网络
diet|ダイエット|减肥
sunburn|ひやけ/日焼け|晒伤/晒黑
stomach ache/stomachache|はらいた/腹痛|肚子疼/肚子痛
alarm clock|めざましどけい/目覚まし時計/めざまし|闹钟
upside down|さかだち/逆立ち|倒立
patience|がまん/我慢|耐心
`;

export interface Entry { id: number; level: 1 | 2 | 3; en: string[]; ja: string[]; zh: string[] }
const read = (text: string, level: 1 | 2 | 3, from: number): Entry[] => text.trim().split('\n').map((line, i) => { const [en, ja, zh] = line.split('|').map((q) => q.split('/')); return { id: from + i, level, en, ja, zh }; });
const one = read(EASY, 1, 0), two = read(MIDDLE, 2, 1000), three = read(HARD, 3, 2000);
export const DECK: Entry[] = [...one, ...two, ...three];
const byId = new Map(DECK.map((e) => [e.id, e]));
export const entry = (id: number): Entry => byId.get(id)!;
export const said = (id: number, l: Tongue): string => entry(id)[l][0];
/** For whoever draws: in Japanese with the kanji beside it, since some words sound alike (kumo is a spider and a cloud). */
export const told = (id: number, l: Tongue): string => { const k = l === 'ja' ? entry(id).ja.find((w) => /\p{Script=Han}/u.test(w)) : undefined; return said(id, l) + (k ? `（${k}）` : ''); };
/** How hard the words are: easy ones only, a mixture, or everything. */
export type Mix = 0 | 1 | 2;
/** Everybody draws from the mixture; the others are for check-match.mjs. */
export const MIX: Mix = 1;

/** Numbers that are the same on every machine for the same seed. */
export function dice(seed: number): () => number { let q = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; return () => { q = (q + 0x6d2b79f5) >>> 0; let t = Math.imul(q ^ (q >>> 15), 1 | q); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function mixed<T>(list: T[], next: () => number): T[] { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(next() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; }
/** Three words to choose from for every turn, none of them twice in an evening's game. */
export function offers(seed: number, turns: number, mix: Mix): number[][] {
  const next = dice(seed), a = mixed(one, next), b = mixed(two, next), c = mixed(three, next), from = mix === 0 ? [a, a, a] : mix === 1 ? [a, b, b] : [b, c, c];
  const taken = new Map<Entry[], number>(), take = (l: Entry[]): number => { const n = taken.get(l) ?? 0; taken.set(l, n + 1); return l[n % l.length].id; };
  return Array.from({ length: turns }, () => from.map(take));
}
