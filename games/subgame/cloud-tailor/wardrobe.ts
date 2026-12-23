// The Tailor Above the Clouds, everything in the shop: garments, stuffs, patterns, dyes, trimmings, with their names.
import type { Cloth, Drawn, Rgb, Stuff, Tile, Trim, TrimKind } from './cloth';
import type { Piece, Place } from './figure';

/** English, Japanese, Chinese. */
export type T = readonly [string, string, string];

export interface Garment extends Piece {
  id: string; name: T;
  /** How far down it goes: 1 hip or shorter, 2 knee, 3 calf, 4 ankle. */
  long: 1 | 2 | 3 | 4;
  trousers?: boolean; swings?: boolean; pockets?: boolean; brim?: boolean; collar?: boolean; roomy?: boolean;
  /** Not on the shelf from the start: a guest brings it. */
  later?: boolean;
}
type More = Partial<Omit<Garment, 'id' | 'name' | 'place' | 'long'>>;
const g = (id: string, place: Place, cut: Garment['cut'], long: Garment['long'], name: T, more: More = {}): Garment => ({ id, place, cut, long, name, ...more });
const S = { sleeves: true };

export const GARMENTS: readonly Garment[] = [
  g('t-blouse', 'top', 'top', 1, ['Puff-sleeve blouse', 'パフスリーブのブラウス', '泡泡袖衬衫'], S),
  g('t-shirt', 'top', 'top', 1, ['Classic shirt', 'シャツ', '经典衬衫'], S),
  g('t-sweater', 'top', 'top', 1, ['Knitted jumper', 'ざっくりセーター', '粗针毛衣'], { ...S, roomy: true }),
  g('t-smock', 'top', 'top', 1, ['Balloon-sleeve smock', 'ふくらみ袖のスモック', '灯笼袖罩衫'], { ...S, full: true, roomy: true }),
  g('t-roll', 'top', 'top', 1, ['Roll-neck', 'タートルネック', '高领衫'], { ...S, collar: true }),
  g('t-wrap', 'top', 'top', 1, ['Wrap top', 'カシュクール', '交叉系带上衣'], S),
  g('t-ruffle', 'top', 'top', 1, ['Ruffled blouse', 'フリルのブラウス', '荷叶边礼服衬衫'], { ...S, collar: true, later: true }),
  g('b-pleat', 'bottom', 'skirt', 2, ['Pleated skirt', 'プリーツスカート', '百褶裙'], { swings: true }),
  g('b-circle', 'bottom', 'skirt', 2, ['Circle skirt', 'サーキュラースカート', '大摆裙'], { swings: true }),
  g('b-straight', 'bottom', 'skirt', 3, ['Straight skirt', 'タイトスカート', '直筒裙']),
  g('b-long', 'bottom', 'skirt', 4, ['Long gathered skirt', 'ギャザーロングスカート', '抽褶长裙'], { swings: true }),
  g('b-tier', 'bottom', 'skirt', 3, ['Tiered skirt', 'ティアードスカート', '蛋糕裙'], { swings: true, later: true }),
  g('b-slim', 'bottom', 'legs', 4, ['Slim trousers', '細身のパンツ', '修身长裤'], { slim: true, trousers: true, pockets: true }),
  g('b-wide', 'bottom', 'legs', 4, ['Wide trousers', 'ワイドパンツ', '阔腿裤'], { trousers: true }),
  g('b-knicker', 'bottom', 'legs', 2, ['Knickerbockers', 'ニッカーボッカーズ', '灯笼裤'], { slim: true, trousers: true, later: true }),
  g('d-shirt', 'dress', 'dress', 2, ['Shirt dress', 'シャツワンピース', '衬衫裙'], { ...S, swings: true }),
  g('d-swing', 'dress', 'dress', 2, ['Swing dress', 'Aラインワンピース', '伞形连衣裙'], { ...S, swings: true }),
  g('d-tier', 'dress', 'dress', 4, ['Tiered dress', 'ティアードドレス', '层叠长裙'], { ...S, swings: true, later: true }),
  g('d-gown', 'dress', 'dress', 4, ['Evening gown', 'イブニングドレス', '晚礼服'], { ...S, later: true }),
  g('d-robe', 'dress', 'dress', 4, ['Crossed robe', '前合わせのローブ', '交领长袍'], { ...S, roomy: true, later: true }),
  g('d-overall', 'dress', 'legs', 4, ['Overall', 'つなぎ', '连体工装'], { ...S, trousers: true, later: true }),
  g('o-coat', 'outer', 'coat', 3, ['Long coat', 'ロングコート', '长大衣'], { ...S, back: true }),
  g('o-jacket', 'outer', 'coat', 1, ['Short jacket', 'ショートジャケット', '短外套'], S),
  g('t-vest', 'outer', 'top', 1, ['Waistcoat', 'ベスト', '马甲'], { pockets: true }),
  g('o-cardigan', 'outer', 'coat', 2, ['Long cardigan', 'ロングカーディガン', '长开衫'], { ...S, back: true, pockets: true }),
  g('o-shawl', 'outer', 'cape', 1, ['Fringed shawl', 'ふさつきショール', '流苏披肩'], { later: true }),
  g('o-cape', 'outer', 'cape', 2, ['Travelling cape', '旅のケープ', '旅行斗篷'], { covers: true, later: true }),
  g('s-strap', 'shoes', 'small', 1, ['Strap shoes', 'ストラップシューズ', '搭扣圆头鞋']),
  g('s-lace', 'shoes', 'small', 1, ['Lace-up shoes', 'ひもぐつ', '系带皮鞋']),
  g('s-boots', 'shoes', 'small', 1, ['Ankle boots', '編みあげブーツ', '系带短靴']),
  g('s-tall', 'shoes', 'small', 1, ['Tall boots', 'ロングブーツ', '长靴'], { high: true }),
  g('h-brim', 'hat', 'small', 1, ['Wide sun hat', 'つばひろ帽子', '宽檐草帽'], { brim: true }),
  g('h-knit', 'hat', 'small', 1, ['Knitted cap', 'ニット帽', '毛线帽']),
  g('h-felt', 'hat', 'small', 1, ['Felt hat', 'フェルト帽', '毡帽'], { brim: true, later: true }),
  g('h-beret', 'hat', 'small', 1, ['Beret', 'ベレー帽', '贝雷帽'], { later: true }),
  g('n-scarf', 'neck', 'small', 1, ['Long scarf', '長いマフラー', '长围巾']),
  g('n-bow', 'neck', 'small', 1, ['Big bow', '大きなリボンタイ', '大蝴蝶结']),
];
export const garment = (id: string): Garment => GARMENTS.find((v) => v.id === id)!;

