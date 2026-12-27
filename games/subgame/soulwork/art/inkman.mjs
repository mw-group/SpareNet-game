// Makes the shadow on the scale (assets/models/inkman.glb) out of the hero's file. To be run again whenever that has changed:
//   node art/inkman.mjs
// It takes his body and clothes without the see-through copies, the motions a foe has need of, and the four of the shadow's own; art-tool/shade.mjs makes the ink.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = (p) => fileURLToPath(new URL(p, import.meta.url)), dir = mkdtempSync(join(tmpdir(), 'inkman-')), OWN = ['asks', 'goes-down', 'waits'];
/** What it never does. */
const NEVER = /^(rest|climb.*|toss|.*-toss|.*drink|parry|bounce|clang|caught|dragged|take|push|receive|kindle|haul|sit-down|wake|glide|fall|land|lifts|roll.*|.*-roll|kill|backstab|.*-kill|.*-backstab|.*fall-hit|idle|.*-idle|guard-hit|down|rise|backstep|sit-table|wash|slab-.*)$/;
/** A copy of a file with other contents: `change` gets what is written in it. */
function copy(from, to, change) {
  const f = readFileSync(from), n = f.readUInt32LE(12), g = JSON.parse(f.subarray(20, 20 + n)), rest = f.subarray(20 + n); change(g);
  let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]);
  const h = Buffer.from(f.subarray(0, 20)); h.writeUInt32LE(20 + j.length + rest.length, 8); h.writeUInt32LE(j.length, 12); writeFileSync(to, Buffer.concat([h, j, rest]));
}
const plain = join(dir, 'plain.glb'), own = join(dir, 'own.glb'), all = join(dir, 'all.glb'); let names = [];
copy(here('hero.glb'), plain, (g) => {
  const had = g.asset.extras?.faint; if (!had) return; for (const k of ['nodes', 'meshes', 'materials']) g[k].length = had[k]; delete g.asset.extras;
  for (const q of g.nodes) if (q.children) { q.children = q.children.filter((c) => c < had.nodes); if (!q.children.length) delete q.children; }
});
copy(here('../../art-tool/build/sw-third/sw-moves-shadow.glb'), own, (g) => { g.animations = g.animations.filter((a) => OWN.includes(a.name)); });
const run = (...a) => execFileSync(process.execPath, a, { stdio: 'inherit' });
run(here('../../art-tool/clips.mjs'), plain, all, own);
copy(all, join(dir, 'names.glb'), (g) => { names = g.animations.map((a) => a.name).filter((n) => !NEVER.test(n)); });
// So dark that a raised arm is seen on the iron of the pan, which has grown darker since the first try.
process.env.TONE ??= '8,7,6';
run(here('../../art-tool/shade.mjs'), all, here('../assets/models/inkman.glb'), names.join());
