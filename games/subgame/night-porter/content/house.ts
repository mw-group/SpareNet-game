// Seven Keys Till Dawn, the house, kept on the platform and not in the game: the map of the three storeys, the furniture,
// everything a hand can be laid on with all the ways in which it can be wrong, where lost things can lie, how the house
// should be, the seven guests, and the ends that can come in any hour. Read when the game is built; the result is plain data.
// What the parts mean is said in plan.ts, spots.ts and story.ts.

import type { Prop, Room, Way } from '../plan';
import type { Place, Sort, Spot } from '../spots';
import type { Guest, House } from '../story';
import type { Line } from '../words';

const STOREY = 40;
const ROOMS_OF_GUESTS = ['1', '2', '3', '4', '5', '6', '7'];

// ───────── The map ─────────
const GROUND = [
  '........KKK....OOO........',
  '........KKK.AA.OOO........',
  '........KKK.AA.OOO........',
  '........CCCCCCCCCC........',
  '........CCCCCCCCCC........',
  ...Array<string>(8).fill('SSSSSSSSLLLLLLLLLLDDDDDDDD'),
];
const upper = (hall: string, lift: string, a: string, b: string, n: string, c: string, d: string): string[] => [
  '..........................',
  `............${lift}${lift}............`,
  `............${lift}${lift}............`,
  `..${hall.repeat(22)}..`,
  `..${hall.repeat(22)}..`,
  ...Array<string>(5).fill(`..${a.repeat(5)}${b.repeat(5)}${n}${n}${c.repeat(5)}${d.repeat(5)}..`),
  ...Array<string>(3).fill('..........................'),
];
const MAPS = [GROUND, upper('E', 'a', '1', '2', 'N', '3', '4'), upper('F', 'b', '5', '6', 'M', '7', 'W')];

const room = (name: string, storey: number, wall: string, floor: string, tint?: string): Room => ({ name: name, storey: storey, wall: wall, floor: floor, ...(tint ? { tint: tint } : {}) });
const ROOMS: Record<string, Room> = {
  L: room('lobby', 0, 'w-lobby', 't-tile'), S: room('lounge', 0, 'w-lobby', 't-parquet'), D: room('dining', 0, 'w-dining', 't-parquet'), C: room('hall0', 0, 'w-lobby', 't-carpet'),
  K: room('cloak', 0, 'w-dining', 't-boards'), O: room('office', 0, 'w-room', 't-boards', '#d9e0c8'), A: room('lift', 0, 'w-panel', 't-boards'),
  E: room('hall1', 1, 'w-hall1', 't-red'), a: room('lift', 1, 'w-panel', 't-boards'), N: room('alcove1', 1, 'w-hall1', 't-red'),
  F: room('hall2', 2, 'w-hall2', 't-carpet'), b: room('lift', 2, 'w-panel', 't-boards'), M: room('alcove2', 2, 'w-hall2', 't-carpet'), W: room('linen', 2, 'w-room', 't-boards', '#e2dccb'),
  1: room('room1', 1, 'w-room', 't-boards', '#c9d6ee'), 2: room('room2', 1, 'w-room', 't-boards', '#eec9cd'), 3: room('room3', 1, 'w-room', 't-boards', '#f0dcb8'), 4: room('room4', 1, 'w-room', 't-boards', '#c6e2cc'),
  5: room('room5', 2, 'w-room', 't-boards', '#d3d3d3'), 6: room('room6', 2, 'w-room', 't-boards', '#d6c9ea'), 7: room('room7', 2, 'w-room', 't-boards', '#bfdcdc'),
};

