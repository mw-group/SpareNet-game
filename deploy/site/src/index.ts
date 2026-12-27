// Entry of the website Worker: password gate, then the API, then the pages.
import { studioFrom } from '../../../gen/api';
import { handle } from '../../../server/app';
import { supabaseAccounts } from '../../../server/accounts';
import { ACCOUNTS } from '../../../server/config';
import { stripePay } from '../../../server/stripe';
import { livekitCalls } from '../../../server/call';
import { firebaseNotices } from '../../../server/push';
import { openD1 } from '../../shared/d1';
import { fileStore } from '../../shared/store';
import { gate, type GateEnv } from './gate';

interface Env extends GateEnv {
  ASSETS: Fetcher;
  DB: D1Database;
  /** What the generation keeps for each studio game: studio/<game>/<path>. */
  PROJECTS: R2Bucket;
  /** The generation service (builder/src/index.ts, class Wake). */
  BUILDER: { wake(): Promise<void> };
  /** Stripe's secret API key. Without it card payments are not open. */
  STRIPE_KEY?: string;
  /** The signing secret of the notice address /api/pay/notice. */
  STRIPE_NOTICE_SECRET?: string;
  /** The call server for voice and video between friends: its address and its key. Without all three calls are not open. */
  LIVEKIT_URL?: string;
  LIVEKIT_API_KEY?: string;
  LIVEKIT_API_SECRET?: string;
  /** The service account key of the Firebase project, the whole JSON file. Without it notices to the app are not open. */
  FIREBASE_SERVICE_KEY?: string;
}

export default {
  async fetch(req, env, ctx) {
    // Notices of the payment service come from its servers, which know no password. This one address is let past
    // the site's password; the server believes a notice only with the service's signature (server/app.ts).
    const { pathname } = new URL(req.url);
    const notice = req.method === 'POST' && pathname === '/api/pay/notice';
    // Google reads this file to confirm whose site this is. It holds nothing but the public publisher id.
    const owner = req.method === 'GET' && pathname === '/ads.txt';
    const refused = notice || owner ? null : await gate(req, env);
    if (refused) return refused;
    if (!pathname.startsWith('/api/')) return env.ASSETS.fetch(req);
    const { STRIPE_KEY: payKey, STRIPE_NOTICE_SECRET: noticeSecret, LIVEKIT_URL: callUrl, LIVEKIT_API_KEY: callKey, LIVEKIT_API_SECRET: callSecret, FIREBASE_SERVICE_KEY: phoneKey } = env;
    return handle(req, {
      db: openD1(env.DB),
      // devLogin stays unset: signing in without a password must not exist in production.
      accounts: ACCOUNTS,
      verifyAccount: supabaseAccounts(ACCOUNTS.url, ACCOUNTS.key),
      country: (r) => (r.cf?.country as string | undefined) ?? null,
      ...studioFrom(fileStore(env.PROJECTS)),
      // A lost call does no harm: the service looks for waiting jobs by itself every five minutes.
      wake: () => ctx.waitUntil(env.BUILDER.wake().catch((e) => console.error('the generation service was not woken:', e))),
      pay: payKey ? stripePay(() => payKey, noticeSecret ? () => noticeSecret : undefined) : undefined,
      calls: callUrl && callKey && callSecret ? livekitCalls(() => ({ url: callUrl, key: callKey, secret: callSecret })) : undefined,
      notices: phoneKey ? firebaseNotices(() => JSON.parse(phoneKey)) : undefined,
    });
  },
} satisfies ExportedHandler<Env>;
