// The place: five floors of the counting house, their rooms and what stands in them; weapons, charms and foes as tables;
// the tutor, who decides which kind of question comes next and brings back what went wrong.
import { ask, ofGrade } from './asks';
import type { Ask } from './ask-kit';
import { dice, type Dice } from './maths';

// ───────── Weapons and charms ─────────

export type WeaponId = 'pointer' | 'ruler' | 'chalk' | 'square' | 'fan' | 'compass' | 'abacus' | 'nib';
export interface Weapon {
  stars: 0 | 1 | 2 | 3; hurt: number;
  /** Seconds between two strokes, how far it reaches, and how wide the stroke is in degrees. */
  every: number; reach: number; arc: number;
  /** 'swing' hits at once all round the stroke; the others send something out. */
  way: 'swing' | 'throw' | 'return' | 'beads' | 'line';
  push: number;
}
// All of them are drawing and counting tools: a pointer, a long ruler, chalk, a set square that comes back,
// a protractor, compasses, an abacus whose beads fly, and the master's nib that draws a line of light.
export const WEAPONS: Record<WeaponId, Weapon> = {
  pointer: { stars: 0, hurt: 10, every: 0.46, reach: 82, arc: 130, way: 'swing', push: 120 },
  ruler: { stars: 1, hurt: 14, every: 0.56, reach: 100, arc: 100, way: 'swing', push: 170 },
  chalk: { stars: 1, hurt: 9, every: 0.42, reach: 250, arc: 0, way: 'throw', push: 60 },
  square: { stars: 2, hurt: 15, every: 0.95, reach: 210, arc: 0, way: 'return', push: 60 },
  fan: { stars: 2, hurt: 19, every: 0.56, reach: 90, arc: 190, way: 'swing', push: 240 },
  compass: { stars: 3, hurt: 26, every: 0.6, reach: 108, arc: 360, way: 'swing', push: 210 },
  abacus: { stars: 3, hurt: 11, every: 0.72, reach: 300, arc: 0, way: 'beads', push: 50 },
  nib: { stars: 3, hurt: 30, every: 0.68, reach: 330, arc: 0, way: 'line', push: 90 },
};
export type CharmId = 'heart' | 'boots' | 'cloak' | 'lens' | 'oil';
/** heart: one heart more. boots: faster. cloak: the dodge is ready again sooner. lens: one wrong answer less. oil: a little health after every room. */
export const CHARMS: CharmId[] = ['heart', 'boots', 'cloak', 'lens', 'oil'];
export type Prize = { weapon: WeaponId } | { charm: CharmId };

// ───────── Foes ─────────

export type FoeId = 'blot' | 'quill' | 'smear' | 'seal' | 'twin' | 'boss';
export interface FoeDef { hp: number; r: number; speed: number; score: number }
export const FOES: Record<FoeId, FoeDef> = {
  blot: { hp: 22, r: 20, speed: 165, score: 10 },
  quill: { hp: 18, r: 18, speed: 85, score: 15 },
  smear: { hp: 32, r: 23, speed: 55, score: 20 },
  seal: { hp: 40, r: 25, speed: 62, score: 40 },
  twin: { hp: 44, r: 30, speed: 135, score: 25 },
  boss: { hp: 260, r: 54, speed: 70, score: 200 },
};

// ───────── Floors ─────────

export type RoomKind = 'start' | 'fight' | 'lock' | 'bridge' | 'lamps' | 'scales' | 'chest' | 'spring' | 'boss';
export type Way = 'up' | 'down' | 'left' | 'right';
export const BACK: Record<Way, Way> = { up: 'down', down: 'up', left: 'right', right: 'left' };
export const STEP: Record<Way, [number, number]> = { up: [0, 1], down: [0, -1], left: [-1, 0], right: [1, 0] };
export interface Room {
  id: number; kind: RoomKind; x: number; y: number; exits: Partial<Record<Way, number>>;
  /** The pillars, by number of a layout, and the groups of foes one after another. */
  plan: number; waves: FoeId[][]; prizes?: { stars: 1 | 2 | 3; prize: Prize }[]; seed: number;
}
export interface Floor { rooms: Room[] }

/** Round pillars [x, y, radius] for fights. The middle column stays free so that every door can be reached. */
export const PLANS: [number, number, number][][] = [
  [],
  [[-120, 60, 30], [120, 60, 30], [-120, -230, 30], [120, -230, 30]],
  [[0, -90, 40]],
  [[-120, 50, 34], [120, 50, 34]],
  [[-90, 70, 28], [90, -240, 28]],
  [[-110, -20, 30], [110, -150, 30], [-110, -280, 30]],
];