const way = (storey: number, along: boolean, x: number, z: number, wide: number, kind: Way['kind'], a: string, b: string): Way => ({ storey: storey, along: along, x: storey * STOREY + x, z: z, wide: wide, kind: kind, a: a, b: b, id: kind === 'gate' ? 'gate' + storey : 'door-' + a });
const WAYS: Way[] = [
  way(0, true, 12, 8, 2, 'arch', 'L', 'C'), way(0, false, 8, 3, 2, 'arch', 'S', 'L'), way(0, false, 18, 3, 2, 'double', 'D', 'L'),
  way(0, true, 9, 10, 1, 'door', 'K', 'C'), way(0, true, 16, 10, 1, 'door', 'O', 'C'), way(0, true, 12, 10, 2, 'gate', 'A', 'C'),
  ...[1, 2].flatMap((s) => {
    const [h, l, a, b, n, c, d] = s === 1 ? ['E', 'a', '1', '2', 'N', '3', '4'] : ['F', 'b', '5', '6', 'M', '7', 'W'];
    return [way(s, true, 4, 8, 1, 'door', a, h), way(s, true, 9, 8, 1, 'door', b, h), way(s, true, 16, 8, 1, 'door', c, h), way(s, true, 21, 8, 1, 'door', d, h), way(s, true, 12, 8, 2, 'arch', n, h), way(s, true, 12, 10, 2, 'gate', l, h)];
  }),
];

// ───────── Furniture ─────────
const PROPS: Prop[] = [];
const prop = (r: string, what: string, x: number, z: number, ry = 0, size?: [number, number], y = 0): void => { PROPS.push({ what: what, room: r, x: ROOMS[r].storey * STOREY + x, z: z, ry: ry, ...(size ? { size: size } : {}), y: y }); };

// ── ground floor ──
prop('L', 'np-desk', 10.2, 5.7, 180, [3, 0.8]); prop('L', 'np-keys', 10.2, 7.88, 180, undefined, 1.72); prop('L', 'np-plant', 8.8, 0.85, 0, [0.6, 0.6]);
prop('L', 'np-sofa', 17.45, 1.7, -90, [1.7, 0.85]); prop('L', 'np-entrance', 13, 0.1);
prop('S', 'np-fire', 0.4, 4, 90, [1.9, 0.55]); prop('S', 'np-table', 2.5, 4, 0, [0.8, 0.8]); prop('S', 'np-sofa', 4.4, 7.4, 180, [1.7, 0.85]); prop('S', 'np-plant', 7.2, 7.2, 40, [0.6, 0.6]); prop('S', 'np-rail', 4.1, 0.3, 0, [0.9, 0.34]);
for (const [x, z] of [[20.5, 2.1], [23.4, 2.1], [20.5, 5], [23.4, 5]]) { prop('D', 'np-dine', x, z, 0, [1.1, 1.1]); prop('D', 'np-diner', x - 0.86, z, 90, [0.46, 0.5]); prop('D', 'np-diner', x + 0.86, z, -90, [0.46, 0.5]); }
prop('D', 'np-side', 25.65, 3.5, -90, [1.8, 0.5]); prop('D', 'np-stool', 22, 6.85, 0, [0.38, 0.38]); prop('D', 'np-easel', 18.7, 6.4, 90, [0.5, 0.5]);
prop('K', 'np-linen', 10.7, 11.6, -90, [1.2, 0.45]); prop('K', 'np-rail', 9.4, 12.75, 180, [0.9, 0.34]);
prop('O', 'np-bed', 15.65, 11.8, 180, [1, 2.05]); prop('O', 'np-rail', 17.75, 11.9, -90, [0.9, 0.34]);
// ── the floors above ──
for (const [hall, nook] of [['E', 'N'], ['F', 'M']]) {
  prop(hall, 'np-rail', 6.6, 9.73, 180, [0.9, 0.34]); prop(hall, 'np-vase', 6.6, 9.73, 180, undefined, 0.8); prop(hall, 'np-rail', 19.4, 9.73, 180, [0.9, 0.34]);
  prop(nook, 'np-plant', 12.5, 7.3, 70, [0.4, 0.4]); prop(nook, 'np-table', 13.5, 4.9, 0, [0.6, 0.6]);
}
for (const x of [20, 21.6]) prop('W', 'np-linen', x, 3.35, 0, [1.2, 0.45]);
prop('W', 'np-linen', 23.6, 5.4, -90, [1.2, 0.45]); prop('W', 'np-cart', 19.6, 6.3, 0, [0.6, 1]);

