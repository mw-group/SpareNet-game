// The Last Night of Tallow Hollow, the three places, kept on the platform and not in the game: the station and its
// street, the wax works, the bell tower; what lies and walks there, what Ada says, what the papers tell. A place comes
// when the way out of the one before has been reached. Everything is counted in cells of two metres, x to the east and
// z to the north. A place starts as solid rock; rooms are cut into it, then doors, things and the dead are put in.
// Read when the game is built; the result is plain data. check-areas.mjs proves the way through.

import type { Area, Door, FoeDef, Item, Kind, Plan, Zone } from '../rules';

type Rgb = [number, number, number];
const CANDLE: Rgb = [1, 0.72, 0.36], MOON: Rgb = [0.5, 0.66, 1], FIRE: Rgb = [1, 0.5, 0.2], GREEN: Rgb = [0.5, 1, 0.68];
/** What fills its cell; the names in HIGH of maps.ts. */
const SOLID = ['crate', 'barrel', 'counter', 'bench', 'table', 'shelf', 'pillar', 'vat', 'boiler', 'well', 'tomb', 'stone', 'pew', 'altar', 'cart', 'press', 'tree', 'cabin', 'bed', 'stove'];

class Builder {
  a: Plan;
  /** Which stuff the floor of each cell is, '' for rock. */
  private floors: string[];
  constructor(id: string, w: number, h: number, first: string, start: [number, number, number]) {
    this.a = { id: id, w: w, h: h, floors: {}, rows: [], doors: [], items: [], foes: [], zones: [], lamps: [], props: [], goals: {}, first: first, start: { x: start[0], z: start[1], yaw: start[2] }, radio: {}, tasks: {}, notes: {}, pair: { more: 1, drips: 0, tough: 1, sting: 1, haste: 1 } };
    this.floors = Array.from({ length: w * h }, () => '');
  }
  /** Cut a room. Floors that begin with 'out-' lie under the open sky. */
  room(floor: string, x: number, z: number, w: number, h: number): this {
    for (let b = z; b < z + h; b++) for (let a = x; a < x + w; a++) this.floors[b * this.a.w + a] = floor;
    return this;
  }
  /** Put something solid on the floor, one of them per cell. */
  put(what: string, ...at: [number, number, number?][]): this {
    for (const [x, z, yaw] of at) {
      if (!this.floors[z * this.a.w + x] || this.a.props.some((p) => p.x === x && p.z === z && SOLID.includes(p.what))) throw new Error(`${this.a.id}: ${what} at ${x},${z} is not on a free floor`);
      this.a.props.push({ x: x, z: z, what: what, yaw: yaw ?? 0 });
    }
    return this;
  }
  /** Something to look at that nobody bumps into. */
  deco(what: string, ...at: [number, number, number?][]): this { for (const [x, z, yaw] of at) this.a.props.push({ x: x, z: z, what: what, yaw: yaw ?? 0 }); return this; }
  door(look: Door['look'], x: number, z: number, more: Partial<Door> = {}): this {
    const floor = (a: number, b: number): string => this.floors[b * this.a.w + a];
    const along = floor(x, z - 1) !== '' && floor(x, z + 1) !== '';
    this.floors[z * this.a.w + x] = (along ? floor(x, z - 1) : floor(x - 1, z)).replace('out-', '');
    this.a.doors.push({ x: x, z: z, along: along, look: look, ...more });
    return this;
  }
  item(what: string, x: number, z: number, more: Partial<Item> = {}): this { this.a.items.push({ x: x, z: z, what: what, ...more }); return this; }
  foe(kind: Kind, ...at: [number, number, number?][]): this { for (const [x, z, yaw] of at) this.a.foes.push({ kind: kind, x: x, z: z, ...(yaw === undefined ? {} : { yaw: yaw }) }); return this; }
  /** The dead that lie as puddles until their group is woken. */
  hidden(group: string, kind: Kind, ...at: [number, number][]): this { for (const [x, z] of at) { const f: FoeDef = { kind: kind, x: x, z: z, group: group }; this.a.foes.push(f); } return this; }
  zone(x: number, z: number, w: number, h: number, more: Partial<Zone>): this { this.a.zones.push({ x: x, z: z, w: w, h: h, ...more }); return this; }
  goal(name: string, ...at: [number, number][]): this { this.a.goals[name] = at; return this; }
  /** Light without a thing that gives it. */
  glow(x: number, z: number, y: number, color: Rgb, radius: number): this { this.a.lamps.push({ x: (x + 0.5) * 2, y: y, z: (z + 0.5) * 2, color: color, radius: radius }); return this; }
  post(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('lamppost', [x, z]); this.glow(x, z, 3, CANDLE, 9); } return this; }
  candles(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('candles', [x, z]); this.glow(x, z, 1.2, CANDLE, 7); } return this; }
  hang(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('lantern', [x, z]); this.glow(x, z, 2.7, CANDLE, 9.5); } return this; }
  /** What is said and written here, what there is to do, and what two together have to face. */
  says(more: Pick<Area, 'radio' | 'tasks' | 'notes' | 'pair'>): this { Object.assign(this.a, more); return this; }
  /** The finished plan: one letter for every cell, row by row from south to north. */
  plan(): Plan {
    const { a } = this, names = [...new Set(this.floors)].filter((f) => f), letter = (f: string): string => (f ? String.fromCharCode(97 + names.indexOf(f)) : ' ');
    a.floors = Object.fromEntries(names.map((f) => [letter(f), f]));
    a.rows = Array.from({ length: a.h }, (_, z) => this.floors.slice(z * a.w, (z + 1) * a.w).map(letter).join(''));
    return a;
  }
}

