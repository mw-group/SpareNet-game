// node --experimental-transform-types check.mjs : every card passes on time, every pair of bars can be jumped, thoughtless play loses, and three kinds of players walk all twelve lanes.
import { barsOf, CARDS, cardOf, confOf, Dice, LANES, Match, pay, TRICKS, trickOf, CLOTHES, Hundred } from './rules.ts';
const fail = (m) => { console.log('FAIL', m); process.exitCode = 1; };

/** Plays a match with a hand of our own at seat 0. `hand(match, beat)` is called 30 times a beat. */
function play(conf, hand, fine = 30) { const m = new Match(conf); for (let t = 0; !m.over; t += 1 / fine) { hand?.(m, t); m.update(t); } return m; }
const alone = (n, seed, won = 12) => { const c = confOf(n, { tricks: [], won, learned: 0 }, seed, false); return c; };
/** Presses exactly on time. */
const exact = (off = () => 0) => { let done = new Set(), due = new Map(); return (m, t) => { for (const b of m.bars.slice(Math.floor(t / 4), Math.floor(t / 4) + 2)) for (const p of b.pass) { if (!due.has(p.at)) due.set(p.at, p.at + off(m)); if (!done.has(p.at) && t >= due.get(p.at)) { done.add(p.at); m.act(0, p.kind === 'J' ? 'jump' : 'duck', due.get(p.at)); } } }; };