export const TABS: readonly { place: Place; name: T; icon: string }[] = [
  { place: 'top', name: ['Top', 'トップス', '上衣'], icon: 't-blouse' },
  { place: 'bottom', name: ['Bottom', 'ボトムス', '下装'], icon: 'b-circle' },
  { place: 'dress', name: ['Dress', 'ワンピース', '连身'], icon: 'd-shirt' },
  { place: 'outer', name: ['Over', 'はおり', '外搭'], icon: 'o-coat' },
  { place: 'shoes', name: ['Shoes', 'くつ', '鞋子'], icon: 's-boots' },
  { place: 'hat', name: ['Hat', 'ぼうし', '帽子'], icon: 'h-brim' },
  { place: 'neck', name: ['Neck', '首もと', '颈饰'], icon: 'n-scarf' },
];

export const STUFF_NAMES: readonly { id: Stuff; name: T; later?: boolean }[] = [
  { id: 'cotton', name: ['Cotton', '綿', '棉布'] },
  { id: 'linen', name: ['Linen', '麻', '亚麻'] },
  { id: 'wool', name: ['Wool', 'ウール', '羊毛'] },
  { id: 'denim', name: ['Denim', 'デニム', '牛仔布'] },
  { id: 'silk', name: ['Silk', '絹', '丝绸'], later: true },
  { id: 'velvet', name: ['Velvet', 'ベルベット', '丝绒'], later: true },
];

