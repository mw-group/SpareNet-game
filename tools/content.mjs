// Content of a game that is kept on the platform and not in the game's files: levels, maps, questions, chapters,
// tables of numbers. A game's files can be copied by anyone; what is not in them cannot.
//
// A game keeps such content in its folder under content/, one file per set, as plain data:
//
//   // content/levels.ts
//   import type { Level } from '../rules';          // types only
//   const levels: Level[] = [ { ... }, { ... } ];
//   export default levels;                          // a list: the game asks for one entry at a time
//   export const index = [ { name: 'Dawn' }, ... ]; // optional, one per entry: what menus need before an entry is open
//   export const limits = { score: 9000, seconds: 8 }; // optional, one for all or a list: the most a result can be
//   export const batch = 5;                         // optional: how many entries travel together (default 5)
//   export const open = 'line';                     // optional: 'line' (one after the other, default), 'all', or
//                                                   // 'groups': the entries of one batch open together (a song in
//                                                   // three difficulties); winning any of them opens the next batch
//   export const ahead = 3;                         // optional, with 'line': that many entries beyond those won are
//                                                   // open, in any order (won 4 → the first 7 are open)
//
// A file whose default export is an object, not a list, is one piece that the game asks for as a whole.
//
// tools/build.mjs calls this for every build. The result goes to .data/content/<game>.json, beside the local
// database and outside dist/: nothing of it is served with the game. The release writes it into the table
// game_content. Also runs alone:  node tools/content.mjs games/<game>

import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const BATCH_MAX = 50;
/** The largest one part may be as JSON text: what one row of the database and one answer of the gate carry well. */
const PART_CHARS = 400_000;

/** Where the pack of a game is kept on this machine. */
export const packFile = (game) => join(root, '.data', 'content', game + '.json');

/** The content files of a game folder, by set name. Empty when the game keeps nothing on the platform. */
export function contentFiles(gameDir) {
  const dir = join(gameDir, 'content');
  if (!existsSync(dir)) return new Map();
  const out = new Map();
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (!e.isFile() || !e.name.endsWith('.ts') || e.name.endsWith('.d.ts')) continue;
    const name = e.name.slice(0, -3);
    if (!/^[a-z][a-z0-9-]{0,31}$/.test(name)) throw new Error(`content/${e.name}: a content file is named in small letters, digits and "-" (at most 32), for example levels.ts`);
    out.set(name, join(dir, e.name));
  }
  return out;
}

function plain(value, where) {
  let text;
  try { text = JSON.stringify(value); } catch (e) { throw new Error(`${where}: cannot be written as JSON (${e.message})`); }
  if (text === undefined) throw new Error(`${where}: is not data`);
  // What JSON drops or changes silently (functions, undefined, NaN, Dates, Maps) would reach the game as something else.
  const same = (a, b, path) => {
    if (typeof a === 'function' || a === undefined || (typeof a === 'number' && !Number.isFinite(a))) throw new Error(`${where}${path}: only plain data can be kept on the platform (found ${typeof a === 'number' ? String(a) : typeof a})`);
    if (a === null || typeof a !== 'object') return;
    if (!Array.isArray(a) && Object.getPrototypeOf(a) !== Object.prototype) throw new Error(`${where}${path}: only plain objects and lists can be kept on the platform (found ${a.constructor?.name ?? 'an object'})`);
    for (const k of Object.keys(a)) same(a[k], b?.[k], `${path}.${k}`);
  };
  same(value, JSON.parse(text), '');
  return text;
}

/**
 * Reads the content of one game.
 * @returns {Promise<null | { game: string, sets: Record<string, { kind: 'list' | 'one', count: number, batch: number, line: boolean, index: unknown[] | null, limits: unknown, parts: unknown[] }> }>}
 *   null when the game has no content folder.
 */
