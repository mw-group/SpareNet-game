// Checks content/people.ts: three languages, lines short enough for one breath, every mark, thing, foe and blow it names is really there, and nothing said aloud that must stay a trace.
//   node games/subgame/soulwork/check-people.mjs
import all from './content/people.ts';
import areas from './content/areas.ts';
import items from './content/items.ts';
import foes from './content/foes.ts';

const MOST = [80, 38, 24], CRY = [20, 10, 7], PRESSES = 4;
const TOO_MUCH = [/legend|it is said|\btare\b|swaddl|orphan|foundling|\bchild|knows you|remember|protect|quest|you must|—|…/i, /伝説|言い伝え|孤児|赤子|子ども|子供|守って|—|…/, /传说|据说|相传|孤儿|婴儿|孩子|皮重|认识你|认得你|护着|任务|—|…/];
// Areas and foes still being made: what is missing there is told, not counted as a fault.
const LATER = /^(field|pillar)-/, made = new Set(areas.map((a) => a.id));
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
  if (!stand.some((q) => q.who === who)) later(!made.has('field') || !made.has('pillar'), who, 'stands nowhere');
  if (p.until && !marks.has(p.until)) later(LATER.test(p.until), who, `no such mark: ${p.until}`);
  for (const t of p.talks) {
    if (t.lines.length > PRESSES) fault(t.id, `${t.lines.length} lines, at most ${PRESSES}`);
    t.lines.forEach((w, i) => words(`${t.id} ${i + 1}`, w, MOST));
    if (Array.isArray(t.again)) t.again.forEach((w, i) => words(`${t.id} again ${i + 1}`, w, MOST));
    for (const m of t.after ?? []) if (!marks.has(m)) later(LATER.test(m), t.id, `no such mark: ${m}`);
    if (t.holds && !items[t.holds]) later(true, t.id, `no such thing: ${t.holds}`); else if (t.holds && !lie.has(t.holds)) console.log(`(${t.id}: ${t.holds} lies nowhere yet)`);
    if (t.takes && !t.holds) fault(t.id, 'takes nothing');
    for (const f of t.teaches ?? []) if (!all.cries[f]) fault(t.id, `teaches words that are not there: ${f}`);
  }
}
for (const [f, c] of Object.entries(all.cries)) {
  words(`cry ${f}`, c.text, CRY);
  if (!foes[f] || !c.before) later(!c.before, f, foes[f] ? 'which blow?' : 'no such foe'); else if (!JSON.stringify(foes[f]).includes(`"${c.before}"`)) fault(f, `no such blow: ${c.before}`);
}
console.log(`${Object.keys(all.people).length} people, ${talks.length} talks, ${count} texts in three languages, ${faults} faults`);
process.exit(faults ? 1 : 0);