export type PatternId = Drawn | 'flower' | 'leaf' | 'bird' | 'star' | 'cloud' | 'fish' | 'wave';
export const PATTERNS: readonly { id: PatternId; name: T; later?: boolean; tile?: boolean }[] = [
  { id: 'plain', name: ['Plain', '無地', '素色'] },
  { id: 'stripe', name: ['Stripes', 'たてじま', '竖条纹'] },
  { id: 'rows', name: ['Sailor stripes', 'よこじま', '横条纹'] },
  { id: 'pinstripe', name: ['Pinstripe', 'ピンストライプ', '细条纹'] },
  { id: 'check', name: ['Gingham', 'ギンガムチェック', '小方格'] },
  { id: 'dots', name: ['Dots', '水玉', '波点'] },
  { id: 'tartan', name: ['Tartan', 'タータン', '苏格兰格'] },
  { id: 'diamond', name: ['Diamonds', 'ひし形', '菱形格'], later: true },
  { id: 'herringbone', name: ['Herringbone', 'ヘリンボーン', '人字纹'], later: true },
  { id: 'cloud', name: ['Clouds', '雲', '云纹'], later: true, tile: true },
  { id: 'flower', name: ['Blossoms', '花', '花朵'], later: true, tile: true },
  { id: 'fish', name: ['Little fish', '小魚', '小鱼'], later: true, tile: true },
  { id: 'leaf', name: ['Leaves', '葉', '枝叶'], later: true, tile: true },
  { id: 'star', name: ['Stars', '星', '星星'], later: true, tile: true },
  { id: 'wave', name: ['Waves', '波', '海浪'], later: true, tile: true },
  { id: 'bird', name: ['Swallows', 'つばめ', '燕子'], later: true, tile: true },
];

export type Family = 'white' | 'yellow' | 'orange' | 'red' | 'pink' | 'violet' | 'blue' | 'green' | 'brown' | 'grey' | 'black';
export interface Dye { id: string; rgb: Rgb; name: T; of: Family; dark?: boolean; bright?: boolean }
const d = (id: string, rgb: Rgb, of: Family, name: T, more: Partial<Dye> = {}): Dye => ({ id, rgb, of, name, ...more });
/** Sixteen dyes from one kettle: all a little greyed the same way, so that any two of them get along. */
export const DYES: readonly Dye[] = [
  d('white', [250, 248, 243], 'white', ['Cloud white', '雲の白', '云白']),
  d('cream', [245, 233, 209], 'white', ['Cream', 'クリーム', '奶油色']),
  d('gold', [226, 178, 86], 'yellow', ['Honey', 'はちみつ', '蜂蜜黄'], { bright: true }),
  d('apricot', [230, 158, 112], 'orange', ['Apricot', 'あんず', '杏色'], { bright: true }),
  d('coral', [212, 96, 80], 'red', ['Coral red', 'さんご', '珊瑚红'], { bright: true }),
  d('rose', [217, 140, 148], 'pink', ['Rose', 'ばら色', '玫瑰粉'], { bright: true }),
  d('lilac', [186, 168, 208], 'violet', ['Lilac', 'ライラック', '丁香紫']),
  d('plum', [112, 66, 98], 'violet', ['Plum', 'すもも', '李子紫'], { dark: true }),
  d('sky', [150, 190, 216], 'blue', ['Sky', '空色', '天蓝']),
  d('teal', [52, 114, 120], 'blue', ['Lake', 'みずうみ', '湖蓝'], { dark: true }),
  d('ink', [44, 57, 94], 'blue', ['Ink blue', '藍', '墨蓝'], { dark: true }),
  d('mint', [166, 200, 176], 'green', ['Mint', 'ミント', '薄荷绿']),
  d('moss', [112, 132, 84], 'green', ['Moss', '苔', '苔绿']),
  d('walnut', [122, 84, 62], 'brown', ['Walnut', 'くるみ', '胡桃棕'], { dark: true }),
  d('grey', [158, 158, 164], 'grey', ['Fog', '霧', '雾灰']),
  d('coal', [62, 60, 70], 'black', ['Charcoal', '炭', '炭黑'], { dark: true }),
];
export const dye = (id: string): Dye => DYES.find((v) => v.id === id)!;

export const TRIMS: readonly { id: TrimKind | 'none'; name: T; later?: boolean }[] = [
  { id: 'none', name: ['None', 'なし', '不加'] },
  { id: 'ribbon', name: ['Ribbon', 'リボン', '缎带'] },
  { id: 'lace', name: ['Lace', 'レース', '蕾丝'] },
  { id: 'lines', name: ['Three lines', '三本線', '三道杠'] },
  { id: 'stitch', name: ['Flower stitch', '花ししゅう', '花绣边'], later: true },
  { id: 'waves', name: ['Wave stitch', '波ししゅう', '波纹绣边'], later: true },
  { id: 'fringe', name: ['Fringe', 'フリンジ', '流苏'], later: true },
];

