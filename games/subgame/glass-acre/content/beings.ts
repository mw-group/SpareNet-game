// Who and what can live in the box: plants, things one builds, animals and what each of them wants (see beings.ts for
// the meaning of every number). The platform keeps this file; it is not part of the built game.

import type { Beast, Beings, HomeKind, PlantKind } from '../beings';

const p = (id: string, frame: number, high: number, time: number, wet: number, group: PlantKind['group']): PlantKind => ({ id, sheet: 'plants', frame, high, time, wet, group });
const t = (id: string, frame: number, high: number, wet: number): PlantKind => ({ id, sheet: 'trees', frame, high, time: 45, wet, group: 'tree' });
const plants: PlantKind[] = [
  p('poppy', 0, 12, 14, 3, 'flower'), p('daisy', 1, 10, 12, 3, 'flower'), p('cornflower', 2, 12, 14, 3, 'flower'), p('buttercup', 3, 10, 12, 3, 'flower'),
  p('fern', 4, 12, 16, 3, 'shade'), p('mushroom', 5, 9, 12, 3, 'shade'), p('heather', 6, 9, 16, 0, 'dry'), p('clover', 7, 8, 10, 3, 'flower'),
  p('cattail', 8, 18, 16, 8, 'reed'), p('iris', 9, 15, 16, 8, 'reed'), p('lily', 10, 15, 16, 0, 'water'), p('weed', 11, 14, 14, 0, 'water'),
  p('cactus', 12, 13, 20, -12, 'dry'), p('dunegrass', 13, 11, 12, 0, 'dry'), p('stonecrop', 14, 6, 14, 0, 'dry'), p('snowdrop', 15, 8, 12, 0, 'cold'),
  t('apple', 0, 40, 3), t('birch', 1, 44, 3), t('oak', 2, 46, 3), t('willow', 3, 42, 6), t('pine', 4, 46, 0), t('palm', 5, 42, 0), t('cherry', 6, 40, 3), t('hazel', 7, 26, 3),
];

const homes: HomeKind[] = [
  { id: 'cottage', frame: 0, size: 32, body: [22, 20], group: 'house' }, { id: 'stonehut', frame: 1, size: 32, body: [20, 22], group: 'house' },
  { id: 'bluehouse', frame: 2, size: 38, body: [18, 32], group: 'house' }, { id: 'mill', frame: 3, size: 40, body: [16, 34], group: 'house' },
  { id: 'lantern', frame: 4, size: 20, group: 'thing' }, { id: 'birdhouse', frame: 5, size: 22, group: 'thing' }, { id: 'well', frame: 6, size: 20, group: 'thing' }, { id: 'bench', frame: 7, size: 14, group: 'thing' },
  { id: 'bridge', frame: -1, size: 18, group: 'bridge' },
];

