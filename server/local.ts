// The local database: Node's built-in SQLite behind the Db interface.

import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import type { Db } from './db.ts';

/** Open (and create when missing) a local database file. ':memory:' gives a throwaway one. */
export function openLocal(file: string): Db {
  const db = new DatabaseSync(file);
  db.exec('pragma foreign_keys = on');
  db.exec(readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'));
  // Columns that came after the first databases were made: "create table if not exists" does not add them.
  const has = (table: string, column: string) => db.prepare(`pragma table_info(${table})`).all().some((c) => c.name === column);
  if (!has('games', 'players')) db.exec('alter table games add column players integer not null default 1');
  if (!has('games', 'rating')) db.exec(`alter table games add column rating text not null default 'all'`);
  if (!has('users', 'birth')) db.exec('alter table users add column birth text');
  if (!has('games', 'screen_w')) db.exec('alter table games add column screen_w integer not null default 0');
  if (!has('games', 'online')) db.exec('alter table games add column online integer not null default 0');
  if (!has('games', 'screen_h')) db.exec('alter table games add column screen_h integer not null default 0');
  if (!has('users', 'bio')) db.exec(`alter table users add column bio text not null default ''`);
  if (!has('games', 'tags')) db.exec(`alter table games add column tags text not null default ''`);
  if (!has('users', 'markup_percent')) db.exec('alter table users add column markup_percent integer');
  if (!has('users', 'admin_level')) db.exec('alter table users add column admin_level text');
  if (!has('jobs', 'cost_micro')) db.exec('alter table jobs add column cost_micro integer not null default 0');
  return {
    all: async (sql, ...p) => db.prepare(sql).all(...p).map((r) => ({ ...r })) as never,
    get: async (sql, ...p) => { const r = db.prepare(sql).get(...p); return (r ? { ...r } : undefined) as never; },
    run: async (sql, ...p) => Number(db.prepare(sql).run(...p).changes),
  };
}
