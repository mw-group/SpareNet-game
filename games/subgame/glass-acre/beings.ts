// Who and what can live in the box: plants, things one builds, animals and what each of them wants. Data only.

export interface PlantKind { id: string; sheet: 'plants' | 'trees'; frame: number; /** Height in cells when grown. */ high: number; /** Seconds until grown. */ time: number; /** Moisture it needs; negative: grows only where it is drier than this. */ wet: number; group: 'flower' | 'reed' | 'shade' | 'dry' | 'cold' | 'water' | 'tree' }
const p = (id: string, frame: number, high: number, time: number, wet: number, group: PlantKind['group']): PlantKind => ({ id, sheet: 'plants', frame, high, time, wet, group });
const t = (id: string, frame: number, high: number, wet: number): PlantKind => ({ id, sheet: 'trees', frame, high, time: 45, wet, group: 'tree' });
export const PLANTS: PlantKind[] = [
  p('poppy', 0, 12, 14, 3, 'flower'), p('daisy', 1, 10, 12, 3, 'flower'), p('cornflower', 2, 12, 14, 3, 'flower'), p('buttercup', 3, 10, 12, 3, 'flower'),
  p('fern', 4, 12, 16, 3, 'shade'), p('mushroom', 5, 9, 12, 3, 'shade'), p('heather', 6, 9, 16, 0, 'dry'), p('clover', 7, 8, 10, 3, 'flower'),
  p('cattail', 8, 18, 16, 8, 'reed'), p('iris', 9, 15, 16, 8, 'reed'), p('lily', 10, 15, 16, 0, 'water'), p('weed', 11, 14, 14, 0, 'water'),
  p('cactus', 12, 13, 20, -12, 'dry'), p('dunegrass', 13, 11, 12, 0, 'dry'), p('stonecrop', 14, 6, 14, 0, 'dry'), p('snowdrop', 15, 8, 12, 0, 'cold'),
  t('apple', 0, 40, 3), t('birch', 1, 44, 3), t('oak', 2, 46, 3), t('willow', 3, 42, 6), t('pine', 4, 46, 0), t('palm', 5, 42, 0), t('cherry', 6, 40, 3), t('hazel', 7, 26, 3),
];
export const PLANT = Object.fromEntries(PLANTS.map((k, i) => [k.id, i])) as Record<string, number>;

export interface HomeKind { id: string; frame: number; /** Picture size and the solid body below the roof, in cells. */ size: number; body?: [number, number]; group: 'house' | 'thing' | 'bridge' }
export const HOMES: HomeKind[] = [
  { id: 'cottage', frame: 0, size: 32, body: [22, 20], group: 'house' }, { id: 'stonehut', frame: 1, size: 32, body: [20, 22], group: 'house' },
  { id: 'bluehouse', frame: 2, size: 38, body: [18, 32], group: 'house' }, { id: 'mill', frame: 3, size: 40, body: [16, 34], group: 'house' },
  { id: 'lantern', frame: 4, size: 20, group: 'thing' }, { id: 'birdhouse', frame: 5, size: 22, group: 'thing' }, { id: 'well', frame: 6, size: 20, group: 'thing' }, { id: 'bench', frame: 7, size: 14, group: 'thing' },
  { id: 'bridge', frame: -1, size: 18, group: 'bridge' },
];
export const HOME = Object.fromEntries(HOMES.map((k, i) => [k.id, i])) as Record<string, number>;

