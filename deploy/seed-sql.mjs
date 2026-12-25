// Prints the first rows of the game database (our own launch games, no demo accounts) as SQL.
//
//   node seed-sql.mjs > seed.sql

import { seed } from '../server/first.ts';

const quote = (v) => (v === null ? 'null' : typeof v === 'number' ? String(v) : `'${v.replaceAll("'", "''")}'`);
await seed({
  run: async (sql, ...params) => { console.log(sql.replace(/\?/g, () => quote(params.shift())) + ';'); return 1; },
  get: async () => { throw new Error('the seed is not expected to read'); },
  all: async () => { throw new Error('the seed is not expected to read'); },
});
