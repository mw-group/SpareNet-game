// node --test gen/test.ts
// The whole path with stand-in models and a stand-in build: nothing here costs money or needs a key.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { handle, type Deps } from '../server/app.ts';
import { openLocal } from '../server/local.ts';
import { seed } from '../server/first.ts';
import { fakeModels, type FakeOptions } from './fake.ts';
import { imageSize } from './models.ts';
import { textCeilingMicro, textCostMicro } from './prices.ts';
import { prompts } from './prompts.ts';
import { effectWav, tuneWav } from './synth.ts';
import { startWorker } from './worker.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const FENCE = '`'.repeat(3);

async function world(fake: FakeOptions & { countdownMs?: number } = {}, build?: (id: string, dir: string) => Promise<{ ok: boolean; log: string }>) {
  const db = openLocal(':memory:');
  await seed(db, { demo: true });
  mkdirSync(join(root, '.data'), { recursive: true });
  const studio = mkdtempSync(join(root, '.data', 'gen-test-'));
  // Creators' own files, kept in memory.
  const own = new Map<string, Uint8Array>();
  const deps: Deps = { db, devLogin: true, studioFile: async (id, file) => (existsSync(join(studio, id, file)) ? new Uint8Array(readFileSync(join(studio, id, file))) : null),
    studioTree: async (id) => (existsSync(join(studio, id)) ? (readdirSync(join(studio, id), { recursive: true }) as string[]).filter((f) => statSync(join(studio, id, f)).isFile()).map((f) => ({ path: f.split('\\').join('/'), bytes: statSync(join(studio, id, f)).size })) : []),
    studioPut: async (id, file, bytes) => { mkdirSync(dirname(join(studio, id, file)), { recursive: true }); writeFileSync(join(studio, id, file), bytes); },
    uploads: { get: async (owner, file) => own.get(owner + '/' + file) ?? null, put: async (owner, file, bytes) => { own.set(owner + '/' + file, bytes); }, drop: async (owner, file) => { own.delete(owner + '/' + file); } } };
  const call = async (method: string, path: string, body?: unknown, cookie?: string) => {
    const res = await handle(new Request('http://site.test' + path, { method, body: body === undefined ? undefined : JSON.stringify(body),
      headers: { ...(body === undefined ? {} : { 'content-type': 'application/json' }), ...(cookie ? { cookie } : {}) } }), deps);
    return { status: res.status, body: (await res.json()) as any };
  };
  /** A request whose body is a file. */
  const send = async (path: string, bytes: Uint8Array, cookie?: string) => {
    const res = await handle(new Request('http://site.test' + path, { method: 'POST', body: bytes as BodyInit, headers: { 'content-type': 'application/octet-stream', 'content-length': String(bytes.length), ...(cookie ? { cookie } : {}) } }), deps);
    return { status: res.status, body: (await res.json()) as any };
  };
  const login = async (email: string) => {
    const res = await handle(new Request('http://site.test/api/auth/dev-login', { method: 'POST', body: JSON.stringify({ email }), headers: { 'content-type': 'application/json' } }), deps);
    return (res.headers.get('set-cookie') ?? '').split(';')[0];
  };
  // Inside the repository, as the real studio folder is: a game reaches the engine API by a relative path.
  after(() => rmSync(studio, { recursive: true, force: true }));
  const models = fakeModels(fake);
  const builds: string[] = [];
  // The worker of these tests has no image model, except where pictures are what a test is about.
  let withImages = false;
  const used = { get text() { return models.text; }, get image() { return withImages ? models.image : undefined; } };
  const choice = { set pictures(on: boolean) { withImages = on; } };
  const worker = startWorker({ db, root, models: used, studio, countdownMs: fake.countdownMs ?? 0, log: (l) => { if (process.env.GEN_TEST_LOG) console.log(l); }, build: build ?? (async (id) => { builds.push(id); return { ok: true, log: 'built' }; }) });
  const creator = await login('nova@dev.local'), admin = await login('admin@dev.local');
  /** Queues a new game and, unless told otherwise, has the worker run it. */
  const make = async (idea = 'Catch falling stars with a basket', run = true) => {
    const made = await call('POST', '/api/studio/games', { idea, category: 'arcade', orientation: 'portrait' }, creator);
    assert.equal(made.status, 201);
    if (run) assert.equal(await worker.once(), true);
    return made.body as { id: string; job: number };
  };
  const job = async (id: number) => (await call('GET', `/api/studio/jobs/${id}`, undefined, creator)).body as { job: any; events: any[] };
  const balance = async () => (await call('GET', '/api/studio/credit', undefined, creator)).body.balanceMicro as number;
  return { db, call, send, own, creator, admin, studio, models, builds, worker, make, job, balance, choice };
}

test('a queued job runs without anyone starting it and becomes a playable draft', async () => {
  const w = await world();
  const before = await w.balance();
  const made = await w.make(undefined, false);
  assert.equal((await w.job(made.job)).job.status, 'queued');
  assert.equal(w.models.calls.length, 0);
  assert.equal(await w.worker.once(), true);

  const { job, events } = await w.job(made.job);
  assert.equal(job.status, 'done');
  assert.deepEqual([...new Set(events.map((e) => e.step))].sort(), ['art', 'build', 'code', 'plan', 'sound', 'texts']);
  assert.ok(events.some((e) => e.code === 'reviewed' && e.data.verdict === 'pass'));
  // Pictures are off unless the company turns them on: no image call and no art direction, the game is drawn with shapes.
  assert.deepEqual(w.models.calls.map((c) => c.step), ['planner', 'sound', 'programmer', 'writer', 'reviewer']);
  assert.ok(existsSync(join(w.studio, made.id, 'main.ts')));
  assert.ok(existsSync(join(w.studio, made.id, 'assets', 'sfx', 'catch.wav')));
  assert.ok(existsSync(join(w.studio, '.versions', made.id, 'v1', 'main.ts')));
  assert.deepEqual(w.builds, [made.id]);

  const game = (await w.call('GET', '/api/studio/games', undefined, w.creator)).body.games.find((g: any) => g.id === made.id);
  assert.equal(game.playable, true);
  assert.equal(game.status, 'draft');
  assert.equal(game.title, 'Star Catcher (test)');
  // Five calls of 0.01 dollars each cost us 0.05; the creator pays twice that (the site's markup of 100 percent).
  assert.equal(before - (await w.balance()), 100_000);
  const listed = (await w.call('GET', '/api/admin/jobs', undefined, w.admin)).body;
  assert.equal(listed.jobs[0].cost_micro, 50_000);
  assert.equal(listed.spentMicro, 50_000);
  // Every prompt was kept before it was sent.
  const kept = await w.db.all(`select step from game_prompts where job_id = ? and source = 'pipeline' order by id`, made.job);
  assert.deepEqual(kept.map((r) => r.step), ['planner', 'sound-designer', 'programmer', 'writer', 'reviewer']);
  // The manual and the description were written from the finished game and wait for the creator's yes.
  const board = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.deepEqual(Object.keys(board.texts.manual), ['en', 'ja', 'zh']);
  assert.match(board.texts.about.zh, /星星/);
  assert.deepEqual([board.texts.manualOk, board.texts.aboutOk], [false, false]);
  assert.equal((await w.db.get(`select verdict from game_reviews where game_id = ? and by_kind = 'ai'`, made.id))!.verdict, 'approve');
  // Only what is new comes back when the page names the last line it has.
  assert.equal((await w.call('GET', `/api/studio/jobs/${made.job}?after=${events[events.length - 1].id}`, undefined, w.creator)).body.events.length, 0);
});

test('a Japanese sentence gives the game its Japanese title; pictures are drawn when turned on', async () => {
  const w = await world();
  w.choice.pictures = true;
  const made = await w.make('かごで星をあつめるゲーム');
  assert.equal((await w.job(made.job)).job.status, 'done');
  // Four pictures for the game, and the cover the site's lists show.
  assert.equal(w.models.calls.filter((c) => c.step === 'image').length, 5);
  assert.deepEqual([...readFileSync(join(w.studio, made.id, 'cover.png')).subarray(0, 4)], [137, 80, 78, 71]);
  // The store picture has the size the listed games use, whatever the image model returned; no icon was made unasked.
  const size = (file: string) => { const b = readFileSync(join(w.studio, made.id, file)); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
  assert.deepEqual(size('cover.png'), [1280, 720]);
  assert.equal(existsSync(join(w.studio, made.id, 'icon.png')), false);
  const board = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.ok(board.cover && !board.icon && /16:9/.test(board.store.cover) && /App icon/.test(board.store.icon));
  // The creator asks for the icon: one more picture, square, and the game is built again without a program call.
  const texts = w.models.calls.filter((c) => c.step !== 'image').length;
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'store', name: 'icon' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  assert.equal(w.models.calls.filter((c) => c.step === 'image').length, 6);
  assert.equal(w.models.calls.filter((c) => c.step !== 'image').length, texts);
  assert.deepEqual(size('icon.png'), [1024, 1024]);
  assert.equal((await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body.icon, true);
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'store', name: 'logo' }, w.creator)).status, 400);
  // The project's files as a list: names and sizes, without the working notes, and only for the owner.
  const tree = (await w.call('GET', `/api/studio/games/${made.id}/tree`, undefined, w.creator)).body.files as { path: string; bytes: number }[];
  assert.deepEqual(tree.map((f) => f.path), ['assets/img/basket.png', 'assets/img/heart.png', 'assets/img/spark.png', 'assets/img/star.png', 'assets/sfx/catch.wav', 'cover.png', 'icon.png', 'main.ts']);
  assert.ok(tree.every((f) => f.bytes > 0));
  assert.equal((await w.call('GET', `/api/studio/games/${made.id}/tree`, undefined, w.admin)).status, 200);
  // Where no image model is connected a game gets none of that and is drawn with shapes in code.
  w.choice.pictures = false;
  const plain = await w.make('Catch falling leaves with a hat');
  assert.equal((await w.job(plain.job)).job.status, 'done');
  assert.equal(w.models.calls.filter((c) => c.step === 'image').length, 6);
  assert.equal(existsSync(join(w.studio, plain.id, 'cover.png')), false);
  // What the image model made is in the creator's asset library, each with the game it was made for; the game
  // made without an image model added nothing. Nobody else gets the file of one.
  const mine = ((await w.call('GET', '/api/studio/assets', undefined, w.creator)).body.assets as any[]).filter((x) => x.preview);
  assert.deepEqual(mine.map((x) => x.name).sort(), ['basket', 'cover', 'heart', 'icon', 'spark', 'star']);
  assert.ok(mine.every((x) => x.kind === 'image' && x.used === 1 && x.bytes > 0 && x.game === 'ほしあつめ（テスト）'));
  assert.equal((await w.call('GET', `/api/studio/assets/${mine[0].id}/file`, undefined, w.admin)).status, 403);
  assert.deepEqual([...readFileSync(join(w.studio, made.id, 'assets', 'img', 'star.png')).subarray(0, 4)], [137, 80, 78, 71]);
  assert.equal((await w.db.get(`select title from game_games where id = ?`, made.id))!.title, 'ほしあつめ（テスト）');
});

test('limits stop a run before the call that would pass them, and a failed run charges nothing', async () => {
  const w = await world();
  const before = await w.balance();
  await w.call('POST', '/api/admin/settings', { values: { run_limit_usd: '0.1' } }, w.admin);
  let made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'limit');
  assert.equal(w.models.calls.length, 0);

  // The total over all runs: 9.9 dollars are gone, the next call could cost more than the 0.1 left.
  await w.call('POST', '/api/admin/settings', { values: { run_limit_usd: '2' } }, w.admin);
  await w.db.run(`update game_jobs set cost_micro = 9900000 where id = ?`, made.job);
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'total');
  await w.db.run(`update game_jobs set cost_micro = 0`);

  // The creator's own credit.
  await w.db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, at) select id, ?, 'adjust', '2026-01-01' from game_users where email = 'nova@dev.local'`, 100_000 - before);
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'credit');
  assert.equal(w.models.calls.length, 0);
  assert.equal(await w.balance(), 100_000);
  assert.equal((await w.call('GET', '/api/studio/games', undefined, w.creator)).body.games.find((g: any) => g.id === made.id).playable, false);
});

