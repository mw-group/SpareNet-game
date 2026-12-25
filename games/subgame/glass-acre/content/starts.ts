// What a new box can begin with (see Shape in starts.ts). The platform keeps this file; it is not part of the built game.

import type { Shapes } from '../starts';

const shapes: Shapes = {
  starts: {
    bed: { base: 84, waves: [[3, 17, 1]], hills: [[34, 168, 34], [-14, 52, 40], [-8, 256, 30]], damp: 6, grass: true },
    meadow: {
      base: 82, waves: [[5, 26, 0.4], [2, 9, 0]], hills: [[30, 186, 36], [-10, 80, 40]], water: 90, grass: true,
      plants: [['apple', 40], ['poppy', 84], ['daisy', 92], ['cornflower', 99], ['poppy', 108], ['buttercup', 70]], grown: 0.7,
    },
    shore: { base: 76, waves: [[4, 20, 0]], slope: { from: 120, fall: 0.62, most: 42 }, water: 92, sand: { from: 92, lean: 0.6 } },
    hills: { base: 92, waves: [[2, 7, 0]], hills: [[-44, 66, 38], [-30, 208, 44]], plants: [['pine', 60]], grown: 0.6 },
    empty: { base: 9999 },
  },
  showpiece: {
    homes: [['cottage', 128], ['lantern', 150], ['bench', 106]],
    plants: [
      ['oak', 20], ['cherry', 256], ['willow', 236], ['cattail', 222], ['iris', 152], ['cattail', 217], ['lily', 186], ['weed', 176], ['weed', 196],
      ['clover', 62], ['poppy', 54], ['fern', 30], ['daisy', 246], ['cornflower', 266], ['mushroom', 10], ['poppy', 272], ['buttercup', 116],
    ],
    grown: 0.98,
  },
};
export default shapes;