/** West corner of a guest room and whether it is built the other way round. */
const CORNER: Record<string, [x: number, mirror: boolean]> = { 1: [2, false], 2: [7, true], 3: [14, false], 4: [19, true], 5: [2, false], 6: [7, true], 7: [14, false] };
/** A place in a guest room, counted from the corner by the bed. */
function inRoom(r: string, x: number, z: number, ry = 0): { x: number; z: number; ry: number } {
  const [x0, m] = CORNER[r], s = ROOMS[r].storey * STOREY;
  return { x: s + x0 + (m ? 5 - x : x), z: 3 + z, ry: m ? -ry : ry };
}
for (const r of ROOMS_OF_GUESTS) {
  const put = (what: string, x: number, z: number, ry: number, size: [number, number]): void => { PROPS.push({ what: what, room: r, ...inRoom(r, x, z, ry), size: size, y: 0 }); };
  put('np-night', 0.36, 2.5, 90, [0.46, 0.4]); put('np-basin', 0.6, 4.62, 180, [0.6, 0.48]);
}

// ───────── Everything a hand can be laid on ─────────
const SPOTS: Spot[] = [];
type Off = Record<string, { x: number; z: number; ry: number; room?: string }>;
/** x counts from the west end of the storey. */
function add(id: string, kind: string, sort: Sort, room: string, [x, y, z, ry]: [number, number, number, number], right = '', wrong: string[] = [], more: { size?: [number, number]; off?: Off } = {}): void {
  const off: Record<string, Place> = {};
  for (const [k, o] of Object.entries(more.off ?? {})) { const r = o.room ?? room; off[k] = { x: o.x + ROOMS[r].storey * STOREY, y: y, z: o.z, ry: o.ry, room: r }; }
  SPOTS.push({ id: id, kind: kind, sort: sort, room: room, x: x + ROOMS[room].storey * STOREY, y: y, z: z, ry: ry, right: right, wrong: wrong, off: off, ...(more.size ? { size: more.size } : {}) });
}

for (const w of WAYS) if (w.kind === 'door') add(w.id, 'door', 'switch', w.a, [w.x - w.storey * STOREY + 0.5, 1.1, w.z, 0], 'shut', ['open']);

// ── guest rooms ──
for (const r of ROOMS_OF_GUESTS) {
  const s = ROOMS[r].storey * STOREY, at = (x: number, z: number, ry: number): { x: number; z: number; ry: number } => { const p = inRoom(r, x, z, ry); return { ...p, x: p.x - s }; };
  const put = (kind: string, sort: Sort, x: number, y: number, z: number, ry: number, right: string, wrong: string[], more: { size?: [number, number]; off?: Off } = {}): void => { const p = at(x, z, ry); add(kind + r, kind, sort, r, [p.x, y, p.z, p.ry], right, wrong, more); };
  put('bed', 'mend', 1.12, 0.6, 1.35, 90, 'made', ['used'], { size: [1, 2.05] });
  put('nightlamp', 'switch', 0.36, 0.85, 2.5, 90, 'off', ['on']);
  put('table', 'plain', 0.55, 0.62, 2.55, 90, '', []);
  put('wardrobe', 'switch', 4.6, 1.1, 3.75, -90, 'shut', ['open'], { size: [1.2, 0.6] });
  put('mirror', 'mend', 4.25, 1.1, 0.75, 180, 'window', ['bed'], { size: [0.7, 0.5], off: { bed: at(4.25, 0.75, -90) } });
  put('window', 'switch', 2.5, 1.4, 0.1, 0, 'shut', ['open']);
  put('seat', 'mend', 4.62, 0.6, 2.3, -90, 'there', ['door', 'wall'], { size: [0.45, 0.5], off: { door: at(2.9, 2.4, 0), wall: at(3.4, 0.5, 180) } });
  put('art', 'mend', 4.88, 1.7, 2.3, -90, 'straight', ['tilt', 'back']);
}

