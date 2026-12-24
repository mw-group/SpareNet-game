// Echo Lap, the fifteen tracks and the yard. Seconds and best presses are worked out by check.mjs.
import type { Track } from './rules';

const T = (name: string, long: number, bends: [number, number, number][], land: number, pay: number, more: Partial<Track> = {}): Track => ({ name: name, long: long, laps: 3, bends: bends, limit: 0, fine: 0, best: [], land: land, pay: pay, ...more });
export const TRACKS: Track[] = [
  T('river', 660, [[92, 2, 0], [36, 3, 0.2]], 0, 80),
  T('brick', 700, [[70, 3, 0.1], [40, 2, 0.4]], 1, 90, { plates: [{ at: 210, side: 1, key: 0 }], splits: [{ kind: 'gate', at: 392, len: 84, side: -1, key: 0, slow: 0.6 }] }),
  T('market', 720, [[60, 3, 0.6], [44, 4, 0.1]], 1, 105, { plates: [{ at: 170, side: -1, key: 0 }, { at: 170, side: 1, key: 1 }], splits: [{ kind: 'gate', at: 330, len: 70, side: -1, key: 0, slow: 0.6 }, { kind: 'gate', at: 500, len: 100, side: 1, key: 1, slow: 0.6 }] }),
  T('dam', 760, [[80, 1, 0.3], [30, 2, 0]], 0, 120),
  T('orchard', 720, [[74, 3, 0.8], [40, 5, 0]], 2, 135, { pools: [[90, -60], [210, 66], [330, -64], [450, 60], [600, -50]], plates: [{ at: 270, side: -1, key: 0 }], splits: [{ kind: 'gate', at: 490, len: 80, side: 1, key: 0, slow: 0.6 }] }),
  T('yard', 740, [[56, 3, 0.35], [44, 2, 0.8]], 1, 145, { forks: [[110, 90], [330, 90], [550, 90]] }),
  T('tunnel', 720, [[78, 2, 0.5], [30, 5, 0.3]], 3, 150, { tunnels: [[150, 120], [470, 130]], plates: [{ at: 60, side: 1, key: 0 }], splits: [{ kind: 'gate', at: 330, len: 80, side: 1, key: 0, slow: 0.6 }] }),
  T('bridge', 740, [[70, 2, 0.1], [34, 3, 0.6]], 3, 170, { old: true, plates: [{ at: 180, side: -1, key: 0 }, { at: 180, side: 1, key: 0 }], splits: [{ kind: 'bridge', at: 360, len: 130, side: 1, key: 0, slow: 0.52 }] }),
  T('lamps', 720, [[80, 3, 0.2], [30, 4, 0.5]], 4, 175, { dark: true, plates: [{ at: 100, side: 1, key: 9 }, { at: 400, side: -1, key: 9 }], crates: [[150, -50], [185, 60], [222, -10], [290, 70], [450, 40], [486, -60], [530, 10], [640, -70]] }),
  T('salt', 760, [[40, 2, 0.7], [20, 5, 0.1]], 5, 190, { salt: true }),
  T('mill', 740, [[72, 3, 0], [32, 2, 0.45]], 2, 210, { plates: [{ at: 200, side: -1, key: 0 }], splits: [{ kind: 'mill', at: 370, len: 110, side: 1, key: 0, slow: 0.56 }] }),
  T('dock', 740, [[66, 2, 0.9], [40, 4, 0.2]], 3, 220, { plates: [{ at: 190, side: 1, key: 0 }], splits: [{ kind: 'table', at: 380, len: 112, side: -1, key: 0, slow: 0.56 }] }),
  T('doors', 800, [[64, 3, 0.5], [34, 4, 0.8]], 1, 245, { plates: [{ at: 90, side: -1, key: 0 }, { at: 90, side: 1, key: 1 }, { at: 440, side: -1, key: 2 }, { at: 440, side: 1, key: 3 }], splits: [{ kind: 'gate', at: 235, len: 60, side: 1, key: 0, slow: 0.6 }, { kind: 'gate', at: 325, len: 78, side: -1, key: 1, slow: 0.6 }, { kind: 'gate', at: 580, len: 84, side: -1, key: 2, slow: 0.6 }, { kind: 'gate', at: 690, len: 64, side: 1, key: 3, slow: 0.6 }] }),
  T('clouds', 760, [[70, 2, 0.25], [40, 3, 0.7]], 6, 265, { wind: true, plates: [{ at: 230, side: 1, key: 0 }], splits: [{ kind: 'gate', at: 430, len: 80, side: -1, key: 0, slow: 0.6 }] }),
  T('home', 720, [[76, 3, 0.4], [36, 2, 0.1]], 0, 300, { laps: 5, keep: true, pools: [[80, 60], [640, -60]], plates: [{ at: 130, side: -1, key: 0 }, { at: 360, side: -1, key: 1 }, { at: 360, side: 1, key: 1 }], splits: [{ kind: 'gate', at: 260, len: 70, side: 1, key: 0, slow: 0.6 }, { kind: 'bridge', at: 520, len: 96, side: -1, key: 1, slow: 0.58 }] }),
];
/** The endless yard: every lap one car more. */
export const YARD: Track = T('yard7', 640, [[84, 2, 0.15], [40, 3, 0.55]], 0, 0, { laps: 99, pools: [[420, 0]] });
/** Seconds that are enough, seconds of a lovely run, the presses that pay best. */
const FOUND: [number, number, [number, number][]][] = [
  [64.1, 61.7, []],
  [74.3, 71, [[0,0]]],
  [81.4, 79.1, [[0,0]]],
  [70.2, 67.9, []],
  [75.4, 74.4, [[0,0]]],
  [68, 66, []],
  [73.7, 71.7, []],
  [72.8, 70.8, [[0,1],[1,0]]],
  [66.5, 64.7, []],
  [66.4, 64.7, []],
  [66.4, 64.9, [[1,0]]],
  [69.9, 68.4, [[0,0],[1,0]]],
  [83, 81.5, [[0,0],[0,2],[1,1],[1,3]]],
  [73.7, 72.3, [[0,0]]],
  [106.9, 105.2, [[0,0],[0,1],[1,0],[1,2]]],
];
TRACKS.forEach((t, i) => { const f = FOUND[i]; if (f) { t.limit = f[0]; t.fine = f[1]; t.best = f[2]; } });
