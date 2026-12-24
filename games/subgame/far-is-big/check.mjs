// `node check.mjs [games per box] [rooms, as 3 or 8-12] [heavy] [long]`: five kinds of players play every room by the same rules as the game.
// The good one looks at many directions and calls the bullet back at once; the usual one at a few, with a hand a little off;
// the clumsy one at three, stops walking now and then, and seldom calls back. The two lazy ones walk and aim well but always do
// one and the same: shoot straight at the nearest, or shoot at the nearest by way of a wall. Neither looks at who is coming.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { Play, TICK, W, D, dice, fly, size, settle, clear, ME } = await import('./rules.ts'), { ROOMS, extra, TOOLS, TAIL_PRICE } = await import('./rooms.ts');

const WITH = [[], [], [], [], ['big'], ['big'], ['big'], ['big', 'shoes'], ['big', 'shoes'], ['big', 'shoes'], ['bounce', 'big'], ['big', 'shoes'], ['big', 'shoes'], ['big', 'shoes'], ['bounce', 'big'], ['big', 'shoes'], ['big', 'shoes'], ['bounce', 'big'], ['big', 'shoes'], ['bounce', 'big']];
const KIND = {
  good: { off: 0, every: 0.05, look: 40, call: 1, stop: 0, step: 0.08 }, usual: { off: 0.05, every: 0.22, look: 6, call: 0.6, stop: 0.05, step: 0.16 }, clumsy: { off: 0.08, every: 0.36, look: 0, call: 0.3, stop: 0.16, step: 0.28 },
  straight: { off: 0, every: 0.05, look: 0, call: 1, stop: 0, step: 0.08, lazy: 1 }, wall: { off: 0, every: 0.05, look: 0, call: 1, stop: 0, step: 0.08, lazy: 2 },
};