// ── ground floor ──
add('lampS', 'lamp', 'switch', 'S', [6.3, 1.3, 7.5, 0], 'on', ['off'], { size: [0.4, 0.4] });
add('lampL', 'lamp', 'switch', 'L', [8.55, 1.3, 7.5, 0], 'on', ['off'], { size: [0.4, 0.4] });
add('fire', 'fire', 'switch', 'S', [0.6, 0.6, 4, 90], 'on', ['off']);
add('chairA', 'chair', 'mend', 'S', [2.9, 0.7, 2.7, -90], 'there', ['wall'], { size: [0.85, 0.85], off: { wall: { x: 6.9, z: 1.1, ry: 90 } } });
add('chairB', 'chair', 'mend', 'S', [2.9, 0.7, 5.3, -90], 'there', ['arch'], { size: [0.85, 0.85], off: { arch: { x: 6.2, z: 4.1, ry: 90 } } });
add('radio', 'radio', 'switch', 'S', [4.1, 0.95, 0.32, 0], 'off', ['on']);
add('artS', 'art', 'mend', 'S', [4.4, 1.75, 7.88, 180], 'straight', ['tilt', 'back']);
add('hat', 'hat', 'mend', 'S', [4.0, 0.5, 7.3, 160], '', ['here']);
add('clock', 'clock', 'mend', 'L', [15.1, 1.7, 7.68, 180], 'runs', ['stopped'], { size: [0.56, 0.36] });
add('bolt', 'bolt', 'switch', 'L', [13, 1.2, 0.25, 0], 'shut', ['open']);
add('trunk', 'trunk', 'mend', 'L', [15.6, 0.4, 0.6, 0], 'there', ['hall1', 'hall2'], { size: [0.9, 0.5], off: { hall1: { x: 11, z: 9.6, ry: 180, room: 'E' }, hall2: { x: 14.9, z: 9.6, ry: 180, room: 'F' } } });
add('artL', 'art', 'mend', 'L', [8.12, 1.75, 1.9, 90], 'straight', ['tilt', 'back']);
add('piano', 'piano', 'switch', 'D', [22, 0.95, 7.55, 180], 'shut', ['open'], { size: [1.5, 0.65] });
[[20.5, 2.1], [23.4, 2.1], [20.5, 5], [23.4, 5]].forEach(([x, z], i) => add('candle' + i, 'candle', 'switch', 'D', [x, 0.95, z, 0], 'off', ['on']));
add('lampO', 'nightlamp', 'switch', 'O', [17.75, 1.05, 11.9, -90], 'off', ['on']);

// ── corridors ──
const SCONCES: [string, number[]][] = [['C', [10.6, 17.2]], ['E', [3.4, 9.2, 16.8, 22.6]], ['F', [3.4, 9.2, 16.8, 22.6]]];
for (const [hall, list] of SCONCES) list.forEach((x, i) => add('sconce' + hall + i, 'sconce', 'switch', hall, [x, 1.8, 9.88, 180], 'on', ['off']));
for (const nook of ['N', 'M']) {
  add('nook' + nook, 'chair', 'mend', nook, [12.75, 0.7, 4, 0], 'there', ['pane'], { size: [0.85, 0.85], off: { pane: { x: 12.75, z: 4, ry: 180 } } });
  add('window' + nook, 'window', 'switch', nook, [13, 1.4, 3.1, 0], 'shut', ['open']);
}

// ── what the house rules are for ──
for (const w of WAYS) if (ROOMS_OF_GUESTS.includes(w.a)) {
  const x = w.x - w.storey * STOREY;
  add('knock' + w.a, 'knock', 'ask', w.b, [x + 0.5, 1.3, w.z, 0], '', ['here']);
  add('shoes' + w.a, 'shoes', 'ask', w.b, [x + 1.3, 0.2, w.z + 0.32, 0], '', ['here']);
}
add('phone', 'phone', 'ask', 'L', [9.3, 1.2, 5.72, 180], '', ['here']);
add('name', 'name', 'ask', 'L', [10.2, 1.18, 5.72, 180], '', ['here']);
add('laid', 'laid', 'ask', 'D', [23.05, 0.8, 5, -90], '', ['here']);
for (const hall of ['E', 'F']) {
  [4.9, 20.7].forEach((x, i) => add('blank' + hall + i, 'blank', 'ask', hall, [x, 1.2, 9.9, 180], '', ['here']));
  add('ball' + hall, 'ball', 'ask', hall, [18.3, 0.12, 8.9, 0], '', ['here']);
  // Guests stand at one end of a corridor and look at the wall.
  [2.7, 23.3].forEach((x, i) => add('guest' + hall + i, 'guest', 'ask', hall, [x, 1.5, 9, i ? 90 : -90], '', ['here']));
}

