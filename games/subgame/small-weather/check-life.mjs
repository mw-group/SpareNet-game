// Plays many lives without any drawing:  node check-life.mjs
// Proves that every weather can be reached by a player who aims for it, that none takes more than a quarter of the
// players who choose at random, that every morning scene can come up, and that every text exists in three languages.
import { registerHooks } from 'node:module';
// The game leaves out ".ts" in its imports; Node wants it.
registerHooks({ resolve: (name, context, next) => next(/^\.\/\w+$/.test(name) ? name + '.ts' : name, context) });
const { DAYS, CARES, FOOD_IDS, FORM_IDS, PLACE_IDS, STORY_IDS, TUNE_IDS, feed, formOf, give, kidOf, leave, newLife, play, sleep, stroke, walk } = await import('./rules.ts');
const { default: events } = await import('./content/events.ts'), { default: FORMS } = await import('./content/forms.ts'), { default: tables } = await import('./content/tables.ts');
const { drift: DRIFT, storyDays: STORY_DAYS } = tables, { days: DAYS_ALL, first: FIRST, growBig: GROW_BIG, growChild: GROW_CHILD, last: LAST, stories: STORIES } = events;
const { morning } = await import('./events.ts');
(await import('./store.ts')).fill(events, FORMS, tables);
const words = await import('./words.ts');

let seed = 1;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
const any = (a) => a[Math.floor(rnd() * a.length)];
/** One life. `pick` may name the care, the scene choice and what to catch; whatever it leaves open is chance. */
function life(aim, seen) {
  const l = newLife(rnd);
  for (let d = 1; d <= DAYS; d++) {
    const s = morning(l, [], STORY_DAYS, rnd);
    if (s) {
      seen?.add(s.id); l.seen.push(s.id);
      if (s.choices.length) give(l, (aim?.choose ? [...s.choices].sort((a, b) => aim.choose(b.gives, l) - aim.choose(a.gives, l))[0] : any(s.choices)).gives);
    }
    for (let k = 0; k < 2; k++) {
      const [c, what] = aim?.care ? aim.care(l, k) : [any(CARES)];
      if (c === 'food') feed(l, what ?? any(FOOD_IDS));
      else if (c === 'music') play(l, what ?? any(TUNE_IDS), 0.4 + rnd() * 0.6);
      else if (c === 'stroke') stroke(l);
      else if (c === 'alone') leave(l);
      else {
        const [place, want] = what ?? [any(PLACE_IDS), null], share = DRIFT[place], all = Object.keys(share), sum = all.reduce((n, m) => n + share[m], 0), got = {};
        // About twenty things drift by; somebody who wants a kind gets most of it and little else.
        for (const m of all) got[m] = Math.round((20 * share[m]) / sum * (want ? (want.includes(m) ? 0.8 : 0.15) : 0.45));
        walk(l, got);
      }
    }
    if (d < DAYS) sleep(l, rnd);
  }
  return l;
}
/** A player with a goal: gives what brings the scales nearest to it. */
const toward = (goal) => {
  const worth = (g, l) => (g.warm ?? 0) * (goal.warm ?? -Math.sign(l.warm) * 0.3) + (g.wet ?? 0) * (goal.wet ?? -Math.sign(l.wet) * 0.3) + (g.wild ?? 0) * (goal.wild ?? -Math.sign(l.wild) * 0.3)
    + (g.bond ?? 0) * (goal.bond ?? 0) + (g.own ?? 0) * (goal.own ?? 0) + (g.joy ?? 0) * (goal.joy ?? 0);
  return { choose: worth, care: goal.care };
};
let n = 0;
const cycle = (...list) => { let i = 0; return () => list[i++ % list.length]; };
const AIMS = {
  fair: () => toward({ care: cycle(['food', 'tea'], ['stroke'], ['food', 'ice'], ['music', 'waltz'], ['food', 'candle'], ['stroke']) }),
  rain: () => toward({ wet: 1, wild: -0.5, care: cycle(['food', 'dew'], ['music', 'lull'], ['walk', ['meadow', ['dew', 'feather']]]) }),
  thunder: () => toward({ warm: 1, wet: 0.6, wild: 1, care: cycle(['food', 'tea'], ['music', 'march'], ['food', 'fizz'], ['food', 'tea']) }),
  snow: () => toward({ warm: -1, wet: 1, wild: -0.4, care: cycle(['food', 'ice'], ['food', 'dew'], ['music', 'lull']) }),
  fog: () => toward({ wild: -1, own: 1, bond: -0.3, care: cycle(['alone'], ['music', 'lull'], ['alone']) }),
  wind: () => toward({ wild: 1, wet: -0.4, care: cycle(['food', 'fizz'], ['walk', ['harbour', ['gust', 'ember']]]) }),
  glow: () => toward({ warm: 1, wet: -0.5, wild: -0.3, care: cycle(['food', 'candle'], ['walk', ['town', ['sun', 'ember']]], ['stroke']) }),
  hail: () => toward({ warm: -1, wild: 1, wet: 0.3, care: cycle(['food', 'ice'], ['food', 'fizz'], ['food', 'ice'], ['music', 'march'], ['food', 'dew']) }),
  frost: () => toward({ warm: -1, wet: -1, wild: -0.3, care: cycle(['walk', ['hill', ['frost', 'ember']]], ['food', 'ice'], ['food', 'camomile']) }),
  storm: () => toward({ wet: 1, wild: 1, own: 1, care: cycle(['alone'], ['walk', ['harbour', ['gust', 'dew']]], ['food', 'dew'], ['music', 'march']) }),
  rainbow: () => toward({ warm: 0.6, wet: 0.6, bond: 0.8, joy: 0.8, care: cycle(['food', 'tea'], ['stroke'], ['music', 'waltz'], ['walk', ['meadow', ['sun', 'dew', 'note']]], ['music', 'waltz'], ['stroke']) }),
  stars: () => toward({ wet: -0.7, wild: -0.7, own: 0.6, bond: 0.8, care: cycle(['food', 'camomile'], ['stroke'], ['alone'], ['walk', ['hill', ['feather', 'ember']]], ['stroke'], ['alone']) }),
};
let bad = 0;
const fault = (t) => { bad++; console.log('FAULT ' + t); };

