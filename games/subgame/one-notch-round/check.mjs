// One Notch Round: plays every night with a middling set of towers, by three kinds of players and by nobody.
//   node --experimental-strip-types --no-warnings check.mjs [times] [from] [step]
// A night passes the check when a usual player holds it at least 55 times in 100, and nobody holds it by never turning.
import { NIGHTS, play, PLAYERS, spread } from './night.ts';
const S = { b: 'bow', h: 'hammer', c: 'can', f: 'fan', w: 'whistle', m: 'magnet' }, SETS = ['bwh', 'mmf', 'bbhf', 'hwcm', 'mmwhc', 'ffmbw', 'bbmmhh', 'bbchhw', 'hhbffcm', 'bbmmhhw', 'hhwwffbc', 'bbmmffhc', 'ffmmwwhc', 'bbmmhhfw', 'hhwwccbf', 'bbcchhfw', 'bbffcchm', 'hhbmmcfw', 'bbwwhhcm', 'ccbwwhfm'];
const times = +(process.argv[2] ?? 60), from = +(process.argv[3] ?? 0), step = +(process.argv[4] ?? 1); let bad = 0;
for (let i = from; i < NIGHTS.length; i += step) {
  const seats = spread([...SETS[i]].map((c) => S[c])), out = ['good', 'usual', 'new', null].map((w) => { let win = 0, lost = 0, t = 0, turns = 0; for (let s = 0; s < times; s++) { const n = play(i, seats, i, s * 31 + i + 1, w ? PLAYERS[w] : null); win += n.won ? 1 : 0; lost += 10 - n.cakes; t += n.t; turns += n.turns; } return { p: Math.round(win / times * 100), lost: (lost / times).toFixed(1), t: Math.round(t / times), turns: Math.round(turns / times) }; });
  const ok = out[1].p >= 55 && out[3].p <= 60; if (!ok) bad++;
  console.log(`| ${i + 1} | ${NIGHTS[i].count} | ${NIGHTS[i].gap} | ${SETS[i]} | ${out.map((o) => `${o.p}% / ${o.lost}`).join(' | ')} | ${out[1].t} s | ${out[1].turns} |${ok ? '' : ' !'}`);
}
process.exitCode = bad ? 1 : 0;
