// Writes blender/world.json: the marks of all tracks, for blender/world.py. Run it after every change of tracks.ts:
//   node --experimental-strip-types make-world.mjs
import { writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { ORDER, track } = await import('./tracks.ts');
const { VERGE } = await import('./rules.ts');
const r = (v) => Math.round(v * 1000) / 1000;
const out = { verge: VERGE, tracks: Object.fromEntries(ORDER.map((id) => { const t = track(id); return [id, { length: t.length, ground: t.plan.ground, ramps: t.plan.ramps ?? [], patches: t.plan.patches ?? [], marks: t.marks.map((m, i) => [m.x, m.y, m.z, m.turn, m.bend, m.bank, m.half, t.line[i]].map(r)) }]; })) };
writeFileSync(new URL('blender/world.json', import.meta.url), JSON.stringify(out));
console.log(ORDER.map((id) => `${id} ${out.tracks[id].marks.length}`).join(', '));
