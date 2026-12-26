// Proves the sketch of the big map: node map/check-plan.mjs
// Goes through every state the world can be in (where one stands, how the balance leans, what has been opened).
import { PLACES, WAYS, GREAT, SIGHTS, SOLIDS, START, END, highPan, lowPan } from './plan.mjs';

let bad = 0;
const fault = (s) => { bad++; console.log('BAD ', s); };
const locked = WAYS.filter((w) => w.opens !== 'free').map((w) => w.key);
const id = (s) => `${s.at}|${s.stage}|${s.open}`;

/** Every step out of a state. `strong`: whether one has weight enough for the ways that ask for it. */
function steps(s, strong) {
  const out = [], great = GREAT.find((g) => g.at === s.at && g.to === s.stage + 1);
  if (great) out.push({ ...s, stage: great.to, by: `[${great.zh}]` });
  for (const w of WAYS) {
    if (w.stages && !w.stages.includes(s.stage)) continue;
    const bit = w.opens === 'free' ? 0 : 1 << locked.indexOf(w.key), known = !bit || (s.open & bit) !== 0;
    const go = (end, to, asks) => {
      if (asks === 'heavy' && !strong) return;
      if (!known && w.opens !== end) return;
      out.push({ at: to, stage: s.stage, open: s.open | bit, by: PLACES[to].zh });
    };
    if (s.at === w.a) go('a', w.b, w.down);
    if (s.at === w.b && !w.one) go('b', w.a, w.up);
  }
  return out;
}

function explore(strong) {
  const all = new Map(), first = { at: START, stage: 0, open: 0 }, queue = [first];
  all.set(id(first), { s: first, next: [], from: null });
  for (let i = 0; i < queue.length; i++) {
    const here = all.get(id(queue[i]));
    for (const n of steps(queue[i], strong)) {
      if (!all.has(id(n))) { all.set(id(n), { s: n, next: [], from: id(queue[i]) }); queue.push(n); }
      here.next.push(id(n));
    }
  }
  return all;
}
/** All states from which a state that satisfies `goal` can still be reached. */
function canReach(all, goal) {
  const back = new Map(), ok = new Set(), queue = [];
  for (const [k, v] of all) {
    for (const n of v.next) { if (!back.has(n)) back.set(n, []); back.get(n).push(k); }
    if (goal(v.s)) { ok.add(k); queue.push(k); }
  }
  while (queue.length) for (const k of back.get(queue.pop()) ?? []) if (!ok.has(k)) { ok.add(k); queue.push(k); }
  return ok;
}

for (const w of WAYS) if (!['door', 'ladder', 'lift', 'slide'].includes(w.seam?.[0]) || !w.seam[1]) fault(`${w.zh} has no narrow place to change areas at`);

for (const strong of [false, true]) {
  const all = explore(strong), seen = new Set([...all.values()].map((v) => v.s.at));
  for (const [key, p] of Object.entries(PLACES)) if (!seen.has(key) && (p.must || strong)) fault(`${p.zh} is never reached (${strong ? 'with' : 'without'} weight)`);
  const end = canReach(all, (s) => s.at === END), home = canReach(all, (s) => s.at === START);
  for (const [k] of all) { if (!end.has(k)) fault('the end is out of reach from ' + k); if (!home.has(k)) fault('no way back to the first lamp from ' + k); }
  // Weight can be lost anywhere: whoever went down heavy must come home light. A state seen heavy must have a light way home.
  if (strong) for (const [k, v] of all) {
    const been = new Set([k]), queue = [v.s];
    let ok = false;
    for (let i = 0; i < queue.length && !ok; i++) { if (queue[i].at === START) ok = true; for (const n of steps(queue[i], false)) if (!been.has(id(n))) { been.add(id(n)); queue.push(n); } }
    if (!ok) fault('whoever loses his weight is shut in at ' + k);
  }
  for (let stage = 0; stage < 4; stage++) {
    const at = new Set([...all.values()].filter((v) => v.s.stage === stage).map((v) => PLACES[v.s.at].zh));
    console.log(`${strong ? 'heavy' : 'light'}  stage ${stage}: ${at.size} places  ${[...at].join(' ')}`);
  }
  if (!strong) {
    const goal = [...all].find(([, v]) => v.s.at === END), line = [];
    for (let k = goal[0]; k; k = all.get(k).from) if (all.get(k).s.by) line.unshift(all.get(k).s.by);
    console.log('shortest line to the end:', PLACES[START].zh, line.join(' > '));
  }
}

for (const [key, p] of Object.entries(PLACES)) { const n = WAYS.filter((w) => w.a === key || w.b === key).length; if (n < 2) fault(`${p.zh} has only ${n} way`); }
for (let stage = 0; stage < 4; stage++) {
  const open = WAYS.filter((w) => !w.stages || w.stages.includes(stage)), places = new Set(open.flatMap((w) => [w.a, w.b]));
  console.log(`stage ${stage}: high pan ${highPan(stage)} m, low pan ${lowPan(stage)} m; ${open.length} ways between ${places.size} places`);
}
console.log('moments of "so it is here":', WAYS.filter((w) => w.aha).length);

/** Whether the line from p to q passes through a box; a little is left free at both ends. */
function hits(p, q, [x0, x1, y0, y1, z0, z1]) {
  let a = 0.03, b = 0.97;
  for (const [i, lo, hi] of [[0, x0, x1], [1, y0, y1], [2, z0, z1]]) {
    const d = q[i] - p[i];
    if (Math.abs(d) < 1e-9) { if (p[i] < lo || p[i] > hi) return false; continue; }
    const t = [(lo - p[i]) / d, (hi - p[i]) / d].sort((m, n) => m - n);
    a = Math.max(a, t[0]); b = Math.min(b, t[1]);
  }
  return a < b;
}
const lift = (v, pan, stage) => [v[0], v[1] + (pan === 'high' ? highPan(stage) : pan === 'low' ? lowPan(stage) : 0), v[2]];
for (const s of SIGHTS) {
  const from = lift(s.from, s.own ? s.pan : '', s.stage), to = lift(s.to, s.own ? '' : s.pan, s.stage);
  const d = Math.round(Math.hypot(to[0] - from[0], to[1] - from[1], to[2] - from[2])), up = Math.round(Math.atan2(to[1] - from[1], Math.hypot(to[0] - from[0], to[2] - from[2])) * 57.3);
  if (SOLIDS.some((b) => hits(from, to, b))) fault('something stands in the way: ' + s.say);
  else console.log(`sees ${d} m, ${up} deg: ${s.say}`);
}
console.log(bad ? `BAD  ${bad} faults` : 'ok   the sketch holds together');
process.exit(bad ? 1 : 0);
