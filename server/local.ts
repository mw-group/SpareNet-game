// The local database: Node's built-in SQLite behind the Db interface.

import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import type { Db } from './db.ts';
import { renames } from './tables.ts';

/** Open (and create when missing) a local database file. ':memory:' gives a throwaway one. */
export function openLocal(file: string): Db {
  const db = new DatabaseSync(file);
  db.exec('pragma foreign_keys = on');
  // A database from before the tables got their prefix is renamed first; its data stays.
  for (const sql of renames(db.prepare(`select name from sqlite_master where type = 'table'`).all().map((r) => String(r.name)))) db.exec(sql);
  db.exec(readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'));
  // Columns that came after the first databases were made: "create table if not exists" does not add them.
  const has = (table: string, column: string) => db.prepare(`pragma table_info(${table})`).all().some((c) => c.name === column);
  if (!has('game_games', 'players')) db.exec('alter table game_games add column players integer not null default 1');
  if (!has('game_games', 'rating')) db.exec(`alter table game_games add column rating text not null default 'all'`);
  if (!has('game_users', 'birth')) db.exec('alter table game_users add column birth text');
  if (!has('game_games', 'screen_w')) db.exec('alter table game_games add column screen_w integer not null default 0');
  if (!has('game_games', 'online')) db.exec('alter table game_games add column online integer not null default 0');
  if (!has('game_games', 'screen_h')) db.exec('alter table game_games add column screen_h integer not null default 0');
  if (!has('game_users', 'hide_plays')) db.exec('alter table game_users add column hide_plays integer not null default 0');
  if (!has('game_users', 'bio')) db.exec(`alter table game_users add column bio text not null default ''`);
  if (!has('game_games', 'titles')) db.exec(`alter table game_games add column titles text not null default ''`);
  if (!has('game_games', 'blurbs')) db.exec(`alter table game_games add column blurbs text not null default ''`);
  if (!has('game_games', 'tags')) db.exec(`alter table game_games add column tags text not null default ''`);
  if (!has('game_users', 'markup_percent')) db.exec('alter table game_users add column markup_percent integer');
  if (!has('game_users', 'admin_level')) db.exec('alter table game_users add column admin_level text');
  if (!has('game_jobs', 'cost_micro')) db.exec('alter table game_jobs add column cost_micro integer not null default 0');
  for (const column of ['manual', 'about']) if (!has('game_games', column)) db.exec(`alter table game_games add column ${column} text not null default ''`);
  for (const column of ['manual_ok', 'about_ok']) if (!has('game_games', column)) db.exec(`alter table game_games add column ${column} integer not null default 0`);
  for (const column of ['can_upload', 'can_sell']) if (!has('game_users', column)) db.exec(`alter table game_users add column ${column} integer not null default 0`);
  if (!has('game_assets', 'source')) db.exec(`alter table game_assets add column source text not null default 'made'`);
  if (!has('game_runs', 'last_at')) db.exec('alter table game_runs add column last_at integer not null default 0');
  if (!has('game_games', 'gate')) db.exec(`alter table game_games add column gate text not null default 'weak'`);
  if (!has('game_jobs', 'progress')) db.exec(`alter table game_jobs add column progress text not null default ''`);
  return {
    all: async (sql, ...p) => db.prepare(sql).all(...p).map((r) => ({ ...r })) as never,
    get: async (sql, ...p) => { const r = db.prepare(sql).get(...p); return (r ? { ...r } : undefined) as never; },
    run: async (sql, ...p) => Number(db.prepare(sql).run(...p).changes),
  };
}
