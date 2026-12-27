// node --test server/gate-test.ts
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handle, type Deps } from './app.ts';
import { gate, rotate, sweep, type GateDeps } from './gate.ts';
import { openLocal } from './local.ts';
import { seed } from './first.ts';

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
  // No token, no saves, no content: only a word that this page was let, which opens nothing.
  const none = (await ask('/start', { game: 'meteor' })).body;
  assert.deepEqual(Object.keys(none), ['level', 'pass']);
  assert.equal(none.level, 'none');
  assert.equal((await ask('/renew', { token: none.pass })).status, 401);
  assert.equal((await ask('/save', { token: none.pass, saves: [] })).status, 401);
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

/** Thirteen levels, five at a time, one after the other; a table of prices as one piece. */
async function withContent(db: any, version = 'v1', rank: number | 'sum' = 13000) {
  const put = (name: string, part: number, data: unknown) => db.run(`insert into game_content(game_id, version, name, part, data) values ('meteor', ?, ?, ?, ?)`, version, name, part, JSON.stringify(data));
  const levels = Array.from({ length: 13 }, (_, i) => ({ rows: 'level ' + i }));
  await put('levels', -1, { kind: 'list', count: 13, batch: 5, line: true, index: levels.map((_, i) => ({ name: 'L' + i })), limits: { score: 1000, seconds: 10, rank } });
  for (let p = 0; p < 3; p++) await put('levels', p, levels.slice(p * 5, p * 5 + 5));
  await put('prices', -1, { kind: 'one', count: 1, batch: 1, line: false, index: null, limits: null });
  await put('prices', 0, { sword: 30 });
}

