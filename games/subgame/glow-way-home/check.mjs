// node check.mjs: runs all fifteen caves through the real rules. Somebody who remembers everything must come home
// without a bump and with enough; somebody who never steers must be carried out; clues must agree with the answers.
import { registerHooks } from 'node:module';
registerHooks({ resolve(name, from, next) { try { return next(name, from); } catch (e) { if (name.startsWith('.')) return next(name + '.ts', from); throw e; } } });
const { CAVES, Run, gearOf, wellFloor, WARES } = await import('./rules.ts');
const near = (ok, x) => ok.reduce((b, o, k) => (o && (b < 0 || Math.abs(k - x) < Math.abs(b - x)) ? k : b), -1);

/** mind(i): the chance that a place without light is remembered; greedy: picks up every lump. */
export function run(cave, gear, { greedy = true, mind = 1, steer = true, light = true, powder, eye = 'left', seed = 1 } = {}) {
  let r = seed * 48271 + 11; const rnd = () => ((r = (r * 48271) % 2147483647) / 2147483647);
  const g = new Run(cave, gear, powder), n = cave.places.length; const worth = cave.places.map((p, i) => [p.trap ? 3 : p.single ? 2 : 1, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).slice(0, g.powder).map((a) => a[1]);
  let plan = -9, aim = 1, far = 0;
  for (let k = 0; k < 60 * 400 && g.phase !== 'home' && g.phase !== 'carried'; k++) {
    if (steer && g.phase === 'in') { const i = Math.floor(g.pos + 0.12), lump = cave.lumps.find((l) => l.at > g.pos && l.at < i + 1); let want = i < n ? near(cave.places[i].into, g.x) : 1; if (greedy && lump) want = lump.lane; if (g.lane !== want) g.steer(Math.sign(want - g.lane)); }
    if (steer && g.phase === 'back' && g.next < g.order.length) {
      const i = g.order[g.next];
      if (plan !== g.next) { plan = g.next; const ok = g.backAt(i), known = i >= 0 && ((g.lit[i] && !cave.places[i].trap) || rnd() < mind ** ++far); aim = i < 0 ? 1 : known ? near(ok, g.x) : Math.floor(rnd() * 3); }
      let want = aim; if (i === cave.eyes && !g.forked) want = eye === 'right' ? 2 : 1;
      if (g.lane !== want && g.pos < g.backPos(g.next) + (i === cave.eyes && !g.forked ? 1 : 0.62)) g.steer(Math.sign(want - g.lane));
    }
    g.hold = light && g.phase === 'in' && worth.includes(Math.round(g.pos) - 1);
    g.step(1 / 60);
  }
  return g;
}
if (process.argv[1].endsWith('check.mjs')) {
  let bad = 0; const say = (ok, ...t) => { if (!ok) bad++; console.log(ok ? 'ok   ' : 'FAULT', ...t); };
  const bare = gearOf([]), all = gearOf(WARES.map((w) => w.id));
  for (const c of CAVES) {
    const sum = c.big + c.lumps.reduce((a, l) => a + l.worth, 0), a = run(c, bare), lazy = run(c, bare, { greedy: false }), stiff = run(c, bare, { steer: false });
    say(sum === c.total, `cave ${c.n}: ${c.places.length} places, stones ${sum} of ${c.total}`);
    say(a.phase === 'home' && !a.bumps && a.ore === c.total, `   all remembered: ${a.phase}, ${a.ore}, bumps ${a.bumps}, ${a.t.toFixed(0)} s`);
    say(lazy.phase === 'home' && lazy.ore >= c.need, `   straight way: ${lazy.ore}, asked ${c.need}`);
    say(stiff.phase !== 'home' || stiff.ore < c.need, `   never steering: ${stiff.phase}, ${stiff.ore}`);
    if (c.eyes >= 0) { const e = run(c, bare, { eye: 'right' }); say(e.phase === 'home' && e.short && e.order.length === c.places.length - 2, `   right eye: ${e.phase}, ${e.ore}`); }
    const rate = (mind, gear) => { let w = 0; for (let s = 1; s <= 200; s++) { const q = run(c, gear, { mind, seed: s }); if (q.phase === 'home' && q.ore >= c.need) w++; } return Math.round(w / 2); };
    const need = c.n < 3 ? bare : c.n < 6 ? gearOf(['bag']) : c.n < 9 ? gearOf(['bag', 'lid']) : c.n < 11 ? gearOf(['bag', 'lid', 'hat']) : c.n < 14 ? gearOf(['bag', 'lid', 'hat', 'whistle']) : gearOf(['bag', 'lid', 'hat', 'whistle', 'bag2', 'tin']);
    console.log(`       first try: good ${rate(0.95, need)} %, usual ${rate(0.9, need)} %, weak ${rate(0.82, need)} %`);
  }
  for (const f of [1, 2, 4, 7, 10]) { const w = wellFloor(20446, f), q = run(w, all, { powder: 12 }); say(q.phase === 'home' && !q.bumps && q.ore === w.total, `well, floor ${f}: ${w.places.length} places, ${q.ore}`); }
  console.log(bad ? `${bad} faults` : 'all caves can be run'); process.exit(bad ? 1 : 0);
}