// ── the station and Candle Row ──
const town = new Builder('town', 36, 34, 'station', [18, 2, 0]);
town.room('out-planks', 14, 1, 8, 5).room('wood', 13, 7, 10, 6).room('wood', 8, 8, 4, 4).room('out-cobble', 4, 14, 28, 5).room('out-cobble', 13, 19, 10, 8)
  .room('tile', 24, 20, 8, 5).room('wood', 4, 20, 8, 5).room('stone', 4, 26, 8, 4).room('wood', 24, 7, 9, 6).room('wood', 28, 2, 5, 4).room('out-cobble', 4, 9, 3, 5).room('out-dirt', 16, 28, 4, 4);
town.door('wood', 18, 6).door('wood', 18, 13, { key: 'gun-pistol', say: 'street', goal: 'office' }).door('wood', 12, 9).door('wood', 26, 19).door('wood', 8, 19).door('wood', 7, 25)
  .door('iron', 28, 13, { key: 'key-inn', say: 'inn' }).door('wood', 30, 6).door('gate', 17, 27, { key: 'key-gate' }).door('gate', 18, 27, { key: 'key-gate' });
town.put('cabin', [17, 1], [18, 1]).put('crate', [14, 5], [15, 5], [21, 4]).put('bench', [20, 2]).put('counter', [14, 8], [15, 8], [16, 8]).put('bench', [20, 9], [21, 9], [20, 11], [21, 11]).put('shelf', [8, 11], [9, 11]).put('table', [9, 8])
  .put('well', [17, 22], [18, 22], [17, 23], [18, 23]).put('cart', [9, 16], [25, 15]).put('crate', [30, 18], [31, 18], [31, 17], [5, 14]).put('barrel', [12, 18], [23, 14], [13, 26]).put('tree', [13, 21], [22, 24])
  .put('counter', [25, 22], [26, 22], [27, 22], [28, 22]).put('stove', [31, 24], [30, 24]).put('shelf', [24, 24], [25, 24])
  .put('shelf', [4, 22], [5, 22], [10, 22], [11, 22]).put('counter', [8, 23], [9, 23]).put('barrel', [4, 29], [11, 26], [11, 27]).put('vat', [8, 28])
  .put('table', [26, 9], [30, 9], [26, 11]).put('counter', [32, 8], [32, 9]).put('bed', [32, 5], [28, 5]).put('barrel', [24, 7]);
