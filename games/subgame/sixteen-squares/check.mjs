// Walks every course with the real rules: the best that can be left, the least one can start with, and three kinds of players.
//   node --experimental-strip-types --no-warnings check.mjs [times]
import { registerHooks } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { build, Walk, wide, high } = await import('./run.ts'), { LEVELS, DOORS } = await import('./levels.ts');
/** Walks past thing i from its near side with n squares, `drop` put down first. h: how the hand errs. Returns the squares left, or 0. */
export function pass(course, i, n, drop, h = {}) {
  const p = course.places[i], w = new Walk(course, n), t = p.item, side = t[0] === 'wall', next = course.places[i + 1]?.x0 ?? course.goal; w.x = p.x0 - 6; w.y = p.y; w.from = p.y;
  const early = h.early ?? 0, late = h.late ?? 0; let gone = 0, wait = 0, d = drop;
  const x1 = Math.min(p.x1 + 3, next - 2.5);
  for (let f = 0; f < 120 * 20; f++) {
    let jump = false, put = false;
    if (d > 0 && f % 12 === 0) { put = true; d--; }
    if (t[0] === 'gap' && w.ground && d <= 0 && w.x < p.x1 && w.x > p.x0 + 0.86 - early) jump = true;
    if (side && w.ground && w.y < p.y + t[1] - 0.1 && w.x + wide(w.n) / 2 > p.x0 - 0.6 - early) jump = true;
    if (!w.ground && !jump) {
      if (side) { if (w.vy < (h.top ?? 0) && w.y < p.y + t[1] + 0.02) wait++; else wait = 0; if (wait > late * 120) { jump = true; wait = 0; } }
      if (t[0] === 'gap' && w.vy < 0 && w.x < p.x1 - 0.9 && w.y + w.vy * (late + 1 / 120) < p.y - (h.deep ?? 0) && w.y > p.y - 8) jump = true;
    }
    w.tick({ x: d > 0 ? 0 : 1, jump: jump, drop: put }); gone = w.n;
    if (w.over) return w.news.at(-1).what === 'goal' ? gone : 0;
    if (w.x > x1 && w.ground && w.y >= (p.item[0] === 'shaft' ? -99 : p.y)) return gone;
    if (w.news.some((e) => e.what === 'blown')) return 0;
  }
  return 0;
}
const DEEPS = [0, 0.5, 1, 1.5];
/** For every number at the start of each thing the most that can be left after it. */
export function best(items, slack = 1) {
  const c = build(items), rows = [];
  items.forEach((t, i) => { const row = Array(17).fill(0); for (let n = 2; n <= 16; n++) for (let d = 0; d <= n - 2; d++) for (const deep of t[0] === 'gap' ? DEEPS.slice(0, slack ? 1 : 4) : [0]) row[n] = Math.max(row[n], pass(c, i, n, d, { deep: deep })); rows.push(row); });
  const run = (n) => rows.reduce((m, r) => m ? r[m] : 0, n), need = rows.map((_, i) => { for (let n = 2; n <= 16; n++) if (rows.slice(i).reduce((m, r) => m ? r[m] : 0, n)) return n; return 99; });
  // More at the start of a thing is never worse: one may put some down. So the greedy walk is the best walk.
  return { left: run(16), least: need[0], need: need, rows: rows };
}
if (import.meta.main ?? process.argv[1]?.endsWith('check.mjs')) {
  let sum = 0; console.log(Array.from({ length: 15 }, (_, i) => high(16 - i).toFixed(1)).join(' '));
  const out = LEVELS.map((l, k) => { const a = best(l), b = best(l, 0); sum += a.left; console.log(k + 1, JSON.stringify(l).replace(/"/g, ''), 'left', a.left, 'least', a.least, 'needs', a.need.join(), '| daring', b.left, b.least); return a; });
  if (process.argv.includes('--write')) { const f = new URL('levels.ts', import.meta.url), t = readFileSync(f, 'utf8'), i = t.indexOf('export const BEST'), j = t.indexOf('= [\n', i) + 4; writeFileSync(f, t.slice(0, j) + out.map((o) => `  { left: ${o.left}, least: ${o.least}, need: [${o.need.join(', ')}] },\n`).join('') + '];\n'); }
  console.log('all', sum, DOORS.map((d) => [d.need, out.slice(0, d.at).reduce((m, o) => m + o.left, 0)].join(' of ')).join('; '));
}
