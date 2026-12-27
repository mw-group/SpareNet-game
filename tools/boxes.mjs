// Puts the thousands of small files of a built game into a few boxes, so that a new player asks for a hundred files instead of two thousand.
// Used by tools/build.mjs with `--boxes`; without that nothing here runs.
//
// The engine keeps a slip of paper (a .json of some hundred bytes) beside every asset, and a game built from many
// small parts has hundreds of small models and sounds. All slips go into one file; models and short sounds go into boxes of
// about a megabyte, in the order in which the game asks for them. That order stands in the game's own boxes.json:
//
//   { "title": { "sfx": "ui* door", "parts": "sky lamp-far" }, "gate": { … }, … }
//
// a group for every part of the game, in it the folders of assets/ and their files without the ending; a star at the end stands
// for all that begin so. The first group that fits takes a file; what no group names is packed after them, by name. Pictures, long sounds, programs and fonts stay as they are.
// The page gets a few lines that answer the engine's requests out of the boxes.

import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, rmSync, rmdirSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

/** Files up to this size go into a box, and a box is closed once it is this full. */
const SMALL = 250_000, FULL = 1_000_000;
const HOME = 'assets/resources/';

const CODE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
/** The long form of an id as the bundle's config writes it. */
function long(id) {
  const u = id.split('@')[0];
  if (u.length !== 22) return u;
  let h = u.slice(0, 2);
  for (let i = 2; i < 22; i += 2) {
    const l = CODE.indexOf(u[i]), r = CODE.indexOf(u[i + 1]);
    h += (l >> 2).toString(16) + (((l & 3) << 2) | (r >> 4)).toString(16) + (r & 15).toString(16);
  }
  return [h.slice(0, 8), h.slice(8, 12), h.slice(12, 16), h.slice(16, 20), h.slice(20)].join('-');
}

/** Which asset a file belongs to: the id in its file name → the name the game asks for. */
export function assetNames(built) {
  const config = JSON.parse(readFileSync(join(built, HOME, 'config.json'), 'utf8')), names = new Map();
  for (const [i, [path]] of Object.entries(config.paths)) {
    const id = long(config.uuids[Number(i)]), had = names.get(id);
    if (!had || path.length < had.length) names.set(id, path);
  }
  return (file) => names.get(/([0-9a-f]{8}-[0-9a-f-]{27})[^/]*$/.exec(file)?.[1]) ?? '';
}

/** `built` is a finished build, `game` the game's own folder. Changes the build in place and says what it did. */
export function boxUp(built, game) {
  const home = join(built, HOME), page = join(built, 'index.html');
  if (!existsSync(join(home, 'config.json'))) throw new Error('the build has no assets/resources to put into boxes');
  const files = [];
  const walk = (dir, rel) => { for (const e of readdirSync(dir, { withFileTypes: true })) { if (e.isDirectory()) walk(join(dir, e.name), rel + e.name + '/'); else files.push(rel + e.name); } };
  for (const part of ['import', 'native']) if (existsSync(join(home, part))) walk(join(home, part), part + '/');
  files.sort();
  const nameOf = assetNames(built), before = files.length, table = {}, slips = {}, boxes = [], mark = (body) => createHash('sha1').update(body).digest('hex').slice(0, 12);
  const close = (list) => {
    const parts = list.map((f) => readFileSync(join(home, f))), body = Buffer.concat(parts), box = `box-${mark(body)}.bin`;
    let at = 0;
    list.forEach((f, i) => { table[f] = [boxes.length, at, parts[i].length]; at += parts[i].length; rmSync(join(home, f)); });
    writeFileSync(join(home, box), body); boxes.push(box);
  };
  for (const f of files) if (f.startsWith('import/') && f.endsWith('.json')) { slips[f] = readFileSync(join(home, f), 'utf8'); rmSync(join(home, f)); }
  const small = files.filter((f) => /\.(bin|mp3|wav)$/.test(f) && statSync(join(home, f)).size <= SMALL), left = new Map();
  for (const f of small) { const n = nameOf(f); left.set(n, [...(left.get(n) ?? []), f]); }
  const groups = existsSync(join(game, 'boxes.json')) ? JSON.parse(readFileSync(join(game, 'boxes.json'), 'utf8')) : {}, all = [...left.keys()].sort();
  const lists = Object.values(groups).map((group) => Object.entries(group).flatMap(([dir, words]) => words.split(' ').flatMap((w) => {
    const name = `${dir}/${w.replace(/\*$/, '')}`;
    return all.filter((n) => (w.endsWith('*') ? n.startsWith(name) : n === name || n === name + '-glb'));
  })));
  for (const names of [...lists, all]) {
    let list = [], size = 0;
    for (const n of names) {
      for (const f of left.get(n) ?? []) {
        list.push(f); size += statSync(join(home, f)).size;
        if (size >= FULL) { close(list); list = []; size = 0; }
      }
      left.delete(n);
    }
    if (list.length) close(list);
  }
  for (const part of ['import', 'native']) if (existsSync(join(home, part))) for (const d of readdirSync(join(home, part))) { const dir = join(home, part, d); if (statSync(dir).isDirectory() && !readdirSync(dir).length) rmdirSync(dir); }
  // The list of what lies where, with all the slips in it, is text and shrinks to a quarter on the way.
  const list = JSON.stringify({ boxes, table, slips }), file = `boxes-${mark(list)}.json`;
  writeFileSync(join(home, file), list);
  // At the very beginning of the page: it has to stand before the first asset is asked for.
  const html = readFileSync(page, 'utf8');
  if (html.split('<body>').length !== 2) throw new Error('index.html has no <body> to put the boxes into');
  writeFileSync(page, html.replace('<body>', () => `<body>\n<script>(${reader})(${JSON.stringify(HOME)},${JSON.stringify(file)})</script>`));
  return { before, boxed: Object.keys(table).length + Object.keys(slips).length, boxes: boxes.length + 1 };
}

