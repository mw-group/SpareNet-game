// Is a built game free of the panel for trying things out? node check-probe.mjs [folder of the built game]
// Without a folder only the sources are looked at.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
const here = new URL('.', import.meta.url).pathname, bad = [], read = (f) => readFileSync(join(here, f), 'utf8');
if (!/^export const probe: Probing \| null = null as Probing \| null;$/m.test(read('probe.ts')) || /^import \{/m.test(read('probe.ts'))) bad.push('probe.ts is not empty');
for (const f of readdirSync(here).filter((f) => f.endsWith('.ts') && f !== 'debug.test.ts')) if (/^(import|export).*from '\.\/debug'/m.test(read(f)) || /import\('\.\/debug'\)/.test(read(f))) bad.push(f + ' takes debug.ts in');
if (!/^export const LANGS: readonly Lang\[\] = \['en', 'ja'\];$/m.test(read('langs.ts'))) bad.push('langs.ts is not English and Japanese');
const all = (d) => readdirSync(d).flatMap((n) => { const p = join(d, n); return statSync(p).isDirectory() ? all(p) : [p]; });
// A build takes every .ts of the folder in, imported or not, except *.test.ts: so the panel bears that name here.
if (readdirSync(here).includes('debug.ts')) bad.push('debug.ts would go into the game; it is called debug.test.ts');
// Names that stand in debug.test.ts and nowhere else.
const MARKS = ['debug-deeds', '调试中', '一击必杀', '画面数字'];
if (process.argv[2]) for (const f of all(process.argv[2]).filter((f) => f.endsWith('.js') && !/cocos-js/.test(f))) { const t = readFileSync(f, 'utf8'); for (const m of MARKS) if (t.includes(m) || t.includes(JSON.stringify(m).slice(1, -1).replace(/[^\x20-\x7e]/g, (c) => '\\u' + c.charCodeAt(0).toString(16)))) bad.push(`${f} holds ${m}`); }
console.log(bad.length ? bad.join('\n') : 'nothing of the panel'); process.exit(bad.length ? 1 : 0);
