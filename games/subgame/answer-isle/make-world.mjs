// Writes the heights of map.ts for Blender: node make-world.mjs → blender/world.json. Run it, then blender/land.py, after every change of the ground.
import { writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
// The game writes its imports without an ending; plain Node wants one.
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { GROWTH, PATHS, ground, inland } = await import('./map.ts');
const step = 0.6, x0 = -45, z0 = -44, nx = 122, nz = 126, h = [], d = [];
for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = x0 + i * step, z = z0 + j * step; h.push(+ground(x, z).toFixed(3)); d.push(+inland(x, z).toFixed(2)); }
writeFileSync(new URL('./blender/world.json', import.meta.url), JSON.stringify({ step, x0, z0, nx, nz, h, d, paths: PATHS, growth: GROWTH }));
console.log('world.json', Math.min(...h), Math.max(...h));
