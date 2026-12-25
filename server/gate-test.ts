// node --test server/gate-test.ts
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handle, type Deps } from './app.ts';
import { gate, rotate, sweep, type GateDeps } from './gate.ts';
import { openLocal } from './local.ts';
import { seed } from './seed.ts';

const PLAY = 'https://play.test';

async function world(start = '2026-12-25T03:00:00Z') {
  const db = openLocal(':memory:');
  await seed(db, { demo: true });
  const clock = { at: Date.parse(start) };
  const now = () => new Date(clock.at);
  const deps: Deps = { db, devLogin: true, now };
  const gateDeps: GateDeps = { db, master: 'test-master', now, ip: () => '203.0.113.9' };
  const site = async (method: string, path: string, body?: unknown, cookie?: string) => {
    const res = await handle(new Request('http://site.test' + path, { method, body: body === undefined ? undefined : JSON.stringify(body), headers: { ...(body === undefined ? {} : { 'content-type': 'application/json' }), ...(cookie ? { cookie } : {}) } }), deps);
    return { status: res.status, body: (await res.json()) as any, cookie: (res.headers.get('set-cookie') ?? '').split(';')[0] };
  };
  const ask = async (path: string, body?: unknown, origin: string | null = PLAY, more: Record<string, string> = {}) => {
    const res = await gate(new Request(PLAY + '/gate' + path, { method: body === undefined ? 'GET' : 'POST', body: body === undefined ? undefined : JSON.stringify(body), headers: { ...(origin ? { origin } : {}), ...more } }), gateDeps);
    return { status: res.status, body: (await res.json().catch(() => null)) as any, headers: res.headers };
  };
  const login = async (email: string) => (await site('POST', '/api/auth/dev-login', { email })).cookie;
  const hours = (n: number) => { clock.at += n * 3_600_000; };
  return { db, site, ask, login, hours, gateDeps, clock };
}

test('a guest starts a play: a token, no saves, and a row for the play', async () => {
  const { db, ask } = await world();
  const r = await ask('/start', { game: 'meteor', version: 'v1' });
  assert.equal(r.status, 200);
  assert.equal(r.body.level, 'weak');
  assert.equal(r.body.user, null);
  assert.deepEqual(r.body.saves, []);
  assert.match(r.body.token, /^[\w-]+\.[\w-]+$/);
  const run = (await db.get(`select game_id, version, user_id, origin from game_runs`)) as any;
  assert.deepEqual({ ...run }, { game_id: 'meteor', version: 'v1', user_id: null, origin: PLAY });
  // A guest has nothing kept on the platform.
  assert.equal((await ask('/save', { token: r.body.token, saves: [['best', '5', 1]] })).status, 403);
});

