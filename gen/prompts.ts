// The system prompts of the pipeline: prompts/<step>.md with its {{SLOTS}} filled in.

import { CATEGORIES as TAXONOMY } from '../server/taxonomy.ts';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

export const CATEGORIES: readonly string[] = TAXONOMY;
/** The longest program the planner should aim for, in lines. */
export const MAX_LINES = 500;
/** API files every game may use, whatever its kind. */
const ALWAYS = ['core', 'fx', 'skin'];
/** Modules the pipeline does not offer yet: playing over the network needs rooms and tests of its own. */
const NOT_OFFERED = new Set(['net']);

const FENCE = '`'.repeat(3);

export function prompts(root: string) {
  const read = (path: string) => readFileSync(join(root, path), 'utf8');
  const common = read('prompts/common.md').replace(/^# .*\n+(?:These rules.*\n+)?/, '');
  const modules = readdirSync(join(root, 'engine', 'api')).filter((f) => f.endsWith('.ts')).map((f) => f.slice(0, -3))
    .filter((m) => !ALWAYS.includes(m) && !NOT_OFFERED.has(m)).sort();
  // What a module is for: the first lines of its file after the title line.
  const about = (m: string) => {
    const lines = read(`engine/api/${m}.ts`).split('\n').slice(2);
    const end = lines.findIndex((l) => !/^\/\/ ?\S/.test(l));
    return lines.slice(0, end < 0 ? 4 : end).map((l) => l.replace(/^\/\/ ?/, '')).join(' ').trim();
  };
  const fenced = (title: string, body: string) => `### ${title}\n\n${FENCE}ts\n${body.trimEnd()}\n${FENCE}\n`;
  const programmer = read('prompts/programmer.md');
  const rules = programmer.slice(programmer.indexOf('## Rules of the code'), programmer.indexOf('## Comments')).trim();

  /** The API files a game with these modules may import, as one piece of text. */
  const api = (used: string[]) => ['## Middle engine API', '', ...[...ALWAYS, ...modules.filter((m) => used.includes(m))].map((m) => fenced(`engine/api/${m}.ts`, read(`engine/api/${m}.ts`)))].join('\n');
  const examples = () => ['## Examples (for the shape of the code only; do not copy their gameplay, and mind that their import paths differ)', '',
    fenced('examples/jump.ts', read('examples/jump.ts')), fenced('examples/slide.ts', read('examples/slide.ts'))].join('\n');

  const fill = (name: string, slots: Record<string, string>): string => {
    const text = read(`prompts/${name}.md`).replace(/\{\{([A-Z_]+)\}\}/g, (whole, key: string) => (key in slots ? slots[key] : whole));
    const open = text.match(/\{\{[A-Z_]+\}\}/);
    if (open) throw new Error(`prompts/${name}.md: nothing was given for ${open[0]}`);
    return text;
  };

  return {
    modules,
    planner: () => fill('planner', {
      COMMON: common, MAX_LINES: String(MAX_LINES), CATEGORY_LIST: CATEGORIES.join(', '),
      MODULE_LIST: '\n' + modules.map((m) => `  - \`${m}\`: ${about(m)}`).join('\n') + '\n ',
    }),
    art: () => fill('art-director', { COMMON: common }),
    sound: () => fill('sound-designer', { COMMON: common }),
    programmer: (used: string[]) => fill('programmer', { COMMON: common, ENGINE_API: api(used), EXAMPLES: examples() }),
    editor: (used: string[]) => fill('editor', { COMMON: common, ENGINE_API: api(used), PROGRAMMER_RULES: '\n\n' + rules + '\n' }),
    selfCheck: (used: string[]) => fill('self-check', { COMMON: common, ENGINE_API: api(used) }),
    reviewer: () => fill('reviewer', { COMMON: common }),
    pictureCheck: () => fill('picture-check', {}),
    writer: () => fill('writer', { COMMON: common }),
  };
}
