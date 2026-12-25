// node --experimental-transform-types check.mjs ice | match <from> <to> N [eye] | duo N : how far sweeping carries, and who wins.
import * as S from './stone.ts';
const [what = 'ice', A = '1', B = '10', N = '60'] = process.argv.slice(2); let sd = 5; const rnd = () => { sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0; return sd / 4294967296; };
const draw = { call: 0, x: S.TEE, y: 0, spin: 1, v: Math.sqrt(2 * S.DRAG * S.TEE), a: 0, aim: -1 };
if (what === 'ice') {
  const go = (from, secs, v = draw.v) => { const r = S.release({ ...draw, v }, 0), l = [r]; let used = 0, t = 0; while (S.tick(l, r, r.x >= from && used < secs ? 1 : 0)) { if (r.x >= from && used < secs) used += S.DT; t += S.DT; if (r.off) break; } return { x: r.x, y: r.y, t }; };
  const o = go(99, 0); console.log('unswept', o.x.toFixed(2), 'bend', o.y.toFixed(2), 'seconds', o.t.toFixed(1)); for (const [n, f, s] of [['from 7 m', 7, 9], ['past half', 14.2, 9], ['last 8 m', S.TEE - 8, 9], ['last 3 m', S.TEE - 3, 9], ['all the way', 0, 99]]) { const q = go(f, s); console.log(n, '+' + (q.x - o.x).toFixed(2), 'bend', q.y.toFixed(2)); }
}
/** One match: my eye against rival i. */
export function match(i, eye, trust = 0, two = false) {
  const f = S.RIVALS[i], my = { calls: S.ours(trust), hits: 0.25 }; let me = 0, he = 0, last = 1, end = 0, miss = 0, n = 0; const ends = [];
  while (end < S.ENDS || (me === he && end < S.ENDS + 3)) {
    let l = []; for (let k = 0; k < S.EACH * 2; k++) { const team = k % 2 === 0 ? 1 - last : last, mine = team === 0, left = Math.ceil((S.EACH * 2 - 1 - k) / 2), hammer = last === team, st = mine ? my : f.style, err = mine ? S.OURS : f.err, all = S.EACH * 2 - 1 - k, shot = S.captain(l, team, all, hammer, err, st, rnd); const r = S.release(shot, team, S.bell(rnd) * err * (shot.call === 1 ? 0.6 : 1), S.bell(rnd) * S.beside(err)); l.push(r); const ws = mine ? (two ? [S.sweeper(eye, rnd), S.sweeper(eye, rnd)] : [S.sweeper(eye, rnd)]) : [S.sweeper(f.eye, rnd)]; let t = 0; for (;;) { let p = 0; for (const w of ws) if (S.decide(w, t, l, r, shot, all, hammer, st, two && mine ? 0.75 : 1)) { p += ws.length > 1 ? 0.5 : 1; w.breath -= S.DT; } if (!S.tick(l, r, p)) break; t += S.DT; } S.tidy(l); if (mine && shot.call !== 1 && !r.hit && !r.off) { miss += Math.abs(r.x - shot.x); n++; } l = l.filter((s) => !s.off); void left; }
    const c = S.count(l); end++; if (c) { if (c.team === 0) me += c.n; else he += c.n; last = c.team === 0 ? 1 : 0; } ends.push(c ? (c.team === 0 ? c.n : -c.n) : 0);
  } return { win: me > he, me, he, miss: miss / Math.max(1, n), ends };
}
if (what === 'match') for (let i = +A - 1; i < +B; i++) { const trust = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18][i], out = []; for (const eye of process.argv[6] ? [+process.argv[6]] : [9, ...S.EYES]) { let w = 0, m = 0, a = 0, b = 0; for (let k = 0; k < +N; k++) { const q = match(i, eye, trust, process.argv[7] === 'two'); if (q.win) w++; m += q.miss; a += q.me; b += q.he; } out.push(`${Math.round((w / N) * 100)} (${(a / N).toFixed(1)}:${(b / N).toFixed(1)}, ${(m / N).toFixed(2)} m)`); } console.log(i + 1, out.join('  ')); }
