// Gravewake, the world: one place, not levels. The graveyard lies in the middle; the market, the manor and the garden
// around it on the ground; the tower and the temple above, joined by a broken bridge that runs over the manor; the
// city in the ice below the graveyard. Ways double back on themselves: a door that opens from one side only, a
// ladder that is let down from above, a lift that somebody has to send down first.
//
// North is +z, east is +x, y is height. Everything is built from rooms (a slab with walls), ramps and openings;
// check-world.mjs walks all of it and says what cannot be reached.

import { top, type Floor, type Grave, type Land, type Spot, type Wall, type Yard } from './rules';

export interface WFloor extends Floor { look: string; region: number }
export interface WWall extends Wall { look: string; region: number; unseen?: boolean }
/** A way that is not walked: a lift, a ladder, the last gate. `from` says at which end it is first set going. */
export interface Link { key: string; kind: 'lift' | 'ladder' | 'gate'; a: Spot; b: Spot; from: 'a' | 'b' | 'both' }
/** A door that opens for good, from the side where `side` lies. */
export interface Door { key: string; at: Spot; side: Spot; along: 'x' | 'z'; wide: number }
export interface Item extends Spot { key: string; what: string }
export interface Npc extends Spot { key: string; face: number }
export interface Region { key: string; x0: number; z0: number; x1: number; z1: number; y0: number; y1: number }
export interface Prop extends Spot { model: string; ry: number; region: number }

export const REGIONS: Region[] = [
  { key: 'hall', x0: -999, z0: -999, x1: 999, z1: 999, y0: 50, y1: 999 },
  { key: 'ice', x0: -999, z0: -999, x1: 999, z1: 999, y0: -99, y1: -15 },
  { key: 'bridge', x0: -47, z0: -36, x1: -41, z1: 53, y0: 26, y1: 33 },
  { key: 'tower', x0: -57, z0: 52.5, x1: -31, z1: 74, y0: -2, y1: 48 },
  { key: 'manor', x0: -101, z0: -25, x1: -15.5, z1: 23, y0: -2, y1: 9 },
  { key: 'temple', x0: -73, z0: -67, x1: 1, z1: -15.5, y0: -2, y1: 48 },
  { key: 'garden', x0: 15.5, z0: -31, x1: 132, z1: 31, y0: -9, y1: 9 },
  { key: 'market', x0: -49, z0: 15.5, x1: 41, z1: 135, y0: -2, y1: 14 },
  { key: 'yard', x0: -999, z0: -999, x1: 999, z1: 999, y0: -99, y1: 999 },
];
export const regionAt = (x: number, y: number, z: number): number => REGIONS.findIndex((r) => x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1 && y >= r.y0 && y <= r.y1);

const floors: WFloor[] = [], raw: WWall[] = [], cuts: Wall[] = [];
const yards: Yard[] = [], graves: Grave[] = [], foes: Land['foes'] = [];
export const LINKS: Link[] = [], DOORS: Door[] = [], ITEMS: Item[] = [], NPCS: Npc[] = [], PROPS: Prop[] = [];

const T = 0.4, HIGH = 3.6;
const mid = (a: number, b: number): number => (a + b) / 2;

