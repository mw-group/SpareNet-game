// Proves the rules and lets the computer play whole matches: node check-rules.mjs [matches of each kind]
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { Table, R, FOOT, HEAD, aimOf } = await import('./physics.ts');
const { newFrame, rack, judge, begin, targets, answer, dice, other, mustCall, fits, spot } = await import('./rules.ts');
const { think, SKILLS, pick } = await import('./brain.ts');
let bad = 0;
const ok = (what, is) => { if (!is) { bad++; console.log('WRONG ' + what); } else console.log('  ok  ' + what); };
const S = { aim: 0, power: 300, side: 0, high: 0 };
const table = (ids) => Table.of([0, ...ids].map((id, i) => ({ id, x: -1 + i * 0.12, y: 0.3 })));
const hit = (b) => ({ t: 'hit', at: 1, a: 0, b, v: 1 }), rail = (a) => ({ t: 'rail', at: 2, a, v: 1, jaw: false }), pot = (a, pocket = 0) => ({ t: 'pot', at: 3, a, pocket, v: 1 });
const run = (game, ids, notes, set = {}, shot = {}) => { const f = { ...newFrame(game, 0, 5), phase: 'play', hand: '', ...set }, a = table(ids), b = a.copy(); for (const n of notes) if (n.t === 'pot') b.ball(n.a).on = false; const r = judge(f, a, b, notes, { stroke: S, ...shot }); return { f, r, t: b }; };
const G = (a) => [a, a === 'solid' ? 'stripe' : 'solid'], all = [1, 2, 3, 8, 9, 10, 11];
{
  let q = run('eight', all, [hit(1), rail(1)]); ok('open table, nothing falls: the other one, no foul', q.f.turn === 1 && !q.r.foul && !q.f.hand);
  q = run('eight', all, [hit(1), pot(1)]); ok('first ball decides the groups and the player stays', q.f.turn === 0 && q.f.groups[0] === 'solid' && q.r.grouped);
  q = run('eight', all, [hit(1), pot(9), pot(1)]); ok('the first that falls decides', q.f.groups[0] === 'stripe' && q.f.turn === 0);
  q = run('eight', all, [hit(8), rail(8)]); ok('open table: the eight may not be hit first', q.r.foul === 'wrong' && q.f.hand === 'all' && q.f.turn === 1);
  q = run('eight', all, [hit(1), pot(1), pot(0)]); ok('cue ball down: foul, groups stay open, ball in hand', q.r.foul === 'scratch' && !q.f.groups && q.f.hand === 'all' && q.f.turn === 1);
  q = run('eight', all, [], {}); ok('nothing hit', q.r.foul === 'nohit');
  q = run('eight', all, [hit(1)]); ok('no cushion after the hit', q.r.foul === 'norail');
  q = run('eight', all, [rail(0), hit(1)]); ok('a cushion before the hit does not count', q.r.foul === 'norail');
  q = run('eight', all, [hit(9), pot(9)], { groups: G('solid') }); ok('wrong group first', q.r.foul === 'wrong' && q.f.turn === 1);
  q = run('eight', all, [hit(1), pot(9)], { groups: G('solid') }); ok('only the other one’s ball falls: his turn, no foul', !q.r.foul && q.f.turn === 1 && !q.f.hand);
  q = run('eight', all, [hit(1), pot(8)], { groups: G('solid') }); ok('eight too early loses', q.f.winner === 1 && q.f.why === 'early');
  q = run('eight', [1, 8, 9], [hit(1), pot(1), pot(8)], { groups: G('solid') }); ok('eight together with the last own ball loses', q.f.winner === 1 && q.f.why === 'early');
  q = run('eight', [8, 9], [hit(8), pot(8, 2)], { groups: G('solid') }, { call: 2 }); ok('eight in the named pocket wins', q.f.winner === 0 && q.f.why === 'eight');
  q = run('eight', [8, 9], [hit(8), pot(8, 3)], { groups: G('solid') }, { call: 2 }); ok('eight in another pocket loses', q.f.winner === 1 && q.f.why === 'pocket');
  q = run('eight', [8, 9], [hit(8), pot(8, 2), pot(0)], { groups: G('solid') }, { call: 2 }); ok('eight and cue ball lose', q.f.winner === 1 && q.f.why === 'foul8');
  q = run('eight', [8, 9], [hit(8), rail(0)], { groups: G('solid') }); ok('for the eight a pocket is named', mustCall({ ...q.f, turn: 0 }, q.t) && q.f.turn === 1);
  q = run('eight', all, [hit(1), pot(8)], { phase: 'break', hand: 'head' }); ok('eight on the break is put back, the breaker goes on or not by the other balls', q.t.ball(8).on && q.t.ball(8).x === FOOT && q.f.phase === 'play');
  q = run('eight', all, [hit(1), pot(9), pot(0)], { phase: 'break', hand: 'head' }); ok('cue ball down on the break: from behind the line', q.f.hand === 'head' && q.f.turn === 1);
  q = run('eight', all, [hit(1), rail(1), rail(2)], { phase: 'break', hand: 'head' }); ok('soft break: the other one chooses', q.f.phase === 'choice' && q.f.offer === 'soft' && q.f.turn === 1);
  const again = answer(q.f, 'back'); ok('and may rack and break himself', again && q.f.phase === 'break' && q.f.turn === 1 && again.balls.length === 16);
  q = run('eight', all, [hit(1), rail(1)], { hand: 'head' }); ok('from behind the line: a ball behind it may not be hit straight', q.r.foul === 'line');
  q = run('eight', all, [rail(0), hit(1), rail(1)], { hand: 'head' }); ok('but over a cushion', !q.r.foul);
}
{
  const ids = [2, 3, 5, 9];
  let q = run('nine', ids, [hit(3), rail(3)]); ok('nine-ball: the lowest first', q.r.foul === 'wrong' && q.f.hand === 'all');
  q = run('nine', ids, [hit(2), pot(5)]); ok('any ball may fall after it', !q.r.foul && q.f.turn === 0);
  q = run('nine', ids, [hit(2), pot(9)]); ok('the nine by way of the lowest wins', q.f.winner === 0 && q.f.why === 'nine');
  q = run('nine', ids, [hit(2), pot(9), pot(0)]); ok('with a foul the nine comes back', q.f.winner === null && q.t.ball(9).on);
  q = run('nine', ids, [hit(3), rail(3)], { fouls: [2, 0] }); ok('third foul in a row loses', q.f.winner === 1 && q.f.why === 'three');
  q = run('nine', ids, [hit(2), rail(2)], { fouls: [2, 0] }); ok('a good stroke wipes the fouls', q.f.fouls[0] === 0);
  q = run('nine', ids, [hit(2), pot(5)], { phase: 'break' }); ok('after the break a push is allowed', q.f.push && q.f.turn === 0);
  q = run('nine', ids, [], { push: true }, { push: true }); ok('a push needs no ball', !q.r.foul && q.f.phase === 'choice' && q.f.offer === 'push' && q.f.turn === 1);
  answer(q.f, 'back'); ok('and the other one may give it back', q.f.turn === 0 && q.f.phase === 'play' && !q.f.push);
  q = run('nine', ids, [pot(9)], { push: true }, { push: true }); ok('the nine on a push comes back', q.t.ball(9).on && q.f.winner === null);
}
for (const g of ['eight', 'nine']) { let fine = true; for (let s = 1; s < 200; s++) { const t = rack(g, s * 77); for (const a of t.balls) for (const b of t.balls) if (a.id < b.id && Math.hypot(a.x - b.x, a.y - b.y) < 2 * R) fine = false; const at = (id) => t.ball(id); if (g === 'nine' ? at(1).x > FOOT + 0.001 || Math.abs(at(9).y) > 0.001 : Math.abs(at(8).y) > 0.001) fine = false; } ok(`rack for ${g}`, fine); }
{ const t = table([1, 2]); t.ball(1).x = FOOT; t.ball(1).y = 0; t.ball(2).on = false; spot(t, 2); ok('a ball put back behind one on the spot', t.ball(2).x > FOOT + 2 * R - 0.001 && t.ball(2).x < FOOT + 2 * R + 0.002); }

