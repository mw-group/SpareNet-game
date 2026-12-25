// The twelve roofs. Every number here was tried out with check-levels.mjs.
import type { LevelDef } from '../rules';

const levels: LevelDef[] = [
  // 1: one gutter, umbrellas only.
  {
    money: 150, sources: ['in'], tools: ['umbrella'], growth: 0.25,
    gutters: { in: { corners: '0,1 4,1 4,5 9,5 9,2 13,2', to: 'town' } },
    blocked: ['2,3 plant', '11,5 chimney'],
    rain: ['5 mist/1.4', '5 drop/1.8', '8 mist/0.8, 3 drop/1.4', '9 drop/1.2', '10 mist/0.5, 8 drop/1'],
  },
  // 2: the sponge.
  {
    money: 170, sources: ['in'], tools: ['umbrella', 'sponge'], growth: 0.28,
    gutters: { in: { corners: '0,5 3,5 3,1 7,1 7,5 10,5 10,1 13,1', to: 'town' } },
    blocked: ['1,2 cat', '5,5 chimney', '12,4 plant'],
    rain: ['8 mist/1', '6 drop/1.4', '14 mist/0.45', '10 drop/0.9', '12 mist/0.4, 6 drop/0.8', '16 drop/0.7'],
  },
  // 3: the first gate and the first wheel.
  {
    money: 170, sources: ['in'], tools: ['umbrella', 'sponge'], growth: 0.45,
    gutters: {
      in: { corners: '0,1 2,1', to: 'g' }, long: { corners: '2,1 2,5 6,5 6,1', to: 'out' },
      short: { corners: '2,1 6,1', to: 'out' }, out: { corners: '6,1 9,1 9,5 13,5', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' } }, wheels: ['4,1'], blocked: ['0,4 plant', '12,2 skylight'],
    rain: ['8 mist/0.9', '6 drop/1.3', '10 mist/0.6, 5 drop/1.2', '12 drop/0.9', '18 mist/0.35', '16 drop/0.7', '14 mist/0.35, 12 drop/0.7'],
  },
  // 4: big drops and the stove.
  {
    money: 190, sources: ['in'], tools: ['umbrella', 'sponge', 'stove'], growth: 0.25,
    gutters: { in: { corners: '0,3 2,3 2,1 6,1 6,5 10,5 10,3 13,3', to: 'town' } },
    blocked: ['0,1 chimney', '4,6 chimney', '8,1 chimney', '12,6 chimney'],
    rain: ['8 drop/1.1', '2 big/4, 6 mist/0.6', '14 mist/0.35', '4 big/2.6', '10 drop/0.8, 2 big/2', '20 mist/0.3, 3 big/2.4', '7 big/2'],
  },
  // 5: hail, from two clouds.
  {
    money: 300, sources: ['up', 'down'], tools: ['umbrella', 'sponge', 'stove'], growth: 0.15,
    gutters: {
      up: { corners: '0,0 6,0 6,3', to: 'out' }, down: { corners: '0,6 6,6 6,3', to: 'out' },
      out: { corners: '6,3 9,3 9,1 13,1', to: 'town' },
    },
    blocked: ['0,3 skylight', '3,3 chimney', '10,5 cat', '11,5 skylight'],
    rain: ['6 drop/1.2', '6 drop/1.2 #1, 6 mist/0.6 #0', '5 hail/1.6', '8 drop/0.9, 8 mist/0.6 #1', '6 hail/1.3 #1, 8 mist/0.5', '3 big/2.6, 3 big/2.6 #1 +1.3', '8 hail/1, 8 drop/0.9 #1', '10 hail/0.9, 10 hail/0.9 #1 +0.4'],
  },
  // 6: mud. The wheel road and the long way meet under the last bend.
  {
    money: 200, sources: ['in'], tools: ['umbrella', 'sponge', 'stove'], growth: 0.26,
    gutters: {
      in: { corners: '0,3 3,3', to: 'g' }, long: { corners: '3,3 3,6 9,6 9,3', to: 'out' },
      short: { corners: '3,3 9,3', to: 'out' }, out: { corners: '9,3 9,0 13,0', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' } }, wheels: ['6,3'], blocked: ['1,1 skylight', '12,3 chimney', '12,4 plant', '6,1 cat'],
    rain: ['8 drop/1', '4 mud/2', '16 mist/0.4', '3 big/2.4, 6 drop/0.8', '8 mud/1.3', '6 hail/1.1, 10 mist/0.35', '6 mud/1.2, 4 big/2', '20 drop/0.55', '10 mud/0.9, 10 hail/0.8'],
  },
  // 7: the fan, on a long spiral.
  {
    money: 200, sources: ['in'], tools: ['umbrella', 'sponge', 'fan'], growth: 0.13,
    gutters: { in: { corners: '0,0 12,0 12,6 2,6 2,3 9,3', to: 'town' } },
    blocked: ['0,2 skylight', '0,3 chimney', '10,4 cat'],
    rain: ['10 mist/0.7', '10 drop/0.9', '3 big/2.6, 8 mist/0.4', '16 drop/0.6', '30 mist/0.25', '8 mud/1.1', '6 big/1.8', '10 hail/0.8, 10 drop/0.6', '6 big/1.6, 10 mud/0.9'],
  },
  // 8: two clouds, then one gate for both.
  {
    money: 240, sources: ['up', 'down'], tools: ['umbrella', 'sponge', 'stove', 'fan'], growth: 0.15,
    gutters: {
      up: { corners: '0,0 4,0 4,3', to: 'in' }, down: { corners: '0,6 4,6 4,3', to: 'in' }, in: { corners: '4,3 6,3', to: 'g' },
      long: { corners: '6,3 6,0 11,0 11,3', to: 'out' }, short: { corners: '6,3 11,3', to: 'out' }, out: { corners: '11,3 13,3 13,5', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' } }, wheels: ['7,3', '10,3'], blocked: ['0,3 chimney', '1,3 plant', '13,0 skylight', '6,6 chimney'],
    rain: ['8 drop/1', '8 drop/1 #1, 8 mist/0.6', '4 mud/1.6, 4 mud/1.6 #1', '20 mist/0.3, 10 mist/0.5 #1', '4 big/2.2, 6 hail/1 #1', '10 hail/0.8, 10 drop/0.8 #1', '8 mud/1, 4 big/2 #1', '24 drop/0.45', '8 big/1.6, 12 hail/0.7 #1'],
  },
  // 9: the first storm drop.
  {
    money: 220, sources: ['in'], tools: ['umbrella', 'sponge', 'stove', 'fan'], growth: 0.32,
    gutters: {
      in: { corners: '0,1 2,1', to: 'g' }, long: { corners: '2,1 2,5 5,5 5,3 8,3 8,1', to: 'out' },
      short: { corners: '2,1 8,1', to: 'out' }, out: { corners: '8,1 11,1 11,5 13,5', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' } }, wheels: ['5,1'], blocked: ['0,4 plant', '13,2 skylight', '8,6 cat'],
    rain: ['10 mist/0.7', '10 drop/0.9', '4 big/2.2', '8 mud/1.1, 10 mist/0.35', '12 hail/0.8', '6 big/1.6, 10 drop/0.6', '30 mist/0.22, 8 mud/0.9', '14 hail/0.6, 4 big/1.6', '1 storm/2, 12 drop/0.8, 10 mist/0.4'],
  },
  // 10: two gates, one after the other.
  {
    money: 240, sources: ['in'], tools: ['umbrella', 'sponge', 'stove', 'fan'], growth: 0.3,
    gutters: {
      in: { corners: '0,0 1,0', to: 'g' }, long: { corners: '1,0 1,3 5,3 5,0', to: 'mid' }, short: { corners: '1,0 5,0', to: 'mid' },
      mid: { corners: '5,0 7,0', to: 'h' }, long2: { corners: '7,0 7,5 11,5 11,0', to: 'out' }, short2: { corners: '7,0 11,0', to: 'out' },
      out: { corners: '11,0 13,0 13,5', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' }, h: { a: 'long2', b: 'short2' } }, wheels: ['3,0', '9,0'], blocked: ['0,5 skylight', '3,5 cat', '4,5 plant'],
    rain: ['10 drop/0.9', '20 mist/0.35', '6 mud/1.3, 6 drop/0.8', '5 big/2', '14 hail/0.7', '10 mud/0.8, 14 mist/0.3', '8 big/1.5', '24 drop/0.4, 8 hail/0.7', '10 big/1.2, 10 mud/0.7', '1 storm/2, 20 hail/0.6'],
  },
  // 11: one cloud has a wheel, the other one does not.
  {
    money: 270, sources: ['up', 'down'], tools: ['umbrella', 'sponge', 'stove', 'fan'], growth: 0.36,
    gutters: {
      up: { corners: '0,1 2,1', to: 'g' }, long: { corners: '2,1 2,3 5,3 5,1', to: 'mid' }, short: { corners: '2,1 5,1', to: 'mid' },
      mid: { corners: '5,1 8,1 8,3', to: 'out' }, down: { corners: '0,5 8,5 8,3', to: 'out' }, out: { corners: '8,3 12,3 12,5', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' } }, wheels: ['4,1'], blocked: ['0,3 chimney', '10,1 chimney', '11,1 skylight', '10,5 plant'],
    rain: ['8 drop/1, 8 mist/0.8 #1', '8 mud/1.2 #1', '8 hail/1, 8 drop/0.9 #1', '4 big/2, 14 mist/0.4 #1', '10 mud/0.9, 8 hail/0.9 #1', '30 mist/0.22, 20 mist/0.3 #1', '6 big/1.6, 6 big/1.6 #1', '14 hail/0.6, 12 mud/0.7 #1', '24 drop/0.4, 6 big/1.5 #1', '1 storm/2, 12 hail/0.7, 16 drop/0.6 #1'],
  },
  // 12: everything.
  {
    money: 260, sources: ['in'], tools: ['umbrella', 'sponge', 'stove', 'fan'], growth: 0.17,
    gutters: {
      in: { corners: '0,3 2,3', to: 'g' }, long: { corners: '2,3 2,0 7,0 7,3', to: 'h' }, short: { corners: '2,3 7,3', to: 'h' },
      long2: { corners: '7,3 7,6 11,6 11,3', to: 'out' }, short2: { corners: '7,3 11,3', to: 'out' }, out: { corners: '11,3 11,0 13,0', to: 'town' },
    },
    gates: { g: { a: 'long', b: 'short' }, h: { a: 'long2', b: 'short2' } }, wheels: ['5,3', '9,3'], blocked: ['0,0 chimney', '0,6 skylight', '4,6 cat', '13,4 plant'],
    rain: ['12 drop/0.8', '6 mud/1.2, 12 mist/0.4', '5 big/1.8', '14 hail/0.7', '36 mist/0.2', '10 mud/0.8, 5 big/1.5', '1 storm/2, 8 drop/0.8', '24 hail/0.45', '10 big/1.2, 12 mud/0.7', '40 drop/0.28', '14 hail/0.6, 10 big/1', '1 storm/8, 20 mist/0.3, 1 storm/2, 14 mud/0.6'],
  },
];

export default levels;

/**
 * Seconds until the last drop has left its cloud when every shower is called the moment it can be: no roof is over before that.
 * The game runs up to three times as fast; half of what is left is asked for.
 */
const soonest = (l: LevelDef): number => l.rain.reduce((sum, text) => {
  const clock: Record<string, number> = {};
  let last = 0;
  for (const part of text.split(',')) {
    const [, n, every, source = '0', wait = '0'] = /(\d+)\s+\w+\/([\d.]+)(?:\s+#(\d))?(?:\s+\+([\d.]+))?/.exec(part)!;
    const from = (clock[source] ?? 0) + Number(wait);
    last = Math.max(last, from + (Number(n) - 1) * Number(every));
    clock[source] = from + Number(n) * Number(every);
  }
  return sum + last;
}, 0);
// A dry town is worth 20 times ten times the number of the roof. The platform adds up the best of all roofs.
export const limits = levels.map((l, i) => ({ score: 200 * (i + 1), seconds: Math.floor(soonest(l) / 6), rank: 'sum' }));
export const batch = 1;