/** Flies a bullet ahead of time against foes that walk on as they do now: what it pops, and how long that takes. */
function ahead(p, s0, only) {
  const s = { ...s0 }, foes = p.foes.map((f) => ({ f, x: f.x, y: f.y })), dt = 1 / 30; let worth = 0, t = 0, useful = 0, pops = 0; const gone = new Set();
  for (; t < 3.2; t += dt) {
    const w = fly(p.boxes, s, p.speed * dt, p.bounces); if (w === false) break; const r = size(s.flown);
    for (const o of foes) { if (gone.has(o)) continue; const f = o.f; if (f.push <= 0) { const v = f.slow > t ? 0.3 : 1; o.x += f.hx * v * dt; o.y += f.hy * v * dt; }
      if (Math.hypot(o.x - s.x, o.y - s.y) >= f.r + r || f.fresh > t) continue; const n = Math.floor(s.flown + 1e-6), near = Math.max(0.3, Math.hypot(f.x - p.me.x, f.y - p.me.y) - f.r);
      const bad = f.kind === 'glass' && !s.bounced || f.kind === 'oil' && s.bounced || n < f.weight;
      if (bad) { if (near < 1.6 && n >= 1) { worth += 0.25; useful = t; } return { worth, t: t + 0.1, useful, pops, end: true }; }
      worth += 1 + f.weight / 12 + 1.2 / near; pops++; useful = t; s.flown -= f.weight; gone.add(o); if (only) return { worth, t, useful, pops, by: s.bounced }; }
  }
  return { worth, t, useful, pops };
}
/** Directions worth a look: straight at each, and by way of each wall. */
function aims(p, foes) {
  const { me } = p, out = []; for (const f of foes) { const t = Math.hypot(f.x - me.x, f.y - me.y) / p.speed; out.push([Math.atan2(f.y + f.hy * t - me.y, f.x + f.hx * t - me.x), 0, f]);
    for (const [mx, my] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { let u = f.x, v = f.y; for (let k = 0; k < 2; k++) { const T = Math.hypot(u - me.x, v - me.y) / p.speed, X = f.x + f.hx * T, Y = f.y + f.hy * T, q = 0.35; u = mx ? (mx < 0 ? 2 * q - X : 2 * (W - q) - X) : X; v = my ? (my < 0 ? 2 * q - Y : 2 * (D - q) - Y) : Y; } out.push([Math.atan2(v - me.y, u - me.x), 1, f]); } } return out;
}
function run(room, tools, kind, seed, more = 0, heavy = false) {
  const p = new Play(room, tools, more, seed, heavy), o = KIND[kind], rnd = dice(seed * 31 + 7), bell = () => (rnd() + rnd() + rnd() - 1.5) * 1.15; let think = 0, mx = 0, my = 0, rest = 0, remember = false, legs = 0, look = 0, goal = [8, 5];
  while (!p.over && p.t < 240) {
    p.news.length = 0;
    if ((legs -= TICK) <= 0) { legs = o.step; if (rest > 0) { rest -= o.step; mx = my = 0; } else if (rnd() < o.stop) { rest = 0.4; mx = my = 0; } else { if (p.t > look) { look = p.t + 0.8; goal = away(p); } [mx, my] = step(p, kind === 'clumsy' ? 8 : 16, goal, kind === 'clumsy' ? 0.25 : 0.5); } }
    if ((think -= TICK) <= 0) {
      think = o.every;
      if (p.shot) { if (remember) { const a = ahead(p, p.shot); if (!a.worth) p.call(); } }
      else if (p.ready && p.foes.length) {
        let pick = null, best = 0; const far = (f) => Math.hypot(f.x - p.me.x, f.y - p.me.y), near = p.foes.slice().sort((a, b) => far(a) - far(b));
        if (o.lazy === 1) { const f = near[0], a = aims(p, [f])[0][0], d = ahead(p, p.begin(a)); if (d.pops || far(f) < 1.6 || far(f) > f.weight + 0.5) pick = a; }
        else if (o.lazy === 2) { const f = near[0]; let short = 1e9; for (const [a, by] of aims(p, [f])) { if (!by) continue; const v = ahead(p, p.begin(a), true); if (v.pops && v.by && v.t < short) { short = v.t; pick = a; } } }
        else {
          const all = kind === 'good' ? aims(p, near.slice(0, 6)) : kind === 'usual' ? aims(p, near.slice(0, 3)).slice(0, 12) : aims(p, near.slice(0, 2)).filter((v, i) => i % 5 === 0 || i % 5 === 1 + Math.floor(rnd() * 4)); for (let i = 0; i < o.look; i++) all.push([rnd() * Math.PI * 2, 0]);
          for (const [a] of all) { const v = ahead(p, p.begin(a)), k = v.worth / (Math.max(v.useful, 0.1) + (kind === 'good' ? 0.35 : 0.6)); if (k > best) { best = k; pick = a; } }
        }
        if (pick !== null) { p.fire(pick + (o.off ? bell() * o.off * 2 : 0)); remember = rnd() < o.call; }
      }
    }
    p.tick(mx, my);
  }
  return p;
}
/** Where to walk: away from what is near, not into a corner. */
function step(p, n, goal, pull) {
  const { me } = p; let best = -1e9, out = [0, 0];
  for (let i = -1; i < n; i++) {
    const a = i / n * Math.PI * 2, dx = i < 0 ? 0 : Math.cos(a), dy = i < 0 ? 0 : Math.sin(a); let v = i < 0 ? 0.02 : 0;
    for (const t of [0.25, 0.55, 0.95]) {
      const q = { x: me.x + dx * p.walk * t, y: me.y + dy * p.walk * t }; settle(p.boxes, q, ME); if (!clear(p.boxes, me.x, me.y, q.x, q.y, 0.05)) v -= 0.5;
      for (const f of p.foes) { const d0 = Math.hypot(q.x - f.x, q.y - f.y) || 0.01, go = Math.min(d0, f.speed * t), g = d0 - go - f.r - ME; v -= g < 0.15 ? 6 / t : 0.5 / (g * g + 0.1); }
      for (const r of p.rings) { const d = Math.hypot(q.x - r.x, q.y - r.y); if (d < 2) v -= 2 - d; }
      v -= 0.28 / (Math.min(q.x, W - q.x) + 0.25) + 0.28 / (Math.min(q.y, D - q.y) + 0.25);
    }
    v -= Math.hypot(me.x + dx * p.walk * 0.6 - goal[0], me.y + dy * p.walk * 0.6 - goal[1]) * pull;
    if (v > best) { best = v; out = [dx, dy]; }
  }
  return out;
}
/** The emptiest place that is not too far: room to shoot from. */
function away(p) { let best = -1e9, out = [p.me.x, p.me.y]; for (let x = 1.5; x < W; x += 2.6) for (let y = 1.4; y < D; y += 1.8) { const q = { x, y }; settle(p.boxes, q, ME); let v = -0.3 * Math.hypot(x - p.me.x, y - p.me.y), near = 12; for (const f of p.foes) near = Math.min(near, Math.hypot(q.x - f.x, q.y - f.y) - f.r); if ((v += near) > best) { best = v; out = [q.x, q.y]; } } return out; }

const N = +(process.argv[2] ?? 40), span = (process.argv[3] ?? '1-20').split('-').map(Number), A = span[0], Z = span[1] ?? A, heavy = process.argv.includes('heavy'), long = process.argv.includes('long'); let faults = 0;
const pct = (n) => String(Math.round(n / N * 100)).padStart(4);
if (process.argv.includes('tools')) { for (let i = A - 1; i < Z; i++) { const sets = [[], ['big'], ['shoes'], ['bounce'], ['fast'], ['big', 'shoes'], ['big', 'bounce'], ['big', 'fast'], ['shoes', 'bounce'], ['shoes', 'fast'], ['bounce', 'big']]; console.log(i + 1, sets.map((s) => { let n = 0; for (let g = 0; g < N; g++) if (run(ROOMS[i], s, 'usual', g * 97 + i, 0, heavy).over === 'won') n++; return (s.join('+') || 'none') + pct(n); }).join('  ')); } process.exit(0); }
console.log('room  tools          good/usual/clumsy %   shots good (stamp%) usual (stamp%)   seconds   straight% (stamp)  wall%' + (long ? '   clumsy needs on average/most' : ''));
for (let i = A - 1; i < Z; i++) {
  const r = {}; for (const k of Object.keys(KIND)) { const all = Array.from({ length: N }, (_, g) => run(ROOMS[i], WITH[i], k, g * 97 + i, 0, heavy)), won = all.filter((p) => p.over === 'won'), s = won.map((p) => p.shots).sort((a, b) => a - b); r[k] = { won: won.length, stamp: won.filter((p) => p.shots <= ROOMS[i].line).length, shots: s.length ? s[s.length >> 1] : 0, sec: won.reduce((n, p) => n + p.t, 0) / (won.length || 1) }; }
  let tries = ''; if (long) { const all = Array.from({ length: Math.min(N, 30) }, (_, g) => { for (let k = 0; ; k++) if (k > 20 || run(ROOMS[i], WITH[i], 'clumsy', g * 1009 + k * 13 + i, extra(k), heavy).over === 'won') return k + 1; }); tries = `   ${(all.reduce((a, b) => a + b, 0) / all.length).toFixed(1)}/${Math.max(...all)}`; }
  console.log(String(i + 1).padStart(3), ' ', (WITH[i].join('+') || '-').padEnd(13), pct(r.good.won), pct(r.usual.won), pct(r.clumsy.won), '    ', String(r.good.shots).padStart(3), pct(r.good.stamp), ' ', String(r.usual.shots).padStart(3), pct(r.usual.stamp), ' line', String(ROOMS[i].line).padStart(2), '  ', r.good.sec.toFixed(0).padStart(3), r.clumsy.sec.toFixed(0).padStart(3), '  ', pct(r.straight.won), pct(r.straight.stamp), '  ', pct(r.wall.won), tries);
  if (!heavy && r.good.won < N * 0.9) { faults++; console.log('   FAULT: a good player should nearly always get through'); }
}
// Wherever one stands, whatever walks gets there: nobody can hide behind a corner.
if (process.argv.includes('walk')) for (const walls of ['post', 'two', 'four', 'gap', 'bars']) for (const kind of ['rice', 'spud', 'oil', 'gourd']) for (let g = 0; g < 160; g++) {
  const p = new Play({ walls, waves: [[kind, 1 + g % 3, 0, kind === 'gourd' ? 18 : 0.5]], line: 0, pay: 0 }, [], 0, g + 1), at = { x: 0.3 + (g * 7.31) % 15.4, y: 0.3 + (g * 3.77) % 9.4 }; if (g % 4 === 0 && p.boxes.length) { const b = p.boxes[g / 4 % p.boxes.length], q = g / 16 % 1; at.x = g % 8 ? b[0] - ME : b[2] + ME; at.y = Math.max(ME, Math.min(D - ME, b[1] + (b[3] - b[1]) * q)); } settle(p.boxes, at, ME); while (p.t < 45 && p.hearts === 3) { p.me.x = at.x; p.me.y = at.y; p.tick(0, 0); } if (p.hearts === 3) { faults++; console.log('FAULT: never reached', walls, kind, at.x.toFixed(2), at.y.toFixed(2), p.foes.map((f) => f.x.toFixed(2) + ',' + f.y.toFixed(2)).join(' ')); }
}
// Every tool can be paid the moment it opens.
{ let rice = 0; ROOMS.forEach((r, i) => { rice += r.pay; for (const t of TOOLS) if (t.after === i + 1) { rice -= t.price; if (rice < 0) { faults++; console.log('FAULT: no rice for ' + t.id); } } }); console.log('rice left for tails', rice, 'six tails cost', TAIL_PRICE * 6); if (rice < TAIL_PRICE * 6) faults++; }
console.log(faults + ' faults'); process.exit(faults ? 1 : 0);