const N = +(process.argv[2] ?? 4);
for (const g of ['eight', 'nine']) for (const [a, b] of [[0, 0], [1, 1], [2, 2], [2, 1], [1, 0]]) {
  let wins = [0, 0], strokes = 0, fouls = {}, whys = {}, longest = 0, slow = 0, total = 0, pots = 0, sure = 0;
  for (let n = 0; n < N; n++) {
    const rnd = dice(1000 + n * 97 + a * 7 + b), f = newFrame(g, n % 2, 40 + n); let t = rack(g, f.seed), k = 0;
    while (f.phase !== 'over' && k++ < 260) {
      if (f.phase === 'choice') { const w = pick(f, t); t = answer(f, w) ?? t; continue; }
      const t0 = performance.now(), it = think(f, t, SKILLS[f.turn ? b : a], rnd); let s; for (;;) { const t1 = performance.now(), x = it.next(); slow = Math.max(slow, performance.now() - t1); if (x.done) { s = x.value; break; } }
      const ms = performance.now() - t0; longest = Math.max(longest, ms); total += ms;
      if (s.place && !fits(f, t, s.place[0] / 1e6, s.place[1] / 1e6)) { bad++; console.log('WRONG place', s, f); }
      const was = t.copy(); if (mustCall(f, t) && s.call === undefined) { bad++; console.log('WRONG no call'); } begin(t, s); t.finish(); const r = judge(f, was, t, t.notes, s); strokes++; if (r.foul) fouls[r.foul] = (fouls[r.foul] ?? 0) + 1; if (r.down.length) pots++;
    }
    if (f.phase !== 'over') { bad++; console.log('WRONG no end', g, a, b, n); } else { wins[f.winner]++; whys[f.why] = (whys[f.why] ?? 0) + 1; }
  }
  console.log(`${g} ${a} against ${b}: ${wins.join(' : ')}, ${(strokes / N).toFixed(0)} strokes, falls ${(100 * pots / strokes).toFixed(0)}%, fouls ${JSON.stringify(fouls)}, ends ${JSON.stringify(whys)}, thinks ${(total / strokes).toFixed(0)} ms, at most ${longest.toFixed(0)}, one try ${slow.toFixed(0)}`);
}
console.log(bad ? bad + ' wrong' : 'all good'); if (bad) process.exitCode = 1;
