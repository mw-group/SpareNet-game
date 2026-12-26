// Checks content/people.ts: three languages, lines short enough for one breath, every mark, thing, foe and blow it names is really there, and nothing said aloud that must stay a trace.
//   node games/subgame/soulwork/check-people.mjs
import all from './content/people.ts';
import areas from './content/areas.ts';
import items from './content/items.ts';
import foes from './content/foes.ts';
import { Folk } from './talk.ts';

const MOST = [80, 38, 24], CRY = [20, 10, 7], PRESSES = 4;
const TOO_MUCH = [/legend|it is said|\btare\b|swaddl|orphan|foundling|\bchild|knows you|remember|protect|quest|you must|—|…/i, /伝説|言い伝え|孤児|赤子|子ども|子供|守って|—|…/, /传说|据说|相传|孤儿|婴儿|孩子|皮重|认识你|认得你|护着|任务|—|…/];
// Areas and foes still being made: what is missing there is told, not counted as a fault.
const LATER = /^(field|pillar|foundry|low|shop|up|high|chain|mud|beam)-/, made = new Set(areas.map((a) => a.id));
let faults = 0, count = 0;
const fault = (where, what) => { faults++; console.log(`${where}: ${what}`); };
const later = (excused, where, what) => (excused ? console.log(`(${where}: ${what}, yet)`) : fault(where, what));
const words = (where, w, most) => {
  count++;
  if (!Array.isArray(w) || w.length !== 3 || w.some((s) => typeof s !== 'string' || !s.trim())) return fault(where, 'needs three languages');
  w.forEach((s, i) => { if (s.length > most[i]) fault(where, `${s.length} letters, at most ${most[i]}: ${s}`); if (TOO_MUCH[i].test(s)) fault(where, `says too much: ${s}`); });
  if (/[\u3040-\u30ff\u4e00-\u9fff]/.test(w[0])) fault(where, 'English holds other letters');
  if (/[\u3040-\u30ff]/.test(w[2])) fault(where, 'Chinese holds kana');
};
const stand = areas.flatMap((a) => a.people), lie = new Set(areas.flatMap((a) => a.items.map((i) => i.item)));
const talks = Object.values(all.people).flatMap((p) => p.talks.map((t) => t.id));
const marks = new Set([...talks, ...areas.flatMap((a) => [...a.items, ...a.doors, ...a.links, ...a.foes.filter((f) => f.room || f.once)].map((q) => q.id))]);
if (new Set(talks).size !== talks.length) fault('talks', 'an id twice');
for (const p of stand) if (!all.people[p.who]) fault(p.id, 'stands there with nothing to say');
for (const [who, p] of Object.entries(all.people)) {
  if (!stand.some((q) => q.who === who)) later(/street|foundry|grinder|claimer|pair|beam/.test(who), who, 'stands nowhere');
  for (const m of [p.from ?? []].flat()) if (!marks.has(m)) later(LATER.test(m), who, `no such mark: ${m}`);
  for (const m of p.away ?? []) if (!marks.has(m)) later(LATER.test(m), who, `no such mark: ${m}`);
  if (p.stays && !p.talks.some((q) => q.id === p.stays)) fault(who, `waits for what is never said: ${p.stays}`);
  for (const m of [p.until ?? []].flat()) if (!marks.has(m)) later(LATER.test(m), who, `no such mark: ${m}`);
  for (const t of p.talks) {
    for (const m of [...t.unless ?? [], t.slept, t.cut?.[0]].filter(Boolean)) if (!marks.has(m)) later(LATER.test(m), t.id, `no such mark: ${m}`);
    if (t.cut && !(t.cut[1] > 0 && t.cut[1] < t.lines.length)) fault(t.id, 'cuts nothing');
    if (t.lines.length > PRESSES) fault(t.id, `${t.lines.length} lines, at most ${PRESSES}`);
    t.lines.forEach((w, i) => words(`${t.id} ${i + 1}`, w, MOST));
    if (Array.isArray(t.again)) t.again.forEach((w, i) => words(`${t.id} again ${i + 1}`, w, MOST));
    for (const m of t.after ?? []) if (!marks.has(m)) later(LATER.test(m), t.id, `no such mark: ${m}`);
    if (t.holds && !items[t.holds]) later(true, t.id, `no such thing: ${t.holds}`); else if (t.holds && !lie.has(t.holds)) console.log(`(${t.id}: ${t.holds} lies nowhere yet)`);
    if (t.takes && !t.holds) fault(t.id, 'takes nothing');
    for (const f of t.teaches ?? []) if (!all.cries[f]) fault(t.id, `teaches words that are not there: ${f}`);
  }
}
for (const [id, v] of Object.entries(all.voices)) v.forEach((w, i) => words(`voice ${id} ${i + 1}`, w, MOST));
for (const [id, w] of Object.entries(all.ends)) words(`end ${id}`, w, MOST);
for (const id of Object.keys(all.later)) if (!all.voices[id]) fault(id, 'dark until later, and nothing to say');
for (const w of areas.flatMap((a) => a.windows ?? [])) if (!all.voices[w.id]) fault(w.id, 'a window with nothing behind it');
for (const [f, c] of Object.entries(all.cries)) {
  words(`cry ${f}`, c.text, CRY);
  if (!foes[f] || !c.before) later(!c.before, f, foes[f] ? 'which blow?' : 'no such foe'); else for (const b of [c.before].flat()) if (!JSON.stringify(foes[f]).includes(`"${b}"`)) fault(f, `no such blow: ${b}`);
}

