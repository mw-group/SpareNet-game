// Reads all plans and tells what is wrong with them: node check-plans.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { addZone } = await import('./rules.ts');
(await import('./content/zones.ts')).default.forEach((z) => addZone(z));
const { TOWER, beside, CELLS } = await import('./rules.ts');
let bad = 0; const wrong = (f, text) => { bad++; console.log(`floor ${f + 1}: ${text}`); };
const sum = {};
TOWER.forEach((p, f) => {
  if (p.plan.length !== CELLS) wrong(f, 'has ' + p.plan.length + ' cells');
  const find = (k) => p.plan.map((w, i) => (w.kind === k ? i : -1)).filter((i) => i >= 0), up = find('up'), down = find('down');
  if (f && down.length !== 1) wrong(f, 'stairs down: ' + down.length);
  if (f < TOWER.length - 1 && up.length !== 1) wrong(f, 'stairs up: ' + up.length);
  if (f && down[0] !== TOWER[f - 1].plan.findIndex((w) => w.kind === 'up')) wrong(f, 'its stairs do not stand over those below');
  // Everything can be reached once all is open; people and traders stand in the way for good.
  const seen = new Set([f ? down[0] : 94]), q = [...seen];
  while (q.length) { const c = q.pop(); if (/^(folk|moth|lantern)$/.test(p.plan[c].kind)) continue; for (const d of beside(c)) if (!seen.has(d) && p.plan[d].kind !== 'wall') { seen.add(d); q.push(d); } }
  p.plan.forEach((w, i) => { if (w.kind !== 'wall' && !seen.has(i)) wrong(f, `cell ${i % 9},${(i / 9) | 0} (${w.kind}) cannot be reached`); });
  if (find('gate').length && !p.def.guards) wrong(f, 'a gate without guards');
  for (const g of p.def.guards ?? []) if (p.plan[g].kind !== 'beast') wrong(f, 'guard ' + g + ' is no monster');
  // A door is worth something only where there is no other way round.
  p.plan.forEach((w, i) => { if (w.kind !== 'door' && w.kind !== 'gate') return; const n = beside(i).filter((d) => p.plan[d].kind !== 'wall'); if (n.length < 2) { wrong(f, `door ${i % 9},${(i / 9) | 0} leads nowhere`); return; } const s = new Set([n[0], i]), k = [n[0]]; while (k.length) { const c = k.pop(); for (const d of beside(c)) if (!s.has(d) && !/^(wall|door|gate|folk|moth|lantern|beast|crack)$/.test(p.plan[d].kind)) { s.add(d); k.push(d); } } if (n.slice(1).every((d) => s.has(d))) wrong(f, `door ${i % 9},${(i / 9) | 0} can be walked round for nothing`); });
  const z = (sum[p.zone] ??= {}); for (const w of p.plan) if (w.kind !== 'wall' && w.kind !== 'floor') { const k = w.kind === 'beast' ? w.beast.id : w.kind + (w.color ?? w.good ?? (w.kind === 'bottle' ? (w.large ? 'L' : 's') : '')); z[k] = (z[k] ?? 0) + 1; }
});
for (const z in sum) console.log('zone', +z + 1, JSON.stringify(sum[z]).replace(/"/g, ''));
console.log(bad ? bad + ' faults' : 'all plans good');
