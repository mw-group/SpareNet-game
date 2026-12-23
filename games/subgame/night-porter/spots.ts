// Seven Keys Till Dawn, everything a hand can be laid on: where it is, how it should be, what can be wrong with it.

import { GUESTS, inRoom, ROOMS, STOREY, WAYS } from './plan';

/**
 * switch: goes to and fro between two states at every touch (doors, lamps, wardrobes).
 * mend:   can only be touched while it is wrong; one touch puts it right (beds, pictures, chairs).
 * ask:    is only there while something happens; the house rules know the right answer (knocking, shoes, guests).
 * plain:  always there and never wrong (the bell, the lift, the bedside tables).
 */
export type Sort = 'switch' | 'mend' | 'ask' | 'plain';
export interface Place { x: number; y: number; z: number; ry: number; room: string }
export interface Spot extends Place {
  id: string; kind: string; sort: Sort;
  /** How it should be; '' for what should not be there at all. */
  right: string;
  /** The ways in which it can be wrong. */
  wrong: string[];
  /** Where it stands when it is wrong in that way. */
  off: Record<string, Place>;
  /** The ground it takes. */
  size?: [number, number];
}
export const SPOTS: Spot[] = [];
type Off = Record<string, { x: number; z: number; ry: number; room?: string }>;
/** x counts from the west end of the storey. */
function add(id: string, kind: string, sort: Sort, room: string, [x, y, z, ry]: [number, number, number, number], right = '', wrong: string[] = [], more: { size?: [number, number]; off?: Off } = {}): void {
  const off: Record<string, Place> = {};
  for (const [k, o] of Object.entries(more.off ?? {})) { const r = o.room ?? room; off[k] = { x: o.x + ROOMS[r].storey * STOREY, y: y, z: o.z, ry: o.ry, room: r }; }
  SPOTS.push({ id: id, kind: kind, sort: sort, room: room, x: x + ROOMS[room].storey * STOREY, y: y, z: z, ry: ry, right: right, wrong: wrong, off: off, size: more.size });
}

for (const w of WAYS) if (w.kind === 'door') add(w.id, 'door', 'switch', w.a, [w.x - w.storey * STOREY + 0.5, 1.1, w.z, 0], 'shut', ['open']);

// ── guest rooms ──
for (const r of GUESTS) {
  const s = ROOMS[r].storey * STOREY, at = (x: number, z: number, ry: number): { x: number; z: number; ry: number } => { const p = inRoom(r, x, z, ry); return { ...p, x: p.x - s }; };
  const put = (kind: string, sort: Sort, x: number, y: number, z: number, ry: number, right: string, wrong: string[], more: { size?: [number, number]; off?: Off } = {}): void => { const p = at(x, z, ry); add(kind + r, kind, sort, r, [p.x, y, p.z, p.ry], right, wrong, more); };
  put('bed', 'mend', 1.12, 0.6, 1.35, 90, 'made', ['used'], { size: [1, 2.05] });
  put('nightlamp', 'switch', 0.36, 0.85, 2.5, 90, 'off', ['on']);
  put('table', 'plain', 0.55, 0.62, 2.55, 90, '', []);
  put('wardrobe', 'switch', 4.6, 1.1, 3.75, -90, 'shut', ['open'], { size: [1.2, 0.6] });
  put('mirror', 'mend', 4.25, 1.1, 0.75, 180, 'window', ['bed'], { size: [0.7, 0.5], off: { bed: at(4.25, 0.75, -90) } });
  put('window', 'switch', 2.5, 1.4, 0.1, 0, 'shut', ['open']);
  put('seat', 'mend', 4.62, 0.6, 2.3, -90, 'there', ['door', 'wall'], { size: [0.45, 0.5], off: { door: at(2.9, 2.4, 0), wall: at(3.4, 0.5, 180) } });
  put('art', 'mend', 4.88, 1.7, 2.3, -90, 'straight', ['tilt', 'back']);
}