test('a model without a known price is never called', async () => {
  const w = await world();
  await w.call('POST', '/api/admin/settings', { values: { model_plan: 'some-new-model' } }, w.admin);
  const made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'service');
  assert.equal(w.models.calls.length, 0);
});

test('a program with a fault goes back to the model, at most twice', async () => {
  const broken = `main.ts\n${FENCE}ts\nimport { defineGame } from '../../../engine/api/core';\nconst n: number = 'three';\nexport default defineGame(window as never);\n${FENCE}`;
  let w = await world({ answer: (step, round) => (step === 'programmer' && round === 0 ? broken : undefined) });
  let made = await w.make();
  let r = await w.job(made.job);
  assert.equal(r.job.status, 'done');
  assert.equal(r.events.filter((e) => e.code === 'fix').length, 1);
  assert.match(String((await w.db.get(`select body from game_prompts where job_id = ? and step = 'programmer:fix'`, made.job))!.body), /forbidden globals used: window/);

  w = await world({ answer: (step) => (step === 'programmer' ? broken : undefined) });
  made = await w.make();
  r = await w.job(made.job);
  assert.equal(r.job.error, 'code');
  assert.equal(w.models.calls.filter((c) => c.step === 'programmer').length, 3);
  assert.deepEqual(w.builds, []);
});

