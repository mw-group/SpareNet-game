// node --test server/test.ts
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handle, INVITE_CREDIT_MICRO, logPrompt, type Deps } from './app.ts';
import { supabaseAccounts } from './accounts.ts';
import { TERMS_VERSION } from './config.ts';
import { openLocal } from './local.ts';
import { firstGames, seed } from './first.ts';
import { fakePay, noticeSignature, stripePay } from './stripe.ts';
import { fakeNotices, firebaseNotices } from './push.ts';
import { CALL_MAX_PEOPLE, CALL_MAX_ROOMS, fakeCalls, livekitCalls, sign } from './call.ts';

async function world(extra: Partial<Deps> = {}) {
  // A test that looks at the same site again later hands in the database of the first look.
  const db = extra.db ?? openLocal(':memory:');
  if (!extra.db) await seed(db, { demo: true });
  const deps: Deps = { devLogin: true, ...extra, db };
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

test('the first rows list only the games of games.json, with no invented numbers', async () => {
  const { call } = await world();
  const r = await call('GET', '/api/games');
  assert.deepEqual(r.body.games.map((g: any) => g.id).sort(), firstGames().map((g) => g.id).sort());
  for (const g of r.body.games) { assert.equal(g.plays, 0); assert.equal(g.likes, 0); }
});

test('the database is where a game is described: a start never overwrites a row, and only fills texts it lacks', async () => {
  const { db } = await world();
  await db.run(`update game_games set title = 'New name', blurb = 'New text', cover_a = '#000000', minutes = 99, plays = 7, featured = 5, titles = '', about = '' where id = 'meteor'`);
  await db.run(`update game_games set titles = '{"ja":"手で書いた"}' where id = 'hyakki'`);
  const games = firstGames().map((g) => (g.id === 'meteor' || g.id === 'hyakki' ? { ...g, title: { ...g.title, ja: 'ファイルの名前' }, about: { en: 'About it.' } } : g));
  await seed(db, { demo: true, games });
  const after = (await db.get(`select title, blurb, cover_a, minutes, plays, featured, titles, about from game_games where id = 'meteor'`)) as any;
  assert.deepEqual([after.title, after.blurb, after.cover_a, after.minutes, after.plays, after.featured], ['New name', 'New text', '#000000', 99, 7, 5]);
  // The file's own titles in other languages come along; what matters is that the empty text was filled from the file.
  assert.equal(JSON.parse(after.titles).ja, 'ファイルの名前');
  assert.equal(after.about, '{"en":"About it."}');
  assert.equal(((await db.get(`select titles from game_games where id = 'hyakki'`)) as any).titles, '{"ja":"手で書いた"}');
});

test('names of games come in the language the reader chose, and staff write them', async () => {
  const { call, login } = await world();
  const admin = await login('admin@dev.local'), player = await login('player@dev.local');
  const texts = { title: { en: 'Star Catcher', ja: 'ほしあつめ', zh: '' }, blurb: { en: 'Catch stars.', ja: '星をあつめよう。', zh: '接住星星。' } };
  assert.equal((await call('POST', '/api/admin/games/meteor/texts', texts, player)).status, 403);
  assert.equal((await call('POST', '/api/admin/games/meteor/texts', { ...texts, title: { ja: 'x' } }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/games/meteor/texts', texts, admin)).status, 200);
  const one = async (lang?: string) => (await call('GET', '/api/games/meteor', undefined, undefined, lang ? { 'x-lang': lang } : {})).body.game;
  assert.deepEqual([(await one()).title, (await one()).blurb], ['Star Catcher', 'Catch stars.']);
  assert.deepEqual([(await one('ja')).title, (await one('ja')).blurb], ['ほしあつめ', '星をあつめよう。']);
  // A language without its own title falls back to the English one, each text by itself.
  assert.deepEqual([(await one('zh')).title, (await one('zh')).blurb], ['Star Catcher', '接住星星。']);
  assert.equal((await one('xx')).title, 'Star Catcher');
  const list = (await call('GET', '/api/games?q=' + encodeURIComponent('ほしあつめ'), undefined, undefined, { 'x-lang': 'ja' })).body.games;
  assert.deepEqual(list.map((g: any) => [g.id, g.title]), [['meteor', 'ほしあつめ']]);
  const row = (await call('GET', '/api/admin/games', undefined, admin)).body.games.find((g: any) => g.id === 'meteor');
  assert.deepEqual(row.texts, texts);
});

test('filters: category, search, featured', async () => {
  const { call } = await world();
  assert.equal((await call('GET', '/api/games?category=action')).body.games.length, 3);
  assert.equal((await call('GET', '/api/games?q=falling%20stars')).body.games[0].id, 'meteor');
  assert.equal((await call('GET', '/api/games?q=%25')).body.games.length, 0);
  assert.equal((await call('GET', '/api/games?featured=1')).body.games.length, firstGames().length);
  assert.equal((await call('GET', '/api/games/nope')).status, 404);
});

test('on https the session cookie is bound to the host; a plain-named one is not taken', async () => {
  const { db } = await world();
  const ask = (method: string, path: string, cookie?: string, body?: unknown) => handle(new Request('https://site.test' + path, { method, body: body === undefined ? undefined : JSON.stringify(body), headers: { 'content-type': 'application/json', ...(cookie ? { cookie } : {}) } }), { devLogin: true, db });
  const set = (await ask('POST', '/api/auth/dev-login', undefined, { email: 'player@dev.local' })).headers.get('set-cookie') ?? '';
  assert.match(set, /^__Host-mw_session=[0-9a-f]{64}; Path=\/; HttpOnly; SameSite=Lax; Max-Age=\d+; Secure$/);
  const token = set.split(';')[0].split('=')[1];
  assert.equal(((await (await ask('GET', '/api/me', `__Host-mw_session=${token}`)).json()) as any).user.role, 'player');
  // What a page on a sister address could plant for the whole domain.
  assert.equal(((await (await ask('GET', '/api/me', `mw_session=${token}`)).json()) as any).user, null);
  const out = (await ask('POST', '/api/auth/logout', `__Host-mw_session=${token}`, {})).headers.get('set-cookie') ?? '';
  assert.match(out, /^__Host-mw_session=; Path=\/; HttpOnly; SameSite=Lax; Max-Age=0; Secure$/);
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

test('history: what a player played, newest first, and forgetting it', async () => {
  const { call, login } = await world();
  const c = await login('player@dev.local');
  assert.equal((await call('GET', '/api/history')).status, 401);
  assert.deepEqual((await call('GET', '/api/history', undefined, c)).body.games, []);
  await call('POST', '/api/games/meteor/play', {}, c);
  await call('POST', '/api/games/hyakki/play', {}, c);
  await new Promise((r) => setTimeout(r, 5));
  await call('POST', '/api/games/meteor/play', {}, c);
  await call('POST', '/api/games/meteor/play', {});
  await call('POST', '/api/games/meteor/score', { score: 120 }, c);
  const h = (await call('GET', '/api/history', undefined, c)).body.games;
  assert.deepEqual(h.map((g: any) => [g.id, g.timesPlayed, g.best]), [['meteor', 2, 120], ['hyakki', 1, null]]);
  assert.ok(h[0].lastPlayed >= h[1].lastPlayed);
  // Another player sees none of it.
  assert.deepEqual((await call('GET', '/api/history', undefined, await login('nova@dev.local'))).body.games, []);
  assert.equal((await call('DELETE', '/api/history/hyakki', undefined, c)).body.removed, 1);
  assert.deepEqual((await call('GET', '/api/history', undefined, c)).body.games.map((g: any) => g.id), ['meteor']);
  assert.equal((await call('DELETE', '/api/history', undefined, c)).body.removed, 2);
  assert.deepEqual((await call('GET', '/api/history', undefined, c)).body.games, []);
  // The game's own count is untouched by forgetting.
  assert.equal((await call('GET', '/api/games/meteor')).body.game.plays, 3);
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

test('vouchers: made by staff, one use each, add credit without making a creator, can expire or be cancelled', async () => {
  let at = Date.parse('2026-12-01T00:00:00Z');
  const { call, login } = await world({ now: () => new Date(at) });
  const admin = await login('admin@dev.local');
  const player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/admin/vouchers', { amountUsd: 5 }, player)).status, 403);
  assert.equal((await call('POST', '/api/admin/vouchers', { amountUsd: 0 }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/vouchers', { amountUsd: 5, count: 101 }, admin)).status, 400);
  const made = await call('POST', '/api/admin/vouchers', { amountUsd: 5, count: 3, days: 7, note: 'test round' }, admin);
  assert.equal(made.status, 201);
  const [a, b, c] = made.body.codes as string[];
  assert.match(a, /^[A-Z0-9]{4}(-[A-Z0-9]{4}){3}$/);
  assert.equal(new Set(made.body.codes).size, 3);
  // Small letters and spaces around the code are fine; the staff account can use one too.
  const r = await call('POST', '/api/vouchers/redeem', { code: ` ${a.toLowerCase()} ` }, admin);
  assert.equal(r.body.addedMicro, 5_000_000);
  assert.equal(r.body.creditMicro, 5_000_000);
  assert.equal((await call('POST', '/api/vouchers/redeem', { code: a }, player)).status, 400);
  // A player gets the credit but stays a player: creating is by invitation.
  assert.equal((await call('POST', '/api/vouchers/redeem', { code: b }, player)).status, 200);
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.role, 'player');
  assert.equal((await call('POST', '/api/vouchers/redeem', { code: 'NOPE-NOPE-NOPE-NOPE' }, player)).status, 400);
  assert.equal((await call('POST', '/api/vouchers/redeem', { code: c }, undefined)).status, 401);
  // After its last day a voucher is worth nothing.
  at += 8 * 86_400_000;
  const late = await call('POST', '/api/vouchers/redeem', { code: c }, player);
  assert.equal(late.status, 400);
  assert.equal(late.body.error, 'voucher_expired');
  // A cancelled voucher cannot be used; a used one cannot be cancelled.
  const d = (await call('POST', '/api/admin/vouchers', { amountUsd: 1.5 }, admin)).body.codes[0];
  assert.equal((await call('POST', `/api/admin/vouchers/${d}/void`, {}, admin)).status, 200);
  assert.equal((await call('POST', '/api/vouchers/redeem', { code: d }, player)).status, 400);
  assert.equal((await call('POST', `/api/admin/vouchers/${a}/void`, {}, admin)).status, 400);
  const list = (await call('GET', '/api/admin/vouchers', undefined, admin)).body.vouchers as { code: string; used_email: string | null; void_at: string | null; note: string | null }[];
  assert.equal(list.length, 4);
  assert.equal(list.find((v) => v.code === a)!.used_email, 'admin@dev.local');
  assert.equal(list.find((v) => v.code === b)!.note, 'test round');
  assert.ok(list.find((v) => v.code === d)!.void_at);
});

test('studio: idea to draft, review, listing, recommending, taking down', async () => {
  const { db, call, login } = await world();
  const nova = await login('nova@dev.local');
  const admin = await login('admin@dev.local');
  assert.equal((await call('POST', '/api/studio/games', { idea: 'x' }, nova)).status, 400);
  const made = await call('POST', '/api/studio/games', { idea: 'A cat jumps over rooftops at night.', category: 'runner' }, nova);
  assert.equal(made.status, 201);
  const id = made.body.id;
  assert.equal((await call('GET', `/api/studio/jobs/${made.body.job}`, undefined, nova)).body.job.status, 'queued');
  // A draft is invisible to everyone but its owner and the company.
  assert.equal((await call('GET', `/api/games/${id}`)).status, 404);
  assert.equal((await call('GET', `/api/games/${id}`, undefined, nova)).status, 200);
  assert.equal((await call('GET', '/api/games')).body.games.length, firstGames().length);
  // Not built yet, so it cannot be sent to review.
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 400);
  await db.run(`update game_games set playable = 1 where id = ?`, id);
  // Nor without a manual and a description that the creator wrote and confirmed.
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).body.error, 'texts_unconfirmed');
  assert.equal((await call('POST', `/api/studio/games/${id}/texts`, { which: 'manual', value: { en: { goal: 'Reach the last roof.', steps: ['Jump from roof to roof.'] } }, confirm: true }, nova)).status, 200);
  assert.equal((await call('POST', `/api/studio/games/${id}/texts`, { which: 'about', value: { en: 'A cat runs over the roofs of a sleeping town.' }, confirm: true }, nova)).status, 200);
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 200);
  assert.equal((await call('POST', `/api/studio/games/${id}/submit`, {}, nova)).status, 400);

  assert.equal((await call('GET', '/api/admin/games?status=review', undefined, admin)).body.games.length, 1);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'approve' }, nova)).status, 403);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'reject' }, admin)).status, 400);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'reject', note: 'Shows a real brand logo.' }, admin)).status, 200);
  assert.equal((await call('GET', `/api/games/${id}`, undefined, nova)).body.game.reviewNote, 'Shows a real brand logo.');
  await call('POST', `/api/studio/games/${id}/submit`, {}, nova);
  assert.equal((await call('POST', `/api/admin/games/${id}/review`, { verdict: 'approve' }, admin)).status, 200);
  assert.equal((await call('GET', '/api/games')).body.games.length, firstGames().length + 1);

  assert.equal((await call('POST', `/api/admin/games/${id}/featured`, { on: true }, admin)).status, 200);
  assert.equal((await call('GET', '/api/games?featured=1')).body.games.length, firstGames().length + 1);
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
  assert.equal((await call('GET', `/api/studio/games/${id}/versions`, undefined, admin)).status, 403);

  // Every prompt of the project is kept for the company: the creator's words, and what the pipeline sends to a model.
  await logPrompt(db, { gameId: id, userId: String((await db.get(`select owner_id from game_games where id = ?`, id))!.owner_id), version: 2, source: 'pipeline', step: 'planner', model: 'test-model', body: 'x'.repeat(100_050) });
  assert.equal((await call('GET', '/api/admin/prompts', undefined, nova)).status, 403);
  const kept = (await call('GET', `/api/admin/prompts?game=${id}`, undefined, admin)).body;
  assert.deepEqual(kept.prompts.map((p: any) => [p.source, p.step, p.version]), [['pipeline', 'planner', 2], ['creator', 'edit', 2], ['creator', 'idea', 1]]);
  assert.equal(kept.prompts[1].head, 'Make the cat faster.');
  assert.equal(kept.prompts[0].head.length, 240);
  assert.equal((await call('GET', '/api/admin/prompts?q=faster+nova', undefined, admin)).body.prompts.length, 1);
  assert.equal((await call('GET', '/api/admin/prompts?source=pipeline', undefined, admin)).body.prompts.length, 1);
  const whole = (await call('GET', `/api/admin/prompts/${kept.prompts[0].id}`, undefined, admin)).body.prompt;
  assert.match(whole.body, /\[cut: 100050 characters in all\]$/);
  assert.equal((await call('POST', `/api/admin/prompts/${kept.prompts[1].id}/mark`, { mark: 'flagged', note: 'Asks for a copy of a known game.' }, admin)).status, 200);
  const flagged = (await call('GET', '/api/admin/prompts?mark=flagged', undefined, admin)).body;
  assert.deepEqual([flagged.prompts.length, flagged.prompts[0].note, flagged.flagged, flagged.total], [1, 'Asks for a copy of a known game.', 1, 3]);
  assert.equal((await call('GET', '/api/admin/prompts?mark=open', undefined, admin)).body.prompts.length, 2);

  const o = (await call('GET', '/api/admin/overview', undefined, admin)).body;
  assert.deepEqual([o.review, o.listed], [0, firstGames().length]);
  const cr = (await call('GET', '/api/admin/creators', undefined, admin)).body.creators.find((c: any) => c.name === 'nova');
  assert.deepEqual([cr.games, cr.credit_micro], [1, INVITE_CREDIT_MICRO]);
  assert.equal((await call('GET', '/api/studio/credit', undefined, nova)).body.balanceMicro, INVITE_CREDIT_MICRO);
});