test('content: the start says what there is, never the entries or the limits; parts open as the player gets on', async () => {
  const { db, ask, clock } = await world();
  await withContent(db);
  const s = (await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body;
  assert.deepEqual(Object.keys(s.content).sort(), ['levels', 'prices']);
  assert.deepEqual([s.content.levels.count, s.content.levels.batch, s.content.levels.index[2].name], [13, 5, 'L2']);
  assert.ok(!JSON.stringify(s).includes('level 0') && !JSON.stringify(s).includes('limits') && !JSON.stringify(s).includes('1000'));
  assert.deepEqual(s.progress, { r: {}, b: {} });
  const t = s.token;
  assert.deepEqual((await ask('/content', { token: t, set: 'levels', part: 0 })).body.items.map((x: any) => x.rows), ['level 0', 'level 1', 'level 2', 'level 3', 'level 4']);
  assert.deepEqual((await ask('/content', { token: t, set: 'prices', part: 0 })).body.items, { sword: 30 });
  // The second part is closed until the fifth level is won.
  assert.equal((await ask('/content', { token: t, set: 'levels', part: 1 })).body.error, 'locked');
  assert.equal((await ask('/content', { token: t, set: 'levels', part: 9 })).body.error, 'bad_part');
  assert.equal((await ask('/content', { token: t, set: 'nothing', part: 0 })).body.error, 'no_content');
  assert.equal((await ask('/result', { token: t, set: 'levels', i: 3, won: true, score: 5 })).body.error, 'locked');
  for (let i = 0; i < 5; i++) {
    clock.at += 11_000;
    const r = (await ask('/result', { token: t, set: 'levels', i, won: true, score: 100 + i })).body;
    assert.deepEqual([r.ok, r.reached, r.best], [true, i + 1, 100 + i]);
  }
  assert.equal((await ask('/content', { token: t, set: 'levels', part: 1 })).body.items[0].rows, 'level 5');
  assert.equal((await ask('/content', { token: t, set: 'levels', part: 2 })).body.error, 'locked');
  // Another build of the game has its own content, and none here.
  assert.deepEqual((await ask('/start', { game: 'meteor', version: 'v2' })).body.content, {});
});

test('results: too high or too soon is not believed, losing opens nothing, the best stays', async () => {
  const { db, ask, clock } = await world();
  await withContent(db);
  const t = (await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body.token;
  await ask('/content', { token: t, set: 'levels', part: 0 });
  // Sooner than the level can be played.
  clock.at += 2000;
  assert.deepEqual((await ask('/result', { token: t, set: 'levels', i: 0, won: true, score: 10 })).body.why, 'fast');
  clock.at += 9000;
  assert.deepEqual((await ask('/result', { token: t, set: 'levels', i: 0, won: true, score: 1001 })).body.why, 'over');
  const lost = (await ask('/result', { token: t, set: 'levels', i: 0, won: false, score: 400 })).body;
  assert.deepEqual([lost.ok, lost.reached, lost.best], [true, 0, 400]);
  clock.at += 11_000;
  const won = (await ask('/result', { token: t, set: 'levels', i: 0, won: true, score: 300 })).body;
  assert.deepEqual([won.ok, won.reached, won.best], [true, 1, 400]);
  assert.deepEqual((await db.all(`select reason, n from game_gate_reports order by reason`)).map((r: any) => [r.reason, Number(r.n)]), [['result_fast', 1], ['result_over', 1]]);
});

test('progress stays: a guest by the device, a signed-in player by the account; scores reach the ranking only through the gate', async () => {
  const { db, site, ask, login, clock } = await world();
  await withContent(db);
  const play = async (start: any) => { await ask('/content', { token: start.token, set: 'levels', part: 0 }); clock.at += 11_000; return (await ask('/result', { token: start.token, set: 'levels', i: 0, won: true, score: 50, rank: 50 })).body; };
  const guest = await play((await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body);
  assert.equal(guest.ranked, null);
  assert.deepEqual((await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body.progress.r, { levels: 1 });
  assert.deepEqual((await ask('/start', { game: 'meteor', version: 'v1', device: 'zzzzzzzz12345678' })).body.progress.r, {});
  const cookie = await login('player@dev.local');
  const mine = async () => (await ask('/start', { game: 'meteor', version: 'v1', ticket: (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket })).body;
  const first = await mine();
  assert.deepEqual(first.progress.r, {});
  assert.equal((await play(first)).ranked, 50);
  assert.deepEqual((await mine()).progress, { r: { levels: 1 }, b: { levels: { 0: 50 } } });
  // A rank above what the game can give is left out; the result itself still counts.
  const again = await mine();
  clock.at += 11_000;
  assert.equal((await ask('/result', { token: again.token, set: 'levels', i: 1, won: true, score: 60, rank: 99999 })).body.ranked, null);
  assert.equal(Number((await db.get(`select score from game_scores where game_id = 'meteor'`))!.score), 50);
  // Once the platform decides a game's results, the page can no longer hand in a score for it.
  assert.equal((await site('POST', '/api/games/meteor/score', { score: 999 }, cookie)).status, 200);
  await db.run(`update game_games set gate = 'strong' where id = 'meteor'`);
  assert.equal((await site('POST', '/api/games/meteor/score', { score: 99999 }, cookie)).body.error, 'by_gate');
});

test("rank 'sum': the ranking is the sum of the accepted bests, not what the game says", async () => {
  const { db, site, ask, login, clock } = await world();
  // Its own version: what a version holds never changes, and the gate remembers it.
  await withContent(db, 'sums', 'sum');
  const cookie = await login('player@dev.local');
  const t = (await ask('/start', { game: 'meteor', version: 'sums', ticket: (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket })).body.token;
  await ask('/content', { token: t, set: 'levels', part: 0 });
  clock.at += 11_000;
  assert.equal((await ask('/result', { token: t, set: 'levels', i: 0, won: true, score: 70, rank: 999999 })).body.ranked, 70);
  clock.at += 11_000;
  assert.equal((await ask('/result', { token: t, set: 'levels', i: 1, won: true, score: 30 })).body.ranked, 100);
});

test("open 'groups': a batch opens together, winning any entry of it opens the next batch", async () => {
  const { db, ask, clock } = await world();
  const put = (part: number, data: unknown) => db.run(`insert into game_content(game_id, version, name, part, data) values ('meteor', 'songs', 'charts', ?, ?)`, part, JSON.stringify(data));
  await put(-1, { kind: 'list', count: 9, batch: 3, line: true, group: true, index: null, limits: null });
  for (let p = 0; p < 3; p++) await put(p, [0, 1, 2].map((d) => ({ song: p, level: d })));
  const s = (await ask('/start', { game: 'meteor', version: 'songs', device: 'abcdefgh12345678' })).body;
  assert.equal(s.content.charts.group, true);
  const t = s.token;
  assert.equal((await ask('/content', { token: t, set: 'charts', part: 1 })).body.error, 'locked');
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 3, won: true, score: 1 })).body.error, 'locked');
  // Losing the first song opens nothing; all three of its levels may be played.
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 2, won: false, score: 5 })).body.reached, 0);
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 1, won: true, score: 7 })).body.reached, 3);
  assert.equal((await ask('/content', { token: t, set: 'charts', part: 1 })).body.items[2].level, 2);
  assert.equal((await ask('/content', { token: t, set: 'charts', part: 2 })).body.error, 'locked');
  // Winning another level of a song that is already cleared changes nothing.
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 0, won: true, score: 9 })).body.reached, 3);
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 5, won: true, score: 9 })).body.reached, 6);
  assert.equal((await ask('/result', { token: t, set: 'charts', i: 8, won: true, score: 9 })).body.reached, 9);
  void clock;
});

