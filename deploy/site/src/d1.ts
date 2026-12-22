// Cloudflare D1 behind the database interface of server/db.ts.
import type { Db, Value } from '../../../server/db';

export function openD1(d1: D1Database): Db {
  const bind = (sql: string, params: Value[]) => d1.prepare(sql).bind(...params);
  return {
    all: async <T>(sql: string, ...p: Value[]) => (await bind(sql, p).all<T>()).results,
    get: async <T>(sql: string, ...p: Value[]) => (await bind(sql, p).first<T>()) ?? undefined,
    run: async (sql, ...p) => (await bind(sql, p).run()).meta.changes,
  };
}