for (const [id, make] of Object.entries(AIMS)) {
  let hit = 0; const other = {};
  for (let i = 0; i < 200; i++) { const f = formOf(life(make())); if (f === id) hit++; else other[f] = (other[f] ?? 0) + 1; }
  console.log(id.padEnd(8), `${Math.round(hit / 2)} %`, JSON.stringify(other));
  if (hit < 120) fault(`${id} is reached by only ${hit / 2} % of those who aim for it`);
}
const count = {}, kids = {}, seen = new Set(), N = 6000;
for (let i = 0; i < N; i++) { const l = life(null, seen), f = formOf(l); count[f] = (count[f] ?? 0) + 1; }
for (let i = 0; i < 3000; i++) { const l = newLife(rnd); for (let d = 1; d < 9; d++) { for (let k = 0; k < 2; k++) { const c = any(CARES); if (c === 'food') feed(l, any(FOOD_IDS)); else if (c === 'music') play(l, any(TUNE_IDS), 0.7); else if (c === 'stroke') stroke(l); else if (c === 'alone') leave(l); else { const p = any(PLACE_IDS), g = {}; for (const m in DRIFT[p]) g[m] = DRIFT[p][m]; walk(l, g); } } sleep(l, rnd); } kids[kidOf(l)] = (kids[kidOf(l)] ?? 0) + 1; }
console.log('at random', Object.entries(count).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${(100 * v / N).toFixed(1)}`).join('  '));
console.log('children ', Object.entries(kids).map(([k, v]) => `${k} ${Math.round(v / 30)}`).join('  '));
for (const f of FORM_IDS) { const p = (count[f] ?? 0) / N; if (p > 0.25) fault(`${f} takes ${Math.round(p * 100)} % at random`); if (!p) console.log('note: never at random: ' + f); }
const scenes = [FIRST, GROW_CHILD, GROW_BIG, LAST, ...DAYS_ALL, ...Object.values(STORIES).flat()];
for (const s of scenes) if (!seen.has(s.id)) fault('never happens: ' + s.id);
for (const s of STORY_IDS) if (STORIES[s]?.length !== 3 || !STORIES[s][2].choices[0].keep) fault('story ' + s);

let texts = 0;
const look = (v, where) => {
  if (Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === 'string')) {
    texts++;
    if (v.some((x) => !x.trim())) fault('empty text in ' + where);
    if (/[\u3040-\u30ff\u4e00-\u9fff]/.test(v[0]) || /[\u3040-\u30ff]/.test(v[2])) fault('mixed languages in ' + where);
    if (v.some((x) => /[\u2013\u2014]/.test(x))) fault('dash in ' + where);
    const star = v.map((x) => (x.includes('*') ? 1 : 0));
    if (star[0] && !star[1] && !star[2]) fault('the name is missing in ' + where);
  } else if (v && typeof v === 'object') for (const k in v) look(v[k], `${where}.${k}`);
};
look(scenes, 'events'); look(FORMS, 'forms'); look({ ...words }, 'words');
console.log(`${texts} texts, ${scenes.length} scenes`);
console.log(bad ? `${bad} faults` : 'ok');
process.exit(bad ? 1 : 0);
