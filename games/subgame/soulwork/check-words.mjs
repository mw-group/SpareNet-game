// Checks content/items.ts and content/places.ts: three languages everywhere, lengths that fit a small box, a text for every thing in gear.ts,
// and nothing said aloud that must stay a trace (docs/TRACES.md).   node games/subgame/soulwork/check-words.mjs [draft]
// With `draft` it reads the words of the second area, which the game does not know yet.
import gateItems from './content/items.ts';
import gatePlaces from './content/places.ts';
import * as field from './draft/field.ts';
import gear from './content/gear.ts';

const draft = process.argv[2] === 'draft';
const items = draft ? field.items : gateItems, places = draft ? field.places : gatePlaces;
if (draft) for (const id of [...Object.keys(items), ...Object.keys(places)]) if (gateItems[id] || gatePlaces[id]) throw new Error(`${id} is already taken`);
const MOST = { name: [28, 12, 9], use: [125, 58, 48], line: [150, 60, 46] };
const TOO_MUCH = [/legend|it is said|\btare\b|swaddl|orphan|foundling|\bchild|knows you|remember/i, /伝説|言い伝え|孤児|赤子|子ども|子供|おまえを/, /传说|据说|相传|孤儿|婴儿|孩子|皮重|认识你|认得你/];
let faults = 0, count = 0;
const fault = (where, what) => { faults++; console.log(`${where}: ${what}`); };
const words = (where, w, most) => {
  count++;
  if (!Array.isArray(w) || w.length !== 3 || w.some((s) => typeof s !== 'string' || !s.trim())) return fault(where, 'needs three languages');
  if (new Set(w.map((s) => s.split('\n').length)).size > 1) fault(where, 'not the same number of lines in all languages');
  w.forEach((s, i) => {
    if (s.split('\n').length > 2) fault(where, 'more than two lines');
    for (const line of s.split('\n')) if (line.length > most[i]) fault(where, `${line.length} letters, at most ${most[i]}: ${line}`);
    if (TOO_MUCH[i].test(s)) fault(where, `says too much: ${s}`);
    if (/—|…/.test(s)) fault(where, `dash or dots: ${s}`);
  });
  if (/[\u3040-\u30ff\u4e00-\u9fff]/.test(w[0])) fault(where, 'English holds other letters');
  if (/[\u3040-\u30ff]/.test(w[2])) fault(where, 'Chinese holds kana');
};
for (const [id, it] of Object.entries(items)) {
  words(`${id}.name`, it.name, MOST.name);
  if (it.use) words(`${id}.use`, it.use, MOST.use);
  words(`${id}.text`, it.text, MOST.line);
}
for (const [id, it] of Object.entries(places)) {
  const named = /^(title|city|lamp|area-|rest-|foe-)/.test(id);
  if (named !== !!it.name || named === !!it.text) fault(id, 'a name or a text, by its first word');
  if (it.name) words(`${id}.name`, it.name, MOST.name);
  if (it.text) words(`${id}.text`, it.text, MOST.line);
}
// Later areas have their own things; these are named in gear.ts but do not lie in the first one.
const LATER = ['beam-star'];
if (!draft) for (const part of ['weapons', 'shields', 'clothes', 'charms']) for (const id of Object.keys(gear[part])) if (!LATER.includes(id) && !items[id]?.use) fault(id, `stands in gear.ts (${part}) without words or without saying what it does`);
if (!draft) for (const id of Object.keys(gear.shop)) if (!items[id]) fault(id, 'is sold without a name');
console.log(`${Object.keys(items).length} things, ${Object.keys(places).length} places, ${count} texts in three languages, ${faults} faults`);
process.exit(faults ? 1 : 0);
