// Every night has places where one drum serves all banks; three kinds of players go through all nights.
// node --experimental-transform-types --no-warnings check-nights.mjs [runs]
import { NIGHTS, TOOLS, PRICE, HOLD, BARE, Ear, plan, spots, tolOf, beatOf, travel, away, share, wages, LOST, NEED, SOFT, ROUNDS, FULL, CYCLE, pack, unpack } from './rules.ts';
const runs = +(process.argv[2] ?? 60);
let bad = 0; const SPOTS = NIGHTS.map((n, i) => { const s = spots(n, tolOf(i)), own = plan(n, n.at, tolOf(i)); if (!s.length || own.share < 0.999) bad++; console.log(`night ${String(i + 1).padStart(2)}: ${String(s.length).padStart(4)} places of 1180, written place ${n.at} share ${own.share.toFixed(2)} slack ${own.slack.toFixed(2)}, strokes ${own.strokes.map((q) => q.at.toFixed(1) + (q.soft ? 's' : '')).join(' ')}`); return s; });
const own = { bpm: 100, banks: [{ x: 320, y: 0, on: [1, 3, 5] }, { x: 1200, y: 500, on: [2, 8] }] }, back = unpack(pack(own, { x: 440, y: 260, r: 5 })); if (JSON.stringify(back) !== JSON.stringify({ own, best: { x: 440, y: 260, r: 5 } })) { bad++; console.log('letters broken', back); }
// ── Players ── hand: seconds the hand shakes; first: metres off at first; learn: part put right each round; lead: seconds late at first
const KINDS = { good: { hand: 0.022, first: 55, learn: 0.55, lead: 0.05 }, usual: { hand: 0.04, first: 110, learn: 0.4, lead: 0.12 }, new: { hand: 0.065, first: 170, learn: 0.28, lead: 0.2 } };
const g = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
function night(i, who, kit) {
  const n = NIGHTS[i], beat = beatOf(n), tol = tolOf(i, kit.mallet), ears = n.banks.map((b) => new Ear(b, beat, tol)), list = SPOTS[i], goal = list[Math.floor(Math.random() * list.length)].p, best = list.reduce((a, b) => (b.slack > a.slack ? b : a)), aim = Math.random() < 0.5 ? best.p : goal, p0 = plan(n, aim, tol), oar = 1 - 0.12 * kit.oar, a = Math.random() * 7; let ox = Math.cos(a) * who.first * oar * Math.abs(g()), oy = Math.sin(a) * who.first * oar * Math.abs(g()), lead = who.lead * (0.5 + Math.random()), lamps = 0;
  const learn = Math.min(0.85, who.learn * (1 + 0.18 * kit.float)); for (let r = 0; r < ROUNDS; r++) {
    const pos = [Math.max(20, Math.min(1180, aim[0] + ox)), Math.max(60, Math.min(440, aim[1] + oy))];
    for (const q of p0.strokes) { const at = q.at > CYCLE / 2 + 2 ? q.at - CYCLE : q.at, t = (r * CYCLE + at) * beat + lead + g() * who.hand * (1 - 0.06 * kit.mallet); n.banks.forEach((b, k) => { if (q.soft && away(pos, b) > SOFT) return; ears[k].hear(t + travel(pos, [b.x, b.y], n.wind)); }); }
    if (share(ears, r) >= NEED && ++lamps >= FULL) return r + 1; const w = n.drift * HOLD[kit.anchor]; ox = ox * (1 - learn) + Math.cos(n.way) * w * (1 - learn); oy = oy * (1 - learn) + Math.sin(n.way) * w * (1 - learn); lead *= 1 - learn;
  } return 0;
}
for (const [name, who] of Object.entries(KINDS)) {
  const sum = { nights: 0, most: 0, min: 0, spent: 0, left: 0 }, tries = Array(24).fill(0), rounds = Array(24).fill(0);
  for (let q = 0; q < runs; q++) { const kit = { ...BARE }; let coin = 0, nights = 0, spent = 0, sec = 0; for (let i = 0; i < 24; ) { nights++; tries[i]++; if (nights > 400) break; const r = night(i, who, kit); sec += ((r || ROUNDS) + 1.5) * CYCLE * beatOf(NIGHTS[i]); if (r) { coin += wages(r); rounds[i] += r; i++; } else coin += LOST; for (;;) { const c = TOOLS.filter((t) => kit[t] < 2 && (t !== 'anchor' || i > 7)).sort((a, b) => PRICE[a][kit[a]] - PRICE[b][kit[b]])[0]; if (!c || PRICE[c][kit[c]] > coin) break; coin -= PRICE[c][kit[c]]; spent += PRICE[c][kit[c]]; kit[c]++; } } sum.nights += nights; sum.most = Math.max(sum.most, nights); sum.min += sec / 60; sum.spent += spent; sum.left += coin; }
  console.log(`${name.padEnd(6)} nights ${(sum.nights / runs).toFixed(1)} most ${sum.most} minutes ${(sum.min / runs).toFixed(0)} spent ${(sum.spent / runs).toFixed(0)} left ${(sum.left / runs).toFixed(0)} | rounds ${rounds.map((v) => (v / runs).toFixed(1)).join(' ')} | tries ${tries.map((v) => (v / runs).toFixed(1)).join(' ')}`);
}
console.log(bad ? `${bad} FAULTS` : 'all nights can be served'); process.exit(bad ? 1 : 0);
