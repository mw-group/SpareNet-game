#!/usr/bin/env node
// Lets the rule pilot fly every mission without pictures, and says whether each can be done and how fast.
//
//   node games/subgame/saltwind/check-missions.mjs [mission id] [--log]

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { Trip } = await import('./missions.ts');
const { default: MISSIONS, limits } = await import('./content/jobs.ts');
const { Pilot } = await import('./pilot.ts');

const only = process.argv.slice(2).find((a) => !a.startsWith('-')), log = process.argv.includes('--log');
let bad = 0;
for (const m of MISSIONS) {
  if (only && m.id !== only) continue;
  const t = new Trip(m, m.plane, m.weather), pilot = new Pilot(), p = t.plane;
  let slow = 0;
  for (let i = 0; i < 60 * 600 && !t.result && !p.end; i++) {
    const h = pilot.hands(t);
    if (pilot.drop) t.drop();
    t.tick(h);
    if (p.stalled) slow++;
    if (log && i % 180 === 0) console.log(String(i / 60).padStart(4), `step ${t.at}.${t.ring}`, 'at', p.p.map((v) => v.toFixed(0)).join(' '), 'V', p.air.toFixed(0), 'climb', p.climb.toFixed(1), 'bank', p.bank.toFixed(0), 'head', p.heading.toFixed(0), 'above', p.above.toFixed(0), 'gas', h.throttle.toFixed(2), p.onGround ? 'ground' : '');
    for (const n of t.news.splice(0)) if (log) console.log('     ', JSON.stringify(n));
  }
  const r = t.result;
  if (!r) bad++;
  // What the platform believes at most must leave room for a very good flight.
  const most = limits[MISSIONS.indexOf(m)];
  if (r && (r.score > most.score || r.seconds < most.seconds * 1.8)) { bad++; console.log('the limits are too tight', m.id); }
  console.log(m.id.padEnd(8), r ? `done in ${r.seconds.toFixed(0)} s of ${m.par}, ${r.stars} stars, sink ${r.sink?.toFixed(2) ?? '-'}, miss ${r.miss?.toFixed(0) ?? '-'}, score ${r.score}` : `NOT DONE: ${p.end ?? 'too long'} at ${p.p.map((v) => v.toFixed(0))} step ${t.at}.${t.ring}`, slow ? `stalled ${slow} steps` : '');
}
process.exit(bad ? 1 : 0);
