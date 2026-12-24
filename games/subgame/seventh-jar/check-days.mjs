// Plays the whole shop with people of three kinds and says how many days each chapter takes.
// node --experimental-transform-types check-days.mjs [runs]
import { Morning, CHAPTERS, JARS, BRICKS, KINDS, count, peakOf, slowness, weatherOf, OPEN } from './rules.ts';
let seed = 7; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const gauss = () => { let s = 0; for (let i = 0; i < 12; i++) s += rnd(); return s - 6; };
const PLANS = { best: { w: 4, g: 4 }, sour: { r: 3, g: 3, w: 2 }, soft: { g: 3, c: 2, w: 2, r: 1 } };
const nextKind = (mem, plan) => { const rest = count(mem.length >= 8 ? mem.slice(1) : mem); let b = 'w', most = -9; for (const k of KINDS) { const d = (plan[k] ?? 0) - rest[k]; if (d > most) { most = d; b = k; } } return b; };
function plan(chapter, i) { if (chapter < 3) return PLANS.best; const c = i % 6; if (chapter >= 5 && c === 2) return PLANS.soft; if (chapter >= 5 && (c === 1 || (c === 4 && chapter >= 6))) return PLANS.sour; return PLANS.best; }
export function play(who) {
  let chapter = 0, coins = 0, brick = 0, day = 0, woken = null, jars = [{ no: 0, mem: ['w', 'w', 'w'], own: null, place: 'table', scent: 0 }], fails = 0; const days = Array(12).fill(0), powers = Array(12).fill(0), incomes = Array(12).fill(0);
  while (chapter < 12 && day < 200) {
    day++; days[chapter]++;
    if (chapter >= 10 && !woken) woken = [];
    const m = new Morning({ chapter, weather: weatherOf(chapter, rnd()), brick, jars, woken, first: day === 1 });
    const pick = (j, i) => (rnd() < who.wild ? KINDS[Math.floor(rnd() * 4)] : nextKind(j.mem, plan(chapter, i)));
    const give = (j) => { let k = pick(j, jars.indexOf(j)); if (m.refuse(j, k) === 'white') k = 'g'; return m.feed(j, k); };
    const err = new Map(), roll = (j) => err.set(j.no, gauss() * who.err * 0.8);
    const wake = () => { if (woken && woken.length < 8) { const k = KINDS.find((q) => count(woken)[q] < { g: 4, r: 2, w: 1, c: 1 }[q]); m.wake(rnd() < who.wild ? KINDS[Math.floor(rnd() * 4)] : k); } };
    for (const j of jars) if (j.no !== 6) j.place = j.no === 4 ? 'stove' : j.no === 5 ? 'sill' : 'table';
    if (chapter >= 3) { const s = jars.filter((j) => j.no !== 6).sort((a, b) => peakOf(a) - peakOf(b)); if (s.length > 1) m.move(s[0], 'stove'); if (s.length > 2 && m.room('stove') > 1) m.move(s[1], 'stove'); if (s.length > 4) m.move(s[s.length - 1], 'sill'); }
    if (day > 1) for (const j of [...jars]) { give(j); roll(j); } else roll(jars[0]);
    wake(); m.open = true; let hold = 0;
    while (!m.over) {
      for (const n of m.tick(0.5)) { if (n.what === 'bell') wake(); }
      hold -= 0.5; if (hold > 0) continue;
      // One hand: one thing at a time.
      let best = null, bl = 1e9;
      for (const j of jars) { const l = m.left(j); if (l === null) continue; const seen = l + (err.get(j.no) ?? 0); if (seen < bl) { bl = seen; best = j; } }
      const early = who.queue ? 5 : 0, crowd = jars.filter((j) => { const l = m.left(j); return l !== null && l < m.bake * 1.4; }).length;
      if (best && !m.oven && bl <= (crowd > 1 ? m.half(best) + early : 2)) { if (m.put(best)) { hold = 2; continue; } }
      const idle = jars.find((j) => (j.own === null || m.grown(j) > 1.3) && m.time + peakOf(j) * m.slow(j) - 8 < m.lastEntry());
      if (idle) { if (give(idle)) { roll(idle); hold = 3; } }
    }
    coins += m.earned() - m.spent; powers[chapter] = Math.max(powers[chapter], m.total()); incomes[chapter] += m.earned();
    if (m.done()) { coins += m.chapter.gift; chapter++; } else fails++;
    // Shop: the next jar, and bricks when three jars stand there.
    for (;;) { const n = jars.filter((j) => j.no !== 6).length; if (brick < 2 && n >= 2 + brick * 2 + 1 && coins >= BRICKS[brick + 1].price) { coins -= BRICKS[++brick].price; continue; } if (n < 6 && coins >= JARS[n].price && !(brick < 2 && n >= 3 + brick * 2 && n > 4)) { coins -= JARS[n].price; jars.push({ no: n, mem: ['w', 'w', 'w'], own: null, place: 'table', scent: 0 }); continue; } break; }
  }
  return { day, fails, days, powers, incomes };
}
const runs = +(process.argv[2] ?? 100);
for (const [name, who] of [['good', { err: 5, wild: 0, queue: true }], ['usual', { err: 12, wild: 0.08, queue: true }], ['new', { err: 24, wild: 0.4 }]]) {
  const r = Array.from({ length: runs }, () => play(who)), d = r.map((x) => x.day).sort((a, b) => a - b), av = (f) => (r.reduce((s, x) => s + f(x), 0) / runs);
  console.log(name, 'days median', d[runs >> 1], 'max', d[runs - 1], 'fails', av((x) => x.fails).toFixed(1));
  console.log('  days per chapter', CHAPTERS.slice(0, 12).map((_, i) => av((x) => x.days[i]).toFixed(1)).join(' ')); console.log('  best morning   ', CHAPTERS.slice(0, 12).map((c, i) => av((x) => x.powers[i]).toFixed(0) + '/' + c.need).join(' '));
}
