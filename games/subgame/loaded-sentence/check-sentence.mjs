// node check-sentence.mjs [quick]: the damage table, no sentence may be better than all others, and three kinds of people who play the eight books in the real fight.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'), F = await import('./fight.ts'); let bad = 0; const no = (v) => { bad++; console.log('!!', v); };
const W = { '，': 'comma', '！': 'bang', '——': 'dash', '……': 'dots', '“”': 'quote', 石: 'stone', 雨: 'rain', 针: 'needle', 钟: 'bell', 重: 'heavy', 双: 'twin', 第一个: 'first', 最后的: 'last' };
for (const [s, want] of [['石 ， 石', 12.3], ['重 石 ， 针', 18.5], ['重 双 石 “”', 28.5], ['第一个 重 石 —— 雨 ， 最后的 双 钟', 60.6], ['最后的 双 钟 —— 雨 ， 第一个 重 石', 37.7]]) { const v = R.worth(R.read(s.split(' ').map((c) => W[c]))); console.log(s, v.toFixed(1), want); if (Math.abs(v - want) > 0.6) no(`${s}: ${v.toFixed(1)}, not ${want}`); }

const mixUp = (l, d) => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(d() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
/** The best of so many tries; starts from what was good before and swaps. */
const arrange = (hand, slots, tries, d, was = null) => { let best = null, top = -1; for (let k = 0; k < tries; k++) { let b; if (best && k > tries / 4) { b = [...best]; const rest = [...hand]; for (const c of b) if (c) rest.splice(rest.indexOf(c), 1); const i = Math.floor(d() * slots), j = Math.floor(d() * (slots + rest.length)); if (j < slots) [b[i], b[j]] = [b[j], b[i]]; else b[i] = rest[j - slots]; } else if (k === 0 && was) b = [...was, ...Array(slots).fill(null)].slice(0, slots); else { b = mixUp(hand, d).slice(0, slots); while (b.length < slots) b.push(null); } if (!b.some(R.isThing)) continue; const v = R.worth(R.read(b)); if (v > top) { top = v; best = b; } } return best ?? hand.slice(0, slots); };
{ const d = R.dice(7), tops = [], gains = [], things = {}; const N = process.argv.includes('quick') ? 200 : 600; for (let k = 0; k < N; k++) { const hand = Array.from({ length: 14 }, () => R.CARDS[Math.floor(d() * 23)]); hand[0] = 'stone'; let sum = 0; for (let i = 0; i < 6; i++) sum += R.worth(R.read(mixUp(hand, d).slice(0, 9))); const b = arrange(hand, 9, 260, d), v = R.worth(R.read(b)); tops.push(v); gains.push(v / (sum / 6)); for (const c of new Set(b.filter(R.isThing))) things[c] = (things[c] ?? 0) + 1; } tops.sort((a, b) => a - b); const mid = tops[N >> 1], max = tops[N - 1]; console.log('random hands: middle', mid.toFixed(0), 'best', max.toFixed(0), 'ordering gains', (gains.reduce((a, b) => a + b, 0) / N).toFixed(2), Object.entries(things).map(([k, v]) => k + ' ' + Math.round((v / N) * 100) + '%').join(', ')); if (max > mid * 2.5) no('one sentence beats everything'); }

/** Walks away from what is near, keeps inside, rolls when it gets tight. */
export function play(set, seed, skill) {
  const d = R.dice(seed), f = new F.Fight(set, d); let wait = 0, o = { x: 0, y: 0, roll: false, tap: false, hold: false };
  while (!f.done && f.t < 240) {
    if ((wait -= 1 / 30) <= 0) {
      wait = 0.05 + (1 - skill) * 0.3; let x = 0, y = 0, tight = 0; const flee = (q, r, k) => { const dx = f.x - q.x, dy = f.y - q.y, v = Math.hypot(dx, dy) || 1; if (v < r) { const w = (k * (r - v)) / r; x += (dx / v) * w; y += (dy / v) * w; return v; } return 1e3; };
      for (const m of f.mobs) if (m.y < 900) { const v = flee(m, 230 + m.r, 1.6) - m.r; if (v < 34) tight = 1; } for (const s of f.spits) { const ahead = { x: s.x + s.vx * 0.25, y: s.y + s.vy * 0.25 }; if (flee(ahead, 120, 1.8) < 40) tight = 1; } if (set.boss === 3) for (const m of f.mobs) for (let i = 1; i < 8; i++) { const q = { x: m.x + m.aim * i * 84, y: m.y }; if (Math.abs(q.x - f.x) < 200 && Math.abs(m.y - f.y) < 110) { y += (f.y > m.y ? 1 : -1) * 2; if (Math.abs(m.y - f.y) < 60) tight = 1; } } for (const z of f.zones) if (flee(z, z.r + 40, 2.5) < z.r && z.t < 0.3) tight = 1;
      x -= (f.x / F.X) ** 3 * 1.6; const cy = (F.UP + F.LOW) / 2; y -= ((f.y - cy) / ((F.UP - F.LOW) / 2)) ** 3 * 1.6; x += Math.sin(f.t * 0.6 + seed) * 0.12; y += Math.cos(f.t * 0.5 + seed) * 0.12; x += (d() - 0.5) * (1 - skill) * 1.6; y += (d() - 0.5) * (1 - skill) * 1.6;
      const v = Math.hypot(x, y); o = { x: v ? x / v : 0, y: v ? y / v : 0, roll: !!tight && d() < skill, tap: false, hold: false }; if (v < 0.1) o.x = o.y = 0;
    } f.step(1 / 30, o); o.roll = false; f.notes.length = 0;
  } return f;
}
/** What to take, by trying it on the target. */
const choose = (list, hand, slots, tries, d) => { let best = null, top = R.worth(R.read(arrange(hand, slots, tries, d))) * 1.005; for (const c of list) { const v = R.worth(R.read(arrange([...hand, c], slots, tries, d))) * (R.isThing(c) && !hand.includes(c) ? 1.06 : 1); if (v > top) { top = v; best = c; } } return best; };
const fails = {};
export function campaign(skill, tries, seed) {
  const d = R.dice(seed + 1000), own = { ...R.BARE }; let ink = 0, minutes = 0, runs = 0; const per = [], paid = new Set(), hpLog = [], pageT = [], bossT = [];
  for (let b = 0; b < 8; b++) {
    let pins = [], n = 0, mark = null, won = false;
    while (!won && n < 40) {
      n++; runs++; let page = 0, hand = ['stone', 'stone', 'comma'], belt; if (mark) { page = mark.page; hand = [...mark.hand]; } else { hand.push(...pins); for (let i = 0; i < own.mark; i++) hand.push(R.offer(b, hand, 1, d)[0]); } let life = R.hearts(own, b); minutes += 0.17;
      for (; page < 7; page++) {
        const slots = R.slotsOn(own, page); belt = arrange(hand, slots, tries, d); const f = play({ belt, crowd: page < 6 ? R.BOOKS[b].pages[page] : null, boss: page < 6 ? -1 : b, book: b, page, need: R.BOOKS[b].need, hearts: R.hearts(own, b), life, ink: R.inkOf(own), seed: 1, blocks: F.blocksOf(b, page) }, Math.floor(d() * 1e6), skill);
        minutes += f.t / 60 + 0.2; (page < 6 ? pageT : bossT).push([b, f.t]); if (page < 6 || f.done === 'won') { const key = b * 10 + page; if (!paid.has(key) && f.done === 'won') { paid.add(key); ink += R.pagePay(b); } } if (f.done !== 'won') { const k = b + 1 + '.' + (page + 1); fails[k] = (fails[k] ?? 0) + 1; break; } life = Math.min(R.hearts(own, b), f.hearts + 1);
        if (page < 6 && hand.length < R.HAND) { const c = choose(R.offer(b, hand, R.offers(own), d), hand, R.slotsOn(own, page + 1), Math.ceil(tries / 3), d); if (c) hand.push(c); else life = Math.min(R.hearts(own, b), life + 1); }
        if (page === 2 || page === 5) mark = { page: page + 1, hand: [...hand] };
      }
      if (page === 7) { won = true; ink += R.bookPay(b); hpLog.push(life); } else { const c = belt.find((v) => v && v !== 'stone' && v !== 'comma') ?? null; if (c && pins.length < 4) { pins.push(c); if (mark) mark.hand.push(c); } }
      for (const g of ['slots', 'sleeve', 'ink', 'mark', 'more']) { const q = R.SHOP.find((v) => v.id === g); while (own[g] < q.price.length && b >= q.from && ink >= q.price[own[g]]) { ink -= q.price[own[g]]; own[g]++; } }
    } per.push(n); if (!won) { no(`book ${b + 1} never done, seed ${seed}`); break; }
  } return { minutes, runs, per, ink, own, hpLog, pageT, bossT };
}
if (!process.argv.includes('table')) for (const [name, skill, tries] of [['good', 0.95, 200], ['usual', 0.75, 45], ['new', 0.5, 14]]) {
  const N = process.argv.includes('quick') ? 4 : 10, all = Array.from({ length: N }, (_, i) => campaign(skill, tries, i + 1)), avg = (f) => all.reduce((a, r) => a + f(r), 0) / N, mean = (l, b) => { const q = l.filter((v) => v[0] === b); return q.length ? Math.round(q.reduce((a, v) => a + v[1], 0) / q.length) : 0; };
  console.log(name, 'minutes', avg((r) => r.minutes).toFixed(0), 'runs', avg((r) => r.runs).toFixed(1), 'a book', R.BOOKS.map((_, i) => avg((r) => r.per[i] ?? 0).toFixed(1)).join(' '), 'ink left', avg((r) => r.ink).toFixed(0)); const P = all.flatMap((r) => r.pageT), B = all.flatMap((r) => r.bossT); console.log('   seconds a page', R.BOOKS.map((_, i) => mean(P, i)).join(' '), '| a boss', R.BOOKS.map((_, i) => mean(B, i)).join(' '), '| most tries', Math.max(...all.flatMap((r) => r.per)));
}
if (Object.keys(fails).length) console.log('lost on', JSON.stringify(fails));
console.log(bad ? `${bad} faults` : 'all good');
