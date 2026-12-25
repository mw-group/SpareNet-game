// check-winter.mjs [people]: plays whole winters with made-up people and proves the rules. node games/subgame/what-to-burn/check-winter.mjs 40
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { Night } = await import('./night.ts'), R = await import('./rules.ts');
const N = +(process.argv[2] ?? 24), bad = [], say = (ok, t) => { console.log(ok ? 'ok   ' : 'FAULT', t); if (!ok) bad.push(t); };
say(R.THINGS.length === 40, `forty things: ${R.THINGS.length}, together ${R.THINGS.reduce((a, t) => a + t.heat, 0)} heat`);
for (const w of [1, 2]) { const seen = {}; for (let n = 1; n <= 30; n++) for (const c of R.callers(n, w)) seen[c] = (seen[c] ?? 0) + 1; say(Object.keys(seen).length === 5, `winter ${w}: ${JSON.stringify(seen)}`); }

/** want: warmth at which more fuel goes in; miss: how wrong the evening guess is; look: how often the prints are read; jobs: how many repairs */
const PEOPLE = { good: { want: 36, miss: 0.07, look: 0.85, jobs: 8, slow: 0.4, smart: 1 }, usual: { want: 48, miss: 0.12, look: 0.55, jobs: 6, slow: 1, smart: 0.6 }, fresh: { want: 60, miss: 0.2, look: 0.25, jobs: 4, slow: 2, smart: 0.2 } };
/** What this person would rather burn first. */
const LOVE = { rocker: 60, shutter: 70, ladder: 45, cane: 25, pantry: 20, hatch: 25, clock: 45, shrine: 30, abacus: 40, bunk: 20, pills: 30, wardrobe: 30, violin: 30, sled: 15 };
function winter(p, seed, no = 1, only) {
  const d = R.dice(seed + 1), w = R.newWinter(no); let nights = 0, outs = 0, took = 0, nods = 0, fooled = 0, sixth = 0, waste = 0; const outAt = [];
  while (w.night <= 30) {
    const morning = JSON.stringify(w); let tries = 0;
    for (;;) {
      const free = R.daylight(w), jobs = []; let h = free; const can = R.jobsOn(w); if (can.includes('shadow')) { jobs.push('shadow'); h -= R.jobTime(w, 'shadow'); } const fix = can.filter((j) => j !== 'tracks' && j !== 'shadow'), repaired = w.done.length;
      if (can.includes('tracks') && d() < p.look && h > 3) { jobs.push('tracks'); h -= R.jobTime(w, 'tracks'); } if (fix.length && repaired < p.jobs && R.jobTime(w, fix[0]) <= h && !R.storm(w.night) && !R.storm(w.night + 1 > 30 ? 30 : w.night)) jobs.push(fix[0]); R.workDay(w, jobs);
      // Evening: guess what the night needs, bring things.
      const first = R.callers(w.night, no)[0], kind = w.tracks ? R.ASKS[first] : null, guess = (R.need(w) * (1 + (d() - 0.5) * 2 * p.miss) * (1 + p.want / 400) + R.callers(w.night, no).length * R.toll(w.night) * 0.4 - 14) / R.stove(w); if (tries) w.wood += 0; const rank = R.left(w).filter((t) => !R.lost(w, t.room)).map((t) => ({ t, v: (LOVE[t.id] ?? 0) * p.smart + (t.kind === kind ? 60 : 0) + (t.kind === 'out' || t.kind === 'house' ? 0 : 14 * p.smart) - t.heat * (only === 'big' ? 2 : 0.1) + d() * 20 })).sort((a, b) => a.v - b.v); let have = w.wood; const planned = []; for (const { t } of rank) { if (have >= guess * (tries ? 1.25 : 1) || planned.length >= R.CARRY) break; if (t.id === 'floor' && !R.left(w).every((q) => q.room !== 'guest' || q.id === 'floor')) continue; planned.push(t.id); have += t.heat * 0.95; } w.carried = planned.slice();
      w.shut = R.storm(w.night) ? ['hall', 'guest', 'attic'] : p.smart > 0.5 ? ['attic', 'guest'].filter((r) => R.canShut(w, r)) : []; const n = new Night(w); let think = 0, reply = -1; const woodAtStart = w.wood;
      while (!n.done) {
        n.step(0.1); think -= 0.1; const c = n.caller; if (c && ['ask', 'read', 'voices'].includes(c.state)) { if (reply < 0) reply = 1.5 + p.slow * (1 + d()); reply -= 0.1; if (reply <= 0) { reply = 1; if (c.state === 'voices') { for (const v of ['girl', 'boy', 'gran']) if (!c.voices.includes(v)) { n.voice(v); break; } } else if (c.answers.includes('show')) n.answer('show'); else if (c.answers.includes('sound')) n.answer('sound'); else if (c.who === 'count' && c.state === 'ask') { const right = c.numbers.indexOf(R.count(w, 'hold')); n.answer('n' + (R.has(w, 'abacus') || d() < 0.5 + 0.4 * p.smart ? right : (right + 1) % 3)); } else if (c.state === 'read') n.answer('r' + (d() < 0.4 + p.smart * 0.5 ? (c.line * 2 + 1) % 3 : 0)); else { const used = w.quiet.filter((q) => w.night - q < 3).length, lie = c.answers.includes('lie') && (c.who === 'letter' || !w.lies.some((l) => l.who === c.who && w.night - l.night < 3)); n.answer(lie && d() < 0.4 + p.smart * 0.6 ? 'lie' : used < 2 && R.has(w, 'shutter') && !n.crying && d() < 0.3 + p.smart * 0.6 ? 'quiet' : c.answers.includes('gone') ? 'gone' : 'quiet'); } } } else reply = -1;
        for (const q of n.notes) { if (q.kind === 'took') took++; if (q.kind === 'nod') nods++; if (q.kind === 'fooled') fooled++; }
        if (think <= 0 && !n.task && !n.tasks.length) { think = 0.5 + p.slow * d(); const rest = R.LENGTH - n.t; if (n.draft) n.give({ kind: 'draft', room: n.draft }); else if (n.fear > 2) n.give({ kind: 'pat' }); else if (n.warm < p.want && n.fuel < 3 && !(rest < 14 && n.warm > 24)) { const more = planned.filter((id) => R.has(w, id)); if (w.wood >= 1 && !(more.length && R.THING[more[0]].heat * 0.95 < rest / R.LENGTH * R.need(w) * 0.8 && d() < 0.4)) n.give({ kind: 'wood' }); else { const id = more.find((v) => n.reach(v) && n.canBreak(v)) ?? rank.map((q) => q.t.id).filter((v) => R.has(w, v) && n.reach(v) && n.canBreak(v)).sort((a, b) => (n.timeFor(a) - n.timeFor(b)) + (R.THING[a].heat - R.THING[b].heat) * 0.05)[0]; if (id) { if (!n.give({ kind: 'thing', id })) think = 0.2; } else if (n.bare) n.give({ kind: 'plank' }); else w.shut = []; } } }
      }
      nights++; if (n.done === 'dawn') { waste += n.warm; break; } outs++; outAt.push(w.night); if (w.night === 6) sixth = 1; tries++; Object.assign(w, JSON.parse(morning)); if (tries > 8) return { stuck: w.night, ...(console.log('stuck', w.night, w.planks, w.wood | 0, R.left(w).length), {}) };
    }
    w.night++;
  }
  w.night = 30; return { left: R.left(w).length, planks: w.planks, outs, sixth, took, nods, fooled, minutes: (nights * 150 + nights * 85) / 60, end: R.ending(w), outAt, wood: w.wood, vows: R.VOWS.filter((v) => R.kept(w, v)) };
}
const mid = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1], rate = {};
for (const [name, p] of Object.entries(PEOPLE)) for (const no of [1, 2]) {
  const all = Array.from({ length: N }, (_, i) => winter(p, i * 17 + no, no)), ok = all.filter((r) => !r.stuck), L = ok.map((r) => r.left); rate[name + no] = mid(L); const at = {}; ok.forEach((r) => r.outAt.forEach((n) => (at[n] = (at[n] ?? 0) + 1)));
  say(ok.length === N, `${name}, winter ${no}: ${ok.length}/${N} reach day; things left ${Math.min(...L)} to ${Math.max(...L)}, half have ${mid(L)}; planks ${(ok.reduce((a, r) => a + r.planks, 0) / ok.length).toFixed(1)}; fire out ${(ok.reduce((a, r) => a + r.outs, 0) / ok.length).toFixed(1)} times, sixth night ${Math.round((100 * ok.filter((r) => r.sixth).length) / N)}%; took ${mid(ok.map((r) => r.took))} nods ${mid(ok.map((r) => r.nods))} fooled ${mid(ok.map((r) => r.fooled))}; ${Math.round(mid(ok.map((r) => r.minutes)))} min; ends ${['all', 'known', 'people'].map((e) => ok.filter((r) => r.end === e).length).join('/')}; out at ${JSON.stringify(at)}`);
}
{ const all = Array.from({ length: N }, (_, i) => winter(PEOPLE.usual, i * 5 + 3, 1, 'big')); say(all.every((r) => !r.stuck), `largest things first still reaches day; left ${mid(all.map((r) => r.left ?? -1))}, planks ${mid(all.map((r) => r.planks ?? -1))}`); }
say(rate.good1 >= 12 && rate.usual1 >= 4 && rate.usual1 <= 12 && rate.fresh1 < rate.usual1, 'three ways to play end in three places');
console.log(bad.length ? `${bad.length} FAULTS` : 'all good'); process.exit(bad.length ? 1 : 0);