export async function readContent(gameDir, game = basename(resolve(gameDir))) {
  const files = contentFiles(gameDir);
  if (files.size === 0) return null;
  const sets = {};
  for (const [name, file] of files) {
    const where = `content/${name}.ts`;
    const source = readFileSync(file, 'utf8');
    // Content is data. Code of the game or of the engine has no place in it, and could not run where this is read.
    for (const m of source.matchAll(/^\s*import\s+(?!type\b)[^;]*?from\s+['"]([^'"]+)['"]/gm)) throw new Error(`${where}: imports "${m[1]}". A content file may only "import type"; it holds data, no code.`);
    let mod;
    try { mod = await import(pathToFileURL(file).href + '?at=' + Date.now()); } catch (e) { throw new Error(`${where}: could not be read (${e.message.split('\n')[0]})`); }
    const data = mod.default;
    if (data === undefined || data === null || typeof data !== 'object') throw new Error(`${where}: needs "export default" with a list or an object`);
    plain(data, where);
    if (!Array.isArray(data)) {
      for (const extra of ['index', 'batch', 'open']) if (mod[extra] !== undefined) throw new Error(`${where}: "${extra}" only goes with a list`);
      if (mod.limits !== undefined) plain(mod.limits, where + ' limits');
      const text = JSON.stringify(data);
      if (text.length > PART_CHARS) throw new Error(`${where}: is ${text.length} characters as JSON, more than the ${PART_CHARS} one piece may have. Make it a list, or split it into several files.`);
      sets[name] = { kind: 'one', count: 1, batch: 1, line: false, index: null, limits: mod.limits ?? null, parts: [data] };
      continue;
    }
    if (data.length === 0) throw new Error(`${where}: the list is empty`);
    const batch = mod.batch ?? 5;
    if (!Number.isInteger(batch) || batch < 1 || batch > BATCH_MAX) throw new Error(`${where}: batch must be a whole number from 1 to ${BATCH_MAX}`);
    const open = mod.open ?? 'line';
    if (open !== 'line' && open !== 'all' && open !== 'groups') throw new Error(`${where}: open must be 'line', 'groups' or 'all'`);
    const ahead = mod.ahead ?? 1;
    if (!Number.isInteger(ahead) || ahead < 1 || ahead > data.length) throw new Error(`${where}: ahead must be a whole number from 1 to the length of the list`);
    if (ahead > 1 && open !== 'line') throw new Error(`${where}: "ahead" only goes with open = 'line'`);
    for (const [key, list] of [['index', mod.index], ['limits', mod.limits]]) {
      if (list === undefined) continue;
      plain(list, `${where} ${key}`);
      if (Array.isArray(list) && list.length !== data.length) throw new Error(`${where}: ${key} has ${list.length} entries, the list has ${data.length}`);
      if (key === 'index' && !Array.isArray(list)) throw new Error(`${where}: index must be a list with one entry per entry of the content`);
    }
    const parts = [];
    for (let i = 0; i < data.length; i += batch) parts.push(data.slice(i, i + batch));
    parts.forEach((p, n) => { const size = JSON.stringify(p).length; if (size > PART_CHARS) throw new Error(`${where}: entries ${n * batch} to ${n * batch + p.length - 1} are ${size} characters together, more than ${PART_CHARS}. Use a smaller "batch".`); });
    sets[name] = { kind: 'list', count: data.length, batch, line: open !== 'all', group: open === 'groups', ahead, index: mod.index ?? null, limits: mod.limits ?? null, parts };
  }
  return { game, sets };
}

/** Reads a game's content and stores the pack; removes a pack left from before when the game has no content now. */
export async function buildContent(gameDir, game = basename(resolve(gameDir))) {
  const pack = await readContent(gameDir, game);
  const file = packFile(game);
  if (!pack) { rmSync(file, { force: true }); return null; }
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, JSON.stringify(pack));
  return { file, sets: Object.fromEntries(Object.entries(pack.sets).map(([name, s]) => [name, s.count])), chars: JSON.stringify(pack).length };
}

/**
 * The rows a pack becomes in the table game_content, for one build version: [game, version, set, part, data].
 * Part -1 of a set says what the set is (kind, count, batch, line, index, limits); parts from 0 hold the entries.
 */
export function contentRows(pack, version) {
  const rows = [];
  for (const [name, s] of Object.entries(pack.sets)) {
    rows.push([pack.game, version, name, -1, JSON.stringify({ kind: s.kind, count: s.count, batch: s.batch, line: s.line, group: !!s.group, ahead: s.ahead ?? 1, index: s.index, limits: s.limits })]);
    s.parts.forEach((p, n) => rows.push([pack.game, version, name, n, JSON.stringify(p)]));
  }
  return rows;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const dir = process.argv[2];
  if (!dir || !existsSync(dir)) { console.error('usage: node tools/content.mjs games/<game>'); process.exit(1); }
  try {
    const made = await buildContent(resolve(dir));
    console.log(made ? `content: ${Object.entries(made.sets).map(([n, c]) => `${n} (${c})`).join(', ')} → ${made.file} (${made.chars} characters)` : 'content: this game keeps nothing on the platform');
  } catch (e) { console.error('content: ' + e.message); process.exit(1); }
}