// ── always there ──
add('exit', 'exit', 'plain', 'L', [12.2, 1.5, 0.25, 0]);
add('bell', 'bell', 'plain', 'L', [11.2, 1.18, 5.6, 180]);
['A', 'a', 'b'].forEach((r, s) => add('lift' + s, 'lift', 'plain', r, [13.85, 1.25, 10.7, -90]));

/** Where something lost can lie: seen by whoever looks, but nowhere it belongs. */
const LYING: [string, number, number, number, number][] = [
  ['S', 2.5, 0.51, 4, 20], ['D', 20.5, 0.77, 5.3, 60], ['D', 25.6, 0.96, 3.2, -80], ['K', 9.5, 0.81, 12.72, 170], ['S', 0.42, 1.36, 4.5, 90], ['L', 17.3, 0.52, 1.3, -60],
  ['N', 13.5, 0.51, 4.9, 10], ['M', 13.5, 0.51, 4.9, 30], ['F', 19.4, 0.81, 9.7, 180], ['O', 17.72, 0.81, 12.2, -90], ['W', 20.6, 0.98, 3.4, 0], ['S', 4.8, 0.52, 7.2, 150],
];
const LAIR: Place[] = LYING.map(([r, x, y, z, ry]) => ({ room: r, x: x + ROOMS[r].storey * STOREY, y: y, z: z, ry: ry }));

// ───────── The house book ─────────
/** How the house should be. */
const ORDER: Line[] = [
  ['Guest rooms: door shut, lamp out, bed made, wardrobe shut, chair at the wall, mirror facing the window, picture straight, window shut.', '客室：ドアは閉、あかりは消、ベッドはととのえ、たんすは閉、椅子は壁ぎわ、鏡は窓に向け、絵はまっすぐ、窓は閉。', '客房：门关好，台灯熄灭，床铺整齐，衣柜关好，椅子靠墙，镜子朝窗，画挂正，窗关好。'],
  ['Corridors: all wall lamps lit, nothing in the way. The armchairs look into the house.', '廊下：壁のあかりはすべて点灯。通り道に物を置かない。肘掛け椅子は宿の中を向ける。', '走廊：壁灯全亮，路上不放东西。扶手椅朝着屋里。'],
  ['Lobby: front door bolted, clock going, lamp lit, trunk beside the door.', 'ロビー：玄関にかんぬき、時計は動き、あかりは点灯、トランクは玄関のわき。', '大厅：大门插好门闩，座钟在走，落地灯亮着，行李箱放在门边。'],
  ['Lounge: fire burning, lamp lit, radio silent, both armchairs facing the fire, nothing on the sofa.', '談話室：暖炉に火、あかりは点灯、ラジオは消、肘掛け椅子は二脚とも暖炉へ向け、ソファには何も置かない。', '休息室：炉火燃着，落地灯亮着，收音机关掉，两把扶手椅都朝着炉火，沙发上不放东西。'],
  ['Dining room: candles out, piano closed. Porter’s room, cloakroom, linen room: door shut, lamp out.', '食堂：ろうそくは消し、ピアノは閉じる。番人の部屋、クローク、リネン室：ドアは閉、あかりは消。', '餐厅：蜡烛熄灭，琴盖合上。门房、衣帽间、布草间：门关好，灯熄灭。'],
];

