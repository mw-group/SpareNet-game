// A machine with human limits that plays with the rules, for check-areas.mjs and check-together.mjs: slow to turn, aims a
// little off, does not dodge cleverly. SKILL is somebody who knows such games and always knows who is behind him;
// ORDINARY sees only what is in front of him, needs a moment to notice it, and aims worse.
import { mid, cellOf, still, FOES, GUNS, alive, EYE } from './rules.ts';

const wide = (a) => ((a + 540) % 360 + 360) % 360 - 180;
const DEG = 180 / Math.PI, MAIN = /^(key|valve|seal|great|gun)/;
export const SKILL = { off: 5, turn: 230, pull: 0.06 };
export const ORDINARY = { off: 8, turn: 170, pull: 0.045, view: 50, wait: 0.4, back: 2.2 };

/** Gives the wish for every step; ends when it is stuck, with the reason. `friend` says where somebody lies who needs help. */
export function* player(world, random, skill, friend = () => null) {
  const { area: a, s } = world, p = s.player, dt = 1 / 60, open = (d) => !world.shut(a.doors[d]);
  let calm = 0, last = null, stuck = 0, lx = 0, lz = 0, side = 1, err = 0, goal = null, plan = 0, back = null, lost = 0;
  const noticed = new Map();
  while (!s.over && s.time < 1500) {
    if (p.hp <= 0) { stuck = 0; yield still(); continue; }
    const lies = friend();
    const wish = still(), px = cellOf(p.x), pz = cellOf(p.z);
    // Who comes from the side or from behind is heard late, and only when he is close.
    const aware = (o) => {
      if (!skill.view) return true;
      const ahead = Math.abs(wide(Math.atan2(o.f.x - p.x, o.f.z - p.z) * DEG - p.yaw)) < skill.view;
      const t = (noticed.get(o.f) ?? 0) + (ahead ? dt : o.d < 2.5 ? dt * 0.4 : -dt * 0.3);
      noticed.set(o.f, Math.max(0, Math.min(1.5, t)));
      return t > skill.wait;
    };
    const near = (list) => list.map((f) => ({ f, d: Math.hypot(f.x - p.x, f.z - p.z) })).filter((o) => o.d < 26 && world.sees(p.x, p.z, o.f.x, o.f.z) && aware(o)).sort((u, v) => u.d - v.d);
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
      if (!dry && d < (f.kind === 'chandler' || f.kind === 'wick' ? 6 : skill.back ?? 3.4)) { wish.z = -1; wish.x = side * 0.6; } else if (f.kind === 'chandler') wish.x = side;
      if (random() < dt * 0.4) side = -side;
      calm = 0; plan = 0;
    } else {
      calm += dt;
      if (calm > 0.6 && p.guns.length && p.gun !== 'arc' && p.clip[p.gun] < GUNS[p.gun].clip * 0.6 && p.reload <= 0) wish.reload = true;
      plan -= dt;
      if (lies) { goal = { x: cellOf(lies.x), z: cellOf(lies.z), what: '' }; back = world.steps(goal.x, goal.z, undefined, open); plan = 0; wish.help = true; }
      else if (plan <= 0) {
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
        if (!goal) { const z = a.zones.find((q) => q.exit); goal = z ? { x: z.x + 1, z: z.z, what: '' } : { x: 20, z: 30, what: '' }; if (at(goal) >= 9999) {
          // A door of wax takes a moment to melt.
          if (++lost > 12) return `nothing left to do, goal ${s.goal}`;
          goal = { x: px, z: pz, what: '' };
        } else lost = 0; }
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
    // Caught at some furniture: a step back and to the side.
    if (stuck > 5 && stuck % 3 < 0.7) { wish.z = -1; wish.x = side; }
    yield wish;
    stuck += dt;
    if (Math.hypot(p.x - lx, p.z - lz) > 0.5 || lies || world.leaving) { stuck = 0; lx = p.x; lz = p.z; }
    if (stuck > 40) return `stuck at ${px},${pz}, goal ${s.goal}, wants ${goal?.what} ${goal?.x},${goal?.z}, sees ${target?.f.kind} ${target?.f.state}, pistol ${p.clip.pistol}+${p.ammo.pistol}`;
  }
  return s.over || 'too long';
}
