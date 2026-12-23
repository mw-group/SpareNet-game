// Plays the three areas with the rules alone: node check-areas.mjs [runs] [show]
// Proves that every item can be reached with the keys found on the way, then lets a player of ordinary skill
// (slow to turn, aims a little off, does not dodge cleverly) play every level of difficulty.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { AREAS } = await import('./maps.ts');
const { World, fresh, mid, cellOf, still, FOES, GUNS, alive, EYE } = await import('./rules.ts');

const runs = +(process.argv[2] ?? 6), show = process.argv[3] === 'show';
const seeded = (n) => () => { n = (n * 1664525 + 1013904223) % 4294967296; return n / 4294967296; };
const wide = (a) => ((a + 540) % 360 + 360) % 360 - 180;
const DEG = 180 / Math.PI, MAIN = /^(key|valve|seal|great|gun)/;
let bad = 0;
const fail = (text) => { bad++; console.log('  WRONG ' + text); };

for (const a of AREAS) {
  if (show) {
    const mark = {};
    a.items.forEach((i) => { mark[i.x + ',' + i.z] = i.what.startsWith('key') ? 'K' : i.what === 'candle' ? '!' : 'i'; });
    a.foes.forEach((f) => { mark[f.x + ',' + f.z] = f.group ? 'o' : 'Z'; });
    a.doors.forEach((d) => { mark[d.x + ',' + d.z] = 'D'; });
    for (let z = a.h - 1; z >= 0; z--) console.log(String(z).padStart(3) + ' ' + Array.from({ length: a.w }, (_, x) => mark[x + ',' + z] ?? (a.cells[z * a.w + x].prop ? '=' : a.cells[z * a.w + x].high ? '#' : '.')).join(''));
  }
  console.log(`${a.id}: ${a.foes.length} dead, ${a.items.length} items, ${a.doors.length} doors`);
  // Things and the dead stand on free floor or in a crate that somebody can stand beside, and doors between two free cells.
  const w = new World(a, fresh(a, 1), () => 0.5), free = (x, z) => w.cell(x, z) && !w.cell(x, z).high && w.doorAt(x, z) < 0;
  const seen = new Set();
  const boxed = (t) => a.cells[t.z * a.w + t.x].prop === 'crate';
  for (const t of [...a.items, ...a.foes]) {
    const k = t.x + ',' + t.z;
    if (!(t.what && boxed(t)) && !free(t.x, t.z)) fail(`${t.what ?? t.kind} stands in something at ${k}`);
    if (seen.has(k)) fail(`two things at ${k}`);
    seen.add(k);
  }
  for (const d of a.doors) if (!(d.along ? free(d.x, d.z - 1) && free(d.x, d.z + 1) : free(d.x - 1, d.z) && free(d.x + 1, d.z))) fail(`door at ${d.x},${d.z} leads nowhere`);
  // Walk as far as the keys allow, take what is there, and go on until nothing changes.
  const have = new Set();
  for (let grew = true; grew;) {
    grew = false;
    const steps = w.steps(a.start.x, a.start.z, undefined, (d) => { const o = a.doors[d]; return (!o.key || have.has(o.key)) && (!o.flags || o.flags.every((f) => have.has(f))); });
    for (const i of a.items) if (!have.has(i) && (boxed(i) ? [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([x, z]) => steps[(i.z + z) * a.w + i.x + x] < 9999) : steps[i.z * a.w + i.x] < 9999)) { have.add(i); have.add(i.what); grew = true; }
    if (grew) continue;
    for (const i of a.items) if (!have.has(i)) fail(`${i.what} at ${i.x},${i.z} cannot be reached`);
    for (const f of a.foes) if (steps[f.z * a.w + f.x] >= 9999) fail(`${f.kind} at ${f.x},${f.z} cannot reach anyone`);
  }
}