const GROUPS: FoeId[][][][] = [
  // floor → fight of the floor → waves
  [[['blot'], ['blot', 'blot']], [['blot', 'quill'], ['blot', 'blot', 'quill']], [['quill', 'quill', 'blot'], ['blot', 'blot', 'blot', 'blot']]],
  [[['smear'], ['blot', 'blot', 'smear']], [['smear', 'quill'], ['smear', 'smear']], [['blot', 'blot', 'quill', 'quill'], ['smear', 'smear', 'blot']]],
  [[['blot', 'seal']], [['quill', 'quill', 'smear'], ['seal', 'blot', 'blot']], [['smear', 'smear', 'quill'], ['seal', 'quill', 'quill']]],
  [[['twin'], ['twin', 'quill']], [['twin', 'smear'], ['seal', 'twin']], [['twin', 'twin'], ['smear', 'smear', 'quill', 'quill']]],
  [[['twin', 'quill', 'quill'], ['seal', 'smear']], [['smear', 'smear', 'smear'], ['twin', 'seal']], [['twin', 'twin', 'quill'], ['seal', 'smear', 'quill', 'quill']]],
];
/** The way through each floor, the puzzles on it and the walls where the side rooms are. A bridge is only crossed upwards. */
const PATHS: { ways: Way[]; puzzles: [RoomKind, RoomKind]; chest: Way; spring: Way }[] = [
  { ways: ['up', 'up', 'up', 'right', 'up', 'up'], puzzles: ['lock', 'lamps'], chest: 'left', spring: 'right' },
  { ways: ['up', 'up', 'up', 'up', 'left', 'up'], puzzles: ['bridge', 'lock'], chest: 'right', spring: 'left' },
  { ways: ['up', 'left', 'up', 'up', 'up', 'up'], puzzles: ['scales', 'bridge'], chest: 'left', spring: 'right' },
  { ways: ['up', 'up', 'right', 'up', 'up', 'up'], puzzles: ['lamps', 'scales'], chest: 'right', spring: 'left' },
  { ways: ['up', 'up', 'up', 'left', 'up', 'up'], puzzles: ['bridge', 'scales'], chest: 'right', spring: 'left' },
];
const ARMS: [WeaponId, WeaponId, WeaponId][] = [['ruler', 'chalk', 'square'], ['chalk', 'fan', 'abacus'], ['ruler', 'square', 'compass'], ['square', 'fan', 'nib'], ['fan', 'square', 'compass']];

/** Builds one floor. `owned` are weapons he has already: a chest never holds one of them. */
export function buildFloor(n: number, seed: number, owned: WeaponId[]): Floor {
  const d = dice(seed + n * 977), path = PATHS[n], rooms: Room[] = [], kinds: RoomKind[] = ['start', 'fight', path.puzzles[0], 'fight', path.puzzles[1], 'fight', 'boss'];
  const add = (kind: RoomKind, x: number, y: number): Room => { const r: Room = { id: rooms.length, kind, x, y, exits: {}, plan: 0, waves: [], seed: d.int(1, 1e9) }; rooms.push(r); return r; };
  const link = (a: Room, way: Way, b: Room): void => { a.exits[way] = b.id; b.exits[BACK[way]] = a.id; };
  let x = 0, y = 0, fight = 0;
  kinds.forEach((kind, i) => {
    const r = add(kind, x, y);
    if (i) link(rooms[i - 1], path.ways[i - 1], r);
    if (kind === 'fight') { r.waves = GROUPS[n][fight++]; r.plan = d.int(0, PLANS.length - 1); }
    if (path.ways[i]) { const [dx, dy] = STEP[path.ways[i]]; x += dx; y += dy; }
  });
  const side = (from: Room, way: Way, kind: RoomKind): Room => { const [dx, dy] = STEP[way], r = add(kind, from.x + dx, from.y + dy); link(from, way, r); return r; };
  const chest = side(rooms[3], path.chest, 'chest');
  side(rooms[5], path.spring, 'spring');
  const charms = d.shuffle(CHARMS), used: WeaponId[] = [...owned];
  chest.prizes = ([1, 2, 3] as const).map((stars, i) => {
    const wanted = ARMS[n][i], w = used.includes(wanted) ? (Object.keys(WEAPONS) as WeaponId[]).find((k) => WEAPONS[k].stars === stars && !used.includes(k)) : wanted;
    if (w && !(stars < 3 && owned.some((o) => WEAPONS[o].stars > stars))) { used.push(w); return { stars, prize: { weapon: w } }; }
    return { stars, prize: { charm: charms[i] } };
  });
  return { rooms };
}

