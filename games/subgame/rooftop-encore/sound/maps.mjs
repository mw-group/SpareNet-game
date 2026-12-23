// Takes over what the composer delivered beside the sounds: the map of every song (sections and what a dancer should
// feel there) as maps.ts. Run it after art-tool/sound/install.mjs.
//   node games/subgame/rooftop-encore/sound/maps.mjs
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const home = join(dirname(fileURLToPath(import.meta.url)), '..'), work = join(home, '../art-tool/build/codex-sound');
/** Which kind of moves fits a section, judged by hand from the composer's own words. */
const FEEL = JSON.parse(readFileSync(join(home, 'sound/feel.json'), 'utf8')), maps = {};
for (const d of readdirSync(work).filter((d) => /^rooftop-encore/.test(d) && existsSync(join(work, d, 'out')))) for (const f of readdirSync(join(work, d, 'out')).filter((n) => n.endsWith('.map.json'))) {
  const id = f.slice(0, -9), m = JSON.parse(readFileSync(join(work, d, 'out', f), 'utf8')), wav = readFileSync(join(work, d, 'out', id + '.wav')), data = wav.indexOf('data');
  maps[id] = { bpm: m.bpm, bars: m.bars, seconds: Math.round((wav.readUInt32LE(data + 4) / wav.readUInt32LE(28)) * 1000) / 1000, last: m.bars - 1,
    sections: m.sections.map((s, i) => ({ bar: s.bar, bars: s.bars, name: s.name, energy: s.energy, feel: FEEL[id]?.[i] ?? 'cool' })) };
}
const rows = Object.entries(maps).map(([id, m]) => `  ${id}: {\n    bpm: ${m.bpm}, bars: ${m.bars}, seconds: ${m.seconds}, last: ${m.last},\n    sections: [\n${m.sections.map((s) => `      { bar: ${s.bar}, bars: ${s.bars}, name: ${JSON.stringify(s.name).replace(/"/g, "'")}, energy: ${s.energy}, feel: '${s.feel}' },`).join('\n')}\n    ],\n  },`);
writeFileSync(join(home, 'maps.ts'), `// Written by sound/maps.mjs from the composer's own maps: run it again instead of changing this file.\nimport type { SongMap } from './songs';\n\nexport const MAPS: Record<string, SongMap> = {\n${rows.join('\n')}\n};\n`);