town.post([13, 15], [22, 17], [6, 17], [29, 16], [14, 20], [21, 25]).hang([18, 9], [10, 9], [28, 22], [8, 21], [28, 10], [30, 3]).candles([22, 11], [13, 12], [6, 27], [10, 29], [24, 12], [18, 30]).glow(18, 3, 3, MOON, 12);
town.item('note-1', 19, 2, { say: 'hello' }).item('gun-pistol', 17, 9, { amount: 30, say: 'pistol', wake: 'first' }).item('note-2', 9, 9).item('key-inn', 10, 10, { goal: 'inn', say: 'inkey', wake: 'office' })
  .item('candle', 5, 10).item('ammo-pistol', 4, 9, { amount: 12 }).item('ammo-pistol', 11, 8, { amount: 12 }).item('heal', 22, 12, { amount: 30 }).item('ammo-pistol', 31, 14, { amount: 14 })
  .item('heal', 30, 22, { amount: 35 }).item('ammo-pistol', 27, 24, { amount: 14 }).item('note-3', 26, 21)
  .item('gun-coach', 9, 28, { amount: 12, say: 'coach', wake: 'shop' }).item('ammo-coach', 5, 29, { amount: 6 }).item('ammo-pistol', 10, 24, { amount: 12 })
  .item('key-gate', 30, 4, { goal: 'gate', say: 'gatekey', wake: 'row' }).item('heal', 25, 12, { amount: 35 }).item('ammo-coach', 29, 2, { amount: 6 }).item('note-4', 31, 2).item('ammo-pistol', 31, 11, { amount: 14 })
  .item('candle', 20, 24).item('ammo-pistol', 15, 25, { amount: 14 })
  // In crates. They come last, so that older saves still mean the same things.
  .item('ammo-pistol', 21, 4, { amount: 8 }).item('heal', 30, 18, { amount: 20 }).item('ammo-coach', 5, 14, { amount: 4 });
town.hidden('first', 'walker', [21, 7]).foe('walker', [11, 15, 90], [21, 16, 180], [27, 17, 270], [6, 11, 0], [16, 24, 180], [28, 20, 180]).foe('drip', [30, 21, 200]).hidden('office', 'walker', [15, 11], [21, 12]).hidden('shop', 'drip', [5, 24], [10, 21]).hidden('shop', 'walker', [7, 20])
  .foe('walker', [27, 8, 0], [30, 11, 300]).foe('wick', [25, 10, 40]).foe('walker', [29, 3, 0]).hidden('row', 'walker', [20, 15], [24, 16], [14, 22]).hidden('row', 'drip', [26, 17], [18, 25]).hidden('row', 'wick', [16, 17]);
town.zone(13, 14, 10, 5, { say: 'dead' }).zone(16, 29, 4, 3, { exit: true });
town.goal('station', [17, 9], [18, 13]).goal('office', [10, 10]).goal('inn', [28, 13], [30, 4]).goal('gate', [17, 27]);

