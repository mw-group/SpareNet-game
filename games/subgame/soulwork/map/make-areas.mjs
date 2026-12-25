// Writes content/areas.ts from map/areas/*.mjs: node map/make-areas.mjs
// A content file may not import anything but types, so what the tools work out is written down as plain data.
import { writeFileSync } from 'node:fs';
import gate from './areas/gate.mjs';

export const AREAS = [gate];

const lines = AREAS.map((a) => {
  const rows = Object.entries(a).map(([key, v]) => (Array.isArray(v) && v.length && typeof v[0] === 'object' ? `    ${key}: [\n${v.map((o) => '      ' + JSON.stringify(o)).join(',\n')},\n    ],` : `    ${key}: ${JSON.stringify(v)},`));
  return `  {\n${rows.join('\n')}\n  },`;
});
writeFileSync(new URL('../content/areas.ts', import.meta.url), `// Made by map/make-areas.mjs from map/areas/. Change it there, not here.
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
