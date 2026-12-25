// Races every stream many times with players of different care and prints which place they get.
// Run: node check-streams.mjs
import { Pilot, Race } from './rules.ts';
import STREAMS from './content/streams.ts';
import { build, rivals } from './streams.ts';

const RUNS = 40, DT = 1 / 60;
// Not people, but a measure: "good" looks ahead and seldom errs, "fair" is a normal player, "poor" steers late and wide,
// "still" never touches the screen.
const PLAYERS = {
  good: { pause: 0.18, ahead: 17, sloppy: 0.35, current: 1, sun: 1.2, white: 0.3, care: 1.2, slip: 60 },
  fair: { pause: 0.35, ahead: 13, sloppy: 0.9, current: 0.8, sun: 0.9, white: 0.2, care: 1, slip: 14 },
  poor: { pause: 0.6, ahead: 9, sloppy: 2, current: 0.5, sun: 0.4, white: 0.3, care: 0.8, slip: 7 },
  still: null,
};
export function race(level, nature, seed) {
  let q = seed * 7919 + level * 131 + 1;
  const rnd = () => (q = (q * 48271) % 2147483647) / 2147483647;
  const r = new Race(build(level, STREAMS[level])), crew = [nature && new Pilot(nature, rnd), ...rivals(STREAMS[level].skill).map((n) => new Pilot(n, rnd))], count = [0, 0, 0, 0];
  while (r.boats.some((b) => !b.time)) {
    for (const n of r.step(DT, crew.map((p, i) => (p ? p.think(r, i, DT) : 0)))) if (n.what === 'bump') count[n.boat]++;
    if (r.time > 200) throw new Error(`stream ${level + 1}: somebody is stuck`);
  }
  return { place: r.order.indexOf(0) + 1, times: r.boats.map((b) => b.time), bumps: count, order: r.order };
}
const mean = (l) => l.reduce((a, b) => a + b, 0) / l.length;
STREAMS.forEach((_, level) => {
  const line = Object.entries(PLAYERS).map(([name, n]) => {
    const l = Array.from({ length: RUNS }, (_, i) => race(level, n, i));
    const text = `${name} ${[1, 2, 3, 4].map((p) => String(Math.round((l.filter((x) => x.place === p).length / RUNS) * 100)).padStart(3)).join('')} ${mean(l.map((x) => x.times[0])).toFixed(1)}s`;
    return name === 'good' ? `rivals ${[1, 2, 3].map((i) => mean(l.map((x) => x.times[i])).toFixed(1) + '/' + mean(l.map((x) => x.bumps[i])).toFixed(1)).join(' ')} | ${text}` : text;
  });
  console.log(`${level + 1} ${line.join(' | ')}`);
});