town.says({
  tasks: {
    station: ['Look around the station', '駅の中を調べる', '查看车站'],
    office: ['Find the key in the ticket office', '切符売り場で鍵を探す', '去售票处找钥匙'],
    inn: ['Find the gate key in the inn', '宿屋で門の鍵を探す', '去旅店找大门钥匙'],
    gate: ['Go through the north gate', '北の門を抜ける', '穿过北边的大门'],
  },
  radio: {
    hello: [
      ['This is Ada, up in the bell tower. So the last car still runs. Good.', 'こちら鐘の塔のエイダ。最終のケーブルカーは動いたのね。よかった。', '我是钟楼的艾达。最后一班缆车还能开，太好了。'],
      ['Our great candle went out, and the dead got up in their wax. We must light it before dawn.', '大蝋燭が消えて、死者が蝋をまとって起き上がった。夜明けまでに灯さなければ。', '镇上的大蜡烛灭了，死者裹着蜡爬了起来。天亮前必须重新点着它。'],
    ],
    pistol: [['That signal pistol will do. Aim at the little flame on their heads.', 'その信号拳銃で足りる。頭の小さな炎をねらって。', '那把信号枪够用了。瞄准他们头上的小火苗。']],
    unarmed: [['Not with empty hands! There is a signal pistol beside the ticket counter.', '素手で出てはだめ。切符売り場の横に信号拳銃がある。', '别空着手出去！售票台旁边有一把信号枪。']],
    street: [['The north gate leads to the wax works. The inn has its key, and the ticket office has the key of the inn.', '北の門は蝋工場へ続く。門の鍵は宿屋、宿屋の鍵は切符売り場にある。', '北边的大门通往蜡烛工厂。大门钥匙在旅店，旅店钥匙在售票处。']],
    dead: [['Quietly now. They hear shots.', '静かにね。銃声で気づかれる。', '轻一点，他们听得见枪声。']],
    inkey: [['You have it. The inn is east of the station, on the street.', 'それよ。宿屋は通りの東側、駅のとなり。', '就是它。旅店在街道东边，车站旁边。']],
    inn: [['One with a burning head: keep away from him, he bursts. Better still, let him burst among the others.', '頭が燃えている奴は破裂する。離れて。仲間のそばで撃てば一石二鳥。', '头上着火的会炸开，离他远点。在同伴身边打爆他更好。']],
    coach: [['A coach gun! Strong up close, useless far away.', '馬車銃ね。近くでは強いけど、遠くはだめ。', '马车枪！近处很厉害，远了没用。']],
    gatekey: [['The street has woken up. Get to the north gate.', '通りの死者が起きた。北の門へ急いで。', '街上的都醒了，快去北门。']],
  },
  notes: {
    'note-1': ['To whoever comes on the last car:\ndo not walk toward a light that walks toward you.\n\nThe station master', '最終便で来た方へ。\nこちらへ歩いてくる灯りに、近づいてはいけません。\n\n駅長', '致搭末班车来的人：\n看见朝你走来的火光，不要迎上去。\n\n站长'],
    'note-2': ['Lost and found, tonight:\none glove, one hat, nine candles still warm.\nNobody has come for the candles.', '今夜の忘れ物。\n手袋ひとつ、帽子ひとつ、まだ温かい蝋燭が九本。\n蝋燭を取りに来た人はいない。', '今晚的失物：\n一只手套，一顶帽子，九支还温着的蜡烛。\n没有人来领蜡烛。'],
    'note-3': ['Baker: no more tallow in the ovens, please.\nThe bread has begun to hum.', 'パン屋より。かまどに獣脂を入れないで。\nパンが鼻歌を歌いはじめた。', '面包师：别再往炉子里放蜡油了。\n面包开始哼歌了。'],
    'note-4': ['Room 3 asked for a candle that never burns down.\nThe Chandler smiled and wrote down the name.', '三号室のお客が、燃え尽きない蝋燭を頼んだ。\n蝋燭師は笑って、その名前を書きとめた。', '三号房的客人想要一支永远烧不完的蜡烛。\n蜡烛匠笑了笑，记下了他的名字。'],
  },
  pair: { more: 1.4, drips: 0.4, tough: 1.5, sting: 2.2, haste: 1.5 },
});

// ── the wax works ──
const works = new Builder('works', 40, 34, 'key', [20, 2, 0]);
works.room('out-dirt', 16, 1, 8, 6).room('concrete', 13, 8, 14, 6).room('concrete', 11, 15, 18, 10).room('iron', 2, 13, 8, 10).room('wood', 4, 8, 8, 4).room('iron', 30, 13, 8, 11).room('tile', 28, 4, 10, 8).room('stone', 17, 26, 7, 7);
works.door('iron', 19, 7, { say: 'works' }).door('iron', 20, 7).door('wood', 12, 10).door('iron', 27, 10).door('iron', 20, 14).door('iron', 10, 18).door('wood', 6, 12).door('iron', 29, 19, { key: 'key-iron' }).door('iron', 33, 12, { key: 'key-iron' })
  .door('wax', 20, 25, { flags: ['valve-1', 'valve-2'], goal: 'passage', say: 'melted', wake: 'flood' });
