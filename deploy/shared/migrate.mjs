// Finds the columns that server/schema.sql has and an existing database does not: "create table if not
// exists" never changes a table that is already there. Only additions are handled; a renamed, removed or
// changed column needs a step written by hand.

import { DatabaseSync } from 'node:sqlite';

/** Asks an existing database for its tables and columns. Cloudflare's own tables may not be read. */
export const COLUMNS = `select m.name as t, c.name as c from sqlite_master m join pragma_table_info(m.name) c where m.type = 'table' and m.name not like 'sqlite_%' and m.name not like '\\_cf\\_%' escape '\\'`;

/** The statements that add what is missing. `there` are the rows COLUMNS gave; new tables are left to schema.sql. */
export function missingColumns(schema, there) {
  const db = new DatabaseSync(':memory:');
  db.exec(schema);
  const known = new Set(there.map((r) => `${r.t}.${r.c}`)), tables = new Set(there.map((r) => r.t));
  const out = [];
  for (const { name } of db.prepare(`select name from sqlite_master where type = 'table' and name not like 'sqlite_%'`).all()) {
    if (!tables.has(name)) continue;
    for (const c of db.prepare(`pragma table_info(${name})`).all()) {
      if (known.has(`${name}.${c.name}`)) continue;
      out.push(`alter table ${name} add column ${c.name} ${c.type}${c.notnull ? ' not null' : ''}${c.dflt_value === null ? '' : ` default ${c.dflt_value}`};`);
    }
  }
  return out;
}
