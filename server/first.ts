// First rows for a database. What the site knows about a game (names, texts, genre, colours, players) lives in the
// database and is changed in the admin pages. server/games.json is the copy a new database starts from: plain
// data, written from the database by tools/games.mjs. Nothing here invents plays or likes, and a row that is
// already in the database is never overwritten: only texts it still lacks are filled in.
// Run with --demo to add the accounts used for trying the studio and the admin pages by hand.

import { readFileSync } from 'node:fs';
import type { Db } from './db.ts';
import { INVITE_CREDIT_MICRO } from './app.ts';
import { OLD_CATEGORIES, packTags, type Tag } from './taxonomy.ts';

const STUDIO = 'metaware-studio';

type Texts = { en?: string; ja?: string; zh?: string };
/** One game of server/games.json. `title.en` and `blurb.en` are the texts every other language falls back to. */
export interface FirstGame {
  id: string; title: Texts; blurb: Texts; about?: Texts; category: string; orientation: 'portrait' | 'landscape';
  cover: [string, string]; minutes: number; players?: number; online?: boolean; rating?: string; screen?: [number, number];
}

/** The games of server/games.json, in the order of the home page. */
export const firstGames = (): FirstGame[] => JSON.parse(readFileSync(new URL('./games.json', import.meta.url), 'utf8'));

/** The texts of the other languages as the database keeps them: JSON by language, '' when there are none. */
const others = (t: Texts | undefined, all = false): string => {
  const out = Object.fromEntries((['en', 'ja', 'zh'] as const).filter((l) => (all || l !== 'en') && t?.[l]).map((l) => [l, t![l]]));
  return Object.keys(out).length ? JSON.stringify(out) : '';
};

export async function seed(db: Db, opts: { demo?: boolean; games?: FirstGame[] } = {}): Promise<void> {
  const now = new Date().toISOString();
  const games = opts.games ?? firstGames();
  const user = (id: string, email: string, name: string, role: string) =>
    db.run(`insert or ignore into game_users(id, email, name, role, created_at) values (?, ?, ?, ?, ?)`, id, email, name, role, now);

  await user(STUDIO, 'studio@metaware.local', 'Metaware Studio', 'creator');
  for (const g of games) {
    await db.run(`insert or ignore into game_games(id, owner_id, title, blurb, titles, blurbs, about, category, orientation, cover_a, cover_b, status, featured, playable, minutes, players, online, rating, screen_w, screen_h, created_at, updated_at)
      values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'listed', ?, 1, ?, ?, ?, ?, ?, ?, ?, ?)`, g.id, STUDIO, g.title.en ?? g.id, g.blurb.en ?? '', others(g.title), others(g.blurb), others(g.about, true), g.category, g.orientation, g.cover[0], g.cover[1],
      games.indexOf(g) + 1, g.minutes, g.players ?? 1, g.online ? 1 : 0, g.rating ?? 'all', g.screen?.[0] ?? 0, g.screen?.[1] ?? 0, now, now);
    // A game that was there before gets the texts it has none of yet; what was written in the admin pages stays.
    for (const [column, value] of [['titles', others(g.title)], ['blurbs', others(g.blurb)], ['about', others(g.about, true)]]) {
      if (value) await db.run(`update game_games set ${column} = ? where id = ? and owner_id = ? and ${column} = ''`, value, g.id, STUDIO);
    }
  }

  // A studio game without tags gets the ones the list can vouch for: how many play, and whether over the network.
  // Tags set by hand in the admin pages are never touched.
  for (const g of games) {
    const players = g.players ?? 1;
    const tags: Tag[] = [...(players === 1 ? ['solo'] as const : []), ...(players >= 2 ? ['duo'] as const : []), ...(players >= 3 ? ['multi'] as const : []), ...(g.online ? ['online'] as const : [])];
    await db.run(`update game_games set tags = ? where id = ? and owner_id = ? and tags = ''`, packTags(tags), g.id, STUDIO);
  }
  // Genres of older databases move to the ones that took their place.
  for (const [old, next] of Object.entries(OLD_CATEGORIES)) await db.run(`update game_games set category = ? where category = ?`, next, old);

  if (!opts.demo) return;
  await user('dev-admin', 'admin@dev.local', 'admin', 'admin');
  await user('dev-nova', 'nova@dev.local', 'nova', 'creator');
  await user('dev-player', 'player@dev.local', 'player', 'player');
  if (!(await db.get(`select 1 as x from game_credit_ledger where user_id = 'dev-nova'`))) {
    await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values ('dev-nova', ?, 'invite', 'seed', ?)`, INVITE_CREDIT_MICRO, now);
  }
}
