// Looks whether gates, stones, fields and ditches stand far enough apart to be hit with a finger, and inside the picture.
import { Game } from "./rules.ts";
import MAPS from "./content/hills.ts";
const S = 58;
MAPS.forEach((map, m) => {
  const g = new Game(map), bad = [], h = (x, y) => map.steps.reduce((z, b, k) => z + (y > b + 0.34 * Math.sin(x * 0.55 + k * 1.7) + 0.13 * Math.sin(x * 1.25 + k * 2.9) ? 0.9 : 0), 0);
  const at = (x, y) => ({ x: x * S, y: -335 + y * S * 0.8 + h(x, y) * S * 0.6 }), far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const gates = g.runs.filter((r) => r.gate).map((r) => { const p = g.spot(r, r.board); return { n: r.def.from + ">" + r.def.to, ...at(p.x, p.y) }; });
  const pads = map.pads.map(([x, y], i) => ({ n: "pad" + i, ...at(x, y), px: x, py: y }));
  const say = (a, b, least) => { const d = far(a, b); if (d < least) bad.push(`${a.n} ${b.n} ${Math.round(d)}`); };
  gates.forEach((a, i) => gates.slice(i + 1).forEach((b) => say(a, b, 68)));
  pads.forEach((a, i) => { gates.forEach((b) => say(a, b, 76)); pads.slice(i + 1).forEach((b) => say(a, b, 84)); });
  for (const p of pads) {
    let d = 9, way = "";
    for (const r of g.runs) for (let s = 0; s <= r.length; s += 0.1) { const q = g.spot(r, s), e = Math.hypot(q.x - p.px, q.y - p.py); if (e < d) { d = e; way = r.def.from + ">" + r.def.to; } }
    if (d < 0.9 || d > 2) bad.push(`${p.n} is ${d.toFixed(2)} from ditch ${way}`);
    for (const f of map.places) if (f.kind === "field" || f.kind === "pond") { const e = Math.hypot((p.px - f.x) / (f.kind === "field" ? 2.35 : 1.85), (p.py - f.y) / 1.4); if (e < 1) bad.push(`${p.n} in ${f.id} ${e.toFixed(2)}`); }
  }
  for (const o of [...gates, ...pads]) if (Math.abs(o.x) > 580 || o.y > 285 || o.y < -285 || (o.x < -370 && o.y > 240) || (o.x > 460 && o.y > 240)) bad.push(`${o.n} at the rim ${Math.round(o.x)},${Math.round(o.y)}`);
  map.places.forEach((a, i) => map.places.slice(i + 1).forEach((b) => { if (a.kind === "field" && b.kind === "field" && Math.abs(a.x - b.x) < 3.75 && Math.abs(a.y - b.y) < 2) bad.push(`${a.id} ${b.id}`); }));
  const pieces = g.runs.reduce((a, r) => a + r.cells.length, 0) + map.places.filter((p) => p.kind === "fork" || p.kind === "spring").length;
  if (pieces > 144) bad.push(pieces + " pieces");
  console.log(m + 1, bad.length ? bad.join(" | ") : "ok", `(${pieces})`);
});