test('no credit, no new game', async () => {
  const { db, call, login } = await world();
  const nova = await login('nova@dev.local');
  await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, at) values ('dev-nova', ?, 'generate', '2026-01-01')`, -INVITE_CREDIT_MICRO);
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
  await db.run(`update game_users set banned_at = '2026-01-01' where id = 'dev-player'`);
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
  const ok = await call('POST', '/api/auth/session', { token: 'good', agreed: TERMS_VERSION });
  assert.equal(ok.status, 200);
  assert.equal((await call('GET', '/api/me', undefined, ok.cookie)).body.user.name, 'Aki');
  const { call: call2 } = await world({ devLogin: false, verifyAccount: supabaseAccounts('https://x.test', 'k', fake(true)) });
  assert.equal((await call2('POST', '/api/auth/session', { token: 'good' })).status, 401);
});

test('rate limits: per caller, per window, and only when the caller is known', async () => {
  let at = Date.parse('2026-12-01T00:00:10Z');
  const { call, login } = await world({ now: () => new Date(at), verifyAccount: async () => null });
  const from = (ip: string) => ({ 'cf-connecting-ip': ip });
  for (let i = 0; i < 10; i++) assert.equal((await call('POST', '/api/auth/session', { token: 'x' }, undefined, from('1.1.1.1'))).status, 401);
  assert.equal((await call('POST', '/api/auth/session', { token: 'x' }, undefined, from('1.1.1.1'))).status, 429);
  // Another address is not affected, and the next minute starts clean.
  assert.equal((await call('POST', '/api/auth/session', { token: 'x' }, undefined, from('2.2.2.2'))).status, 401);
  at += 60_000;
  assert.equal((await call('POST', '/api/auth/session', { token: 'x' }, undefined, from('1.1.1.1'))).status, 401);
  // Signed-in callers are counted by account: 120 writes a minute.
  const c = await login('player@dev.local');
  for (let i = 0; i < 120; i++) assert.equal((await call('POST', '/api/games/meteor/play', {}, c)).status, 200);
  assert.equal((await call('POST', '/api/games/meteor/play', {}, c)).status, 429);
  assert.equal((await call('GET', '/api/games', undefined, c)).status, 200);
});

test('settings: defaults, validation, saving, and the invite credit follows', async () => {
  const { call, login } = await world();
  const admin = await login('admin@dev.local');
  assert.equal((await call('GET', '/api/admin/settings', undefined, await login('player@dev.local'))).status, 403);
  const first = (await call('GET', '/api/admin/settings', undefined, admin)).body.settings;
  assert.equal(first.find((s: any) => s.key === 'invite_credit_usd').value, '50');
  assert.equal((await call('POST', '/api/admin/settings', { values: { nope: '1' } }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/settings', { values: { model_code: 'claude-opus-5-6', markup_percent: 'lots' } }, admin)).status, 400);
  // The bad form above saved nothing.
  assert.equal((await call('GET', '/api/admin/settings', undefined, admin)).body.settings.find((s: any) => s.key === 'model_code').value, 'claude-opus-5-5');
  assert.equal((await call('POST', '/api/admin/settings', { values: { model_code: 'claude-opus-5-6', invite_credit_usd: '20' } }, admin)).status, 200);
  const now = (await call('GET', '/api/admin/settings', undefined, admin)).body.settings;
  assert.equal(now.find((s: any) => s.key === 'model_code').value, 'claude-opus-5-6');
  const code = (await call('POST', '/api/admin/invites', {}, admin)).body.code;
  const r = await call('POST', '/api/invites/redeem', { code }, await login('player@dev.local'));
  assert.equal(r.body.creditMicro, 20_000_000);
});

test('log and usage: staff actions are kept, spending is summed', async () => {
  const { db, call, login } = await world();
  const admin = await login('admin@dev.local');
  await call('POST', '/api/admin/games/meteor/status', { status: 'unlisted' }, admin);
  await call('POST', '/api/admin/creators/dev-nova/suspend', { on: true }, admin);
  await call('POST', '/api/admin/settings', { values: { markup_percent: '20' } }, admin);
  const log = (await call('GET', '/api/admin/log', undefined, admin)).body.log;
  assert.deepEqual(log.map((l: any) => [l.action, l.target]).slice(0, 3), [['setting', 'markup_percent'], ['suspend', 'dev-nova'], ['unlist', 'meteor']]);
  assert.equal(log[0].by_email, 'admin@dev.local');
  const at = new Date().toISOString();
  await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, at) values ('dev-nova', -1500000, 'generate', ?)`, at);
  await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, at) values ('dev-nova', -40000, 'build', ?)`, at);
  const u = (await call('GET', '/api/admin/usage', undefined, admin)).body;
  assert.deepEqual(u.spent.map((s: any) => [s.reason, s.micro]), [['generate', 1500000], ['build', 40000]]);
  assert.equal(u.top[0].micro, 1540000);
  assert.equal((await call('GET', '/api/admin/usage', undefined, await login('player@dev.local'))).status, 403);
});

test('comments: wait for review, then show; the writer sees their own', async () => {
  const { call, login } = await world();
  const player = await login('player@dev.local');
  const admin = await login('admin@dev.local');
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: 'hi' })).status, 401);
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: '   ' }, player)).body.error, 'bad_comment');
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: 'x'.repeat(501) }, player)).body.error, 'bad_comment');
  assert.equal((await call('POST', '/api/games/no-such/comments', { text: 'hi' }, player)).status, 404);
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: '  Great   game ' }, player)).body.status, 'pending');
  assert.deepEqual((await call('GET', '/api/games/meteor/comments')).body.comments, []);
  const mine = (await call('GET', '/api/games/meteor/comments', undefined, player)).body.comments;
  assert.equal(mine.length, 1); assert.equal(mine[0].body, 'Great game'); assert.equal(mine[0].status, 'pending'); assert.equal(mine[0].mine, true);
  assert.equal((await call('GET', '/api/admin/comments', undefined, player)).status, 403);
  assert.equal((await call('GET', '/api/admin/overview', undefined, admin)).body.comments, 1);
  const queue = (await call('GET', '/api/admin/comments', undefined, admin)).body.comments;
  assert.equal(queue.length, 1);
  assert.equal((await call('POST', `/api/admin/comments/${queue[0].id}/review`, { show: true }, admin)).status, 200);
  const all = (await call('GET', '/api/games/meteor/comments')).body.comments;
  assert.equal(all.length, 1); assert.equal(all[0].mine, false); assert.equal(all[0].email, undefined);
  // Turned down: gone for others, still there for the writer.
  await call('POST', `/api/admin/comments/${queue[0].id}/review`, { show: false }, admin);
  assert.equal((await call('GET', '/api/games/meteor/comments')).body.comments.length, 0);
  assert.equal((await call('GET', '/api/games/meteor/comments', undefined, player)).body.comments[0].status, 'hidden');
  // Only the writer or the company can delete.
  const nova = await login('nova@dev.local');
  assert.equal((await call('DELETE', `/api/comments/${queue[0].id}`, undefined, nova)).status, 404);
  assert.equal((await call('DELETE', `/api/comments/${queue[0].id}`, undefined, player)).status, 200);
});

test('comments: an automatic reviewer decides at once, and a broken one leaves the comment waiting', async () => {
  let broken = false;
  const { call, login } = await world({ reviewComment: async ({ text }) => { if (broken) throw new Error('down'); return { ok: !text.includes('spam'), note: 'checked' }; } });
  const player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: 'nice' }, player)).body.status, 'shown');
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: 'spam spam' }, player)).body.status, 'hidden');
  broken = true;
  assert.equal((await call('POST', '/api/games/meteor/comments', { text: 'later' }, player)).body.status, 'pending');
  assert.deepEqual((await call('GET', '/api/games/meteor/comments')).body.comments.map((c: any) => c.body), ['nice']);
});

test('friends: code, request, accept, friends ranking, removing', async () => {
  const { call, login } = await world();
  const a = await login('player@dev.local');
  const b = await login('nova@dev.local');
  const c = await login('admin@dev.local');
  assert.equal((await call('GET', '/api/friends')).status, 401);
  const codeA = (await call('GET', '/api/friends', undefined, a)).body.code;
  assert.match(codeA, /^[A-Z2-9]{8}$/);
  assert.equal((await call('GET', '/api/friends', undefined, a)).body.code, codeA);
  assert.equal((await call('POST', '/api/friends', { code: codeA }, a)).body.error, 'own_code');
  assert.equal((await call('POST', '/api/friends', { code: 'ZZZZZZZZ' }, a)).body.error, 'no_friend_code');
  // b asks a (typed in lower case with a dash).
  const asked = await call('POST', '/api/friends', { code: codeA.slice(0, 4).toLowerCase() + '-' + codeA.slice(4) }, b);
  assert.equal(asked.body.friends, false);
  await call('POST', '/api/friends', { code: codeA }, b);
  const inA = (await call('GET', '/api/friends', undefined, a)).body;
  assert.equal(inA.incoming.length, 1); assert.equal(inA.friends.length, 0);
  assert.equal((await call('GET', '/api/friends', undefined, b)).body.outgoing.length, 1);
  // Scores: a 10, b 30, c 20. Before the yes, a's friends ranking holds a alone.
  await call('POST', '/api/games/meteor/score', { score: 10 }, a);
  await call('POST', '/api/games/meteor/score', { score: 30 }, b);
  await call('POST', '/api/games/meteor/score', { score: 20 }, c);
  assert.equal((await call('GET', '/api/games/meteor/rank?friends=1')).status, 401);
  assert.deepEqual((await call('GET', '/api/games/meteor/rank?friends=1', undefined, a)).body.rank.map((r: any) => r.score), [10]);
  assert.equal((await call('POST', `/api/friends/${inA.incoming[0].id}/accept`, {}, a)).status, 200);
  assert.equal((await call('POST', `/api/friends/${inA.incoming[0].id}/accept`, {}, a)).status, 404);
  const fr = (await call('GET', '/api/games/meteor/rank?friends=1', undefined, a)).body.rank;
  assert.deepEqual(fr.map((r: any) => [r.score, r.me]), [[30, false], [10, true]]);
  assert.deepEqual((await call('GET', '/api/games/meteor/rank?friends=1', undefined, b)).body.rank.map((r: any) => r.score), [30, 10]);
  assert.deepEqual((await call('GET', '/api/games/meteor/rank', undefined, a)).body.rank.map((r: any) => [r.score, r.me]), [[30, false], [20, false], [10, true]]);
  // Asking someone who already asked me makes us friends at once.
  const codeC = (await call('GET', '/api/friends', undefined, c)).body.code;
  await call('POST', '/api/friends', { code: codeC }, a);
  assert.equal((await call('POST', '/api/friends', { code: codeA }, c)).body.friends, true);
  assert.equal((await call('GET', '/api/friends', undefined, a)).body.friends.length, 2);
  // Either side can end it.
  await call('DELETE', `/api/friends/${inA.incoming[0].id}`, undefined, a);
  assert.equal((await call('GET', '/api/friends', undefined, b)).body.friends.length, 0);
  assert.deepEqual((await call('GET', '/api/games/meteor/rank?friends=1', undefined, a)).body.rank.map((r: any) => r.score), [20, 10]);
});

test('search: several genres, words, days, orientation, length of a round', async () => {
  const { call, db } = await world();
  const ids = async (query: string) => (await call('GET', '/api/games?' + query)).body.games.map((g: any) => g.id);
  const all = await ids('limit=100');
  const two = (await call('GET', '/api/games?category=puzzle,arcade&limit=100')).body.games;
  assert.ok(two.length > 0 && two.length < all.length);
  assert.ok(two.every((g: any) => g.category === 'puzzle' || g.category === 'arcade'));
  assert.deepEqual(await ids('category=nonsense&limit=100'), all);
  // Both words must match, in any field; the creator's name counts.
  assert.deepEqual(await ids('q=' + encodeURIComponent('star catcher')), ['meteor']);
  assert.deepEqual(await ids('q=' + encodeURIComponent('star zzzz')), []);
  assert.equal((await ids('q=metaware&limit=100')).length, all.length);
  // A game published 40 days ago is outside "the last 30 days".
  await db.run(`update game_games set created_at = ? where id = 'meteor'`, new Date(Date.now() - 40 * 86_400_000).toISOString());
  assert.ok(!(await ids('days=30&limit=100')).includes('meteor'));
  assert.ok((await ids('days=60&limit=100')).includes('meteor'));
  const upright = (await call('GET', '/api/games?orientation=portrait&limit=100')).body.games;
  assert.ok(upright.length > 0 && upright.every((g: any) => g.orientation === 'portrait'));
  // Some listed games are for two or more; another one that is marked so is found as well.
  const together = (await ids('players=2&limit=100')).sort();
  assert.ok(together.includes('karakuri-clash') && !together.includes('meteor'));
  await db.run(`update game_games set players = 2 where id = 'meteor'`);
  assert.deepEqual((await ids('players=2&limit=100')).sort(), [...together, 'meteor'].sort());
  assert.equal((await call('GET', '/api/games/meteor')).body.game.players, 2);
  // Playing over the network is a fact of its own: off unless the game says so.
  assert.equal((await call('GET', '/api/games/meteor')).body.game.online, false);
  await db.run(`update game_games set online = 1 where id = 'meteor'`);
  assert.equal((await call('GET', '/api/games/meteor')).body.game.online, true);
  // Designed size: the standard of the orientation unless the game names its own.
  assert.deepEqual((await call('GET', '/api/games/meteor')).body.game.screen, [540, 960]);
  assert.deepEqual((await call('GET', '/api/games/hedgehog-basket')).body.game.screen, [720, 1360]);
  assert.deepEqual((await call('GET', '/api/games/kitsunebi')).body.game.screen, [960, 540]);
  const short = (await call('GET', '/api/games?max_minutes=3&limit=100')).body.games;
  assert.ok(short.every((g: any) => g.minutes <= 3));
  const byLength = (await call('GET', '/api/games?sort=short&limit=100')).body.games.map((g: any) => g.minutes);
  assert.deepEqual(byLength, [...byLength].sort((a: number, b: number) => a - b));
});

test('age rating: a rated game needs an account with a year of birth that is old enough', async () => {
  const { call, login, db } = await world();
  await db.run(`update game_games set rating = '15' where id = 'meteor'`);
  assert.equal((await call('GET', '/api/games/meteor')).body.game.gate, 'sign_in');
  assert.equal((await call('POST', '/api/games/meteor/play')).status, 401);
  // Games for everyone stay open to visitors.
  assert.equal((await call('GET', '/api/games/hyakki')).body.game.gate, null);
  assert.equal((await call('POST', '/api/games/hyakki/play')).status, 200);
  const p = await login('player@dev.local');
  assert.equal((await call('GET', '/api/games/meteor', undefined, p)).body.game.gate, 'age_missing');
  assert.equal((await call('POST', '/api/games/meteor/play', undefined, p)).body.error, 'age_missing');
  assert.equal((await call('POST', '/api/me/profile', { birth: '2040-01' }, p)).status, 400);
  const year = new Date().getUTCFullYear();
  assert.equal((await call('POST', '/api/me/profile', { birth: `${year - 13}-01` }, p)).status, 200);
  assert.equal((await call('GET', '/api/games/meteor', undefined, p)).body.game.gate, 'too_young');
  assert.equal((await call('POST', '/api/games/meteor/score', { score: 5 }, p)).status, 403);
  // Once entered it stays: a second year is refused.
  assert.equal((await call('POST', '/api/me/profile', { birth: `${year - 30}-01` }, p)).body.error, 'birth_set');
  const n = await login('nova@dev.local');
  await call('POST', '/api/me/profile', { birth: `${year - 30}-01` }, n);
  assert.equal((await call('GET', '/api/games/meteor', undefined, n)).body.game.gate, null);
  assert.equal((await call('POST', '/api/games/meteor/play', undefined, n)).status, 200);
  // Lists can leave rated games out; the company sets the rating.
  assert.ok(!(await call('GET', '/api/games?rating=12&limit=100')).body.games.some((g: any) => g.id === 'meteor'));
  assert.ok((await call('GET', '/api/games?rating=15&limit=100')).body.games.some((g: any) => g.id === 'meteor'));
  assert.equal((await call('POST', '/api/admin/games/meteor/rating', { rating: 'all' }, n)).status, 403);
  const a = await login('admin@dev.local');
  assert.equal((await call('POST', '/api/admin/games/meteor/rating', { rating: '99' }, a)).status, 400);
  assert.equal((await call('POST', '/api/admin/games/meteor/rating', { rating: 'all' }, a)).status, 200);
  assert.equal((await call('POST', '/api/games/meteor/play')).status, 200);
});

test('profile: name, introduction, own picture, public page', async () => {
  const { call, login } = await world();
  const p = await login('player@dev.local');
  assert.equal((await call('POST', '/api/me/profile', { name: 'x' }, p)).status, 400);
  assert.equal((await call('POST', '/api/me/profile', { name: '  Momo   Taro ', bio: 'I like puzzles.' }, p)).status, 200);
  const me = (await call('GET', '/api/me', undefined, p)).body.user;
  assert.equal(me.name, 'Momo Taro');
  assert.equal(me.bio, 'I like puzzles.');
  assert.equal(me.avatar, null);
  // A one-pixel PNG.
  const png = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';
  assert.equal((await call('POST', '/api/me/avatar', { image: 'data:image/png;base64,AAAA' }, p)).status, 400);
  assert.equal((await call('POST', '/api/me/avatar', { image: png.replace('image/png', 'image/jpeg') }, p)).status, 400);
  assert.equal((await call('POST', '/api/me/avatar', { image: png })).status, 401);
  assert.equal((await call('POST', '/api/me/avatar', { image: png }, p)).status, 200);
  const page = (await call('GET', `/api/users/${me.id}`)).body;
  assert.equal(page.player.name, 'Momo Taro');
  assert.ok(page.player.avatar);
  assert.equal(page.player.email, undefined);
  await call('POST', '/api/games/meteor/score', { score: 7 }, p);
  assert.ok((await call('GET', '/api/games/meteor/rank')).body.rank[0].avatar);
  assert.equal((await call('GET', `/api/users/${me.id}`)).body.scores[0].score, 7);
  const a = await login('admin@dev.local');
  assert.equal((await call('DELETE', `/api/admin/users/${me.id}/avatar`, undefined, a)).status, 200);
  assert.equal((await call('GET', '/api/me', undefined, p)).body.user.avatar, null);
});

test('genres and tags: one shared list, old genres move, tags filter and can be set by staff and creators', async () => {
  const { call, db, login } = await world();
  const { CATEGORIES, TAGS } = await import('./taxonomy.ts');
  assert.equal(CATEGORIES.length, 21);
  assert.equal(TAGS.length, 38);
  assert.equal(new Set<string>([...CATEGORIES, ...TAGS]).size, 59);
  const all = (await call('GET', '/api/games?limit=100')).body.games;
  assert.ok(all.every((g: any) => (CATEGORIES as readonly string[]).includes(g.category)));
  assert.equal((await call('GET', '/api/games?category=arpg')).body.games[0].id, 'bramblepost');
  // What the list knows for sure is tagged from the start.
  const meteor = all.find((g: any) => g.id === 'meteor'), golf = all.find((g: any) => g.id === 'toybox-golf');
  assert.deepEqual(meteor.tags, ['solo']);
  assert.deepEqual(golf.tags, ['duo', 'multi', 'online']);
  const ids = async (query: string) => (await call('GET', '/api/games?limit=100&' + query)).body.games.map((g: any) => g.id);
  assert.ok((await ids('tags=online')).includes('toybox-golf') && !(await ids('tags=online')).includes('meteor'));
  assert.deepEqual(await ids('tags=online,solo'), []);
  assert.equal((await ids('tags=nonsense')).length, all.length);
  // Staff change genre and tags; unknown tags are dropped, the order is the list's.
  const admin = await login('admin@dev.local'), player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/admin/games/meteor/tags', { tags: ['cute'] }, player)).status, 403);
  assert.deepEqual((await call('POST', '/api/admin/games/meteor/tags', { tags: ['cute', 'nonsense', 'solo', 'pixel'] }, admin)).body.tags, ['solo', 'pixel', 'cute']);
  assert.deepEqual(await ids('tags=pixel,cute'), ['meteor']);
  assert.equal((await call('POST', '/api/admin/games/meteor/category', { category: 'platformer' }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/games/meteor/category', { category: 'casual' }, admin)).status, 200);
  // The next start keeps tags and the genre set by hand, and moves a genre that no longer exists.
  await db.run(`update game_games set category = 'story' where id = 'red-pencil'`);
  await seed(db, { demo: true });
  const again = (await call('GET', '/api/games/meteor')).body.game;
  assert.deepEqual(again.tags, ['solo', 'pixel', 'cute']);
  assert.equal(again.category, 'casual');
  assert.equal((await call('GET', '/api/games/red-pencil')).body.game.category, 'adventure');
  // A creator's game of an old database moves as well.
  const nova = await login('nova@dev.local');
  const made = (await call('POST', '/api/studio/games', { idea: 'A frog hops over lily pads.', category: 'rhythm', tags: ['cute', 'touch'] }, nova)).body;
  const mine = (await call('GET', '/api/studio/games', undefined, nova)).body.games.find((g: any) => g.id === made.id);
  assert.equal(mine.category, 'rhythm');
  assert.deepEqual(mine.tags, ['touch', 'cute']);
  await db.run(`update game_games set category = 'platformer' where id = ?`, made.id);
  await seed(db, { demo: true });
  assert.equal(((await db.get(`select category from game_games where id = ?`, made.id)) as any).category, 'action');
});

test('statistics of play: notes are kept without an account, the creator reads the sums', async () => {
  const { db, call, login } = await world({ country: () => 'JP' });
  const send = (body: unknown, headers: Record<string, string> = {}) => call('POST', '/api/track', body, undefined, headers);
  const batch = (events: unknown[], session = 'abcdefgh12345678', game = 'meteor') => ({ game, session, via: 'frame', events });
  // From another address than the site's, as the play domain is: accepted, because nothing here needs a cookie.
  const first = await send(batch([
    { n: 'open', t: 5, s: '', d: { device: 'phone', lang: 'ja', width: 390, height: 844 } },
    { n: 'loaded', t: 1800, s: '', d: { ms: 1800 } },
    { n: 'scene', t: 1810, s: 'title' },
    { n: 'scene', t: 5000, s: 'play', d: { from: 'title', sec: 3 } },
    { n: 'level_start', t: 5100, s: 'play', d: { level: 1, secret: { deep: true }, long: 'x'.repeat(500) } },
    { n: 'Bad Name', t: 1, s: '' },
  ]), { origin: 'https://play.example' });
  assert.equal(first.status, 200);
  assert.equal(first.body.kept, 5);
  await send(batch([{ n: 'time', t: 30000, s: 'play', d: { sec: 30 } }, { n: 'error', t: 31000, s: 'play', d: { message: 'boom' } }, { n: 'time', t: 40000, s: 'play', d: { sec: 12 } }]));
  const visit = (await db.get(`select * from game_play_sessions where session = 'abcdefgh12345678'`)) as any;
  assert.deepEqual([visit.game_id, visit.via, visit.country, visit.device, visit.lang, visit.load_ms, visit.seconds, visit.errors], ['meteor', 'frame', 'JP', 'phone', 'ja', 1800, 30, 1]);
  const level = (await db.get(`select data from game_play_events where name = 'level_start'`)) as any;
  assert.deepEqual(JSON.parse(level.data), { level: 1, long: 'x'.repeat(80) });
  // The same visit name cannot write into another game; unknown games and broken names are refused.
  assert.equal((await send(batch([{ n: 'scene', t: 1, s: 'x' }], 'abcdefgh12345678', 'hyakki'))).body.kept, 0);
  assert.equal((await send(batch([], 'abcdefgh12345678', 'no-such-game'))).status, 404);
  assert.equal((await send(batch([], 'short'))).status, 400);
  // Only the creator and staff read the sums.
  assert.equal((await call('GET', '/api/studio/games/meteor/stats')).status, 401);
  assert.equal((await call('GET', '/api/studio/games/meteor/stats', undefined, await login('player@dev.local'))).status, 404);
  const r = await call('GET', '/api/studio/games/meteor/stats', undefined, await login('admin@dev.local'));
  assert.equal(r.status, 200);
  assert.deepEqual(r.body.total, { visits: 1, seconds: 30, avg_seconds: 30, avg_load_ms: 1800, visits_with_errors: 1 });
  assert.deepEqual(r.body.byDevice, [{ device: 'phone', visits: 1 }]);
  assert.deepEqual(r.body.scenes.map((x: any) => x.scene).sort(), ['play', 'title']);
  assert.deepEqual(r.body.events.map((x: any) => x.name).sort(), ['error', 'level_start']);
  assert.deepEqual(r.body.faults.map((x: any) => [x.message, x.times, x.visits]), [['boom', 1, 1]]);
});

test('errors from an engine with short names: staff read the real names, the creator the message as it came', async () => {
  const { db, call, login } = await world();
  const send = (session: string, d: unknown) => call('POST', '/api/track', { game: 'meteor', session, via: 'frame', events: [{ n: 'error', t: 1, s: 'play', d }] });
  await db.run(`insert into game_engine_names(engine, names, made_at) values ('abcdef123456.0', ?, '2026-12-27'), ('abcdef123456.1', ?, '2026-12-27')`, JSON.stringify({ $kF: 'paintSmall', $MQ: 'relight' }), JSON.stringify({ $x9: 'paintSmall' }));
  // The same fault from two mixed files, whose short names differ, and one from an engine nobody has a table for.
  await send('aaaaaaaa11111111', { message: 'this.$kF is not a function', engine: 'abcdef123456.0' });
  await send('bbbbbbbb22222222', { message: 'this.$x9 is not a function', engine: 'abcdef123456.1' });
  await send('cccccccc33333333', { message: 'this.$x9 is not a function', engine: 'abcdef123456.1' });
  await send('dddddddd44444444', { message: 'e.$zz($kFx) costs $12', engine: '999999999999.3' });
  const staff = (await call('GET', '/api/studio/games/meteor/stats', undefined, await login('admin@dev.local'))).body.faults;
  assert.deepEqual(staff.map((x: any) => [x.message, x.times, x.visits]), [['this.paintSmall is not a function', 3, 3], ['e.$zz($kFx) costs $12', 1, 1]]);
  const nova = await login('nova@dev.local');
  await db.run(`update game_games set owner_id = (select id from game_users where email = 'nova@dev.local') where id = 'meteor'`);
  const own = (await call('GET', '/api/studio/games/meteor/stats', undefined, nova)).body.faults;
  assert.deepEqual(own.map((x: any) => [x.message, x.times]).sort(), [['e.$zz($kFx) costs $12', 1], ['this.$kF is not a function', 1], ['this.$x9 is not a function', 2]]);
});

test('markup: the site figure is 100 percent, a creator can have an own one, creators see only a share of the standard price', async () => {
  const { call, login } = await world();
  const admin = await login('admin@dev.local'), nova = await login('nova@dev.local');
  let r = await call('GET', '/api/admin/settings', undefined, admin);
  assert.equal(r.body.settings.find((s: any) => s.key === 'markup_percent').value, '100');
  assert.equal((await call('GET', '/api/studio/credit', undefined, nova)).body.rateOfStandard, 100);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 50 }, nova)).status, 403);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 501 }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 12.5 }, admin)).status, 400);
  assert.equal((await call('POST', '/api/admin/creators/nobody/markup', { percent: 50 }, admin)).status, 404);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 50 }, admin)).status, 200);
  r = await call('GET', '/api/admin/creators', undefined, admin);
  assert.equal(r.body.markupPercent, 100);
  assert.equal(r.body.creators.find((c: any) => c.id === 'dev-nova').markup_percent, 50);
  // 1.5 times the cost against the standard 2 times: three quarters. The markup itself is not sent.
  const mine = (await call('GET', '/api/studio/credit', undefined, nova)).body;
  assert.equal(mine.rateOfStandard, 75);
  assert.equal(JSON.stringify(mine).includes('markup'), false);
  assert.equal((await call('GET', '/api/admin/log', undefined, admin)).body.log[0].action, 'markup');
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: null }, admin)).status, 200);
  assert.equal((await call('GET', '/api/studio/credit', undefined, nova)).body.rateOfStandard, 100);
});

test('top-up: closed without a payment service; with one the credit arrives once, only when paid', async () => {
  const closed = await world();
  const nova0 = await closed.login('nova@dev.local');
  assert.equal((await closed.call('GET', '/api/studio/credit', undefined, nova0)).body.topup.open, false);
  assert.equal((await closed.call('POST', '/api/studio/topup', { usd: 10 }, nova0)).status, 503);
  assert.equal((await closed.call('POST', '/api/pay/notice', {}, undefined)).status, 404);

  const pay = fakePay();
  const { call, login, db } = await world({ pay });
  const nova = await login('nova@dev.local'), player = await login('player@dev.local');
  const credit = async () => (await call('GET', '/api/studio/credit', undefined, nova)).body;
  const start = (await credit()).balanceMicro;
  assert.deepEqual((await credit()).topup, { open: true, amounts: [5, 10, 20, 50], minUsd: 5, maxUsd: 500 });
  for (const usd of [4.99, 500.01, 10.001, 'ten', null]) assert.equal((await call('POST', '/api/studio/topup', { usd }, nova)).status, 400);
  assert.equal((await call('POST', '/api/studio/topup', { usd: 10 }, player)).status, 403);
  let r = await call('POST', '/api/studio/topup', { usd: 12.5 }, nova);
  assert.equal(r.status, 201);
  const session = new URL(r.body.url).searchParams.get('paid')!;
  assert.match(r.body.url, /^http:\/\/site\.test\/studio\/earnings\?paid=cs_fake_/);
  // Nothing is added before the payment service says it was paid.
  pay.refuse = true;
  r = await call('POST', '/api/studio/topup/confirm', { session }, nova);
  assert.deepEqual([r.body.paid, r.body.addedMicro], [false, 0]);
  assert.equal((await credit()).balanceMicro, start);
  pay.refuse = false;
  // Someone else's payment, or an invented one, is not known.
  assert.equal((await call('POST', '/api/studio/topup/confirm', { session }, await login('admin@dev.local'))).status, 403);
  assert.equal((await call('POST', '/api/studio/topup/confirm', { session: 'cs_made_up' }, nova)).status, 404);
  r = await call('POST', '/api/studio/topup/confirm', { session }, nova);
  assert.deepEqual([r.body.paid, r.body.addedMicro, r.body.balanceMicro], [true, 12_500_000, start + 12_500_000]);
  // Coming back twice, or the notice arriving as well, adds nothing more.
  r = await call('POST', '/api/studio/topup/confirm', { session }, nova);
  assert.deepEqual([r.body.paid, r.body.addedMicro], [true, 0]);
  const notice = (payload: string, signature: string) => handle(new Request('http://site.test/api/pay/notice', { method: 'POST', body: payload, headers: { 'x-pay-signature': signature } }), { db, pay });
  assert.equal((await notice(session, 'fake')).status, 200);
  assert.equal((await notice(session, 'wrong')).status, 400);
  const last = (await credit()).ledger[0];
  assert.deepEqual([last.delta_micro, last.reason, last.ref], [12_500_000, 'topup', `pay:${session}`]);
  assert.equal((await credit()).balanceMicro, start + 12_500_000);
  // A notice alone is enough when the creator never comes back to the site.
  r = await call('POST', '/api/studio/topup', { usd: 5 }, nova);
  const second = new URL(r.body.url).searchParams.get('paid')!;
  assert.equal((await notice(second, 'fake')).status, 200);
  assert.equal((await credit()).balanceMicro, start + 17_500_000);
});

test('Stripe: the payment page is asked for in US cents, a paid page is read, a notice needs the right signature', async () => {
  const sent: { url: string; auth: string; body: string }[] = [];
  const send = (async (url: string, init: RequestInit) => {
    sent.push({ url, auth: String((init.headers as Record<string, string>).authorization), body: String(init.body ?? '') });
    if (url.endsWith('/checkout/sessions')) return new Response(JSON.stringify({ id: 'cs_test_1', url: 'https://checkout.stripe.test/c/pay/cs_test_1' }));
    if (url.endsWith('/checkout/sessions/cs_test_1')) return new Response(JSON.stringify({ id: 'cs_test_1', payment_status: 'paid', amount_total: 1250, currency: 'usd' }));
    return new Response(JSON.stringify({ error: { code: 'resource_missing' } }), { status: 404 });
  }) as typeof fetch;
  const pay = stripePay(() => 'sk_test_x', () => 'whsec_x', send);
  const page = await pay.checkout({ ref: 'dev-nova', amountCents: 1250, email: 'nova@dev.local', label: 'Nendory creation credit', done: 'http://site.test/studio/earnings', back: 'http://site.test/studio/earnings' });
  assert.deepEqual(page, { id: 'cs_test_1', url: 'https://checkout.stripe.test/c/pay/cs_test_1' });
  const form = new URLSearchParams(sent[0].body);
  assert.equal(sent[0].auth, 'Bearer sk_test_x');
  assert.deepEqual([form.get('mode'), form.get('line_items[0][price_data][currency]'), form.get('line_items[0][price_data][unit_amount]'), form.get('client_reference_id')], ['payment', 'usd', '1250', 'dev-nova']);
  assert.equal(form.get('success_url'), 'http://site.test/studio/earnings?paid={CHECKOUT_SESSION_ID}');
  assert.deepEqual(await pay.session('cs_test_1'), { id: 'cs_test_1', paid: true, amountCents: 1250, currency: 'usd' });
  assert.equal(await pay.session('cs_gone'), null);
  const now = new Date('2026-12-25T00:00:00Z'), t = Math.floor(now.getTime() / 1000);
  const payload = JSON.stringify({ type: 'checkout.session.completed', data: { object: { id: 'cs_test_1' } } });
  const good = `t=${t},v1=${await noticeSignature('whsec_x', t, payload)}`;
  assert.deepEqual(await pay.notice!(payload, good, now), { session: 'cs_test_1' });
  assert.equal(await pay.notice!(payload, `t=${t},v1=${await noticeSignature('whsec_other', t, payload)}`, now), null);
  assert.equal(await pay.notice!(payload + ' ', good, now), null);
  assert.equal(await pay.notice!(payload, good, new Date(now.getTime() + 301_000)), null);
  const other = JSON.stringify({ type: 'charge.refunded', data: { object: { id: 'ch_1' } } });
  // A real notice about something we do not act on is taken, so that it is not sent again; it names nothing.
  assert.deepEqual(await pay.notice!(other, `t=${t},v1=${await noticeSignature('whsec_x', t, other)}`, now), {});
});

test('company accounts: three levels, each refused outside its own part; admins do not create and their plays do not count', async () => {
  const { db, call, login } = await world();
  const boss = await login('admin@dev.local'), nova = await login('nova@dev.local');
  assert.equal((await call('GET', '/api/me', undefined, boss)).body.user.level, 'super');
  // Only an account that exists and is not a creator can be given a level, and only by a super admin.
  assert.equal((await call('POST', '/api/admin/admins', { email: 'nobody@dev.local', level: 'ops' }, boss)).status, 404);
  assert.equal((await call('POST', '/api/admin/admins', { email: 'nova@dev.local', level: 'ops' }, boss)).status, 400);
  assert.equal((await call('POST', '/api/admin/admins', { email: 'player@dev.local', level: 'super' }, boss)).status, 400);
  assert.equal((await call('POST', '/api/admin/admins', { email: 'admin@dev.local', level: 'ops' }, boss)).status, 400);
  await login('money@dev.local');
  assert.equal((await call('POST', '/api/admin/admins', { email: 'player@dev.local', level: 'ops' }, boss)).status, 200);
  assert.equal((await call('POST', '/api/admin/admins', { email: 'money@dev.local', level: 'finance' }, boss)).status, 200);
  const ops = await login('player@dev.local'), money = await login('money@dev.local');
  let r = await call('GET', '/api/me', undefined, ops);
  assert.equal(r.body.user.level, 'ops');
  assert.ok(r.body.user.parts.includes('games') && !r.body.user.parts.includes('vouchers') && !r.body.user.parts.includes('admins'));
  // Operations: games and users, no money, no settings.
  assert.equal((await call('GET', '/api/admin/games', undefined, ops)).status, 200);
  assert.equal((await call('GET', '/api/admin/users', undefined, ops)).status, 200);
  assert.equal((await call('GET', '/api/admin/vouchers', undefined, ops)).status, 403);
  assert.equal((await call('GET', '/api/admin/usage', undefined, ops)).status, 403);
  assert.equal((await call('GET', '/api/admin/settings', undefined, ops)).status, 403);
  assert.equal((await call('GET', '/api/admin/admins', undefined, ops)).status, 403);
  assert.equal((await call('GET', '/api/admin/log', undefined, ops)).status, 403);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 50 }, ops)).status, 403);
  r = await call('GET', '/api/admin/creators', undefined, ops);
  assert.equal(r.body.creators.find((c: any) => c.id === 'dev-nova').credit_micro, null);
  r = await call('GET', '/api/admin/dashboard?days=7', undefined, ops);
  assert.equal(r.body.money, null);
  assert.equal(r.body.people.newUsers.perDay.length, 7);
  assert.equal(r.body.people.usersSoFar[6], r.body.people.totalUsers);
  // Finance: money, no games.
  assert.equal((await call('GET', '/api/admin/vouchers', undefined, money)).status, 200);
  assert.equal((await call('GET', '/api/admin/games', undefined, money)).status, 403);
  assert.equal((await call('GET', '/api/admin/users', undefined, money)).status, 403);
  assert.equal((await call('POST', '/api/admin/creators/dev-nova/markup', { percent: 50 }, money)).status, 200);
  r = await call('GET', '/api/admin/dashboard', undefined, money);
  assert.equal(r.body.people, null);
  assert.equal(r.body.days, 30);
  assert.equal(r.body.money.usage.perDay.length, 30);
  // The users list: search, paging, sorting.
  r = await call('GET', '/api/admin/users?q=NOVA&size=20', undefined, boss);
  assert.deepEqual(r.body.users.map((u: any) => u.email), ['nova@dev.local']);
  r = await call('GET', '/api/admin/users?sort=email&dir=asc&role=admin', undefined, boss);
  assert.deepEqual(r.body.users.map((u: any) => u.email), ['admin@dev.local', 'money@dev.local', 'player@dev.local']);
  // A company account does not create, and trying a game is not a play.
  assert.equal((await call('POST', '/api/studio/games', { prompt: 'a game about a cat and a ball of wool' }, boss)).status, 403);
  await call('POST', '/api/games/meteor/play', {}, ops);
  assert.equal(Number(((await db.get(`select plays from game_games where id = 'meteor'`)) as any).plays), 0);
  await call('POST', '/api/games/meteor/play', {}, nova);
  assert.equal(Number(((await db.get(`select plays from game_games where id = 'meteor'`)) as any).plays), 1);
  // Taking the level away signs the account out and makes it a player again.
  assert.equal((await call('POST', '/api/admin/admins/dev-admin/remove', {}, boss)).status, 400);
  const opsId = (await call('GET', '/api/me', undefined, ops)).body.user.id;
  assert.equal((await call('POST', `/api/admin/admins/${opsId}/remove`, {}, boss)).status, 200);
  assert.equal((await call('GET', '/api/me', undefined, ops)).body.user, null);
  assert.equal((await call('GET', '/api/admin/admins', undefined, boss)).body.admins.length, 2);
});

test('company accounts can be tied to the company addresses; the list cannot shut out the person saving it', async () => {
  const { call, login } = await world({ ip: (req) => req.headers.get('x-test-ip') });
  const from = (ip: string) => ({ 'x-test-ip': ip });
  const boss = await login('admin@dev.local'), nova = await login('nova@dev.local');
  assert.equal((await call('POST', '/api/admin/settings', { values: { admin_ips: '203.0.113.9' } }, boss, from('198.51.100.1'))).status, 400);
  assert.equal((await call('POST', '/api/admin/settings', { values: { admin_ips: 'not an address' } }, boss, from('198.51.100.1'))).status, 400);
  assert.equal((await call('POST', '/api/admin/settings', { values: { admin_ips: '198.51.100.1, 2001:DB8::1' } }, boss, from('198.51.100.1'))).status, 200);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('198.51.100.1'))).status, 200);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('2001:db8::1'))).status, 200);
  // From elsewhere the session counts as signed out and signing in is refused. Other accounts are not touched.
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('203.0.113.9'))).status, 401);
  assert.equal((await call('GET', '/api/me', undefined, boss, from('203.0.113.9'))).body.user, null);
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'admin@dev.local' }, undefined, from('203.0.113.9'))).status, 403);
  assert.equal((await call('GET', '/api/me', undefined, nova, from('203.0.113.9'))).body.user.email, 'nova@dev.local');
  // A network can be listed too: home and office IPv6 addresses change inside their network.
  assert.equal((await call('POST', '/api/admin/settings', { values: { admin_ips: '198.51.100.0/24, 2001:db8:aa:bb::/64' } }, boss, from('198.51.100.1'))).status, 200);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('198.51.100.77'))).status, 200);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('2001:db8:aa:bb:1234:5678:9abc:def0'))).status, 200);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('2001:db8:aa:bc::1'))).status, 401);
  assert.equal((await call('GET', '/api/admin/overview', undefined, boss, from('198.51.101.1'))).status, 401);
  assert.equal((await call('POST', '/api/admin/settings', { values: { admin_ips: '198.51.100.0/2' } }, boss, from('198.51.100.1'))).status, 400);
});

test('a listed address is a super admin from its first sign-in', async () => {
  const { db, call, login } = await world({ superAdmins: ['boss@dev.local', 'player@dev.local', 'nova@dev.local'] });
  // A new account.
  const boss = await login('boss@dev.local');
  const me = (await call('GET', '/api/me', undefined, boss)).body;
  assert.equal(me.user.role, 'admin');
  assert.equal(me.user.level, 'super');
  assert.equal((await call('GET', '/api/admin/admins', undefined, boss)).status, 200);
  // An account that existed as a player.
  const player = await login('player@dev.local');
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.level, 'super');
  // A creator keeps its account as it is.
  const nova = await login('nova@dev.local');
  assert.equal((await call('GET', '/api/me', undefined, nova)).body.user.role, 'creator');
  // Nobody else is touched.
  const other = await login('other@dev.local');
  assert.equal((await call('GET', '/api/me', undefined, other)).body.user.role, 'player');
  // A suspended listed account stays out.
  await db.run(`update game_users set banned_at = '2026-01-01' where email = 'boss@dev.local'`);
  assert.equal((await call('POST', '/api/auth/dev-login', { email: 'boss@dev.local' })).status, 403);
});

test('every table and index carries the prefix, and a database from before is renamed with its data', async () => {
  const { DatabaseSync } = await import('node:sqlite');
  const { mkdtempSync, rmSync } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const { join } = await import('node:path');
  const { openLocal } = await import('./local.ts');
  const { OLD_TABLES, MOVED_FIRST } = await import('./tables.ts');
  const dir = mkdtempSync(join(tmpdir(), 'game-db-'));
  try {
    const file = join(dir, 'old.db');
    // A database as the first versions made it: today's tables under their first names.
    const { readFileSync } = await import('node:fs');
    const { OLD_INDEXES } = await import('./tables.ts');
    const back = new Map<string, string>([...MOVED_FIRST.map(([from, to]) => [to, from] as [string, string]), ...[...OLD_TABLES, ...OLD_INDEXES].map((t) => ['game_' + t, t] as [string, string]),
      ['game_play_sessions_game', 'game_sessions_game'], ['game_play_events_game', 'game_events_game']]);
    const first = readFileSync(new URL('./schema.sql', import.meta.url), 'utf8').replace(/\bgame_[a-z_]+\b/g, (name) => back.get(name) ?? name);
    const old = new DatabaseSync(file);
    old.exec(first);
    old.exec(`insert into users(id, email, name, role, created_at) values ('u1', 'a@b.c', 'A', 'creator', '2026-01-01');
      insert into games(id, owner_id, title, category, orientation, cover_a, cover_b, created_at, updated_at) values ('g1', 'u1', 'Old game', 'arcade', 'portrait', '#000', '#111', '2026-01-01', '2026-01-01');
      insert into sessions(token, user_id, created_at, expires_at) values ('t1', 'u1', '2026-01-01', '2999-01-01');
      insert into settings(key, value, updated_at) values ('markup_percent', '80', '2026-01-01');`);
    assert.ok(old.prepare(`select name from sqlite_master where name = 'game_sessions_game'`).get());
    old.close();
    const db = openLocal(file);
    assert.equal((await db.get(`select title from game_games where id = 'g1'`))!.title, 'Old game');
    assert.equal((await db.get(`select user_id from game_sessions where token = 't1'`))!.user_id, 'u1');
    assert.equal((await db.get(`select value from game_settings where key = 'markup_percent'`))!.value, '80');
    const names = (await db.all(`select name, type from sqlite_master where type in ('table', 'index') and name not like 'sqlite_%'`)).map((r) => String(r.name));
    assert.deepEqual(names.filter((n) => !n.startsWith('game_')), []);
    for (const t of OLD_TABLES) assert.ok(names.includes('game_' + t), t);
    for (const [, to] of MOVED_FIRST) assert.ok(names.includes(to), to);
    // Opening it again changes nothing.
    const again = openLocal(file);
    assert.equal((await again.get(`select count(*) as n from game_games`))!.n, 1);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('terms of use: no account without agreement, and an account from before is asked once per version', async () => {
  const verifyAccount = async (token: string) => (token === 'good' ? { id: 'u-9', email: 'new@b.co', name: 'Aki' } : null);
  const { db, call } = await world({ devLogin: false, verifyAccount, termsVersion: 'v1' });
  const count = async (sql: string) => Number((await db.get(sql))!.n);
  // Without the tick, or with the tick of another version, no account is made.
  const no = await call('POST', '/api/auth/session', { token: 'good' });
  assert.equal(no.status, 403);
  assert.equal(no.body.error, 'agree_first');
  assert.equal((await call('POST', '/api/auth/session', { token: 'good', agreed: 'v0' })).status, 403);
  assert.equal(await count(`select count(*) as n from game_users where id = 'u-9'`), 0);
  assert.equal((await call('GET', '/api/me')).body.terms, 'v1');
  const yes = await call('POST', '/api/auth/session', { token: 'good', agreed: 'v1' });
  assert.equal(yes.status, 200);
  assert.equal((await call('GET', '/api/me', undefined, yes.cookie)).body.user.agreed, true);
  assert.equal((await call('POST', '/api/games/meteor/play', {}, yes.cookie)).status, 200);
  assert.equal(await count(`select count(*) as n from game_audit where action = 'terms_agreed' and target = 'u-9' and detail = 'v1'`), 1);

  // A new version: the account can sign in, look and read, and changes nothing until it has agreed again.
  const { call: later } = await world({ db, devLogin: false, verifyAccount, termsVersion: 'v2' });
  const back = await later('POST', '/api/auth/session', { token: 'good' });
  assert.equal(back.status, 200);
  assert.equal((await later('GET', '/api/me', undefined, back.cookie)).body.user.agreed, false);
  assert.equal((await later('GET', '/api/games', undefined, back.cookie)).status, 200);
  const stopped = await later('POST', '/api/games/meteor/play', {}, back.cookie);
  assert.equal(stopped.status, 403);
  assert.equal(stopped.body.error, 'agree_first');
  assert.equal((await later('POST', '/api/agree', { version: 'v1' }, back.cookie)).status, 409);
  assert.equal((await later('POST', '/api/agree', { version: 'v2' }, back.cookie)).status, 200);
  assert.equal((await later('POST', '/api/agree', { version: 'v2' }, back.cookie)).status, 200);
  assert.equal(await count(`select count(*) as n from game_agreed where user_id = 'u-9'`), 2);
  assert.equal((await later('POST', '/api/games/meteor/play', {}, back.cookie)).status, 200);
  assert.equal((await later('POST', '/api/agree', { version: 'v2' })).status, 401);
  // Signing out is never held back.
  assert.equal((await later('POST', '/api/auth/logout', {}, back.cookie)).status, 200);
});

test('terms of use: trial accounts count as agreed unless told otherwise, and company accounts are not asked', async () => {
  const { call, login } = await world();
  const c = await login('player@dev.local');
  assert.equal((await call('GET', '/api/me', undefined, c)).body.user.agreed, true);
  const { call: call2 } = await world();
  const open = (await call2('POST', '/api/auth/dev-login', { email: 'player@dev.local', agreed: false })).cookie;
  assert.equal((await call2('GET', '/api/me', undefined, open)).body.user.agreed, false);
  assert.equal((await call2('POST', '/api/me', { name: 'Someone' }, open)).status, 403);
  assert.equal((await call2('POST', '/api/auth/dev-login', { email: 'fresh@dev.local', agreed: false })).status, 403);
  const boss = (await call2('POST', '/api/auth/dev-login', { email: 'admin@dev.local', agreed: false })).cookie;
  assert.equal((await call2('GET', '/api/me', undefined, boss)).body.user.agreed, true);
});

test('the subscription: opened by any member, believed only from the payment service, stopped at the end of the month', async () => {
  const pay = fakePay();
  const closed = await world();
  assert.equal((await closed.call('GET', '/api/plus')).body.open, false);
  assert.equal((await closed.call('POST', '/api/plus/subscribe', {}, await closed.login('player@dev.local'))).status, 503);
  const { db, call, login } = await world({ pay });
  const player = await login('player@dev.local'), nova = await login('nova@dev.local');
  assert.deepEqual((await call('GET', '/api/plus')).body, { open: true, priceUsd: 10, plus: null });
  assert.equal((await call('POST', '/api/plus/subscribe', {})).status, 401);
  assert.equal((await call('POST', '/api/plus/subscribe', {}, await login('admin@dev.local'))).status, 403);
  // The way back is a page of this site; anything else falls back to the home page.
  let r = await call('POST', '/api/plus/subscribe', { from: '//evil.test/x' }, player);
  assert.equal(r.status, 201);
  assert.ok(r.body.url.startsWith('http://site.test/?plus='));
  r = await call('POST', '/api/plus/subscribe', { from: '/g/dew-dye?call=ABCDEF12' }, player);
  const session = new URL(r.body.url).searchParams.get('plus')!;
  assert.ok(r.body.url.startsWith('http://site.test/g/dew-dye?call=ABCDEF12&plus='));
  // Nothing counts before the payment service was asked.
  assert.equal((await call('GET', '/api/plus', undefined, player)).body.plus, null);
  // Someone else cannot confirm this page for themselves.
  assert.equal((await call('POST', '/api/plus/confirm', { session }, nova)).body.ok, false);
  assert.equal((await call('GET', '/api/plus', undefined, nova)).body.plus, null);
  r = await call('POST', '/api/plus/confirm', { session }, player);
  assert.equal(r.body.ok, true);
  assert.equal(r.body.plus.ending, false);
  assert.equal((await call('POST', '/api/plus/subscribe', {}, player)).status, 409);
  // Stopping keeps the paid month; resuming takes the stop back.
  r = await call('POST', '/api/plus/stop', {}, player);
  assert.equal(r.body.plus.ending, true);
  assert.equal((await call('POST', '/api/plus/resume', {}, player)).body.plus.ending, false);
  assert.equal((await call('POST', '/api/plus/stop', {}, nova)).status, 404);
  // The service ends the subscription and says so in a notice: it is looked up again and no longer counts.
  const sub = [...pay.subs.keys()].pop()!;
  pay.subs.get(sub)!.status = 'canceled';
  const notice = (payload: string, signature: string) => handle(new Request('http://site.test/api/pay/notice', { method: 'POST', body: payload, headers: { 'x-pay-signature': signature } }), { db, pay });
  assert.equal((await notice(sub, 'wrong')).status, 400);
  assert.notEqual((await call('GET', '/api/plus', undefined, player)).body.plus, null);
  assert.equal((await notice(sub, 'fake')).status, 200);
  assert.equal((await call('GET', '/api/plus', undefined, player)).body.plus, null);
  // A lost notice: once the paid time we know of is over, the service is asked.
  pay.subs.get(sub)!.status = 'active';
  await db.run(`update game_plus set status = 'active', until = '2020-01-01T00:00:00.000Z' where sub_id = ?`, sub);
  assert.notEqual((await call('GET', '/api/plus', undefined, player)).body.plus, null);
});

test('Stripe subscriptions: the payment page, what a subscription says, which notices name one', async () => {
  const asked: { url: string; method: string; body: string }[] = [];
  const send = (async (url: string, init: RequestInit) => {
    asked.push({ url: String(url), method: String(init.method), body: String(init.body ?? '') });
    if (String(url).includes('/prices?')) return Response.json({ data: [
      { id: 'price_other', unit_amount: 1000, recurring: { interval: 'month', interval_count: 1 }, product: { name: 'Something else', active: true } },
      { id: 'price_year', unit_amount: 1000, recurring: { interval: 'year', interval_count: 1 }, product: { name: 'Nendory Plus', active: true } },
      { id: 'price_plus', unit_amount: 1000, recurring: { interval: 'month', interval_count: 1 }, product: { name: 'Nendory Plus', active: true } },
    ] });
    if (String(url).endsWith('/checkout/sessions')) return Response.json({ id: 'cs_sub_1', url: 'https://pay.test/c/cs_sub_1' });
    if (String(url).endsWith('/checkout/sessions/cs_sub_1')) return Response.json({ id: 'cs_sub_1', mode: 'subscription', subscription: 'sub_1', client_reference_id: 'dev-player' });
    if (String(url).endsWith('/checkout/sessions/cs_once')) return Response.json({ id: 'cs_once', mode: 'payment' });
    if (String(url).endsWith('/subscriptions/sub_1') && init.method === 'GET') return Response.json({ id: 'sub_1', status: 'active', customer: 'cus_1', metadata: { ref: 'dev-player' }, cancel_at_period_end: false, current_period_end: 1800000000 });
    if (String(url).endsWith('/subscriptions/sub_new')) return Response.json({ id: 'sub_new', status: 'past_due', customer: 'cus_2', metadata: {}, cancel_at_period_end: true, items: { data: [{ current_period_end: 1800000111 }] } });
    if (String(url).endsWith('/subscriptions/sub_1')) return Response.json({ id: 'sub_1' });
    return Response.json({ error: { code: 'resource_missing' } }, { status: 404 });
  }) as typeof fetch;
  const pay = stripePay(() => 'sk_test_x', () => 'whsec_x', send);
  const order = { ref: 'dev-player', amountCents: 1000, email: 'p@dev.local', label: 'Nendory Plus', done: 'http://site.test/g/a?call=ABCDEF12', back: 'http://site.test/g/a' };
  const page = await pay.subscribe!(order);
  assert.equal(page.id, 'cs_sub_1');
  // The monthly price of the product kept in the payment service is found once, and the page is opened for it.
  assert.match(asked[0].url, /\/prices\?active=true&type=recurring/);
  const form = new URLSearchParams(asked[1].body);
  assert.deepEqual([form.get('mode'), form.get('line_items[0][price]'), form.get('line_items[0][price_data][unit_amount]'), form.get('subscription_data[metadata][ref]')], ['subscription', 'price_plus', null, 'dev-player']);
  await pay.subscribe!(order);
  assert.equal(asked.filter((a) => a.url.includes('/prices?')).length, 1);
  // Another amount than the one kept there is not sold.
  await assert.rejects(pay.subscribe!({ ...order, amountCents: 1200 }), /no monthly price of 1200 cents/);
  assert.equal(form.get('success_url'), 'http://site.test/g/a?call=ABCDEF12&plus={CHECKOUT_SESSION_ID}');
  assert.deepEqual(await pay.subscribed!('cs_sub_1'), { ref: 'dev-player', subscription: 'sub_1' });
  assert.equal(await pay.subscribed!('cs_once'), null);
  assert.deepEqual(await pay.subscription!('sub_1'), { id: 'sub_1', ref: 'dev-player', customer: 'cus_1', status: 'active', until: 1800000000, ending: false });
  assert.deepEqual(await pay.subscription!('sub_new'), { id: 'sub_new', ref: '', customer: 'cus_2', status: 'past_due', until: 1800000111, ending: true });
  assert.equal(await pay.subscription!('sub_gone'), null);
  await pay.ending!('sub_1', true);
  assert.equal(asked.at(-1)!.body, 'cancel_at_period_end=true');
  const now = new Date('2026-12-26T00:00:00Z'), t = Math.floor(now.getTime() / 1000);
  const said = async (event: unknown) => { const payload = JSON.stringify(event); return pay.notice!(payload, `t=${t},v1=${await noticeSignature('whsec_x', t, payload)}`, now); };
  assert.deepEqual(await said({ type: 'checkout.session.completed', data: { object: { id: 'cs_sub_1', mode: 'subscription', subscription: 'sub_1' } } }), { subscription: 'sub_1' });
  assert.deepEqual(await said({ type: 'customer.subscription.deleted', data: { object: { id: 'sub_1' } } }), { subscription: 'sub_1' });
  assert.deepEqual(await said({ type: 'invoice.paid', data: { object: { id: 'in_1', subscription: 'sub_1' } } }), { subscription: 'sub_1' });
  assert.deepEqual(await said({ type: 'invoice.payment_failed', data: { object: { id: 'in_2', parent: { subscription_details: { subscription: 'sub_1' } } } } }), { subscription: 'sub_1' });
  assert.deepEqual(await said({ type: 'invoice.paid', data: { object: { id: 'in_3' } } }), {});
});

test('calls with friends: signed in only, four people, twenty rooms, a camera only with the subscription', async () => {
  const calls = fakeCalls(), pay = fakePay();
  const closed = await world();
  assert.deepEqual((await closed.call('GET', '/api/call')).body, { open: false, people: CALL_MAX_PEOPLE });
  assert.equal((await closed.call('POST', '/api/call/join', { code: 'ABCDEF12' }, await closed.login('player@dev.local'))).status, 503);
  const { db, call, login } = await world({ calls, pay });
  const player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/call/join', { code: 'ABCDEF12' })).status, 401);
  for (const code of ['', 'abc', 'game_x', 'AB-CD-EF', 'A'.repeat(13)]) assert.equal((await call('POST', '/api/call/join', { code }, player)).status, 400, code);
  let r = await call('POST', '/api/call/join', { code: 'abcdef12' }, player);
  assert.equal(r.status, 200);
  assert.equal(r.body.url, 'wss://calls.test');
  assert.equal(r.body.camera, false);
  // The room is ours by its name, the pass is for this member and allows no camera.
  assert.deepEqual(JSON.parse(r.body.token), { room: 'game_ABCDEF12', identity: 'dev-player', name: JSON.parse(r.body.token).name, camera: false });
  assert.deepEqual([...calls.live.keys()], ['game_ABCDEF12']);
  // With the subscription the pass allows a camera; saying so in the request changes nothing.
  assert.equal((await call('POST', '/api/call/join', { code: 'ABCDEF12', camera: true }, player)).body.camera, false);
  const page = await call('POST', '/api/plus/subscribe', {}, player);
  await call('POST', '/api/plus/confirm', { session: new URL(page.body.url).searchParams.get('plus') }, player);
  assert.equal((await call('POST', '/api/call/join', { code: 'ABCDEF12' }, player)).body.camera, true);
  // Four people are in: the fifth is refused in plain words, one who is already in may come again.
  for (const id of ['dev-player', 'a', 'b', 'c']) calls.enter('game_ABCDEF12', id);
  r = await call('POST', '/api/call/join', { code: 'ABCDEF12' }, await login('nova@dev.local'));
  assert.equal(r.status, 409);
  assert.equal(r.body.error, 'call_full');
  assert.match(r.body.message, /4 people/);
  assert.equal((await call('POST', '/api/call/join', { code: 'ABCDEF12' }, player)).status, 200);
  // Twenty rooms of ours are open: no twenty-first, and a room that exists can still be entered.
  for (let i = 1; i < CALL_MAX_ROOMS; i++) await calls.open(`game_ROOM${String(i).padStart(4, '0')}`);
  for (const name of calls.live.keys()) await db.run(`insert into game_call_rooms(room, at) values (?, ?) on conflict(room) do nothing`, name, new Date().toISOString());
  r = await call('POST', '/api/call/join', { code: 'ONEMORE1' }, player);
  assert.equal(r.status, 503);
  assert.equal(r.body.error, 'call_busy');
  assert.equal(calls.live.has('game_ONEMORE1'), false);
  assert.equal((await call('POST', '/api/call/join', { code: 'ROOM0001' }, player)).status, 200);
  // The call server closed a room long ago: its place is free again.
  calls.live.delete('game_ROOM0002');
  await db.run(`update game_call_rooms set at = '2020-01-01T00:00:00.000Z' where room = 'game_ROOM0002'`);
  assert.equal((await call('POST', '/api/call/join', { code: 'ONEMORE1' }, player)).status, 200);
});

test('the call server: passes say exactly what is allowed, and only rooms of ours are touched', async () => {
  const asked: { url: string; grant: any; body: any }[] = [];
  const read = (token: string) => JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString());
  const send = (async (url: string, init: RequestInit) => {
    asked.push({ url: String(url), grant: read(String(new Headers(init.headers).get('authorization')).slice(7)).video, body: JSON.parse(String(init.body)) });
    if (String(url).endsWith('/ListRooms')) return Response.json({ rooms: [{ name: 'game_AAAAAA11', numParticipants: 2 }, { name: 'meeting-of-others', numParticipants: 9 }, { name: 'game_BBBBBB22', num_participants: 1 }] });
    if (String(url).endsWith('/ListParticipants')) return Response.json({ participants: [{ identity: 'u1' }, { identity: 'u2' }] });
    return Response.json({});
  }) as typeof fetch;
  const calls = livekitCalls(() => ({ url: 'wss://lk.test/', key: 'APIkey', secret: 'secret-secret-secret-secret-1234' }), send);
  assert.deepEqual(await calls.rooms(), [{ name: 'game_AAAAAA11', people: 2 }, { name: 'game_BBBBBB22', people: 1 }]);
  assert.equal(asked[0].url, 'https://lk.test/twirp/livekit.RoomService/ListRooms');
  assert.deepEqual(asked[0].grant, { roomList: true });
  await calls.open('game_AAAAAA11');
  assert.deepEqual(asked[1].body, { name: 'game_AAAAAA11', emptyTimeout: 60, maxParticipants: 4 });
  assert.deepEqual(await calls.people('game_AAAAAA11'), ['u1', 'u2']);
  await assert.rejects(calls.open('meeting-of-others'));
  await assert.rejects(calls.people('meeting-of-others'));
  await assert.rejects(calls.pass({ room: 'meeting-of-others', identity: 'u1', name: 'U', camera: true }));
  const voice = read(await calls.pass({ room: 'game_AAAAAA11', identity: 'u1', name: 'Uno', camera: false }));
  assert.deepEqual([voice.iss, voice.sub, voice.name, voice.video.room, voice.video.roomJoin], ['APIkey', 'u1', 'Uno', 'game_AAAAAA11', true]);
  assert.deepEqual(voice.video.canPublishSources, ['microphone']);
  assert.ok(voice.exp - voice.nbf <= 310);
  assert.deepEqual(read(await calls.pass({ room: 'game_AAAAAA11', identity: 'u1', name: 'Uno', camera: true })).video.canPublishSources, ['microphone', 'camera', 'screen_share']);
  // The signature is the standard one: HMAC-SHA256 over head and body with the secret.
  const token = await sign('k', 's3cret', { sub: 'x' }, 60, 1_800_000_000_000);
  const { createHmac } = await import('node:crypto');
  assert.equal(token.split('.')[2], createHmac('sha256', 's3cret').update(token.split('.').slice(0, 2).join('.')).digest('base64url'));
});

test('ringing friends: only friends, three at most, answered once, missed after half a minute; the pulse tells both sides', async () => {
  let clock = new Date('2026-12-26T00:00:00Z');
  const { db, call, login } = await world({ calls: fakeCalls(), now: () => clock });
  const player = await login('player@dev.local'), nova = await login('nova@dev.local'), kai = await login('kai@dev.local');
  // Signed out, the pulse is empty and writes nothing.
  assert.deepEqual((await call('GET', '/api/pulse?playing=dew-dye')).body, { rings: [], calling: [] });
  const ring = (to: string[], who = player) => call('POST', '/api/call/ring', { code: 'ABCDEF12', game: 'dew-dye', to }, who);
  assert.equal((await ring(['dev-nova'])).status, 403);
  // Player and nova become friends: nova asks by id, player says yes.
  assert.equal((await call('POST', '/api/friends', { id: 'dev-player' }, nova)).status, 200);
  assert.equal((await call('GET', '/api/users/dev-nova', undefined, player)).body.player.friend, 'asking');
  assert.equal((await call('GET', '/api/users/dev-player', undefined, nova)).body.player.friend, 'asked');
  assert.equal((await ring(['dev-nova'])).status, 403);
  await call('POST', '/api/friends/dev-nova/accept', {}, player);
  assert.equal((await call('GET', '/api/users/dev-nova', undefined, player)).body.player.friend, 'friends');
  assert.equal((await call('POST', '/api/friends', { id: 'nobody-here' }, nova)).status, 404);
  for (const to of [[], ['a', 'b', 'c', 'd'], 'dev-nova']) assert.equal((await ring(to as string[])).status, 400);
  assert.equal((await call('POST', '/api/call/ring', { code: 'ABCDEF12', game: 'no-such-game', to: ['dev-nova'] }, player)).status, 404);
  assert.equal((await ring(['dev-nova', 'dev-kai'])).status, 403);
  assert.equal((await ring(['dev-nova'])).status, 200);
  // Nova's pages see the ring; kai's do not.
  let seen = (await call('GET', '/api/pulse', undefined, nova)).body.rings;
  assert.equal(seen.length, 1);
  assert.deepEqual([seen[0].code, seen[0].game.id, seen[0].from.id], ['ABCDEF12', 'dew-dye', 'dev-player']);
  assert.equal((await call('GET', '/api/pulse', undefined, kai)).body.rings.length, 0);
  assert.deepEqual((await call('GET', '/api/pulse?call=ABCDEF12', undefined, player)).body.calling.map((c: any) => [c.id, c.state]), [['dev-nova', 'ringing']]);
  // Only the one who was rung can answer, and only once.
  assert.equal((await call('POST', `/api/call/rings/${seen[0].id}/answer`, { accept: true }, kai)).status, 404);
  const yes = await call('POST', `/api/call/rings/${seen[0].id}/answer`, { accept: true }, nova);
  assert.deepEqual([yes.body.code, yes.body.game], ['ABCDEF12', 'dew-dye']);
  assert.equal((await call('POST', `/api/call/rings/${seen[0].id}/answer`, { accept: false }, nova)).status, 404);
  assert.equal((await call('GET', '/api/pulse', undefined, nova)).body.rings.length, 0);
  assert.equal((await call('GET', '/api/pulse?call=ABCDEF12', undefined, player)).body.calling[0].state, 'accepted');
  // Rung again and not answered: missed after half a minute, for both sides.
  await ring(['dev-nova']);
  clock = new Date(clock.getTime() + 31_000);
  assert.equal((await call('GET', '/api/pulse', undefined, nova)).body.rings.length, 0);
  assert.equal((await call('GET', '/api/pulse?call=ABCDEF12', undefined, player)).body.calling[0].state, 'missed');
  // Rung and the caller hangs up: it stops ringing.
  await ring(['dev-nova']);
  await call('POST', '/api/call/ring/stop', { code: 'ABCDEF12' }, player);
  assert.equal((await call('GET', '/api/pulse', undefined, nova)).body.rings.length, 0);
  assert.equal(Number((await db.get(`select count(*) as n from game_call_rings`))!.n), 1);
});

test('a player\'s card: games played lately for everyone, the game played now for friends, both kept on request; the Plus mark', async () => {
  let clock = new Date('2026-12-26T00:00:00Z');
  const pay = fakePay();
  const { call, login } = await world({ pay, now: () => clock });
  const player = await login('player@dev.local'), nova = await login('nova@dev.local'), kai = await login('kai@dev.local');
  await call('POST', '/api/friends', { id: 'dev-player' }, nova);
  await call('POST', '/api/friends/dev-nova/accept', {}, player);
  await call('POST', '/api/games/dew-dye/play', {}, player);
  clock = new Date(clock.getTime() + 1000);
  await call('POST', '/api/games/meteor/play', {}, player);
  await call('GET', '/api/pulse?playing=meteor', undefined, player);
  const card = async (who?: string) => (await call('GET', '/api/users/dev-player', undefined, who)).body;
  assert.deepEqual((await card()).recent.map((g: any) => g.id), ['meteor', 'dew-dye']);
  assert.equal((await card()).playing, null);
  assert.equal((await card(kai)).playing, null);
  assert.deepEqual((await card(nova)).playing, { id: 'meteor', title: (await card(nova)).recent[0].title });
  assert.equal((await card(player)).player.friend, 'self');
  // Some minutes without a word from the page: not playing any more.
  clock = new Date(clock.getTime() + 151_000);
  assert.equal((await card(nova)).playing, null);
  // Kept to oneself: nothing for others, everything still for the player.
  await call('GET', '/api/pulse?playing=meteor', undefined, player);
  assert.equal((await call('POST', '/api/me/profile', { hidePlays: true }, player)).status, 200);
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.hidePlays, true);
  assert.deepEqual([(await card(nova)).recent.length, (await card(nova)).playing, (await card(nova)).player.hidden], [0, null, true]);
  assert.equal((await card(player)).recent.length, 2);
  await call('GET', '/api/pulse?playing=meteor', undefined, player);
  await call('POST', '/api/me/profile', { hidePlays: false }, player);
  assert.equal((await card(nova)).playing, null);
  // The Plus mark follows the subscription.
  assert.equal((await card()).player.plus, false);
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.plus, false);
  const page = await call('POST', '/api/plus/subscribe', {}, player);
  await call('POST', '/api/plus/confirm', { session: new URL(page.body.url).searchParams.get('plus') }, player);
  assert.equal((await card()).player.plus, true);
  assert.equal((await call('GET', '/api/me', undefined, player)).body.user.plus, true);
});

test('notices to the app: super admins only, one text per language, each to its readers', async () => {
  const notices = fakeNotices();
  const { call, login } = await world({ notices });
  const admin = await login('admin@dev.local'), player = await login('player@dev.local');
  assert.equal((await call('POST', '/api/admin/notices', { title: { en: 'Hi' }, text: { en: 'New games' } }, player)).status, 403);
  assert.equal((await call('GET', '/api/admin/notices', undefined, admin)).body.open, true);
  // A language with only half of its text is refused, and nothing is sent.
  assert.equal((await call('POST', '/api/admin/notices', { title: { en: 'Hi', ja: 'やあ' }, text: { en: 'New games' } }, admin)).body.error, 'bad_notice');
  assert.equal((await call('POST', '/api/admin/notices', { title: {}, text: {} }, admin)).body.error, 'bad_notice');
  assert.equal(notices.sent.length, 0);
  const r = await call('POST', '/api/admin/notices', { title: { en: 'Hi', ja: 'やあ' }, text: { en: 'New games', ja: '新しいゲーム' } }, admin);
  assert.deepEqual(r.body.sent, ['en', 'ja']);
  assert.deepEqual(notices.sent, [{ topic: 'lang_en', title: 'Hi', text: 'New games' }, { topic: 'lang_ja', title: 'やあ', text: '新しいゲーム' }]);
  assert.equal((await call('GET', '/api/admin/notices', undefined, admin)).body.sent.length, 1);
  // Without the service the page is told so.
  const closed = await world();
  const a2 = await closed.login('admin@dev.local');
  assert.equal((await closed.call('GET', '/api/admin/notices', undefined, a2)).body.open, false);
  assert.equal((await closed.call('POST', '/api/admin/notices', { title: { en: 'Hi' }, text: { en: 'x' } }, a2)).body.error, 'notices_closed');
});

test('notices to the app: the sender signs in with the service key and names the topic', async () => {
  const { privateKey, publicKey } = await crypto.subtle.generateKey({ name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify']);
  const pem = `-----BEGIN PRIVATE KEY-----\n${Buffer.from(await crypto.subtle.exportKey('pkcs8', privateKey)).toString('base64')}\n-----END PRIVATE KEY-----\n`;
  const asked: { url: string; init: RequestInit }[] = [];
  const ask = (async (url: string, init: RequestInit) => {
    asked.push({ url, init });
    return new Response(JSON.stringify(url.includes('oauth2') ? { access_token: 'pass-1' } : {}), { status: 200 });
  }) as unknown as typeof fetch;
  const at = new Date('2027-01-02T03:04:05Z');
  await firebaseNotices(() => ({ project_id: 'p-1', client_email: 'a@p-1.test', private_key: pem }), ask, () => at).send('lang_ja', 'やあ', '本文');
  const [head, body, mark] = new URLSearchParams(String(asked[0].init.body)).get('assertion')!.split('.');
  assert.ok(await crypto.subtle.verify('RSASSA-PKCS1-v1_5', publicKey, Buffer.from(mark, 'base64url'), new TextEncoder().encode(`${head}.${body}`)));
  const claims = JSON.parse(Buffer.from(body, 'base64url').toString());
  assert.equal(claims.iss, 'a@p-1.test');
  assert.equal(claims.exp - claims.iat, 600);
  assert.equal(asked[1].url, 'https://fcm.googleapis.com/v1/projects/p-1/messages:send');
  assert.equal((asked[1].init.headers as Record<string, string>).authorization, 'Bearer pass-1');
  assert.deepEqual(JSON.parse(String(asked[1].init.body)), { message: { topic: 'lang_ja', notification: { title: 'やあ', body: '本文' } } });
  const refuse = (async (url: string) => new Response('{}', { status: url.includes('oauth2') ? 200 : 403 })) as unknown as typeof fetch;
  await assert.rejects(firebaseNotices(() => ({ project_id: 'p-1', client_email: 'a@p-1.test', private_key: pem }), refuse).send('all', 'a', 'b'), /refused/);
});