function slab(x0: number, z0: number, x1: number, z1: number, y: number, look: string): void {
  floors.push({ x0, z0, x1, z1, y, look, region: regionAt(mid(x0, x1), y, mid(z0, z1)) });
}
function fence(x0: number, z0: number, x1: number, z1: number, y0: number, y1: number, look: string, unseen = false): void {
  raw.push({ x0, z0, x1, z1, y0, y1, look, unseen, region: regionAt(mid(x0, x1), y0, mid(z0, z1)) });
}
/** A ramp: `y` at the end with the lower coordinate, `to` at the other. Its long sides are closed. */
function ramp(x0: number, z0: number, x1: number, z1: number, along: 'x' | 'z', y: number, to: number, look: string): void {
  floors.push({ x0, z0, x1, z1, y, to, along, look, region: regionAt(mid(x0, x1), mid(y, to), mid(z0, z1)) });
  const lo = Math.min(y, to), hi = Math.max(y, to) + 3;
  if (along === 'x') { fence(x0, z0 - 0.3, x1, z0, lo, hi, look, true); fence(x0, z1, x1, z1 + 0.3, lo, hi, look, true); }
  else { fence(x0 - 0.3, z0, x0, z1, lo, hi, look, true); fence(x1, z0, x1 + 0.3, z1, lo, hi, look, true); }
}
/** A slab with a wall on every side. Openings are cut afterwards. */
function room(x0: number, z0: number, x1: number, z1: number, y: number, look: string, wall = 'wall'): void {
  slab(x0, z0, x1, z1, y, look);
  fence(x0 - T, z0 - T, x1 + T, z0 + T, y, y + HIGH, wall); fence(x0 - T, z1 - T, x1 + T, z1 + T, y, y + HIGH, wall);
  fence(x0 - T, z0 + T, x0 + T, z1 - T, y, y + HIGH, wall); fence(x1 - T, z0 + T, x1 + T, z1 - T, y, y + HIGH, wall);
}
/** An opening in walls that run along x (north or south walls), `wide` across, centred. Returns it as a gate. */
function gapX(x: number, z: number, wide: number, y: number): Wall {
  const g = { x0: x - wide / 2, z0: z - 1, x1: x + wide / 2, z1: z + 1, y0: y - 0.5, y1: y + HIGH + 0.5 };
  cuts.push(g);
  return { x0: g.x0, x1: g.x1, z0: z - T, z1: z + T, y0: y, y1: y + HIGH };
}
/** The same in walls that run along z (west or east walls). */
function gapZ(x: number, z: number, wide: number, y: number): Wall {
  const g = { x0: x - 1, z0: z - wide / 2, x1: x + 1, z1: z + wide / 2, y0: y - 0.5, y1: y + HIGH + 0.5 };
  cuts.push(g);
  return { x0: x - T, x1: x + T, z0: g.z0, z1: g.z1, y0: y, y1: y + HIGH };
}
function yard(x0: number, z0: number, x1: number, z1: number, y: number, gates: Wall[]): number {
  yards.push({ x0, x1, z0, z1, y, gates });
  return yards.length - 1;
}
function door(key: string, gate: Wall, side: Spot): void {
  const along = gate.x1 - gate.x0 > gate.z1 - gate.z0 ? 'x' : 'z';
  raw.push({ ...gate, door: key, look: 'door', region: regionAt(mid(gate.x0, gate.x1), gate.y0, mid(gate.z0, gate.z1)) });
  DOORS.push({ key, at: { x: mid(gate.x0, gate.x1), y: gate.y0, z: mid(gate.z0, gate.z1) }, side, along, wide: along === 'x' ? gate.x1 - gate.x0 : gate.z1 - gate.z0 });
}
const grave = (x: number, y: number, z: number, face: number): void => { graves.push({ x, y, z, face }); };
const foe = (kind: string, x: number, z: number, y = 0, face = 180, key = '', inYard = -1): void => { foes.push({ kind, x, y, z, face, key: key || undefined, yard: inYard }); };
const item = (what: string, x: number, y: number, z: number): void => { ITEMS.push({ key: what, what, x, y, z }); };
const prop = (model: string, x: number, y: number, z: number, ry = 0): void => { PROPS.push({ model, x, y, z, ry, region: regionAt(x, y, z) }); };

// ───────── The graveyard (the middle of everything) ─────────
room(-15, -15, 15, 15, 0, 'grass', 'low');
gapX(0, 15, 6, 0); gapZ(-15, 0, 6, 0); gapZ(15, 0, 6, 0); gapX(-10, -15, 4, 0);
grave(0, 0, 0, 0);
NPCS.push({ key: 'keeper', x: 4.5, y: 0, z: 5, face: 215 }, { key: 'mason', x: -7, y: 0, z: -6, face: 60 }, { key: 'numbers', x: 8, y: 0, z: -8, face: 315 });
// One in every region who still talks. None of them asks for anything.
NPCS.push({ key: 'child', x: -15.5, y: 0, z: 32.5, face: 90 }, { key: 'tender', x: 29.5, y: 0, z: -15.5, face: 45 }, { key: 'heir38', x: -32, y: 0, z: 9.5, face: 200 },
  { key: 'watchman', x: 15.5, y: -24, z: 2.5, face: 315 }, { key: 'monk', x: -58.5, y: 28, z: -52.5, face: 225 }, { key: 'seeker', x: -45, y: 0, z: 50.5, face: 90 });
