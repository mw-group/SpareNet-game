// Plays the three areas with the rules alone: node check-areas.mjs [runs] [show]
// Proves that every item can be reached with the keys found on the way, then lets a player of ordinary skill
// (slow to turn, aims a little off, does not dodge cleverly) play every level of difficulty.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?\w+$/.test(name) ? name + '.ts' : name, from) });
const { lay } = await import('./maps.ts');
const AREAS = (await import('./content/areas.ts')).default.map(lay);
(await import('./rules.ts')).arm((await import('./content/numbers.ts')).default);
const { World, fresh } = await import('./rules.ts');
const { player, SKILL } = await import('./check-bot.mjs');

const runs = +(process.argv[2] ?? 6), show = process.argv[3] === 'show';
const seeded = (n) => () => { n = (n * 1664525 + 1013904223) % 4294967296; return n / 4294967296; };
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

/** One area played to its end. */
function play(world, random, skill) {
  const bot = player(world, random, skill);
  for (;;) {
    const w = bot.next();
    if (w.done) return w.value;
    world.step(1 / 60, w.value);
    world.events.length = 0;
  }
}

const skill = SKILL;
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
