// Every open edge one can walk over and die: node --experimental-transform-types map/check-edges.mjs street foundry low
// Lists standing places from which a step leads to nothing or more than 8 m down. Not all of them are faults: read the list.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (n, f, x) => x(/^\.\.?\/(.*\/)?[\w-]+$/.test(n) ? n + '.ts' : n, f) });
const { Land } = await import('./ground.ts'), { asOf } = await import('../borders.ts'), { default: W } = await import('../content/areas.ts');
const A = W.map((a) => asOf(a, { step: 1, done: [] })), l = new Land(A), R = 0.35;
for (const id of process.argv.slice(2)) { const seen = new Map();
  for (const f of A.find((a) => a.id === id).floors) { if (f.look === 'roof' || f.look === 'house') continue; const xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]), top = Math.max(...f.p.map((c) => c[2]));
    for (let x = Math.ceil(Math.min(...xs) * 2) / 2; x <= Math.max(...xs); x += 0.5) for (let z = Math.ceil(Math.min(...zs) * 2) / 2; z <= Math.max(...zs); z += 0.5) {
      const y = l.floorAt(x, z, top + 0.1); if (y === null || top - y > 40 || l.under(x, z, y + 0.1)?.floor !== f || l.blocked(x, z, y, R)) continue;
      for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { let px = x, pz = z; for (let i = 0; i < 10; i++) { const p = l.move(px, pz, y, u * 0.1, v * 0.1, R); px = p.x; pz = p.z; const g = l.floorAt(px, pz, y + 0.1); if (g === null || y - g > 8) { const k = `${f.look} y ${y.toFixed(0)} ${u ? 'x ' + px.toFixed(1) : 'z ' + pz.toFixed(1)}`; const o = seen.get(k) ?? []; o.push(u ? z : x); seen.set(k, o); break; } } }
    } }
  for (const [k, o] of seen) console.log(id, k, `from ${Math.min(...o)} to ${Math.max(...o)} (${o.length})`); }
