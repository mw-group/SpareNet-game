// Puts the website and the launch games online. Changes Cloudflare. Safe to run again.
//
//   node release.mjs            everything: storage, database, website, games
//   node release.mjs --site     without the games
//   --builder in addition       also the generation service (builder/); needs Docker running. Do this after a change
//                               of engine/, gen/, prompts/, server/ or tools/build.mjs, and once before the first release
//   node release.mjs --prepare  only the part on this computer: builds and checks what the release will send. Cloudflare is
//                               not touched and no login is needed. A release after it goes straight to the upload.
//                               With --builder also what the generation service needs of the engine
//   --upgrade <game,game...>    these games are built again on the engine as it is now; "--upgrade all" for every game
//   --engine-inside             the way back: games that carry their engine themselves, as before the engine was taken out
//
// The games go online without the engine; their pages get it from the gate (docs/引擎保护方案.md). Everything that can
// go wrong with that comes first: engine file, all games and a check of each in a browser. If one fails, nothing
// online is changed.
//
// Advertising is taken from web/.env.local (see web/.env.example): the website, the games and ads.txt
// all follow it.
//
// A new engine does not touch the games: each stays on the engine version it was built with (tools/engine-version.mjs),
// whose files stay online. A game is built again, on the engine as it is now, only when its own files changed, when its
// build is missing or not good, or when --upgrade names it. Only games that were built again are checked again, and
// a game is uploaded only when the result differs from what is online.
//
// Uses the Cloudflare login of wrangler on this computer. The website stays closed (503) until
// its user name and password are set. This script asks for them when it runs in a terminal, and
// otherwise says how to set them; wrangler sends them straight to Cloudflare, they are never stored here.

import { spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { resolve4 } from 'node:dns';
import { get } from 'node:https';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { engineState } from '../tools/engine-state.mjs';
import { cutVersion, versionOf } from '../tools/engine-version.mjs';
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
const inside = process.argv.includes('--engine-inside');
/** Where the builds for the release are: without the engine they are kept apart from those the local server shows. */
const BUILDS = inside ? join(root, 'dist') : join(root, '.work', 'online');
const ENGINES = join(BUILDS, '.engine');
/** So many differently mixed files of one engine; the gate gives them in turn, a week each (tools/mix.mjs). */
const MIXES = 12;
const engineFiles = (hash) => [`${hash}.js`, `${hash}.m.js`, `${hash}.json`, ...Array.from({ length: MIXES }, (_, n) => `${hash}.m${n}.js`), `${hash}.mixes.json`].map((f) => join(ENGINES, f));
/** All files of one engine. They are drawn anew each time and the source of an old engine is gone, so what is there is never made twice. */
const hasEngine = (hash) => engineFiles(hash).every((f) => existsSync(f));
const builder = process.argv.includes('--builder');
const madeOf = (game) => { try { return JSON.parse(readFileSync(join(BUILDS, game, 'build.json'), 'utf8')); } catch { return null; } };

/** The games named by --upgrade. */
const upgrade = (() => {
  const i = process.argv.indexOf('--upgrade');
  return i < 0 ? [] : process.argv[i + 1] === 'all' ? GAMES : (process.argv[i + 1] ?? '').split(',');
})();

/** Whether the build of a game can go online as it is. */
function isFresh(game, dir, engine) {
  const made = madeOf(game);
  if (!made || made.engine.dirty || made.checked === false) return false;
  // A game that holds its engine follows the engine on disk; the others keep theirs until they are told to move.
  if (inside || upgrade.includes(game)) { if (made.engine.hash !== engine.hash) return false; }
  if (!inside && (!made.enginePack?.gated || !hasEngine(made.engine.hash))) return false;
  return (contentFiles(dir).size === 0 || existsSync(packFile(game))) && changedAt(dir) < Date.parse(made.built);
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

if (process.argv.includes('--upgrade')) {
  const wrong = upgrade.filter((game) => !GAMES.includes(game));
  if (wrong.length || !upgrade.length) fail(`--upgrade needs "all" or the names of listed games, with commas between them${wrong[0] ? `; not listed: ${wrong.join(', ')}` : ''}.`);
  if (inside || process.argv.includes('--site')) fail('--upgrade does not go with --engine-inside or --site.');
}

if (process.argv.includes('--prepare')) {
  if (inside) fail('--prepare is for games without the engine; --engine-inside builds as it goes.');
  prepare();
  if (builder) console.log(`the generation service gets engine ${builderEngine()}`);
  say(`${GAMES.length} games are ready in ${BUILDS}. Nothing online was changed.\n${onEngines()}`);
  process.exit(0);
}

if (builder && !run('docker', ['info'], { may: true }).ok) fail('Docker is not running. Start it and run this again. Nothing was changed.');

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
if (!gated && (builder || !process.argv.includes('--site'))) fail('GATE_MASTER is not set. Run "wrangler secret put GATE_MASTER" in deploy/play first (a long random text that is never changed again). Nothing was changed.');

/** Builds what is not built yet; the reason when it did not work. */
function build(game, dir) {
  const more = inside ? [] : ['--out', join(BUILDS, game), '--split', '--engine-gate', '--engine-dir', ENGINES];
  const r = run(process.execPath, [join(root, 'tools', 'build.mjs'), join(dir, 'main.ts'), ...more], { cwd: root, may: true });
  return r.ok ? '' : r.out.trim().slice(-1500);
}

/** Gives an engine that games are about to be built on its version, and commits the list on this computer. */
function number(engine) {
  if (versionOf(engine.hash)) return;
  const version = cutVersion(engine);
  console.log(`engine ${engine.hash} is version ${version} from now on`);
  const saved = run('git', ['commit', '-q', '-m', `引擎版本 ${version}（${engine.hash}）`, '--', 'tools/engine-versions.json'], { cwd: root, may: true });
  if (!saved.ok) console.log(`tools/engine-versions.json could not be committed; do it by hand:\n${saved.out.trim()}`);
}

/** The number and all files of the engine as it is now. */
function makeEngine(engine) {
  number(engine);
  if (hasEngine(engine.hash)) return;
  say(`engine file ${engine.hash}, version ${versionOf(engine.hash)}`);
  run(process.execPath, [join(root, 'tools', 'build.mjs'), '--engine-pack', '--short-names', '--mixes', String(MIXES), '--held', '--engine-dir', ENGINES], { cwd: root });
  if (!hasEngine(engine.hash)) fail('engine/ was changed while its file was made. Start again. Nothing online was changed.');
}

/**
 * The engine the generation service will build with: the one on disk now, which goes into its image. The image gets
 * only the list of what that engine is made of, never the files with the tables of names. Returns its hash.
 */
function builderEngine() {
  const engine = engineState(), box = join(here, 'builder', '.engine');
  if (engine.dirty) fail('engine/ has changes that are not committed, and the generation service would take them along. Commit them and start again. Nothing online was changed.');
  makeEngine(engine);
  rmSync(box, { recursive: true, force: true });
  mkdirSync(box, { recursive: true });
  cpSync(join(ENGINES, `${engine.hash}.json`), join(box, `${engine.hash}.json`));
  return engine.hash;
}

/** One line: how many games run on which engine version. */
function onEngines() {
  const count = new Map();
  for (const game of GAMES) { const hash = madeOf(game)?.engine.hash; count.set(hash, (count.get(hash) ?? 0) + 1); }
  return `engine versions: ${[...count].map(([hash, n]) => `${versionOf(hash) ?? 'no version'} (${hash}) ${n} games`).join(', ')}`;
}

/** Engine file, games, and a look at each game in a browser, all on this computer. Ends the release when one is not good. */
function prepare() {
  const wrong = [];
  for (const [i, game] of GAMES.entries()) {
    const dir = folder(game);
    if (!dir) { wrong.push(`${game}: no games/${game} or games/subgame/${game}`); continue; }
    const engine = engineState();
    if (isFresh(game, dir, engine)) continue;
    // Others may work on the engine meanwhile. Each game then runs on the engine it was built with, as long as that one is committed.
    if (engine.dirty) fail('engine/ has changes that are not committed, and games have to be built on it. Commit them and start again; finished games are kept. Nothing online was changed.');
    makeEngine(engine);
    say(`game ${i + 1} of ${GAMES.length}, ${game}: building (one to three minutes)`);
    const fault = build(game, dir), made = madeOf(game);
    if (fault) { console.log(fault); wrong.push(`${game}: not built`); } else if (made.engine.dirty) wrong.push(`${game}: engine/ was being changed while it was built`);
  }
  if (wrong.length) fail(`Nothing online was changed. Start again when this is put right; finished games are kept.\n${wrong.join('\n')}`);

  // A build that passed with the same engine file need not be looked at again.
  const passedFile = join(BUILDS, '.passed.json');
  const passed = existsSync(passedFile) ? JSON.parse(readFileSync(passedFile, 'utf8')) : {};
  const mark = (game) => { const m = madeOf(game); return `${m.built} ${m.engine.hash} ${statSync(engineFiles(m.engine.hash)[1]).mtimeMs}`; };
  const open = GAMES.filter((game) => passed[game] !== mark(game));
  if (!open.length) return;
  say(`checking ${open.length} games in a browser without a window (about half a minute each)`);
  const r = run(process.execPath, [join(root, 'tools', 'enginecheck.mjs'), BUILDS, ...open], { cwd: root, may: true });
  const good = new Set([...r.text.matchAll(/^([a-z0-9-]+): plain ok, short names ok, by the gate ok$/gm)].map((m) => m[1]));
  for (const game of open) if (good.has(game)) passed[game] = mark(game);
  writeFileSync(passedFile, JSON.stringify(passed, null, 2));
  if (!r.ok || !open.every((game) => good.has(game))) fail(`Nothing online was changed. The check did not pass:\n${r.out.trim().split('\n').filter((line) => !/by the gate ok$/.test(line)).join('\n')}`);
  console.log(`all ${open.length} passed`);
}

/** Asks the gate online for an engine file the way a game does. Empty when all is well. */
async function engineFault(play, game, hash) {
  try {
    const pass = await fetch(`${play}/gate/engine`, { method: 'POST', headers: { origin: play, 'content-type': 'text/plain' }, body: JSON.stringify({ game, hash }) });
    if (!pass.ok) return `no pass for it (${pass.status} ${await pass.text()})`;
    const { t, path } = await pass.json();
    const file = await fetch(`${play}/gate${path}?t=${encodeURIComponent(t)}`, { headers: { origin: play } });
    if (!file.ok || !(await file.text()).includes('System.register(')) return `the gate did not give it (${file.status})`;
    for (const at of [`/.engine/${hash}.js`, `/.engine/${hash}.m.js`, `/.engine/${hash}.m0.js`, `/.engine/${hash}.mixes.json`, `/${game}/.engine/${hash}.js`]) { const r = await fetch(play + at); if (r.status !== 404) return `${at} answers ${r.status}, it must not be reachable`; }
    return '';
  } catch (e) { return e.cause?.message ?? e.message; }
}

if (!inside && !process.argv.includes('--site')) prepare();
const builderHash = builder ? builderEngine() : '';

/** Puts engines online and makes sure that the gate gives them. Before anything that needs them. */
const sent = new Set();
async function sendEngines(all, unchanged) {
  const hashes = all.filter((hash) => !sent.has(hash));
  if (!hashes.length) return;
  say(`engine file for the gate: ${hashes.join(', ')}`);
  run(process.execPath, [join(here, 'upload-engine.mjs'), ENGINES, ...hashes]);
  // Into our own database only: with these the staff's page turns the short names in reported errors back into words.
  const names = run(process.execPath, [join(root, 'tools', 'names-sql.mjs'), ENGINES, ...hashes]).text;
  if (names.split('\n').filter((line) => line.startsWith('insert ')).length !== hashes.length * MIXES) fail(`the names of the mixed engine files are not complete. ${unchanged}`);
  const namesFile = join(mkdtempSync(join(tmpdir(), 'game-names-')), 'names.sql');
  writeFileSync(namesFile, names);
  wrangler(['d1', 'execute', 'game-db', '--remote', '--yes', '--file', namesFile], { cwd: siteDir });
  rmSync(dirname(namesFile), { recursive: true });
  // The new Worker may take a moment to be everywhere.
  for (const hash of hashes) {
    let fault = '';
    for (let i = 0; i < 12; i++) { fault = await engineFault(play, GAMES[0], hash); if (!fault) break; await new Promise((r) => setTimeout(r, 5000)); }
    if (fault) fail(`The engine file ${hash} does not arrive online: ${fault}. ${unchanged}`);
    sent.add(hash);
  }
  console.log('the gate gives it');
}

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
const play = 'https://' + /"pattern": "([a-z0-9.-]+)"/.exec(readFileSync(join(here, 'play', 'wrangler.jsonc'), 'utf8'))[1];
wrangler(['deploy', '--var', `CONFIG:${JSON.stringify(gameConfig)}`], { cwd: join(here, 'play') });
// The website sends every player there, so it is built only once the address answers. A new one needs some minutes for its name and certificate.
let answers = '';
for (let i = 0; i < 60; i++) {
  // The name is looked up past the memory of this computer, which keeps "there is no such name" for up to half an hour.
  answers = await new Promise((done) => {
    const lookup = (name, o, say) => resolve4(name, (e, found) => (e ? say(e) : o.all ? say(null, found.map((address) => ({ address, family: 4 }))) : say(null, found[0], 4)));
    get(`${play}/config.json`, { lookup, timeout: 8000 }, (r) => { r.resume(); done(r.statusCode === 200 ? 'yes' : ''); }).on('error', () => done('')).on('timeout', function () { this.destroy(); });
  });
  if (answers) break;
  await new Promise((r) => setTimeout(r, 10_000));
}
if (!answers) fail(`${play} does not answer yet. The website was not changed and still uses the address it had. Start again in some minutes.`);
console.log(play);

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

// Before the website, which is bound to it.
if (builder) {
  // What it builds from now on asks the gate for this engine.
  await sendEngines([builderHash], 'The generation service and the games were not changed.');
  if (engineState().hash !== builderHash) fail('engine/ was changed during the release. The generation service and the games were not changed. Start again.');
  say('generation service (the first image takes 10 to 20 minutes)');
  wrangler(['deploy'], { cwd: join(here, 'builder') });
  const known = wrangler(['secret', 'list', '--format', 'json'], { cwd: join(here, 'builder') }).text;
  for (const name of ['ANTHROPIC_API_KEY', 'OPENAI_API_KEY']) if (!known.includes(`"${name}"`)) console.log(`not set yet: run "wrangler secret put ${name}" in deploy/builder`);
}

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
  if (!inside) {
    await sendEngines([...new Set(GAMES.map((game) => madeOf(game).engine.hash))], 'No game was changed; the other parts are online.');
  }
  for (const [i, game] of GAMES.entries()) {
    const dir = folder(game);
    const fresh = !inside || (dir && isFresh(game, dir, engineState()));
    say(`game ${i + 1} of ${GAMES.length}, ${game}: ${fresh ? 'uploading' : 'building (one to three minutes), then uploading'}`);
    if (!dir) { console.log(`no games/${game} or games/subgame/${game}`); problems.push(game); continue; }
    const fault = fresh ? '' : build(game, dir);
    const content = existsSync(packFile(game)) ? ['--content', packFile(game)] : [];
    const sent = !fault && run(process.execPath, [join(here, 'upload.mjs'), game, '--dir', join(BUILDS, game), ...content], { may: true });
    if (sent.ok) { console.log(sent.text.trim().split('\n').pop()); continue; }
    console.log(fault || sent.out.trim().slice(-1500));
    problems.push(game);
  }
}
if (!inside && !process.argv.includes('--site')) console.log(`\n${onEngines()}`);
say(`finished. Website: ${SITE}${problems.length ? `\nNot online: ${problems.join(', ')} (reason above). The other parts are fine.` : ''}`);
