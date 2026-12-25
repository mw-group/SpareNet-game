// Writes what hill.py needs to know of every map: node blender/export.mjs > blender/hills.json
import { Game } from '../rules.ts';
import MAPS from '../content/hills.ts';
const r = (v) => Math.round(v * 1000) / 1000;
console.log(JSON.stringify(MAPS.map((m) => {
  const g = new Game(m);
  return {
    seed: m.seed, steps: m.steps, pads: m.pads, places: m.places,
    runs: g.runs.map((o) => ({ to: o.to.def.kind, from: o.from.def.kind, points: o.points.map((p) => [r(p.x), r(p.y)]), cells: Array.from(o.cells, (_, i) => { const p = g.spot(o, ((i + 0.5) / o.cells.length) * o.length); return [r(p.x), r(p.y)]; }) })),
  };
})));
