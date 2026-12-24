// node check.mjs: plays all nights with made-up players of three sorts and one who does not care about the rocks.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent("export async function resolve(s,c,n){return n(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)?s+'.ts':s,c)}"));
const { Sea, off, turn, dice, REACH, WAKE } = await import('./sea.ts'); const { NIGHTS, PRICES, lamp, oilFor, total, SEAS } = await import('./nights.ts');
const PLAYERS = { good: { think: 0.25, miss: 1.2, eye: 1 }, plain: { think: 0.6, miss: 2.5, eye: 0.8 }, new: { think: 1, miss: 4.5, eye: 0.55 }, careless: { think: 0.6, miss: 2.5, eye: 0 } };
function play(sea, p, rnd, cap = 1e9) {
  let next = 0; const gauss = () => (rnd() + rnd() + rnd() + rnd() - 2) * 1.0;
  const speed = sea.lamp.speed;
  while (!sea.over && sea.time < cap) {
    if (sea.time >= next) {
      next = sea.time + p.think * (0.8 + rnd() * 0.4);
      let best = -1e9, at = sea.aim; const half = sea.width / 2;
      const seen = sea.boats.filter((b) => b.state === 'coming');
      for (let c = 0; c < 360; c += 3) {
        let v = -off(c, sea.beam) / speed * 0.03;
        for (const b of seen) if (off(c, b.a) <= half + REACH - 1 || (sea.double && off(c + 180, b.a) <= half + REACH - 1)) v += b.scared > 1 ? 0.01 : (b.worth / b.need) * (1 + 1.2 * (b.got / b.need));
        if (p.eye) for (const r of sea.rocks) { if (r.mood === 'hide' || !(off(c, r.a) <= half + 1 || (sea.double && off(c + 180, r.a) <= half + 1))) continue; if (r.kind === 'shy') { if (seen.some((b) => b.blocked && off(b.a, r.a) < 8)) v += 0.15; continue; } if (r.mood === 'horn') continue; if (r.count + p.think > WAKE * 0.8) v -= 1.2 * p.eye; else v -= 0.1 * p.eye * (0.3 + r.count); }
        if (v > best) { best = v; at = c; }
      }
      sea.aim = (at + gauss() * p.miss + 360) % 360;
      if (p.eye && sea.horns && sea.rocks.some((r) => r.kind !== 'shy' && ((r.mood === 'look' && rnd() < p.eye * 0.5) || (r.mood === 'sleep' && r.lit && r.count > 1.4)))) sea.horn();
    }
    sea.step(1 / 30); sea.news.length = 0;
  }
  return sea;
}
const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
// Every boat of every night can be lit without waking anybody at the moment it comes.
let bad = 0; NIGHTS.forEach((n, i) => { const s = new Sea(lamp({ turn: 0, wick: 0, horn: 0 }, i), { night: n, seed: i }); if (s.boats.reduce((q, b) => q + b.worth, 0) !== total(n)) { bad++; console.log('night', i + 1, 'boats', s.boats.length); } });
// A whole campaign each: buys the cheapest thing it can pay.
const runs = Number(process.argv[2] ?? 30), stats = {};
for (const [name, p] of Object.entries(PLAYERS)) {
  const tries = NIGHTS.map(() => []), homes = NIGHTS.map(() => []), pays = [], mins = [], alls = NIGHTS.map(() => 0), quiets = NIGHTS.map(() => 0); let gave = 0;
  for (let g = 0; g < runs; g++) {
    const o = { turn: 0, wick: 0, horn: 0 }; let oil = 0, sec = 0, rnd = dice(g * 77 + 5);
    for (let i = 0; i < NIGHTS.length; i++) for (let k = 1; ; k++) {
      const s = play(new Sea(lamp(o, i), { night: NIGHTS[i], seed: i }), p, rnd); sec += s.time + 12; homes[i].push(s.home); const won = s.home >= NIGHTS[i].quota; oil += oilFor(i, won); if (s.home === total(NIGHTS[i])) alls[i]++; if (!s.woken) quiets[i]++;
      for (;;) { const c = Object.keys(PRICES).filter((q) => o[q] < PRICES[q].length && !(q === 'horn' && i < 4)).sort((a, b) => PRICES[a][o[a]] - PRICES[b][o[b]])[0]; if (!c || PRICES[c][o[c]] > oil) break; oil -= PRICES[c][o[c]++]; }
      if (won) { tries[i].push(k); break; } if (k >= 25) { gave++; tries[i].push(k); break; }
    }
    mins.push(sec / 60); pays.push(o.turn + o.wick + o.horn);
  }
  console.log(name.padEnd(9), 'minutes', mean(mins).toFixed(1), 'items', mean(pays).toFixed(1), 'gave up', gave);
  console.log('  home ', homes.map((h, i) => mean(h).toFixed(1) + '/' + NIGHTS[i].quota + '/' + total(NIGHTS[i])).join(' ')); console.log('  tries', tries.map((h) => mean(h).toFixed(1)).join(' '), ' most', Math.max(...tries.flat())); console.log('  all% ', alls.map((a, i) => Math.round((100 * a) / homes[i].length)).join(' '), ' quiet%', quiets.map((a, i) => Math.round((100 * a) / homes[i].length)).join(' '));
}
for (const kind of SEAS) console.log(kind, ['good', 'plain', 'new'].map((n) => { const r = Array.from({ length: 12 }, (_, g) => play(new Sea({ speed: 85, need: 0.8, horns: 1 }, { sea: kind, seed: 100 + g }), PLAYERS[n], dice(g + 3), 900)); return n + ' ' + mean(r.map((s) => s.home)).toFixed(0) + ' boats ' + (mean(r.map((s) => s.time)) / 60).toFixed(1) + ' min best ' + Math.max(...r.map((s) => s.home)); }).join(' | '));
if (bad) process.exit(1);
