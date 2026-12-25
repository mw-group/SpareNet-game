// Puts the website and the launch games online. Changes Cloudflare. Safe to run again.
//
//   node release.mjs            everything: storage, database, website, games
//   node release.mjs --site     without the games
//   --builder in addition       also the generation service (builder/); needs Docker running. Do this after a change
//                               of engine/, gen/, prompts/, server/ or tools/build.mjs, and once before the first release
//
// Advertising is taken from web/.env.local (see web/.env.example): the website, the games and ads.txt
// all follow it. Games are built only when their files or the engine changed since the last build, and
// uploaded only when the result differs from what is online.
//
// Uses the Cloudflare login of wrangler on this computer. The website stays closed (503) until
// its user name and password are set. This script asks for them when it runs in a terminal, and
// otherwise says how to set them; wrangler sends them straight to Cloudflare, they are never stored here.

import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { engineState } from '../tools/engine-state.mjs';
import { contentFiles, packFile } from '../tools/content.mjs';
import { COLUMNS, missingColumns } from './shared/migrate.mjs';
import { WRANGLER } from './shared/wrangler.mjs';
import { seed } from '../server/first.ts';
import { renames } from '../server/tables.ts';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..');
const siteDir = join(here, 'site');
const SITE = 'https://nendory.com';
// The launch games are the ones the seed puts into the database.
const GAMES = [];
await seed({ run: async (sql, id) => { if (/into game_games\b/.test(sql)) GAMES.push(id); return 1; } });
const folder = (game) => ['games', 'games/subgame'].map((d) => join(root, d, game)).find((d) => existsSync(join(d, 'main.ts')));

/** The newest change among a game's own files; hidden folders and Python caches do not count. */
function changedAt(dir) {
  let last = 0;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === '__pycache__') continue;
    const path = join(dir, e.name);
    last = Math.max(last, e.isDirectory() ? changedAt(path) : statSync(path).mtimeMs);
  }
  return last;
}
/** Whether dist/<game> was made from the files and the engine that are on disk now. */
function isFresh(game, dir, engine) {
  try {
    const made = JSON.parse(readFileSync(join(root, 'dist', game, 'build.json'), 'utf8'));
    return made.engine.hash === engine.hash && !made.engine.dirty && made.checked !== false && (contentFiles(dir).size === 0 || existsSync(packFile(game))) && changedAt(dir) < Date.parse(made.built);
  } catch { return false; }
}

const say = (text) => console.log(`\nrelease: ${text}`);
function fail(message) { console.error(`\nrelease: stopped. ${message}`); process.exit(1); }