/** One area played by a machine with human limits. */
function play(world, random, skill) {
  const { area: a, s } = world, p = s.player, dt = 1 / 60, open = (d) => !world.shut(a.doors[d]);
  let calm = 0, last = null, stuck = 0, lx = 0, lz = 0, side = 1, err = 0, goal = null, plan = 0, back = null;
  while (!s.over && s.time < 1500) {
    const wish = still(), px = cellOf(p.x), pz = cellOf(p.z);
    const near = (list) => list.map((f) => ({ f, d: Math.hypot(f.x - p.x, f.z - p.z) })).filter((o) => o.d < 26 && world.sees(p.x, p.z, o.f.x, o.f.z)).sort((u, v) => u.d - v.d);
    const foes = near(s.foes.filter((f) => alive(f) && f.state !== 'idle'));
    const dry = !p.guns.some((g) => (g === 'arc' ? p.ammo.arc > 5 : p.clip[g] + p.ammo[g] > 0));
    // Without the pistol it is no use to stand and wait for someone far away.
    const close = p.clip.pistol + p.ammo.pistol <= 0;
    const target = p.guns.length ? [...foes, ...(dry ? [] : near(s.foes.filter((f) => f.state === 'idle')))].filter((o) => o.d < (dry ? 1.4 : o.f.state === 'idle' ? (close ? 8 : 13) : 26))[0] : null;
    let look = null;
    if (target) {
      const { f, d } = target, k = FOES[f.kind];
      if (f !== last || random() < dt * 2) { last = f; err = (random() - 0.5) * 2; }
      const y = d < 7 && f.kind !== 'chandler' ? k.height - k.radius * 0.7 : k.height * 0.55;
      look = [Math.atan2(f.x - p.x, f.z - p.z) * DEG + (err * skill.off) / Math.max(1, d / 6), Math.atan2(y - EYE, d) * DEG + err * skill.off * 0.4];
      const has = (g) => p.guns.includes(g) && (g === 'arc' ? p.ammo.arc > 5 : p.clip[g] + p.ammo[g] > 0);
      const want = f.wax > 0 && has('arc') && d < 9 ? 'arc' : d < 7 && has('coach') && (foes.length > 1 || f.kind !== 'walker') ? 'coach' : has('pistol') ? 'pistol' : has('coach') ? 'coach' : has('arc') ? 'arc' : 'pistol';
      if (want !== p.gun && p.reload <= 0) wish.gun = want;
      if (Math.abs(wide(look[0] - p.yaw)) < 5 && !(p.gun === 'coach' && d > 11) && !(p.gun === 'arc' && d > 9)) { wish.fire = wish.pull = p.gun !== 'pistol' || random() < skill.pull; }
      // Back away from what is near.
      if (!dry && d < (f.kind === 'chandler' || f.kind === 'wick' ? 6 : 3.4)) { wish.z = -1; wish.x = side * 0.6; } else if (f.kind === 'chandler') wish.x = side;
      if (random() < dt * 0.4) side = -side;
      calm = 0; plan = 0;
    } else {
      calm += dt;
      if (calm > 0.6 && p.guns.length && p.gun !== 'arc' && p.clip[p.gun] < GUNS[p.gun].clip * 0.6 && p.reload <= 0) wish.reload = true;
      plan -= dt;
      if (plan <= 0) {
        // Useful things nearby first, then what the story asks for.
        plan = 1; goal = null;
        const steps = world.steps(px, pz, undefined, open), at = (o) => steps[o.z * a.w + o.x];
        let best = 1e9;
        a.items.forEach((i, n) => {
          const g = i.what.replace('ammo-', ''), main = MAIN.test(i.what);
          if (s.taken.includes(n) || at(i) >= 9999 || (i.need && !s.flags.includes(i.need)) || i.what.startsWith('note')) return;
          if ((i.what === 'heal' && p.hp > 70) || (i.what === 'candle' && p.hp > 65) || (GUNS[g] && p.ammo[g] > GUNS[g].most * 0.7)) return;
          if (!main && at(i) > 26) return;
          const d = at(i) + (main ? 14 : i.what === 'heal' && p.hp < 40 ? -20 : 0);
          if (d < best) { best = d; goal = i; }
        });
        if (!goal) { const z = a.zones.find((q) => q.exit); goal = z ? { x: z.x + 1, z: z.z, what: '' } : { x: 20, z: 30, what: '' }; if (at(goal) >= 9999) return `nothing left to do, goal ${s.goal}`; }
        back = world.steps(goal.x, goal.z, undefined, open);
      }
      // One cell down the slope of distances from the goal.
      let best = back[pz * a.w + px], nx = goal.x, nz = goal.z;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const v = back[(pz + dz) * a.w + px + dx]; if (v < best) { best = v; nx = px + dx; nz = pz + dz; } }
      const tx = mid(nx) - p.x, tz = mid(nz) - p.z, d = Math.hypot(tx, tz);
      if (d > 0.05) { look = [Math.atan2(tx, tz) * DEG, 0]; if (Math.abs(wide(look[0] - p.yaw)) < 40) wish.z = Math.min(1, d); }
      const r = world.reach();
      if (r && (r.door !== undefined ? r.door === world.doorAt(nx, nz) : a.items[r.item] === goal)) wish.use = true;
      if (r && r.item !== undefined && a.items[r.item] === goal) plan = 0;
    }
    if (look) {
      const m = skill.turn * dt;
      wish.yaw = Math.max(-m, Math.min(m, wide(look[0] - p.yaw))); wish.pitch = Math.max(-m, Math.min(m, look[1] - p.pitch));
    }
    world.step(dt, wish);
    world.events.length = 0;
    stuck += dt;
    if (Math.hypot(p.x - lx, p.z - lz) > 0.5) { stuck = 0; lx = p.x; lz = p.z; }
    if (stuck > 40) return `stuck at ${px},${pz}, goal ${s.goal}, wants ${goal?.what} ${goal?.x},${goal?.z}, sees ${target?.f.kind} ${target?.f.state}, pistol ${p.clip.pistol}+${p.ammo.pistol}`;
  }
  return s.over || 'too long';
}

