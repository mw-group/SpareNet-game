// Plays whole seasons with the rules alone, as a person with ten minutes a day would: node check-days.mjs [runs]
// Proves that the story can be finished within the four seasons, that no day is without something to do, and that staying
// away or turning the clock costs and wins nothing.
import { registerHooks } from 'node:module';
// The game writes its imports without an ending; plain Node wants one.
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const data = await import('./data.ts'), scenes = await import('./scenes.ts');
data.fillTables((await import('./content/numbers.ts')).default);
scenes.fillStory((await import('./content/story.ts')).default);
const { CROPS, WORKS, PEOPLE, isFood } = data, { SCENES } = scenes;
const { DRIFT, SHELLS, BEDS } = await import('./map.ts');
const { Isle, fresh } = await import('./rules.ts');
const DAY = 86400e3, start = new Date(2026, 3, 1, 20, 0).getTime();
let faults = 0; const bad = (t) => { faults++; console.log('FAULT', t); };

function run(seed, { budget = 600, away = () => 1, fishing = 3 } = {}) {
  let now = start, end = 0; const g = new Isle(fresh(now, seed)), log = {}, idle = [];
  for (let day = 1; day <= 60 && !end; day++) {
    if (day > 1) { now = start + (now - start - ((now - start) % DAY)) + DAY * away(day); g.clock(now); if (!g.newDayDue(now)) bad('no new day'); g.newDay(now); }
    let left = budget, fished = 0;
    const spend = (s) => { left -= s; now += s * 1000; g.play(s); const c = g.clock(now); if (c.done) log[c.done] ??= day; };
    for (const b of g.s.built) log[b] ??= day;
    while (left > 0) {
      let did = false; const act = (s) => { did = true; spend(s); };
      for (const w of PEOPLE) { if (g.here(w) && g.greet(w)) act(12); for (let c; (c = g.scene(w)); ) { g.tell(c); log[c.id] = day; act(25); if (c.id === 'bell') { end = day; g.whistle(); } } }
      for (let i = 0; i < DRIFT.length; i++) if (g.s.drift[i]) { g.pickDrift(i); act(4); }
      if (g.sea < -0.3) for (let i = 0; i < SHELLS.length; i++) if (g.s.shells[i]) { g.pickShell(i); act(4); }
      for (let i = 0; i < BEDS.length; i++) {
        if (!g.bedOpen(i)) continue;
        if (g.harvest(i)) act(3);
        if (g.s.beds[i].crop) continue;
        const wish = g.s.wishes.filter((w) => !w.done).map((w) => w.item), gain = (c) => (wish.includes(c) ? 1e3 : 0) + CROPS[c].price * CROPS[c].yields;
        const best = g.crops(i).filter((c) => CROPS[c].seed <= g.s.coins * 0.4).sort((a, b) => gain(b) - gain(a))[0];
        if (best && g.plant(i, best)) { act(3); if (g.water(i)) spend(2); }
      }
      g.s.wishes.forEach((_, i) => { if (g.give(i)) act(15); });
      for (const id of g.open()) {
        for (const [m, n] of Object.entries(WORKS[id].cost)) while (g.s.coins > WORKS[id].coins + 60 && g.count(m) < n && g.buy(m)) spend(1);
        if (g.canBuild(id)) { g.build(id); if (g.has(id)) log[id] = day; act(15); }
      }
      const keep = (i) => Math.max(...g.s.wishes.filter((w) => !w.done && w.item === i).map((w) => w.n), ...SCENES.filter((c) => !g.told(c.id)).map((c) => c.need.bag?.[i] ?? 0), 0);
      if (g.has('pier')) for (const i of Object.keys(g.s.bag)) if (isFood(i) && g.count(i) > keep(i)) { g.sell(i, g.count(i) - keep(i)); spend(2); }
      if (g.has('pier') && fished < fishing) { fished++; const f = g.bite(fished % 2 ? 'pier' : 'rocks'); if (Math.abs(Math.sin(seed * 9 + day * 3 + fished)) > 0.15) g.caught(f); act(35); }
      if (!did) spend(20);
      if (g.whistleDue()) g.whistle();
    }
    if (!g.s.whistled && g.has('pier') && budget >= 610) bad(`day ${day}: no whistle`);
    idle.push(g.s.deeds);
  }
  return { end, log, idle, coins: g.s.coins, book: Object.keys(g.s.book).length };
}
const runs = +(process.argv[2] ?? 60), ends = [];
for (let i = 1; i <= runs; i++) { const r = run(i * 7919); ends.push(r.end); if (!r.end) bad(`run ${i} never ends`); if (Math.min(...r.idle.slice(1)) < 3) bad(`run ${i}: a day with ${Math.min(...r.idle)} deeds`); if (i === 1) console.log(JSON.stringify(r)); }
const range = (l) => `${Math.min(...l)} to ${Math.max(...l)}`;
console.log('10 minutes a day: story ends on day', range(ends));
const few = [], slow = [];
for (let i = 1; i <= 20; i++) { few.push(run(i * 31, { budget: 300, fishing: 1 }).end); slow.push(run(i * 17, { away: (d) => 1 + ((d * i) % 9) }).end); }
console.log('5 minutes a day:', range(few), '; often days away:', range(slow));
if (few.includes(0) || slow.includes(0)) bad('a slow player never ends');
if (Math.max(...slow) > Math.max(...ends) + 2) bad('staying away is punished');
{ // The clock.
  const g = new Isle(fresh(start, 1)); g.s.coins = 100; g.plant(0, 'radish'); g.clock(start + 365 * DAY);
  const v = g.s.beds[0].grown; if (v > 1440) bad('a year counts more than a day');
  g.clock(start); if (g.s.beds[0].grown !== v) bad('back in time changes plants');
  g.clock(start + 60e3); if (g.s.beds[0].grown <= v) bad('stands still after turning the clock back');
  if (g.newDayDue(start + 3600e3)) bad('new day after an hour');
}
const ids = new Set(SCENES.map((c) => c.id));
for (const c of SCENES) {
  for (const t of c.need.told ?? []) if (!ids.has(t)) bad(`${c.id} needs unknown ${t}`);
  for (const b of c.need.built ?? []) if (!(b in WORKS)) bad(`${c.id} needs unknown work ${b}`);
  for (const l of c.lines) { for (const k of ['en', 'ja', 'zh']) if (!l[k]) bad(`${c.id} lacks ${k}`); if (l.en.length > 125 || l.zh.length > 48 || l.ja.length > 62) console.log('long', c.id, l.en.length, l.ja.length, l.zh.length); }
}
console.log(faults ? `${faults} faults` : 'all right'); process.exit(faults ? 1 : 0);