works.put('cart', [17, 5]).put('barrel', [22, 1], [23, 1], [16, 3]).put('crate', [14, 8], [15, 8], [14, 9], [24, 12], [25, 12], [25, 13], [17, 11], [22, 9], [13, 13])
  .put('vat', [14, 17], [15, 17], [14, 18], [15, 18], [24, 17], [25, 17], [24, 18], [25, 18], [14, 21], [15, 21], [14, 22], [15, 22], [24, 21], [25, 21], [24, 22], [25, 22]).put('pillar', [18, 19], [21, 19], [18, 22], [21, 22]).put('crate', [28, 24], [27, 24], [11, 15])
  .put('boiler', [3, 16], [3, 19], [7, 21]).put('barrel', [9, 13], [2, 14], [9, 22]).put('table', [5, 10], [9, 9]).put('shelf', [4, 11], [11, 8])
  .put('press', [33, 16], [33, 19], [36, 16], [36, 19]).put('crate', [30, 23], [31, 23], [37, 14]).put('table', [31, 7], [32, 7], [35, 7], [35, 6], [31, 10]).put('shelf', [28, 4], [37, 4], [37, 11]).put('barrel', [18, 28], [23, 30]);
works.post([21, 5], [16, 6]).hang([20, 10], [15, 11], [25, 9], [8, 9], [33, 9], [30, 6], [16, 15], [26, 15], [20, 20]).candles([28, 16], [11, 23], [12, 13], [22, 27], [17, 31]).glow(5, 18, 1, FIRE, 11).glow(8, 21, 1.4, FIRE, 7).glow(34, 18, 2.6, GREEN, 12).glow(15, 20, 1.6, FIRE, 8).glow(25, 20, 1.6, FIRE, 8).glow(34, 6, 2, GREEN, 8);
works.item('candle', 23, 6).item('note-5', 18, 9).item('ammo-pistol', 16, 5, { amount: 14 }).item('ammo-coach', 26, 8, { amount: 6 }).item('key-iron', 5, 9, { goal: 'valves', say: 'ironkey', wake: 'desk' }).item('heal', 11, 11, { amount: 35 }).item('ammo-pistol', 7, 8, { amount: 16 })
  .item('gun-arc', 33, 6, { amount: 60, say: 'arc', wake: 'lab' }).item('note-6', 36, 6).item('ammo-arc', 29, 10, { amount: 40 }).item('heal', 28, 7, { amount: 35 }).item('ammo-coach', 36, 10, { amount: 6 })
  .item('valve-1', 3, 21, { say: 'valve', wake: 'boiler' }).item('ammo-coach', 8, 14, { amount: 6 }).item('ammo-pistol', 9, 20, { amount: 14 }).item('candle', 12, 24).item('heal', 27, 16, { amount: 35 }).item('ammo-arc', 13, 20, { amount: 30 })
  .item('valve-2', 36, 22, { say: 'valve', wake: 'press' }).item('ammo-arc', 30, 14, { amount: 40 }).item('ammo-pistol', 37, 17, { amount: 16 }).item('heal', 35, 14, { amount: 35 })
  .item('candle', 19, 27).item('ammo-coach', 22, 31, { amount: 6 }).item('ammo-pistol', 17, 28, { amount: 14 })
  // In crates. They come last, so that older saves still mean the same things.
  .item('ammo-pistol', 14, 9, { amount: 10 }).item('heal', 24, 12, { amount: 20 }).item('ammo-coach', 22, 9, { amount: 4 }).item('ammo-arc', 28, 24, { amount: 30 }).item('heal', 31, 23, { amount: 25 });