/** Runs in the page, before the engine: whoever asks for a file that lies in a box gets it out of the box. Written so that old browsers read it too. */
function reader(home, file) {
  var Plain = window.XMLHttpRequest, plain = window.fetch, base = new URL(home, document.baseURI).href, open = {}, list = null, left = 5;
  // The list is asked for at once, beside the engine; who asks for an asset before it is there waits for it.
  function begin() {
    list = plain.call(window, base + file).then(function (r) { if (!r.ok) throw new Error('boxes ' + r.status); return r.json(); });
    list.catch(function () { list = null; if (--left > 0) setTimeout(function () { if (!list) begin(); }, 1500); });
    return list;
  }
  begin();
  /** The name of an asset's file, or '' for everything else. */
  function nameOf(address) {
    var full; try { full = new URL(address, document.baseURI).href.split(/[?#]/)[0]; } catch (e) { return ''; }
    var name = full.indexOf(base) === 0 ? full.slice(base.length) : ''; return /^(import|native)\//.test(name) ? name : '';
  }
  /** Asks up to three times, a second and then three seconds apart. */
  function get(address, tries) {
    return plain.call(window, address).then(function (r) { if (!r.ok) throw new Error('box ' + r.status); return r.arrayBuffer(); }).catch(function (e) {
      if (tries < 2) throw e;
      return new Promise(function (go) { setTimeout(go, tries > 2 ? 1000 : 3000); }).then(function () { return get(address, tries - 1); });
    });
  }
  // A box is fetched once for all who want something out of it, and put away ten seconds after the last of them; one that did
  // not come is given up for all of them together, and asked for again two seconds later at the earliest.
  function box(name) {
    var b = open[name] || (open[name] = { timer: 0, got: get(base + name, 3) });
    function away(ms) { return function () { clearTimeout(b.timer); b.timer = setTimeout(function () { if (open[name] === b) delete open[name]; }, ms); }; }
    b.got.then(away(10000), function () { if (!b.timer) away(2000)(); });
    return b.got;
  }
  /** What lies in the boxes under this name, or null when it is a file of its own. */
  function take(name) {
    return (list || begin()).then(function (l) {
      if (l.slips[name] !== undefined) return new TextEncoder().encode(l.slips[name]).buffer;
      var p = l.table[name]; if (!p) return null;
      return box(l.boxes[p[0]]).then(function (all) { if (all.byteLength < p[1] + p[2]) throw new Error('box too short'); return all.slice(p[1], p[1] + p[2]); });
    });
  }
  function Asked() {
    var x = new Plain(), name = '', off = false, ask = x.open, send = x.send, stop = x.abort;
    x.open = function (how, address) { name = String(how).toUpperCase() === 'GET' ? nameOf(address) : ''; off = false; return ask.apply(x, arguments); };
    x.abort = function () { off = true; return stop.call(x); };
    x.send = function (body) {
      if (!name) return send.call(x, body);
      function set(what, value) { Object.defineProperty(x, what, { value: value, configurable: true }); }
      function tell(kind) { x.dispatchEvent(new ProgressEvent(kind)); }
      take(name).then(function (piece) {
        if (off) return;
        if (!piece) { send.call(x, body); return; }
        var kind = x.responseType, text = kind === 'arraybuffer' || kind === 'blob' ? '' : new TextDecoder().decode(piece);
        set('status', 200); set('readyState', 4);
        set('response', kind === 'arraybuffer' ? piece : kind === 'blob' ? new Blob([piece]) : kind === 'json' ? JSON.parse(text) : text);
        if (!kind || kind === 'text') set('responseText', text);
        tell('readystatechange'); tell('load'); tell('loadend');
      }, function () { if (!off) { tell('error'); tell('loadend'); } });
    };
    return x;
  }
  Asked.prototype = Plain.prototype;
  ['UNSENT', 'OPENED', 'HEADERS_RECEIVED', 'LOADING', 'DONE'].forEach(function (k, i) { Asked[k] = i; });
  window.XMLHttpRequest = Asked;
  window.fetch = function (what) {
    var self = this, all = arguments, name = typeof what === 'string' || what instanceof URL ? nameOf(String(what)) : '';
    if (!name) return plain.apply(self, all);
    return take(name).then(function (piece) { return piece ? new Response(piece, { status: 200 }) : plain.apply(self, all); });
  };
}
