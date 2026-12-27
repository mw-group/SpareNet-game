// Writes content/areas.ts from map/areas/*.mjs: node map/make-areas.mjs
// ONLY=gate leaves the others out (for a copy to play that is to have no unfinished area); OUT=file writes another file instead.
// The copy to play has only what is finished: ONLY=gate,field,pillar.
// A content file may not import anything but types, so what the tools work out is written down as plain data.
import { writeFileSync } from 'node:fs';
import gate from './areas/gate.mjs';
import field from './areas/field.mjs';
import pillar from './areas/pillar.mjs';
import street from './areas/street.mjs';
import foundry from './areas/foundry.mjs';
import low from './areas/low.mjs';
import high from './areas/high.mjs';
import chain from './areas/chain.mjs';
import mud from './areas/mud.mjs';
import beam from './areas/beam.mjs';
import { loadingSlide } from './areas/loading-slide.mjs';

const { ONLY, OUT } = process.env;
// MUD=1 adds the Mud Bed: not yet in the game, because the great pan is to be looked at first. BEAM=1 adds the top of the pillar and the beam.
export const AREAS = [gate, field, pillar, street, foundry, low, high, chain, ...(process.env.MUD ? [mud] : []), ...(process.env.BEAM ? [beam] : [])].filter((a) => !ONLY || ONLY.split(',').includes(a.id));
// The door to the street opens once there is a street; until then it can only be listened at.
if (AREAS.includes(street)) pillar.signs = pillar.signs.filter((s) => s.id !== 'look-stairs'); else pillar.doors = pillar.doors.filter((d) => d.id !== 'pillar-street');
// Without the street the foundry is entered through the pillar's east door, which then yields from the inside, and down a slide of its own.
const DETOUR = AREAS.includes(foundry) && !AREAS.includes(street);
if (DETOUR) { loadingSlide(foundry); foundry.seams = foundry.seams.filter((s) => s.to !== 'street'); delete pillar.doors.find((d) => d.id === 'pillar-eastdoor').side; }
// An opening towards an area that is left out is a wall.
for (const a of AREAS) {
  for (const s of a.seams ?? []) if (!AREAS.some((b) => b.id === s.to)) a.walls.push({ a: s.a, b: s.b, y0: s.y0, y1: s.y1, t: 0.6, look: 'wall', ...(s.when && { when: s.when }) });
  if (a.seams) a.seams = a.seams?.filter((s) => AREAS.some((b) => b.id === s.to)); a.next = a.next.filter((id) => AREAS.some((b) => b.id === id)); a.links = a.links.filter((l) => !l.to || AREAS.some((b) => b.id === l.to));
}

// A list of thousands is more than the type check can look through at once: it is given in pieces.
const PIECE = 500, listed = (l) => l.map((o) => '      ' + JSON.stringify(o)).join(',\n');
const lines = AREAS.map((a) => {
  const rows = Object.entries(a).map(([key, v]) => (Array.isArray(v) && v.length > PIECE ? `    ${key}: [\n${Array.from({ length: Math.ceil(v.length / PIECE) }, (_, i) => `...([\n${listed(v.slice(i * PIECE, (i + 1) * PIECE))},\n    ] as NonNullable<Area['${key}']>)`).join(', ')},\n    ],` : Array.isArray(v) && v.length && typeof v[0] === 'object' ? `    ${key}: [\n${listed(v)},\n    ],` : `    ${key}: ${JSON.stringify(v)},`));
  return `  {\n${rows.join('\n')}\n  },`;
});
writeFileSync(OUT ?? new URL('../content/areas.ts', import.meta.url), `// Made by map/make-areas.mjs from map/areas/. Change it there, not here.
import type { Area } from '../types';

const areas: Area[] = [
${lines.join('\n')}
];
export default areas;
/** What is known of every area before it is fetched. */
export const index = areas.map((a) => ({ id: a.id, next: a.next, rests: a.rests.map((r) => r.id) }));
export const batch = 1;
export const open = 'all';
`);
for (const a of AREAS) console.log(`${a.id}: ${a.floors.length} floors, ${a.walls.length} walls, ${a.foes.length} foes, ${a.items.length} things, ${JSON.stringify(a).length} characters`);
