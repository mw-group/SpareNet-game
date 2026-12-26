#!/usr/bin/env node
// Make a game from one sentence by hand, without the site and its database.
//
//   node gen/cli.ts "<idea>" [--name <id>] [--landscape] [--category <name>] [--limit <dollars>] [--pictures] [--fake] [--no-build]
//
// Writes .data/studio/<id>/ (main.ts, assets/, .gen/) and builds it to dist/<id>. The run stops before a call
// that could take its cost past the limit (default 2 dollars). Keys are read from ~/keys and never printed.
// --fake uses the stand-in models and costs nothing.

import { spawnSync } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SETTINGS } from '../server/app.ts';
import { fakeModels } from './fake.ts';
import { realModels } from './models.ts';
import { generate, Stop, type Io } from './pipeline.ts';
import { CATEGORIES } from './prompts.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const flag = (name: string) => { const i = args.indexOf('--' + name); if (i < 0) return false; args.splice(i, 1); return true; };
const opt = (name: string) => { const i = args.indexOf('--' + name); return i >= 0 ? args.splice(i, 2)[1] : undefined; };
const fake = flag('fake'), landscape = flag('landscape'), withPictures = flag('pictures'), noBuild = flag('no-build');
const name = opt('name'), category = opt('category') ?? 'casual', limit = Math.round(Number(opt('limit') ?? SETTINGS.run_limit_usd.value) * 1e6);
const idea = args.join(' ').trim();
if (!idea || !CATEGORIES.includes(category) || !(limit > 0)) {
  console.error('usage: node gen/cli.ts "<idea>" [--name <id>] [--landscape] [--category <name>] [--limit <dollars>] [--pictures] [--fake] [--no-build]');
  process.exit(1);
}

const models = fake ? fakeModels() : await realModels();
if (!models) { console.error('generate: no key file found in ~/keys (game-anthropic.key). Use --fake to try the path without a key.'); process.exit(1); }
const id = (name ?? 'game-' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)).replace(/[^a-z0-9-]/gi, '-').toLowerCase();
const dir = join(root, '.data', 'studio', id);
let spent = 0, reserved = 0;
const io: Io = {
  root, dir, models: withPictures ? models : { text: models.text },
  model: { plan: SETTINGS.model_plan.value, code: SETTINGS.model_code.value, review: SETTINGS.model_review.value, image: SETTINGS.model_image.value },
  redraws: Number(SETTINGS.image_redraws.value) || 0,
  note: (n) => console.log(`generate: ${n.step} ${n.code}${n.data ? ' ' + JSON.stringify(n.data) : ''}`),
  prompt: () => {},
  reserve(micro) { if (spent + reserved + micro > limit) throw new Stop('limit'); reserved += micro; },
  spend(micro, held) { reserved -= held; spent += micro; },
  async build() {
    if (noBuild) return { ok: true, log: '' };
    const r = spawnSync(process.execPath, [join(root, 'tools', 'build.mjs'), join(dir, 'main.ts'), '--out', join(root, 'dist', id), '--work', join(root, '.work', id)], { cwd: root, encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 });
    return { ok: r.status === 0, log: (r.stdout ?? '') + (r.stderr ?? '') + (r.error ? r.error.message : '') };
  },
};
try {
  const out = await generate(io, { idea, category, orientation: landscape ? 'landscape' : 'portrait' });
  console.log(`generate: ok -> ${dir}${noBuild ? '' : ` and dist/${id}`}; review: ${out.review?.verdict ?? 'none'}`);
} catch (e) {
  console.error(`generate: stopped (${e instanceof Stop ? e.code : 'fault'}): ${(e as Error).message}`);
  process.exitCode = 2;
} finally {
  console.log(`generate: cost $${(spent / 1e6).toFixed(4)}`);
}
