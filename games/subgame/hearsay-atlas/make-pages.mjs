// `node make-pages.mjs`: looks for the twenty nameless pages and the isle in the middle, and writes pages.ts.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const R = await import('./rules.ts'), out = [];
const find = (kind, n, off, from, least) => { for (let i = 0; ; i++) { const o = R.draw(kind, n, off, from + i); if (o && o.days - 1 >= least) { console.log(kind, n, off, 'after', i, 'tries,', o.days, 'days'); return o; } } };
for (let page = 0; page < 4; page++) for (let kind = 0; kind < 5; kind++) out.push(find(kind, R.PAGES[page].n, R.offOf(kind, page), 1e6 * (kind + 1) + 2e5 * page, page ? 2 : 1));
out.push(find(5, 8, 3, 9e6, 3));
const text = (o) => `  { land: ${JSON.stringify(o.land)}, spots: ${JSON.stringify(o.spots)}, days: ${o.days}, folk: [\n${o.folk.map((f) => `    { who: '${f.who}', ${f.off ? 'off: true, ' : ''}says: ${JSON.stringify(f.says)} },`).join('\n')}\n  ] },`;
writeFileSync(new URL('pages.ts', import.meta.url), `// The second book: twenty nameless pages (four rounds of the five ways of talking) and the isle in the middle. Written by make-pages.mjs.\n\nimport type { Isle } from './rules';\n\nexport const PAGES2: Isle[] = [\n${out.map(text).join('\n')}\n];\n`);