works.foe('walker', [18, 13, 180], [24, 10, 270], [21, 12, 200]).foe('crust', [16, 10, 90]).foe('walker', [7, 10, 90], [10, 11, 0]).hidden('desk', 'drip', [14, 12], [8, 11]).hidden('desk', 'walker', [22, 12])
  .foe('drip', [30, 9, 270], [36, 8, 200]).foe('wick', [34, 11, 0]).hidden('lab', 'crust', [29, 5]).hidden('lab', 'drip', [36, 9])
  .foe('crust', [20, 17, 180]).foe('walker', [13, 21, 90], [22, 23, 200], [27, 20, 270], [17, 16, 180]).foe('wick', [23, 20, 220])
  .foe('walker', [5, 15, 120], [6, 19, 0]).hidden('boiler', 'wick', [5, 21], [8, 16]).hidden('boiler', 'drip', [4, 14], [9, 17])
  .foe('walker', [31, 17, 270], [35, 21, 270]).foe('crust', [34, 14, 200]).hidden('press', 'crust', [31, 20]).hidden('press', 'drip', [32, 14], [37, 20])
  .hidden('flood', 'walker', [17, 24], [22, 16], [12, 16]).hidden('flood', 'crust', [20, 29]).hidden('flood', 'wick', [18, 30], [23, 28]).hidden('flood', 'drip', [21, 31]);
works.zone(16, 15, 8, 4, { say: 'vats' }).zone(17, 32, 7, 1, { exit: true });
works.goal('key', [5, 9]).goal('valves', [3, 21], [36, 22]).goal('passage', [20, 25], [20, 32]);

works.says({
  tasks: {
    key: ['Find the iron key in the works office', '工場の事務所で鉄の鍵を探す', '在工厂办公室找铁钥匙'],
    valves: ['Open both steam valves', '蒸気バルブを二つとも開ける', '打开两个蒸汽阀门'],
    passage: ['Leave through the melted passage', '蝋の溶けた通路を進む', '从融开的通道离开'],
  },
  radio: {
    works: [['The way to the tower is blocked with wax. Two steam valves will melt it.', '塔への道は蝋でふさがっている。蒸気バルブを二つ開ければ溶ける。', '去钟楼的路被蜡堵住了。打开两个蒸汽阀门就能融掉。']],
    vats: [['The thick white ones wear hard wax in front. Go round them, or melt it.', '白くて分厚い奴は、前が硬い蝋の鎧。後ろに回るか、溶かして。', '又白又厚的，正面是硬蜡。绕到背后，或者把蜡融掉。']],
    ironkey: [['The iron key opens the press room, on the east side.', '鉄の鍵は東のプレス室のもの。', '铁钥匙能开东边的压制车间。']],
    arc: [['My husband built that lamp. It eats wax, but it drinks oil quickly.', 'それは夫が作った灯り。蝋をよく溶かすけど、油の減りも早い。', '那盏灯是我丈夫做的。融蜡很快，灯油也用得快。']],
    valve: [['Steam is up. Something heard it.', '蒸気が通った。何かが聞きつけたわ。', '蒸汽通了。有东西听见了。']],
    melted: [['The passage is open. Run!', '通路が開いた。走って！', '通道开了，快跑！']],
  },
  notes: {
    'note-5': ['Shift book:\nvat 2 full. vat 3 full.\nvat 4 is full too, and we have not filled it.', '作業日誌。\n二番槽、満杯。三番槽、満杯。\n四番槽も満杯。だれも入れていないのに。', '值班记录：\n二号槽满。三号槽满。\n四号槽也满了，可是没有人往里加过。'],
    'note-6': ['The lamp works. Light alone melts them in a few breaths.\nAda will laugh when I show her.\n\nTobias', '灯りは成功だ。光だけで、数えるほどの間に溶ける。\nエイダに見せたら笑うだろう。\n\nトビアス', '灯做成了。单靠光，几口气的工夫就能把他们融掉。\n拿给艾达看，她一定会笑。\n\n托比亚斯'],
  },
  pair: { more: 1.15, drips: 0.5, tough: 1.3, sting: 2.3, haste: 1.5 },
});