// ───── Walks through the areas in every order, by the rules of talk.ts: every line must be heard in some walk, and nobody may be in two areas one can walk between.
const WAYS = [['pillar', 'street', 'pillar-street'], ['street', 'foundry', 'way-foundry'], ['foundry', 'low', 'way-low'], ['gate', 'pillar', 'gate-swallower'], ['street', 'high', 'high-way'], ['low', 'chain', 'chain-way'], ['gate', 'mud', 'mud-way'], ['pillar', 'beam', 'beam-out'], ['pillar', 'field', 'pillar-westgate'], ['field', 'gate', 'gate-pitdoor']];
/** What must be had first. Everything else in an area can be done as soon as one is there. */
const FIRST = { 'pillar-plumb': 'pillar-straightener', 'high-way': 'low-bearer', 'chain-way': 'low-bearer', 'beam-out': 'high-gatherer' };
/** Only one of the two can be done. */
const EITHER = { 'chain-cut': 'chain-pulled', 'chain-pulled': 'chain-cut' };
const HOME = { grinder: 'street', 'measurer-street': 'street', 'ahead-foundry': 'foundry', claimer: 'low', pair: 'chain', 'pair-street': 'street', 'ahead-beam': 'beam' }, home = (who) => HOME[who] ?? stand.find((p) => p.who === who)?.id.split('-')[0] ?? (who.endsWith('-field') ? 'field' : 'pillar');
const DEEDS = { street: ['way-foundry', 'shop-a-3', 'shop-b-3', 'up-3', 'up-4', 'high-way'], foundry: ['way-low'], low: ['low-bearer', 'chain-way'], high: ['high-gatherer'], chain: ['chain-cut', 'chain-pulled'], mud: ['mud-spade'], beam: ['beam-shadow'], gate: ['gate-swallower', 'mud-way'], pillar: ['beam-out', 'pillar-street', 'pillar-westgate', 'pillar-straightener', 'pillar-plumb'], field: ['gate-pitdoor', 'field-gable', 'field-household'] };
const things = areas.flatMap((a) => a.items.map((i) => [a.id, i.id, i.item])), wanted = new Set(Object.values(all.people).flatMap((p) => p.talks.map((t) => t.holds)).filter(Boolean));
for (const w of wanted) if (!lie.has(w)) things.push([w === 'shoe-tag' ? 'low' : 'pillar', `later-${w}`, w]);
/** What must not be said once it is no longer so: the talk, which of its lines (all if left out), and when it would be wrong. `slept`: the marks there were at his last rest. */
const line = (id, ...n) => { const t = Object.values(all.people).flatMap((p) => p.talks).find((q) => q.id === id); return new Set(n.length ? n.map((i) => t.lines[i]) : [...t.lines, ...(Array.isArray(t.again) ? t.again : [])]); }, on = (m) => (d) => d.done.includes(m), dreamt = (m) => (d, s) => !s.has(m);
const LIES = [
  [line('scribe-first', 2, 3), on('gate-swallower'), 'the scribe hears the gate keeper roar who is dead'], [line('grinder-three'), on('up-4'), 'the grinder counts three after four'], [line('grinder-gift'), (d) => !d.done.includes('grinder-first'), 'the grinder gives before he greets'],
  [line('grinder-chain', 0, 1, 2, 3), (d) => d.done.includes('chain-cut') || d.done.includes('chain-pulled'), 'the grinder sharpens for a chain that is no more'], [line('grinder-shop', 0), dreamt('shop-b-3'), 'the shop is shut before it rose'],
  [line('measurer-street-tower'), on('low-bearer'), 'eleven steps when it is seven'], [line('measurer-street-shop'), on('low-bearer'), 'eleven steps when it is seven'], [line('measurer-street-shop', 0), dreamt('shop-a-3'), 'the window is higher before it rose'],
  [line('measurer-street-low', 0), on('high-gatherer'), 'seven steps when it is one'], [line('measurer-street-low', 0), dreamt('measurer-street-first'), 'he said eleven a moment ago'], [line('measurer-street-high', 0), dreamt('measurer-street-first'), 'he said eleven a moment ago'],
], wrong = new Set(); let lost = 0, slept = new Set(), was = 0;
const heard = new Set(), twice = new Set(); let seed = 1; const rnd = (n) => { seed = (seed * 48271) % 2147483647; return seed % n; };
for (let walk = 0; walk < 3000; walk++) {
  const folk = new Folk(all), d = { done: [], bag: {}, people: {} }, been = new Set(['gate']), told = new Map(), got = {}; let at = 'gate'; folk.rested(d); slept = new Set(); was = 0;
  // He listens to the end, or something breaks in at any line, the last one too: then the next time he hears that line again and all that follow.
  const hear = (who) => {
    const now = folk.speak(who, d), stop = rnd(4) ? now.length : rnd(now.length); if (!now.length) fault(who, 'was not silent and says nothing');
    now.slice(0, stop).forEach((l) => { heard.add(l); told.set(l, (told.get(l) ?? 0) + 1); }); for (const [lines, bad, why] of LIES) if (now.some((l) => lines.has(l)) && bad(d, slept)) wrong.add(why);
    if (stop < now.length) { const had = d.done.length; folk.broke(who, d, now.length - stop); const t = all.people[who].talks.find((q) => q.lines.includes(now[stop]) && q.again !== 'all'); if (t && !(Array.isArray(t.again) && t.again.includes(now[stop]))) { const on = folk.speak(who, d); if (on[0] !== now[stop] || on.length !== now.length - stop || d.done.length !== had) fault(t.id, 'what was left unsaid does not come back'); on.forEach((l) => { heard.add(l); told.set(l, (told.get(l) ?? 0) + 1); }); } }
  };
  for (let step = 0; step < 700; step++) {
    const open = WAYS.filter(([, , m]) => d.done.includes(m)), next = open.flatMap(([a, b]) => (a === at ? [b] : b === at ? [a] : []));
    const here = new Set([at]); for (let k = 0; k < 6; k++) for (const [a, b] of open) { if (here.has(a)) here.add(b); if (here.has(b)) here.add(a); }
    const seen = new Map(); for (const who of Object.keys(all.people)) if (here.has(home(who)) && !folk.gone(who, d)) { const one = who.replace(/-(field|street|foundry|beam)$/, ''); if (who === 'measurer-street' && !d.done.includes('measurer-street-first')) continue; if (seen.has(one)) twice.add(`${one}: ${seen.get(one)} and ${home(who)}, after ${d.done.filter((m) => !talks.includes(m)).join(' ')}`); seen.set(one, home(who)); }
    const acts = [
      ...next.map((a) => () => { at = a; been.add(a); }), ...Array(2).fill(() => { folk.rested(d); slept = new Set(d.done); }),
      ...DEEDS[at].filter((m) => !d.done.includes(m) && (!FIRST[m] || d.done.includes(FIRST[m])) && !d.done.includes(EITHER[m]) && (m !== 'up-4' || d.done.includes('up-3'))).map((m) => () => d.done.push(m)),
      ...things.filter(([a, id, item]) => a === at && wanted.has(item) && !d.done.includes(id)).map(([, id, item]) => () => { d.done.push(id); d.bag[item] = (d.bag[item] ?? 0) + 1; got[item] = (got[item] ?? 0) + 1; }),
      ...Object.keys(all.people).filter((who) => home(who) === at && !folk.gone(who, d) && !folk.silent(who, d)).flatMap((who) => Array(3).fill(() => hear(who))),
    ];
    acts[rnd(acts.length)](); if (d.done.length < was) fault('marks', 'lost'); was = d.done.length;
  }
  // However late it is, he who goes first is still at the foundry or already on the beam.
  if (folk.gone('ahead-beam', { ...d, done: [...d.done, 'beam-shadow'] }) && folk.gone('ahead-foundry', d) && (!d.done.includes('gate-swallower') || d.done.includes('field-household'))) lost++;
  // Every talk once at most, and what changes hands does so once: nothing is lost, nothing comes twice.
  if (new Set(d.done).size !== d.done.length) fault('marks', 'one is there twice');
  for (const p of Object.values(all.people)) for (const t of p.talks) { const had = d.done.includes(t.id); if (had && t.again !== 'all') t.lines.forEach((l) => { if ((told.get(l) ?? 0) > 1) fault(t.id, 'said twice'); }); if (had && t.takes) got[t.holds]--; if (had && t.gives) got[t.gives] = (got[t.gives] ?? 0) + (t.many ?? 1); }
  for (const item of new Set([...Object.keys(got), ...Object.keys(d.bag)])) if ((got[item] ?? 0) !== (d.bag[item] ?? 0) || d.bag[item] < 0) fault(item, `${d.bag[item] ?? 0} in the bag, should be ${got[item] ?? 0}`);
}
for (const p of Object.values(all.people)) for (const t of p.talks) { t.lines.forEach((w, i) => { if (!heard.has(w)) fault(t.id, `line ${i + 1} is never heard`); }); if (Array.isArray(t.again)) t.again.forEach((w, i) => { if (!heard.has(w)) fault(t.id, `again ${i + 1} is never heard`); }); }
if (lost) fault('ahead', `${lost} walks in which the one who goes first can no longer be met on the beam`);
for (const w of wrong) fault('not true any more', w);
for (const w of [...twice].slice(0, 5)) fault('in two places', w);
console.log(`${Object.keys(all.people).length} people, ${talks.length} talks, ${count} texts in three languages, ${faults} faults`);
process.exit(faults ? 1 : 0);
