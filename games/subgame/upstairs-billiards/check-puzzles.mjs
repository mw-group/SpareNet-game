// Proves that every trick shot can be done, with the real balls.
//
//   node check-puzzles.mjs              play the strokes in content/puzzles.ts again
//   node check-puzzles.mjs --find 3,7   look for strokes for these (numbers from 1; no list: all without one)
//
// For one shot it tries aims, strengths and places of the tip, and keeps the one that forgives most; for several shots
// it looks ahead step by step. `open` says how far the aim may stray, in degrees.
import { readFileSync, writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { availableParallelism } from 'node:os';
import { isMainThread, parentPort, Worker } from 'node:worker_threads';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { lines } = await import('./brain.ts');
const { aimOf } = await import('./physics.ts');
const { check, lay } = await import('./puzzles.ts');
const { default: PUZZLES, ways: known } = await import('./content/puzzles.ts');

const FILE = new URL('./content/puzzles.ts', import.meta.url);
const wrap = (a) => ((Math.round(a) % 3600000) + 3600000) % 3600000;
function hit(p, t, stroke, used) { const q = t.copy(); q.strike(stroke); q.finish(25); return { t: q, v: check(p, t, q, q.notes, used) }; }

/** Degrees round this aim in which it still works. */
function room(p, t, s, used, good) { let n = 0; for (const d of [-1, 1]) for (let i = 1; i < 60; i++) { if (hit(p, t, { ...s, aim: wrap(s.aim + d * i * 400) }, used).v !== good) break; n++; } return n * 0.04; }

function find(p) {
  const until = Date.now() + 40000, tips = [[0, 0], [0, -45], [0, 45], [0, -85], [0, 85], [55, 0], [-55, 0]], start = lay(p);
  let rnd = 12345; const dice = () => (rnd = (rnd * 48271) % 2147483647) / 2147483647;
  if (p.shots === 1) {
    let best = null; const c = start.ball(0);
    const direct = !p.kick;
    while (Date.now() < until) {
      const b = p.balls[Math.floor(dice() * p.balls.length)], to = aimOf(b[1] - c.x, b[2] - c.y), d = Math.hypot(b[1] - c.x, b[2] - c.y);
      if (direct && p.first && b[0] !== p.first) continue;
      const aim = direct ? to + (dice() * 2 - 1) * Math.asin(Math.min(1, 0.057 / d)) * 57.3 * 10000 : dice() * 3600000;
      const [side, high] = tips[Math.floor(dice() * tips.length)], s = { aim: wrap(aim), power: Math.round(60 + 840 * dice() ** 1.5), side, high };
      if (hit(p, start, s, 1).v !== 'done') continue;
      const open = room(p, start, s, 1, 'done');
      if (!best || open > best.open) best = { open, way: [s] };
      if (best.open > 1.2) break;
    }
    return best;
  }
  // Several shots: go forward, forget what leads nowhere.
  let best = null;
  const go = (t, used, way, open) => {
    if (Date.now() > until || (best && best.open > 0.5)) return;
    const c = t.ball(0), ids = p.pot.filter((id) => t.ball(id).on), may = p.order ? [Math.min(...ids)] : ids, tries = [];
    for (const l of lines(t, may, c.x, c.y)) for (const [side, high] of tips) for (const power of [110, 170, 240, 330, 450, 600]) tries.push({ aim: wrap(aimOf(l.gx - c.x, l.gy - c.y) + (dice() - 0.5) * 6000), power: Math.round(power * (0.9 + 0.2 * dice())), side, high });
    tries.sort(() => dice() - 0.5);
    for (const s of tries.slice(0, used === 1 ? 400 : 60)) {
      const r = hit(p, t, s, used);
      if (r.v !== 'on' && r.v !== 'done') continue;
      const w = Math.min(open, room(p, t, s, used, r.v));
      if (best && w <= best.open) continue;
      if (r.v === 'done') { best = { open: w, way: [...way, s] }; if (w > 0.5) return; } else if (w > 0.1 || p.shots > 3) go(r.t, used + 1, [...way, s], w);
      if (Date.now() > until) return;
    }
  };
  while (Date.now() < until && !(best && best.open > 0.5)) go(start, 1, [], 99);
  return best;
}

if (!isMainThread) { parentPort.on('message', (i) => parentPort.postMessage([i, find(PUZZLES[i])])); }
else {
  const ways = [...known], at = process.argv.indexOf('--find');
  if (at > 0) {
    const list = process.argv[at + 1] ? process.argv[at + 1].split(',').map((n) => n - 1) : PUZZLES.map((_, i) => i).filter((i) => !ways[i]);
    await Promise.all(Array.from({ length: Math.max(1, Math.min(5, availableParallelism() - 3, list.length)) }, () => new Promise((done) => {
      const w = new Worker(new URL(import.meta.url)), next = () => { if (list.length) w.postMessage(list.shift()); else { w.terminate(); done(); } };
      w.on('message', ([i, r]) => { console.log(i + 1, PUZZLES[i].name[0], r ? `open ${r.open.toFixed(2)}` : 'NOT FOUND'); ways[i] = r && { open: Math.round(r.open * 100) / 100, way: r.way }; next(); });
      next();
    })));
    const text = readFileSync(FILE, 'utf8'), head = text.indexOf('= [\n', text.indexOf('export const ways')) + 4;
    writeFileSync(FILE, text.slice(0, head) + PUZZLES.map((_, i) => '  ' + JSON.stringify(ways[i] ?? { open: 0, way: [] }) + ',\n').join('') + text.slice(text.indexOf('];\n', head)));
  }
  let bad = 0;
  PUZZLES.forEach((p, i) => { let t = lay(p), v = 'none'; (ways[i]?.way ?? []).forEach((s, k) => { const r = hit(p, t, s, k + 1); t = r.t; v = r.v; }); if (v !== 'done') { bad++; console.log('WRONG', i + 1, p.name[0], v); } });
  console.log(bad ? `${bad} of ${PUZZLES.length} not proven` : `all ${PUZZLES.length} trick shots can be done`);
  process.exitCode = bad ? 1 : 0;
}
