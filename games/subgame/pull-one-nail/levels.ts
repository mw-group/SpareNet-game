// Pull One Nail, the 23 pictures. `needs`: the smallest groups of nails whose loss lets the picture fall, with a
// to d for the nails from the left. `begun`: steps that already hang there and cannot be undone.
// `own`: the rope comes from the player's own spool.
import type { Task } from './rules';

export interface Level extends Task { id: string; short: number; begun: string; own: boolean; guest: string; way: string }

const L = (id: string, nails: number, needs: string, way: string, guest: string, begun = '', own = false): Level => ({
  id: id, nails: nails, needs: needs.split(' ').map((g) => [...g].reduce((m, c) => m | 1 << (c.charCodeAt(0) - 97), 0)),
  short: way.length, begun: begun, own: own, guest: guest, way: way,
});

/** `way` is one shortest winding, for the checks and for grandfather. */
export const LEVELS: Level[] = [
  L('key', 1, 'a', 'a', 'landlady'),
  L('leaf', 2, 'ab', 'ab', 'grandma'),
  L('stamp', 2, 'a', 'a', 'girl'),
  L('bowls', 3, 'abc', 'abc', 'grandma'),
  L('sweets', 4, 'abcd', 'abcd', 'girl'),
  L('frog', 2, 'a b', 'abAB', 'grandpa', 'abA'),
  L('cat', 2, 'a b', 'abAB', 'neighbour'),
  L('trees', 3, 'ab ac', 'abcBC', 'carpenter'),
  L('umbrella', 3, 'a b', 'abAB', 'pianist'),
  L('lighthouse', 4, 'abd acd', 'abcBCd', 'landlady'),
  L('chairs', 3, 'ab ac bc', 'abcABC', 'carpenter'),
  L('boat', 3, 'b ac', 'abAcBC', 'girl'),
  L('kite', 4, 'bc ad', 'abcAdCBD', 'grandpa', 'abcA'),
  L('table', 4, 'abc abd acd', 'abcdBCD', 'neighbour'),
  L('fishbowl', 4, 'bd acd', 'abAcBCd', 'neighbour'),
  L('stairs', 4, 'abd acd bcd', 'abcABCd', 'landlady'),
  L('mittens', 4, 'ac abd', 'abcBdCD', 'pianist'),
  L('train', 4, 'ac bc bd', 'abAcBdCD', 'girl', 'abA'),
  L('dinner', 4, 'abc abd acd bcd', 'abcdABCD', 'grandma', '', true),
  L('crossroads', 4, 'ab cd', 'abcdBADC', 'carpenter'),
  L('washing', 4, 'b acd', 'abAcdBDC', 'pianist'),
  L('door', 3, 'a b c', 'abABcbaBAC', 'grandma', '', true),
  L('family', 4, 'a b c d', 'abABcdCDbaBAdcDC', 'grandpa', '', true),
];
/** Lengths given beyond the shortest winding: what is not used goes on the spool. */
export const SPARE = 3;
