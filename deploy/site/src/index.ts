// Entry of the website Worker: password gate, then the API, then the pages.
import { handle } from '../../../server/app';
import { supabaseAccounts } from '../../../server/accounts';
import { openD1 } from './d1';
import { gate, type GateEnv } from './gate';

interface Env extends GateEnv {
  ASSETS: Fetcher;
  DB: D1Database;
  PROJECTS: R2Bucket;
  BUILDS: R2Bucket;
  JOBS: Queue<{ game: string; version: string }>;
  MW_ACCOUNTS_URL: string;
  MW_ACCOUNTS_KEY: string;
}

export default {
  async fetch(req, env) {
    const refused = await gate(req, env);
    if (refused) return refused;
    if (!new URL(req.url).pathname.startsWith('/api/')) return env.ASSETS.fetch(req);
    return handle(req, {
      db: openD1(env.DB),
      // devLogin stays unset: signing in without a password must not exist in production.
      verifyAccount: env.MW_ACCOUNTS_URL && env.MW_ACCOUNTS_KEY ? supabaseAccounts(env.MW_ACCOUNTS_URL, env.MW_ACCOUNTS_KEY) : undefined,
      country: (r) => (r.cf?.country as string | undefined) ?? null,
    });
  },
} satisfies ExportedHandler<Env>;
