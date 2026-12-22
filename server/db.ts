// The one database interface the service uses. It is async so that Cloudflare D1 can stand behind it
// in production; locally Node's built-in SQLite does (local.ts). This file has no Node imports,
// so the Cloudflare Worker can use it as it is.

export type Value = string | number | null;
export type Row = Record<string, Value>;

export interface Db {
  all<T = Row>(sql: string, ...params: Value[]): Promise<T[]>;
  get<T = Row>(sql: string, ...params: Value[]): Promise<T | undefined>;
  /** Returns the number of rows changed. */
  run(sql: string, ...params: Value[]): Promise<number>;
}
