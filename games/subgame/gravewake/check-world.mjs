// Walks the whole world without a screen: node check-world.mjs
// From the first grave it floods every place a body can walk or drop to, opens each door whose opening side it
// reaches, takes each lift and ladder from the end that sets it going, and repeats until nothing new opens.
// Then every grave, every foe, every thing to pick up, every person and both ends of every way must have been reached.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Fight, BARE, DEEP } = await import('./rules.ts');
const { WORLD, LINKS, DOORS, ITEMS, NPCS, regionAt, REGIONS } = await import('./world.ts');
const { SORTS } = await import('./sorts.ts');

for (const f of WORLD.foes) if (!SORTS[f.kind]) { console.log('BAD  no sort for', f.kind); process.exit(1); }
const fight = new Fight(WORLD, SORTS, BARE, Math.random);
const R = 0.36, key = (x, z, y) => `${Math.round(x * 2)},${Math.round(z * 2)},${Math.round(y * 2)}`;
const start = { x: fight.hero.x, y: fight.hero.y, z: fight.hero.z };

function flood(starts) {
  const seen = new Set(), queue = [];
  const push = (x, z, y) => { const k = key(x, z, y); if (!seen.has(k)) { seen.add(k); queue.push([x, z, y]); } };
  for (const s of starts) { const g = fight.ground(s.x, s.z, s.y + 0.3); if (g !== null) push(Math.round(s.x * 2) / 2, Math.round(s.z * 2) / 2, g); }
  while (queue.length) {
    const [x, z, y] = queue.pop();
    for (const [dx, dz] of [[0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]]) {
      const nx = x + dx, nz = z + dz;
      if (fight.solid(nx, nz, y, R)) continue;
      const g = fight.ground(nx, nz, y);
      if (g === null || y - g > DEEP) continue;
      push(nx, nz, g);
    }
  }
  return seen;
}
const at = (seen, s) => { for (let dx = -1; dx <= 1; dx += 0.5) for (let dz = -1; dz <= 1; dz += 0.5) for (let dy = -0.5; dy <= 0.5; dy += 0.5) if (seen.has(key(s.x + dx, s.z + dz, s.y + dy))) return true; return false; };

const starts = [start], going = new Set(), log = [];
let seen = flood(starts), first = seen;
for (let round = 0; round < 30; round++) {
  let more = false;
  for (const d of DOORS) if (!fight.doors.has(d.key) && at(seen, d.side)) { fight.doors.add(d.key); log.push('door ' + d.key); more = true; }
  for (const l of LINKS) {
    if (going.has(l.key)) continue;
    const a = at(seen, l.a), b = at(seen, l.b);
    if (l.from === 'both' ? a || b : l.from === 'a' ? a : b) { going.add(l.key); starts.push(l.a, l.b); log.push(l.kind + ' ' + l.key); more = true; }
  }
  if (!more) break;
  seen = flood(starts);
}

let bad = 0;
const need = (name, s) => { if (!at(seen, s)) { bad++; console.log(`BAD  not reached: ${name} at ${s.x}, ${s.y}, ${s.z}`); } };
WORLD.graves.forEach((g, i) => need('grave ' + i, g));
WORLD.foes.forEach((f) => need('foe ' + f.kind, f));
ITEMS.forEach((i) => need('thing ' + i.key, i));
NPCS.forEach((n) => need('person ' + n.key, n));
LINKS.forEach((l) => { need(l.key + ' (a)', l.a); need(l.key + ' (b)', l.b); if (!going.has(l.key)) { bad++; console.log('BAD  never set going:', l.key); } });
DOORS.forEach((d) => { if (!fight.doors.has(d.key)) { bad++; console.log('BAD  never opened:', d.key); } });
// Every foe must also stand on something and not inside a wall.
for (const f of WORLD.foes) { const g = fight.ground(f.x, f.z, f.y + 0.3); if (g === null || Math.abs(g - f.y) > 0.01 || fight.solid(f.x, f.z, f.y, SORTS[f.kind].radius * 0.8)) { bad++; console.log('BAD  stands badly:', f.kind, f.x, f.y, f.z); } }

const count = {};
for (const f of WORLD.foes) { const r = REGIONS[regionAt(f.x, f.y, f.z)].key; count[r] = (count[r] ?? 0) + 1; }
console.log('order in which the ways open:', log.join(', '));
console.log('graves reached before anything is opened:', WORLD.graves.map((g, i) => (at(first, g) ? i : '-')).join(' '));
console.log(`places walked: ${seen.size} (before opening: ${first.size}); foes ${WORLD.foes.length}:`, JSON.stringify(count));
console.log(bad ? `BAD  ${bad} faults` : 'ok   everything can be reached');
process.exit(bad ? 1 : 0);