test('a failed build is repaired by the self-check step; a fault of the tools is not sent to a model', async () => {
  let n = 0;
  const fixed = JSON.stringify({ result: 'fixed', faults: [], summary: 'x',
    files: [{ path: 'main.ts', content: `import { defineGame, type Ctx } from '../../../engine/api/core';\nexport default defineGame({ screen: { width: 540, height: 960, orientation: 'portrait' }, assets: {}, actions: {}, start: 'a', scenes: { a: { enter(ctx: Ctx) { ctx.ui.text({ anchor: 'center', text: 'ok', size: 30 }); } } } });\n` }] });
  let w = await world({ answer: (step) => (step === 'self-check' ? fixed : undefined) }, async () => (++n === 1 ? { ok: false, log: 'main.ts(3,1): error TS2304: something' } : { ok: true, log: '' }));
  let made = await w.make();
  assert.equal((await w.job(made.job)).job.status, 'done');
  assert.equal(n, 2);
  assert.match(readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8'), /text: 'ok'/);

  w = await world({}, async () => ({ ok: false, log: 'build: Cocos CLI not found' }));
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'service');
  assert.equal(w.models.calls.some((c) => c.step === 'self-check'), false);
});

test('a change request makes a second version; a failed change leaves the game as it was', async () => {
  const w = await world();
  const made = await w.make();
  const first = readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8');
  let e = await w.call('POST', `/api/studio/games/${made.id}/edit`, { ask: 'Make the stars slower' }, w.creator);
  assert.equal(e.body.version, 2);
  assert.equal(await w.worker.once(), true);
  let r = await w.job(e.body.job);
  assert.equal(r.job.status, 'done');
  assert.equal(r.events.find((x) => x.code === 'summary').data.zh, '已按要求修改（测试）。');
  const second = readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8');
  assert.match(second, /changed: Make the stars slower/);
  assert.equal(readFileSync(join(w.studio, '.versions', made.id, 'v1', 'main.ts'), 'utf8'), first);
  assert.equal((await w.db.get(`select cost_micro from game_versions where game_id = ? and n = 2`, made.id))!.cost_micro, 40_000);

  // The next change never passes the checks.
  const bad = JSON.stringify({ summary: { en: 'x' }, files: [{ path: 'main.ts', content: 'export default 1 as never as { x: typeof window };\n' }], assets_needed: [], changed: true });
  const w2 = w.models as unknown as { text: typeof w.models.text };
  const usual = w2.text;
  w2.text = async (req) => (req.system.startsWith('# Changing') ? { text: bad, raw: [], model: req.model, costMicro: 10_000 } : usual(req));
  const credit = await w.balance();
  e = await w.call('POST', `/api/studio/games/${made.id}/edit`, { ask: 'Break everything please' }, w.creator);
  await w.worker.once();
  r = await w.job(e.body.job);
  assert.equal(r.job.error, 'code');
  assert.equal(readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8'), second);
  assert.equal(await w.balance(), credit);
  // What it cost us is still counted.
  assert.equal((await w.db.get(`select cost_micro from game_jobs where id = ?`, e.body.job))!.cost_micro, 30_000);
});

test('a job the program left half done ends as failed; a cancelled job never runs', async () => {
  const w = await world();
  const a = await w.make(undefined, false), b = await w.make('Another game about boats', false);
  await w.db.run(`update game_jobs set status = 'running' where id = ?`, a.job);
  await w.worker.recover();
  assert.equal((await w.job(a.job)).job.error, 'interrupted');
  assert.equal((await w.call('POST', `/api/admin/jobs/${b.job}/cancel`, {}, w.admin)).status, 200);
  assert.equal((await w.call('POST', `/api/admin/jobs/${b.job}/cancel`, {}, w.creator)).status, 403);
  assert.equal((await w.call('POST', `/api/admin/jobs/${b.job}/cancel`, {}, w.admin)).status, 400);
  assert.equal(await w.worker.once(), false);
});

test('prompts: every slot is filled, lessons are in, the module list follows the engine', () => {
  const p = prompts(root);
  for (const text of [p.planner(), p.art(), p.sound(), p.programmer(['grid']), p.editor([]), p.selfCheck([]), p.reviewer()]) assert.doesNotMatch(text, /\{\{/);
  assert.match(p.planner(), /`grid`: Board games on a grid/);
  assert.doesNotMatch(p.planner(), /`net`/);
  assert.match(p.programmer(['grid']), /engine\/api\/grid\.ts/);
  assert.doesNotMatch(p.programmer([]), /engine\/api\/grid\.ts/);
  assert.match(p.editor([]), /Rules of the game/);
});

test('prices, picture sizes and synthesised sound', () => {
  assert.equal(textCostMicro('claude-opus-5-5', { input: 1000, output: 1000, cacheRead: 0, cacheWrite: 0 }), 24_000);
  assert.equal(textCeilingMicro('nobody-knows', 100, 100), null);
  assert.ok(textCeilingMicro('claude-opus-5-5', 60_000, 32_000)! < 1_000_000);
  assert.deepEqual([imageSize(120, 80), imageSize(64, 64), imageSize(540, 960)], ['1536x1024', '1024x1024', '1024x1536']);
  const hit = effectWav({ tones: [{ wave: 'noise', from: 2000, seconds: 0.1 }, { wave: 'sine', from: 200, to: 80, seconds: 0.25 }] });
  assert.equal(String.fromCharCode(...hit.subarray(0, 4)), 'RIFF');
  assert.equal(hit.length, 44 + Math.ceil(0.25 * 22050) * 2);
  assert.throws(() => effectWav({ tones: [] }));
  const tune = tuneWav({ bpm: 120, beats: 8, tracks: [{ wave: 'triangle', notes: [[0, 1, 60], [1, 1, 64], [7, 4, 67]] }] });
  assert.equal(tune.length, 44 + 4 * 22050 * 2);
});

test('one sound is made again from changed words, the old take is kept and can be brought back', async () => {
  const w = await world();
  const made = await w.make();
  const file = join(w.studio, made.id, 'assets', 'sfx', 'catch.wav');
  const board = async () => (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  const first = (await board()).art.sounds.find((s: any) => s.name === 'catch').prompt as string;
  const calls = w.models.calls.length;

  // Not for a thing the game does not have, not with empty words, and not with words too short.
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'nothing', prompt: 'a soft bell' }, w.creator)).body.error, 'no_asset');
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'catch', prompt: '' }, w.creator)).body.error, 'no_ask');
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'catch', prompt: 'a soft bell' }, w.admin)).status, 403);

  const asked = await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'catch', prompt: 'a soft bell, higher' }, w.creator);
  assert.equal(asked.status, 201);
  // While it waits, a second request for the same game is turned away.
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'catch', prompt: 'another one' }, w.creator)).body.error, 'busy');
  assert.equal(await w.worker.once(), true);

  let b = await board();
  const run = b.jobs[b.jobs.length - 1];
  assert.equal(run.status, 'done');
  assert.deepEqual(run.redo, { kind: 'sound', name: 'catch', use: null });
  assert.ok(run.events.some((e: any) => e.code === 'redo') && run.events.some((e: any) => e.code === 'kept'));
  // Only the sound was written again: one model call, no program, no review; the game was built once more.
  assert.deepEqual(w.models.calls.slice(calls).map((c) => c.step), ['sound']);
  assert.deepEqual(w.builds, [made.id, made.id]);
  assert.equal(b.art.sounds.find((s: any) => s.name === 'catch').prompt, 'a soft bell, higher');
  assert.deepEqual(b.old, [{ kind: 'sound', name: 'catch', k: 1, prompt: first, file: 'sfx/catch/1.wav' }]);
  assert.ok(existsSync(join(w.studio, made.id, 'old', 'sfx', 'catch', '1.wav')) && existsSync(file));
  assert.ok(existsSync(join(w.studio, '.versions', made.id, 'v2', 'main.ts')));
  assert.ok(run.costMicro > 0);

  // Back to the first take: no model call at all, the two change places.
  const back = await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'sound', name: 'catch', use: 1 }, w.creator);
  assert.equal(back.status, 201);
  assert.equal(await w.worker.once(), true);
  b = await board();
  assert.equal(b.jobs[b.jobs.length - 1].status, 'done');
  assert.equal(w.models.calls.length, calls + 1);
  assert.equal(b.art.sounds.find((s: any) => s.name === 'catch').prompt, first);
  assert.equal(b.old[0].prompt, 'a soft bell, higher');
  assert.equal(b.jobs[b.jobs.length - 1].costMicro, 0);
});

