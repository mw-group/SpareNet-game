// Takes the middle engine out of a built game (docs/引擎保护方案.md, step 2). Used by tools/build.mjs:
// `--engine-pack` writes the engine as one file of its own, `--split` builds a game without it.
//
// A built game keeps all its scripts in assets/main/index.js: one named module per source file, which find each
// other by name only. The names are given by the bundler after the file names, with a number where two files are
// called the same, so they change with what a game calls its own files. Here every engine module gets a fixed
// name after its path instead ("mw.cocos.runtime.js"), and the same engine file then fits every game.

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const AT = 'chunks:///_virtual/';
/** Engine files that are written for each game, or lead to the game: they stay with the game. */
const WITH_GAME = new Set(['engine/cocos/boot.ts', 'engine/cocos/gameid.ts', 'engine/cocos/extras.ts']);
const sha = (text) => createHash('sha1').update(text).digest('hex');

/**
 * What a module is made of, whatever the build called its inner variables. Two builds of the same source need not
 * give the same letters: the id of the source file differs between build folders, and the order in which a module
 * takes the shared helpers follows what else is in the build, so one calls `r` what the other calls `a`. The mark
 * leaves the short names and the order out and keeps everything else: the same words, numbers, texts and signs, each
 * as often. Another version of the engine does not pass for this one.
 */
function mark(text) {
  const parts = text.match(/[A-Za-z_$][\w$]*|\d[\w.]*|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\S/g) ?? [];
  return sha(parts.map((p) => (/^[A-Za-z_$][\w$]?$/.test(p) ? '_' : p)).sort().join('\n'));
}

/** The short form in which a built script carries the id of its source file. */
function shortId(uuid) {
  const B = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', hex = uuid.replace(/-/g, '');
  let out = hex.slice(0, 5);
  for (let i = 5; i < 32; i += 3) {
    const a = parseInt(hex[i], 16), b = parseInt(hex[i + 1], 16), c = parseInt(hex[i + 2], 16);
    out += B[(a << 2) | (b >> 2)] + B[((b & 3) << 4) | c];
  }
  return out;
}

/**
 * Gives every engine script in a build folder (`dir` is its assets/engine) an id that follows from its path alone.
 * The files that stay with the game keep theirs.
 */
export function fixIds(dir) {
  const walk = (at, rel) => {
    for (const entry of readdirSync(at, { withFileTypes: true })) {
      const path = rel + '/' + entry.name;
      if (entry.isDirectory()) { walk(join(at, entry.name), path); continue; }
      if (!entry.name.endsWith('.ts') || WITH_GAME.has(path)) continue;
      const h = sha('mw:' + path), uuid = `${h.slice(0, 8)}-${h.slice(8, 12)}-4${h.slice(13, 16)}-a${h.slice(17, 20)}-${h.slice(20, 32)}`;
      const file = join(at, entry.name + '.meta');
      const meta = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : { ver: '4.0.25', importer: 'typescript', imported: true, uuid: '', files: ['.json'], subMetas: {}, userData: {} };
      if (meta.uuid === uuid) continue;
      meta.uuid = uuid;
      writeFileSync(file, JSON.stringify(meta, null, 2) + '\n');
    }
  };
  walk(dir, 'engine');
}

/** id → path below assets ("engine/cocos/runtime.ts") of every script of the project the game was built in. */
function sourcesById(project) {
  const found = new Map();
  const walk = (dir, rel) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const path = rel ? rel + '/' + entry.name : entry.name;
      if (entry.isDirectory()) walk(join(dir, entry.name), path);
      else if (entry.name.endsWith('.ts.meta')) found.set(shortId(JSON.parse(readFileSync(join(dir, entry.name), 'utf8')).uuid), path.slice(0, -5));
    }
  };
  walk(join(project, 'assets'), '');
  return found;
}