const skill = { off: 5, turn: 230, pull: 0.06 };
for (const level of [0, 1, 2]) {
  const sum = AREAS.map(() => ({ ok: 0, deaths: 0, time: 0, hp: 0, left: [0, 0, 0], odd: '' }));
  let whole = 0;
  for (let n = 0; n < runs; n++) {
    const random = seeded(n * 7919 + level * 13 + 1);
    let from, clean = true;
    AREAS.forEach((a, i) => {
      if (i && !from) return;
      const start = from;
      from = undefined;
      for (let tries = 0; tries < 6 && !from; tries++) {
        const world = new World(a, fresh(a, level, start), random), end = play(world, random, skill), { s } = world, v = sum[i];
        v.time += s.time;
        if (end === 'exit' || end === 'won') { v.ok++; v.hp += s.player.hp; ['pistol', 'coach', 'arc'].forEach((g, k) => { v.left[k] += s.player.ammo[g] + s.player.clip[g]; }); from = s.player; break; }
        clean = false;
        if (end === 'dead') v.deaths++; else { v.odd = end; break; }
      }
    });
    if (clean) whole++;
  }
  console.log(`level ${level}: ${whole}/${runs} without dying`);
  sum.forEach((v, i) => {
    console.log(`   ${AREAS[i].id.padEnd(6)} done ${v.ok}/${runs}, deaths ${v.deaths}, ${(v.time / runs / 60).toFixed(1)} min with repeats, health left ${(v.hp / (v.ok || 1)).toFixed(0)}, ammunition left ${v.left.map((q) => (q / (v.ok || 1)).toFixed(0)).join('/')} ${v.odd}`);
    if (v.odd) fail(v.odd);
  });
}
console.log(bad ? `${bad} problems` : 'all good');
process.exit(bad ? 1 : 0);