/** One garment as chosen, small enough to be saved. */
export interface Choice { id: string; stuff: Stuff; pattern: PatternId; a: string; b: string; trim: TrimKind | 'none' }
export type Look = Partial<Record<Place, Choice>> & { untucked?: boolean };

const light = (c: Rgb): number => c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
/** The third dye picks itself: light lines on dark cloth, deep lines on light cloth. */
export function third(a: Rgb, b: Rgb): Rgb {
  if (light(a) < 125) return light(b) < 170 ? [240, 214, 160] : [214, 160, 92];
  return light(b) > 150 ? [96, 84, 104] : [b[0] * 0.62, b[1] * 0.62, b[2] * 0.68];
}
export function clothOf(c: Choice, tiles: Record<string, Tile>): Cloth {
  const a = dye(c.a).rgb, b = dye(c.b).rgb;
  return { stuff: c.stuff, pattern: PATTERNS.find((p) => p.id === c.pattern)!.tile ? tiles[c.pattern] ?? 'plain' : c.pattern as Drawn, dyes: [a, b, third(a, b)] };
}
export const trimOf = (c: Choice): Trim | null => (c.trim === 'none' ? null : { kind: c.trim, dye: dye(c.b).rgb });

/** What lies on the shelves from the start. */
export const later = (): string[] => [...GARMENTS, ...STUFF_NAMES, ...PATTERNS, ...TRIMS].filter((v) => v.later).map((v) => v.id);
export function nameOf(id: string): T {
  return (GARMENTS.find((v) => v.id === id) ?? STUFF_NAMES.find((v) => v.id === id) ?? PATTERNS.find((v) => v.id === id) ?? TRIMS.find((v) => v.id === id) ?? DYES.find((v) => v.id === id))!.name;
}

/** Which parts are cloth one looks at first. */
export const MAIN: readonly Place[] = ['dress', 'top', 'bottom', 'outer'];
export const worn = (l: Look): Choice[] => (Object.keys(l) as (keyof Look)[]).filter((k) => k !== 'untucked').map((k) => l[k] as Choice).filter(Boolean);
/** As it is seen: a pattern in the colour of its ground, or a hem that is tucked in, does not count. */
export function seen(l: Look): Look {
  const out = { ...l };
  for (const p of ['dress', 'top', 'bottom', 'outer', 'shoes', 'hat', 'neck'] as const) {
    const c = l[p];
    if (c) out[p] = { ...c, pattern: c.a === c.b ? 'plain' : c.pattern, trim: p === 'top' && !l.untucked ? 'none' : c.trim };
  }
  return out;
}
export const main = (l: Look): Choice[] => MAIN.map((p) => l[p]).filter((c): c is Choice => !!c);

/** Random but well-behaved: at most two patterned pieces, dyes that repeat. */
export function anyLook(pick: (n: number) => number, open: (id: string) => boolean): Look {
  const one = <V,>(list: readonly V[]): V => list[pick(list.length)];
  const [a, b, c] = [one(DYES).id, one(DYES).id, one(DYES).id];
  const from = (place: Place): Garment => one(GARMENTS.filter((v) => v.place === place && open(v.id)));
  let loud = 0;
  const make = (place: Place, ground: string, other: string): Choice => {
    const small = !MAIN.includes(place), calm = small ? pick(4) > 0 : loud >= 1 && pick(3) > 0;
    const pattern = calm ? 'plain' : one(PATTERNS.filter((p) => open(p.id))).id;
    if (pattern !== 'plain' && !small) loud++;
    return { id: from(place).id, stuff: one(STUFF_NAMES.filter((s) => open(s.id))).id, pattern, a: ground, b: other === ground ? 'cream' : other, trim: small || pick(3) ? 'none' : one(TRIMS.filter((t) => open(t.id))).id };
  };
  const look: Look = {};
  if (pick(5) < 2) look.dress = make('dress', a, b); else { look.top = make('top', a, b); look.bottom = make('bottom', b, a); }
  if (pick(2)) look.outer = make('outer', c, a);
  look.shoes = make('shoes', one(['walnut', 'coal', 'plum', c]), b);
  if (pick(2)) look.hat = make('hat', c, a);
  if (pick(3) === 0) look.neck = make('neck', b === a ? c : b, a);
  return look;
}
