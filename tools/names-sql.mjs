// Writes, as SQL for the table game_engine_names, the short names of the mixed engine files of one engine
// (docs/引擎保护方案.md, step 7): with them the platform reads the errors that games report back into words.
// The tables themselves (<hash>.m<n>.json) are never handed out; this goes into the platform's own database only.
//
//   node tools/names-sql.mjs <folder of engine files> [engine hash ...]  > names.sql     (no hash: every engine there)

import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const dir = process.argv[2], only = process.argv.slice(3);
if (!dir) { console.error('usage: node tools/names-sql.mjs <folder of engine files> [engine hash ...]'); process.exit(2); }
const quote = (text) => "'" + text.replace(/'/g, "''") + "'";
for (const file of readdirSync(dir).sort()) {
  const m = /^([a-f0-9]+)\.m(\d+)\.json$/.exec(file);
  if (!m || (only.length && !only.includes(m[1]))) continue;
  const names = JSON.parse(readFileSync(join(dir, file), 'utf8')).names;
  // Stored the way it is asked for: from short name to real name.
  const back = Object.fromEntries(Object.entries(names).map(([real, short]) => [short, real]));
  console.log(`insert or replace into game_engine_names(engine, names, made_at) values (${quote(m[1] + '.' + m[2])}, ${quote(JSON.stringify(back))}, ${quote(new Date().toISOString())});`);
}