/** The guests of rooms 1 to 7: name, what the book says, the thing they lost, and what one feels when it is back. */
const GUESTS: Guest[] = [
  { name: ['Professor Emil Haas', 'エミール・ハース教授', '埃米尔·哈斯教授'], who: ['Counts the stars from his balcony every night and writes them down. Reads until his eyes hurt.', '毎晩バルコニーで星を数えて書きとめる。目が痛くなるまで本を読む。', '每晚在阳台上数星星并记下来，看书看到眼睛疼。'],
    thing: ['Round spectacles', '丸い眼鏡', '圆框眼镜'], found: ['The lenses are very strong. Somebody has scratched a tiny star into the frame.', '度の強いレンズ。つるに小さな星がひとつ刻んである。', '镜片度数很深，镜腿上刻着一颗小小的星。'],
    home: ['On the bedside table lies a notebook. The last line reads: “4,711. Without my glasses, all of them at once.”', '枕元の手帳の最後の行。「4711個。眼鏡がないと、すべての星がひとつに見える」', '床头有一本笔记，最后一行写着：“四千七百一十一颗。没有眼镜，它们全都连成了一片。”'] },
  { name: ['Adela Corvin', 'アデラ・コルヴィン', '阿黛拉·科文'], who: ['Opera singer. Wears long evening gloves even at breakfast. Never sings in the house, only hums.', 'オペラ歌手。朝食でも長い手袋をはめている。宿では歌わず、口ずさむだけ。', '歌剧演员。连早餐时都戴着长手套。在店里从不唱歌，只轻声哼。'],
    thing: ['A long satin glove', '長いサテンの手袋', '一只缎面长手套'], found: ['It still smells faintly of roses. The fingertips are worn from applause.', 'かすかに薔薇の香り。指先は、拍手ですり切れている。', '还留着淡淡的玫瑰香，指尖因为鼓掌磨薄了。'],
    home: ['Behind the wall somebody hums a melody and, for the first time, sings the last note.', '壁の向こうで誰かが口ずさみ、はじめて最後の一音まで歌いきった。', '墙那边有人哼着曲子，第一次把最后一个音唱了出来。'] },
  { name: ['Mr and Mrs Lund', 'ルンド夫妻', '伦德夫妇'], who: ['On their honeymoon. Ski all day, fall a great deal, laugh about it. Asked for a second pillow.', '新婚旅行中。一日じゅうスキーをし、よく転び、よく笑う。枕をもうひとつご所望。', '正在度蜜月。整天滑雪，摔了很多跤，笑个不停。多要了一个枕头。'],
    thing: ['A small framed photograph', '小さな写真立て', '一个小相框'], found: ['Two people in front of a mountain, blurred with laughter. On the back: “Day one.”', '山を背にした二人。笑いすぎてぶれている。裏には「一日目」。', '两个人站在山前，笑得都拍糊了。背面写着：“第一天。”'],
    home: ['The bed creaks as if two people sat down on it at the same time.', '二人が同時に腰かけたように、ベッドがきしんだ。', '床吱呀一声，好像有两个人同时坐了下来。'] },
  { name: ['Master Timo Brandt, with his aunt', 'ティモ・ブラント坊ちゃんと叔母様', '蒂莫·布兰特小少爷和姑妈'], who: ['Nine years old. Plays in the corridors although it is forbidden. Will be an engine driver.', '九歳。禁じられているのに廊下で遊ぶ。将来は機関士。', '九岁。明明不许，还是在走廊里玩。长大要当火车司机。'],
    thing: ['A tin locomotive', 'ブリキの機関車', '铁皮小火车头'], found: ['One wheel is missing. Somebody has replaced it with a coat button.', '車輪がひとつなく、代わりに上着のボタンがついている。', '少了一个轮子，有人用大衣纽扣补上了。'],
    home: ['Small feet run across the room and stop just before the bed.', '小さな足音が部屋を走り、ベッドの手前で止まった。', '一串小小的脚步声跑过房间，在床前停住了。'] },
  { name: ['Mr Osk', 'オスク氏', '奥斯克先生'], who: ['Inspects the clocks of the state railway. Complained that ours is eleven seconds slow. It was.', '国鉄の時計検査官。当館の時計が十一秒遅れていると苦情。そのとおりだった。', '国家铁路的时钟检查员。投诉本店的座钟慢了十一秒。确实慢了。'],
    thing: ['A silver pocket watch', '銀の懐中時計', '银怀表'], found: ['It has stopped at 5:52. It is warm, as if it had just been in a pocket.', '5時52分で止まっている。今までポケットにあったように温かい。', '停在五点五十二分。还是温的，像刚从口袋里拿出来。'],
    home: ['The watch begins to tick. Down in the lobby the tall clock answers, exactly in time.', '懐中時計が動きだした。階下の大時計が、ぴたりと同じ拍で応える。', '怀表重新走了起来。楼下的座钟应和着，分秒不差。'] },
  { name: ['Ines Varga', 'イネス・ヴァルガ', '伊内斯·瓦尔加'], who: ['Composer. Plays the piano in the dining room when she thinks nobody hears. Cannot find an ending.', '作曲家。誰も聞いていないと思うと食堂のピアノを弾く。結びが見つからない。', '作曲家。以为没人听见的时候，会弹餐厅里的钢琴。一直找不到结尾。'],
    thing: ['Sheets of music with a ribbon', 'リボンで結んだ楽譜', '用丝带系着的乐谱'], found: ['“For seven voices”. The last page is empty.', '「七つの声のために」。最後のページは白紙だ。', '标题是“为七个声部而作”。最后一页是空白的。'],
    home: ['You look back from the door. The last page is no longer empty.', 'ドアからふり返る。最後のページは、もう白紙ではなかった。', '你在门口回头看。最后一页已经不再是空白了。'] },
  { name: ['Anton Weil', 'アントン・ヴァイル', '安东·魏尔'], who: ['Has packed every evening and stayed every morning. His trunk is always beside the front door.', '毎晩荷造りをし、毎朝もう一泊する。トランクはいつも玄関のわき。', '每天晚上收拾行李，每天早上又决定多住一晚。他的行李箱总放在大门边。'],
    thing: ['A railway ticket in a wallet', '革入れの切符', '皮夹里的一张车票'], found: ['One way, to the sea. Never punched.', '海行きの片道切符。鋏は入っていない。', '去海边的单程票，从没检过。'],
    home: ['Somewhere a latch clicks shut, like a suitcase that is packed at last.', 'どこかで留め金がかちりと鳴った。ようやく荷造りの済んだ鞄のように。', '不知哪里，搭扣咔嗒一响，像一只终于收拾好的箱子。'] },
];