test('a ticket from the site makes the play a signed-in one, once', async () => {
  const { site, ask, login } = await world();
  assert.equal((await site('POST', '/api/games/meteor/ticket', {})).status, 401);
  const cookie = await login('player@dev.local');
  const ticket = (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket;
  assert.match(ticket, /^[0-9a-f]{48}$/);
  const me = (await site('GET', '/api/me', undefined, cookie)).body.user.id;
  const first = await ask('/start', { game: 'meteor', ticket });
  assert.equal(first.body.user, me);
  // The same ticket again, or a ticket for another game, gives a guest.
  assert.equal((await ask('/start', { game: 'meteor', ticket })).body.user, null);
  const other = (await site('POST', '/api/games/hyakki/ticket', {}, cookie)).body.ticket;
  assert.equal((await ask('/start', { game: 'meteor', ticket: other })).body.user, null);
});

test('a ticket is good for one minute', async () => {
  const { site, ask, login, clock } = await world();
  const cookie = await login('player@dev.local');
  const ticket = (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket;
  clock.at += 61_000;
  assert.equal((await ask('/start', { game: 'meteor', ticket })).body.user, null);
});

test('saves: kept per player and game, the later writing wins, and they come back at the next start', async () => {
  const { site, ask, login } = await world();
  const cookie = await login('player@dev.local');
  const start = async (game = 'meteor') => (await ask('/start', { game, ticket: (await site('POST', `/api/games/${game}/ticket`, {}, cookie)).body.ticket })).body;
  const a = await start();
  assert.deepEqual((await ask('/save', { token: a.token, saves: [['best', '12', 1000], ['progress', '{"open":3}', 1000]] })).body.kept, 2);
  // An older writing of the same key does not replace a newer one.
  assert.equal((await ask('/save', { token: a.token, saves: [['best', '7', 500]] })).body.kept, 0);
  assert.equal((await ask('/save', { token: a.token, saves: [['best', '20', 2000]] })).body.kept, 1);
  const b = await start();
  assert.deepEqual(b.saves.sort(), [['best', '20', 2000], ['progress', '{"open":3}', 1000]]);
  // Another game of the same player has its own saves.
  assert.deepEqual((await start('hyakki')).saves, []);
});

test('saves have a size: a value that is too big is left out and counted', async () => {
  const { db, site, ask, login } = await world();
  const cookie = await login('player@dev.local');
  const a = (await ask('/start', { game: 'meteor', ticket: (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket })).body;
  const r = await ask('/save', { token: a.token, saves: [['big', 'x'.repeat(70_000), 1], ['small', '1', 1]] });
  assert.deepEqual([r.body.kept, r.body.over], [1, 1]);
  assert.equal(Number((await db.get(`select n from game_gate_reports where reason = 'save_too_big'`))!.n), 1);
});

test('a page of another address is refused, unless staff listed it', async () => {
  const { db, ask } = await world();
  assert.equal((await ask('/start', { game: 'meteor' }, 'https://copy.example')).status, 403);
  assert.equal((await ask('/start', { game: 'meteor' }, null)).status, 403);
  // A browser says where a request comes from; "cross-site" from our own address cannot happen in a browser.
  assert.equal((await ask('/start', { game: 'meteor' }, PLAY, { 'sec-fetch-site': 'cross-site' })).status, 403);
  assert.equal(Number((await db.get(`select sum(n) as n from game_gate_reports where reason = 'bad_origin'`))!.n), 3);
  await db.run(`insert into game_settings(key, value, updated_at) values ('gate_origins', 'https://partner.example', 'x')`);
  const r = await ask('/start', { game: 'meteor' }, 'https://partner.example', { 'sec-fetch-site': 'cross-site' });
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('access-control-allow-origin'), 'https://partner.example');
  // A token belongs to the address it was given to.
  const mine = (await ask('/start', { game: 'meteor' })).body.token;
  assert.equal((await ask('/renew', { token: mine }, 'https://partner.example')).status, 403);
});

test('tokens: changed ones and expired ones do not pass; a running play gets a new one', async () => {
  const { ask, hours } = await world();
  const t = (await ask('/start', { game: 'meteor' })).body.token as string;
  const [body, mark] = t.split('.');
  const forged = Buffer.from(JSON.stringify({ ...JSON.parse(Buffer.from(body, 'base64url').toString()), u: 'someone' })).toString('base64url') + '.' + mark;
  assert.equal((await ask('/renew', { token: forged })).body.error, 'bad_token');
  assert.equal((await ask('/renew', { token: 'nonsense' })).body.error, 'bad_token');
  hours(1.5);
  const next = (await ask('/renew', { token: t })).body.token;
  assert.notEqual(next, t);
  hours(1);
  assert.equal((await ask('/renew', { token: t })).body.error, 'token_expired');
  assert.equal((await ask('/renew', { token: next })).status, 200);
  // A play does not go on for ever.
  hours(24);
  assert.equal((await ask('/renew', { token: next })).status, 401);
});

test('signing keys: a new one at 0:00 Japan time, the one before stays good for a day, private halves are removed', async () => {
  // 12:00 Japan time.
  const { db, ask, hours, gateDeps } = await world('2026-12-25T03:00:00Z');
  const first = (await ask('/start', { game: 'meteor' })).body.token as string;
  const k = (t: string) => JSON.parse(Buffer.from(t.split('.')[0], 'base64url').toString()).k;
  assert.equal(k(first), 1);
  // The private half is not readable in the table.
  const row = (await db.get(`select public, secret_enc from game_sign_keys where n = 1`)) as any;
  assert.ok(row.secret_enc.length > 60 && !row.secret_enc.includes(row.public));
  hours(11.9);
  assert.equal(k((await ask('/start', { game: 'meteor' })).body.token), 1);
  hours(0.2); // past midnight in Japan
  const second = (await ask('/start', { game: 'meteor' })).body.token as string;
  assert.equal(k(second), 2);
  assert.deepEqual((await ask('/keys')).body.keys.map((x: any) => x.n), [2, 1]);
  // Calling the daily task as well changes nothing more.
  assert.deepEqual(await rotate(gateDeps), { made: false, n: 2 });
  hours(24.5); // key 1 was good until the end of the day after its own
  await ask('/start', { game: 'meteor' });
  assert.deepEqual((await ask('/keys')).body.keys.map((x: any) => x.n), [3, 2]);
  assert.equal((await db.get(`select secret_enc from game_sign_keys where n = 1`))!.secret_enc, null);
});

test('staff: a new key on request, a key taken out of use, the level of a game, the list of keys without secrets', async () => {
  const { db, site, ask, login, clock } = await world();
  const boss = await login('admin@dev.local');
  const t1 = (await ask('/start', { game: 'meteor' })).body.token;
  clock.at += 1000;
  assert.equal((await site('POST', '/api/admin/gate/rotate', {}, boss)).status, 200);
  clock.at += 61_000;
  const t2 = (await ask('/start', { game: 'meteor' })).body.token;
  assert.equal(JSON.parse(Buffer.from(t2.split('.')[0], 'base64url').toString()).k, 2);
  assert.equal((await site('POST', '/api/admin/gate/keys/1/void', {}, boss)).status, 200);
  clock.at += 61_000;
  assert.equal((await ask('/renew', { token: t1 })).body.error, 'token_expired');
  assert.equal((await ask('/renew', { token: t2 })).status, 200);
  const list = (await site('GET', '/api/admin/gate', undefined, boss)).body;
  assert.deepEqual(list.keys.map((x: any) => [x.n, x.good, x.signing]), [[2, true, true], [1, false, false]]);
  assert.ok(!JSON.stringify(list).includes('secret'));
  assert.equal(list.runs.day, 2);
  assert.equal((await site('POST', '/api/admin/games/meteor/gate', { level: 'none' }, boss)).status, 200);
  assert.deepEqual((await ask('/start', { game: 'meteor' })).body, { level: 'none' });
  assert.equal((await site('POST', '/api/admin/games/meteor/gate', { level: 'x' }, boss)).status, 400);
  const player = await login('player@dev.local');
  assert.equal((await site('GET', '/api/admin/gate', undefined, player)).status, 403);
  // The list of addresses is checked when it is saved.
  assert.equal((await site('POST', '/api/admin/settings', { values: { gate_origins: 'https://a.example, nonsense' } }, boss)).status, 400);
  assert.equal((await site('POST', '/api/admin/settings', { values: { gate_origins: 'https://a.example  https://b.example/' } }, boss)).status, 200);
  assert.equal((await db.get(`select value from game_settings where key = 'gate_origins'`))!.value, 'https://a.example,https://b.example');
});

test('too many requests from one address are slowed down; old rows are swept', async () => {
  const { db, ask, clock } = await world();
  let last = 200;
  for (let i = 0; i < 245; i++) last = (await ask('/renew', { token: 'x' })).status;
  assert.equal(last, 429);
  clock.at += 61_000;
  assert.equal((await ask('/start', { game: 'meteor' })).status, 200);
  clock.at += 31 * 86_400_000;
  await sweep(db, new Date(clock.at));
  assert.equal(Number((await db.get(`select count(*) as n from game_runs`))!.n), 0);
});

test('the hours between keys can be changed by staff without tokens going bad; without the master secret nothing is signed', async () => {
  const { db, ask, hours, gateDeps } = await world('2026-12-25T03:00:00Z');
  const k = (t: string) => JSON.parse(Buffer.from(t.split('.')[0], 'base64url').toString()).k;
  await db.run(`insert into game_settings(key, value, updated_at) values ('gate_rotate_hours', '1', 'x')`);
  assert.equal(k((await ask('/start', { game: 'meteor' })).body.token), 1);
  hours(1.1);
  assert.equal(k((await ask('/start', { game: 'meteor' })).body.token), 2);
  // Back to once a day: the numbers stored with the keys were counted in hours and are far too large now.
  await db.run(`update game_settings set value = '24' where key = 'gate_rotate_hours'`);
  hours(0.1);
  assert.equal(k((await ask('/start', { game: 'meteor' })).body.token), 2);
  // Days later every play still gets a token that passes.
  for (let day = 0; day < 3; day++) {
    hours(24);
    const t = (await ask('/start', { game: 'meteor' })).body.token;
    assert.equal(k(t), 3 + day);
    assert.equal((await ask('/renew', { token: t })).status, 200);
  }
  gateDeps.master = '';
  hours(24);
  assert.equal((await ask('/start', { game: 'meteor' })).status, 503);
  await assert.rejects(rotate(gateDeps));
  assert.equal(Number((await db.get(`select count(*) as n from game_sign_keys`))!.n), 5);
});