LINKS.push({ key: 'well', kind: 'lift', a: { x: 10, y: 0, z: 8 }, b: { x: 10, y: -24, z: 8 }, from: 'both' });
LINKS.push({ key: 'gate', kind: 'gate', a: { x: 0, y: 0, z: -11 }, b: { x: 0, y: 60, z: 192 }, from: 'a' });
for (let i = 0; i < 22; i++) prop('stone', (i % 2 ? 1 : -1) * (6.5 + (i * 7 % 5) * 1.6), 0, -12 + (i * 13 % 25), (i * 37 % 30) - 15);

// ───────── The market that never sleeps (north) ─────────
room(-3, 15, 3, 30, 0, 'road', 'low'); gapX(0, 30, 6, 0);
room(-18, 30, 18, 48, 0, 'paving');
gapZ(18, 39, 6, 0); ramp(18, 36, 28, 42, 'x', 0, 5, 'paving');
room(28, 30, 40, 78, 5, 'paving'); gapZ(28, 39, 6, 5);
room(9, 72, 28, 78, 5, 'paving'); gapZ(28, 75, 6, 5);
room(-9, 66, 9, 84, 5, 'paving', 'dark');
{
  const east = gapZ(9, 75, 6, 5), north = gapX(0, 84, 6, 5), south = gapX(0, 66, 4, 5);
  // The stair from the yard of the scales down to the plaza: its door opens from above only.
  door('market', south, { x: 0, y: 5, z: 67.6 });
  ramp(-2, 48, 2, 66, 'z', 0, 5, 'paving'); gapX(0, 48, 4, 0);
  foe('scale', 0, 78, 5, 180, 'scale', yard(-9, 66, 9, 84, 5, [east, north]));
}
room(-9, 84, 9, 100, 5, 'wood'); gapX(0, 100, 6, 5); grave(6, 5, 91, 270);
ramp(-3, 100, 3, 108, 'z', 5, 0, 'paving');
room(-15, 108, 15, 134, 0, 'paving', 'dark');
foe('infant', 0, 124, 0, 180, 'infant', yard(-15, 108, 15, 134, 0, [gapX(0, 108, 6, 0)]));
// The pawn yard, where years were first weighed on people who had nothing else to sell.
room(-48, 36, -18, 48, 0, 'dirt'); gapZ(-18, 42, 4, 0); grave(-22, 0, 38.5, 0);
gapX(-44, 48, 4, 0); room(-46, 48, -42, 53, 0, 'road', 'low');
room(-36, 12, -33, 36, 0, 'road'); gapX(-34.5, 36, 3, 0);
door('alley', gapX(-34.5, 12, 3, 0), { x: -34.5, y: 0, z: 10.4 });
foe('husk', -1, 21); foe('husk', 1.5, 26);
foe('husk', -8, 36); foe('husk', 6, 40); foe('collector', 0, 44); foe('husk', 12, 34); foe('elder', -12, 42);
foe('collector', 34, 36, 5, 270); foe('husk', 32, 48, 5); foe('husk', 37, 54, 5); foe('elder', 34, 62, 5); foe('broker', 34, 70, 5);
foe('collector', 18, 75, 5, 90); foe('creditor', -4, 94, 5);
foe('husk', -28, 42, 0, 90); foe('husk', -36, 40, 0, 90); foe('husk', -42, 44, 0, 90); foe('collector', -40, 39, 0, 90); foe('husk', -34.5, 24);
item('tag-debt', -30, 0, 45); item('coat', 34, 5, 75.5); item('ring-breath', -16, 0, 46);
for (let i = 0; i < 12; i++) prop('lamp', i % 2 ? -17 : 17, 0, 31.5 + Math.floor(i / 2) * 3);
for (let i = 0; i < 10; i++) prop('lamp', i % 2 ? 29 : 39, 5, 33 + Math.floor(i / 2) * 9);
for (let i = 0; i < 5; i++) prop('stall', -14 + i * 7, 0, 46.2, 180);

