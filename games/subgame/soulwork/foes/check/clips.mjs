// Whether the model of every foe has a clip for each of its blows. A foe that lacks one is drawn in blocks (scene.ts, `make`):
//   node --experimental-transform-types --no-warnings foes/check/clips.mjs
import { registerHooks } from 'node:module'; import { readFileSync } from 'node:fs';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const FOES = (await import('../../content/foes.ts')).default, { FIGURES, MODELS } = await import('../../models.ts');
const clips = (model) => { const b = readFileSync(new URL('../../assets/' + MODELS[model], import.meta.url)), n = b.readUInt32LE(12); return JSON.parse(b.subarray(20, 20 + n)).animations.map((a) => a.name); };
let bad = 0;
for (const [sort, f] of Object.entries(FIGURES)) for (const model of f.foe && FOES[sort] ? [f.model, f.twin].filter(Boolean) : []) {
  const has = clips(model), heads = ['', ...(f.foe.phases ?? []).map((p) => p.prefix)];
  const lacks = Object.keys(FOES[sort].moves).filter((m) => !f.foe.never?.includes(m) && !heads.some((h) => has.includes(h + (f.foe.as?.[m] ?? m))));
  if (lacks.length) { bad++; console.log(`${sort} (${model}) has no clip for: ${lacks.join(', ')}`); }
}
console.log(bad ? `${bad} drawn in blocks` : 'all right'); process.exit(bad ? 1 : 0);
