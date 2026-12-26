// The generation worker: takes the jobs the studio queued, runs the pipeline on them and keeps the books.
//
// Rules it enforces in code, not by anyone watching:
// - Queued jobs run one after the other, oldest first, without anyone starting them. What keeps the cost down are the limits:
//   before every model call the most it can cost is reserved. The call is not made when the run would pass
//   its limit, when all runs together would pass the total limit, or when the creator's credit would not cover it.
// - What every call cost is written to the job at once, so the count survives a restart. Failed runs count too.
// - A run that ends without a game charges the creator nothing and leaves the game as it was.

import { spawn } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { logPrompt, markupOf, SETTINGS } from '../server/app.ts';
import type { Db } from '../server/db.ts';
import type { Models } from './models.ts';
import { edit, finishedParts, generate, Pause, redo, redoStore, redoTexts, resumeAt, Stop, type Asset, type Gate, type Io, type Note, type Notes, type Outcome, type Part } from './pipeline.ts';

export interface WorkerOptions {
  db: Db;
  /** The repository root. */
  root: string;
  models: Models;
  /** Where the sources of studio games are kept: one folder per game. Default: <root>/.data/studio. */
  studio?: string;
  /** Builds a game folder into the place the site plays it from. Default: tools/build.mjs into <root>/dist/<id>. */
  build?: (id: string, dir: string, tell?: BuildTold) => Promise<{ ok: boolean; log: string }>;
  /** Called before a job touches a game's folder: where the folders are kept elsewhere, this fetches the game's. */
  open?: (gameId: string) => Promise<void>;
  /** Called whenever a job wrote into a game's folder and when it ends: where the folders are kept elsewhere, this stores the changes. */
  keep?: (gameId: string) => Promise<void>;
  /** True once the program was told to end: the job that runs stops at its next model call and ends as interrupted. */
  halted?: () => boolean;
  /** Minutes one job may take. */
  maxMinutes?: number;
  /** How long the next part of a generation is announced before it starts by itself, in milliseconds. Default 5000. */
  countdownMs?: number;
  now?: () => Date;
  log?: (line: string) => void;
}

const usdToMicro = (v: string) => Math.round(Number(v) * 1e6);
/** The card of the board a part belongs to: its notes are written under that step. */
/** The step under which a gate's notes are kept: they go when that step is made again. */
const STEP_OF: Record<Gate, 'art' | 'build'> = { lines: 'art', build: 'build' };
const sleep = (ms: number) => new Promise((done) => setTimeout(done, ms));

/** Which of the three languages a sentence is written in, for the single title the game list shows. */
const langOf = (text: string): 'en' | 'ja' | 'zh' => (/[\u3040-\u30ff]/.test(text) ? 'ja' : /[\u4e00-\u9fff]/.test(text) ? 'zh' : 'en');

/** How far a build is, 0 to 100, and the stage it is in (see tools/build.mjs). */
export type BuildTold = (percent: number, stage: string) => void;

/**
 * Runs tools/build.mjs to its end. The tool prints its progress as lines of their own; they go to `tell` and
 * stay out of the log, which is read for the faults of the game.
 */
export function runBuildTool(root: string, args: string[], tell?: BuildTold): Promise<{ ok: boolean; log: string }> {
  return new Promise((done) => {
    const child = spawn(process.execPath, [join(root, 'tools', 'build.mjs'), ...args], { cwd: root, env: { ...process.env, MW_PROGRESS: '1' } });
    let log = '', open = '';
    child.stdout.setEncoding('utf8').on('data', (text: string) => {
      const lines = (open + text).split('\n');
      open = lines.pop() ?? '';
      for (const line of lines) {
        const m = /^progress (\d+) ([a-z]+)$/.exec(line);
        if (m) tell?.(Number(m[1]), m[2]); else log += line + '\n';
      }
    });
    child.stderr.setEncoding('utf8').on('data', (text: string) => { log += text; });
    child.on('error', (e) => done({ ok: false, log: `the build tool did not start: ${e.message}` }));
    child.on('close', (code) => done({ ok: code === 0, log: log + open }));
  });
}