/** What the box offers at the moment, counted every two seconds. */
export interface Offer {
  /** The largest joined water: cells, width and depth. */
  pool: number; wide: number; deep: number;
  grass: number; damp: number; earth: number; dry: number; shore: number; snow: number;
  flowers: number; reeds: number; shade: number; lily: number; weed: number; hardy: number;
  trees: number; kinds: Record<string, number>; houses: number; things: Record<string, number>; night: boolean;
}
export type Way = 'walk' | 'hop' | 'wade' | 'crawl' | 'dig' | 'swim' | 'float' | 'bird' | 'insect' | 'glow';
export interface Beast {
  id: string; sheet: string; row: number; way: Way;
  /** Height of the picture in cells; steps in cells a second; how many live here at most. */
  high: number; pace: number; most: number;
  awake?: 'day' | 'night';
  need(o: Offer): boolean;
}
const tree = (o: Offer, ...ids: string[]): number => ids.reduce((n, id) => n + (o.kinds[id] ?? 0), 0);
export const BEASTS: Beast[] = [
  { id: 'ladybird', sheet: 'insects', row: 0, way: 'insect', high: 6, pace: 9, most: 2, awake: 'day', need: (o) => o.flowers >= 3 },
  { id: 'snail', sheet: 'small', row: 0, way: 'crawl', high: 8, pace: 1.2, most: 2, need: (o) => o.damp >= 300 && o.flowers + o.shade >= 2 },
  { id: 'worm', sheet: 'small', row: 1, way: 'dig', high: 8, pace: 1.6, most: 2, need: (o) => o.damp >= 700 },
  { id: 'minnow', sheet: 'swimmers', row: 1, way: 'swim', high: 9, pace: 9, most: 4, need: (o) => o.pool >= 350 },
  { id: 'butterfly', sheet: 'insects', row: 1, way: 'insect', high: 8, pace: 10, most: 3, awake: 'day', need: (o) => o.flowers >= 6 },
  { id: 'dragonfly', sheet: 'insects', row: 3, way: 'insect', high: 7, pace: 18, most: 2, awake: 'day', need: (o) => o.reeds >= 1 && o.pool >= 250 },
  { id: 'frog', sheet: 'beasts2', row: 0, way: 'hop', high: 8, pace: 14, most: 2, need: (o) => o.pool >= 400 && o.reeds >= 2 },
  { id: 'robin', sheet: 'birds', row: 0, way: 'bird', high: 9, pace: 34, most: 2, awake: 'day', need: (o) => o.trees >= 1 && o.flowers >= 2 },
  { id: 'bee', sheet: 'insects', row: 2, way: 'insect', high: 7, pace: 14, most: 3, awake: 'day', need: (o) => o.flowers >= 5 && tree(o, 'apple', 'cherry', 'willow') >= 1 },
  { id: 'mouse', sheet: 'beasts1', row: 1, way: 'walk', high: 8, pace: 13, most: 2, need: (o) => o.houses >= 1 && o.grass >= 20 },
  { id: 'hedgehog', sheet: 'beasts1', row: 0, way: 'walk', high: 8, pace: 5, most: 1, need: (o) => o.grass >= 50 && o.shade + tree(o, 'hazel') + (o.kinds.heather ?? 0) >= 1 },
  { id: 'duck', sheet: 'beasts2', row: 1, way: 'float', high: 9, pace: 6, most: 2, need: (o) => o.wide >= 60 && o.pool >= 500 },
  { id: 'squirrel', sheet: 'beasts1', row: 2, way: 'walk', high: 11, pace: 18, most: 2, awake: 'day', need: (o) => o.trees >= 2 && tree(o, 'oak', 'hazel', 'pine') >= 1 },
  { id: 'newt', sheet: 'swimmers', row: 2, way: 'swim', high: 9, pace: 5, most: 2, need: (o) => o.weed >= 2 && o.pool >= 300 },
  { id: 'goldfish', sheet: 'swimmers', row: 0, way: 'swim', high: 10, pace: 6, most: 2, need: (o) => o.lily >= 1 && o.pool >= 600 },
  { id: 'mole', sheet: 'small', row: 2, way: 'dig', high: 9, pace: 2.6, most: 1, need: (o) => o.earth >= 38 && o.grass >= 15 },
  { id: 'lizard', sheet: 'small', row: 3, way: 'walk', high: 9, pace: 15, most: 2, awake: 'day', need: (o) => o.dry >= 25 && o.hardy >= 1 },
  { id: 'crab', sheet: 'swimmers', row: 3, way: 'walk', high: 8, pace: 6, most: 2, need: (o) => o.shore >= 1 && o.dry >= 12 && o.pool >= 400 },
  { id: 'hare', sheet: 'beasts1', row: 3, way: 'hop', high: 12, pace: 22, most: 2, need: (o) => o.grass >= 110 },
  { id: 'cat', sheet: 'cold', row: 3, way: 'walk', high: 12, pace: 9, most: 1, need: (o) => o.houses >= 1 && (o.things.bench ?? 0) + (o.things.well ?? 0) >= 1 },
  { id: 'heron', sheet: 'birds', row: 2, way: 'wade', high: 20, pace: 4, most: 1, need: (o) => o.reeds >= 4 && o.pool >= 600 },
  { id: 'kingfisher', sheet: 'birds', row: 3, way: 'bird', high: 9, pace: 46, most: 1, awake: 'day', need: (o) => o.pool >= 700 && tree(o, 'willow', 'birch') >= 1 },
  { id: 'turtle', sheet: 'beasts2', row: 2, way: 'crawl', high: 8, pace: 2.4, most: 1, need: (o) => o.pool >= 700 && o.shore >= 1 && o.weed + o.lily >= 1 },
  { id: 'otter', sheet: 'beasts2', row: 3, way: 'walk', high: 11, pace: 13, most: 1, need: (o) => o.pool >= 1300 && o.deep >= 24 && tree(o, 'willow') >= 1 },
  { id: 'firefly', sheet: '', row: 0, way: 'glow', high: 2, pace: 5, most: 9, awake: 'night', need: (o) => o.night && o.grass >= 40 && o.pool >= 200 },
  { id: 'owl', sheet: 'birds', row: 1, way: 'bird', high: 11, pace: 30, most: 1, awake: 'night', need: (o) => o.night && tree(o, 'oak', 'pine') >= 1 },
  { id: 'snowhare', sheet: 'cold', row: 0, way: 'hop', high: 12, pace: 20, most: 2, need: (o) => o.snow >= 60 },
  { id: 'penguin', sheet: 'cold', row: 1, way: 'walk', high: 13, pace: 6, most: 3, need: (o) => o.snow >= 40 && o.pool >= 500 },
  { id: 'fox', sheet: 'cold', row: 2, way: 'walk', high: 13, pace: 14, most: 1, need: (o) => o.snow >= 70 && tree(o, 'pine') >= 2 },
];
export const BEAST = Object.fromEntries(BEASTS.map((b, i) => [b.id, i])) as Record<string, number>;