test('a picture that cannot be made again leaves the game as it was', async () => {
  const w = await world();
  w.choice.pictures = true;
  const made = await w.make();
  const file = join(w.studio, made.id, 'assets', 'img', 'star.png');
  const before = readFileSync(file);
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/redo`, { kind: 'image', name: 'star', prompt: 'a blue star' }, w.creator)).status, 201);
  // The image model is gone between the request and the run: the picture cannot be made, the run fails, nothing changed.
  w.choice.pictures = false;
  assert.equal(await w.worker.once(), true);
  const b = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.equal(b.jobs[b.jobs.length - 1].status, 'failed');
  assert.deepEqual(readFileSync(file), before);
  assert.deepEqual(b.old, []);
  assert.ok(!existsSync(join(w.studio, made.id, 'old')));
});

test('a failed generation is tried again from the part that failed; the parts before it are kept and paid once', async () => {
  const broken = `main.ts\n${FENCE}ts\nimport { defineGame } from '../../../engine/api/core';\nconst n: number = 'three';\nexport default defineGame(window as never);\n${FENCE}`;
  let bad = true;
  const w = await world({ answer: (step) => (bad && step === 'programmer' ? broken : undefined) });
  const before = await w.balance();
  const made = await w.make();
  let r = await w.job(made.job);
  assert.equal(r.job.status, 'failed');
  assert.equal(await w.balance(), before);
  const planned = readFileSync(join(w.studio, made.id, '.gen', 'plan.json'), 'utf8');
  const callsThen = w.models.calls.length;

  // Another creator's game, and a run that did not fail, cannot be sent again.
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/retry`, {}, w.admin)).status, 403);
  bad = false;
  const again = await w.call('POST', `/api/studio/games/${made.id}/retry`, {}, w.creator);
  assert.equal(again.status, 200);
  assert.equal(again.body.job, made.job);
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/retry`, {}, w.creator)).body.error, 'busy');
  assert.equal(await w.worker.once(), true);

  r = await w.job(made.job);
  assert.equal(r.job.status, 'done');
  assert.equal(readFileSync(join(w.studio, made.id, '.gen', 'plan.json'), 'utf8'), planned);
  const later = w.models.calls.slice(callsThen).map((c) => c.step);
  assert.equal(later.some((s) => s === 'planner' || s === 'art' || s === 'sound' || s === 'image'), false);
  assert.equal(later.filter((s) => s === 'programmer').length, 1);
  // The board shows each step once, and nothing of the failure.
  for (const [step, code] of [['plan', 'done'], ['art', 'listed'], ['code', 'start']]) assert.equal(r.events.filter((e) => e.step === step && e.code === code).length, 1, `${step} ${code}`);
  assert.equal(r.events.some((e) => e.code === 'failed'), false);
  assert.deepEqual(w.builds, [made.id]);
  // The creator pays for the plan and the lists once, and for the program that was kept.
  const paid = before - (await w.balance());
  assert.ok(paid > 0);
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/retry`, {}, w.creator)).body.error, 'no_retry');
});

test('with "all by itself" off every step waits for the creator; a step that was announced can be stopped', async () => {
  let w = await world();
  const made = await w.call('POST', '/api/studio/games', { idea: 'Catch falling stars with a basket', category: 'arcade', orientation: 'portrait', auto: false }, w.creator);
  const board = async () => (await w.call('GET', `/api/studio/games/${made.body.id}/board`, undefined, w.creator)).body;
  // Two stops: before the art, the sound and the program, which start together, and before the build.
  for (const part of ['lines', 'build']) {
    assert.equal(await w.worker.once(), true);
    const b = await board();
    assert.equal(b.flow.wait, part);
    assert.equal(b.flow.auto, false);
    // A waiting run is not taken up by itself, and nothing else can be asked of the game meanwhile.
    assert.equal(await w.worker.once(), false);
    assert.equal((await w.call('POST', `/api/studio/games/${made.body.id}/flow`, { do: 'go' }, w.admin)).status, 403);
    assert.equal((await w.call('POST', `/api/studio/games/${made.body.id}/flow`, { do: 'go' }, w.creator)).status, 200);
  }
  assert.equal(await w.worker.once(), true);
  let b = await board();
  assert.equal(b.jobs[0].status, 'done');
  assert.equal(b.flow.wait, null);
  assert.equal(w.models.calls.filter((c) => c.step === 'planner').length, 1);
  assert.equal(w.models.calls.filter((c) => c.step === 'programmer').length, 1);
  assert.equal(b.jobs[0].events.some((e: any) => e.code === 'wait' || e.step === 'flow'), false);

  // Switched on (the default) the next step is announced and starts by itself, unless it is stopped in that time.
  w = await world({ countdownMs: 700 });
  const second = await w.make(undefined, false);
  const running = w.worker.once();
  const flow = async () => (await w.call('GET', `/api/studio/games/${second.id}/board`, undefined, w.creator)).body.flow;
  let f = await flow();
  for (let i = 0; i < 100 && !f.soon; i++) { await new Promise((r) => setTimeout(r, 20)); f = await flow(); }
  assert.equal(f.soon?.part, 'lines');
  assert.ok(f.soon.leftMs > 0 && f.soon.leftMs <= 700);
  assert.equal((await w.call('POST', `/api/studio/games/${second.id}/flow`, { do: 'pause' }, w.creator)).status, 200);
  await running;
  f = await flow();
  assert.equal(f.wait, 'lines');
  assert.equal(w.models.calls.some((c) => c.step === 'sound' || c.step === 'programmer'), false);
});

