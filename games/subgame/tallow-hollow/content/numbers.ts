// The Last Night of Tallow Hollow, the numbers of guns and the dead, kept on the platform and not in the game.

import type { Numbers } from '../rules';

const numbers: Numbers = {
  guns: {
    pistol: { damage: 24, pellets: 1, spread: 0.004, clip: 10, wait: 0.26, reload: 1.15, range: 60, most: 80 },
    coach: { damage: 12, pellets: 9, spread: 0.055, clip: 4, wait: 0.75, reload: 1.7, range: 22, most: 32 },
    // The arc lamp has no clip: it drinks from one tank, `damage` per second.
    arc: { damage: 85, pellets: 1, spread: 0, clip: 0, wait: 0, reload: 0, range: 10, most: 200 },
  },
  foes: {
    walker: { hp: 62, speed: 1.35, hurt: 12, reach: 1.25, radius: 0.36, height: 1.8, wind: 0.5, rest: 0.9, wax: 0 },
    drip: { hp: 40, speed: 3.5, hurt: 8, reach: 1.2, radius: 0.32, height: 1.6, wind: 0.32, rest: 0.8, wax: 0 },
    wick: { hp: 46, speed: 2, hurt: 34, reach: 1.9, radius: 0.36, height: 1.8, wind: 0.95, rest: 1, wax: 0 },
    crust: { hp: 120, speed: 1.05, hurt: 22, reach: 1.45, radius: 0.5, height: 2, wind: 0.65, rest: 1.1, wax: 90 },
    chandler: { hp: 1150, speed: 1.6, hurt: 28, reach: 2.4, radius: 0.95, height: 3.6, wind: 0.8, rest: 1.2, wax: 260 },
  },
};
export default numbers;
