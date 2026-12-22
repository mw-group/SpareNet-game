// node --test server/test.ts
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handle, INVITE_CREDIT_MICRO, type Deps } from './app.ts';
import { supabaseAccounts } from './accounts.ts';
import { openLocal } from './local.ts';
import { seed } from './seed.ts';

async function world(extra: Partial<Deps> = {}) {
  const db = openLocal(':memory:');
  await seed(db, { demo: true });
  const deps: Deps = { db, devLogin: true, ...extra };
  const call = async (method: string, path: string, body?: unknown, cookie?: string, headers: Record<string, string> = {}) => {
    const res = await handle(new Request('http://site.test' + path, {
      method, body: body === undefined ? undefined : JSON.stringify(body),
      headers: { ...(body === undefined ? {} : { 'content-type': 'application/json' }), ...(cookie ? { cookie } : {}), ...headers },
    }), deps);
    return { status: res.status, body: (await res.json()) as any, cookie: (res.headers.get('set-cookie') ?? '').split(';')[0] };
  };
  const login = async (email: string) => (await call('POST', '/api/auth/dev-login', { email })).cookie;
  return { db, call, login };
}

test('seed lists only real games, with no invented numbers', async () => {
  const { call } = await world();
  const r = await call('GET', '/api/games');
  assert.deepEqual(r.body.games.map((g: any) => g.id).sort(), ['hyakki', 'kitsunebi', 'meteor', 'midnight-yatai']);
  for (const g of r.body.games) { assert.equal(g.plays, 0); assert.equal(g.likes, 0); }
});

test('filters: category, search, featured', async () => {
  const { call } = await world();
  assert.equal((await call('GET', '/api/games?category=action')).body.games.length, 1);
  assert.equal((await call('GET', '/api/games?q=meteors')).body.games[0].id, 'meteor');
  assert.equal((await call('GET', '/api/games?q=%25')).body.games.length, 0);
  assert.equal((await call('GET', '/api/games?featured=1')).body.games.length, 4);
  assert.equal((await call('GET', '/api/games/nope')).status, 404);
});

test('sign in, me, sign out', async () => {
  const { call, login } = await world();
  assert.equal((await call('GET', '/api/me')).body.user, null);
  const c = await login('player@dev.local');
  assert.match(c, /^mw_session=[0-9a-f]{64}$/);
  assert.equal((await call('GET', '/api/me', undefined, c)).body.user.role, 'player');
  await call('POST', '/api/auth/logout', {}, c);
  assert.equal((await call('GET', '/api/me', undefined, c)).body.user, null);
});

test('dev login is off unless switched on', async () => {
  const { call } = await world({ devLogin: false });
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'admin@dev.local' })).status, 404);
});

test('a write from another site is refused', async () => {
  const { call, login } = await world();
  const c = await login('player@dev.local');
  assert.equal((await call('POST', '/api/games/meteor/like', {}, c, { origin: 'https://evil.example' })).status, 403);
  assert.equal((await call('POST', '/api/games/meteor/like', {}, c, { origin: 'http://site.test' })).status, 200);
});

test('play count, like, favorite, score and rank', async () => {
  const { call, login } = await world();
  assert.equal((await call('POST', '/api/games/meteor/play', {})).status, 200);
  assert.equal((await call('POST', '/api/games/meteor/like', {})).status, 401);
  const c = await login('player@dev.local');
  assert.equal((await call('POST', '/api/games/meteor/like', {}, c)).body.likes, 1);
  assert.equal((await call('POST', '/api/games/meteor/like', {}, c)).body.likes, 1);
  await call('POST', '/api/games/meteor/favorite', {}, c);
  const g = (await call('GET', '/api/games/meteor', undefined, c)).body.game;
  assert.deepEqual([g.plays, g.likes, g.liked, g.favorite], [1, 1, true, true]);
  assert.equal((await call('GET', '/api/favorites', undefined, c)).body.games.length, 1);
  assert.equal((await call('DELETE', '/api/games/meteor/like', undefined, c)).body.likes, 0);

  assert.equal((await call('POST', '/api/games/meteor/score', { score: 120 }, c)).body.best, 120);
  assert.equal((await call('POST', '/api/games/meteor/score', { score: 80 }, c)).body.best, 120);
  assert.equal((await call('POST', '/api/games/meteor/score', { score: -5 }, c)).status, 400);
  assert.equal((await call('POST', '/api/games/meteor/score', { score: 'x' }, c)).status, 400);
  const c2 = await login('nova@dev.local');
  await call('POST', '/api/games/meteor/score', { score: 300 }, c2);
  assert.deepEqual((await call('GET', '/api/games/meteor/rank')).body.rank.map((r: any) => [r.name, r.score]), [['nova', 300], ['player', 120]]);
});