// ───────── The tower in the clouds (north-west): six floors, the stairs outside, alternating sides ─────────
gapX(-44, 53, 4, 0);
for (let k = 0; k <= 5; k++) room(-52, 53, -36, 73, k * 7, 'metal', 'frame');
for (let k = 0; k < 5; k++) {
  const y = k * 7;
  if (k % 2 === 0) {
    slab(-56, 53, -52, 56, y, 'metal'); ramp(-56, 56, -52, 70, 'z', y, y + 7, 'metal'); slab(-56, 70, -52, 73, y + 7, 'metal');
    gapZ(-52, 54.5, 3, y); gapZ(-52, 71.5, 3, y + 7);
  } else {
    slab(-36, 70, -32, 73, y, 'metal'); ramp(-36, 56, -32, 70, 'z', y + 7, y, 'metal'); slab(-36, 53, -32, 56, y + 7, 'metal');
    gapZ(-36, 71.5, 3, y); gapZ(-36, 54.5, 3, y + 7);
  }
}
for (const x of [-56.3, -32]) fence(x, 52.7, x + 0.3, 73.3, 0, 40, 'metal', true);
for (const [x, z] of [[-56, 52.7], [-56, 73], [-36, 52.7], [-36, 73]]) fence(x, z, x + 4, z + 0.3, 0, 40, 'metal', true);
foe('shell', -48, 60); foe('shell', -40, 66); foe('noise', -44, 70);
foe('shell', -40, 58, 7); foe('noise', -48, 57, 7, 0); foe('stitched', -44, 65, 7);
foe('proofreader', -44, 63, 14); foe('admin', -47, 68, 14); foe('noise', -39, 70, 14);
foe('tracker', -44, 59, 21, 0, 'tracker', yard(-52, 53, -36, 73, 21, [{ x0: -52 - T, x1: -52 + T, z0: 70, z1: 73, y0: 21, y1: 21 + HIGH }, { x0: -36 - T, x1: -36 + T, z0: 70, z1: 73, y0: 21, y1: 21 + HIGH }]));
grave(-44, 28, 64, 180);
foe('echo', -44, 61, 35, 0, 'echo', yard(-52, 53, -36, 73, 35, [{ x0: -52 - T, x1: -52 + T, z0: 70, z1: 73, y0: 35, y1: 35 + HIGH }]));
LINKS.push({ key: 'towerlift', kind: 'lift', a: { x: -39, y: 0, z: 60 }, b: { x: -39, y: 28, z: 60 }, from: 'b' });
item('tag-upload', -48.5, 14, 57);
for (let k = 0; k <= 5; k++) for (let i = 0; i < 4; i++) prop('rack', i % 2 ? -50.5 : -37.5, k * 7, 58 + Math.floor(i / 2) * 9, 90);

// ───────── The broken bridge (above the manor, from the tower to the temple) ─────────
gapX(-44, 53, 4, 28);
slab(-46, 9, -42, 53, 28, 'bridge'); slab(-46, -36, -42, 3, 28, 'bridge');
foe('noise', -44, 34, 28); foe('shell', -44, 22, 28); foe('crowking', -44, 13, 28, 0, 'crowking');
foe('floater', -44, -20, 28, 0); foe('kneeler', -44, -28, 28, 0); foe('tollman', -44, -4, 28, 180, 'tollman');
item('casing', -44, 28, 10); item('robe', -44, 28, 1.6);
// Let down from the temple's end, it reaches the court of the manor.
LINKS.push({ key: 'bridge', kind: 'ladder', a: { x: -43, y: 28, z: -1 }, b: { x: -39.5, y: 0, z: -1 }, from: 'a' });