// ── ground floor ──
add('lampS', 'lamp', 'switch', 'S', [6.3, 1.3, 7.5, 0], 'on', ['off'], { size: [0.4, 0.4] });
add('lampL', 'lamp', 'switch', 'L', [8.55, 1.3, 7.5, 0], 'on', ['off'], { size: [0.4, 0.4] });
add('fire', 'fire', 'switch', 'S', [0.6, 0.6, 4, 90], 'on', ['off']);
add('chairA', 'chair', 'mend', 'S', [2.9, 0.7, 2.7, -90], 'there', ['wall'], { size: [0.85, 0.85], off: { wall: { x: 6.9, z: 1.1, ry: 90 } } });
add('chairB', 'chair', 'mend', 'S', [2.9, 0.7, 5.3, -90], 'there', ['arch'], { size: [0.85, 0.85], off: { arch: { x: 6.2, z: 4.1, ry: 90 } } });
add('radio', 'radio', 'switch', 'S', [4.1, 0.95, 0.32, 0], 'off', ['on']);
add('artS', 'art', 'mend', 'S', [4.4, 1.75, 7.88, 180], 'straight', ['tilt', 'back']);
add('hat', 'hat', 'mend', 'S', [4.0, 0.5, 7.3, 160], '', ['here']);
add('clock', 'clock', 'mend', 'L', [15.1, 1.7, 7.68, 180], 'runs', ['stopped'], { size: [0.56, 0.36] });
add('bolt', 'bolt', 'switch', 'L', [13, 1.2, 0.25, 0], 'shut', ['open']);
add('trunk', 'trunk', 'mend', 'L', [15.6, 0.4, 0.6, 0], 'there', ['hall1', 'hall2'], { size: [0.9, 0.5], off: { hall1: { x: 11, z: 9.6, ry: 180, room: 'E' }, hall2: { x: 14.9, z: 9.6, ry: 180, room: 'F' } } });
add('artL', 'art', 'mend', 'L', [8.12, 1.75, 1.9, 90], 'straight', ['tilt', 'back']);
add('piano', 'piano', 'switch', 'D', [22, 0.95, 7.55, 180], 'shut', ['open'], { size: [1.5, 0.65] });
[[20.5, 2.1], [23.4, 2.1], [20.5, 5], [23.4, 5]].forEach(([x, z], i) => add('candle' + i, 'candle', 'switch', 'D', [x, 0.95, z, 0], 'off', ['on']));
add('lampO', 'nightlamp', 'switch', 'O', [17.75, 1.05, 11.9, -90], 'off', ['on']);

// ── corridors ──
const SCONCES: [string, number[]][] = [['C', [10.6, 17.2]], ['E', [3.4, 9.2, 16.8, 22.6]], ['F', [3.4, 9.2, 16.8, 22.6]]];
for (const [hall, list] of SCONCES) list.forEach((x, i) => add('sconce' + hall + i, 'sconce', 'switch', hall, [x, 1.8, 9.88, 180], 'on', ['off']));
for (const nook of ['N', 'M']) {
  add('nook' + nook, 'chair', 'mend', nook, [12.75, 0.7, 4, 0], 'there', ['pane'], { size: [0.85, 0.85], off: { pane: { x: 12.75, z: 4, ry: 180 } } });
  add('window' + nook, 'window', 'switch', nook, [13, 1.4, 3.1, 0], 'shut', ['open']);
}

// ── what the house rules are for ──
for (const w of WAYS) if (GUESTS.includes(w.a)) {
  const x = w.x - w.storey * STOREY;
  add('knock' + w.a, 'knock', 'ask', w.b, [x + 0.5, 1.3, w.z, 0], '', ['here']);
  add('shoes' + w.a, 'shoes', 'ask', w.b, [x + 1.3, 0.2, w.z + 0.32, 0], '', ['here']);
}
add('phone', 'phone', 'ask', 'L', [9.3, 1.2, 5.72, 180], '', ['here']);
add('name', 'name', 'ask', 'L', [10.2, 1.18, 5.72, 180], '', ['here']);
add('laid', 'laid', 'ask', 'D', [23.05, 0.8, 5, -90], '', ['here']);
for (const hall of ['E', 'F']) {
  [4.9, 20.7].forEach((x, i) => add('blank' + hall + i, 'blank', 'ask', hall, [x, 1.2, 9.9, 180], '', ['here']));
  add('ball' + hall, 'ball', 'ask', hall, [18.3, 0.12, 8.9, 0], '', ['here']);
  // Guests stand at one end of a corridor and look at the wall.
  [2.7, 23.3].forEach((x, i) => add('guest' + hall + i, 'guest', 'ask', hall, [x, 1.5, 9, i ? 90 : -90], '', ['here']));
}

// ── always there ──
add('exit', 'exit', 'plain', 'L', [12.2, 1.5, 0.25, 0]);
add('bell', 'bell', 'plain', 'L', [11.2, 1.18, 5.6, 180]);
['A', 'a', 'b'].forEach((r, s) => add('lift' + s, 'lift', 'plain', r, [13.85, 1.25, 10.7, -90]));

/** Where something lost can lie: seen by whoever looks, but nowhere it belongs. */
const LYING: [string, number, number, number, number][] = [
  ['S', 2.5, 0.51, 4, 20], ['D', 20.5, 0.77, 5.3, 60], ['D', 25.6, 0.96, 3.2, -80], ['K', 9.5, 0.81, 12.72, 170], ['S', 0.42, 1.36, 4.5, 90], ['L', 17.3, 0.52, 1.3, -60],
  ['N', 13.5, 0.51, 4.9, 10], ['M', 13.5, 0.51, 4.9, 30], ['F', 19.4, 0.81, 9.7, 180], ['O', 17.72, 0.81, 12.2, -90], ['W', 20.6, 0.98, 3.4, 0], ['S', 4.8, 0.52, 7.2, 150],
];
export const LAIR: Place[] = LYING.map(([r, x, y, z, ry]) => ({ room: r, x: x + ROOMS[r].storey * STOREY, y: y, z: z, ry: ry }));
