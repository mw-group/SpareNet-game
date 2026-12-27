// Gives a model file its parts twice more, see-through, for the hero and what he holds when the eye is close behind him. The new parts lie
// on the same corners and the same picture, so the file grows by a few KB only. To be run on every new file of the hero's and of a weapon:
//   node art/faint.mjs <file.glb>...        (written in place; a file that has them already is made anew)
// The parts are called <part>~1 and <part>~2; faint.ts shows them. Of him only the outermost layer is seen (`_veil`), not his legs through
// the coat; what he holds goes fainter still where it is nearer to the eye than 0.8 m (`_veilnear`). Both need 'lit' among the effects in main.ts.
import { readFileSync, writeFileSync } from 'node:fs';

/** What is left of him at each step. */
const LEFT = [0.62, 0.33];

/** Parts of the hero's own file that he holds. */
const HELD = new Set(['sword']);
/** Clothes in files of their own (art/wear.py) are drawn like the hero himself. */
const WORN = /^[a-z]+-(head|body|arms|legs)$/;

for (const name of process.argv.slice(2)) {
  const file = readFileSync(name), size = file.readUInt32LE(12), g = JSON.parse(file.subarray(20, 20 + size)), rest = file.subarray(20 + size);
  const had = g.asset.extras?.faint;
  if (had) { g.nodes.length = had.nodes; g.meshes.length = had.meshes; g.materials.length = had.materials; for (const n of g.nodes) if (n.children) { n.children = n.children.filter((c) => c < had.nodes); if (!n.children.length) delete n.children; } }
  const own = { nodes: g.nodes.length, meshes: g.meshes.length, materials: g.materials.length };
  LEFT.forEach((left, k) => {
    const made = new Map(), hero = g.nodes.some((n) => n.name === 'part-body' || (n.skin !== undefined && WORN.test(n.name)));
    const paint = (i, near) => {
      const key = i + (near ? 'n' : ''); if (made.has(key)) return made.get(key); const m = g.materials[i], p = m.pbrMetallicRoughness ?? {}, c = p.baseColorFactor ?? [1, 1, 1, 1]; made.set(key, g.materials.length);
      g.materials.push({ ...m, name: `${m.name}~${k + 1}${near ? '_veilnear' : '_veil'}`, alphaMode: 'BLEND', alphaCutoff: undefined, doubleSided: false, pbrMetallicRoughness: { ...p, baseColorFactor: [c[0], c[1], c[2], c[3] * left] } }); return g.materials.length - 1;
    };
    for (let i = 0; i < own.nodes; i++) {
      const n = g.nodes[i]; if (n.mesh === undefined) continue; const m = g.meshes[n.mesh];
      g.meshes.push({ name: `${m.name}~${k + 1}`, primitives: m.primitives.map((q) => ({ ...q, material: paint(q.material ?? 0, !hero || HELD.has(n.name)) })) });
      // Below the part itself, so that it goes wherever that goes.
      g.nodes.push({ name: `${n.name}~${k + 1}`, mesh: g.meshes.length - 1, ...(n.skin === undefined ? {} : { skin: n.skin }) }); (n.children ??= []).push(g.nodes.length - 1);
    }
  });
  g.asset.extras = { ...g.asset.extras, faint: own };
  let text = Buffer.from(JSON.stringify(g)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 0x20)]);
  const head = Buffer.from(file.subarray(0, 20)); head.writeUInt32LE(20 + text.length + rest.length, 8); head.writeUInt32LE(text.length, 12);
  writeFileSync(name, Buffer.concat([head, text, rest])); console.log(`${name}: ${file.length} -> ${20 + text.length + rest.length}, parts ${g.nodes.slice(0, own.nodes).filter((n) => n.mesh !== undefined).map((n) => n.name).join(' ')}`);
}