// ───────── The manor of one face (west) ─────────
room(-30, -3, -15, 3, 0, 'road', 'low'); gapZ(-30, 0, 6, 0);
room(-50, -12, -30, 12, 0, 'paving'); grave(-33, 0, -8, 270);
gapX(-44, -12, 4, 0); room(-50, -24, -38, -12, 0, 'wood');
gapZ(-50, 0, 6, 0); ramp(-56, -3, -50, 3, 'x', 3, 0, 'paving');
room(-74, -10, -56, 10, 3, 'paving', 'dark');
foe('heir39', -66, 0, 3, 90, 'heir39', yard(-74, -10, -56, 10, 3, [gapZ(-56, 0, 6, 3), gapZ(-74, 0, 6, 3), gapX(-65, 10, 4, 3)]));
room(-74, 10, -56, 22, 3, 'wood'); grave(-65, 3, 18, 180);
room(-100, -14, -74, 14, 3, 'wood', 'dark');
foe('first', -88, 0, 3, 90, 'first', yard(-100, -14, -74, 14, 3, [{ x0: -74 - T, x1: -74 + T, z0: -3, z1: 3, y0: 3, y1: 3 + HIGH }]));
foe('servant', -22, 0, 0, 90); foe('servant', -36, 6, 0, 90); foe('servant', -44, -6, 0, 90); foe('mirror', -40, 3, 0, 90); foe('draft', -47.5, 9.5, 0, 135); foe('heir36', -46.5, 0, 0, 90);
foe('draft', -47, -18, 0, 0); foe('draft', -41, -20, 0, 0); foe('draft', -44, -15.5, 0, 0); foe('tutor', -44, -21.5, 0, 0);
item('tag-name', -48.5, 0, -22.5); item('livery', -59, 3, 20);
for (let i = 0; i < 8; i++) prop('portrait', -99.4, 3, -11 + i * 3.1, 90);
for (let i = 0; i < 6; i++) prop('portrait', -49.4, 0, -22 + i * 1.8, 90);

// ───────── The garden that overgrew (east) ─────────
room(15, -3, 27, 3, 0, 'road', 'low'); gapZ(27, 0, 6, 0);
room(27, -18, 57, 18, 0, 'moss', 'glass');
gapX(42, 18, 4, 0); room(35, 18, 49, 30, 0, 'dirt', 'glass');
gapX(42, -18, 4, 0); room(38, -30, 46, -18, 0, 'dirt', 'glass');
room(57, -12, 81, 12, 0, 'moss', 'dark');
foe('rider', 70, 0, 0, 270, 'rider', yard(57, -12, 81, 12, 0, [gapZ(57, 0, 6, 0), gapZ(81, 0, 6, 0)]));
room(81, -8, 93, 8, 0, 'wood', 'glass'); grave(87, 0, 5, 180);
gapZ(93, 0, 6, 0); ramp(93, -3, 105, 3, 'x', 0, -5, 'dirt');
room(105, -14, 131, 14, -5, 'dirt', 'dark');
foe('rootmother', 121, 0, -5, 270, 'rootmother', yard(105, -14, 131, 14, -5, [gapZ(105, 0, 6, -5)]));
foe('sprout', 21, 0, 0, 270); foe('sprout', 32, 6, 0, 270); foe('sprout', 36, -8, 0, 270); foe('spore', 45, 13, 0, 250); foe('spore', 51, -13, 0, 290);
foe('gardener', 44, 0, 0, 270); foe('gardener', 52, 6, 0, 270); foe('sprout', 48, -5, 0, 270); foe('pollinator', 42, -13, 0, 0);
foe('sprout', 38, 23); foe('sprout', 46, 23); foe('sample', 42, 26); foe('spore', 40, -27.5, 0, 0);
item('tag-graft', 42, 0, 28.6); item('bark', 44.5, 0, -28.5);
// Roots one can climb: from the pit behind the greenhouse down into the ice. First climbed from below.
LINKS.push({ key: 'roots', kind: 'ladder', a: { x: 42, y: 0, z: -25 }, b: { x: 42, y: -24, z: 8 }, from: 'b' });
for (let i = 0; i < 26; i++) prop('plant', 29 + (i * 11 % 27), 0, -16 + (i * 17 % 33), i * 40);
for (let i = 0; i < 10; i++) prop('plant', 59 + (i * 7 % 21), 0, i % 2 ? -10.5 : 10.5, i * 40);
for (let i = 0; i < 12; i++) prop('plant', 107 + (i * 5 % 23), -5, i % 2 ? -12.5 : 12.5, i * 40);

