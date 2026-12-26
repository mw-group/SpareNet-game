// Puts all sets of sounds into the game: the orders are art-tool/sound/briefs/<first name in `sets`>.json, their programs <second name>.py here.
//
//   node games/subgame/soulwork/sound/install.mjs
//
// It joins them into one order and one folder in art-tool/build, lets art-tool/sound/install.mjs do the work, keeps
// the programs, and makes the long loops small (mono, 24 kHz: there is nothing above).
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), tool = join(here, '../../art-tool'), sfx = join(here, '../assets/sfx');
const sets = [['soulwork', 'fight'], ['soulwork-world', 'world'], ['soulwork-field', 'field'], ['soulwork-kin', 'kin'], ['soulwork-pillar', 'pillar'], ['soulwork-small', 'small'], ['soulwork-door', 'door'], ['soulwork-ui', 'ui'], ['soulwork-guide', 'guide'], ['soulwork-cast', 'cast'], ['soulwork-low', 'low'], ['soulwork-street', 'street'], ['soulwork-bear', 'bear'], ['soulwork-high', 'high'], ['soulwork-chain', 'chain'], ['soulwork-tools', 'tools'], ['soulwork-shots', 'shots'], ['soulwork-last', 'last'], ['soulwork-five', 'five'], ['soulwork-bite', 'bite'], ['soulwork-swing', 'swing']], build = (g) => join(tool, 'build/codex-sound', g);
const all = 'soulwork-all', brief = join(tool, 'sound/briefs', all + '.json'), out = join(build(all), 'out');
const run = (cmd, args) => { const r = spawnSync(cmd, args, { encoding: 'utf8' }); if (r.status) throw new Error(cmd + ' failed: ' + (r.stderr || r.error)); return r.stdout; };

const orders = sets.map(([g]) => JSON.parse(readFileSync(join(tool, 'sound/briefs', g + '.json'), 'utf8')));
const joined = { ...orders[1], music: orders.flatMap((o) => o.music ?? []), effects: orders.flatMap((o) => o.effects) };
// Made for weapons and foes as they were at first; nothing plays them any more.
const UNUSED = new Set(['hit-bone', 'hit-stone', 'rule-swing', 'hit-rule', 'coins-swept']); joined.effects = joined.effects.filter((e) => !UNUSED.has(e.name));
const names = joined.effects.map((e) => e.name), twice = names.filter((n, i) => names.indexOf(n) !== i);
if (twice.length) throw new Error('named twice: ' + twice.join(', '));
rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
for (const [g, name] of sets) {
  for (const f of readdirSync(join(build(g), 'out'))) if (f.endsWith('.wav')) copyFileSync(join(build(g), 'out', f), join(out, f));
  copyFileSync(join(build(g), 'make.py'), join(here, name + '.py'));
}
const tunes = sets.map(([g]) => join(build(g), 'out/music.json')).filter(existsSync).map((f) => JSON.parse(readFileSync(f, 'utf8')));
writeFileSync(join(out, 'music.json'), JSON.stringify(tunes.every(Array.isArray) ? tunes.flat() : Object.assign({}, ...tunes)));
writeFileSync(brief, JSON.stringify(joined));
try { console.log(run(process.execPath, [join(tool, 'sound/install.mjs'), all, '--into', join(here, '..')])); } finally { rmSync(brief); }
for (const e of joined.effects) if (e.loop) {
  const file = join(sfx, e.name + '.wav'), small = file + '.tmp.wav';
  run('/opt/homebrew/bin/ffmpeg', ['-v', 'error', '-y', '-i', file, '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', small]);
  renameSync(small, file);
}
const list = join(here, '../sounds.ts');
writeFileSync(list, readFileSync(list, 'utf8').replace('art-tool/sound/install.mjs', 'sound/install.mjs').replace('sound/make.py', sets.map(([, n]) => `sound/${n}.py`).join(', ')).replace(`${all}.json`, sets.map(([g]) => g + '.json').join(', ')));
console.log((readdirSync(sfx).reduce((s, f) => s + statSync(join(sfx, f)).size, 0) / 1e6).toFixed(2) + ' MB altogether');
