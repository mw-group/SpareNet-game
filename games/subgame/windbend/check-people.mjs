// How hard is a race for a person? A stand-in with plain keys (left, nothing, right), slow eyes and shaky aim rides
// against the riders of the computer, with the riding aid. No picture:
//   node --experimental-strip-types check-people.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { Race } = await import('./rules.ts');
const { Rival } = await import('./rival.ts');
const { markAt, numberAt } = await import('./track.ts');
const { ORDER, track } = await import('./tracks.ts');

const KINDS = { idle: { wait: 9, miss: 0, slide: false, brake: 0.01 }, new: { wait: 0.32, miss: 2.2, slide: false, brake: 0.5 }, usual: { wait: 0.24, miss: 1.2, slide: false, brake: 1 }, good: { wait: 0.18, miss: 0.5, slide: true, brake: 1 } };
function person(race, me, k) {
  if (k.wait > 5) return () => ({ steer: 0, gas: 1, brake: 0, slide: false }); // hands off
  person.hard = false;
  let steer = 0, key = 0, due = 0, slide = 0; const late = [];
  return () => {
    const r = race.riders[me], t = race.track; due -= 1 / 60;
    if (due <= 0) {
      due = k.wait * 0.6;
      const look = 9 + r.v * 0.55, there = r.s + look, m = markAt(t, r.s), n = markAt(t, there), want = numberAt(t.line, there) + Math.sin(r.s * 0.021 + me) * k.miss, aim = Math.atan2(want - r.d, look) - r.yaw + n.bend * look * 0.42;
      late.push({ at: race.time + k.wait, key: Math.abs(aim) < 0.11 ? 0 : Math.sign(aim), hard: Math.min(...[0, 0.5, 1].map((q) => numberAt(t.pace, r.s + r.v * q))) < r.v - 9 / k.brake, bend: Math.abs(n.bend) });
    }
    while (late.length && late[0].at <= race.time) { const q = late.shift(); key = q.key; key && k.slide && q.bend > 0.012 && r.v > 24 ? (slide = 0.45) : 0; person.hard = q.hard; }
    slide -= 1 / 60;
    const rate = key === 0 || key * steer < 0 ? 9 : 6; steer += Math.max(-rate / 60, Math.min(rate / 60, key - steer));
    return { steer, gas: person.hard ? 0 : 1, brake: person.hard ? 1 : 0, slide: slide > 0 };
  };
}
for (const [name, k] of Object.entries(KINDS)) for (const level of [0, 1, 2]) {
  const out = [];
  for (const id of process.argv[2] ? [process.argv[2]] : ORDER) {
    const race = new Race(track(id), ['swift', 'heron', 'boar', 'marten', 'heron', 'swift'], [0, 0, 0, 0, 0, 1]), rivals = [0, 1, 2, 3, 4].map((i) => new Rival(race, i, level, i * 7 + 1)), me = person(race, 5, k);
    race.people = [5]; let falls = 0, off = 0;
    while (!race.riders[5].time && race.time < 400) { for (const e of race.step([...rivals.map((r) => r.hands()), me()])) if (e.rider === 5) { if (e.what === 'crash') falls++; if (e.what === 'off') off++; } }
    out.push(`${id} ${race.order.indexOf(5) + 1}. ${race.riders[5].time.toFixed(0)}s/${Math.min(...race.riders.slice(0, 5).map((r) => r.time || race.time)).toFixed(0)} f${falls} o${off}`);
  }
  console.log(name.padEnd(6), 'against', level, out.join(' | '));
}