// ───────── The city asleep in the ice (under the graveyard) ─────────
room(2, 0, 18, 16, -24, 'ice', 'icewall'); grave(6, -24, 13, 180);
gapZ(2, 8, 4, -24); room(-50, 4, 2, 12, -24, 'ice', 'icewall');
gapX(-24, 12, 4, -24); room(-30, 12, -18, 24, -24, 'ice', 'icewall'); grave(-24, -24, 20.5, 180);
gapX(-38, 4, 4, -24); room(-44, -8, -32, 4, -24, 'ice', 'icewall');
room(-74, -6, -50, 22, -24, 'ice', 'dark');
foe('dreamgiant', -63, 8, -24, 90, 'dreamgiant', yard(-74, -6, -50, 22, -24, [gapZ(-50, 8, 4, -24), gapX(-62, 22, 4, -24)]));
ramp(-64, 22, -60, 34, 'z', -24, -28, 'ice');
room(-80, 34, -44, 70, -28, 'lake', 'dark');
foe('under', -62, 54, -28, 180, 'under', yard(-80, 34, -44, 70, -28, [gapX(-62, 34, 4, -28)]));
gapZ(18, 8, 4, -24); room(18, 6, 36, 10, -24, 'ice', 'icewall');
gapZ(36, 8, 4, -24); room(36, 2, 48, 14, -24, 'ice', 'icewall');
foe('walker', -6, 8, -24, 90); foe('iced', -10, 5.6, -24, 0); foe('walker', -14, 6.5, -24, 90); foe('iced', -20, 10.6, -24, 180); foe('walker', -30, 8, -24, 90);
foe('giant', -43, 10.4, -24, 135); foe('early', -47, 7, -24, 90);
foe('walker', -41, -2, -24, 0); foe('walker', -35, -4, -24, 0); foe('watch', -38, -5.5, -24, 0);
foe('walker', 27, 8, -24, 270); foe('wellfish', 45, 5, -24, 290, 'wellfish'); foe('walker', 39, 12, -24, 200);
item('tag-sleep', -42.5, -24, -6.5); item('fur', 46.5, -24, 12.5); item('ring-stone', -28.5, -24, 22.5);
for (let i = 0; i < 16; i++) prop('pod', -48 + i * 3.1, -24, i % 2 ? 4.9 : 11.1, i % 2 ? 0 : 180);
for (let i = 0; i < 8; i++) prop('pod', -29 + (i % 4) * 3.3, -24, i < 4 ? 13 : 23, i < 4 ? 0 : 180);

