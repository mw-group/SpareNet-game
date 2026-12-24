// Ringpond: the five ponds, the frogs and the pictures of the album. Numbers only, nothing is drawn here.
// A pond is 100 wide and 140 high, 0,0 is its lower left corner. A beat is one second, a round four beats.

export type FrogId = 'bean' | 'ripple' | 'hush' | 'plump' | 'dew' | 'moss' | 'bell' | 'hill' | 'twice' | 'late' | 'parasol' | 'monk' | 'drum' | 'moon';
export interface FrogKind {
  /** Half notes above the lowest frog of the pond. */
  tone: number;
  /** The half beat it is used to; before the temple pond nobody can change it. */
  beat: number;
  speed?: number; life?: number; every?: number; weight?: number; knocks?: number; half?: boolean;
}
export const SPEED = 20, LIFE = 4, ROUND = 4, WINDOW = 0.3, REST = 2;
/** In the order in which they look out of the grass. */
export const FROGS: Record<FrogId, FrogKind> = {
  bean: { beat: 0, tone: 12 }, ripple: { beat: 0, tone: 16 }, hush: { beat: 1, tone: 19 }, plump: { beat: 4, tone: 7 }, dew: { beat: 4, tone: 24 }, moss: { beat: 2, tone: 9 },
  twice: { beat: 2, tone: 21, knocks: 2 }, late: { beat: 0, tone: 4, speed: 14, life: 5 },
  bell: { beat: 5, tone: 28 }, hill: { beat: 6, tone: 14 },
  parasol: { beat: 0, tone: 26, half: true }, monk: { beat: 2, tone: 2, every: 8, weight: 2 },
  drum: { beat: 0, tone: -8, life: 6 }, moon: { beat: 4, tone: -5, life: 6 },
};
/** What the next frog costs, by how many sit in the pond already. */
export const PRICES = [15, 30, 60, 110, 200, 340, 560, 900, 1300, 1800, 2500, 3400, 4600, 6200];

export interface Bud { x: number; y: number; lily?: boolean; walks?: boolean }
export type Sign = 'hand' | 'two' | 'nohand' | 'three' | 'wheel' | 'beat3' | 'trio' | 'round' | 'neat' | 'lilies' | 'mirror' | 'cloud' | 'shore' | 'beat10';
export interface Pond {
  id: string;
  buds: Bud[];
  /** How many frogs find room. */
  most: number;
  frogs: FrogId[];
  signs: Sign[];
  moving?: 'wheel' | 'leaf' | 'cloud' | 'walk';
  /** Prices are multiplied by this. */
  dear: number;
}
const FIRST: FrogId[] = ['bean', 'ripple', 'hush', 'plump', 'dew', 'moss'];
export const PONDS: Pond[] = [
  { id: 'yard', most: 6, dear: 1.2, frogs: FIRST, signs: ['hand', 'two', 'nohand'],
    buds: [{ x: 30, y: 92 }, { x: 72, y: 84 }, { x: 47, y: 44 }] },
  { id: 'mill', most: 8, dear: 1, frogs: ['bean', 'ripple', 'twice', 'hush', 'late', 'plump', 'dew', 'moss', 'bell', 'hill'], signs: ['three', 'wheel', 'beat3'], moving: 'wheel',
    buds: [{ x: 24, y: 104 }, { x: 74, y: 108 }, { x: 52, y: 74 }, { x: 22, y: 42 }, { x: 78, y: 40 }] },
  { id: 'temple', most: 10, dear: 0.65, frogs: ['bean', 'ripple', 'twice', 'parasol', 'hush', 'late', 'plump', 'dew', 'moss', 'bell', 'hill'], signs: ['trio', 'round', 'neat'], moving: 'leaf',
    buds: [{ x: 50, y: 112 }, { x: 20, y: 92 }, { x: 80, y: 94 }, { x: 50, y: 72 }, { x: 18, y: 50 }, { x: 80, y: 48 }, { x: 48, y: 28 }] },
  { id: 'mirror', most: 12, dear: 0.5, frogs: ['bean', 'ripple', 'monk', 'twice', 'hush', 'late', 'parasol', 'plump', 'dew', 'moss', 'bell', 'hill'], signs: ['lilies', 'mirror', 'cloud'], moving: 'cloud',
    buds: [{ x: 50, y: 118, lily: true }, { x: 22, y: 106 }, { x: 78, y: 106 }, { x: 34, y: 80 }, { x: 66, y: 80 }, { x: 16, y: 56, lily: true }, { x: 84, y: 56, lily: true }, { x: 34, y: 32 }, { x: 66, y: 32 }] },
  { id: 'moon', most: 14, dear: 0.4, frogs: ['bean', 'drum', 'ripple', 'twice', 'monk', 'hush', 'late', 'parasol', 'moon', 'plump', 'dew', 'moss', 'bell', 'hill'], signs: ['shore', 'round', 'beat10'], moving: 'walk',
    buds: [{ x: 28, y: 122 }, { x: 70, y: 120 }, { x: 14, y: 98 }, { x: 48, y: 100, walks: true }, { x: 86, y: 94 }, { x: 32, y: 76 }, { x: 68, y: 74, walks: true }, { x: 14, y: 52 }, { x: 50, y: 52 }, { x: 86, y: 50 }, { x: 32, y: 26, walks: true }, { x: 70, y: 24 }] },
];

/** The twenty pages of the album, in the order they stand in it. */
export type Page = Sign | 'beat5' | 'four' | 'five' | 'pair' | 'slowmeets' | 'fullbeat';
export const PAGES: Page[] = ['hand', 'two', 'nohand', 'three', 'wheel', 'beat3', 'pair', 'trio', 'round', 'neat', 'slowmeets', 'four', 'beat5', 'cloud', 'lilies', 'mirror', 'five', 'shore', 'beat10', 'fullbeat'];