test("ahead: so many entries beyond those won are open, in any order", async () => {
  const { db, ask } = await world();
  const put = (part: number, data: unknown) => db.run(`insert into game_content(game_id, version, name, part, data) values ('meteor', 'shots', 'shots', ?, ?)`, part, JSON.stringify(data));
  await put(-1, { kind: 'list', count: 10, batch: 2, line: true, group: false, ahead: 3, index: null, limits: null });
  for (let p = 0; p < 5; p++) await put(p, [{ n: p * 2 }, { n: p * 2 + 1 }]);
  const s = (await ask('/start', { game: 'meteor', version: 'shots', device: 'abcdefgh12345678' })).body;
  assert.equal(s.content.shots.ahead, 3);
  const t = s.token, res = async (i: number, won = true) => (await ask('/result', { token: t, set: 'shots', i, won, score: 1 })).body;
  // Entries 0 to 2 are open: the second part holds entry 2, the third nothing that is open.
  assert.equal((await ask('/content', { token: t, set: 'shots', part: 1 })).body.items[0].n, 2);
  assert.equal((await ask('/content', { token: t, set: 'shots', part: 2 })).body.error, 'locked');
  assert.equal((await res(3)).error, 'locked');
  assert.equal((await res(2)).reached, 1);
  // Winning the same one again opens nothing more; one more is open now (0 to 3).
  assert.equal((await res(2)).reached, 1);
  assert.equal((await res(4)).error, 'locked');
  assert.equal((await res(3)).reached, 2);
  assert.equal((await res(0, false)).reached, 2);
  assert.equal((await ask('/content', { token: t, set: 'shots', part: 2 })).body.items[0].n, 4);
  assert.deepEqual((await ask('/start', { game: 'meteor', version: 'shots', device: 'abcdefgh12345678' })).body.progress.w, { shots: [2, 3] });
});