test('one of the three lines is made again with the creator\'s words: only that one, then the build; a new design makes all three again', async () => {
  const w = await world();
  w.choice.pictures = true;
  const made = await w.make();
  const board = async () => (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  const afterFirst = await w.balance();
  let calls = w.models.calls.length;
  const since = () => { const out = w.models.calls.slice(calls).map((c) => c.step); calls = w.models.calls.length; return out; };

  const again = await w.call('POST', `/api/studio/games/${made.id}/rerun`, { part: 'art', note: 'Everything in warm autumn colours' }, w.creator);
  assert.equal(again.status, 201);
  assert.equal(again.body.version, 2);
  assert.equal(await w.worker.once(), true);
  let b = await board();
  // Only the art was made: its direction and its pictures. The sounds and the program stand; the run waits before the build.
  // Four pictures and the store picture; each of the four is checked once (the store picture is not).
  assert.deepEqual(since().sort(), ['art', 'image', 'image', 'image', 'image', 'image', 'picture-check', 'picture-check', 'picture-check', 'picture-check']);
  assert.equal(b.flow.wait, 'build');
  assert.deepEqual(b.flow.stale, []);
  assert.equal(b.flow.notes.art, 'Everything in warm autumn colours');
  assert.match(String((await w.db.get(`select body from game_prompts where job_id = ? and step = 'art-director' order by id desc limit 1`, made.job))!.body), /warm autumn colours/);
  assert.equal(await w.balance(), afterFirst);
  for (const [step, code] of [['plan', 'done'], ['sound', 'made'], ['code', 'done'], ['art', 'made']]) assert.equal(b.jobs[0].events.filter((e: any) => e.step === step && e.code === code).length, 1, `${step} ${code}`);

  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/flow`, { do: 'go' }, w.creator)).status, 200);
  assert.equal(await w.worker.once(), true);
  b = await board();
  assert.equal(b.jobs[0].status, 'done');
  assert.deepEqual(since(), ['reviewer']);
  // Charged once more, for what was added only.
  assert.ok(afterFirst - (await w.balance()) > 0);
  assert.equal(existsSync(join(w.studio, '.versions', made.id, 'v2', 'main.ts')), true);
  assert.equal((await w.db.all(`select 1 as x from game_credit_ledger where ref = ?`, `job:${made.job}`)).length, 2);

  // The sounds alone.
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/rerun`, { part: 'sound', note: 'Softer, like wind chimes' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  assert.deepEqual(since(), ['sound']);
  assert.match(String((await w.db.get(`select body from game_prompts where job_id = ? and step = 'sound-designer' order by id desc limit 1`, made.job))!.body), /wind chimes/);
  assert.equal((await board()).flow.wait, 'build');

  // A new design while it waits: everything made from the old one is out of date, and the three start together again.
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/rerun`, { part: 'plan', note: 'Catch falling leaves with a hat' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  b = await board();
  assert.deepEqual(since(), ['planner']);
  assert.equal(b.flow.wait, 'lines');
  assert.deepEqual(b.flow.stale, ['code']);
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/flow`, { do: 'go' }, w.creator)).status, 200);
  assert.equal(await w.worker.once(), true);
  b = await board();
  assert.equal(b.jobs[0].status, 'done');
  assert.deepEqual(since().sort(), ['art', 'image', 'image', 'image', 'image', 'image', 'picture-check', 'picture-check', 'picture-check', 'picture-check', 'programmer', 'reviewer', 'sound', 'writer']);
  assert.deepEqual(b.flow.stale, []);
  assert.deepEqual(b.plan.pictures.map((i: any) => i.class), ['game', 'game', 'ui', 'fx']);
});

test('a picture the check sends back is drawn again with what was wrong, as often as the setting allows', async () => {
  // The star never passes; everything else passes at once.
  const w = await world({ answer: (step, _round, user) => (step === 'picture-check' && /five-point star/.test(user) ? JSON.stringify({ ok: false, faults: ['two stars instead of one'], fix: 'Paint one single star.' }) : undefined) });
  w.choice.pictures = true;
  const made = await w.make();
  const r = await w.job(made.job);
  assert.equal(r.job.status, 'done');
  const asked = (await w.db.all(`select body from game_prompts where job_id = ? and step = 'image' order by id`, made.job)).map((p) => String(p.body)).filter((b) => /five-point star/.test(b));
  // Drawn, sent back twice (the standard setting), and the third take kept without another check.
  assert.equal(asked.length, 3);
  assert.equal(asked.filter((b) => /Do this differently: Paint one single star\./.test(b)).length, 2);
  assert.equal(w.models.calls.filter((c) => c.step === 'picture-check').length, 5);
  assert.deepEqual(r.events.filter((e) => e.code === 'image_again').map((e) => [e.data.name, e.data.k, e.data.why]), [['star', 1, 'two stars instead of one'], ['star', 2, 'two stars instead of one']]);
  assert.equal(r.events.filter((e) => e.code === 'image').length, 4);
  // With the setting at 0 nothing is checked.
  await w.db.run(`insert into game_settings(key, value, updated_by, updated_at) values ('image_redraws', '0', null, ?) on conflict(key) do update set value = excluded.value`, new Date().toISOString());
  const before = w.models.calls.length;
  await w.make('Catch falling stars with a net');
  assert.equal(w.models.calls.slice(before).some((c) => c.step === 'picture-check'), false);
});

