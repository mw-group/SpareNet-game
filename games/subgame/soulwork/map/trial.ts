// A small yard to try the ground, the walk and the camera in. Not part of the game.
//
// Flat ground 24 x 24 at height 0, open to the east: there one falls 6 m onto a ledge, further out into nothing.
// A slope leads north up to a terrace at 4 m, a ladder leads from the ledge back up to the yard, a door in the
// west room opens only from inside, and a lift goes from the terrace down to the ledge.
import type { Area } from '../types';

export const TRIAL: Area = {
  id: 'trial', next: [],
  floors: [
    { p: [[-12, -12, 0], [12, -12, 0], [12, 12, 0], [-12, 12, 0]], look: 'stone' },
    { p: [[-3, 12, 0], [3, 12, 0], [3, 19, 4], [-3, 19, 4]], look: 'stone' },
    { p: [[-8, 19, 4], [16, 19, 4], [16, 29, 4], [-8, 29, 4]], look: 'stone' },
    { p: [[10, -8, -6], [26, -8, -6], [26, 18, -6], [10, 18, -6]], look: 'rock', thick: 1 },
    { p: [[-24, -6, 0], [-12, -6, 0], [-12, 6, 0], [-24, 6, 0]], look: 'wood' },
    // A crooked piece, so that not everything is square.
    { p: [[-12, -12, 0], [-3, -20, 0], [6, -18, 0], [12, -12, 0]], look: 'earth' },
  ],
  walls: [
    { a: [-12, 12], b: [-3, 12], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [3, 12], b: [12, 12], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-12, -12], b: [-12, -1.2], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-12, 1.2], b: [-12, 12], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-12, -1.2], b: [-12, 1.2], y0: 0, y1: 2.6, t: 0.2, look: 'door', door: 'trial-door' },
    { a: [-12, -1.2], b: [-12, 1.2], y0: 2.6, y1: 4, t: 0.4, look: 'wall' },
    { a: [-24, -6], b: [-12, -6], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-24, 6], b: [-12, 6], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-24, -6], b: [-24, 6], y0: 0, y1: 4, t: 0.4, look: 'wall' },
    { a: [-12, -12], b: [-3, -20], y0: 0, y1: 3, t: 0.6, look: 'rock' },
    { a: [-3, -20], b: [6, -18], y0: 0, y1: 3, t: 0.6, look: 'rock' },
    { a: [6, -18], b: [12, -12], y0: 0, y1: 3, t: 0.6, look: 'rock' },
    { a: [-3, 12], b: [-3, 19], y0: 0, y1: 5, t: 0.3, look: 'rail' },
    { a: [3, 12], b: [3, 19], y0: 0, y1: 5, t: 0.3, look: 'rail' },
  ],
  rests: [{ id: 'trial-lamp', at: [-6, 0, -6], yaw: 45 }],
  foes: [], items: [], people: [],
  doors: [{ id: 'trial-door', at: [-12, 0, 0], yaw: 90, wide: 2.4, side: [-14, 0, 0] }],
  links: [
    { id: 'trial-ladder', kind: 'ladder', low: [12.6, -6, 5], high: [11.4, 0, 5], yaw: 270 },
    { id: 'trial-lift', kind: 'lift', low: [18, -6, 16], high: [15, 4, 24], yaw: 0, first: 'high', needs: 1 },
  ],
  rooms: [{ id: 'trial-room', boss: '', p: [[-8, 19], [16, 19], [16, 29], [-8, 29]], y0: 3, y1: 12, mist: [{ a: [-3, 19], b: [3, 19], y0: 4, y1: 8 }] }],
  props: [], lamps: [{ at: [-6, 1.6, -6], radius: 9 }],
  sights: [{ from: [14, 5.6, 19.3], to: [20, -5, 0], what: 'the ledge from the terrace' }],
};
