#!/usr/bin/env node
// Proves the 24 maps:  node games/subgame/fewer-roads/check-maps.mjs
//   1. the old textbook town gives 65 and 80 minutes;
//   2. every average and every best answer is the one written in the table, and nothing else reaches the goal;
//   3. somebody who thinks (shuts the narrow road with the most cars, keeps what helps, looks for the second) and listens to
//      the driver on the fourth and eighth day passes every map within nine days;
//   4. roads that cross on the drawing are listed.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, context, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { MAPS } = await import('./maps.ts');
const { settle, everyShut, goalOf, clue, cutOff } = await import('./rules.ts');
const { roadShape } = await import('./plan.ts');

let faults = 0;
const fault = (t) => { faults++; console.log('  FAULT ' + t); };
const near = (a, b, d = 0.051) => Math.abs(a - b) <= d;

// 4000 cars from S to T: S-A x/100, A-T 45, S-B 45, B-T x/100, A-B 0. One unit is 100 cars.
const old = { signs: 1, now: 0, best: 0, shut: [], trips: [[0, 3, 40]], roads: [[0, 1, 0, 1], [1, 3, 45, 0], [0, 2, 45, 0], [2, 3, 0, 1], [1, 2, 0, 0]] };
if (!near(settle(old, []).average, 80) || !near(settle(old, [4]).average, 65)) fault('textbook town: ' + settle(old, []).average + ', ' + settle(old, [4]).average);

const same = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
let within = 0, open = 0;
MAPS.forEach((town, m) => {
  const now = settle(town, []).average, all = everyShut(town, town.signs), pass = all.filter((x) => x.average <= goalOf(town) + 1e-6);
  if (!near(now, town.now)) fault(`map ${m + 1}: starts at ${now.toFixed(2)}, table ${town.now}`);
  if (!near(all[0].average, town.best)) fault(`map ${m + 1}: best ${all[0].average.toFixed(2)}, table ${town.best}`);
  if (pass.length !== town.shut.length || !pass.every((p) => town.shut.some((s) => same(s, p.shut)))) fault(`map ${m + 1}: passes ${JSON.stringify(pass)}, table ${JSON.stringify(town.shut)}`);
  // The thinking player.
  const day0 = settle(town, []), rank = (day) => town.roads.map((r, i) => i).filter((i) => town.roads[i][3] >= 1).sort((a, b) => Math.max(day.load[b * 2], day.load[b * 2 + 1]) - Math.max(day.load[a * 2], day.load[a * 2 + 1]));
  let kept = [], base = day0, tried = new Set(), day = 0, known = [];
  while (day < 40) {
    if (day >= 3 && !known.length) { known = [clue(town, false)]; if (!kept.includes(known[0])) kept = [...known]; base = settle(town, kept); }
    if (day >= 7 && town.signs > 1 && known.length < 2) { known = [clue(town, false), clue(town, true)]; }
    let shut = known.length === town.signs ? known : null;
    if (!shut) {
      const more = kept.length < town.signs ? kept : known;
      const next = [...rank(base), ...town.roads.map((r, i) => i)].find((r) => !more.includes(r) && !tried.has([...more, r].sort().join()) && cutOff(town, [...more, r]) < 0);
      if (next === undefined) { kept = known; tried = new Set(); if (day > 30) break; day++; continue; }
      shut = [...more, next];
    }
    tried.add([...shut].sort().join());
    day++;
    const t = settle(town, shut);
    if (t.average <= goalOf(town) + 1e-6) break;
    if (t.average < base.average - 0.05 && shut.length < town.signs) { kept = shut; base = t; }
  }
  if (day > 9) fault(`map ${m + 1}: the thinking player needs ${day} days`);
  if (day <= 9) within++;
  if (day <= 3) open++;
  // Crossing roads.
  const lines = town.roads.map((r, i) => roadShape(m, i)), cross = [];
  for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
    const a = town.roads[i], b = town.roads[j];
    if ([b[0], b[1]].includes(a[0]) || [b[0], b[1]].includes(a[1])) continue;
    let low = 1e9;
    for (const p of lines[i]) for (const q of lines[j]) low = Math.min(low, Math.hypot(p.x - q.x, p.y - q.y));
    if (low < 30) cross.push(`${i}x${j}`);
  }
  console.log(`map ${m + 1}: ${now.toFixed(1)} -> ${all[0].average.toFixed(1)}, next ${all.find((x) => x.average > goalOf(town)).average.toFixed(1)}, ${all.length} ways, thinking ${day} days${cross.length ? ', CROSSING ' + cross : ''}`);
});
console.log(`${within} of 24 within nine days, ${open} before the driver speaks. ${faults} faults`);
process.exit(faults ? 1 : 0);