test('pictures, sounds and the program are made side by side; a picture that fails gets a stand-in and the game still builds', async () => {
  const seen: string[] = [];
  const w = await world({ noPicture: (prompt) => prompt.includes('star'), answer: (step, _round, user) => { if (step === 'programmer') seen.push(user); return undefined; } });
  w.choice.pictures = true;
  const made = await w.make();
  const r = await w.job(made.job);
  assert.equal(r.job.status, 'done');
  // The program was asked for before the pictures were there: it is told of the files by the design.
  const order = w.models.calls.map((c) => c.step);
  assert.ok(order.indexOf('programmer') < order.lastIndexOf('image'), order.join(' '));
  assert.match(seen[0], /"file": "img\/star\.png"/);
  assert.match(seen[0], /"class": "fx"/);
  assert.equal(/placeholder/.test(seen[0]), false);
  // The three classes, each drawn to its own rule.
  const asked = (await w.db.all(`select body from game_prompts where job_id = ? and step = 'image' order by id`, made.job)).map((p) => String(p.body));
  assert.equal(asked.filter((b) => /Interface element/.test(b)).length, 1);
  assert.equal(asked.filter((b) => /Particle texture/.test(b)).length, 1);
  // The star could not be drawn: a stand-in is in its place and marked.
  const b = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.deepEqual(b.assets.filter((a: any) => a.placeholder).map((a: any) => a.name), ['star']);
  assert.deepEqual(b.art.images.map((i: any) => i.class), ['game', 'game', 'ui', 'fx']);
  assert.deepEqual([...readFileSync(join(w.studio, made.id, 'assets', 'img', 'star.png')).subarray(0, 4)], [137, 80, 78, 71]);
  assert.equal(r.events.some((e) => e.step === 'art' && e.code === 'image_failed'), true);
  assert.equal(r.events.filter((e) => (e.step === 'art' && e.code === 'made') || (e.step === 'code' && e.code === 'done')).length, 2);
});

test('when the sounds fail and the program was finished, the next try makes the sounds only', async () => {
  let bad = true;
  const w = await world({ answer: (step) => (bad && step === 'sound' ? 'not an answer' : undefined) });
  const made = await w.make();
  assert.equal((await w.job(made.job)).job.status, 'failed');
  assert.equal(w.models.calls.filter((c) => c.step === 'programmer').length, 1);
  let b = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.equal(b.jobs[0].events.some((e: any) => e.step === 'code' && e.code === 'done'), true);
  bad = false;
  const calls = w.models.calls.length;
  assert.equal((await w.call('POST', `/api/studio/games/${made.id}/retry`, {}, w.creator)).status, 200);
  assert.equal(await w.worker.once(), true);
  b = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.equal(b.jobs[0].status, 'done');
  const later = w.models.calls.slice(calls).map((c) => c.step);
  assert.equal(later.includes('sound'), true);
  assert.equal(later.some((s) => s === 'programmer' || s === 'planner' || s === 'art'), false);
  // The program's notes of the first try are still on the board.
  assert.equal(b.jobs[0].events.filter((e: any) => e.step === 'code' && e.code === 'done').length, 1);
});

test('a creator with an own markup pays by it; without one the site markup applies', async () => {
  const w = await world();
  // Half the site's markup for this creator: 0.05 of cost is charged as 0.075.
  assert.equal((await w.call('POST', '/api/admin/creators/dev-nova/markup', { percent: 50 }, w.admin)).status, 200);
  let before = await w.balance();
  await w.make();
  assert.equal(before - (await w.balance()), 75_000);
  // Back to the site's figure.
  assert.equal((await w.call('POST', '/api/admin/creators/dev-nova/markup', { percent: null }, w.admin)).status, 200);
  before = await w.balance();
  await w.make('Stack boxes as high as you can');
  assert.equal(before - (await w.balance()), 100_000);
});

