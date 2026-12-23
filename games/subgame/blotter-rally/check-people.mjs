// How hard is a race for a person? A stand-in with plain keys (left, nothing, right), slow eyes and shaky aim drives
// against the drivers of the computer, with the steering help. No picture:
//   node --experimental-strip-types check-people.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { Race } = await import('./rules.ts');
const { Rival } = await import('./rival.ts');
const { markAt, numberAt } = await import('./track.ts');
const { ORDER, track } = await import('./tracks.ts');

const KINDS = { idle: { wait: 9 }, new: { wait: 0.32, miss: 2.2, slide: 0, think: 4 }, usual: { wait: 0.24, miss: 1.2, slide: 0.3, think: 2 }, good: { wait: 0.18, miss: 0.5, slide: 0.9, think: 1 } };
const NONE = { steer: 0, gas: 1, brake: 0, slide: false, use: false, back: false };
function person(race, me, k) {
  if (k.wait > 5) return () => NONE; // hands off
  let steer = 0, key = 0, goal = 0, sum = 0, due = 0, slide = false, held = 0, luck = 1; const late = [], dice = () => { luck = (Math.imul(luck, 1103515245) + 12345) >>> 0; return (luck >>> 8) / 16777216; };
  return () => {
    const r = race.riders[me], t = race.track; due -= 1 / 60;
    if (due <= 0) {
      due = k.wait * 0.6;
      const look = 6 + r.v * 0.5, m = markAt(t, r.s + look), want = numberAt(t.line, r.s + look) + Math.sin(r.s * 0.021 + me) * k.miss, aim = Math.atan2(want - r.d, look) - r.yaw + m.bend * look * 0.25;
      // In a slide the kart turns by itself; the wheel opens or closes it.
      const wheel = r.slide ? r.slide * Math.max(-1, Math.min(1, aim * r.slide * 3 + (r.help ? 0 : (m.bend * r.v * r.slide - 1.28) / 0.72))) : aim * 3;
      const long = [2, 10, 18].every((q) => Math.abs(markAt(t, r.s + r.v * k.wait + q).bend) > 0.024);
      late.push({ at: race.time + k.wait, want: Math.max(-1, Math.min(1, wheel)), long });
    }
    while (late.length && late[0].at <= race.time) { const q = late.shift(); goal = q.want; if (!slide && q.long && Math.abs(goal) > 0.2 && dice() < k.slide * 0.5) slide = true; else if (slide && !q.long && r.charge > 0.3) slide = false; }
    if (slide && r.slide && r.charge > 2.8) slide = false;
    // They tap: a key is down as long as it takes to turn as much as they want.
    sum += (goal - key) / 60; key = sum > 0.05 ? 1 : sum < -0.05 ? -1 : Math.abs(goal) < 0.08 ? 0 : key; sum = Math.max(-0.15, Math.min(0.15, sum));
    held = r.thing && !r.roll ? held + 1 / 60 : 0;
    steer += Math.max(-(key ? 6 : 10) / 60, Math.min((key ? 6 : 10) / 60, key - steer));
    return { ...NONE, steer, slide, use: held > k.think };
  };
}
const KARTS = ['light', 'even', 'heavy', 'nimble', 'light', 'even', 'heavy', 'even'];
for (const [name, k] of Object.entries(KINDS)) for (const level of [0, 1, 2]) {
  const out = []; let sum = 0;
  for (const id of process.argv[2] ? [process.argv[2]] : ORDER) {
    let place = 0, time = 0, first = 0; const c = {}, n = 6;
    for (let g = 0; g < n; g++) {
      const race = new Race(track(id), KARTS, [0, 0, 0, 0, 0, 0, 0, 1], g * 13 + 5), rivals = [0, 1, 2, 3, 4, 5, 6].map((i) => new Rival(race, i, level, i * 7 + 1 + g)), me = person(race, 7, k);
      race.people = [7];
      while (!race.riders[7].time && race.time < 300) for (const e of race.step([...rivals.map((r) => r.hands()), me()])) if (e.rider === 7) c[e.what] = (c[e.what] ?? 0) + 1;
      place += race.order.indexOf(7) + 1; time += race.riders[7].time || 300; first += Math.min(...race.riders.slice(0, 7).map((r) => r.time || race.time));
    }
    sum += place / n; out.push(`${id} ${(place / n).toFixed(1)}. ${(time / n).toFixed(0)}/${(first / n).toFixed(0)} wall ${((c.wall ?? 0) / n).toFixed(0)} off ${((c.off ?? 0) / n).toFixed(0)} hit ${((c.hit ?? 0) / n).toFixed(0)}`);
  }
  console.log(name.padEnd(6), 'against', level, `mean ${(sum / out.length).toFixed(1)}`, out.join(' | '));
}
