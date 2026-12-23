// The Last Night of Tallow Hollow, the three places: the station and its street, the wax works, the bell tower.
// Everything is counted in cells of two metres, x to the east and z to the north. A place starts as solid
// rock; rooms are cut into it, then doors, things and the dead are put in. check-areas.mjs proves the way through.

import { WALL, type Area, type Door, type FoeDef, type Item, type Kind, type Zone } from './rules';

type Rgb = [number, number, number];
const CANDLE: Rgb = [1, 0.72, 0.36], MOON: Rgb = [0.5, 0.66, 1], FIRE: Rgb = [1, 0.5, 0.2], GREEN: Rgb = [0.5, 1, 0.68];

/** Things that stand in the way: how high they are. Everything above a man's head hides what is behind it. */
const HIGH: Record<string, number> = {
  crate: 1.1, barrel: 1.1, counter: 1.1, bench: 0.8, table: 0.9, shelf: 2.4, pillar: WALL, vat: 1.5, boiler: 2.8, well: 1.1, tomb: 1.0, stone: 1.3, pew: 0.95, altar: 1.1, cart: 1.4, press: 2.2, tree: WALL, cabin: 2.9, bed: 0.7, stove: 1.3,
};

class Builder {
  a: Area;
  constructor(id: string, w: number, h: number, first: string, start: [number, number, number]) {
    this.a = { id: id, w: w, h: h, cells: Array.from({ length: w * h }, () => ({ floor: '', high: WALL })), doors: [], items: [], foes: [], zones: [], lamps: [], props: [], goals: {}, first: first, start: { x: start[0], z: start[1], yaw: start[2] } };
  }
  /** Cut a room. Floors that begin with 'out-' lie under the open sky. */
  room(floor: string, x: number, z: number, w: number, h: number): this {
    for (let b = z; b < z + h; b++) for (let a = x; a < x + w; a++) this.a.cells[b * this.a.w + a] = { floor: floor, high: 0 };
    return this;
  }
  /** Put something solid on the floor, one of them per cell. */
  put(what: string, ...at: [number, number, number?][]): this {
    for (const [x, z, yaw] of at) {
      const c = this.a.cells[z * this.a.w + x];
      if (c.high) throw new Error(`${this.a.id}: ${what} at ${x},${z} is not on a free floor`);
      c.high = HIGH[what]; c.prop = what;
      this.a.props.push({ x: x, z: z, what: what, yaw: yaw ?? 0 });
    }
    return this;
  }
  /** Something to look at that nobody bumps into. */
  deco(what: string, ...at: [number, number, number?][]): this { for (const [x, z, yaw] of at) this.a.props.push({ x: x, z: z, what: what, yaw: yaw ?? 0 }); return this; }
  door(look: Door['look'], x: number, z: number, more: Partial<Door> = {}): this {
    const floor = (a: number, b: number): string => this.a.cells[b * this.a.w + a].floor;
    const along = floor(x, z - 1) !== '' && floor(x, z + 1) !== '';
    this.a.cells[z * this.a.w + x] = { floor: (along ? floor(x, z - 1) : floor(x - 1, z)).replace('out-', ''), high: 0 };
    this.a.doors.push({ x: x, z: z, along: along, look: look, ...more });
    return this;
  }
  item(what: string, x: number, z: number, more: Partial<Item> = {}): this { this.a.items.push({ x: x, z: z, what: what, ...more }); return this; }
  foe(kind: Kind, ...at: [number, number, number?][]): this { for (const [x, z, yaw] of at) this.a.foes.push({ kind: kind, x: x, z: z, yaw: yaw }); return this; }
  /** The dead that lie as puddles until their group is woken. */
  hidden(group: string, kind: Kind, ...at: [number, number][]): this { for (const [x, z] of at) { const f: FoeDef = { kind: kind, x: x, z: z, group: group }; this.a.foes.push(f); } return this; }
  zone(x: number, z: number, w: number, h: number, more: Partial<Zone>): this { this.a.zones.push({ x: x, z: z, w: w, h: h, ...more }); return this; }
  goal(name: string, ...at: [number, number][]): this { this.a.goals[name] = at; return this; }
  /** Light without a thing that gives it. */
  glow(x: number, z: number, y: number, color: Rgb, radius: number): this { this.a.lamps.push({ x: (x + 0.5) * 2, y: y, z: (z + 0.5) * 2, color: color, radius: radius }); return this; }
  post(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('lamppost', [x, z]); this.glow(x, z, 3, CANDLE, 9); } return this; }
  candles(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('candles', [x, z]); this.glow(x, z, 1.2, CANDLE, 7); } return this; }
  hang(...at: [number, number][]): this { for (const [x, z] of at) { this.deco('lantern', [x, z]); this.glow(x, z, 2.7, CANDLE, 9.5); } return this; }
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

export const AREAS: Area[] = [town.a, works.a, tower.a];
export const areaOf = (id: string): Area => AREAS.find((a) => a.id === id)!;