/** Run a program; its output is shown only when it fails, unless show is set. */
function run(cmd, args, { cwd = here, env = {}, show = false, may = false } = {}) {
  const r = spawnSync(cmd, args, { cwd, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', WRANGLER_HIDE_BANNER: 'true', ...env }, encoding: 'utf8', stdio: show ? 'inherit' : 'pipe', maxBuffer: 64 * 1024 * 1024 });
  if (r.error) fail(`${cmd}: ${r.error.message}`);
  const out = (r.stdout ?? '') + (r.stderr ?? '');
  if (r.status !== 0 && !may) fail(`"${[cmd.split('/').pop(), ...args].join(' ')}" failed:\n${out}`);
  return { ok: r.status === 0, out, text: r.stdout ?? '' };
}
const wrangler = (args, options) => run(WRANGLER, args, options);

const [major, minor] = process.versions.node.split('.').map(Number);
if (major < 22 || (major === 22 && minor < 18)) fail(`Node.js 22.18 or newer is needed; this is ${process.versions.node}.`);
if (!WRANGLER) fail('Run "npm install" in deploy/ first.');
if (!existsSync(join(root, 'web', 'node_modules'))) fail('Run "npm install" in web/ first.');

say('checking the Cloudflare login');
const who = wrangler(['whoami', '--json'], { may: true });
if (!who.ok) fail('wrangler is not signed in. Run "npx wrangler login" in deploy/ and start again.');
const accounts = JSON.parse(who.text.slice(who.text.indexOf('{'))).accounts ?? [];
if (accounts.length !== 1 && !process.env.CLOUDFLARE_ACCOUNT_ID) {
  fail(`this login has ${accounts.length} accounts. Choose one and start again with CLOUDFLARE_ACCOUNT_ID=<id> in front:\n${accounts.map((a) => `  ${a.id}  ${a.name}`).join('\n')}`);
}
console.log(`account: ${accounts.find((a) => a.id === process.env.CLOUDFLARE_ACCOUNT_ID)?.name ?? accounts[0]?.name}`);

// Games ask the gate only when the settings name it, and games that keep their levels on the platform cannot be
// played without it. So its secret comes first; the person who owns it types it in, once and for good.
const gated = /"GATE_MASTER"/.test(wrangler(['secret', 'list', '--format', 'json'], { cwd: join(here, 'play'), may: true }).text);
if (!gated && !process.argv.includes('--site')) fail('GATE_MASTER is not set. Run "wrangler secret put GATE_MASTER" in deploy/play first (a long random text that is never changed again). Nothing was changed.');

say('storage for the games (R2 buckets game-builds and game-projects)');
for (const name of ['game-builds', 'game-projects']) {
  const bucket = wrangler(['r2', 'bucket', 'create', name], { may: true });
  if (!bucket.ok && !/already exists|10004/i.test(bucket.out)) fail(`the bucket ${name} was not created:\n${bucket.out}`);
}

// Read by Vite itself, so that games and website can never disagree about the settings.
const { loadEnv } = await import(pathToFileURL(join(root, 'web', 'node_modules', 'vite', 'dist', 'node', 'index.js')).href);
const ad = loadEnv('production', join(root, 'web'), 'VITE_AD');
const adsense = ad.VITE_AD_PROVIDER === 'adsense' && /^ca-pub-\d{6,20}$/.test(ad.VITE_ADSENSE_CLIENT ?? '');
const gameConfig = {
  ...(adsense ? { ads: { provider: 'adsense', client: ad.VITE_ADSENSE_CLIENT, test: ad.VITE_AD_TEST === 'on', frequency: ad.VITE_AD_FREQUENCY || '120s' } } : {}),
  ...(gated ? { gate: { url: '/gate' } } : {}),
};

say('address for playing games');
console.log(adsense ? `advertising: AdSense ${ad.VITE_ADSENSE_CLIENT}${ad.VITE_AD_TEST === 'on' ? ', test ads' : ''}` : 'advertising: none');
console.log(gated ? 'gate: on' : 'gate: off, GATE_MASTER is not set');
const play = /https:\/\/sparenets-game-play\.[a-z0-9.-]+\.workers\.dev/.exec(wrangler(['deploy', '--var', `CONFIG:${JSON.stringify(gameConfig)}`], { cwd: join(here, 'play') }).out)?.[0];
if (!play) fail('wrangler did not print the workers.dev address of sparenets-game-play.');
console.log(play);

// Before the website, which is bound to it.
if (process.argv.includes('--builder')) {
  say('generation service (the first image takes 10 to 20 minutes)');
  if (!run('docker', ['info'], { may: true }).ok) fail('Docker is not running. Start it and run this again.');
  wrangler(['deploy'], { cwd: join(here, 'builder') });
  const known = wrangler(['secret', 'list', '--format', 'json'], { cwd: join(here, 'builder') }).text;
  for (const name of ['ANTHROPIC_API_KEY', 'OPENAI_API_KEY']) if (!known.includes(`"${name}"`)) console.log(`not set yet: run "wrangler secret put ${name}" in deploy/builder`);
}

say('website');
run('npm', ['run', 'build'], { cwd: join(root, 'web'), env: { VITE_PLAY_ORIGIN: play, VITE_SITE_NAME: 'Nendory' } });
// Names the companies allowed to sell advertising on this address. The last field is Google's own fixed id.
if (adsense) writeFileSync(join(root, 'web', 'dist', 'ads.txt'), `google.com, ${ad.VITE_ADSENSE_CLIENT.slice(3)}, DIRECT, f08c47fec0942fa0\n`);

// As late as possible: between new names in the database and the new website the old website finds no tables.
say('database (D1 game-db)');
const findDb = () => { const t = wrangler(['d1', 'list', '--json']).text; return JSON.parse(t.slice(t.indexOf('['))).find((d) => d.name === 'game-db')?.uuid; };
if (!findDb()) wrangler(['d1', 'create', 'game-db', '--location', 'apac']);
const id = findDb() ?? fail('the database was created but is not in the list. Start again in a minute.');
const configFile = join(siteDir, 'wrangler.jsonc');
const config = readFileSync(configFile, 'utf8');
if (!config.includes(id)) {
  if (config.includes('"database_id"')) fail('site/wrangler.jsonc names a different database_id. Check it by hand.');
  writeFileSync(configFile, config.replace('"database_name": "game-db"', `"database_name": "game-db", "database_id": "${id}"`));
}
const temp = mkdtempSync(join(tmpdir(), 'game-release-'));
const seedFile = join(temp, 'seed.sql');
writeFileSync(seedFile, run(process.execPath, [join(here, 'seed-sql.mjs')]).text);
const schemaFile = join(root, 'server', 'schema.sql');
const online = () => { const t = wrangler(['d1', 'execute', 'game-db', '--remote', '--yes', '--json', '--command', COLUMNS], { cwd: siteDir }).text; return JSON.parse(t.slice(t.indexOf('[')))[0].results; };
let there = online();
const renamed = renames([...new Set(there.map((row) => row.t))]);
if (renamed.length) {
  // Kept beside the builds, outside git: it holds the accounts.
  const copy = join(root, '.work', `game-db-${new Date().toISOString().replace(/[:.]/g, '-')}.sql`);
  wrangler(['d1', 'export', 'game-db', '--remote', '--output', copy], { cwd: siteDir });
  if (!statSync(copy).size) fail('the copy of the database is empty; nothing was changed.');
  console.log(`tables get their new names (${renamed.length} steps); a copy from before is in ${copy}`);
  const file = join(temp, 'renames.sql');
  writeFileSync(file, renamed.map((line) => line + ';').join('\n'));
  wrangler(['d1', 'execute', 'game-db', '--remote', '--yes', '--file', file], { cwd: siteDir });
  there = online();
}
const columnFile = join(temp, 'columns.sql');
const added = missingColumns(readFileSync(schemaFile, 'utf8'), there);
if (added.length) { console.log(added.join('\n')); writeFileSync(columnFile, added.join('\n')); }
// Columns first: an index in the schema may already use a new one.
for (const file of [...(added.length ? [columnFile] : []), schemaFile, seedFile]) wrangler(['d1', 'execute', 'game-db', '--remote', '--yes', '--file', file], { cwd: siteDir });
rmSync(temp, { recursive: true });

wrangler(['deploy'], { cwd: siteDir });

const listed = wrangler(['secret', 'list', '--format', 'json'], { cwd: siteDir }).text;
const secrets = JSON.parse(listed.slice(listed.indexOf('['))).map((s) => s.name);
const missing = [['GATE_USER', 'user name'], ['GATE_PASS', 'password']].filter(([name]) => !secrets.includes(name));
const closed = missing.length > 0 && !process.stdin.isTTY;
if (closed) say(`still closed: set ${missing.map(([name]) => name).join(' and ')} with "wrangler secret put <name>" in deploy/site`);
else for (const [name, what] of missing) {
  say(`choose the ${what} visitors must enter, type it and press Enter`);
  wrangler(['secret', 'put', name], { cwd: siteDir, show: true });
}

say(`checking ${SITE}`);
const expected = closed ? 503 : 401;
let status = 0;
for (let i = 0; i < 36 && status !== expected; i++) {
  status = await fetch(SITE, { signal: AbortSignal.timeout(10_000) }).then((r) => r.status, () => 0);
  if (status === 200) fail(`${SITE} answers without a password. Take it offline: npx wrangler delete --name sparenets-game-site`);
  if (status !== expected) await new Promise((r) => setTimeout(r, 5000));
}
console.log(status === expected ? (closed ? 'online, and closed until the password is set' : 'online, and it asks for the password') : `not reachable yet (last answer: ${status || 'none'}). A new address can take some minutes; try it in the browser later.`);

const problems = [];
if (!process.argv.includes('--site')) {
  const engine = engineState();
  for (const [i, game] of GAMES.entries()) {
    const dir = folder(game);
    const fresh = dir && isFresh(game, dir, engine);
    say(`game ${i + 1} of ${GAMES.length}, ${game}: ${fresh ? 'uploading' : 'building (one to three minutes), then uploading'}`);
    if (!dir) { console.log(`no games/${game} or games/subgame/${game}`); problems.push(game); continue; }
    const built = fresh ? { ok: true } : run(process.execPath, [join(root, 'tools', 'build.mjs'), join(dir, 'main.ts')], { cwd: root, may: true });
    const sent = built.ok && run(process.execPath, [join(here, 'upload.mjs'), game], { may: true });
    if (sent.ok) { console.log(sent.text.trim().split('\n').pop()); continue; }
    console.log((sent ? sent.out : built.out).trim().slice(-1500));
    problems.push(game);
  }
}
say(`finished. Website: ${SITE}${problems.length ? `\nNot online: ${problems.join(', ')} (reason above). The other parts are fine.` : ''}`);