test('invitation: one use, makes a creator, grants 50 dollars', async () => {
  const { call, login } = await world();
  const admin = await login('admin@dev.local');
  const player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/admin/invites', {}, player)).status, 403);
  assert.equal((await call('GET', '/api/studio/games', undefined, player)).status, 403);
  const code = (await call('POST', '/api/admin/invites', {}, admin)).body.code;
  const r = await call('POST', '/api/invites/redeem', { code }, player);
  assert.equal(r.body.creditMicro, INVITE_CREDIT_MICRO);
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.role, 'creator');
  assert.equal((await call('POST', '/api/invites/redeem', { code }, player)).status, 400);
  const other = await login('someone@dev.local');
  assert.equal((await call('POST', '/api/invites/redeem', { code }, other)).status, 400);
  // An invitation bound to an address works for that address only.
  const bound = (await call('POST', '/api/admin/invites', { email: 'friend@dev.local' }, admin)).body.code;
  assert.equal((await call('POST', '/api/invites/redeem', { code: bound }, other)).status, 400);
  assert.equal((await call('POST', '/api/invites/redeem', { code: bound }, await login('friend@dev.local'))).status, 200);
});

test('studio: idea to draft, review, listing, recommending, taking down', async () => {
  const { db, call, login } = await world();
  const nova = await login('nova@dev.local');
  const admin = await login('admin@dev.local');
  assert.equal((await call('POST', '/api/studio/games', { idea: 'x' }, nova)).status, 400);
  const made = await call('POST', '/api/studio/games', { idea: 'A cat jumps over rooftops at night.', category: 'platformer' }, nova);
  assert.equal(made.status, 201);
  const id = made.body.id;
  assert.equal((await call('GET', `/api/studio/jobs/${made.body.job}`, undefined, nova)).body.job.status, 'queued');
  // A draft is invisible to everyone but its owner and the company.
  assert.equal((await call('GET', `/api/games/${id}`)).status, 404);
  assert.equal((await call('GET', `/api/games/${id}`, undefined, nova)).status, 200);
  assert.equal((await call('GET', '/api/games')).body.games.length, 4);
  // Not built yet, so it cannot be sent to review.
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 400);
  await db.run(`update games set playable = 1 where id = ?`, id);
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 200);
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 400);

  assert.equal((await call('GET', '/api/admin/games?status=review', undefined, admin)).body.games.length, 1);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'approve' }, nova)).status, 403);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'reject' }, admin)).status, 400);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'reject', note: 'Shows a real brand logo.' }, admin)).status, 200);
  assert.equal((await call('GET', `/api/games/${id}`, undefined, nova)).body.game.reviewNote, 'Shows a real brand logo.');
  await call('POST', `/api/studio/games/${id}/submit`, {}, nova);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'approve' }, admin)).status, 200);
  assert.equal((await call('GET', '/api/games')).body.games.length, 5);

  assert.equal((await call('POST', `/api/admin/games/${id}/featured`, { on: true }, admin)).status, 200);
  assert.equal((await call('GET', '/api/games?featured=1')).body.games.length, 5);
  assert.equal((await call('POST', `/api/admin/games/${id}/status`, { status: 'unlisted' }, admin)).status, 200);
  assert.equal((await call('GET', `/api/games/${id}`)).status, 404);
  assert.equal((await call('POST', `/api/admin/games/${id}/featured`, { on: true }, admin)).status, 400);
  assert.equal((await call('POST', `/api/admin/games/${id}/status`, { status: 'listed' }, admin)).status, 200);
  assert.equal((await call('GET', `/api/games/${id}`)).body.game.featured, false);
  assert.equal((await call('POST', `/api/studio/games/${id}/unlist`, {}, nova)).status, 200);

  // Recommended games keep the order the company gives them.
  assert.equal((await call('POST', '/api/admin/featured', { ids: ['hyakki', 'meteor', 'nope'] }, admin)).body.count, 2);
  assert.deepEqual((await call('GET', '/api/games?featured=1')).body.games.map((g: any) => g.id), ['hyakki', 'meteor']);
  await call('POST', '/api/admin/games/hyakki/featured', { on: false }, admin);
  await call('POST', '/api/admin/games/hyakki/featured', { on: true }, admin);
  assert.deepEqual((await call('GET', '/api/games?featured=1')).body.games.map((g: any) => g.id), ['meteor', 'hyakki']);

  // A change request makes the next version and queues a job.
  const edit = await call('POST', `/api/studio/games/${id}/edit`, { ask: 'Make the cat faster.' }, nova);
  assert.deepEqual([edit.status, edit.body.version], [201, 2]);
  const hist = (await call('GET', `/api/studio/games/${id}/versions`, undefined, nova)).body;
  assert.deepEqual([hist.versions.length, hist.job.kind, hist.job.status], [2, 'edit', 'queued']);
  assert.equal((await call('GET', `/api/studio/games/${id}/versions`, undefined, admin)).status, 404);

  const o = (await call('GET', '/api/admin/overview', undefined, admin)).body;
  assert.deepEqual([o.review, o.listed], [0, 4]);
  const cr = (await call('GET', '/api/admin/creators', undefined, admin)).body.creators.find((c: any) => c.name === 'nova');
  assert.deepEqual([cr.games, cr.credit_micro], [1, INVITE_CREDIT_MICRO]);
  assert.equal((await call('GET', '/api/studio/credit', undefined, nova)).body.balanceMicro, INVITE_CREDIT_MICRO);
});

