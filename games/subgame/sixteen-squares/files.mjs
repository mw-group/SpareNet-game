// Lists the pictures in assets/ in files.ts. Run it after pictures were drawn: node files.mjs
import { readdirSync, writeFileSync } from 'node:fs';
const names = readdirSync(new URL('assets/', import.meta.url)).filter((f) => f.endsWith('.png')).map((f) => f.slice(0, -4)).sort();
writeFileSync(new URL('files.ts', import.meta.url), '// Written by files.mjs: the pictures in assets/ that take the place of the painted ones.\nexport const FILES: string[] = ' + JSON.stringify(names) + ';\n');
console.log(names.length, 'pictures');