const beasts: Beast[] = [
  { id: 'ladybird', sheet: 'insects', row: 0, way: 'insect', high: 6, pace: 9, most: 2, awake: 'day', needs: [['flowers', 3]] },
  { id: 'snail', sheet: 'small', row: 0, way: 'crawl', high: 8, pace: 1.2, most: 2, needs: [['damp', 300], ['flowers shade', 2]] },
  { id: 'worm', sheet: 'small', row: 1, way: 'dig', high: 8, pace: 1.6, most: 2, needs: [['damp', 700]] },
  { id: 'minnow', sheet: 'swimmers', row: 1, way: 'swim', high: 9, pace: 9, most: 4, needs: [['pool', 350]] },
  { id: 'butterfly', sheet: 'insects', row: 1, way: 'insect', high: 8, pace: 10, most: 3, awake: 'day', needs: [['flowers', 6]] },
  { id: 'dragonfly', sheet: 'insects', row: 3, way: 'insect', high: 7, pace: 18, most: 2, awake: 'day', needs: [['reeds', 1], ['pool', 250]] },
  { id: 'frog', sheet: 'beasts2', row: 0, way: 'hop', high: 8, pace: 14, most: 2, needs: [['pool', 400], ['reeds', 2]] },
  { id: 'robin', sheet: 'birds', row: 0, way: 'bird', high: 9, pace: 34, most: 2, awake: 'day', needs: [['trees', 1], ['flowers', 2]] },
  { id: 'bee', sheet: 'insects', row: 2, way: 'insect', high: 7, pace: 14, most: 3, awake: 'day', needs: [['flowers', 5], ['apple cherry willow', 1]] },
  { id: 'mouse', sheet: 'beasts1', row: 1, way: 'walk', high: 8, pace: 13, most: 2, needs: [['houses', 1], ['grass', 20]] },
  { id: 'hedgehog', sheet: 'beasts1', row: 0, way: 'walk', high: 8, pace: 5, most: 1, needs: [['grass', 50], ['shade hazel heather', 1]] },
  { id: 'duck', sheet: 'beasts2', row: 1, way: 'float', high: 9, pace: 6, most: 2, needs: [['wide', 60], ['pool', 500]] },
  { id: 'squirrel', sheet: 'beasts1', row: 2, way: 'walk', high: 11, pace: 18, most: 2, awake: 'day', needs: [['trees', 2], ['oak hazel pine', 1]] },
  { id: 'newt', sheet: 'swimmers', row: 2, way: 'swim', high: 9, pace: 5, most: 2, needs: [['weed', 2], ['pool', 300]] },
  { id: 'goldfish', sheet: 'swimmers', row: 0, way: 'swim', high: 10, pace: 6, most: 2, needs: [['lily', 1], ['pool', 600]] },
  { id: 'mole', sheet: 'small', row: 2, way: 'dig', high: 9, pace: 2.6, most: 1, needs: [['earth', 38], ['grass', 15]] },
  { id: 'lizard', sheet: 'small', row: 3, way: 'walk', high: 9, pace: 15, most: 2, awake: 'day', needs: [['dry', 25], ['hardy', 1]] },
  { id: 'crab', sheet: 'swimmers', row: 3, way: 'walk', high: 8, pace: 6, most: 2, needs: [['shore', 1], ['dry', 12], ['pool', 400]] },
  { id: 'hare', sheet: 'beasts1', row: 3, way: 'hop', high: 12, pace: 22, most: 2, needs: [['grass', 110]] },
  { id: 'cat', sheet: 'cold', row: 3, way: 'walk', high: 12, pace: 9, most: 1, needs: [['houses', 1], ['bench well', 1]] },
  { id: 'heron', sheet: 'birds', row: 2, way: 'wade', high: 20, pace: 4, most: 1, needs: [['reeds', 4], ['pool', 600]] },
  { id: 'kingfisher', sheet: 'birds', row: 3, way: 'bird', high: 9, pace: 46, most: 1, awake: 'day', needs: [['pool', 700], ['willow birch', 1]] },
  { id: 'turtle', sheet: 'beasts2', row: 2, way: 'crawl', high: 8, pace: 2.4, most: 1, needs: [['pool', 700], ['shore', 1], ['weed lily', 1]] },
  { id: 'otter', sheet: 'beasts2', row: 3, way: 'walk', high: 11, pace: 13, most: 1, needs: [['pool', 1300], ['deep', 24], ['willow', 1]] },
  { id: 'firefly', sheet: '', row: 0, way: 'glow', high: 2, pace: 5, most: 9, awake: 'night', needs: [['night', 1], ['grass', 40], ['pool', 200]] },
  { id: 'owl', sheet: 'birds', row: 1, way: 'bird', high: 11, pace: 30, most: 1, awake: 'night', needs: [['night', 1], ['oak pine', 1]] },
  { id: 'snowhare', sheet: 'cold', row: 0, way: 'hop', high: 12, pace: 20, most: 2, needs: [['snow', 60]] },
  { id: 'penguin', sheet: 'cold', row: 1, way: 'walk', high: 13, pace: 6, most: 3, needs: [['snow', 40], ['pool', 500]] },
  { id: 'fox', sheet: 'cold', row: 2, way: 'walk', high: 13, pace: 14, most: 1, needs: [['snow', 70], ['pine', 2]] },
];

const beings: Beings = { plants, homes, beasts };
export default beings;
