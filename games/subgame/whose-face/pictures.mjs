// Run after pictures were put into assets/img: node pictures.mjs. It lists them in files.ts, and art.ts then shows them instead of drawing.
import { existsSync, readdirSync, writeFileSync } from 'node:fs';
const dir = new URL('./assets/img/', import.meta.url), names = existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith('.png')).map((f) => f.slice(0, -4)).sort() : [];
writeFileSync(new URL('./files.ts', import.meta.url), `// Written by pictures.mjs: the pictures that exist as files in assets/img. All others are drawn by art.ts.\nexport const FILES: string[] = ${JSON.stringify(names)};\n`);
console.log(names.length, 'pictures');