// ───────── The temple above the clouds (south-west, up the mountain path) ─────────
ramp(-12, -35, -8, -15, 'z', 7, 0, 'rock'); slab(-12, -39, -8, -35, 7, 'rock');
ramp(-32, -39, -12, -35, 'x', 14, 7, 'rock'); slab(-36, -39, -32, -35, 14, 'rock');
ramp(-36, -59, -32, -39, 'z', 21, 14, 'rock'); slab(-36, -63, -32, -59, 21, 'rock');
ramp(-56, -63, -36, -59, 'x', 28, 21, 'rock');
fence(-12.3, -39.3, -8, -39, 7, 8.2, 'rock'); fence(-8, -39.3, -7.7, -35, 7, 8.2, 'rock');
fence(-36.3, -39, -36, -35, 14, 15.2, 'rock'); fence(-36.3, -35, -32, -34.7, 14, 15.2, 'rock');
fence(-36, -63.3, -31.7, -63, 21, 22.2, 'rock'); fence(-32, -63, -31.7, -59, 21, 22.2, 'rock');
room(-72, -66, -56, -50, 28, 'stone', 'pale'); gapZ(-56, -61, 4, 28); grave(-68, 28, -62, 90);
room(-72, -50, -56, -32, 28, 'stone', 'dark');
foe('hands', -64, -40, 28, 180, 'hands', yard(-72, -50, -56, -32, 28, [gapX(-64, -50, 4, 28), gapZ(-56, -42, 4, 28)]));
room(-56, -48, -40, -36, 28, 'stone', 'pale'); gapX(-44, -36, 4, 28);
ramp(-40, -46, -24, -42, 'x', 28, 34, 'stone');
room(-24, -56, 0, -32, 34, 'stone', 'dark');
foe('seat', -11, -44, 34, 270, 'seat', yard(-24, -56, 0, -32, 34, [gapZ(-24, -44, 4, 34)]));
gapZ(-40, -44, 4, 28);
foe('kneeler', -10, -26, 3.85, 0); foe('kneeler', -10, -37, 7, 0); foe('floater', -22, -37, 10.5, 90); foe('kneeler', -34, -37, 14, 90);
foe('kneeler', -34, -50, 17.85, 0); foe('floater', -34, -61, 21, 0); foe('halfidol', -46, -61, 24.5, 90);
foe('kneeler', -52, -45, 28, 270); foe('fallen', -47, -39.5, 28, 270); foe('warden', -48, -43, 28, 270); foe('floater', -43, -46, 28, 270);
item('tag-ascend', -54.5, 28, -37.5); item('ring-moth', -33, 21, -62);
for (let i = 0; i < 8; i++) prop('idol', i % 2 ? -57.5 : -70.5, 28, -64 + Math.floor(i / 2) * 4, i % 2 ? 270 : 90);
for (let i = 0; i < 8; i++) prop('idol', -22 + (i % 4) * 6.5, 34, i < 4 ? -54.5 : -33.5, i < 4 ? 0 : 180);

// ───────── Behind the last gate ─────────
room(-12, 188, 12, 230, 60, 'marble', 'pale');
foe('king', 0, 221, 60, 180, 'king', yard(-12, 188, 12, 230, 60, []));
for (let i = 0; i < 12; i++) prop('column', i % 2 ? -9 : 9, 60, 193 + Math.floor(i / 2) * 6.5);

// ───────── Cut the openings out of the walls ─────────
function cutAll(): WWall[] {
  const out: WWall[] = [];
  for (const w of raw) {
    if (w.door) { out.push(w); continue; }
    const alongX = w.x1 - w.x0 >= w.z1 - w.z0;
    let pieces: [number, number][] = [alongX ? [w.x0, w.x1] : [w.z0, w.z1]];
    for (const c of cuts) {
      if (c.y1 <= w.y0 || c.y0 >= w.y1 || (w.y1 - w.y0 > 10)) continue;
      // Only walls that begin at the height of the opening are cut: the storeys above and below stay whole.
      if (Math.abs(c.y0 + 0.5 - w.y0) > 0.3) continue;
      if (alongX ? c.z1 <= w.z0 || c.z0 >= w.z1 : c.x1 <= w.x0 || c.x0 >= w.x1) continue;
      const [a, b] = alongX ? [c.x0, c.x1] : [c.z0, c.z1];
      pieces = pieces.flatMap(([p, q]): [number, number][] => (b <= p || a >= q ? [[p, q]] : [[p, Math.min(a, q)], [Math.max(b, p), q]]));
    }
    for (const [p, q] of pieces) if (q - p > 0.05) out.push(alongX ? { ...w, x0: p, x1: q } : { ...w, z0: p, z1: q });
  }
  return out;
}

// Foes, graves and things were given by eye: put each on the slab it stands on.
function settle(s: Spot): void {
  let best = -999;
  for (const f of floors) { if (s.x < f.x0 || s.x > f.x1 || s.z < f.z0 || s.z > f.z1) continue; const h = top(f, s.x, s.z); if (h <= s.y + 1.2 && h > best) best = h; }
  if (best > -999) s.y = best;
}
foes.forEach(settle); ITEMS.forEach(settle); graves.forEach(settle);

export const WALLS: WWall[] = cutAll();
export const FLOORS: WFloor[] = floors;
export const WORLD: Land = { floors, walls: WALLS, graves, foes, yards };
/** Which founder guards which house's core, and where each house's small head stands. */
export const FOUNDERS: Record<string, string> = { infant: 'debt', rootmother: 'graft', first: 'name', under: 'sleep', seat: 'ascend', echo: 'upload' };
