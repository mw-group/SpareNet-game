// The one database interface the service uses. It is async so that Cloudflare D1 can stand behind it
// in production; locally Node's built-in SQLite does.

import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';

export type Value = string | number | null;
export type Row = Record<string, Value>;

export interface Db {
  all<T = Row>(sql: string, ...params: Value[]): Promise<T[]>;
  get<T = Row>(sql: string, ...params: Value[]): Promise<T | undefined>;
  /** Returns the number of rows changed. */
  run(sql: string, ...params: Value[]): Promise<number>;
}

/** Open (and create when missing) a local database file. ':memory:' gives a throwaway one. */
export function openLocal(file: string): Db {
  const db = new DatabaseSync(file);
  db.exec('pragma foreign_keys = on');
  db.exec(readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'));
  return {
    all: async (sql, ...p) => db.prepare(sql).all(...p).map((r) => ({ ...r })) as never,
    get: async (sql, ...p) => { const r = db.prepare(sql).get(...p); return (r ? { ...r } : undefined) as never; },
    run: async (sql, ...p) => Number(db.prepare(sql).run(...p).changes),
  };
}