/** The modules of a built game, engine modules under their fixed names, and what follows them in the file. */
function read(built, project) {
  const file = join(built, 'assets', 'main', 'index.js'), text = readFileSync(file, 'utf8');
  const starts = [...text.matchAll(/System\.register\("chunks:\/\/\/_virtual\//g)].map((m) => m.index);
  const end = text.lastIndexOf('(function(r) {');
  if (!starts.length || starts[0] !== 0 || end < starts[starts.length - 1]) throw new Error(`${file} is not laid out as expected: nothing was cut`);
  const sources = sourcesById(project);
  const modules = starts.map((at, i) => {
    const part = text.slice(at, starts[i + 1] ?? end);
    const head = /^System\.register\("chunks:\/\/\/_virtual\/([^"]+)",(\[[^\]]*\])/.exec(part);
    if (!head) throw new Error(`${file}: a module does not begin as expected: ${part.slice(0, 80)}`);
    const id = /\._RF\.push\(\{\},"([^"]+)"/.exec(part)?.[1];
    const source = (id && sources.get(id)) || null;
    const engine = !!source && source.startsWith('engine/');
    return { was: head[1], name: engine ? 'mw.' + source.slice(7, -3).replace(/\//g, '.') + '.js' : head[1], deps: JSON.parse(head[2]), rest: part.slice(head[0].length), id, source, pack: engine && !WITH_GAME.has(source) };
  });
  const named = new Map(modules.map((m) => ['./' + m.was, './' + m.name]));
  for (const m of modules) {
    m.deps = m.deps.map((d) => named.get(d) ?? d);
    m.text = `System.register("${AT}${m.name}",${JSON.stringify(m.deps)}${m.rest}`;
    m.sum = mark(m.id ? m.text.replace(`"${m.id}"`, '""') : m.text);
  }
  const clash = modules.filter((m) => !m.pack).map((m) => m.name).find((n) => modules.some((m) => m.pack && m.name === n));
  if (clash) throw new Error(`a module of the game is called like one of the engine: ${clash}`);
  return { file, modules, tail: text.slice(end) };
}

/** Writes the engine of a built game (one that uses all of it) as `<dir>/<hash>.js`, with the list `<hash>.json` beside it. */
export function writeEnginePack(built, project, hash, dir) {
  const mine = read(built, project).modules.filter((m) => m.pack).sort((a, b) => (a.name < b.name ? -1 : 1));
  const text = mine.map((m) => m.text).join('');
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, hash + '.js'), text);
  writeFileSync(join(dir, hash + '.json'), JSON.stringify({ hash, bytes: Buffer.byteLength(text), modules: Object.fromEntries(mine.map((m) => [m.name, m.sum])) }, null, 2) + '\n');
  return { file: join(dir, hash + '.js'), bytes: Buffer.byteLength(text), modules: mine.length };
}

/**
 * Takes the engine out of a built game and lets its page fetch the engine file from `url` instead. Every module that
 * is taken out must be in the engine file `<dir>/<hash>.js` and be made of the same there (see `mark`): otherwise nothing is changed and this throws.
 */
export function splitGame(built, project, hash, dir, url, gated = null) {
  const list = join(dir, hash + '.json');
  if (!existsSync(list)) throw new Error(`there is no engine file for this engine yet (${list}). Make it first: node tools/build.mjs --engine-pack`);
  const pack = JSON.parse(readFileSync(list, 'utf8')).modules;
  const { file, modules, tail } = read(built, project);
  const out = modules.filter((m) => m.pack), wrong = out.filter((m) => pack[m.name] !== m.sum);
  // For whoever looks into such a fault: MW_SPLIT_KEEP names a folder that gets the game's copy of each module that differs.
  if (wrong.length && process.env.MW_SPLIT_KEEP) { mkdirSync(process.env.MW_SPLIT_KEEP, { recursive: true }); for (const m of wrong) writeFileSync(join(process.env.MW_SPLIT_KEEP, m.name), m.text); }
  if (wrong.length) throw new Error(`the engine file ${hash}.js does not hold what this game was built with: ${wrong.map((m) => m.name + (pack[m.name] ? ' (differs)' : ' (missing)')).join(', ')}`);
  const page = join(built, 'index.html'), html = readFileSync(page, 'utf8');
  const tag = /<script src="src\/system\.bundle\.js"[^>]*>\s*<\/script>/.exec(html);
  if (!tag) throw new Error('index.html has no place to fetch the engine from');
  writeFileSync(file, modules.filter((m) => !m.pack).map((m) => m.text).join('') + tail);
  writeFileSync(page, gated ? gatedPage(html, hash, gated, url) : html.replace(tag[0], `${tag[0]}\n<script src="${url}" charset="utf-8"> </script>`));
  return { hash, url, taken: out.length, kept: modules.length - out.length, ...(gated ? { gated: true } : {}) };
}

/**
 * The page of a game without an engine, made to ask the platform for it (docs/引擎保护方案.md, step 4): it gets a pass
 * from the gate named in ../config.json, fetches the engine file with it, and only then starts the game. A page that
 * already fetches the engine by a plain tag has that tag taken away. Where no gate is named (a build looked at on
 * its own machine) the file comes from `plain`. When the engine does not arrive the player is told once and can try again.
 */
export function gatedPage(html, hash, game, plain) {
  const tag = /<script src="src\/system\.bundle\.js"[^>]*>\s*<\/script>/.exec(html), start = "System.import('./index.js')";
  if (!tag || html.split(start).length !== 2) throw new Error('index.html is not laid out as expected: the engine cannot be fetched before the game starts');
  const loader = readFileSync(new URL('./engineloader.js', import.meta.url), 'utf8')
    .replace('"__HASH__"', JSON.stringify(hash)).replace('"__GAME__"', JSON.stringify(game)).replace('"__PLAIN__"', JSON.stringify(plain));
  return html.replace(new RegExp(`\\n?<script src="[^"]*${hash}\\.js"[^>]*>\\s*</script>`), '')
    .replace(tag[0], () => `${tag[0]}\n<script>\n${loader}</script>`)
    .replace(start, `window.__mwEngine.then(function () { return ${start}; })`);
}
