// `node check.mjs`: walks through everything that can be done in every chapter and prints the earliest arrival, alone, with the
// favour, with each tool, and backwards (from the goal to the start).
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts');
const WANT = ['15:30', '15:30', '16:00', '14:00', '17:00', '15:30', '15:00', '16:00', '16:30', '16:00', '17:00', '19:00'], KIND = ['', '16:30', '17:00', '15:30', '17:30', '18:30', '18:00', '18:00', '20:30', '20:00', '21:00', '21:00'];
/** The earliest moment the umbrella lies at the goal; tools: which may be used, once each. */
export function best(c, { favour = false, tools = [] } = {}) {
  let layer = new Map([[`${c.start}|-1|0|`, { s: { t: 0, stop: c.start, hand: -1 }, wet: 0, used: '', way: [] }]]);
  const seen = new Set(); let queue = [...layer.values()];
  while (queue.length) {
    queue.sort((a, b) => a.s.t - b.s.t); const q = queue.shift(), key = `${q.s.t}|${q.s.stop}|${q.s.hand}|${q.wet}|${q.used}`; if (seen.has(key)) continue; seen.add(key);
    if (q.s.hand < 0 && q.s.stop === c.goal && (!favour || q.wet > 1)) return q; if (q.s.t >= c.sky.length) continue;
    for (const { act, tool } of R.choices(c, q.s)) { if (tool && (!tools.includes(tool) || q.used.includes(tool))) continue; const n = R.step(c, q.s, act), held = act.kind === 'take' ? act.who : act.kind === 'stay' ? q.s.hand : -1; queue.push({ s: n, wet: Math.min(2, q.wet + (favour && held === c.favour && c.sky[q.s.t] === 'r' ? 1 : 0)), used: tool ? [...q.used.split(',').filter(Boolean), tool].sort().join() : q.used, way: [...q.way, act.kind === 'take' ? c.walkers[act.who].who : act.kind] }); }
  }
  return null;
}
const show = (q) => q ? R.clock(q.s.t - 1) : '--';
if (process.argv[1].endsWith('check.mjs')) {
  const TURN = ['15:00', '14:00', '14:30', '17:30', '16:30', '14:00', '12:30', '12:30', '16:00', '17:00', '12:00', '20:00'];
  R.CHAPTERS.forEach((c, i) => { const q = best(c); console.log(String(i + 1).padStart(2), 'half hours', c.sky.length, 'best', show(q), WANT[i], '| favour', c.favour < 0 ? '-' : show(best(c, { favour: true })), KIND[i], '|', R.TOOLS.map((t) => t + ' ' + show(best(c, { tools: [t] }))).join(' '), '| back', show(best(R.BACK[i])), TURN[i], '|', q?.way.join(' ')); });
  const q = best(R.LESSON); console.log('lesson', show(q), '12:30', q?.way.join(' '));
}