// ── the bell tower ──
const tower = new Builder('tower', 40, 42, 'seals', [20, 2, 0]);
tower.room('out-dirt', 13, 1, 14, 9).room('stone', 14, 11, 12, 14).room('crypt', 2, 11, 11, 4).room('crypt', 2, 16, 5, 6).room('crypt', 8, 16, 5, 8).room('crypt', 27, 11, 11, 4).room('crypt', 31, 16, 7, 8).room('crypt', 27, 16, 3, 6).room('stone', 11, 26, 18, 14);
tower.door('wood', 19, 10, { say: 'nave' }).door('wood', 20, 10).door('iron', 13, 13).door('iron', 4, 15).door('iron', 10, 15).door('iron', 26, 13).door('iron', 34, 15).door('wood', 28, 15)
  .door('gate', 19, 25, { flags: ['seal-1', 'seal-2', 'seal-3'], goal: 'boss', say: 'open' }).door('gate', 20, 25, { flags: ['seal-1', 'seal-2', 'seal-3'] });
tower.put('stone', [15, 3], [17, 4], [22, 4], [25, 3], [15, 7], [17, 8], [22, 8], [24, 7]).put('tree', [13, 9], [26, 6]).put('tomb', [14, 5], [25, 8])
  .put('pillar', [16, 13], [23, 13], [16, 17], [23, 17], [16, 21], [23, 21]).put('pew', [18, 14], [21, 14], [18, 16], [21, 16], [18, 18], [21, 18], [17, 14], [22, 16]).put('altar', [18, 23], [21, 23])
  .put('tomb', [5, 13], [9, 12], [3, 18], [6, 20], [9, 18], [12, 19], [9, 21], [30, 12], [33, 13], [36, 12], [32, 18], [35, 19], [32, 21], [37, 21]).put('barrel', [27, 21], [29, 21])
  .put('pillar', [14, 29], [25, 29], [14, 35], [25, 35]).put('altar', [19, 38], [20, 38]);
tower.deco('bell', [20, 28]).post([18, 2], [21, 7]).candles([18, 12], [21, 20], [14, 20], [25, 16], [15, 24], [24, 24], [2, 12], [12, 11], [6, 16], [8, 23], [37, 14], [31, 23], [37, 17], [29, 17], [27, 12], [12, 27], [27, 27], [12, 38], [27, 38], [11, 32], [28, 32]).glow(20, 32, 3.2, MOON, 16).glow(20, 18, 3.2, MOON, 9).glow(20, 5, 3, MOON, 12);
tower.item('candle', 24, 2).item('ammo-coach', 13, 2, { amount: 6 }).item('heal', 26, 8, { amount: 35 }).item('note-7', 19, 12).item('ammo-pistol', 14, 11, { amount: 16 }).item('ammo-arc', 25, 11, { amount: 40 })
  .item('seal-1', 4, 21, { say: 'seal', wake: 's1' }).item('seal-2', 10, 23, { say: 'seal', wake: 's2' }).item('seal-3', 34, 23, { say: 'seal', wake: 's3' })
  .item('ammo-coach', 2, 21, { amount: 6 }).item('ammo-pistol', 12, 14, { amount: 16 }).item('heal', 2, 14, { amount: 35 }).item('ammo-arc', 8, 16, { amount: 40 }).item('ammo-coach', 28, 20, { amount: 8 }).item('ammo-pistol', 27, 18, { amount: 16 }).item('heal', 28, 21, { amount: 40 }).item('ammo-arc', 37, 23, { amount: 40 }).item('note-8', 37, 11)
  .item('candle', 20, 21).item('heal', 14, 24, { amount: 40 }).item('ammo-coach', 25, 24, { amount: 8 }).item('ammo-pistol', 11, 26, { amount: 20 }).item('ammo-pistol', 28, 39, { amount: 20 }).item('ammo-coach', 28, 26, { amount: 8 }).item('ammo-coach', 11, 39, { amount: 8 }).item('ammo-arc', 11, 33, { amount: 60 }).item('ammo-arc', 28, 33, { amount: 60 }).item('heal', 11, 36, { amount: 40 }).item('heal', 28, 36, { amount: 40 })
  .item('great', 20, 37, { need: 'chandler' });
