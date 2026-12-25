// Proof of the album: simulated players go through all twelve pages. node check-pages.mjs [players]
import { bare, FROM, need, PAGES, pageShot, pay, PRICE, rng, Shot, TOOLS } from './rules.ts';
const N = +(process.argv[2] ?? 30), SKILL = { good: { every: 0.45, looks: 14, slip: 0.05 }, usual: { every: 0.85, looks: 7, slip: 0.14 }, fresh: { every: 1.5, looks: 3, slip: 0.28 } };
const photo = (page, k, seed, kit, skill, hold) => {
  const s = new Shot(pageShot(page, k, seed, kit, hold ? {} : { brains: [skill] })), W = PAGES[page].width; let t = 0;
  while (!s.over && t++ < 400) { if (kit.whistle && s.t > s.time + 0.4 - 0.9 * kit.whistle) s.blow(); s.step(0.05, [hold ? hold(s, W) : null]); }
  const m = s.marks(); return { score: m.list[0].total, all: m.all, face: m.list[0].face, blur: m.list[0].blur, sum: m.list.reduce((a, q) => a + q.total, 0) };
};
const page = (i, kit, skill, r, hold) => { let sum = 0, all = 0, blur = 0; for (let k = 0; k < PAGES[i].shots; k++) { const p = photo(i, k, Math.floor(r() * 1e9), kit, skill, hold); sum += p.score; all += p.all ? 1 : 0; blur += p.blur ? 1 : 0; } return { sum, all, blur }; };
for (const [name, skill] of Object.entries(SKILL)) {
  const tries = PAGES.map(() => 0), worst = PAGES.map(() => 0), first = PAGES.map(() => 0), gold = PAGES.map(() => 0); let minutes = 0, paper = 0, all = 0, shots = 0, blur = 0, stuck = 0;
  for (let n = 0; n < N; n++) {
    const r = rng(n * 77 + 5), kit = bare(); let cash = 0;
    for (let i = 0; i < 12; i++) {
      let k = 0; for (;;) {
        k++; const q = page(i, kit, skill, r), won = q.sum >= need(i, k - 1); minutes += (PAGES[i].shots * 20 + 14) / 60; all += q.all; blur += q.blur; shots += PAGES[i].shots; const got = pay(q.sum, i, won); cash += got; paper += got; if (q.sum >= PAGES[i].gold) gold[i]++;
        for (const t of TOOLS) while (kit[t] < 2 && i + 1 >= FROM[t] && cash >= PRICE[t][kit[t]]) cash -= PRICE[t][kit[t]++];
        if (won || k >= 40) { if (k >= 40) stuck++; break; }
      } tries[i] += k; worst[i] = Math.max(worst[i], k); if (k === 1) first[i]++;
    }
  }
  console.log(`${name}: ${(minutes / N).toFixed(1)} min, ${(tries.reduce((a, b) => a + b, 0) / N).toFixed(1)} goes, paper ${Math.round(paper / N)}, everyone seen ${Math.round((100 * all) / shots)}%, blurred ${blur}, stuck ${stuck}\n  first go % ${first.map((v) => Math.round((100 * v) / N)).join(' ')}\n  goes ${tries.map((v) => (v / N).toFixed(1)).join(' ')}   worst ${worst.join(' ')}\n  gold per go % ${gold.map((v, i) => Math.round((100 * v) / tries[i])).join(' ')}`);
}
// Ways to play without thinking.
const still = { walk: 0, up: false, down: false, to: null, low: true };
const lazy = { 'crouch in front': (s) => ({ ...still, down: s.men[0].row > 0 }), 'crouch in the middle': (s, W) => ({ ...still, to: W / 2, down: s.men[0].row > 0 }), 'stand up at the back': (s) => ({ ...still, low: false, up: true }), 'never move': () => ({ ...still, low: false }), 'behind a child': (s) => { const c = s.men.filter((m) => m.who === 'pupil' || m.who === 'girl')[0] ?? s.men[1]; return { ...still, low: false, to: s.t < 9.5 ? c.x : null, up: s.men[0].row <= c.row && s.t < 9.5, down: s.men[0].row > c.row + 1 }; } };
for (const [name, fn] of Object.entries(lazy)) { const r = rng(3); console.log(name.padEnd(22), 'passes %', PAGES.map((p, i) => { let k = 0; for (let n = 0; n < 40; n++) if (page(i, bare(), null, r, fn).sum >= p.pass) k++; return Math.round(k * 2.5); }).join(' ')); }
