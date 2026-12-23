// Proves the balls: node check-balls.mjs. Known results of the textbooks, and that a stroke repeats exactly.
const { Table, R, LONG, WIDE, POCKETS, turned, aimOf, speedOf } = await import('./physics.ts');
let bad = 0;
const near = (what, got, want, off) => { const ok = Math.abs(got - want) <= off; if (!ok) bad++; console.log(`${ok ? '  ok ' : 'WRONG'} ${what}: ${got.toFixed(4)} (wanted ${want} ± ${off})`); };
const deg = (x, y) => (Math.atan2(y, x) * 180) / Math.PI;
for (let a = 0; a < 3600000; a += 12345) { const [c, s] = turned(a), r = (a / 10000) * Math.PI / 180; if (Math.abs(c - Math.cos(r)) > 1e-10 || Math.abs(s - Math.sin(r)) > 1e-10) { bad++; console.log('WRONG turned', a); break; } }
const power = (v) => { let p = 1; while (speedOf(p) < v) p++; return p; };

{ // A ball struck in the middle slides, then rolls with 5/7 of its speed.
  const t = Table.of([{ id: 0, x: -1.1, y: 0 }]); t.strike({ aim: 0, power: power(2), side: 0, high: 0 });
  const v0 = t.ball(0).vx, b = t.ball(0); while (Math.abs(b.vx - R * b.wy) > 1e-7) t.step();
  near('rolls after sliding with 5/7 of the speed', b.vx / v0, 5 / 7, 0.002);
}
{ // Rolling, cut half a ball: the cue ball leaves about 33 to 34 degrees off its line; the hit ball along the centres.
  const b0 = Table.of([{ id: 0, x: -0.6, y: 0 }, { id: 1, x: 0, y: R }]), a = b0.ball(0);
  Object.assign(a, { vx: 1.6, wy: 1.6 / R, live: true }); b0.moving = 1;
  while (!b0.notes.length) b0.step(); const o = b0.ball(1); near('half-ball hit sends the ball at 30 degrees, a little thrown', deg(o.vx, o.vy), 29, 2.5);
  while (Math.abs(a.vx - R * a.wy) + Math.abs(a.vy + R * a.wx) > 1e-6) b0.step(); near('rolling half-ball hit turns the cue ball', Math.abs(deg(a.vx, a.vy)), 33.7, 3);
}
for (const [what, high, want] of [['stop', 0, 0], ['follow', 80, 1], ['draw', -100, -1]]) {
  const t = Table.of([{ id: 0, x: -0.25, y: 0 }, { id: 1, x: 0, y: 0 }]); t.strike({ aim: 0, power: power(2.6), side: 0, high });
  while (!t.notes.length) t.step(); for (let i = 0; i < 900; i++) t.step();
  const v = t.ball(0).x + 2 * R; console.log(`   ${what}: cue ball ${v.toFixed(3)} m after 0.9 s`); if (want ? Math.sign(v) !== want || Math.abs(v) < 0.12 : Math.abs(v) > 0.09) { bad++; console.log('WRONG ' + what); }
}
for (const [side, name] of [[0, 'none'], [100, 'right'], [-100, 'left']]) { // Straight at the cushion: side makes it leave sideways.
  const t = Table.of([{ id: 0, x: 0.5, y: 0 }]); t.strike({ aim: 0, power: power(1.6), side, high: 0 }); while (!t.notes.length) t.step(); const b = t.ball(0), a = deg(-b.vx, b.vy);
  console.log(`   side ${name}: leaves at ${a.toFixed(1)} degrees, ${(-b.vx).toFixed(2)} m/s`);
  // Struck on the right the ball turns against the clock and leaves to the right of the player, which is -y here.
  if (side ? Math.sign(a) !== -Math.sign(side) || Math.abs(a) < 12 || Math.abs(a) > 45 : Math.abs(a) > 0.01) { bad++; console.log('WRONG side'); }
}
{ // 45 degrees, rolling: comes off a little steeper or flatter, never wildly.
  const t = Table.of([{ id: 0, x: 0.3, y: 0.2 }]), b = t.ball(0); Object.assign(b, { vx: 1, vy: 1, wx: -1 / R, wy: 1 / R, live: true }); t.moving = 1; while (!t.notes.length) t.step(); for (let i = 0; i < 300; i++) t.step(); near('rolling at 45 degrees it comes off a little long', deg(b.vx, -b.vy), 40, 7);
}
{ // Speed for lengths of the table.
  const t = Table.of([{ id: 0, x: -0.635, y: 0.1 }]); t.strike({ aim: 0, power: 1000, side: 0, high: 0 }); t.finish(); console.log('   full strength: ' + t.notes.filter((n) => n.t === 'rail').length + ' cushions, ' + (t.steps / 1000).toFixed(1) + ' s');
  const s = Table.of([{ id: 0, x: -0.635, y: 0.1 }]); let p = 0, one = 0; for (p = 10; p < 1000; p += 5) { const q = s.copy(); q.strike({ aim: 0, power: p, side: 0, high: 0 }); q.finish(); const n = q.notes.filter((k) => k.t === 'rail').length; if (n > one) { one = n; console.log(`   strength ${p} (${speedOf(p).toFixed(2)} m/s) reaches ${n} cushion(s)`); } }
}
const rack = (seed) => { let n = seed; const rnd = () => (n = (n * 48271) % 2147483647) / 2147483647, all = [{ id: 0, x: -0.7, y: 0.05 }]; let id = 1; for (let i = 0; i < 5; i++) for (let j = 0; j <= i; j++) all.push({ id: id++, x: 0.635 + i * (R * 1.7321 + 0.0001), y: (j - i / 2) * (2 * R + 0.0001) + (rnd() - 0.5) * 0.0001 }); return all; };
{ let pots = 0, rails = 0, scratch = 0, ms = 0, worst = 0; const N = 40, t0 = performance.now();
  for (let k = 1; k <= N; k++) { const t = Table.of(rack(k * 991)); t.strike({ aim: aimOf(1.335, -0.05), power: 960, side: 0, high: 10 }); const c = t.copy(); t.finish();
    pots += t.notes.filter((x) => x.t === 'pot' && x.a).length; scratch += t.notes.some((x) => x.t === 'pot' && !x.a) ? 1 : 0; rails += new Set(t.notes.filter((x) => x.t === 'rail' && x.a).map((x) => x.a)).size;
    c.notes = []; const d = Table.of(rack(k * 991)); d.strike({ aim: aimOf(1.335, -0.05), power: 960, side: 0, high: 10 }); d.finish(); if (d.sum() !== t.sum()) { bad++; console.log('WRONG not the same twice'); }
    for (const a of t.balls) if (a.on) { if (Math.abs(a.x) > LONG - R + 0.03 || Math.abs(a.y) > WIDE - R + 0.05) { bad++; console.log('WRONG outside', a); } for (const b of t.balls) if (b.on && b.id > a.id) worst = Math.max(worst, 2 * R - Math.hypot(a.x - b.x, a.y - b.y)); } }
  console.log(`   ${N} breaks: ${(pots / N).toFixed(2)} balls down, ${(rails / N).toFixed(1)} balls to a cushion, cue ball down ${scratch}, ${((performance.now() - t0) / N / 2).toFixed(1)} ms each, deepest overlap ${(worst * 1000).toFixed(3)} mm`);
  if (pots / N < 0.5 || worst > 2e-5) { bad++; console.log('WRONG break'); }
}
for (const p of POCKETS) { // How exact one has to be: a ball rolled at the middle of the pocket from a metre away, a little beside it.
  let ok = 0; const all = []; for (let off = -60; off <= 60; off++) { const from = 0.7, x = p.mx - p.dx * from, y = p.my - p.dy * from, t = Table.of([{ id: 0, x, y }]); t.strike({ aim: aimOf(p.dx, p.dy) + off * 1000, power: 200, side: 0, high: 40 }); t.finish(); if (!t.ball(0).on) { ok++; all.push(off / 10); } }
  console.log(`   pocket ${p.corner ? 'corner' : 'side'}: falls from ${all[0]} to ${all.at(-1)} degrees`);
  if (ok < 12) { bad++; console.log('WRONG pocket'); }
}
console.log(bad ? bad + ' wrong' : 'all good'); if (bad) process.exitCode = 1;
