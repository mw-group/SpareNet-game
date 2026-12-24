#!/usr/bin/env node
// Cut the fonts of a game down to the characters the game really uses.
//
//   node tools/fonts.mjs <game folder>          make or refresh the game's cut fonts
//   node tools/fonts.mjs <game folder> --check  only say whether they are up to date
//   node tools/fonts.mjs --list                 the fonts in engine/fonts/catalog.json
//   node tools/fonts.mjs --fetch [name ...]     only download fonts (all of the catalogue, or the named ones) into .data/fonts
//
// A Chinese or Japanese font is 5 to 20 MB; a game shows a few hundred characters of it. The game folder holds
// a fonts.json that says which font each name in assets.fonts comes from:
//
//   { "title": { "from": "pottaone", "to": "fonts/title.ttf" },
//     "body":  { "from": "notosanssc", "to": "fonts/body.ttf", "weight": 700, "files": ["main.ts"], "extra": "①②③" } }
//
// "from" is a name in the catalogue or a path under ofl/ of github.com/google/fonts. "to" is where the cut font
// goes inside the game's assets folder. Without "files", every .ts file of the game folder is read. Every
// character outside plain ASCII found in those files is kept, plus all of ASCII, plus "extra".
// The cut fonts, their licence and fonts.lock.json are committed with the game, so building a game needs
// neither this tool nor the network. This tool needs Python with fonttools (pip install fonttools).

import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const RAW = 'https://raw.githubusercontent.com/google/fonts/main/';
const catalog = JSON.parse(readFileSync(join(root, 'engine', 'fonts', 'catalog.json'), 'utf8')).fonts;
const fail = (m) => { console.error('fonts: ' + m); process.exit(1); };

/** The characters a font entry must hold: ASCII, everything else found in the game's sources, and `extra`. */
export function neededChars(gameDir, entry) {
  const files = entry.files ?? readdirSync(gameDir).filter((f) => f.endsWith('.ts'));
  const set = new Set();
  for (let c = 0x20; c < 0x7f; c++) set.add(String.fromCodePoint(c));
  for (const f of files) {
    const path = join(gameDir, f);
    if (!existsSync(path)) throw new Error(`fonts.json names ${f}, which is not in ${gameDir}`);
    for (const ch of readFileSync(path, 'utf8')) if (ch.codePointAt(0) > 0x7e && !/\s/.test(ch)) set.add(ch);
  }
  for (const ch of entry.extra ?? '') set.add(ch);
  // Spaces of the two scripts are wanted even if a file happens not to hold one.
  set.add('\u3000');
  return [...set].sort();
}

/** Why a game's cut fonts are stale, or null when they are fine. Needs nothing but Node, so the build uses it. */
export function staleReason(gameDir) {
  const conf = join(gameDir, 'fonts.json');
  if (!existsSync(conf)) return null;
  const want = JSON.parse(readFileSync(conf, 'utf8'));
  const lockFile = join(gameDir, 'fonts.lock.json');
  if (!existsSync(lockFile)) return 'fonts.lock.json is missing';
  const lock = JSON.parse(readFileSync(lockFile, 'utf8'));
  for (const [name, entry] of Object.entries(want)) {
    const done = lock[name];
    if (!done) return `"${name}" has not been cut yet`;
    if (done.from !== entry.from || (done.weight ?? null) !== (entry.weight ?? null) || done.to !== entry.to) return `"${name}" was cut from another font or weight`;
    if (!existsSync(join(gameDir, 'assets', entry.to))) return `${entry.to} is missing`;
    const have = new Set([...done.has, ...done.missing]);
    const lacking = neededChars(gameDir, entry).filter((c) => !have.has(c));
    if (lacking.length) return `"${name}" lacks ${lacking.length} character(s) the game now uses: ${lacking.slice(0, 30).join('')}`;
  }
  return null;
}

const PY = String.raw`
import json, sys
from fontTools.ttLib import TTFont
from fontTools import subset
src, dst, chars_file, weight = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
chars = open(chars_file, encoding='utf-8').read()
font = TTFont(src)
if 'fvar' in font:
    from fontTools.varLib import instancer
    axes = {a.axisTag: a.defaultValue for a in font['fvar'].axes}
    if weight != '-' and 'wght' in axes:
        axes['wght'] = float(weight)
    font = instancer.instantiateVariableFont(font, axes)
cmap = font.getBestCmap()
has = [c for c in chars if ord(c) in cmap]
missing = [c for c in chars if ord(c) not in cmap]
opts = subset.Options()
opts.hinting = False
opts.desubroutinize = True
opts.layout_features = ['kern', 'vert', 'liga', 'locl']
opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
opts.notdef_outline = True
opts.glyph_names = False
sub = subset.Subsetter(opts)
sub.populate(unicodes=[ord(c) for c in has])
sub.subset(font)
font.save(dst)
print(json.dumps({'has': ''.join(has), 'missing': ''.join(missing)}))
`;