function cocosBuild(root: string) {
  return (id: string, dir: string, tell?: BuildTold) => runBuildTool(root, [join(dir, 'main.ts'), '--out', join(root, 'dist', id), '--work', join(root, '.work', id)], tell);
}

export function startWorker(o: WorkerOptions) {
  const { db, root } = o;
  const studio = o.studio ?? join(root, '.data', 'studio');
  const build = o.build ?? cocosBuild(root);
  const now = () => (o.now?.() ?? new Date()).toISOString();
  const log = o.log ?? ((line: string) => console.log('[gen] ' + line));
  const setting = async (key: string) => String((await db.get(`select value from game_settings where key = ?`, key))?.value ?? SETTINGS[key].value);

  async function run(job: { id: number; user_id: string; game_id: string; kind: 'generate' | 'edit' }): Promise<void> {
    const asked = await db.get(`select version, body, step from game_prompts where job_id = ? and source = 'creator' order by id limit 1`, job.id);
    // A generation can be sent again more than once (a part made again); the newest request names the version it makes.
    const newest = await db.get(`select id, version, body, step from game_prompts where job_id = ? and source = 'creator' order by id desc limit 1`, job.id);
    const game = await db.get(`select category, orientation from game_games where id = ?`, job.game_id);
    const version = Number(newest?.version ?? 1), words = String(asked?.body ?? '');
    const dir = join(studio, job.game_id), backup = join(studio, '.undo', `${job.game_id}-${job.id}`);
    await o.open?.(job.game_id);
    // Storing must never stop a run: a fault is logged and the next call stores what this one missed.
    const keep = () => o.keep?.(job.game_id).catch((e) => log(`job ${job.id}: storing the game folder failed: ${(e as Error).message}`));
    const file = <T,>(name: string, or: T): T => { try { return existsSync(join(dir, '.gen', name)) ? (JSON.parse(readFileSync(join(dir, '.gen', name), 'utf8')) as T) : or; } catch { return or; } };
    const put = (name: string, value: unknown) => { mkdirSync(join(dir, '.gen'), { recursive: true }); writeFileSync(join(dir, '.gen', name), JSON.stringify(value) + '\n'); };

    // The creator's own markup when the company set one, otherwise the site's.
    const markup = (await markupOf(db, job.user_id)).times;
    const runLimit = usdToMicro(await setting('run_limit_usd')), totalLimit = usdToMicro(await setting('gen_total_limit_usd'));
    const before = Number((await db.get(`select coalesce(sum(cost_micro), 0) as n from game_jobs where id != ?`, job.id))!.n);
    const credit = Number((await db.get(`select coalesce(sum(delta_micro), 0) as n from game_credit_ledger where user_id = ?`, job.user_id))!.n);
    const deadline = Date.now() + (o.maxMinutes ?? 30) * 60_000;
    // A generation that was sent again goes on at the part it stopped before, or at the part the creator named.
    // What the tries before cost stays in the company's count; the creator pays for the calls that gave something,
    // which are counted beside the game together with what was charged for them already.
    const first = job.kind === 'generate';
    const earlier = first ? await db.get(`select id from game_job_events where job_id = ? and step != 'flow' order by id limit 1`, job.id) : null;
    const paid = first ? file('paid.json', { micro: 0, charged: 0 }) : { micro: 0, charged: 0 };
    let from: Part = 'plan';
    if (first) {
      // Which of the creator's requests were carried out already: a request is used once.
      const seen = file('flow.json', { prompt: 0, go: 0 });
      const again = /^rerun:(plan|art|sound|code|build)$/.exec(String(newest?.step ?? ''));
      const go = await db.get(`select id from game_job_events where job_id = ? and step = 'flow' and code = 'go' order by id desc limit 1`, job.id);
      if (again && Number(newest!.id) > seen.prompt) {
        // One part is made again, with the words the creator added to it.
        from = again[1] as Part;
        put('notes.json', { ...file<Notes>('notes.json', {}), [from]: String(newest!.body ?? '') });
      } else if (earlier) from = resumeAt(dir);
      if (existsSync(join(dir, '.gen'))) put('flow.json', { prompt: Number(newest?.id ?? 0), go: Number(go?.id ?? 0) });
    }
    if (earlier) {
      // The notes of the part that is done again, and of all after it, are taken away: the board shows them anew.
      // The notes of every part that is made now are taken away: the board shows them anew. Art, sound and program
      // are made side by side, so each one's notes go by its own step and not by their order.
      const stands = finishedParts(dir);
      const gone = from === 'plan' ? [] : ['build', ...(['art', 'sound', 'code'] as const).filter((part) => part === from || !stands.includes(part))];
      if (from === 'plan') await db.run(`delete from game_job_events where job_id = ? and step != 'flow'`, job.id);
      else await db.run(`delete from game_job_events where job_id = ? and step in (${gone.map((x) => `'${x}'`).join(', ')})`, job.id);
      await db.run(`delete from game_job_events where job_id = ? and code in ('failed', 'wait', 'summary')`, job.id);
      log(`job ${job.id} (generate ${job.game_id}) goes on at: ${from}`);
    }
    const carried = earlier ? Number((await db.get(`select cost_micro as n from game_jobs where id = ?`, job.id))?.n ?? 0) : 0;
    let good = Number(paid.micro) || 0;
    let spent = carried, reserved = 0;
    // Writes to the database are queued one after the other, so that the pipeline never waits for the books.
    let books: Promise<unknown> = Promise.resolve();
    const later = (work: () => Promise<unknown>) => { books = books.then(work).catch((e) => log(`job ${job.id}: bookkeeping failed: ${(e as Error).message}`)); };

    // How far the build is, for the bar on the workbench. The tool counts in bursts; the newest count is written
    // down twice a second at most.
    let told: { p: number; s: string } | null = null, telling: ReturnType<typeof setTimeout> | null = null;
    const tellBuild: BuildTold = (percent, stage) => {
      told = { p: Math.max(0, Math.min(100, Math.round(percent))), s: stage };
      telling ??= setTimeout(() => { telling = null; const value = JSON.stringify(told); later(() => db.run(`update game_jobs set progress = ? where id = ?`, value, job.id)); }, 500);
    };

    const io: Io = {
      root, dir, models: o.models,
      model: { plan: await setting('model_plan'), code: await setting('model_code'), review: await setting('model_review'), image: await setting('model_image') },
      redraws: Number(await setting('image_redraws')) || 0,
      note(n: Note) {
        const at = now();
        later(async () => {
          await db.run(`update game_jobs set step = ?, updated_at = ? where id = ?`, n.step, at, job.id);
          // The files a step wrote are stored before its note, so that the board finds what the note speaks of.
          await keep();
          await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, ?, ?, ?, ?)`, job.id, n.step, n.code, JSON.stringify(n.data ?? {}), at);
        });
      },
      async prompt(step, model, body) {
        // Kept before it is sent: this one is awaited.
        await books;
        await logPrompt(db, { gameId: job.game_id, userId: job.user_id, version, jobId: job.id, source: 'pipeline', step, model, body }, now());
      },
      reserve(micro) {
        const would = spent + reserved + micro;
        if (o.halted?.()) throw new Stop('service', 'interrupted: the worker was told to end');
        if (Date.now() > deadline) throw new Stop('time');
        if (would > runLimit) throw new Stop('limit');
        if (before + would > totalLimit) throw new Stop('total');
        if (Math.ceil(would * markup) > credit) throw new Stop('credit');
        reserved += micro;
      },
      spend(micro, held, lost) {
        reserved -= held;
        spent += micro;
        if (!lost) good += micro;
        const sum = spent;
        later(() => db.run(`update game_jobs set cost_micro = ? where id = ?`, sum, job.id));
      },
      build: () => { tellBuild(0, 'check'); return build(job.game_id, dir, tellBuild); },
      // What the finished parts cost is written beside them, so that a later try charges them once and nothing that was thrown away.
      partDone() { if (first) put('paid.json', { micro: good, charged: Number(paid.charged) || 0 }); },
      async gate(part) {
        await books;
        const last = (codes: string, after = 0) => db.get(`select id, code, data from game_job_events where job_id = ? and step = 'flow' and code in (${codes}) and id > ? order by id desc limit 1`, job.id, after);
        // "Only this part": the creator had one part made again and decides themselves how it goes on.
        if ((await last(`'only', 'go'`))?.code === 'only') throw new Pause(part);
        const auto = await last(`'auto'`);
        if (auto && JSON.parse(String(auto.data)).on === false) throw new Pause(part);
        // The next part is announced; unless the creator stops it in that time it starts by itself.
        const wait = o.countdownMs ?? 5000;
        if (wait <= 0) return;
        const until = Date.now() + wait;
        this.note({ step: STEP_OF[part], code: 'soon', data: { part, until: new Date(until).toISOString() } });
        await books;
        const mark = Number((await db.get(`select coalesce(max(id), 0) as n from game_job_events where job_id = ?`, job.id))!.n);
        while (Date.now() < until) {
          await sleep(Math.min(300, wait));
          const said = await last(`'pause', 'go'`, mark);
          if (said?.code === 'pause') throw new Pause(part);
          if (said?.code === 'go') break;
        }
      },
    };
    // Every game gets its pictures from the image model. Where none is connected the game is drawn with shapes in code.
    if (!o.models.image) io.models = { text: o.models.text };

    // An edit that fails must leave the game exactly as it was.
    if (job.kind === 'edit' && existsSync(dir)) { mkdirSync(join(studio, '.undo'), { recursive: true }); cpSync(dir, backup, { recursive: true }); }
    let outcome: Outcome | null = null, failure: Stop | null = null;
    try {
      // A picture or sound made again is an edit whose request names what to redo, as the site wrote it down.
      const again = /^redo:(image|sound|music):([a-z0-9][a-z0-9-]{0,39})(?::use:(\d+)|:(own))?$/.exec(String(asked?.step ?? ''));
      const shop = /^redo:store:(cover|icon)$/.exec(String(asked?.step ?? ''));
      outcome = String(asked?.step ?? '') === 'redo:texts' ? await redoTexts(io)
        : shop ? await redoStore(io, { which: shop[1] as 'cover' | 'icon', prompt: words })
        : again ? await redo(io, { kind: again[1] as 'image' | 'sound' | 'music', name: again[2], prompt: words, use: again[3] ? Number(again[3]) : undefined, own: !!again[4] })
        : job.kind === 'edit' ? await edit(io, { ask: words })
        : await generate(io, { idea: words, category: String(game?.category ?? 'casual'), orientation: game?.orientation === 'landscape' ? 'landscape' : 'portrait' }, from);
    } catch (e) {
      if (e instanceof Pause) {
        // Not a fault: the run waits before its next part until the creator says go. It is not picked up meanwhile.
        if (telling) clearTimeout(telling);
        await books;
        const at = now();
        await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, ?, 'wait', ?, ?)`, job.id, STEP_OF[e.part], JSON.stringify({ part: e.part }), at);
        await db.run(`update game_jobs set status = 'queued', progress = '', step = ?, cost_micro = ?, updated_at = ? where id = ?`, `wait:${e.part}`, spent, at, job.id);
        log(`job ${job.id} (generate ${job.game_id}) waits before: ${e.part}`);
        return;
      }
      failure = e instanceof Stop ? e : new Stop('service', (e as Error)?.message ?? String(e));
      log(`job ${job.id} (${job.kind} ${job.game_id}) stopped: ${failure.code}: ${failure.message.slice(0, 300)}`);
    }
    // A count that is still waiting to be written must not land after the run has ended.
    if (telling) clearTimeout(telling);
    await books;
    const at = now();

    if (failure || !outcome) {
      if (job.kind === 'edit' && existsSync(backup)) { rmSync(dir, { recursive: true, force: true }); cpSync(backup, dir, { recursive: true }); }
      await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, ?, 'failed', ?, ?)`, job.id, 'build', JSON.stringify({ why: failure?.code ?? 'service' }), at);
      await db.run(`update game_jobs set status = 'failed', progress = '', error = ?, cost_micro = ?, updated_at = ? where id = ?`, failure?.code ?? 'service', spent, at, job.id);
      // The words of the fault are for staff only (the company's log page); the creator sees the kind of fault.
      await db.run(`insert into game_audit(at, user_id, action, target, detail) values (?, null, 'job_failed', ?, ?)`, at, String(job.id), `${failure?.code ?? 'service'}: ${failure?.message ?? ''}`.slice(0, 500));
    } else {
      // A generation that is finished a second time (a part was made again) is charged for what was added.
      const charged = Math.max(0, Math.ceil(good * markup) - (Number(paid.charged) || 0));
      if (first) put('paid.json', { micro: good, charged: (Number(paid.charged) || 0) + charged });
      if (outcome.changed) {
        // Each version that built is kept beside the game, so that an earlier one can be brought back later.
        cpSync(dir, join(studio, '.versions', job.game_id, `v${version}`), { recursive: true });
        if (job.kind === 'generate') {
          const lang = langOf(words), [w, h] = [outcome.plan.design.width, outcome.plan.design.height];
          const standard = (outcome.plan.orientation === 'portrait' && w === 540 && h === 960) || (outcome.plan.orientation === 'landscape' && w === 960 && h === 540);
          await db.run(`update game_games set title = ?, blurb = ?, category = ?, screen_w = ?, screen_h = ? where id = ?`,
            outcome.plan.title[lang].slice(0, 60), outcome.plan.blurb[lang].slice(0, 200), outcome.plan.category, standard ? 0 : w, standard ? 0 : h, job.game_id);
        }
        await db.run(`update game_games set playable = 1, updated_at = ? where id = ?`, at, job.game_id);
        await shelve(job.user_id, job.game_id, dir, at);
        // The automatic reading of the game, for the staff member who decides about listing it.
        if (outcome.review) {
          const verdict = outcome.review.verdict === 'pass' ? 'approve' : outcome.review.verdict === 'reject' ? 'reject' : 'flag';
          const found = outcome.review.findings.map((f) => { const x = f as Record<string, unknown>; return `[${x.rule}] ${x.where}: ${x.why}`; }).join(' / ');
          await db.run(`insert into game_reviews(game_id, verdict, by_kind, note, at) values (?, ?, 'ai', ?, ?)`, job.game_id, verdict, [outcome.review.note.en, found].filter(Boolean).join(' / ').slice(0, 1000), at);
        }
      }
      // New texts for the game page take the place of the old ones and wait for the creator's yes. A game that
      // changed without new texts keeps them, but the creator has to look at them again: they may no longer fit.
      if (outcome.texts) await db.run(`update game_games set manual = ?, about = ?, manual_ok = 0, about_ok = 0 where id = ?`, JSON.stringify(outcome.texts.manual), JSON.stringify(outcome.texts.about), job.game_id);
      else if (outcome.changed) await db.run(`update game_games set manual_ok = 0, about_ok = 0 where id = ?`, job.game_id);
      if (outcome.summary) await db.run(`insert into game_job_events(job_id, step, code, data, at) values (?, 'build', ?, ?, ?)`, job.id, outcome.changed ? 'summary' : 'unchanged', JSON.stringify(outcome.summary), at);
      await db.run(`update game_versions set cost_micro = ?, model = ? where game_id = ? and n = ?`, charged, io.model.code, job.game_id, version);
      if (charged > 0) await db.run(`insert into game_credit_ledger(user_id, delta_micro, reason, ref, at) values (?, ?, ?, ?, ?)`, job.user_id, -charged, job.kind, `job:${job.id}`, at);
      await db.run(`update game_jobs set status = 'done', progress = '', cost_micro = ?, updated_at = ? where id = ?`, spent, at, job.id);
      log(`job ${job.id} (${job.kind} ${job.game_id}) done, cost $${(spent / 1e6).toFixed(4)}`);
    }
    rmSync(backup, { recursive: true, force: true });
    await keep();
  }

  /**
   * Puts the pictures of a game and its cover into its creator's asset library, where they can be used for other
   * games too. Synthesised sounds stay with their game. A stand-in for a picture that failed is left out.
   */
  async function shelve(owner: string, gameId: string, dir: string, at: string): Promise<void> {
    let made: Asset[] = [];
    try { made = JSON.parse(readFileSync(join(dir, '.gen', 'assets.json'), 'utf8')) as Asset[]; } catch { /* a game without a list has nothing to put there */ }
    const files = made.filter((a) => a.kind === 'image' && !a.placeholder).map((a) => ({ name: a.name, file: `assets/${a.file}` }));
    if (existsSync(join(dir, 'cover.png'))) files.push({ name: 'cover', file: 'cover.png' });
    if (existsSync(join(dir, 'icon.png'))) files.push({ name: 'icon', file: 'icon.png' });
    for (const f of files) {
      if (!existsSync(join(dir, f.file))) continue;
      const path = `studio/${gameId}/${f.file}`, bytes = statSync(join(dir, f.file)).size;
      const had = await db.get(`select id from game_assets where owner_id = ? and path = ?`, owner, path);
      if (had) await db.run(`update game_assets set bytes = ? where id = ?`, bytes, had.id);
      else await db.run(`insert into game_assets(owner_id, name, kind, path, bytes, created_at) values (?, ?, 'image', ?, ?, ?)`, owner, f.name, path, bytes, at);
      const id = had?.id ?? (await db.get(`select id from game_assets where owner_id = ? and path = ?`, owner, path))!.id;
      await db.run(`insert or ignore into game_asset_links(game_id, asset_id) values (?, ?)`, gameId, id);
    }
  }

  /** Runs the oldest waiting job, if there is one. True when a job was run. */
  async function once(): Promise<boolean> {
    const job = await db.get(`select id, user_id, game_id, kind from game_jobs where status = 'queued' and kind in ('generate', 'edit') and game_id is not null and (step is null or step not like 'wait:%') order by id limit 1`);
    if (!job) return false;
    // Taken only if it is still waiting: a second worker on the same database gets nothing.
    if ((await db.run(`update game_jobs set status = 'running', step = 'plan', updated_at = ? where id = ? and status = 'queued'`, now(), job.id)) !== 1) return false;
    await run(job as never);
    return true;
  }

  let timer: ReturnType<typeof setTimeout> | null = null, stopped = false, busy: Promise<unknown> = Promise.resolve();
  const loop = () => {
    if (stopped) return;
    busy = once().catch((e) => { log(`worker fault: ${(e as Error).message}`); return false; }).then((ran) => { if (!stopped) timer = setTimeout(loop, ran ? 0 : 2000); });
  };

  return {
    once,
    /** Jobs a stopped program left half done can not be picked up again; they end as failed, uncharged. */
    async recover() { await db.run(`update game_jobs set status = 'failed', error = 'interrupted', updated_at = ? where status = 'running'`, now()); },
    start() { loop(); },
    async stop() { stopped = true; if (timer) clearTimeout(timer); await busy; },
  };
}
