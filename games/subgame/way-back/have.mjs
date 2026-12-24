// Run after putting pictures into assets/: `node have.mjs`. A picture named like one in art.ts replaces the painted one.
import { readdirSync, writeFileSync } from 'node:fs';
const here = new URL('.', import.meta.url), found = readdirSync(new URL('assets', here)).filter((f) => /\.(png|webp|jpg)$/.test(f)).sort();
writeFileSync(new URL('have.ts', here), `// Pictures that exist as files in assets/, written by \`node have.mjs\`. A name found here is used instead of the painting in art.ts.
export const HAVE: Record<string, string> = {${found.map((f) => ` '${f.replace(/\.\w+$/, '')}': '${f}'`).join(',')} };
`);
console.log(found.length + ' pictures');
