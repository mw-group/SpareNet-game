// The studio's games between this machine's database and the files of the repository.
//
//   node tools/games.mjs texts [ids]   reads games/subgame/<id>/listing.json (title, blurb, about in en, ja, zh) into
//                                      the database, then writes server/games.json
//   node tools/games.mjs export        writes server/games.json from the database
//
// The database is where a game is described. server/games.json is its copy for a new database and for the release,
// which fills texts an online game still lacks. Use --db <file> for another database than .data/game.db, and
// --from <folder> for another folder of games than games/subgame.

import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { openLocal } from '../server/local.ts';
import { cleanTexts } from '../server/texts.ts';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const at = args.indexOf('--db');
const file = at >= 0 ? args.splice(at, 2)[1] : join(root, '.data', 'game.db');
const fromAt = args.indexOf('--from');
const games = fromAt >= 0 ? args.splice(fromAt, 2)[1] : join(root, 'games', 'subgame');
const [command, ...ids] = args;
if (command !== 'texts' && command !== 'export') { console.error('usage: node tools/games.mjs texts [ids] | export   [--db file]'); process.exit(1); }

const STUDIO = 'metaware-studio';
const LANGS = ['en', 'ja', 'zh'];
const db = openLocal(file);
const read = (v) => { try { return JSON.parse(v || '{}'); } catch { return {}; } };
const line = (v, most) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, most) : '');
const pack = (o) => (Object.keys(o).length ? JSON.stringify(o) : '');
const rows = () => db.all(`select * from game_games where owner_id = ? and status = 'listed' order by featured = 0, featured, created_at, id`, STUDIO);

if (command === 'texts') {
  let done = 0;
  const problems = [];
  for (const g of await rows()) {
    if (ids.length && !ids.includes(g.id)) continue;
    // A game outside games/subgame (the first one, games/meteor) keeps its file in its own folder.
    const from = [join(games, g.id, 'listing.json'), join(root, 'games', g.id, 'listing.json')].find(existsSync) ?? join(games, g.id, 'listing.json');
    if (!existsSync(from)) { problems.push(`${g.id}: no listing.json`); continue; }
    let l;
    try { l = JSON.parse(readFileSync(from, 'utf8')); } catch (e) { problems.push(`${g.id}: listing.json is not JSON (${e.message})`); continue; }
    const title = Object.fromEntries(LANGS.map((k) => [k, line(l.title?.[k], 60)]).filter(([, v]) => v));
    const blurb = Object.fromEntries(LANGS.map((k) => [k, line(l.blurb?.[k], 240)]).filter(([, v]) => v));
    const about = cleanTexts({ about: l.about }).about;
    for (const [name, o] of [['title', title], ['blurb', blurb], ['about', about]]) for (const k of LANGS) if (!o[k]) problems.push(`${g.id}: ${name}.${k} is missing`);
    for (const k of LANGS) {
      if (typeof l.title?.[k] === 'string' && l.title[k].trim().length > 60) problems.push(`${g.id}: title.${k} is longer than 60 and was cut`);
      if (typeof l.blurb?.[k] === 'string' && l.blurb[k].trim().length > 240) problems.push(`${g.id}: blurb.${k} is longer than 240 and was cut`);
    }
    if (!title.en) { problems.push(`${g.id}: skipped, a title in English is needed`); continue; }
    const { en: _t, ...titles } = title, { en: _b, ...blurbs } = blurb;
    await db.run(`update game_games set title = ?, blurb = ?, titles = ?, blurbs = ?, about = ?, updated_at = ? where id = ?`,
      title.en, blurb.en ?? g.blurb, pack(titles), pack(blurbs), pack(about), new Date().toISOString(), g.id);
    done++;
  }
  console.log(`texts of ${done} games read into ${file}`);
  for (const p of problems) console.log('  ' + p);
}

const out = (await rows()).map((g) => {
  const about = read(g.about);
  return {
    id: g.id, title: { en: g.title, ...read(g.titles) }, blurb: { en: g.blurb, ...read(g.blurbs) }, ...(Object.keys(about).length ? { about } : {}),
    category: g.category, orientation: g.orientation, cover: [g.cover_a, g.cover_b], minutes: g.minutes,
    ...(g.players > 1 ? { players: g.players } : {}), ...(g.online ? { online: true } : {}), ...(g.rating !== 'all' ? { rating: g.rating } : {}),
    ...(g.screen_w > 0 && g.screen_h > 0 ? { screen: [g.screen_w, g.screen_h] } : {}),
  };
});
writeFileSync(join(root, 'server', 'games.json'), '[\n' + out.map((g) => JSON.stringify(g)).join(',\n') + '\n]\n');
console.log(`server/games.json: ${out.length} games`);
