// Entry of the website Worker: password gate, then the API, then the pages.
import { handle } from '../../../server/app';
import { supabaseAccounts } from '../../../server/accounts';
import { ACCOUNTS } from '../../../server/config';
import { stripePay } from '../../../server/stripe';
import { openD1 } from './d1';
import { gate, type GateEnv } from './gate';

interface Env extends GateEnv {
  ASSETS: Fetcher;
  DB: D1Database;
  /** Stripe's secret API key. Without it card payments are not open. */
  STRIPE_KEY?: string;
  /** The signing secret of the notice address /api/pay/notice. */
  STRIPE_NOTICE_SECRET?: string;
}

export default {
  async fetch(req, env) {
    const refused = await gate(req, env);
    if (refused) return refused;
    if (!new URL(req.url).pathname.startsWith('/api/')) return env.ASSETS.fetch(req);
    const { STRIPE_KEY: payKey, STRIPE_NOTICE_SECRET: noticeSecret } = env;
    return handle(req, {
      db: openD1(env.DB),
      // devLogin stays unset: signing in without a password must not exist in production.
      accounts: ACCOUNTS,
      verifyAccount: supabaseAccounts(ACCOUNTS.url, ACCOUNTS.key),
      country: (r) => (r.cf?.country as string | undefined) ?? null,
      pay: payKey ? stripePay(() => payKey, noticeSecret ? () => noticeSecret : undefined) : undefined,
    });
  },
} satisfies ExportedHandler<Env>;
