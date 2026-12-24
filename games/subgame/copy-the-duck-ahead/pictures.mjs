// node pictures.mjs : lists the drawn pictures of assets/ in pictures.ts. A picture listed there replaces the painted one of the same name.
import { readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), names = readdirSync(join(here, 'assets')).filter((f) => f.endsWith('.png')).sort();
writeFileSync(join(here, 'pictures.ts'), `// Written by pictures.mjs: run it again after pictures have been added to assets/.\nexport const FILES: Record<string, string> = {${names.map((f) => `\n  '${f.slice(0, -4)}': '${f}',`).join('')}${names.length ? '\n' : ''}};\n`);
console.log(names.length + ' pictures');
