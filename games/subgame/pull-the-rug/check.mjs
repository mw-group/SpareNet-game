// node check.mjs [evenings]: three made-up players (good, usual, weak) walk every room with the things they could have
// bought by then. A room is too hard when the usual one clears it in fewer than 55 of 100 first evenings, or the weak one
// in fewer than 70 of 100 third evenings. `kits` as second word compares ways of packing the three rugs.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Night, ROOMS, LONG_NIGHT, BARE, GEAR, W, H, TIP } = await import('./rules.ts');
const DT = 1 / 30;
/** want: guests on the rug before he pulls; late: seconds from seeing to doing; slip: how often he pulls too soon; legs: how well he walks. */
const KINDS = { good: { want: 5, late: 0.12, slip: 0.04, legs: 1 }, usual: { want: 4, late: 0.28, slip: 0.2, legs: 0.92 }, weak: { want: 2, late: 0.5, slip: 0.35, legs: 0.8 } };
const off = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
export function play(room, kit, gear, extra, seed, who) {
  const n = new Night(room, kit, { ...BARE, ...gear }, extra, seed), b = KINDS[who]; let wait = 0, hasty = false, spin = 1;
  while (!n.end) {
    const s = n.standing, near = s.map((g) => ({ g, d: Math.hypot(g.x - n.x, g.y - n.y), a: Math.atan2(g.y - n.y, g.x - n.x) })).sort((p, q) => p.d - q.d), e = n.edge(); let ix = 0, iy = 0;
    wait += DT;
    // Round the room, so that they all come from one side.
    const roam = () => {
      for (const { g: q, d } of near) { ix += ((n.x - q.x) / d ** 2.6) * 2; iy += ((n.y - q.y) / d ** 2.6) * 2; }
      const cx = n.x - 6, cy = (n.y - 4.5) * 1.35, r = Math.hypot(cx, cy) || 1;
      ix += (-cy / r) * spin * 0.9 + (cx / r) * (3.4 - r) * 0.5; iy += (cx / r) * spin * 0.9 + (cy / r) * (3.4 - r) * 0.5;
      const l = Math.hypot(ix, iy) || 1; ix /= l / b.legs; iy /= l / b.legs;
    };
    if (n.doing !== 'free') wait = 0;
    else if (!near.length) { ix = 6 - n.x; iy = 4.5 - n.y; if (Math.hypot(ix, iy) < 0.4) ix = iy = 0; wait = 0; }
    else {
      const g = near[0], side = near.some((q) => q.d < 1.5 && !(e && n.on(e.rug, q.g.x, q.g.y)));
      if (e) {
        const on = n.riders(e.rug).length, want = hasty ? 1 : Math.min(b.want, s.length, e.rug.kind.wide < 1.3 ? 4 : 6);
        const coming = near.filter((q) => q.d < 4.5 && !n.on(e.rug, q.g.x, q.g.y)).length;
        if (on && (on >= want || !coming || g.d < 1.25 || side)) { if (wait > b.late) { n.act(); wait = 0; hasty = n.chance() < b.slip; } }
        else { wait = 0; if (side) { spin = n.chance() < 0.5 ? spin : -spin; roam(); } }
      } else {
        const free = n.kit.some((_, q) => !n.rugs[q]), ahead = near.filter((q) => off(q.a, g.a) < 0.7 && q.d < 6.5).length;
        if (free && g.d > 1.7 && g.d < 5 && (ahead >= Math.min(b.want, s.length) || ahead === s.length) && (n.plan()?.long ?? 0) > 1.8) { if (wait > b.late) { n.act(); wait = 0; } }
        else {
          if (g.d > 5) { ix = g.g.x - n.x; iy = g.g.y - n.y; } else roam();
          if (!free) {
            const r = n.rugs[0], q = [1, -1].map((w) => [r.x - Math.cos(r.a) * w * (r.long / 2 + 0.3), r.y - Math.sin(r.a) * w * (r.long / 2 + 0.3)]).filter(([x, y]) => x > 0.35 && y > 0.35 && x < W - 0.35 && y < H - 0.35).sort((u, v) => Math.hypot(v[0] - g.g.x, v[1] - g.g.y) - Math.hypot(u[0] - g.g.x, u[1] - g.g.y))[0];
            if (q && g.d > 1.6) { ix = q[0] - n.x; iy = q[1] - n.y; }
          }
        }
      }
    }
    const grip = near.find((q) => q.g.held > 0.15 + b.late * 0.6); if (grip && n.doing === 'free' && !(e && n.riders(e.rug).includes(grip.g))) { ix = iy = 0; roam(); }
    const l = Math.hypot(ix, iy); if (l > b.legs) { ix *= b.legs / l; iy *= b.legs / l; }
    n.step(DT, ix, iy); n.news.length = 0;
  }
  return n;
}
const KITS = { first: ['runner', 'square', 'mat'], a: ['long', 'square', 'runner'], b: ['big', 'long', 'mat'], c: ['big', 'runner', 'mat'], d: ['square', 'mat', 'mat'] };
const GEARS = [{}, {}, { glass: 1 }, { glass: 1 }, { glass: 1, wax: 1 }, { glass: 1, wax: 1 }, { glass: 2, wax: 1 }, { glass: 2, wax: 1, cord: 1 }, { glass: 2, wax: 1, cord: 1, fringe: 1 }, { glass: 2, wax: 2, cord: 1, fringe: 1 }];
if (process.argv[1].endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 100); let bad = 0; const pc = (a) => `${Math.round((a / N) * 100)}%`;
  if (process.argv[3] === 'kits') for (let i = 0; i < 10; i++) console.log(i + 1, Object.entries(KITS).map(([k, kit]) => { let ok = 0; for (let s = 1; s <= N; s++) ok += play(ROOMS[i], kit, GEARS[i], 0, s, 'usual').end === 'clear'; return `${k} ${pc(ok)}`; }).join('  '));
  else {
    for (let i = 0; i < 10; i++) {
      const row = [];
      for (const who of ['good', 'usual', 'weak']) for (const more of who === 'good' ? [0] : [0, 30]) {
        let ok = 0, t = 0, most = 0, fast = 0; for (let s = 1; s <= N; s++) { const n = play(ROOMS[i], i < 2 ? KITS.first : i === 3 || i > 5 ? KITS.b : KITS.a, GEARS[i], more, s, who); if (n.end === 'clear') { ok++; t += n.t / n.clock; if (n.t < ROOMS[i].clock * 0.75) fast++; } most += n.most; }
        row.push(`${who}+${more} ${pc(ok)} (bell ${pc(fast)}, most ${(most / N).toFixed(1)})`); if ((who === 'usual' && !more && ok / N < 0.55) || (who === 'weak' && more && ok / N < 0.7)) { bad++; row.push('TOO HARD'); }
      }
      console.log(i + 1, row.join(' | '));
    }
    for (const who of ['good', 'usual', 'weak']) { const a = []; for (let s = 1; s <= N; s++) a.push(play(LONG_NIGHT, KITS.b, { glass: 2, wax: 2, cord: 1, fringe: 1 }, 0, s, who).sent); a.sort((x, y) => x - y); console.log('long night', who, 'guests sent home, middle', a[N >> 1], 'best', a[N - 1]); }
    console.log('tips of one round', ROOMS.reduce((a, _, i) => a + TIP(i), 0), 'all things', Object.values(GEAR).flat().reduce((a, b) => a + b, 0));
    console.log(bad ? `${bad} rooms too hard` : 'every room can be cleared'); process.exitCode = bad ? 1 : 0;
  }
}