test('signing in on a device takes along what its guest had reached; the further of the two counts', async () => {
  const { db, site, ask, login, clock } = await world();
  await withContent(db);
  const win = async (t: string, i: number, score: number) => { clock.at += 11_000; return (await ask('/result', { token: t, set: 'levels', i, won: true, score })).body; };
  const g = (await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body.token;
  await win(g, 0, 300); await win(g, 1, 200);
  const cookie = await login('player@dev.local');
  const mine = async (device?: string) => (await ask('/start', { game: 'meteor', version: 'v1', device, ticket: (await site('POST', '/api/games/meteor/ticket', {}, cookie)).body.ticket })).body;
  // On another device first: the account has its own, shorter way and a better first level.
  const other = await mine('zzzzzzzz12345678');
  assert.deepEqual(other.progress.r, {});
  await win(other.token, 0, 500);
  const merged = (await mine('abcdefgh12345678')).progress;
  assert.deepEqual(merged, { r: { levels: 2 }, b: { levels: { 0: 500, 1: 200 } } });
  // It is kept for the account, on any device; the guest's own record is untouched.
  assert.deepEqual((await mine()).progress, merged);
  assert.deepEqual((await ask('/start', { game: 'meteor', version: 'v1', device: 'abcdefgh12345678' })).body.progress.b.levels, { 0: 300, 1: 200 });
});

// ───── the engine file ─────

const HASH = 'abcdef123456';
async function engineWorld() {
  const w = await world();
  w.gateDeps.engine = async (file) => (file === HASH + '.js' ? 'plain();' : file === HASH + '.m.js' ? 'short();' : null);
  const file = async (pass: string | null, headers: Record<string, string> = { origin: PLAY }, hash = HASH) => {
    const res = await gate(new Request(`${PLAY}/gate/engine/${hash}.js${pass === null ? '' : '?t=' + encodeURIComponent(pass)}`, { headers }), w.gateDeps);
    return { status: res.status, text: await res.text(), headers: res.headers };
  };
  const pass = async () => (await w.ask('/engine', { game: 'meteor', hash: HASH })).body.t as string;
  return { ...w, file, pass };
}

test('the engine file is given against a pass, with short names, and may be kept as long as the pass is good', async () => {
  const { ask, file } = await engineWorld();
  const p = await ask('/engine', { game: 'meteor', hash: HASH });
  assert.equal(p.status, 200);
  assert.deepEqual({ minutes: p.body.minutes, path: p.body.path }, { minutes: 120, path: `/engine/${HASH}.js` });
  const f = await file(p.body.t);
  assert.equal(f.status, 200);
  assert.equal(f.text, 'short();');
  assert.equal(f.headers.get('content-type'), 'text/javascript; charset=utf-8');
  assert.equal(f.headers.get('cache-control'), 'private, max-age=7200');
  // A script tag of the same address says where its page is instead of an origin; one that says nothing is not a browser.
  assert.equal((await file(p.body.t, { referer: PLAY + '/meteor/', 'sec-fetch-dest': 'script' })).status, 200);
});

test('no engine file without a pass, with another one, from another page, or after its time', async () => {
  const { db, ask, file, pass, hours } = await engineWorld();
  const p = await pass();
  assert.equal((await file(null)).status, 401);
  assert.equal((await file('x.y')).status, 401);
  assert.equal((await file(p, { origin: 'https://other.test' })).status, 403);
  assert.equal((await file(p, { referer: 'https://other.test/a' })).status, 403);
  assert.equal((await file(p, { origin: PLAY, 'sec-fetch-dest': 'document' })).status, 403);
  // A pass is for one engine file, and a play's token is not a pass.
  assert.equal((await file(p, { origin: PLAY }, '123456abcdef')).status, 401);
  const token = (await ask('/start', { game: 'meteor', version: 'v1' })).body.token;
  assert.equal((await file(token)).status, 401);
  // Nor does a pass open what a token opens.
  assert.equal((await ask('/content', { token: p, set: 'levels', i: 0 })).status, 401);
  assert.equal((await ask('/renew', { token: p })).status, 401);
  assert.equal((await ask('/engine', { game: 'meteor', hash: HASH }, null)).status, 403);
  assert.equal((await ask('/engine', { game: 'no-such-game', hash: HASH })).status, 404);
  assert.equal((await ask('/engine', { game: 'meteor', hash: '../x' })).status, 404);
  hours(3);
  assert.equal((await file(p)).status, 401);
  // What was refused is counted, as for every other question at the gate.
  const seen = (await db.all(`select reason from game_gate_reports`)).map((r: any) => r.reason);
  assert.ok(seen.includes('bad_token') && seen.includes('bad_origin') && seen.includes('token_expired'));
});

test('the two ways back: the file as it was built, and the file without a pass', async () => {
  const { db, file, pass, gateDeps } = await engineWorld();
  const p = await pass();
  await db.run(`insert into game_settings(key, value, updated_at) values ('gate_engine_form', 'plain', '2026-12-25')`);
  assert.equal((await file(p)).text, 'plain();');
  await db.run(`insert into game_settings(key, value, updated_at) values ('gate_engine_pass', 'off', '2026-12-25')`);
  assert.equal((await file(null, {})).status, 200);
  // A file that is not there, and a service that keeps no engine files.
  assert.equal((await file(null, {}, '0123456789ab')).status, 404);
  gateDeps.engine = undefined;
  assert.equal((await file(p)).status, 404);
});

test('mixed engine files take turns by the week; "names" gives the one that only has short names', async () => {
  const { db, file, pass, hours, gateDeps } = await engineWorld();
  const files: Record<string, string> = { [HASH + '.js']: 'plain();', [HASH + '.m.js']: 'short();', [HASH + '.m0.js']: 'mix0();', [HASH + '.m1.js']: 'mix1();',
    [HASH + '.mixes.json']: JSON.stringify({ files: [HASH + '.m0.js', HASH + '.m1.js', '../other.js', HASH + '.m.json'] }) };
  gateDeps.engine = async (name) => files[name] ?? null;
  const now = async () => (await file(await pass())).text;
  const first = await now();
  assert.match(first, /^mix[01]\(\);$/);
  hours(1);
  assert.equal(await now(), first);
  hours(168);
  assert.notEqual(await now(), first);
  assert.match(await now(), /^mix[01]\(\);$/);
  hours(168);
  assert.equal(await now(), first);
  await db.run(`insert into game_settings(key, value, updated_at) values ('gate_engine_form', 'names', '2026-12-25')`);
  assert.equal(await now(), 'short();');
  await db.run(`update game_settings set value = 'plain' where key = 'gate_engine_form'`);
  assert.equal(await now(), 'plain();');
  // A mixed file that is listed and not there: the one with short names instead.
  await db.run(`delete from game_settings where key = 'gate_engine_form'`);
  delete files[HASH + '.m0.js']; delete files[HASH + '.m1.js'];
  assert.equal(await now(), 'short();');
});