// 1. Every card, and every card after every other card, is passed by standing there and pressing on time.
{
  let pairs = 0, refused = 0;
  for (const uneven of [false, true]) for (const a of CARDS) for (const b of CARDS) for (const bpm of [124, 136]) {
    const conf = { seats: [{ who: 'a', human: 0, skill: 1, fear: [], tricks: [], force: 0, cards: [] }, { who: 'b', human: 1, skill: 1, fear: [], tricks: [], force: 30, cards: CARDS.map((c) => c.id) }], bpm, seed: a.pt * 7 + b.pt, sit: 2, uneven, turns: [1, 0] };
    const h = exact(); let state = 0, sure = false; const m = play(conf, (g, t) => { if (g.turn === 0 && t > 8.1 && !state) { state = 1; if (!g.place(a.id, 4 + 1)) fail(a.id + ' alone ' + g.why(a.id, 5)); if (g.place(b.id, 5 + a.bars)) sure = true; else { refused++; if (g.why(b.id, 5 + a.bars) !== 'clash' && !(a === b)) fail(`${a.id}+${b.id} ${g.why(b.id, 5 + a.bars)}`); } } h(g, t); });
    pairs++; if (m.stat.trips[0]) fail(`${a.id}+${b.id} trips on time at ${bpm}`); if (m.runs.length !== (sure ? 2 : 1)) fail('runs'); for (const r of m.runs) if (r.fail.size) fail(r.id + ' failed on time');
  }
  console.log(`cards: ${pairs} pairs passed by pressing on time, ${refused} pairs are refused when they are placed`);
}
// 2. Thoughtless play: nothing, one key again and again, jumping only on every second beat.
{
  const ways = { 'nothing': () => () => {}, 'hammering': () => { let n = 0; return (m, t) => { if (t >= n) { n = t + 0.2; m.act(0, 'jump', t); } }; }, 'jump on 1 and 3': () => { let n = 0; return (m, t) => { if (t >= n) { m.act(0, 'jump', n); n += 2; } }; }, 'exact, no tricks, no cards': () => exact(), 'loose hand (45 ms)': () => { const d = new Dice(5); return exact((m) => (d.bell() * 0.045 * m.conf.bpm) / 60); } };
  for (const [k, w] of Object.entries(ways)) { const r = LANES.map((_l, n) => { let win = 0; for (let s = 1; s <= 6; s++) win += play(alone(n, s * 31), w()).won(0) ? 1 : 0; return win; }); console.log(k.padEnd(28), r.join(' '), 'of 6'); if (k === 'nothing' && r.some((v) => v)) fail('nothing wins'); if (k === 'hammering' && r.slice(1).some((v) => v > 1)) fail('hammering wins'); }
}
// 3. Three kinds of players. The curve is the one of the plan: rope score over minutes; the good one learns faster, the new one slower.
const CURVE = [[0, 0.5], [1.3, 0.55], [3.9, 0.69], [7, 0.87], [10.1, 1.04], [16.6, 1.3], [24.5, 1.59], [28.1, 1.72], [33, 1.84], [38.2, 1.99], [44.8, 2.16], [50.1, 2.31], [53.9, 2.36], [75, 2.6]];
const power = (m) => { for (let i = 1; i < CURVE.length; i++) if (m <= CURVE[i][0]) { const [a, x] = CURVE[i - 1], [b, y] = CURVE[i]; return x + ((y - x) * (m - a)) / (b - a); } return 2.6; };
const best = (n) => { const l = TRICKS.slice(0, n).map((t) => t.id); return ['bow', 'cross', 'touch', 'half', 'squat', 'clap'].filter((t) => l.includes(t)).slice(0, 3); };
const median = (l) => l.slice().sort((a, b) => a - b)[l.length >> 1];
for (const [name, k] of [['good', 1.7], ['usual', 1], ['new', 0.55]]) {
  const all = [];
  for (let run = 0; run < 40; run++) {
    let min = 0, stickers = 0, learned = 0, games = 0; const rows = []; const d = new Dice(run * 91 + 7);
    for (let n = 0; n < 12; n++) { let won = 0, tries = 0; while (won < LANES[n].need && tries < 60) { tries++; games++; const skill = power(min * k) + d.bell() * 0.08, c = confOf(n, { tricks: best(learned), won: n, learned, skill }, run * 1000 + games, d.next() < 0.5), m = play(c, null, 6); const first = m.won(0); stickers += pay(m.points[0], n, first); if (first) won++; min += (barsOf(c.turns.length) * 4) / c.bpm + 0.28; while (learned < 10 && stickers >= TRICKS[learned].cost) stickers -= TRICKS[learned++].cost; } rows.push([tries, min, learned, stickers]); }
    all.push({ min, games, learned, rows });
  }
  console.log(name.padEnd(6), 'minutes', median(all.map((a) => a.min)).toFixed(0), 'games', median(all.map((a) => a.games)), 'tricks', median(all.map((a) => a.learned)), 'tries per lane', LANES.map((_l, n) => median(all.map((a) => a.rows[n][0]))).join(' '), '| worst', LANES.map((_l, n) => Math.max(...all.map((a) => a.rows[n][0]))).join(' '), '| tricks after lane', LANES.map((_l, n) => median(all.map((a) => a.rows[n][2]))).join(' '));
  if (all.some((a) => a.rows.some((r) => r[0] >= 60))) fail(name + ' is stuck');
}
{ const m = play({ ...confOf(4, { tricks: ['clap', 'half', 'squat'], won: 4, learned: 3, skill: 1.2 }, 5, true) }); console.log('one match', m.points.join(' '), 'cards', m.runs.map((r) => r.id + ':' + r.fail.size).join(' ')); }
{ const h = new Hundred(3, CARDS.map((c) => c.id)); h.upTo(420); let least = 9; h.pass.forEach((p, i) => { if (i) { const q = h.pass[i - 1]; least = Math.min(least, p.at - q.at); if (p.kind !== q.kind && p.at - q.at < 1) fail('hundred'); } }); if (least < 0.5) fail('hundred gap'); console.log('hundred: passes in 420 beats', h.pass.length, 'cards', h.mark.length); }
console.log('tricks cost', TRICKS.reduce((n, t) => n + t.cost, 0), 'clothes', CLOTHES.reduce((n, c) => n + c.cost, 0), trickOf('bow').len < 4 && cardOf('slow') ? '' : '');