function fetchTo(url, file) {
  mkdirSync(dirname(file), { recursive: true });
  const r = spawnSync('curl', ['-fsSL', '--retry', '2', '-o', file, url], { stdio: ['ignore', 'ignore', 'pipe'] });
  if (r.status !== 0) fail(`could not fetch ${url}\n${r.stderr}`);
}

const cache = join(root, '.data', 'fonts');

/**
 * Where a font and its licence are kept on this machine. With `fetch` they are downloaded when missing;
 * without, a missing one is an error that says how to get it.
 */
function ensure(from, name, fetch) {
  const known = catalog[from];
  const url = (p) => RAW + p.split('/').map(encodeURIComponent).join('/');
  let source, licence, fontUrl, licenceUrl;
  if (known?.url) {
    // A font taken from its author's own releases, with the licence from the author's repository.
    source = join(cache, 'other', from, known.url.split('/').pop());
    fontUrl = known.url; licenceUrl = known.licence;
  } else {
    const path = known?.path ?? from;
    if (!/^ofl\/[a-z0-9]+\/[^/]+\.ttf$/i.test(path)) fail(`"${name}": "${from}" is neither in the catalogue (node tools/fonts.mjs --list) nor a path like ofl/<folder>/<file>.ttf`);
    source = join(cache, path);
    fontUrl = url(path); licenceUrl = url(dirname(path) + '/OFL.txt');
  }
  licence = join(dirname(source), 'OFL.txt');
  for (const [file, link] of [[source, fontUrl], [licence, licenceUrl]]) {
    if (existsSync(file)) continue;
    if (!fetch) fail(`${file} is not on this machine. Where there is network, run: node tools/fonts.mjs --fetch`);
    console.log(`fonts: fetching ${link}`);
    fetchTo(link, file);
  }
  return { source, licence };
}

function main() {
  const args = process.argv.slice(2);
  if (args[0] === '--list') {
    for (const [id, f] of Object.entries(catalog)) console.log(`${id.padEnd(15)} ${f.for.padEnd(9)} ${f.look}`);
    return;
  }
  // Only download: every font of the catalogue, or the ones named. For a machine with network whose
  // cutting is then done elsewhere on the same folder.
  if (args[0] === '--fetch') {
    const ids = args.slice(1).length ? args.slice(1) : Object.keys(catalog);
    for (const id of ids) ensure(id, id, true);
    console.log(`fonts: ${ids.length} font(s) are in ${cache}`);
    return;
  }
  const gameDir = args[0] && resolve(args[0]);
  if (!gameDir || !existsSync(join(gameDir, 'fonts.json'))) fail('usage: node tools/fonts.mjs <game folder with a fonts.json> [--check] | --list');
  if (args.includes('--check')) {
    const why = staleReason(gameDir);
    console.log(why ? 'fonts: out of date: ' + why : 'fonts: up to date');
    process.exit(why ? 1 : 0);
  }
  if (spawnSync('python3', ['-c', 'import fontTools']).status !== 0) fail('this step needs Python with fonttools (pip install fonttools). The cut fonts are committed with the game, so only whoever changes a game\'s texts or fonts runs it.');

  const want = JSON.parse(readFileSync(join(gameDir, 'fonts.json'), 'utf8'));
  const lock = {};
  for (const [name, entry] of Object.entries(want)) {
    if (!entry.from || !entry.to) fail(`"${name}" in fonts.json needs "from" and "to"`);
    const { source, licence } = ensure(entry.from, name, true);

    const chars = neededChars(gameDir, entry);
    // One list per run: two games cut at the same moment must not read each other's characters.
    const charsFile = join(cache, `chars-${process.pid}.txt`);
    writeFileSync(charsFile, chars.join(''));
    const out = join(gameDir, 'assets', entry.to);
    mkdirSync(dirname(out), { recursive: true });
    let result;
    try { result = JSON.parse(execFileSync('python3', ['-c', PY, source, out, charsFile, entry.weight ? String(entry.weight) : '-'], { encoding: 'utf8', maxBuffer: 1 << 26 }).trim().split('\n').pop()); }
    catch (e) { fail(`cutting ${entry.from} failed\n${e.stderr ?? e.message}`); }
    // Some shells may write here but not delete; a list left behind does no harm.
    try { rmSync(charsFile, { force: true }); } catch { /* left behind */ }
    // The licence travels with the font, into the built game too.
    writeFileSync(out.replace(/\.ttf$/i, '') + '.OFL.txt', readFileSync(licence));
    lock[name] = { from: entry.from, to: entry.to, ...(entry.weight ? { weight: entry.weight } : {}), bytes: statSync(out).size, has: result.has, missing: result.missing };
    const kb = Math.round(statSync(out).size / 1024);
    console.log(`fonts: ${name} = ${entry.from}${entry.weight ? ' ' + entry.weight : ''}, ${[...result.has].length} characters, ${kb} KB` + (result.missing ? `\n       NOT in this font (${[...result.missing].length}): ${result.missing}` : ''));
  }
  writeFileSync(join(gameDir, 'fonts.lock.json'), JSON.stringify(lock, null, 1) + '\n');
  console.log('fonts: done. Characters listed as NOT in a font show in the device\'s own font; use another font for the language they belong to, or accept it.');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