test('no credit, no new game', async () => {
  const { db, call, login } = await world();
  const nova = await login('nova@dev.local');
  await db.run(`insert into credit_ledger(user_id, delta_micro, reason, at) values ('dev-nova', ?, 'generate', '2026-01-01')`, -INVITE_CREDIT_MICRO);
  assert.equal((await call('POST', '/api/studio/games', { idea: 'A cat jumps over rooftops.' }, nova)).status, 402);
});

test('sign-up is closed in blocked regions, playing is not', async () => {
  const { call } = await world({ country: () => 'CN' });
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'new@dev.local' })).status, 403);
  assert.equal((await call('GET', '/api/games')).status, 200);
  assert.equal((await call('POST', '/api/games/meteor/play', {})).status, 200);
  // An account that already exists can still sign in.
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'player@dev.local' })).status, 200);
});

test('the company can suspend and restore a creator', async () => {
  const { call, login } = await world();
  const admin = await login('admin@dev.local');
  const nova = await login('nova@dev.local');
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/suspend', { on: true }, nova)).status, 403);
  assert.equal((await call('POST', '/api/admin/creators/dev-admin/suspend', { on: true }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/suspend', { on: true }, admin)).status, 200);
  assert.equal((await call('GET', '/api/studio/games', undefined, nova)).status, 401);
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'nova@dev.local' })).status, 403);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/suspend', { on: false }, admin)).status, 200);
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'nova@dev.local' })).status, 200);
});

test('a suspended user loses the session', async () => {
  const { db, call, login } = await world();
  const c = await login('player@dev.local');
  await db.run(`update users set banned_at = '2026-01-01' where id = 'dev-player'`);
  assert.equal((await call('GET', '/api/me', undefined, c)).body.user, null);
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'player@dev.local' })).status, 403);
});

test('account system sign-in: good token, bad token, suspended profile', async () => {
  const fake = (banned: boolean) => (async (input: string | URL | Request, init?: RequestInit) => {
    const url = String(input);
    const auth = new Headers(init?.headers).get('authorization');
    if (url.endsWith('/auth/v1/user')) return auth === 'Bearer good' ? Response.json({ id: 'u-1', email: 'a@b.co', user_metadata: {} }) : new Response('{}', { status: 401 });
    return Response.json([{ display_name: 'Aki', banned_at: banned ? '2026-01-01' : null }]);
  }) as typeof fetch;
  const { call } = await world({ devLogin: false, verifyAccount: supabaseAccounts('https://x.test', 'k', fake(false)) });
  assert.equal((await call('POST', '/api/auth/session', { token: 'bad' })).status, 401);
  const ok = await call('POST', '/api/auth/session', { token: 'good' });
  assert.equal(ok.status, 200);
  assert.equal((await call('GET', '/api/me', undefined, ok.cookie)).body.user.name, 'Aki');
  const { call: call2 } = await world({ devLogin: false, verifyAccount: supabaseAccounts('https://x.test', 'k', fake(true)) });
  assert.equal((await call2('POST', '/api/auth/session', { token: 'good' })).status, 401);
});
