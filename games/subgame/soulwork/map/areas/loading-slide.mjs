// While there is no street, nobody comes down its slide, and the foundry could not be reached at all. Then its second slide is in use, the
// one the slag goes back on: from the head of the lift, before the pillar's east door, along a loading way and down to the shelf where the
// other one ends too. The last three metres are a drop, so whoever has gone down comes back by the lift. Only make-areas.mjs calls this, and
// only without the street: with it not a word of the map is different.
import { area } from '../build.mjs';

/** Adds it behind everything the foundry has, so that no floor changes its number. */
export function loadingSlide(foundry) {
  const t = area('foundry'), { pad, slope, low, rail, block } = t, BOARDS = { thick: 0.5 };
  // The low wall round the head of the lift opens towards the north.
  const i = foundry.walls.findIndex((w) => w.look === 'low' && w.a[1] === 8 && w.b[1] === 8 && w.a[0] === 35 && w.b[0] === 46 && w.y0 === 24);
  if (i < 0) throw new Error('the low wall north of the lift is not where it was');
  foundry.walls[i] = { ...foundry.walls[i], b: [41.8, 8] };
  // The way: boards on piers that go down into the dark, and at its end the mouth, with everything below it in sight.
  pad(42, 8, 46, 50, 24, 'planks', BOARDS); pad(42, 50, 46, 54, 24, 'planks', BOARDS); low(41.8, 8, 41.8, 54.2, 24); low(46.2, 8, 46.2, 49.6, 24); low(41.8, 54.2, 46, 54.2, 24);
  slope(46, 50, 78, 54, 11.2, 24, 'w', 'slide', { thick: 0.6 }); rail(46, 49.8, 77.4, 49.8, 24, 11.44, 'low'); rail(46, 54.2, 77.4, 54.2, 24, 11.44, 'low');
  for (const z of [20, 36, 51]) block(43, z, 45, z + 2, -90, 113.4, 'pillar');
  for (const x of [56, 67]) block(x, 51, x + 2, 53, -90, 90 + 11.2 + (78 - x - 2) * 0.4 - 0.7, 'pillar');
  // What has been pushed over the edge has worn two bright grooves into boards and slide, all in one direction.
  for (const z of [51.1, 52.6]) { pad(43.2, z, 46, z + 0.3, 24.02, 'lead', { thick: 0.04 }); slope(46, z, 77.9, z + 0.3, 11.26, 24.02, 'w', 'lead', { thick: 0.04 }); }
  // Two lumps that nobody has pushed.
  block(42.3, 44.6, 43.3, 45.8, 24, 0.7, 'lead'); block(42.4, 46.4, 43.2, 47.2, 24, 0.5, 'lead');
  t.sight([45, 25.7, 52], [77.2, 12.6, 52], 'the hole the loading slide ends in, from its mouth');
  for (const key of ['floors', 'walls', 'sights']) foundry[key].push(...t.data[key]);
}