const house: House = {
  maps: MAPS, rooms: ROOMS, ways: WAYS, props: PROPS, spots: SPOTS, lairs: LAIR, order: ORDER, guests: GUESTS,
  ends: {
    eight: ['The lamp goes out, quite gently. When it burns again, you stand before a door on which there is a number after all: 8.\nThe key fits. The bed is made, your slippers stand beside it, and on the table lies the register, open at the empty line.\nIt is a good room. You sign.', 'あかりが、そっと消えた。もう一度ともったとき、あなたはドアの前にいた。番号がある。8。\n鍵が合った。ベッドはととのい、あなたの上ばきが揃えてある。机の上には宿帳。空いた行が、開かれている。\nいい部屋だ。あなたは署名する。', '灯轻轻地熄了。再亮起来时，你站在一扇门前。那扇门上有号码：8。\n钥匙正好合适。床已铺好，床边摆着你的拖鞋，桌上摊着登记簿，翻在空着的那一行。\n是个好房间。你签下了名字。'],
    down: ['The snow is deep, but the road leads down. Behind you nobody calls.\nAt the last bend you turn round. All the windows are dark. Then one lights up, on the top floor, and stays lit.\nThey wait. They are good at that.', '雪は深いが、道は下っている。誰も呼びとめない。\n最後の曲がり角でふり返る。窓はみな暗い。やがて最上階にひとつ、あかりがともり、消えずにいた。\n待っているのだ。待つことには、慣れている。', '雪很深，但路是往下的。身后没有人喊你。\n在最后一个弯道，你回过头。所有的窗都是黑的。然后，顶楼亮起了一盏，一直亮着。\n他们在等。他们很会等。'],
  },
};
export default house;