// ───────── The tutor ─────────

/** The kinds of all years, within each year from the easiest to the hardest: one star asks the front of a year, three stars its end. */
const LADDER = ('add10 larger make10 sub10 three add20 sub20 half times factor add100 sub100 timesplus fracsame div tenths rest add1000 mul1 rect hundredths straight order mixed mul2 div3 '
  + 'reduce percent divisor triangle mean decmul fracadd ratio findx speed fracmul fracdiv circle negadd subst negmul linear negpow collect powers slope polygon median linfun dice system '
  + 'expand parabola rootout factorize quadratic rootadd pythagoras special choose vertex inequality identity cosine sequence dot fracpow log radian sigma derive integral '
  + 'ipower modulus limitsin complex limitinf chain areas product endless').split(' ');

export interface Notes {
  grade: number;
  /** Kind of question → [right at the first try, wrong]. */
  book: Record<string, [number, number]>;
  /** What went wrong comes back after some other questions. */
  due: { kind: string; after: number }[];
  asked: number;
}
export const newNotes = (grade: number): Notes => ({ grade, book: {}, due: [], asked: 0 });

export class Tutor {
  readonly notes: Notes; private d: Dice;
  constructor(notes: Notes, d: Dice) { this.notes = notes; this.d = d; }
  /** The next question. `stars` 1 to 3: how hard. `short` leaves out what needs long sentences or a drawing (for shields). */
  next(stars: 1 | 2 | 3, weak = false, short = false, chest = false): Ask {
    const { notes, d } = this, all = ofGrade(notes.grade).map((k) => k.id).sort((a, b) => LADDER.indexOf(a) - LADDER.indexOf(b)), n = notes.asked++;
    const fits = (k: string): boolean => !short || !['rect', 'triangle', 'circle', 'straight', 'pythagoras', 'speed', 'cosine', 'slope', 'polygon', 'system', 'linfun', 'parabola', 'mean', 'median'].includes(k);
    for (const e of notes.due) e.after--;
    const back = chest ? -1 : notes.due.findIndex((e) => e.after <= 0 && fits(e.kind));
    if (back >= 0) return this.make(notes.due.splice(back, 1)[0].kind, stars);
    if (weak) {
      // The last foe is made of his own slips.
      const slips = all.filter((k) => (notes.book[k]?.[1] ?? 0) > 0 && fits(k) && k !== this.lately[0]).sort((a, b) => notes.book[b][1] - notes.book[a][1]);
      if (slips.length) return this.make(slips[n % Math.min(3, slips.length)], stars);
    }
    // New kinds in their order first, so that he meets them all; later one of those he has seen little, never the two before.
    // One more or less does not count: a kind that shields cannot ask would otherwise fill every other room.
    const count = (k: string): number => (notes.book[k] ? notes.book[k][0] + notes.book[k][1] : 0), part = chest ? 0.4 : 0.67, cut = Math.ceil(all.length * part), able = (stars === 1 ? all.slice(0, cut) : stars === 3 ? all.slice(-cut) : all).filter(fits), rest = able.filter((k) => !this.lately.includes(k)), pool = rest.length ? rest : able.filter((k) => k !== this.lately[0] || able.length < 2), least = Math.min(...pool.map(count)), fresh = pool.filter((k) => count(k) <= least + (least ? 2 : 0));
    return this.make(least ? d.pick(fresh) : stars === 3 ? fresh[fresh.length - 1] : stars === 1 ? fresh[0] : d.pick(fresh), stars);
  }
  private lately: string[] = []; private met = new Set<string>();
  private make(kind: string, stars: number): Ask {
    this.lately = [kind, ...this.lately].slice(0, 2);
    // The same question twice in one climb only when there is no other left.
    for (let i = 0; ; i++) {
      const q = ask(kind, stars, this.d.int(1, 1e9)), id = JSON.stringify([kind, q.lines, q.fig]);
      if (this.met.has(id) && i < 14) continue;
      this.met.add(id);
      return q;
    }
  }
  /** Another question of the same kind, after a mistake. */
  again(q: Ask, stars: number): Ask {
    return this.make(q.kind, stars);
  }
  note(q: Ask, right: boolean, first: boolean): void {
    const b = (this.notes.book[q.kind] ??= [0, 0]);
    if (right && first) b[0]++;
    if (!right) { b[1]++; if (!this.notes.due.some((e) => e.kind === q.kind)) this.notes.due.push({ kind: q.kind, after: 3 }); }
  }
}