tower.foe('walker', [16, 5, 180], [23, 6, 200], [19, 8, 180]).foe('drip', [25, 5, 240]).foe('walker', [17, 19, 180], [22, 22, 180], [15, 15, 120]).foe('crust', [20, 19, 180]).foe('wick', [24, 18, 200])
  .foe('drip', [6, 12, 90]).foe('walker', [3, 12, 90], [11, 12, 120]).foe('crust', [5, 19, 0]).hidden('s1', 'walker', [2, 17], [6, 18]).hidden('s1', 'wick', [7, 13]).foe('wick', [11, 17, 0]).foe('walker', [9, 23, 0]).hidden('s2', 'crust', [11, 20]).hidden('s2', 'drip', [8, 19], [4, 12])
  .foe('walker', [29, 13, 270], [36, 14, 270]).foe('wick', [31, 14, 270]).foe('drip', [33, 19, 0]).hidden('s3', 'crust', [36, 18], [33, 16]).hidden('s3', 'drip', [31, 13], [37, 13])
  .foe('chandler', [20, 34, 180]).hidden('boss1', 'walker', [12, 30], [27, 30], [13, 37]).hidden('boss1', 'drip', [26, 37]).hidden('boss2', 'wick', [12, 33], [27, 33]).hidden('boss2', 'walker', [16, 38], [24, 38]).hidden('boss2', 'drip', [13, 27], [26, 28]);
tower.zone(17, 26, 6, 2, { say: 'chandler' });
tower.goal('seals', [4, 21], [10, 23], [34, 23]).goal('boss', [20, 32]).goal('great', [20, 37]);
tower.says({
  tasks: {
    seals: ['Light the three watch candles in the crypt', '地下墓所の見張り蝋燭を三本灯す', '点亮地窖里的三支守夜烛'],
    boss: ['Face the Chandler', '蝋燭師と戦う', '迎战蜡烛匠'],
    great: ['Light the great candle', '大蝋燭に灯をともす', '点燃大蜡烛'],
  },
  radio: {
    nave: [['You are under my feet now. The tower door opens when three watch candles burn in the crypt, two west and one east.', 'もう私の足もとよ。地下墓所の見張り蝋燭を三本灯せば扉が開く。西に二本、東に一本。', '你就在我脚下了。地窖里三支守夜烛都点亮，塔门才会开。西边两支，东边一支。']],
    seal: [['One more light. I can see it from here.', 'またひとつ灯った。ここから見える。', '又亮了一支，我在上面看得见。']],
    open: [['The door is open. Take all the ammunition you can.', '扉が開いた。弾を集めてから入って。', '门开了。先把子弹都带上。']],
    chandler: [
      ['That is the Chandler. He made the great candle, and he put it out.', 'あれが蝋燭師。大蝋燭を作り、そして消した男。', '那就是蜡烛匠。大蜡烛是他做的，也是他吹灭的。'],
      ['Break his shell and he stands dazed. That is your moment.', '殻を割れば、しばらくよろめく。そこをねらって。', '打碎他的蜡壳，他会发愣，那就是机会。'],
    ],
    fallen: [['He is still. Now, the great candle.', '静かになった。さあ、大蝋燭を。', '他不动了。去点大蜡烛吧。']],
  },
  notes: {
    'note-7': ['Three watch candles for three watches of the night.\nWhile they burn, the tower lets its keeper in.', '夜の三つの刻に、見張りの蝋燭を三本。\n灯っているあいだ、塔は番人を通す。', '夜有三更，守夜烛有三支。\n烛火燃着的时候，塔会放守塔人进去。'],
    'note-8': ['I made a candle so tall that nobody would have to die in the dark.\nThen I thought: why should anybody die at all?', '暗闇で死ぬ者がないように、高い高い蝋燭を作った。\nそして考えた。そもそも、なぜ死なねばならないのか。', '我做了一支很高很高的蜡烛，好让谁也不必死在黑暗里。\n后来我想：人为什么非死不可呢？'],
  },
  pair: { more: 1, drips: 0.3, tough: 1.2, sting: 1.5, haste: 1.3 },
});

const areas: Plan[] = [town.plan(), works.plan(), tower.plan()];
export default areas;

/** Every place is asked for by itself, so nobody holds the next one before the way out. */
export const batch = 1;
/** From a candle near the way out it can take only a moment. */
export const limits = { seconds: 2 };
