// Checks the texts a game shows on the site: node tools/listing.mjs [ids]. The rules stand in docs/游戏介绍填写说明.md.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const table = readFileSync(join(root, 'docs/游戏介绍填写说明.md'), 'utf8').split('## 分工')[1];
const all = [...table.matchAll(/^\| \d\d \| (.+?) \|$/gm)].flatMap((m) => m[1].split(' '));
const home = (id) => join(root, id === 'meteor' ? 'games' : 'games/subgame', id);
const ids = process.argv.slice(2).length ? process.argv.slice(2) : all;
const LIMITS = { title: { en: 60, ja: 60, zh: 60 }, blurb: { en: 240, ja: 60, zh: 60 }, about: { en: 2000, ja: 2000, zh: 2000 } };
let bad = 0, missing = 0;
const fault = (id, text) => { bad++; console.log(`${id}: ${text}`); };

for (const id of ids) {
  if (!all.includes(id)) { fault(id, 'not a listed game'); continue; }
  const file = join(home(id), 'listing.json');
  if (!existsSync(file)) { missing++; console.log(`${id}: no listing.json yet`); continue; }
  let d; try { d = JSON.parse(readFileSync(file, 'utf8')); } catch (e) { fault(id, e.message); continue; }
  for (const [part, limits] of Object.entries(LIMITS)) for (const [lang, most] of Object.entries(limits)) {
    const t = d[part]?.[lang], at = `${part}.${lang}`;
    if (typeof t !== 'string' || !t.trim()) { fault(id, `${at} is empty`); continue; }
    if ([...t].length > most) fault(id, `${at} has ${[...t].length} characters, at most ${most}`);
    if (part !== 'about' && t.includes('\n')) fault(id, `${at} must be one line`);
    if (part === 'about' && ![2, 3, 4].includes(t.trim().split(/\n\s*\n/).length)) fault(id, `${at} wants 2 to 4 paragraphs`);
    if (/<\w+|\*\*|^#+ /m.test(t)) fault(id, `${at} has markup`);
    if (/\p{Extended_Pictographic}/u.test(t)) fault(id, `${at} has an emoji`);
    if (lang === 'ja' && part !== 'title' && !/[぀-ヿ]/.test(t)) fault(id, `${at} is not Japanese`);
    if (lang === 'zh' && (/[぀-ヿ]/.test(t) || (part !== 'title' && !/[一-鿿]/.test(t)))) fault(id, `${at} is not Chinese`);
    if (lang === 'en' && /[぀-鿿]/.test(t)) fault(id, `${at} is not English`);
  }
  const manual = join(home(id), 'manual.json');
  if (!existsSync(manual)) fault(id, 'no manual.json');
  else { const m = JSON.parse(readFileSync(manual, 'utf8')); for (const l of ['en', 'ja', 'zh']) if (!m[l]) fault(id, `manual.json has no ${l}`); }
}
console.log(`${ids.length - missing} of ${ids.length} written, ${bad} faults`);
process.exit(bad || missing ? 1 : 0);