test('the manual and the description: confirmed before review, changed by the creator, written again on request, kept by a build-only run', async () => {
  const w = await world();
  const made = await w.make();
  const path = `/api/studio/games/${made.id}`;
  const texts = async () => (await w.call('GET', path + '/board', undefined, w.creator)).body.texts;
  // Unconfirmed texts keep the game from review.
  const refused = await w.call('POST', path + '/submit', {}, w.creator);
  assert.deepEqual([refused.status, refused.body.error], [400, 'texts_unconfirmed']);
  // Confirming one as it stands; changing the other, which is cleaned on the way in.
  assert.equal((await w.call('POST', path + '/texts', { which: 'manual', confirm: true }, w.creator)).status, 200);
  assert.equal((await w.call('POST', path + '/texts', { which: 'about', value: { zh: '  我自己写的\n\n\n\n介绍。  ', xx: 'no such language' }, confirm: false }, w.creator)).status, 200);
  let now = await texts();
  assert.deepEqual([now.manualOk, now.aboutOk, now.about], [true, false, { zh: '我自己写的\n\n介绍。' }]);
  assert.equal((await w.call('POST', path + '/submit', {}, w.creator)).status, 400);
  // An empty text, a text of another creator's game and an unknown kind are refused.
  assert.equal((await w.call('POST', path + '/texts', { which: 'about', value: { en: '   ' }, confirm: true }, w.creator)).body.error, 'no_text');
  assert.equal((await w.call('POST', path + '/texts', { which: 'manual', value: { en: { goal: 'A goal without steps' } }, confirm: true }, w.creator)).body.error, 'no_text');
  assert.equal((await w.call('POST', path + '/texts', { which: 'title', confirm: true }, w.creator)).status, 400);
  assert.equal((await w.call('POST', path + '/texts', { which: 'about', confirm: true }, w.admin)).status, 403);
  // Written again on request: one call, no build, and both wait for a yes again.
  const calls = w.models.calls.length, builds = w.builds.length;
  assert.equal((await w.call('POST', path + '/redo', { kind: 'texts', name: 'texts' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  assert.deepEqual(w.models.calls.slice(calls).map((c) => c.step), ['writer']);
  assert.equal(w.builds.length, builds);
  now = await texts();
  assert.deepEqual([now.manualOk, now.aboutOk, Object.keys(now.about)], [false, false, ['en', 'ja', 'zh']]);
  // Both confirmed: the game goes to review, its texts are locked, and its own page shows them.
  for (const which of ['manual', 'about']) assert.equal((await w.call('POST', path + '/texts', { which, confirm: true }, w.creator)).status, 200);
  assert.equal((await w.call('POST', path + '/submit', {}, w.creator)).status, 200);
  assert.equal((await w.call('POST', path + '/texts', { which: 'about', value: { en: 'Changed behind the reviewer.' }, confirm: true }, w.creator)).body.error, 'texts_locked');
  assert.equal((await w.call('POST', path + '/redo', { kind: 'texts', name: 'texts' }, w.creator)).body.error, 'texts_locked');
  const page = (await w.call('GET', `/api/games/${made.id}`, undefined, w.creator)).body.game;
  assert.match(page.about.en, /falling stars/);
  assert.equal(page.manual.ja.steps.length, 3);
  // A change to the game keeps the texts but asks for the creator's yes again.
  await w.db.run(`update game_games set status = 'draft' where id = ?`, made.id);
  assert.equal((await w.call('POST', path + '/edit', { ask: 'Make the stars fall faster' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  now = await texts();
  assert.deepEqual([now.manualOk, now.aboutOk, Object.keys(now.manual)], [false, false, ['en', 'ja', 'zh']]);
  // Building again writes nothing anew: the program the texts were written from stands.
  const before = w.models.calls.length;
  assert.equal((await w.call('POST', path + '/rerun', { part: 'build', note: '' }, w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  assert.equal(w.models.calls.slice(before).some((c) => c.step === 'writer'), false);
});

test('online: the worker reaches the database and the game folders over HTTP, and a fresh container goes on where the last one stopped', async () => {
  const { createServer } = await import('node:http');
  const { genApi, studioFrom } = await import('./api.ts');
  const { folders, remoteBuilds, remoteDb, remoteStore } = await import('./remote.ts');
  const db = openLocal(':memory:');
  await seed(db, { demo: true });
  // What a bucket is online: keys and bytes.
  const kept = new Map<string, Uint8Array>(), built = new Map<string, number>(), live = new Map<string, string>();
  const files = {
    get: async (key: string) => kept.get(key) ?? null,
    put: async (key: string, bytes: Uint8Array) => { kept.set(key, bytes); },
    delete: async (key: string) => { kept.delete(key); },
    list: async (prefix: string) => [...kept].filter(([k]) => k.startsWith(prefix)).map(([k, v]) => ({ path: k, bytes: v.length })),
  };
  const builds = { put: async (game: string, version: string, path: string, bytes: Uint8Array) => { built.set(`${game}/${version}/${path}`, bytes.length); }, publish: async (game: string, version: string) => { live.set(game, version); } };
  const secret = 'a-secret-of-enough-length-0123';
  const server = createServer(async (req, res) => {
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c as Buffer);
    const body = req.method === 'GET' || req.method === 'HEAD' ? undefined : Buffer.concat(chunks);
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
    const out = await genApi(new Request('http://gen.test' + req.url, { method: req.method, headers, body }), req.url!.split('?')[0], { db, files, builds, secret });
    res.writeHead(out.status, Object.fromEntries(out.headers)).end(Buffer.from(await out.arrayBuffer()));
  });
  await new Promise<void>((done) => server.listen(0, '127.0.0.1', done));
  after(() => server.close());
  const base = `http://127.0.0.1:${(server.address() as { port: number }).port}`;

  // Without the secret nothing is given.
  assert.equal((await fetch(base + '/sql', { method: 'POST', body: JSON.stringify({ mode: 'all', sql: 'select 1', params: [] }) })).status, 401);
  await assert.rejects(remoteDb(base, 'a-wrong-secret-of-enough-length').all('select 1'));

  // The site reads the game folders from the bucket and wakes the worker when a job may be waiting.
  let wakes = 0;
  const deps: Deps = { db, devLogin: true, ...studioFrom(files), wake: () => { wakes++; } };
  const call = async (method: string, path: string, body?: unknown, cookie?: string) => {
    const res = await handle(new Request('http://site.test' + path, { method, body: body === undefined ? undefined : JSON.stringify(body),
      headers: { ...(body === undefined ? {} : { 'content-type': 'application/json' }), ...(cookie ? { cookie } : {}) } }), deps);
    return { status: res.status, body: (await res.json()) as any };
  };
  const creator = (await handle(new Request('http://site.test/api/auth/dev-login', { method: 'POST', body: JSON.stringify({ email: 'nova@dev.local' }), headers: { 'content-type': 'application/json' } }), deps)).headers.get('set-cookie')!.split(';')[0];

  // One container: its own disk, everything else over HTTP.
  const container = () => {
    mkdirSync(join(root, '.data'), { recursive: true });
    const studio = mkdtempSync(join(root, '.data', 'gen-test-'));
    after(() => rmSync(studio, { recursive: true, force: true }));
    const far = folders(remoteStore(base, secret), studio), out = remoteBuilds(base, secret);
    const worker = startWorker({ db: remoteDb(base, secret), root, models: { text: fakeModels().text }, studio, countdownMs: 0, log: () => {}, open: far.open, keep: far.keep,
      build: async (id) => { const v = 'b' + built.size; await out.put(id, v, 'index.html', new Uint8Array([1, 2, 3])); await out.publish(id, v); return { ok: true, log: 'built' }; } });
    return { worker, studio };
  };

  const made = await call('POST', '/api/studio/games', { idea: 'Catch falling stars with a basket', category: 'arcade', orientation: 'portrait' }, creator);
  assert.equal(made.status, 201);
  assert.equal(wakes, 1);
  const one = container();
  assert.equal(await one.worker.once(), true);
  const id = made.body.id as string;
  assert.equal((await call('GET', `/api/studio/jobs/${made.body.job}`, undefined, creator)).body.job.status, 'done');
  assert.ok(kept.has(`studio/${id}/main.ts`));
  assert.ok(kept.has(`studio/${id}/.gen/plan.json`));
  assert.equal(built.get(`${id}/${live.get(id)}/index.html`), 3);
  // The site shows the folder from the bucket.
  const tree = (await call('GET', `/api/studio/games/${id}/tree`, undefined, creator)).body.files as { path: string }[];
  assert.ok(tree.some((f) => f.path === 'main.ts'));

  // A change request is carried out by another container, which starts with an empty disk.
  const before = live.get(id);
  assert.equal((await call('POST', `/api/studio/games/${id}/edit`, { ask: 'Make the basket twice as wide' }, creator)).body.version, 2);
  assert.equal(wakes, 2);
  const two = container();
  assert.equal(existsSync(join(two.studio, id)), false);
  assert.equal(await two.worker.once(), true);
  assert.ok(existsSync(join(two.studio, id, 'main.ts')));
  assert.notEqual(live.get(id), before);
  assert.equal((await db.get(`select count(*) as n from game_versions where game_id = ?`, id))!.n, 2);
});

test('a creator the company allows brings own pictures and sounds, and puts one in place of a sound of a game', async () => {
  const w = await world();
  const png = new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, ...new Array(40).fill(1)]);
  // One second of silence: 16-bit mono at 8000 Hz, 16000 bytes a second.
  const wav = new Uint8Array(44 + 16000);
  wav.set([0x52, 0x49, 0x46, 0x46, 0, 0, 0, 0, 0x57, 0x41, 0x56, 0x45]);
  new DataView(wav.buffer).setUint32(24, 8000, true);
  new DataView(wav.buffer).setUint32(28, 16000, true);
  // Off for a new creator.
  assert.deepEqual((await w.call('GET', '/api/me', undefined, w.creator)).body.user.rights, { upload: false, sell: false });
  assert.equal((await w.send('/api/studio/assets?kind=image&name=My%20star&mine=1', png, w.creator)).body.error, 'no_upload_right');
  // The company switches each right for itself, and the switch is written down.
  assert.equal((await w.call('POST', '/api/admin/creators/dev-nova/rights', { upload: true }, w.creator)).status, 403);
  assert.equal((await w.call('POST', '/api/admin/creators/dev-nova/rights', {}, w.admin)).body.error, 'nothing');
  assert.equal((await w.call('POST', '/api/admin/creators/nobody/rights', { upload: true }, w.admin)).body.error, 'no_user');
  assert.deepEqual((await w.call('POST', '/api/admin/creators/dev-nova/rights', { upload: true }, w.admin)).body, { ok: true, upload: true, sell: false });
  assert.deepEqual((await w.call('POST', '/api/admin/creators/dev-nova/rights', { sell: true }, w.admin)).body, { ok: true, upload: true, sell: true });
  assert.deepEqual((await w.call('POST', '/api/admin/creators/dev-nova/rights', { sell: false }, w.admin)).body, { ok: true, upload: true, sell: false });
  assert.deepEqual((await w.db.all(`select detail from game_audit where action = 'creator_rights' order by id`)).map((r) => r.detail), ['upload on', 'sell on', 'sell off']);
  assert.deepEqual((await w.call('GET', '/api/me', undefined, w.creator)).body.user.rights, { upload: true, sell: false });
  const listed = (await w.call('GET', '/api/admin/creators', undefined, w.admin)).body.creators.find((c: any) => c.id === 'dev-nova');
  assert.deepEqual([listed.can_upload, listed.can_sell], [1, 0]);
  // What is taken: a PNG picture or a WAV sound, named, and declared as the creator's own.
  assert.equal((await w.send('/api/studio/assets?kind=image&name=My%20star', png, w.creator)).body.error, 'not_declared');
  assert.equal((await w.send('/api/studio/assets?kind=image&name=&mine=1', png, w.creator)).body.error, 'no_name');
  assert.equal((await w.send('/api/studio/assets?kind=data&name=x&mine=1', png, w.creator)).body.error, 'bad_kind');
  assert.equal((await w.send('/api/studio/assets?kind=image&name=x&mine=1', wav, w.creator)).body.error, 'bad_file');
  assert.equal((await w.send('/api/studio/assets?kind=sound&name=x&mine=1', png, w.creator)).body.error, 'bad_file');
  const star = await w.send('/api/studio/assets?kind=image&name=My%20star&mine=1', png, w.creator);
  const bell = await w.send('/api/studio/assets?kind=sound&name=My%20bell&mine=1', wav, w.creator);
  assert.deepEqual([star.status, bell.status], [201, 201]);
  assert.deepEqual([...w.own.keys()].sort(), [`dev-nova/${star.body.id}.png`, `dev-nova/${bell.body.id}.wav`].sort());
  const mine = (await w.call('GET', '/api/studio/assets', undefined, w.creator)).body;
  assert.equal(mine.mayUpload, true);
  assert.deepEqual(mine.assets.filter((a: any) => a.own).map((a: any) => [a.name, a.kind, a.preview, a.used]).sort(), [['My bell', 'sound', true, 0], ['My star', 'image', true, 0]]);

  // In a game: the creator's sound takes the place of one the game has. No model is asked, the game is built again.
  const made = await w.make();
  const path = `/api/studio/games/${made.id}/own`;
  assert.equal((await w.send(`${path}?kind=sound&name=nothing&asset=${bell.body.id}`, new Uint8Array(0), w.creator)).body.error, 'no_asset');
  assert.equal((await w.send(`${path}?kind=sound&name=catch&asset=${star.body.id}`, new Uint8Array(0), w.creator)).body.error, 'no_file');
  assert.equal((await w.send(`${path}?kind=sound&name=catch&asset=999999`, new Uint8Array(0), w.creator)).body.error, 'no_file');
  const calls = w.models.calls.length, builds = w.builds.length;
  const before = new Uint8Array(readFileSync(join(w.studio, made.id, 'assets', 'sfx', 'catch.wav')));
  assert.equal((await w.send(`${path}?kind=sound&name=catch&asset=${bell.body.id}`, new Uint8Array(0), w.creator)).status, 201);
  assert.equal(await w.worker.once(), true);
  assert.equal(w.models.calls.length, calls);
  assert.equal(w.builds.length, builds + 1);
  assert.deepEqual(new Uint8Array(readFileSync(join(w.studio, made.id, 'assets', 'sfx', 'catch.wav'))), wav);
  const b = (await w.call('GET', `/api/studio/games/${made.id}/board`, undefined, w.creator)).body;
  assert.equal(b.jobs[b.jobs.length - 1].status, 'done');
  assert.deepEqual(b.jobs[b.jobs.length - 1].redo, { kind: 'sound', name: 'catch', use: null });
  // What was there before is an earlier take that can be brought back; the length shown is the file's own.
  assert.equal(b.old.length, 1);
  assert.deepEqual(new Uint8Array(readFileSync(join(w.studio, made.id, 'old', b.old[0].file))), before);
  assert.equal(JSON.parse(readFileSync(join(w.studio, made.id, '.gen', 'assets.json'), 'utf8')).find((a: any) => a.name === 'catch').seconds, 1);
  // A file a game uses stays; another can be taken away.
  assert.equal((await w.call('POST', `/api/studio/assets/${bell.body.id}/delete`, {}, w.creator)).body.error, 'asset_in_use');
  assert.equal((await w.call('POST', `/api/studio/assets/${star.body.id}/delete`, {}, w.creator)).status, 200);
  assert.deepEqual([...w.own.keys()], [`dev-nova/${bell.body.id}.wav`]);
  // With the right taken back nothing more comes in.
  await w.call('POST', '/api/admin/creators/dev-nova/rights', { upload: false }, w.admin);
  assert.equal((await w.send('/api/studio/assets?kind=image&name=again&mine=1', png, w.creator)).body.error, 'no_upload_right');
  assert.equal((await w.send(`${path}?kind=sound&name=catch&asset=${bell.body.id}`, new Uint8Array(0), w.creator)).body.error, 'no_upload_right');
});
